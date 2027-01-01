# SPDX-License-Identifier: Apache-2.0
"""PREVISGRAM v0.1: opt-in local previs, never submits to a provider."""
import argparse, copy, hashlib, json, math, pathlib, time
FPS=24
SR=48000
MODULES=("BLOCKING","CAMERA","STAGE","LIGHT","ANIMATIC","TIMELINE","ITERATE","COMPILER","GATE")
CAEP="Only the intended story world is visible; exclude filming apparatus, operators, tracks, stands and their shadows or reflections."
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,allow_nan=False).encode()).hexdigest()
def timeline(p):
    cur=0; result=[]
    for s in p["shots"]:
        n=s["frames"]
        if type(n) is not int or n<=0: raise ValueError("invalid frames")
        result.append((cur,cur+n)); cur+=n
    return result
def gate(p):
    issues=[]
    try:
        if p["route"]!="PREVIS" or p["budget_ntd"]!=0: issues.append("ROUTE_OR_BUDGET")
        if p["fps"]!=FPS or p["sample_rate"]!=SR: issues.append("CLOCK")
        if p["audio_route"] not in ("silent","audio_first"): issues.append("AUDIO_ROUTE")
        if p["audio_route"]=="audio_first":
            a=p.get("authorized_audio_sha256","")
            if len(a)!=64 or any(c not in "0123456789abcdef" for c in a): issues.append("AUDIO_LOCK")
        if p.get("audio_route")=="silent" and p.get("audio_events"): issues.append("SILENCE")
        tl=timeline(p)
        if len(tl)!=9 or tl[-1][1]!=720: issues.append("FIXTURE_LENGTH")
        if p["stage"]!="ORBITAL_LAMP" or not p.get("rights_original"): issues.append("STAGE_RIGHTS")
        seen=set(); prev=None
        for s in p["shots"]:
            if s["id"] in seen: issues.append("DUPLICATE_ID")
            seen.add(s["id"])
            if s["rig"]!="RIG-24" or s["stability"]!="S0" or not s["stability_cue"]: issues.append("RIG_STABILITY")
            if s["curve"] not in ("linear","ease_in_out"): issues.append("CURVE")
            if not 18<=s["lens"]<=100 or not 0<s["focus_m"]<=30: issues.append("OPTICS")
            for k in ("eye0","eye1","target","position0","position1","light"):
                v=s[k]
                if len(v)!=3 or not all(type(x) in (int,float) and math.isfinite(x) for x in v): issues.append("VECTOR")
            if min(math.dist(s[k],s["target"]) for k in ("eye0","eye1"))<.25: issues.append("CAMERA_COLLISION")
            if not s["action"] or not s["purpose"]: issues.append("INTENT")
            if prev:
                if s["position0"]!=prev["position1"]: issues.append("STATE_DRIFT")
                if s["purpose"]==prev["purpose"] and not s.get("motivated_repeat"): issues.append("REPEATED_PURPOSE")
            prev=s
    except (KeyError,TypeError,ValueError,IndexError,AttributeError): issues.append("MALFORMED")
    return {"status":"BLOCKED" if issues else "PASS_STATIC_ONLY","issues":issues,"provider_submission":"BLOCKED","provider_capability":"UNKNOWN"}
def compile_plan(p):
    g=gate(p)
    if g["issues"]: return g
    out=[]
    for s,(a,b) in zip(p["shots"],timeline(p)):
        out.append({"id":s["id"],"frame_in":a,"frame_out_exclusive":b,"sample_in":a*2000,"sample_out_exclusive":b*2000,"prompt":f"{a/FPS:.2f}-{b/FPS:.2f}s: {s['action']}. {s['visible']}. {s['focus_note']}. {s['light_note']}."})
    return {**g,"plan_sha256":digest(p),"shots":out,"prompt":"30-second original product study, hard cuts. "+ " ".join(x["prompt"] for x in out)+" "+("No sound." if p["audio_route"]=="silent" else "Preserve authorized master audio.")+" "+CAEP}
