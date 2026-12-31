# CONTINUUM v0.1 — Cinematic Continuity & Long-form Production Engine
Micro-PoC / 2026-12-31 / local-first / NT$0. Explicit DD-CINEMA only. This is an independent implementation inspired by upstream workflow, not a port of its code, prompt writing or media.

## Scope
MÉLIÈS Module 12 owns dramatic intent. DD-CINEMA is an optional staged production lane for ~1–5 min (not a mandatory duration, ratio or shot count). DD-FAST remains 15s/9:16, three outputs, native AV and one English prompt by default. DD-STUDIO remains existing explicit planning. A DD mode does not authorize external execution. No paid/API/browser generation performed.

| Component | Contract / v0.1 boundary |
|---|---|
| IDENTITY | Authorized identity anchor + variant map; explicit derivation from same identity; actual face similarity requires renderer QA. |
| WORLD | One scene anchor per shot; maintain geography, light, time, objects and authorized references. Prototype validates IDs, not visual geography. |
| VOICE | Stable voice ID, description and speaker assignment; not biometric verification; approved voice rights. |
| STATE | Previous out → next in; explicit motivated break for narrative discontinuity. |
| CHAIN | Tail only on continuous action, same world/identity/variant and prior shot; other cuts use state without frame lock. Decode real last frame; QA before reuse. |
| TIMELINE | Canonical integer frame/sample timeline (24fps/48kHz for prototype only); 2000 samples/frame, no second clock. Hard cuts implemented; xfade deferred (overlap must alter clock and maintain dialogue boundaries). |
| REPAIR | Dirty descendants along tail edges + impacted acts; unaffected cache reused. In a real backend revalidate visual continuity on state-only downstream shots too. |
| MASTER | Three act caches and final mux; one speech-window audio bed, no mandatory music or preset packaging. Test renders original synthetic previsualization. |
| DIALOGUE COMPILER | Estimated English words/Han count plus quarter-second tail, actual measured WAV length, locked script, flag ambiguous Han characters; use context-reviewed phonetics or approved paraphrase only; literary/historical quotes must not be silently rewritten. Listen/ASR and native lip-sync QA separate. |

### Routing interfaces
- CINEGRAM: shot function and motivated contrast; retained F-RHYTHM and semantic duplicate check. A repeated shot with new causal information is permitted.
- MOTIONGRAM / Module 18: full camera plan lives upstream, including RIG and S0–S5; compiler gets visible viewpoint only. Existing ICP/CAEP, explicit story prop exception, camera gate and existing 15-SE factual locks remain. No claim prototype regex equals full semantic QA.
- LUMIGRAM: carry light state across adjacent shots, permit motivated evolution; no global lighting default.
- SYNCHRONIA / 08-BEAT: use canonical clock, align measured speech/events; if native audio is selected preserve it; if mastering chosen retain environment/voice and use separately authorized original score where applicable. Do not duck by total environmental amplitude.
- GALADÉA / Artist OS: approved identity and authorized original audio source dominate variants and beat map; Audio-First never gets replaced by synthetic score. CINESTAGE: stage/blocking and eyeline states.
- LUMIÈRE STUDIO: portable JSON stage/shot/asset handoff; no Blender/remote integration asserted.
- EXOPY / PHOENIX: optional local FFmpeg execution, deterministic cache and portable manifest; actual remote execution NOT_RUN.
- EXOMEM: sync only through authenticated existing encrypted workflow with exact authorized target/key, no plaintext or keys in Git. No guessed access.
- Flow adapter design: verify current supported model, reference capacity, current credits and permissions; project-local mother assets when available, clear prior references, use actual accepted tail snapshot when appropriate. Stop rather than switch backend or incur cost.

## Run
From repository root: python3 -m unittest discover -s tests -p test_continuum.py -v
Offline technical render: python3 frameworks/continuum/render_poc.py /tmp/continuum-output
Dependencies: Python 3, FFmpeg/ffprobe with libx264 + libflite, Pillow, numpy, DejaVu Sans installed. No auto-install.
Fixture: original nine-shot story 'The Last Signal', 70s, 3 acts; English local test speech, animated geometry and nonmusical noise. This is NOT AI-generated actor footage. Technical master validates frame/sample counts and local repair, not realistic identity, Mandarin phonetics, performance, cinematic quality or provider capabilities. Packaging/nameplates/subtitles/cover are optional future adapters; no inherited historical visual formula.
