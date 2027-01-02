# SPDX-License-Identifier: Apache-2.0
"""Independent, offline music-planning and provenance contract. No model or audio synthesis."""
from __future__ import annotations
import hashlib, json, math, re, struct, wave
from fractions import Fraction
from pathlib import Path

VERSION = "0.1.0"
HASH = re.compile(r"[a-f0-9]{64}")
SECTIONS = {"intro", "verse", "chorus", "bridge", "outro"}
RESEARCH = "academic_research"
PRODUCTION = "production"
class Blocked(ValueError):
    """Fail closed: no downstream artifact or execution authorized."""

def need(ok, reason):
    if not ok:
        raise Blocked(reason)

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi

# INTENT: structured brief only; no artist imitation or reference reconstruction.
def intent(brief):
    need(isinstance(brief, dict), "brief object required")
    need(set(brief) == {"purpose","language","style","bpm","duration_s","lyrics","source_rights",
                       "artist_reference","budget_ntd"}, "unknown/missing brief fields")
    need(brief["purpose"] in {RESEARCH, PRODUCTION}, "unknown purpose")
    need(type(brief["budget_ntd"]) is int and brief["budget_ntd"] == 0, "NT$0 only")
    need(brief["source_rights"] == "original" and brief["artist_reference"] is None,
         "only original material; no imitation/reconstruction")
    need(brief["language"] in {"en", "zh", "instrumental"}, "language")
    need(isinstance(brief["style"], str) and 0 < len(brief["style"].strip()) <= 500, "style")
    need(integer(brief["bpm"], 40, 200) and integer(brief["duration_s"], 10, 300), "tempo/duration")
    need(isinstance(brief["lyrics"], str) and len(brief["lyrics"]) <= 6000, "lyrics")
    need(bool(brief["lyrics"].strip()) == (brief["language"] != "instrumental"), "lyrics/language")
    return dict(brief)

