# CINEGUARD v0.1 — Cinematic Preflight & Production Assurance Engine
2027-01-01 | opt-in Micro-PoC | NT$0 incremental runtime

The existing director stays the author. CINEGUARD is a local static guard, not a generator or replacement for Module 18, ICP/CAEP, RIG/S0–S5, Audio-First or DD-FAST. No fixed aesthetic or mandatory hook. Do not invoke paid models. Start with the existing structured plan; add the fields below only when using this gate. No existing file is replaced.

## Seven capabilities
- PREFLIGHT: calls engine.plan.check_plan; checks metadata, timeline, declared duplicate action/framing/purpose, positive equipment words (explicit story exception), speech windows using CONTINUUM.dialogue and locked audio source hash.
- CONTINUITY: checks declared before/after state (identity, wardrobe, props, location, time) across adjacent shots. A motivated break is explicit prose. Optional DD-CINEMA manifest validation delegates to CONTINUUM. No automatic state extraction or inference.
- COMPLEXITY: density advisory using declared actions, scene changes, speech count and compound flag per second; no universal model limit. MOTIONGRAM verifies typed motion; OPTIGRAM verifies supplied optical parameters. The base camera and optics rules remain authoritative.
- COMPILER: emits existing model-agnostic or Google Flow candidate text, speech manifest and optional typed motion fragments. These fragments are advisory, not automatically merged with the baseline camera field. Unverified model capability always denies native submission; no other model adapter is claimed.
- LEDGER: compares canonical shot and global-envelope hashes, propagates explicit tail chains, checks adjacent shots, preserves other shots, records removed IDs; global changes invalidate all. No asset cache write or paid regeneration.
- REVIEW: deterministic findings, BLOCKED or PASS_STATIC_ONLY. Review flags (including listening and reference inspection) require human approval; same-agent static review is not independent review. No agent fanout.
- RENDER-QA: local ffprobe duration tolerance (50ms), decoded frame count and audio stream presence. It cannot verify identity, aesthetic quality, audible speech, synchronization, actual poster match, or copyright; visual/listening review remains NOT_RUN.

## Usage
```
python -m engine.cineguard plan.json --target google-flow
python -m unittest discover -s tests -p test_cineguard.py -v
```
Plan adds budget_ntd=0, route (defaults DD-FAST), audio_route (audio_first/master/native/silent), authorized_audio_sha256 for audio_first, voices map, and stable per-shot id, state_in/state_out dictionaries. Hash syntax does not prove the original audio was accessed or authorized; the producer must verify the source separately. Add optional speech with CONTINUUM frame-relative event schema, action_count/scene_changes, chain_from, motivated_break (nonempty reason), motivated_repeat or locked, story_equipment_reason, motion (MOTIONGRAM schema), optigram (OPTIGRAM keyword parameters). Optional reference_lock.reference_id identifies existing reference; actual inspection is required. Use the baseline fixture in tests for a working example.

Static PASS is not permission to generate. Capability and rights review are separate. A normal DD-FAST workflow that does not opt in is untouched. LUMIGRAM, SYNCHRONIA, CINEGRAM are architectural handoff points, not tested runtime imports in this snapshot. No changes to raw swift-hyena, camera-lens, existing renderer, or artist canon. For timeline input, prefer the existing master clock; this pilot has no live audio decoder beyond ffprobe.
