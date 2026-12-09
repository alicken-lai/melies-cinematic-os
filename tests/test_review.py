# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import subprocess
from pathlib import Path

from engine.jsonio import dump_json, load_json
from engine.original_knowledge import is_publicly_eligible, publication_blockers, published_records, write_original_outputs
from engine.publication_gate import body_errors_in_payload, repository_publication_errors
from engine.review_pack import access_level, asserted_access_error, build_review_pack
from engine.review_workflow import (
    approval_state,
    content_sha256,
    recommendation_for_score,
    review_event_errors,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "review-event.schema.json"


def _pending() -> dict[str, object]:
    return {
        "definition_en": "A synthetic camera move used only to test the publication gate and the review workflow.",
        "generation_method": "agent_draft",
        "human_review": False,
        "id": "MCO-CAM-9001",
        "license": None,
        "originality_status": "pending_review",
        "prompt_en": "Synthetic prompt text used only by the publication gate test.",
        "provenance": "synthetic_fixture",
        "publication_status": "withheld_pending_review",
        "research_evidence": ["SYNTHETIC"],
        "rights_status": "pending_review",
        "technical_verification_status": "evidence_located_pending_human_review",
    }


def _cleared(record: dict[str, object]) -> dict[str, object]:
    cleared = dict(record)
    cleared.update(
        {
            "human_review": True,
            "license": "CC-BY-4.0",
            "originality_status": "resolved",
            "publication_status": "approved",
            "rights_status": "approved",
            "technical_verification_status": "reviewed",
        }
    )
    return cleared


def _event(record: dict[str, object], **overrides: object) -> dict[str, object]:
    event: dict[str, object] = {
        "content_sha256": content_sha256(record),
        "decision": "approved",
        "evidence": ["synthetic reviewer note"],
        "rationale": "Synthetic rationale long enough for the approval event.",
        "record_id": record["id"],
        "review_date": "2026-12-09",
        "review_type": "technical",
        "reviewer": "Synthetic Reviewer",
        "reviewer_role": "independent_pm_reviewer",
    }
    event.update(overrides)
    return event


def test_review_event_schema_and_reviewer_authorization() -> None:
    record = _pending()
    assert review_event_errors(_event(record), record, SCHEMA) == []
    agent = _event(record, reviewer_role="cursor_agent")
    assert any("reviewer role" in error or "not one of" in error for error in review_event_errors(agent, record, SCHEMA))
    rights = _event(record, review_type="rights", reviewer_role="independent_pm_reviewer")
    assert any("not authorized" in error for error in review_event_errors(rights, record, SCHEMA))
    owner = _event(record, review_type="rights", reviewer_role="project_owner")
    assert review_event_errors(owner, record, SCHEMA) == []


def test_content_hash_must_match_and_material_edit_invalidates_approval() -> None:
    record = _pending()
    event = _event(record, reviewer_role="project_owner")
    assert approval_state(event, record)["applied"] is True
    edited = dict(record)
    edited["definition_en"] = str(record["definition_en"]) + " A material wording change."
    state = approval_state(event, edited)
    assert state["applied"] is False
    assert state["invalidated"] is True
    assert state["status"] == "pending_review"
    mirrored = dict(record)
    mirrored["technical_review_status"] = "approved"
    assert content_sha256(mirrored) == content_sha256(record)


def test_missing_rights_evidence_blocks_approval() -> None:
    record = _pending()
    event = _event(record, evidence=[], review_type="rights", reviewer_role="project_owner")
    errors = review_event_errors(event, record, SCHEMA)
    assert "missing rights evidence" in errors


def test_pending_record_is_rejected_and_gate_catches_bodies_outside_dist() -> None:
    pending = _pending()
    assert is_publicly_eligible(pending) is False
    assert published_records([pending]) == []
    assert "rights status is not approved" in publication_blockers(pending)
    assert body_errors_in_payload("reports/injected.json", pending)
    assert body_errors_in_payload("knowledge/original/injected.json", pending)
    assert body_errors_in_payload("dist/techniques.json", {"records": [pending]})
    assert body_errors_in_payload("build/review/local.json", pending) == []
    assert body_errors_in_payload("knowledge/original/techniques/catalog.json", {"id": "MCO-CAM-9001", "rights_status": "pending_review"}) == []
    assert body_errors_in_payload("knowledge/cleared.json", _cleared(pending)) == []
    index = {"id": pending["id"], "body_withheld": True, "rights_status": "pending_review"}
    assert body_errors_in_payload("docs/index-only.json", index) == []


def test_repository_gate_accepts_the_working_tree_and_ignores_the_pack(tmp_path: Path) -> None:
    injected = tmp_path / "frameworks" / "pending.json"
    dump_json(injected, _pending())
    assert repository_publication_errors(tmp_path)
    if (ROOT / "build" / "private" / "original" / "pilot-records.json").exists():
        write_original_outputs(ROOT)
    assert repository_publication_errors(ROOT) == []
    if (ROOT / ".git").exists():
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", "--", "build/review/MELIES-PB-002B-PM-REVIEW-PACK.zip"],
            cwd=ROOT,
        )
        assert ignored.returncode == 0
    source = (ROOT / "engine" / "original_records.py").read_text(encoding="utf-8")
    assert "definition_en" not in source


