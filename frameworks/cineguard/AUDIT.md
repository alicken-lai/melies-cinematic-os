# Source audit and adoption boundary
Pinned snapshot 2027-01-01. All four upstream LICENSE files read and MIT confirmed. No external code or wording vendored; original project-owned implementation; upstream cited for design inspiration. Do not infer third-party media rights from code license.

| Repository | Commit | Version evidence | Audited artifacts / decisions |
|---|---|---|---|
| raphaelbgr/ai-video-prompting | 7c56aac4e2890b19008cbec2860195e2688ea7e3 | pinned main; no numeric version established | five SKILL.md files (viral, cinematography, multiclip, Veo, lint), lint Python, agents README. Adopt local gate, state ledger, review finding contract. No fixed one-move limit, no forced three-second hook, no copied regex or vendor slot limits. |
| uniqaiapp/video-director | ad6988e4a50e41784f95a5834688939015f37d51 | CHANGELOG 0.1.0 | SKILL, storyboard.py, model-notes. Adopt structured target separation; do not duplicate existing storyboard renderer or assume model capabilities. |
| agbelemi/google-flow-scripting-skill | 6e97dbb280c8349b7757210c061888817e0cbd1f | VERSION 1.6.0 | SKILL, asset manager, continuity auditor, validate.py. Adopt explicit assets/state, exact timing, backward handoff check. No assumed Flow profile or installer use. |
| krishamaze/skills | 54c7531eedaa9bc8c63b5211899c18afb9c3dce4 | pinned main; numeric version not established | skills-lab/google-flow-prompting/SKILL.md. Reference/chaining vs reroll, distinct image/video roles. Model claims and March 2026 limits not independently verified; do not import as facts. |

Sources: https://github.com/raphaelbgr/ai-video-prompting ; https://github.com/uniqaiapp/video-director ; https://github.com/agbelemi/google-flow-scripting-skill ; https://github.com/krishamaze/skills/tree/main/skills-lab/google-flow-prompting

## Local architecture
MÉLIÈS public baseline commit 13ee19b7273ccd1c652562a78faa9084c820182f on feat/v0.1-knowledge-foundation. Read AGENTS, README, architecture, engine.plan/render/camera/optics/rigging/continuum/motiongram/optigram, raw camera-lens and swift-hyena. Reuse existing structural gate, renderer, speech validator, optional motion and optics calls. No changes to legacy raw files. LUMIÈRE private main 42708ccfa0eeeb7dfb259d538e7d8daa570d7463: AFS job envelope and departments, CINESTAGE, SFXGRAM, studio charter; studio integration should refer to one shared implementation, not duplicate it. Other named engines are not standalone runtime modules found in these two snapshot trees; their integration remains contract-level only.

## Evidence scope
Historical failure types reproduced as synthetic mutations, not tests on original production clips. 10 duplicate, 10 estimated speech overflow, 20 state drift, 10 contradictory camera, 20 normal motivated transitions. These are controlled parameter variants, not an independent benchmark; no measured generalization or token/credit savings. Extra unit tests verify CAEP/story exception, audio lock, reference, measured overflow, motivated repeats, compiler immutability, dependency ledger, optical/motion calls, and local synthetic FFmpeg probe. See tests.txt. Native model calls=0, no paid generation. Full pytest suite requires unavailable local pytest/jsonschema; verify remotely using existing repository CI before merging. No independent human review.