def iterate(p,shot,patch):
    q=copy.deepcopy(p); q["shots"][shot].update(patch)
    if gate(q)["issues"]: raise ValueError(gate(q)["issues"])
    dirty=[s["id"] for a,s in zip(p["shots"],q["shots"]) if digest(a)!=digest(s)]
    return q,dirty
def sample(s,u):
    t=u*u*(3-2*u) if s["curve"]=="ease_in_out" else u
    lerp=lambda a,b:[x+(y-x)*t for x,y in zip(a,b)]
    return lerp(s["eye0"],s["eye1"]),lerp(s["position0"],s["position1"])
def fixture():
    # Original fictional desk lamp, no external asset or style ID.
    rows=[
      (72,"orient","A lamp stands on a plinth","Wide view establishes the objects", [5,-7,4],[4,-6,3.6],[0,0,1],32),
      (72,"detail","The brass-colored stem becomes clear","A low close viewpoint approaches the stem",[1,-3,1.5],[.8,-2.3,1.4],[0,0,1.35],65),
      (72,"reveal","The shade and its edge are revealed","The viewpoint rises to reveal the shade",[3,-4,1.1],[3,-4,3.3],[0,0,2],43),
      (72,"profile","The profile separates from the backdrop","A smooth lateral glide reveals depth",[-4,-6,3.1],[4,-6,3.1],[0,0,1.4],36),
      (72,"move","The lamp slides gently to its marked position","A stable medium view follows the change",[4,-6,3],[4,-6,3],[0,0,1.2],40),
      (96,"light","The shade illumination becomes warm","A close view holds on the lit shade",[2,-4,2.6],[2,-4,2.6],[.55,0,2.2],50),
      (96,"context","The warm shade and neighboring book share the frame","An elevated view reveals the relationship",[3,-6,6],[2,-5,5.5],[.1,0,.9],30),
      (96,"hero","The complete lamp stands in its final position","A gentle approach isolates the silhouette",[-4,-7,3.2],[-3,-6,3],[.55,0,1.4],39),
      (72,"resolve","The completed arrangement holds","A still balanced wide view rests on the final arrangement",[5,-7,4],[5,-7,4],[.25,0,1.3],34)]
    shots=[]; pos=[0,0,0]
    for i,(n,purpose,action,visible,e0,e1,target,lens) in enumerate(rows):
        end=[.55,0,0] if i==4 else pos[:]
        shots.append(dict(id=f"S{i+1:02}",frames=n,purpose=purpose,action=action,visible=visible,eye0=e0,eye1=e1,target=target,lens=lens,focus_m=round(math.dist(e0,target),2),focus_note="Keep the stated subject readable",position0=pos[:],position1=end[:],curve="ease_in_out",rig="RIG-24",stability="S0",stability_cue="Stable horizon without residual shake",light=[.7,-.5,1],light_note="Directional illumination reveals shape",lit=i>=5))
        pos=end
    return dict(route="PREVIS",budget_ntd=0,fps=24,sample_rate=48000,audio_route="silent",stage="ORBITAL_LAMP",rights_original=True,shots=shots)
def baseline(p):
    q=copy.deepcopy(p)
    # Controlled defects, not a comparison to any actual generative model.
    q["shots"][3]["purpose"]=q["shots"][2]["purpose"]
    for k in ("eye0","eye1","target","lens","visible"): q["shots"][3][k]=q["shots"][2][k]
    q["shots"][5]["position0"]=[0,0,0]
    return q
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("output"); args=a.parse_args()
    out=pathlib.Path(args.output);out.mkdir(exist_ok=True,parents=True)
    p=fixture(); b=baseline(p)
    for name,data in [("A_baseline",b),("B_revised",p),("candidate",compile_plan(p))]:
        (out/(name+".json")).write_text(json.dumps(data,indent=2))
