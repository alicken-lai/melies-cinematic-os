# Architecture

v0.1 is a local knowledge and prompt foundation.

```text
private sources -> audit ledger -> withheld review records
                                 -> public counts, IDs, and skeletons
structured plan -> plan checker + Module 18 v1.1 optics + rigging gate -> renderer -> text prompt
                                 -> capability status
```

Canonical public records are JSON. Markdown in `frameworks/` explains the heuristics without copying source wording. The engine does not keep a second canonical copy of the same text.

`build/private/` can contain full review records. `dist/` contains only rights-approved exports. With zero approvals, `dist/techniques.json` is an empty list and the category chunks exist so their links still resolve.

The renderer does not plan shots from a prose intent. `plan-check --intent` stops after schema validation and reports that no shots were generated.

Google Flow is the first adapter. Its manifest does not guess native duration. The multi-clip helper runs only when a caller passes a known shorter duration, and even then it keeps the editorial total unchanged.

Module 18 is mandatory per shot in the structured pathway; the caller selects optical reference values or graphic treatment and declares focus, spatial hierarchy, support rig and independent stability with a visible response cue. The raw Director separately compacts decisions into one prompt. Neither checker verifies a generated optical result.
