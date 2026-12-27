"""Retain original GoogleTest bodies and all non-test source without stubs."""
from pathlib import Path
import hashlib
import re


def sha(data):
    return hashlib.sha256(data).hexdigest()


def body_end(source, opening):
    """Lex real C++ braces, ignoring comments and escaped/raw literals."""
    assert source[opening:opening + 1] == b'{'
    depth, at = 1, opening + 1
    while at < len(source):
        token = source[at:at + 1]
        if source[at:at + 2] == b'//':
            end = source.find(b'\n', at + 2)
            at = len(source) if end < 0 else end + 1
            continue
        if source[at:at + 2] == b'/*':
            end = source.find(b'*/', at + 2)
            assert end >= 0, 'Unterminated C++ comment'
            at = end + 2
            continue
        if source[at:at + 2] == b'R"':
            end = source.find(b'(', at + 2)
            assert 0 <= end - at - 2 <= 16
            delimiter = source[at + 2:end]
            assert not any(c in delimiter for c in b' ()\\\t\r\n')
            closing = b')' + delimiter + b'"'
            end = source.find(closing, end + 1)
            assert end >= 0, 'Unterminated raw C++ literal'
            at = end + len(closing)
            continue
        if token in [b'"', b"'"]:
            # Apostrophes between numeric digits are digit separators, except
            # the quote in the u8 character-literal prefix.
            before, after = source[at - 1:at], source[at + 1:at + 2]
            if (token == b"'" and before in b'0123456789abcdefABCDEF'
                    and after in b'0123456789abcdefABCDEF'
                    and source[max(0, at - 2):at] != b'u8'):
                at += 1
                continue
            quote = token
            at += 1
            while at < len(source):
                if source[at:at + 1] == b'\\':
                    at += 2
                elif source[at:at + 1] == quote:
                    at += 1
                    break
                else:
                    at += 1
            else:
                raise AssertionError('Unterminated escaped C++ literal')
            continue
        if token == b'{':
            depth += 1
        elif token == b'}':
            depth -= 1
            if depth == 0:
                return at + 1
        at += 1
    raise AssertionError('Unterminated GoogleTest body')


