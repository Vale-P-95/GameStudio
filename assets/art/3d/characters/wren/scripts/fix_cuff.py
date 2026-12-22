"""Polsini della divisa di scriven: camicia bianca e orlo della manica interi anche dal lato del palmo (22/12/2026).

Uso:
  blender -b --python fix_cuff.py -- <outfit.glb> <out.glb>

Nella base il lato del palmo aveva pelle, grigio e arancio sopra la camicia e sull'orlo blu. La forma invece e' giusta:
il bordo della manica e quello della camicia sono due gradini netti. Qui si srotola il polso (angolo, quota), si trovano
i due gradini nel raggio della superficie e si ridipinge da un gradino all'altro. Cambiano solo colore e ruvidita'.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
TURNS, ROWS = 720, 500  # risoluzione della mappa srotolata
YS = np.linspace(-0.10, 0.09, ROWS)  # quota lungo DEF-hand: 0 = polso, + = dita
ROW = YS[1] - YS[0]
FAR = 0.12
TRIM = (0.0025, 0.0095)  # cordoncino rosso: distanza dall'orlo della manica
LUMA = np.array([0.3, 0.59, 0.11])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("WrenOutfit"))
me = body.data
shader = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def texture(socket):
    node = socket.links[0].from_node
    while node.type != "TEX_IMAGE":
        node = next(i for i in node.inputs if i.links).links[0].from_node
    return node.image


def pixels(image):
    out = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(out)
    return out.reshape(image.size[1], image.size[0], 4)


def store(image, values):
    image.pixels.foreach_set(values.ravel())
    image.update()
    image.pack()


def step(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def blur(m, around, along):
    for axis, n in ((1, around), (0, along)):
        k = np.exp(-0.5 * (np.arange(-2 * n, 2 * n + 1) / n) ** 2)
        k /= k.sum()
        pad = [(0, 0), (0, 0)]
        pad[axis] = (2 * n, 2 * n)
        p = np.pad(m, pad, mode="wrap" if axis == 1 else "edge")
        m = np.apply_along_axis(lambda r: np.convolve(r, k, "valid"), axis, p)
    return m


def ledge(score, low, high, stiff):
    """Il percorso chiuso attorno al polso che segue il gradino piu' netto fra due quote per angolo."""
    score = score.copy()
    rows = np.arange(ROWS)[:, None]
    score[(rows < low) | (rows > high)] = -1
    wide = np.concatenate([score] * 3, 1)  # tre giri: quello in mezzo si chiude su se stesso
    best, came = wide[:, 0].copy(), np.zeros(wide.shape, int)
    for a in range(1, wide.shape[1]):
        options = np.stack([np.roll(best, s) - stiff * abs(s) for s in range(-3, 4)])
        pick = options.argmax(0)
        came[:, a] = np.arange(ROWS) - (pick - 3)
        best = options.max(0) + wide[:, a]
    path = np.zeros(wide.shape[1], int)
    path[-1] = best.argmax()
    for a in range(wide.shape[1] - 1, 0, -1):
        path[a - 1] = came[path[a], a] % ROWS
    line = path.astype(float)
    line = np.convolve(line, np.ones(7) / 7, "same")
    return line[TURNS:2 * TURNS]


base_image, rough_image = texture(shader.inputs["Base Color"]), texture(shader.inputs["Roughness"])
base, rough = pixels(base_image), pixels(rough_image)
H, W = base.shape[:2]
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)

