# Owner batch confirmation (unsigned)

Status: UNSIGNED. Prepared 2026-12-10 by an AI agent. Nothing on this page is an approval; an agent cannot sign or confirm it (D18). Approved components today: 0.

Until the project owner confirms, every substantive knowledge body stays private: the 141 technique candidates (definitions, principles, example prompts) and the six project style profiles STY-15 to STY-20. Only IDs, labels, statuses and the project-authored guidance in `library/` and `FACTORY.md` are public.

## Summary

- Group A, recommended for publication: 116 components (91 L1 as General cinematic principle, 25 L2 as Creative recommendation). Each needs a technical, a rights and a publication decision.
- Group B, deferred: 166 components. Revision required, or not yet reviewed at that level. Not blocked by Group A and not blocking it.
- Group C, excluded for third-party, Higgsfield or V16/V17 dependence: 0 components found. A scan of all 141 candidates found no SRC-001/002/003, Higgsfield or master-prompt text, and every rights record shows no exact fragment containment. Some pilot term names coincide with general terms in SRC-001; names are general terminology (D05, D17).
- Group D, not covered by the component batch check: STY-15 to STY-20 style profiles (6). They need a separate owner decision.
- V16 and V17 master bodies are third-party (SRC-002) and are not offered for publication.
- Hash check at preparation: 0 listed component hashes differ from the current candidates.

Rights summary for every listed component: drafted by an AI agent under the owner's direction; sources are cited only, with no source text reproduced; advisory text-similarity is low; legal authorship of AI-drafted text is not settled, so the owner must state the basis when approving (D05). Proposed license after approval: CC BY 4.0, attribution "Eliyah Oren, MÉLIÈS Cinematic OS" with component ID and version. Full individual rights records (v2 for the 70 PB-002G candidates) and the exact unsigned D18 manifests are in the private review packages `build/review/MELIES-PB-002H-WAVE01..04-*.zip`.

## What the owner does

1. Read the staged pages in `build/public-staging/library/components/` (private, gitignored) for the Group A components.
2. Confirm the D18 manifests: in a copy of each wave manifest, fill `confirmation` (name, role `project_owner`, date, the manifest digest, a statement) and set the decisions for the Group A entries. Leave everything else deferred.

## The one remaining step after confirmation

Run `python -m engine batch-check --manifest <confirmed manifest> --rights <rights records>` for each confirmed manifest, record the printed `events` in `knowledge/original/review/events.json`, copy the matching staged pages into `library/components/`, then run the normal release audit and commit those explicit paths. Until that happens, nothing below is public.

## Group A components (exact component SHA-256)

