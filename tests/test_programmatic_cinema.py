# SPDX-License-Identifier: Apache-2.0
"""Static planning-layer regressions; no render, model, install or network calls."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

class ProgrammaticCinemaContract(unittest.TestCase):
    def test_routes_preserve_default(self):
        raw = read("raw/swift-hyena.txt")
        top = read("raw/topaz-bass.txt")
        for name in ("programmatic-cinema-engine.txt", "cinematic-visual-language-engine.txt", "visual-style-engine.txt"):
            self.assertIn(name, raw)
            self.assertIn(name, top)
        self.assertIn("DIRECTOR ENGINE: 5.6", raw)
        self.assertIn("MP-PROMPT DEFAULT", raw)
        self.assertIn("SINGLE ENGLISH VIDEO PROMPT", raw)
        self.assertIn("STY-20", raw)
        self.assertNotIn("STY-21｜", raw)
        self.assertIn("DURATION: 15 SECONDS", raw)
        self.assertIn("ASPECT RATIO: 9:16", raw)

    def test_module_and_adapter_gates(self):
        module = read("raw/programmatic-cinema-engine.txt")
        cap = json.loads(read("adapters/programmatic-cinema/capabilities.json"))
        self.assertEqual(cap["director_version"], "5.4")
        self.assertEqual(cap["default_route"], "MP-PROMPT")
        self.assertFalse(cap["execution_enabled"])
        self.assertEqual(cap["render_validation"], "NOT_RUN")
        self.assertEqual(cap["budget_twd"], 0)
        self.assertEqual(len(cap["plan_ids"]), 10)
        for pc in cap["plan_ids"]:
            self.assertIn(pc, module)
        for backend in cap["backend_candidates"]:
            self.assertEqual(backend["status"], "RESEARCH_ONLY")
            self.assertEqual(backend["runtime"], "NOT_VERIFIED")
        self.assertFalse(cap["audio_policy"]["protected_external_fetch"])
        self.assertFalse(cap["audio_policy"]["code_music_generation"])
        self.assertTrue(cap["audio_policy"]["respect_silence"])
        for gate in ("explicit_install_approval", "explicit_execution_approval", "license_and_asset_rights", "explicit_publication_approval"):
            self.assertIn(gate, cap["gates"])

    def test_design_fixtures_not_runtime_claims(self):
        fixture = json.loads(read("tests/programmatic-cinema-regression.json"))
        cases = {x["id"]: x for x in fixture["cases"]}
        self.assertEqual(len(cases), 10)
        self.assertEqual(cases["FLOW_DEFAULT"]["route"], "MP-PROMPT")
        self.assertFalse(cases["FLOW_DEFAULT"]["module_15"])
        self.assertEqual(cases["CODE_BRIEF"]["route"], "MP-CODE")
        self.assertEqual(cases["HYBRID_EXISTING"]["route"], "MP-HYBRID")
        self.assertFalse(cases["NO_MODULE"]["module_15"])
        self.assertTrue(all(not x["execution"] and x["verification"] == "PLANNED" for x in cases.values()))
        plan = fixture["sample_plan"]
        self.assertEqual(plan["audio"], "SILENCE")
        self.assertFalse(plan["execution"])
        self.assertEqual(plan["render_status"], "NOT_RUN")
        self.assertEqual(plan["duration_frames"], 15 * plan["fps"])
        cursor = 0
        for segment in plan["segments"]:
            self.assertEqual(segment["start_frame"], cursor)
            self.assertGreater(segment["end_frame"], cursor)
            cursor = segment["end_frame"]
        self.assertEqual(cursor, plan["duration_frames"])

    def test_manifest(self):
        manifest = json.loads(read("raw/manifest.json"))
        self.assertIn("Director Engine v5.6", manifest["release"])
        doc = [x for x in manifest["documents"] if x["id"] == "programmatic-cinema-engine"]
        self.assertEqual(len(doc), 1)
        self.assertEqual(doc[0]["license"], "CC-BY-4.0")
        self.assertIsNone(doc[0]["legacy_fallback"])
        self.assertEqual(manifest["programmatic_cinema"]["render_validation"], "NOT_RUN")

if __name__ == "__main__":
    unittest.main()
