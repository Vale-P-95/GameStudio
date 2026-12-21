"""Homo salvadego: stacca la clava dalla mano in un oggetto suo (<id>_Clava), su LOD0, LOD1 e LOD2.

La base Hunyuan e' un pezzo unico: la clava e' fusa al pugno destro. Qui le facce del manico e della testa della clava
sotto il pugno (x < --x, z < --z, y < --y: davanti e in basso a destra della creatura) passano in un oggetto separato
con gli stessi dati (materiale, UV, colore, normali: e' una copia della mesh ridotta alle sue facce); il taglio sta dentro il pugno e non si vede. L'oggetto ha
il corpo come genitore (si sgancia in gioco: disarmo, raccolta) e il suo LOD (<id>_LOD1_Clava, <id>_LOD2_Clava).

Uso: blender -b homo_salvadego.blend --python 01_clava_separata.py -- [--obj homo_salvadego] [--save]
"""
import bpy, bmesh, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="homo_salvadego"); ap.add_argument("--save", action="store_true")
ap.add_argument("--x", type=float, default=-0.30); ap.add_argument("--z", type=float, default=0.75); ap.add_argument("--y", type=float, default=0.02)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
res = {}
for name in (a.obj, a.obj + "_LOD1", a.obj + "_LOD2"):
    ob = bpy.data.objects.get(name)
    if not ob or bpy.data.objects.get(name + "_Clava"): continue
    mw = ob.matrix_world
    bm = bmesh.new(); bm.from_mesh(ob.data)
    inside = lambda v: (lambda w: w.x < a.x and w.z < a.z and w.y < a.y)(mw @ v.co)
    club = [f for f in bm.faces if all(inside(v) for v in f.verts)]
    # tieni solo il pezzo connesso piu' grande (il manico), non ciuffi di pelo isolati che cadono nella scatola
    fset = set(club); parts = []
    while fset:
        st = [fset.pop()]; comp = [st[0]]
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in fset: fset.remove(g); st.append(g); comp.append(g)
        parts.append(comp)
    parts.sort(key=len, reverse=True); club = set(parts[0]) if parts else set()
    keep_idx = [f.index for f in bm.faces if f not in club]; club_idx = [f.index for f in club]
    bmesh.ops.delete(bm, geom=list(club), context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # la clava e' una copia dei dati del corpo (stessi attributi: UV, colore, normali custom: niente varianti di
    # materiale nel glTF) da cui si tolgono tutte le facce tranne quelle della clava
    cm = ob.data.copy(); cname = (a.obj + "_Clava") if name == a.obj else (name + "_Clava"); cm.name = cname
    cb = bmesh.new(); cb.from_mesh(cm); cb.faces.ensure_lookup_table()
    cs = set(club_idx); bmesh.ops.delete(cb, geom=[f for f in cb.faces if f.index not in cs], context='FACES_ONLY')
    bmesh.ops.delete(cb, geom=[v for v in cb.verts if not v.link_faces], context='VERTS'); cb.to_mesh(cm); cb.free()
    bm.to_mesh(ob.data); bm.free()
    co = bpy.data.objects.new(cname, cm); co.matrix_world = mw.copy()
    for c in ob.users_collection: c.objects.link(co)
    co.parent = ob; co.matrix_parent_inverse = ob.matrix_world.inverted()
    res[cname] = len(cm.polygons)
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
