"""Scheletro dell'Orochi con le teste nuove: ogni collo muove solo la sua mesh, quindi la pelle fra due colli non si tira più.

Uso: python orochi_scheletro.py orochi_bocca.blend curve.json orochi_chains.json uscita.blend   (con il modulo bpy)
Ossa: root, hips, spine_01, chest; per ogni collo `neck_N_01..10`, `neck_N_head`, `neck_N_jaw`, `neck_N_tongue_1/2`; code `tail_N_01..`.
Pesi dei colli lungo la curva del collo (due ossa per vertice, passaggio morbido); corpo e code con `rig_chains.segment_weights`.
"""

import json
import os
import sys

import bpy  # prima di bmesh: con il modulo bpy è lui a renderlo disponibile
import bmesh  # noqa: I001
import numpy as np
import trimesh

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5, "tools", "creature_pipeline", "blender"))
import rig_chains  # noqa: E402

NECK = 10
FANG_VERTS = 14 * 15  # lati per anelli delle zanne grandi in orochi_bocca.py


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def resample(p, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = np.linspace(0, s[-1], n)
    return np.stack([np.interp(at, s, p[:, k]) for k in range(3)], 1)


def world(ob):
    v = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", v)
    m = np.array(ob.matrix_world)
    return v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def along(points, curve):
    """Ascissa della curva più vicina a ogni punto; oltre le estremità continua in linea retta."""
    d = np.diff(curve, axis=0)
    ln = np.linalg.norm(d, axis=1)
    s0 = np.r_[0, np.cumsum(ln)[:-1]]
    best, out = np.full(len(points), 1e18), np.zeros(len(points))
    for k in range(len(d)):
        t = ((points - curve[k]) @ d[k]) / ln[k] ** 2
        t = np.clip(t, -9 if k == 0 else 0, 9 if k == len(d) - 1 else 1)
        e = np.linalg.norm(points - curve[k] - t[:, None] * d[k], axis=1)
        m = e < best
        best[m], out[m] = e[m], s0[k] + t[m] * ln[k]
    return out


def paint(ob, arm, names, W):
    ob.vertex_groups.clear()
    for k, n in enumerate(names):
        g = ob.vertex_groups.new(name=n)
        for i in np.nonzero(W[:, k] > 0.004)[0]:
            g.add([int(i)], float(W[i, k]), "REPLACE")
    ob.parent = arm
    ob.modifiers.new("Armature", "ARMATURE").object = arm


def split_fangs(ob, n):
    """Le quattro zanne grandi diventano `Fangs_<n>`: nel gioco si nascondono quando la testa le perde (parti rompibili)."""
    me = ob.data
    tris = np.empty(len(me.polygons) * 3, np.int32)
    me.polygons.foreach_get("vertices", tris)
    tris = tris.reshape(-1, 3)
    mat = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mat)
    inner = np.nonzero(mat == mat.max())[0]
    shells = trimesh.graph.connected_components(trimesh.graph.face_adjacency(tris[inner]), nodes=np.arange(len(inner)), min_len=1)
    sizes = np.array([len(np.unique(tris[inner[c]])) for c in shells])
    fangs = np.zeros(len(me.vertices), bool)
    for k in np.nonzero(sizes == FANG_VERTS)[0]:
        fangs[tris[inner[shells[k]]]] = True
    print("testa", n, "zanne", int((sizes == FANG_VERTS).sum()))
    part = ob.copy()
    part.data, part.name = me.copy(), f"Fangs_{n}"
    bpy.context.collection.objects.link(part)
    for o, drop in ((part, ~fangs), (ob, fangs)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(drop)[0]], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
    kept = part.data.materials[int(mat.max())]
    part.data.materials.clear()
    part.data.materials.append(kept)
    part.data.polygons.foreach_set("material_index", np.zeros(len(part.data.polygons), np.int32))


