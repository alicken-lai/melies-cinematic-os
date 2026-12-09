# Retrieval protocol

Pin a commit before treating an export as stable.
The audited v0.1 publication commit is `133188ae8da823ee388f18eebe56fe0e4473169d`.
A commit-pinned raw URL for that baseline index is `https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/133188ae8da823ee388f18eebe56fe0e4473169d/dist/index.json`.
v0.2 files in a dirty working tree have no raw URL until a later, separate publication decision.

`llms.txt` is a navigation convention. It is not a guaranteed automatic integration with every AI platform.

Public retrieval reads approved records only. It does not fall back to the private index.
Candidate, technically reviewed, rights approved, publication eligible, locally exported, and remotely published are separate states.
L1 core knowledge does not require L3 model evidence. Each exported component still needs its own approvals.
If the approved catalog is empty, the response carries an availability warning and does not invent a technique.
Rank order is a deterministic heuristic with a stable id tie-break. It is not experimentally validated effectiveness.

Commands:

- `python -m engine catalog-info`
- `python -m engine search --query "dolly"`
- `python -m engine search --category camera-movement`
- `python -m engine get-technique --id CAM-001`
- `python -m engine get-style --id STY-11`
- `python -m engine search --query "cinematic tension" --limit 10`

Private access requires `--private`.
