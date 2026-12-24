"""Riscrive le animazioni di un GLB già finito con le clip del motore, senza passare da Blender: pelle, texture e materiali restano identici.

Uso: python applica_clip.py --glb hodag_rigged.glb --npz hodag.npz --modulo clip_quadrupede --config hodag_rig.toml --out nuovo.glb
Per le creature a due gambe (`clip_incontri.py` e simili, che salvano le pose): `--pose kappa_clip.npz` al posto di modulo e config,
con `--npz` i pesi da cui è nato lo scheletro.
Si sostituiscono solo le clip che il file contiene già; `--clip Walk,Run` ne sceglie alcune, `--aggiungi TiredRun` ne mette di nuove. Lo scheletro del GLB e quello del
`npz` devono coincidere: lo script lo controlla e si ferma se un osso è spostato di più di 2 mm.
"""

import argparse
import importlib
import json
import os
import struct
import sys
import tomllib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import motore  # noqa: E402
import clip_piccolo_popolo  # noqa: E402
from scipy.spatial.transform import Rotation  # noqa: E402

FPS = 60
TO_GLTF = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)  # Blender ha Z in alto, glTF ha Y in alto


class Posed:
    """Scheletro e clip già calcolati da `movimento.py`: rotazioni D_<clip>, bacino B_<clip>, ciclo C_<clip>."""

    def __init__(self, bones, path):
        body, data = clip_piccolo_popolo.corpo_da(bones), np.load(path)
        self.names, self.data = body.nomi, data
        self.i = {n: k for k, n in enumerate(self.names)}
        self.P = [self.i[body.padre[n]] if body.padre[n] else -1 for n in self.names]
        self.H = np.array([body.testa[n] for n in self.names])

    def clips(self):
        return [Take(self, k[2:]) for k in self.data.files if k.startswith("D_")]

    @staticmethod
    def solve(pose):
        return pose


class Take:
    def __init__(self, sk, name):
        self.sk, self.name = sk, name
        self.turn, self.hips, self.loop = sk.data["D_" + name], sk.data["B_" + name], bool(sk.data["C_" + name])

    def frames(self, _fps):
        return len(self.turn) if self.loop else len(self.turn) - 1  # il ciclo si chiude ripetendo la prima posa

    def pose(self, t):
        f, sk = round(t * FPS) % len(self.turn), self.sk
        turn, place = self.turn[f].astype(float), np.zeros((len(sk.names), 3))
        for k, p in enumerate(sk.P):
            if sk.names[k] == "hips":
                place[k] = self.hips[f]
            else:
                place[k] = place[p] + turn[p] @ (sk.H[k] - sk.H[p]) if p >= 0 else sk.H[k]
        return turn, place


