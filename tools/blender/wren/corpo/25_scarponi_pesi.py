"""Scarponi: tacco e suola seguono solo il piede. Prima meta' del tacco seguiva lo stinco e si schiacciava a ogni passo.

python3 25_scarponi_pesi.py rig.blend uscita.blend
"""

import sys

import bpy

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scala = rig.data.get("scala_corpo", 1.0) / 1.05938
BASSO, ALTO = 0.075 * scala, 0.165 * scala  # sotto: tutto piede; sopra: pesi di prima
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("w_stivali"):
        continue
    nomi = {g.index: g.name for g in o.vertex_groups}
    toccati = 0
    for v in o.data.vertices:
        z = (o.matrix_world @ v.co).z
        if z >= ALTO:
            continue
        u = max(0.0, min(1.0, (z - BASSO) / (ALTO - BASSO)))
        u = u * u * (3 - 2 * u)
        lato = "L" if v.co.x > 0 else "R"
        tolto = 0.0
        for g in v.groups:
            if "shin" in nomi[g.group]:
                tolto += g.weight * (1 - u)
                g.weight *= u
        if tolto > 1e-4:
            piede = o.vertex_groups[f"DEF-foot.{lato}"]
            ora = next((g.weight for g in v.groups if g.group == piede.index), 0.0)
            piede.add([v.index], ora + tolto, "REPLACE")
            toccati += 1
    print(o.name, "vertici corretti", toccati)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=True)
