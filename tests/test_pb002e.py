# SPDX-License-Identifier: Apache-2.0
"""PB-002E knowledge-quality checks. Private catalogs are skipped when the clean tree omits them."""

from __future__ import annotations

import hashlib
import json
import zipfile
from copy import deepcopy
from pathlib import Path

import pytest

from engine.content_quality import (
    audit_records,
    identical_field_groups,
    invalid_technique_references,
    name_substitution_prompts,
    shingle_overlap,
    unresolved_evidence,
    unsupported_claims,
    unverified_model_claims,
)
from engine.jsonio import load_json
from engine.maturity import exportable_fields
from engine.original_knowledge import schema_errors
from engine.pb002e import FIRST_BATCH, PACK_NAME, TERM_CLASSES, build_pb002e, historical_pack_state
from engine.publication_gate import body_errors_in_text
from engine.retrieve import retrieve
from engine.review_workflow import content_sha256, review_event_errors

ROOT = Path(__file__).resolve().parents[1]
ACTION_IDS = [f"MCO-ACN-{number:04d}" for number in range(1, 31)]
PUBLIC_REPORTS = (
    "content-quality-pb002e.json",
    "semantic-overlap-register.json",
    "first-public-batch-pb002e.json",
)


def _record(rid: str, name: str, prompt: str, principles: list[str]) -> dict:
    return {
        "category_id": "ACN",
        "claim_citations": [],
        "cinematic_applications": [f"use of {name}"],
        "compatible_technique_candidates": [],
        "conflicting_technique_candidates": [],
        "definition_en": f"{name} is a synthetic test definition that is long enough to count.",
        "emotional_intent": "A synthetic intent.",
        "id": rid,
        "model_verification_status": "capability_unverified",
        "name_en": name,
        "name_zh_tw": name,
        "negative_constraints": ["Do not use this."],
        "prompt_en": prompt,
        "research_evidence": ["SYNTH-1"],
        "technical_principles": principles,
        "visual_characteristics": [f"look of {name}"],
    }


def test_audit_detects_shared_template_and_name_substitution() -> None:
    template = "A courtyard scene with a ribbon and two performers where the NAME is shown clearly in the frame today. " * 2
    rows = [
        _record("MCO-ACN-0001", "Alpha", template.replace("NAME", "Alpha"), ["same principle", "same second"]),
        _record("MCO-ACN-0002", "Beta", template.replace("NAME", "Beta"), ["same principle", "same second"]),
    ]
    assert name_substitution_prompts(rows) == [["MCO-ACN-0001", "MCO-ACN-0002"]]
    groups = identical_field_groups(rows)
    assert groups["technical_principles"] == [["MCO-ACN-0001", "MCO-ACN-0002"]]
    result = audit_records(rows, {"SYNTH-1"}, {"MCO-ACN-0001", "MCO-ACN-0002"}, {"MCO-ACN-0001"})
    assert result["approval"] is False
    assert result["counts"]["missing_individual_rights_review"] == 1


def test_audit_ignores_shared_governance_language_and_flags_other_defects() -> None:
    shared = "The wording is untested generation guidance, not a measured model result."
    left = _record("MCO-ACN-0001", "Alpha", "A lone archer waits on a cliff while mist moves below. " + shared, ["one", "two"])
    right = _record("MCO-ACN-0002", "Beta", "A drummer strikes a bronze drum at dawn while pigeons scatter. " + shared, ["three", "four"])
    assert name_substitution_prompts([left, right]) == []
    broken = deepcopy(left)
    broken["research_evidence"] = ["NOT-REGISTERED"]
    assert unresolved_evidence(broken, {"SYNTH-1"}) == ["NOT-REGISTERED"]
    broken["compatible_technique_candidates"] = [{"id": "MCO-XXX-9999", "relation": "pairs_with"}]
    assert invalid_technique_references(broken, {"MCO-ACN-0001"}) == ["compatible_technique_candidates:MCO-XXX-9999"]
    broken["claim_citations"] = [{"claim_id": "C1", "evidence_id": None, "heuristic": False}]
    assert unsupported_claims(broken) == ["C1"]
    broken["prompt_en"] = "A native 15-second clip at 24 fps"
    assert len(unverified_model_claims(broken)) >= 2
    assert shingle_overlap("alpha beta gamma delta epsilon zeta", "alpha beta gamma delta epsilon zeta eta") == 1.0
    assert shingle_overlap("one two three four five six", "unrelated words only here at all") == 0.0


def test_approval_requires_a_matching_hash_and_templates_are_not_events() -> None:
    record = {"id": "MCO-ACN-0099", "name_en": "Synthetic"}
    digest = content_sha256(record)
    template = {
        "content_sha256": digest,
        "decision": None,
        "evidence": [],
        "rationale": "",
        "record_id": record["id"],
        "review_date": None,
        "review_type": "technical",
        "reviewer": None,
        "reviewer_role": "independent_pm_reviewer",
    }
    assert review_event_errors(template, record)
    event = {
        **template,
        "decision": "approved",
        "evidence": ["checked against a cited source"],
        "rationale": "Reviewed the cited sources against the record text.",
        "review_date": "2026-12-10",
        "reviewer": "Reviewer",
    }
    assert review_event_errors(event, record) == []
    assert "content hash does not match" in review_event_errors({**event, "content_sha256": "0" * 64}, record)
    assert review_event_errors({**event, "reviewer_role": "cursor_agent"}, record)