for S in "RL":
    into = (rig.matrix_world @ rig.data.bones[f"DEF-hand.{S}"].matrix_local).inverted() @ body.matrix_world
    points = np.array([into @ v.co for v in me.vertices])
    arm = {g.index for g in body.vertex_groups if g.name.endswith("." + S) and any(k in g.name for k in ("forearm", "hand", "thumb"))}
    mine = np.array([sum(g.weight for g in v.groups if g.group in arm) > 0.5 for v in me.vertices])
    faces = [p for p in me.polygons if p.material_index == 0 and mine[list(p.vertices)].all()]
    tree = BVHTree.FromPolygons([Vector(p) for p in points], [tuple(p.vertices) for p in faces])
    levels = np.linspace(-0.1, 0.02, 9)
    held = points[mine]
    middle = []
    for y in levels:
        ring = held[np.abs(held[:, 1] - y) < 0.012][:, [0, 2]]
        middle.append((ring.min(0) + ring.max(0)) / 2)
    lean, start = np.polyfit(levels, np.array(middle), 1)
    axis = lambda y: np.minimum(y, 0.03)[..., None] * lean + start

    radius, color = np.zeros((ROWS, TURNS)), np.zeros((ROWS, TURNS, 3))
    for i, y in enumerate(YS):
        c = axis(np.array(y))
        for a in range(TURNS):
            d = Vector((math.cos(a / TURNS * math.tau), 0, math.sin(a / TURNS * math.tau)))
            hit, _, k, gap = tree.ray_cast(Vector((c[0], y, c[1])) + d * FAR, -d, FAR)
            if hit is None:
                continue
            radius[i, a] = FAR - gap
            f = faces[k]
            p, q, r = (points[v] for v in f.vertices)
            m = np.linalg.lstsq(np.stack([q - p, r - p], 1), np.array(hit) - p, rcond=None)[0]
            t = uv[list(f.loop_indices)]
            u = t[0] + m[0] * (t[1] - t[0]) + m[1] * (t[2] - t[0])
            color[i, a] = base[int(u[1] * H) % H, int(u[0] * W) % W, :3]

    drop = np.zeros_like(radius)
    drop[2:-2] = radius[:-4] - radius[4:]
    wrist = np.zeros(TURNS)
    hem = ledge(np.clip(drop / 0.004, 0, 1), wrist + int(0.44 * ROWS), wrist + int(0.70 * ROWS), 0.25)
    edge = ledge(np.clip(np.abs(drop) / 0.004, 0, 1), hem + 14, hem + 75, 0.06)
    print("CUFF", S, "orlo manica", YS[hem.astype(int)].min().round(3), YS[hem.astype(int)].max().round(3),
          "camicia larga mm", ((edge - hem) * ROW * 1000).min().round(1), ((edge - hem) * ROW * 1000).max().round(1))

    rows = np.arange(ROWS)[:, None]
    light, spread_ = color @ LUMA, color.max(2) - color.min(2)
    shirt = (rows > hem + 3) & (rows < edge - 3)
    clean = shirt & (light > 0.6) & (spread_ < 0.16)
    white = np.median(color[clean], 0)
    sleeve = (rows < hem - 1) & (rows > hem - 0.034 / ROW)
    blue = sleeve & (color[..., 2] > color[..., 0] * 1.3)
    cloth = np.median(color[blue & (rows > hem - 0.028 / ROW) & (rows < hem - 0.012 / ROW)], 0)
    red_px = sleeve & (color[..., 0] > 0.3) & (color[..., 1] < 0.12) & (color[..., 2] < 0.15)
    red = np.median(color[red_px], 0)
    skin_like = sleeve & (color[..., 1] > 0.2)
    bad_sleeve = np.clip(blur(skin_like.astype(float), 3, 2) * 4, 0, 1)
    bad_shirt = np.clip(blur((shirt & ~clean).astype(float), 6, 3) * 3, 0, 1)
    skin = np.median(color[(rows > edge + 6) & (rows < edge + 40) & (light > 0.45)], 0)
    below = np.minimum(hem + 5, ROWS - 1).astype(int)
    inner = radius[below, np.arange(TURNS)]  # raggio della camicia appena sotto l'orlo
    rim_ = np.array([radius[max(int(h) - 14, 0):int(h) - 4, n].min() for n, h in enumerate(hem)])
    inner = np.minimum(inner, rim_ - 0.0025)  # alla radice del pollice la mano sporge quanto la manica

    # ogni texel del polso: dove sta sulla mappa srotolata e su quale strato
    at_, spot_, gap_ = [], [], []
    for f in faces:
        v = points[list(f.vertices)]
        if v[:, 1].max() < YS[int(hem.min())] - 0.04 or v[:, 1].min() > YS[int(edge.max())] + 0.03:
            continue
        t = uv[list(f.loop_indices)] * [W, H] - 0.5
        lo, hi = np.floor(t.min(0)).astype(int) - 2, np.ceil(t.max(0)).astype(int) + 3
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        e1, e2 = t[1] - t[0], t[2] - t[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-6:
            continue
        dx, dy = x - t[0, 0], y - t[0, 1]
        b, c = (dx * e2[1] - dy * e2[0]) / det, (dy * e1[0] - dx * e1[1]) / det
        # due texel di margine oltre il triangolo, altrimenti le cuciture della UV restano come righe
        rim = 2.0 / abs(det)
        gap = np.maximum.reduce([-b / (rim * np.hypot(*e2)), -c / (rim * np.hypot(*e1)), (b + c - 1) / (rim * np.hypot(*(e2 - e1)))])
        k = gap < 1
        gap_.append(np.maximum(gap[k], 0))
        b, c = b[k][:, None], c[k][:, None]
        at_.append((y[k] % H) * W + x[k] % W)
        spot_.append((1 - b - c) * v[0] + b * v[1] + c * v[2])
    order = np.argsort(np.concatenate(gap_), kind="stable")  # un texel dentro un triangolo vince su uno di margine
    at, first = np.unique(np.concatenate(at_)[order], return_index=True)
    p = np.concatenate(spot_)[order][first]
    away = p[:, [0, 2]] - axis(p[:, 1])
    a = (np.arctan2(away[:, 1], away[:, 0]) / math.tau * TURNS).round().astype(int) % TURNS
    r = np.linalg.norm(away, axis=1)
    row = (p[:, 1] - YS[0]) / ROW
    i = np.clip(row.round().astype(int), 0, ROWS - 1)
    up = (hem[a] - row) * ROW  # metri sopra l'orlo della manica
    flat = base.reshape(-1, 4)
    now = flat[at, :3].copy()
    new = now.copy()

    on_sleeve = (up > -0.0015) & (up < 0.034) & (r > inner[a] + 0.0012)
    outside = r > radius[i, a] - 0.0015
    k = np.where(outside, bad_sleeve[i, a], (now[:, 1] > 0.2).astype(float))
    k = np.where(up < 0.002, 1.0, k)[:, None] * on_sleeve[:, None]
    new = new * (1 - k) + cloth * k
    k = (step(TRIM[0] - 0.0008, TRIM[0] + 0.0008, up) * (1 - step(TRIM[1] - 0.0008, TRIM[1] + 0.0008, up)) * on_sleeve * outside)[:, None]
    new = new * (1 - k) + red * k

    on_shirt = (up < 0.02) & (row < edge[a] + 1) & ~on_sleeve & ~(outside & (up > 0.0005)) & (r < inner[a] + 0.012) & (r > inner[a] - 0.012)
    shade = 1 - 0.12 * (1 - step(0.0, 0.006, -up))  # ombra leggera sotto l'orlo della manica
    k = np.where(row > hem[a] + 3, bad_shirt[np.minimum(i, (edge[a] - 4).astype(int)), a], 1.0)[:, None] * on_shirt[:, None]
    new = new * (1 - k) + white * shade[:, None] * k

    # macchie brune e grigie sulla pelle, appena sotto la camicia
    past = (row - edge[a]) * ROW
    near = (past > 0) & (past < 0.022) & ~on_shirt & ~on_sleeve
    dim = 1 - step(0.62, 0.85, (now @ LUMA) / (skin @ LUMA))
    grey = (now.max(1) - now.min(1) < 0.3 * now.max(1)) & (now @ LUMA > 0.2)  # resti di camicia sulla pelle
    dim = np.maximum(dim * (r < inner[a] + 0.004), grey)
    k = (near * dim * (1 - step(0.014, 0.022, past)))[:, None]
    new = new * (1 - k) + skin * k
    flat[at, :3] = np.clip(new, 0, 1)

    painted = at[on_shirt | (on_sleeve & (up < 0.012))]
    if rough.shape == base.shape:
        flat = rough.reshape(-1, 4)
        flat[painted, 1] = np.clip(flat[painted, 1], 0.7, 0.95)
    print("CUFF", S, "bianco", white.round(2), "blu", cloth.round(2), "rosso", red.round(2), "texel", len(painted))

store(base_image, base)
store(rough_image, rough)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_yup=True, export_animations=False, export_skins=True,
                          export_image_format="AUTO", export_tangents=False)
print("CUFF scritto", dst)
