"""Occhi modellati a parte: due bulbi veri dietro le palpebre della base (22/12/2026).

Uso:
  blender -b --python eyes_head.py -- <testa di paint_head.glb> <testa.glb>

La base ha le palpebre scolpite ma l'occhio dipinto sulla pelle. Qui si misura la superficie dell'occhio, le si adagia
davanti una calotta liscia, che le palpebre coprono ai bordi, e le si da' una texture propria da 2048 (1024 per occhio)
con sclera, iride, pupilla e riflesso. Posizione e misura dell'iride vengono dalla tavola multivista.
"""
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

src, dst, cams = sys.argv[sys.argv.index("--") + 1:][:3]
VIEW, SIZE = 966.0, 1.1448
CENTRE = np.array([0.007, 0.0235, 0.530])
K = SIZE / VIEW
HALF = (0.096, 0.056)
NX, NZ = 163, 96
RES = 1024
CORNER = (8, 9)  # caselle fra il bordo dell'occhio dipinto e l'angolo della palpebra
RIM = 0.0030  # mezzo spessore dell'orlo della palpebra inferiore

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
head = next(o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("Icos"))
bvh = BVHTree.FromPolygons([tuple(head.matrix_world @ v.co) for v in head.data.vertices],
                           [p.vertices[:] for p in head.data.polygons])


def world(x, z):
    return CENTRE[0] + (x - VIEW / 2) * K, CENTRE[2] - (z - VIEW / 2) * K


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


img = next(n.image for n in head.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image
           and "rough" not in n.image.name and "normal" not in n.image.name)
W, H = img.size
tex_px = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(tex_px)
tex_px = tex_px.reshape(H, W, 4)
uv_head = head.data.uv_layers.active.data


def look(x, z):
    """Profondita' della superficie e che cosa c'e': 0 pelle, 1 iride, pupilla o ciglia, 2 bianco dell'occhio."""
    hit, _, face, _ = bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
    if hit is None:
        return None, 0
    poly = head.data.polygons[face]
    share = poly_3d_calc([head.matrix_world @ head.data.vertices[i].co for i in poly.vertices], hit)
    u = sum((uv_head[i].uv * w for i, w in zip(poly.loop_indices, share)), Vector((0, 0)))
    r, g, b = tex_px[min(int(u.y * H), H - 1), min(int(u.x * W), W - 1), :3]
    if min(r, g, b) > 0.62:
        return hit.y, 2
    return hit.y, 0 if r > 0.45 and 1.18 < r / max(g, 0.02) < 2.1 and g / max(b, 0.02) < 1.75 else 1


def spread(m):
    """Le caselle toccate da m, comprese quelle di m."""
    g = m.copy()
    g[1:] |= m[:-1]
    g[:-1] |= m[1:]
    g[:, 1:] |= m[:, :-1]
    g[:, :-1] |= m[:, 1:]
    return g


# centro e raggio dell'iride misurati sulla vista di fronte del concept (camere.json), riportati sulla testa
rig = json.load(open(cams))
S, cam = rig["scale"], rig["views"][0]
EYES = []
for (u, v), side in zip(rig["iris"], (-1, 1)):
    x, z = (u - cam["cx"]) / S, (cam["cy"] - v) / S
    for _ in range(8):
        y = bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0].y
        x = ((u - cam["cx"]) / S - y * np.sin(cam["yaw"])) / np.cos(cam["yaw"])
        z = ((cam["cy"] - v) / S - y * np.cos(cam["yaw"]) * np.sin(cam["pitch"])) / np.cos(cam["pitch"])
    at = ((x - CENTRE[0]) / K + VIEW / 2, VIEW / 2 - (z - CENTRE[2]) / K)
    EYES.append(((at[0] + 7 * side, at[1] + 1), at, rig["iris_r"] / S / K))
