"""Pack exact invocation response mirrors while preserving their content and paths."""

import argparse
from collections import Counter
from copy import copy
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
from tempfile import TemporaryDirectory

ROOT = "cpp-bind-call-arguments-clean456"
INDEX = "invocation-response-aliases-v1.json"
MEMBER_LIMIT = 64 * 1024**2
ARCHIVE_LIMIT = 128 * 1024**2


def checked_path(value):
    assert isinstance(value, str) and "\\" not in value
    path = PurePosixPath(value)
    assert not path.is_absolute() and ".." not in path.parts and path.as_posix() == value
    return path


def canonical_path(value):
    path = checked_path(value)
    assert len(path.parts) == 4 and path.parts[0] == "requests" and path.name == "response.json"
    return path


def invocation_path(value):
    path = checked_path(value)
    assert len(path.parts) == 3 and path.parts[0] == "invocations" and path.name == "response.json"
    assert re.fullmatch(r"[1-9][0-9]*", path.parts[1])
    return path


def digest(path):
    assert path.is_file() and not path.is_symlink() and path.stat().st_size <= MEMBER_LIMIT
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def request_digests(report):
    data = json.loads(report)
    assert data["passed"] and data["completed"]
    keys = {}
    for row in data["requests"]:
        path = canonical_path(f"requests/{row['target']}/{row['name']}/response.json").as_posix()
        identity = row["response_sha256"]
        assert path not in keys and row["expectation_satisfied"] and re.fullmatch(r"[0-9a-f]{64}", identity)
        keys[path] = identity
    assert keys
    return keys


def aliases(index, report, count):
    assert len(index) <= MEMBER_LIMIT and len(report) <= MEMBER_LIMIT
    data = json.loads(index)
    assert set(data) == {"version", "report_sha256", "requests", "aliases"}
    assert data["version"] == 1 and data["report_sha256"] == sha256(report).hexdigest()
    canonical = request_digests(report)
    assert type(data["requests"]) is int and data["requests"] == len(canonical) == count
    assert isinstance(data["aliases"], list) and len(data["aliases"]) == count
    names = {}
    for row in data["aliases"]:
        assert set(row) == {"invocation", "canonical", "size", "sha256"}
        dest = invocation_path(row["invocation"]).as_posix()
        source = canonical_path(row["canonical"]).as_posix()
        assert dest not in names and source in canonical and row["sha256"] == canonical[source]
        assert type(row["size"]) is int and 0 < row["size"] <= MEMBER_LIMIT
        names[dest] = row
    assert Counter(row["sha256"] for row in names.values()) == Counter(canonical.values())
    return names


def same_file_bytes(left, right):
    with left.open("rb") as a, right.open("rb") as b:
        while True:
            first, second = a.read(1024 * 1024), b.read(1024 * 1024)
            if first != second:
                return False
            if not first:
                return True


def build_index(root, expected):
    report = (root / "results.json").read_bytes()
    canonical = request_digests(report)
    assert len(canonical) == expected
    real = {}
    for name, identity in sorted(canonical.items()):
        source = root / name
        size = source.stat().st_size
        assert digest(source) == identity
        real.setdefault((size, identity), name)
    entries = []
    for path in sorted(root.glob("invocations/*/response.json")):
        position = path.relative_to(root).as_posix()
        invocation_path(position)
        size, identity = path.stat().st_size, digest(path)
        source = real[(size, identity)]
        assert same_file_bytes(path, root / source)
        entries.append(dict(invocation=position, canonical=source, size=size, sha256=identity))
    body = (json.dumps(dict(version=1, report_sha256=sha256(report).hexdigest(),
                           requests=expected, aliases=entries), sort_keys=True) + "\n").encode()
    return body, aliases(body, report, expected)


UNMET = "unmet-only-v3"
UNMET_INDEX = UNMET + "/summary.json"


