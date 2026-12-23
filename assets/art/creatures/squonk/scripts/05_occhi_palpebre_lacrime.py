"""Mesh finale dello squonk: foro chiuso, bulbi, palpebre, lacrime vere. Salva corpo.blend e squonk_v.glb"""

import os, sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5)
W = sys.argv[-1]  # cartella di lavoro
GLB = os.path.join(REPO, "assets/art/creatures/squonk/squonk.glb")

import bpy, bmesh, numpy as np, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

z = np.load(W + "/v2.npz")
V, keep, c, Rb, strand = z["V"], z["keep"], z["c"], float(z["Rb"]) - 0.0007, z["strand"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
o = [o for o in bpy.data.objects if o.type == "MESH"][0]
me = o.data
Mi = o.matrix_world.inverted()
for x in list(bpy.data.objects):
    if x is not o:
        bpy.data.objects.remove(x)
o.parent = None
o.matrix_world = Matrix.Identity(4)
me.vertices.foreach_set("co", V.astype(np.float32).ravel())
if me.has_custom_normals:
    bpy.context.view_layer.objects.active = o
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
for a in [a.name for a in me.attributes if a.name in ("sharp_edge", "sharp_face")]:
    me.attributes.remove(me.attributes[a])
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
uv = bm.loops.layers.uv.active
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~keep)[0]], context="FACES")
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
bm.verts.ensure_lookup_table()
be = [e for e in bm.edges if e.is_boundary]
print("bordi", len(be))
# anelli di bordo
seen = set()
loops = []
for e in be:
    if e in seen:
        continue
    st = [e]
    g = []
    while st:
        q = st.pop()
        if q in seen:
            continue
        seen.add(q)
        g.append(q)
        for v in q.verts:
            st += [k for k in v.link_edges if k.is_boundary and k not in seen]
    loops.append(g)
fill = []
for g in loops:
    p = sum((e.verts[0].co for e in g), Vector()) / len(g)
    print("anello", len(g), [round(x * 1000, 1) for x in p])
    if abs(p.x) > 0.028 and abs(p.x) < 0.05 and 0.115 < p.z < 0.13:
        r = bmesh.ops.triangle_fill(bm, edges=g, use_beauty=True)
        fs = [f for f in r["geom"] if isinstance(f, bmesh.types.BMFace)]
        r = bmesh.ops.subdivide_edges(
            bm,
            edges=list({e for f in fs for e in f.edges if not all(l.face not in fs for l in e.link_loops) and all(k in fs for k in e.link_faces)}),
            cuts=1,
            use_grid_fill=False,
        )
        cand = {f for v in {v for e in g if e.is_valid for v in e.verts} for f in v.link_faces}
        fs = [f for f in bm.faces if all(l[uv].uv.length_squared == 0 for l in f.loops) or f in fs]
        bmesh.ops.triangulate(bm, faces=[f for f in fs if f.is_valid and len(f.verts) > 3])
        fs = [f for f in bm.faces if abs(f.calc_center_median().x - p.x) < 0.01 and all(l[uv].uv.length_squared == 0 for l in f.loops)] or fs
        # texture della pelle della guancia li' vicino: una faccia di riferimento e la sua scala
        ref = min(
            (f for f in bm.faces if f not in fs and f.calc_center_median().y < -0.12),
            key=lambda f: (f.calc_center_median() - (p + Vector((math.copysign(0.0105, p.x), 0.004, -0.004)))).length,
        )
        L = ref.loops
        P = [l.vert.co for l in L]
        U = [l[uv].uv for l in L]
        n = ref.normal
        e1 = (P[1] - P[0]).normalized()
        e2 = n.cross(e1)
        A = np.array([[(P[1] - P[0]).dot(e1), (P[1] - P[0]).dot(e2)], [(P[2] - P[0]).dot(e1), (P[2] - P[0]).dot(e2)]])
        B = np.array([[*(U[1] - U[0])], [*(U[2] - U[0])]])
        J = np.linalg.solve(A, B)
        cu = sum(U, Vector((0, 0))) / 3
        for f in fs:
            f.smooth = True
            for l in f.loops:
                d = l.vert.co - p
                q = np.array([d.dot(e1), d.dot(e2)]) * 0.45 @ J
                l[uv].uv = (cu.x + q[0], cu.y + q[1])
        fill += fs
        print("  chiuso", len(fs))
