"""Pezzi staccati di un prop d'ambiente (foglie, felci, funghi, un masso accanto) dopo la pipeline.

Per ogni oggetto (--objects, di solito LOD0, LOD1, LOD2) trova le isole di vertici connessi. L'isola piu' grande e' il
corpo. Un'isola entro --tocca m dal corpo resta com'e' (fungo sulla corteccia). Un'isola piu' lontana di --lontano m dal corpo si toglie
(un ramo di rovo o una foglia sparsa accanto al tronco). Un'isola vicina a terra (punto piu' basso sotto --terra m) scende fino a z = 0 (felce o masso che galleggiava di qualche centimetro). Le altre, sospese a mezz'aria, si tolgono. Le UV non cambiano.
Uso: blender -b prop.blend --python isole_a_terra.py -- --objects a a_LOD1 a_LOD2 [--tocca 0.02] [--terra 0.25] --save
"""
import bpy, bmesh, sys, argparse, json
from mathutils.bvhtree import BVHTree
ap = argparse.ArgumentParser(); ap.add_argument("--objects", nargs="+", required=True)
ap.add_argument("--tocca", type=float, default=0.02); ap.add_argument("--terra", type=float, default=0.25)
ap.add_argument("--lontano", type=float, default=0.3)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]); res = {}
for name in a.objects:
    ob = bpy.data.objects[name]; me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); isl = []
    for v0 in bm.verts:
        if v0.index in seen: continue
        st = [v0]; seen.add(v0.index); comp = []
        while st:
            v = st.pop(); comp.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen: seen.add(w.index); st.append(w)
        isl.append(comp)
    isl.sort(key=len, reverse=True); main = {v.index for v in isl[0]}
    co = [v.co.copy() for v in bm.verts]
    bvh = BVHTree.FromPolygons(co, [[v.index for v in f.verts] for f in bm.faces if f.verts[0].index in main])
    kept = moved = removed = 0; kill = []
    for comp in isl[1:]:
        d = min(bvh.find_nearest(v.co)[3] for v in comp); z0 = min(v.co.z for v in comp)
        if d <= a.tocca: kept += 1
        elif d > a.lontano: kill += comp; removed += 1
        elif z0 <= a.terra:
            for v in comp: v.co.z -= z0
            moved += 1
        else: kill += comp; removed += 1
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update(); res[name] = {"isole": len(isl), "tenute": kept, "a_terra": moved, "tolte": removed}
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", json.dumps(res))