def unmet_only(report, count):
    # An independently bounded diagnostic format; no success-reader index.
    assert type(count) is int and count in (2448, 17640)
    assert 0 < len(report) <= MEMBER_LIMIT
    doc = json.loads(report)
    assert doc["passed"] is False and doc["completed"] is True
    assert doc["evidence_authenticated"] is True and doc["diagnostic_only"] is True
    assert doc["focused_request_contract_passed"] is False and doc["support_evidence"] is False
    assert doc["all_five_bridge_units_recompiled"] is True and doc["plan"]["required_requests"] == count
    assert len(doc["requests"]) == count and len(doc["commands"]) == count + 18
    assert len(doc["invocation_inventory"]) == count * 5 and all(c["returncode"] == 0 for c in doc["commands"][:18])
    assert len(doc["plan"]["target_abis"]) == 6 and len(doc["plan"]["sdk_input_sha256"]) == 695
    assert [(r["target"], r["name"]) for r in doc["requests"]] == [
        (t, x["name"]) for t in doc["plan"]["target_abis"] for x in doc["plan"]["cases"]]
    canonical, inventory, failed = {}, {}, []
    for row, command in zip(doc["requests"], doc["commands"][18:], strict=True):
        target, name = row["target"], row["name"]
        path = canonical_path(f"requests/{target}/{name}/response.json").as_posix()
        assert path not in canonical and type(row["expectation_satisfied"]) is bool
        assert re.fullmatch("[0-9a-f]{64}", row["response_sha256"])
        assert command["log"] == f"execute/{target}/{name}.log"
        assert row["returncode"] == command["returncode"] and row["execution_log_sha256"] == command["log_sha256"]
        canonical[path] = row["response_sha256"]
        if not row["expectation_satisfied"]:
            failed.append(path)
    assert len(canonical) == count and 0 < len(failed) <= count
    known = {}
    for key in sorted(canonical):
        known.setdefault(canonical[key], key)
    mirrors, pids = {}, {}
    for row in doc["invocation_inventory"]:
        path = checked_path(row["path"])
        assert len(path.parts) == 3 and path.parts[0] == "invocations"
        assert row["path"] not in inventory and re.fullmatch("[1-9][0-9]*", path.parts[1])
        assert type(row["bytes"]) is int and 0 <= row["bytes"] <= MEMBER_LIMIT
        assert re.fullmatch("[0-9a-f]{64}", row["sha256"])
        inventory[row["path"]] = [row["bytes"], row["sha256"]]
        pids.setdefault(path.parts[1], set()).add(path.name)
        if path.name == "response.json":
            mirrors[invocation_path(row["path"]).as_posix()] = known[row["sha256"]]
    assert len(pids) == count and len(mirrors) == count
    assert all(files == {"argv.txt", "environment-before.tsv", "request.json", "response.json", "returncode.txt"}
               for files in pids.values())
    assert Counter(canonical[key] for key in mirrors.values()) == Counter(canonical.values())
    return canonical, inventory, failed, mirrors


