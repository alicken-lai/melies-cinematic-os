# SPDX-License-Identifier: Apache-2.0
"""PB-002D action module. Private catalogs are skipped when the clean tree omits them."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import jsonschema
import pytest

from engine.action import check_action_sequence, render_action_prompt
from engine.constants import ALL_STYLES, STYLES
from engine.jsonio import load_json
from engine.original_knowledge import schema_errors
from engine.original_records import ORIGINAL_CATEGORIES
from engine.pb002c import HISTORICAL_PACK_SHA256, build_pb002c
from engine.pb002d import build_pb002d
from engine.publication_gate import body_errors_in_text
from engine.src003 import EXPECTED_BYTES, EXPECTED_LINES, EXPECTED_SHA256, audit_source

ROOT = Path(__file__).resolve().parents[1]


def _fixture() -> dict:
    return load_json(ROOT / "tests" / "fixtures" / "action-15s.json")


def test_source_taxonomy_and_style_registry_stay_stable():
    taxonomy = load_json(ROOT / "knowledge" / "taxonomy.json")
    assert len(taxonomy["categories"]) == 13
    assert len(STYLES) == 14
    assert [item["category_id"] for item in ORIGINAL_CATEGORIES].count("ACN") == 1
    registry = load_json(ROOT / "styles" / "registry.json")
    # PB-002F (owner decision D10) registers STY-15..STY-20 after the 14 source identities, so the
    # registry identity count is 20 while STYLES (source-derived) stays 14.
    assert [item["id"] for item in registry["styles"]] == [item[0] for item in ALL_STYLES]
    assert [item["id"] for item in registry["styles"]][: len(STYLES)] == [item[0] for item in STYLES]


def test_action_fixture_is_a_complete_fifteen_second_plan():
    sequence = _fixture()
    schema = load_json(ROOT / "schemas" / "action-sequence.schema.json")
    jsonschema.Draft202012Validator(schema).validate(sequence)
    assert sequence["duration_ms"] == 15000
    assert check_action_sequence(sequence) == []
    broken = deepcopy(sequence)
    broken["beats"][1]["start_ms"] = 4000
    assert any("gap" in item for item in check_action_sequence(broken))
    overlap = deepcopy(sequence)
    overlap["beats"][1]["start_ms"] = 2000
    assert any("overlap" in item for item in check_action_sequence(overlap))
    unknown = deepcopy(sequence)
    unknown["beats"][0]["character_ids"] = ["missing-person"]
    assert any("unknown character" in item for item in check_action_sequence(unknown))
    prop = deepcopy(sequence)
    prop["beats"][0]["prop_id"] = "missing-prop"
    assert any("unknown prop" in item for item in check_action_sequence(prop))
    camera = deepcopy(sequence)
    camera["beats"][0]["camera"] = "locked-off pan left"
    assert any("mutually exclusive" in item for item in check_action_sequence(camera))
    teleport = deepcopy(sequence)
    teleport["beats"][1]["travel_shown"] = False
    assert any("without a shown travel" in item for item in check_action_sequence(teleport))
    claimed = deepcopy(sequence)
    claimed["model_verification_status"] = "verified"
    assert any("without local evidence" in item for item in check_action_sequence(claimed))


def test_model_tokens_stay_on_the_minimax_adapter():
    sequence = _fixture()
    sequence["allow_model_token"] = True
    sequence["model_token"] = "wushu_action"
    generic = render_action_prompt(sequence, "google-flow")
    assert "wushu_action" not in generic
    assert generic == render_action_prompt(sequence, "google-flow")
    specific = render_action_prompt(sequence, "minimax-h3")
    assert "wushu_action" in specific
    adapters = load_json(ROOT / "adapters" / "action-models.json")
    by_id = {item["id"]: item for item in adapters["models"]}
    assert by_id["google-flow"]["model_specific_tokens"] == []
    assert "wushu_action" in by_id["minimax-h3"]["model_specific_tokens"]
    assert adapters["external_tools_required_for_offline_engine"] is False
    assert "reshot" not in Path(ROOT / "engine" / "action.py").read_text(encoding="utf-8")


def test_pending_action_bodies_are_rejected_outside_the_private_tree():
    sample = '{"id":"MCO-ACN-0001","definition_en":"This pending body must stay unpublished.","prompt_en":"This pending prompt must stay unpublished."}'
    assert body_errors_in_text("knowledge/original/action/leaked.json", sample)


def test_historical_review_packages_stay_frozen():
    historical = ROOT / "build" / "review" / "MELIES-PB-002B-PACK.sha256"
    current = ROOT / "build" / "review" / "MELIES-PB-002C-PACK.sha256"
    if not historical.exists() or not current.exists():
        pytest.skip("historical review packages are absent")
    assert historical.read_text(encoding="utf-8").strip() == HISTORICAL_PACK_SHA256
    assert current.read_text(encoding="utf-8").strip() == "297544ae88e9290d76c3d0769feee406ade618244eee733bc7db75a4bba61906"
    first = build_pb002c(ROOT)
    second = build_pb002c(ROOT)
    assert first == second
    assert first["publication_eligible"] == 0
    assert current.read_text(encoding="utf-8").strip() == "297544ae88e9290d76c3d0769feee406ade618244eee733bc7db75a4bba61906"


@pytest.mark.private
def test_src003_audit_and_action_candidates():
    private = ROOT / "sources" / "private" / "SRC-003.txt"
    if not private.exists():
        pytest.skip("private SRC-003 copy is absent")
    audit = audit_source(private)
    assert audit["sha256"] == EXPECTED_SHA256
    assert audit["byte_length"] == EXPECTED_BYTES
    assert audit["line_count"] == EXPECTED_LINES
    assert sum(audit["disposition_counts"].values()) == EXPECTED_LINES
    discrepancy = audit["sequence_discrepancy"]
    assert discrepancy["claimed_shot_count"] == 6
    assert discrepancy["listed_shot_count"] == 5
    assert discrepancy["missing_shot_invented"] is False
    catalog = ROOT / "build" / "private" / "original" / "action-candidates.json"
    if not catalog.exists():
        pytest.skip("action candidates are absent")
    records = load_json(catalog)["records"]
    assert len(records) == 30
    assert schema_errors(ROOT, records) == []
    assert not any("wushu_action" in json.dumps(record) for record in records)
    summary = build_pb002d(ROOT)
    assert summary["verdict"] == "ACTION_INTELLIGENCE_LOCAL_PASS"
    assert summary["duplicate_ids"] == []
    coverage = load_json(ROOT / "reports" / "action-knowledge-coverage.json")
    assert coverage["publication_eligible"] == 0
    assert coverage["rights_approved"] == 0
    assert coverage["actually_published"] == 0
