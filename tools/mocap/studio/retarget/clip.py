"""Rig Motion <-> animated .glb, plus the sidecar description of the clip."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from ..motion import CONTACTS, Motion
from . import gltf
from .rig import load_rig, read_skeleton
from .solve import spans

PATHS = ("translation", "rotation", "scale")


def key_poses(take: Motion) -> list[int]:
    """The take's key poses; when it has none: ends, contact changes and pelvis extremes."""
    if len(take.keyposes):
        return [int(k) for k in take.keyposes]
    marks = {0, take.frames - 1}
    for column in take.contacts.T:
        for a, b in spans(column):
            marks.update((int(a), int(b)))
    hips = next((i for i, n in enumerate(take.names) if n.lower().endswith(("hips", "pelvis"))), 0)
    marks.update((int(take.pos[:, hips, 1].argmax()), int(take.pos[:, hips, 1].argmin())))
    return sorted(marks)


def sidecar(take: Motion, name: str) -> dict:
    """Duration, contacts and key pose times of a clip, in seconds."""
    at = lambda f: round(float(f) / take.fps, 4)
    meta = {k: v for k, v in take.meta.items() if k not in ("rigid_bones", "root_path")}
    return {"name": name, "fps": take.fps, "frames": take.frames, "duration": at(take.frames - 1),
            "contacts": {c: [[at(a), at(b)] for a, b in spans(take.contacts[:, i])] for i, c in enumerate(CONTACTS)},
            "keyposes": [{"frame": f, "time": at(f)} for f in key_poses(take)],
            "rigid_bones": take.meta.get("rigid_bones", []), "root_path": take.meta.get("root_path", []), "meta": meta}


def export_glb(take: Motion, skeleton: str, out: str, name: str = "", keep: bool = False) -> dict:
    """Write `skeleton` with the take as its animation (30 fps). Returns the sidecar, also saved next to it.

    Meshes, skins and textures are copied byte for byte. Other animations are dropped unless `keep`.
    """
    name = name or Path(out).stem
    _write_clips({name: take}, skeleton, out, keep)
    info = sidecar(take, name)
    Path(out).with_suffix(".json").write_text(json.dumps(info, indent=1))
    return info


def export_clips(takes: dict, skeleton: str, out: str, keep: bool = False) -> dict:
    """Like export_glb with several clips ({name: take}) in one file; sidecar {"clips": [...]}."""
    _write_clips(takes, skeleton, out, keep)
    info = {"clips": [sidecar(t, n) for n, t in takes.items()]}
    Path(out).with_suffix(".json").write_text(json.dumps(info, indent=1))
    return info


