"""Toglie le macchie di colore finite sulla parte sbagliata di un vestito di Wren (22/12/2026).

Uso:
  blender -b --python heal_patch.py -- <outfit.glb> <out.glb> <nome>

Le basi hanno il colore di un pezzo proiettato sul pezzo vicino: bracciale sulla manica (default), camicia sul gilet
(narrows), pelliccia sulla borsa blu chiaro sul fianco e grigio sulla manica (cold), viola sulla falda (fever). Ogni voce di JOBS dice da dove si guarda la macchia,
il suo contorno in quella vista e quali colori sono sbagliati. Il colore nuovo e' la media dei campioni buoni vicini
sulla superficie. Piu' pezzi possono usare gli stessi texel (manica e fianco di default): guardare entrambi dopo. Cambia solo il colore: forma, normali e ruvidita' restano.
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

src, dst, look = sys.argv[sys.argv.index("--") + 1:][:3]
SPAN, SIDE = 0.36, 800  # vista ortografica: metri inquadrati e lato in pixel
LUMA = np.array([0.3, 0.59, 0.11])
light = lambda c: c @ LUMA
chroma = lambda c: (c.max(1) - c.min(1)) / np.maximum(c.max(1), 0.02)


def cream(c):
    return (light(c) > 0.55) & (chroma(c) < 0.35)


def leather(c):
    return (light(c) < 0.42) & (chroma(c) > 0.5)


def teal(c):
    return (c[:, 1] > c[:, 0] * 1.5) & (c[:, 2] > c[:, 0] * 1.4) & (light(c) < 0.5)


# ogni lavoro: viste (centro, direzione, contorno), cosa e' sbagliato, cosa e' buono, raggio dei campioni in metri
JOBS = {
    "default": [
        # prima il fianco dietro il braccio, poi la manica: alcuni texel sono in comune e deve vincere la manica
        dict(views=[((0.15, 0, 1.0), (1, -0.35, 0), [(330, 175), (505, 150), (515, 420), (330, 420), (270, 370)]),
                    ((0.15, 0, 1.0), (0.8, 0.6, 0), [(390, 175), (500, 160), (490, 420), (310, 420), (330, 300)])],
             wrong=lambda c: ~leather(c), good=lambda c: cream(c) & (light(c) > 0.62), part="trunk", span=0.6, reach=0.16, fall=1.6),
        dict(views=[
        ((0.36, 0, 1.13), (1, 0, 0), [(275, 245), (540, 210), (560, 420), (575, 650), (530, 640), (500, 590), (430, 548), (340, 548),
                                      (285, 590), (262, 640), (225, 600), (225, 560), (270, 430), (300, 340)]),
        ((0.36, 0, 1.13), (0.7, -0.7, 0), [(130, 240), (240, 275), (380, 260), (520, 480), (500, 610), (430, 550), (330, 550), (262, 590), (228, 640), (232, 720), (120, 640), (150, 500),
                                           (205, 500), (255, 440), (285, 350), (190, 335)]),
        ((0.36, 0, 1.13), (0.7, 0.7, 0), [(590, 215), (650, 225), (570, 330), (590, 420), (640, 560), (620, 700), (560, 690), (480, 605), (420, 560),
                                          (370, 545), (355, 480), (410, 350), (430, 310)])],
        wrong=lambda c: light(c) > 0, good=lambda c: cream(c) & (light(c) > 0.62), part="arm", reach=0.20, fall=1.6)],
    "fever": [dict(views=[((0.15, 0, 1.0), (1, -0.35, 0), [(250, 690), (440, 680), (480, 600), (580, 600), (700, 1150), (180, 1150)]),
                          ((0.15, 0, 1.0), (0.8, 0.6, 0), [(230, 700), (340, 680), (420, 560), (520, 560), (560, 1150), (150, 1150)])],
                   wrong=lambda c: (c[:, 2] > c[:, 1] * 0.62) & (c[:, 0] > 0.25) & (light(c) < 0.36), part="trunk", span=0.6,
                   good=lambda c: (c[:, 0] > 0.45) & (c[:, 0] > c[:, 1] * 2.2) & (c[:, 1] > c[:, 2] * 1.3), reach=0.15, fall=1.6)],
    "narrows": [
        dict(views=[((0.15, 0, 1.3), (0.35, -0.9, 0), [(335, 400), (396, 425), (388, 470), (377, 540), (370, 600), (368, 650), (376, 730), (355, 730),
                                                       (340, 650), (300, 690), (275, 690), (272, 480), (305, 425)])],
             wrong=lambda c: ~teal(c), good=teal, reach=0.06),
        dict(views=[((-0.15, 0, 1.3), (-0.35, -0.9, 0), [(402, 410), (430, 425), (475, 445), (515, 540), (485, 625), (455, 690), (428, 750),
                                                         (412, 750), (424, 660), (428, 600), (428, 540), (420, 470), (409, 430)])],
             wrong=lambda c: ~teal(c), good=teal, reach=0.06)],
    "cold": [
        dict(views=[((0.15, 0, 1.0), (0.8, -0.6, 0), [(410, 368), (655, 368), (660, 490), (540, 560), (415, 490)]),
                    ((0.15, 0, 1.0), (0.6, 0.8, 0), [(110, 375), (330, 370), (290, 480), (170, 560), (110, 500)])],
             wrong=lambda c: ~leather(c), good=leather, part="trunk", reach=0.07),
        dict(views=[((0.15, 0, 1.0), (0.8, -0.6, 0), [(90, 20), (580, 20), (580, 380), (90, 400)]),
                    ((0.15, 0, 1.0), (0.6, 0.8, 0), [(330, 0), (640, 0), (620, 190), (490, 380), (330, 380)])],
             wrong=lambda c: (c[:, 2] > c[:, 0] * 1.17) & (light(c) > 0.30),
             good=lambda c: (c[:, 2] > c[:, 0] * 1.04) & (c[:, 2] < c[:, 0] * 1.17) & (light(c) < 0.42) & (light(c) > 0.26),
             part="trunk", reach=0.12),
        dict(views=[((0.15, 0, 1.0), (0.6, 0.8, 0), [(500, 400), (800, 440), (800, 560), (500, 560)])],
             wrong=lambda c: (c[:, 2] > c[:, 0] * 1.04) & (light(c) > 0.35),
             good=lambda c: (c[:, 2] > c[:, 0] * 1.04) & (light(c) < 0.34) & (light(c) > 0.22),
             part="trunk", reach=0.08),
        # manica sinistra: grigio del cappotto proiettato sull'interno del braccio
        dict(views=[((0.30, 0, 1.13), way, [(0, 0), (800, 0), (800, 800), (0, 800)])
                    for way in ((-1, 0, 0), (0, 1, 0), (1, 0, 0), (0, -1, 0), (-0.7, 0.7, 0), (-0.7, -0.7, 0), (0.7, 0.7, 0), (0.7, -0.7, 0))],
             wrong=lambda c: (c[:, 0] < c[:, 2] * 1.05) & (light(c) < 0.5) & ((c[:, 2] < c[:, 0] * 1.2) | (light(c) < 0.385)),
             good=lambda c: (c[:, 2] > c[:, 0] * 1.2) & (light(c) > 0.385) & (light(c) < 0.5), part="arm", reach=0.12, fall=1.2)],
}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o)
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("WrenOutfit"))
me = body.data
node = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node
while node.type != "TEX_IMAGE":
    node = next(i for i in node.inputs if i.links).links[0].from_node
image = node.image
W, H = image.size
flat = np.empty(W * H * 4, np.float32)
image.pixels.foreach_get(flat)
flat = flat.reshape(-1, 4)
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
world = np.array(body.matrix_world)
co = np.array([v.co for v in me.vertices]) @ world[:3, :3].T + world[:3, 3]
arms = {g.index for g in body.vertex_groups if any(k in g.name for k in ("arm", "hand", "thumb", "f_"))}
on_arm = np.array([sum(g.weight for g in v.groups if g.group in arms) > 0.5 for v in me.vertices])
faces = [p for p in me.polygons if p.material_index == 0]
corners = np.array([p.vertices[:] for p in faces])
loops = np.array([p.loop_indices[:] for p in faces])


def inside(points, outline):
    hit, outline = np.zeros(len(points), bool), np.array(outline, float)
    for (x0, y0), (x1, y1) in zip(outline, np.roll(outline, -1, 0)):
        cross = (y0 > points[:, 1]) != (y1 > points[:, 1])
        with np.errstate(divide="ignore", invalid="ignore"):
            hit ^= cross & (points[:, 0] < (x1 - x0) * (points[:, 1] - y0) / (y1 - y0) + x0)
    return hit


def texels(chosen):
    """I texel dei triangoli scelti, con due texel di margine: indice, punto nel mondo, normale."""
    at, spot, way, gap_ = [], [], [], []
    for f in chosen:
        v, t = co[corners[f]], uv[loops[f]] * [W, H] - 0.5
        lo, hi = np.floor(t.min(0)).astype(int) - 2, np.ceil(t.max(0)).astype(int) + 3
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        e1, e2 = t[1] - t[0], t[2] - t[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-6:
            continue
        dx, dy = x - t[0, 0], y - t[0, 1]
        b, c = (dx * e2[1] - dy * e2[0]) / det, (dy * e1[0] - dx * e1[1]) / det
        rim = 2.0 / abs(det)
        gap = np.maximum.reduce([-b / (rim * np.hypot(*e2)), -c / (rim * np.hypot(*e1)), (b + c - 1) / (rim * np.hypot(*(e2 - e1)))])
        k = gap < 1
        at.append((y[k] % H) * W + x[k] % W)
        gap_.append(np.maximum(gap[k], 0))
        spot.append((1 - b[k] - c[k])[:, None] * v[0] + b[k][:, None] * v[1] + c[k][:, None] * v[2])
        n = np.cross(v[1] - v[0], v[2] - v[0])
        way.append(np.repeat((n / max(np.linalg.norm(n), 1e-12))[None], k.sum(), 0))
    order = np.argsort(np.concatenate(gap_), kind="stable")
    at, first = np.unique(np.concatenate(at)[order], return_index=True)
    return at, np.concatenate(spot)[order][first], np.concatenate(way)[order][first]


rng = np.random.default_rng(7)
# punti di prova su ogni triangolo: quelli grandi spuntano solo in parte da sotto cinture e borse
GRID = np.array([(a, b, 9 - a - b) for a in range(10) for b in range(10 - a)]) / 9 * 0.94 + 0.02
for job in JOBS[look]:
    # il braccio copre il fianco ("trunk") e il fianco non deve entrare nella manica ("arm"); il gilet tocca entrambi
    usable = {"arm": on_arm[corners].all(1), "trunk": ~on_arm[corners].any(1)}.get(job.get("part"), np.ones(len(faces), bool))
    tree = BVHTree.FromPolygons([Vector(p) for p in co], corners[usable].tolist())
    middle = co[corners].mean(1)
    center = np.mean([v[0] for v in job["views"]], 0)
    near = np.nonzero(usable & (np.linalg.norm(middle - center, axis=1) < 0.5))[0]
    seen = np.zeros(len(faces), bool)
    outlines, span = [], job.get("span", SPAN)
    for target, way, outline in job["views"]:
        way = Vector(way).normalized()
        turn = np.array(way.to_track_quat("Z", "Y").to_matrix())
        view = lambda p, m=turn, t=np.array(target): ((p - t) @ m)[:, :2] * [1, -1] * SIDE / span + SIDE / 2
        outlines.append((view, np.array(way), way, outline))
        cut = view(co[corners[near]].reshape(-1, 3)).reshape(-1, 3, 2)
        low, high = np.min(outline, 0), np.max(outline, 0)
        touch = near[((cut.max(1) > low) & (cut.min(1) < high)).all(1)]
        for f in touch:
            v = co[corners[f]]
            n = np.cross(v[1] - v[0], v[2] - v[0])
            if n @ np.array(way) <= 0:
                continue
            for p in GRID @ v:
                if tree.ray_cast(Vector(p) + way * 0.0015, way, 1.0)[0] is None:
                    seen[f] = True
                    break
    at, spot, way_ = texels(np.nonzero(seen)[0])
    mask = np.zeros(len(at), bool)
    for view, _, _, outline in outlines:
        mask |= inside(view(spot), outline)
    color = flat[at, :3].copy()
    bad = mask & job["wrong"](color)
    # attorno a ogni macchia restano texel sfumati: si allarga di 2 mm, senza uscire dal contorno
    pick = lambda k, n: rng.permutation(np.nonzero(k)[0])[:n]
    seeds = pick(bad, 40000)
    grow = KDTree(len(seeds))
    for n, i in enumerate(seeds):
        grow.insert(spot[i], n)
    grow.balance()
    for i in np.nonzero(mask & ~bad)[0]:
        if grow.find(spot[i])[2] < 0.002:
            bad[i] = True

    ring = near[np.linalg.norm(middle[near] - spot[bad].mean(0), axis=1) < job["reach"] + 0.12]
    s_at, s_spot, s_way = texels(ring)
    fresh = ~np.isin(s_at, at[bad]) & job["good"](flat[s_at, :3])
    chosen = pick(fresh, 60000)
    good = KDTree(len(chosen))
    for n, i in enumerate(chosen):
        good.insert(s_spot[i], n)
    good.balance()
    tint, normal = flat[s_at[chosen], :3], s_way[chosen]

    # il colore cambia piano: si calcola su punti radi (4 mm) e si sfuma fra quelli
    cell = np.round(spot[bad] / 0.004).astype(int)
    _, rep, back = np.unique(cell, axis=0, return_index=True, return_inverse=True)
    back = back.ravel()
    points, ways = spot[bad][rep], way_[bad][rep]
    fill = np.zeros((len(points), 3))
    for n, p in enumerate(points):
        found = good.find_range(Vector(p), job["reach"])
        if len(found) < 80:
            found = good.find_n(Vector(p), 200)
        ids, far = np.array([f[1] for f in found]), np.array([f[2] for f in found])
        w = 1 / (far + 0.006) ** job.get("fall", 3) * np.clip(normal[ids] @ ways[n] + 0.3, 0.02, None)
        fill[n] = (tint[ids] * w[:, None]).sum(0) / w.sum()
    soft = KDTree(len(points))
    for n, p in enumerate(points):
        soft.insert(p, n)
    soft.balance()
    new = np.zeros((int(bad.sum()), 3))
    for n, p in enumerate(spot[bad]):
        found = soft.find_n(p, 12)
        ids, far = [f[1] for f in found], np.array([f[2] for f in found])
        w = np.exp(-((far / 0.005) ** 2)) + 1e-9
        new[n] = (fill[ids] * w[:, None]).sum(0) / w.sum()
    grain = 1 + rng.normal(0, 0.006, len(new))
    flat[at[bad], :3] = np.clip(new * grain[:, None], 0, 1)
    print("HEAL", look, "texel", int(bad.sum()), "campioni", len(chosen), "da", color[bad].mean(0).round(2), "a", new.mean(0).round(2))

image.pixels.foreach_set(flat.ravel())
image.update()
image.pack()
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_yup=True, export_animations=False, export_skins=True,
                          export_image_format="AUTO", export_tangents=False)
print("HEAL scritto", dst)
