import json
from pathlib import Path
m={"title":"The Last Signal — original technical fixture","mode":"DD-CINEMA","fps":24,"sample_rate":48000,"budget_ntd":0,"target_frames":1680,"narrative":"pure_dialogue","audio_route":"master","identities":{"ADA":{"variants":{"dry":"ADA_DRY","wet":"ADA_WET"},"voice":"ADA_V","rights":"original"}},"worlds":{"LAB":{"ref":"LAB_REF","rights":"original"},"RIDGE":{"ref":"RIDGE_REF","rights":"original"}},"voices":{"ADA_V":{"description":"fictional calm English voice, measured cadence","rights":"original"}},"shots":[]}
beats=[
("discover signal","wide observation","LAB","dry","idle","signal",None,"A signal is still alive."),
("locate source","close detail of the receiver","LAB","dry","signal","located",None,None),
("choose rescue","medium profile of Ada","LAB","dry","located","ready",None,"I will bring it home."),
("approach storm","wide lateral view of ridge","RIDGE","wet","ready","ascending",None,None),
("continue ascent","medium view moving uphill","RIDGE","wet","ascending","at_beacon","S04",None),
("inspect broken connector","high angle detail","RIDGE","wet","at_beacon","fault",None,"The line is broken."),
("restore connector","tight view of hands and connector","RIDGE","wet","fault","restored",None,None),
("receive reply","medium frontal view","RIDGE","wet","restored","reply",None,"We have a reply."),
("resolve signal","wide still view of light in sky","RIDGE","wet","reply","safe",None,None)]
for i,(fn,view,w,var,si,so,parent,line) in enumerate(beats):
 s={"id":f"S{i+1:02}","act":i//3+1,"frames":192 if i<8 else 144,"identity":"ADA","variant":var,"voice":"ADA_V","world":w,"refs":[m["identities"]["ADA"]["variants"][var],m["worlds"][w]["ref"]],"state_in":si,"state_out":so,"function":fn,"view":view,"chain_from":parent,"speech":[]}
 if line:s["speech"]=[{"kind":"dialogue","voice":"ADA_V","text":line,"start_frame":24,"end_frame":144}]
 m["shots"].append(s)
Path(__file__).with_name("fixture.json").write_text(json.dumps(m,indent=2)+"\n")
