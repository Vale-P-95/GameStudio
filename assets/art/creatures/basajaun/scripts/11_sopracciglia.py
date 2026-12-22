"""Basajaun: sulla base grezza (1) liscia la riga di puntini alla quota di giunzione della base, (2) da' il bruno del
sopracciglio alla striscia color pelle rimasta sopra il suo volume. Le zone sono lette dal primo piano in clay.
Uso: blender -b --python 11_sopracciglia.py -- in.glb out.glb"""
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, dst = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]; mw = ob.matrix_world.copy()
bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(mw); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
Z0 = 1.012 + (450 - 303) * 0.12 / 900
band = [v for v in bm.verts if abs(v.co.z - Z0) < 0.0012]
for _ in range(12): bmesh.ops.smooth_vert(bm, verts=band, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
print("QUOTA", round(Z0, 4), len(band))
bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table(); t = BVHTree.FromBMesh(bm); uvl = bm.loops.layers.uv.active
nt = ob.data.materials[0].node_tree; im = next(n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image.colorspace_settings.name == 'sRGB')
W, H = im.size; px = np.array(im.pixels[:], np.float32).reshape(H, W, 4); print("TEX", W, H)
POL = [[(88,414),(103,380),(153,327),(217,288),(270,268),(375,265),(379,343),(290,372),(200,396),(120,424)],
       [(515,265),(620,273),(698,298),(767,342),(805,400),(800,415),(740,392),(640,377),(523,362),(513,330)]]
def inside(x, y, P):
    r = False
    for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: r = not r
    return r
from mathutils.geometry import barycentric_transform
S = 0.25; hits = []
for P in POL:
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for b in np.arange(min(ys), max(ys), S):
        for a in np.arange(min(xs), max(xs), S):
            if not inside(a, b, P): continue
            o = Vector(((a - 450) * 0.12 / 900 - 0.002, -1, 1.012 + (450 - b) * 0.12 / 900))
            h, n, i, d = t.ray_cast(o, Vector((0, 1, 0)))
            if h is None: continue
            f = bm.faces[i]; l = f.loops
            if (l[1][uvl].uv - l[0][uvl].uv).cross(l[2][uvl].uv - l[0][uvl].uv) == 0: continue
            uv = barycentric_transform(h, *[q.vert.co for q in l], *[q[uvl].uv.to_3d() for q in l])
            hits.append((int(uv.x * W) % W, int(uv.y * H) % H))
hits = np.unique(np.array(hits), axis=0); m = np.zeros((H, W), bool); m[hits[:, 1], hits[:, 0]] = True
lum = px[..., :3] @ np.array([.3, .59, .11], np.float32); L = lum[m]; bruno = np.median(px[m][L < np.percentile(L, 50)][:, :3], 0); lb = float(bruno @ [.3, .59, .11])
print("BRUNO", bruno.round(3), "TEXEL", m.sum())
for _ in range(1): m |= np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
w = np.clip((lum - lb * 1.12) / (lb * 0.25), 0, 1) * m; print("RIPRESI", int((w > .5).sum()))
g = (0.94 + 0.12 * (lum - lum[m].min()) / np.ptp(lum[m]))[..., None]
px[..., :3] = px[..., :3] * (1 - w[..., None]) + bruno * g * w[..., None]
im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
# la riga di puntini sta nella normal map della base: lungo quella quota, sul davanti, la normal torna piatta
nm = next(n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and any(l.to_node.type == 'NORMAL_MAP' for o in n.outputs for l in o.links))
NW, NH = nm.size; q = np.array(nm.pixels[:], np.float32).reshape(NH, NW, 4); mm = np.zeros((NH, NW), bool)
for z in np.arange(Z0 - 0.0016, Z0 + 0.0016, 0.00005):
    for x in np.arange(-0.17, 0.17, 0.00005):
        h, n, i, d = t.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
        if h is None: continue
        l = bm.faces[i].loops
        if (l[1][uvl].uv - l[0][uvl].uv).cross(l[2][uvl].uv - l[0][uvl].uv) == 0: continue
        uv = barycentric_transform(h, *[a.vert.co for a in l], *[a[uvl].uv.to_3d() for a in l]); mm[int(uv.y * NH) % NH, int(uv.x * NW) % NW] = True
mm |= np.roll(mm, 1, 0) | np.roll(mm, -1, 0) | np.roll(mm, 1, 1) | np.roll(mm, -1, 1)
q[mm, :3] = (.5, .5, 1); nm.pixels.foreach_set(q.ravel()); nm.update(); nm.pack(); print("NORMAL", mm.sum())
bm.transform(mw.inverted()); bm.to_mesh(ob.data); bm.free()
if 'custom_normal' in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes['custom_normal'])
ob.data.shade_smooth()
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB')
