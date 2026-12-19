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
    assert len(plan['cases'])==130 and plan['required_native_programs']==260 and plan['required_commands']==521
    assert plan['fixture_group']=='bind-call-arguments-native40' and plan['preparation_only'] is False
    assert plan['execution_binding_required'] is True
    assert re.fullmatch('[0-9a-f]{64}', plan['actual_focused_relocation_node_source_proof_sha256'])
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
    hosted = {'sdk-r19-native-reject-vector-source-allocator-copy-relocation-hook': '75a37d43cc7bd8dfd1c5960bc8defbf39ff3ce4fce4fa74fbc239ba928093972', 'sdk-r19-native-vector-rebind-copy-hook-max-size-aliased-fill': '017722a6b0d9704470ff4f0bdf9c975c667c82fa3844f6c32f3659705e37d5aa', 'sdk-r19-native-vector-const-copy-hook-allocation-unwind': 'f4ffdae5b2cd705ffa6bab3e9b514c800cb834f7fcdf2d43b44e6298f1927705', 'sdk-r19-native-vector-const-copy-hook-rollback-reserve-first': '6ffc2573a35162c12ce2f5a638de3485a82c46a51f1c4e1973e143768889ae5f', 'sdk-r19-native-vector-const-copy-hook-rollback-reserve-prefix': '08110fa6f2f9d9c8e58fc0307b7de3f4f9801d63c3dd8411a6eac8ef5959f82f', 'sdk-r19-native-vector-const-copy-hook-rollback-append-tail': 'c7b77733fe41dc67f01e6b1a1a78de4d90fa9391fc1fa471c66da0d120896f0e', 'sdk-r19-native-vector-const-copy-hook-rollback-append-before-prefix': 'a1c8ba710127acbdb279e360ff299bc3ba6a1b93466824cbd94ada4c356c2c0a', 'sdk-r19-native-vector-const-copy-hook-rollback-append-prefix': '77e6e2a1f1813333bffcd4a30308a5fbb15c27436471098e2098afbd16b0d2c2', 'sdk-r19-native-vector-const-copy-hook-rollback-resize-tail': '7d84fca3a796098096f7b12ac05d0014f8fddcdb10e6503f52be27da085f964b', 'sdk-r19-native-vector-const-copy-hook-rollback-resize-before-prefix': '5f723350535d413642cbd23ef43436b12a2327a2f41e9cfde8e0c46624a61580', 'sdk-r19-native-vector-const-copy-hook-rollback-resize-prefix': '1f2a3a4e06a1fe76c71e58a436410c57658e68fa7cbeb76e988014ec0a24f53c', 'sdk-r19-native-reject-vector-source-allocator-reserve-over-max-size': '9e30746260cf46ecd2b5bd72e8a0415e3cdc62e4f2134bcb2fecabc89063443f', 'sdk-r19-native-vector-literal-limit-reserve-zero': '715542a79ee48a4185084426a697ee427a6fbec296009d0964b31cde509b7729', 'sdk-r19-native-vector-literal-limit-reserve-spare-limit': '66dfef90d63e184378a915494f4f234b2e4f217ef9501457f177d3b8a665a875', 'sdk-r19-native-vector-literal-limit-reserve-full': '58a7435075c1d418e592ff8166f1d716ac89826a0760fc846177ed007ed68a14', 'sdk-r19-native-vector-literal-limit-reserve-cleanup': '4a548803f41904e4b2bed6e32b22ba14a2566e9eda07010f8966887bcc9b6fdc', 'sdk-r19-native-vector-literal-limit-reserve-rethrow': '43d23ee455aedebb59036bb639463765d4ba29fa4c64c253b201ff39b37ae530', 'sdk-r19-native-vector-literal-limit-resize-zero': '8134c20656eee4dd46a92b83c4175bebf02e1e3b86525f215cd739f91d522e28', 'sdk-r19-native-vector-literal-limit-resize-spare-limit': 'ea052dfcfcd7fdc92ac81c1bad2bf51e86e5ab74c51e4dc804f92dfcf0fc5820', 'sdk-r19-native-vector-literal-limit-resize-full': 'e4ca29024ede3d233067310ae00d0cbb42bc01a53e527527223d24aa01b25e42', 'sdk-r19-native-vector-literal-limit-resize-cleanup': '87bffe9f6adca455ff5fbab4b979d82c02299b0966ef2eb0f999cb25193c7bc8', 'sdk-r19-native-vector-literal-limit-resize-rethrow': 'f546a93d23700ab65862d5d42c1fbb77aab09b15ef4c811e24b3fee6f7767a25', 'sdk-r19-native-vector-literal-limit-fill-zero': '516aff84091d276b5b946380a1fb1076dfb1934db85f719c77c0783c9e825240', 'sdk-r19-native-vector-literal-limit-fill-spare-limit': 'a1d803c7c2bf14e579d857570dde1b197ff3f9b2d158e8da5e58593a9c6b0f86', 'sdk-r19-native-vector-literal-limit-fill-full': '868a27447c22d22e4a3d7e4ab1c78524feb55e16fc8856ff4453ec49073d2997', 'sdk-r19-native-vector-literal-limit-fill-cleanup': 'cae0426814284daf9ee83aea80768c345a4ca911c8b9b9b37ceff00b28aa9dc7', 'sdk-r19-native-vector-literal-limit-fill-rethrow': '0cf3aa71a3309da60acdd4e0316e49bac96046046bd0b713929a43efa19897e1', 'sdk-r19-native-vector-literal-limit-fill-aliased': 'e184bcd3247bf99797b18a1020613e2ff21949aead1b6434da421b2aaf200a88', 'sdk-r19-native-vector-literal-limit-push-zero': '57fb37862881ecb1c29c88ed0be5235f734254439971070124e5824150de0308', 'sdk-r19-native-vector-literal-limit-push-one': '8676f97eceea885b6416e55157edc4de8907aba5ce3d9e07e72633375beb3cf5', 'sdk-r19-native-vector-literal-limit-push-two': '2a993644cd67686dd96a865906c242581e02db1316050230fbe4e0eece572bf9', 'sdk-r19-native-vector-literal-limit-push-cleanup': '35d25f81fe373704720717b328029dc1f974ae5e0c4cf4a483e1d857b68c8d00', 'sdk-r19-native-vector-literal-limit-push-aliased': 'ae3dddab6314f87386522175ad065bc24f6b28ed9cb4940ee3e0531d460d218c', 'sdk-r19-native-vector-literal-limit-push-aliased-cleanup': '8729356e7359c62ec6c1c19c057c72bdad9d88dda5774e31078348d4edd95a9d', 'sdk-r19-native-vector-literal-limit-push-rethrow': '65acd4dddf181b75d2ede038b23e8b456ede6959e9a61b15eeee16cedee5d000'}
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
    report['passed']=len(report['cases'])==130 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
