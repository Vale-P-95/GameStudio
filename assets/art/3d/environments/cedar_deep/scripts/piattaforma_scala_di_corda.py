"""Piattaforma attorno al tronco: scala di corda che pende dal bordo (il concept la mostra, la base Hunyuan no).

Oggetto <obj>_Scala (figlio della piattaforma, esportato insieme): due corde a otto lati, leggermente ritorte, e pioli di
legno ogni --passo m, appesi al bordo del piano verso --angolo (gradi, 0 = davanti, -Y) e lunghi --lunghezza m sotto il
piano. Stesso materiale della piattaforma: le corde prendono le UV di un texel di corda della texture (le legature dei
paletti), i pioli quelle di un texel di legno del corrimano; cosi' resta un materiale solo. L'origine della piattaforma
resta alla base del piano (z = 0): la scala scende sotto lo zero e va in scena con la piattaforma alzata sul tronco.

Uso: blender -b cedar_tree_platform.blend --python piattaforma_scala_di_corda.py -- [--angolo -35] [--lunghezza 3.2] --save
"""
import bpy, bmesh, sys, math, argparse
import numpy as np
from mathutils import Vector, Matrix
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="cedar_tree_platform")
ap.add_argument("--angolo", type=float, default=-35); ap.add_argument("--lunghezza", type=float, default=3.2)
ap.add_argument("--passo", type=float, default=0.32); ap.add_argument("--largo", type=float, default=0.46)
ap.add_argument("--corda", default="#B89A6A"); ap.add_argument("--legno", default="#6E3A24"); ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
ob = bpy.data.objects[a.obj]; me = ob.data
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4)[..., :3]
uvl = me.uv_layers.active.data
def hexlin(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
def best_face(target, zmin, zmax):
    t = hexlin(target); best = None
    for p in me.polygons:
        if not (zmin < p.center.z < zmax) or p.area < 1e-5: continue
        u = sum((uvl[i].uv for i in p.loop_indices), Vector((0, 0))) / p.loop_total
        c = px[min(int(u.y * H), H - 1), min(int(u.x * W), W - 1)]
        d = float(np.linalg.norm(c - t))
        if best is None or d < best[0]: best = (d, [uvl[i].uv.copy() for i in p.loop_indices])
    return best[1]
uv_rope = best_face(a.corda, 0.4, 1.3); uv_wood = best_face(a.legno, 0.4, 1.3)
def uv_in(tri, s, t):                        # punto dentro il poligono UV scelto (coordinate baricentriche morbide)
    A, B, C = tri[0], tri[1], tri[2]; s, t = 0.15 + 0.7 * s, 0.15 + 0.7 * t * (1 - s)
    return A + (B - A) * s + (C - A) * t
co = np.array([v.co[:] for v in me.vertices]); zt = float(np.percentile(co[:, 2][co[:, 2] < 0.6], 98))
rad = float(np.percentile(np.hypot(co[:, 0], co[:, 1])[(co[:, 2] > zt - 0.1) & (co[:, 2] < zt + 0.02)], 97)) - 0.06
ang = math.radians(a.angolo); base = Vector((math.sin(ang) * rad, -math.cos(ang) * rad, zt))
tang = Vector((math.cos(ang), math.sin(ang), 0)); out = Vector((math.sin(ang), -math.cos(ang), 0))
bm = bmesh.new(); uv = bm.loops.layers.uv.new(me.uv_layers.active.name)
def tube(p0, p1, r, sides, tri, twist=0.0):
    d = (p1 - p0); L = d.length; rot = d.normalized().to_track_quat('Z', 'Y').to_matrix(); n = max(2, int(L / 0.08) + 1)
    rings = []
    for k in range(n):
        f = k / (n - 1); ring = []
        for j in range(sides):
            th = 2 * math.pi * j / sides + twist * f * L
            rr = r * (1 + 0.12 * math.cos(3 * th + 9 * f * L)) if twist else r
            ring.append(bm.verts.new(p0 + d * f + rot @ Vector((math.cos(th) * rr, math.sin(th) * rr, 0))))
        rings.append(ring)
    for k in range(n - 1):
        for j in range(sides):
            q = bm.faces.new([rings[k][j], rings[k][(j + 1) % sides], rings[k + 1][(j + 1) % sides], rings[k + 1][j]]); q.smooth = True
            for l_, (s_, t_) in zip(q.loops, ((j / sides, k / n), ((j + 1) / sides, k / n), ((j + 1) / sides, (k + 1) / n), (j / sides, (k + 1) / n))):
                l_[uv].uv = uv_in(tri, s_, t_)
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        q = bm.faces.new(ring[::-1] if rev else ring)
        for l_ in q.loops: l_[uv].uv = uv_in(tri, 0.5, 0.5)
top = base + out * 0.03
for side in (-1, 1):
    p0 = top + tang * side * a.largo / 2 + Vector((0, 0, 0.05)); p1 = p0 - Vector((0, 0, a.lunghezza + 0.05)) + out * 0.04
    tube(p0, p1, 0.018, 8, uv_rope, twist=6.0)
nr = int(a.lunghezza / a.passo)
for k in range(1, nr + 1):
    z = -k * a.passo + 0.05; c = top + Vector((0, 0, z - zt + zt)) - Vector((0, 0, zt)) + Vector((0, 0, zt)) + out * 0.04 * (k / nr)
    c.z = zt + z - 0.05
    tube(c - tang * (a.largo / 2 + 0.03), c + tang * (a.largo / 2 + 0.03), 0.022, 8, uv_wood)
sm = bpy.data.meshes.new(a.obj + "_Scala"); bm.to_mesh(sm); bm.free(); sm.materials.append(ob.active_material)
so = bpy.data.objects.new(a.obj + "_Scala", sm); so.matrix_world = ob.matrix_world.copy()
for c_ in ob.users_collection: c_.objects.link(so)
so.parent = ob; so.matrix_parent_inverse = ob.matrix_world.inverted()
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"tris": sum(len(p.vertices) - 2 for p in sm.polygons), "piano_z": round(zt, 3), "raggio": round(rad, 3), "pioli": nr})
