"""CONTINUUM v0.1: offline manifest compiler and hard-cut act cache.
No model calls, network, publishing, or third-party media. Voice QA remains manual.
"""
import hashlib, json, re, subprocess
from pathlib import Path
from fractions import Fraction

FPS, SR = 24, 48000
CAEP = "Only the intended story world is visible throughout. All filmmaking equipment, cameras, tripods, sliders, rigs, tracks, stands, operators, equipment shadows and reflections remain outside the visible scene."
RISK = set("降了長长朝重行燕單单")
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def route(mode=None):
    if mode not in (None, "DD-FAST", "DD-STUDIO", "DD-CINEMA"):
        raise ValueError("unknown route")
    return mode or "DD-FAST"

def dialogue(shot, voices, fps=FPS):
    """Compiler only; measured durations supplied by offline recording/decoder."""
    events=[]
    for d in shot.get("speech", []):
        text=d["text"]
        if d["voice"] not in voices or not text.strip():
            raise ValueError("unknown voice or empty line")
        if d.get("kind") not in ("dialogue","narration"):
            raise ValueError("speech kind")
        start,end=d["start_frame"],d["end_frame"]
        if not 0<=start<end<=shot["frames"]-fps//4:
            raise ValueError("speech overflow / tail")
        words=len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?",text))
        han=len(re.findall(r"[\u3400-\u9fff]",text))
        estimated=words/2.2+han/3+0.25
        if estimated>(end-start)/fps:
            raise ValueError("speech estimate exceeds slot")
        risks=sorted(set(text)&RISK)
        if risks and not d.get("pronunciation_review"):
            raise ValueError("unreviewed pronunciation risk: "+''.join(risks))
        if d.get("measured_samples") is not None and not 0<d["measured_samples"] <= (end-start)*SR//fps:
            raise ValueError("measured speech overflow")
        events.append(dict(d, risks=risks, qa="LISTEN_REQUIRED"))
    if any(a["end_frame"]>b["start_frame"] for a,b in zip(sorted(events,key=lambda x:x["start_frame"]),sorted(events,key=lambda x:x["start_frame"])[1:])):
        raise ValueError("speech overlap")
    return events

def compile_manifest(m):
    if route(m.get("mode"))!="DD-CINEMA":
        raise ValueError("explicit DD-CINEMA required")
    if m.get("fps")!=FPS or m.get("sample_rate")!=SR or m.get("budget_ntd")!=0:
        raise ValueError("prototype fixed fps/rate; zero budget")
    if m.get("audio_route") not in ("master","audio_first","native"):
        raise ValueError("audio route")
    if m["audio_route"]=="audio_first" and not m.get("authorized_audio_sha256"):
        raise ValueError("Audio-First needs locked authorized source")
    if m.get("narrative") not in ("pure_dialogue","hybrid","silent"):
        raise ValueError("narrative mode")
    ids=m["identities"]; worlds=m["worlds"]; voices=m["voices"]
    if any(not x.get("rights") or x["rights"] not in ("original","authorized") for x in list(ids.values())+list(worlds.values())+list(voices.values())):
        raise ValueError("asset rights")
    seen={}; timeline=[]; frame=0; last=None
    for s in m["shots"]:
        key=s["id"]
        if not re.fullmatch(r"[A-Z0-9_]+",key) or key in seen or not isinstance(s["frames"],int) or s["frames"]<=0:
            raise ValueError("invalid shot")
        if s["world"] not in worlds or s["identity"] not in ids:
            raise ValueError("unknown assets")
        identity=ids[s["identity"]]
        if s["variant"] not in identity["variants"] or s["voice"]!=identity["voice"] or s["voice"] not in voices:
            raise ValueError("identity/variant/voice drift")
        if set(s["refs"])!={identity["variants"][s["variant"]],worlds[s["world"]]["ref"]} or len(s["refs"])!=2:
            raise ValueError("dirty/missing references")
        if not s["state_in"] or not s["state_out"]:
            raise ValueError("state")
        if last and s["state_in"]!=last["state_out"] and not s.get("motivated_break"):
            raise ValueError("unexplained state discontinuity")
        parent=s.get("chain_from")
        if parent and (not last or parent!=last["id"] or s["world"]!=last["world"] or s["identity"]!=last["identity"] or s["variant"]!=last["variant"] or s["state_in"]!=last["state_out"]):
            raise ValueError("invalid tail chain")
        if last and (s["function"],s["view"])==(last["function"],last["view"]) and not s.get("motivated_repeat"):
            raise ValueError("semantic duplicate")
        if not s["function"] or not s["view"] or re.search(r"\b(tripod|slider|dolly|drone|rig-\d+)\b",s["view"],re.I):
            raise ValueError("invalid visible viewpoint")
        events=dialogue(s,voices)
        if any(d["kind"]=="narration" for d in events) and m["narrative"]!="hybrid":
            raise ValueError("narration not permitted")
        if events and m["narrative"]=="silent":
            raise ValueError("silent lock")
        if any(d["kind"]=="dialogue" and d["voice"]!=s["voice"] for d in events):
            raise ValueError("speaker drift")
        prompt=f"One continuous full-screen shot. {s['view']}. {s['function']}. Preserve {s['identity']} / {s['variant']}, {s['world']}, state {s['state_in']} to {s['state_out']}."
        for d in events:
            if d["kind"]=="dialogue": prompt+=f' Exact spoken words: "{d["text"]}". Voice: {voices[d["voice"]]["description"]}.'
        if m["audio_route"]=="master": prompt+=" Preserve dialogue and environmental sound only; no background music."
        prompt+=" No invented subtitles. "+CAEP
        timeline.append(dict(id=key,act=s["act"],start_frame=frame,end_frame=frame+s["frames"],start_sample=frame*SR//FPS,end_sample=(frame+s["frames"])*SR//FPS,speech=events,prompt=prompt,chain_from=parent))
        frame+=s["frames"];seen[key]=s;last=s
    if frame!=m["target_frames"] or not seen:
        raise ValueError("runtime mismatch")
    return timeline

def repair_plan(m, changed):
    shots=m["shots"]; dirty=set(changed)
    if not dirty <= {s["id"] for s in shots}: raise ValueError("unknown repair target")
    for s in shots:
        if s.get("chain_from") in dirty: dirty.add(s["id"])
    return {"shots":[s["id"] for s in shots if s["id"] in dirty],"acts":list(dict.fromkeys(s["act"] for s in shots if s["id"] in dirty)),"master":bool(dirty)}

def speech_windows(timeline):
    return [(s["start_sample"]+d["start_frame"]*SR//FPS,s["start_sample"]+d["end_frame"]*SR//FPS) for s in timeline for d in s["speech"]]

def probe(path):
    raw=subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-show_format","-of","json",str(path)])
    return json.loads(raw)

def concat(paths,out):
    # Paths are generated within a trusted work directory. No shell execution.
    out=Path(out); listing=out.with_suffix(".concat")
    listing.write_text("".join("file '"+str(Path(p).resolve()).replace("'","'\\''")+"'\n" for p in paths))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(out)],check=True)
    listing.unlink()

def actual_tail(video,out):
    """Decode last frame (not just a nominal timestamp)."""
    p=probe(video); n=int(next(s for s in p["streams"] if s["codec_type"]=="video")["nb_read_frames"])
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(video),"-vf",f"select=eq(n\\,{n-1})","-frames:v","1",str(out)],check=True)
