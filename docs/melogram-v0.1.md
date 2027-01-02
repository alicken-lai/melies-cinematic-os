# MELOGRAM v0.1 — independent offline micro-PoC
Original Apache-2.0 Python code; no third-party music, weights, model code, or inference.
Run from repository root: python -m unittest discover -s tests -p test_melogram.py -v
The 10 modules are functions in engine/melogram.py: INTENT, COMPOSE, SCORE, HARMONY, VOCAL, PRODUCER, ACOUSTIC, SYNC, QA, RIGHTS.
Planning is a typed brief and section timeline; SCORE and HARMONY do not synthesize notation or music. PRODUCER always blocks execution. No production deployment. A hash is not a license; all rights assertions require independent review, actual evidence and byte checks.
Use an isolated process and filesystem for research; the Python policy is not an OS sandbox. Never import research output into a production repository or ML training pipeline. This independent planning code does not use research outputs to change a commercial product.

## Integration contracts (opt-in, no runtime wiring)
- MÉLIÈS / GALADÉA: production-only planning, no artist references, no research-tainted assets; preserve existing audio-first lock and camera gates; no changes to director.
- SYNCHRONIA: frame start/end, fps and 48 kHz sample start/end; exact integer boundary or reject; no resampling or time stretching.
- SFXGRAM: original/cleared asset manifest, asset SHA-256, original timing; separate dialogue, music and SFX lanes. Ducking/mixing is downstream, not implemented.
- VERITAS: technical metrics + failure codes + evidence SHA-256; perceptual status NOT_RUN and release BLOCKED; no pass without evidence.
- PHOENIX: offline CPU plan/rights/PCM checks, no GPU model inference. Probe hardware before any model installation.
- EXOMEM: approved compact independent project evidence hash and test summary only, outside research payloads; verified owner encrypted ingress and independent decrypt/readback required. No research WAV, lyrics, ABC score, checkpoints, raw prompts or secrets; do not export research evaluations to commercial assets.
- All interfaces are schema proposals, not live connector or API integration. No automatic switching between providers. Non-CN provider preferred; CN override is outside v0.1.
