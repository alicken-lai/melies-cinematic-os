# SPDX-License-Identifier: Apache-2.0
import copy, json, unittest, tempfile, subprocess, shutil
from pathlib import Path
from engine import cineguard as cg
from engine.plan import check_plan
from engine.render import render_plan

BASE=Path(__file__).parent/"fixtures"/"shot-plan.json"
def fixture():
    p=json.loads(BASE.read_text())
    p.update(budget_ntd=0,route="DD-FAST",audio_route="audio_first",authorized_audio_sha256="a"*64,voices={"N":{}})
    for i,s in enumerate(p["shots"]):
        state=dict(identity="original boat",wardrobe="none",props="glass moth",location="table",time="night")
        s.update(id=f"S{i}",state_in=state.copy(),state_out=state.copy())
    return p

class TestCineguard(unittest.TestCase):
    def expect(self,p,code):
        r=cg.inspect(p); self.assertEqual(r["status"],"BLOCKED")
        self.assertIn(code,[f["code"] for f in r["findings"]])
    def test_baseline(self):
        p=json.loads(BASE.read_text()); self.assertEqual(check_plan(p),[])
        self.assertIn("NO VIDEO WAS GENERATED",render_plan(p,{},target="google-flow"))
    def test_duplicates(self):
        for i in range(10):
            with self.subTest(i=i):
                p=fixture(); a,b=p["shots"][i%4:i%4+2]
                for k in ("action","framing","narrative_purpose"): b[k]=a[k]
                self.expect(p,"DUPLICATE")
    def test_speech(self):
        for i in range(10):
            with self.subTest(i=i):
                p=fixture(); s=p["shots"][-1]
                s["speech"]=[dict(text="word "*(10+i),voice="N",kind="narration",start_frame=0,end_frame=48)]
                self.expect(p,"SPEECH")
    def test_state(self):
        for i in range(20):
            with self.subTest(i=i):
                p=fixture(); k=sorted(cg.STATE)[i%5]; s=p["shots"][1+i//5]; s["state_in"][k]=f"drift-{i}"
                self.expect(p,"STATE_DRIFT")
    def test_camera(self):
        pairs=[("pan left","pan right"),("zoom in","zoom out"),("push in","pull out"),("tilt up","tilt down"),("crane up","crane down")]
        for i in range(10):
            with self.subTest(i=i):
                p=fixture(); s=p["shots"][2]; s["camera"]=" and ".join(pairs[i%5]); s["compatible_compound"]=bool(i//5)
                self.expect(p,"BASE_PLAN")
    def test_normal(self):
        for i in range(20):
            with self.subTest(i=i):
                p=fixture(); p["shots"][2]["state_in"]["location"]=f"stage-{i}"; p["shots"][2]["motivated_break"]="cut to established second stage"
                p["shots"][2]["state_out"]["location"]=f"stage-{i}"; p["shots"][3]["motivated_break"]="cut back to table"
                self.assertEqual(cg.inspect(p)["status"],"PASS_STATIC_ONLY")
    def test_caep(self):
        p=fixture(); p["shots"][1]["action"]="A tripod appears."
        self.expect(p,"CAEP_POSITIVE")
        p["shots"][1]["story_equipment_reason"]="The character deliberately handles a story-world tripod."
        self.assertEqual(cg.inspect(p)["status"],"PASS_STATIC_ONLY")
    def test_audio_lock_and_ref(self):
        p=fixture(); p.pop("authorized_audio_sha256"); self.expect(p,"AUDIO_LOCK")
        p=fixture(); p["reference_lock"]={"supplied":True}; self.expect(p,"REFERENCE_UNRESOLVED")
    def test_measured_speech(self):
        p=fixture(); p["shots"][-1]["speech"]=[dict(text="Go.",voice="N",kind="narration",start_frame=0,end_frame=24,measured_samples=49000)]
        self.expect(p,"SPEECH")
    def test_repeat_lock(self):
        p=fixture(); a,b=p["shots"][:2]
        for k in ("action","framing","narrative_purpose"): b[k]=a[k]
        b["motivated_repeat"]="matching motif"
        self.assertEqual(cg.inspect(p)["status"],"PASS_STATIC_ONLY")
    def test_compile(self):
        p=fixture(); before=copy.deepcopy(p)
        r=cg.compile_candidate(p); self.assertEqual(r["native_submission"],"BLOCKED")
        self.assertIn("ICP",r["prompt"]); self.assertEqual(p,before)
        self.assertEqual(cg.compile_candidate(p,"unknown")["status"],"BLOCKED")
    def test_ledger(self):
        p=fixture(); p["shots"][3]["chain_from"]="S2"; q=copy.deepcopy(p)
        q["shots"][2]["light"]="different light"
        self.assertEqual(cg.ledger(p,q)["shots"],{"S0":"KEEP","S1":"CHECK","S2":"REGENERATE","S3":"REGENERATE","S4":"CHECK"})
    def test_global_change(self):
        p=fixture(); q=copy.deepcopy(p); q["authorized_audio_sha256"]="b"*64
        self.assertEqual(set(cg.ledger(p,q)["shots"].values()),{"REGENERATE"})
    def test_adapter_reuse(self):
        p=fixture(); s=p["shots"][1]; s["motion"]={"trajectory":{"kind":"hold","direction":"none"},"orientation":"fixed","velocity":{"curve":"linear","pace":"slow"},"target_lock":"none","reference_frame":"world","optical_behavior":"unchanged","stability":"S0","transition":"hold"}
        s["optigram"]={"medium":"optical","focal_mm":50,"focus_m":2,"distances_m":[1,2,5]}
        self.assertIn("S1",cg.compile_candidate(p)["motion_fragments"])
        s["motion"]["stability"]="S3"; self.expect(p,"MOTION")
    def test_qa_missing(self):
        self.assertEqual(cg.render_qa(None,15000)["status"],"NOT_RUN")
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"local tools absent")
    def test_qa_render(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"fixture.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=black:s=64x64:r=24:d=1","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t","1","-c:v","libx264","-c:a","aac",str(path)],check=True)
            self.assertEqual(cg.render_qa(path,1000)["status"],"PASS_STATIC_ONLY")
            self.assertEqual(cg.render_qa(path,15000)["status"],"FAIL")

if __name__=="__main__": unittest.main()