sheet = np.ones((RES, RES * 2, 4), np.float32)
verts, faces, uvs, normals = [], [], [], []
SKIRTS = []  # e la falda che lo raccorda alla pelle
LIDS = []  # bordo della palpebra inferiore di ogni occhio: x, z
for n, (cap, iris, radius) in enumerate(EYES):
    cx, cz = world(*cap)
    surf, kind = np.zeros((NZ, NX)), np.zeros((NZ, NX), int)
    for j in range(NZ):
        for i in range(NX):
            y, what = look(cx + (i / (NX - 1) * 2 - 1) * HALF[0], cz + (j / (NZ - 1) * 2 - 1) * HALF[1])
            surf[j, i], kind[j, i] = (0.0, 0) if y is None else (y, what)
    # superficie media dell'occhio, misurata su bianco e pupilla: cio' che sporge oltre e' palpebra o ciglia
    A, B = np.meshgrid(np.linspace(-1, 1, NX), np.linspace(-1, 1, NZ))
    off = np.hypot((A * HALF[0]) / K + cap[0] - iris[0], cap[1] - B * HALF[1] / K - iris[1])
    terms = np.stack([A ** p * B ** q for p in range(5) for q in range(5 - p)], -1)
    sure = (kind == 2) | (off < 0.75 * radius)
    for limit in (0.02, 0.008, 0.004, 0.003):
        fit = np.linalg.lstsq(terms[sure], surf[sure], rcond=None)[0]
        miss = surf - terms @ fit
        sure &= np.abs(miss) < limit
    eye = (kind > 0) & (np.abs(miss) < 0.0045)
    # dal centro dell'iride si allarga finche' la superficie e' continua: palpebre e ciglia sporgono con uno scalino
    zone = np.zeros_like(eye)
    zone[int((iris[1] - cap[1]) * -K / HALF[1] * NZ / 2 + NZ / 2), int((iris[0] - cap[0]) * K / HALF[0] * NX / 2 + NX / 2)] = True
    for _ in range(NX * 3):
        g = zone.copy()
        for axis, shift in ((0, 1), (0, -1), (1, 1), (1, -1)):
            g |= np.roll(zone, shift, axis) & eye & (np.abs(surf - np.roll(surf, shift, axis)) < 0.0024)
        if (g == zone).all():
            break
        zone = g
    # l'occhio dipinto della base finisce prima dell'angolo esterno: lo si prolunga fin li', a punta
    out_ = 1 if n else -1
    held = np.nonzero(zone.sum(0) > 6)[0]
    edge_c = held.max() if n else held.min()
    rows_ = np.nonzero(zone[:, edge_c - 4 * out_])[0]
    tip = CORNER[n]
    for q in range(-4, tip + 1):
        share_ = (q + 4) / (tip + 4)
        apex = rows_.min() + 0.62 * (rows_.max() - rows_.min())
        lo, hi = rows_.min() * (1 - share_) + apex * share_, rows_.max() * (1 - share_) + apex * share_
        if 0 <= edge_c + q * out_ < NX:
            zone[int(np.ceil(lo)):int(hi) + 1, edge_c + q * out_] = True
    # buchi di qualche casella dentro l'occhio (granelli scuri della texture): si chiudono
    full = zone.copy()
    for _ in range(3):
        full = spread(full)
    for _ in range(3):
        full = ~spread(~full)
    full = zone | (full & (np.abs(miss) < 0.006))

    def blur(m, rounds):
        for _ in range(rounds):
            m = (m * 4 + sum(np.roll(m, *q) for q in ((1, 0), (-1, 0), (1, 1), (-1, 1)))) / 8
        return m

    # il bulbo ricalca l'occhio della base, liscio, un filo piu' avanti; verso il bordo la maschera sfumata lo porta
    # dietro la superficie, cosi' il contorno e' una curva e non la scaletta delle caselle
    mass = blur(zone.astype(float), 8)
    ball = blur(np.where(zone, surf, 0.0), 8) / np.maximum(mass, 1e-6)
    ball = np.where(mass > 0.02, ball, 0.0)
    soft = blur(full.astype(float), 6)
    ball -= 0.0011 * np.clip((soft - 0.45) / 0.25, -3, 1)
    wide = (soft > 0.04) & (mass > 0.02)
    behind = soft < 0.45
    ball[behind] = np.maximum(ball[behind], surf[behind] + 0.0011 * np.clip((0.45 - soft[behind]) / 0.25, 0, 3))
    print("EYES", n, "caselle", int(zone.sum()), "bordo", int((wide & ~zone).sum()))
    # le normali seguono l'occhio intero, non il bordo che rientra: niente riga azzurra lungo la palpebra
    round_ = terms @ fit
    slope_z, slope_x = np.gradient(round_, 2 * HALF[1] / (NZ - 1), 2 * HALF[0] / (NX - 1))
    face_n = np.stack([slope_x, -np.ones_like(slope_x), slope_z], -1)
    face_n /= np.linalg.norm(face_n, axis=-1)[..., None]
    normals += face_n.reshape(-1, 3).tolist()
    first = len(verts)
    for j in range(NZ):
        for i in range(NX):
            a, b = i / (NX - 1) * 2 - 1, j / (NZ - 1) * 2 - 1
            verts.append((cx + a * HALF[0], ball[j, i], cz + b * HALF[1]))
            uvs.append(((n + i / (NX - 1)) / 2, j / (NZ - 1)))
    # orlo della palpebra inferiore: un cordoncino liscio dall'angolo interno a quello esterno, lungo il bordo vero
    COL, ROW = np.meshgrid(np.arange(NX), np.arange(NZ))
    inside = soft > 0.5
    mi, mj = COL[inside].mean(), ROW[inside].mean()
    turn_ = np.linspace(-np.pi, np.pi, 240, endpoint=False)
    reach_ = np.zeros(240)
    for q, t_ in enumerate(turn_):
        far_ = np.arange(0, 90, 0.25)
        ii, jj = mi + far_ * np.cos(t_), mj + far_ * np.sin(t_)
        ok = (ii >= 0) & (ii < NX - 1) & (jj >= 0) & (jj < NZ - 1)
        reach_[q] = far_[ok][soft[jj[ok].round().astype(int), ii[ok].round().astype(int)] > 0.5].max()
    px_, pz_ = mi + reach_ * np.cos(turn_), mj + reach_ * np.sin(turn_)
    first_, last_ = np.argmin(px_), np.argmax(px_)
    order_ = np.arange(first_, last_ + (240 if last_ < first_ else 0) + 1) % 240  # dal lato sinistro al destro, passando sotto
    way = np.stack([px_, pz_], 1)[order_]
    for _ in range(10):
        way[1:-1] = (way[:-2] + 2 * way[1:-1] + way[2:]) / 4
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
    at_ = np.linspace(0, run[-1], 60)
    along, low_edge = np.interp(at_, run, way[:, 0]), np.interp(at_, run, way[:, 1])
    side_n = np.stack([-np.gradient(low_edge), np.gradient(along)], 1)
    side_n /= np.linalg.norm(side_n, axis=1)[:, None]
    cover = np.where(soft > 0.02, ball, surf)
    front = np.array([min(cover[int(np.clip(j_ + d_ * m_[1], 0, NZ - 1)), int(np.clip(i_ + d_ * m_[0], 0, NX - 1))] for d_ in (-3, 0, 3))
                      for i_, j_, m_ in zip(along, low_edge, side_n)])
    front = np.convolve(np.pad(front, 4, mode="edge"), np.ones(9) / 9, "valid")
    lid_x = cx + (along / (NX - 1) * 2 - 1) * HALF[0]
    lid_z = cz + (low_edge / (NZ - 1) * 2 - 1) * HALF[1]
    LIDS.append((lid_x, lid_z))
    away = side_n * np.sign(((np.stack([along - mi, low_edge - mj], 1)) * side_n).sum(1))[:, None]
    SKIRTS.append((lid_x, lid_z, front, away, ((n + 0.02) / 2, 0.02)))
    # sotto l'orlo e nell'angolo il bulbo si tuffa dietro la pelle distesa, seguendo la curva e non le caselle
    below = ROW < np.interp(COL, along[np.argsort(along)], low_edge[np.argsort(along)])
    dive = np.where(below, 0.016, 0.004 * ((COL - edge_c) * out_ >= 0))
    ball = ball + dive * ( np.clip((0.47 - soft) / 0.30, 0, 1))
    for v_ in range(NX * NZ):
        verts[v_ - NX * NZ] = (verts[v_ - NX * NZ][0], float(ball.flat[v_]), verts[v_ - NX * NZ][2])
    grid0 = len(verts) - NX * NZ
    for j in range(NZ - 1):
        for i in range(NX - 1):
            if wide[j:j + 2, i:i + 2].all():
                q = grid0 + j * NX + i
                faces.append((q, q + 1, q + NX + 1, q + NX))
    under_ = []
    for x_, z_ in zip(lid_x[15:45], lid_z[15:45]):  # tinta vera della pelle sotto l'occhio
        hit, _, face_, _ = bvh.ray_cast(Vector((x_, -2, z_ - 0.022)), Vector((0, 1, 0)))
        poly = head.data.polygons[face_]
        u = sum((uv_head[i].uv for i in poly.loop_indices), Vector((0, 0))) / 3
        under_.append(tex_px[min(int(u.y * H), H - 1), min(int(u.x * W), W - 1), :3])
    lid_tone = np.median(under_, 0) * (1.03, 0.96, 0.95)
    print("EYES palpebra, tinta", lid_tone.round(2))
    spot = ((n + 0.02) / 2, 0.02)
    ring = 8
    first = len(verts)
    for t_, i_, j_, y_, m_ in zip(np.linspace(-1, 1, 60), along, low_edge, front, side_n):
        thick = RIM * (1 - abs(t_) ** 6) + 1e-5
        for r_ in range(ring):
            turn = 2 * np.pi * r_ / ring
            flat_n = (np.sin(turn) * m_[0], -np.cos(turn), np.sin(turn) * m_[1])
            verts.append((cx + (i_ / (NX - 1) * 2 - 1) * HALF[0] + thick * np.sin(turn) * m_[0], y_ + 0.0004 - thick * 0.7 * np.cos(turn),
                          cz + (j_ / (NZ - 1) * 2 - 1) * HALF[1] + thick * np.sin(turn) * m_[1]))
            normals.append(list(flat_n))
            uvs.append(spot)
    for a_ in range(59):
        for r_ in range(ring):
            q = first + a_ * ring
            faces.append((q + r_, q + ring + r_, q + ring + (r_ + 1) % ring, q + (r_ + 1) % ring))
    # texture: distanza dal centro dell'iride in unita' di raggio
    g = (np.arange(RES) + .5) / RES * 2 - 1
    A, B = np.meshgrid(g, g)
    ix, iz = world(*iris)
    r0 = radius * K
    X, Z = (cx + A * HALF[0] - ix) / r0, (cz + B * HALF[1] - iz) / r0
    R, T = np.hypot(X, Z), np.arctan2(Z, X)
    white = np.array([0.67, 0.635, 0.61])
    col = np.broadcast_to(white, (RES, RES, 3)).copy()
    col *= (1 - 0.42 * step(0.15, 1.35, Z))[..., None]                       # ombra della palpebra
    col *= 1 - 0.18 * step(1.2, 2.2, np.abs(X))[..., None] * np.array([0.4, 1.0, 1.0])  # angoli piu' rosati
    fibre = sum(np.sin(T * f + p) * w for f, p, w in ((23, .3, .4), (41, 1.7, .3), (67, 4.1, .2), (97, 2.2, .1)))
    glow = step(-0.35, 0.95, -Z)[..., None]                         # iride piu' chiara in basso
    brown = np.array([0.085, 0.042, 0.030]) * (1 - glow) + np.array([0.430, 0.190, 0.075]) * glow
    brown *= (1 + 0.08 * fibre * step(0.5, 0.7, R))[..., None]
    brown *= (1 - 0.72 * step(0.80, 1.0, R))[..., None]                       # anello scuro
    m = (1 - step(0.975, 1.035, R))[..., None]
    col = col * (1 - m) + brown * m
    m = (1 - step(0.44, 0.70, R))[..., None]
    col = col * (1 - m) + np.array([0.035, 0.018, 0.012]) * m
    for hx, hz, hr, s in ((-0.46, 0.30, 0.17, 0.95),):
        m = (1 - step(hr * 0.5, hr, np.hypot(X - hx, Z - hz)))[..., None] * s
        col = col * (1 - m) + np.array([1.0, 0.97, 0.92]) * m
    col[:RES // 16, :RES // 16] = lid_tone  # colore dell'orlo, in un angolo che l'occhio non usa
    sheet[:, n * RES:(n + 1) * RES, :3] = np.clip(col, 0, 1)

# la base ha due pieghe scolpite sotto l'occhio, che nel concept non ci sono: la pelle si distende come una membrana
hv = np.array([head.matrix_world @ v.co for v in head.data.vertices])
_, weld = np.unique(np.round(hv, 6), axis=0, return_inverse=True)
weld = weld.ravel()
pick = np.empty(weld.max() + 1, int)
pick[weld] = np.arange(len(weld))
pts = hv[pick]
calm = np.zeros(len(pts))
for lid_x, lid_z in LIDS:
    order = np.argsort(lid_x)
    pad_ = 0.018
    drop_ = np.interp(pts[:, 0], lid_x[order], lid_z[order]) - pts[:, 2]
    near = (pts[:, 1] < -0.12) & (pts[:, 0] > lid_x.min() - pad_) & (pts[:, 0] < lid_x.max() + pad_)
    side_ = np.minimum(pts[:, 0] - lid_x.min(), lid_x.max() - pts[:, 0])
    calm = np.maximum(calm, near * step(0.0005, 0.004, drop_) * (1 - step(0.024, 0.040, drop_)) * step(-pad_, 0.006, side_))
edge_ = np.array([e.vertices[:] for e in head.data.edges])
ea, eb = weld[edge_].T
live = (calm[ea] > 0) | (calm[eb] > 0)
ea, eb = ea[live], eb[live]
count_ = np.maximum(np.bincount(np.r_[ea, eb], minlength=len(pts)), 1)
for _ in range(700):
    mean_ = np.stack([np.bincount(np.r_[ea, eb], np.r_[pts[eb, i], pts[ea, i]], len(pts)) for i in range(3)], 1) / count_[:, None]
    pts += np.where(calm[:, None] > 0, (mean_ - pts) * calm[:, None], 0)
hv = pts[weld]
print("EYES pelle distesa sotto gli occhi, vertici", int((calm > 0.5).sum()))
back_ = np.linalg.inv(np.array(head.matrix_world))
head.data.vertices.foreach_set("co", (hv @ back_[:3, :3].T + back_[:3, 3]).ravel())
head.data.update()
tri_ = np.array([p.vertices[:] for p in head.data.polygons])
area_ = np.cross(hv[tri_[:, 1]] - hv[tri_[:, 0]], hv[tri_[:, 2]] - hv[tri_[:, 0]])
nor_ = np.stack([np.bincount(weld[tri_].ravel(), np.repeat(area_[:, i], 3)) for i in range(3)], 1)
nor_ /= np.maximum(np.linalg.norm(nor_, axis=1), 1e-12)[:, None]
head.data.normals_split_custom_set_from_vertices(nor_[weld])

# falda dall'orlo alla pelle: di tre quarti, fra i due, non resta uno spiraglio sul bulbo
skin_ = BVHTree.FromPolygons(hv.tolist(), tri_.tolist())
for lid_x, lid_z, front, away, spot in SKIRTS:
    first = len(verts)
    for a_ in range(60):
        ends = min(1.0, min(a_, 59 - a_) / 5)
        for b_ in range(6):
            out_x, out_z = lid_x[a_] + away[a_, 0] * 0.0036 * b_ / 5 * ends, lid_z[a_] + away[a_, 1] * 0.0036 * b_ / 5 * ends
            hit = skin_.ray_cast(Vector((out_x, -2, out_z)), Vector((0, 1, 0)))[0]
            base_ = front[a_] if hit is None else hit.y
            k_ = step(0, 1, b_ / 5)
            verts.append((out_x, (front[a_] - 0.0004) * (1 - k_) + (base_ + 0.0030) * k_, out_z))
            normals.append((away[a_, 0] * 0.35, -0.93, away[a_, 1] * 0.35))
            uvs.append(spot)
    for a_ in range(59):
        for b_ in range(5):
            q = first + a_ * 6 + b_
            faces.append((q, q + 1, q + 7, q + 6))

mesh = bpy.data.meshes.new("Wren_Eyes")
used, inverse = np.unique(np.array(faces), return_inverse=True)
faces = inverse.reshape(-1, 4).tolist()
verts, uvs = [verts[i] for i in used], np.array(uvs)[used]
mesh.from_pydata(verts, [], faces)
layer = mesh.uv_layers.new(name="UVMap")
loop = np.empty(len(mesh.loops), int)
mesh.loops.foreach_get("vertex_index", loop)
layer.data.foreach_set("uv", uvs[loop].ravel())
mesh.shade_smooth()
mesh.normals_split_custom_set_from_vertices(np.array(normals)[used])
image = bpy.data.images.new("T_Wren_Eyes_BC", RES * 2, RES)
image.pixels.foreach_set(sheet.ravel())
image.pack()
mat = bpy.data.materials.new("Wren_Eyes_Head")
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = image
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.75
bsdf.inputs["Metallic"].default_value = 0.0
mesh.materials.append(mat)
eyes = bpy.data.objects.new("Wren_Eyes", mesh)
bpy.context.scene.collection.objects.link(eyes)
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True)
eyes.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO")
