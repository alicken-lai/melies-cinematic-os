# MÉLIÈS Cinematic OS

Auditable knowledge and prompt foundation, v0.1.0.

This repository is not affiliated with melies.co. The public URL recorded for SRC-001 is a locator supplied by the owner. It is not an endorsement.

v0.1 tracks provenance, stable IDs, and a deterministic prompt plan checker. It does not call a model, and it does not publish third-party wording whose distribution rights are still `unknown`.

`llms.txt` is a voluntary navigation file. It does not mean every agent runtime loads it.

## What is public

- 13 original technique categories, with declared and observed counts
- 14 style identities, as skeletons without prompt bodies
- V16 and V17 master pointers, stored separately, neither marked canonical
- Google Flow capability manifest: `capability_unverified`
- Synthetic 15-second plan fixture and tests

Approved technique records in the public catalog: 0.

## Local raw sources

Place the two owner files in `sources/private/`, or leave the original copies at the repository root. The audit copies bytes into:

- `sources/private/SRC-001.md`
- `sources/private/SRC-002.txt`

Those directories are gitignored. Review-only extracts go to `build/private/`, which is also gitignored.

## Director v5.7 baseline: mandatory camera, lens, rigging and invisible viewpoint

The [Raw director](raw/swift-hyena.txt) requires [Module 18](raw/camera-lens-engine.txt) for every generated video shot. Structured plans must include an explicit `optics` object for every shot, selecting optical or graphic treatment, focus, depth layers, narrative intent, a support rig (RIG-01–24), independent residual stability (S0–S5), and an observable response cue. Existing plans without optics or the new v1.1 rigging fields must be migrated before rendering. Module 18 v1.2 retains internal RIG and stability decisions but compiles common equipment/motion terms into observable viewpoint behavior. The Invisible Camera Protocol excludes accidental capture equipment and its reflections, except when explicitly part of the story. The checker validates structural design and selected text regressions, not actual model output.

## Director v5.8: Viral Narrative Intelligence (Module 19)

[Standalone activation](raw/viral-engine.txt) · [original design catalog](viral-narrative-engine/README.md). Selectively route audience-facing film briefs through ten VN archetypes, six narrative subengines and a design-only Viral Potential Score. Four modes, including default HYBRID and artist SIGNATURE; explicit user locks, Audio-First and mandatory Module 18 Camera Gate / ICP prevail. No external execution, automatic posting, new media deliverables or measured virality claims.

## Commands

```bash
python -m pip install pytest jsonschema
python -m engine audit --source-dir sources/private
python -m engine validate
python -m engine search --query "dolly" --private
python -m engine plan-check --plan tests/fixtures/shot-plan.json
python -m engine plan-check --intent tests/fixtures/user-intent.json
python -m engine render --plan tests/fixtures/shot-plan.json --target google-flow
python -m engine build-public
python -m pytest -q -m "not private"
```

`plan-check --intent` validates the intent and does not invent shots. Rendering requires a structured plan.

Search without `--private` reads only the approved public catalog. With zero approved records it returns no hits. `--private` reads the local review index and can print source labels on your machine. Do not redirect that output into a tracked file.

## Public files and raw URLs

Clone this repository for the public index, schemas, and docs. `dist/index.json` links category chunks. Those chunks are empty until a record is rights-approved.

There is no public raw URL for the private sources. Do not fetch unlisted locators. An unlisted locator found in SRC-002 is counted in the audit and withheld.

## License

MÉLIÈS Cinematic OS is an independent project. It is not officially affiliated with melies.co.

Verified project-owned software is under the Apache License 2.0 (`LICENSE`, `LICENSES/Apache-2.0.txt`). Verified project-owned knowledge and prompts are under CC BY 4.0 (`LICENSES/CC-BY-4.0.txt`). The policy is `docs/licensing-policy.md`.

Third-party source material is not under either license. Its rights stay unknown until a separate disposition. See `docs/third-party-content-policy.md`.

## Module 19-C · Viral Concept Engine v1.0

[Raw activation and 100 original concept operators](raw/viral-concept-engine.txt). Extends Module 19 with ten ideation families, selective audience/goal routing and novelty/rights gates. Source scenes and wording are withheld; no source verification or performance claim. Director v5.8 and existing output contract remain unchanged.
