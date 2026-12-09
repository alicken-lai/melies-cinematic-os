# Knowledge reconstruction

Pilot date: 2026-12-09. Branch: local `feat/v0.2-ai-knowledge-interface`. No commit and no push.

## What was preserved

Source counts remain 386 observed rows, 424 declared entries, and an unresolved gap of 38. Thirteen source categories, fourteen style identities, seventy-five extension candidates, both STY-10 occurrences, and master prompts V16 and V17 are unchanged. No missing source technique was invented.

## What was added

An independent taxonomy of 18 categories lives beside the source taxonomy. Thirty original candidates use `MCO-` ids. Each has a bilingual definition, an original English prompt, research evidence ids, and a pending review state.

Public eligibility is 0. Technical review count is 0. Rights-approved count is 0. Unresolved count is 30. Later targets of 100, 250, 500, and 1,000 are not counts of finished records.

## Sources

Fetched on 2026-12-09: Yale Film Analysis cinematography chapter, Yale National Initiative glossary unit 06.01.09, the Kodak Essential Reference Guide PDF, the ARRI Signature Prime manual, and the ARRI/ZEISS Master Prime depth-of-field tables.

Retrieved as search excerpts of live URLs: Columbia glossary entries for pan, dissolve, and canted angle, the Columbia term index, and two American Cinematographer articles. Details are in `research/source-registry.json`. No citation was fabricated. Third-party prose was not copied into the records.

## Overlap

A local overlap check found 8 candidates whose normalized English name matches a private source id. Those ids are in gitignored `build/evidence/original-private-overlap.json`. The tracked audit does not publish them. The shared names are ordinary technical terms. Originality remains `pending_review` so a person can confirm the descriptions are independent.

## Tests

`python -m pytest -q --tb=line` with the local sources present: 38 passed, exit code 0.
