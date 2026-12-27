"""A target skeleton and the meaning of its bones (auto-mapped, or given by a JSON profile)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import gltf

PROFILES = Path(__file__).parent / "rigs"
SIDES = ("L", "R")
LIMB_ROLES = ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")
NAMES = {  # normalised bone name -> role
    "shoulder": ("shoulder", "clavicle", "collar"),
    "upper_arm": ("upperarm", "uparm", "arm"),
    "forearm": ("forearm", "lowerarm"),
    "hand": ("hand", "wrist"),
    "thigh": ("thigh", "upperleg", "upleg"),
    "shin": ("shin", "calf", "lowerleg", "leg"),
    "foot": ("foot", "ankle"),
    "toe": ("toe", "toebase", "ball"),
}
DEFAULTS = {"wrist_swing": 35.0, "wrist_twist": 35.0, "forearm_twist": 45.0, "elbow_flex": 145.0,
            "knee_in": 0.035, "arm_out": 0.0, "wrist_line": 7.0, "grip_wrist_swing": 60.0}


@dataclass
class Rig:
    """Skeleton of a .glb reduced to its skin joints, plus the role map."""

    path: str
    names: list[str]
    parents: np.ndarray
    rest_pos: np.ndarray  # [J,3] world
    rest_rot: np.ndarray  # [J,3,3] world rest orientation of the bone axes
    nodes: list[int]  # glTF node index of each joint
    roles: dict = field(default_factory=dict)  # "thigh.L" -> joint index
    spine: list[int] = field(default_factory=list)  # hips excluded, bottom to chest
    neck: list[int] = field(default_factory=list)
    fingers: dict = field(default_factory=dict)  # joint index -> curl in degrees about its local X
    grip_fingers: dict = field(default_factory=dict)  # same, for a hand closed on a grip
    limits: dict = field(default_factory=dict)
    sockets: dict = field(default_factory=dict)  # "L"/"R" -> weapon socket in hand bone axes
    profile: str = "auto"

    def index(self, name: str) -> int:
        """Joint index by bone name."""
        return self.names.index(name)


def read_skeleton(path: str) -> Rig:
    """Joints of the first skin (all named nodes when there is no skin), parents first."""
    doc, _ = gltf.read(path)
    up = gltf.parents(doc)
    world = gltf.rest_world(doc)
    wanted = set()
    for skin in doc.get("skins", []):
        wanted.update(skin["joints"])
    if not wanted:
        wanted = {i for i, n in enumerate(doc["nodes"]) if "mesh" not in n and "camera" not in n}
    nodes = [i for i in gltf.node_order(doc) if i in wanted]
    where = {n: k for k, n in enumerate(nodes)}

    def parent_of(n):
        while n in up:
            n = up[n]
            if n in where:
                return where[n]
        return -1

    mats = np.array([world[n] for n in nodes])
    return Rig(path, [doc["nodes"][n].get("name", f"node{n}") for n in nodes],
               np.array([parent_of(n) for n in nodes]), mats[:, :3, 3].copy(),
               gltf.orthonormal(mats[:, :3, :3]), nodes)


def normalise(name: str) -> tuple[str, str]:
    """("upperarm", "L") from "DEF-upper_arm.L", "mixamorig:LeftArm", "upperarm_l"..."""
    n = re.sub(r"^(def[-_]|org[-_]|mixamorig\d*:|bip0?1[ _])", "", name.strip(), flags=re.I)
    side = ""
    m = re.match(r"^(.*?)[._ -]([lr])$", n, re.I) or re.match(r"^([lr])[._ -](.*)$", n, re.I)
    if m:
        a, b = m.group(1), m.group(2)
        side, n = (b.upper(), a) if len(b) == 1 else (a.upper(), b)
    else:
        m = re.match(r"^(left|right)(.*)$", n, re.I) or re.match(r"^(.*?)(left|right)$", n, re.I)
        if m:
            a, b = m.group(1), m.group(2)
            word, n = (a, b) if a.lower() in ("left", "right") else (b, a)
            side = word[0].upper()
    return re.sub(r"[^a-z0-9]", "", n.lower()), side


def finger_bone(name: str) -> tuple[str, int, str] | None:
    """("f_index", 2, "L") for "DEF-f_index.02.L", None for a name of another shape."""
    m = re.match(r"^(?:DEF-)?(.*?)\.0?(\d)\.([LR])$", name)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else None


def chain(rig: Rig, low: int, high: int) -> list[int]:
    """Joints from just above `low` up to `high` included."""
    out = []
    j = high
    while j != -1 and j != low:
        out.append(j)
        j = int(rig.parents[j])
    if j != low:
        raise ValueError(f"{rig.names[high]} does not descend from {rig.names[low]}")
    return out[::-1]


def load_rig(path: str, profile: str | dict | None = None) -> Rig:
    """Read a skeleton and map it. `profile`: a JSON path or dict; None picks one from rigs/, else auto."""
    rig = read_skeleton(path)
    if profile is None:
        for candidate in sorted(PROFILES.glob("*.json")):
            data = json.loads(candidate.read_text())
            if data.get("match") and all(n in rig.names for n in data["match"]):
                profile = data
                break
    elif not isinstance(profile, dict):
        profile = json.loads(Path(profile).read_text())
    profile = profile or {}

    found: dict[str, int] = {}
    for j, name in enumerate(rig.names):
        base, side = normalise(name)
        if side:
            for role, words in NAMES.items():
                if base in words:
                    found.setdefault(f"{role}.{side}", j)
        else:
            if base in ("hips", "pelvis", "head"):
                found.setdefault("hips" if base == "pelvis" else base, j)
    for role, bone in profile.get("map", {}).items():
        if bone not in rig.names:
            raise ValueError(f"profile {profile.get('name')}: no bone named {bone} for {role}")
        found[role] = rig.index(bone)

    missing = [r for r in ["hips", "head"] + [f"{r}.{s}" for r in LIMB_ROLES if r not in ("toe", "shoulder")
                                              for s in SIDES] if r not in found]
    if missing:
        quad = any(n.lower().startswith(("front_", "hind_")) for n in rig.names)
        why = ("this is a quadruped: a human performer cannot drive it" if quad else
               "add them to the \"map\" of a JSON profile")
        raise ValueError(f"cannot map {', '.join(missing)} in {path}: {why}")
    rig.roles = found
    for s in SIDES:  # optional roles
        found.setdefault(f"toe.{s}", -1)
        found.setdefault(f"shoulder.{s}", -1)

    arm = found["shoulder.L"] if found["shoulder.L"] >= 0 else found["upper_arm.L"]
    chest = int(rig.parents[arm])
    rig.spine = ([rig.index(n) for n in profile["spine"]] if "spine" in profile
                 else chain(rig, found["hips"], chest))
    rig.neck = ([rig.index(n) for n in profile["neck"]] if "neck" in profile
                else chain(rig, rig.spine[-1] if rig.spine else found["hips"], found["head"])[:-1])
    curls = profile.get("fingers", {})
    closed = profile.get("grip_fingers", curls)
    for j, name in enumerate(rig.names):
        m = finger_bone(name)
        if m and m[0] in curls:
            rig.fingers[j] = float(curls[m[0]][m[1] - 1])
            rig.grip_fingers[j] = float(closed[m[0]][m[1] - 1])
    rig.limits = {**DEFAULTS, **profile.get("limits", {})}
    rig.sockets = profile.get("sockets", {})
    rig.profile = profile.get("name", "auto")
    return rig
