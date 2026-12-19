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
    assert len(plan['cases'])==281 and plan['required_native_programs']==562 and plan['required_commands']==1125
    assert plan['fixture_group']=='bind-call-arguments-native40' and plan['preparation_only'] is False
    assert plan['execution_binding_required'] is True
    assert re.fullmatch('[0-9a-f]{64}', plan['actual_focused_segment_member_source_proof_sha256'])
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
    hosted = {'sdk-r19-native-vector-scaled-construct-multiply-left': '11d9ff32014ae0668b9469923502059c840e3b8ac453dc2d3122893c41d2b3d0', 'sdk-r19-native-vector-scaled-construct-multiply-right': 'e4c2f89ccd1a72d92385cc4525d18c2df84d1627ce85f1e112409b2b0f3ee78f', 'sdk-r19-native-vector-scaled-construct-divide-mask': '02bedbd804075302d02035cd22bff18f1b6cfc2798c81e82635ae04e9b3d92d5', 'sdk-r19-native-vector-scaled-construct-shift-quotient': 'deb2f7badc0037ba87733aa283bdfd7baca64ad55eb6abc0207806f1c40370c2', 'sdk-r19-native-vector-scaled-construct-top-bits': '03895eb85e6149ff27c52379a55b77e78006a6dc8d41a22aeacc844642f5dd51', 'sdk-r19-native-vector-scaled-construct-wide-divisor': '1b80d73e9961c726dcdf23e9db7e0df6e78a7219f80ee5fb746a8c2880dec435', 'sdk-r19-native-vector-scaled-construct-zero-multiplier': '0e7854fcc9611f9712af0ad005e5dcf92ef3eb19053723b499e885b53b4b8a02', 'sdk-r19-native-vector-scaled-reserve-multiply-left': 'f72d4f2448712dbbcc96a8e0b7b82356f07c22de52777c24e2550b03c46ab86a', 'sdk-r19-native-vector-scaled-reserve-multiply-right': '62f0de2fee3c199dcf4133b5f31b6c830c47aafc90954fd418d1e8845574ce82', 'sdk-r19-native-vector-scaled-reserve-divide-mask': '2c19c9b0b84160e280ff3b3cbb0d77180dbfc6f9e5083c30bd2e1045ec1860ba', 'sdk-r19-native-vector-scaled-reserve-shift-quotient': '54d9c28c884a0ad34975f9d9d001cc0e4b8c065d4dffa82ffc572eb74bf40dff', 'sdk-r19-native-vector-scaled-reserve-top-bits': '0a63257c6f35d73dc4580852dadcb9c7daa55d0476b0a199dca89cfbc75e7a71', 'sdk-r19-native-vector-scaled-reserve-wide-divisor': 'a8296618f14a2d69fb54ca6b243e1167bd61139eea05082c6d565a6ab36a6fad', 'sdk-r19-native-vector-scaled-reserve-zero-multiplier': 'c41c4f6689dda55f1370cdb4e1c01b40edf975a78c31aa6f2ac8c055062f9cff', 'sdk-r19-native-vector-scaled-resize-multiply-left': '7cc84fd8b6aeb38bbd69ad6250762fae7867a24d61a5d01b9b0cb16d19bad82c', 'sdk-r19-native-vector-scaled-resize-multiply-right': '5df206c3c30089a1beaf3101fa507d7e019342c5dc8fd220712c175c8ff01f3f', 'sdk-r19-native-vector-scaled-resize-divide-mask': 'b494f6a36ca3775bae7592db547584ab0375b9f74425fbdeadd7f5333d3b5773', 'sdk-r19-native-vector-scaled-resize-shift-quotient': '7f9b53aadc65e15497d2aba7d20cf79e7fcb787032357bdd44781699fdd4f415', 'sdk-r19-native-vector-scaled-resize-top-bits': 'db0b7063b185ca988363cb76ccf9bff0b866e938a731e44e85b97b1200c96663', 'sdk-r19-native-vector-scaled-resize-wide-divisor': 'd294fe8761a6f4abbca581d28d00276948631ca6c2f334c56327e292ab1fedb5', 'sdk-r19-native-vector-scaled-resize-zero-multiplier': 'a7c9b19e94959f7d53c4caf7bcf129855c3e13820b102f1110b0edbd77581fcd', 'sdk-r19-native-vector-scaled-reserve-rollback-triple': '7f6ea998a21c19350e2d17f35369a0d628aea9ce2e849a9940cc0db895b61b4b', 'sdk-r19-native-vector-scaled-reserve-rollback-shift': 'eb70f2ab4a9fa1f0e113ff492e592a56eb0f6db14c30162f80cf0d1b921a147c', 'sdk-r19-native-vector-scaled-reserve-rollback-quarter': '09fdfc073770a153200f66b5c7f75143290897d00837bb9fdd2dac72712ea83e', 'sdk-r19-native-vector-scaled-reserve-rollback-right': '16e7bc528029cf99b14e913e7da793649e3397d72ac7056a5d846f356835ea18', 'sdk-r19-native-vector-scaled-resize-alias-rollback-factor': '2d40bdd6d0f24983648b85e8d3156c71d1dedcc7d1292aa093815009c596e65a', 'sdk-r19-native-vector-scaled-resize-alias-rollback-shift': '446d0a31b24cbdfdc6c8edd82fb0cd8e3364e3f1ef4576e7abb80d016775bd3d', 'sdk-r19-native-vector-scaled-resize-alias-rollback-quarter': '425a6b505f277cba71261d80e5c9c114a82f1a25bc60750e8d0bce07194b4e66', 'sdk-r19-native-vector-scaled-resize-initial-rollback-factor': '4ad160fbd054bf0e3ca0b74f93f786491b0a5a761772e8ace05141af3c5c2b24', 'sdk-r19-native-vector-scaled-resize-initial-rollback-shift': '13561c53a3261b41e7f693af2f682bfb71a3834b8d7724a76b1e4a6516fff71c', 'sdk-r19-native-vector-scaled-resize-initial-rollback-quarter': '3191a8ffff9df524615749eb6f39cb8c96c33e66bcdf42aa0e314e8b5afd0a56', 'sdk-r19-native-vector-scaled-construction-failures-multiply': '158988c1494efea4de55edcfaaeead821f4e170cc5c5dfbae6d82fb53d7f0878', 'sdk-r19-native-vector-scaled-construction-failures-divide': '34985dc37fd0f81fd4f2a24f56a11e745ed149e63a227d62a36aa4a04d28da2e', 'sdk-r19-native-vector-scaled-construction-failures-remainder': '7d1cea835ea75d8b911f5b5e3c2adbd25d10bba2c055a27268050da1c5c48754', 'sdk-r19-native-vector-scaled-construction-failures-choice': '6ca20f530b949752f09c637a51cb7f2050826b1c9904b4cdb45de50f0c3abf10', 'sdk-r19-native-reject-vector-const-hook-rvalue-append': '1c2dfedd8c7af1e48b5d7b7eb2c645627da5f067a9bbc33769e83f77d163d170', 'sdk-r19-native-vector-const-hook-xvalue-cast-capacity-0-live-0': 'a2da0c6b625e39aecbd27e1f6b2cd4612180cb543632364377d57a7ea0cfccea', 'sdk-r19-native-vector-const-hook-xvalue-cast-capacity-1-live-0': '5b6af5a75c2eabf8d772c9abf4176e2fd90352dbdfe3872d000b4684494d9d1c', 'sdk-r19-native-vector-const-hook-xvalue-cast-capacity-1-live-1': 'ed65a79a703ef7e322fd518e5b28318c8d38f758be3a1d2a861cbfee8639b6c2', 'sdk-r19-native-vector-const-hook-xvalue-cast-capacity-2-live-2': 'b5ee45a73305bd1df4d04aff9faa01eecd4b5c6d52e0ff155e298053c47a8655', 'sdk-r19-native-vector-const-hook-xvalue-cast-capacity-3-live-2': '4bf446dc1308222d4c2099b26159a67ab5357cf1d2a43a87745e0130489a85d8', 'sdk-r19-native-vector-const-hook-xvalue-cast-capacity-3-live-3': 'bcb24ade0c6add56d8f4c820059144619acc758e35d40e2371220b6b158808db', 'sdk-r19-native-vector-const-hook-xvalue-cast-failure-tail': '5c53bad6cdcc5d03f6a72681b9a18b12f12a95eff99881a93b2742c784239560', 'sdk-r19-native-vector-const-hook-xvalue-cast-failure-before-prefix': '63d30c073483efaadaad56f49db1af6ce61f284913d1768ac93dea7bfe3fae27', 'sdk-r19-native-vector-const-hook-xvalue-cast-failure-prefix': 'f94ffadae22efae96378de24769986930abf59de82fb43566447ffeb904acd3f', 'sdk-r19-native-vector-const-hook-xvalue-cast-failure-spare': '48ebc6d814a56e1a1d43971ad2824b07d1b7d2e8e95627c19b4bca5fe9f090c3', 'sdk-r19-native-vector-const-hook-xvalue-cast-failure-allocate': 'b3e3efb3bff8a91ab3d0b33fe01f5567923d54807acfeeba4c64bcf3b409655d', 'sdk-r19-native-vector-const-hook-xvalue-move-capacity-0-live-0': 'dce21149d831428c5e97eb336873ebecb0c0815899e66cb3db07579271f52063', 'sdk-r19-native-vector-const-hook-xvalue-move-capacity-1-live-0': '2119cfa9c7d3d4a9bb1e9711ae06dfd1b8280163e62ecc187386267e46e23047', 'sdk-r19-native-vector-const-hook-xvalue-move-capacity-1-live-1': '863965b28f2082b74260c3f108dacbb5512010d04738e4feecc5add3eed8b197', 'sdk-r19-native-vector-const-hook-xvalue-move-capacity-2-live-2': '754ef0919f6459ea6d90be8466c2f27a6e8ebe481e1056fd8c2d1214329121a0', 'sdk-r19-native-vector-const-hook-xvalue-move-capacity-3-live-2': 'ae9226ae29a0e569738194a093b450bbf6c0e5cc78ab68558f136d9cdc12efb6', 'sdk-r19-native-vector-const-hook-xvalue-move-capacity-3-live-3': '91efe431fc3fa67bc7c68981978930ccb1a915473a1b4775d335697fccc00c23', 'sdk-r19-native-vector-const-hook-xvalue-move-failure-tail': '82242e9f38e930a470dd8dd72d899c00ef0dfd845d221d8c67f6666f9d401c1e', 'sdk-r19-native-vector-const-hook-xvalue-move-failure-before-prefix': '0b2cf6e275674b348414dca3dedf918f47ab28287322ce5f61e2571d1031f05e', 'sdk-r19-native-vector-const-hook-xvalue-move-failure-prefix': 'bddfb6c6e828f1d3ad18b5a910d4b9c3efd1fea90e86e8816687e06cd6af47b8', 'sdk-r19-native-vector-const-hook-xvalue-move-failure-spare': 'f35b3af54c698f76ef242b941d1d5ab5d5aeb3946ecbbb2ba90a44ac623f8250', 'sdk-r19-native-vector-const-hook-xvalue-move-failure-allocate': '4be19e2eef1bc957dc7ef4c862c9825ca4e3ee561470039f29252f44fa6d338e'}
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
    report['passed']=len(report['cases'])==281 and all(m['passed'] for c in report['cases'] for m in c['modes'])
    save()
except Exception:
    report['error']=traceback.format_exc();save();print(report['error'],flush=True)
raise SystemExit(0 if report['passed'] else 1)