# via il baffo di paglia della base
from scipy.spatial import cKDTree

sp_ = np.array([v.co[:] for v in bm.verts if v.co.x > 0.02 and v.co.y < -0.12])
kt = cKDTree(sp_[:, [0, 2]])


def BAF(v):
    i = kt.query_ball_point((-v.co.x, v.co.z), 0.004)
    return bool(i) and v.co.y < sp_[i, 1].min() - 0.0012


via = [v for v in bm.verts if -0.06 < v.co.x < -0.027 and 0.072 < v.co.z < 0.105 and v.co.y < -0.16 and BAF(v)]
print("baffo", len(via))
bmesh.ops.delete(bm, geom=via, context="VERTS")
hb = [e for e in bm.edges if e.is_boundary]
nuove = bmesh.ops.holes_fill(bm, edges=hb, sides=14)["faces"]
# i tappi piccoli prendono un punto solo della texture: un triangolo tirato fra isole diverse coprirebbe mezza guancia
for f in nuove:
    q0 = f.loops[0][uv].uv.copy()
    for l in f.loops:
        l[uv].uv = q0
fill += nuove
bm.normal_update()
fv = {v for f in fill if f.is_valid and f not in nuove for v in f.verts}
for _ in range(2):
    fv |= {e.other_vert(v) for v in list(fv) for e in v.link_edges}
bmesh.ops.recalc_face_normals(bm, faces=[f for f in fill if f.is_valid])
for f in fill:
    if f.is_valid and f not in nuove and f.normal.y > 0:
        f.normal_flip()
for _ in range(25):
    bmesh.ops.smooth_vert(bm, verts=list(fv), factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
for f in bm.faces:
    f.smooth = True
bm.faces.index_update()
toppa = {f.index for f in fill if f.is_valid}
bm.to_mesh(me)
bm.free()
me.update()
o.name = me.name = "Squonk"
print("tri", len(me.polygons))
t = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons])


