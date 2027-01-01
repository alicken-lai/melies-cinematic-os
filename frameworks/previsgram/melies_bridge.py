# SPDX-License-Identifier: Apache-2.0
"""Adapter for existing MÉLIÈS canonical engines; no remote calls."""
from previs import gate, timeline
def inspect(p):
    from engine import motiongram, optigram, continuum
    g=gate(p)
    if g["issues"]: return g
    result=[]
    for s,(a,b) in zip(p["shots"],timeline(p)):
        delta=[y-x for x,y in zip(s["eye0"],s["eye1"])]
        hold=not any(delta)
        if hold: direction="none"
        elif abs(delta[2])>max(abs(delta[0]),abs(delta[1])): direction="up" if delta[2]>0 else "down"
        elif abs(delta[0])>abs(delta[1]): direction="right" if delta[0]>0 else "left"
        else: direction="in" if delta[1]>0 else "out"
        m=dict(trajectory={"kind":"hold" if hold else "line","direction":direction},orientation="look_at",velocity={"curve":s["curve"],"pace":"slow"},target_lock="subject",reference_frame="virtual",optical_behavior="unchanged",stability=s["stability"],transition="hold")
        motiongram.validate(m,rig=s["rig"],medium="optical")
        optical=optigram.plan(medium="optical",focal_mm=s["lens"],focus_m=s["focus_m"],aperture_f=5.6)
        result.append(dict(id=s["id"],motion=motiongram.compile_motion(m,rig=s["rig"],medium="optical"),optics_qa=list(optical.qa),frame_in=a,sample_in=a*(continuum.SR//continuum.FPS)))
    if continuum.FPS!=p["fps"] or continuum.SR!=p["sample_rate"]: raise ValueError("timebase mismatch")
    return dict(g,canonical_adapter="PASS_STATIC_ONLY",shots=result)
