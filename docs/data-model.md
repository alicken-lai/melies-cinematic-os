# Data model

JSON schemas in `schemas/` define Technique, SourceRef, StyleProfile, PromptTemplate, UserIntent, ShotPlan, ModelCapabilities, and EvalCase.

## Identifiers

- Category IDs are the original prefixes `CAM` through `VIR`, in source heading order.
- Technique IDs such as `CAM-0001` are assigned one per SRC-001 bullet row and stored by content fingerprint in the local id map. Sorting or inserting a row must not renumber an existing fingerprint.
- Source row IDs such as `SRC-001-R0001` are independent of technique IDs.
- Style IDs `STY-01` through `STY-14` follow the primary topic-list order in the owner specification, not later legacy numbers in the body.
- Template IDs look like `TPL-STY-10-OCC1`. Master IDs are `MASTER-V16` and `MASTER-V17`.

## Counts

Declared heading sum: 424. Observed bullet rows: 386. Gap: 38. That gap is unresolved. Naive slash splitting produces a different total and is not applied. Alias and variant lists stay empty until review.

Supplemental SRC-002 labels may point at an existing technique when the label is an exact match, or may receive an `EXT-` id. Extension IDs are not part of the 386 or the 424.

## Shot plan

A valid plan starts at 0 ms, has positive shot durations, and has no gaps or overlaps. `duration_ms` matches the timeline end. At 15,000 ms and 24 fps the editorial frame count is 360. That number is arithmetic, not a native-model promise.

## Rights

`unknown`, `approved`, and `restricted`. Approval requires the owner. Public exports include a technique body only when `rights_status` is `approved`.