def obj(name, vs, fs, uvs, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata(vs, [], fs)
    u = m.uv_layers.new(name="UVMap")
    for p in m.polygons:
        p.use_smooth = True
        for l in p.loop_indices:
            u.data[l].uv = uvs[m.loops[l].vertex_index]
    b = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(b)
    m.materials.append(mat)
    return b


def mat(n, col, r, a=1):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = r
    p.inputs["Alpha"].default_value = a
    if a < 1:
        m.surface_render_method = "BLENDED"
    return m


MO = mat("M_Squonk_Eyes", (1, 1, 1), 0.12)
ML = mat("M_Squonk_Lids", (1, 1, 1), 0.6)
MT = mat("M_Squonk_Tears", (0.85, 0.93, 1), 0.03, 0.45)
info = {}
for s, S in ((1, "L"), (-1, "R")):
    C = Vector((c[0] * s, c[1], c[2]))
    # bulbo: polo sull'asse dello sguardo
    a = math.radians(13) * s
    el = math.radians(-6)
    g = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)))
    rx = Vector((0, 0, 1)).cross(g).normalized() * 1
    up = g.cross(rx)
    vs = [C + g * (Rb * 1.025)]
    uvs = [(0.25, 0.5)]
    fs = []
    NA, NR = 56, 22
    for j in range(1, NR + 1):
        th = math.radians(115) * j / NR
        rr = Rb * (1 + 0.025 * max(0, math.cos(min(math.pi / 2, th * 2.6))))
        for i in range(NA):
            ph = 2 * math.pi * i / NA
            vs.append(C + (g * math.cos(th) + (rx * math.cos(ph) + up * math.sin(ph)) * math.sin(th)) * rr)
            q = th / math.radians(118) * 0.5
            uvs.append((0.25 + 0.5 * q * math.cos(ph), 0.5 + q * math.sin(ph)))
    fs += [(0, 1 + i, 1 + (i + 1) % NA) for i in range(NA)]
    for j in range(NR - 1):
        for i in range(NA):
            p = 1 + j * NA
            fs.append((p + i, p + NA + i, p + NA + (i + 1) % NA, p + (i + 1) % NA))
    b = obj("Eye_" + S, vs, fs, uvs, MO)
    if sum((p.normal.dot(p.center - C)) for p in b.data.polygons) < 0:
        b.data.flip_normals()
    # palpebre: asse dall'angolo interno a quello esterno
    I_ = Vector((0.0172 * s, -0.189, 0.1395))
    O = Vector((0.0452 * s, -0.1815, 0.1335))
    ax = (O - I_).normalized()
    fw = Vector((math.sin(math.radians(28)) * s, -math.cos(math.radians(28)), 0))
    fw = (fw - ax * fw.dot(ax)).normalized()
    uu = fw.cross(ax) * (-1 if s > 0 else 1)
    if uu.z < 0:
        uu = -uu
    for nm, e0, e1, rk in (("Lid_Up_", 17, 118, 1.075), ("Lid_Low_", -40, -110, 1.05)):
        vs = []
        uvs = []
        fs = []
        NB, NC = 34, 12
        prof = [(e0, rk - 0.03), (e0, rk + 0.012)] + [(e0 + (e1 - e0) * (k / NC) ** 1.3, rk + 0.012 * math.exp(-k / 1.2)) for k in range(1, NC + 1)]
        for k, (e, r) in enumerate(prof):
            for i in range(NB + 1):
                b_ = math.radians(-86 + 172 * i / NB)
                arco = math.cos(b_)
                ee = math.radians(e * (0.35 + 0.65 * arco) if k < 2 or True else e)
                vs.append(C + (ax * math.sin(b_) + (fw * math.cos(ee) + uu * math.sin(ee)) * math.cos(b_)) * Rb * r)
                uvs.append((0.5 + 0.5 * (0.02 + 0.96 * i / NB), (0.5 if "Up" in nm else 0) + 0.5 * (0.03 + 0.94 * k / (len(prof) - 1))))
        for k in range(len(prof) - 1):
            for i in range(NB):
                p = k * (NB + 1) + i
                fs.append((p, p + 1, p + NB + 2, p + NB + 1))
        b = obj(nm + S, vs, fs, uvs, ML)
        if sum(p.normal.dot(p.center - C) for p in b.data.polygons) < 0:
            b.data.flip_normals()
    info[S] = dict(C=C[:], ax=ax[:], up=uu[:], fw=fw[:], gaze=g[:])
    # lacrime: rigagnolo che segue la guancia
    N, K = 46, 7
    vs = []
    uvs = []
    fs = []
    for j in range(N):
        v = j / (N - 1)
        zz = 0.1268 - 0.045 * v
        x = 0.0365 + 0.0045 * math.sin(v * 2.2) - 0.002 * math.sin(v * 6) * v
        w_ = (0.0021 + 0.0012 * math.exp(-(((v - 0.03) / 0.06) ** 2)) + 0.0009 * v) * min(1, (1 - v) / 0.05 + 0.15) ** 0.5
        for i in range(K):
            q = -1 + 2 * i / (K - 1)
            p = Vector(((x + q * w_) * s, -0.4, zz))
            h, n, _, _ = t.ray_cast(p, Vector((0, 1, 0)))
            vs.append(h + n * (0.00025 + 0.0011 * (1 - q * q) * (1 if v < 0.93 else (1 - v) / 0.07)))
            uvs.append(((q + 1) / 2, 1 - v * 0.8))
    for j in range(N - 1):
        for i in range(K - 1):
            p = j * K + i
            fs.append((p, p + 1, p + K + 1, p + K))
    # velo sul bordo della palpebra di sotto
    k0 = len(vs)
    M_ = 30
    for i in range(M_ + 1):
        b_ = -1 + 2 * i / M_
        an = math.radians(200 + 140 * i / M_)
        px = 0.0312 + 0.0128 * math.cos(an)
        pz = 0.1385 + 0.0118 * math.sin(an) - (px - 0.0312) * 0.32
        for q, (da, off) in enumerate(((-0.0013, 0.0002), (0, 0.0008), (0.0014, 0.0003))):
            h, n, _, _ = t.ray_cast(Vector((px * s, -0.4, pz - da)), Vector((0, 1, 0)))
            hb = C + ((h - C).normalized()) * Rb * 1.004
            h = h if (h - C).length > Rb * 1.004 else hb
            vs.append(h + (h - C).normalized() * off)
            uvs.append((q / 2, 1 - 0.0 * i))
    for i in range(M_):
        for q in range(2):
            p = k0 + i * 3 + q
            fs.append((p, p + 3, p + 4, p + 1))
    b = obj("Tears_" + S, vs, fs, uvs, MT)
    if sum(p.normal.y for p in b.data.polygons) > 0:
        b.data.flip_normals()


