# SPDX-License-Identifier: Apache-2.0
"""Static CVL contract tests. No model execution or third-party asset retrieval."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))
def test_cvl_catalog_contracts():
    schema = read("schemas/cinematic-visual-language.schema.json")
    Draft202012Validator.check_schema(schema)
    seen = set()
    files = {
        "CLR": "cinematic-color-palettes", "LGT": "cinematic-lighting",
        "CMP": "cinematic-compositions", "CAM": "cinematic-camera-language",
        "MOT": "cinematic-motion-language", "TMP": "cinematic-temporal-language",
    }
    for dim, name in files.items():
        catalog = read(f"data/{name}.json")
        Draft202012Validator(schema).validate(catalog)
        assert catalog["dimension"] == dim and len(catalog["records"]) == 6
        for record in catalog["records"]:
            assert record["id"].startswith(f"CVL-{dim}-")
            assert record["id"] not in seen
            seen.add(record["id"])
            assert not record["requires_cuts"] or dim == "TMP"
    assert len(seen) == 36
def test_cvl_raw_routing_and_preservation():
    raw = (ROOT / "raw/swift-hyena.txt").read_text(encoding="utf-8")
    top = (ROOT / "raw/topaz-bass.txt").read_text(encoding="utf-8")
    module = (ROOT / "raw/cinematic-visual-language-engine.txt").read_text(encoding="utf-8")
    assert "DIRECTOR ENGINE: 5.5" in raw  # latest Director preserves the v5.2 CVL contract
    for text in (raw, top):
        assert "cinematic-visual-language-engine.txt" in text
        assert "visual-style-engine.txt" in text
    assert "STY-20" in raw and "STY-21｜" not in raw
    assert "DD-FAST" in raw and "SINGLE ENGLISH VIDEO PROMPT" in raw
    assert "requires_cuts=true" in module and "silence" in module
    assert "NOT_VERIFIED" in module
    assert len(read("tests/cinematic-visual-language-regression.json")["cases"]) == 8
