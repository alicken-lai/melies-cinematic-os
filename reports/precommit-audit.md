# Pre-commit audit

The manifest hash excludes reports/release-manifest.json.
Its detached digest is stored only in build/evidence after sealing.
This file does not record a commit SHA. That value is captured after commit, outside the commit.

## Gates

- automated_tests: PASS
- clean_environment: PASS
- deterministic_rebuild: PASS
- inventory: PASS
- leak_prevention: PASS
- owner_decision_register: PASS
- private_workflow: PASS
- public_private_isolation: PASS
- publication_security: PASS
- rights_classification: PASS
- schema_validation: PASS
- secret_scan: PASS
- source_integrity: PASS

Security findings: 0

Staging must list manifest paths explicitly. git add . and git add -A are not used.
