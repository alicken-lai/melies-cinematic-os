# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from engine.coverage_matrix import extension_disposition, source_disposition
from engine.jsonio import dump_json, load_json
from engine.maturity import component_exportable, exportable_fields, knowledge_components, l1_blocked_by_optional_gaps
from engine.pb002c import HISTORICAL_PACK_SHA256, build_pb002c
from engine.review_workflow import content_sha256

ROOT = Path(__file__).resolve().parents[1]


def _record() -> dict[str, object]:
    record: dict[str, object] = {
        "definition_en": "A synthetic core definition used only to test independent component publication.",
        "definition_zh_tw": "這是只用來測試元件發布的合成核心定義。",
        "id": "MCO-CAM-9001",
        "name_en": "Synthetic Move",
        "name_zh_tw": "合成運動",
        "prompt_en": "Synthetic prompt that must stay out until L2 is approved.",
        "technical_principles": ["The support stays still."],
    }
    record["knowledge_components"] = knowledge_components(record, "verified")
    return record


def test_optional_levels_do_not_block_an_approved_core() -> None:
    record = _record()
    components = record["knowledge_components"]
    assert isinstance(components, dict)
    assert components["L3"]["evidence_status"] == "absent"
    assert components["L3"]["blocks_lower_levels"] is False
    assert l1_blocked_by_optional_gaps(record) is False
    assert exportable_fields(record) == {}
    for key in ("L1", "L2"):
        components[key]["technical_review_status"] = "approved"
        components[key]["rights_status"] = "approved"
        components[key]["publication_status"] = "approved"
    exported = exportable_fields(record)
    assert exported["definition_en"] == record["definition_en"]
    assert "prompt_en" in exported
    components["L2"]["publication_status"] = "withheld"
    assert component_exportable(components["L2"]) is False
    withheld = exportable_fields(record)
    assert "prompt_en" not in withheld
    assert withheld["definition_en"] == record["definition_en"]


def test_material_edit_changes_the_component_hash() -> None:
    record = _record()
    before = content_sha256(record)
    record["definition_en"] = str(record["definition_en"]) + " A material change."
    assert content_sha256(record) != before


def test_coverage_dispositions_cover_aliases_duplicates_and_composites() -> None:
    originals = {"pan": ["MCO-CAM-0001"]}
    seen: set[str] = set()
    first = source_disposition({"id": "CAM-1", "name_en": "Pan"}, originals, seen)
    second = source_disposition({"id": "CAM-2", "name_en": "Pan"}, originals, seen)
    composite = source_disposition({"id": "CAM-3", "name_en": "Push / Pull"}, originals, set())
    alias = source_disposition({"aliases": ["swing"], "id": "CAM-4", "name_en": "Other"}, originals, set())
    assert first["disposition"] == "COVERED_BY_EXISTING_ORIGINAL_RECORD"
    assert second["disposition"] == "DUPLICATE"
    assert composite["disposition"] == "COMPOSITE_TECHNIQUE"
    assert alias["disposition"] == "ALIAS_CANDIDATE"
    assert extension_disposition({"label": "Pan", "status": "candidate_extension"}, originals) == "COVERED_BY_EXISTING_ORIGINAL_RECORD"
    assert extension_disposition({"label": "New", "status": "candidate_extension"}, originals) == "RESEARCH_REQUIRED"
    assert extension_disposition({"label": "Edge", "status": "unresolved_group_member"}, originals) == "VARIANT_CANDIDATE"


def test_atomic_writer_replaces_a_json_file(tmp_path: Path) -> None:
    target = tmp_path / "techniques.json"
    dump_json(target, {"records": []})
    dump_json(target, {"records": [1]})
    assert load_json(target) == {"records": [1]}
    assert list(tmp_path.glob("*.tmp")) == []


def test_pb002c_pack_preserves_history_and_withholds_approval() -> None:
    catalog = ROOT / "build" / "private" / "original" / "pilot-records.json"
    if not catalog.exists():
        pytest.skip("gitignored pilot catalog is absent")
    historical = ROOT / "build" / "review" / "MELIES-PB-002B-PACK.sha256"
    if historical.exists():
        assert historical.read_text(encoding="utf-8").strip() == HISTORICAL_PACK_SHA256
    first = build_pb002c(ROOT)
    second = build_pb002c(ROOT)
    assert first["ok"] is True and first == second
    assert first["publication_eligible"] == 0
    if historical.exists():
        assert historical.read_text(encoding="utf-8").strip() == HISTORICAL_PACK_SHA256
    summary = load_json(ROOT / "reports" / "publication-qualification-summary.json")
    assert summary["rights_approved"] == 0
    assert summary["actually_published_remote"] == 0
    assert summary["technically_reviewed"] == 0
    coverage = load_json(ROOT / "reports" / "knowledge-coverage-summary.json")
    assert coverage["unique_technique_claim"] is None
    assert coverage["declared_424_is_not_a_unique_count"] is True
    private = ROOT / "build" / "private" / "src001" / "techniques.json"
    if private.exists():
        assert coverage["observed_source_rows"] == 386
        assert coverage["extension_candidate_count"] == 75
        assert sum(coverage["source_dispositions"].values()) == 386
        assert sum(coverage["extension_dispositions_for_unique_ids"].values()) == 75
    matrix_text = (ROOT / "build" / "review" / "pb002c" / "coverage-matrix.json").read_text(encoding="utf-8")
    assert "prompt_fragment" not in matrix_text
    backlog = load_json(ROOT / "build" / "review" / "pb002c" / "next-70-research-backlog.json")
    assert len(backlog["records"]) == 70
    assert backlog["authored_count"] == 0
