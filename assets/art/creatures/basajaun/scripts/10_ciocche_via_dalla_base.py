"""Basajaun: toglie dalla base grezza le due ciocche sottili che pendono da sole davanti agli occhi (tubi staccati dal viso).
Cerca i tubi con raggi frontali: primo colpo, uscita entro --spess, poi vuoto fino al viso. Toglie i vertici attorno
all'asse trovato, chiude i fori alla radice. Uso: blender -b --python 10_ciocche_via_dalla_base.py -- in.glb out.glb"""
import bpy, bmesh, sys, numpy as np
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
src, dst = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]; mw = ob.matrix_world.copy()
bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(mw); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); t = BVHTree.FromBMesh(bm)
X0 = -0.002; pts = []
for x in np.arange(-0.062, 0.058, 0.0004):
    for z in np.arange(0.995, 1.052, 0.0004):
        o = Vector((x, -1, z)); d = Vector((0, 1, 0)); ys = []
        for _ in range(3):
            h, n, i, _d = t.ray_cast(o, d)
            if h is None: break
            ys.append(h.y); o = h + d * 1e-5
        if len(ys) == 3 and ys[1] - ys[0] < 0.006 and ys[2] - ys[1] > 0.0025: pts.append((x, (ys[0] + ys[1]) / 2, z, (ys[1]-ys[0])/2))
P = np.array(pts); print("PUNTI", len(P))
# solo tubi sottili: larghezza orizzontale del gruppo < 7 mm in x alla stessa z
keep = []
for z in np.unique(P[:, 2].round(5)):
    r = P[np.abs(P[:, 2] - z) < 1e-6]; r = r[np.argsort(r[:, 0])]
    for g in np.split(r, np.where(np.diff(r[:, 0]) > 0.0009)[0] + 1):
        if 0 < len(g) and np.ptp(g[:, 0]) < 0.0045 and abs(g[:, 0].mean() - X0) > 0.02: keep.append([*g[:, :3].mean(0), max(np.ptp(g[:, 0]) / 2, g[:, 3].max())])
K = np.array(keep)
# tracciato delle due ciocche nella vista frontale (x, z in unita' della base), letto dal primo piano della base grezza
px = lambda L: np.array([[(a - 450) * 0.0001763 - 0.002, 0.9937 + (450 - b) * 0.0001763] for a, b in L])
VIE = [px([(258,335),(245,290),(248,250),(262,205),(290,165),(330,135),(380,118)]), px([(640,328),(655,290),(655,250),(645,210),(620,170),(580,140),(530,120)])]
def dist(q):
    return min(np.linalg.norm(q - (a + np.clip(np.dot(q - a, b - a) / np.dot(b - a, b - a), 0, 1) * (b - a))) for V in VIE for a, b in zip(V[:-1], V[1:]))
K = K[[dist(k[[0, 2]]) < 0.0028 for k in K]]; print("ASSE", len(K)); 
for s in (-1, 1):
    k = K[np.sign(K[:, 0] - X0) == s]; print("LATO", s, k[:, 0].min().round(4), k[:, 0].max().round(4), k[:, 2].min().round(4), k[:, 2].max().round(4))
kd = kdtree.KDTree(len(K)); [kd.insert(Vector(k[:3]), i) for i, k in enumerate(K)]; kd.balance()
kill = []
for v in bm.verts:
    if abs(v.co.x) < 0.07 and 0.985 < v.co.z < 1.06 and v.co.y < 0:
        c, i, d = kd.find(v.co)
        if d < K[i, 3] + 0.0007 and v.co.y < K[i, 1] + K[i, 3] + 0.0004: kill.append(v)
print("VERT", len(kill)); bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.verts.ensure_lookup_table()
# pezzi rimasti staccati e piccoli
seen = set(); small = []
for v in bm.verts:
    if v in seen: continue
    st = [v]; seen.add(v); c = []
    while st:
        q = st.pop(); c.append(q)
        for e in q.link_edges:
            w = e.other_vert(q)
            if w not in seen: seen.add(w); st.append(w)
    if len(c) < 400 and all(abs(q.co.x) < .08 and .98 < q.co.z < 1.07 for q in c): small += c
print("RESTI", len(small)); bmesh.ops.delete(bm, geom=small, context='VERTS')
bm.faces.ensure_lookup_table(); prima = set(bm.faces)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and abs(e.verts[0].co.x) < .08 and .98 < e.verts[0].co.z < 1.07], sides=80)
uv = bm.loops.layers.uv.active   # facce nuove: colore del vicino (UV del bordo)
for f in bm.faces:
    if f in prima: continue
    c = [k[uv].uv.copy() for l in f.loops for k in l.vert.link_loops if k.face in prima]
    if c:
        for l in f.loops: l[uv].uv = c[0]
bm.transform(mw.inverted()); bm.to_mesh(ob.data); bm.free()
if 'custom_normal' in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes['custom_normal'])
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB')
