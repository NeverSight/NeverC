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
    assert len(plan['cases'])==19 and plan['required_native_programs']==38
    assert plan['fixture_group']=='bind-call-arguments-native40' and plan['preparation_only'] is False
    assert plan['execution_binding_required'] is True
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
    hosted = {'sdk-r19-native-vector-copy-implicit-construct-default-record': '955c3f95e45abfc51c11edea83bab60e5c80f66b748ad54393ac2810811bb5c8', 'sdk-r19-native-vector-copy-implicit-construct-destroy-only': '33e0b29b1d190d160beea9437f4143ba7ca2857598851a4dedc02073f142bdd8', 'sdk-r19-native-vector-fancy-destroy-copy-default-record': 'c2e6401b1281d102896a2274da9aedb25e29ccdd15fb751332dea41a78472eea', 'sdk-r19-native-vector-fancy-destroy-copy-destroy-only': 'ba4ae42da076b9a314fbb02cef542746ef4a2ea6dd2c9cac989c90e53345786e', 'sdk-r19-native-vector-fancy-destroy-hook-clear': '24942097ffab650989b6b3b9c1fa0f93384fc6a6ce66d1d481abf517c11ad069', 'sdk-r19-native-vector-fancy-destroy-hook-propagating-move': 'c168ebceb956524beef7ce0bcafc04cd01b964a65b554a5ce1bf40402dedc9a8', 'sdk-r19-native-vector-fancy-destroy-record-propagating-move': 'd1f80b865ff5c13c6a09ad411ba551ba0359c4bd515727f7f384bee38ca29afa', 'sdk-r19-native-vector-fancy-destroy-unequal-move-destroy-only': '9e8c834b12fa64a77c3e317507942b522426c1bfb16a9a12c56371e697fa302d', 'sdk-r19-native-vector-fancy-implicit-copy-and-default-construct': '41d4e0f328c344c11aa7d8527a13d3ed3ee10e04fa0ed5b46b9421aea2caf447', 'sdk-r19-native-vector-fancy-record-copy-construct-hooks': 'a78758fc94f3006751ed1bf4ee62230b2e939f609a643a07de495a79d88e5d3c', 'sdk-r19-native-vector-fancy-record-implicit-copy-and-default-construct': '4114860e3a868bb1a9553e3519ff90fd337877c3cb19a171ae6897122267d7c6', 'sdk-r19-native-vector-fancy-throwing-copy-hooks-reuse': '517872a2951e014561e40ac87e3d3bfc485fc29f2f32659522ea8e1687c0832e', 'sdk-r19-native-vector-fancy-throwing-count-fill-hooks': 'ebc7686ed365ace5640549f39ba13671a081cdb925ea1e7c65c8eb78cf83e8c1', 'sdk-r19-native-vector-fancy-throwing-move-hooks-grow': 'f570c9fd0f54d1773a008024c7a3577b9e409d08dccdb9de05f84604a9f971c8', 'sdk-r19-native-vector-unequal-move-hooks-fallback': 'c7455152a62f8178b7adbdbf9fbafbe0c11fef3ee169fae03438146f22a063b6', 'sdk-r19-native-vector-unequal-move-hooks-grow': 'ee1096c96a0d44ae13479b37fd21f0f03aa418c8c91cd62d7a3fa89930558ffa', 'sdk-r19-native-vector-unequal-move-hooks-reuse': 'aaccf8abdab5af2a08efddfd8e0c74f282c09a1e4f6ca917f64e539cf8dcf1a9', 'sdk-r19-native-vector-unequal-move-implicit-construct-default-record': '3f2b93d3ce0313778d52b13cf0d4f2bafeb985cb4f0929fe56401db9dfcbd8a0', 'sdk-r19-native-vector-unequal-move-implicit-construct-destroy-only': '754d5fb5b74472205c37e078eb37572e78a87d7a9f80b0f294554c674c904b85'}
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
    report['passed']=len(report['cases'])==19 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
