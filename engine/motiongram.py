# SPDX-License-Identifier: Apache-2.0
"""Opt-in Motiongram design compiler. No rendering, model calls or external I/O."""
from __future__ import annotations
import math
import re

CURVES = {
    "linear": lambda t: t,
    "ease_in": lambda t: t*t,
    "ease_out": lambda t: 1-(1-t)**2,
    "ease_in_out": lambda t: t*t*(3-2*t),
    "hold_then_go": lambda t: 0 if t <= .25 else ((t-.25)/.75)**2,
}
PATHS = {
    "hold": "holds its position",
    "line": "travels along a straight path",
    "pivot": "pivots from a fixed position",
    "orbit": "travels around the subject along an arc",
    "follow": "moves relative to the subject's established path",
    "arc": "travels along a curved path",
    "through": "passes through the established unobstructed space",
    "helix": "circles the subject while changing height",
    "dive": "descends along a curved path",
    "pendulum": "swings along an arc and returns smoothly",
    "figure8": "traces a figure-eight around two established subjects",
}
DIRECTIONS = {
    "hold": {"none"}, "line": {"in","out","left","right","up","down"},
    "pivot": {"yaw_left","yaw_right","pitch_up","pitch_down","roll_left","roll_right"},
    "orbit": {"clockwise","counterclockwise"}, "follow": {"front","rear","side","counter"},
    "arc": {"rise","descend"}, "through": {"forward"}, "helix": {"rise","descend"},
    "dive": {"down"}, "pendulum": {"left","right"}, "figure8": {"clockwise","counterclockwise"},
}
VIEW = {
    "fixed": "keeps its viewing direction unchanged",
    "look_at": "keeps its gaze on the established subject",
    "follow": "adjusts its gaze with the subject's movement",
    "overhead": "maintains a vertical overhead view",
    "subjective": "shows only the established subject's accessible view",
    "level": "maintains a readable horizon",
    "roll": "allows the horizon to rotate deliberately",
}
CURVE_TEXT = {"linear":"at an even rate","ease_in":"gradually accelerating","ease_out":"gradually slowing","ease_in_out":"accelerating and then gently decelerating","hold_then_go":"holding briefly before accelerating"}
OPTICS = {
    "unchanged":"with an unchanged field of view",
    "zoom_in":"with the field of view narrowing",
    "zoom_out":"with the field of view widening",
    "counter_fov":"with an opposing field-of-view change that approximately preserves subject scale while perspective changes",
    "rack":"with attention shifting between two established focal planes",
}
STABILITY = ("no visible residual shake","very subtle drift","small breathing-like micro-motion","visible gait or platform-like motion","strong irregular shake","intense angular instability")
TRANSITIONS = {"hold":"settles into a readable hold","continue":"continues into the established next state","recover":"levels out and regains stable framing"}
CAEP = "Only the intended story world is visible throughout. All filmmaking equipment, cameras, tripods, sliders, rigs, tracks, stands, operators, equipment shadows and reflections remain outside the visible scene."
CAEP_EXCEPTION = "Only the explicitly specified story-world equipment is visible in the designated shots; all other filmmaking equipment, crew, equipment shadows and reflections remain outside the visible scene."
AXES = {"trajectory","orientation","velocity","target_lock","reference_frame","optical_behavior","stability","transition"}
GEAR = re.compile(r"\b(?:tripod|slider|gimbal|steadicam|snorricam|drone|jib|rig|camera operator|camera|cameras|handheld|dolly|crane|tracks|stands|fpv|rig-\d+|s[0-5])\b", re.I)

