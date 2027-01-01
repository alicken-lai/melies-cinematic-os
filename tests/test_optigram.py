# SPDX-License-Identifier: Apache-2.0
import math
import unittest
from engine.optigram import MODULES, transmission, scattering, coc_mm, depth_of_field, plan
class OpticalTest(unittest.TestCase):
    def test_modules(self): self.assertEqual(len(set(MODULES)),9)
    def test_clear(self): self.assertEqual(transmission(0,1000),1)
    def test_beer_lambert(self): self.assertAlmostEqual(transmission(.01,10),math.exp(-.1))
    def test_depth_order(self): self.assertGreater(transmission(.02,2),transmission(.02,10))
    def test_scattering(self): self.assertEqual(scattering(.3,.7,.02,0),.3)
    def test_airlight_limit(self): self.assertAlmostEqual(scattering(.3,.7,1,100),.7)
    def test_focus_plane(self): self.assertEqual(coc_mm(50,4,4,4),0)
    def test_aperture(self): self.assertGreater(coc_mm(50,2,4,8),coc_mm(50,8,4,8))
    def test_dof_exact(self):
        near,far=depth_of_field(50,4,4)
        self.assertAlmostEqual(coc_mm(50,4,4,near),.03)
        self.assertAlmostEqual(coc_mm(50,4,4,far),.03)
    def test_infinite_far(self): self.assertIsNone(depth_of_field(24,16,10)[1])
    def test_invalid_beta(self):
        for bad in [-1,float('nan'),float('inf'),True]:
            with self.subTest(bad=bad),self.assertRaises(ValueError): transmission(bad,1)
    def test_invalid_distance(self):
        with self.assertRaises(ValueError): coc_mm(50,2,.04,1)
    def test_graphic_bypass(self):
        p=plan(medium="graphic",environment="motivated_fog",readability_lock=True)
        self.assertFalse(p.visual_prompt or p.qa);self.assertIsNone(p.dof_m)
    def test_opt_out(self): self.assertFalse(plan(medium="optical",optical_intent=False).visual_prompt)
    def test_adaptation(self):
        p=plan(medium="optical",environment="clean_indoor",distances_m=(2,4,8),focus_m=4)
        self.assertFalse(p.qa);self.assertGreater(p.transmission[0],p.transmission[-1]);self.assertEqual(p.coc_mm[1],0)
    def test_fog_requires_motivation(self):
        self.assertIn("ATMOSPHERE_MOTIVATION_REQUIRED",plan(medium="optical",environment="motivated_fog").qa)
    def test_motivated_fog(self):
        self.assertNotIn("ATMOSPHERE_MOTIVATION_REQUIRED",plan(medium="optical",environment="motivated_fog",motivated_fog=True).qa)
    def test_deep_focus_valid(self):
        self.assertFalse(plan(medium="optical",focal_mm=20,aperture_f=16,focus_m=4,deep_focus_reason=True).qa)
    def test_deep_focus_needs_reason(self):
        self.assertIn("DEEP_FOCUS_REASON_REQUIRED",plan(medium="optical",focal_mm=20,aperture_f=16,focus_m=4).qa)
    def test_readability_lock(self):
        self.assertIn("LOCKED_CONTENT_REVIEW_REQUIRED",plan(medium="optical",readability_lock=True).qa)
    def test_reject_depth_order(self):
        with self.assertRaises(ValueError): plan(medium="optical",distances_m=(3,1))
    def test_no_gear_instruction(self):
        p=plan(medium="optical",environment="light_haze")
        self.assertFalse(any(x in p.visual_prompt.lower() for x in ("tripod","slider","rig-","camera","operator")))
if __name__=="__main__": unittest.main()
