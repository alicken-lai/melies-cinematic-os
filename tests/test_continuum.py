import copy,json,unittest
from pathlib import Path
from engine.continuum import *
FIX=Path(__file__).resolve().parents[1]/"frameworks/continuum/fixture.json"
class Continuum(unittest.TestCase):
 def setUp(self): self.m=json.loads(FIX.read_text())
 def rejects(self,fn):
  fn(self.m)
  with self.assertRaises(ValueError): compile_manifest(self.m)
 def test_clock(self):
  t=compile_manifest(self.m);self.assertEqual((len(t),t[-1]["end_frame"],t[-1]["end_sample"]),(9,1680,3360000))
 def test_route(self): self.assertEqual([route(),route("DD-STUDIO"),route("DD-CINEMA")],["DD-FAST","DD-STUDIO","DD-CINEMA"])
 def test_no_implicit(self): self.rejects(lambda m:m.update(mode="DD-FAST"))
 def test_rights(self): self.rejects(lambda m:m["worlds"]["LAB"].update(rights="unknown"))
 def test_voice(self): self.rejects(lambda m:m["shots"][0].update(voice="other"))
 def test_variant(self): self.rejects(lambda m:m["shots"][0].update(variant="wet"))
 def test_refs(self): self.rejects(lambda m:m["shots"][0]["refs"].append("OLD"))
 def test_duplicate(self): self.rejects(lambda m:m["shots"][1].update(function=m["shots"][0]["function"],view=m["shots"][0]["view"]))
 def test_state(self): self.rejects(lambda m:m["shots"][1].update(state_in="unknown"))
 def test_chain(self): self.rejects(lambda m:m["shots"][4].update(chain_from="S01"))
 def test_repair(self): self.assertEqual(repair_plan(self.m,["S04"]),{"shots":["S04","S05"],"acts":[2],"master":True})
 def test_local(self): self.assertEqual(repair_plan(self.m,["S06"])["shots"],["S06"])
 def test_overflow(self): self.rejects(lambda m:m["shots"][0]["speech"][0].update(end_frame=192))
 def test_long_line(self): self.rejects(lambda m:m["shots"][0]["speech"][0].update(text="word "*100))
 def test_actual_overflow(self): self.rejects(lambda m:m["shots"][0]["speech"][0].update(measured_samples=999999))
 def test_homograph(self): self.rejects(lambda m:m["shots"][0]["speech"][0].update(text="降"))
 def test_narration(self): self.rejects(lambda m:m["shots"][0]["speech"][0].update(kind="narration"))
 def test_silence(self): self.rejects(lambda m:m.update(narrative="silent"))
 def test_audio_first(self): self.rejects(lambda m:m.update(audio_route="audio_first"))
 def test_budget(self): self.rejects(lambda m:m.update(budget_ntd=1))
 def test_caep(self): self.assertTrue(all(x["prompt"].endswith(CAEP) and x["prompt"].count(CAEP)==1 for x in compile_manifest(self.m)))
 def test_equipment(self): self.rejects(lambda m:m["shots"][0].update(view="tripod view"))
 def test_windows(self): self.assertEqual(len(speech_windows(compile_manifest(self.m))),4)
 def test_wrong_duration(self): self.rejects(lambda m:m.update(target_frames=1700))
if __name__=="__main__":unittest.main()
