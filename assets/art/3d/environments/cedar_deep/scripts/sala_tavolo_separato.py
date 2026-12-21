"""Sala del Timber Yard: il tavolo davanti alla sala diventa un oggetto suo e la sala scende a terra (LOD0-2).

Nella base Hunyuan il tavolo e la sala sono due pezzi staccati; scalando, le gambe del tavolo toccano terra e la sala
resta sospesa di 0,31 m (il QA la segnala come parte fluttuante). Qui le facce nella scatola del tavolo (x > --x,
y < --y) passano in <obj>_Tavolo (copia dei dati ridotta a quelle facce, stesso materiale), figlio della sala; poi la
sala scende fino a toccare terra. Il tavolo resta a terra dov'e'.

Uso: blender -b cedar_timber_hall.blend --python sala_tavolo_separato.py -- [--x 0.9] [--y -2.05] --save
"""
import bpy, bmesh, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="cedar_timber_hall")
ap.add_argument("--x", type=float, default=0.9); ap.add_argument("--y", type=float, default=-2.05); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
res = {}
for n in (a.obj, a.obj + "_LOD1", a.obj + "_LOD2"):
    ob = bpy.data.objects.get(n)
    if not ob or bpy.data.objects.get(n + "_Tavolo"): continue
    inside = lambda f: all(v.co.x > a.x and v.co.y < a.y for v in f.verts)
    cm = ob.data.copy(); cm.name = n + "_Tavolo"                   # stessi attributi: niente varianti di materiale
    cb = bmesh.new(); cb.from_mesh(cm)
    bmesh.ops.delete(cb, geom=[f for f in cb.faces if not inside(f)], context='FACES_ONLY')
    bmesh.ops.delete(cb, geom=[v for v in cb.verts if not v.link_faces], context='VERTS'); ntav = len(cb.faces)
    cb.to_mesh(cm); cb.free()
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if inside(f)], context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    z0 = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= z0
    bm.to_mesh(ob.data); bm.free()
    co = bpy.data.objects.new(n + "_Tavolo", cm); co.matrix_world = ob.matrix_world.copy()
    for c in ob.users_collection: c.objects.link(co)
    co.parent = ob; co.matrix_parent_inverse = ob.matrix_world.inverted()
    res[n] = {"discesa_sala_m": round(z0, 3), "facce_tavolo": ntav}
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
