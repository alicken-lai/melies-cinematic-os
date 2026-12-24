# SPDX-License-Identifier: Apache-2.0
"""Module 18 structural and static regressions; not rendered optics validation."""
import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from engine.plan import check_plan
from engine.render import render_plan

ROOT = Path(__file__).resolve().parents[1]
def read(p):
    return (ROOT / p).read_text(encoding="utf-8")

class CameraGate(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(read("tests/fixtures/shot-plan.json"))
        self.schema = Draft202012Validator(json.loads(read("schemas/shot-plan.schema.json")))

    def test_golden_optics(self):
        self.schema.validate(self.plan)
        self.assertEqual(check_plan(self.plan), [])
        self.assertIn("Optics:", render_plan(self.plan, {}, target="model-agnostic"))
        self.assertIn("STRUCTURAL PASS", render_plan(self.plan, {}, target="model-agnostic"))

    def reject(self, p):
        self.assertTrue(check_plan(p))
        with self.assertRaises(ValueError):
            render_plan(p, {}, target="model-agnostic")

    def test_missing_gate_blocks_renderer(self):
        del self.plan["shots"][0]["optics"]
        self.assertFalse(self.schema.is_valid(self.plan))
        self.reject(self.plan)

    def test_missing_focus_and_depth_reason_blocks(self):
        for field in ("focus_target", "reason", "foreground", "midground", "background"):
            p = copy.deepcopy(self.plan)
            p["shots"][0]["optics"][field] = " "
            self.reject(p)

    def test_bad_optical_params_rejected(self):
        for field in ("focal_length_mm", "aperture_f", "distance_m"):
            for value in (None, -1, False, 0, float("inf")):
                p = copy.deepcopy(self.plan)
                p["shots"][0]["optics"][field] = value
                self.reject(p)

    def test_deliberate_deep_focus_accepted(self):
        o = self.plan["shots"][3]["optics"]
        self.assertEqual(o["depth_of_field"], "deep")
        self.assertEqual(check_plan(self.plan), [])
        o["focus_behavior"] = "deep"
        o["depth_of_field"] = "shallow"
        self.reject(self.plan)

    def test_rack_focus_requires_distinct_target(self):
        o = self.plan["shots"][0]["optics"]
        o["focus_behavior"] = "rack"
        self.reject(self.plan)
        o["focus_destination"] = o["focus_target"]
        self.reject(self.plan)
        o["focus_destination"] = "glass moth"
        self.assertEqual(check_plan(self.plan), [])
        self.schema.validate(self.plan)

    def test_graphic_route_no_fake_optics(self):
        o = self.plan["shots"][4]["optics"]
        o.update(mode="graphic", focal_length_mm=None, aperture_f=None, distance_m=None,
                 lens_type="flat graphic", angle="orthographic", depth_of_field="not_applicable",
                 focus_behavior="graphic", focus_target="title", foreground="no overlay",
                 midground="legible title", background="black field",
                 reason="keep all exact typography readable", support_rig="RIG-24",
                 stability_level="S0", stability_cue="stable virtual view preserves title legibility")
        self.assertEqual(check_plan(self.plan), [])
        self.schema.validate(self.plan)
        self.assertIn("optical parameters not applicable", render_plan(self.plan, {}, target="model-agnostic"))
        o["aperture_f"] = 1.4
        self.reject(self.plan)

    def test_raw_routes(self):
        for p in ("raw/swift-hyena.txt", "raw/topaz-bass.txt", "raw/programmatic-cinema-entrypoint.txt"):
            self.assertIn("camera-lens-engine.txt", read(p))
        raw = read("raw/swift-hyena.txt")
        self.assertIn("DIRECTOR ENGINE: 5.6", raw)
        self.assertIn("MANDATORY CAMERA GATE", raw)
        self.assertIn("SINGLE ENGLISH VIDEO PROMPT", raw)
        self.assertIn("DURATION: 15 SECONDS", raw)
        self.assertIn("ASPECT RATIO: 9:16", raw)
        self.assertNotIn("STY-21｜", raw)
        m = json.loads(read("raw/manifest.json"))
        self.assertEqual(m["camera_lens"]["activation"], "MANDATORY_PER_GENERATED_VIDEO_SHOT")
        self.assertEqual(m["camera_lens"]["render_validation"], "NOT_RUN")
        self.assertFalse(m["camera_lens"]["execution_enabled"])

if __name__ == "__main__":
    unittest.main()
