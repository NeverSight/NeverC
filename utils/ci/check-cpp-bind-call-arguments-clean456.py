"""Rebuild five bridge units against an authenticated unchanged private ABI."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import time
import traceback
import urllib.error
import urllib.request
import zipfile

PREFIX = 'neverc/lib/Translate/Cpp/Frontend/'
BRIDGE = ['Frontend.cpp', 'Lowering.cpp', 'Project.cpp', 'MathSDK.cpp', 'RandomSDK.cpp']


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, stream, code, message, headers, url):
        return None


def open_producer_request(opener, request, *, retry):
    delays = (0, 2, 5) if retry else (0,)
    for attempt, delay in enumerate(delays):
        if delay:
            time.sleep(delay)
        try:
            return opener.open(request, timeout=45)
        except urllib.error.HTTPError as error:
            if attempt + 1 == len(delays) or error.code not in {408, 429, 500, 502, 503, 504}:
                raise
            error.close()
        except (urllib.error.URLError, TimeoutError):
            if attempt + 1 == len(delays):
                raise


def api(endpoint, destination=None):
    request = urllib.request.Request('https://api.github.com/repos/NeverSight/NeverC/' + endpoint,
        headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'],
                 'Accept': 'application/vnd.github+json', 'Accept-Encoding': 'gzip',
                 'Cache-Control': 'no-cache', 'User-Agent': 'NeverC-private-bridge-source-replay'})
    try:
        try:
            opener = urllib.request.build_opener(NoRedirect)
            metadata = destination is None and re.fullmatch(r'actions/(?:runs|jobs)/[0-9]+', endpoint)
            response = open_producer_request(opener, request, retry=bool(metadata))
        except urllib.error.HTTPError as error:
            if error.code != 302:
                raise
            location = error.headers['Location']
            assert location.startswith('https://')
            response = urllib.request.urlopen(urllib.request.Request(location,
                headers={'User-Agent': 'NeverC-private-bridge-source-replay'}), timeout=180)
        with response:
            if destination:
                with destination.open('wb') as out:
                    while data := response.read(1024 * 1024):
                        out.write(data)
                return
            data = response.read()
            if response.headers.get('Content-Encoding') == 'gzip':
                data = gzip.decompress(data)
            return json.loads(data)
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError('Authenticated producer artifact GET failed: ' + type(error).__name__ +
                           ' ' + str(getattr(error, 'code', ''))) from None


def members(path):
    """Read ordinary GNU/BSD ar member bytes without rewriting other members."""
    result = []
    with path.open('rb') as stream:
        assert stream.read(8) == b'!<arch>\n'
        strings = b''
        while header := stream.read(60):
            assert len(header) == 60 and header[-2:] == b'`\n'
            size = int(header[48:58])
            raw_name = header[:16].decode('ascii').strip()
            data = stream.read(size)
            assert len(data) == size
            if size % 2:
                assert stream.read(1) == b'\n'
            if raw_name == '//':
                strings = data
                continue
            if raw_name in ['/', '/SYM64/']:
                continue
            if raw_name.startswith('#1/'):
                length = int(raw_name[3:])
                name = data[:length].decode().rstrip('\0')
                data = data[length:]
            elif raw_name.startswith('/'):
                offset = int(raw_name[1:])
                assert offset < len(strings)
                end = strings.index(b'\n', offset)
                name = strings[offset:end].rstrip(b'/').decode()
            else:
                name = raw_name.rstrip('/')
            assert name.endswith(('.o', '.obj'))
            result.append({'name': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    assert result
    return result


def _live_requests(output, build):
    # Both are exclusive directories already created by this workflow run.
    # Do not reuse, follow, or empty a pre-existing staging directory.
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if (not temp.is_dir() or output.parent != temp or build.parent != temp or
            output.name != "cpp-bind-call-arguments-clean456" or
            build.name != "cpp-bind-call-arguments-clean456-rebuild" or
            not output.is_dir() or not build.is_dir() or
            output.is_symlink() or build.is_symlink()):
        raise RuntimeError("Expected the two isolated runner temporary directories")
    work = temp / "q19"
    work.mkdir(mode=0o700)
    return work


def _collect_requests(work, output):
    # Preserve even partial diagnostics on an exception. Move the directory
    # on this filesystem: no new bytes, rewritten paths, copies or links.
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if (work != temp / "q19" or work.is_symlink() or not work.is_dir() or
            output != temp / "cpp-bind-call-arguments-clean456" or
            output.is_symlink() or not output.is_dir()):
        raise RuntimeError("Unexpected location for the signed request family")
    source, dest = work / "requests", output / "requests"
    if source.is_symlink() or dest.exists() or dest.is_symlink():
        raise RuntimeError("An existing or aliased request family is never replaced")
    if source.exists():
        if not source.is_dir() or source.stat().st_dev != output.stat().st_dev:
            raise RuntimeError("Request family must be a directory on the output filesystem")
        source.rename(dest)
    work.rmdir()


def _isolated_link(restored, libraries):
    # Keep the mutable output outside the authenticated input tree.
    # The input locations, working directory and every library and
    # linker argument except the output path remain unchanged.
    temp = Path(os.environ['RUNNER_TEMP']).resolve(strict=True)
    if (not temp.is_dir() or not restored.is_dir() or restored == temp or
            not restored.is_relative_to(temp) or restored.is_symlink() or
            restored.resolve(strict=True) != restored):
        raise RuntimeError("Unexpected private build root")
    if ('ORIGIN' in libraries or 'rpath' in libraries or
            '@loader_path' in libraries or '@executable_path' in libraries):
        raise RuntimeError("The link may depend on its output directory")
    target = temp / 'l19'
    target.mkdir(mode=0o700)
    if target.is_symlink() or target.resolve(strict=True) != target:
        raise RuntimeError("Not a private link directory")
    return target / 'cpp-fe'


def _stl_req_fields():
    return ('name', 'target', 'expected', 'returncode', 'source_sha256', 'response_sha256',
            'diagnostics', 'expectation_satisfied', 'execution_log_sha256')


def _stl_req_columns():
    return ('name', 'target', 'expected', 'response_sha256', 'expectation_satisfied', 'detail')


def _stl_req_details():
    return ('returncode', 'source_sha256', 'diagnostics', 'execution_log_sha256')


def _stl_req_check(value, count):
    if (type(value) is not dict or value.get('completed') is not True or
            type(count) is not int or count <= 0 or count > 65536 or count % 6 != 0 or
            type(value.get('requests')) is not list or len(value['requests']) != count):
        raise ValueError('Not a closed six-target request table')
    return count // 6


def _stl_req_identity(value, count):
    import hashlib
    import re
    stride = _stl_req_check(value, count)
    rows = value['requests']
    targets = ('x86_64-unknown-linux-gnu', 'aarch64-unknown-linux-gnu', 'x86_64-apple-darwin',
               'arm64-apple-darwin', 'x86_64-pc-windows-msvc', 'aarch64-pc-windows-msvc')
    names = set()
    passed = True
    for index, row in enumerate(rows):
        if type(row) is not dict or tuple(row) != _stl_req_fields():
            raise ValueError('Wrong original request keys or field order')
        name = row['name']
        if (type(name) is not str or not re.fullmatch('[A-Za-z0-9_.-]{1,255}', name) or
                name in ('.', '..') or type(row['target']) is not str or
                row['target'] != targets[index // stride] or row['expected'] not in ('accept', 'reject', 'invalid') or
                type(row['returncode']) is not int or type(row['expectation_satisfied']) is not bool):
            raise ValueError('Invalid literal request record')
        satisfied = row['expectation_satisfied']
        passed = passed and satisfied
        for field in ('source_sha256', 'response_sha256', 'execution_log_sha256'):
            digest = row[field]
            if digest is None and not satisfied and field == 'response_sha256':
                continue
            if type(digest) is not str or not re.fullmatch('[0-9a-f]{64}', digest):
                raise ValueError('Invalid literal request digest')
        diags = row['diagnostics']
        if diags is not None or satisfied:
            if type(diags) is not list or any(type(item) is not dict for item in diags):
                raise ValueError('Invalid observed diagnostics')
        if satisfied:
            if row['expected'] == 'accept':
                if row['returncode'] != 0 or diags != []:
                    raise ValueError('Contradictory accepted result')
            elif row['returncode'] != 1 or not diags:
                raise ValueError('Contradictory rejected result')
            elif row['expected'] == 'reject':
                if any(item.get('code') not in ('TR0201', 'TR0203') for item in diags):
                    raise ValueError('Wrong unsupported response')
            elif not any(item.get('code') == 'TR0202' for item in diags):
                raise ValueError('Missing invalid source diagnostic')
        if index < stride:
            if name in names:
                raise ValueError('Repeated request name')
            names.add(name)
        else:
            first = rows[index % stride]
            if any(row[k] != first[k] for k in ('name', 'expected', 'source_sha256')):
                raise ValueError('Different source or ordering across targets')
    if value.get('passed') is not passed or value.get('focused_request_contract_passed') is not passed:
        raise ValueError('Request outcomes disagree with the actual overall result')
    raw = _stl_pid_json(rows)
    if len(raw) > 64 * 1024**2:
        raise ValueError('Oversized original requests')
    return {'format': 'literal-request-rows-1', 'order': 'source-major-six-literal-targets',
            'fields': list(_stl_req_fields()), 'columns': list(_stl_req_columns()),
            'detail': list(_stl_req_details()), 'targets': 6, 'cases': stride, 'records': count,
            'original_bytes': len(raw), 'original_sha256': hashlib.sha256(raw).hexdigest()}


def _stl_req_expand(value, count):
    stride = _stl_req_check(value, count)
    info = value.get('request_ledger_encoding')
    if type(info) is not dict or tuple(value)[-1] != 'request_ledger_encoding':
        raise ValueError('Missing literal request descriptor or incorrect placement')
    rows = value['requests']
    restored = []
    detail = _stl_req_details()
    for target in range(6):
        for case in range(stride):
            item = rows[case * 6 + target]
            if (type(item) is not dict or tuple(item) != _stl_req_columns() or
                    type(item['detail']) is not list or len(item['detail']) != len(detail)):
                raise ValueError('Missing literal request, extra key, or ambiguous field order')
            record = dict(zip(detail, item['detail'], strict=True))
            # Every field is in this specific observed row. None come from another
            # target, a request plan, dependency list, command, or PID record.
            restored.append({k: record[k] if k in record else item[k] for k in _stl_req_fields()})
    out = value.copy()
    out['requests'] = restored
    del out['request_ledger_encoding']
    if _stl_pid_json(info) != _stl_pid_json(_stl_req_identity(out, count)):
        raise ValueError('Changed request schema, byte count, literal values, order, or SHA-256')
    return out


def _stl_req_pack(value, count):
    if type(value) is not dict or 'request_ledger_encoding' in value:
        raise ValueError('Repeated request encoding')
    if value.get('completed') is not True:
        return value
    stride = _stl_req_check(value, count)
    info = _stl_req_identity(value, count)
    packed = []
    source = value['requests']
    for case in range(stride):
        for target in range(6):
            row = source[target * stride + case]
            literal = {k: row[k] for k in _stl_req_columns()[:-1]}
            literal['detail'] = [row[k] for k in _stl_req_details()]
            packed.append(literal)
    out = value.copy()
    out['requests'] = packed
    out['request_ledger_encoding'] = info
    restored = _stl_req_expand(out, count)
    if restored != value or _stl_pid_json(restored['requests']) != _stl_pid_json(source):
        raise ValueError('Lossy literal request table')
    return out


def _stl_cmd_fields():
    return ('command', 'cwd', 'returncode', 'timeout_seconds', 'elapsed_seconds', 'log', 'log_sha256')


def _stl_cmd_identity(commands, count, common):
    import hashlib
    if type(count) is not int or not 0 < count <= 65536:
        raise ValueError('Invalid command scope')
    if type(commands) is not list or len(commands) != count + 18:
        raise ValueError('Unexpected setup or execution command count')
    raw = _stl_pid_json(commands)
    if len(raw) > 64 * 1024**2:
        raise ValueError('Oversized command list')
    return {'format': 'literal-argv-block-1', 'common': common,
            'fields': list(_stl_cmd_fields()), 'setup_rows': 18, 'records': len(commands),
            'variable': ['target/name', 'returncode', 'timeout_seconds', 'elapsed_seconds', 'log_sha256'],
            'original_bytes': len(raw), 'original_sha256': hashlib.sha256(raw).hexdigest()}


def _stl_cmd_common(fields):
    if type(fields) is not list or len(fields) != 3:
        raise ValueError('Incomplete literal command context')
    for item in fields:
        if (type(item) is not str or not item.startswith('/') or not item.isascii() or
                not 1 <= len(item) <= 4096 or any(ord(c) < 32 for c in item)):
            raise ValueError('Invalid literal command path')
    if not fields[1].endswith('/requests/'):
        raise ValueError('Unexpected executed path prefix')
    return fields


def _stl_cmd_row(common, record):
    import math
    import re
    if type(record) is not list or len(record) != 5:
        raise ValueError('Not a command tuple')
    key, code, timeout, elapsed, digest = record
    if (type(key) is not str or not key.isascii() or len(key) > 1024 or key.count('/') != 1 or
            any(part in ('', '.', '..') for part in key.split('/')) or any(ord(c) < 32 for c in key)):
        raise ValueError('Not one observed target and filename')
    if type(code) is not int or type(timeout) is not int or timeout != 60:
        raise ValueError('Invalid CLI status or timeout')
    if type(elapsed) is not float or not math.isfinite(elapsed) or elapsed < 0:
        raise ValueError('Invalid command timing')
    if type(digest) is not str or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Invalid executed log digest')
    exe, prefix, cwd = common
    base = prefix + key
    return {'command': [exe, '__neverc_cpp_frontend', '--request', base + '/request.json',
                        '--output', base + '/response.json'],
            'cwd': cwd, 'returncode': code, 'timeout_seconds': timeout, 'elapsed_seconds': elapsed,
            'log': 'execute/' + key + '.log', 'log_sha256': digest}


def _stl_cmd_expand(value, count):
    if type(value) is not dict or value.get('completed') is not True:
        raise ValueError('Not a completed command list')
    info = value.get('command_ledger_encoding')
    wire = value.get('commands')
    if type(count) is not int or not 0 < count <= 65536:
        raise ValueError('Invalid command scope')
    if type(info) is not dict or type(wire) is not list or len(wire) != count + 18:
        raise ValueError('Invalid command list or metadata')
    common = _stl_cmd_common(info.get('common'))
    restored = wire[:18]
    limit = 64 * 1024**2
    size = len(_stl_pid_json(restored))
    seen = set()
    for packed in wire[18:]:
        item = _stl_cmd_row(common, packed)
        if packed[0] in seen:
            raise ValueError('Repeated command key')
        seen.add(packed[0])
        size += 1 + len(_stl_pid_json(item))
        if size > limit:
            raise ValueError('Oversized expanded command list')
        restored.append(item)
    check = _stl_cmd_identity(restored, count, common)
    if size != check['original_bytes'] or _stl_pid_json(info) != _stl_pid_json(check):
        raise ValueError('Mismatch in the command schema, bytes, order or digest')
    out = value.copy()
    out['commands'] = restored
    del out['command_ledger_encoding']
    return out


def _stl_cmd_pack(value, count):
    if type(value) is not dict or 'command_ledger_encoding' in value or value.get('completed') is not True:
        raise ValueError('Not original completed commands')
    if type(count) is not int or not 0 < count <= 65536:
        raise ValueError('Invalid command scope')
    original = value.get('commands')
    if type(original) is not list or len(original) != count + 18:
        raise ValueError('Missing input commands')
    common = None
    result = original[:18]
    seen = set()
    for item in original[18:]:
        if type(item) is not dict or tuple(item) != _stl_cmd_fields():
            raise ValueError('Changed command fields or order')
        argv = item['command']
        if type(argv) is not list or len(argv) != 6 or not all(type(v) is str for v in argv):
            raise ValueError('Invalid captured argv')
        # Derive the literal directory solely from the recorded Popen argv.
        # Do not read or infer it from a plan, candidate, PID file or request.
        prefix, marker, rest = argv[3].rpartition('/requests/')
        if not marker or not rest.endswith('/request.json'):
            raise ValueError('Unexpected literal request input')
        path = rest[:-len('/request.json')]
        if common is None:
            common = _stl_cmd_common([argv[0], prefix + marker, item['cwd']])
        packed = [path, item['returncode'], item['timeout_seconds'], item['elapsed_seconds'], item['log_sha256']]
        rebuilt = _stl_cmd_row(common, packed)
        if _stl_pid_json(rebuilt) != _stl_pid_json(item) or path in seen:
            raise ValueError('Unrepresentable command, path or label')
        seen.add(path)
        result.append(packed)
    out = value.copy()
    out['commands'] = result
    out['command_ledger_encoding'] = _stl_cmd_identity(original, count, common)
    restored = _stl_cmd_expand(out, count)
    if restored != value or _stl_pid_json(restored['commands']) != _stl_pid_json(original):
        raise ValueError('Command table did not round trip')
    return out


def _stl_pid_fields():
    return ('argv.txt', 'environment-before.tsv', 'request.json', 'response.json', 'returncode.txt')


def _stl_pid_json(value):
    import json
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(',', ':')).encode('ascii')


def _stl_pid_schema(rows, count):
    import hashlib
    if type(count) is not int or count < 1 or count > 65536 or type(rows) is not list or len(rows) != 5 * count:
        raise ValueError('Unexpected invocation count')
    encoded = _stl_pid_json(rows)
    if len(encoded) > 64 * 1024**2:
        raise ValueError('Oversized inventory')
    return {'format': 'ordered-pid-files-3', 'group_size': 5, 'prefix': 'invocations', 'filenames': list(_stl_pid_fields()),
            'columns': ['pid', 'file_index', 'sha256_base64', 'bytes'], 'records': len(rows),
            'original_bytes': len(encoded), 'original_sha256': hashlib.sha256(encoded).hexdigest()}


def _stl_pid_row(pid, field, digest, size, index, previous):
    import re
    if type(pid) is not str or not re.fullmatch(r'[1-9][0-9]{0,9}', pid):
        raise ValueError('Noncanonical PID')
    if type(field) is not int or field != index % 5:
        raise ValueError('Unexpected process file')
    if (field == 0 and pid <= previous) or (field != 0 and pid != previous):
        raise ValueError('Unordered, missing or duplicate process')
    if type(digest) is not str or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Noncanonical SHA-256')
    if type(size) is not int or not 0 <= size <= 64 * 1024**2:
        raise ValueError('Unexpected process file size')
    return pid


def _stl_pid_group_rows(groups):
    # One literal PID plus all five explicit index, digest, byte-count triples.
    # Missing or surplus fields are never inferred from adjacent groups.
    for group in groups:
        if type(group) is not list or len(group) != 16:
            raise ValueError('Not five complete process-file triples')
        for offset in range(1, 16, 3):
            yield [group[0], *group[offset:offset + 3]]


def _stl_pid_expand(value, count):
    import base64
    import binascii
    value = _stl_cmd_expand(value, count)
    if type(value) is not dict or value.get('completed') is not True:
        raise ValueError('Not a closed report')
    if type(count) is not int or not 0 < count <= 65536:
        raise ValueError('Unsupported request count')
    data = value.get('invocation_inventory')
    meta = value.get('invocation_inventory_encoding')
    if type(data) is not list or len(data) != count or type(meta) is not dict:
        raise ValueError('Missing closed inventory')
    if len(_stl_pid_json(data)) > 64 * 1024**2:
        raise ValueError('Oversized wire inventory')
    names = _stl_pid_fields()
    restored = []
    prior = ''
    for index, item in enumerate(_stl_pid_group_rows(data)):
        if type(item) is not list or len(item) != 4:
            raise ValueError('Not a closed process record')
        pid, field, raw_sha256, size = item
        if type(raw_sha256) is not str or len(raw_sha256) != 44 or not raw_sha256.isascii():
            raise ValueError('Invalid digest wire type or width')
        try:
            octets = base64.b64decode(raw_sha256, validate=True)
        except binascii.Error as exc:
            raise ValueError('Invalid digest field') from exc
        if len(octets) != 32 or base64.b64encode(octets).decode('ascii') != raw_sha256:
            raise ValueError('Digest field must be canonical')
        identity = octets.hex()
        prior = _stl_pid_row(pid, field, identity, size, index, prior)
        restored.append({'path': 'invocations/' + pid + '/' + names[field], 'sha256': identity, 'bytes': size})
    reference = _stl_pid_schema(restored, count)
    if _stl_pid_json(meta) != _stl_pid_json(reference):
        raise ValueError('Wrong inventory schema, byte count, ordering or independent SHA-256')
    result = value.copy()
    del result['invocation_inventory_encoding']
    result['invocation_inventory'] = restored
    return result


def _stl_pid_pack(report, count):
    import base64
    if type(report) is not dict or 'invocation_inventory_encoding' in report:
        raise ValueError('Not original invocation data')
    if report.get('completed') is not True:
        return report
    rows = report.get('invocation_inventory')
    names = _stl_pid_fields()
    info = _stl_pid_schema(rows, count)
    data = []
    prior = ''
    for index, row in enumerate(rows):
        if type(row) is not dict or tuple(row) != ('path', 'sha256', 'bytes') or type(row['path']) is not str:
            raise ValueError('Unexpected producer schema')
        parts = row['path'].split('/')
        if len(parts) != 3 or parts[0] != 'invocations' or parts[-1] != names[index % 5]:
            raise ValueError('Noncanonical file inventory')
        field = names.index(parts[-1])
        prior = _stl_pid_row(parts[1], field, row['sha256'], row['bytes'], index, prior)
        encoded_sha256 = base64.b64encode(bytes.fromhex(row['sha256'])).decode('ascii')
        if field == 0:
            data.append([parts[1]])
        # _stl_pid_row verified the identical literal PID and field order.
        data[-1].extend([field, encoded_sha256, row['bytes']])
    compact = report.copy()
    compact['invocation_inventory'] = data
    compact['invocation_inventory_encoding'] = info
    compact = _stl_cmd_pack(compact, count)
    check = _stl_pid_expand(compact, count)
    if check != report or _stl_pid_json(check['invocation_inventory']) != _stl_pid_json(rows):
        raise ValueError('Lossy inventory projection')
    return compact


def _stl_restore_live(data, expected_length, expected_digest):
    """Recover only our own unfinalized bytes, with an independent size and digest."""
    import base64
    import binascii
    import hashlib
    import json
    import zlib
    if (type(data) is not bytes or len(data) > 64 * 1024**2 or
            type(expected_length) is not int or expected_length <= 64 * 1024**2 or
            type(expected_digest) is not str or len(expected_digest) != 64):
        raise ValueError('Invalid live frame bounds')
    obj = json.loads(data)
    if (type(obj) is not dict or tuple(obj) != ('live_format', 'completed', 'passed', 'length', 'sha256', 'data') or
            obj['live_format'] != 'neverc-incomplete-json-zlib1' or obj['completed'] is not False or
            obj['passed'] is not False or type(obj['length']) is not int or obj['length'] != expected_length or
            obj['sha256'] != expected_digest or type(obj['data']) is not str or
            _stl_pid_json(obj) + b'\n' != data):
        raise ValueError('Not a canonical unverified checkpoint')
    try:
        compressed = base64.b64decode(obj['data'], validate=True)
        if base64.b64encode(compressed).decode('ascii') != obj['data']:
            raise ValueError('Not canonical base64')
        decode = zlib.decompressobj()
        original = decode.decompress(compressed, expected_length + 1)
    except (binascii.Error, zlib.error) as exc:
        raise ValueError('Broken live checkpoint') from exc
    if (len(original) != expected_length or not decode.eof or decode.unused_data or
            decode.unconsumed_tail or hashlib.sha256(original).hexdigest() != expected_digest):
        raise ValueError('Changed live checkpoint')
    return original


def _stl_live_frame(wire):
    import base64
    import hashlib
    import zlib
    digest = hashlib.sha256(wire).hexdigest()
    obj = dict(live_format='neverc-incomplete-json-zlib1', completed=False, passed=False,
               length=len(wire), sha256=digest, data=base64.b64encode(zlib.compress(wire, 1)).decode('ascii'))
    blob = _stl_pid_json(obj) + b'\n'
    if _stl_restore_live(blob, len(wire), digest) != wire:
        raise ValueError('Live frame did not round trip')
    return blob


def _stl_pid_write(report, count):
    wire = _stl_pid_json(_stl_req_pack(_stl_pid_pack(report, count), count)) + b'\n'
    if (len(wire) > 64 * 1024**2 and report.get('completed') is False and
            report.get('passed') is False and 'invocation_inventory' not in report and
            'command_ledger_encoding' not in report and 'live_format' not in report and
            type(report.get('requests')) is list and type(report.get('commands')) is list and
            0 < len(report['requests']) <= count and len(report['requests']) % 32 == 0 and
            len(report['commands']) == len(report['requests']) + 18):
        # Intermediate checkpoint only. No final material or closed reader uses this path.
        wire = _stl_live_frame(wire)
    if len(wire) > 64 * 1024**2:
        raise ValueError('Report exceeds the original physical member limit')
    return wire


def _ordered_observations(targets, cases, required, observe, commit):
    from concurrent.futures import ThreadPoolExecutor

    jobs = tuple((target, case) for target in targets for case in cases)
    if (len(jobs) != required or required == 0
            or len({(target, case['name']) for target, case in jobs}) != required):
        raise ValueError('Invalid or conflicting request identities')
    # Keep the three workers supplied during ordered checkpoint writes.
    # At most 64 jobs are retained; only this thread commits observations.
    from collections import deque
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix='stl-source') as pool:
        pending = deque()
        try:
            for job in jobs[:64]:
                pending.append(pool.submit(observe, job))
            next_job = 64
            for target, case in jobs:
                commit(target, case, pending.popleft().result())
                if next_job < required:
                    pending.append(pool.submit(observe, jobs[next_job]))
                    next_job += 1
        finally:
            for future in pending:
                future.cancel()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--build', type=Path, required=True)
    args = parser.parse_args()
    root, out, build = args.repo.resolve(), args.output.resolve(), args.build.resolve()
    out.mkdir(parents=True)
    build.mkdir(parents=True)
    report = {'fixture_group': 'bind-call-arguments-clean456', 'passed': False, 'completed': False,
        'commands': [], 'requests': [], 'upstream_dependency_rebuilt': False,
        'host_neverc_rebuilt': False, 'all_five_bridge_units_recompiled': False,
        'frontend_execution_timeout_seconds': 60, 'private_feature_fixed': False,
        'formal_test_executed': False, 'full_ci_passed': False,
        'published_to_dev': False, 'goal_complete': False}

    def save():
        staged = out / 'results.part'
        staged.write_bytes(_stl_pid_write(report, 48864))
        staged.replace(out / 'results.json')

    def run(argv, label, timeout=60, allowed_failure=False, checkpoint=True, *, observation=None):
        argv = list(map(str, argv))
        log = out / (label + '.log')
        log.parent.mkdir(parents=True, exist_ok=True)
        started = time.monotonic()
        with log.open('w') as stream:
            process = subprocess.Popen(argv, cwd=root, env=environment,
                stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                code = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                stream.write('\nDIAGNOSTIC COMMAND TIMED OUT; OWNED PROCESS GROUP STOPPED\n')
                code = -1000
        row = {'command': argv, 'cwd': str(root), 'returncode': code, 'timeout_seconds': timeout,
            'elapsed_seconds': time.monotonic() - started, 'log': str(log.relative_to(out)), 'log_sha256': sha(log)}
        if observation is None:
            report['commands'].append(row)
            if checkpoint:
                save()
            print(label, code, flush=True)
        else:
            if checkpoint or not allowed_failure or observation:
                raise RuntimeError('This slot is reserved for one source command')
            observation.append(row)
        assert allowed_failure or code == 0, (label, code)
        return code, log

    def download(record, destination):
        actual = api('actions/artifacts/' + str(record['id']))
        assert actual['digest'] == record['digest'] and actual['name'] == record['name']
        assert actual['workflow_run']['id'] == plan['producer_run_id']
        assert actual['workflow_run']['head_sha'] == plan['producer_commit'] and not actual['expired']
        archive = build / (str(record['id']) + '.zip')
        api('actions/artifacts/' + str(record['id']) + '/zip', archive)
        assert actual['digest'] == 'sha256:' + sha(archive)
        destination.mkdir()
        with zipfile.ZipFile(archive) as source:
            for entry in source.infolist():
                path = Path(entry.filename)
                assert not path.is_absolute() and '..' not in path.parts
                assert not stat.S_ISLNK(entry.external_attr >> 16)
                assert (destination / path).resolve().is_relative_to(destination.resolve())
            source.extractall(destination)
        report.setdefault('producer_downloads', []).append(record)
        save()

    environment = dict(os.environ, NEVERC_CPP_PROTOCOL_EXECUTION_DIR=str(out / 'invocations'))
    environment.pop('NEVERC_CPP_PAIR_SOURCE_TRACE', None)
    save()
    request_stage = None
    try:
        plan = json.loads(args.plan.read_text())
        assert plan['fixture_group'] == 'bind-call-arguments-clean456' and plan['preparation_only'] is False
        assert plan['execution_binding_required'] is True and plan['source_trace_included'] is False
        assert plan['private_bind_admission_implemented'] is True and plan['bind_lowering_implemented'] is True
        assert plan['required_requests'] == 48864 and len(plan['cases']) == 8144
        assert plan['target_abis'] == ['x86_64-unknown-linux-gnu', 'aarch64-unknown-linux-gnu', 'x86_64-apple-darwin', 'arm64-apple-darwin', 'x86_64-pc-windows-msvc', 'aarch64-pc-windows-msvc'] and len(set(plan['target_abis'])) == 6
        assert re.fullmatch('[0-9a-f]{40}', plan['source_repair_commit'])
        assert plan['clean_source_basis'] == plan['source_repair_commit']
        assert plan['new_sdk_observation_only'] is True
        assert plan['requires_fresh_source_compilation'] is True
        assert plan['old_sdk_syntax_or_execution_proofs_reused'] is False
        report['plan'] = plan
        host = plan['host_translation_source_sha256']
        assert set(host) == {'neverc/lib/Translate/TranslateIR.h',
                             'neverc/lib/Translate/TranslateIR.cpp',
                             'neverc/lib/Translate/NCEmitter.cpp'}
        assert all(sha(root / name) == digest for name, digest in host.items())
        report['host_translation_source_sha256'] = host
        report['revision'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
        report['source_sha256'] = {name: sha(root / name) for name in plan['candidate_source_paths']}
        inputs = plan['producer_private_input_sha256']
        assert len(inputs) == 19
        current = {name: sha(root / PREFIX / name) for name in inputs}
        changed = sorted(name for name in current if current[name] != inputs[name])
        assert changed == plan['allowed_bridge_source_changes'] == ['CMakeLists.txt', 'CoffWeakAliases.py', 'Frontend.cpp', 'Frontend.h', 'Lowering.cpp', 'MathSDK.cpp', 'MsvcRuntimeSymbols.py', 'RandomSDK.cpp', 'SetupGuidSymbols.py']
        assert current == plan['current_private_input_sha256']
        report['exact_private_input_sha256'] = current
        sdk = root / 'neverc/lib/Translate/Cpp/SDK'
        assert sha(sdk / 'catalog.json') == plan['sdk_catalog_sha256'] == 'b4a7b597150882cd93285481cc060d2eab6949b5c8d50b7ce234579cc814bd77'
        catalog = json.loads((sdk / 'catalog.json').read_text())
        records = catalog['headers'] + catalog['metadata']
        assert len(records) == 687
        for row in records:
            assert sha(sdk / row['root'] / row['path']) == row['sha256']
        report['sdk_files_verified'] = 687
        sdk_inputs = {p.relative_to(sdk).as_posix(): sha(p)
                      for p in sdk.rglob('*') if p.is_file()}
        assert sdk_inputs == plan['sdk_input_sha256'] and len(sdk_inputs) == 695
        report['exact_sdk_input_sha256'] = sdk_inputs
        producer_run = api('actions/runs/' + str(plan['producer_run_id']))
        producer_job = api('actions/jobs/' + str(plan['producer_actual_job']))
        assert producer_run['head_sha'] == producer_job['head_sha'] == plan['producer_commit']
        assert producer_run['run_attempt'] == producer_job['run_attempt'] == plan['producer_attempt']
        assert producer_job['run_id'] == plan['producer_run_id']
        assert producer_run['status'] == producer_job['status'] == 'completed'
        assert producer_run['conclusion'] == producer_job['conclusion'] == plan['producer_expected_run_conclusion'] == 'failure'
        report['actual_producer_run'] = {key: producer_run[key] for key in ['id','head_sha','run_attempt','status','conclusion']}
        report['actual_producer_job'] = {key: producer_job[key] for key in ['id','run_id','head_sha','run_attempt','status','conclusion','steps']}
        download(plan['producer_small_artifact'], build / 'evidence')
        reports = list((build / 'evidence').rglob('results.json'))
        assert len(reports) == 1
        prior_path = reports[0]
        prior = json.loads(prior_path.read_text())
        assert sha(prior_path) == plan['producer_report_sha256']
        assert prior['revision'] == plan['producer_commit'] and prior['exact_private_input_sha256'] == inputs
        producer = prior_path.parent / 'private-component-producer.json'
        assert sha(producer) == plan['producer_manifest_sha256']
        producer_data = json.loads(producer.read_text())
        shutil.copyfile(producer, out / 'authenticated-producer-metadata.json')
        download(plan['producer_components_artifact'], build / 'component')
        archives = list((build / 'component').rglob('libnevercCppFrontend.a'))
        assert len(archives) == 1 and sha(archives[0]) == producer_data['actual_private_archive_sha256']
        original_archive = archives[0]
        private = original_archive.parents[2]
        original_private = Path(prior['actual_private_bridge_compile_commands'][0]['directory'])
        original_root = Path(prior['actual_private_bridge_compile_commands'][0]['file']).parents[5]
        # Actions uses the same checkout and runner-temp layout. Preserve every
        # producer compile argument exactly; unexpected layouts fail closed.
        assert root == original_root
        required_suffix = Path('_deps/neverc-cpp-build')
        assert str(private).endswith(str(required_suffix))
        assert private.relative_to(build / 'component') == required_suffix
        restored = original_private.parent.parent
        assert restored.is_relative_to(Path(os.environ['RUNNER_TEMP'])) and not restored.exists()
        shutil.move(str(build / 'component'), restored)
        private = original_private
        original_archive = private / 'lib/Release/libnevercCppFrontend.a'
        assert sha(original_archive) == producer_data['actual_private_archive_sha256']
        prefix = private / 'NeverCCppPrivatePrefix.h'
        assert sha(prefix) == producer_data['actual_prefix_sha256']
        generated = restored / 'private-component-reproducer'
        for name, identity in producer_data['generated_header_sha256'].items():
            assert sha(generated / name) == identity
        assert sha(generated / 'producer.json') == plan['producer_manifest_sha256']
        _, version_log = run(['/usr/bin/clang++-22', '--version'], 'environment/clang')
        assert sha(version_log) == producer_data['host_compiler_version_log_sha256']
        cmake = (root / PREFIX / 'CMakeLists.txt').read_text()
        ordered = re.search(r'foreach\(_input (.*?)\)\n  file\(SHA256', cmake, re.S).group(1).split()
        assert ordered[0] == '../Target.h' and set(ordered[1:]) == set(inputs)
        targets = {name: sha(root / name) for name in ('neverc/lib/Translate/Cpp/Target.h', 'neverc/include/neverc/Foundation/Target/NativeTargetABI.h')}
        assert targets == plan['verified_target_header_sha256']
        report['verified_target_header_sha256'] = targets
        identity = 'builtin:llvm20.1.8:' + producer_data['llvm_source_archive_sha256']
        identity += ':' + targets['neverc/lib/Translate/Cpp/Target.h']
        identity += ''.join(':' + current[name] for name in ordered[1:])
        identity += ':' + plan['sdk_catalog_sha256'] + ':' + sha(sdk / 'embed.py')
        identity += ':' + targets['neverc/include/neverc/Foundation/Target/NativeTargetABI.h']
        build_id = 'cpp-frontend-1-' + hashlib.sha256(identity.encode()).hexdigest()
        assert build_id != prior['actual_frontend_version'].split()[-1]
        include = private / 'tools/neverc_cpp'
        include.mkdir(parents=True)
        header = (root / PREFIX / 'BuildID.h.in').read_bytes().replace(
            b'@NEVERC_CPP_BUILD_ID@', build_id.removeprefix('cpp-frontend-1-').encode())
        (include / 'BuildID.h').write_bytes(header)
        # Preserve the authenticated old producer header as seed evidence.
        # The new SDK must be embedded before any bridge source is compiled.
        run(['python3', '-I', '-B', sdk / 'embed.py',
             '--catalog', sdk / 'catalog.json', '--root', sdk,
             '--output', include / 'BuiltinCppSdkData.h'], 'prepare/current-sdk-embedding', 180)
        embedding = include / 'BuiltinCppSdkData.h'
        assert embedding.is_file()
        assert sha(embedding) != sha(generated / 'BuiltinCppSdkData.h')
        assert ('CatalogSHA256[] = "' + plan['sdk_catalog_sha256'] + '"') in embedding.read_text()
        report['current_sdk_embedding'] = {
            'catalog_sha256': sha(sdk / 'catalog.json'), 'generator_sha256': sha(sdk / 'embed.py'),
            'previous_producer_header_sha256': sha(generated / 'BuiltinCppSdkData.h'),
            'new_header_sha256': sha(embedding), 'distribution_id': catalog['distribution_id'],
            'generated_in_actions': True}
        save()
        assert sha(include / 'BuiltinCppSdkData.h') == plan['expected_embedding_sha256']
        report['new_build_id'] = build_id
        report['new_build_id_header_sha256'] = sha(include / 'BuildID.h')
        report['original_bridge_compile_commands'] = prior['actual_private_bridge_compile_commands']
        old = members(original_archive)
        replacements = []
        for name in BRIDGE:
            entry = next(row for row in prior['actual_private_bridge_compile_commands'] if Path(row['file']).name == name)
            argv = shlex.split(entry['command'])
            output = private / entry['output']
            output.parent.mkdir(parents=True, exist_ok=True)
            assert argv[0] == '/usr/bin/clang++-22' and argv[-2:] == ['-c', str(root / PREFIX / name)]
            assert argv[argv.index('-o') + 1] == entry['output'] and not output.exists()
            # Relative producer outputs are resolved in its original working
            # directory; all flags and include paths are byte-for-byte retained.
            absolute = [str(private / item) if index and argv[index - 1] in ['-o', '-MF'] else item
                        for index, item in enumerate(argv)]
            include_flag = '-I' + str(root / 'neverc/include')
            assert all(item != include_flag for item in absolute)
            absolute.insert(1, include_flag)
            run(absolute, 'compile/' + name, 900)
            assert output.is_file()
            replacements.append(output)
        report['all_five_bridge_units_recompiled'] = True
        report['bridge_objects'] = [{'name': path.name, 'sha256': sha(path), 'bytes': path.stat().st_size} for path in replacements]
        archive = private / 'lib/Release/libnevercCppFrontend-replay.a'
        shutil.copyfile(original_archive, archive)
        for path in replacements:
            assert len([row for row in old if row['name'] == path.name]) == 1
        run(['/usr/bin/llvm-ar-22', 'r', archive, *replacements], 'archive/replace-five-members', 180)
        new = members(archive)
        assert [row['name'] for row in old] == [row['name'] for row in new]
        object_index = {path.name: sha(path) for path in replacements}
        for before, after in zip(old, new):
            if before['name'] in object_index:
                assert after['sha256'] == object_index[after['name']]
            else:
                assert before == after
        ledger = out / 'archive-member-replacement.json'
        ledger.write_text(json.dumps({'old': old, 'new': new}, indent=2) + '\n')
        report['member_replacement_ledger_sha256'] = sha(ledger)
        report['replayed_archive_sha256'] = sha(archive)
        tests = ['IsolateMathCoffSymbolsTests.py', 'VerifyArchiveMembersTests.py',
                 'AuditArchiveTests.py', 'MsvcRuntimeSymbolsTests.py', 'CoffWeakAliasesTests.py']
        for name in tests:
            mode = '-I' if name == 'VerifyArchiveMembersTests.py' else '-E'
            run(['python3', mode, '-B', root / PREFIX / name], 'audit/' + name, 120)
        run(['python3', '-E', '-B', root / 'tests/neverc/HostCoffSymbolsTests.py'], 'audit/HostCoffSymbolsTests.py', 120)
        run(['python3', '-I', '-B', root / PREFIX / 'VerifyArchiveMembers.py',
             '--archive', archive, '--archiver', '/usr/bin/llvm-ar-22', '--kind', 'ar'], 'audit/actual-members', 120)
        nm = private / 'bin/llvm-nm'
        nm.chmod(0o755)
        run(['python3', '-E', '-B', root / PREFIX / 'AuditArchive.py',
             '--nm', nm, '--archive', archive, '--prefix-header', prefix], 'audit/actual-private-ABI', 600)
        prior_commands = {row['log']: row for row in prior['commands']}
        system = prior_path.parent / 'build/private-system-libraries.log'
        assert sha(system) == prior_commands['build/private-system-libraries.log']['log_sha256']
        assert prior_commands['build/private-system-libraries.log']['command'][1:] == ['--system-libs', '--link-static', 'support']
        report['authenticated_system_libraries'] = system.read_text()
        report['authenticated_system_libraries_sha256'] = sha(system)
        executable = _isolated_link(restored, system.read_text())
        if executable.exists() or executable.is_symlink():
            raise RuntimeError('The new private link output must be absent')
        run(['/usr/bin/clang++-22', '-std=c++17', '-O2', '-fno-fast-math', '-ffp-contract=off',
             root / 'utils/ci/FrontendProtocolDriver.cpp', '-I' + str(root / PREFIX),
             '-Wl,--start-group', archive, '-Wl,--end-group', *shlex.split(system.read_text()), '-o', executable], 'link/real-C-entry')
        raw = executable.read_bytes()
        assert raw[:6] == b'\x7fELF\x02\x01' and raw[18:20] == b'\x3e\x00'
        (out / 'actual-replayed-entry-header.bin').write_bytes(raw[:64])
        report['new_executable_sha256'] = sha(executable)
        report['new_executable_bytes'] = len(raw)
        _, version = run([executable, '__neverc_cpp_frontend', '--version'], 'execute/version')
        assert version.read_text().strip() == 'neverc-cpp-frontend 20.1.8 protocol 1 ' + build_id
        catalog_rows = {(row['root'], row['path']): row['sha256'] for row in records}
        request_stage = _live_requests(out, build)
        def observe_one(job):
            target, case = job
            observation = []
            name = case['name']
            directory = request_stage / 'requests' / target / name
            directory.mkdir(parents=True)
            source, request, response = directory / 'input.cpp', directory / 'request.json', directory / 'response.json'
            source.write_text(case['source'])
            assert sha(source) == case['source_sha256']
            request.write_text(json.dumps({'protocol': 1, 'profile': 'cpp-core-v2', 'root': str(directory),
                'source': str(source), 'target': target, 'arguments': ['-std=c++17'],
                'sdk': {'distribution_id': catalog['distribution_id'], 'catalog_sha256': plan['sdk_catalog_sha256']}}) + '\n')
            code, log = run([executable, '__neverc_cpp_frontend', '--request', request, '--output', response],
                'execute/' + target + '/' + name, allowed_failure=True, checkpoint=False, observation=observation)
            result = json.loads(response.read_text()) if response.exists() else None
            valid_response = bool(result and result.get('protocol') == 1 and result.get('profile') == 'cpp-core-v2'
                and result.get('frontend', {}).get('build') == build_id)
            diagnostics = result.get('diagnostics') if result else None
            if case['expected'] == 'accept':
                satisfied = bool(valid_response and code == 0 and diagnostics == []
                    and result.get('target', {}).get('triple') == target
                    and result.get('sdk_catalog_sha256') == plan['sdk_catalog_sha256'])
                if satisfied:
                    dependencies = result.get('sdk_dependencies')
                    satisfied = bool(isinstance(dependencies, list) and (dependencies or case.get('sdk_dependencies_may_be_empty') is True))
                    if satisfied:
                        satisfied = all(catalog_rows.get((entry['root'], entry['path'])) == entry['sha256']
                                        for entry in dependencies)
            elif case['expected'] == 'invalid':
                satisfied = bool(valid_response and code == 1 and diagnostics
                    and any(row.get('code') == 'TR0202' for row in diagnostics)
                    and not any(field in result for field in ['functions', 'globals', 'records']))
            else:
                assert case['expected'] == 'reject'
                satisfied = bool(valid_response and code == 1 and diagnostics
                    and all(row.get('code') in ['TR0201', 'TR0203'] for row in diagnostics)
                    and not any(field in result for field in ['functions', 'globals', 'records']))
            if 'expected_diagnostics' in case:
                wanted = set(case['expected_diagnostics'])
                observed = {row['code'] for row in diagnostics or []}
                satisfied = bool(satisfied and observed == wanted)
            if name == 'bind-zero-bound-invalid-ordinary-body':
                satisfied = bool(satisfied and diagnostics and any(
                    row.get('code') == 'TR0201' and row.get('construct') == 'GCCAsmStmt'
                    for row in diagnostics))
            observed_request = {'name': name, 'target': target, 'expected': case['expected'],
                'returncode': code, 'source_sha256': sha(source), 'response_sha256': sha(response) if response.exists() else None,
                'diagnostics': diagnostics, 'expectation_satisfied': satisfied,
                'execution_log_sha256': sha(log)}
            command, = observation
            return command, observed_request

        def commit_one(target, case, observed):
            command, row = observed
            label = 'execute/' + target + '/' + case['name']
            if (row['target'] != target or row['name'] != case['name']
                    or row['source_sha256'] != case['source_sha256']
                    or row['expected'] != case['expected']
                    or row['returncode'] != command['returncode']
                    or row['execution_log_sha256'] != command['log_sha256']
                    or command['log'] != label + '.log' or command['timeout_seconds'] != 60):
                raise ValueError('Arguments and observation disagree')
            report['commands'].append(command)
            print(label, command['returncode'], flush=True)
            report['requests'].append(row)
            if not row['expectation_satisfied']:
                codes = [d.get('code') for d in row['diagnostics'] or [] if isinstance(d, dict)]
                print('STL_SOURCE_MISMATCH', json.dumps(dict(target=target, case=case['name'],
                    expected=case['expected'], exit_code=command['returncode'],
                    source=row['source_sha256'], response=row['response_sha256'], codes=codes[:16]),
                    sort_keys=True), flush=True)
            if len(report['requests']) % 32 == 0:
                save()

        _ordered_observations(plan['target_abis'], plan['cases'], plan['required_requests'],
                              observe_one, commit_one)
        report['invocation_inventory'] = [{'path': str(path.relative_to(out)), 'sha256': sha(path), 'bytes': path.stat().st_size}
            for path in sorted((out / 'invocations').rglob('*')) if path.is_file()]
        assert len(report['requests']) == 48864 and len(report['invocation_inventory']) == 244320
        assert len(report['commands']) == plan['required_command_count'] == 48882
        passed = all(row['expectation_satisfied'] for row in report['requests'])
        report.update(completed=True, evidence_authenticated=True, passed=passed, not_fn_private_support_complete=False, scope='r19_variant_and_any_value_categories10032', diagnostic_only=True, support_evidence=False,
                      focused_request_contract_passed=passed,
                      failure=None if passed else 'Actual request expectations failed; retain every original response for diagnosis.')
        save()
        return 0 if passed else 1  # Component request contract only; generated/formal support is separate.
    except BaseException:
        report['failure'] = traceback.format_exc()
        save()
        raise
    finally:
        if request_stage is not None:
            _collect_requests(request_stage, out)


if __name__ == '__main__':
    raise SystemExit(main())
