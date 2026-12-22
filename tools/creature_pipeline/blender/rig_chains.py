"""Scheletro a catene per creature con più colli, più code o corpi da serpente (Orochi, idre, naga).

Le catene arrivano da un file JSON calcolato sulla mesh (per l'Orochi `tools/creature_pipeline/examples/orochi/
orochi_chains.json`, ricavato da 600.000 punti campionati sulla superficie: teste per k-means, colli seguiti
dalla testa verso il corpo, code seguite lungo anelli attorno al corpo): ogni voce ha i punti della catena dal corpo verso la punta, il genitore e, per i colli, la testa
(due punti: attacco e muso). Il corpo è una catena centrale `hips` -> `spine_01..` -> `chest`.

Uso:
  blender -b -P rig_chains.py -- --glb in.glb --chains catene.json --out rigged.blend [--glb-out rigged.glb]

Nomi: root, hips, spine_NN, chest, <catena>_NN (es. neck_3_02, tail_5_07), <collo>_head.
I pesi e i controlli sono gli stessi di rig_quadruped.py (proxy voxel, vicino pesato, 4 ossa per vertice).
Con --method segments i pesi vengono dalla distanza di ogni vertice dai segmenti delle ossa: serve per creature
enormi (l'Orochi, 80 m), dove il proxy voxel con 124 ossa supera i 10 GB di memoria. Per ogni vertice contano solo
le ossa entro --spread volte la distanza dell'osso più vicino, con peso 1/d^4, poi --smooth passate di Smooth sui gruppi.
"""
import json
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig_quadruped as rq  # noqa: E402


def nearest_body_bone(bones, point):
    best, dist = None, 1e18
    for b in bones:
        d = (Vector(point) - (b.head + b.tail) / 2).length
        if d < dist:
            best, dist = b, d
    return best


def build(spec, ob):
    arm_data = bpy.data.armatures.new("Rig")
    arm = bpy.data.objects.new("Rig", arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def bone(name, head, tail, parent=None, connect=False, deform=True):
        b = eb.new(name)
        b.head, b.tail = Vector(head), Vector(tail)
        z_axis = Vector((1, 0, 0)).cross((b.tail - b.head).normalized())
        if z_axis.length > 1e-4:
            b.align_roll(z_axis)
        b.use_deform = deform
        if parent is not None:
            b.parent = parent
            b.use_connect = connect
        return b

    body = spec["body"]
    root = bone("root", (0, 0, 0), (0, -2.0, 0), deform=False)
    names = ["hips"] + [f"spine_{i:02d}" for i in range(1, len(body) - 2)] + ["chest"]
    body_bones, prev = [], root
    for i in range(len(body) - 1):
        prev = bone(names[i], body[i], body[i + 1], prev, connect=i > 0)
        body_bones.append(prev)
    for name, ch in spec["chains"].items():
        pts = ch["points"]
        parent = nearest_body_bone(body_bones, pts[0])
        for i in range(len(pts) - 1):
            parent = bone(f"{name}_{i + 1:02d}", pts[i], pts[i + 1], parent, connect=i > 0)
        if "head" in ch:
            bone(f"{name}_head", ch["head"][0], ch["head"][1], parent, connect=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def segment_weights(arm, ob, spread=1.6, smooth=3, chunk=20000):
    """Pesi dalla distanza vertice-segmento (vedi docstring), senza bone heat."""
    import numpy as np
    bones = [b for b in arm.data.bones if b.use_deform]
    mw = arm.matrix_world
    H = np.array([list(mw @ b.head_local) for b in bones], dtype=np.float32)
    T = np.array([list(mw @ b.tail_local) for b in bones], dtype=np.float32)
    D = T - H
    L2 = np.maximum((D * D).sum(1), 1e-8)
    V = np.array([list(ob.matrix_world @ v.co) for v in ob.data.vertices], dtype=np.float32)
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    groups = [ob.vertex_groups.new(name=b.name) for b in bones]
    rows = {i: [] for i in range(len(bones))}
    for a0 in range(0, len(V), chunk):
        P = V[a0:a0 + chunk, None, :]
        t = np.clip(((P - H[None]) * D[None]).sum(2) / L2[None], 0.0, 1.0)
        Q = H[None] + t[..., None] * D[None]
        d = np.sqrt(((P - Q) ** 2).sum(2)) + 1e-3
        dmin = d.min(1, keepdims=True)
        w = np.where(d <= dmin * spread, 1.0 / d ** 4, 0.0)
        top = np.argsort(-w, axis=1)[:, :4]
        wt = np.take_along_axis(w, top, 1)
        wt /= wt.sum(1, keepdims=True)
        for r in range(len(top)):
            for k in range(4):
                if wt[r, k] > 0.01:
                    rows[int(top[r, k])].append((a0 + r, float(wt[r, k])))
    for i, lst in rows.items():
        for vi, wv in lst:
            groups[i].add([vi], wv, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    ob.parent = arm
    if smooth:
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
        bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.5, repeat=smooth)
        bpy.ops.object.mode_set(mode="OBJECT")
    return {"method": "segments", "spread": spread, "smooth": smooth, "verts": len(V)}


def bind_segments(arm, ob, spread, smooth):
    import rig_check
    res = segment_weights(arm, ob, spread, smooth)
    res["filled_from_neighbour"] = rq.fill_unweighted(ob, arm)
    rig_check.run(armature=arm.name, meshes=[ob.name], profile="game", fix=True, limit=4)
    res["limited"] = rq.limit_influences(ob, 4)
    res["check"] = rig_check.run(armature=arm.name, meshes=[ob.name], profile="game")
    return res


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--glb", required=True)
    p.add_argument("--chains", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--glb-out")
    p.add_argument("--method", default="proxy", choices=["auto", "proxy", "envelope", "segments"])
    p.add_argument("--spread", type=float, default=1.6)
    p.add_argument("--smooth", type=int, default=3)
    a = p.parse_args(argv)
    with open(a.chains) as fh:
        spec = json.load(fh)
    ob, eyes, _ = rq.load_mesh(a.glb)
    arm = build(spec, ob)
    if a.method == "segments":
        bound = bind_segments(arm, ob, a.spread, a.smooth)
    else:
        bound = rq.bind(arm, ob, a.method)
    report = {"bind": bound, "bones": len(arm.data.bones)}
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    if a.glb_out:
        bpy.ops.export_scene.gltf(filepath=a.glb_out, export_format="GLB", export_skins=True,
                                  export_animations=False)
    print("RIG_REPORT " + json.dumps(report, default=str))


if __name__ == "__main__":
    main()
