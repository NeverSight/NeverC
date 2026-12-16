"""Native reference semantics only; no private frontend or generated program."""
from pathlib import Path
import argparse, hashlib, json, os, platform, subprocess, traceback, re
parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
root=args.repo.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
report={'passed':False,'completed':False,'native_only':True,'reference_native_only':True,
        'private_frontend_requests':0,'generated_programs':0,'formal_xml':0,
        'private_support_complete':False,'published_to_dev':False,'goal_complete':False,
        'commands':[],'cases':[]}
def save():(out/'results.json').write_text(json.dumps(report,indent=2)+chr(10))
def run(command,label):
    command=list(map(str,command));log=out/(label+'.log');log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('w') as stream:
        try:code=subprocess.run(command,cwd=root,stdout=stream,stderr=subprocess.STDOUT,timeout=60).returncode
        except subprocess.TimeoutExpired:
            stream.write('NATIVE COMMAND TIMED OUT'+chr(10));code=-1000
    report['commands'].append(dict(command=command,returncode=code,timeout_seconds=60,
        log=str(log.relative_to(out)),log_sha256=sha(log)))
    save();return code
try:
    assert os.environ.get('GITHUB_ACTIONS') == 'true'
    assert platform.system()=='Linux' and platform.machine()=='x86_64'
    report['revision']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    files=['utils/ci/check-cpp-bind-call-arguments-native40.py','utils/ci/cpp-bind-call-arguments-native40-plan.json','.github/workflows/diagnose-cpp-template-source.yml']
    report['source_sha256']={name:sha(root/name) for name in files}
    sdk=root/'neverc/lib/Translate/Cpp/SDK';catalog=json.loads((sdk/'catalog.json').read_text())
    report['sdk_catalog_sha256']=sha(sdk/'catalog.json')
    assert report['sdk_catalog_sha256']=='b4a7b597150882cd93285481cc060d2eab6949b5c8d50b7ce234579cc814bd77'
    headers=catalog['headers']+catalog['metadata'];assert len(headers)==687
    for row in headers:assert sha(sdk/row['root']/row['path'])==row['sha256']
    report['sdk_files_verified']=687
    clangxx=Path('/usr/bin/clang++-20')
    assert run([clangxx,'--version'],'clang-version')==0
    assert 'clang version 20.1.8' in (out/'clang-version.log').read_text()
    report['compiler_sha256']=sha(clangxx)
    flags = [clangxx, '--no-default-config', '-std=c++17', '-stdlib=libc++',
             '-nostdinc++', '-resource-dir', sdk / 'resource',
             '-isystem', sdk / 'libcxx', '-fno-fast-math', '-ffp-contract=off',
             '-D_LIBCPP_REMOVE_TRANSITIVE_INCLUDES', '-D_NEVERC_CPP_CORE_V2_SDK',
             '-D_LIBCPP___ITERATOR_ISTREAM_ITERATOR_H', '-D_LIBCPP___ITERATOR_ISTREAMBUF_ITERATOR_H',
             '-D_LIBCPP___ITERATOR_OSTREAM_ITERATOR_H', '-D_LIBCPP___ITERATOR_OSTREAMBUF_ITERATOR_H',
             '-D_LIBCPP_DISABLE_VISIBILITY_ANNOTATIONS']
    report['native_flags']=list(map(str,flags))
    plan=json.loads((root/'utils/ci/cpp-bind-call-arguments-native40-plan.json').read_text());report['plan']=plan
    assert plan['sdk_catalog_sha256']==report['sdk_catalog_sha256']
    assert len(plan['sdk_input_sha256'])==695
    for name,identity in plan['sdk_input_sha256'].items():assert sha(sdk/name)==identity
    report['exact_sdk_input_sha256']=plan['sdk_input_sha256']
    report['sdk_inputs_verified']=695
    assert len(plan['cases'])==33 and plan['required_native_programs']==66 and plan['required_commands']==133
    assert plan['fixture_group']=='bind-call-arguments-native40' and plan['preparation_only'] is False
    assert plan['execution_binding_required'] is True
    assert re.fullmatch('[0-9a-f]{64}', plan['actual_focused_linked_node_and_record_source_proof_sha256'])
    assert re.fullmatch('[0-9a-f]{40}', plan['source_repair_commit'])
    assert plan['clean_source_basis']==plan['source_repair_commit']
    if plan.get('source_syntax_validation_pending', False):
        assert plan['post_merge_validation'] is True
        assert plan['actual_current_sdk_baseline750_report_sha256'] is None
        assert plan['actual_current_sdk_baseline750_proof_sha256'] is None
    else:
        for field in ['actual_current_sdk_baseline750_report_sha256', 'actual_current_sdk_baseline750_proof_sha256']:
            assert re.fullmatch('[0-9a-f]{64}', plan[field])
    nonzero_exits = {case['name']: (case['source_sha256'], case['expected_exit_code'])
                     for case in plan['cases'] if 'expected_exit_code' in case}
    assert nonzero_exits == {}
    hosted = {'sdk-r19-native-vector-fancy-fill-explicit-destroy-clear-once': '587c3a0e5df25a4dcea67812dd14919c4c760ce58aa1c76aa471099a7d6a4894', 'sdk-r19-native-vector-fancy-fill-explicit-destroy-prefix-before-caller': '1c93bf4aa674ddb33b027d97194b3ae16636d7ad894455d3776f1cbcfb39f7ca', 'sdk-r19-native-vector-empty-array-optional-fancy-copy-unwind': 'bc55dc43575d595573f20b4f25f915b8538937b4402d7dd0abbceb74a3da1dc3', 'sdk-r19-native-vector-dense-record-array-optional-fancy-copy-unwind': 'd7e6deaef0cac11d75ce50bf6f3562e79b07f1d33b0e43bcce44d4bdbd7ad4e6', 'sdk-r19-native-vector-empty-array-optional-fancy-copy-unwind-through-optional-arrow': '24a3c98feaaf5530fd2e02a845178295a06646d2b7a2b3e35a963ec4b2d39314', 'sdk-r19-native-vector-fancy-dual-count-allocator-prefix-unwind': '710c6dfddc11058fbcc960bdc374d362025bbfb026a3c81d4c36366876af6e38', 'sdk-r19-native-vector-fancy-dual-count-allocator-clear-and-pop': 'f9d8a4c7fbf5bb0064d1ecd8ce7be8f3ca4443ccc9335adb758550259b9a6041', 'sdk-r19-native-vector-optional-record-array-fixed-enum-field-and-allocator-unwind': '1bf533c8bff2727f90edf0a32c363c39e0448d57e1a4c9ea91550b0951a68366', 'sdk-r19-native-vector-optional-record-pointer-array-allocator-unwind': 'fe7cb25f91350248f04ccfec9c71d2672f71cee21f9097b2bf57a2c528d9c901'}
    assert {row['name']: row['source_sha256'] for row in plan['cases'] if row['name'] in hosted} == hosted
    report['hosted_cstdlib_reference'] = dict(flag='-U_NEVERC_CPP_CORE_V2_SDK', cases=hosted)
    for case in plan['cases']:
        expected_exit = case.get('expected_exit_code', 0)
        assert type(expected_exit) is int and 0 <= expected_exit <= 255
        folder=out/case['name'];folder.mkdir();source=folder/'input.cpp'
        source.write_text(case['source']);assert sha(source)==case['source_sha256']
        case_flags = flags + (['-U_NEVERC_CPP_CORE_V2_SDK'] if case['name'] in hosted else [])
        modes=[]
        for mode in ['-O0','-O2']:
            program=folder/('native'+mode)
            built=run(case_flags+[mode,source,'-o',program],case['name']+'/'+mode+'-build')
            executed=run([program],case['name']+'/'+mode+'-run') if built==0 else None
            record=dict(mode=mode,build_returncode=built,run_returncode=executed,passed=built==0 and executed==expected_exit)
            if built==0:
                data=program.read_bytes();assert data[:6]==b'\x7fELF\x02\x01' and data[18:20]==b'\x3e\x00'
                record.update(binary_sha256=sha(program),binary_bytes=len(data),elf_header_hex=data[:64].hex())
            modes.append(record)
        report['cases'].append(dict(name=case['name'],source_sha256=sha(source),modes=modes))
        save()
    report['completed']=True
    report['passed']=len(report['cases'])==33 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
