# SPDX-License-Identifier: Apache-2.0
import tempfile, unittest, wave, struct
from pathlib import Path
from engine import melogram as m

def brief(**kw):
    d=dict(purpose=m.PRODUCTION,language="en",style="acoustic folk",bpm=90,duration_s=30,
           lyrics="Original test placeholder",source_rights="original",artist_reference=None,budget_ntd=0)
    return dict(d,**kw)
def rec(**kw):
    d=dict(origin="licensed_provider",license_review="verified",evidence_sha256="a"*64,
           asset_sha256="b"*64,research_taint=False,commercial_allowed=True,approved=True,
           provider_region="non_CN",cost_ntd=0,rights_class="commercial_verified")
    return dict(d,**kw)
def research(**kw):
    return rec(**dict(dict(origin="groovamusic",research_taint=True,commercial_allowed=False,
                           rights_class="academic_only",provider_region="CN"),**kw))
class Tests(unittest.TestCase):
    def test_intent(self): self.assertEqual(m.intent(brief())["bpm"],90)
    def test_extra(self):
        with self.assertRaises(m.Blocked): m.intent(brief(extra=1))
    def test_cost(self):
        for x in [False,1,-1,"0"]:
            with self.subTest(x=x),self.assertRaises(m.Blocked): m.intent(brief(budget_ntd=x))
    def test_artist(self):
        with self.assertRaises(m.Blocked): m.intent(brief(artist_reference="named artist"))
    def test_composition(self):
        r=m.compose(brief()); self.assertEqual(r[-1]["end_sample"],1440000)
        self.assertTrue(all(a["end_sample"]==b["start_sample"] for a,b in zip(r,r[1:])))
    def test_score(self): self.assertIsNone(m.score(brief())["notation"])
    def test_format(self):
        with self.assertRaises(m.Blocked): m.score(brief(),"exe")
    def test_harmony(self): self.assertEqual(len(m.harmony("minor")["scale_degrees"]),7)
    def test_vocal(self): self.assertEqual(m.vocal(brief())["pronunciation_review"],"REQUIRED")
    def test_approved(self): self.assertEqual(m.rights(rec(),m.PRODUCTION,"production_review")["status"],"REVIEW_ELIGIBLE")
    def test_research(self): self.assertEqual(m.rights(research(),m.RESEARCH,"isolated_research")["destination"],"isolated_research")
    def test_research_block(self):
        for destination in ["production_review","EXOMEM","training","public","GALADÉA","improve_model"]:
            with self.subTest(destination=destination),self.assertRaises(m.Blocked): m.rights(research(),m.PRODUCTION,destination)
    def test_research_export(self):
        for destination in ["EXOMEM","training","public"]:
            with self.subTest(destination=destination),self.assertRaises(m.Blocked): m.rights(research(),m.RESEARCH,destination)
    def test_downgrade(self):
        with self.assertRaises(m.Blocked): m.rights(research(research_taint=False),m.PRODUCTION,"production_review")
    def test_tainted_other(self):
        with self.assertRaises(m.Blocked): m.rights(rec(research_taint=True),m.PRODUCTION,"production_review")
    def test_unknown(self):
        with self.assertRaises(m.Blocked): m.rights(rec(origin="unknown"),m.PRODUCTION,"production_review")
    def test_unverified(self):
        for kw in [dict(approved=False),dict(approved="true"),dict(license_review="pending"),dict(asset_sha256="x"),dict(cost_ntd=1),dict(provider_region="CN")]:
            with self.subTest(kw=kw),self.assertRaises(m.Blocked): m.rights(rec(**kw),m.PRODUCTION,"production_review")
    def test_no_model_execution(self): self.assertEqual(m.producer(brief(),rec(),"production_review")["execution"],"BLOCKED")
    def test_sync(self): self.assertEqual(m.sync(0,360)["end_sample"],720000)
    def test_fractional(self):
        with self.assertRaises(m.Blocked): m.sync(1,2,29)
    def test_acoustic(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"technical.wav"
            with wave.open(str(p),"wb") as w:
                w.setparams((2,2,48000,0,"NONE","not compressed"))
                # Synthetic non-musical impulse for technical QA only.
                w.writeframes(struct.pack("<hh",1000,-1000)+bytes(4*47999))
            a=m.acoustic(p,m.sha256(p))
            self.assertEqual(a["frames"],48000); self.assertEqual(m.qa(a,1)["technical"],"PASS")
            self.assertEqual(m.qa(a,1)["release"],"BLOCKED")
            with self.assertRaises(m.Blocked): m.acoustic(p,"0"*64)
    def test_qa_silence(self):
        a=dict(sample_rate=48000,channels=2,duration_s=1,clipped_samples=0,silence=True)
        self.assertEqual(m.qa(a,1)["failures"],["silence"])
if __name__=="__main__": unittest.main()
