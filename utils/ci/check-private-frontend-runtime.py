"""Run unchanged original GTests through the real current frontend and Translate owners.

Only the C23 backend is the authenticated existing compiler. This focused replay
does not certify a complete new compiler, platform matrix, or publication gate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import traceback
import xml.etree.ElementTree as ET
from cpp_private_runtime_gtest import build_runtime_gtest
from extract_cpp_gtests import extract
from not_fn_registered_gtests import restore_original_gtests


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for name in ['repo', 'component-report', 'baseline', 'archive', 'private-prefix', 'output', 'build']:
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--component-revision', required=True)
    parser.add_argument('--component-report-sha256', required=True)
    args = parser.parse_args()
    root, out, build = args.repo.resolve(), args.output.resolve(), args.build.resolve()
    out.mkdir(parents=True)
    build.mkdir(parents=True)
    r = {'passed': False, 'completed': False, 'commands': [],
        'fixture_group': 'private-frontend-runtime', 'frontend_execution_timeout_seconds': 60,
        'real_current_private_entry_required': True, 'actual_current_translate_library_required': True,
        'library_stubs_used': False, 'host_compiler_artifact_rebuilt': False,
        'whole_original_7493_suite_executed': False,
        'full_compiler_or_platform_matrix_verified': False,
        'full_ci_passed': False, 'published_to_dev': False, 'goal_complete': False}

    def save():
        (out / 'results.json').write_text(json.dumps(r, separators=(',', ':')) + '\n')

    def run(argv, label, timeout=60, env=None):
        argv = list(map(str, argv))
        log = out / (label + '.log')
        log.parent.mkdir(parents=True, exist_ok=True)
        started = time.monotonic()
        with log.open('w') as stream:
            proc = subprocess.Popen(argv, cwd=root, env=env, start_new_session=True,
                stdout=stream, stderr=subprocess.STDOUT)
            try:
                code = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
                stream.write('\nDIAGNOSTIC PROCESS GROUP TIMED OUT\n')
                code = -1000
        r['commands'].append({'command': argv, 'cwd': str(root), 'log': str(log.relative_to(out)),
            'log_sha256': sha(log), 'returncode': code, 'timeout_seconds': timeout,
            'elapsed_seconds': time.monotonic() - started})
        save()
        print(label, code, flush=True)
        return code

    save()
    try:
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
        plan_path = root / 'utils/ci/cpp-private-runtime-plan.json'
        plan = json.loads(plan_path.read_text())
        assert plan['preparation_only'] is False and plan['execution_binding_required'] is True
        assert plan['member_formal_tests'] == 1357 and plan['member_generated_executions'] == 1874
        assert plan['member_execution_target'] == 'x86_64-unknown-linux-gnu'
        assert len(plan['target_abis']) == 6 and all('i686' not in target for target in plan['target_abis'])
        assert re.fullmatch('[0-9a-f]{64}', plan['historical_member_syntax6_reference_sha256'])
        assert re.fullmatch('[0-9a-f]{64}', plan['actual_variant_and_any_value_categories48252_proof_sha256'])
        r['execution_plan_sha256'] = sha(plan_path)
        r['source_sha256'] = {name: sha(root / name) for name in plan['source_paths']}
        shutil.copyfile(plan_path, out / 'execution-plan.json')
        component = json.loads(args.component_report.read_text())
        assert re.fullmatch('[0-9a-f]{40}', args.component_revision)
        assert re.fullmatch('[0-9a-f]{64}', args.component_report_sha256)
        assert sha(args.component_report) == args.component_report_sha256
        assert component['revision'] == args.component_revision and component['completed'] and component['passed'] is True and component['not_fn_private_support_complete'] is False
        assert component['all_five_bridge_units_recompiled'] is True
        assert component['focused_request_contract_passed'] is True and len(component['requests']) == 48252
        assert sum(row['expected'] == 'accept' and row['expectation_satisfied'] for row in component['requests']) == 33612
        assert sum(row['expected'] == 'reject' and row['expectation_satisfied'] for row in component['requests']) == 14640
        assert sum(row['expected'] == 'invalid' and row['expectation_satisfied'] for row in component['requests']) == 0
        archive = args.archive.resolve()
        assert archive.is_file() and sha(archive) == component['replayed_archive_sha256']
        assert sha(args.private_prefix) == plan['private_prefix_sha256']
        prefix = 'neverc/lib/Translate/Cpp/Frontend/'
        assert len(component['exact_private_input_sha256']) == 19
        for name, identity in component['exact_private_input_sha256'].items():
            assert sha(root / prefix / name) == identity
        baseline = json.loads(args.baseline.read_text())
        assert baseline['revision'] == '1617f18ead74a8fa719e3d1bd02f9c84a10de551'
        assert baseline['run_id'] == 39244936536 and baseline['artifact_id'] == 12195306550
        assert baseline['artifact_sha256'] == '9332fad0d0226257f109ae74c1655a4e35510783d1029dd2bc8bdc15bfaf5206'
        backend = Path(baseline['compiler'])
        assert sha(backend) == baseline['compiler_sha256'] == 'fc803587bb5ad6997f9921a05da06c79816f510e8cb9a3185f21cd0a8eb1ad84'
        r.update(revision=revision, component_producer_revision=component['revision'],
            component_report_sha256=sha(args.component_report),
            exact_private_input_sha256=component['exact_private_input_sha256'],
            actual_private_archive_sha256=sha(archive), frontend_build_id=component['new_build_id'],
            private_prefix_sha256=sha(args.private_prefix),
            baseline_provenance=baseline, focused_component_scope_only=True)
        sdk = root / 'neverc/lib/Translate/Cpp/SDK'
        assert sha(sdk / 'catalog.json') == plan['sdk_catalog_sha256'] == 'b4a7b597150882cd93285481cc060d2eab6949b5c8d50b7ce234579cc814bd77'
        catalog = json.loads((sdk / 'catalog.json').read_text())
        rows = catalog['headers'] + catalog['metadata']
        assert len(rows) == 687
        for row in rows:
            assert sha(sdk / row['root'] / row['path']) == row['sha256']
        r['sdk_files_verified'] = 687
        current_sdk = {p.relative_to(sdk).as_posix(): sha(p) for p in sdk.rglob('*') if p.is_file()}
        assert current_sdk == plan['sdk_input_sha256'] and len(current_sdk) == 695
        assert component['exact_sdk_input_sha256'] == current_sdk
        embedding = component['current_sdk_embedding']
        assert embedding['generated_in_actions'] and embedding['new_header_sha256'] == plan['expected_embedding_sha256']
        r['exact_sdk_input_sha256'] = current_sdk
        targets = {name: sha(root / name) for name in plan['verified_target_header_sha256']}
        assert len(targets) == 2 and targets == plan['verified_target_header_sha256']
        assert component['verified_target_header_sha256'] == targets
        r['verified_target_header_sha256'] = targets
        manifest = json.loads((root / 'utils/ci/cpp-pair-piecewise-formal-tests.json').read_text())
        selected = manifest['new'] + manifest['regression']
        assert len(selected) == manifest['expected_total'] == 124
        registered = (root / 'tests/neverc/TranslateTests.cpp').read_bytes()
        additions_path = root / plan['member_formal_additions_path']
        additions = additions_path.read_bytes()
        assert sha(additions_path) == plan['member_formal_additions_sha256']
        previous_additions_path = root / plan['not_fn_registered_previous_additions_path']
        previous_additions = previous_additions_path.read_bytes()
        assert sha(previous_additions_path) == plan['not_fn_registered_previous_additions_sha256']
        original = restore_original_gtests(registered, previous_additions)
        r['registered_product_source'] = dict(
            registered_source_sha256=hashlib.sha256(registered).hexdigest(),
            restored_original_source_sha256=hashlib.sha256(original).hexdigest(),
            original_extractor_and_7493_guard_unchanged=False,
            historical_7493_guard_preserved=True,extractor_logic_preserved=True,
            exact_current_registry_authenticated=True,
            extractor_original_sha256=plan['extractor_original_sha256'],
            extractor_control_sha256=plan['extractor_control_sha256'],
            original_registration_extracted_for_fixture_only=True,explicit_result12_replayed_once=True)
        assert hashlib.sha256(original).hexdigest()==plan['maintained_original_source_sha256']=='561cfc3547727823788ed604da300e27c41c90151d05531792bb9f566816fb8a'
        assert plan['expected_restored_gtest_count']==15927
        assert sha(root/'utils/ci/extract_cpp_gtests.py')==plan['extractor_control_sha256']=='94a9a4c1c626a1106c3480fc847d2c57e17d8bf37b3d333399919d3aa132a30a'
        generated, source_proof = extract(original, selected)
        assert source_proof['original_test_names']==plan['expected_restored_gtest_count']
        original_selected = tuple(selected)
        original_generated_sha256 = hashlib.sha256(generated).hexdigest()
        additional = plan['member_formal_cases']
        assert len(additional) == 1357 and len({c['formal_test_name'] for c in additional}) == 1357
        assert not set(original_selected) & {c['formal_test_name'] for c in additional}
        assert generated.count(b'TEST_F(') == 124 and additions.count(b'TEST_F(') == 1357
        registered_additional = ['.'.join(part.decode() for part in match) for match in
            re.findall(rb'TEST_F\(\s*(\w+)\s*,\s*(\w+)\s*\)', additions)]
        assert registered_additional == [case['formal_test_name'] for case in additional]
        generated = generated[:generated.index(b'TEST_F(')] + additions + b'\n}\n'
        selected = [c['formal_test_name'] for c in additional]
        r['explicit_result_formal_extension'] = dict(original_registered_source_names=plan['expected_restored_gtest_count'],
            original_selected_names=list(original_selected),
            original_generated_before_extension_sha256=original_generated_sha256,
            additions_sha256=sha(additions_path), additional_cases=additional,
            original_extractor_and_124_bodies_unchanged=False,extractor_logic_and_selected_bodies_unchanged=True,original124_not_executed_in_this_focused_run=True)
        first_test = generated.index(b'TEST_F(')
        prefix_bytes = generated[:first_test]
        cleanup = b'''
  void TearDown() override {
    if (const char *Directory = std::getenv("NEVERC_PRIVATE_RUNTIME_RETAIN")) {
      std::error_code Error;
      fs::create_directories(Directory, Error);
      if (!Error)
        fs::copy(tmp(), fs::path(Directory) / tmp().filename(),
                 fs::copy_options::recursive | fs::copy_options::overwrite_existing,
                 Error);
      EXPECT_FALSE(Error) << Error.message();
    }
    NeverCTest::TearDown();
  }
'''
        at = prefix_bytes.rindex(b'\n};')
        prefix_bytes = prefix_bytes[:at] + cleanup + prefix_bytes[at:]
        generated = prefix_bytes + generated[first_test:]
        path = root / 'tests/neverc/PrivateCppRuntimeReplay.cpp'
        path.write_bytes(generated)
        (out / path.name).write_bytes(generated)
        source_proof['generated_with_post_assertion_retention_sha256'] = sha(path)
        (out / 'original-test-source-proof.json').write_text(json.dumps(source_proof, separators=(',', ':')) + '\n')
        r['original_test_source_proof_sha256'] = sha(out / 'original-test-source-proof.json')
        # Reuse the exact system-library output authenticated for the original
        # actual component producer; no relocated llvm-config query or apt ABI.
        producer = build / 'component-system-libraries.log'
        producer.write_text(component['authenticated_system_libraries'])
        assert sha(producer) == component['authenticated_system_libraries_sha256']
        r['authenticated_system_libraries_sha256'] = sha(producer)

        fix = plan['fresh_c23_backend']
        assert os.environ.get('GITHUB_ACTIONS') == 'true'
        assert all(sha(root / name) == digest for name, digest in fix['source_sha256'].items())
        witness = root / fix['focused_regression']
        flags = ['-std=c23', '-fno-lto', '-fno-builtin-mimalloc']
        red = {}
        for opt in ('-O0', '-O2'):
            output = build / ('baseline-constant-if-' + opt[1:])
            assert run([backend, witness, *flags, opt, '-o', output],
                       'runtime/c23-constant-if-baseline-' + opt[1:] + '-build') == 0
            red[opt] = run([output], 'runtime/c23-constant-if-baseline-' + opt[1:])
            assert red[opt] == 1

        stage1 = build / 'stage1'
        hook = out / 'runtime/c23-stage1-archive-binding.cmake.txt'
        audit = root / 'neverc/lib/Translate/Cpp/Frontend/AuditArchive.py'
        assert audit.is_file()
        nm_file = build / 'authenticated-cpp-nm.txt'
        nm_file.write_text('/usr/bin/llvm-nm-22\n')
        hook.write_text(f"""
