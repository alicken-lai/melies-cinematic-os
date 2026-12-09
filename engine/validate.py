# SPDX-License-Identifier: Apache-2.0
"""Validate committed public contracts. This does not call a model."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engine.constants import ALL_STYLES, CATEGORIES, REGISTERED_STYLES, STYLES
from engine.jsonio import load_json
from engine.publication_gate import repository_publication_errors
from engine.release_audit import verify_release_manifest
from engine.rights import fail_closed_errors
from engine.scan import public_leak_errors

try:
    import jsonschema
except ImportError:  # pragma: no cover - CI installs the extra
    jsonschema = None


def _schema(root: Path, name: str) -> dict[str, Any]:
    return load_json(root / "schemas" / name)


def _check(instance: Any, schema: dict[str, Any], label: str, errors: list[str]) -> None:
    if jsonschema is None:
        errors.append("jsonschema is not installed")
        return
    validator = jsonschema.Draft202012Validator(schema)
    for issue in sorted(validator.iter_errors(instance), key=lambda item: list(item.path)):
        errors.append(f"{label}: {issue.message}")


def validate_repo(root: Path) -> list[str]:
    errors: list[str] = []
    errors.extend(public_leak_errors(root))
    taxonomy = load_json(root / "knowledge" / "taxonomy.json")
    ids = [item["category_id"] for item in taxonomy["categories"]]
    if ids != [item["category_id"] for item in CATEGORIES]:
        errors.append("taxonomy category order does not match the 13-category source order")
    registry = load_json(root / "styles" / "registry.json")
    style_ids = [item["id"] for item in registry["styles"]]
    if style_ids != [item[0] for item in ALL_STYLES]:
        errors.append("style registry is not the 14 source identities followed by the 6 D10 identities")
    for style_id, title in REGISTERED_STYLES:
        registered = load_json(root / "styles" / "profiles" / f"{style_id}.json")
        _check(registered, _schema(root, "style-profile.schema.json"), style_id, errors)
        if registered["title_en"] != title:
            errors.append(f"{style_id} title drifted")
        if registered["rights_status"] == "approved" or registered.get("publication_status") not in {"withheld"}:
            errors.append(f"{style_id} was approved without a record-level review event")
        if registered.get("candidate_technique_ids"):
            errors.append(f"{style_id} public profile lists technique mappings; bodies stay private")
        for status in ("technical_review_status", "rights_review_status", "model_verification_status", "license_status", "version_history"):
            if status not in registered:
                errors.append(f"{style_id} is missing {status}")
        errors.extend(fail_closed_errors(registered, label=style_id))
    for style_id, title in STYLES:
        profile = load_json(root / "styles" / "profiles" / f"{style_id}.json")
        _check(profile, _schema(root, "style-profile.schema.json"), style_id, errors)
        if profile["candidate_technique_ids"]:
            errors.append(f"{style_id} has fabricated technique mappings")
        if profile["title_en"] != title:
            errors.append(f"{style_id} title drifted")
        if profile["rights_status"] != "unknown":
            errors.append(f"{style_id} rights were set without an approval record")
        errors.extend(fail_closed_errors(profile, label=style_id))
    capabilities = load_json(root / "adapters" / "google-flow" / "capabilities.json")
    _check(capabilities, _schema(root, "model-capabilities.schema.json"), "google-flow", errors)
    agnostic = load_json(root / "adapters" / "model-agnostic" / "capabilities.json")
    _check(agnostic, _schema(root, "model-capabilities.schema.json"), "model-agnostic", errors)
    if capabilities.get("status") != "capability_unverified":
        errors.append("google-flow status must stay capability_unverified until evidence exists")
    if capabilities.get("supported_duration") != "unknown":
        errors.append("google-flow native duration must not be guessed")
    masters = load_json(root / "prompts" / "masters" / "manifest.json")
    if masters.get("preferred") is not None:
        errors.append("a master was marked preferred without an owner decision")
    versions = [item["version"] for item in masters["records"]]
    if versions != ["V17", "V16"]:
        errors.append("V16 and V17 must both be present and separate")
    template_schema = _schema(root, "prompt-template.schema.json")
    for record in masters["records"]:
        if record.get("body_included") or record.get("preferred") or record.get("canonical"):
            errors.append(f"{record['id']} must stay withheld, unpreferred, and non-canonical")
        _check(record, template_schema, record["id"], errors)
    templates = load_json(root / "prompts" / "templates" / "manifest.json")
    if len(templates["records"]) != 15:
        errors.append("expected 15 withheld style template records, including two STY-10 occurrences")
    for record in templates["records"]:
        if record.get("body_included") or record.get("canonical"):
            errors.append(f"{record['id']} must stay withheld")
        _check(record, template_schema, record["id"], errors)
    aliases = load_json(root / "knowledge" / "aliases.json")
    if aliases.get("slash_reconciliation") != "unresolved":
        errors.append("slash groups must stay unresolved")
    if aliases.get("aliases") or aliases.get("variants"):
        errors.append("approved alias or variant lists must stay empty until review")
    catalog = load_json(root / "knowledge" / "techniques" / "catalog.json")
    if catalog.get("approved_count") != 0 or catalog.get("records"):
        errors.append("public catalog must be empty while source rights are unknown")
    audit_path = root / "reports" / "ingestion-audit.json"
    if not audit_path.exists():
        errors.append("missing reports/ingestion-audit.json")
    else:
        audit = load_json(audit_path)
        if audit["gates"]["src001"] != "pass" or audit["gates"]["src002"] != "pass":
            errors.append("ingestion gates are not pass")
        if audit["src001"]["observed_rows"] != 386 or audit["src001"]["declared_sum"] != 424:
            errors.append("SRC-001 reconciliation counts drifted")
        if audit["src001"]["gap"] != 38:
            errors.append("heading gap must remain the unresolved difference 38")
        if audit["approved_public_records"] != 0:
            errors.append("approved public record count is not zero")
        if audit["src002"]["preferred_master"] is not None:
            errors.append("preferred master must stay undecided")
    intent = load_json(root / "tests" / "fixtures" / "user-intent.json")
    plan = load_json(root / "tests" / "fixtures" / "shot-plan.json")
    _check(intent, _schema(root, "user-intent.schema.json"), "user-intent", errors)
    _check(plan, _schema(root, "shot-plan.schema.json"), "shot-plan", errors)
    _check(
        load_json(root / "evals" / "cases" / "synthetic-15s.json"),
        _schema(root, "eval-case.schema.json"),
        "eval-case",
        errors,
    )
    dist = root / "dist" / "index.json"
    if dist.exists():
        index = load_json(dist)
        if index.get("approved_technique_count") != 0:
            errors.append("dist published techniques while none are approved")
        techniques = load_json(root / "dist" / "techniques.json")
        if techniques.get("records"):
            errors.append("dist/techniques.json is not empty")
    else:
        errors.append("dist/index.json is missing; run build-public")
    for rel in (
        "knowledge/taxonomy.json",
        "knowledge/aliases.json",
        "knowledge/techniques/catalog.json",
        "knowledge/supplementary/index.json",
        "styles/registry.json",
    ):
        errors.extend(fail_closed_errors(load_json(root / rel), label=rel))
    for source in load_json(root / "sources" / "registry.json")["sources"]:
        errors.extend(fail_closed_errors(source, label=str(source.get("source_id"))))
    errors.extend(verify_release_manifest(root))
    errors.extend(repository_publication_errors(root))
    for path in (root / "prompts").rglob("*.json"):
        text = path.read_text(encoding="utf-8")
        payload = json.loads(text)
        if isinstance(payload, dict) and payload.get("body_included") is True:
            errors.append(f"{path.name} includes a withheld body")
    return errors
