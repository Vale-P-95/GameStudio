"""Toglie i pezzi staccati minuscoli (meno di --max facce) che la decimazione lascia nei LOD bassi (QA: parte fluttuante).

Uso: blender -b X.blend --python togli_frammenti.py -- --obj cedar_timber_hall_LOD2 [--max 12] --save
"""
import bpy, bmesh, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", required=True); ap.add_argument("--max", type=int, default=12); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
me = bpy.data.objects[a.obj].data; bm = bmesh.new(); bm.from_mesh(me); seen = set(); drop = []
for f0 in bm.faces:
    if f0 in seen: continue
    st = [f0]; comp = [f0]; seen.add(f0)
    while st:
        f = st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); st.append(g); comp.append(g)
    if len(comp) < a.max: drop += comp
bmesh.ops.delete(bm, geom=drop, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free()
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"facce_tolte": len(drop)})