def _write_clips(takes: dict, skeleton: str, out: str, keep: bool) -> None:
    if Path(out).resolve() == Path(skeleton).resolve():
        raise ValueError("refusing to overwrite the skeleton file")
    rig = read_skeleton(skeleton)
    if not takes or any(rig.names != t.names for t in takes.values()):
        raise ValueError("the take was not made for this skeleton (joint names differ)")
    doc, blob = gltf.read(skeleton)
    doc = copy.deepcopy(doc)
    world = gltf.rest_world(doc)
    up = gltf.parents(doc)
    node_of = {n: j for j, n in enumerate(rig.nodes)}
    blob = bytearray(blob)

    def add(values: np.ndarray, kind: str, bounds: bool = False) -> int:
        blob.extend(b"\0" * (-len(blob) % 4))
        data = values.astype("<f4")
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": data.nbytes})
        blob.extend(data.tobytes())
        acc = {"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "count": len(data), "type": kind}
        if bounds:
            acc["min"], acc["max"] = [float(data.min())], [float(data.max())]
        doc["accessors"].append(acc)
        return len(doc["accessors"]) - 1

    anims = []
    for name, take in takes.items():
        T, J = take.frames, len(take.names)
        R = Rotation.from_quat(take.rot.reshape(-1, 4)).as_matrix().reshape(T, J, 3, 3)
        now = np.tile(np.eye(4), (T, J, 1, 1))
        for j, n in enumerate(rig.nodes):
            now[:, j, :3, :3] = R[:, j] @ world[n][:3, :3]
            now[:, j, :3, 3] = take.pos[:, j]

        times = add(np.arange(T, dtype=float) / take.fps, "SCALAR", True)
        samplers, channels = [], []
        for j, n in enumerate(rig.nodes):
            parent = up.get(n)
            if parent is None:
                local = now[:, j]
            else:
                base = now[:, node_of[parent]] if parent in node_of else np.broadcast_to(world[parent], (T, 4, 4))
                local = np.linalg.inv(base) @ now[:, j]
            q = Rotation.from_matrix(gltf.orthonormal(local[:, :3, :3])).as_quat()
            for f in range(1, T):
                if q[f] @ q[f - 1] < 0:
                    q[f] = -q[f]
            for path, values, kind in (("translation", local[:, :3, 3], "VEC3"), ("rotation", q, "VEC4")):
                samplers.append({"input": times, "output": add(values, kind), "interpolation": "LINEAR"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": n, "path": path}})
        anims.append({"name": name, "samplers": samplers, "channels": channels})
    old = [a for a in doc.get("animations", []) if a.get("name") not in takes] if keep else []
    doc["animations"] = old + anims
    doc, data = gltf.prune(doc, bytes(blob))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    gltf.write(out, doc, data)


def animations(path: str) -> list[str]:
    """Names of the clips in a .glb."""
    doc, _ = gltf.read(path)
    return [a.get("name", f"anim{i}") for i, a in enumerate(doc.get("animations", []))]


def import_glb(path: str, clip: str = "", fps: float = 30.0, profile: str | None = None) -> Motion:
    """An existing clip of a .glb as a rig Motion, sampled at `fps`."""
    doc, blob = gltf.read(path)
    anims = doc.get("animations", [])
    names = [a.get("name", f"anim{i}") for i, a in enumerate(anims)]
    if not anims or (clip and clip not in names) or (not clip and len(anims) > 1):
        raise ValueError(f"choose a clip among: {', '.join(names) or 'none'}")
    anim = anims[names.index(clip) if clip else 0]
    try:
        rig = load_rig(path, profile)
    except ValueError:
        rig = read_skeleton(path)  # quadrupeds can still be measured and edited

    channels, end, start = [], 0.0, np.inf
    for ch in anim["channels"]:
        s = anim["samplers"][ch["sampler"]]
        target = ch["target"]
        if target["path"] not in PATHS or "node" not in target:
            continue
        times = gltf.accessor(doc, blob, s["input"])[:, 0]
        values = gltf.accessor(doc, blob, s["output"])
        mode = s.get("interpolation", "LINEAR")
        if mode == "CUBICSPLINE":
            values = values[1::3]
        channels.append((target["node"], PATHS.index(target["path"]), times, values, mode))
        end, start = max(end, times[-1]), min(start, times[0])
    T = int(round((end - start) * fps)) + 1
    clock = start + np.arange(T) / fps

    nodes = doc["nodes"]
    up = gltf.parents(doc)
    local = {}
    for i, n in enumerate(nodes):
        local[i] = [np.tile(n.get("translation", [0, 0, 0]), (T, 1)).astype(float),
                    np.tile(n.get("rotation", [0, 0, 0, 1]), (T, 1)).astype(float),
                    np.tile(n.get("scale", [1, 1, 1]), (T, 1)).astype(float)]
    for node, slot, times, values, mode in channels:
        k = np.clip(np.searchsorted(times, clock, "right") - 1, 0, max(len(times) - 2, 0))
        nxt = np.minimum(k + 1, len(times) - 1)
        span = np.maximum(times[nxt] - times[k], 1e-9)
        w = np.clip((clock - times[k]) / span, 0, 1)[:, None]
        if mode == "STEP":
            w = (w >= 1).astype(float)
        a, b = values[k], values[nxt]
        if slot == 1:
            b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b)
        out = a + (b - a) * w
        if slot == 1:
            out /= np.linalg.norm(out, axis=1, keepdims=True)
        local[node][slot] = out

    world = {}
    for i in gltf.node_order(doc):
        t, q, s = local[i]
        m = np.tile(np.eye(4), (T, 1, 1))
        m[:, :3, :3] = Rotation.from_quat(q).as_matrix() * s[:, None, :]
        m[:, :3, 3] = t
        if "matrix" in nodes[i]:
            m[:] = gltf.local_matrix(nodes[i])
        world[i] = world[up[i]] @ m if i in up else m

    J = len(rig.names)
    rest = gltf.rest_world(doc)
    pos = np.stack([world[n][:, :3, 3] for n in rig.nodes], 1)
    D = np.stack([gltf.orthonormal(world[n][:, :3, :3]) @ gltf.orthonormal(rest[n][:3, :3]).T
                  for n in rig.nodes], 1)
    rot = Rotation.from_matrix(D.reshape(-1, 3, 3)).as_quat().reshape(T, J, 4)
    for f in range(1, T):
        rot[f][(rot[f] * rot[f - 1]).sum(1) < 0] *= -1

    # feet: near the ground and, unless the clip walks on the spot, not moving
    contacts = np.zeros((T, len(CONTACTS)), bool)
    hips = rig.roles.get("hips")
    in_place = hips is None or np.ptp(pos[:, hips][:, [0, 2]], axis=0).max() < 0.5
    for i, side in enumerate("LR"):
        j = rig.roles.get(f"toe.{side}", -1)
        if j < 0:
            j = rig.roles.get(f"foot.{side}", -1)
        if j < 0:
            continue
        step = np.diff(pos[:, j], axis=0, prepend=pos[:1, j]) * fps
        low = pos[:, j, 1] < rig.rest_pos[j, 1] + max(0.025, 0.5 * rig.rest_pos[j, 1])
        still = np.abs(step[:, 1]) < 0.3 if in_place else np.linalg.norm(step, axis=1) < 0.5
        contacts[:, i] = low & still
    take = Motion(fps, list(rig.names), rig.parents.copy(), rig.rest_pos.copy(), pos, rot, np.ones((T, J)),
                  contacts, meta={"stage": "rig", "skeleton": path, "profile": rig.profile, "source": path,
                                  "clip": anim.get("name", ""), "from": "glb",
                                  "note": "contacts are estimated from foot height and speed"})
    _restore(take, path, anim.get("name", ""))
    take.validate()
    return take


def _restore(take: Motion, path: str, name: str) -> None:
    """Grips, contacts and key poses saved next to the .glb by export, when present."""
    side = Path(path).with_suffix(".json")
    if not side.exists():
        return
    data = json.loads(side.read_text())
    info = next((c for c in data.get("clips", [data]) if c.get("name") == name), None)
    if not info or info.get("frames") != take.frames:
        return
    take.meta.update(info.get("meta", {}))
    take.meta.update({"stage": "rig", "source": path, "clip": name, "root_path": info.get("root_path", [])})
    for i, c in enumerate(CONTACTS):
        take.contacts[:, i] = False
        for a, b in info["contacts"].get(c, []):
            take.contacts[int(round(a * take.fps)):int(round(b * take.fps)) + 1, i] = True
    take.keyposes = np.array([k["frame"] for k in info.get("keyposes", [])], int)