def test_component_export_is_deterministic_and_follows_component_approvals() -> None:
    approved = {"technical_review_status": "approved", "rights_status": "approved", "publication_status": "approved"}
    record = {
        "id": "MCO-ACN-0099",
        "name_en": "Synthetic",
        "prompt_en": "Pending prompt text that must stay out.",
        "knowledge_components": {
            "L1": {**approved, "fields": ["id", "name_en"]},
            "L2": {"technical_review_status": "approved", "rights_status": "pending_review", "publication_status": "withheld", "fields": ["prompt_en"]},
        },
    }
    first = exportable_fields(record)
    assert first == exportable_fields(deepcopy(record))
    assert first == {"id": "MCO-ACN-0099", "name_en": "Synthetic"}


def test_public_reports_carry_no_pending_bodies_and_stay_consistent() -> None:
    for name in PUBLIC_REPORTS:
        path = ROOT / "reports" / name
        if not path.exists():
            pytest.skip("PB-002E public reports are absent")
        text = path.read_text(encoding="utf-8")
        assert body_errors_in_text(f"reports/{name}", text) == []
        payload = json.loads(text)
        assert '"rationale"' not in text and '"claim"' not in text
        assert payload
    quality = load_json(ROOT / "reports" / "content-quality-pb002e.json")
    assert quality["approval"] is False and quality["diagnostic_only"] is True
    assert set(quality["term_classification"]) == set(TERM_CLASSES)
    assert sum(quality["term_classification"].values()) == 30
    register = load_json(ROOT / "reports" / "semantic-overlap-register.json")
    assert register["investigations"] and all(item["documented"] for item in register["investigations"])
    batch = load_json(ROOT / "reports" / "first-public-batch-pb002e.json")
    assert [item["id"] for item in batch["records"]] == list(FIRST_BATCH)
    assert batch["publication_eligible"] == 0 and batch["approval_events_recorded"] == 0
    assert all(item["rights_status"] == "pending_review" for item in batch["records"])


def test_historical_ids_are_stable_and_public_search_hides_pending_records() -> None:
    index = load_json(ROOT / "knowledge" / "original" / "action" / "index.json")
    # PB-002F keeps the 30 historical IDs in place and appends 11 new stable IDs for newly researched concepts.
    assert [item["id"] for item in index["candidates"]][: len(ACTION_IDS)] == ACTION_IDS
    assert len(index["candidates"]) == 41
    pending = load_json(ROOT / "knowledge" / "original" / "styles" / "pending-index.json")
    assert [item["id"] for item in pending["styles"]] == [f"STY-{number}" for number in range(15, 21)]
    public = retrieve(ROOT, query="match on action")
    assert not any(str(hit.get("id", "")).startswith("MCO-") for hit in public["hits"])
    events = load_json(ROOT / "knowledge" / "original" / "review" / "events.json")
    assert events["events"] == []


@pytest.mark.private
def test_revised_action_records_resolve_evidence_and_keep_old_names() -> None:
    new_path = ROOT / "build" / "private" / "original" / "action-candidates-v2.json"
    old_path = ROOT / "build" / "private" / "original" / "action-candidates.json"
    if not new_path.exists() or not old_path.exists():
        pytest.skip("private action candidates are absent")
    records = load_json(new_path)["records"]
    old = {item["id"]: item["name_en"] for item in load_json(old_path)["records"]}
    registry = {item["id"] for item in load_json(ROOT / "research" / "source-registry.json")["sources"]}
    assert [item["id"] for item in records] == ACTION_IDS
    assert schema_errors(ROOT, records) == []
    for record in records:
        names = [record["name_en"], *record["aliases"], *record["former_names"]]
        assert old[record["id"]] in names
        assert record["term_classification"] in TERM_CLASSES
        assert not unresolved_evidence(record, registry)
        assert record["knowledge_components"]["L1"]["rights_status"] == "pending_review"
    result = audit_records(records, registry, set(ACTION_IDS), set(ACTION_IDS))
    assert result["counts"]["identical_field_groups"] == 0
    assert result["counts"]["name_substitution_prompts"] == 0


@pytest.mark.private
def test_complete_review_package_is_frozen_and_unsigned() -> None:
    pack = ROOT / "build" / "review" / PACK_NAME
    seal = ROOT / "build" / "review" / "MELIES-PB-002E-PACK.sha256"
    if not pack.exists() or not seal.exists():
        pytest.skip("private PB-002E package is absent")
    before = pack.read_bytes()
    first = build_pb002e(ROOT)
    second = build_pb002e(ROOT)
    assert first.get("frozen") is True
    assert first == second and before == pack.read_bytes()
    assert hashlib.sha256(before).hexdigest() == seal.read_text(encoding="utf-8").strip() == first["pack_sha256"]
    assert first["approval_events_recorded"] == 0 and first["publication_eligible"] == 0
    assert first["first_batch"] == 10 and first["rights_records"] == 66
    assert first["historical_packs_unchanged"] and all(historical_pack_state(ROOT).values())
    with zipfile.ZipFile(pack) as archive:
        names = archive.namelist()
        sums = archive.read("SHA256SUMS.txt").decode("utf-8").splitlines()
        assert len(sums) == len(names) - 1
        batch = json.loads(archive.read("first-public-batch/batch-manifest.json"))
        for row in batch["records"]:
            assert all(event["decision"] is None and event["template_only"] for event in row["proposed_approval_events"])
        assert not any("research-cache" in name for name in names)
    cache = ROOT / "build" / "private" / "research-cache"
    if cache.exists():
        blob = " ".join(
            zipfile.ZipFile(pack).read(name).decode("utf-8") for name in zipfile.ZipFile(pack).namelist()
        )
        for path in cache.glob("*.txt"):
            text = " ".join(path.read_text(encoding="utf-8").split())
            for start in range(0, max(0, len(text) - 120), 400):
                assert text[start : start + 120] not in blob
