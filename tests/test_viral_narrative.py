# SPDX-License-Identifier: Apache-2.0
"""Design contract / score / integration tests; no model or performance execution."""
from pathlib import Path
import hashlib
import json
import unittest

from engine.viral_score import evaluate
from engine.rights import classify_path, fail_closed_errors

ROOT = Path(__file__).resolve().parents[1]
BASE = "viral-narrative-engine/"


def read(path):
    return (ROOT/path).read_text(encoding="utf-8")


def data(path):
    return json.loads(read(path))


class ViralDesignContract(unittest.TestCase):
    def setUp(self):
        self.rubric = data(BASE + "viral-potential-score.json")
        self.ratings = {k: {"rating": 5, "reason": "synthetic design test only"} for k in self.rubric["weights"]}
        self.gates = {k: {"status": "PASS", "reason": "synthetic inputs only"} for k in self.rubric["hard_gates"]}

    def test_catalog_ids_and_guards(self):
        rec = data(BASE + "narrative-archetypes.json")["records"]
        self.assertEqual([x["id"] for x in rec], [f"VN{i:02}" for i in range(1, 11)])
        self.assertTrue(all(x["guard"] and x["example"] and x["design"] for x in rec))
        for name, prefix, n in [("hook-library", "HK", 8), ("contrast-matrix", "CT", 8), ("twist-library", "TW", 7)]:
            self.assertEqual([x["id"] for x in data(BASE + name + ".json")["records"]], [f"{prefix}{i:02}" for i in range(1, n + 1)])
        self.assertIn("不續寫未授權", rec[7]["guard"])
        self.assertIn("禁止冒充", rec[8]["guard"])
        self.assertIn("不把比喻冒充實證", rec[9]["guard"])

    def test_adaptive_timeline(self):
        p = data(BASE + "retention-patterns.json")
        self.assertTrue(p["adaptive"])
        self.assertEqual(p["stages"][0]["start"], 0)
        self.assertEqual(p["stages"][-1]["end"], 15)
        self.assertEqual([x["end"] for x in p["stages"][:-1]], [x["start"] for x in p["stages"][1:]])

    def test_score_all_tiers_and_weights(self):
        self.assertEqual(sum(self.rubric["weights"].values()), 100)
        for rating, score, tier in [(5,100,"PRIORITIZE"),(4,80,"RECOMMEND"),(3,60,"REDESIGN"),(2,40,"HOLD"),(0,0,"HOLD")]:
            for item in self.ratings.values(): item["rating"] = rating
            result = evaluate(self.ratings, self.gates)
            self.assertEqual((result["score"],result["decision"]), (score,tier))
            self.assertFalse(result["execution_authorized"])
        for item in self.ratings.values(): item["rating"] = 4
        self.ratings["hook"]["rating"] = 2
        self.assertEqual(evaluate(self.ratings, self.gates)["decision"], "REFINE")
        for item in self.ratings.values(): item["rating"] = 4
        self.ratings["hook"]["rating"] = 5
        self.ratings["emotion"]["rating"] = 5
        self.ratings["contrast"]["rating"] = 5
        self.ratings["shareability"]["rating"] = 5
        self.assertEqual(evaluate(self.ratings, self.gates)["score"], 91)

    def test_gate_overrides_100(self):
        for status in ("FAIL","UNKNOWN"):
            g = {**self.gates, "rights":{"status":status,"reason":"rights not established"}}
            r = evaluate(self.ratings,g)
            self.assertEqual(r["score"],100)
            self.assertEqual(r["decision"],"BLOCKED_OR_PROVISIONAL")
            self.assertFalse(r["execution_authorized"])
        self.gates["authenticity"] = {"status":"NOT_APPLICABLE","reason":"invalid bypass"}
        self.assertEqual(evaluate(self.ratings,self.gates)["decision"],"BLOCKED_OR_PROVISIONAL")

    def test_missing_and_invalid_inputs(self):
        del self.ratings["hook"]; del self.gates["camera_design"]
        r = evaluate(self.ratings,self.gates)
        self.assertIsNone(r["score"])
        self.assertEqual(r["decision"],"BLOCKED_OR_PROVISIONAL")
        for value in (-1,6,True,2.5):
            with self.assertRaises(ValueError):
                evaluate({**self.ratings,"hook":{"rating":value,"reason":"test"}}, self.gates)
        with self.assertRaises(ValueError):
            evaluate(self.ratings,{**self.gates,"rights":{"status":"FAIL","reason":""}})
        with self.assertRaises(ValueError):
            evaluate(self.ratings,{**self.gates,"rights":{"status":"GUESS","reason":"test"}})

    def test_director_scope(self):
        raw = read("raw/swift-hyena.txt")
        for marker in ("DIRECTOR ENGINE: 5.8","viral-engine.txt","HYBRID DEFAULT","SIGNATURE","DD-FAST","SINGLE ENGLISH VIDEO PROMPT","DURATION: 15 SECONDS","ASPECT RATIO: 9:16","MP-PROMPT DEFAULT","STY-20","MANDATORY CAMERA GATE","INVISIBLE CAMERA PROTOCOL","SOCIAL AUTO-PUBLISHING: DISABLED"):
            self.assertIn(marker,raw)
        self.assertNotIn("STY-21｜",raw)
        entry = read("raw/viral-engine.txt")
        for marker in ("PLAN_ONLY DEFAULT","NOT_RUN","Audio-First","NT$0","Module 18","FAIL/UNKNOWN","不新增第四段","VIRAL POTENTIAL SCORE"):
            self.assertIn(marker,entry)
        self.assertIn("viral-engine.txt",read("raw/topaz-bass.txt"))
        self.assertIn("viral-engine.txt",read("raw/README.md"))

    def test_concept_extension(self):
        import re
        raw = read("raw/viral-concept-engine.txt")
        ids = re.findall(r"^VC-([A-J][0-9]{2}) \|", raw, re.M)
        self.assertEqual(ids, [f"{family}{i:02}" for family in "ABCDEFGHIJ" for i in range(1, 11)])
        for path in ("raw/swift-hyena.txt", "raw/viral-engine.txt", "raw/topaz-bass.txt"):
            self.assertIn("viral-concept-engine.txt", read(path))
        for marker in ("PLAN_ONLY", "WITHHELD", "UNKNOWN", "NOT_MEASURED", "NOT_RUN", "Module 18", "Audio-First"):
            self.assertIn(marker, raw)
        rights = classify_path("raw/viral-concept-engine.txt")
        self.assertEqual(rights["license"], "CC-BY-4.0")
        self.assertEqual(fail_closed_errors(rights, label="raw/viral-concept-engine.txt"), [])

    def test_manifest_integrity_and_rights(self):
        m = data("raw/manifest.json")
        module = m["viral_narrative"]
        self.assertEqual(module["module_id"],"19")
        self.assertEqual(module["performance_validation"],"NOT_MEASURED")
        self.assertEqual(module["render_validation"],"NOT_RUN")
        self.assertFalse(module["execution_enabled"])
        self.assertEqual(module["verified_case_count"],0)
        self.assertIsNone(module["legacy_fallback"])
        for item in module["assets"]:
            b = (ROOT/item["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(b).hexdigest(),item["sha256"])
            self.assertEqual(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),item["git_blob_sha"])
            self.assertEqual(len(b),item["bytes"])
        for path in (BASE+"narrative-archetypes.json","raw/viral-engine.txt"):
            rights = classify_path(path)
            self.assertEqual(rights["license"],"CC-BY-4.0")
            self.assertEqual(fail_closed_errors(rights,label=path),[])
        doc = next(d for d in m["documents"] if d["id"]=="viral-engine")
        self.assertIsNone(doc["legacy_fallback"])
        self.assertEqual(doc["rights_status"],"project_owned")


if __name__ == "__main__":
    unittest.main()