| Component | Term | Category | Wave | Component SHA-256 |
| --- | --- | --- | --- | --- |
| `MCO-ACN-0001#L2` | Action Beat | ACN | WAVE03 | `2ec9fa67958ed581098582c2b3267c3b7882c321aa640a6fcfbbe675813decf2` |
| `MCO-ACN-0002#L1` | Anticipation | ACN | WAVE03 | `210484dc4f4e777f61ebe469ba7f995a9a0942082a7f16d0a94bdbedfba28256` |
| `MCO-ACN-0003#L1` | Follow Through | ACN | WAVE03 | `affe85dfef22a241e98842405a7852280a304ce8964d1e1582b3e171863f5650` |
| `MCO-ACN-0004#L2` | Screen Geography | ACN | WAVE03 | `ec53ea97fc31bf6f9557ff9c47cf369e32c5af86159879f3ff5159831e0f129c` |
| `MCO-ACN-0005#L2` | Travel Path | ACN | WAVE03 | `dc12225daffddfa9feab0216cd160c4fa11fc721538d74a309403d2725bcdf45` |
| `MCO-ACN-0006#L1` | Match on Action | ACN | WAVE03 | `4f59b793369d6c00cda90171e5564f27e0f7da68b71504e5335dc4409b810484` |
| `MCO-ACN-0007#L2` | Perceived Weight | ACN | WAVE03 | `d3cdcb5cadc6508b5fe83e819f173ecd95f4bd1bd43f9ec7134bbba1921090e0` |
| `MCO-ACN-0008#L2` | Staged Yield | ACN | WAVE03 | `a2597db01b22950fb3ffd17c2394d4662fc19890172c193a14b578bacf6ee06c` |
| `MCO-ACN-0009#L2` | Environmental Response | ACN | WAVE03 | `92d773633bc4430ea5b1e3c8219239dab344eeb68277d02fd644b03e4b906acc` |
| `MCO-ACN-0010#L1` | Secondary Action | ACN | WAVE03 | `d7c618fdcd8802040d1b200dad38623c418d7236fa07f1131935e646f01d006c` |
| `MCO-ACN-0011#L2` | Character Consistency | ACN | WAVE03 | `ac8bebb0230d10614b38f938d533b6cfd4cac7f8f4af51e1ed3bdd6c807d7124` |
| `MCO-ACN-0012#L2` | Prop State | ACN | WAVE03 | `6b704d45566b697f0a4acf37394a78a8e65e346fd2590a788fd6c25859842aa6` |
| `MCO-ACN-0013#L1` | Group Blocking | ACN | WAVE03 | `584e13015e7c372d6c589497278af4bf3ae9149337a2341333bc19a3d0dc930f` |
| `MCO-ACN-0014#L2` | Partner Distance | ACN | WAVE03 | `44f2557d0ee6a6c4999a70a3be9395d26a715725a5623667c70f7613a18ec5ae` |
| `MCO-ACN-0015#L2` | Action Punctuation | ACN | WAVE03 | `1f9404a0dcdbe93a52a433823127aebf848f823533d71beffbacfe5022fa8f72` |
| `MCO-ACN-0016#L1` | Synchronized Sound Accent | ACN | WAVE03 | `d2ddea802b5469029f2f4ed99e739269622b68e17592b5c9747e65c5db006807` |
| `MCO-ACN-0017#L2` | Held Pause | ACN | WAVE03 | `f9a918c38459439c6ff553be6bd2fa5057b7c7a59a08f5d3a21c66a4ccb69e8e` |
| `MCO-ACN-0018#L2` | Exit Line | ACN | WAVE03 | `81f208c4e2003c3c109ba9b935c9552986bb06b0f11b265092f36e8523d6da6a` |
| `MCO-ACN-0019#L2` | Re-entry Match | ACN | WAVE03 | `04523a147daca2d47783243ccee97a094151f6966f74ffba65c0dada512b0c79` |
| `MCO-ACN-0020#L2` | Tempo Contrast | ACN | WAVE03 | `b2d862305d5cd67bba6cce402d4e8698365a339bee72071dda9a87a5d5a36a4b` |
| `MCO-ACN-0021#L1` | Recovery Pose | ACN | WAVE03 | `170b80b978c2474db1c0cdcefcaee053d4cb8a54d756ad722feb11251f7535b4` |
| `MCO-ACN-0022#L2` | Closing Tableau | ACN | WAVE03 | `b2fd8a6450de503bc2e6af72ca95e052e6cd7fab109a7992f7ff9f7d74a0bc78` |
| `MCO-ACN-0023#L2` | Reference Constraint | ACN | WAVE03 | `f48451cb28f1fe213ab4015908a75c2b55e19e7d715e76522e09f123654ce682` |
| `MCO-ACN-0024#L2` | Offscreen Arrival | ACN | WAVE03 | `d21d33aa49b9e5f4cd24291325d8f8030ae2ff5eee97a4a931b99b9f34ff891b` |
| `MCO-ACN-0025#L2` | Staggered Group Reaction | ACN | WAVE03 | `b8402281f1ea216d628996180c3f55a756223a8346249bf8e729fdcdd43c4939` |
| `MCO-ACN-0026#L2` | Camera Clearance | ACN | WAVE03 | `932f0778693e2557c930747b9ed2257cbdf56c8044d63e8601c586870c5a3401` |
| `MCO-ACN-0027#L2` | Prop Insert | ACN | WAVE03 | `f29f52357e4112d2427ac6bb2068957bb5690cc5bda56ac4a879c1b974ad87a2` |
| `MCO-ACN-0028#L1` | Overlapping Action | ACN | WAVE03 | `3abd05b5befd9a058f5cf59444aef4a6f6f6818559dcd1efceb806c46d7b157c` |
| `MCO-ACN-0029#L2` | Narrative Button | ACN | WAVE03 | `393413cb737dc6db8c4e42f46d700a01efdb977f8dc4a01d211c0a434883cd17` |
| `MCO-ACN-0030#L2` | Staged Impact Illusion | ACN | WAVE03 | `2279a74dcf34fd191511ea4dadc3e929f4f600c843d38cfc1ca57014d2344419` |
| `MCO-ACN-0031#L1` | Arcs | ACN | WAVE03 | `860a523cb4a62bb3801cfb0f5464ee718c8230ac60d5c418cef56a8b7e4987b1` |
| `MCO-ACN-0032#L1` | Staging | ACN | WAVE03 | `a690e0021a8013c072375720fd2d56b44cd4ea889e94bc6076b5c020103855e3` |
| `MCO-ACN-0033#L1` | Axis of Action | ACN | WAVE03 | `89177bbadf0cbfb9ad49a5ec12585b9d61a4445ca580b83ed5343a054f9800e1` |
| `MCO-ACN-0034#L1` | Timing | ACN | WAVE03 | `d70ed369366c4bf2d87e39bf155caea31ed36316e10cc7baa18e3e58a3a334c3` |
| `MCO-ACN-0035#L1` | Slow In and Slow Out | ACN | WAVE03 | `cfbc3f57ccb96228539c9e8c4f3a50af97d68016060d9bc49b1a6ea91786bf6a` |
| `MCO-ACN-0036#L1` | Screen Direction | ACN | WAVE03 | `9c45c633c17c9e33291fd113c388a6a077e2b5044b890e1e5dcde8d7ec87bedd` |
| `MCO-ACN-0037#L1` | Offscreen Space | ACN | WAVE03 | `a4cb05bd15fad51766b4ae738ee674dd4f78b205695c2b5035552ee60910be8e` |
| `MCO-ACN-0038#L1` | Insert Shot | ACN | WAVE03 | `ce8633cd870baf61526c4748ef42e8a26cd4fc535e95cf9d645b2343020b63cc` |
| `MCO-ACN-0039#L2` | Reference Motion Constraint | ACN | WAVE03 | `4b67f3c9c324da3618e60a8c8f77ae8f7ca472f62f70723a7280a3a3f6041291` |
| `MCO-ACN-0041#L2` | Prop Continuity | ACN | WAVE03 | `ba7be74c22662f15f767280d76d4b9a13e418f810a7c1b7d455d550674e2a42e` |
| `MCO-ANG-0003#L1` | Eye-level angle | ANG | WAVE01 | `27dcc6ddef225918dec323f0f39142c024a4dbbacd0825ea90e2650265a18f10` |
| `MCO-ANG-0005#L1` | Bird's-eye view | ANG | WAVE04 | `707a3778457ff371943c0f783502946cc3fa8aa45cf376e544224753a3fc74ed` |
| `MCO-ANG-0006#L1` | Profile and three-quarter view | ANG | WAVE04 | `90936e48962ad54fa9ccbb290eac5e06c5ad7769424cc245ba7b45dca6c6be70` |
| `MCO-ATM-0001#L1` | Atmospheric haze and light shafts | ATM | WAVE04 | `12aa4bde00ee7414e9185f2362c94c23e498974e577c801788e9d5443c7787f8` |
| `MCO-ATM-0002#L1` | Fog | ATM | WAVE04 | `e88567d4184eb9bbae921ca243ef95d649b09f26602d6b0ad17d2b237e7701c6` |
| `MCO-CAM-0001#L1` | Pan | CAM | WAVE01 | `37829daa765b66c1ca10efdb97d44598480e1e033d75f6af8009e9d339c999c2` |
| `MCO-CAM-0002#L1` | Tilt | CAM | WAVE01 | `d9ee2aea164771ef2677975c6d384cd31d2fa22d3a644cc18d23d7cfcf34b0ea` |
| `MCO-CAM-0003#L1` | Dolly | CAM | WAVE01 | `ff5519d54ba0ea55c6e65e21c35d09939cbdca9c6b7ef1e2df64b55d792d5343` |
| `MCO-CAM-0005#L1` | Zoom | CAM | WAVE01 | `74c2cf4e9fc27cb8360d17e3c3c728ba5c7436ed6222e2a870f5209bbf59fe82` |
| `MCO-CAM-0007#L1` | Stabilized body-mounted camera shot | CAM | WAVE04 | `5dc7ed9eecdda8035f226b3b7337cca3f4bd0c6e624553d66b2de262af02bfbf` |
| `MCO-CAM-0008#L1` | Whip pan | CAM | WAVE04 | `febe139c9df569a26ac55599762eebfbb6b3457449c284751371d50ae2ba8a20` |
| `MCO-CAM-0009#L2` | Dolly zoom | CAM | WAVE04 | `48e876e5660d12eaae20ff20632e2ff8627001ccccf2b8f836b3b77f489170d0` |
| `MCO-CAM-0010#L1` | Orbiting camera shot | CAM | WAVE04 | `c94a9bfdae7d10c57e1a1c9bfedc1d0a1a90ba93beba525c2c1ff9e4bb8b81dc` |
| `MCO-CAM-0011#L1` | Locked-off camera shot | CAM | WAVE04 | `ac2988de261ab2c607949c5953aaa66b0d37c504cc7a0c390dbd91850227a072` |
| `MCO-CAM-0012#L1` | Aerial camera shot | CAM | WAVE04 | `2ed48275c9ae07e5081f9f7ba39584ce8c1d8c4563f54c2a95edb22631c90944` |
| `MCO-CHR-0002#L1` | Eyeline and gaze direction | CHR | WAVE04 | `09f9e83ee0b8f5b439931534a2ea8fcc9abc79aa25aec82dd23368bf32fdd2ad` |
| `MCO-CHR-0004#L1` | Character business | CHR | WAVE04 | `267d74a975bd90a64eeccc2597933b377cc36dc6d5e1e6be20cd99d484055739` |
| `MCO-CLR-0002#L1` | Complementary color contrast | CLR | WAVE04 | `8015246b1b1f2e3ebfd536bfd590848d042daead1b96a92aadadd2015a551ea7` |
| `MCO-CLR-0003#L1` | Bleach bypass look | CLR | WAVE04 | `2c8e21d931a76ec424fb99cd0ab470680544527dfec79d9f1b26c98164dc76a7` |
| `MCO-CLR-0004#L1` | Film grain texture | CLR | WAVE04 | `ed2abd3008b243d6a5e3a19f0aac986f91fde75b43dad1dda2cf658fc2b75c3c` |
| `MCO-CMP-0003#L1` | Rule of thirds | CMP | WAVE04 | `fe7bd1674c0dbed07d269c1c9df8ee4dc57d86537df0891d6f3dcf5ecb154139` |
| `MCO-CMP-0004#L1` | Leading lines | CMP | WAVE04 | `681deece3ee186000238f4982f93d5e911d66ed305815c70ba325674fe7e56ed` |
| `MCO-CMP-0005#L1` | Frame within a frame | CMP | WAVE04 | `3d8dc35d09f521736a51ca447552f49e4a518d7ef64c76cfaaf6eef73471266e` |
| `MCO-CMP-0006#L1` | Headroom and lead room | CMP | WAVE04 | `2d3bc5ae3312ed306c6eed15b49e7074950076b317f0e4e09cdac19eb0ae6ba2` |
| `MCO-EDT-0004#L1` | Match cut | EDT | WAVE04 | `cf03156aafe007c7fd0b9de353cd0903a1747eebaa7ae9af864325aa405872b5` |
| `MCO-EDT-0005#L1` | J-cut and L-cut | EDT | WAVE04 | `6d44d1b9fbd52826e21fd0f4bfff85ad67b35249030d58e07c17bc3a1c2dd7b7` |
| `MCO-EDT-0006#L1` | Jump cut | EDT | WAVE04 | `3e731e94df8e9c064a612611afdbec4f0b35ec54df3024f26cb1f6ddee29b93d` |
| `MCO-EDT-0007#L1` | Smash cut | EDT | WAVE04 | `aea50d5ec444e057a3bd477e8859abaf5f1fd2350f00c569264f2b62cef882bc` |
| `MCO-EDT-0008#L1` | Fade | EDT | WAVE04 | `1660a47bb85659a27557f9f03232ab96bbd40bfc968b71d377f697cef69a56db` |
| `MCO-FRM-0001#L1` | Long shot | FRM | WAVE01 | `ab007591181abf19650d672e63ce65088091abbccb2758daa859d60305751469` |
| `MCO-FRM-0002#L1` | Medium shot | FRM | WAVE01 | `f3f0719fe69d98f0ed2d41813fadadc766e1df8cc141e17014154d493ad4393c` |
| `MCO-FRM-0003#L1` | Close-up | FRM | WAVE01 | `1ff902ba1f41d67968664cc97576a22e5270f757ea1bd4206830d4e719b31edb` |
| `MCO-FRM-0004#L1` | Extreme close-up | FRM | WAVE04 | `2b5bd54ea9e4329dd1153cec36938b509cad1ff531c75dcfb4f09328579dc535` |
| `MCO-FRM-0005#L1` | Over-the-shoulder shot | FRM | WAVE04 | `dc6dcdad118f62afa6584bdd20074aa14f3ce48945edecf844be7066b0f058ef` |
| `MCO-FRM-0006#L1` | Extreme long shot | FRM | WAVE04 | `f4429a6d1c8b7a3dce883219812398e651c56f955ca2a37a2e9337cb85d2d5a2` |
| `MCO-GEN-0001#L1` | Film noir visual style | GEN | WAVE04 | `4fd5f689d02f5c0e51294cfc88b8a3c00bdf7129b3e21acb0cba1937f6bad8c0` |
| `MCO-GEN-0002#L1` | German Expressionist cinema | GEN | WAVE04 | `c1bf61da96c9e292f2fc7e89ee9502de35bf70d82e38b5895fa658eaf2931645` |
| `MCO-GEN-0003#L1` | Italian neorealism | GEN | WAVE04 | `2fead53559cd06a17195d6f2cbbbd16172b609add67d8070c646930eecb786ce` |
| `MCO-GFX-0001#L1` | Kinetic typography | GFX | WAVE04 | `3e586cc9531a083ac63788d6d5f3ed3257daacc1ab6892da4dc14132e22462f8` |
| `MCO-GFX-0002#L1` | Parallax layer animation | GFX | WAVE04 | `ec1413f07d92ed1f0809fd5256e2b5dadbbc484caf6209ac0a4e650bd53d8c1d` |
| `MCO-GFX-0003#L1` | Title sequence | GFX | WAVE04 | `4274e23263f2c5548e430830e87074651ae2e3efec864e3df8ef171994002fac` |
| `MCO-GFX-0004#L1` | Particle system effects | GFX | WAVE04 | `7d44e51a22da6e4e0c8134c8b47d7a7de800fd3f0d1b4a0cf568c3e1970df7c6` |
| `MCO-LGT-0006#L1` | Motivated lighting | LGT | WAVE04 | `5bef8abead324234a03322ade6a2e5730720007d7fb72d10da36f45edc26ccca` |
| `MCO-LGT-0007#L1` | Practical lighting | LGT | WAVE04 | `9d93ea15c1ba47850baf5b299f3f012aaeba751d38d8f65a12b8876b4b83921d` |
| `MCO-LGT-0008#L1` | Backlight and rim light | LGT | WAVE04 | `c171005c539d79af0eefdf6f71d3304611165ed9c5f72346f4d02a6434173cef` |
| `MCO-LGT-0009#L1` | Hard and soft light quality | LGT | WAVE04 | `b5e14a786ac7c0644189c7ee770a310aa35e15659ab289cc9545cb90335284b1` |
| `MCO-LGT-0010#L1` | Silhouette lighting | LGT | WAVE04 | `a8ad9a8d36303d68456f5537aa56c3f7c538e75159589652da4688d1891f9272` |
| `MCO-OFX-0001#L1` | Rack focus | OFX | WAVE01 | `462465e44cec6c2f0bb391ade68aba13af7007fc5dd8555f250ebfedcbe57b50` |
| `MCO-OFX-0002#L1` | Lens flare | OFX | WAVE04 | `e2857e878484777b3671fb520e7060aea16d4bd9d9cf0a3bda732f2d5ed59138` |
| `MCO-OFX-0003#L1` | Bokeh | OFX | WAVE04 | `b1eeb366c91ca485eb63b923a3ec22de02241010c7d915091c53b351b08fbc10` |
| `MCO-OFX-0004#L1` | Motion blur and shutter angle | OFX | WAVE04 | `7dbe41ef09b07269f84214c9cd1fa086f3263cef4a60a7dd6bb45fe6f3e75c8c` |
| `MCO-OFX-0005#L1` | Diffusion filter glow | OFX | WAVE04 | `073de05a2bd611d3c2afee1fd03ad7d947d2281129c3151b227beb0f1e36b53e` |
| `MCO-OPT-0001#L1` | Depth of field | OPT | WAVE01 | `86c3890cd694046225d0aadff01bc8a01a846258666fd9a703545acfb281c08b` |
| `MCO-OPT-0004#L1` | Anamorphic lensing | OPT | WAVE04 | `0cf549a37fcfba858d89aa9ad205510c0326a29080a93da7b7d425a04d96fef1` |
| `MCO-OPT-0005#L1` | Deep focus | OPT | WAVE04 | `0e2b2f3245a2d5aacae896407721e5b7560adea248c9ce3634693c6852ee207d` |
| `MCO-OPT-0006#L1` | Split diopter | OPT | WAVE04 | `932caadb6a0e17e7e1fcf45a04c6bbaca346fb00d44ccbf0679c230813103b73` |
| `MCO-PRD-0001#L1` | Costume as characterization | PRD | WAVE04 | `f8f68e94be0d47bde8b0fa141f090942b0ccaeb3106126e9b3090d96ea52c98a` |
| `MCO-PRD-0002#L1` | Set dressing and props | PRD | WAVE04 | `f8b7c5af37ab6db391560eb8fa9e8ef6a65f4dfd63c1adee77a28ac0eb9fef1e` |
| `MCO-PRD-0003#L1` | Matte painting | PRD | WAVE04 | `9e6916fd2ea635aa0c938f0293c4a378e3c58f8269786c5f8065218ca86a66fe` |
| `MCO-PRD-0004#L1` | Miniature model photography | PRD | WAVE04 | `3dabce5c00492cb10fa37e3110813ecef7329a42dfbd57326caa4e3017d0d69c` |
| `MCO-SND-0003#L1` | Foley | SND | WAVE04 | `8dc16cf39b469964cc4ba03e5e3fc75bcfc96392808396ddcdcd81c8f7dd043a` |
| `MCO-SND-0004#L1` | Sound bridge | SND | WAVE04 | `2fe86b1fbea05b7af7ef6e72b0f04c1ebeea79069cf99737dca56707011a1a6d` |
| `MCO-SND-0005#L1` | Contrapuntal sound | SND | WAVE04 | `eeb39ec97cfc1e1440888f4bda61565f960da55057807939ee77bfafa805ca22` |
| `MCO-SND-0006#L1` | Room tone and ambience | SND | WAVE04 | `901e3b6ece9dc29c53aaa190de9f19576d77d42d93adc68c69b70a89c7fa1e41` |
| `MCO-TIM-0001#L1` | Slow motion | TIM | WAVE04 | `39cfdf7a55bb3539f8ae42b4d5f76872bc2fcfe2f3563a5e147956757a0c3a99` |
| `MCO-TIM-0002#L1` | Time-lapse | TIM | WAVE04 | `7d458dd0de2ab3bbaf72495c7bfc082cfe71e1dce7572ab93e33518d4a6a6c9a` |
| `MCO-TIM-0003#L1` | Speed ramp | TIM | WAVE04 | `c9c97548f189c7fb1981aace3544eeed42c64eb01683bafac6f0533df94a41d1` |
| `MCO-TIM-0004#L1` | Freeze frame | TIM | WAVE04 | `5ebe71b481023ba506133826a379bc40e6e66e1b3d9f0639e4afc8418badb047` |
| `MCO-TIM-0005#L1` | Reverse motion | TIM | WAVE04 | `0819b191c92520ca5e8e2b9cc75a374252b9f0233479342ba1465c4d0d09046d` |
| `MCO-VIR-0002#L1` | Forced perspective illusion | VIR | WAVE04 | `53f14f9ea7ceed62de3de8317e54b74753e5ec9a5ef3336aa07d3d301d678cb0` |
| `MCO-VIR-0003#L1` | Hyperlapse | VIR | WAVE04 | `cc96054657920dfe7431764e819ee486d5b1db3280fb1c783de44f1e5302c425` |
| `MCO-VIS-0001#L1` | Establishing shot | VIS | WAVE04 | `0c9ad410467fef9d31b8d4c27a2541cd343f92d5a9d3bbb7c9cf95877ecc62a8` |
| `MCO-VIS-0002#L1` | Shot/reverse shot | VIS | WAVE04 | `3636a42f92665f9665f65a0bdfe49e3a06d6da8adc0296d5f316a4d4af418ee2` |
| `MCO-VIS-0003#L1` | Reaction shot | VIS | WAVE04 | `cfa33be33686797cc348d6a1c41481592c8adf8729280d3e291eb6ab250e8327` |
| `MCO-VIS-0004#L1` | Cutaway | VIS | WAVE04 | `3f28a1dad5881e3b75bd154f91f0e8d0d42f0cc3988f8f1f4888469f15336cad` |
| `MCO-VIS-0005#L1` | Point-of-view shot | VIS | WAVE04 | `61fb781689fc49f00d9f9d71e4ad51f08f0bbad75f7702a72fdc182274145d62` |