def validate(m, *, rig, medium="optical"):
    if set(m) != AXES: raise ValueError("exactly eight motion dimensions required")
    tr=m["trajectory"]; p=tr["kind"]; d=tr["direction"]
    if p not in PATHS or d not in DIRECTIONS[p]: raise ValueError("invalid path/direction")
    if m["orientation"] not in VIEW or m["velocity"]["curve"] not in CURVES or m["velocity"]["pace"] not in {"slow","moderate","fast"}: raise ValueError("invalid orientation or velocity")
    if m["target_lock"] not in {"none","subject","dual","subject_scale"} or m["reference_frame"] not in {"world","subject","body","vehicle","virtual"}: raise ValueError("invalid target/reference")
    if m["optical_behavior"] not in OPTICS or m["transition"] not in TRANSITIONS: raise ValueError("invalid optics or transition")
    if m["stability"] not in {f"S{i}" for i in range(6)} or rig not in {f"RIG-{i:02}" for i in range(1,25)}: raise ValueError("invalid RIG/S")
    if p in {"orbit","helix","pivot","pendulum"}:
        a=tr.get("degrees")
        if isinstance(a,bool) or not isinstance(a,(int,float)) or not math.isfinite(a) or not 0<a<=360: raise ValueError("explicit bounded angle required")
    if p not in {"orbit","helix","pivot","pendulum"} and "degrees" in tr: raise ValueError("angle not supported for this path")
    if p=="figure8" and m["target_lock"]!="dual": raise ValueError("figure-eight requires two subjects")
    if p=="follow" and m["reference_frame"]!="subject": raise ValueError("tracking needs subject-relative frame")
    if m["optical_behavior"]=="counter_fov" and (p!="line" or d not in {"in","out"} or m["target_lock"]!="subject_scale"): raise ValueError("opposing FOV requires axial translation and scale lock")
    if rig in {"RIG-08","RIG-23"} and (p!="hold" or m["orientation"]!="fixed" or m["stability"]!="S0" or m["optical_behavior"] not in {"unchanged","rack"}): raise ValueError("fixed rig must hold framing and S0")
    if p=="hold" and m["stability"]!="S0": raise ValueError("locked position requires S0; use moving path for body micro-motion")
    if medium not in {"optical","graphic"}: raise ValueError("invalid medium")
    if medium=="graphic" and (rig!="RIG-24" or m["optical_behavior"]!="unchanged" or p not in {"hold","line","pivot"}): raise ValueError("graphic route must preserve readable non-optical view")
    if m["reference_frame"]=="virtual" and rig!="RIG-24": raise ValueError("virtual view needs RIG-24")
    return True

def compile_motion(m, *, rig, medium="optical"):
    validate(m,rig=rig,medium=medium)
    tr=m["trajectory"]; p=tr["kind"]; d=tr["direction"]; a=tr.get("degrees")
    direction = {"in":"toward the subject","out":"away from the subject","left":"to the left","right":"to the right","up":"upward","down":"downward","yaw_left":"turning left","yaw_right":"turning right","pitch_up":"tilting upward","pitch_down":"tilting downward","roll_left":"rolling left","roll_right":"rolling right","clockwise":"clockwise","counterclockwise":"counterclockwise","front":"ahead of the subject facing it","rear":"behind the subject","side":"beside the subject","counter":"opposite to the subject's movement","rise":"rising","descend":"descending","forward":"forward","none":""}[d]
    motion=PATHS[p]+(" "+direction if direction else "")+(f" through approximately {a:g} degrees" if a is not None else "")
    curve=CURVE_TEXT[m["velocity"]["curve"]]
    pace={"slow":"at a restrained pace","moderate":"at a measured pace","fast":"at a rapid pace"}[m["velocity"]["pace"]]
    lock={"none":"","subject":"; keep the subject readable","dual":"; retain both subject anchors","subject_scale":"; preserve approximate subject scale"}[m["target_lock"]]
    opt=OPTICS[m["optical_behavior"]]
    frame={"world":"","subject":"; maintain the relationship to the moving subject","body":"; maintain the relationship to the subject’s body","vehicle":"; move relative to the established moving vehicle","virtual":"; maintain coherent simulated spatial relationships"}[m["reference_frame"]]
    timing="" if p=="hold" and m["optical_behavior"]=="unchanged" else f", {pace}, {curve}"
    text=f"The viewpoint {motion}{timing}; it {VIEW[m['orientation']]}{lock}{frame}, {opt}, with {STABILITY[int(m['stability'][1])]}; it {TRANSITIONS[m['transition']]}."
    if GEAR.search(text): raise ValueError("positive equipment leakage")
    return text

