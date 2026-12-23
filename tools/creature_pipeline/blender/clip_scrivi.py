"""Scrive le clip calcolate da `clip_piccolo_popolo.py` nello scheletro e, se richiesto, esporta il GLB animato.

Ogni clip diventa un'azione con lo stesso nome (Idle, Walk, Run...; il ciclo lo imposta CreatureAnimator) su una traccia NLA. La velocità di marcia
che tiene fermi i piedi resta nella proprietà `velocita` dell'azione e nel file `<uscita>_clip.json`.

Uso: blender -b --python-exit-code 1 --python clip_scrivi.py -- rig.blend clip.npz uscita.blend [uscita.glb] [passo=1]
`passo` 2 tiene un fotogramma su due (leprecauni a 30 al secondo); le fate restano a 60 per il battito delle ali.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

arg = sys.argv[sys.argv.index("--") + 1 :]
passo = int(arg[4]) if len(arg) > 4 else 1
FPS = 60
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(arg[0]))
sc = bpy.context.scene
sc.render.fps = FPS
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
d = np.load(arg[1])
nomi = [str(n) for n in d["ossa"]]
ossa = arm.data.bones
riposo = {n: np.array(ossa[n].matrix_local) for n in nomi}
padre = {n: ossa[n].parent.name if ossa[n].parent else None for n in nomi}
ad = arm.animation_data_create()
schede = {}
for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"
for chiave in [k[2:] for k in d.files if k.startswith("D_")]:
    D, B, ciclo, v = d[f"D_{chiave}"].astype(float), d[f"B_{chiave}"], bool(d[f"C_{chiave}"]), float(d[f"V_{chiave}"])
    if ciclo:                                                        # il ciclo si chiude: l'ultimo fotogramma ripete il primo
        D, B = np.concatenate([D, D[:1]]), np.concatenate([B, B[:1]])
    quadri = np.arange(0, len(D), passo)
    if quadri[-1] != len(D) - 1:
        quadri = np.append(quadri, len(D) - 1)
    nome = chiave                                                    # i nomi che si aspetta CreatureAnimator: Idle, Walk, Run, Attack, Hit, Yield
    a = bpy.data.actions.new(nome)
    a.use_fake_user = True
    ad.action = a
    slot = a.slots.new("OBJECT", arm.name)
    ad.action_slot = slot
    busta = a.layers.new("base").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)

    def curva(percorso, i, y, gruppo):
        f = busta.fcurves.new(percorso, index=i, group_name=gruppo)
        f.keyframe_points.add(len(quadri))
        f.keyframe_points.foreach_set("co", np.stack([quadri.astype(float), y], 1).ravel())
        f.keyframe_points.foreach_set("interpolation", [1] * len(quadri))      # lineare: i fotogrammi sono già fitti
        f.update()

    for i, n in enumerate(nomi):
        R = riposo[n][:3, :3]
        Q = D[quadri, i] @ R                                         # orientamento dell'osso nello spazio dello scheletro
        p = padre[n]
        if p:
            Rp = riposo[p][:3, :3]
            Qp = D[quadri, nomi.index(p)] @ Rp
            L = np.swapaxes(Rp.T @ R, 0, 1) @ np.swapaxes(Qp, 1, 2) @ Q
        else:
            L = R.T @ Q
        q = np.array([Matrix(m).to_quaternion() for m in L])
        for k in range(1, len(q)):
            if q[k] @ q[k - 1] < 0:
                q[k] *= -1
        base = f'pose.bones["{n}"].'
        for k in range(4):
            curva(base + "rotation_quaternion", k, q[:, k], n)
        if n == "hips":                                              # il padre (root) è fermo
            t = (B[quadri] - riposo[n][:3, 3]) @ R
            for k in range(3):
                curva(base + "location", k, t[:, k], n)
        elif f"P_{chiave}_{n}" in d:                                 # osso figlio di root che si sposta (il ramo del Sasabonsam)
            p_ = d[f"P_{chiave}_{n}"]
            t = ((np.concatenate([p_, p_[:1]]) if ciclo else p_)[quadri] - riposo[n][:3, 3]) @ R
            for k in range(3):
                curva(base + "location", k, t[:, k], n)
    a["velocita"] = v
    a["ciclo"] = ciclo
    a.frame_range = (0, len(D) - 1)
    a.use_cyclic = ciclo
    t = ad.nla_tracks.new()
    t.name = nome
    s = t.strips.new(nome, 0, a)
    s.name = nome
    if s.action_slot is None:
        s.action_slot = slot
    t.mute = True
    schede[nome] = {"secondi": round((len(D) - 1) / FPS, 3), "ciclo": ciclo, "velocita_m_s": round(v, 3)}
ad.action = None
with open(os.path.splitext(arg[2])[0] + "_clip.json", "w", encoding="utf-8") as f:
    json.dump(schede, f, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg[2]))
if len(arg) > 3 and arg[3] != "-":
    for t in ad.nla_tracks:
        t.mute = False
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(arg[3]), export_format="GLB", export_yup=True, export_skins=True, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=False, export_optimize_animation_size=True, export_image_format="AUTO", export_influence_nb=4,
    )  # fmt: skip
print("RESULT", {"clip": len(schede), **schede})
