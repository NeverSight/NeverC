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
    assert len(plan['cases'])==16 and plan['required_native_programs']==32 and plan['required_commands']==65
    assert plan['fixture_group']=='bind-call-arguments-native40' and plan['preparation_only'] is False
    assert plan['execution_binding_required'] is True
    assert re.fullmatch('[0-9a-f]{64}', plan['actual_focused_growth_nested_owners_source_proof_sha256'])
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
    hosted = {'sdk-r19-native-vector-source-reserve-small-mask-once': '99e0b47fb8142424cd88725049e5018cc60eb10a2cf95749f17dabf8bfd41adb', 'sdk-r19-native-vector-source-reserve-count-choice-no-op': 'b60ed00962fd8e5d44e3e9ad2e743324a5fb507e0957486a2e6cba632e4f6571', 'sdk-r19-native-vector-source-resize-exact-remainder': 'd302acbca199f7f5755f3a515d58b5748f798362f121a3401801d53ee11b79ff', 'sdk-r19-native-vector-source-resize-two-checked-arms': 'bff70b59a915e60d2863b20fca3656823e85fc62cc3432c2a21d38b13eb7b0b1', 'sdk-r19-native-vector-reserve-bounded-relocation-rollback': '90407b85db0ea42c3d98e47d633391c4312d6ccb990479cb89d85b3b377dbe4a', 'sdk-r19-native-vector-reserve-offset-rolls-back-prefix': '181b6abad63cfcf9e9d0398bf842ce716b197114a96af3b6fc25f28103b71a6a', 'sdk-r19-native-vector-resize-checked-fill-alias-rollback': '3caa17990c45ffa031173e4f8b188e6265f36753c2a87d839afc986c5d092468', 'sdk-r19-native-vector-resize-bounded-default-relocation-rollback': '2985adea8b24e6295173430b860ce7e26d5da6bb2fa58a1bdcd68ccbc1f5137d', 'sdk-r19-native-reject-vector-conditional-heap-owner-nested-alternative': '5f1b4b8d8d9df5c3dd214dc5c4b3fa5847eb41c08e3ac58ddd19d825a17e47dd', 'sdk-r19-native-vector-nested-choice-right-arm-failure': 'a33b3e6903d3364a72753e7563ed66109265bb88a9b4f25a4f3f6707c8e2e345', 'sdk-r19-native-vector-nested-choice-left-arm-failure': 'b8c5df20a1c63142b63f0bf2a1421b94dc3c37d9da1ec7e7ac34e6e34923cb19', 'sdk-r19-native-vector-nested-choice-unselected-branches': '3ff6daa733dd0f1bec52816b4c1e04371911434c3667bc379bb4092e7c720cd4'}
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
    report['passed']=len(report['cases'])==16 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