## Group B components (deferred)

| Component | Term | Wave | Component SHA-256 |
| --- | --- | --- | --- |
| `MCO-ACN-0001#L1` | Action Beat | WAVE03 | `dc6717f2cbf62d479f07919be5832b60aa90524f2c8ed8f070b44eb8ad063927` |
| `MCO-ACN-0002#L2` | Anticipation | WAVE03 | `b43c86960ca03434290fcfd687e927ac9001ba6858aec6e4c45ff3200482e4c4` |
| `MCO-ACN-0003#L2` | Follow Through | WAVE03 | `8636724d78d748a2da726da2279d83b64070bcfba6eba11d25766b10623038ba` |
| `MCO-ACN-0004#L1` | Screen Geography | WAVE03 | `7071031ef51c20de502d06c0c7857b6a3281f6ce543f255bb8ff6024d2c6b8fe` |
| `MCO-ACN-0005#L1` | Travel Path | WAVE03 | `42ed74ba1e36865342e0594c3e47cf682731d54f1e8aa0343afc1bf9dab1298c` |
| `MCO-ACN-0006#L2` | Match on Action | WAVE03 | `973bb67c6b3e3800ccbb9ed6b987f809cc3f7a859f39f2f45dd85c8f391b8842` |
| `MCO-ACN-0007#L1` | Perceived Weight | WAVE03 | `4c372dcb7ebdc4b970b6204a8652570c29ea2a1bf46a490e8647dd9cd9fd830c` |
| `MCO-ACN-0008#L1` | Staged Yield | WAVE03 | `c6098e23584f3293ec01a7e945f8386afde72e2af0b9022d2ea02e049fbfb9fb` |
| `MCO-ACN-0009#L1` | Environmental Response | WAVE03 | `061aa729807ae2892e19997407f1b2a10e2e0998ec78b9215a0b2ec0e326134d` |
| `MCO-ACN-0010#L2` | Secondary Action | WAVE03 | `4c2c0b8e109d2083e70750ab689903c2cb879c2615150837155f5ce03b7f999a` |
| `MCO-ACN-0011#L1` | Character Consistency | WAVE03 | `61d70e30f9cc06a7ab428d8a650ea6938242a75c3e326405589b827448a24059` |
| `MCO-ACN-0012#L1` | Prop State | WAVE03 | `1e185b3738c8c9965365b86a1669896e126b4aab5a6e9da36b0dc543a547d20b` |
| `MCO-ACN-0013#L2` | Group Blocking | WAVE03 | `1c0242b770cafa825c36dcbb301e04070cb4b21f1fb77997d23aeba5fb691119` |
| `MCO-ACN-0014#L1` | Partner Distance | WAVE03 | `23481d2571ff2ae97446130826e7af23284ee0b8322b01b3665e3554b41f6013` |
| `MCO-ACN-0015#L1` | Action Punctuation | WAVE03 | `c5efb93d74450fbb3898297b35b146550d9d712430b252d82d079fa712f02f9c` |
| `MCO-ACN-0016#L2` | Synchronized Sound Accent | WAVE03 | `f49a0108f97ace5e068ac4817c964ecae4bf8585a01f1df6e369ee17c840eb10` |
| `MCO-ACN-0017#L1` | Held Pause | WAVE03 | `14f8fcae74172e7f41f123dc9d07fd6db89309892d3e2188f17b6dc63b1143ad` |
| `MCO-ACN-0018#L1` | Exit Line | WAVE03 | `08dde3934c20f873f60d343a14e277af42bab603550a91b36da260f0d7c1843e` |
| `MCO-ACN-0019#L1` | Re-entry Match | WAVE03 | `9aa97990d3b7a4df826e445ff64010238e0b49c06d8cffae980e8ba851eb14d0` |
| `MCO-ACN-0020#L1` | Tempo Contrast | WAVE03 | `f31f01bd8142bb9bba62dc7ace9a1149bd96689d574f75b798f0e57f72cddf46` |
| `MCO-ACN-0021#L2` | Recovery Pose | WAVE03 | `ebe527cf7e2b28ee0f28fbd70e671924549ca2c72edb93ec8247fe49e9d34579` |
| `MCO-ACN-0022#L1` | Closing Tableau | WAVE03 | `4881c9b5ad30f00724d3ec37107518b2da09e3b58b8eadc301d1a833cfabe3fa` |
| `MCO-ACN-0023#L1` | Reference Constraint | WAVE03 | `d976f6e8d98dc5a7f02c88d5b2f5064932e524ade7d5015fcd3ef8ba1628cfc7` |
| `MCO-ACN-0024#L1` | Offscreen Arrival | WAVE03 | `1643a65fbc1e50c7a411298ab1c3c23c43433ba1a6354d63d0c801001100d481` |
| `MCO-ACN-0025#L1` | Staggered Group Reaction | WAVE03 | `313657633bb7faeb5cb1184ad84f53ff3191adf76bed2eb95aee899b350f702e` |
| `MCO-ACN-0026#L1` | Camera Clearance | WAVE03 | `1cf9cc03811f7fcfc0cc5e07674ed75f9d2553b4f8c235edfbf3b7c02aa50bfc` |
| `MCO-ACN-0027#L1` | Prop Insert | WAVE03 | `10e896d15cf88815b35445cc67253fa2f1cc2187747c3329c1246212bb00859a` |
| `MCO-ACN-0028#L2` | Overlapping Action | WAVE03 | `f402e4d2c1060968f17e05db9b473c6b063f3bb2eed389f0263d3a86d47be5c4` |
| `MCO-ACN-0029#L1` | Narrative Button | WAVE03 | `3145ca5c6fdcf3c3e6e473d202f53057ddad788f9f30d2a11a9862d1e41fd0f4` |
| `MCO-ACN-0030#L1` | Staged Impact Illusion | WAVE03 | `a8fc1f424484f5c5219aef2e5e2daaea7c5e38e58876f805706772acaeb88bf4` |
| `MCO-ACN-0031#L2` | Arcs | WAVE03 | `27ab0614bd4d314fdee5ddc9767504fe8f65e7f4b76258bc88edb2d182c71659` |
| `MCO-ACN-0032#L2` | Staging | WAVE03 | `d97cdfa316328877e654580fa1b54b4eb4f5b08cb5b1f60d22730df06073a1f3` |
| `MCO-ACN-0033#L2` | Axis of Action | WAVE03 | `7bcea89e9d5cace59ab669c479594d7cb185e4a9635f783577374372ebc61d1d` |
| `MCO-ACN-0034#L2` | Timing | WAVE03 | `41568fb50146e39f6ddf45dff54e588e0a012a334302a14425b665c94f113c2e` |
| `MCO-ACN-0035#L2` | Slow In and Slow Out | WAVE03 | `9126c77a22ef94bef161aaa67349f3242b3dbd7793fce2cbd7948994d0055dd9` |
| `MCO-ACN-0036#L2` | Screen Direction | WAVE03 | `532aac28c4b0c00885ec20cb028dcb32f625b9df5cdf1cbca149ee8375f42b00` |
| `MCO-ACN-0037#L2` | Offscreen Space | WAVE03 | `24f82094b94451d05ec164d4d2f6fafd6b96af7ccbddef45e54c8926a8099a4b` |
| `MCO-ACN-0038#L2` | Insert Shot | WAVE03 | `0ab48c77f9109db31385facdcf5f38c96e4e3286f025aa7fef33845f6c460d77` |
| `MCO-ACN-0039#L1` | Reference Motion Constraint | WAVE03 | `c1dc84302e1f756eac7e08ee60898b93a746098f93cacc11063139e2c87fa464` |
| `MCO-ACN-0040#L1` | Compositional Visual Weight | WAVE03 | `45d2135647b808babc174c5517eb532f8a6221ceafcead206def2f3bc7171cc0` |
| `MCO-ACN-0040#L2` | Compositional Visual Weight | WAVE03 | `316fc1128314e6261c33f9164f1f8c84f9375dd86047c92b91f7500d8bbb974b` |
| `MCO-ACN-0041#L1` | Prop Continuity | WAVE03 | `29d52b6c4f1af94ab01af93b38b123b9ec5671a7987728c951258f1fbca3142a` |
| `MCO-ANG-0001#L1` | High angle | WAVE02 | `7f7269df1d398517521b9def1633be91ce3e93fafe8145afa40cedeb2e1b60b9` |
| `MCO-ANG-0001#L2` | High angle | WAVE02 | `b1a70c134762170f89140e7319b8a2371cd402394010063eb8fd1dfe40c6a212` |
| `MCO-ANG-0002#L1` | Low angle | WAVE02 | `ac2577aee2940130af1d245d5db07b26040611d232c68468213cd0f5753e1a04` |
| `MCO-ANG-0002#L2` | Low angle | WAVE02 | `8d138d1aabae4e7700c3c889c917f4c53334e6e11b4f31580ef26813b35ce4cc` |
| `MCO-ANG-0003#L2` | Eye-level angle | WAVE01 | `6f064fa8478d2e1b625f85568d39364c3fd595f131ad409e0624e7790299ac10` |
| `MCO-ANG-0004#L1` | Canted angle | WAVE02 | `694f414c529f717672ff115f3644beb317b12409609d9146aaee7d5d75d0f383` |
| `MCO-ANG-0004#L2` | Canted angle | WAVE02 | `a2abe20d3e893f7bbefa7c40b4408a17dc7a1c6e62f34c9c02de4c3a8d6a500f` |
| `MCO-ANG-0005#L2` | Bird's-eye view | WAVE04 | `c8b5266781e8d30800bb0ba38b96c4036dbe1c2ffa9e5056270dc51d6ec0ec50` |
| `MCO-ANG-0006#L2` | Profile and three-quarter view | WAVE04 | `9c9844810a3afb0142ee2c040f5b61b3169332b2fd189f4b8367d09d7d562ce2` |
| `MCO-ATM-0001#L2` | Atmospheric haze and light shafts | WAVE04 | `350a40664d7a84b8e3f4cc5178b62d98dfb5686a8e56253bb7cc81288b118206` |
| `MCO-ATM-0002#L2` | Fog | WAVE04 | `4f1cf133ad82d58a61a2ce0a4261e0522228ba7ba486de6a989406a4d42d3328` |
| `MCO-ATM-0003#L1` | Rain | WAVE04 | `bd849a68e46c55abf58fbbb77390bad6b181d54989f7fc8cb9c40c489bb9ad01` |
| `MCO-ATM-0003#L2` | Rain | WAVE04 | `ed113fae338d7644e6218c4a5e10b4cbc3a4bae35af0f3e4f75ecbb090b0269c` |
| `MCO-CAM-0001#L2` | Pan | WAVE01 | `ab1719c470e88950825a9dd416582dc12d326e5d417c8ace0a70e75b0f6d32f0` |
| `MCO-CAM-0002#L2` | Tilt | WAVE01 | `9780f53671f411ef4815ee6a4a1fb47930c501d1984fc08f604aa148828a9320` |
| `MCO-CAM-0003#L2` | Dolly | WAVE01 | `50b1c79cf1ae4f3bf299459345f6c49ed15a3011f894bc24c691708ab111ad98` |
| `MCO-CAM-0004#L1` | Crane | WAVE02 | `29ebe9dfb3dc3f24d74d25315dab3352f78c8fa76831f981ac21f738b1923039` |
| `MCO-CAM-0004#L2` | Crane | WAVE02 | `84179a7c26accfb87f4777478937cdf5c001d174085e7755e026bdd93d6428eb` |
| `MCO-CAM-0005#L2` | Zoom | WAVE01 | `61336ec1fc3c137c7647a6210841fa7e0d8b68c43c4a3fdccbb303dcf2366711` |
| `MCO-CAM-0006#L1` | Handheld | WAVE02 | `54d9d4259c82888139e26bcec1319a05709b83aa870e786f250461691d48c689` |
| `MCO-CAM-0006#L2` | Handheld | WAVE02 | `a5c4c56fa4d81be502edaf9930de1de978962536cf4c212fa7f2cd434680581f` |
| `MCO-CAM-0007#L2` | Stabilized body-mounted camera shot | WAVE04 | `e9f6856a16785da96f230cadf1a5bce8818c42fd8e139eaf8edb01ba8f2d5519` |
| `MCO-CAM-0008#L2` | Whip pan | WAVE04 | `acc183bbad1bb099526d0af47caf9c364be0b83caab448585c3b7eb9b87317c9` |
| `MCO-CAM-0009#L1` | Dolly zoom | WAVE04 | `63e96fc55d55373968af6a6940bca8d94a0d5ca42c5923883ec3b457cee237f8` |
| `MCO-CAM-0010#L2` | Orbiting camera shot | WAVE04 | `fb1a80ac8ce5ce4eda00e65b35469143df265ea54dd52fcf961205baedd54512` |
| `MCO-CAM-0011#L2` | Locked-off camera shot | WAVE04 | `369e3614d2a520af383bafb635fda6c2079ba8fb3f2cbed7bc063e27804573be` |
| `MCO-CAM-0012#L2` | Aerial camera shot | WAVE04 | `f1dc3d5aaf490d5b4f06a0508cdb047dc8f249cfd4f6a135eb274beeacfa5de8` |
| `MCO-CHR-0001#L1` | Naturalistic screen performance | WAVE04 | `48fe2c0470099c3cc6243765710a24a20217ce992cb8723db9734d51408063cc` |
| `MCO-CHR-0001#L2` | Naturalistic screen performance | WAVE04 | `1066bcf9bb899dd0b3751c45366dbd1ee1bc974f02342eba4d30c850a01e46b5` |
| `MCO-CHR-0002#L2` | Eyeline and gaze direction | WAVE04 | `8ebcef1f7ff2a75f53d99db79ab7cd0565b6caeef23e0fe631052b0ea297598b` |
| `MCO-CHR-0003#L1` | Stylized performance | WAVE04 | `2f92fec81cdbdaa89807ae718169804af35a10acbad27a9930c8daba41d18300` |
| `MCO-CHR-0003#L2` | Stylized performance | WAVE04 | `5dbb9dfbbb3faf9e1cfded1163b644719c9fe2557af65eea2c14b4b347ee7c7c` |
| `MCO-CHR-0004#L2` | Character business | WAVE04 | `ebfcdb1210f2dadaf116862b4e3390ecae0288a5017b71930e3d42edfc8e8088` |
| `MCO-CLR-0001#L1` | Color temperature | WAVE02 | `09182e9e78efcb4664bd1cb292ff731602e2ec806d73df2a2bf1297cbb68ccb4` |
| `MCO-CLR-0001#L2` | Color temperature | WAVE02 | `d28400941a3405dbfa002a1e1658c65fed21b55a863f4e43f06d8774248057cf` |
| `MCO-CLR-0002#L2` | Complementary color contrast | WAVE04 | `3e7061b3658f5631fc06db5aa62870aee9c961fb71e827b049792505f1ea77b5` |
| `MCO-CLR-0003#L2` | Bleach bypass look | WAVE04 | `383d622f897db597f4d648318408bcf7377a67aecb452c3175f74effc2dbf22f` |
| `MCO-CLR-0004#L2` | Film grain texture | WAVE04 | `19ff5d26687cf8a2fc4b11e37b571138ef74d193ebf262209151845546a6479e` |
| `MCO-CMP-0001#L1` | Tonal separation | WAVE02 | `921bc66b30d7aeece077fb8434336bc4455c688f7ac32af03250778e6061a42a` |
| `MCO-CMP-0001#L2` | Tonal separation | WAVE02 | `ca6b9a6b183840b99ea878a76e6e952e0714a86419ebc85d443f68a2e9535e8e` |
| `MCO-CMP-0002#L1` | Aspect ratio | WAVE02 | `5246b7a8d5d6244de421c2718db4e1451084313f111a1676586521f9acc8dae6` |
| `MCO-CMP-0002#L2` | Aspect ratio | WAVE02 | `eb2ba29c4d27a0abc9e3d9547484242735c497b769edd0419e84d21be5cbfc02` |
| `MCO-CMP-0003#L2` | Rule of thirds | WAVE04 | `b5e120f3427f9d0193cfffea7e2ecf13895b45b99d0b3964e3bf56c8dd14a861` |
| `MCO-CMP-0004#L2` | Leading lines | WAVE04 | `3b8c11fcf9283baddcfb4e70362b621aeacc0246e34706e344f1250e3f6d1aa9` |
| `MCO-CMP-0005#L2` | Frame within a frame | WAVE04 | `3beee7a1af468c2c8713c43f80a46f3d93f537f73e463fc27f94605ce2300c4c` |
| `MCO-CMP-0006#L2` | Headroom and lead room | WAVE04 | `217e7ee888510aa1522093a9b42136f4a1090adf708f9ebd74c3e539fbfeef9c` |
| `MCO-EDT-0001#L1` | Cut | WAVE02 | `dedbb70be58bad48650673e606438e6ebd9205c05da25ff53613852169020b4f` |
| `MCO-EDT-0001#L2` | Cut | WAVE02 | `f9b695eb05965a57720dd4c394ef8485a56818d0c54b616302a84485676268b4` |
| `MCO-EDT-0002#L1` | Dissolve | WAVE02 | `8063e8a06f35a010bee0e3b5f05d08bcd78df0ac785583c5abc1958a2a25ca37` |
| `MCO-EDT-0002#L2` | Dissolve | WAVE02 | `1fe981f87e92a3be16d0df86c1f942d2cf5831f6fadb7258af6cdb413d3b6b55` |
| `MCO-EDT-0003#L1` | Crosscutting | WAVE02 | `00da7a727b0c8386d124be0211aad5a52af09bc68a29f88e8b21e391cac6b649` |
| `MCO-EDT-0003#L2` | Crosscutting | WAVE02 | `a15feb376e90063e6e08bb6850c5ae54ade98852f2b77cc658842aa82ecc49b6` |
| `MCO-EDT-0004#L2` | Match cut | WAVE04 | `6ce65fe57af17e2ff2c00b32480138a3fab4ef7b441f5dbe2f13e597eaa7ec90` |
| `MCO-EDT-0005#L2` | J-cut and L-cut | WAVE04 | `59dbb01458d88e6343aa384fecd21d37225f889bd03150c8b63df8125aa659e5` |
| `MCO-EDT-0006#L2` | Jump cut | WAVE04 | `ec3e6609f6ae18164ef37be3b8e3024643c3a47872ed75f8b4a78deea25a47cc` |
| `MCO-EDT-0007#L2` | Smash cut | WAVE04 | `f840cb350cc63b06a47d9eb6c76ca74dc3342cec3e08da78643e78f75be4c880` |
| `MCO-EDT-0008#L2` | Fade | WAVE04 | `b4a8cd135966ac15dae3aec4f9b5e4c72e2a7c6468db1f55cc6a879974b2aa77` |
| `MCO-FRM-0001#L2` | Long shot | WAVE01 | `027e687ebfd974c10ccd69522043ef765022371943dec04f31a5e018b455904b` |
| `MCO-FRM-0002#L2` | Medium shot | WAVE01 | `4234674603de3cbecb88aac16e5e4ccc48d8d0c4220619605ef1ebdd419994a3` |
| `MCO-FRM-0003#L2` | Close-up | WAVE01 | `d6e5e5eb40989447a2fa00b27352c70160c8b698702af761072bdacf6213877f` |
| `MCO-FRM-0004#L2` | Extreme close-up | WAVE04 | `e3612f7c7c556376ee6e5e7031d8179cc659de80515e27b03e2d6a4737490c1b` |
| `MCO-FRM-0005#L2` | Over-the-shoulder shot | WAVE04 | `12eb10274a2209803d40b3beded55fafb6efefdab305ebf87b5a59ce26d1f84d` |
| `MCO-FRM-0006#L2` | Extreme long shot | WAVE04 | `ac640c32d38405d936dd1a9993aaca2cd93eb7d14c1fee5b682b24104cbe92f4` |
| `MCO-GEN-0001#L2` | Film noir visual style | WAVE04 | `19d246636f538f47d0379e97c992facac1cd37c80db712f52c7305be974e5998` |
| `MCO-GEN-0002#L2` | German Expressionist cinema | WAVE04 | `119338f75dfeac48b1a5f9e479e8604e8a98867cb84c125333bf0b2e7903df71` |
| `MCO-GEN-0003#L2` | Italian neorealism | WAVE04 | `ec04d2f922329f8fb7685e6e168a87398238de8eaa646019832d5ad18539d9d4` |
| `MCO-GFX-0001#L2` | Kinetic typography | WAVE04 | `34439eda15449b5bab942660ed5f52489c0fa97fec1d8dbf6682fa08df07fad5` |
| `MCO-GFX-0002#L2` | Parallax layer animation | WAVE04 | `5a82985889fb678d9b1c16909d5541b364e4edf8d8b0906bf0daba3ef9a93172` |
| `MCO-GFX-0003#L2` | Title sequence | WAVE04 | `f8933f15380f10dd66fd982939e440e62cfe0de43036b670fb4b245d71b04fd5` |
| `MCO-GFX-0004#L2` | Particle system effects | WAVE04 | `f3aa7f8cf6e4c67a5e6be3200e907efb57e730c34e2647e4e59fdcfef55fef70` |
| `MCO-LGT-0001#L1` | Shadow, separation, and fill | WAVE02 | `31e9166e7ed8634ff9ecacf943f43e5a55a2350cf39afba69ac937d1c3ad4b63` |
| `MCO-LGT-0001#L2` | Shadow, separation, and fill | WAVE02 | `032dcfd6756643050ce4f839f493f5ed78a728e230e5f2c5ab4740cd9260645c` |
| `MCO-LGT-0002#L1` | Three-point lighting | WAVE02 | `e016faeef87b371bb6e58c381e5b14fc5ed6276b4860faa971bca03c1324c8dc` |
| `MCO-LGT-0002#L2` | Three-point lighting | WAVE02 | `cacc64a00ab555305b8d484869f57e21f52ad11162c063acc69a24c1a5dbe699` |
| `MCO-LGT-0003#L1` | High-key lighting | WAVE02 | `afdb69a23aea45572e33de6a2f56ca22d27985b90d128e2c8ed77ea1c5b5d215` |
| `MCO-LGT-0003#L2` | High-key lighting | WAVE02 | `7d7b41292fe601b87e2b16c42c0a149a7fc2bb6a681c73258f96271a8ea73f36` |
| `MCO-LGT-0004#L1` | Low-key lighting | WAVE02 | `8671a36a316dee51154c2b71c58f607e63bea94ad9e2fc59ea2f1c5780695c8b` |
| `MCO-LGT-0004#L2` | Low-key lighting | WAVE02 | `101c135d671531a4c424a7f5b20056a15e062aef3107bbbf7f7c5a3ea0404c24` |
| `MCO-LGT-0005#L1` | Rembrandt lighting | WAVE02 | `8117f87c3bede39b755a0ea0a7f57c74f97bed02a6c685b9a21eb8167c123d91` |
| `MCO-LGT-0005#L2` | Rembrandt lighting | WAVE02 | `b84a67f14251d9b85bf7ade78cb6ecb3a072d4d3382e9adbf6c8f0a04683a30e` |
| `MCO-LGT-0006#L2` | Motivated lighting | WAVE04 | `0907bea40421f427e537ac47138fd12cad6af585be021daba5d157ed3a0182d5` |
| `MCO-LGT-0007#L2` | Practical lighting | WAVE04 | `ad93f33f73deb487554b435d8651f3d198f8adfdd21a1bbba093672607b5c594` |
| `MCO-LGT-0008#L2` | Backlight and rim light | WAVE04 | `077492b7abc0c84ac83e29e59c3a86c9c8535cb4d9823267b24b76b2a7c8cbdb` |
| `MCO-LGT-0009#L2` | Hard and soft light quality | WAVE04 | `b4072741556652809d0b78fcee9468b82445576e8d2431032a9b3b23f0e06cd4` |
| `MCO-LGT-0010#L2` | Silhouette lighting | WAVE04 | `f327d38ebd7653d7f222b65355cf813677687842f61ab3ec19c2a7da5e5fb43f` |
| `MCO-OFX-0001#L2` | Rack focus | WAVE01 | `918a36e5419ddbb1c086462644b3bb99e6ae5e8c744c174c3b30926a5dcc6b2d` |
| `MCO-OFX-0002#L2` | Lens flare | WAVE04 | `6ffd6119c83550c2f35eac314d71d1ea113e54acdc0c8aa4b8ace011d5cd6baa` |
| `MCO-OFX-0003#L2` | Bokeh | WAVE04 | `e7ef00efb3d2f0348ecbed233143d26f392083f2a190ec0fc879e163d79bf258` |
| `MCO-OFX-0004#L2` | Motion blur and shutter angle | WAVE04 | `486adb44241cfc1730b50c6c4ceadc2bbb46eda188cea94a3c5e297473ab4df2` |
| `MCO-OFX-0005#L2` | Diffusion filter glow | WAVE04 | `d79443bbb7fc2dfbe1498a047a34ab5697dc4fef1d279030a8143ab3e306bcf4` |
| `MCO-OPT-0001#L2` | Depth of field | WAVE01 | `9bf90d456c0ad4594fd6eb92d890e37bff900c24fce65eadc0234cac04cee403` |
| `MCO-OPT-0002#L1` | Focal length | WAVE02 | `bc68616fdc5b22bc778aa8b4e8de37652130fa02dddf67e79f33608cd4834d18` |
| `MCO-OPT-0002#L2` | Focal length | WAVE02 | `dd87bb29ab76c3505fb979faaaa9a08d892adf3b72f943144537ba25f2157d96` |
| `MCO-OPT-0003#L1` | Aperture and T-stop | WAVE02 | `ab40418361358c1446b69658f5fd8a88a38a699876aa6cc6bc7d170ac89ecd97` |
| `MCO-OPT-0003#L2` | Aperture and T-stop | WAVE02 | `69265738f413f196d6fb140bf0a3df944d3d5f6f8269ae55a5d7803abd417a6e` |
| `MCO-OPT-0004#L2` | Anamorphic lensing | WAVE04 | `0a7c91f06364dd7fa929b08bf9b5c676b3be7daa9579f262dbd447acbab74ac4` |
| `MCO-OPT-0005#L2` | Deep focus | WAVE04 | `64eb454695e8c1ad3dce0d7bde3a1e405c13568f940e486b6a09100670c27c9c` |
| `MCO-OPT-0006#L2` | Split diopter | WAVE04 | `506234238f6af94da96d92fef07ec48749101ca4de5075f16e95f0fa20a2a239` |
| `MCO-PRD-0001#L2` | Costume as characterization | WAVE04 | `70bc90dbd7c86bd9e68f4b7d7ea8724295ccc01baf90f54f52a162db2e0b784b` |
| `MCO-PRD-0002#L2` | Set dressing and props | WAVE04 | `e36a3b7adc84c40a873d75245f981f7c32c1d021430b2cea4ad5d96059c05be2` |
| `MCO-PRD-0003#L2` | Matte painting | WAVE04 | `32ff0ad17bffbee10b3105508bb3fefb66b719dfd02c1c63323397c1cc442bb9` |
| `MCO-PRD-0004#L2` | Miniature model photography | WAVE04 | `7161d4ff7cea7f8ea3fc45699e77a54c0faacd2e50d0d903d870b46aced69a78` |
| `MCO-SND-0001#L1` | Diegetic sound | WAVE02 | `932e7973adcd68ea93b4bd99dc0381964031097b24223c50278ab15707f12b4a` |
| `MCO-SND-0001#L2` | Diegetic sound | WAVE02 | `3eaeb47c9628e9293f6e892727670cd0ce73fe2b8796d48c000ae5f9da8e272f` |
| `MCO-SND-0002#L1` | Nondiegetic sound | WAVE02 | `2350a528d4c06e13fe1a523cd0b866d0fe95fcbe689e0503ee672644ce848d3b` |
| `MCO-SND-0002#L2` | Nondiegetic sound | WAVE02 | `ae5c08588dd2c83b0f069d0f99d0062d36302b00937378a8523cd8e0015282d0` |
| `MCO-SND-0003#L2` | Foley | WAVE04 | `e509e00d9b49ed27a4ee1dcddb0082694e85a92fc5cf868f3f3fe75a01316e07` |
| `MCO-SND-0004#L2` | Sound bridge | WAVE04 | `02b40c5abd123ee5107c91204d6eb57ed3b478b54f09b113716660748643d8a5` |
| `MCO-SND-0005#L2` | Contrapuntal sound | WAVE04 | `8de12a8464828015c5ed8015a4964f248b36e7eda52559ae392671eb58646b28` |
| `MCO-SND-0006#L2` | Room tone and ambience | WAVE04 | `4ef7a2cc087026259aeaf80796150636eed67fd24164e5f34643f1f57eb9fe93` |
| `MCO-TIM-0001#L2` | Slow motion | WAVE04 | `5db106ac4861bb85ee88784b43893f1edd212c9b953b85ce368de2626685c1fc` |
| `MCO-TIM-0002#L2` | Time-lapse | WAVE04 | `d9b4ad9700e8770608120782b98ab9d492baa920e4b686f3481e48912144d482` |
| `MCO-TIM-0003#L2` | Speed ramp | WAVE04 | `ade7528e3e3c7b9b367ba91bca9e6e1c1e0fe9fa525246ccf64e46af5ab0d72d` |
| `MCO-TIM-0004#L2` | Freeze frame | WAVE04 | `41afc8aeb83fc35d9394ef74f8b46244cefdd20aa8eaab249b15c9c0707f48b9` |
| `MCO-TIM-0005#L2` | Reverse motion | WAVE04 | `642fed3206fb1c51829f70e21ce479f489b028e278d3fd8c5d2ced0d077ab82c` |
| `MCO-VIR-0001#L1` | Bullet time | WAVE04 | `7954ff78c180213e451430b862be29a189e1167fbe87ecb72dac988f099ff290` |
| `MCO-VIR-0001#L2` | Bullet time | WAVE04 | `39b3a427dab8292347a695480795e068d9e2e988eb2ba27d79a79c44b6164289` |
| `MCO-VIR-0002#L2` | Forced perspective illusion | WAVE04 | `df0c437770a2c29eb817c91ec149c6fa664170240b2edf6f1d7f9bfe8440ca6e` |
| `MCO-VIR-0003#L2` | Hyperlapse | WAVE04 | `6ff6913cb9c87993a0eadf78927ff3be07b4020a3c8d65c1eaf54ac7baabfe71` |
| `MCO-VIS-0001#L2` | Establishing shot | WAVE04 | `a79b7f98967987ffa61ebd32550b8ecc803e54b1d4ef0dd6634bee618763f32d` |
| `MCO-VIS-0002#L2` | Shot/reverse shot | WAVE04 | `0c145cfd60fe54ce7fa2da4ca163df0b27bba789af3b9efdbde9f0bc19d6f898` |
| `MCO-VIS-0003#L2` | Reaction shot | WAVE04 | `3de030fd22eff65effe50b130a963e365e7a5da10f723d1da02fde43e3699ec2` |
| `MCO-VIS-0004#L2` | Cutaway | WAVE04 | `661007ed083a82032d0254350ebcaf1b8da27a701767f97f40a3162ebe85f152` |
| `MCO-VIS-0005#L2` | Point-of-view shot | WAVE04 | `30f662bf6603f4333a6211cd8e2f10d2b447434b4f29c6c03eae1991e2356c47` |
