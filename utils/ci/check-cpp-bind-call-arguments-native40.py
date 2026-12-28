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
    assert len(plan['cases'])==45 and plan['required_native_programs']==90 and plan['required_commands']==181
    assert plan['fixture_group']=='bind-call-arguments-native40' and plan['preparation_only'] is False
    assert plan['execution_binding_required'] is True
    assert re.fullmatch('[0-9a-f]{64}', plan['actual_focused_scaled_deque_guards_source_proof_sha256'])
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
    assert nonzero_exits == {'sdk-r19-native-reject-deque-emplaced-front-array-default': ('384bae5f5a3e09b12033e862b7779dc1e67c784c1ef9d400d4cc23e5820c78c2', 1), 'sdk-r19-native-reject-deque-emplaced-back-array-default': ('960504d1d51bdc37c2c3b3dde45cb8d5bc930cc6bcf96b838b2852067487d3af', 1), 'sdk-r19-native-reject-guard-companion-header-multi': ('8f28bbea77c9beef3c5839e2272d0d47b10764c8a392a8d79bc1e7f8792ff6ba', 51), 'sdk-r19-native-reject-guard-companion-later-multi': ('dcc41091097650d38d3c9b50b1fb8d7f9a43afd85a744193d72f866beb8a633f', 51), 'sdk-r19-native-reject-guard-companion-branch-multi': ('761b116de0a962a3a88006b058d488fba467bc1537f3f45d5609674317633b93', 51), 'sdk-r19-native-reject-vector-state-steps-implicit-multiply': ('5d72b2495dd7a6c5e749eb5569ca27c2050eef5157973e01b58fd3d2650e3c69', 2), 'sdk-r19-native-reject-vector-state-steps-declared-divide': ('1e351bd3f3f2db728cf45773c656876959c327d138b0a7b31459d55ab4a1c7fc', 2)}
    hosted = {'sdk-r19-native-reject-vector-state-steps-implicit-multiply': '5d72b2495dd7a6c5e749eb5569ca27c2050eef5157973e01b58fd3d2650e3c69', 'sdk-r19-native-reject-vector-state-steps-declared-divide': '1e351bd3f3f2db728cf45773c656876959c327d138b0a7b31459d55ab4a1c7fc', 'sdk-r19-native-vector-scale-state-signed': '4dd06d91d5c14e672f6d10253254394282b7067a176370e2e6d7500842eb14df', 'sdk-r19-native-vector-scale-state-negative': '103f2d68aa27b0ddc81b59fcad4630522962e16cc0724caffbc4604d22c6bc65', 'sdk-r19-native-vector-scale-state-divide': 'c612224cd19647724cd0e42ccadded841e108ce3410b84da96b394f8fff27f51', 'sdk-r19-native-vector-scale-state-negative-dividend': 'e22ae6c62a96adc95ed3bb4c6b45603e733dc2a27b2c5ac6ed8a6730c1a1151c', 'sdk-r19-native-vector-scale-state-twice-negative': '0e9a3c0990ac51b1450fe023efe75bd8284218a002533e32fb444a5bc81ff136', 'sdk-r19-native-vector-scale-state-zero': '064750da4781df81c051336c48d24711587dbf2d0e73c956da364c4f192fe7bf', 'sdk-r19-native-vector-scale-state-interleaved': '17c6def741aab2ee230dce3b9032f6a3d2a9fc2b6ba41e209a0cdb946ced5f0c', 'sdk-r19-native-vector-scale-state-grouped': 'af9af8ab0556a440df0a4614c7950fa8b99c94dca4282e427e00253c23af15f9', 'sdk-r19-native-vector-scale-state-seed': 'a273893aec61548b5c3ff2be6dc22985850e0076729326126bff646faf342358', 'sdk-r19-native-vector-scale-state-limit': '0eb61f2154938bbc6719fddc3ec78645b9caee65a898a858a131c5a81c40c015', 'sdk-r19-native-vector-scale-state-min': 'f0b9a5388df39b74c9d1cf8d2bf38035b995476a5a28c81e19ca4c365076ad6b', 'sdk-r19-native-vector-scale-state-chain': '95633db3eb33b357c35c7c117e11f55a0ab8d7995c2145846e5056b144239e64'}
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
    report['passed']=len(report['cases'])==45 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
