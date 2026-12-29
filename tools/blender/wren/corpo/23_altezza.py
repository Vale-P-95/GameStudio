"""Porta Wren all'altezza voluta con una scala uniforme: maglie, espressioni, scheletro e giunte insieme, scala 1 su ogni pezzo.

Uso: python3 23_altezza.py wren_rig.blend wren_rig_180.blend [altezza]
L'altezza va dal suolo (suola degli scarponi) alla sommita' della testa senza capelli. Il fattore resta scritto
nell'armatura (proprieta' "scala_corpo"): lo leggono le pose di prova e gli aiuti, che lavorano nelle misure di partenza (1,70 m).
"""

import sys

import bpy
from mathutils import Matrix

ingresso, uscita = sys.argv[1:3]
altezza = float(sys.argv[3]) if len(sys.argv) > 3 else 1.80
bpy.ops.wm.open_mainfile(filepath=ingresso)
maglie = [o for o in bpy.data.objects if o.type == "MESH"]
ossa = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert not ossa.data.get("scala_corpo"), "gia' scalato"
suolo = min(v.co.z for v in bpy.data.objects["w_stivali"].data.vertices)
cima = max(v.co.z for v in bpy.data.objects["wren_testa"].data.vertices)
k = altezza / (cima - suolo)
M = Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -suolo))
fatte = set()
for o in maglie:
    assert o.matrix_world == Matrix.Identity(4), o.name
    if o.data.name in fatte:
        continue
    fatte.add(o.data.name)
    o.data.transform(M, shape_keys=True)
    larga = o.data.uv_layers.get("larghezza")  # mezza larghezza dei peli, in decimi di mm: e' una misura, si scala anche lei
    if larga:
        for d in larga.data:
            d.uv.x *= k
ossa.data.transform(M)
ossa.data["scala_corpo"] = k
for p in ossa.pose.bones:
    p.location = p.location * k
bpy.context.view_layer.update()
testa = [v.co.z for v in bpy.data.objects["wren_testa"].data.vertices]
capelli = [v.co.z for v in bpy.data.objects["wren_capelli"].data.vertices]
print(f"suolo {suolo:.4f} cima {cima:.4f} fattore {k:.5f} -> testa {max(testa):.4f} capelli {max(capelli):.4f}")
bpy.ops.wm.save_as_mainfile(filepath=uscita, copy=True, compress=False)
