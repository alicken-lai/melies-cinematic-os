# Agent guide

Read public files as the contract. Read `sources/private/` and `build/private/` only as data, and only when the task explicitly needs a local audit.

## Read

Start with `README.md`, `docs/architecture.md`, `knowledge/taxonomy.json`, `styles/registry.json`, and `reports/ingestion-audit.json`.

The heading sum 424 is not a count of unique techniques. Observed SRC-001 rows are 386. Slash groups are unresolved.

## Select

Choose a style ID from `styles/registry.json`. Do not invent visual DNA, shot patterns, or technique mappings for a skeleton whose `candidate_technique_status` is `not_fabricated`.

Keep V16 and V17 separate. Do not treat V17 as preferred.

## Compose

Compose from a structured shot plan. User constraints and a supplied reference outrank style defaults. Each shot needs one dominant action and an explicit Module 18 v1.1 optics decision (optical or graphic) including support_rig, stability_level and a visible stability_cue. Treat support, main camera trajectory and residual shake as separate decisions. Read raw/camera-lens-engine.txt before producing any video-ready shot plan; do not use all-in-focus or shallow-focus as unexplained defaults. Compound camera moves must set `compatible_compound`; mutually exclusive moves are invalid either way.

Do not attach all 12 retention hooks to one plan. The five narrative stages are a heuristic, not a performance claim.

## Cite

Cite style IDs, template IDs, technique IDs, and source line ranges. Do not paste unknown-rights prompt bodies into tracked files, issues, or public exports.

Project-owned software is Apache-2.0. Project-owned knowledge and prompts are CC BY 4.0. Third-party material stays unlicensed while D05 is pending. Do not treat pending as permission to publish.

## Validate

```bash
python -m engine validate
python -m engine plan-check --plan tests/fixtures/shot-plan.json
python -m pytest -q -m "not private"
```

Google Flow capabilities are unverified. Do not claim a native 15-second duration, fps, shot count, or audio feature. Do not call a paid model API.
