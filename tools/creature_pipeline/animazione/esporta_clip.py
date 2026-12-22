"""Scrive le clip del motore sullo scheletro in Blender ed esporta i GLB di gioco.

Uso:
  blender -b scheletro.blend -P esporta_clip.py -- --npz scheletro.npz            # solo i dati per i controlli
  blender -b scheletro.blend -P esporta_clip.py -- --npz scheletro.npz --modulo clip_quadrupede \
      --config creatura_rig.toml --out con_clip.blend --glb-out X_rigged.glb --tired-out X_tired.glb [--pose cartella]
Le clip il cui nome comincia per "Tired" vanno nel secondo GLB (solo scheletro), come vuole `CreatureAnimator`.
`--pose` esporta qualche fotogramma come modello fermo, per guardare la pelle nelle pose estreme.
"""

import argparse
import importlib
import os
import sys
import tomllib

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motore import Skeleton  # noqa: E402
from motore_colli import ChainSkeleton  # noqa: E402

FPS = 60


def dump(arm, path):
    bones = list(arm.data.bones)
    idx = {b.name: i for i, b in enumerate(bones)}
    V, W = [], []
    for ob in (o for o in bpy.data.objects if o.type == "MESH"):
        mw = np.array(ob.matrix_world)
        co = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", co)
        V.append(co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
        w = np.zeros((len(ob.data.vertices), len(bones)), np.float32)
        group = {g.index: idx.get(g.name, -1) for g in ob.vertex_groups}
        for v in ob.data.vertices:
            for g in v.groups:
                if group[g.group] >= 0:
                    w[v.index, group[g.group]] = g.weight
        W.append(w)
    np.savez(
        path,
        names=[b.name for b in bones],
        R=np.array([np.array(b.matrix_local.to_3x3()) for b in bones]),
        H=np.array([b.head_local[:] for b in bones]),
        T=np.array([b.tail_local[:] for b in bones]),
        P=np.array([idx[b.parent.name] if b.parent else -1 for b in bones]),
        V=np.concatenate(V),
        W=np.concatenate(W),
    )


def write_action(arm, sk, clip):
    """Una chiave per fotogramma, scritta a blocchi: con 180 ossa `keyframe_insert` sarebbe lentissimo."""
    count = clip.frames(FPS) + 1
    quats, locs = np.empty((len(sk.names), 4, count)), np.empty((len(sk.names), 3, count))
    prev = [None] * len(sk.names)
    for f in range(count):
        D, X = (sk.solve_at(clip, f / FPS) if hasattr(sk, "solve_at") else sk.solve(clip.pose(f / FPS)))[:2]
        rots, loc = sk.basis(D, X)
        locs[:, :, f] = loc
        for k in range(len(sk.names)):
            q = Matrix(rots[k].tolist()).to_quaternion()
            if prev[k] is not None and prev[k].dot(q) < 0:
                q.negate()
            prev[k] = q
            quats[k, :, f] = q
    act = bpy.data.actions.new(clip.name)
    act.use_fake_user = True
    slot = act.slots.new("OBJECT", arm.name)
    bag = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    ad = arm.animation_data_create()
    ad.action, ad.action_slot = act, slot
    moves = getattr(sk, "moves", lambda name: name == "hips" or "_upper" in name)
    for k, name in enumerate(sk.names):
        for path, data in (("rotation_quaternion", quats[k]), ("location", locs[k] if moves(name) else [])):
            for c, values in enumerate(data):
                fc = bag.fcurves.new(f'pose.bones["{name}"].{path}', index=c)
                fc.keyframe_points.add(count)
                fc.keyframe_points.foreach_set("co", np.column_stack([np.arange(count), values]).ravel())
                fc.update()
    return act


def export(path, materials):
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(path),
        export_format="GLB",
        export_skins=True,
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_force_sampling=True,
        export_frame_step=1,
        export_optimize_animation_size=True,
        **({} if materials else {"export_materials": "NONE"}),
    )


def tracks(arm, actions):
    ad = arm.animation_data
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    for act in actions:
        t = ad.nla_tracks.new()
        t.name = act.name
        t.strips.new(act.name, 0, act).name = act.name
        t.mute = True
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)


def only(keep):
    """Toglie dal file aperto le azioni che non servono all'esportazione in corso."""
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for t in list(arm.animation_data.nla_tracks):
        if not keep(t.name):
            arm.animation_data.nla_tracks.remove(t)
    for act in list(bpy.data.actions):
        if not keep(act.name):
            bpy.data.actions.remove(act)


def freeze(arm, meshes, action, seconds, path):
    """Esporta la pelle deformata di un istante come modello fermo."""
    arm.animation_data.action = action
    bpy.context.scene.frame_set(int(round(seconds * FPS)))
    dg = bpy.context.evaluated_depsgraph_get()
    bpy.ops.object.select_all(action="DESELECT")
    still = []
    for ob in meshes:
        new = bpy.data.objects.new("posa_" + ob.name, bpy.data.meshes.new_from_object(ob.evaluated_get(dg)))
        new.matrix_world = ob.matrix_world.copy()
        bpy.context.collection.objects.link(new)
        new.select_set(True)
        still.append(new)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_animations=False)
    for ob in still:
        bpy.data.objects.remove(ob)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--npz", required=True)
    p.add_argument("--modulo")
    p.add_argument("--config")
    p.add_argument("--out")
    p.add_argument("--glb-out")
    p.add_argument("--tired-out")
    p.add_argument("--pose", help="clip:secondi,clip:secondi -> file .glb fermi accanto al npz")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    dump(arm, a.npz)
    if not a.modulo:
        return
    colli = any(b.name.startswith("neck_1_") for b in arm.data.bones)  # molti colli, niente zampe
    sk = (ChainSkeleton if colli else Skeleton).load(a.npz)
    with open(a.config, "rb") as fh:
        cfg = tomllib.load(fh).get("clips", {})
    bpy.context.scene.render.fps = FPS
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for ob in meshes:  # la pelle non serve mentre si scrivono le chiavi
        for m in ob.modifiers:
            m.show_viewport = False
    acts = {c.name: write_action(arm, sk, c) for c in importlib.import_module(a.modulo).clips(sk, cfg)}
    for ob in meshes:
        for m in ob.modifiers:
            m.show_viewport = True
    for spec in filter(None, (a.pose or "").split(",")):
        name, sec = spec.split(":")
        freeze(arm, meshes, acts[name], float(sec), f"{os.path.splitext(a.npz)[0]}_{name}_{sec}.glb")
    names = list(acts)
    tracks(arm, acts.values())
    blend = os.path.abspath(a.out or os.path.splitext(a.npz)[0] + "_clip.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    # due esportazioni dallo stesso file salvato: ognuna tiene solo le sue azioni
    if a.glb_out:
        only(lambda n: not n.startswith("Tired"))
        export(a.glb_out, materials=True)
    if a.tired_out:
        bpy.ops.wm.open_mainfile(filepath=blend)
        only(lambda n: n.startswith("Tired"))
        for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
            bpy.data.objects.remove(ob)
        export(a.tired_out, materials=False)
    print("CLIPS", names)


if __name__ == "__main__":
    main()