# COMPOSE: deterministic section allocation, not melody generation.
def compose(brief):
    b = intent(brief)
    # Order is independent of any specific song; section lengths exact in samples.
    weights = [("intro",1),("verse",3),("chorus",3),("bridge",2),("outro",1)]
    total = b["duration_s"] * 48000
    edges = [0]
    for _, w in weights:
        edges.append(edges[-1]+w*total//10)
    edges[-1] = total
    return [{"section":name,"start_sample":edges[i],"end_sample":edges[i+1]} for i,(name,_) in enumerate(weights)]

# SCORE: metadata for a caller-supplied, authorized ABC/MIDI later; no reconstruction.
def score(brief, notation_format="ABC"):
    b = intent(brief)
    need(notation_format in {"ABC","MIDI"}, "notation format")
    return {"format":notation_format,"meter":"4/4","bpm":b["bpm"],"state":"PLAN_ONLY",
            "notation":None,"sections":compose(b)}

# HARMONY: untimed educational palette only, not a copied progression.
def harmony(mode):
    need(mode in {"major","minor"}, "mode")
    return {"mode":mode,"scale_degrees":list(range(1,8)),"cadence":"review_required","voicings":None}

# VOCAL: no voice identity cloning.
def vocal(brief):
    b = intent(brief)
    return {"language":b["language"],"voice":"generic_non_identifiable",
            "lyrics_review":"REQUIRED" if b["lyrics"] else "NOT_APPLICABLE",
            "pronunciation_review":"REQUIRED" if b["lyrics"] else "NOT_APPLICABLE"}

# RIGHTS: exact closed schema; claims alone are not proof. Offline gate is necessary, not sufficient.
def rights(record, purpose, destination):
    need(isinstance(record, dict), "rights record")
    need(set(record)=={"origin","license_review","evidence_sha256","asset_sha256","research_taint",
                     "commercial_allowed","approved","provider_region","cost_ntd","rights_class"}, "rights schema")
    need(purpose in {RESEARCH,PRODUCTION}, "purpose")
    for k in ("approved","research_taint","commercial_allowed"):
        need(type(record[k]) is bool, "boolean rights field")
    need(record["approved"] is True and record["license_review"]=="verified", "unverified rights")
    need(all(isinstance(record[k],str) and HASH.fullmatch(record[k]) for k in ("evidence_sha256","asset_sha256")), "hashes")
    need(type(record["cost_ntd"]) is int and record["cost_ntd"]==0, "cost")
    need(record["origin"] in {"owner_original","licensed_provider","groovamusic"}, "origin unknown")
    need(record["rights_class"] in {"owner_original","commercial_verified","academic_only"}, "rights class")
    restricted = record["origin"]=="groovamusic" or record["research_taint"] or record["rights_class"]=="academic_only"
    if restricted:
        need(record["research_taint"] and not record["commercial_allowed"], "inconsistent taint")
        need(purpose==RESEARCH and destination=="isolated_research", "research boundary")
    else:
        need(purpose==PRODUCTION and destination=="production_review", "cross-zone transfer denied")
        need(record["commercial_allowed"] and record["rights_class"] in {"owner_original","commercial_verified"}, "commercial rights")
        need(record["provider_region"]=="non_CN" or record["origin"]=="owner_original", "non-CN default; manual review required")
    return {"status":"REVIEW_ELIGIBLE","destination":destination,"asset_sha256":record["asset_sha256"],
            "not_authorization":"Independent reviewer must verify license evidence and asset bytes."}

# PRODUCER: no callable model endpoints, just a route decision; never silently substitute models.
def producer(brief, record, destination):
    b = intent(brief)
    result = rights(record,b["purpose"],destination)
    return dict(result, execution="BLOCKED", reason="no verified runtime/provider authorization in v0.1")

# ACOUSTIC: inspect a local uncompressed PCM16 WAV; streaming bounded-memory stats.
def acoustic(path, expected_hash):
    need(isinstance(expected_hash,str) and HASH.fullmatch(expected_hash), "missing digest")
    p = Path(path)
    need(p.is_file() and not p.is_symlink(), "regular local file required")
    need(sha256(p)==expected_hash, "asset digest mismatch")
    with wave.open(str(p),"rb") as w:
        rate,ch,n = w.getframerate(),w.getnchannels(),w.getnframes()
        need(w.getsampwidth()==2 and w.getcomptype()=="NONE" and ch in {1,2} and 0<n<=300*192000, "unsupported PCM")
        peak=energy=clip=count=frames_read=0
        while True:
            raw=w.readframes(8192)
            if not raw: break
            need(len(raw)%(2*ch)==0, "truncated frames")
            frames_read+=len(raw)//(2*ch)
            for (v,) in struct.iter_unpack("<h",raw):
                peak=max(peak,abs(v)); energy+=v*v; clip+=abs(v)>=32767; count+=1
        need(frames_read==n and count>0, "truncated WAV")
    need(sha256(p)==expected_hash, "asset changed during analysis")
    return {"sha256":expected_hash,"sample_rate":rate,"channels":ch,"frames":n,"duration_s":n/rate,
            "peak_dbfs":20*math.log10(peak/32768) if peak else None,
            "rms_dbfs":20*math.log10(math.sqrt(energy/count)/32768) if energy else None,
            "clipped_samples":clip,"silence":peak==0}

# SYNC: exact frame/sample boundaries, no waveform stretching.
def sync(start_frame,end_frame,fps=24,sample_rate=48000):
    need(integer(start_frame,0,10000000) and integer(end_frame,1,10000000) and start_frame<end_frame, "frame range")
    need(integer(fps,1,120) and integer(sample_rate,8000,192000), "timebase")
    a,b=Fraction(start_frame*sample_rate,fps),Fraction(end_frame*sample_rate,fps)
    need(a.denominator==b.denominator==1,"fractional sample boundary")
    return {"start_sample":int(a),"end_sample":int(b),"fps":fps,"sample_rate":sample_rate}

# QA: technical checks never imply musical quality or provenance.
def qa(metrics, target_s, tolerance_s=2):
    need(integer(target_s,1,300) and integer(tolerance_s,0,10), "QA target")
    failures=[]
    for condition,name in [(metrics["sample_rate"]==48000,"sample_rate"),(metrics["channels"]==2,"channels"),
        (abs(metrics["duration_s"]-target_s)<=tolerance_s,"duration"),
        (metrics["clipped_samples"]==0,"clipping"),(not metrics["silence"],"silence")]:
        if not condition: failures.append(name)
    return {"technical":"FAIL" if failures else "PASS","failures":failures,
            "perceptual":"NOT_RUN","rights":"NOT_VERIFIED","release":"BLOCKED"}
