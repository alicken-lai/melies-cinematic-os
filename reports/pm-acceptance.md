# PM acceptance report — v0.1.0 local implementation

Verdict for the local gates that were actually run: **PASS**.

Push, merge, publication, and paid generation: **stopped**. No commit exists yet. The owner has to approve a commit before any remote write.

## Gates

| Gate | Result | Evidence |
|---|---|---|
| Preserve existing tracked work | PASS | There was no git history and no application code. Root source files were kept and gitignored. |
| SRC-001 386/386, declared 424, gap 38 unresolved | PASS | `reports/ingestion-audit.json` |
| SRC-002 5125/5125 lines, 14 styles, V16 and V17 separate | PASS | same report, `errors: []` |
| No unknown-rights wording in public outputs | PASS | private re-audit plus public leak scan; approved records = 0 |
| Deterministic public build and schemas | PASS | `pytest` rebuild check and `python -m engine validate` |
| 15,000 ms fixture, contradiction checks, no native-capability claim | PASS | `tests/test_plan.py`, `tests/test_render.py` |
| Tests and CI | PASS | 19 passed, 0 failed, 0 skipped. CI file: `.github/workflows/ci.yml` |

## Repo

- Branch: `feat/v0.1-knowledge-foundation` (unborn; no commits)
- Remote: `https://github.com/alicken-lai/melies-cinematic-os` (public, empty `main`, not pushed)
- Untracked public paths: 109
- Ignored: root source copies, `sources/private/`, `build/`, `.venv/`

## Source audit

| Item | Value |
|---|---|
| SRC-001 bytes / sha256 | 46216 / `cf7bfd264843d34df5a92a90483c09c9c2695ad7ca993d9d8589923b9267a41f` |
| SRC-001 lines, newline, encoding | 880, lf, utf-8 |
| SRC-001 URL | `https://melies.co/cinematic-techniques` (markdown-escaped in the file; also named by the owner handoff) |
| Categories | 13 |
| Declared heading sum | 424 |
| Observed bullet rows / canonical IDs | 386 / 386, one ID per row |
| Unique-technique claim | none |
| Heading gap | 38, unresolved |
| Slash rows left unsplit | 27 |
| Naive extra labels | 39 (naive sum 425, which is not 424) |
| Approved aliases / variants | 0 / 0 |
| Quarantine / unaccounted bullets | 0 / 0 |
| SRC-002 bytes / sha256 | 249868 / `19fb510293f37785b50c54336007dbaf9983623a8b3bc0e8bb93119630583df6` |
| SRC-002 lines | 5125 accounted, 0 gaps, 0 overlaps, crlf |
| Style identities / segments | 14 / 15 |
| STY-10 | two occurrences, materially different, both retained |
| Legacy conflicts | STY-10 occ2 uses 09; STY-09 uses 08; STY-08 uses 07. Legacy 07 also collides with STY-07. |
| V17 | lines 2124–2539, not preferred, not canonical |
| V16 | lines 2540–2630, not preferred, not canonical |
| V17 timeline completeness | unresolved; no lines discarded |
| Retention copies | byte-identical |
| Narrative copies | whitespace-equivalent |
| Guide copies | materially different; both retained |
| Topic-list blocks | segment bytes differ because the second block includes a heading line; the 14 numbered rows are whitespace-equivalent |
| Unlisted locator | 1, withheld |
| Supplementary occurrences | 208 |
| Exact-label proposals | 52, not approved aliases |
| Unresolved slash-token links | 6 |
| Extension IDs | 75 unique, not counted toward 386 or 424 |
| Rights | unknown |
| Approved public records | 0 |

Per-category declared / observed: CAM 86/64, FRM 25/24, ANG 19/19, LGT 41/41, CMP 32/30, OPT 17/17, CLR 19/19, TIM 21/17, FX 57/50, EDT 23/22, ATM 13/13, GEN 27/27, VIR 44/43.

## Commands and tests

```text
python -m engine audit --source-dir sources/private
{"ok": true, "src001_observed_rows": 386, "src002_lines": 5125}

python -m engine validate
{"ok": true}

python -m engine build-public
{"approved_technique_count": 0, "ok": true}

.venv\Scripts\python -m pytest -q --tb=short
19 passed in 0.61s
```

Public search for `dolly`: 0 hits. Private search for `dolly`: 8 hits. Those labels stay on the local machine and are not copied here.

No model API was called.

## Synthetic render excerpt

Target `google-flow`. Capability status `capability_unverified`. Editorial duration 15000 ms. Editorial frame count 360, marked as arithmetic only. No reference was supplied. The five stages are labeled a heuristic. Virality is explicitly not guaranteed. The opening shot is an invented paper boat, not a source excerpt. Full local text: `build/synthetic-render.txt` (gitignored).

## Owner decisions still open

D01, D02, D03, D04, and D06 are recorded in `reports/owner-decision-register.json`. D05 remains pending. This v0.1 note does not itself record a commit SHA.

- Rights status for SRC-001 and SRC-002
- Whether any slash row is an alias, a variant, or several techniques
- Which STY-10 occurrence is canonical, if either
- Whether V17 becomes the preferred master
- Google Flow evidence: model, version, settings, date, and a rights-cleared output
- Review of the 52 exact-label proposals and 75 extension candidates
