# PREVISGRAM v0.1 — Programmatic Cinematic Previsualization
Opt-in Micro-PoC. Independent authored software (Apache-2.0); no upstream code, prompts, demo imagery or third-party media included. No changes to default DD-FAST, DD-STUDIO, DD-CINEMA or existing raw entrypoints. No automatic provider submission.
## Run
From this directory (Python 3, Blender 4.3.2, Pillow 13, FFmpeg/libx264; no package auto-install):
```sh
python -m unittest -v test_previs
python previs.py out
blender -b -t 2 --python project_blender.py -- out/A_baseline.json out/A_frames.json
blender -b -t 2 --python project_blender.py -- out/B_revised.json out/B_frames.json out/B_revised.blend
python render.py out/A_frames.json out/A_baseline.mp4 "A / BASELINE"
python render.py out/B_frames.json out/B_revised.mp4 "B / REVISED"
ffmpeg -i out/A_baseline.mp4 -i out/B_revised.mp4 -filter_complex hstack -c:v libx264 -pix_fmt yuv420p out/comparison.mp4
```
From this directory within MÉLIÈS, run canonical bridge with `PYTHONPATH=../.. python -c 'from previs import fixture; from melies_bridge import inspect; print(inspect(fixture()))'`.
## Nine modules
- BLOCKING: explicit start/end object position, continuity gate.
- CAMERA: Blender perspective, focal length, target, interpolated viewpoint; RIG-24/S0 in the fixture. No user-facing gear labels in compiled prompt.
- STAGE: original lamp, plinth, book geometry; no fixed style presets.
- LIGHT: directional polygon shading and explicit shade appearance change; not radiometric illumination or shadows.
- ANIMATIC: Blender evaluates meshes and projects samples; CPU painter raster via Pillow; FFmpeg encodes. Depth painter approximation, not Blender photorealistic rendering. Editable .blend keyframes are inspection aid; sampled projection is authoritative.
- TIMELINE: 24 fps integer frames, 48 kHz sample-index mapping, 720 frames, exclusive end. Silent fixture.
- ITERATE: immutable plan revisions, validation, changed shot IDs; no claimed render cache or 100 rendered videos.
- COMPILER: English shot intent + one global CAEP negative; internal RIG IDs excluded. Candidate only, no guarantee of provider precision.
- GATE: invalid timing/state/repeated intent/rights/rig/optics/budget/audio lock blocks candidate. A is deliberately rendered only as a diagnostic negative control; no provider submission path exists.
## Integration boundary
MOTIONGRAM.validate/compile_motion, OPTIGRAM.plan and CONTINUUM clock constants run against canonical code at e9a25fc5ef1c04a49cd1ffa34acfae89a5ea66d5. The approximate bridge maps linear movement to a dominant direction, not full motion grammar. CINEGUARD/VERITAS: local test and evidence handoff only, not canonical full validation. LUMIGRAM: directional-light state; SYNCHRONIA/SFXGRAM: timestamp-compatible frame/sample contract, no sound effects rendered. CINESTAGE/LUMIÈRE STUDIO: portable geometry/shot manifest; GALADÉA: silent fixture only, Audio-First hash lock and reject non-silent rendering rather than replacing master; PHOENIX: offline CPU design, hardware not tested. S1–S5 remain existing engine semantics, not implemented in this fixture (unsupported values block). No existing CAEP/ICP/RIG/S0–S5 or DD-FAST defaults modified. No invented STY ID, no mandatory shot count outside this fixture. Generalized shot counts and full M18 A–J / CINEGUARD adapter deferred.
## Upstream audit
Source https://github.com/chorume-dev/opus56-muse2, main tree aedf98ae7ea8787cd20e6144002f5281cd0f1a41, C++ blob bb4251c72f11a8937151139a8e56c269f3abc5cf. README describes Claude Opus 5.6 + CPU C++17 ray intersections + FFmpeg + Higgsfield MCP (not Codex originally). Local upstream starter compiled and emitted 144 frames / 6s plan; isolated frame 120 rendered. Zero tagged releases returned by releases endpoint (tags separately unverified). Root license absent; nested higgsfield-motion-guide/LICENSE MIT copyright Higgsfield AI, not blanket rights for assets.
Official https://higgsfield.ai/meta-muse/video-2 advertises 30s native audio and reference-guided movement. https://higgsfield.ai/mcp advertises ChatGPT connector. Account credits, exact tool schema, actual reference fidelity and 30s endpoint limits not tested. No model call, install, upload or paid API.
## Validation
Controlled A/B, same duration and stage: A intentionally repeats S03/S04 purpose and jumps position at S06; B removes these two defects. This is not a comparison to real Muse output or cost benchmark. Tests and video metadata in EVIDENCE.json. Same-agent technical verification only.
