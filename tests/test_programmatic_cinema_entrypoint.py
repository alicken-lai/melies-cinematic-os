# SPDX-License-Identifier: Apache-2.0
"""Static activation contract checks, not execution/routing benchmarks."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = "raw/programmatic-cinema-entrypoint.txt"

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

class ProgrammaticExplainerEntrypoint(unittest.TestCase):
    def test_retrieval(self):
        entry = read(ENTRY)
        for path in ("raw/topaz-bass.txt", "raw/swift-hyena.txt", "raw/programmatic-cinema-engine.txt", "adapters/programmatic-cinema/capabilities.json", "raw/scientific-engineering-cinema-engine.txt"):
            self.assertIn("/" + path, entry)
            self.assertTrue((ROOT/path).exists())
        self.assertIn("read actual full text", entry)
        self.assertIn("unless explicitly disabled", entry)
        self.assertIn("provisional", entry)

    def test_routes(self):
        entry = read(ENTRY)
        for marker in ("DEFAULT MP-CODE PLAN", "MP-PROMPT", "MP-HYBRID PLAN", "STATIC_FIGURE PLAN", "MP-LOCAL PLAN", "EXPLICIT_DISABLE"):
            self.assertIn(marker, entry)
        self.assertIn("單一英文影片 Prompt", entry)
        self.assertIn("不附時間軸", entry)
        self.assertIn("不輸出未要求的實作程式原始碼", entry)

    def test_governance(self):
        entry = read(ENTRY)
        for marker in ("NT$0", "PLAN_ONLY DEFAULT", "No third-party installation", "actual rendering", "Separate explicit approval", "Silence", "SCIENTIFIC_VALIDATION NOT_RUN"):
            self.assertIn(marker, entry)
        self.assertIn("Do not compose music via code", entry)

    def test_existing_director_unchanged_contract(self):
        director = read("raw/swift-hyena.txt")
        for marker in ("DIRECTOR ENGINE: 5.6", "MP-PROMPT DEFAULT", "SINGLE ENGLISH VIDEO PROMPT", "DURATION: 15 SECONDS", "ASPECT RATIO: 9:16", "STY-20", "MODULE 16"):
            self.assertIn(marker, director)
        self.assertNotIn("STY-21｜", director)

    def test_index_and_integrity(self):
        m = json.loads(read("raw/manifest.json"))
        self.assertIn("programmatic-cinema-entrypoint.txt", read("raw/topaz-bass.txt"))
        self.assertIn("programmatic-cinema-entrypoint.txt", read("raw/README.md"))
        doc = [x for x in m["documents"] if x["id"] == "programmatic-cinema-entrypoint"]
        self.assertEqual(len(doc), 1)
        self.assertIsNone(doc[0]["legacy_fallback"])
        reg = m["programmatic_cinema_entrypoint"]
        self.assertEqual(reg["default_route"], "MP-CODE_PLAN")
        self.assertFalse(reg["execution_enabled"])
        self.assertEqual(reg["render_validation"], "NOT_RUN")
        self.assertEqual(reg["scientific_validation"], "NOT_RUN")
        spec = reg["default_video_plan"]
        self.assertEqual(spec["duration_seconds"] * spec["fps"], spec["duration_frames"])
        self.assertEqual(spec["audio"], "SILENCE")
        for item in reg["assets"]:
            b = (ROOT/item["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(b).hexdigest(), item["sha256"])
            self.assertEqual(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(), item["git_blob_sha"])
            self.assertEqual(len(b), item["bytes"])

if __name__ == "__main__":
    unittest.main()
