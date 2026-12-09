# Semantic ID migration (PB-002F)

Stable IDs keep stable meanings. Each historical action ID returns to the concept it was created for. A concept researched later receives its own new ID.
This report lists identities and statuses only. It carries no candidate body text.

## Historical IDs

| ID | Historical name (PB-002D) | PB-002E name | PB-002F name | Result |
| --- | --- | --- | --- | --- |
| MCO-ACN-0001 | Action Beat | Action Beat | Action Beat | unchanged |
| MCO-ACN-0002 | Anticipation | Anticipation | Anticipation | unchanged |
| MCO-ACN-0003 | Follow Through | Follow Through | Follow Through | unchanged |
| MCO-ACN-0004 | Screen Geography | Screen Direction | Screen Geography | drift_confirmed_original_concept_restored |
| MCO-ACN-0005 | Travel Path | Arcs | Travel Path | drift_confirmed_original_concept_restored |
| MCO-ACN-0006 | Action Match | Match on Action | Match on Action | same_concept_established_name_kept |
| MCO-ACN-0007 | Visual Weight | Visual Weight | Perceived Weight | drift_confirmed_original_concept_restored |
| MCO-ACN-0008 | Staged Yield | Staging | Staged Yield | drift_confirmed_original_concept_restored |
| MCO-ACN-0009 | Environmental Response | Environmental Response | Environmental Response | unchanged |
| MCO-ACN-0010 | Secondary Motion | Secondary Action | Secondary Action | same_concept_established_name_kept |
| MCO-ACN-0011 | Character Lock | Character Consistency | Character Consistency | same_concept_established_name_kept |
| MCO-ACN-0012 | Prop State | Prop Continuity | Prop State | drift_confirmed_original_concept_restored |
| MCO-ACN-0013 | Group Blocking | Group Blocking | Group Blocking | unchanged |
| MCO-ACN-0014 | Partner Distance | Axis of Action | Partner Distance | drift_confirmed_original_concept_restored |
| MCO-ACN-0015 | Action Punctuation | Action Punctuation | Action Punctuation | unchanged |
| MCO-ACN-0016 | Accent Sync | Synchronized Sound Accent | Synchronized Sound Accent | same_concept_established_name_kept |
| MCO-ACN-0017 | Held Pause | Held Pause | Held Pause | unchanged |
| MCO-ACN-0018 | Exit Line | Exit Direction | Exit Line | drift_confirmed_original_concept_restored |
| MCO-ACN-0019 | Re-entry Match | Re-entry Continuity | Re-entry Match | original_name_restored_same_concept |
| MCO-ACN-0020 | Tempo Contrast | Timing | Tempo Contrast | drift_confirmed_original_concept_restored |
| MCO-ACN-0021 | Recovery Pose | Recovery Pose | Recovery Pose | unchanged |
| MCO-ACN-0022 | Closing Tableau | Slow In and Slow Out | Closing Tableau | drift_confirmed_original_concept_restored |
| MCO-ACN-0023 | Reference Constraint | Reference Motion Constraint | Reference Constraint | drift_confirmed_original_concept_restored |
| MCO-ACN-0024 | Offscreen Arrival | Offscreen Space | Offscreen Arrival | drift_confirmed_original_concept_restored |
| MCO-ACN-0025 | Crowd Wave | Staggered Group Reaction | Staggered Group Reaction | same_concept_established_name_kept |
| MCO-ACN-0026 | Camera Clearance | Camera Clearance | Camera Clearance | unchanged |
| MCO-ACN-0027 | Prop Insert | Insert Shot | Prop Insert | drift_confirmed_original_concept_restored |
| MCO-ACN-0028 | Overlap Action | Overlapping Action | Overlapping Action | same_concept_established_name_kept |
| MCO-ACN-0029 | Narrative Button | Narrative Button | Narrative Button | unchanged |
| MCO-ACN-0030 | Staged Impact Illusion | Staged Impact Illusion | Staged Impact Illusion | unchanged |

## New stable IDs

| New ID | Name | PB-002E location of the concept |
| --- | --- | --- |
| MCO-ACN-0031 | Arcs | MCO-ACN-0005 |
| MCO-ACN-0032 | Staging | MCO-ACN-0008 |
| MCO-ACN-0033 | Axis of Action | MCO-ACN-0014 |
| MCO-ACN-0034 | Timing | MCO-ACN-0020 |
| MCO-ACN-0035 | Slow In and Slow Out | MCO-ACN-0022 |
| MCO-ACN-0036 | Screen Direction | MCO-ACN-0004 |
| MCO-ACN-0037 | Offscreen Space | MCO-ACN-0024 |
| MCO-ACN-0038 | Insert Shot | MCO-ACN-0027 |
| MCO-ACN-0039 | Reference Motion Constraint | MCO-ACN-0023 |
| MCO-ACN-0040 | Compositional Visual Weight | MCO-ACN-0007 |
| MCO-ACN-0041 | Prop Continuity | MCO-ACN-0012 |

Action records: 41 (30 historical IDs plus 11 new IDs). General candidates: 30.
Both concepts are retained wherever a drift was found. No two different concepts are treated as aliases.
Owner decisions D08 (ACN-0018 and ACN-0019 kept as specialized concepts) and D09 (Follow Through and Overlapping Action kept separate but related) are applied.

## Encoding safeguards

A PowerShell Get-Content to Set-Content round trip without an explicit encoding once corrupted Traditional Chinese in a private build file during PB-002E.
Authoring and build files are written with the editor tools or with Python using encoding='utf-8'. They are never piped through Get-Content, Set-Content, Out-File, here-strings, or -replace.
tests/test_pb002f.py includes a UTF-8 round-trip check over the Traditional Chinese fields of the repaired catalog.

Verdict: FIRST_PUBLIC_BATCH_READY_FOR_OWNER_APPROVAL. No approval of any record is implied.
