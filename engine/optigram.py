# SPDX-License-Identifier: Apache-2.0
"""OPTIGRAM 0.1: opt-in physical optics planning; no model/network I/O."""
from __future__ import annotations
import math
from dataclasses import dataclass

# Illustrative design priors in m^-1, NOT measured environmental values.
BETA = {"clear": 0.0, "clean_indoor": .001, "humid_indoor": .004,
        "clear_outdoor": .0002, "light_haze": .008, "motivated_fog": .06}
MODULES = ("ATMOSPHERE", "SCATTERING", "DEPTH", "FOCUS", "LENS",
           "SURFACE", "SENSOR", "PERCEPTION", "REALISM-QA")

def number(x, name, *, minimum=0, strict=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name}: finite numeric value required")
    if x < minimum or (strict and x == minimum):
        raise ValueError(f"{name}: out of range")
    return float(x)

def transmission(beta_m_inv: float, distance_m: float) -> float:
    return math.exp(-number(beta_m_inv, "beta") * number(distance_m, "distance"))

def scattering(radiance: float, airlight: float, beta: float, depth: float) -> float:
    j, a = number(radiance, "radiance"), number(airlight, "airlight")
    t = transmission(beta, depth)
    return j*t+a*(1-t)

def coc_mm(focal_mm: float, aperture_f: float, focus_m: float, object_m: float) -> float:
    """Thin lens circle diameter on sensor, geometric optics; no diffraction/aberrations."""
    f = number(focal_mm, "focal", strict=True)
    n = number(aperture_f, "f-number", strict=True)
    s = 1000*number(focus_m, "focus", strict=True)
    z = 1000*number(object_m, "object", strict=True)
    if min(s,z) <= f:
        raise ValueError("focus and object distances must exceed focal length")
    return f*f*abs(z-s)/(n*z*(s-f))

def depth_of_field(focal_mm, aperture_f, focus_m, acceptable_coc_mm=.03):
    f=number(focal_mm,"focal",strict=True)
    n=number(aperture_f,"f-number",strict=True)
    s=1000*number(focus_m,"focus",strict=True)
    c=number(acceptable_coc_mm,"acceptable CoC",strict=True)
    if s<=f: raise ValueError("focus distance must exceed focal length")
    k=n*c*(s-f)/(f*f)
    return s/(1+k)/1000, None if k>=1 else s/(1-k)/1000

@dataclass(frozen=True)
class OpticalPlan:
    medium: str
    environment: str
    beta: float
    distances_m: tuple[float,...]
    transmission: tuple[float,...]
    coc_mm: tuple[float,...]
    dof_m: tuple[float,float|None] | None
    visual_prompt: str
    qa: tuple[str,...]
    assumption: str

def plan(*, medium: str, environment: str="clear", distances_m=(1.,3.,10.),
         focal_mm=50., aperture_f=4., focus_m=3., beta_override=None,
         motivated_fog=False, readability_lock=False, deep_focus_reason=False,
         optical_intent=True, acceptable_coc_mm=.03) -> OpticalPlan:
    """Use existing M18 optics values; never alters a shot, timebase or audio.
    Graphic and locked source layers bypass optics. CoC threshold is a viewing
    assumption, not a universal eye/sensor constant. No weather inferred.
    """
    if medium not in {"optical","graphic"}: raise ValueError("unknown medium")
    if medium=="graphic" or not optical_intent:
        return OpticalPlan(medium,environment,0,(),(),(),None,"",(),
                           "Bypassed: preserve medium and locked information")
    if environment not in BETA: raise ValueError("unknown atmosphere")
    ds=tuple(number(d,"distance",strict=True) for d in distances_m)
    if not ds or any(b<=a for a,b in zip(ds,ds[1:])):
        raise ValueError("depth anchors must be strictly increasing")
    beta=BETA[environment] if beta_override is None else number(beta_override,"beta")
    ts=tuple(transmission(beta,d) for d in ds)
    cs=tuple(coc_mm(focal_mm,aperture_f,focus_m,d) for d in ds)
    dof=depth_of_field(focal_mm,aperture_f,focus_m,acceptable_coc_mm)
    c=number(acceptable_coc_mm,"acceptable CoC",strict=True)
    qa=[]
    if (environment=="motivated_fog" or 1-ts[-1]>.35) and not motivated_fog:
        qa.append("ATMOSPHERE_MOTIVATION_REQUIRED")
    if all(v<=c for v in cs) and not deep_focus_reason:
        qa.append("DEEP_FOCUS_REASON_REQUIRED")
    if readability_lock and (1-ts[-1]>.1 or any(v>c for v in cs)):
        qa.append("LOCKED_CONTENT_REVIEW_REQUIRED")
    clauses=[]
    if 1-ts[-1]<.015:
        clauses.append("Clear air preserves distance-appropriate contrast.")
    elif 1-ts[-1]>.35:
        clauses.append("Established atmospheric conditions reduce distant contrast more than near contrast.")
    else:
        clauses.append("Subtle distance-dependent contrast falloff preserves visibility without a uniform mist overlay.")
    if all(v<=c for v in cs):
        clauses.append("Maintain readable depth across the intended spatial layers.")
    else:
        clauses.append("Keep the intended focus plane crisp, with gradual distance-dependent softness outside it.")
    clauses.append("Retain the established material response and natural highlight transitions.")
    return OpticalPlan(medium,environment,beta,ds,ts,cs,dof," ".join(clauses),tuple(qa),
                       "Illustrative homogeneous-medium design; optical targets, not native model controls")
