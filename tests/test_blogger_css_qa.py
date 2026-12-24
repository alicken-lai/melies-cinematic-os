# SPDX-License-Identifier: Apache-2.0
"""Blogger paste-ready static CSS entity-safety regressions; no browser or publish."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STYLE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.I | re.S)
CONTENT = re.compile(r"(?<![\w-])content\s*:", re.I)
NUMERIC_ENTITY = re.compile(r"&(?:amp;)*#(?:x[\da-f]+|\d+);?", re.I)

def css_entity_issues(fragment):
    """Conservative static gate: CSS only, don't unescape/alter article prose."""
    problems = []
    for style in STYLE.findall(fragment):
        # Comments are not executable CSS.
        style = re.sub(r"/\*.*?\*/", "", style, flags=re.S)
        if CONTENT.search(style):
            problems.append("CSS generated content declaration")
        if NUMERIC_ENTITY.search(style):
            problems.append("numeric entity inside CSS")
    return problems

class BloggerCSSQA(unittest.TestCase):
    def test_reference_template(self):
        template = (ROOT / "raw/blogger_example.txt").read_text(encoding="utf-8")
        self.assertEqual(css_entity_issues(template), [])
        self.assertIn("list-style-type:decimal", template)
        self.assertIn("display:list-item", template)
        self.assertIn('<ol class="mbl-flow">', template)

    def test_incident_and_variants(self):
        bad = [
            'li::after {content:"↓"}',
            'li::before {content:"□ "}',
            'li::before {content:"&#9633;"}',
            'li::after {content:"&amp;#8595;"}',
            r'li::after {content:"\2193"}',
            'li::after {content:"&#x2193;"}',
        ]
        for css in bad:
            with self.subTest(css=css):
                self.assertTrue(css_entity_issues(f"<style>{css}</style>"))

    def test_dom_entities_and_native_list_are_not_errors(self):
        fragment = '<style>#post ol {list-style-type:decimal;justify-content:center} #post ul {list-style-type:square}</style><article id="post"><ol><li>A</li></ol><ul><li>B &amp; C &#8595;</li></ul></article>'
        self.assertEqual(css_entity_issues(fragment), [])

    def test_contract_and_effect_index(self):
        engine = (ROOT / "raw/blogger-engine.txt").read_text(encoding="utf-8")
        index = (ROOT / "raw/blogger_visual_effects.txt").read_text(encoding="utf-8")
        self.assertIn("Mandatory CSS ENTITY-SAFETY QA", engine)
        self.assertIn("&#8595;", engine)
        self.assertIn("&#9633;", engine)
        self.assertIn("NOT_RUN", engine)
        self.assertIn("Blogger editor entity-safety", index)

if __name__ == "__main__":
    unittest.main()
