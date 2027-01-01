# SPDX-License-Identifier: Apache-2.0
import copy, unittest
from previs import *
class TestPrevis(unittest.TestCase):
    def setUp(self): self.p=fixture()
    def test_clock(self):
        self.assertEqual(timeline(self.p)[-1][1],720)
        self.assertEqual(compile_plan(self.p)["shots"][-1]["sample_out_exclusive"],1440000)
    def test_baseline(self): self.assertEqual(set(gate(baseline(self.p))["issues"]),{"REPEATED_PURPOSE","STATE_DRIFT"})
    def test_valid(self): self.assertEqual(gate(self.p)["status"],"PASS_STATIC_ONLY")
    def test_provider_blocked(self): self.assertEqual(compile_plan(self.p)["provider_submission"],"BLOCKED")
    def test_no_prompt_on_failure(self): self.assertNotIn("prompt",compile_plan(baseline(self.p)))
    def test_budget(self):
        self.p["budget_ntd"]=1;self.assertIn("ROUTE_OR_BUDGET",gate(self.p)["issues"])
    def test_lock(self):
        self.p["audio_route"]="audio_first";self.assertIn("AUDIO_LOCK",gate(self.p)["issues"])
    def test_silence(self):
        self.p["audio_events"]=[{}];self.assertIn("SILENCE",gate(self.p)["issues"])
    def test_100_iterations(self):
        original=digest(self.p)
        for i in range(100):
            q,d=iterate(self.p,0,{"lens":33+i/10});self.assertEqual(d,["S01"]);self.assertEqual(gate(q)["issues"],[])
        self.assertEqual(digest(self.p),original)
    def test_invalid_edit(self):
        with self.assertRaises(ValueError):iterate(self.p,0,{"lens":0})
    def test_camera_sample(self):
        s=self.p["shots"][0];self.assertEqual(sample(s,0)[0],s["eye0"]);self.assertEqual(sample(s,1)[0],s["eye1"])
    def test_rig(self):
        self.p["shots"][0]["stability"]="S5";self.assertIn("RIG_STABILITY",gate(self.p)["issues"])
    def test_duplicate(self):
        self.p["shots"][1]["id"]="S01";self.assertIn("DUPLICATE_ID",gate(self.p)["issues"])
    def test_rights(self):
        self.p["rights_original"]=False;self.assertIn("STAGE_RIGHTS",gate(self.p)["issues"])
    def test_caep(self):
        prompt=compile_plan(self.p)["prompt"];self.assertEqual(prompt.count(CAEP),1);self.assertNotIn("RIG-24",prompt)
    def test_malformed(self):self.assertEqual(gate({})["status"],"BLOCKED")
if __name__=="__main__":unittest.main()
