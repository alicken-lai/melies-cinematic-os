# SPDX-License-Identifier: Apache-2.0
"""L1, L2, and L3 knowledge components. A missing upper level does not block L1."""

from __future__ import annotations

from typing import Any

from engine.review_workflow import review_event_errors

L1_FIELDS = (
    "id",
    "name_en",
    "name_zh_tw",
    "definition_en",
    "definition_zh_tw",
    "technical_principles",
    "technical_principles_zh_tw",
    "visual_characteristics",
    "research_evidence",
    "claim_citations",
    "provenance",
)
L2_FIELDS = (
    "prompt_en",
    "cinematic_applications",
    "emotional_intent",
    "compatible_technique_candidates",
    "conflicting_technique_candidates",
    "compatible_style_candidates",
    "negative_constraints",
)
L3_FIELDS = ("model_evidence",)


def _component(level: str, fields: tuple[str, ...], *, evidence_status: str, heuristic: bool) -> dict[str, Any]:
    return {
        "blocks_lower_levels": False,
        "evidence_status": evidence_status,
        "fields": list(fields),
        "heuristic": heuristic,
        "level": level,
        "publication_status": "withheld",
        "required_for_l1_publication": level == "L1",
        "rights_status": "pending_review",
        "technical_review_status": "pending_review",
    }


def knowledge_components(record: dict[str, Any], evidence_status: str) -> dict[str, Any]:
    """Component approvals stay pending. This function does not grant them."""
    return {
        "L1": _component("L1", L1_FIELDS, evidence_status=evidence_status, heuristic=False),
        "L2": _component("L2", L2_FIELDS, evidence_status="heuristic", heuristic=True),
        "L3": _component("L3", L3_FIELDS, evidence_status="absent", heuristic=False),
    }


def component_exportable(component: dict[str, Any]) -> bool:
    return (
        component.get("technical_review_status") == "approved"
        and component.get("rights_status") == "approved"
        and component.get("publication_status") == "approved"
    )


def exportable_fields(record: dict[str, Any]) -> dict[str, Any]:
    """Return only fields whose component has its own approvals."""
    components = record.get("knowledge_components") or {}
    exported: dict[str, Any] = {}
    for component in components.values():
        if not component_exportable(component):
            continue
        for field in component.get("fields") or []:
            if field in record:
                exported[field] = record[field]
    if exported:
        exported["id"] = record.get("id")
    return exported


def component_approval_errors(record: dict[str, Any], level: str, events: list[dict[str, Any]]) -> list[str]:
    """Why a component's approvals do not authorize its exact current content.

    A component needs one valid, approved event of each review type, bound to the
    component hash of the current field set. Events bound to another revision or
    another component do not count.
    """
    errors: list[str] = []
    for review_type in ("technical", "rights", "publication"):
        matching = [
            event
            for event in events
            if event.get("record_id") == record.get("id")
            and event.get("review_type") == review_type
            and event.get("component") == level
            and event.get("binding") == "component"
            and event.get("decision") == "approved"
        ]
        if not matching:
            errors.append(f"{level} has no component-bound {review_type} approval")
            continue
        if not any(not review_event_errors(event, record) for event in matching):
            errors.append(f"{level} {review_type} approval is stale or invalid for the current content")
    return errors


def verified_exportable_fields(record: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
    """Export a component only when its statuses and its component-bound events agree."""
    components = record.get("knowledge_components") or {}
    exported: dict[str, Any] = {}
    for level in sorted(components):
        component = components[level]
        if not component_exportable(component) or component_approval_errors(record, level, events):
            continue
        for field in component.get("fields") or []:
            if field in record:
                exported[field] = record[field]
    if exported:
        exported["id"] = record.get("id")
    return exported


def l1_blocked_by_optional_gaps(record: dict[str, Any]) -> bool:
    components = record.get("knowledge_components") or {}
    for key, component in components.items():
        if key == "L1":
            continue
        if component.get("blocks_lower_levels") is True:
            return True
    return False
