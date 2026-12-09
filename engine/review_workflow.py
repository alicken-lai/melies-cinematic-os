# SPDX-License-Identifier: Apache-2.0
"""Record-level review events.

An event is not D05 policy approval and not permission to commit or push.
Agent self-scores are not events and cannot approve a record.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from engine.jsonio import load_json

try:
    import jsonschema
except ImportError:  # pragma: no cover - CI installs the extra
    jsonschema = None

TECHNICAL_STATUSES = ("pending_review", "revision_required", "approved", "rejected")
RIGHTS_STATUSES = ("unknown", "pending_review", "approved", "restricted", "rejected")
PUBLICATION_STATUSES = ("withheld", "approved", "published")
HUMAN_ROLES = ("project_owner", "independent_pm_reviewer")
OWNER_ONLY = ("project_owner",)
BLOCKED_ROLES = ("cursor_agent", "agent")
VOLATILE_FIELDS = frozenset({"technical_review_status", "rights_review_status", "publication_status_normalized"})
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


def content_record(record: dict[str, Any]) -> dict[str, Any]:
    """Drop status mirrors so recording a decision does not change the content hash."""
    return {key: value for key, value in record.items() if key not in VOLATILE_FIELDS}


def canonical_json(record: dict[str, Any]) -> str:
    return json.dumps(content_record(record), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def content_sha256(record: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()


COMPONENT_STATUS_KEYS = ("technical_review_status", "rights_status", "publication_status")
BINDINGS = ("legacy_record", "stable_record", "component")


def stable_content_record(record: dict[str, Any]) -> dict[str, Any]:
    """Content view that ignores every status mirror, nested ones included.

    Recording a review decision flips statuses inside knowledge_components. The legacy
    hash changes when that happens. This view does not, so a full-record binding
    survives the act of recording an approval.
    """
    content = content_record(record)
    components = content.get("knowledge_components")
    if isinstance(components, dict):
        content["knowledge_components"] = {
            level: {key: value for key, value in body.items() if key not in COMPONENT_STATUS_KEYS}
            if isinstance(body, dict)
            else body
            for level, body in components.items()
        }
    return content


def stable_record_sha256(record: dict[str, Any]) -> str:
    text = json.dumps(stable_content_record(record), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def component_body(record: dict[str, Any], level: str) -> dict[str, Any]:
    """The exact field set a component exports, plus the record id."""
    declared = (record.get("knowledge_components") or {}).get(level, {})
    fields = sorted({str(field) for field in declared.get("fields") or []} - {"id"})
    body = {field: record[field] for field in fields if field in record}
    body["id"] = record.get("id")
    return body


def component_sha256(record: dict[str, Any], level: str) -> str:
    text = json.dumps(component_body(record, level), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def expected_event_hash(event: dict[str, Any], record: dict[str, Any]) -> str:
    """Hash an event must carry. Events without a binding keep the legacy full-record meaning."""
    binding = str(event.get("binding") or "legacy_record")
    if binding == "component":
        return component_sha256(record, str(event.get("component") or ""))
    if binding == "stable_record":
        return stable_record_sha256(record)
    return content_sha256(record)


def recommendation_for_score(total: int, hard_fails: list[str]) -> str:
    """Map a self-score to a recommendation. Hard fails override the numeric band."""
    if hard_fails:
        return "REJECTED"
    if total >= 90:
        return "APPROVAL_RECOMMENDED"
    if total >= 80:
        return "MINOR_REVISION"
    if total >= 60:
        return "MAJOR_REVISION"
    return "REJECTED"


def normalize_publication_status(value: str) -> str:
    if value in {"withheld", "withheld_pending_review"}:
        return "withheld"
    if value in PUBLICATION_STATUSES:
        return value
    return "withheld"


def _decision_allowed(review_type: str, decision: str) -> bool:
    if review_type == "technical":
        return decision in TECHNICAL_STATUSES
    if review_type == "rights":
        return decision in RIGHTS_STATUSES
    if review_type == "publication":
        return decision in PUBLICATION_STATUSES
    return False


def _role_allowed(review_type: str, role: str, decision: str) -> bool:
    if role in BLOCKED_ROLES or role not in HUMAN_ROLES:
        return False
    if decision == "approved" and review_type in {"rights", "publication"}:
        return role in OWNER_ONLY
    return True


def review_event_errors(event: dict[str, Any], record: dict[str, Any], schema_path: Path | None = None) -> list[str]:
    """Validate one event against one record. This does not write the event."""
    errors: list[str] = []
    if schema_path is not None and schema_path.exists():
        if jsonschema is None:
            errors.append("jsonschema is not installed")
        else:
            schema = load_json(schema_path)
            validator = jsonschema.Draft202012Validator(schema)
            for issue in validator.iter_errors(event):
                errors.append(issue.message)
    role = str(event.get("reviewer_role") or "")
    review_type = str(event.get("review_type") or "")
    decision = str(event.get("decision") or "")
    if role in BLOCKED_ROLES:
        errors.append("this reviewer role cannot record a review decision")
    if not _decision_allowed(review_type, decision):
        errors.append("decision is not valid for the review type")
    elif not _role_allowed(review_type, role, decision):
        errors.append("reviewer role is not authorized for this decision")
    if event.get("record_id") != record.get("id"):
        errors.append("record id does not match")
    digest = str(event.get("content_sha256") or "")
    if str(event.get("binding") or "legacy_record") not in BINDINGS:
        errors.append("binding is not a known hash binding")
    elif event.get("binding") == "component" and (event.get("component") or "") not in {"L1", "L2", "L3"}:
        errors.append("component binding needs a component level")
    elif digest != expected_event_hash(event, record):
        errors.append("content hash does not match")
    if not DATE_RE.match(str(event.get("review_date") or "")):
        errors.append("review date is missing")
    evidence = event.get("evidence")
    if decision == "approved":
        if not isinstance(evidence, list) or not [item for item in evidence if str(item).strip()]:
            if review_type == "rights":
                errors.append("missing rights evidence")
            else:
                errors.append("missing review evidence")
        if len(str(event.get("rationale") or "").strip()) < 20:
            errors.append("decision rationale is missing")
    return errors


def approval_state(event: dict[str, Any], record: dict[str, Any]) -> dict[str, Any]:
    """Return whether an approval still applies. A material edit invalidates it."""
    binding = str(event.get("binding") or "legacy_record")
    if binding not in BINDINGS or (binding == "component" and event.get("component") not in {"L1", "L2", "L3"}):
        digest_matches = False
    else:
        digest_matches = event.get("content_sha256") == expected_event_hash(event, record)
    if not digest_matches:
        fallback = "withheld" if event.get("review_type") == "publication" else "pending_review"
        return {
            "applied": False,
            "invalidated": True,
            "reason": "content hash changed; the approval no longer applies",
            "status": fallback,
        }
    errors = review_event_errors(event, record)
    if errors or event.get("decision") != "approved":
        fallback = "withheld" if event.get("review_type") == "publication" else "pending_review"
        return {"applied": False, "invalidated": False, "reason": "; ".join(errors), "status": fallback}
    return {"applied": True, "invalidated": False, "reason": "", "status": "approved"}
