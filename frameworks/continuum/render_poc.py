"""Offline synthetic geometry + local Flite test speech + nonmusical noise bed."""
import sys,json,subprocess,wave,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from engine.continuum import *
W,H=640,360
FONT=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",18)
BIG=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",24)
def run(args): subprocess.run(["ffmpeg","-y","-v","error","-threads","2",*map(str,args)],check=True)
def frame(s,i,k,rev):
    u=k/max(1,s["frames"]-1); lab=s["world"]=="LAB"
    im=Image.new("RGB",(W,H),(18,29,42) if lab else (19,40,48));d=ImageDraw.Draw(im)
    if lab:
        for x in range(0,W,80):d.line((x,0,x,300),fill=(33,56,74),width=2)
        d.rectangle((410,80,575,262),fill=(35,57,70),outline=(91,146,155),width=2)
        d.rectangle((430,106,552,152),fill=(7,20,28))
        d.line([(435+j*5,130+int(13*np.sin(j*.8+u*5))) for j in range(23)],fill=(106,220,179),width=2)
    else:
        d.polygon([(0,310),(110,164),(180,220),(350,80),(560,290),(640,250),(640,360),(0,360)],fill=(44,78,83))
        d.line((480,240,480,100),fill=(183,184,150),width=4)
        d.ellipse((466,86,494,114),fill=(155,226,190) if i>=6 else (92,112,108))
    loc=[(155,195),(360,215),(208,164),(95,244),(270,200),(410,206),(450,190),(270,180),(180,238)][i]
    x=int(loc[0]+(u*100 if i in (3,4) else 0));y=loc[1]
    if rev and i==3: x+=12
    scale=[1,.7,1.4,.6,.7,1.1,1.1,1.3,.35][i];r=int(17*scale)
    d.ellipse((x-r,y-r*3,x+r,y-r),fill=(229,191,141),outline=(255,225,194))
    d.polygon([(x-r*2,y),(x+r*2,y),(x+r*2,y+r*3),(x-r*2,y+r*3)],fill=(47,151,174) if lab else (72,115,149))
    d.ellipse((x+2,y-r*2-2,x+6,y-r*2+2),fill=(9,30,40))
    d.rectangle((0,0,W,44),fill=(8,15,23));d.text((14,8),"THE LAST SIGNAL  /  TECHNICAL PREVIS",font=FONT,fill=(219,232,235))
    d.rectangle((0,300,W,H),fill=(8,15,23));d.text((14,306),s["id"]+"  "+s["function"],font=BIG,fill=(235,236,229))
    d.text((14,335),s["world"]+"  |  "+s["variant"]+"  |  "+s["state_in"]+" → "+s["state_out"],font=FONT,fill=(157,185,198))
    return im
def render_shot(s,i,work,rev=False):
    out=work/(s["id"]+".mp4")
    tail=work/(s["id"]+".png")
    inherited=Image.open(work/(s["chain_from"]+".png")).convert("RGB") if s.get("chain_from") else None
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate","24","-i","-","-an","-c:v","libx264","-threads","2","-preset","ultrafast","-crf","18","-pix_fmt","yuv420p",str(out)],stdin=subprocess.PIPE)
    for k in range(s["frames"]):
        im=frame(s,i,k,rev)
        if inherited is not None and k==0: im=inherited
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():raise RuntimeError("encode")
    actual_tail(out,tail)
def acts(m,work,dirty):
    for a in dirty:
        concat([work/(s["id"]+".mp4") for s in m["shots"] if s["act"]==a],work/f"act{a}.mp4")
