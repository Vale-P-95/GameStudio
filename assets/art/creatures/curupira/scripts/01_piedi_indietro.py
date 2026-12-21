"""Curupira: gira i due piedi di 180 gradi attorno alla caviglia (talloni avanti, dita indietro), il tratto del canone.

Il riferimento Higgsfield ha i piedi normali. Sotto la caviglia il piede ruota rigidamente di 180 gradi attorno a un
asse verticale che passa per il centro della gamba; nella fascia della caviglia l'angolo sale con continuita' da 0 a 180,
cosi' la mesh resta chiusa (nessun buco, nessun vertice staccato). La fascia viene prima suddivisa per avere piu'
anelli e una torsione morbida. Le UV seguono i vertici, quindi la texture del piede ruota col piede.

Uso: blender -b curupira.blend --python 01_piedi_indietro.py -- [--save curupira.blend]
Come ritocco della pipeline (sulla high, prima della riduzione) sta nel TOML: touchups = [{script=..., args=["--obj", "curupira_high"]}].
"""
import bpy, bmesh, sys, json, math, argparse
from mathutils import Vector, Matrix

ap = argparse.ArgumentParser(); ap.add_argument("out", nargs="?", help="file di uscita, come ritocco della pipeline"); ap.add_argument("--obj", default="curupira"); ap.add_argument("--save")
ap.add_argument("--z0", type=float, default=0.055, help="sotto questa quota (m) il piede e' girato di 180 gradi")
ap.add_argument("--z1", type=float, default=0.125, help="sopra questa quota (m) la gamba resta ferma")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

ob = bpy.data.objects[a.obj]; me = ob.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
mw = ob.matrix_world; mi = mw.inverted()
W = lambda v: mw @ v.co

# suddivide gli spigoli della fascia della caviglia (piu' anelli per una torsione morbida)
band_e = [e for e in bm.edges if all(a.z0 - 0.01 <= W(v).z <= a.z1 + 0.01 for v in e.verts) and abs(W(e.verts[0]).x) > 0.02]
bmesh.ops.subdivide_edges(bm, edges=band_e, cuts=1, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.verts.ensure_lookup_table()

info = {}
legs = {side: [v for v in bm.verts if W(v).x * side > 0.02 and W(v).z <= a.z1 + 0.03] for side in (-1, 1)}   # scelti prima di muovere
for side in (-1, 1):
    leg = legs[side]
    ank = [W(v) for v in leg if a.z0 + 0.02 <= W(v).z <= a.z1]          # centro della gamba sopra il piede
    cx = sum(p.x for p in ank) / len(ank); cy = sum(p.y for p in ank) / len(ank)
    n = 0
    for v in leg:
        p = W(v)
        if p.z >= a.z1: continue
        t = 1.0 if p.z <= a.z0 else (a.z1 - p.z) / (a.z1 - a.z0)
        t = t * t * (3 - 2 * t)                                          # smoothstep: niente spigoli nella torsione
        ang = math.pi * t
        dx, dy = p.x - cx, p.y - cy
        q = Vector((cx + dx * math.cos(ang) - dy * math.sin(ang), cy + dx * math.sin(ang) + dy * math.cos(ang), p.z))
        v.co = mi @ q; n += 1
    info["lato_" + ("destro" if side < 0 else "sinistro")] = {"asse_caviglia": [round(cx, 3), round(cy, 3)], "vertici": n}

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free(); me.update()
info["tris"] = sum(len(p.vertices) - 2 for p in me.polygons)
info["boundary_edges"] = 0
bm2 = bmesh.new(); bm2.from_mesh(me); info["boundary_edges"] = sum(1 for e in bm2.edges if e.is_boundary); bm2.free()
if a.save or a.out: bpy.ops.wm.save_as_mainfile(filepath=a.save or a.out)
print("RESULT " + json.dumps(info))
