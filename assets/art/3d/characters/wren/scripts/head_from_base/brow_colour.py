"""Sopracciglia e ciocche del colore giusto, seguendo la forma della base (22/12/2026).

Uso:
  blender -b --python brow_colour.py -- <outfit.glb> <out.glb> <cedar|narrows|scriven>

Perche': sulle basi Hunyuan di questi look il disegno delle sopracciglia (e di qualche ciocca) e' spostato
rispetto al rilievo, quindi parte del rilievo resta color pelle e in gioco si legge come un bordo chiaro.
La texture della base non si tocca (REGOLE §3.10): la mesh si taglia lungo il contorno del rilievo
(brow_outlines.json, metri, vista di fronte, x e z) e le facce dentro il contorno passano a un materiale
del colore di capelli e sopracciglia. Il bordo del colore coincide con lo spigolo, senza sfumature.
"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

src, dst, look = sys.argv[sys.argv.index("--") + 1:][:3]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = json.load(open(os.path.join(HERE, "brow_outlines.json")))[look]
X0, X1, Z0, Z1, STEP = -0.09, 0.09, 1.525, 1.625, 0.0002
SKIN_LUMA = 0.27  # sotto e' capello, sopra e' pelle (texture sRGB)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
obj = bpy.data.objects["WrenOutfit"]
me = obj.data
mw = obj.matrix_world.copy()
inv = mw.inverted()
head = next(i for i, m in enumerate(me.materials) if m.name.endswith("_Head"))
img = next(i for i in bpy.data.images if i.name.endswith("Head_BC"))
W, H = img.size
px = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(px)
px = px.reshape(H, W, 4)[..., :3]


def inside(x, z, poly):
    hit = False
    for (xa, za), (xb, zb) in zip(poly, poly[1:] + poly[:1]):
        if (za > z) != (zb > z) and x < (xb - xa) * (z - za) / (zb - za) + xa:
            hit = not hit
    return hit


bm = bmesh.new()
bm.from_mesh(me)
bm.transform(mw)
bvh = BVHTree.FromBMesh(bm)
uvl = bm.loops.layers.uv.active


def front(face, tol=0.002):
    """La faccia e' quella che si vede di fronte (non dietro un'altra)."""
    c = face.calc_center_median()
    p = bvh.ray_cast(Vector((c.x, -1.0, c.z)), Vector((0, 1, 0)))[0]
    return p is not None and c.y - p.y < tol and c.y < 0.0


def colour(face, point):
    w = poly_3d_calc([v.co for v in face.verts], point)
    u = sum(q * lp[uvl].uv.x for q, lp in zip(w, face.loops))
    v = sum(q * lp[uvl].uv.y for q, lp in zip(w, face.loops))
    return px[int(v * H) % H, int(u * W) % W]


def luma(face):
    pts = [face.calc_center_median()]
    pts += [pts[0].lerp(v.co, 0.8) for v in face.verts]
    return max(float(colour(face, p).mean()) for p in pts)


# colore dei capelli visto di fronte, prima dei tagli
bm.faces.ensure_lookup_table()
nx, nz = int((X1 - X0) / STEP), int((Z1 - Z0) / STEP)
view = np.zeros((nz, nx, 3), np.float32)
for i in range(nz):
    for j in range(nx):
        p, _, k, _ = bvh.ray_cast(Vector((X0 + (j + .5) * STEP, -1, Z0 + (i + .5) * STEP)), Vector((0, 1, 0)))
        if p is not None and bm.faces[k].material_index == head:
            view[i, j] = colour(bm.faces[k], p)
lum = view.mean(-1)
good = (lum > 0.02) & (lum < SKIN_LUMA * 0.8)
for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)) * 3:
    good &= np.roll(good, s, ax)  # via i texel di bordo sfumati verso la pelle
hair = np.median(view[good], 0)


def fill(rgb, ok):
    """Riempie i buchi per diffusione dal grosso al fine."""
    levels = [(rgb * ok[..., None], ok.astype(np.float32))]
    while min(levels[-1][1].shape) > 2:
        c, w = levels[-1]
        c = np.pad(c, ((0, c.shape[0] % 2), (0, c.shape[1] % 2), (0, 0)))
        w = np.pad(w, ((0, w.shape[0] % 2), (0, w.shape[1] % 2)))
        c = c[::2, ::2] + c[1::2, ::2] + c[::2, 1::2] + c[1::2, 1::2]
        w = w[::2, ::2] + w[1::2, ::2] + w[::2, 1::2] + w[1::2, 1::2]
        levels.append((c, w))
    c, w = levels[-1]
    up = np.where(w[..., None] > 0, c / np.maximum(w, 1e-6)[..., None], hair)
    for c, w in reversed(levels[:-1]):
        h_, w_ = w.shape
        zi, xi = (np.arange(h_) - .5) / 2, (np.arange(w_) - .5) / 2
        z0 = np.clip(np.floor(zi).astype(int), 0, up.shape[0] - 1)
        x0 = np.clip(np.floor(xi).astype(int), 0, up.shape[1] - 1)
        z1, x1 = np.minimum(z0 + 1, up.shape[0] - 1), np.minimum(x0 + 1, up.shape[1] - 1)
        fz, fx = np.clip(zi - z0, 0, 1)[:, None, None], np.clip(xi - x0, 0, 1)[None, :, None]
        big = (up[z0][:, x0] * (1 - fx) + up[z0][:, x1] * fx) * (1 - fz)
        big += (up[z1][:, x0] * (1 - fx) + up[z1][:, x1] * fx) * fz
        a = np.clip(w, 0, 1)[..., None]
        up = np.where(a > 0, c / np.maximum(w, 1e-6)[..., None], big)
    return up


hair_tex = fill(view, good)
brow = hair * 1.15
grad = np.linspace(0.94, 1.06, nz)[:, None, None]
brow_tex = np.broadcast_to(brow, (nz, nx, 3)) * grad
# mezza texture ai capelli, mezza alle sopracciglia
tex = np.vstack([hair_tex, brow_tex])
tex = np.dstack([np.clip(tex, 0, 1), np.ones(tex.shape[:2])]).astype(np.float32)
name = look.capitalize()
out = bpy.data.images.new(f"T_Wren{name}Hair_BC", nx, 2 * nz)
out.pixels.foreach_set(tex.ravel())
out.pack()
base = me.materials[head]
mat = bpy.data.materials.new(f"M_Wren{name}_Hair")
mat.use_nodes = True
bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tn = mat.node_tree.nodes.new("ShaderNodeTexImage")
tn.image = out
mat.node_tree.links.new(tn.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.8
bs.inputs["Metallic"].default_value = 0.0
mat.use_backface_culling = base.use_backface_culling
me.materials.append(mat)
slot = len(me.materials) - 1

done = {}
for kind, half in (("hair", 0), ("brow", 1)):
    for poly in OUT[kind]:
        # taglia le facce davanti lungo ogni lato del contorno
        for (xa, za), (xb, zb) in zip(poly, poly[1:] + poly[:1]):
            a, b = Vector((xa, 0, za)), Vector((xb, 0, zb))
            d = b - a
            if d.length < 1e-6:
                continue
            d.normalize()
            n = Vector((-d.z, 0, d.x))
            lo, hi = -0.0002, (b - a).length + 0.0002
            cut = []
            for f in bm.faces:
                if f.material_index != head:
                    continue
                s = [(v.co - a).dot(n) for v in f.verts]
                if min(s) > -1e-6 or max(s) < 1e-6:
                    continue
                t = [Vector((v.co.x - xa, 0, v.co.z - za)).dot(d) for v in f.verts]
                if max(t) < lo or min(t) > hi or min(v.co.y for v in f.verts) > 0.0:
                    continue
                if front(f, 0.004):
                    cut.append(f)
            geom = cut + list({e for f in cut for e in f.edges}) + list({v for f in cut for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=a, plane_no=n, dist=1e-6)
        k = 0
        for f in bm.faces:
            if f.material_index != head:
                continue
            c = f.calc_center_median()
            if not inside(c.x, c.z, poly) or not front(f, 0.004 if half else 0.002):
                continue
            if half == 0 and luma(f) < SKIN_LUMA:
                continue
            f.material_index = slot
            for lp in f.loops:
                p = lp.vert.co
                v = min(max((p.z - Z0) / (Z1 - Z0), 0.01), 0.99)
                lp[uvl].uv = (min(max((p.x - X0) / (X1 - X0), 0.01), 0.99), (v + half) / 2)
            k += 1
        done[kind] = done.get(kind, 0) + k
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.transform(inv)
bm.to_mesh(me)
bm.free()
print("BROW", look, done, "colore", (hair * 255).round(), "facce", len(me.polygons))
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=dst, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
