"""Sala del Timber Yard: l'anta aperta della porta e' un pezzo staccato della base (il QA la vede fluttuante): diventa
<obj>_Porta, figlia della sala, su LOD0-2 (in gioco si puo' aprire e chiudere). Si prende il pezzo connesso piu'
grande, tra quelli staccati dal corpo, con il centro entro --raggio m da --centro.

Uso: blender -b cedar_timber_hall.blend --python sala_porta_separata.py -- [--centro 0.07,-2.61,1.23] --save
"""
import bpy, bmesh, sys, argparse
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="cedar_timber_hall"); ap.add_argument("--centro", default="0.07,-2.61,1.23")
ap.add_argument("--raggio", type=float, default=0.8); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]); C = Vector([float(x) for x in a.centro.split(",")])
res = {}
for n in (a.obj, a.obj + "_LOD1", a.obj + "_LOD2"):
    ob = bpy.data.objects.get(n)
    if not ob or bpy.data.objects.get(n + "_Porta"): continue
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); seen = set(); parts = []
    for f0 in bm.faces:
        if f0.index in seen: continue
        st = [f0]; comp = [f0]; seen.add(f0.index)
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g); comp.append(g)
        parts.append(comp)
    parts.sort(key=len, reverse=True)
    cand = [p for p in parts[1:] if (sum((f.calc_center_median() for f in p), Vector()) / len(p) - C).length < a.raggio]
    if not cand: bm.free(); continue
    idx = {f.index for f in cand[0]}; bm.free()
    cm = ob.data.copy(); cm.name = n + "_Porta"; cb = bmesh.new(); cb.from_mesh(cm); cb.faces.ensure_lookup_table()
    bmesh.ops.delete(cb, geom=[f for f in cb.faces if f.index not in idx], context='FACES_ONLY')
    bmesh.ops.delete(cb, geom=[v for v in cb.verts if not v.link_faces], context='VERTS'); cb.to_mesh(cm); cb.free()
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in idx], context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(ob.data); bm.free()
    po = bpy.data.objects.new(n + "_Porta", cm); po.matrix_world = ob.matrix_world.copy()
    for c in ob.users_collection: c.objects.link(po)
    po.parent = ob; po.matrix_parent_inverse = ob.matrix_world.inverted(); res[n] = len(idx)
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
