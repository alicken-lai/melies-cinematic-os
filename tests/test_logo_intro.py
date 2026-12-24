# SPDX-License-Identifier: Apache-2.0
"""Static logo-intro contracts: no render, installation or network."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(p):
    return (ROOT / p).read_text(encoding="utf-8")

class LogoIntroContract(unittest.TestCase):
    def test_catalog(self):
        data = json.loads(read("data/logo-intro-styles.json"))
        self.assertEqual(len(data["records"]), 10)
        self.assertEqual([r["id"] for r in data["records"]], [f"LI-{i:02d}" for i in range(1, 11)])
        for r in data["records"]:
            self.assertEqual(r["status"], "PLANNED_NOT_VERIFIED")
            for k in ("english", "zh_tw", "visual_language", "motion_design", "camera", "guard"):
                self.assertTrue(r[k])

    def test_standalone_frame_contract(self):
        spec = json.loads(read("data/logo-intro-styles.json"))["default_spec"]
        self.assertEqual(spec["frames"], spec["duration_seconds"] * spec["fps"])
        self.assertEqual(spec["final_hold_frames"], spec["final_hold_seconds"] * spec["fps"])
        self.assertEqual(spec["frames"] - spec["final_hold_frames"], 96)
        self.assertEqual(spec["aspect_ratio"], "16:9")

    def test_routing_and_preservation(self):
        raw = read("raw/swift-hyena.txt")
        top = read("raw/topaz-bass.txt")
        mod = read("raw/logo-intro-engine.txt")
        for text in (raw, top):
            self.assertIn("logo-intro-engine.txt", text)
            self.assertIn("programmatic-cinema-engine.txt", text)
        self.assertIn("DIRECTOR ENGINE: 5.6", raw)
        self.assertIn("DURATION: 15 SECONDS", raw)
        self.assertIn("ASPECT RATIO: 9:16", raw)
        self.assertNotIn("STY-21｜", raw)
        for phrase in ("must not automatically activate", "Missing or ambiguous logo", "unmodified approved brand artwork", "no protected external audio fetch", "no automatic sonic logo"):
            self.assertIn(phrase.lower(), mod.lower())
        self.assertIn("no installed rendering backend", mod)

    def test_registry(self):
        m = json.loads(read("raw/manifest.json"))
        d = [r for r in m["documents"] if r["id"] == "logo-intro-engine"]
        self.assertEqual(len(d), 1)
        self.assertIsNone(d[0]["legacy_fallback"])
        self.assertEqual(m["logo_intro"]["record_count"], 10)
        self.assertEqual(m["logo_intro"]["render_validation"], "NOT_RUN")

if __name__ == "__main__":
    unittest.main()
