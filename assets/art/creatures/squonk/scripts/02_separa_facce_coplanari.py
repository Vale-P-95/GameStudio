"""Squonk (copia dello script del curupira, dopo 01_lacrime_piatte): separa le coppie di triangoli paralleli e sovrapposti (z-fighting) trovati dal QA.

Stesso criterio di blender-asset-qa (facce parallele entro 1 mm le cui aree si sovrappongono). Invece di cancellare
una faccia, che aprirebbe un buco, sposta i vertici del triangolo piu' piccolo di ogni coppia di 1,5 mm lungo la sua
normale. Ripete finche' non ne restano (massimo 4 passate).

Uso: blender -b squonk.blend --python 02_separa_facce_coplanari.py -- [--save squonk.blend]
"""
import bpy, bmesh, sys, json, argparse
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="squonk"); ap.add_argument("--save")
ap.add_argument("--eps", type=float, default=0.001); ap.add_argument("--push", type=float, default=0.0015)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]; me = ob.data

def inside(q, a_, b_, c_, n):
    return all(((y - x).cross(q - x)).dot(n) >= -1e-9 for x, y in ((a_, b_), (b_, c_), (c_, a_)))

hist = []
for it in range(4):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    verts = [v.co.copy() for v in bm.verts]; tris = [[v.index for v in f.verts] for f in bm.faces]
    norms = [f.normal.copy() for f in bm.faces]; areas = [f.calc_area() for f in bm.faces]
    bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0); sets = [set(t) for t in tris]
    pairs = set()
    for ti, t in enumerate(tris):
        A, B, C = (verts[i] for i in t); n = norms[ti]
        if n.length < 0.5: continue
        cen = (A + B + C) / 3
        for p in (cen, cen.lerp(A, .6), cen.lerp(B, .6), cen.lerp(C, .6)):
            for _, _, tj, _ in bvh.find_nearest_range(p, a.eps):
                if tj is None or tj == ti or sets[ti] & sets[tj]: continue
                n2 = norms[tj]
                if n.dot(n2) < 0.999: continue
                A2, B2, C2 = (verts[i] for i in tris[tj])
                if inside(p - n2 * n2.dot(p - A2), A2, B2, C2, n2): pairs.add((min(ti, tj), max(ti, tj)))
    hist.append(len(pairs))
    if not pairs: bm.free(); break
    moved = set()
    for i, j in pairs:
        k = i if areas[i] <= areas[j] else j
        for vi in tris[k]:
            if vi not in moved: bm.verts[vi].co += norms[k] * a.push; moved.add(vi)
    bm.to_mesh(me); bm.free(); me.update()
# la triangolazione non cambia il numero di triangoli (la mesh e' gia' tutta a triangoli)
info = {"coppie_per_passata": hist, "tris": sum(len(p.vertices) - 2 for p in me.polygons)}
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