def compile_sequence(shots, *, duration_ms, one_take=False):
    """Motion fragments on the existing timeline; final CAEP only once."""
    if not shots or (one_take and len(shots)!=1): raise ValueError("one-take or empty timeline conflict")
    end=0; fragments=[]
    for s in shots:
        if s["start_ms"]!=end or s["end_ms"]<=end: raise ValueError("gap, overlap or zero duration")
        end=s["end_ms"]
        fragments.append(f"{s['start_ms']/1000:g}–{end/1000:g}s: "+compile_motion(s["motion"],rig=s["rig"],medium=s.get("medium","optical")))
    if end!=duration_ms: raise ValueError("duration mismatch")
    return "\n".join(fragments+[CAEP])

def signature(m):
    """Direction synonyms already normalized by caller; rig is intentionally excluded."""
    tr=m["trajectory"]
    return (tr["kind"],tr["direction"],tr.get("degrees"),m["orientation"],m["reference_frame"],m["target_lock"],m["optical_behavior"])

def repeated_motion(shots, history=None):
    """Flags only review candidates. A motivated repeat or locked repetition wins."""
    flags=[]
    for i,s in enumerate(shots):
        if i and signature(s["motion"])==signature(shots[i-1]["motion"]) and not s.get("motivated_repeat") and not s.get("locked"):
            flags.append(i)
    return {"adjacent_review_indices":flags,"history_status":"UNKNOWN" if history is None else "AVAILABLE","history_matches":None if history is None else [i for i,s in enumerate(shots) if not s.get("locked") and not s.get("motivated_repeat") and any(signature(s["motion"])==signature(h) for h in history)]}

def progress(curve,t):
    if curve not in CURVES or not 0<=t<=1: raise ValueError("curve/time outside domain")
    return CURVES[curve](t)

def sample_path(m, *, rig, count=61):
    """Normalized geometric position samples, not meters, arc-length or Blender execution.
    World origin is the subject, x/y horizontal, z up. Relative/follow and optical
    target trajectories require a scene-space adapter; they fail closed here.
    """
    validate(m,rig=rig)
    p=m["trajectory"]["kind"]; d=m["trajectory"]["direction"]
    if m["reference_frame"] not in {"world","virtual"} or p not in {"hold","line","orbit","helix","dive","pendulum","figure8","pivot","arc","through"} or count<2: raise ValueError("scene adapter required or insufficient samples")
    def at(u):
        a=math.radians(m["trajectory"].get("degrees",90))*u
        if d=="counterclockwise": a=-a
        if p in {"hold","pivot"}: return (0.,-2.,1.)
        if p=="line":
            v={"in":(0,-2+u,1),"out":(0,-2-u,1),"left":(-u,-2,1),"right":(u,-2,1),"up":(0,-2,1+u),"down":(0,-2,1-u)}
            return v[d]
        if p=="orbit": return (2*math.sin(a),-2*math.cos(a),1.)
        if p=="helix": return (2*math.sin(a),-2*math.cos(a),1.+(u if d=="rise" else -u))
        if p=="dive": return (0,-3+2*u,1+2*(1-u)**2)
        if p=="pendulum":
            b=math.radians(m["trajectory"]["degrees"])/2*math.sin(2*math.pi*u)*(1 if d=="right" else -1)
            return (2*math.sin(b),-2*math.cos(b),1.)
        if p=="figure8": return (2*math.sin(2*math.pi*u)*(1 if d=="clockwise" else -1),-2+math.sin(4*math.pi*u),1.)
        if p=="arc": return (0,-2*math.cos(u*math.pi/4),1+(1 if d=="rise" else -1)*math.sin(u*math.pi/4))
        return (0,-2+2*u,1.)
    return [at(progress(m["velocity"]["curve"],i/(count-1))) for i in range(count)]