def read_glb(path):
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def write_glb(path, doc, chunks):
    blob = b"".join(chunks)
    doc["buffers"] = [{"byteLength": len(blob)}]
    text = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)))
        fh.write(struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def rest_pose(doc):
    """Rotazione e posizione globali di riposo di ogni nodo, e il padre."""
    nodes = doc["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    done = {}

    def at(i):
        if i not in done:
            n = nodes[i]
            rot = Rotation.from_quat(n.get("rotation", [0, 0, 0, 1])).as_matrix()
            pos = np.array(n.get("translation", [0, 0, 0]), float)
            if i in parent:
                up, base = at(parent[i])
                rot, pos = up @ rot, base + up @ pos
            done[i] = (rot, pos)
        return done[i]

    return {i: at(i) for i in range(len(nodes))}, parent


def tracks(sk, clip, bone, rest, parent):
    """Per ogni osso le rotazioni (quaternioni) e le posizioni locali, un fotogramma ogni sessantesimo."""
    count = clip.frames(FPS) + 1
    world = [sk.solve(clip.pose(f / FPS))[:2] for f in range(count)]
    turn = np.array([w[0] for w in world])
    place = np.array([w[1] for w in world]) @ TO_GLTF.T
    out = {}
    for name, node in bone.items():
        k = sk.i[name]
        glob = TO_GLTF @ turn[:, k] @ TO_GLTF.T @ rest[node][0]
        up = parent.get(node)
        p = sk.P[k]
        if p >= 0:
            up_rot = TO_GLTF @ turn[:, p] @ TO_GLTF.T @ rest[up][0]
            up_pos = place[:, p]
        else:
            up_rot, up_pos = (np.repeat(a[None], count, 0) for a in rest.get(up, (np.eye(3), np.zeros(3))))
        q = Rotation.from_matrix(np.einsum("fji,fjk->fik", up_rot, glob)).as_quat()
        flip = np.cumprod(np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1))
        q[1:] *= flip[:, None]
        out[node] = (q, np.einsum("fji,fj->fi", up_rot, place[:, k] - up_pos))
    return count, out


def main():
    p = argparse.ArgumentParser()
    for name in ("glb", "npz", "out"):
        p.add_argument("--" + name, required=True)
    for name in ("modulo", "config", "pose"):
        p.add_argument("--" + name)
    p.add_argument("--clip", default="")
    p.add_argument("--aggiungi", default="")
    a = p.parse_args()
    doc, blob = read_glb(a.glb)
    sk = Posed(a.npz, a.pose) if a.pose else motore.Skeleton.load(a.npz)
    rest, parent = rest_pose(doc)
    bone = {n["name"]: i for i, n in enumerate(doc["nodes"]) if n.get("name") in sk.i}
    gap = max(float(np.abs(rest[i][1] - TO_GLTF @ sk.H[sk.i[n]]).max()) for n, i in bone.items())
    if len(bone) != len(sk.names) or gap > 0.002:
        sys.exit(f"scheletro diverso: {len(bone)}/{len(sk.names)} ossa, scarto {gap:.4f} m")
    here = {x["name"] for x in doc["animations"]}
    doc["animations"] += [{"name": n, "samplers": [], "channels": []} for n in a.aggiungi.split(",") if n and n not in here]
    wanted = {x["name"] for x in doc["animations"]} & (set(a.clip.split(",")) if a.clip else {x["name"] for x in doc["animations"]})
    if a.pose:
        made = sk.clips()
    else:
        with open(a.config, "rb") as fh:
            made = importlib.import_module(a.modulo).clips(sk, tomllib.load(fh).get("clips", {}))
    clips = {c.name: c for c in made if c.name in wanted}

    views, chunks, size = [], [], 0

    def store(raw, **extra):
        nonlocal size
        raw = bytes(raw) + b"\0" * (-len(raw) % 4)
        views.append({"buffer": 0, "byteOffset": size, "byteLength": len(raw), **extra})
        chunks.append(raw)
        size += len(raw)
        return len(views) - 1

    def read_by(rewritten):  # più clip possono condividere gli stessi tempi
        return {t[k] for x in doc["animations"] if (x["name"] in clips) == rewritten for t in x["samplers"] for k in ("input", "output")}

    used = read_by(True) - read_by(False)
    keep = [i for i in range(len(doc["accessors"])) if i not in used]
    old_views = doc["bufferViews"]
    moved = {}
    for owner in [doc["accessors"][i] for i in keep] + doc.get("images", []):
        v = owner.get("bufferView")
        if v is None:
            continue
        if v not in moved:
            o = old_views[v]
            start = o.get("byteOffset", 0)
            moved[v] = store(blob[start : start + o["byteLength"]], **{k: o[k] for k in ("byteStride", "target") if k in o})
        owner["bufferView"] = moved[v]
    index = {old: new for new, old in enumerate(keep)}
    accessors = [doc["accessors"][i] for i in keep]

    def accessor(values, kind):
        v = np.asarray(values, np.float32)
        acc = {"bufferView": store(v.tobytes()), "componentType": 5126, "count": len(v), "type": kind}
        if kind == "SCALAR":
            acc.update(min=[float(v.min())], max=[float(v.max())])
        accessors.append(acc)
        return len(accessors) - 1

    for mesh in doc["meshes"] if "meshes" in doc else []:
        for prim in mesh["primitives"]:
            for group in [prim["attributes"], *prim.get("targets", [])]:
                for k in group:
                    group[k] = index[group[k]]
            if "indices" in prim:
                prim["indices"] = index[prim["indices"]]
    for skin in doc.get("skins", []):
        if "inverseBindMatrices" in skin:
            skin["inverseBindMatrices"] = index[skin["inverseBindMatrices"]]
    for anim in doc["animations"]:
        if anim["name"] not in clips:
            for s in anim["samplers"]:
                s["input"], s["output"] = index[s["input"]], index[s["output"]]
            continue
        count, data = tracks(sk, clips[anim["name"]], bone, rest, parent)
        times = accessor(np.arange(count) / FPS, "SCALAR")
        anim["samplers"], anim["channels"] = [], []
        for node, (q, loc) in data.items():
            still = np.abs(loc - loc[0]).max() < 1e-5 and np.abs(loc[0] - doc["nodes"][node].get("translation", [0, 0, 0])).max() < 1e-4
            for path, values, kind in (("rotation", q, "VEC4"), ("translation", loc, "VEC3")):
                if path == "translation" and still:
                    continue
                anim["samplers"].append({"input": times, "interpolation": "LINEAR", "output": accessor(values, kind)})
                anim["channels"].append({"sampler": len(anim["samplers"]) - 1, "target": {"node": node, "path": path}})
    doc["accessors"], doc["bufferViews"] = accessors, views
    write_glb(a.out, doc, chunks)
    print("CLIP", sorted(clips), "invariate", sorted({x["name"] for x in doc["animations"]} - set(clips)))


if __name__ == "__main__":
    main()
