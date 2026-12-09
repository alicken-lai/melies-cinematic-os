# Usage

Install development tools without a global install:

```bash
python -m venv .venv
.venv\Scripts\python -m pip install pytest jsonschema
```

On Unix, use `.venv/bin/python` instead.

## Audit

```bash
python -m engine audit --source-dir sources/private
```

This hashes the local sources, writes `reports/ingestion-audit.json`, and refreshes public counts. It does not copy prompt bodies into tracked files. Exit code 2 means a reconciliation gate failed; the report still contains the actual counts.

## Validate, search, plan, render

```bash
python -m engine validate
python -m engine search --query "dolly"
python -m engine search --query "dolly" --private
python -m engine plan-check --plan tests/fixtures/shot-plan.json
python -m engine plan-check --intent tests/fixtures/user-intent.json
python -m engine render --plan tests/fixtures/shot-plan.json --target google-flow
python -m engine build-public
```

The golden plan is 15,000 ms, five contiguous shots, 24 fps editorial target, 360 frames. The render states `capability_unverified` for Google Flow and says that no video was generated.

## Tests

```bash
python -m pytest -q -m "not private"
python -m pytest -q -m private
```

CI runs the public marker only. The private marker needs the gitignored sources.

## Rights gate

`python -m engine build-public` exports records whose `rights_status` is `approved`. Unknown records stay out of `dist/` even if the private index exists.
