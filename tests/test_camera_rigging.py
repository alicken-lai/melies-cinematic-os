# SPDX-License-Identifier: Apache-2.0
"""Module 18-RIG design and structural tests; no actual footage generated."""
import copy
import json
import re
import hashlib
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from engine.plan import check_plan
from engine.render import render_plan
from engine.rigging import RIGS, STABILITY, render_viewpoint

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

class RiggingGate(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(read("tests/fixtures/shot-plan.json"))
        self.schema_json = json.loads(read("schemas/shot-plan.schema.json"))
        self.schema = Draft202012Validator(self.schema_json)

    def assert_valid(self, p):
        self.schema.validate(p)
        self.assertEqual(check_plan(p), [])
        return render_plan(p, {}, target="model-agnostic")

    def assert_blocked(self, p):
        self.assertTrue(check_plan(p))
        with self.assertRaises(ValueError):
            render_plan(p, {}, target="model-agnostic")

    def test_catalog_consistency(self):
        module = read("raw/camera-lens-engine.txt")
        self.assertEqual(list(RIGS), [f"RIG-{n:02}" for n in range(1, 25)])
        self.assertEqual(list(STABILITY), [f"S{n}" for n in range(6)])
        self.assertEqual(re.findall(r"^(RIG-\d{2})｜", module, re.M), list(RIGS))
        self.assertEqual(re.findall(r"^(S[0-5])｜", module, re.M), list(STABILITY))
        fields = self.schema_json["properties"]["shots"]["items"]["properties"]["optics"]["properties"]
        self.assertEqual(fields["support_rig"]["enum"], list(RIGS))
        self.assertEqual(fields["stability_level"]["enum"], list(STABILITY))

    def test_missing_or_blank_rigging_blocks(self):
        for field in ("support_rig", "stability_level", "stability_cue"):
            for remove in (True, False):
                p = copy.deepcopy(self.plan)
                o = p["shots"][0]["optics"]
                if remove:
                    del o[field]
                else:
                    o[field] = " "
                self.assertFalse(self.schema.is_valid(p))
                self.assert_blocked(p)

    def test_invalid_catalog_values(self):
        for field, value in (("support_rig", "RIG-25"), ("stability_level", "S6"),
                             ("support_rig", []), ("stability_level", True)):
            p = copy.deepcopy(self.plan)
            p["shots"][0]["optics"][field] = value
            self.assertFalse(self.schema.is_valid(p))
            self.assert_blocked(p)

    def test_phone_stability_independent(self):
        self.plan["shots"][0]["camera"] = "tracking"
        o = self.plan["shots"][0]["optics"]
        for level, cue in (("S2", "Natural small grip shifts convey an observer"),
                           ("S4", "Short irregular roll jolts settle on the subject")):
            o.update(support_rig="RIG-03", stability_level=level, stability_cue=cue)
            text = self.assert_valid(self.plan)
            self.assertNotIn("Smartphone handheld", text)
            self.assertNotIn("RIG-03", text)
            self.assertIn(STABILITY[level], text)
            self.assertIn(cue, text)

    def test_s0_does_not_forbid_motion(self):
        text = self.assert_valid(self.plan)
        self.assertNotIn("Dolly", text)
        self.assertIn("Viewpoint: slow push in", text)
        self.assertIn("no visible residual shake", text)
        # A controlled pan on a tripod is also valid at S0.
        self.assertNotIn("Tripod", text)
        self.assertIn("steady horizon", text.lower())

    def test_fixed_rig_nonzero_shake_blocks(self):
        for rig in ("RIG-08", "RIG-23"):
            p = copy.deepcopy(self.plan)
            p["shots"][1]["optics"].update(support_rig=rig, stability_level="S3")
            self.assertFalse(self.schema.is_valid(p))
            self.assert_blocked(p)

    def test_fixed_mount_requires_static_instruction(self):
        for rig in ("RIG-08", "RIG-23"):
            p = copy.deepcopy(self.plan)
            p["shots"][0]["optics"].update(support_rig=rig, stability_level="S0")
            self.assert_blocked(p)

    def test_locked_off_conflicts_with_shake_regardless_of_rig(self):
        self.plan["shots"][1]["optics"].update(support_rig="RIG-07", stability_level="S2")
        self.assert_blocked(self.plan)

    def test_gimbal_and_shoulder_support(self):
        for rig, level, cue in (
            ("RIG-10", "S1", "Gimbal dampens rotation with slight vertical gait"),
            ("RIG-02", "S3", "Shoulder rig transmits gait-induced vertical bob"),
        ):
            self.plan["shots"][0]["optics"].update(support_rig=rig, stability_level=level, stability_cue=cue)
            rendered = self.assert_valid(self.plan)
            self.assertNotIn(RIGS[rig], rendered)
            self.assertIn(render_viewpoint(cue), rendered)
            self.assertIn(STABILITY[level], rendered)

    def test_graphic_requires_virtual_camera(self):
        o = self.plan["shots"][4]["optics"]
        o.update(mode="graphic", focal_length_mm=None, aperture_f=None, distance_m=None,
                 lens_type="no lens", angle="orthographic", depth_of_field="not_applicable",
                 focus_behavior="graphic", focus_target="title", support_rig="RIG-24",
                 stability_level="S0", stability_cue="Clean virtual motion protects title clarity.")
        self.assertNotIn("Virtual camera", self.assert_valid(self.plan))
        o["support_rig"] = "RIG-01"
        self.assertFalse(self.schema.is_valid(self.plan))
        self.assert_blocked(self.plan)

    def test_invisible_camera_slider_leak_regression(self):
        shot = self.plan["shots"][0]
        shot["camera"] = "A stabilized slider tracks gently sideways without residual shake"
        shot["optics"].update(support_rig="RIG-14", stability_level="S0",
                              stability_cue="Slider movement creates natural parallax and no residual shake")
        rendered = self.assert_valid(self.plan)
        self.assertIn("stabilized viewpoint tracks gently sideways", rendered)
        self.assertIn("natural parallax", rendered)
        self.assertNotRegex(rendered, r"(?i)\bslider\b|RIG-14")
        self.assertIn("Invisible Camera Protocol", rendered)
        self.assertIn("shadows and reflections", rendered)

    def test_movement_translation_preserves_semantics(self):
        self.assertIn("retreats physically", render_viewpoint("dolly out"))
        self.assertIn("opposing field-of-view change", render_viewpoint("dolly zoom"))
        self.assertIn("rises in a smooth arc", render_viewpoint("crane up"))
        self.assertEqual(render_viewpoint("zoom in"), "zoom in")

    def test_diegetic_camera_subject_preserved(self):
        self.plan["shots"][0]["action"] = "An antique camera on a tripod is the intended story object."
        self.assertIn(self.plan["shots"][0]["action"], self.assert_valid(self.plan))

    def test_manifest_and_routes(self):
        m = json.loads(read("raw/manifest.json"))
        c = m["camera_lens"]
        self.assertEqual(c["version"], "1.2.0")
        self.assertEqual(c["dimension_count"], 10)
        self.assertEqual(c["rig_count"], 24)
        self.assertEqual(c["stability_level_count"], 6)
        self.assertEqual(c["render_validation"], "NOT_RUN")
        self.assertFalse(c["execution_enabled"])
        for asset in c["assets"]:
            b = (ROOT / asset["path"]).read_bytes()
            self.assertEqual(asset["sha256"], hashlib.sha256(b).hexdigest())
            self.assertEqual(asset["git_blob_sha"], hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest())
            self.assertEqual(asset["bytes"], len(b))
        for p in ("raw/swift-hyena.txt", "raw/programmatic-cinema-entrypoint.txt", "raw/topaz-bass.txt"):
            self.assertIn("RIG-01–24", read(p))
            self.assertIn("S0–S5", read(p))
        self.assertIn("DIRECTOR ENGINE: 5.8", read("raw/swift-hyena.txt"))

if __name__ == "__main__":
    unittest.main()
