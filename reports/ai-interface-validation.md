# AI interface validation

Local v0.2.0. No model API was called. This branch is not committed or pushed.

## Command

`.venv\Scripts\python -m pytest -q --tb=short`

Exit code: 0

Result: 32 passed.

The run includes the private marker because the local sources are present. Public CI on the v0.1 commit does not run private tests.

## Coverage

- Exact id `CAM-0001` is found only with `--private`.
- `CAM-001` is unknown.
- Category filtering, unapproved aliases, tie-breaks, and a zero retrieval budget were tested with synthetic records.
- Public search does not open the private index.
- Empty approved catalog returns an availability warning.
- Missing rights metadata and an invalid technique schema fail.
- Catalog rebuild hash is stable.
- The socket connection path was blocked during catalog and context calls.

Approved public techniques remain 0. Extension candidates remain 75. Declared entries remain 424. Observed rows remain 386.
