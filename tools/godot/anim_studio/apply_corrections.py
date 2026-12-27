"""Applica un file di correzioni del pannello (.corrections.json) a un Motion npz o a un GLB.

python apply_corrections.py corr.json --motion in.npz out.npz
python apply_corrections.py corr.json --glb in.glb out.glb
python apply_corrections.py --hints motion.npz out.hints.json   (pose chiave, contatti, parti non viste)

Solo numpy (oltre a tools/mocap/studio/motion.py). Formato e regole: README.md.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CONTACTS = ("foot_l", "foot_r", "hand_l", "hand_r")
FPS = 30.0
PATHS = {"rotation": "r", "translation": "t", "scale": "s"}

# nomi della cattura (SOMA) per le ossa del rig di gioco
ALIAS = {"DEF-hips": "Hips", "DEF-spine.001": "Spine1", "DEF-spine.002": "Spine2", "DEF-spine.003": "Chest",
         "DEF-neck": "Neck1", "DEF-head": "Head"}
for _side, _t in (("Left", "L"), ("Right", "R")):
    for _src, _dst in (("Shoulder", "shoulder"), ("Arm", "upper_arm"), ("ForeArm", "forearm"), ("Hand", "hand"),
                       ("Leg", "thigh"), ("Shin", "shin"), ("Foot", "foot"), ("ToeBase", "toe")):
        ALIAS[f"DEF-{_dst}.{_t}"] = _side + _src


# ---- quaternioni (x, y, z, w) -------------------------------------------------------------
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0)
    bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def qinv(q):
    return np.asarray(q, float) * [-1, -1, -1, 1]


def qnorm(q):
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def slerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.asarray(t, float)[..., None]
    dot = (a * b).sum(-1, keepdims=True)
    b = np.where(dot < 0, -b, b)
    ang = np.arccos(np.clip(np.abs(dot), 0, 1))
    s = np.sin(ang)
    near = s < 1e-6
    safe = np.where(near, 1.0, s)
    wa = np.where(near, 1 - t, np.sin((1 - t) * ang) / safe)
    wb = np.where(near, t, np.sin(t * ang) / safe)
    return qnorm(wa * a + wb * b)


def qrot(q, v):
    p = np.concatenate([v, np.zeros(v.shape[:-1] + (1,))], -1)
    return qmul(qmul(q, p), qinv(q))[..., :3]


# ---- ritmo e pesi -------------------------------------------------------------------------
def anchors(corr: dict, frames: int) -> list:
    """Ancore (sorgente, clip) complete, per una ripresa di `frames` fotogrammi."""
    a = [(float(s), int(c)) for s, c in (str(w).split(":") for w in corr.get("warps", []))]
    a.sort(key=lambda x: x[1])
    last = frames - 1
    if not a:
        return [(0.0, 0), (float(last), last)]
    if a[0][0] > 0 and a[0][1] > 0:
        a.insert(0, (0.0, 0))
    src, out = a[-1]
    if src < last - 1e-6:
        a.append((float(last), last if out < last else out + int(round(last - src))))
    if a[-1][0] > last + 1e-6:
        raise ValueError(f"le ancore arrivano al fotogramma {a[-1][0]}, la ripresa ne ha {frames}")
    if any(b[0] <= x[0] or b[1] <= x[1] for x, b in zip(a, a[1:])):
        raise ValueError("ancore del ritmo non crescenti")
    return a


def source_frames(corr: dict, frames: int) -> np.ndarray:
    """Per ogni fotogramma della clip corretta, il fotogramma sorgente (frazionario)."""
    a = anchors(corr, frames)
    return np.clip(np.interp(np.arange(a[-1][1] + 1), [x[1] for x in a], [x[0] for x in a]), 0, frames - 1)


def weights(frames: int, center: float, falloff: float) -> np.ndarray:
    d = np.abs(np.arange(frames) - center)
    w = 0.5 * (1 + np.cos(np.pi * d / (falloff + 1)))
    w[d >= falloff + 1] = 0
    w[d < 1e-6] = 1
    return w


def resample(values: np.ndarray, src: np.ndarray, quat: bool) -> np.ndarray:
    """values [T,...] campionati ai fotogrammi frazionari src."""
    a = np.floor(src + 1e-6).astype(int)
    b = np.minimum(a + 1, len(values) - 1)
    w = np.clip(src - a, 0, 1).reshape((-1,) + (1,) * (values.ndim - 2))
    if quat:
        return slerp(values[a], values[b], w)
    return values[a] * (1 - w[..., None]) + values[b] * w[..., None]


def _marks(mask: np.ndarray, items: list, key: str, column) -> np.ndarray:
    for m in items:
        j = column(m[key])
        if j is not None:
            mask[max(int(m["from"]), 0):int(m["to"]) + 1, j] = bool(m["value"])
    return mask


# ---- Motion -------------------------------------------------------------------------------
def motion_joint(names: list, bone: str):
    for name in (bone, ALIAS.get(bone)):
        if name in names:
            return names.index(name)
    return None


def apply_motion(corr: dict, take):
    """Restituisce una copia corretta di un Motion (tools/mocap/studio/motion.py)."""
    pos, rot = take.pos.astype(float).copy(), take.rot.astype(float).copy()
    t, joints = pos.shape[:2]
    parents = [int(p) for p in take.parents]
    skipped = []
    for o in corr.get("offsets", []):
        j = motion_joint(take.names, o["bone"])
        if j is None:
            skipped.append(o["bone"])
            continue
        w = weights(t, o["frame"], o["falloff"])
        parent = rot[:, parents[j]] if parents[j] >= 0 else np.tile([0, 0, 0, 1.0], (t, 1))
        frame = qmul(parent, o.get("parent_rest", [0, 0, 0, 1]))  # orientamento mondo del genitore
        local = slerp(np.tile([0, 0, 0, 1.0], (t, 1)), np.tile(o["quat"], (t, 1)), w)
        delta = qnorm(qmul(qmul(frame, local), qinv(frame)))
        below = [j]
        for k in range(joints):  # discendenti
            p = parents[k]
            while p >= 0 and p != j:
                p = parents[p]
            if p == j:
                below.append(k)
        pivot = pos[:, j].copy()
        for k in below:
            rot[:, k] = qnorm(qmul(delta, rot[:, k]))
            pos[:, k] = pivot + qrot(delta, pos[:, k] - pivot)
    contacts = _marks(take.contacts.astype(bool).copy(), corr.get("contacts", []), "limb",
                      lambda n: CONTACTS.index(n) if n in CONTACTS else None)
    conf = take.conf.astype(float).copy()
    for m in corr.get("hidden", []):
        j = motion_joint(take.names, m["bone"])
        if j is not None:
            conf[max(int(m["from"]), 0):int(m["to"]) + 1, j] = 0.0 if m["value"] else 1.0
    src = source_frames(corr, t)
    near = np.round(src).astype(int)
    out = copy.copy(take)
    out.pos = resample(pos, src, False)
    out.rot = resample(rot, src, True)
    out.conf = conf[near]
    out.contacts = contacts[near]
    out.keyposes = np.array([k for k in corr.get("keyposes", []) if k < len(src)], int)
    out.meta = dict(take.meta, corrections={"clip": corr.get("clip"), "warps": corr.get("warps", [])},
                    skipped_bones=sorted(set(skipped)))
    out.validate()
    return out


# ---- GLB ----------------------------------------------------------------------------------
def read_glb(path: str):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"glTF":
        raise ValueError(f"non è un GLB: {path}")
    at, doc, blob = 12, None, b""
    while at < len(data):
        n, kind = struct.unpack_from("<II", data, at)
        chunk = data[at + 8:at + 8 + n]
        if kind == 0x4E4F534A:
            doc = json.loads(chunk)
        elif kind == 0x004E4942:
            blob = chunk
        at += 8 + n
    return doc, bytearray(blob)


def accessor(doc, blob, index: int) -> np.ndarray:
    a = doc["accessors"][index]
    v = doc["bufferViews"][a["bufferView"]]
    width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    kind, scale = {5120: ("i1", 127), 5121: ("u1", 255), 5122: ("<i2", 32767), 5123: ("<u2", 65535),
                   5126: ("<f4", 1)}[a["componentType"]]
    size = np.dtype(kind).itemsize
    stride = v.get("byteStride", width * size)
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    rows = [np.frombuffer(blob, kind, width, start + i * stride) for i in range(a["count"])]
    out = np.array(rows, float)
    return np.maximum(out / scale, -1) if scale != 1 else out


def bake(doc, blob, anim: dict):
    duration = max(accessor(doc, blob, s["input"])[-1, 0] for s in anim["samplers"])
    frames = int(round(duration * FPS)) + 1
    grid = np.arange(frames) / FPS
    tracks = {}
    for c in anim["channels"]:
        key = PATHS.get(c["target"]["path"])
        if key is None:
            continue
        s = anim["samplers"][c["sampler"]]
        times = accessor(doc, blob, s["input"])[:, 0]
        values = accessor(doc, blob, s["output"])
        mode = s.get("interpolation", "LINEAR")
        if mode == "CUBICSPLINE":
            values = values[1::3]
        if key == "r":
            values = qnorm(values)
        k = np.clip(np.searchsorted(times, grid + 1e-5, side="right") - 1, 0, len(times) - 1)
        n = np.minimum(k + 1, len(times) - 1)
        span = np.where(n > k, times[n] - times[k], 1.0)
        w = np.clip((grid - times[k]) / span, 0, 1) * (n > k) * (mode != "STEP")
        baked = slerp(values[k], values[n], w) if key == "r" else values[k] + (values[n] - values[k]) * w[:, None]
        tracks.setdefault(c["target"]["node"], {})[key] = baked
    return frames, tracks


def apply_glb(corr: dict, source: str, target: str) -> None:
    """Scrive in `target` una copia di `source` con la clip corretta."""
    check_target(source, target)
    doc, blob = read_glb(source)
    names = [n.get("name", f"node{i}") for i, n in enumerate(doc["nodes"])]
    anims = doc.get("animations", [])
    match = [a for i, a in enumerate(anims) if a.get("name", f"anim{i}") == corr.get("clip")]
    if not match:
        raise ValueError(f"clip '{corr.get('clip')}' assente in {source}: {[a.get('name') for a in anims]}")
    anim = match[0]
    frames, tracks = bake(doc, blob, anim)
    if corr.get("source_frames", frames) != frames:
        raise ValueError(f"correzioni per {corr['source_frames']} fotogrammi, la clip ne ha {frames}")
    for o in corr.get("offsets", []):
        if o["bone"] not in names:
            continue
        node = names.index(o["bone"])
        track = tracks.setdefault(node, {})
        if "r" not in track:
            track["r"] = np.tile(doc["nodes"][node].get("rotation", [0, 0, 0, 1.0]), (frames, 1))
        w = weights(frames, o["frame"], o["falloff"])
        local = slerp(np.tile([0, 0, 0, 1.0], (frames, 1)), np.tile(o["quat"], (frames, 1)), w)
        track["r"] = qnorm(qmul(local, track["r"]))
    src = source_frames(corr, frames)

    def add(values: np.ndarray, kind: str) -> int:
        blob.extend(b"\0" * (-len(blob) % 4))
        raw = values.astype("<f4").tobytes()
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)})
        blob.extend(raw)
        acc = {"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "count": len(values), "type": kind}
        if kind == "SCALAR":
            acc.update(min=[float(values[0])], max=[float(values[-1])])
        doc["accessors"].append(acc)
        return len(doc["accessors"]) - 1

    times = add((np.arange(len(src)) / FPS).astype("<f4"), "SCALAR")
    channels, samplers = [], []
    for c in anim["channels"]:
        if c["target"]["path"] not in PATHS:
            samplers.append(anim["samplers"][c["sampler"]])
            channels.append({"sampler": len(samplers) - 1, "target": c["target"]})
    for node, track in tracks.items():
        for path, key in PATHS.items():
            if key not in track:
                continue
            out = resample(track[key][:, None], src, key == "r")[:, 0]
            samplers.append({"input": times, "output": add(out, "VEC4" if key == "r" else "VEC3"),
                             "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})
    anim["channels"], anim["samplers"] = channels, samplers
    blob.extend(b"\0" * (-len(blob) % 4))
    doc["buffers"][0]["byteLength"] = len(blob)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(target, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
        f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
        f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))


def check_target(source: str, target: str) -> None:
    """Mai sopra il file di partenza, mai dentro gli asset del gioco."""
    real = os.path.realpath(target)
    if real == os.path.realpath(source):
        raise ValueError("l'uscita coincide con il file di partenza")
    if (real + os.sep).lower().startswith((os.path.join(REPO, "assets") + os.sep).lower()):
        raise ValueError("non scrivo dentro assets/ del gioco: scegli un'altra cartella")


def hints(take) -> dict:
    """Pose chiave, contatti e parti non viste di un Motion, per il pannello."""
    back = {v: k for k, v in ALIAS.items()}

    def spans(mask):
        edges = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
        return [(int(a), int(b) - 1) for a, b in zip(edges[::2], edges[1::2])]

    hidden = take.hidden()
    return {"frames": take.frames, "keyposes": [int(k) for k in take.keyposes],
            "contacts": [{"limb": n, "from": a, "to": b, "value": True}
                         for i, n in enumerate(CONTACTS) for a, b in spans(take.contacts[:, i])],
            "hidden": [{"bone": back.get(n, n), "from": a, "to": b, "value": True}
                       for j, n in enumerate(take.names) if back.get(n, n).startswith("DEF-")
                       for a, b in spans(hidden[:, j])]}


def load_motion(path: str):
    if REPO not in sys.path:
        sys.path.append(REPO)
    from tools.mocap.studio.motion import Motion
    return Motion.load(path)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corrections", nargs="?")
    ap.add_argument("--motion", nargs=2, metavar=("IN", "OUT"))
    ap.add_argument("--glb", nargs=2, metavar=("IN", "OUT"))
    ap.add_argument("--hints", nargs=2, metavar=("IN", "OUT"))
    args = ap.parse_args(argv)
    if args.hints:
        check_target(*args.hints)
        with open(args.hints[1], "w", encoding="utf-8") as f:
            json.dump(hints(load_motion(args.hints[0])), f)
    if not (args.motion or args.glb):
        if not args.hints:
            ap.error("serve --motion, --glb o --hints")
        return
    if not args.corrections:
        ap.error("manca il file di correzioni")
    with open(args.corrections, encoding="utf-8") as f:
        corr = json.load(f)
    if args.motion:
        check_target(*args.motion)
        apply_motion(corr, load_motion(args.motion[0])).save(args.motion[1])
    if args.glb:
        apply_glb(corr, *args.glb)


if __name__ == "__main__":
    main()
