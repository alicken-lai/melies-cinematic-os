# SPDX-License-Identifier: Apache-2.0
"""CINEGUARD v0.1: opt-in editorial guard, no generation/network."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from engine import continuum, motiongram, optigram
from engine.plan import check_plan
from engine.render import render_plan

STATE = {"identity", "wardrobe", "props", "location", "time"}
GEAR = re.compile(r"\b(?:tripod|slider|gimbal|camera operator|filming rig|camera|dolly|crane|drone)\b", re.I)
ROUTES = {"DD-FAST", "DD-STUDIO", "DD-CINEMA"}
def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, allow_nan=False)
def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()
def normalized(x):
    return " ".join(re.findall(r"\w+", x.casefold()))

def inspect(plan):
    findings=[]
    def add(code, shot=None, level="BLOCK", detail=""):
        findings.append(dict(code=code, shot=shot, level=level, detail=detail))
    try:
        for error in check_plan(plan):
            add("BASE_PLAN", detail=error)
        route=plan.get("route","DD-FAST")
        if route not in ROUTES: add("ROUTE")
        if plan.get("budget_ntd") != 0: add("BUDGET")
        if plan.get("audio_route") not in {"audio_first","master","native","silent"}: add("AUDIO_ROUTE")
        if plan.get("audio_route")=="audio_first" and not re.fullmatch(r"[a-f0-9]{64}",str(plan.get("authorized_audio_sha256",""))): add("AUDIO_LOCK")
        shots=plan["shots"]
        seen=set(); last=None
        for s in shots:
            ident=s["id"]
            if not isinstance(ident,str) or not ident.strip() or ident in seen: add("SHOT_ID",ident)
            if s.get("chain_from") and (last is None or s["chain_from"] != last["id"]): add("CHAIN",ident)
            seen.add(ident)
            for field in ("state_in","state_out"):
                state=s[field]
                if not isinstance(state,dict) or not STATE <= state.keys() or any(not state[k] for k in STATE): add("STATE_MISSING",ident,detail=field)
            if last:
                if s["state_in"]!=last["state_out"] and not (isinstance(s.get("motivated_break"),str) and s["motivated_break"].strip()): add("STATE_DRIFT",ident)
                if all(normalized(s[k])==normalized(last[k]) for k in ("action","framing","narrative_purpose")) and not (s.get("motivated_repeat") or s.get("locked")): add("DUPLICATE",ident)
            if GEAR.search(s["action"]) or GEAR.search(s["framing"]):
                if not s.get("story_equipment_reason"): add("CAEP_POSITIVE",ident)
            # Existing motion/optics implementations remain canonical.
            if "motion" in s:
                try: motiongram.validate(s["motion"],rig=s["optics"]["support_rig"],medium=s["optics"]["mode"])
                except (ValueError,KeyError,TypeError) as e: add("MOTION",ident,detail=str(e))
            if "optigram" in s:
                try:
                    optical=optigram.plan(**s["optigram"])
                    for q in optical.qa: add(q,ident,"REVIEW")
                except (ValueError,KeyError,TypeError) as e: add("OPTIGRAM",ident,detail=str(e))
            # Measured or estimated speech windows on locked editorial timebase.
            fps=plan["fps_requested"]; ms=s["end_ms"]-s["start_ms"]
            if not isinstance(fps,int) or isinstance(fps,bool) or fps<=0 or ms*fps%1000: add("SPEECH_TIMEBASE",ident)
            else:
                try:
                    events=continuum.dialogue({"frames":ms*fps//1000,"speech":s.get("speech",[])},plan.get("voices",{}),fps)
                    if events and plan.get("audio_route")=="silent": add("SILENCE_CONFLICT",ident)
                    if events: add("LISTEN_REQUIRED",ident,"REVIEW")
                except (ValueError,KeyError,TypeError) as e: add("SPEECH",ident,detail=str(e))
            # Heuristic advisory, not a hard limit or vendor claim.
            actions=s.get("action_count",1); changes=s.get("scene_changes",0)
            if type(actions) is not int or type(changes) is not int or actions<1 or changes<0: add("COMPLEXITY_INPUT",ident)
            elif (actions+changes+len(s.get("speech",[]))+(1 if s.get("compatible_compound") else 0))*1000/max(ms,1)>1: add("COMPLEXITY_REVIEW",ident,"REVIEW","density heuristic; preserve motivated compound motion")
            last=s
        ref=plan.get("reference_lock",{})
        if ref.get("supplied") and not ref.get("reference_id"): add("REFERENCE_UNRESOLVED",level="BLOCK")
        if ref.get("supplied"): add("REFERENCE_VISUAL_REVIEW",level="REVIEW")
        if route=="DD-CINEMA" and "continuum_manifest" in plan:
            try: continuum.compile_manifest(plan["continuum_manifest"])
            except (ValueError,KeyError,TypeError) as e: add("CONTINUUM",detail=str(e))
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,ZeroDivisionError) as e:
        add("MALFORMED",detail=str(e))
    return {"status":"BLOCKED" if any(f["level"]=="BLOCK" for f in findings) else "PASS_STATIC_ONLY",
            "findings":findings,"review":"SAME_AGENT_STATIC_ONLY","native_generation":"NOT_RUN"}

def compile_candidate(plan, target="google-flow"):
    gate=inspect(plan)
    if gate["status"]=="BLOCKED": return gate
    if target not in {"google-flow","model-agnostic"}: return {**gate,"status":"BLOCKED","findings":gate["findings"]+[{"code":"UNKNOWN_TARGET","level":"BLOCK"}]}
    caps={"status":"capability_unverified","supported_duration":"unknown"}
    prompt=render_plan(plan,caps,target=target)
    # Editorial speech stays a separate manifest; no guarantee of native audio.
    return {**gate,"target":target,"capability":"UNKNOWN","native_submission":"BLOCKED","prompt":prompt,
            "motion_fragments":{s["id"]:motiongram.compile_motion(s["motion"],rig=s["optics"]["support_rig"],medium=s["optics"]["mode"]) for s in plan["shots"] if "motion" in s},
            "speech_manifest":[{"shot":s["id"],"events":s.get("speech",[])} for s in plan["shots"]]}

def ledger(previous,current):
    """Hash full shot payload + global locks; invalidate tail dependency, review neighbors."""
    for p in (previous,current):
        ids=[s["id"] for s in p["shots"]]
        if len(ids)!=len(set(ids)) or inspect(p)["status"]=="BLOCKED": raise ValueError("invalid ledger plan")
    old={s["id"]:s for s in previous["shots"]}; new={s["id"]:s for s in current["shots"]}
    global_change=sha({k:v for k,v in previous.items() if k!="shots"})!=sha({k:v for k,v in current.items() if k!="shots"})
    out={}
    for key,s in new.items():
        out[key]="GENERATE" if key not in old else "REGENERATE" if global_change or sha(s)!=sha(old[key]) or out.get(s.get("chain_from")) in {"GENERATE","REGENERATE"} else "KEEP"
    keys=list(new)
    for i,k in enumerate(keys):
        if out[k] in {"GENERATE","REGENERATE"}:
            for j in (i-1,i+1):
                if 0<=j<len(keys) and out[keys[j]]=="KEEP": out[keys[j]]="CHECK"
    return {"shots":out,"removed":sorted(old.keys()-new.keys()),"master_rebuild":global_change or any(v!="KEEP" for v in out.values()) or bool(old.keys()-new.keys())}

def render_qa(path, expected_ms, expected_audio=True):
    """Metadata only; visual/identity/speech listening remain manual."""
    if not path or not Path(path).is_file(): return {"status":"NOT_RUN","reason":"no media"}
    try:
        p=continuum.probe(path); streams=p["streams"]
        video=next(s for s in streams if s["codec_type"]=="video")
        actual=float(p["format"]["duration"])*1000
        audio=any(s["codec_type"]=="audio" for s in streams)
        ok=abs(actual-expected_ms)<=50 and int(video["nb_read_frames"])>0 and (audio or not expected_audio)
        return {"status":"PASS_STATIC_ONLY" if ok else "FAIL","duration_ms":actual,"frames":int(video["nb_read_frames"]),"audio_present":audio,"visual_review":"NOT_RUN","speech_review":"NOT_RUN"}
    except (ValueError,KeyError,TypeError,StopIteration,OSError,subprocess.SubprocessError):
        return {"status":"BLOCKED","reason":"probe failed"}

def main():
    p=argparse.ArgumentParser(); p.add_argument("plan",type=Path); p.add_argument("--target",default="google-flow")
    a=p.parse_args()
    try: result=compile_candidate(json.loads(a.plan.read_text()),a.target)
    except (ValueError,OSError,TypeError,KeyError) as e: result={"status":"BLOCKED","reason":str(e)}
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 2 if result["status"]=="BLOCKED" else 0
if __name__=="__main__": raise SystemExit(main())
