"""Le ciocche che nascono piu' in basso sulle tempie partono a punta invece che tagliate netto.

python3 29_tempie.py rig.blend uscita.blend

La radice larga e scura, appoggiata sulla pelle, da vicino sembrava un bastoncino nero.
"""

import collections
import sys

import bpy  # prima di bmesh: e' bpy a renderlo disponibile
import bmesh  # noqa: I001

entrata, uscita = sys.argv[1:3]
RADICE = 0.70  # la UV va da 0 in punta a 1 alla radice: da qui in su la ciocca si stringe
bpy.ops.wm.open_mainfile(filepath=entrata)

for nome in ("wren_capelli", "wren_capelli_l1", "wren_capelli_l2"):
    me = bpy.data.objects[nome].data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv[0]
    visti, toccate = set(), 0
    for seme in bm.verts:
        if seme in visti or not seme.link_loops:
            continue
        pila, ciocca = [seme], []
        visti.add(seme)
        while pila:
            v = pila.pop()
            ciocca.append(v)
            for e in v.link_edges:
                a = e.other_vert(v)
                if a not in visti:
                    visti.add(a)
                    pila.append(a)
        anelli = collections.defaultdict(list)
        for v in ciocca:
            anelli[round(v.link_loops[0][uv].uv.y, 3)].append(v)
        cima = max(anelli)
        c = sum((v.co for v in anelli[cima]), start=ciocca[0].co * 0) / len(anelli[cima])
        if not (cima > 0.97 and abs(c.x) > 0.055 and c.y < -0.028 and c.z < 1.712):
            continue
        toccate += 1
        for t, anello in anelli.items():
            if t <= RADICE:
                continue
            m = sum((v.co for v in anello), start=anello[0].co * 0) / len(anello)
            stretta = 1 - 0.94 * (t - RADICE) / (cima - RADICE)
            for v in anello:
                v.co = m + (v.co - m) * stretta
    bm.to_mesh(me)
    bm.free()
    print(nome, "ciocche appuntite", toccate)
bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)
