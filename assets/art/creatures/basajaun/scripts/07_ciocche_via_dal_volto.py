"""Basajaun: via dalla mesh le ciocche sottili che attraversano occhi e guance (la tavola ha il viso libero).

Stesso test di 06_ciocche_davanti_al_volto.py, per faccia: una faccia della testa rivolta in avanti (o di lato nella
meta' anteriore) dal cui centro un raggio verso l'interno esce dal retro della ciocca entro --spessore m e poi entra
nella pelle entro --strato m. Solo nel riquadro del viso (|x| < --volto-x, z tra --volto-z in frazione dell'altezza).
Si cancellano i pezzi connessi di queste facce con almeno --min-facce facce; i bordi tagliati si chiudono (lati <=
--max-bordo) con UV tutte su un texel del bordo, mezzo texel aperto. LOD0 e LOD1 (il LOD2 resta com'e').

Uso: blender -b basajaun.blend --python 07_ciocche_via_dal_volto.py -- --save
"""
import bpy, bmesh, sys, argparse, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--volto-x", type=float, default=0.16)
ap.add_argument("--volto-z", default="0.80,0.95"); ap.add_argument("--spessore", type=float, default=0.06); ap.add_argument("--soglia", type=float, default=0.1); ap.add_argument("--strato", type=float, default=0.10)
ap.add_argument("--min-facce", type=int, default=3); ap.add_argument("--max-bordo", type=int, default=60); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
f0, f1 = [float(v) for v in a.volto_z.split(",")]; res = {}
for n in (a.obj, a.obj + "_LOD1"):                                  # LOD2: da lontano non si vede, resta com'e'
    ob = bpy.data.objects.get(n)
    if not ob: continue
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.normal_update()
    Z = max(v.co.z for v in bm.verts); bvh = BVHTree.FromBMesh(bm); flag = set()
    for f in bm.faces:
        c = f.calc_center_median(); nr = f.normal
        if abs(c.x) > a.volto_x or not (f0 * Z < c.z < f1 * Z) or c.y > 0.0: continue
        if nr.y < -a.soglia: d = Vector((0, 1, 0))
        elif abs(nr.x) > 0.35: d = Vector((-1 if c.x > 0 else 1, 0, 0))
        else: continue
        h1 = bvh.ray_cast(c + d * 0.002, d, a.spessore)
        if h1[0] is None or h1[1].dot(d) <= 0: continue
        h2 = bvh.ray_cast(h1[0] + d * 0.002, d, a.strato)
        if h2[0] is not None and h2[1].dot(d) < 0: flag.add(f)
    seen = set(); kill = []
    for s0 in flag:
        if s0 in seen: continue
        st = [s0]; comp = [s0]; seen.add(s0)
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in flag and g not in seen: seen.add(g); st.append(g); comp.append(g)
        if len(comp) >= a.min_facce: kill += comp
    uv = bm.loops.layers.uv.active
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    filled = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=a.max_bordo)["faces"]
    fs = set(filled); eps = 0.5 / 4096
    for f in filled:
        best = None
        for l in f.loops:
            for e in l.vert.link_edges:
                for g in e.link_faces:
                    if g not in fs and best is None:
                        best = next(gl[uv].uv.copy() for gl in g.loops if gl.vert == l.vert)
        if best is not None:
            k = len(f.loops)
            for i, l in enumerate(f.loops): l[uv].uv = best + Vector((eps * math.cos(6.2832 * i / k), eps * math.sin(6.2832 * i / k)))
    bmesh.ops.recalc_face_normals(bm, faces=filled)                      # i tappi seguono il verso dei vicini
    bad = set()                                                             # un tappo ancora controverso si toglie
    for e in bm.edges:
        if len(e.link_faces) == 2:
            la, lb = [next(l for l in f.loops if l.edge == e) for f in e.link_faces]
            if la.vert == lb.vert:
                bad.update(f for f in e.link_faces if f in fs)
    bmesh.ops.delete(bm, geom=list(bad), context='FACES_ONLY')
    filled = [f for f in filled if f not in bad]
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')   # spigoli rimasti soli
    bmesh.ops.triangulate(bm, faces=[f for f in filled if len(f.verts) > 4])
    bm.to_mesh(me); bm.free(); me.update(); res[n] = {"facce_tolte": len(kill), "facce_riempite": len(filled)}
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", res)