def main():
    blend, curves, chains, out = sys.argv[1:5]
    bpy.ops.wm.open_mainfile(filepath=blend)
    data = np.load(blend.replace(".blend", ".npz"))
    with open(curves) as fh:
        necks = json.load(fh)["colli"]
    with open(chains) as fh:
        spec = json.load(fh)
    hinge = data["hinge"]
    joints = {}
    for n in range(1, 9):
        M, t = data[f"M{n}"], data[f"t{n}"]
        put = lambda p: M @ np.asarray(p, float) + t  # noqa: E731
        base = np.array(necks[n - 1]["intero"], float)
        skull = put((0, 0.56, 0.08))  # attacco del cranio: la mesh è rigida da qui in avanti
        keep = np.linalg.norm(base - skull, axis=1)
        base = np.concatenate([base[: max(3, int(keep.argmin()))], skull[None]])
        pts = resample(resample(base, 200), NECK + 1)
        joints[n] = {
            "neck": pts,
            "head": put((0, 0.53, 1.12)),
            "jaw": (put(hinge), put((0, 0.36, 1.05))),
            "tongue": [put((0, 0.43, 0.34)), put((0, 0.37, 0.72)), put((0, 0.36, 1.02))],
        }
        spec["chains"][f"neck_{n}"] = {"points": pts.tolist(), "head": [pts[-1].tolist(), joints[n]["head"].tolist()]}
    body = bpy.data.objects["orochi"]
    arm = rig_chains.build(spec, body)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones

    def bone(name, a, b, parent):
        e = eb.new(name)
        e.head, e.tail = a, b
        x = np.cross((1, 0, 0), np.asarray(b) - np.asarray(a))
        e.align_roll(x)
        e.parent = eb[parent]

    for n in range(1, 9):
        j = joints[n]
        bone(f"neck_{n}_jaw", *j["jaw"], f"neck_{n}_head")
        bone(f"neck_{n}_tongue_1", j["tongue"][0], j["tongue"][1], f"neck_{n}_jaw")
        bone(f"neck_{n}_tongue_2", j["tongue"][1], j["tongue"][2], f"neck_{n}_tongue_1")
    bpy.ops.object.mode_set(mode="OBJECT")
    # corpo: solo ossa del corpo e delle code
    for b in arm.data.bones:
        b.use_deform = b.name != "root" and not b.name.startswith("neck_")
    print("corpo", rig_chains.bind_segments(arm, body, 1.6, 3)["check"].get("pass"))
    for b in arm.data.bones:
        b.use_deform = b.name != "root"
    for n in range(1, 9):
        pts = joints[n]["neck"]
        step = np.linalg.norm(np.diff(pts, axis=0), axis=1).mean()
        names = [f"neck_{n}_{k:02d}" for k in range(1, NECK + 1)] + [f"neck_{n}_{x}" for x in ("head", "jaw", "tongue_1", "tongue_2")]
        names.append(arm.data.bones[names[0]].parent.name)
        M, t = data[f"M{n}"], data[f"t{n}"]
        for ob in (bpy.data.objects[f"orochi_Collo_{n}"], bpy.data.objects[f"orochi_Testa_{n}"]):
            P = world(ob)
            u = along(P, pts) / step - 0.5  # posizione in ossa: 0 = mezzo del primo osso
            root = 1 - ramp(u, -0.2, 1.6)  # la base del collo resta ferma nel muschio insieme al dorso
            W = np.zeros((len(P), len(names)))
            u = np.clip(u, 0, NECK)
            k = np.minimum(u.astype(int), NECK - 1)
            f = ramp(u - k, 0, 1)
            W[np.arange(len(P)), k] += 1 - f
            W[np.arange(len(P)), k + 1] += f
            local = (P - t) @ np.linalg.inv(M).T
            skull = ramp(local[:, 2], 0.02, 0.22)  # stessa regola per collo e testa: il giunto non si apre quando la testa si piega
            if "Collo" in ob.name:
                W *= (1 - skull)[:, None]
                W[:, NECK] += skull
            else:
                extra = data[f"W{n}"]
                skull = np.maximum(skull, (extra.sum(1) > 0.5) * ramp(local[:, 2], -0.1, 0.1))
                W *= (1 - skull)[:, None]
                W[:, NECK] += skull
                W *= (1 - extra.sum(1))[:, None]
                W[:, NECK + 1 : -1] += extra
            W *= (1 - root)[:, None]
            W[:, -1] += root
            top = np.sort(W, 1)[:, -4][:, None]
            W = np.where(W >= top, W, 0)
            W /= W.sum(1, keepdims=True)
            paint(ob, arm, names, W)
    for n in range(1, 9):
        split_fangs(bpy.data.objects[f"orochi_Testa_{n}"], n)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for ob in (o for o in bpy.data.objects if o.type == "MESH"):
        ob.data.name = ob.name
    print("ossa", len(arm.data.bones), "tris", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
    bpy.ops.wm.save_as_mainfile(filepath=out)


if __name__ == "__main__":
    main()