def test_hard_fail_overrides_score_and_excerpt_is_not_full_verification() -> None:
    assert recommendation_for_score(96, ["missing provenance"]) == "REJECTED"
    assert recommendation_for_score(96, []) == "APPROVAL_RECOMMENDED"
    assert recommendation_for_score(84, []) == "MINOR_REVISION"
    assert recommendation_for_score(70, []) == "MAJOR_REVISION"
    assert recommendation_for_score(40, []) == "REJECTED"
    assert access_level("fetched") == "FULL_SOURCE_VERIFIED"
    assert access_level("search_excerpt") == "SEARCH_EXCERPT_ONLY"
    assert access_level("inaccessible") == "INACCESSIBLE"
    assert access_level("missing") == "UNVERIFIED"
    assert asserted_access_error("search_excerpt", "FULL_SOURCE_VERIFIED")


def test_approved_export_is_deterministic(tmp_path: Path) -> None:
    cleared = _cleared(_pending())
    first = published_records([cleared])
    second = published_records([cleared])
    assert first == second == [cleared]
    assert published_records([_pending()]) == []
    left = tmp_path / "left.json"
    right = tmp_path / "right.json"
    dump_json(left, {"records": first})
    dump_json(right, {"records": second})
    assert left.read_bytes() == right.read_bytes()


def test_review_pack_keeps_records_pending_and_is_deterministic() -> None:
    catalog = ROOT / "build" / "private" / "original" / "pilot-records.json"
    if not catalog.exists():
        return
    first = build_review_pack(ROOT)
    second = build_review_pack(ROOT)
    assert first["ok"] is True and first == second
    assessment = load_json(ROOT / "build" / "review" / "MELIES-PB-002B-SELF-ASSESSMENT.json")
    candidates = load_json(ROOT / "build" / "review" / "MELIES-PB-002B-30-CANDIDATES.json")
    assert assessment["approval_events_written"] == 0
    assert all(row["technical_review_status"] == "pending_review" for row in assessment["records"])
    assert all(row["recommendation_is_not_an_approval"] is True for row in assessment["records"])
    assert all(item["technical_review_status"] == "pending_review" for item in candidates["records"])
    assert all(item["rights_review_status"] == "pending_review" for item in candidates["records"])
    assert all(item["publication_status_normalized"] == "withheld" for item in candidates["records"])
    excerpt = [
        citation
        for item in candidates["records"]
        for citation in item["citations"]
        if citation["access_level"] == "SEARCH_EXCERPT_ONLY"
    ]
    assert excerpt
    assert all(citation["access_level"] != "FULL_SOURCE_VERIFIED" for citation in excerpt)
