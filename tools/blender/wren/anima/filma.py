"""Rende un ciclo su un tappeto che scorre alla velocita' del passo: se il piede scivola, si vede.

python3 filma.py azione.blend cartella vista resto modulo [passi_per_fotogramma] [lod]

Un solo ciclo basta: le piastrelle del pavimento si ripetono ogni falcata, quindi il video si riavvolge senza salto.
Serve WREN_TOOLS come per corpo/atti.py.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.environ["WREN_TOOLS"], "corpo"))
import bpy  # noqa: E402
from atti import guarda, scena  # noqa: E402

VISTE = {  # angolo, altezza della camera sulla mira, distanza, mira, larghezza, altezza
    "fianco": (90, 0.05, 5.4, (0, 0, 0.93), 640, 960),
    "davanti": (28, 0.12, 5.4, (0, 0, 0.93), 640, 960),
    "dietro": (205, 0.25, 5.4, (0, 0, 0.93), 640, 960),
    "piedi": (68, 0.10, 2.9, (0.0, 0.0, 0.27), 960, 720),
    "mani": (52, 0.04, 2.3, (0, 0, 0.98), 960, 720),
    "busto": (32, 0.05, 2.5, (0, 0, 1.42), 960, 720),
}

blend, cartella, vista, resto, modulo = sys.argv[1:6]
passi = int(sys.argv[6]) if len(sys.argv) > 6 else 2
lod = sys.argv[7] if len(sys.argv) > 7 else ""
ang, alt, dist, mira, larghezza, altezza = VISTE[vista]
s, camera, rig = scena(blend, larghezza, altezza, 12, 70)
s.render.threads_mode, s.render.threads = "FIXED", 4 // int(modulo) or 1
s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
nomi = {o.name for o in bpy.data.objects}
for o in bpy.data.objects:
    if o.type == "MESH" and o.name != "t":
        if lod:
            o.hide_render = not (o.name.endswith(lod) or o.name + lod not in nomi)
        else:
            o.hide_render = o.name.endswith(("_l1", "_l2"))
        if vista == "piedi" and not o.name.startswith("w_"):
            o.hide_render = True  # fuori quadro: i capelli costano quasi tutto il tempo
azione = rig.animation_data.action or bpy.data.actions[0]
rig.animation_data.action = azione
n = s.frame_end + 1
falcata = azione["velocita"] * n / s.render.fps
suolo = bpy.data.objects["t"]
m = suolo.data.materials[0].node_tree
b = m.nodes["Principled BSDF"]
co, br = m.nodes.new("ShaderNodeTexCoord"), m.nodes.new("ShaderNodeTexBrick")
br.offset, br.squash = 0.5, 1.0
lato = falcata / 4
for k, x in (("Scale", 1), ("Brick Width", lato * 1.5), ("Row Height", lato), ("Mortar Size", 0.006), ("Mortar Smooth", 0.4)):
    br.inputs[k].default_value = x
br.inputs["Color1"].default_value = (0.235, 0.215, 0.185, 1)
br.inputs["Color2"].default_value = (0.235, 0.215, 0.185, 1)
br.inputs["Mortar"].default_value = (0.10, 0.09, 0.08, 1)
m.links.new(co.outputs["Object"], br.inputs["Vector"])
m.links.new(br.outputs["Color"], b.inputs["Base Color"])
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 94
os.makedirs(f"{cartella}/{vista}", exist_ok=True)
guarda(camera, ang, alt, dist, mira)
for i in range(int(resto), n * passi, int(modulo)):
    t = i / passi
    s.frame_set(int(t), subframe=t - int(t))
    suolo.location.y = falcata * t / n
    s.render.filepath = f"{cartella}/{vista}/{i:04d}.jpg"
    if not os.path.exists(s.render.filepath):
        bpy.ops.render.render(write_still=True)
