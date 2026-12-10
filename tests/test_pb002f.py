# SPDX-License-Identifier: Apache-2.0
"""PB-002F: semantic identity, component hash binding, reconciliation, and package integrity.

Tests marked private need the gitignored candidate catalogs and are skipped in a clean tree.
"""

from __future__ import annotations

import hashlib
import json
import re
import zipfile
from copy import deepcopy
from pathlib import Path

import jsonschema
import pytest

from engine.constants import ALL_STYLES, REGISTERED_STYLES, STYLES
from engine.content_quality import audit_records
from engine.jsonio import dump_json, load_json
from engine.maturity import component_approval_errors, verified_exportable_fields
from engine.original_knowledge import id_errors, schema_errors
from engine.pb002f import (
    FIRST_BATCH,
    MOVED_CONCEPTS,
    PACK_FIRST,
    PACK_FULL,
    PB002E_PACK,
    PB002E_SHA256,
    RELATION_VOCABULARY,
    REPORT_NAMES,
    build_pb002f,
    current_relation_stats,
    historical_state,
    load_inputs,
)
from engine.publication_gate import body_errors_in_text, pending_body_errors
from engine.review_workflow import (
    approval_state,
    component_sha256,
    content_sha256,
    review_event_errors,
    stable_record_sha256,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "semantic-identity.json"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _record() -> dict:
    status = {"technical_review_status": "pending_review", "rights_status": "pending_review", "publication_status": "withheld"}
    return {
        "id": "MCO-ACN-0099",
        "name_en": "Synthetic",
        "definition_en": "A synthetic definition used only to exercise hash binding in tests.",
        "prompt_en": "A synthetic prompt used only to exercise hash binding in tests.",
        "knowledge_components": {
            "L1": {"level": "L1", "fields": ["id", "name_en", "definition_en"], **status},
            "L2": {"level": "L2", "fields": ["prompt_en"], **status},
        },
    }


def _event(record: dict, level: str, review_type: str, role: str, decision: str = "approved") -> dict:
    return {
        "binding": "component",
        "component": level,
        "content_sha256": component_sha256(record, level),
        "decision": decision,
        "evidence": ["checked the component against its cited sources"],
        "rationale": "Reviewed the exact component against the cited sources.",
        "record_id": record["id"],
        "review_date": "2026-12-10",
        "review_type": review_type,
        "reviewer": "Reviewer",
        "reviewer_role": role,
    }


def _approve(record: dict, level: str) -> list[dict]:
    return [
        _event(record, level, "technical", "independent_pm_reviewer"),
        _event(record, level, "rights", "project_owner"),
        _event(record, level, "publication", "project_owner"),
    ]


def _mark_approved(record: dict, level: str) -> None:
    for key in ("technical_review_status", "rights_status", "publication_status"):
        record["knowledge_components"][level][key] = "approved"


# ------------------------------------------------------------------ component hash binding
def test_component_hash_isolates_l1_from_l2() -> None:
    record = _record()
    l1, l2 = component_sha256(record, "L1"), component_sha256(record, "L2")
    assert HEX64.match(l1) and HEX64.match(l2) and l1 != l2
    changed_l2 = deepcopy(record)
    changed_l2["prompt_en"] = "A different synthetic prompt for the second component."
    assert component_sha256(changed_l2, "L1") == l1
    assert component_sha256(changed_l2, "L2") != l2
    changed_l1 = deepcopy(record)
    changed_l1["definition_en"] = "A different synthetic definition for the first component."
    assert component_sha256(changed_l1, "L1") != l1
    assert component_sha256(changed_l1, "L2") == l2


def test_stable_record_hash_survives_recording_a_decision_but_legacy_hash_does_not() -> None:
    record = _record()
    before_stable, before_legacy = stable_record_sha256(record), content_sha256(record)
    _mark_approved(record, "L1")
    assert stable_record_sha256(record) == before_stable
    assert content_sha256(record) != before_legacy
    record["definition_en"] = "A different synthetic definition that is a material edit."
    assert stable_record_sha256(record) != before_stable


def test_component_bound_event_is_valid_and_an_l1_edit_leaves_the_l2_event_valid() -> None:
    record = _record()
    technical_l1 = _event(record, "L1", "technical", "independent_pm_reviewer")
    technical_l2 = _event(record, "L2", "technical", "independent_pm_reviewer")
    assert review_event_errors(technical_l1, record) == []
    assert approval_state(technical_l1, record)["applied"] is True
    record["definition_en"] = "A different synthetic definition that is a material L1 edit."
    assert "content hash does not match" in review_event_errors(technical_l1, record)
    state = approval_state(technical_l1, record)
    assert state["applied"] is False and state["invalidated"] is True and state["status"] == "pending_review"
    assert review_event_errors(technical_l2, record) == []


def test_stale_and_misbound_approvals_are_rejected() -> None:
    record = _record()
    event = _event(record, "L1", "technical", "independent_pm_reviewer")
    wrong_level = {**event, "component": "L2"}
    assert "content hash does not match" in review_event_errors(wrong_level, record)
    assert "binding is not a known hash binding" in review_event_errors({**event, "binding": "everything"}, record)
    assert review_event_errors({**event, "component": None}, record)
    assert review_event_errors({**event, "reviewer_role": "cursor_agent"}, record)
    unknown = {**event, "binding": "legacy_record"}
    assert "content hash does not match" in review_event_errors(unknown, record)


def test_rights_approval_for_one_revision_does_not_publish_another() -> None:
    record = _record()
    rights = _event(record, "L1", "rights", "project_owner")
    revised = deepcopy(record)
    revised["name_en"] = "Synthetic Revised"
    assert review_event_errors(rights, record) == []
    assert "content hash does not match" in review_event_errors(rights, revised)
    assert approval_state(rights, revised)["status"] == "pending_review"


def test_verified_export_needs_component_events_for_the_current_hash() -> None:
    record = _record()
    _mark_approved(record, "L1")
    # statuses alone are not enough
    assert verified_exportable_fields(record, []) == {}
    events = _approve(record, "L1")
    exported = verified_exportable_fields(record, events)
    assert set(exported) == {"id", "name_en", "definition_en"}
    assert "prompt_en" not in exported
    # an L2 edit leaves the L1 export intact
    other = deepcopy(record)
    other["prompt_en"] = "A different synthetic prompt for the second component."
    assert set(verified_exportable_fields(other, events)) == {"id", "name_en", "definition_en"}
    # an L1 edit makes the L1 events stale
    stale = deepcopy(record)
    stale["definition_en"] = "A different synthetic definition that is a material L1 edit."
    assert verified_exportable_fields(stale, events) == {}
    assert component_approval_errors(stale, "L1", events)
    # a missing review type blocks export
    assert verified_exportable_fields(record, events[:2]) == {}


def test_review_event_schema_accepts_component_binding() -> None:
    record = _record()
    event = _event(record, "L1", "technical", "independent_pm_reviewer")
    schema = ROOT / "schemas" / "review-event.schema.json"
    assert review_event_errors(event, record, schema) == []
    bad = {**event, "binding": "nowhere"}
    assert any("nowhere" in message or "binding" in message for message in review_event_errors(bad, record, schema))


# ------------------------------------------------------------------ relation checks
def test_relation_stats_flag_vocabulary_inverse_and_unresolved_targets() -> None:
    records = {
        "MCO-ACN-0090": {"id": "MCO-ACN-0090", "semantic_relations": [
            {"id": "MCO-ACN-0091", "relation": "specialization_of"},
            {"id": "MCO-ACN-0091", "relation": "supports"},
            {"id": "MCO-ACN-0092", "relation": "related_to"},
        ]},
        "MCO-ACN-0091": {"id": "MCO-ACN-0091", "semantic_relations": []},
    }
    stats = current_relation_stats(records)
    assert stats["outside_vocabulary"] == ["MCO-ACN-0090:supports"]
    assert stats["unresolved_targets"] == ["MCO-ACN-0090->MCO-ACN-0092"]
    assert "MCO-ACN-0090->MCO-ACN-0091" in stats["missing_inverse"]
    clean = {
        "MCO-ACN-0090": {"id": "MCO-ACN-0090", "semantic_relations": [{"id": "MCO-ACN-0091", "relation": "specialization_of"}]},
        "MCO-ACN-0091": {"id": "MCO-ACN-0091", "semantic_relations": [{"id": "MCO-ACN-0090", "relation": "broader_than"}]},
    }
    result = current_relation_stats(clean)
    assert not result["missing_inverse"] and not result["outside_vocabulary"] and not result["unresolved_targets"]
    assert set(RELATION_VOCABULARY) == {"alias_of", "variant_of", "specialization_of", "broader_than", "narrower_than", "related_to", "supersedes"}


# ------------------------------------------------------------------ fixture and public reports
def test_semantic_identity_fixture_covers_every_id_once() -> None:
    fixture = load_json(FIXTURE)
    ids = [item["id"] for item in fixture["historical"]]
    assert ids == [f"MCO-ACN-{number:04d}" for number in range(1, 31)]
    new_ids = [item["id"] for item in fixture["new_ids"]]
    assert new_ids == [f"MCO-ACN-{number:04d}" for number in range(31, 42)]
    assert {item["pb002e_location"]: item["id"] for item in fixture["new_ids"]} == MOVED_CONCEPTS
    for item in fixture["new_ids"]:
        historical = next(row for row in fixture["historical"] if row["id"] == item["pb002e_location"])
        assert item["name"] not in historical["names"], "a new concept must not share a name with the historical concept at the old ID"


def test_public_semantic_identity_audit_report() -> None:
    path = ROOT / "reports" / "semantic-identity-audit.json"
    if not path.exists():
        pytest.skip("PB-002F public reports are absent")
    text = path.read_text(encoding="utf-8")
    assert body_errors_in_text("reports/semantic-identity-audit.json", text) == []
    audit = json.loads(text)
    assert len(audit["historical_identities"]) == 30
    assert audit["action_records"] == 41
    assert [row["id"] for row in audit["new_stable_ids"]] == [f"MCO-ACN-{n:04d}" for n in range(31, 42)]
    assert audit["relation_audit"]["old_relation_count"] == 47
    assert len(audit["relation_audit"]["rows"]) == 47
    assert audit["relation_vocabulary"] == list(RELATION_VOCABULARY)
    assert audit["checks"]["historical_ids_preserved"] is True
    assert audit["checks"]["relations_outside_vocabulary"] == 0
    assert audit["checks"]["unresolved_relation_targets"] == 0
    assert audit["checks"]["alias_of_between_different_concepts"] == 0
    assert audit["diagnostic_only"] is True
    drift = {row["historical_id"] for row in audit["historical_identities"] if row["classification"] == "drift_confirmed_original_concept_restored"}
    assert {"MCO-ACN-0005", "MCO-ACN-0008", "MCO-ACN-0014", "MCO-ACN-0020", "MCO-ACN-0022"} <= drift
    assert {"MCO-ACN-0004", "MCO-ACN-0024", "MCO-ACN-0027", "MCO-ACN-0023", "MCO-ACN-0018"} <= drift
    corrected = [row for row in audit["relation_audit"]["rows"] if row["verdict"] == "corrected"]
    assert corrected and corrected[0]["old_to"] == "MCO-SND-0001" and corrected[0]["new_relation"] == "related_to"


def test_public_pb002f_reports_carry_no_pending_bodies() -> None:
    for name in REPORT_NAMES:
        path = ROOT / "reports" / name
        if not path.exists():
            pytest.skip("PB-002F public reports are absent")
        text = path.read_text(encoding="utf-8")
        assert body_errors_in_text(f"reports/{name}", text) == []
        assert "\ufffd" not in text
        if name.endswith(".json"):
            assert '"rationale"' not in text and '"claim"' not in text and '"prompt_en"' not in text
            assert json.loads(text)


def test_publication_version_reconciliation_report() -> None:
    path = ROOT / "reports" / "publication-version-reconciliation.json"
    if not path.exists():
        pytest.skip("PB-002F public reports are absent")
    report = load_json(path)
    assert [row["id"] for row in report["records"]] == list(FIRST_BATCH)
    assert report["approval_events_recorded"] == 0
    assert report["binding_decision"]["authorization_hash"] == "component"
    for row in report["records"]:
        assert row["review_events_recorded"] == 0
        for digest in (
            row["baseline_pilot_record"]["content_sha256"],
            row["pb002e_merged_candidate"]["content_sha256"],
            row["final_candidate"]["stable_record_sha256"],
            row["final_candidate"]["legacy_content_sha256"],
            row["component_hashes"]["L1"],
            row["component_hashes"]["L2"],
        ):
            assert HEX64.match(digest)
        assert row["component_hashes"]["L1"] != row["component_hashes"]["L2"]
        assert row["final_candidate"]["stable_record_sha256"] != row["pb002e_merged_candidate"]["content_sha256"]
        assert row["evidence_register"]["version"] and row["rights_review"]["version"]
    assert len(report["invalidation_semantics"]) >= 5


def test_rights_review_reconciliation_report_states_counts_and_policy() -> None:
    path = ROOT / "reports" / "rights-review-reconciliation.json"
    if not path.exists():
        pytest.skip("PB-002F public reports are absent")
    report = load_json(path)
    assert report["approval_events_recorded"] == 0
    assert report["pb002e_rights_records_kept_as_history"] == 66
    assert report["pb002f_rights_records"] == 77 == len(report["records"])
    assert all(row["current_rights_status"] == "pending_review" and row["current_publication_status"] == "withheld" for row in report["records"])
    evidence = report["evidence_reconciliation"]
    assert evidence["pb002e_reported"] == {"claims": 190, "sources": 25}
    assert evidence["pb002e_zip"]["claim_rows"] == 189
    assert evidence["pb002e_zip"]["claim_rows_by_record_kind"] == {"action": 95, "pilot": 94}
    assert evidence["pb002e_zip"]["source_extract_rows"] == 23
    assert evidence["pb002f"]["registry_total_before_pb002f"] == 25
    assert report["higgsfield_d11"]["references_retained"] is True
    assert report["higgsfield_d11"]["redistribution_of_unverified_materials"] is False
    assert "legal" in report["legal_caveat"].lower()


def test_owner_decision_register_records_d07_to_d14_and_preserves_history() -> None:
    register = load_json(ROOT / "reports" / "owner-decision-register.json")
    by_id = {item["id"]: item for item in register["decisions"]}
    assert tuple(int(part) for part in register["register_version"].split(".")) >= (1, 2, 0)
    assert [item["id"] for item in register["decisions"]][:6] == ["D01", "D02", "D03", "D04", "D05", "D06"]
    assert by_id["D05"]["status"] == "approved_with_conditions" and by_id["D05"]["publication_permission"] is False
    assert by_id["D06"]["push_authorized"] is False
    for decision in ("D07", "D08", "D09", "D10", "D11", "D12", "D13"):
        assert by_id[decision]["status"] == "approved"
        assert by_id[decision]["individual_record_approval"] is False
        assert by_id[decision]["owner_confirmation"]["evidence"]
    d14 = by_id["D14"]
    assert d14["status"] == "approved_with_conditions"
    assert d14["merge_authorized"] is False and d14["force_push_authorized"] is False and d14["tag_or_release_authorized"] is False
    assert d14["individual_record_approval"] is False


def test_style_identities_are_registered_with_separate_statuses() -> None:
    registry = load_json(ROOT / "styles" / "registry.json")
    ids = [item["id"] for item in registry["styles"]]
    assert ids == [item[0] for item in ALL_STYLES]
    assert len(STYLES) == 14 and len(REGISTERED_STYLES) == 6 and len(ids) == 20
    for style_id, title in REGISTERED_STYLES:
        row = next(item for item in registry["styles"] if item["id"] == style_id)
        assert row["title_en"] == title
        for key in ("technical_review_status", "rights_review_status", "publication_status", "model_verification_status", "license_status", "version_history"):
            assert key in row, f"{style_id} lacks {key}"
        assert row["rights_status"] == "unknown" and row["license"] is None and row["publication_status"] == "withheld"
        profile = load_json(ROOT / "styles" / "profiles" / f"{style_id}.json")
        assert profile["candidate_technique_ids"] == [] and profile["visual_dna"] is None
        assert profile["rights_status"] == "unknown"
    # the fourteen source identities are preserved unchanged in order
    assert ids[:14] == [item[0] for item in STYLES]
    compatibility = load_json(ROOT / "dist" / "compatibility.json")
    registered = [row for row in compatibility["claims"] if row["id"] in {item[0] for item in REGISTERED_STYLES}]
    assert len(registered) == 6 and all(row["identity_registered_by"] == "D10" and row["candidate_technique_ids"] == [] for row in registered)


def test_public_action_index_keeps_historical_ids_and_adds_new_ones() -> None:
    index = load_json(ROOT / "knowledge" / "original" / "action" / "index.json")
    ids = [item["id"] for item in index["candidates"]]
    assert ids[:30] == [f"MCO-ACN-{number:04d}" for number in range(1, 30 + 1)]
    assert ids == [f"MCO-ACN-{number:04d}" for number in range(1, len(ids) + 1)]
    assert len(ids) == len(set(ids)) == 41
    assert all(item["rights_status"] == "pending_review" for item in index["candidates"])
    assert index["body_withheld"] is True


def test_prospective_tree_has_no_pending_candidate_bodies_or_private_paths() -> None:
    assert pending_body_errors(ROOT) == []
    for name in ("pilot-records-v2.json", "action-candidates-v3.json", "style-profiles-v3.json", "first-batch-final.json"):
        assert not list(ROOT.rglob(name)) or all(str(path.relative_to(ROOT)).replace("\\", "/").startswith("build/") for path in ROOT.rglob(name))
    text = " ".join(path.read_text(encoding="utf-8") for path in (ROOT / "reports").glob("*pb002f*"))
    assert "build/private" not in text.replace("build/private/orders", "")


def test_utf8_round_trip_keeps_traditional_chinese(tmp_path: Path) -> None:
    sample = {"name_zh_tw": "水平搖鏡", "definition_zh_tw": "攝影機留在原位、在水平方向轉動，畫面橫向掃過場景。", "mixed": "Pan 與 Tilt（垂直搖鏡）"}
    path = tmp_path / "sample.json"
    dump_json(path, sample)
    assert load_json(path) == sample
    raw = path.read_bytes()
    assert raw.decode("utf-8") == path.read_text(encoding="utf-8")
    assert "水平搖鏡".encode("utf-8") in raw and b"\\u" not in raw
    assert "\ufffd" not in raw.decode("utf-8")
    # the default-code-page hazard is real: a cp1252 round trip destroys the text
    assert "水平搖鏡".encode("utf-8").decode("cp1252", errors="replace") != "水平搖鏡"


# ------------------------------------------------------------------ private catalog integrity
def _private_inputs():
    inputs = load_inputs(ROOT)
    if inputs is None:
        pytest.skip("private PB-002F catalogs are absent")
    return inputs


@pytest.mark.private
def test_v3_catalog_is_schema_valid_unique_and_clean() -> None:
    inputs = _private_inputs()
    records = inputs["pilots"] + inputs["actions"]
    assert len(inputs["pilots"]) == 30 and len(inputs["actions"]) == 41
    assert schema_errors(ROOT, records) == []
    assert id_errors(records) == []
    registry = {item["id"] for item in load_json(ROOT / "research" / "source-registry.json")["sources"]}
    ids = {record["id"] for record in records}
    result = audit_records(records, registry, ids, ids)
    assert all(value == 0 for value in result["counts"].values()), result["counts"]
    claim_ids = [claim["claim_id"] for record in records for claim in record["claim_citations"]]
    assert len(claim_ids) == len(set(claim_ids))
    names = [record["name_en"].casefold() for record in records]
    assert len(names) == len(set(names))
    owners: dict[str, set[str]] = {}
    for record in records:
        for label in [record["name_en"], *record["aliases"], *record["former_names"]]:
            owners.setdefault(label.casefold(), set()).add(record["id"])
    assert {label: ids_ for label, ids_ in owners.items() if len(ids_) > 1} == {}, "a label must resolve to one record"
    stats = current_relation_stats({record["id"]: record for record in records})
    assert not stats["outside_vocabulary"] and not stats["unresolved_targets"] and not stats["missing_inverse"]
    for record in records:
        cited = {claim["evidence_id"] for claim in record["claim_citations"] if claim.get("evidence_id")}
        assert cited == set(record["research_evidence"]), record["id"]


@pytest.mark.private
def test_historical_ids_keep_their_concepts_and_new_ids_hold_the_new_concepts() -> None:
    inputs = _private_inputs()
    fixture = load_json(FIXTURE)
    actions = {record["id"]: record for record in inputs["actions"]}
    everything = {record["id"]: record for record in inputs["pilots"] + inputs["actions"]}
    for item in fixture["historical"]:
        record = actions[item["id"]]
        names = [record["name_en"], *record["aliases"], *record["former_names"]]
        assert inputs["actions_v1"][item["id"]]["name_en"] in names, f"{item['id']} lost its historical name"
        assert record["name_en"] in item["names"], item["id"]
        definition = record["definition_en"].casefold()
        for keyword in item["keywords"]:
            assert keyword.casefold() in definition, f"{item['id']} no longer means '{keyword}'"
        for relation in item["relations"]:
            assert any(r["relation"] == relation["type"] and r["id"] == relation["to"] for r in record["semantic_relations"]), (item["id"], relation)
    for item in fixture["new_ids"]:
        record = actions[item["id"]]
        assert record["name_en"] == item["name"]
        for keyword in item["keywords"]:
            assert keyword.casefold() in record["definition_en"].casefold(), item["id"]
        old = inputs["actions_v2"][item["pb002e_location"]]
        assert old["name_en"] == item.get("pb002e_name", item["name"]), "the new ID must carry the concept PB-002E had at the old ID"
        assert actions[item["pb002e_location"]]["name_en"] != item["name"]
    # D08 and D09
    assert {"specialization_of"} <= {r["relation"] for r in actions["MCO-ACN-0018"]["semantic_relations"]}
    assert not any(r["relation"] == "alias_of" for record in everything.values() for r in record["semantic_relations"])
    follow = {r["id"]: r["relation"] for r in actions["MCO-ACN-0003"]["semantic_relations"]}
    assert follow["MCO-ACN-0028"] == "related_to" and actions["MCO-ACN-0028"]["name_en"] == "Overlapping Action"
    sound = {r["id"]: r["relation"] for r in actions["MCO-ACN-0016"]["semantic_relations"]}
    assert sound["MCO-SND-0001"] == "related_to"


@pytest.mark.private
def test_first_batch_mandatory_corrections_are_in_the_final_records() -> None:
    inputs = _private_inputs()
    final = inputs["first"]
    assert set(final) == set(FIRST_BATCH)
    text = {rid: " ".join([r["definition_en"], *r["technical_principles"], *r["visual_characteristics"]]).casefold() for rid, r in final.items()}
    assert not re.search(r"\bhorizon\b", text["MCO-CAM-0001"]) and "composition" in text["MCO-CAM-0001"]
    assert "vertical lines" not in text["MCO-CAM-0002"] and "direction" in text["MCO-CAM-0002"]
    assert "parallax" in text["MCO-CAM-0003"] and "conditional" in text["MCO-CAM-0003"] and "straight" in text["MCO-CAM-0003"]
    assert "viewpoint" in text["MCO-CAM-0005"] and "magnification" in text["MCO-CAM-0005"]
    assert "no parallax" not in text["MCO-CAM-0005"]
    assert "extreme long" in text["MCO-FRM-0001"] and "establishing" in text["MCO-FRM-0001"] and "full" in text["MCO-FRM-0001"]
    assert "optional" in text["MCO-FRM-0003"]
    assert "circle of confusion" in text["MCO-OPT-0001"] and "viewing" in text["MCO-OPT-0001"]
    assert not re.search(r"\bhorizon\b", text["MCO-ANG-0003"])
    assert "facing direction" in text["MCO-ANG-0003"] and "relative to the subject" in text["MCO-ANG-0003"]
    for rid, record in final.items():
        assert "untested" not in record["prompt_en"].casefold(), rid
        assert "measured model result" not in record["prompt_en"]
        assert record["prompt_caveat"] and record["alternate_prompt_en"]
        assert record["conflicting_technique_candidates"] == [], rid
    compounds = {item["id"]: item for item in final["MCO-CAM-0001"]["compatible_technique_candidates"]}
    assert compounds["MCO-CAM-0005"]["compatible_compound"] is True
    assert compounds["MCO-CAM-0003"]["compatible_compound"] is True
    interaction = {item["id"]: item["relation"] for item in final["MCO-OPT-0001"]["compatible_technique_candidates"]}
    assert interaction["MCO-OPT-0002"] == "interacts_with"


@pytest.mark.private
def test_short_prompts_and_sound_fields_are_repaired() -> None:
    inputs = _private_inputs()
    pilots = {record["id"]: record for record in inputs["pilots"]}
    for rid in ("MCO-ANG-0001", "MCO-ANG-0002", "MCO-ANG-0004", "MCO-CAM-0004", "MCO-EDT-0001", "MCO-EDT-0003", "MCO-OPT-0002", "MCO-SND-0001"):
        assert len(pilots[rid]["prompt_en"].split()) >= 30, rid
        assert "untested" not in pilots[rid]["prompt_en"].casefold()
        assert pilots[rid]["prompt_caveat"]
    snd = pilots["MCO-SND-0002"]
    assert snd["auditory_characteristics"] and all("do not" not in item.casefold() for item in snd["visual_characteristics"])
    assert not any(item["relation"] == "specialization_of" for item in pilots["MCO-SND-0001"]["semantic_relations"])
    for record in inputs["pilots"] + inputs["actions"]:
        assert record["prompt_caveat"] and "measured model result" not in record["prompt_en"]
        assert record["knowledge_components"]["L1"]["fields"] and record["knowledge_components"]["L2"]["fields"]
        for component in record["knowledge_components"].values():
            assert component["technical_review_status"] == "pending_review"
            assert component["rights_status"] == "pending_review" and component["publication_status"] == "withheld"
        assert record["rights_status"] == "pending_review" and record["human_review"] is False


@pytest.mark.private
def test_style_and_compatibility_references_follow_the_remapped_concepts() -> None:
    inputs = _private_inputs()
    ids = {record["id"] for record in inputs["pilots"] + inputs["actions"]}
    v2_styles = load_json(ROOT / "build" / "private" / "original" / "style-profiles-v2.json")["styles"]
    by_id = {style["id"]: style for style in inputs["styles"]}
    for old in v2_styles:
        before = [item["id"] for item in old["technique_refs"]]
        after = [item["id"] for item in by_id[old["id"]]["technique_refs"]]
        assert after == [MOVED_CONCEPTS.get(item, item) for item in before], old["id"]
        assert all(item in ids for item in after), old["id"]
    # STY-15 (wuxia) uses arcs and slow in/out, which now live at their own IDs
    refs = {item["id"] for item in by_id["STY-15"]["technique_refs"]}
    assert {"MCO-ACN-0031", "MCO-ACN-0035"} <= refs and not ({"MCO-ACN-0005", "MCO-ACN-0022"} & refs)
    for style in inputs["styles"]:
        assert style["status"]["rights_status"] == "pending_review" and style["status"]["publication_status"] == "withheld"
        assert set(style["status"]) == {"license_status", "model_verification_status", "publication_status", "rights_status", "technical_review_status"}
        assert style["version_history"] and style["prompt_caveat"] and "untested" not in style["prompt_module"].casefold()
    # compatibility references in action and pilot records all resolve
    for record in inputs["pilots"] + inputs["actions"]:
        for field in ("compatible_technique_candidates", "conflicting_technique_candidates", "semantic_relations"):
            for item in record[field]:
                assert item["id"] in ids and item["id"] != record["id"], (record["id"], field, item["id"])
        for item in record["compatible_technique_candidates"]:
            assert item["status"] == "proposal" and item.get("condition"), record["id"]


@pytest.mark.private
def test_project_defined_methods_are_l2_primary_per_d07() -> None:
    inputs = _private_inputs()
    for record in inputs["pilots"] + inputs["actions"]:
        l1, l2 = record["knowledge_components"]["L1"], record["knowledge_components"]["L2"]
        project_defined = record["term_classification"] in {"PROJECT_DEFINED_CREATIVE_METHOD", "AI_GENERATION_HEURISTIC", "COMPOSITE_WORKFLOW", "ALIAS_OR_VARIANT"}
        assert l1["primary_level"] == l2["primary_level"] == ("L2" if project_defined else "L1"), record["id"]
        assert l1["required_for_l1_publication"] is (not project_defined)
    assert all(inputs["first"][rid]["knowledge_components"]["L1"]["primary_level"] == "L1" for rid in FIRST_BATCH)


@pytest.mark.private
def test_traditional_chinese_survives_the_round_trip_in_the_private_catalog() -> None:
    inputs = _private_inputs()
    for record in inputs["pilots"] + inputs["actions"]:
        for field in ("name_zh_tw", "definition_zh_tw"):
            value = record[field]
            assert "\ufffd" not in value and value == value.encode("utf-8").decode("utf-8")
            assert re.search(r"[\u4e00-\u9fff]", value), (record["id"], field)
            assert "?" not in value.replace("？", ""), (record["id"], field)
        for item in record["technical_principles_zh_tw"]:
            assert "\ufffd" not in item and re.search(r"[\u4e00-\u9fff]", item), record["id"]
        assert len(record["technical_principles_zh_tw"]) == len(record["technical_principles"]), record["id"]

@pytest.mark.private
def test_packages_are_deterministic_exact_and_unsigned(tmp_path: Path) -> None:
    _private_inputs()
    seal = ROOT / "build" / "review" / "MELIES-PB-002F-FIRST-PUBLIC-BATCH.sha256"
    summary = build_pb002f(ROOT, tmp_path / "review", write_public=False)
    first_pack, full_pack = tmp_path / "review" / PACK_FIRST, tmp_path / "review" / PACK_FULL
    assert summary["approval_events_recorded"] == 0 and summary["publication_eligible"] == 0
    assert summary["first_batch"] == 10 and summary["rights_records"] == 77 and summary["unresolved_claims"] == []
    assert hashlib.sha256(first_pack.read_bytes()).hexdigest() == summary["first_batch_pack_sha256"]
    if seal.exists():
        # The private research cache grows in later milestones, so the advisory text-similarity block of each
        # rights diagnostic can differ. Every other member, including bodies, components and templates, must not.
        sealed_pack = ROOT / "build" / "review" / PACK_FIRST
        assert hashlib.sha256(sealed_pack.read_bytes()).hexdigest() == seal.read_text(encoding="utf-8").strip()
        with zipfile.ZipFile(sealed_pack) as old, zipfile.ZipFile(first_pack) as new:
            assert old.namelist() == new.namelist()
            for name in old.namelist():
                if name == "SHA256SUMS.txt":
                    continue
                if name.endswith("/rights-review.json"):
                    before, after = json.loads(old.read(name)), json.loads(new.read(name))
                    for row in (before, after):
                        row["third_party_expressive_overlap"].pop("text_similarity")
                    assert before == after, name
                else:
                    assert old.read(name) == new.read(name), f"the sealed package no longer matches its inputs: {name}"
    else:
        again = build_pb002f(ROOT, tmp_path / "review2", write_public=False)
        assert again["first_batch_pack_sha256"] == summary["first_batch_pack_sha256"]
        assert again["full_catalog_pack_sha256"] == summary["full_catalog_pack_sha256"]
    with zipfile.ZipFile(first_pack) as archive:
        names = archive.namelist()
        sums = archive.read("SHA256SUMS.txt").decode("utf-8").splitlines()
        assert len(sums) == len(names) - 1
        for line in sums:
            digest, name = line.split("  ", 1)
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
        assert len([n for n in names if n.endswith("/final-candidate.json")]) == 10
        matrix = json.loads(archive.read("templates/approval-matrix.json"))
        assert len(matrix["rows"]) == 10 * 2 * 3 and matrix["approval_events_recorded"] == 0
        assert all(row["decision"] is None and row["template_only"] and row["binding"] == "component" for row in matrix["rows"])
        assert all(HEX64.match(row["content_sha256"]) for row in matrix["rows"])
        batch = json.loads(archive.read("templates/batch-signing-template.json"))
        assert batch["signed"] is False and batch["entry_count"] == 60 == len(batch["entries"])
        for level in ("L1", "L2"):
            assert f"templates/{level}-publication-templates.json" in names
        # the exact hashes in the matrix equal a fresh computation from the final candidate
        for rid in FIRST_BATCH:
            record = json.loads(archive.read(f"records/{rid}/final-candidate.json"))
            for row in matrix["rows"]:
                if row["record_id"] == rid:
                    assert row["content_sha256"] == component_sha256(record, row["component"])
    with zipfile.ZipFile(full_pack) as archive:
        assert archive.read("SHA256SUMS.txt")
        rights = json.loads(archive.read("rights/individual-rights-review-records.json"))["records"]
        assert len(rights) == 77
        superseded = [row for row in rights if row.get("supersedes")]
        assert superseded and all(row["supersedes"]["status"] == "superseded_kept_as_history" for row in superseded)
    cache = ROOT / "build" / "private" / "research-cache"
    if cache.exists():
        blob = " ".join(zipfile.ZipFile(first_pack).read(n).decode("utf-8") for n in zipfile.ZipFile(first_pack).namelist())
        for path in sorted(cache.glob("*.txt")):
            text = " ".join(path.read_text(encoding="utf-8").split())
            for start in range(0, max(0, len(text) - 120), 400):
                assert text[start : start + 120] not in blob, f"third-party text from {path.name} is in the package"


@pytest.mark.private
def test_historical_packages_are_untouched_by_the_pb002f_build() -> None:
    _private_inputs()
    state = historical_state(ROOT)
    assert state and all(state.values()), state
    assert state[PB002E_PACK] is True
    seal = ROOT / "build" / "review" / "MELIES-PB-002E-PACK.sha256"
    assert seal.read_text(encoding="utf-8").strip() == PB002E_SHA256


@pytest.mark.private
def test_published_hashes_match_the_candidate_files() -> None:
    inputs = _private_inputs()
    report_path = ROOT / "reports" / "publication-version-reconciliation.json"
    if not report_path.exists():
        pytest.skip("PB-002F public reports are absent")
    report = load_json(report_path)
    for row in report["records"]:
        record = inputs["first"][row["id"]]
        assert row["component_hashes"]["L1"] == component_sha256(record, "L1")
        assert row["component_hashes"]["L2"] == component_sha256(record, "L2")
        assert row["final_candidate"]["stable_record_sha256"] == stable_record_sha256(record)
        assert row["baseline_pilot_record"]["content_sha256"] == content_sha256(inputs["baseline"][row["id"]])
        assert row["pb002e_merged_candidate"]["content_sha256"] == content_sha256(inputs["merged_pb002e"][row["id"]])
        # the first-batch record inside the pilot catalog is the same version
        pilot = next(item for item in inputs["pilots"] if item["id"] == row["id"])
        assert stable_record_sha256(pilot) == row["final_candidate"]["stable_record_sha256"]
