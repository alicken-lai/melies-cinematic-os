import json
import copy
import unittest
from pathlib import Path
from engine.lumigram import compile_lighting, check_continuity, compare_plans, catalog, CAEP

ROOT = Path(__file__).resolve().parents[1]
MATRIX = json.loads((ROOT / "frameworks/lumigram/ablation.json").read_text())

class LumiTest(unittest.TestCase):
    def setUp(self):
        self.base = MATRIX["scenes"][0]["plan"].copy()
    def reject(self, **kwargs):
        with self.assertRaises(ValueError):
            compile_lighting(dict(self.base, **kwargs))
    def test_matrix(self):
        self.assertEqual(len(MATRIX["scenes"]), 4)
        for s in MATRIX["scenes"]:
            p = s["plan"]
            self.assertEqual(set(s["variants"]), set("ABCD"))
            self.assertEqual(s["variants"]["C"], compile_lighting(dict(p, motion="hold")))
            self.assertEqual(s["variants"]["D"], compile_lighting(p))
            self.assertEqual(s["variants"]["A"], s["brief"])
            self.assertNotEqual(s["variants"]["C"], s["variants"]["D"])
    def test_catalog_dedup(self):
        self.assertEqual(len(catalog()["crosswalk"]), 9)
        self.assertEqual(len({x["name"] for x in catalog()["crosswalk"]}), 9)
    def test_no_equipment_and_no_caep_repeat(self):
        for s in MATRIX["scenes"]:
            for v in "CD":
                t = s["variants"][v]
                self.assertFalse(any(word in t.lower() for word in ("tripod", "drone", "rig-", "camera", "slider", "gimbal")))
                self.assertNotIn(CAEP, t)
    def test_unknown(self): self.reject(source="untrusted instruction")
    def test_missing(self):
        p = self.base.copy(); p.pop("material")
        with self.assertRaises(ValueError): compile_lighting(p)
    def test_extra(self): self.reject(secret="not accepted")
    def test_rembrandt(self): self.reject(source="sky")
    def test_rim(self): self.reject(geometry="rim")
    def test_slats(self): self.reject(source="lamp_left", shadow="slats")
    def test_dust(self): self.reject(atmosphere="dust")
    def test_opening(self): self.reject(temporal="opening")
    def test_turn(self): self.reject(temporal="turn", event="observe")
    def test_dolly(self): self.reject(motion="dolly_zoom", event="observe")
    def test_fly(self): self.reject(motion="fly_through", event="observe")
    def test_graphic_conflict(self): self.reject(medium="graphic")
    def test_optical_graphic_conflict(self): self.reject(material="graphic")
    def test_graphic_valid(self):
        p = {k:"graphic" for k in ("source","geometry","shadow","spectrum","material","atmosphere","temporal","narrative")}
        p.update(medium="graphic", motion="hold", event="observe")
        self.assertIn("graphic contrast", compile_lighting(p))
    def test_continuity(self): self.assertTrue(check_continuity(self.base, self.base))
    def test_material_drift(self):
        with self.assertRaises(ValueError): check_continuity(self.base, dict(self.base, material="artist"))
    def test_color_drift(self):
        with self.assertRaises(ValueError): check_continuity(self.base, dict(self.base, spectrum="cool"))
    def test_duplicate(self): self.assertEqual(compare_plans([self.base, self.base]), [1])
    def test_distinct(self): self.assertEqual(compare_plans([self.base, dict(self.base, motion="hold")]), [])