def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument("out",type=Path);args=ap.parse_args()
    work=args.out.resolve();work.mkdir(parents=True,exist_ok=True)
    m=json.loads(Path(__file__).with_name("fixture.json").read_text())
    t=compile_manifest(m)
    for i,s in enumerate(m["shots"]):render_shot(s,i,work)
    acts(m,work,[1,2,3])
    paths=[work/(s["id"]+".mp4") for s in m["shots"]]+[work/f"act{i}.mp4" for i in (1,2,3)]
    before={p.name:digest(p) for p in paths}
    dirty=repair_plan(m,["S04"])
    for i,s in enumerate(m["shots"]):
        if s["id"] in dirty["shots"]:render_shot(s,i,work,True)
    acts(m,work,dirty["acts"])
    after={p.name:digest(p) for p in paths}
    changed=[p for p in before if before[p]!=after[p]]
    assert set(changed)=={"S04.mp4","S05.mp4","act2.mp4"},changed
    concat([work/f"act{i}.mp4" for i in (1,2,3)],work/"video.mp4")
    n=m["target_frames"]*SR//FPS
    rng=np.random.default_rng(30);bed=rng.normal(0,.024,n); gain=np.ones(n);speech=np.zeros(n);measured=[]
    for j,s in enumerate(m["shots"]):
        for d in s["speech"]:
            p=work/(s["id"]+"_speech.wav")
            run(["-f","lavfi","-i",f"flite=text='{d['text']}':voice=slt","-ar",SR,"-ac","1","-c:a","pcm_s16le",p])
            with wave.open(str(p),"rb") as f: a=np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").astype(float)/32768
            d["measured_samples"]=len(a);pos=t[j]["start_sample"]+d["start_frame"]*SR//FPS
            speech[pos:pos+len(a)]+=a*.8
            lo=max(0,pos-SR//5);hi=min(n,pos+len(a)+SR//5);gain[lo:hi]=.25
            measured.append({"id":s["id"],"text":d["text"],"samples":len(a),"duration_sec":len(a)/SR,"slot_samples":(d["end_frame"]-d["start_frame"])*SR//FPS})
    t=compile_manifest(m)
    # Smooth gain edges; nonmusical test noise, no composed score.
    for k in np.flatnonzero(np.diff(gain)):
        lo=max(0,k-2400);hi=min(n,k+2400);gain[lo:hi]=np.linspace(gain[lo],gain[hi-1],hi-lo)
    mixed=np.clip(bed*gain+speech,-.95,.95)
    with wave.open(str(work/"master.wav"),"wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mixed*32767).astype("<i2").tobytes())
    master=work/"CONTINUUM_v0.1_70s_Technical_Previs.mp4"
    run(["-i",work/"video.mp4","-i",work/"master.wav","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",master])
    p=probe(master);v=next(x for x in p["streams"] if x["codec_type"]=="video");a=next(x for x in p["streams"] if x["codec_type"]=="audio")
    assert int(v["nb_read_frames"])==1680 and abs(float(v["duration"])-70)<.001 and abs(float(a["duration"])-70)<.03
    first=work/"S05_first.png";run(["-i",work/"S05.mp4","-frames:v","1",first])
    err=float(np.abs(np.asarray(Image.open(first),dtype=float)-np.asarray(Image.open(work/"S04.png"),dtype=float)).mean())
    assert err<5,err
    evidence={"seconds":float(v["duration"]),"frames":int(v["nb_read_frames"]),"fps":v["r_frame_rate"],"dimensions":[v["width"],v["height"]],"audio_seconds":float(a["duration"]),"sample_rate":a["sample_rate"],"pcm_samples":n,"repair_plan":dirty,"changed_hashes":changed,"before":before,"after":after,"tail_mean_abs_pixel_error":err,"measured_speech":measured,"speech_listening_qa":"NOT_RUN","duck_gain_active":.25,"duck_gain_idle":1,"score":"none; nonmusical seeded noise test","model_render":"NOT_RUN","master_sha256":digest(master)}
    (work/"evidence.json").write_text(json.dumps(evidence,indent=2));(work/"compiled.json").write_text(json.dumps(t,indent=2));print(json.dumps(evidence,indent=2))
if __name__=="__main__":main()
