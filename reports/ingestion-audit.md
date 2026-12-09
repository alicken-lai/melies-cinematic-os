# Ingestion audit

Counts, ranges, hashes, and rights status only. Source wording is withheld.

## SRC-001

- Logical lines: 880
- Categories: 13
- Declared heading sum: 424
- Observed bullet rows: 386
- Heading gap: 38
- Slash rows left unsplit: 27
- Naive extra labels inside slash rows: 39
- Naive label sum: 425
- Slash reconciliation: unresolved
- Canonical IDs assigned one-per-row: 386
- Unique-technique claim: none. 424 is a heading sum, not an ID count.
- Approved aliases: 0
- Approved variants: 0
- Quarantine: 0
- Unaccounted bullet-like lines: 0

| Category | Declared | Observed | Slash rows | Naive extra | Declared minus naive |
|---|---:|---:|---:|---:|---:|
| CAM | 86 | 64 | 12 | 20 | 2 |
| FRM | 25 | 24 | 1 | 1 | 0 |
| ANG | 19 | 19 | 0 | 0 | 0 |
| LGT | 41 | 41 | 1 | 1 | -1 |
| CMP | 32 | 30 | 2 | 2 | 0 |
| OPT | 17 | 17 | 0 | 0 | 0 |
| CLR | 19 | 19 | 0 | 0 | 0 |
| TIM | 21 | 17 | 3 | 5 | -1 |
| FX | 57 | 50 | 5 | 7 | 0 |
| EDT | 23 | 22 | 2 | 2 | -1 |
| ATM | 13 | 13 | 0 | 0 | 0 |
| GEN | 27 | 27 | 0 | 0 | 0 |
| VIR | 44 | 43 | 1 | 1 | 0 |

The heading gap is unresolved at row level. Naive slash expansion is not equal to that gap, and at least one zero-gap category still contains a slash, so slashes were not promoted to technique IDs.

## SRC-002

- Logical lines: 5125
- Lines accounted: 5125
- Gaps: 0
- Overlaps: 0
- Style identities: 14
- Style segments: 15
- STY-10 occurrences retained: 2
- Preferred master: None
- Unlisted locator withheld: True

### Duplicate pairs

- topic_list: materially_different; retained both; first diff line 4; numbered topic rows whitespace_equivalent
- guide: materially_different; retained both; first diff line 21
- retention: byte_identical; retained both; first diff line None
- narrative: whitespace_equivalent; retained both; first diff line None
- STY-10: materially_different; retained both; first diff line 1622

### Legacy numbering conflicts

- STY-10 occurrence 2 legacy 09 at line 2631
- STY-09 occurrence 1 legacy 08 at line 3133
- STY-08 occurrence 1 legacy 07 at line 3628

### Candidate windows

- topic-list-window: covered=True start_aligned=True end_aligned=False segment=preamble 1-19
- guide-1: covered=True start_aligned=True end_aligned=False segment=guide 20-230
- retention-1: covered=True start_aligned=True end_aligned=False segment=retention 231-249
- narrative-1: covered=True start_aligned=True end_aligned=False segment=narrative 250-364
- STY-14: covered=True start_aligned=True end_aligned=True segment=style 733-1141
- STY-13: covered=True start_aligned=True end_aligned=True segment=style 1142-1468
- STY-12: covered=True start_aligned=True end_aligned=True segment=style 1469-1621
- STY-10-occ1: covered=True start_aligned=True end_aligned=True segment=style 1622-2122
- STY-11: covered=True start_aligned=True end_aligned=True segment=style 2123-2630
- STY-10-occ2: covered=True start_aligned=True end_aligned=True segment=style 2631-3132
- STY-09: covered=True start_aligned=True end_aligned=True segment=style 3133-3627
- STY-08: covered=True start_aligned=True end_aligned=True segment=style 3628-4058
- STY-06: covered=True start_aligned=True end_aligned=True segment=style 4059-4256
- STY-05: covered=True start_aligned=True end_aligned=True segment=style 4257-4450
- STY-04: covered=True start_aligned=True end_aligned=True segment=style 4451-4636
- STY-03: covered=True start_aligned=True end_aligned=True segment=style 4637-4799
- STY-02: covered=True start_aligned=True end_aligned=True segment=style 4800-4927
- STY-01: covered=True start_aligned=True end_aligned=True segment=style 4928-5042
- STY-07: covered=True start_aligned=True end_aligned=True segment=style 5043-5125

Alignment misses are neighboring preamble or blank lines kept with the adjacent segment. They are still inside exactly one segment.

Rights default: unknown. Approved public source records: 0.
