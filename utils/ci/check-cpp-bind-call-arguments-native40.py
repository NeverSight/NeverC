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
    assert re.fullmatch('[0-9a-f]{64}', plan['actual_focused_allocator_deque_array_source_proof_sha256'])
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
    assert nonzero_exits == {'sdk-r19-native-reject-deque-optional-counted-text-empty-emplace': ('2c096d5eb11cf2e49cc6f036881c5aa43ca2741a1b985472118d35519c9fa132', 1), 'sdk-r19-native-reject-deque-optional-counted-unique-empty-emplace': ('7bc14fffef2275ee2a1fc8ca8a18f97c1d61ca47b8e9a26d3151e8ba3f6fbaa7', 1), 'sdk-r19-native-reject-deque-emplaced-front-optional-empty': ('0c48c51632906ed979639ab16b74f175bf1d6fb75f0e809a19072adc98bb41aa', 1), 'sdk-r19-native-reject-deque-emplaced-back-optional-empty': ('4bb34fde3ca9e04462e30075ed6e4f01700a158f4fb005957df3e88b1af9af3e', 1), 'sdk-r19-native-reject-guard-companion-header-array': ('d46247ef6234ccccd449d6be1029b7bbc77a74b91c1ce65ffe695ff76a7fa679', 51), 'sdk-r19-native-reject-guard-companion-later-array': ('3a23abcd164265566fc1b6b8c3ee5cfb0fb232163fe08c710eeb18bfe803208b', 51), 'sdk-r19-native-reject-guard-companion-branch-array': ('c856356f6ef62a97953bce8f031af65ebf7289f6056c9dc2a89fc8f60f224b69', 51), 'sdk-r19-native-reject-guard-companion-for-switch-array': ('24b98862fdf99a42e5357236cdc049f052cc4358283eea21cef05d910ae6c767', 51), 'sdk-r19-native-reject-vector-state-steps-declared-negative-literal': ('539585b5b709305ae01844e3b97e17482c7a3d67d7fddab7bb346d9aa865d422', 2)}
    hosted = {'sdk-r19-native-reject-vector-state-steps-declared-negative-literal': '539585b5b709305ae01844e3b97e17482c7a3d67d7fddab7bb346d9aa865d422', 'sdk-r19-native-vector-signed-state-store': '165cdd863b8a29cacbc129df52736d248591abcf35415b96cf80660bb5a3b3a0', 'sdk-r19-native-vector-signed-state-increment-negative': '25e7ab2c001d4f4aea752e79e5b3451c1cb906e3a8072192108af85bcf3fc860', 'sdk-r19-native-vector-signed-state-subtract-negative': '0f58df47c5653d70b38e354b54eff78c6d7659289581b4a831a378e28c3db094', 'sdk-r19-native-vector-signed-state-positive': 'e15b9d7a037edb6ea4cb35777605056722b1bcced7e2efae937ccaabf194c2f1', 'sdk-r19-native-vector-signed-state-grouped': 'dc28997741ec67fbf8e036057d479be3aaebc452b873f8e052be1922709ac4f0', 'sdk-r19-native-vector-signed-state-zero': 'e61e6e89e25fc24601e8793d5fd8d45a0eaf605497bfeb8a53cbed879501cacb', 'sdk-r19-native-vector-signed-state-ordered': 'bf761b5a9e55013021fb907e585f9f2bd153156febd3f6a8bf937e51c68e2948', 'sdk-r19-native-vector-signed-state-limit': '9521b1c0b750836a512131547aa4ce5db2743ff35cb1d3205706c5da2fdb0f69', 'sdk-r19-native-vector-signed-state-other-limit': '0b7a8c78bf3916b4bf8582ce54c9795dd27f1b475458144e27cbc171c2635a79', 'sdk-r19-native-vector-signed-state-restore': 'f19bb8cef899bd418d776bca8d0e1b146a1f6e4a97f9155a277d79ddb8cea6b8', 'sdk-r19-native-vector-signed-state-seed': 'af23746e3e950c4e157d98b51e861938e57115e7084c75bda3243b9d690dfb3b', 'sdk-r19-native-vector-signed-state-seed-interleaved': 'fc2eb48a8a6272070c4fe0e3675a149e3a2511650af49e31237c175c35f33b8f'}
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
