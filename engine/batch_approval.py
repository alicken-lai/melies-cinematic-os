# SPDX-License-Identifier: Apache-2.0
"""Manifest-based batch review (owner decision D18) on top of record-level review events.

A batch manifest lists components with their exact hashes. A human confirms the manifest by
quoting its canonical digest. Only then does each listed decision expand into one ordinary,
individually auditable review event, which is checked by review_event_errors like any other
event. This module never signs, confirms or records anything by itself. A template, a ZIP
checksum or an agent recommendation is not an approval.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from engine.jsonio import load_json
from engine.review_workflow import (
    DATE_RE,
    HUMAN_ROLES,
    _decision_allowed,
    _role_allowed,
    approval_state,
    component_sha256,
    review_event_errors,
    stable_record_sha256,
)

try:
    import jsonschema
except ImportError:  # pragma: no cover - CI installs the extra
    jsonschema = None

MANIFEST_TYPE = "melies-batch-review-manifest"
MANIFEST_VERSION = "1.0.0"
CONFIRMATION_KEY = "confirmation"
DEFERRED = "deferred"
LEVELS = ("L1", "L2", "L3")
DEFAULT_ROLE = {"technical": "independent_pm_reviewer", "rights": "project_owner", "publication": "project_owner"}
SOURCE_KEYS = ("id", "license", "locally_cached", "publisher", "retrieved", "title", "url")
SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "batch-approval-manifest.schema.json"
EVENT_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "review-event.schema.json"


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _sha(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def entry_key(entry: dict[str, Any]) -> str:
    return f"{entry.get('asset_id')}#{entry.get('component')}#{entry.get('review_type')}"


def manifest_digest(manifest: dict[str, Any]) -> str:
    """SHA-256 of the canonical manifest without its confirmation block, which quotes this digest."""
    body = {key: value for key, value in manifest.items() if key != CONFIRMATION_KEY}
    return _sha(body)


def shared_dependency_sha256(record: dict[str, Any], sources: dict[str, dict[str, Any]]) -> str:
    """The record id plus the registry entries of every cited source. Both components depend on them."""
    cited = sorted({str(item) for item in record.get("research_evidence") or []})
    rows = [{key: sources[item].get(key) for key in SOURCE_KEYS if key in sources[item]} if item in sources else {"id": item, "missing": True} for item in cited]
    return _sha({"record_id": record.get("id"), "sources": rows})


def rights_record_sha256(row: dict[str, Any]) -> str:
    return _sha(row)


def build_entry(
    record: dict[str, Any],
    level: str,
    review_type: str,
    *,
    sources: dict[str, dict[str, Any]],
    proposed_decision: str,
    supporting_evidence: list[str],
    decision_rationale: str,
    rights_row: dict[str, Any] | None = None,
    technical_errors: list[str] | None = None,
    current_approval_status: str = "pending_review",
) -> dict[str, Any]:
    rid = str(record["id"])
    return {
        "asset_id": rid,
        "component": level,
        "component_id": f"{rid}#{level}",
        "component_sha256": component_sha256(record, level),
        "current_approval_status": current_approval_status,
        "decision_rationale": decision_rationale,
        "proposed_decision": proposed_decision,
        "record_stable_sha256": stable_record_sha256(record),
        "record_version": record.get("record_version"),
        "review_date": None,
        "review_type": review_type,
        "reviewer_role": DEFAULT_ROLE[review_type],
        "rights_record": (
            {"rights_review_version": rights_row.get("rights_review_version"), "sha256": rights_record_sha256(rights_row)}
            if rights_row is not None
            else None
        ),
        "shared_dependency_sha256": shared_dependency_sha256(record, sources),
        "supporting_evidence": list(supporting_evidence),
        "technical_errors": list(technical_errors or []),
    }


def unsigned_template(batch_id: str, entries: list[dict[str, Any]], *, prepared_by: str, prepared_date: str, notes: list[str]) -> dict[str, Any]:
    return {
        "batch_id": batch_id,
        "entries": sorted(entries, key=entry_key),
        "manifest_type": MANIFEST_TYPE,
        "manifest_version": MANIFEST_VERSION,
        "notes": list(notes),
        "prepared_by": prepared_by,
        "prepared_date": prepared_date,
        "template_only": True,
        CONFIRMATION_KEY: {
            "confirmation_date": None,
            "confirmed": False,
            "confirmed_by": None,
            "decisions": {},
            "manifest_sha256": None,
            "reviewer_role": None,
            "statement": None,
        },
    }


def schema_errors(manifest: dict[str, Any], schema_path: Path = SCHEMA_PATH) -> list[str]:
    if not schema_path.exists():
        return [f"missing {schema_path.name}"]
    if jsonschema is None:
        return ["jsonschema is not installed"]
    validator = jsonschema.Draft202012Validator(load_json(schema_path))
    return [f"schema: {issue.message}" for issue in validator.iter_errors(manifest)]


def confirmation_errors(manifest: dict[str, Any], digest: str) -> list[str]:
    confirmation = manifest.get(CONFIRMATION_KEY) or {}
    errors: list[str] = []
    if manifest.get("template_only") is not False:
        errors.append("unsigned template: template_only must be false in a confirmed manifest")
    if confirmation.get("confirmed") is not True:
        errors.append("unconfirmed manifest: no human confirmation is recorded")
    if not str(confirmation.get("confirmed_by") or "").strip():
        errors.append("unconfirmed manifest: confirmed_by is missing")
    if str(confirmation.get("reviewer_role") or "") not in HUMAN_ROLES:
        errors.append("unauthorized reviewer role for the confirmation")
    if not DATE_RE.match(str(confirmation.get("confirmation_date") or "")):
        errors.append("unconfirmed manifest: confirmation date is missing")
    if confirmation.get("manifest_sha256") != digest:
        errors.append("confirmation does not quote this manifest digest")
    if len(str(confirmation.get("statement") or "").strip()) < 20:
        errors.append("unconfirmed manifest: confirmation statement is missing")
    return errors


def _existing_valid(events: list[dict[str, Any]], record: dict[str, Any], entry: dict[str, Any]) -> tuple[bool, bool]:
    """(an approved event is still valid, an approved event exists but is stale)."""
    valid = stale = False
    for event in events:
        if (
            event.get("record_id") != entry.get("asset_id")
            or event.get("review_type") != entry.get("review_type")
            or event.get("component") != entry.get("component")
            or event.get("binding") != "component"
            or event.get("decision") != "approved"
        ):
            continue
        state = approval_state(event, record)
        if state["applied"]:
            valid = True
        elif state["invalidated"]:
            stale = True
    return valid, stale


def _entry_reasons(
    entry: dict[str, Any],
    record: dict[str, Any],
    decision: str,
    signer_role: str,
    sources: dict[str, dict[str, Any]],
    rights_rows: dict[str, dict[str, Any]],
    technical_errors: dict[str, list[str]],
) -> list[str]:
    reasons: list[str] = []
    level = str(entry.get("component") or "")
    review_type = str(entry.get("review_type") or "")
    if level not in LEVELS:
        return ["component is not L1, L2 or L3"]
    if entry.get("component_sha256") != component_sha256(record, level):
        reasons.append("hash mismatch: the listed component hash is not the current component hash")
    if entry.get("record_version") != record.get("record_version"):
        reasons.append("stale content: the record was revised after the manifest was prepared")
    if entry.get("shared_dependency_sha256") != shared_dependency_sha256(record, sources):
        reasons.append("modified shared dependency: a cited source registry entry or the record id changed")
    if not _decision_allowed(review_type, decision):
        reasons.append("decision is not valid for the review type")
    elif entry.get("reviewer_role") != signer_role or not _role_allowed(review_type, signer_role, decision):
        reasons.append("unauthorized reviewer role for this entry")
    if decision == "approved":
        if review_type == "rights":
            current = rights_rows.get(str(entry.get("asset_id")))
            reference = entry.get("rights_record") or {}
            if not [item for item in entry.get("supporting_evidence") or [] if str(item).strip()] or current is None:
                reasons.append("missing rights evidence")
            elif reference.get("sha256") != rights_record_sha256(current):
                reasons.append("missing rights evidence: the cited individual rights record is not the current one")
            else:
                bound = (current.get("bound_hashes") or {}).get(f"{level}_sha256") or (current.get("component_sha256") or {}).get(level)
                if bound is not None and bound != component_sha256(record, level):
                    reasons.append("missing rights evidence: the rights record is bound to a different component hash")
        open_errors = list(entry.get("technical_errors") or []) + list(technical_errors.get(str(entry.get("asset_id")), []))
        if open_errors:
            reasons.append("unresolved mandatory technical errors: " + "; ".join(sorted(set(open_errors))[:5]))
        if len(str(entry.get("decision_rationale") or "").strip()) < 20:
            reasons.append("decision rationale is missing")
    return reasons


def validate_manifest(
    manifest: dict[str, Any],
    records: dict[str, dict[str, Any]],
    *,
    sources: dict[str, dict[str, Any]],
    rights_rows: dict[str, dict[str, Any]] | None = None,
    existing_events: list[dict[str, Any]] | None = None,
    technical_errors: dict[str, list[str]] | None = None,
    check_schema: bool = True,
) -> dict[str, Any]:
    """Check a manifest and expand confirmed, qualified entries into individual events.

    Returns per-entry outcomes. Nothing is written. Partial approval is supported: an entry that
    is deferred or rejected does not block the other entries, but a manifest-level error blocks all.
    """
    rights_rows = rights_rows or {}
    existing_events = existing_events or []
    technical_errors = technical_errors or {}
    digest = manifest_digest(manifest)
    manifest_errors = schema_errors(manifest) if check_schema else []
    if manifest.get("manifest_type") != MANIFEST_TYPE:
        manifest_errors.append("not a batch review manifest")
    manifest_errors.extend(confirmation_errors(manifest, digest))
    confirmation = manifest.get(CONFIRMATION_KEY) or {}
    decisions: dict[str, str] = dict(confirmation.get("decisions") or {})
    entries = list(manifest.get("entries") or [])
    keys = [entry_key(entry) for entry in entries]
    if len(keys) != len(set(keys)):
        manifest_errors.append("duplicate entries for the same component and review type")
    for key in sorted(set(decisions) - set(keys)):
        manifest_errors.append(f"unlisted asset: a decision names {key}, which the manifest does not list")
    signer_role = str(confirmation.get("reviewer_role") or "")
    outcomes: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    for entry in entries:
        key = entry_key(entry)
        record = records.get(str(entry.get("asset_id")))
        decision = str(decisions.get(key) or DEFERRED)
        if record is None:
            outcomes.append({"entry": key, "reasons": ["unlisted asset: the record is not in the current catalog"], "status": "rejected"})
            continue
        still_valid, stale = _existing_valid(existing_events, record, entry)
        if decision == DEFERRED:
            status = "unchanged_valid_approval" if still_valid else "deferred"
            outcomes.append({"entry": key, "reasons": ["stale earlier approval needs a new decision"] if stale and not still_valid else [], "status": status})
            continue
        if still_valid and decision == "approved":
            outcomes.append({"entry": key, "reasons": ["an unchanged, valid approval already exists; no new event is needed"], "status": "unchanged_valid_approval"})
            continue
        reasons = _entry_reasons(entry, record, decision, signer_role, sources, rights_rows, technical_errors)
        if manifest_errors:
            outcomes.append({"entry": key, "reasons": reasons, "status": "blocked_by_manifest_errors"})
            continue
        if reasons:
            outcomes.append({"entry": key, "reasons": reasons, "status": "rejected"})
            continue
        event = {
            "batch_id": manifest.get("batch_id"),
            "batch_manifest_sha256": digest,
            "binding": "component",
            "component": entry["component"],
            "content_sha256": entry["component_sha256"],
            "decision": decision,
            "evidence": [*entry.get("supporting_evidence", []), f"batch manifest {manifest.get('batch_id')} sha256 {digest}"],
            "rationale": entry.get("decision_rationale", ""),
            "record_id": entry["asset_id"],
            "review_date": entry.get("review_date") or confirmation.get("confirmation_date"),
            "review_type": entry["review_type"],
            "reviewer": confirmation.get("confirmed_by"),
            "reviewer_role": signer_role,
        }
        event_errors = review_event_errors(event, record, EVENT_SCHEMA_PATH)
        if event_errors:
            outcomes.append({"entry": key, "reasons": event_errors, "status": "rejected"})
            continue
        outcomes.append({"entry": key, "reasons": ["replaces a stale earlier approval"] if stale else [], "status": "expanded_to_event"})
        events.append(event)
    counts: dict[str, int] = {}
    for row in outcomes:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return {
        "counts": dict(sorted(counts.items())),
        "entries": outcomes,
        "events": events,
        "manifest_errors": manifest_errors,
        "manifest_sha256": digest,
        "ok": not manifest_errors,
    }