def pelo(vs, fs, uvs, p, d, L, r, giu, seme):
    d = Vector(d).normalized()
    p = Vector(p) - d * 0.0015
    lat = d.cross(Vector((0, 0, 1))).normalized()
    K = 9
    b = len(vs)
    for k in range(K + 1):
        t_ = k / K
        q = p + d * L * t_ + Vector((0, 0, -giu * L * t_ * t_)) + lat * seme * L * t_ * t_
        rr = r * (1 - t_) ** 0.7 + 0.00003
        up_ = lat.cross(d)
        for j in range(5):
            a = j * 2 * math.pi / 5
            vs.append(q + (lat * math.cos(a) + up_ * math.sin(a)) * rr)
            uvs.append((0.75, 0.5 + 0.5 * 0.075))
    for k in range(K):
        for j in range(5):
            i0 = b + k * 5
            fs.append((i0 + j, i0 + (j + 1) % 5, i0 + 5 + (j + 1) % 5, i0 + 5 + j))


import random

random.seed(4)
vs = []
fs = []
uvs = []
for s in (1, -1):
    for x, zz, L, g_ in ((0.017, 0.1135, 0.034, 0.30), (0.0195, 0.109, 0.040, 0.38), (0.0215, 0.1045, 0.036, 0.45), (0.0165, 0.1055, 0.027, 0.5)):
        h, n, _, _ = t.ray_cast(Vector((x * s, -0.4, zz)), Vector((0, 1, 0)))
        pelo(
            vs, fs, uvs, h, (s * 0.9, -0.42, 0.12 + random.uniform(-0.1, 0.1)), L * random.uniform(0.9, 1.1), 0.00026, g_, random.uniform(-0.12, 0.12)
        )
for i in range(64):
    y = random.uniform(-0.13, 0.17)
    x = random.gauss(0, 0.022)
    h, n, _, _ = t.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)))
    if h is None:
        continue
    pelo(
        vs,
        fs,
        uvs,
        h,
        (n.x * 0.8 + random.uniform(-0.25, 0.25), 0.75 + random.uniform(-0.2, 0.3), n.z * 0.9),
        random.uniform(0.007, 0.017),
        0.00019,
        random.uniform(-0.1, 0.45),
        random.uniform(-0.3, 0.3),
    )
b = obj("Hairs", vs, fs, uvs, ML)
b.data.update()
import bmesh as _b

q = _b.new()
q.from_mesh(b.data)
_b.ops.recalc_face_normals(q, faces=q.faces[:])
q.to_mesh(b.data)
q.free()
import json

json.dump(info, open(W + "/occhi.json", "w"))
bpy.ops.wm.save_as_mainfile(filepath=W + "/corpo.blend")
cp = o.copy()
cp.data = me.copy()
bpy.context.collection.objects.link(cp)
q = bmesh.new()
q.from_mesh(cp.data)
q.faces.ensure_lookup_table()
bmesh.ops.delete(q, geom=[q.faces[i] for i in toppa], context="FACES")
q.to_mesh(cp.data)
q.free()
for x in bpy.data.objects:
    x.select_set(x is cp)
bpy.ops.export_scene.gltf(filepath=W + "/corpo.glb", export_format="GLB", use_selection=True)
