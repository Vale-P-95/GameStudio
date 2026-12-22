"""Estrae le clip di Wren in un file .npz neutro: per ogni osso rotazione rispetto al riposo e posizione, in coordinate del mondo.

Serve a `clip_piccolo_popolo.py`, che le riadatta a corpi con proporzioni diverse. Campionamento a 60 fotogrammi al secondo.

Uso: blender -b --python clip_sorgente.py -- char_wren_v01.glb uscita.npz Idle_Loop Walk_Loop ...
"""
import sys

import bpy
import numpy as np

arg = sys.argv[sys.argv.index("--") + 1 :]
FPS = 60
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = FPS
bpy.ops.import_scene.gltf(filepath=arg[0])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
for o in list(bpy.data.objects):
    if o is not arm:
        bpy.data.objects.remove(o)
ossa = [b.name for b in arm.data.bones if b.name.startswith("DEF-") and "f_" not in b.name.replace("DEF-f_middle.01", "medio")]
mw = np.array(arm.matrix_world)
esce = {"ossa": np.array(ossa)}
esce["riposo"] = np.stack([mw @ np.array(arm.data.bones[n].matrix_local) for n in ossa])
esce["code"] = np.stack([(arm.matrix_world @ arm.data.bones[n].tail_local) for n in ossa])
sc = bpy.context.scene
ad = arm.animation_data or arm.animation_data_create()
for t in ad.nla_tracks:
    t.mute = True
for nome in arg[2:]:
    a = next(x for x in bpy.data.actions if x.name == nome or x.name.startswith(nome + "_Armature") or x.name.split("|")[-1] == nome)
    ad.action = a
    if a.slots:
        ad.action_slot = a.slots[0]
    f0, f1 = a.frame_range
    M = []
    for f in range(int(round(f1 - f0)) + 1):
        x = f0 + f
        sc.frame_set(int(x), subframe=x - int(x))
        M.append([mw @ np.array(arm.pose.bones[n].matrix) for n in ossa])
    esce["clip_" + nome] = np.array(M, np.float32)
    print("RESULT", nome, len(M), "fotogrammi")
np.savez_compressed(arg[1], **esce)
