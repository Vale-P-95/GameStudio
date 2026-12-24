"""A clip of a .glb rig -> Motion (stage "rig"), for calibration and for gating game clips.

python -m tools.mocap.studio.clean.glb <file.glb> <clip> <out.npz>
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

from ..motion import Motion
from . import rig


def _audit():
    """The GLB reader of tools/audit/wren_motion_check.py (same sampling as the audit)."""
    path = Path(__file__).resolve().parents[3] / "audit" / "wren_motion_check.py"
    spec = importlib.util.spec_from_file_location("wren_motion_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load(path: str, clip: str, fps: float = 30.0) -> Motion:
    """Sample one animation; joints are the DEF- bones (or every node of a skin)."""
    audit = _audit()
    doc, blob = audit.read(path)
    sk = audit.Skeleton(doc)
    nodes = [i for i in sk.order if sk.nodes[i].get("name", "").startswith("DEF-")]
    if not nodes:
        nodes = [i for i in sk.order if i in set(doc["skins"][0]["joints"])]
    anim = next((a for a in doc["animations"] if a["name"] == clip), None)
    if anim is None:
        raise ValueError(f"no clip {clip!r} in {path}: {[a['name'] for a in doc['animations']]}")
    channels, end = [], 0.0
    for ch in anim["channels"]:
        s = anim["samplers"][ch["sampler"]]
        kind = ch["target"]["path"]
        if kind not in ("translation", "rotation", "scale"):
            continue
        times = audit.accessor(doc, blob, s["input"])[:, 0]
        values = audit.accessor(doc, blob, s["output"])
        if s.get("interpolation") == "CUBICSPLINE":
            values = values[1::3]
        channels.append((ch["target"]["node"], ["translation", "rotation", "scale"].index(kind), times, values))
        end = max(end, times[-1])
    rest = sk.world(sk.rest())
    frames = []
    for f in range(int(round(end * fps)) + 1):
        local = sk.rest()
        for node, slot, times, values in channels:
            local[node][slot] = audit.sample(times, values, f / fps, slot == 1)
        frames.append(sk.world(local))
    names = [sk.nodes[i]["name"] for i in nodes]
    parents = []
    for i in nodes:
        p = sk.parent.get(i)
        while p is not None and p not in nodes:
            p = sk.parent.get(p)
        parents.append(-1 if p is None else nodes.index(p))
    rest_R = np.array([audit.rot(rest[i]) for i in nodes])
    delta = np.array([[audit.rot(world[i]) @ rest_R[k].T for k, i in enumerate(nodes)] for world in frames])
    pos = np.array([[world[i][:3, 3] for i in nodes] for world in frames])
    rest_pos = np.array([rest[i][:3, 3] for i in nodes])
    T, J = pos.shape[:2]
    take = Motion(fps, names, np.array(parents), rest_pos, pos, rig.quats(delta), np.ones((T, J)),
                  np.zeros((T, 4), bool), meta={"stage": "rig", "source": f"{path}:{clip}"})
    take.validate()
    return take


if __name__ == "__main__":
    load(sys.argv[1], sys.argv[2]).save(sys.argv[3])
