"""Optional design-only lighting grammar; no rendering, network, or CLI changes."""
import json
from pathlib import Path

AXES = ("source", "geometry", "shadow", "spectrum", "material", "atmosphere", "temporal", "narrative")
CAEP = ("Only the intended story world is visible throughout. All filmmaking equipment, cameras, "
        "tripods, sliders, rigs, tracks, stands, operators, equipment shadows and reflections remain outside the visible scene.")
ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "frameworks/lumigram/catalog.json"

def catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))

def compile_lighting(plan):
    """Compile only known tokens. Return a fragment; existing director owns full CAEP/time/optics gates."""
    c = catalog()
    if not isinstance(plan, dict) or set(plan) != set(AXES) | {"medium", "motion", "event"}:
        raise ValueError("missing or unexpected fields")
    if plan["medium"] not in ("optical", "graphic"):
        raise ValueError("medium")
    if plan["medium"] == "graphic":
        if any(plan[k] != "graphic" for k in AXES[:-1]) or plan["motion"] != "hold":
            raise ValueError("graphic must not invent optical physics")
    else:
        if any(plan[k] == "graphic" for k in AXES):
            raise ValueError("optical/graphic conflict")
    parts = []
    for axis in AXES:
        value = plan[axis]
        if not isinstance(value, str) or value not in c["axes"][axis]:
            raise ValueError("unknown " + axis)
        fragment = c["axes"][axis][value]
        if fragment and fragment not in parts:
            parts.append(fragment)
    motion = plan["motion"]
    if not isinstance(motion, str) or motion not in c["motion"]:
        raise ValueError("unknown motion")
    if plan["event"] not in c["events"]:
        raise ValueError("unknown event")
    if plan["medium"] == "optical":
        if plan["geometry"] == "rembrandt" and plan["source"] not in ("window_left", "lamp_left"):
            raise ValueError("triangle light requires compatible side key")
        if plan["geometry"] == "rim" and plan["source"] != "door_back":
            raise ValueError("rim requires compatible backlight")
        if plan["spectrum"] == "dual" and plan["source"] not in ("window_left", "lamp_left", "door_back"):
            raise ValueError("dual light needs motivated key and fill")
        if plan["shadow"] == "slats" and plan["source"] != "window_left":
            raise ValueError("slats require window occluder")
        if plan["atmosphere"] == "dust" and plan["source"] != "door_back":
            raise ValueError("dust beam example only supports backlit opening")
        if plan["temporal"] == "opening" and (plan["source"] != "door_back" or plan["event"] != "reveal"):
            raise ValueError("opening must reveal via source")
        if plan["temporal"] == "turn" and plan["event"] != "decision":
            raise ValueError("turn requires subject event")
        if motion == "dolly_zoom" and plan["event"] != "shock":
            raise ValueError("prototype dolly zoom restricted to shock")
        if motion == "fly_through" and plan["event"] != "reveal":
            raise ValueError("prototype fly-through requires spatial reveal")
    return ". ".join(parts + ([c["motion"][motion]] if c["motion"][motion] else [])) + "."

def check_continuity(previous, current):
    """Conservative same-scene check: change source/material/spectrum only by explicit motivated reveal."""
    compile_lighting(previous)
    compile_lighting(current)
    changed = [k for k in ("source", "material", "spectrum") if previous[k] != current[k]]
    if "material" in changed:
        raise ValueError("material identity drift")
    if changed and not (current["temporal"] == "opening" and current["event"] == "reveal"):
        raise ValueError("unmotivated look discontinuity")
    return True

def compare_plans(plans):
    """Detect identical adjacent decision signatures; narrative returns may be manually justified."""
    for p in plans:
        compile_lighting(p)
    return [i for i in range(1, len(plans)) if plans[i] == plans[i-1]]