def extract(source, selected_names):
    pattern = re.compile(rb'(?m)^TEST_F\(\s*(\w+)\s*,\s*(\w+)\s*\)\s*\{')
    matches = list(pattern.finditer(source))
    if sha(source) == '02833b638610c487eb87498dee16a633f041ca5541450b89e9d73c946a46a063':
        expected_count = 15978
    elif sha(source) == '561cfc3547727823788ed604da300e27c41c90151d05531792bb9f566816fb8a':
        expected_count = 15927
    elif sha(source) == '99a2359851cd1688d23a9ee5375b876f487840930fb78d68a10abdd50d3fd823':
        expected_count = 14916
    elif sha(source) == 'abfd5d6f8cea8a56ee11cc68cbaba33e0c676011279b8c176a833b0666109828':
        expected_count = 12084
    elif sha(source) == 'f4a00eed4d9aaae6836a892d40de6719d58177a235be576138574a7bb142a24f':
        expected_count = 11709
    elif sha(source) == '5e2555bf19943e5aa9208887448d6a97d2def36e3b24b049277d7c47b2850026':
        expected_count = 11540
    elif sha(source) == '4e2467c9d7fd0cc8da2f0acfa9619a12027d09238b483d2e5a6eccb57dedd81c':
        expected_count = 11514
    elif sha(source) == '957d2a2a064bceaa84642699daa2a43cee801105c74a2d81e8f39828c7287984':
        expected_count = 11488
    elif sha(source) == '3f51fe3f5edc732fc9c80e69d6cd962bcb313272482f58eaded45cb4376beecc':
        expected_count = 11462
    elif sha(source) == 'b50b3ed316f1faeb4e6093bf8e33dffd45a1fac2ffaa876a2402d70c7fe30561':
        expected_count = 11436
    elif sha(source) == 'f474ff463432532c731edd3a1d5cd16ff947fd0f201409492fc916c196cbda9b':
        expected_count = 11415
    elif sha(source) == '38792ac30532a2eb74dc12b2d168eb9486fe57e0fb5a67867975187619ab4b7a':
        expected_count = 11393
    elif sha(source) == 'b9b07711fd290dcbaf38c1c23a68e802ebddab15e5fcfb102b5e0a7d7a960c5f':
        expected_count = 11375
    elif sha(source) == 'ab0da97d05e6c2f984881e3b017b93b3522cda23453851f75ade5f7faff99397':
        expected_count = 11363
    elif sha(source) == '232ced0349b2f4523d101060fc579b7d77c3b88b364938b803c3bf2dcf61d159':
        expected_count = 11327
    elif sha(source) == '276010951ee60298d90403053bc38b1cc84b3ac21a243cf3a8aa67fe9f8bad04':
        expected_count = 11301
    elif sha(source) == '1afacc1a2bbc54ffcd4d88ec11fbe0663014592c1713b25694fe598f5d7217d8':
        expected_count = 11290
    elif sha(source) == 'c3426d8b821dcb09136a4af1582827bd96d6a142103d505c1ef6407de3ee89fb':
        expected_count = 11275
    elif sha(source) == 'ebded873ea6e72cf068595f7ad49ee7d9dc85c22218003ab021730565cc07b55':
        expected_count = 11224
    elif sha(source) == 'b9407246ef380fcb2940ab0c8bebfeab7784a8af6affdfbe198b04ec162bbaae':
        expected_count = 11196
    elif sha(source) == '9df9b4e9ea4031f4a1ee87a1949c5d9d646aef834d5ecf23d003555ab8202988':
        expected_count = 11163
    elif sha(source) == 'c65b3c3248971120326a0c6448fa96f0ec89111ce9d79d9342fa564b2b01c5ad':
        expected_count = 11139
    elif sha(source) == '3c1fd900b4b4626310e7ca72aa38aa2d8c2c7001bce89ed40fff45c2034d832f':
        expected_count = 11135
    elif sha(source) == '5fbf2a141bb597e744eac81f08de973f4311f1d09ace862e205992f9a9971eb7':
        expected_count = 11133
    elif sha(source) == '951ea620b18606f18202d47d5d6bee814ceff873e239b98ee3b4f75bc72c3d4b':
        expected_count = 11131
    elif sha(source) == '26aebe7ef5897825284724318c90d60ccdaf265756a4ab2ba03e6117b865b338':
        expected_count = 11129
    elif sha(source) == 'f3a6ebe12a35d77e8c0f589df5c101598bc8296418f0d8d6f0157629ee041d4d':
        expected_count = 11127
    elif sha(source) == '4bafdee7e7b2aff1e008b6acc4d7db6a9588d3e7eafd9fd1c4421a6c4c004a32':
        expected_count = 11125
    elif sha(source) == 'daef2403de018b4d0cea1a437f7d0edd5dc534cb6da135dab1cba28ba2327bf3':
        expected_count = 11118
    elif sha(source) == '362058854eb367ad07b5c7846d8a023c4a55de762cc4bd9feeb0712830eb96a0':
        expected_count = 11116
    elif sha(source) == '0cc22d93e62c558e60e66342c0a43cbc6c4eacbd7a496208c61f60f944b06047':
        expected_count = 11114
    elif sha(source) == 'b8338d798b5445401af9ffe90ccc18a7a27bfb4c1a8a4e4c17679fe25d1e9a16':
        expected_count = 11112
    elif sha(source) == '9d7ff16c670cf03e8182665e48fbd6d7eb1f22f40940873a532e26df0ed725e7':
        expected_count = 11110
    elif sha(source) == 'a1a9b3887ff02e86a882948eabe32a4da8b58a91de4f71f95312d1ea8f9824d3':
        expected_count = 11108
    elif sha(source) == 'c76559e670efcb9592222cffcdc46da8fc3fbc9f2ac0e3cb9a20ceeff07b9830':
        expected_count = 11106
    elif sha(source) == 'b5706cc52629562d674ab272b3a5776ccf3efc5b52ac79c7ea1c84308236843e':
        expected_count = 11104
    elif sha(source) == 'ab5086a962f7d20e716a29c8ad015346cfb50d09c54b2978cb35599fb23340b4':
        expected_count = 11102
    elif sha(source) == '7bdeed389371312e28ebbfe72ae84c8ba6c08ecab8840286eb0b9e3f24b5066d':
        expected_count = 11100
    elif sha(source) == '5a62ed5cd4c1052a8d569aed8c54c215e61dd478cf09695de8e8880a25d81e17':
        expected_count = 11098
    elif sha(source) == 'ffc7a5af04d1c2b69d205b978b694a67292985ae7d8928c3a09dbdbb2dd13590':
        expected_count = 11096
    elif sha(source) == 'ad162a1cffd86bbb5c3e5584ae739f2a31c92ac4ae508ab19f0d99acdb770f1c':
        expected_count = 11092
    elif sha(source) == '92db7c7813bce1b55ebe00de118819dad219c5aeacbc07e55543691afd83624a':
        expected_count = 11090
    elif sha(source) == '0d314317affe9a2c0e6bcdbe6f0dbb90cf69740f5707a1aeb1e00e3e6f010096':
        expected_count = 11088
    elif sha(source) == 'b0ebc7cf57e284eb028fbfba939019567e1699c7fcd3533a400d5582862b67dc':
        expected_count = 11086
    elif sha(source) == '19ee3700b754ef1f59f30fffd445a31b8bbd4697c9a3e88dbd3384d471f13711':
        expected_count = 11084
    elif sha(source) == 'bbc7db8f2131f72eef7821d85c9cecea5cb23b3cfe1d05b8964edf10dc28c276':
        expected_count = 11082
    elif sha(source) == '6cd6bca33cd7871d1b33eb4a0aa8381583d2626f5b602458a45b87b1aa1051e3':
        expected_count = 11080
    elif sha(source) == '5134821b5de3bf81a457916a6d68e330e3a06fda8b97d87fafa792091bc97ae6':
        expected_count = 11078
    elif sha(source) == 'e56183090cd219b5fd6ef1a4ed79188e05884667b96adcf72801a3b242885514':
        expected_count = 11076
    elif sha(source) == 'a3da3eefdf076975296d9f62bb0f2ecdfbe81ade907f04ca870633141fd506da':
        expected_count = 11074
    elif sha(source) == 'd6fd73bcd4a6ce0db1714dbedbb4b68a046cc0785b41c4cb115a94bcb5ec2c27':
        expected_count = 11072
    elif sha(source) == 'a6d243910c791dec5d94d10302ea25362bf83436415e278fcee2306b587a8a06':
        expected_count = 11070
    elif sha(source) == '3ef07587b12894491c39ceeadd5115cf9030a97d981faa3092d6b35515288686':
        expected_count = 11068
    elif sha(source) == 'dba0e5edcb5f67e855d2f802e3bd835744a08fe15288d7720ae69645dbdf02d6':
        expected_count = 11064
    elif sha(source) == 'd2cec86ec9af50e05023ac1662352eb79e05b1c976b04897d4339845ebe4e87f':
        expected_count = 11060
    elif sha(source) == '6cadd11ab651fae710b9bc6c7ec7222dede6f8d566f7533d37a39de320fcb1b6':
        expected_count = 11048
    elif sha(source) == '7d68e1879363dc76b282e72a53e4fef94377342238db83eb60776becd39326f5':
        expected_count = 11022
    elif sha(source) == '3a4b9a5056649ce79cccf1727a8ba45139350c1a0d4bb838628b4dddcbdb6105':
        expected_count = 11020
    elif sha(source) == '1603d046234bec262b2c38481bbc177d5967d144f4274f7fbc4ab2a65c1da42b':
        expected_count = 11018
    elif sha(source) == 'cbb623a34624781f72c28878b3bca35b6bc02e07b961e1fd52fd8080e97519d0':
        expected_count = 11016
    elif sha(source) == '74831312a675e013cbedca06261221069c965ebad71175a2256d53a8a366784c':
        expected_count = 11014
    elif sha(source) == '4f6242d9aeb942c7f1071ae624f17056f454848b26b5bf6238893c8ab6b92ac3':
        expected_count = 11009
    elif sha(source) == 'db5b5a079b7fc945bc1e6ffb10e32b830daf81f87bd0423c14e6ea612f220154':
        expected_count = 11006
    elif sha(source) == 'a4ba85f31684117ecdc4735872346a6dd4ac922ae9da826eb5a075bb6ea2b806':
        expected_count = 10984
    elif sha(source) == '9f3edddef52446b47a6863942d0601d913a6dd7971323638af1fd3522229051d':
        expected_count = 10887
    elif sha(source) == 'c417df6dde95057470526ba85fca73ce5f9f0de2b2c0598c7583eb51cc8ca499':
        expected_count = 10879
    elif sha(source) == 'b2db4d9695c6126b2cda8033751a30c689042041dc34aca4b378db42a973f4e0':
        expected_count = 10871
    elif sha(source) == 'ec95b48626be289f9459158bae0e736a473a4aa0d13a855b32003fe4b99e4bc5':
        expected_count = 10863
    elif sha(source) == '3ffbd398a0caa844b46331c7986aba1d1f4165c51080bfa0ef7a25751b93235f':
        expected_count = 10815
    elif sha(source) == 'e979ccc2ced6a4fae591c5729a4b9fe1f875e7a6a75a648d55df42f0111b2569':
        expected_count = 10767
    elif sha(source) == '73585beee24f4cc196796aee55ec8ac86b3c88ecb053e5f1954cf7a5e7e05ca2':
        expected_count = 10759
    elif sha(source) == 'd0ce503481f88a49b39fb315331a2a74a8ef145f44a40ea1177ab93372fe3666':
        expected_count = 10751
    elif sha(source) == '33f5d9e8704de84fcab1546df76af212cf0e5887effe8351d13baab0d2ecbd09':
        expected_count = 10743
    elif sha(source) == '45a54373285e74f9702fd3919663a3034300ee03e639fd1a24e316a3cc806cbe':
        expected_count = 10478
    elif sha(source) == 'd970d59a2ec091fe5c61262f3c30abf499d4cdf323ad9326d6f4864c49292822':
        expected_count = 10470
    elif sha(source) == '7e8a01b9174f00b9a182a297839974ccbc97d3602c77d5a72f7075bd18c67bed':
        expected_count = 10470
    elif sha(source) == '071df28919f846c9075ad092e591ff46343a634237ab66fa8bd47fb350cc3ec1':
        expected_count = 10462
    elif sha(source) == '193da4461a052fbee7710af50fde3b4474ec664d50911b38189f7fd6a0a9c6d2':
        expected_count = 10454
    elif sha(source) == 'd71e65e3478c9f755025aede54e3e47ba2e1d51e0a14d2db778b1b657eebd903':
        expected_count = 10446
    elif sha(source) == 'ed73cd9ef00b23df3ef03c2e5c83c134b5219af8953755813eba5694dafba7fa':
        expected_count = 10438
    elif sha(source) == 'c1c980336722a070561ac363fa0bbafedaf164128fb7bbfae4eae03b007f1f43':
        expected_count = 10430
    elif sha(source) == '4ea9447be66ac987f1630b03252d3f8def0b5b9c9e2a6c892bef342d95a7969c':
        expected_count = 10422
    elif sha(source) == 'cc1a6525ea20937cff74230e7ad6287e1d103a91df6823b57de0a0d6b11406e0':
        expected_count = 10414
    elif sha(source) == '47235806e055c69f612d45049b9b9372e336a5b8ab7aed33d845ff75e8664dda':
        expected_count = 10406
    elif sha(source) == '4e50672495fa95fdff77b55183a72c547be5964d8a59b4d03794ff3d8803004c':
        expected_count = 10398
    elif sha(source) == 'a4a5682ba2b1311da5c2b77f321b7a9fc48d1e17df6f28b2fae28ae4d9e82afb':
        expected_count = 10390
    elif sha(source) == '23243016406221a5d47d77f1cfdfa5c1619c5d784957a435246eb15334c4652f':
        expected_count = 10382
    elif sha(source) == '2e434066905b7e1a2c92df28adc22a3406174a21e1cc70fb59cc69c431897115':
        expected_count = 10374
    elif sha(source) == '58a3dc7c79a290cc018929bc7fd1a7008105720d658ca68072919ea82070dce5':
        expected_count = 10366
    elif sha(source) == 'edfc730f74afb204d725f7a1608dc64c7a57cfd88d1b19cea1e00b49399f9fd1':
        expected_count = 10358
    elif sha(source) == '7e5835b3103f7df1abf57d59402cc7945bd477c6240b065dd30bd9a93f2cf90b':
        expected_count = 10350
    elif sha(source) == 'fd9146844ca5fdd10a4593c8aab543bb51e120bbef431d3a0b2eff428dcccc26':
        expected_count = 10342
    elif sha(source) == '5501fa2efc5552edd8585f4b05922d6b30b204f82760c10b899c81fd332751c9':
        expected_count = 10334
    elif sha(source) == 'f41514c0d77d9ab28e86c15fd28865a739221bab814180c56f35e7f39f8a3095':
        expected_count = 10326
    elif sha(source) == '57cc9f71328d819b5f06e5f571b7cbc302e859db2f1d8d0c7cc6f2172924637b':
        expected_count = 10318
    elif sha(source) == '1bff309bb44909897bf6330f6595373ba51678c6fc5d7c8a6c92fe37a93f927b':
        expected_count = 10310
    elif sha(source) == '2ba158320b9b8272e783894c05a5b7c575cc5f25170deb98606e647aba343705':
        expected_count = 10302
    elif sha(source) == '6b4aa4bacb99271efa59fa1d5196d2c80abf0b6fc361e867d15388eba46956ec':
        expected_count = 10294
    elif sha(source) == '7e6698c4a5eaa455b5da10c5716b5fae6fab8504070ca921c5b69c24fe67d594':
        expected_count = 10285
    elif sha(source) == '9f6c1b76491e9367a7bd7d4ad955448be6b31f08dcf655dd15211682462284fb':
        expected_count = 10278
    elif sha(source) == '575f9407ff40f669e4a93802fa3e8ff11d94723cecb30f5c916598a5ff817919':
        expected_count = 10268
    elif sha(source) == '12652bc97dddce10b20da731c81c283711cc8841606d844dfcbd6b55f6637feb':
        expected_count = 10258
    elif sha(source) == '99b49f50270ec219eebfb6f55de4a062c0ab3e3e7b139ab23f636e64413558d2':
        expected_count = 10252
    elif sha(source) == '3053009f07ff5e0d0f0d2a4d5002999829be7d21e0f40e477748a15c497b506e':
        expected_count = 10194
    elif sha(source) == '5b5b4ec91a1fe0f657d2df5fe1ef225b999f413a6160425bb44203cd23c7e8ba':
        expected_count = 10170
    elif sha(source) == '66f58a707909c62cd1b176187ee5e38ff48464ad93468dfc487575dae96ef7e2':
        expected_count = 10140
    elif sha(source) == '5302bbe7aadacdc270be42a3d449fc77fa26065b2a78ac1ab77a2ff7afb3e73e':
        expected_count = 10116
    elif sha(source) == '4151746e77682e129152c921dbfad8cfedba02a87e42f80873f96cc9a1820120':
        expected_count = 10098
    elif sha(source) == '53e948a912b1e3759183128bc805ee3a8a842545ba00373ead71291f1170b498':
        expected_count = 10086
    elif sha(source) == '8d3a5eee875f286eccf5f477acc1d29c0c7efd84a73d1ae5ba3b8269a045a360':
        expected_count = 10062
    elif sha(source) == 'e461e6e39bf713a8e21ee7045f72e3295d316f463fe8c022c20de4323c08aa7b':
        expected_count = 10044
    elif sha(source) == '51687c07d0c649e5a661138726a688bc91141ff4bbafc293f0ab2f4a96a57cee':
        expected_count = 10026
    elif sha(source) == 'fcfa04b31fc8ab3a4fd50c99befa91054786daf43796a681e8aaedb33fcaeceb':
        expected_count = 10014
    elif sha(source) == '2ca45a6c8f50dda9b47e10b027a49a56db52716cbcbc3bc975376860356b5ac2':
        expected_count = 10008
    elif sha(source) == '6d39dc1678323208b44f167e305339345eaf56f5ade181b320653fe0d06746cb':
        expected_count = 9990
    elif sha(source) == '3c94fb650565be2cfbf167eb1dd23360ae411159c9814f0c1759ed0b07300695':
        expected_count = 9954
    elif sha(source) == 'e8f996836fe1933b88ede67eb7e02b3b289de04e1d75c0d86c0e71b1b7e7f8ab':
        expected_count = 9942
    elif sha(source) == '029b870ec2a045f03e54e22e2297c57711b132fff34c065db1518f599d4127c2':
        expected_count = 9930
    elif sha(source) == '929ee63fb9cba978b632e497d5fd409c7ee9ffa0d6224ff03b0cbaf765962676':
        expected_count = 9924
    elif sha(source) == '5de9be26af544227f255b349f0b70d787145819fc9d610c2b1d7a9417793a978':
        expected_count = 9912
    elif sha(source) == '473b5d98d57f5e86e1ded1262c79fb1e352a7593ccabddb5e7615746cd9e1b71':
        expected_count = 9894
    elif sha(source) == '7c0a143b2cb1e49bb839ed31833233d23c99217cd41e1cb83efba459fe17d623':
        expected_count = 9876
    elif sha(source) == 'ba81e441daf77fdd6e2bbd023d16280d174da9d605da41ac4773a2daa9c16370':
        expected_count = 9750
    elif sha(source) == 'b9dbb54c7b778ca7b1a9c3836e8e75675e224c22cecd7db2ee3c0548b6a18899':
        expected_count = 9744
    elif sha(source) == '77990db6be405be866b8f0c8d053af69b845f4027465400e065d7a74faf52f54':
        expected_count = 9738
    elif sha(source) == '8ec626bcb3aa1a8559d6963c51f403a06d68afc589dc1309324ca0dabea78990':
        expected_count = 9732
    elif sha(source) == 'c428862a5b7296c343c58f6ce5b4d4d349e2f61de1df9e0aeb96548c8207d95d':
        expected_count = 9726
    elif sha(source) == '6d1434b86e99f175690a1d481500c1b87c38258409c12184939e8c0739b12afa':
        expected_count = 9720
    elif sha(source) == '25fded761c136cc146872288bdacc7ed3545c7159dce321b1f8e97d83e33488f':
        expected_count = 9714
    elif sha(source) == 'e7b56ed51d2b6fa0d602792dfa7d9996095727e2c2e118775211a0e6f213ccba':
        expected_count = 9708
    elif sha(source) == '985ed508599b892658781e9de191134200cf6ce6e3f64a098ed4dd55d3ce5679':
        expected_count = 9702
    elif sha(source) == '5d4324896f49bc8b82ee24f630218957b5650166837f3590e5a5e3bfa5a2c63d':
        expected_count = 9696
    elif sha(source) == '57ac3d128e1a7f3d47f775818fe06a527eb092353ce1ce4c3b00768879151503':
        expected_count = 9690
    elif sha(source) == 'e4ed6317fc62c2ddd4b6ceeae11c8a190715e111bed2627bce5cffb3ee447a4d':
        expected_count = 9684
    elif sha(source) == '154fadabc4d7a1325b00c464a6ad4cbcd2bc9438504584b680450e5e5dff7074':
        expected_count = 9678
    elif sha(source) == 'fe4eb33f658444dfb2e395160b626ad03d41d72cba13f364ad9254c06134ed23':
        expected_count = 9672
    elif sha(source) == 'e9ae750d7a2885c6a2377e24abe44f076fc64a134e5606e882c3472ec4116745':
        expected_count = 9666
    elif sha(source) == 'eab529ff968c7d645fa7d6a90fce8a936ce49704825f7d95fbf5ec4ad0a30184':
        expected_count = 9661
    elif sha(source) == '9ad0439d8a4b4bf3e4b82d181f0be7c32495c7693b01e980a8919f5c2b0978aa':
        expected_count = 9655
    elif sha(source) == '7461f7d26fcc4d9208816666fa52382d456b31253abcf65adafff491c54a8828':
        expected_count = 9649
    elif sha(source) == '67e0d5a83f13813f096b4cc6088c7c670b0ba5f781ebdeb9e3b1ef1a18d4b672':
        expected_count = 9643
    elif sha(source) == 'd86d667ecb82795060aac37090e34b84950b87949874981475ce13392e1bc807':
        expected_count = 9637
    elif sha(source) == '9bd261caa1142ab811c0984b4c518c27384f8d026901e03f2f6a4955359bb45a':
        expected_count = 9632
    elif sha(source) == '62dc8fef7c9aa17e6a9e8ed88d3389ed4affb703765f79ea5a3a34d869d1218d':
        expected_count = 9627
    elif sha(source) == 'ddfd83fb1d1cdfc7ab67bdf1b1eca2ac4a8a6902d25bc9e21db64ac54effbf70':
        expected_count = 9622
    elif sha(source) == '08a4c5e5ef54afd977acc36fe338b48c11aa7eb6b2d8cede3a626a005e20effe':
        expected_count = 9617
    elif sha(source) == '1446247aefe8373f907ad32ef4a990d5c47b46d342b2b492e89042246db2298e':
        expected_count = 9612
    elif sha(source) == '23ad12fc780487bf1d6c89042e5283a4cff2fa539886bc083bfa6f1f3d0e50ac':
        expected_count = 9607
    elif sha(source) == '1c587bc7b75230c7b985e795f44a76e591009de8d10c53c5a73bd03ed61f7a11':
        expected_count = 9602
    elif sha(source) == '4b6599bbb5c028a95f8b28c2c34f9b10b2dfd0b74f5a8e4b8c2bd797622f8764':
        expected_count = 9597
    elif sha(source) == 'a67ca7c94e5483f637cbabb990e13603f17284c183f16f10cb88aa1dbbfec72e':
        expected_count = 9592
    elif sha(source) == 'ccc0a3356982da6d104fd40530cf381f1c7edb850290e1804245353b18788a92':
        expected_count = 9587
    elif sha(source) == 'c1eb28f7ae453af846f1f53fa1cb64cd4b8b392705d9cfe9cd2ef9ef55a0ea32':
        expected_count = 9582
    elif sha(source) == '19a9deb5a34722dd92c51d3226f50107fb1c0aae78de5ce855074c0a46bc4aca':
        expected_count = 9577
    elif sha(source) == '0b265e59344d365432f9d2c2774360f97d0e93b7919d78b1e7031b06d116c9d0':
        expected_count = 9572
    elif sha(source) == '3cb49f8bbcc75c5b87e9ad0813a37ac7f291cde384d0131e7f7003f7f7cc169c':
        expected_count = 9568
    elif sha(source) == '8e853c05697faec8f0b357f9d2ac23d57a4d09872dab52b4bdc26d55c8db9b03':
        expected_count = 9564
    elif sha(source) == 'c4603f34bd0672a10daac684ff792169c722b0b9416ab2b8b9b8de6146afaf57':
        expected_count = 9564
    elif sha(source) == '6befca72e2c45ed3cbef0c71c97ed30010da073297f46aa9202d3befdf129ad4':
        expected_count = 9558
    elif sha(source) == '12c5b7d34894b9eb4f3c67b19601a989bc4bacd83dfa6b3d5750d4b52b65da75':
        expected_count = 9553
    elif sha(source) == '921fa4368be08c4827af7cb471823e006b9fcd35dae4c00ba541966f5591a739':
        expected_count = 9547
    elif sha(source) == '89cbae87c4d5617ad77ebf50a8303ed35265aa5f3f927dc17a0c1d671ac43ddc':
        expected_count = 9542
    elif sha(source) in {'7967742b23fb7fba325570fa421b7167167dd8178ac93807de53bc4c5ed2fa09', 'd67d1a9ebfc8b388a6c0c838d767e1fa0fb5a668ebc02659407d1058b5f50b9b'}:
        expected_count = 9537
    elif sha(source) == 'e55c001a50d465a80ca24202f4561ee48de8bf564954262a02f0c9d9f0ab5345':
        expected_count = 9532
    elif sha(source) == '9b5512ee9560abf9d3dcddded029e0b1450c1da7ef40741ddf36b5557d8c6ab4':
        expected_count = 9526
    elif sha(source) == 'c3b3b9d6c41a726b6d0f5d6d1eba0e6b868895188bb168887e4ac56e2e07bf39':
        expected_count = 9515
    elif sha(source) == 'd095a2df7f786c8db110b7b67c0dcd974f3b533cd7ef4c8638e11b21cd61b560':
        expected_count = 9510
    elif sha(source) == '3f9ab6d7f9d3cdd3db426fd301f83c0e62db1eacb20f9fcf368c380175d3f666':
        expected_count = 9501
    elif sha(source) == '41e9dcd5aaacc8b11a432a6650633dfdeed44eb62a27bdb952db2cbf22478646':
        expected_count = 9497
    elif sha(source) == 'c05a526d1aa2118f7439b6f0842358d4a9e1d4044e7487dd28a0377722228004':
        expected_count = 9490
    elif sha(source) == '6113ad475f7eea8829001f379d43115a0f07e2b456ccbb99c07ff525c46dea32':
        expected_count = 9480
    elif sha(source) == '57b5c0574c47033955209ee518320d35a828ee2a59454f4fa4250488651134c0':
        expected_count = 9474
    elif sha(source) == 'b1cfe8ddae0ba1a5e67bdf89093887b5f4068274162991ac06f3e8a8617263db':
        expected_count = 9456
    elif sha(source) == '3cd9104d05bd34907c63841d5b386b0395c7bcdd2c34bd02669aefd6587b95e0':
        expected_count = 9439
    elif sha(source) == '82c3e8fd35854a8dfabd9dbea578d1002a66362ec90cca0468e4182f043e3b99':
        expected_count = 9410
    elif sha(source) == '1f14c4e4c5ec608d657e66cb6cde6e196af14b69f7351276915636e7ab3441a7':
        expected_count = 9404
    elif sha(source) == '67d0a158ddb825331f6f40dead7af324824890142e82e50e833c37c2129457e3':
        expected_count = 9390
    elif sha(source) == 'af96834e425af9b9e29b0c39d04e0f2a6336172d598a2face170d18ca51070c1':
        expected_count = 9380
    elif sha(source) == 'f1fdc23a93ac4d46500dd6b8cb91a37bdf94b7fa0202b2a5a6c3fb596b2bc9f0':
        expected_count = 9365
    elif sha(source) == '3441751b94a0f994016ef5bc936adebd867e52331ea969aafab490e4dc7e2ad8':
        expected_count = 9260
    elif sha(source) == '198a13d3a038c4c8d03cb37f27abf8a9f18dc8722be329e39d13088c9a575fbc':
        expected_count = 9255
    elif sha(source) == '6b9196d994fcd86fe1b2bd5c6e4af35f866f7bd0dacda4417ba816135db02808':
        expected_count = 9251
    elif sha(source) == 'e4870f9d43cfc9b9f94b967104bb13b119609adb36af0c6a29d6821f6991cfcf':
        expected_count = 9247
    elif sha(source) == '0b9c08beda36fd633a11daba0d4789227967b08b9bd62ff600c71b3cee5863a1':
        expected_count = 9242
    elif sha(source) == '6d6d5adfeb2cf579f58dad05187ca43c047246bf56b09600d06adce5cf808a0c':
        expected_count = 9236
    elif sha(source) == 'be1c850c7a823b91dc195cbe324a4c1bdf9fd82e65790426b832977efc69b248':
        expected_count = 9229
    elif sha(source) == '2619dfbeef93d36d522998d177a00b9cf26094e5570fb7dde339faf6258bd972':
        expected_count = 9222
    elif sha(source) == '81ad86bfd3ed15f52ceb7c58ce5771791b4d01b52d21d4abad719b48693b15a7':
        expected_count = 9192
    elif sha(source) == '455f7a07841010ff753a0ad33b0de4884c2254398b56429c6bec575aba541df8':
        expected_count = 9181
    elif sha(source) == 'ffd4a896aad67270c2530cd44eadf35070162a8d56c5f1d5175d5421b75e310c':
        expected_count = 9169
    elif sha(source) == '048f1e174ead64a97c070eab3ca67854f86a0f08c41a8ae604dd8be70688d9c8':
        expected_count = 9141
    elif sha(source) == '4f807adbe2a9dfa6c0c1044d249bca8128ddc0789010eeb3df8e29d3a53d589b':
        expected_count = 9119
    elif sha(source) == 'b0264074fd8440779021558cec6ca62e93dba04362b42ac0a5fef7022d4a07ac':
        expected_count = 9109
    elif sha(source) == '37540a9921a83999a2068dd07614b05289449ecb248b4e23823ca9d40970bf51':
        expected_count = 9098
    elif sha(source) == '8ddf7129b52ae199ed136802c6cef2f7a1349d5fcfd940c372373bf730bf68de':
        expected_count = 9087
    elif sha(source) == '5067723d6daf17e8fcc1a67b0ef269ebb100726af8e5adb2e1911ff4fdfeadd0':
        expected_count = 9083
    elif sha(source) == 'bcb628bf52b6a9c1a3ae33ff8235e9112668e9ea0a2b1b6b98f828725d28e7c7':
        expected_count = 9080
    elif sha(source) == '21710e5055cb1257bdf09df7aac3c1a08bfd230586e1bd0a3bba5cbf054b1a5b':
        expected_count = 9076
    elif sha(source) == '48e1f05751a00c512de0c0f78c9ca29ea059b41c927fcdfa468a1e76891e52f9':
        expected_count = 9072
    elif sha(source) == '7a62958b4afb394c3c67940a01e9b0d679bd505b74c5610b01df523e304f1137':
        expected_count = 9064
    elif sha(source) == 'cdcab2839c2508cdd7656a81b5fb658e683cb8d6d4adbb32abb007ee62df3941':
        expected_count = 9058
    elif sha(source) == '0900451648aa61cc024f0d051071bdc8b7afb25c758ce6884588c79c65402be2':
        expected_count = 9043
    elif sha(source) == '537f4693223fffb776096f73b1fe10a33f2e97eeebf84a4301dffe9cf4af64dd':
        expected_count = 9019
    elif sha(source) == '95cf9aef09bac395384e711aebe3775ea05f12f467f09c9123abab6b0e8aee35':
        expected_count = 9008
    elif sha(source) == 'e83883bf27998e02e5d2916ccf055f341aec21a540bfcb6f9296597fa9cad1b4':
        expected_count = 8998
    elif sha(source) == '1d18ba863fcaff673fc35427a1d69732c4f6ec4c833bdb34774f2e70ce4a9414':
        expected_count = 8982
    elif sha(source) == '285343a6f104bdf7b274c691d605bf033b80e13d36a5e2e937536cff7aa2fa9e':
        expected_count = 8973
    elif sha(source) == 'fd6daaebffdceb8456e0d0ad6a42e754ac6e98c4a9fa9ec310991260f1f13a61':
        expected_count = 8962
    elif sha(source) == '5d9c5fe9375bb0ede15a85f8f32304c2b6a8695de38d1eb85b85738d0d8f8ab4':
        expected_count = 8950
    elif sha(source) == '9a95c101b8902270e68741a842e565bf4bab4f74737a45b32a5f13d16859812b':
        expected_count = 8921
    elif sha(source) == '139a357bf63dab6ffce3c8565795ace71921a79fb4d0acafe8fad37cd3765127':
        expected_count = 8893
    elif sha(source) == '095817b19e138f070eeba1f668ef2853c45e25ae7a2936c0216a4710c6f7a0ee':
        expected_count = 8845
    elif sha(source) == '71f05eab5c997e801174b09b261db0752041dcd4a7a19e10b805af00a9568b0f':
        expected_count = 8837
    elif sha(source) == 'b18ee73fa062befcb4f029a8c1e076be476d306a8567dc8f01e56b7386944094':
        expected_count = 8820
    elif sha(source) == '4e44a789e4a9597fca5fb62d252ce9290b7d018e019bda016525ba9641f98da5':
        expected_count = 8804
    elif sha(source) == '615020e719791e665aa2823bf4bd2e007176c2aebf65ab55c8ff693bff2f3d00':
        expected_count = 8788
    elif sha(source) == '8807f2fc6c47f571b715521d18d1c2f1aca6885e38b2de6260559ec67831e18d':
        expected_count = 8770
    elif sha(source) == '7f999b85b761decd27f7e336a4ae778552062c84936b797d0d834c864a31f26a':
        expected_count = 8757
    elif sha(source) == '7ba291b819182fba645dd7581f92b0a6629deabd4d7da9975b1a7b2da83c7abd':
        expected_count = 8748
    elif sha(source) == '2780fb91a65d18cf4059ff79ac2436884aa57f420b42296c99f3f0b80b69ebd7':
        expected_count = 8734
    elif sha(source) == '44d47c10a82a3d2ef973db9f9a87c2b5cce5389141a648093a5939e4bcf1d926':
        expected_count = 8694
    elif sha(source) == 'b0ebfd804a188b3740667ec710c8b116ed96e8924a57a6f66882051165586f48':
        expected_count = 8670
    elif sha(source) == 'b537c8295007d1c8b9bef82c985bc3b7db2f5701d9b9b24e3650c6a0d456962e':
        expected_count = 8655
    elif sha(source) == '92b5b5e9b171ff0c9f887fe4669f900809ff206624fc5e08df2c516d5dd33175':
        expected_count = 8651
    elif sha(source) == 'ad6cdfb5806a10416b5bec0e8a1c2d7f4e700c8a7bd317d057ae676eb7e52e68':
        expected_count = 8643
    elif sha(source) == 'a302000f528d3c79c9d2169d56f19ecc664d4c5245e897a333bb2f561a1c0f64':
        expected_count = 8631
    elif sha(source) == '518897789c68d3c75c2040ed9f914fde53c7dee14830d0891ba1f5c465b1ac89':
        expected_count = 8624
    elif sha(source) == '965da4c3ce1920bcf0f371fa02e17f56e8fcade8a67b7bbcef60058040053f16':
        expected_count = 8611
    elif sha(source) == '40a07a2f7ba2b85c8d134ae3d3d3a2ae1a52479182df85070c11a53307d580bc':
        expected_count = 8603
    elif sha(source) == '8ee172c3bf7dae6f0e65cce5d6c44e5bfda3406278f19ccffadfbdeacbc69edc':
        expected_count = 8588
    elif sha(source) == '600ae75bd4b6ceaa0e9a445adcf96712e00f83a9b504fee7d470953c3aa95f47':
        expected_count = 8578
    elif sha(source) == '856be15f1897ef27455fdd7d98857ddb130215430a02e637bc383507a3f1e382':
        expected_count = 8570
    elif sha(source) == '128ff7799af546d360def0abcb3e0ba34a382cd3629da0794750c8e444e5434c':
        expected_count = 8562
    elif sha(source) == '376aa6cafedc4544350af55c4762116affe6ffb8a1e3283ac406b8c9db064275':
        expected_count = 8552
    elif sha(source) == '59f5c6dc6377471051c60a473bcf81661b95045dc16b598e1c5d0fa55d2ddf79':
        expected_count = 8544
    elif sha(source) == 'b5861e602fe2e117514cbc02fbff1737609071bd6aa6d4452161039c5c032491':
        expected_count = 8536
    elif sha(source) == '91ca47fa646e424eed96bb7914230e20deb00af9f7afee5efc04af1e71492b9e':
        expected_count = 8528
    elif sha(source) == '83193b7e67658eecd8f05e1f39207b4c07eea93fabaf11c3fdfaa4259719510a':
        expected_count = 8520
    elif sha(source) == '0a65cf385c60ea9997fa815565a9cb56465fffddae54c41396bf63707b83fc46':
        expected_count = 8512
    elif sha(source) == 'a57a30b29ed03d9a47ce06015d225f01c1b486230d130ab63fc8ec3d3b1116a0':
        expected_count = 8504
    elif sha(source) == '5755793b0747f53c69ae511749f7e732123906f01e4b86cf93288415cb2fa7a9':
        expected_count = 8496
    elif sha(source) == '7103b1330261f496dad389a54d80f8d6be1864a02ae967b62c2fb4e32b06340a':
        expected_count = 8488
    elif sha(source) == '44fc110f1f40d86b7d188fe484d1a166c7da73e98f76edcd001d249395538cbf':
        expected_count = 8480
    elif sha(source) == '6d3886e9bdf1e29f2b9152a585312e5875beb45ef1616cf7c519cba7e76ae0b2':
        expected_count = 8472
    elif sha(source) == 'c5ff82c8dc13eb2e50d661a576629adc82e54a54d6485bf6441f491dacaeac06':
        expected_count = 8464
    elif sha(source) == 'ba8bed2d85cd298d5366b5b93516e4f955509abde146b71335c934aa9c50bc87':
        expected_count = 8456
    elif sha(source) == 'f891e8b10a7cd8b1272be7479bd65840ddbc3b601441bb84318e260497b7cdad':
        expected_count = 8448
    elif sha(source) == '77b784892333c39f8a9d1f795615d22e645480038b1ffaefc9e900856402aad2':
        expected_count = 8440
    elif sha(source) == 'f59b6b5c51fc70f851268ca84fd1accdf137b796b27c95213ac5e10418af5741':
        expected_count = 8432
    elif sha(source) == 'af6ac408f8952c76df507ba8cd681bc37e8caac5a6d4929a123187b498967475':
        expected_count = 8424
    elif sha(source) == 'd54d1ec315de5daf79db5c01d8e1dbd53a914fd11baf2c5b4388ee32201de29f':
        expected_count = 8416
    elif sha(source) == 'cd98c424f8e06373e80d1dc167574d4a61c2e2a23934bdd4e8987316cc6bf647':
        expected_count = 8408
    elif sha(source) == '484fbd59e4e3d7eac40f457d31331f446f1e9e29d217bc4d262945e25b091f7a':
        expected_count = 8400
    elif sha(source) == '7d57c282e737021daad1b73c5869c5a3658f65dbded610460e5e703148810ffc':
        expected_count = 8392
    elif sha(source) == 'e181edb71c0c639a568de03643a59c6f0b7d0a14c386cf59b7b59c82c80504e9':
        expected_count = 8384
    elif sha(source) == '92d39572e7134da39264c7046fee2ab75315632ce43552ac1d04cf7473a88896':
        expected_count = 8376
    elif sha(source) == 'fae0fb9ccf2cc94269c627dfff161db7092c3ae45dbf081309e168a8158fd5da':
        expected_count = 8366
    elif sha(source) == 'b4a0dd37f0dde5f034dd8c52c3474b2bd571f0766befa55fbe257312e8ccb2a5':
        expected_count = 8358
    elif sha(source) == '97626e342214f6eef8bd21ec028281d4bc2319f8749140a006b1e99559bf70d6':
        expected_count = 8350
    elif sha(source) == 'b981812e100743864d81cd802d9b0d314b60e59b2362aff71f6a635b11e0cee5':
        expected_count = 8342
    elif sha(source) == '5ef4d0491c68e82841467b5fd534a89ec5330e0220fc1c33babab7cf342c9e37':
        expected_count = 8334
    elif sha(source) == '4ea24098e82989877d78a96781e0fcd959889139da7c31491c27a2eceb946f60':
        expected_count = 8326
    elif sha(source) == 'bdf19d17388b4157ca9e10e6b4454c833104e8a331a09b0924694c19718d994e':
        expected_count = 8318
    elif sha(source) == '0a33208d656054ec6265c968c1c3c9ed504da77d0709bb325cc0ecdd9bded1a5':
        expected_count = 8310
    elif sha(source) == 'b9b9b2935d5da5039a8934541b708a06a32b58e0f1070850b729cdc9b9f76a6d':
        expected_count = 8302
    elif sha(source) == '1df1f37351188954c2cd051342565e4e2ee0ec53ede1404d9eeb971f05c29ae4':
        expected_count = 8294
    elif sha(source) == 'f19e1177591283d289bfd01e07fb890c63cb715e9c631b27490566f78912a0cc':
        expected_count = 8286
    elif sha(source) == '428d544caff0c79322d8d0a239a9680dc0c01a016e357f8506aebf19a683b702':
        expected_count = 8278
    elif sha(source) == '1e41b38a7df2478c43bf82959c64a4633b553bc93617880d9ef6d2e9c4a7c462':
        expected_count = 8270
    elif sha(source) == '1a39c3d2d7c96ed5470131a21ef92d8b098fe9d56ecb012ed91cd0ecc9d540d7':
        expected_count = 8263
    elif sha(source) == '4ebe1755104459f128be4ab723a1898ac57af93ceffb33a885f9cbd46f924d69':
        expected_count = 8256
    elif sha(source) == '044375f31196b86b6225261c611c6f8100a8ec7ab0219709cfffe35e44d6daed':
        expected_count = 8248
    elif sha(source) == '079938a41465897ea07a93d6707738c9173278fee37980e4ee3757da699028eb':
        expected_count = 8244
    elif sha(source) == 'd46e00876290437ca25e5bb20bee825ac7fefe03bd6447d02e060695381d35f9':
        expected_count = 8240
    elif sha(source) == 'bbdd93fd3a492641167ec5618c88f5dd8fff5115e940b8737487acab8ef4c73e':
        expected_count = 8234
    elif sha(source) == 'bb50602a198d000bfebf68c70354d6deac438fcee8db75a6e2c28e12703fc1d0':
        expected_count = 8228
    elif sha(source) == '91d19f5afd022ffacdcb11a0d764e6bb0e308db2d969cc51cf1cd3156953bba3':
        expected_count = 8206
    elif sha(source) == 'b41ccc064da285dc98be686407bd95e978596261c5baf6b23b57afb6f9716dd4':
        expected_count = 8193
    elif sha(source) == '5ea4dd16eb081c1ae850c9041998ca7c81b9520eb9e68cdfd75b76fe06c7c215':
        expected_count = 8191
    elif sha(source) == 'a440054763014f0dc34b4964cfd525447e5a4df69d6ba2ca69f9eab19e5c8346':
        expected_count = 8185
    elif sha(source) == '76e71d65563703e0372a79fc12bfa65883aea738411972f16dc3d06ba863072f':
        expected_count = 8179
    elif sha(source) == 'cb1e66caf89902b5ff655e287f1bc206b3dfee1f5e39c0c2a62c306577373851':
        expected_count = 8172
    elif sha(source) == '2d1d01058bae252d865258eddeecdba869624a3ef3d75fef98d09054936dd508':
        expected_count = 8158
    elif sha(source) == '8cb9ba423920483c71e8c728341a619b5661dfe1bf808c84d11b68f378ec7d66':
        expected_count = 8131
    elif sha(source) == '20c9f075f5b6d3a2f1394438f689368c7f2da1a75286dce1704b219e87e6d5df':
        expected_count = 8119
    elif sha(source) == '71ea495d9ecd713746a7e5fca2acf69633b5b264ff17437bc0252078575cc947':
        expected_count = 8097
    else:
        expected_count = 8043 if sha(source) in {'b94a4b7d501a8060a7484729768cbaf0ae4e7a76d4f3abbb4fc96f0b94646bd0', '2a750a4f20ba6f0674466279aa069b55d0dc71afd4062fc701b22cf286e7c49b'} else (8018 if sha(source) == 'e51b392c0556e228dc98fa264fa5fc80232273c8bf68b4645b4f1c78b9cd1951' else (7998 if sha(source) == '1dbff1fae5daafe294034608d7cf1d9e0117c2b9b760b3c1d1af614bdd5ea49a' else (7986 if sha(source) == '74d94aedd2955dc195f554dfb82ff9fd3572f2554078eff49f521a205ea92be2' else (7913 if sha(source) == 'c0fc72639d8af8570b3e7d545de2e008d1d2efdd7ec0bd947ef7b0ead94ef2b2' else (7886 if sha(source) == '7be41ba79cf42d57a4686a0741e1f8ca4a2b6f75ce61f2028e55ff971261f0dd' else (7830 if sha(source) == '865a77f3c06eff31e2a1c905487cb44ae4b626b6642e8639c5f8b4ccc4c51535' else (7788 if sha(source) == '8f1fa8e34a5758b14e300009995b640ac0f931e16bb0909fc207f88f97a70014' else (7772 if sha(source) == 'f7034c728986dbaea562fe6ac871c6b9c9d9b71c3df214ebaef2306ac8066bfa' else (7762 if sha(source) == '9d42a1b9c2c0aacabdee67e345e5f9861cb70f6742e5897a133dce0877099870' else (7752 if sha(source) == '7fe5f01d7e6e8b808796ba6d60a3e086042c075429399a6f0f0bbd777ba32448' else (7742 if sha(source) == 'dab765c07a980c8f65fb2925b11df21886aaa0336956156339e04f40c54cc213' else (7732 if sha(source) == 'b4b3d48914d151ba193d0027f2a57876570bdf91163ba331c0e5898a4717545e' else (7722 if sha(source) == '165b3cf63c6843a33e856b2249ac44313e06de683da79c21fad91587ab2a6b71' else (7712 if sha(source) == '89763d0ef80e1d5c1601500e6d1f6e581caf82301292ca249f6ebeb89ee08d26' else (7702 if sha(source) == '24c4a41ce4f2c53230d3c2db1383cf11c4093b03665132d9f7e4088f8a7ac6dc' else (7692 if sha(source) == '2b947d22f6a442a9dda86fa3bc2f54668ef50106e208a40460830d32f32131a3' else (7682 if sha(source) == 'a7bfc90042c2c08510081c8e46c3ae612ac3de3d6de3f331c4750888d6d55d02' else (7672 if sha(source) == '55e1ef9b846da39792666567def634fef22a7aed0e15bac74e3e6b91459e43ae' else (7662 if sha(source) == '1986f8a1b8783949442396a0e757c52d73af54ca7d425014375598d6501a19a4' else (7652 if sha(source) == '46331fdc4f910d1edb51e9a6801151cb8339a60885f4b346500310858e38c56b' else (7642 if sha(source) == '5b6c619e94bccfa7327ded8c23e3ceb0cba594ecf8650acdbf7429c72bb9cf5c' else (7632 if sha(source) == 'fcab2527d50a98b9425902a4897a3e8b5600554947d04516c09173fae697b7d9' else (7622 if sha(source) == 'b214d59f1b1a42ebb6fad5eb859aecbdda973b596a6ded29a3444bbf1108fb08' else (7612 if sha(source) == 'ec04f1f8680519bb4ca25a8bd47998c292e4717da44826fccc6b476463b824c9' else (7602 if sha(source) == 'aa10a69f4c0902212f0c1b08063294e9bb8270dfe708bdc3e0011bafb2eb99f0' else (7592 if sha(source) == '2f6296ebbabc79f1a74007f41b33557c0e8f068209bcb5deb3c0128953731e4d' else (7582 if sha(source) == '290bfbd9b89cb8c15185c13d43b6d559e4d2037a7502e3211a4677d4d9c5a5ec' else (7572 if sha(source) == '8c9074b42025e91e0d4b9cdec291b890c17877deb6f5f2ecfb185bab4a32abd0' else (7562 if sha(source) == 'e918c2f8ee5d9bc260a95fa010842b93572c5c8b844cedab0f9bff6d69ef849d' else (7552 if sha(source) == '6b9f8e9f180e15630e45a9f3a625a106091b021d530e54ac4a8c02a3676171cd' else (7552 if sha(source) == 'b3aaaaee7a1d4990a2972a247dcd2052352b0170c06b0065567c4cdb0bfcd6f5' else (7542 if sha(source) == 'f78087a41d7783873f9080d002099fb2289aa8661975da0efc9487c8a74379df' else (7532 if sha(source) == 'be5ce8350e32f64b17b9db709b4721d2cb5923bc5a36171431a5b441d072509f' else (7522 if sha(source) == '99164b5b4e996784afc538467afe5afe2f7205d31a6af5cd9a59d21aa9582d21' else (7512 if sha(source) == '0fef0914482ab677ee540f2ebbf62bed291cc9a49af17e8d08de4d2dd25afc63' else (7502 if sha(source) == '93fefb63333bea119087a1265f504b3d20f6db1e4ccdf794021a973899d0be50' else (7500 if sha(source) == 'c758bb163adc94a8c5988a3093cddb16c78c0bf500948f9a0c136962088db782' else (7496 if sha(source) in {'748a1966c60985df355d52f5746a7610b155aec2e1480a55144efb52a9c054b8', '7a86aa397d598346ab9ef84f05098452ed0c41c16852586e7ce6ee4f5b1fc31a'} else 7493))))))))))))))))))))))))))))))))))))))
    assert len(matches) == expected_count
    assert len(set(selected_names)) == len(selected_names)
    selected = set(selected_names)
    available = {m[1].decode() + '.' + m[2].decode() for m in matches}
    assert len(available) == expected_count and selected <= available
    parts, kept, excluded, at = [], {}, {}, 0
    for index, match in enumerate(matches):
        assert at <= match.start()
        parts.append(source[at:match.start()])
        end = body_end(source, match.end() - 1)
        if index + 1 < len(matches):
            assert end <= matches[index + 1].start()
        name = match[1].decode() + '.' + match[2].decode()
        body = source[match.start():end]
        record = {'start': match.start(), 'end': end, 'bytes': len(body), 'sha256': sha(body)}
        if name in selected:
            parts.append(body)
            kept[name] = record
        else:
            excluded[name] = record
        at = end
    parts.append(source[at:])
    generated = b''.join(parts)
    assert set(kept) == selected
    selected_matches = list(pattern.finditer(generated))
    assert [m[1].decode() + '.' + m[2].decode() for m in selected_matches] == list(kept)
    for match in selected_matches:
        name = match[1].decode() + '.' + match[2].decode()
        end = body_end(generated, match.end() - 1)
        assert sha(generated[match.start():end]) == kept[name]['sha256']
    return generated, {'original_source_sha256': sha(source), 'generated_source_sha256': sha(generated),
        'original_test_names': expected_count, 'selected_count': len(kept),
        'selected_original_test_bodies': kept, 'nonselected_original_test_bodies': excluded,
        'all_non_test_source_retained': True, 'selected_bodies_modified': False,
        'whole_original_suite_executed': False, 'formal_xml_created': False}
