# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json

from engine.build_public import approved_only
from engine.ingest import _assign_ids


def test_existing_fingerprints_keep_ids_when_a_row_is_inserted() -> None:
    persisted: dict = {"version": 1}
    first = [
        {"fingerprint": "a#1", "category_id": "CAM"},
        {"fingerprint": "b#1", "category_id": "CAM"},
    ]
    _assign_ids(first, persisted)
    assert [row["technique_id"] for row in first] == ["CAM-0001", "CAM-0002"]
    assert [row["source_row_id"] for row in first] == ["SRC-001-R0001", "SRC-001-R0002"]

    second = [
        {"fingerprint": "c#1", "category_id": "CAM"},
        {"fingerprint": "a#1", "category_id": "CAM"},
        {"fingerprint": "b#1", "category_id": "CAM"},
    ]
    _assign_ids(second, json.loads(json.dumps(persisted)))
    assert [row["technique_id"] for row in second] == ["CAM-0003", "CAM-0001", "CAM-0002"]
    assert second[0]["source_row_id"] == "SRC-001-R0003"


def test_unknown_rights_records_are_not_exported() -> None:
    records = [
        {
            "category_id": "CAM",
            "id": "CAM-0001",
            "name_en": "Synthetic Push",
            "prompt_fragment": "CANARY_ZX91",
            "rights_status": "unknown",
        },
        {
            "category_id": "CAM",
            "id": "CAM-9000",
            "name_en": "Approved Fixture",
            "prompt_fragment": "authored fragment",
            "related_ids": [],
            "aliases": [],
            "variants": [],
            "review_status": "fixture",
            "rights_status": "approved",
            "source_refs": [],
        },
    ]
    exported = approved_only(records)
    assert [item["id"] for item in exported] == ["CAM-9000"]
    assert "CANARY_ZX91" not in json.dumps(exported)