def unmet_mapping(report, count, read):
    canonical, inventory, failed, mirrors = unmet_only(report, count)
    for path, (size, hexdigest) in inventory.items():
        body = read(path)
        assert len(body) == size and sha256(body).hexdigest() == hexdigest
        if path in mirrors:
            assert body == read(mirrors[path])
    chunks, offsets = {}, {}
    total = 0
    for path, hexdigest in canonical.items():
        body = read(path)
        assert 0 < len(body) <= MEMBER_LIMIT and sha256(body).hexdigest() == hexdigest
        result = source_block(body)
        if result is None:
            continue
        pos, field = result
        key = sha256(field).hexdigest()
        if key not in chunks:
            total += len(field)
            assert total <= MEMBER_LIMIT and isinstance(json.loads(field), list)
            chunks[key] = field
        assert chunks[key] == field and body[pos:pos + len(field)] == field
        offsets[path] = [pos, len(body), key]
    spans = unmet_spans(canonical, offsets, chunks, read)
    obj = dict(version=3, spans=spans, passed=False, diagnostics_only=True, count=count,
               report_sha256=sha256(report).hexdigest(), failures=failed,
               mirrors=mirrors, offsets=offsets, blocks={k:len(v) for k,v in chunks.items()})
    index = (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()
    assert 0 < len(index) <= MEMBER_LIMIT
    return index, mirrors, offsets, chunks, spans


def unmet_part(data, spec, blocks):
    pos, length, key = spec
    field = blocks[key]
    assert 0 < len(data) == length <= MEMBER_LIMIT and data[pos:pos + len(field)] == field
    minimal = data[:pos] + data[pos + len(field):]
    assert restore_unmet(minimal, spec, blocks) == data
    return minimal


def restore_unmet(minimal, spec, blocks):
    pos, length, key = spec
    assert type(pos) is type(length) is int and 0 < pos <= len(minimal)
    field = blocks[key]
    assert re.fullmatch("[0-9a-f]{64}", key) and sha256(field).hexdigest() == key
    assert BLOCK_MIN <= len(field) <= BLOCK_MAX and len(field) + len(minimal) == length <= MEMBER_LIMIT
    return minimal[:pos] + field + minimal[pos:]


def unmet_spans(canonical, offsets, blocks, read):
    # The first ABI in each family is the only permitted literal anchor.
    # The shared span algorithm comes from the pinned successful packer.
    def literal(name):
        body = read(name)
        assert sha256(body).hexdigest() == canonical[name]
        return unmet_part(body, offsets[name], blocks) if name in offsets else body
    groups = {}
    result = {}
    total = 0
    for path in sorted(canonical):
        groups.setdefault(canonical_path(path).parts[2], []).append(path)
    for group in groups.values():
        assert len(group) == 6
        first = group[0]
        base = literal(first)
        anchor = sha256(base).hexdigest()
        total += len(base)
        for path in group[1:]:
            other = literal(path)
            total += len(other)
            assert total <= SPAN_TOTAL
            changed = case_spans(base, other)
            if changed is None:
                continue
            data, spans = changed
            assert merge_case_spans(base, data, spans, len(other)) == other
            result[path] = [first, anchor, len(other), sha256(other).hexdigest(), spans]
    return result


def unmet_literals(data, base, record):
    first, anchor, length, hexdigest, spans = record
    assert sha256(base).hexdigest() == anchor and sha256(data).hexdigest() == hexdigest
    packed, seen = case_spans(base, data)
    assert spans == seen and len(data) == length
    assert merge_case_spans(base, packed, spans, length) == data
    return packed


def unmet_transport(root, count, linked):
    # The root is the temporary bundle of hardlinks, never the original.
    def read(path):
        file = root / checked_path(path)
        assert file.resolve() == file and file.is_file() and not file.is_symlink()
        assert file.stat().st_size <= MEMBER_LIMIT
        return file.read_bytes()
    try:
        assert __debug__ and linked == count * 9 + 26
        assert not (root / INDEX).exists() and not (root / UNMET).exists()
        index, mirrors, offsets, blocks, spans = unmet_mapping(read("results.json"), count, read)
    except (KeyError, OSError, ValueError, AssertionError, TypeError, OverflowError):
        # Keep partial failures raw, e.g. if a job stops during source checks.
        return
    (root / UNMET).mkdir()
    for key, field in blocks.items():
        with (root / UNMET / key).open("xb") as stream:
            stream.write(field)
    for name, spec in offsets.items():
        path = root / name
        replacement = path.with_name("unmet-sdk-split")
        with replacement.open("xb") as stream:
            stream.write(unmet_part(read(name), spec, blocks))
        replacement.replace(path)
    for name, record in spans.items():
        path = root / name
        replacement = path.with_name("unmet-text-spans")
        assert record[0] not in spans
        with replacement.open("xb") as stream:
            stream.write(unmet_literals(read(name), read(record[0]), record))
        replacement.replace(path)
    for path in mirrors:
        (root / path).unlink()
    with (root / UNMET_INDEX).open("xb") as stream:
        stream.write(index)


def pack(root, bootstrap, output, count):
    root, bootstrap, output = (p.resolve() for p in (root, bootstrap, output))
    assert root.name == ROOT and bootstrap.name == ROOT + "-bootstrap"
    assert not output.exists() and not output.is_relative_to(root) and not output.is_relative_to(bootstrap)
    report = root / "results.json"
    ready = report.is_file() and json.loads(report.read_bytes()).get("passed") is True
    index, removed = build_index(root, count) if ready else (None, {})
    assert root.is_dir() and bootstrap.is_dir()
    with TemporaryDirectory(prefix=".source-evidence-", dir=output.parent) as staging:
        bundle = Path(staging) / "bundle"
        bundle.mkdir()
        linked = 0
        for tree in (root, bootstrap):
            for source in sorted(tree.rglob("*")):
                relative = source.relative_to(tree).as_posix()
                assert not source.is_symlink()
                if source.is_dir() or (tree == root and relative in removed):
                    continue
                assert source.is_file()
                dest = bundle / tree.name / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.link(source, dest)
                linked += 1
        if index is not None:
            assert linked + len(removed) == count * 9 + 26
            with (bundle / ROOT / INDEX).open("xb") as f:
                f.write(index)
            pack_members(bundle, count)
            pack_source_sdk_blocks(bundle, count)
            pack_invocation_logs(bundle, count)
            pack_case_spans(bundle, count)
        elif not ready and __debug__:
            unmet_transport(bundle / ROOT, count, linked)
        os.rename(bundle, output)
    print(json.dumps(dict(requests=count, retained_files=linked, exact_response_aliases=len(removed))))


def restore_response_aliases(root, count):
    """Restore original logical files in an isolated, already checked extraction."""
    manifest = root / INDEX
    if not manifest.is_file():
        return 0
    assert not manifest.is_symlink()
    index = aliases(manifest.read_bytes(), (root / "results.json").read_bytes(), count)
    pairs = []
    checked = {}
    root = root.resolve()
    for dest, row in index.items():
        source, target = root / row["canonical"], root / dest
        assert source.resolve().is_relative_to(root) and target.resolve().is_relative_to(root)
        assert target.parent.is_dir() and not target.exists() and not target.is_symlink()
        wanted = (row["size"], row["sha256"])
        if source not in checked:
            checked[source] = (source.stat().st_size, digest(source))
        assert checked[source] == wanted
        pairs.append((source, target))
    for source, target in pairs:
        os.link(source, target)
    manifest.unlink()
    return len(pairs)


class LogicalSourceArchive:
    """Expose the original ZIP member paths over a verified packed transport."""

    def __init__(self, archive, count):
        self.archive = archive
        self.members = {row.filename: row for row in archive.infolist()}
        assert len(self.members) == len(archive.infolist())
        self.mirrors = {}
        for name, member in self.members.items():
            path = checked_path(name)
            assert path.parts[0] in (ROOT, ROOT + "-bootstrap") and len(path.parts) >= 2
            assert not member.is_dir() and not (member.flag_bits & 1)
            assert member.file_size <= MEMBER_LIMIT
        manifest = self.members.pop(f"{ROOT}/{INDEX}", None)
        if manifest is None:
            assert len(self.members) == count * 9 + 26
            return
        names = aliases(archive.read(manifest), archive.read(f"{ROOT}/results.json"), count)
        assert len(self.members) + len(names) == count * 9 + 26
        for name, row in names.items():
            source = self.members[f"{ROOT}/{row['canonical']}"]
            dest = f"{ROOT}/{name}"
            assert dest not in self.members and source.file_size == row["size"]
            member = copy(source)
            member.filename = member.orig_filename = dest
            self.members[dest] = member
            self.mirrors[dest] = (source, row["sha256"])

    def infolist(self):
        return list(self.members.values())

    def read(self, member):
        name = member if isinstance(member, str) else member.filename
        if name in self.mirrors:
            source, identity = self.mirrors[name]
            data = self.archive.read(source)
            assert len(data) == source.file_size and sha256(data).hexdigest() == identity
            return data
        return self.archive.read(self.members[name])


DUPLICATES = f"{ROOT}/duplicate-members-v1.json"

SMALL_LIMIT = 64 * 1024

REQUEST_NAMES = frozenset({"input.cpp", "request.json", "response.json"})

INVOCATION_NAMES = frozenset({"request.json", "returncode.txt", "environment-before.tsv"})

HEX = re.compile(r"[0-9a-f]{64}")

def member_family(name):
    path = checked_path(name)
    parts = path.parts
    if len(parts) == 5 and parts[:2] == (ROOT, "requests") and path.name in REQUEST_NAMES:
        return path.name
    if len(parts) == 4 and parts[:2] == (ROOT, "invocations") and path.name in INVOCATION_NAMES:
        assert re.fullmatch(r"[1-9][0-9]*", parts[2])
        return path.name
    return None

def ordered_groups(entries, read):
    """Compare bytes before referring to a retained member."""
    by_identity = {}
    for name, length in sorted(entries):
        family = member_family(name)
        if not family or not 0 < length <= SMALL_LIMIT:
            continue
        data = read(name)
        assert len(data) == length
        digest = sha256(data).hexdigest()
        key = (family, length, digest)
        row = by_identity.get(key)
        if row is None:
            by_identity[key] = (name, length, digest, [])
        else:
            retained, _, _, duplicates = row
            assert data == read(retained)
            duplicates.append(name)
    return sorted(row for row in by_identity.values() if row[3])

def manifest(rows, report, count):
    assert len(report) <= MEMBER_LIMIT
    assert 0 < len(rows) <= count * 5
    blob = json.dumps({"version": 1, "requests": count, "report_sha256": sha256(report).hexdigest(),
                       "members": rows}, separators=(",", ":")).encode()
    assert len(blob) <= MEMBER_LIMIT
    return blob

def pack_members(bundle, count):
    """Remove duplicate hardlinks in the original packer's temporary bundle."""
    bundle = Path(bundle).resolve()
    report = bundle / ROOT / "results.json"
    assert (bundle / ROOT / INDEX).is_file() and report.is_file()
    paths = {}
    for file in (bundle / ROOT).rglob("*"):
        assert not file.is_symlink()
        name = file.relative_to(bundle).as_posix()
        if member_family(name):
            assert file.is_file()
            paths[name] = file
    groups = ordered_groups(((name, file.stat().st_size) for name, file in paths.items()),
                            lambda name: paths[name].read_bytes())
    if not groups:
        return 0
    index = bundle / DUPLICATES
    with index.open("xb") as out:
        out.write(manifest(groups, report.read_bytes(), count))
    for _, _, _, duplicates in groups:
        for name in duplicates:
            paths[name].unlink()
    return sum(len(duplicates) for _, _, _, duplicates in groups)


FIELD = b'\n  "sdk_dependencies": ['

BLOCK_MIN = 1024

BLOCK_MAX = 512 * 1024

def source_block(data):
    field = data.find(FIELD)
    if field == -1:
        return None
    offset = field + len(FIELD) - 1
    if data[offset:offset + 2] == b"[]":
        return None
    end = data.find(b"\n  ]", offset) + 4
    assert end > offset and data[end - 1:end] == b"]"
    assert data.find(FIELD, end) == -1
    if not BLOCK_MIN <= end - offset <= BLOCK_MAX:
        return None
    return offset, data[offset:end]

SDK_BLOCK_DIRECTORY = "sdk-dependency-blocks-v1"

SDK_BLOCK_INDEX = SDK_BLOCK_DIRECTORY + "/index.json"

def source_sdk_index(report, count, entries, read):
    expected = request_digests(report)
    assert count == len(expected) and set(entries) <= expected.keys()
    frequencies = Counter()
    blocks = {}
    candidates = {}
    total_block_bytes = 0
    for name, size in sorted(entries.items()):
        assert 0 < size <= MEMBER_LIMIT
        data = read(name)
        assert len(data) == size and sha256(data).hexdigest() == expected[name]
        candidate = source_block(data)
        if candidate is None:
            continue
        offset, block = candidate
        digest = sha256(block).hexdigest()
        if digest in blocks:
            assert blocks[digest] == block
        else:
            total_block_bytes += len(block)
            assert total_block_bytes <= MEMBER_LIMIT
            assert isinstance(json.loads(block), list)
            blocks[digest] = block
        candidates[name] = [offset, size, digest]
        frequencies[digest] += 1
    retained = {digest: block for digest, block in blocks.items() if frequencies[digest] > 1}
    rows = {name: row for name, row in candidates.items() if row[2] in retained}
    body = json.dumps({
        "version": 1, "requests": count, "report_sha256": sha256(report).hexdigest(),
        "responses": rows, "blocks": {key: len(block) for key, block in retained.items()},
    }, separators=(",", ":")).encode()
    assert len(body) <= MEMBER_LIMIT
    return body, rows, retained

def pack_source_sdk_blocks(bundle, count):
    root = Path(bundle) / ROOT
    report = (root / "results.json").read_bytes()
    entries = {file.relative_to(root).as_posix(): file.stat().st_size
               for file in root.glob("requests/*/*/response.json")}
    body, rows, blocks = source_sdk_index(report, count, entries, lambda name: (root / name).read_bytes())
    if not rows:
        return
    (root / SDK_BLOCK_DIRECTORY).mkdir()
    for digest, block in blocks.items():
        (root / SDK_BLOCK_DIRECTORY / digest).write_bytes(block)
    for name, (offset, size, digest) in rows.items():
        path = root / name
        data = path.read_bytes()
        block = blocks[digest]
        assert len(data) == size and source_block(data) == (offset, block)
        # The source packer links entries. Replace the link without changing the proof.
        replacement = path.with_name("response-with-shared-sdk")
        with replacement.open("xb") as out:
            out.write(data[:offset] + data[offset + len(block):])
        replacement.replace(path)
    (root / SDK_BLOCK_INDEX).write_bytes(body)


SPAN_INDEX = "case-response-spans-v1.json"
SPAN_UNIT = 4096
SPAN_TOTAL = 16 * 1024**3


def case_spans(base, data):
    # Keep the first chunk, partial tail and any unequal chunk as plain text.
    # Never split UTF-8, compress SDK dependencies again, or use another delta.
    if not base.isascii() or not data.isascii() or b"\0" in base or b"\0" in data:
        return None
    spans = []
    unit = SPAN_UNIT
    for start in range(unit, min(len(base), len(data)) - unit + 1, unit):
        if base[start:start + unit] != data[start:start + unit]:
            continue
        if spans and spans[-1][1] == start:
            spans[-1][1] += unit
        else:
            spans.append([start, start + unit])
    if not spans:
        return None
    chunks = []
    last = 0
    for start, end in spans:
        chunks.append(data[last:start])
        last = end
    chunks.append(data[last:])
    return b"".join(chunks), spans


def merge_case_spans(base, literal, spans, size):
    assert type(size) is int and 0 < len(literal) < size <= MEMBER_LIMIT
    assert isinstance(spans, list) and 0 < len(spans) <= size // SPAN_UNIT
    last = offset = 0
    chunks = []
    for row in spans:
        assert isinstance(row, list) and len(row) == 2
        start, end = row
        assert type(start) is int and type(end) is int and last < start < end <= min(len(base), size)
        assert start % SPAN_UNIT == end % SPAN_UNIT == 0
        stop = offset + start - last
        assert stop <= len(literal)
        chunks.extend((literal[offset:stop], base[start:end]))
        last, offset = end, stop
    assert size - last == len(literal) - offset
    chunks.append(literal[offset:])
    data = b"".join(chunks)
    assert len(data) == size and case_spans(base, data) == (literal, spans)
    return data


def case_families(report, count, entries):
    expected = request_digests(report)
    assert len(expected) == count and 0 < len(entries) <= count and set(entries) <= expected.keys()
    assert all(type(size) is int and 0 < size <= MEMBER_LIMIT for size in entries.values())
    assert sum(entries.values()) <= SPAN_TOTAL
    families = {}
    for name in sorted(entries):
        case = canonical_path(name).parts[2]
        families.setdefault(case, []).append(name)
    assert all(1 <= len(names) <= 6 for names in families.values())
    return families


def case_index(report, count, rows):
    data = json.dumps({"version": 1, "requests": count, "report_sha256": sha256(report).hexdigest(),
                       "unit": SPAN_UNIT, "responses": rows}, sort_keys=True, separators=(",", ":")).encode()
    assert 0 < len(data) <= MEMBER_LIMIT
    return data


def encode_case_spans(report, count, entries, read, replace):
    rows = {}
    for names in case_families(report, count, entries).values():
        if len(names) == 1:
            continue
        root = names[0]
        base = read(root)
        assert len(base) == entries[root]
        anchor = sha256(base).hexdigest()
        for name in names[1:]:
            data = read(name)
            assert len(data) == entries[name]
            packed = case_spans(base, data)
            if not packed:
                continue
            literal, spans = packed
            assert merge_case_spans(base, literal, spans, len(data)) == data
            rows[name] = [root, anchor, len(data), sha256(data).hexdigest(), spans]
            replace(name, literal)
    assert rows
    return case_index(report, count, rows)


def pack_case_spans(bundle, count):
    root = Path(bundle) / ROOT
    report = (root / "results.json").read_bytes()
    assert 0 < len(report) <= MEMBER_LIMIT
    entries = {}
    for file in root.glob("requests/*/*/response.json"):
        assert file.is_file() and not file.is_symlink()
        entries[file.relative_to(root).as_posix()] = file.stat().st_size

    # pack() creates hardlinks. Replace the link, never truncate the original.
    def replace(name, literal):
        path = root / name
        pending = path.with_name("response-with-shared-spans")
        with pending.open("xb") as output:
            output.write(literal)
        pending.replace(path)

    body = encode_case_spans(report, count, entries, lambda name: (root / name).read_bytes(), replace)
    with (root / SPAN_INDEX).open("xb") as output:
        output.write(body)


LOG_DIRECTORY = "invocation-log-blocks-v1"

LOG_INDEX = LOG_DIRECTORY + "/index.json"

LOG_NAME = re.compile(r"invocations/[1-9][0-9]*/(argv[.]txt|request[.]json)")

LOG_BLOCK_BYTES = 1024 * 1024

LOG_FILE_BYTES = 64 * 1024

def group_invocation_logs(names, read, write, report, count):
    names = sorted(names)
    assert 0 < len(names) <= 2 * count and len(names) == len(set(names))
    blocks = {}
    block = bytearray()
    files = []
    logical_bytes = 0

    def flush():
        if not files:
            return
        digest = sha256(block).hexdigest()
        assert digest not in blocks
        blocks[digest] = {"size": len(block), "files": list(files)}
        write(f"{LOG_DIRECTORY}/{digest}", block)
        block.clear()
        files.clear()

    for name in names:
        assert LOG_NAME.fullmatch(name)
        data = read(name)
        assert 0 < len(data) <= LOG_FILE_BYTES
        logical_bytes += len(data)
        assert logical_bytes <= MEMBER_LIMIT
        if len(block) + len(data) > LOG_BLOCK_BYTES:
            flush()
        files.append([name, len(block), len(data), sha256(data).hexdigest()])
        block.extend(data)
    flush()
    index = json.dumps({
        "version": 1, "requests": count, "report_sha256": sha256(report).hexdigest(),
        "bytes": logical_bytes, "blocks": blocks,
    }, separators=(",", ":")).encode()
    assert 0 < len(index) <= MEMBER_LIMIT
    write(LOG_INDEX, index)
    return names

def pack_invocation_logs(bundle, count):
    root = Path(bundle) / ROOT
    report = (root / "results.json").read_bytes()
    assert len(request_digests(report)) == count
    files = {}
    for path in (root / "invocations").glob("*/*"):
        name = path.relative_to(root).as_posix()
        if LOG_NAME.fullmatch(name):
            assert path.is_file() and not path.is_symlink()
            assert 0 < path.stat().st_size <= LOG_FILE_BYTES
            files[name] = path
    (root / LOG_DIRECTORY).mkdir()

    def write(name, data):
        with (root / name).open("xb") as stream:
            stream.write(data)

    exact = group_invocation_logs(files, lambda name: files[name].read_bytes(), write, report, count)
    for name in exact:
        files[name].unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("bootstrap", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("count", type=int)
    args = parser.parse_args()
    pack(args.root, args.bootstrap, args.output, args.count)
