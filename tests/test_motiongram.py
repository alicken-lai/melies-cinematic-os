# SPDX-License-Identifier: Apache-2.0
import copy
import json
import math
from pathlib import Path
import unittest
from engine.motiongram import (AXES, CAEP, CURVES, compile_motion, compile_sequence, progress, repeated_motion, sample_path, validate)
ROOT=Path(__file__).resolve().parents[1]
def motion(kind="line",direction="in",**kwargs):
    tr={"kind":kind,"direction":direction}
    if kind in {"orbit","helix","pivot","pendulum"}: tr["degrees"]=180
    m=dict(trajectory=tr,orientation="look_at",velocity={"curve":"ease_in_out","pace":"slow"},target_lock="subject",reference_frame="world",optical_behavior="unchanged",stability="S0",transition="hold")
    m.update(kwargs)
    return m
def test_catalog_50_unique_lookup_names():
    c=json.loads((ROOT/"frameworks/motiongram/catalog.json").read_text())
    assert len(c["candidates"])==50 and len({x["id"] for x in c["candidates"]})==50
    assert set(c["dimensions"])==AXES
    assert len({c["recipe"] for c in c["candidates"]})<50
def _case_test_curve(curve):
    values=[progress(curve,i/100) for i in range(101)]
    assert values[0]==0 and values[-1]==1 and all(a<=b for a,b in zip(values,values[1:]))
def test_orbit_closure():
    m=motion("orbit","clockwise");m["trajectory"]["degrees"]=360
    pts=sample_path(m,rig="RIG-24")
    assert math.dist(pts[0],pts[-1])<1e-9
    assert all(abs(math.hypot(x,y)-2)<1e-9 for x,y,z in pts)
def test_helix_and_dive():
    m=motion("helix","rise");p=sample_path(m,rig="RIG-24")
    assert p[-1][2]>p[0][2]
    p=sample_path(motion("dive","down"),rig="RIG-24")
    assert p[-1][2]<p[0][2]
def test_figure8():
    m=motion("figure8","clockwise",target_lock="dual")
    p=sample_path(m,rig="RIG-24")
    assert math.dist(p[0],p[-1])<1e-9
def _case_test_compile_paths(kind,direction):
    s=compile_motion(motion(kind,direction),rig="RIG-24")
    assert "The viewpoint" in s and "no visible residual shake" in s
    assert not any(x in s.lower() for x in ("tripod","drone","rig-","slider"))
def _case_test_tracking(direction):
    assert "subject" in compile_motion(motion("follow",direction,reference_frame="subject"),rig="RIG-10")
def test_dolly_zoom():
    assert "opposing field-of-view" in compile_motion(motion(optical_behavior="counter_fov",target_lock="subject_scale"),rig="RIG-13")
    with unittest.TestCase().assertRaises(ValueError): validate(motion("pivot","yaw_left",optical_behavior="counter_fov"),rig="RIG-07")
def test_pure_zoom():
    s=compile_motion(motion("hold","none",orientation="fixed",optical_behavior="zoom_in"),rig="RIG-07")
    assert "holds its position" in s and "narrowing" in s
def _case_test_conflicts(m,rig,medium):
    with unittest.TestCase().assertRaises(ValueError): validate(m,rig=rig,medium=medium)
def test_sequence_and_caep():
    a={"start_ms":0,"end_ms":4000,"motion":motion(),"rig":"RIG-13"}
    b={"start_ms":4000,"end_ms":15000,"motion":motion("orbit","clockwise"),"rig":"RIG-24"}
    text=compile_sequence([a,b],duration_ms=15000)
    assert text.endswith(CAEP) and text.count(CAEP)==1
    with unittest.TestCase().assertRaises(ValueError): compile_sequence([a,b],duration_ms=15000,one_take=True)
    with unittest.TestCase().assertRaises(ValueError): compile_sequence([a,dict(b,start_ms=5000)],duration_ms=15000)
    with unittest.TestCase().assertRaises(ValueError): compile_sequence([a,b],duration_ms=14000)
def test_repetition():
    a={"motion":motion()};b=copy.deepcopy(a);b["motion"]["velocity"]["pace"]="fast"
    assert repeated_motion([a,b])["adjacent_review_indices"]==[1]
    assert repeated_motion([a,b])["history_status"]=="UNKNOWN"
    assert repeated_motion([a,b],[a["motion"]])["history_matches"]==[0,1]
    b["motivated_repeat"]=True
    assert repeated_motion([a,b])["adjacent_review_indices"]==[]

class MotiongramTests(unittest.TestCase):
    pass
for _i, _v in enumerate(CURVES):
    setattr(MotiongramTests, 'test_curve_'+str(_i), lambda self, v=_v: _case_test_curve(v))
for _i, _v in enumerate([("line","in"),("line","out"),("pivot","roll_left"),("orbit","clockwise"),("helix","descend"),("dive","down"),("through","forward"),("arc","rise"),("pendulum","left")]):
    setattr(MotiongramTests, 'test_compile_paths_'+str(_i), lambda self, v=_v: _case_test_compile_paths(*v))
for _i, _v in enumerate(["front","rear","side","counter"]):
    setattr(MotiongramTests, 'test_tracking_'+str(_i), lambda self, v=_v: _case_test_tracking(v))
for _i, _v in enumerate([(motion(),"RIG-08","optical"),(motion(stability="S6"),"RIG-13","optical"),(motion("helix","rise"),"RIG-24","graphic"),(motion("follow","front"),"RIG-10","optical"),(motion("figure8","clockwise"),"RIG-24","optical")]):
    setattr(MotiongramTests, 'test_conflicts_'+str(_i), lambda self, v=_v: _case_test_conflicts(*v))
for _name, _fn in list(globals().items()):
    if _name.startswith('test_') and callable(_fn):
        setattr(MotiongramTests, _name, lambda self, fn=_fn: fn())

