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
    assert len(plan['cases'])==80 and plan['required_native_programs']==160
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
    hosted = {'sdk-r19-native-vector-source-allocator': 'b87bce900e6d5c303de8f5cc09637c4d78927986a05485d79439a25fb7ed4726', 'sdk-r19-native-vector-source-allocator-copy-move': 'a5fbb67634f518be5f330c746ac722cabcd4a8d9d7c4bd6e392fcb0e73ba3227', 'sdk-r19-native-vector-source-allocator-resize': '1871b1667263096c3b94ff7ec0ebca460b91aab3a0623c73d812d0bb3c7cf436', 'sdk-r19-native-vector-source-allocator-assignment': '80c7df152ab37fae57f6b8877d4cf944025162ff83b6baf5720f26e4f8169f6a', 'sdk-r19-native-vector-source-allocator-compare-move': '62d240d7d5b965fb23013a313b72905edcd2d0810f0d17e4bcff321824ff4dd3', 'sdk-r19-native-vector-source-allocator-propagating-copy': '9daee698af69147fe3e23221091ea4a0f07fed036efe5271cd3f474b0f12ba99', 'sdk-r19-native-vector-source-allocator-trivial-record': '9e77d27c7ba9f51d914fa6019a00c89d89bed54779eb8487c16f729b76d53775', 'sdk-r19-native-vector-source-allocator-count-construction': 'f1c0582abd7fac4b7f56825c9c8c87b0fcda8cb12ac33a83e30a5a3429e4ca9c', 'sdk-r19-native-vector-source-allocator-scalar-count': '98db2b713cb7d548b3bd13267ee0d2786b2da9895d560a0e10ec7bd74f56f26b', 'sdk-r19-native-vector-source-allocator-record-assignment': '82a81a93ba70fc2ab82fa6bc42c9dd397dac4ef699bd54380be799cdaa631d5a', 'sdk-r19-native-vector-source-allocator-record-defaults': '600e9e558819385c21856b87a05c239a77f1a560db59ae15876e1b4dc88d91c2', 'sdk-r19-native-vector-default-stateful-source-allocator': '5a217ffe871c86d67bb2dc856ec972815ad133b20c0fa80672be90f60b8d2ae2', 'sdk-r19-native-vector-default-source-allocator-member-initializer': 'ab80e5b646faaf630a5614b13a2831a2d643b9fc0322994dee38d68dc6974be5', 'sdk-r19-native-vector-source-allocator-range-construction': 'd24bf175794f01e05b80c07e25d6f9bfa03531acb245434f555c51703bb9ed18', 'sdk-r19-native-vector-source-allocator-initializer-list': 'ab15297daf8b43d4cf5f181bfc8337b51bd30c12bfb0604596fa46058a3f6e4b', 'sdk-r19-native-vector-source-allocator-array-elements': '279807b2c45c1c02e770ce94105c0acb8dee3357c8d1e91d0d833a89c72144e5', 'sdk-r19-native-vector-source-allocator-optional-elements': 'adc8c58e37f9978bd510fa6d4693bbfaafeccb91c688b401b58752c3ac4404a9', 'sdk-r19-native-vector-source-allocator-pair-elements': '31d0ac15b0fb681cbcaeaf21c1e17d8c34286b4d5af4ffc1bce325361ca9fe99', 'sdk-r19-native-vector-source-allocator-reference-wrapper': '5b9543dd298fe8f04427c0f6f246b81474fc903d390938a0879b83b6110c4667', 'sdk-r19-native-reject-vector-source-record-allocator-custom-construction': '62fb6f82cd701f14e73212c98fd604e230dfd58951b5e3884587f8a612e33623', 'sdk-r19-native-vector-source-allocator-default-construction-hook': 'a9fc2a48a003b3aa983cbed508adab90c796905387fdc00f3843bb95e2114b0c', 'sdk-r19-native-vector-source-allocator-fill-alias': '278f2cc5e6ab339e6f7097773d0b7d32684da0ab2f3aa92cb6cfb636cdecbc4a', 'sdk-r19-native-vector-source-allocator-overloaded-hooks': '6e2eccf9027fffbb0fb092f744a2726d51118370aced138a6bcfa72cc291f942', 'sdk-r19-native-reject-vector-allocator-throwing-construction-hook': 'acc6cad5e36db7f0dcb63c6bf139cd983d2ed916427dba2ace5913e400677bea', 'sdk-r19-native-vector-source-allocator-destroy-hook': '7de95469d3bcb21113121f85bf5247cc69709a876b1e2f8077ef452b26e4f70a', 'sdk-r19-native-vector-source-allocator-combined-lifetime-hooks': '4b497b5b82da2284404b7fae79718a004f0e4856c502bebc6c61e47277559bc3', 'sdk-r19-native-vector-source-allocator-destroy-copied-values': '3be5651729df40e2ede2772f1f2e8c86772835ace0062fd0ad1642b1f2640870', 'sdk-r19-native-vector-source-allocator-destroy-array-elements': '4b13ff92bf32dbc3a5656bb409e5e63fe840587fceb6baae7e59c154aaf4f19a', 'sdk-r19-native-vector-source-allocator-destroy-optional-elements': 'd15c637a283f4ec71ebf73b627365e244c14ef985dd355f41e51dfdd6af50155', 'sdk-r19-native-vector-source-allocator-destroy-during-unwind': '19c54914b2380056d3d56435e38249e7b95b55c2bc393bf91dd7b864f943410a', 'sdk-r19-native-vector-allocator-first-element-failure': '93b029da3468f50d7addef8a7f3fa384558851f0ccac8f272a37c336b89892d6', 'sdk-r19-native-vector-allocator-partial-elements-unwind': '251fe83d679bc540817e2c063b295693db65451d14b330745059cd8db849f3a5', 'sdk-r19-native-reject-vector-source-allocator-owning-destruction-hook': '46c0223d634ac071388363da2f54e04a6313dbf4ab3e8045ea988a10b76162fb', 'sdk-r19-native-reject-vector-source-allocator-unequal-unique-move': '3179e1fe3de2192560d8f15568a99bf3248ec7925b2dba83fcd9ebec2283fd59', 'sdk-r19-native-vector-source-allocator-nested-elements': '55c765c41f55f64ec1df060b48328e7cd52fe2813b56c0b69f6950ed66e87e3a', 'sdk-r19-native-vector-source-allocator-nested-unique-elements': '5d7d594d6a191967222689f56147ff5b30f9b1f0070b64fe86f00499f63a3789', 'sdk-r19-native-vector-source-allocator-propagating-unique-move': 'b42dee2b33a23f28e5ba49a869f8c9c94a9df919a544e1291f7ae2ce9d2b02de', 'sdk-r19-native-vector-source-allocator-string-elements': '8e0b7636d1b9cab73cdf4a156562491ea857eccae36c915d94f6ce75cef4b502', 'sdk-r19-native-vector-source-allocator-string-resize': '45f364ca2c0bc77a371838fa151d8c92debd430b92b21a45818462e56dc7f582', 'sdk-r19-native-vector-source-allocator-unique-elements': 'f1e7decdafffabc7b06df891360f5cca67bbf8b5d495ad6f425ee672d98ac5d9', 'sdk-r19-native-vector-source-allocator-constant-max-size': 'cff8187fda2cf12cf62bbfc95cd77951465130cae23fe005cfa65aede448d586', 'sdk-r19-native-vector-source-allocator-max-size-initializer-list': 'e13b3cf14db3ddfa1a0faf424579abd28f4889236da59c38cdcb6576e0bf6d7c', 'sdk-r19-native-vector-source-allocator-zero-max-size': '876ab05dd677b1a4f09b19357dbf37110eff1ba9c348cb11d8b85812c936f0e0', 'sdk-r19-native-vector-source-allocator-unique-array-move': 'cd227e77e4416386d9ae3675458a828b3b158e358d4877e2c287aa623558a8bf', 'sdk-r19-native-vector-source-allocator-unique-move-lifetime': 'f178dd54429f13e9e266bac4f2cff12b96219d5786962968e9b3736639b3903a', 'sdk-r19-native-reject-vector-source-allocator-owning-hook-relocation': '3ef33919950329fc2d1bfdb4b5b624e744374a773550e554910c2d995bd98208', 'sdk-r19-native-vector-result-exception-propagation': 'b8199cf69729fedbf3ff1a3bf438e957afd43cd1f1e8077753283a8097712823', 'sdk-r19-native-vector-source-allocator-nested-destruction-hook': '0e35d477999879130672e9b2aba4d282cee3358bfd51264e60088bb6bf889435', 'sdk-r19-native-vector-source-allocator-string-construction-unwind': '784c5b9c11b0c6fd7594afde5961527094d72a2986e2eeded271838077fb76ac', 'sdk-r19-native-vector-source-allocator-unique-destruction-hook': '59b3170b8ed667318450e7b0d63bde6d8c45baae909e5239fb2004c5c5532bc1', 'sdk-r19-native-reject-vector-source-allocator-custom-construction-relocation': 'dba923a0cb6347d448b7fa7804f6661eded5817b7f6649c35c6b69bdd34dc150', 'sdk-r19-native-vector-source-allocator-owning-push-order': 'e1399970924966d648889e943de5d2286599cd8cb405022152236ffe87ce448e', 'sdk-r19-native-vector-source-allocator-reserve-destruction-order': '568b44a597058cdd4de66e535824acc4df79068b873366a234240bd4e167a69e', 'sdk-r19-native-vector-source-allocator-reserve-unique-destruction': 'afd140051fbdb930023bc209df5e88013b6f18b6ed49a22267456f13207df442', 'sdk-r19-native-vector-source-allocator-reserve-construction-unwind': 'd6c5743ff5622e0881e227a0733ca94a24fc180a22568e4a365bd8a2550f5bf3', 'sdk-r19-native-allocator-traits-custom-allocate-unwind': 'ea406e56f969eb7bcf7277016a65bed536e95b82c5b3df85f3be9b4310fb90ee', 'sdk-r19-native-allocator-traits-custom-construct-unwind': '79db2c9a2667fe281528770d33d287245786137ef3458593a3c910529ada8710', 'sdk-r19-native-vector-source-allocator-bitset-elements': 'ac7f7b457a33e89c4bdd2cdb01664ce3756a3390472e9e8eb664f25fd314ba0c', 'sdk-r19-native-vector-source-allocator-string-view-elements': '086ebf6629975fe0c13efe1b6b4c98f4032bcb8627874876c39dd8042ab9ced7'}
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
    report['passed']=len(report['cases'])==80 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