find_package(Threads REQUIRED)
add_library(nevercCppFrontend STATIC IMPORTED GLOBAL)
set_target_properties(nevercCppFrontend PROPERTIES
  IMPORTED_LOCATION "{archive.as_posix()}"
  NEVERC_CPP_AUDIT_PYTHON "{sys.executable}"
  NEVERC_CPP_AUDIT_SCRIPT "{audit.as_posix()}"
  NEVERC_CPP_AUDIT_HOST_ARGUMENTS "--host-nm;/usr/bin/llvm-nm-22"
  NEVERC_CPP_AUDIT_PRIVATE_ARGUMENTS ""
  NEVERC_CPP_AUDIT_NM_FILE "{nm_file.as_posix()}"
  NEVERC_CPP_AUDIT_PREFIX "{args.private_prefix.as_posix()}")
target_link_libraries(nevercCppFrontend INTERFACE Threads::Threads ${{CMAKE_DL_LIBS}} m)
""")
        config = ['cmake', '-S', root / 'llvm', '-B', stage1, '-G', 'Ninja',
            '-DCMAKE_BUILD_TYPE=Release', '-DCMAKE_C_FLAGS_RELEASE=-O1 -DNDEBUG',
            '-DCMAKE_CXX_FLAGS_RELEASE=-O1 -DNDEBUG',
            '-DCMAKE_C_COMPILER=/usr/bin/clang-22', '-DCMAKE_CXX_COMPILER=/usr/bin/clang++-22',
            '-DCMAKE_PROJECT_LLVM_INCLUDE=' + str(hook), '-DPython3_EXECUTABLE=' + sys.executable,
            '-DLLVM_ENABLE_PROJECTS=neverc', '-DLLVM_TARGETS_TO_BUILD=X86;AArch64',
            '-DLLVM_INCLUDE_TOOLS=OFF', '-DLLVM_INCLUDE_UTILS=OFF', '-DLLVM_INCLUDE_TESTS=OFF',
            '-DLLVM_INCLUDE_EXAMPLES=OFF', '-DLLVM_INCLUDE_BENCHMARKS=OFF',
            '-DNEVERC_INCLUDE_TESTS=OFF', '-DNEVERC_BUILD_TOOLS=ON',
            '-DNEVERC_ENABLE_PYTHON_PLUGINS=OFF', '-DNEVERC_BUNDLE_PYTHON_RUNTIME=OFF',
            '-DLLVM_ENABLE_ASSERTIONS=OFF', '-DLLVM_ENABLE_ZLIB=OFF', '-DLLVM_ENABLE_ZSTD=OFF',
            '-DLLVM_ENABLE_LIBXML2=OFF', '-DLLVM_ENABLE_CURL=OFF', '-DLLVM_ENABLE_TERMINFO=OFF']
        if Path('/usr/bin/ld.lld-22').is_file():
            config.append('-DCMAKE_EXE_LINKER_FLAGS=-fuse-ld=/usr/bin/ld.lld-22')
        assert run(config, 'runtime-build/configure-c23-stage1', 180) == 0
        assert run(['cmake', '--build', stage1, '--target', 'neverc', '--parallel', '4'],
                   'runtime-build/fresh-c23-stage1', 4200) == 0
        build_log = out / 'runtime-build/fresh-c23-stage1.log'
        assert 'Builtin C++ frontend: defined and undefined symbols use the private LLVM ABI' in build_log.read_text()
        fixed_backend = stage1 / 'bin/neverc'
        header = fixed_backend.open('rb').read(64)
        assert header[:6] == bytes.fromhex('7f454c460201') and header[18:20] == bytes.fromhex('3e00')
        assert run([fixed_backend, '--version'], 'runtime/c23-stage1-version') == 0
        green = {}
        for opt in ('-O0', '-O2'):
            output = build / ('fixed-constant-if-' + opt[1:])
            assert run([fixed_backend, witness, *flags, opt, '-o', output],
                       'runtime/c23-constant-if-fixed-' + opt[1:] + '-build') == 0
            green[opt] = run([output], 'runtime/c23-constant-if-fixed-' + opt[1:])
            assert green[opt] == 0
        r['host_compiler_artifact_rebuilt'] = True
        r['fresh_c23_backend'] = dict(product_revision=fix['commit'], checkout_revision=revision,
            source_sha256=fix['source_sha256'], stage1=True, backend=str(fixed_backend),
            compiler_sha256=sha(fixed_backend), compiler_elf_header=header.hex(),
            compilation_log_sha256=sha(build_log), archive_hook_sha256=sha(hook),
            private_archive_sha256=sha(archive), baseline_status=red, fixed_status=green)
        save()
        driver, tests, owner = build_runtime_gtest(root, build, out, fixed_backend, archive,
            producer.read_text(), path, args.private_prefix, run)
        r['actual_cmake_owners'] = owner
        for label, binary in [('driver', driver), ('gtest', tests)]:
            header = binary.open('rb').read(64)
            assert header[:6] == b'\x7fELF\x02\x01' and header[18:20] == b'\x3e\x00'
            r[label + '_elf'] = {'path': str(binary), 'sha256': sha(binary),
                'bytes': binary.stat().st_size, 'first_64_bytes_hex': header.hex()}
        assert run([driver, '__neverc_cpp_frontend', '--version'], 'runtime/actual-entry-version') == 0
        assert (out / 'runtime/actual-entry-version.log').read_text().strip() == (
            'neverc-cpp-frontend 20.1.8 protocol 1 ' + component['new_build_id'])
        assert run([tests, '--gtest_list_tests'], 'runtime/registered-tests') == 0
        found, suite = [], None
        for line in (out / 'runtime/registered-tests.log').read_text().splitlines():
            if line and not line.startswith(' ') and line.endswith('.'):
                suite = line.strip()
            elif suite and line.startswith('  '):
                found.append(suite + line.strip().split()[0])
        assert set(found) == set(selected) and len(found) == 1357
        xml = out / 'gtest.xml'
        environment = dict(os.environ, NEVERC_PRIVATE_RUNTIME_RETAIN=str(build / 'retained-programs'))
        code = run([tests, '--gtest_filter=*', '--gtest_output=xml:' + str(xml)],
                   'runtime/original-gtests', 2400, environment)
        r['actual_gtest_returncode'] = code
        assert xml.is_file(), 'Real GoogleTest XML missing; no synthetic fallback is permitted'
        tree = ET.parse(xml).getroot()
        cases = tree.findall('.//testcase')
        names = [case.attrib['classname'] + '.' + case.attrib['name'] for case in cases]
        assert len(cases) == 1357 and set(names) == set(selected)
        failed = [name for name, case in zip(names, cases) if case.find('failure') is not None]
        skipped = [name for name, case in zip(names, cases) if case.find('skipped') is not None]
        r.update(formal_xml_sha256=sha(xml), actual_formal_tests=len(cases),
                 actual_formal_failed=failed, actual_formal_skipped=skipped)
        invocations = out / 'invocations'
        assert invocations.is_dir()
        r['actual_invocation_inventory'] = [{'path': str(path.relative_to(out)), 'sha256': sha(path),
            'bytes': path.stat().st_size} for path in sorted(invocations.rglob('*')) if path.is_file()]
        requests = sorted((invocations / 'frontend').glob('*/request.json'))
        assert len(requests) == 1357
        r['actual_frontend_request_count'] = len(requests)
        for request in requests:
            response = json.loads(request.with_name('response.json').read_text())
            assert response['frontend']['build'] == component['new_build_id']
            assert int(request.with_name('returncode.txt').read_text()) in [0, 1]
        retained = build / 'retained-programs'
        assert retained.is_dir()
        r['retained_original_products'] = [{'path': str(path.relative_to(retained)),
            'sha256': sha(path), 'bytes': path.stat().st_size,
            'first_64_bytes_hex': path.open('rb').read(64).hex()}
            for path in sorted(retained.rglob('*')) if path.is_file()]
        assert sha(archive) == r['actual_private_archive_sha256'] and sha(backend) == baseline['compiler_sha256']
        assert sha(fixed_backend) == r['fresh_c23_backend']['compiler_sha256']
        not_fn_products = []
        for case in additional:
            for optimization in ['-O0', '-O2']:
                # Keep the historical GoogleTest body and its executable stem.
                executable = {'reject-exception-throwing-initializer': 'scalar-initializer-unwind', 'reject-vector-source-allocator-reverse-range': 'source-allocator-reverse-range'}.get(case['name'], case['name'])
                matches = list(retained.rglob(executable + optimization))
                assert len(matches) <= 1
                if matches:
                    product = matches[0]
                    with product.open('rb') as stream:
                        header = stream.read(64)
                    not_fn_products.append(dict(name=case['name'], optimization=optimization,
                        path=str(product.relative_to(retained)), bytes=product.stat().st_size,
                        sha256=sha(product), first_64_bytes_hex=header.hex()))
        r['actual_explicit_result_generated_products'] = not_fn_products
        if not failed and not skipped and code == 0:
            assert len(not_fn_products) == 1874
            for product in not_fn_products:
                header = bytes.fromhex(product['first_64_bytes_hex'])
                assert product['bytes'] > 64 and len(header) == 64
                assert header[:6] == b'\x7fELF\x02\x01' and header[18:20] == b'\x3e\x00'
        r.update(completed=True, passed=code == 0 and not failed and not skipped,
            actual_component_formal_tests_passed=code == 0 and not failed and not skipped)
        save()
        return 0 if r['passed'] else 1
    except BaseException:
        r['failure'] = traceback.format_exc()
        save()
        raise


if __name__ == '__main__':
    raise SystemExit(main())
