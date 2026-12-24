# SPDX-License-Identifier: Apache-2.0
"""Static design contracts only; no scientific, runtime or visual validation."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def text(p):
    return (ROOT / p).read_text(encoding="utf-8")

def data(p):
    return json.loads(text(p))

LAYER = "raw/scientific-engineering-cinema-engine.txt"

class ScientificCinemaContract(unittest.TestCase):
    def test_selective_routing(self):
        for path in ("raw/swift-hyena.txt", "raw/topaz-bass.txt", "raw/programmatic-cinema-engine.txt", "raw/blogger-engine.txt"):
            self.assertIn(LAYER.split("/")[-1], text(path))
        director = text("raw/swift-hyena.txt")
        for marker in ("DIRECTOR ENGINE: 5.5", "DD-FAST", "MP-PROMPT DEFAULT", "SINGLE ENGLISH VIDEO PROMPT", "DURATION: 15 SECONDS", "ASPECT RATIO: 9:16", "STY-20", "MODULE 16"):
            self.assertIn(marker, director)
        self.assertNotIn("STY-21｜", director)
        self.assertIn("Mandatory CSS ENTITY-SAFETY QA", text("raw/blogger-engine.txt"))

    def test_layer_and_candidate_gate(self):
        module = text(LAYER)
        cap = data("adapters/programmatic-cinema/capabilities.json")
        self.assertEqual(cap["module_version"], "1.1.0")
        layer = cap["scientific_engineering"]
        self.assertEqual(layer["plan_ids"], [f"SE-{i:02d}" for i in range(1, 9)])
        for id in layer["plan_ids"]:
            self.assertIn(id, module)
        for marker in ("VERIFIED_SOURCE", "SYNTHETIC", "UNKNOWN", "EXACT_SOURCE", "SCHEMATIC", "ILLUSTRATIVE", "PC-07", "NOT_RUN", "CSS entity-safety", "NT$0", "no external transfer"):
            self.assertIn(marker, module)
        for k in ("execution_enabled", "automatic_calls"):
            self.assertFalse(layer[k])
        self.assertEqual(layer["budget_twd"], 0)
        self.assertEqual(layer["scientific_validation"], "NOT_RUN")
        self.assertEqual(layer["render_validation"], "NOT_RUN")
        for backend in layer["candidate_references"]:
            self.assertEqual(backend["status"], "RESEARCH_ONLY")
            self.assertEqual(backend["runtime"], "NOT_VERIFIED")

    def test_synthetic_cases(self):
        fixture = data("tests/scientific-engineering-cinema-regression.json")
        self.assertTrue(fixture["synthetic"])
        cases = {case["id"]: case for case in fixture["cases"]}
        self.assertEqual(len(cases), 12)
        for id in ("ORDINARY_TRAILER", "EXPLICIT_DISABLE"):
            self.assertFalse(cases[id]["module_15_se"])
            self.assertEqual(cases[id]["route"], "MP-PROMPT")
        self.assertEqual(cases["TECH_PROMPT"]["deliverable"], "VIDEO_PROMPT")
        self.assertEqual(cases["EXACT_CHART"]["deliverable"], "FIGURE")
        self.assertEqual(cases["SYNTHETIC_GREENAI"]["gate"], "LABEL_SYNTHETIC")
        self.assertEqual(cases["UNKNOWN_CUTAWAY"]["gate"], "BLOCK_EXACT_OR_SCHEMATIC")
        self.assertEqual(cases["MAP_MISSING_COORDS"]["gate"], "BLOCK_EXACT_OR_SCHEMATIC")
        self.assertEqual(cases["ANIMATED_MECHANISM"]["route"], "MP-CODE")
        self.assertEqual(cases["APPROVED_HYBRID"]["route"], "MP-HYBRID")
        self.assertEqual(cases["BLOGGER_TECH"]["deliverable"], "ARTICLE")
        self.assertEqual(cases["UNVERIFIED_API"]["gate"], "NO_API_CALL")
        self.assertEqual(cases["CONFLICTING_EVIDENCE"]["gate"], "BLOCK_CLAIM")
        for case in cases.values():
            self.assertFalse(case["execution"])
            self.assertFalse(case["external_call"])
            self.assertEqual(case["scientific_validation"], "NOT_RUN")
            self.assertEqual(case["render_validation"], "NOT_RUN")
        sample = fixture["sample_evidence_asset"]
        self.assertEqual(sample["status"], "SYNTHETIC")
        self.assertIn("非", sample["caption"])
        self.assertIsNone(sample["frame_clock"])
        self.assertEqual(sample["audio"], "NONE")

    def test_manifest_integrity(self):
        manifest = data("raw/manifest.json")
        self.assertIn("Director Engine v5.5", manifest["release"])
        layer = manifest["scientific_engineering_cinema"]
        self.assertEqual(layer["status"], "DESIGN_RELEASE")
        self.assertEqual(layer["render_validation"], "NOT_RUN")
        self.assertEqual(layer["scientific_validation"], "NOT_RUN")
        self.assertEqual(layer["regression_case_count"], 12)
        self.assertEqual(layer["component_count"], 8)
        for item in layer["assets"]:
            body = (ROOT / item["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(body).hexdigest(), item["sha256"])
            blob = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
            self.assertEqual(blob, item["git_blob_sha"])
            self.assertEqual(len(body), item["bytes"])
        doc = [d for d in manifest["documents"] if d["id"] == "scientific-engineering-cinema-engine"]
        self.assertEqual(len(doc), 1)
        self.assertIsNone(doc[0]["legacy_fallback"])

if __name__ == "__main__":
    unittest.main()
