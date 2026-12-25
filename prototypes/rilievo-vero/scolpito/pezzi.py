"""PROTOTYPE - NOT FOR PRODUCTION
Shapes to carve: the test house (walls, plinth, three roofs, trunk, log) and a reader for simple
GLB/OBJ meshes. Metres, y up; the front wall lies on z = 0 and looks towards +z."""
import json
import struct

import numpy as np
from scipy.ndimage import median_filter

from scolpisci import Chart, Curve, Side, plane, ring, smooth, sweep, unit
from triangola import importance

WIDTH, DEPTH, EAVE, PITCH = 4.6, 3.4, 2.42, 40.0
BEND = 0.08  # radius of the corners: stones turn around them instead of being cut
RISE = float(np.tan(np.radians(PITCH)))
DOOR, WINDOW = (0.75, 1.65, 2.0), (2.65, 3.6, 1.05, 1.98)  # x0, x1, top / x0, x1, y0, y1
QUARTER = BEND * np.pi / 2


def walls_path():
    side, front = DEPTH - BEND, WIDTH - 2 * BEND
    return Curve((0, -DEPTH), 90, [(side, 0), (QUARTER, -90), (front, 0), (QUARTER, -90), (side, 0)])


def at_x(x):
    """Run along the walls of a point of the front."""
    return DEPTH - BEND + QUARTER + x - BEND


def reveals(wall, corners, depth, sides):
    """Sides of an opening: their stones carry on from the wall (same picture, folded)."""
    out = []
    n = len(corners)
    for i in sides:
        a, b = np.array(corners[i], float), np.array(corners[(i + 1) % n], float)
        size = float(np.linalg.norm(b - a))
        d = (b - a) / size
        o = np.array([d[1], -d[0]])
        A, B = wall.geo(a[None])[0], wall.geo(b[None])[0]
        geo = plane(B, (A - B) / size, (0, 0, -1))
        uv = (lambda b, d, o: lambda P: b - P[..., :1] * d + P[..., 1:] * o)(b, d, o)
        out.append(Chart(geo, [ring([(0, 0), (size, 0), (size, depth), (0, depth)])], wall.uv_off, wall.h0, wall.amp, uv))
    return out


def walls(flat):
    def make(mat):
        path, top = walls_path(), 4.0
        L = path.length
        geo = sweep(path, Curve((0, top), -90, [(top, 0)]))
        bottom, eave = top - 0.55, top - EAVE
        ridge = eave - RISE * DEPTH / 2
        x0, x1, dt = at_x(DOOR[0]), at_x(DOOR[1]), top - DOOR[2]
        outline = [(0, eave), (DEPTH / 2, ridge), (DEPTH - BEND, eave), (L - DEPTH + BEND, eave), (L - DEPTH / 2, ridge),
                   (L, eave), (L, bottom), (x1, bottom), (x1, dt), (x0, dt), (x0, bottom), (0, bottom)]
        w0, w1, wb, wt = at_x(WINDOW[0]), at_x(WINDOW[1]), top - WINDOW[2], top - WINDOW[3]
        hole = [(w0, wb), (w1, wb), (w1, wt), (w0, wt)]
        wall = Chart(geo, [ring(outline), ring(hole)], (0.31, 0.12), 0.55, 0.0 if flat else 1.0)
        return [wall] + reveals(wall, hole, 0.3, range(4)) + reveals(wall, outline, 0.3, (7, 8, 9))
    return make


def plinth(flat):
    def make(mat):
        path = walls_path()
        L = path.length
        lip = 0.05 * np.pi / 2
        profile = Curve((-0.06, 0.66), 0, [(0.09, 0), (lip, -90), (0.72, 0)])
        T = profile.length
        geo = sweep(path, profile)
        x0, x1 = at_x(DOOR[0]), at_x(DOOR[1])
        amp = 0.0 if flat else (lambda P: smooth(P[..., 1] / 0.08))
        a = Chart(geo, [ring([(0, 0), (x0, 0), (x0, T), (0, T)], {1: 0.32})], (0.0, 0.4), 0.5, amp)
        b = Chart(geo, [ring([(x1, 0), (L, 0), (L, T), (x1, T)], {3: 0.32})], (0.0, 0.4), 0.5, amp)
        return [a, b]
    return make


def drops(chart, mat, s0, s1, about, reach, gap):
    """Line where a row of tiles, shingles or straw ends, near t = about: real pieces end there,
    so the eave takes their outline. Runs without a step end `gap` metres after the row."""
    s = np.arange(s0, s1, 0.003)
    t = np.arange(about - 0.24, about + 0.24, 0.0015)
    P = np.stack(np.meshgrid(s, t), -1)
    a, chart.amp = chart.amp, 1.0
    lift = chart.lift(mat, P)
    chart.amp = a
    k = 5
    fall = lift[:-k] - lift[k:]
    score = np.clip(fall, 0, None).mean(1)
    row = int(np.argmax(np.convolve(score, np.ones(9), "same") * (1 - np.abs(t[:-k] - about) * 1.5)))
    lo, hi = max(0, row - int(reach / 0.0015)), row + int(reach / 0.0015)
    part = fall[lo:hi]
    line = t[lo + part.argmax(0)] + 0.0015
    line = np.where(part.max(0) > 0.012, line, t[row] + gap)
    line = median_filter(line, 5, mode="nearest")
    pts = np.stack([s, line], -1)
    pts = pts[importance(np.c_[pts, chart.lift(mat, pts) if chart.amp else 0 * s]) > 0.003]
    pts[0, 0], pts[-1, 0] = s0, s1
    return pts


def slope(flat, kind):
    """One slope, ridge to eave. The other one is the same mesh, turned half way round."""
    over = {"terracotta": 0.36, "cedar": 0.40, "thatch": 0.42}[kind]
    verge = 0.33
    length = (DEPTH / 2 + over) / np.cos(np.radians(PITCH))
    top_y = EAVE + RISE * DEPTH / 2 + 0.13

    def make(mat):
        width = WIDTH + 2 * verge
        u = 0.0
        if kind == "terracotta":
            # Whole tiles: the verges fall in the channel beside a cover tile.
            column = mat.h.mean(0)
            pitch = mat.tile / 6
            fold = np.array([column[(np.arange(6) * mat.n // 6 + i) % mat.n].mean() for i in range(mat.n // 6)])
            u = fold.argmin() / mat.n * mat.tile
            width = round(width / pitch) * pitch
        path = Curve((WIDTH / 2 - width / 2, -DEPTH / 2), 0, [(width, 0)])
        amp = 0.0 if flat else 1.0
        straw = kind == "thatch"
        profile = Curve((0, top_y + (0.16 if straw else 0.0)), -PITCH, [(length + 0.5, 0)])
        skirt, verge_skirt = (0.13, 0.13) if straw else (0.02, 0.06)
        lean = 0.35 if straw else 0.0
        hollow = (0.017, 0.07) if kind == "terracotta" else None
        c = Chart(sweep(path, profile), [], (u, 0.0), 0.35, amp)
        if flat:
            c.rings = [ring([(0, 0), (width, 0), (width, length), (0, length)], {1: verge_skirt, 2: skirt, 3: verge_skirt})]
            return [c]
        line = drops(c, mat, 0.0, width, length, 0.05, 0.03 if kind == "terracotta" else 0.0)
        a, b = line[0], line[-1]
        c.rings = [[Side([(0, 0), (width, 0)]), Side([(width, 0), b], verge_skirt), Side(line[::-1], skirt, lean, hollow), Side([a, (0, 0)], verge_skirt)]]
        return [c]
    return make


def ridge(flat, kind):
    width = WIDTH + 0.72

    def make(mat):
        y = EAVE + RISE * DEPTH / 2 + 0.13
        amp = 0.0 if flat else 1.0
        if kind == "thatch":
            a = np.radians(PITCH)
            r, run = 0.2, 0.42
            # Saddle of straw: up the far slope, over, down to a jagged edge on this side.
            half = r * np.sin(a) + run * np.cos(a)
            start = (-half, y + 0.16 + 0.1 - run * np.sin(a))
            profile = Curve(start, PITCH, [(run, 0), (2 * r * a, -2 * PITCH), (run + 0.3, 0)])
            path = Curve((WIDTH / 2 - width / 2, -DEPTH / 2), 0, [(width, 0)])
            T = 2 * run + 2 * r * a
            c = Chart(sweep(path, profile), [], (0.6, 0.3), 0.5, amp)
            c.rings = [ring([(0, 0), (width, 0), (width, T), (0, T)], {0: 0.05, 1: 0.05, 2: 0.05, 3: 0.05})]
            if not flat:
                line = drops(c, mat, 0.0, width, T, 0.09, 0.0)
                c.rings = [[Side([(0, 0), (width, 0)], 0.05), Side([(width, 0), line[-1]], 0.05),
                            Side(line[::-1], 0.03, 0.3), Side([line[0], (0, 0)], 0.05)]]
            return [c]
        r = 0.15 if kind == "terracotta" else 0.11
        arc = np.pi * r
        width2 = WIDTH + 0.7

        def geo(P):
            f = P[..., 0] / r - np.pi / 2
            return np.stack([WIDTH / 2 + width2 / 2 - P[..., 1], y - 0.075 + r * np.cos(f), -DEPTH / 2 + r * np.sin(f)], -1)
        if kind == "terracotta":
            column = mat.h.mean(0)
            fold = np.array([column[(np.arange(6) * mat.n // 6 + i) % mat.n].mean() for i in range(mat.n // 6)])
            high = np.flatnonzero(fold > (fold.max() + fold.min()) / 2 + 0.1 * np.ptp(fold))
            # A single cover tile, stretched over the half round.
            low = (fold.argmin() + np.sort((high - fold.argmin()) % len(fold))[[0, -1]]) / mat.n * mat.tile
            k = (low[1] - low[0]) / arc
            uv = lambda P: np.stack([low[0] + P[..., 0] * k, P[..., 1]], -1)
        else:
            uv = None
        c = Chart(geo, [ring([(0, 0), (arc, 0), (arc, width2), (0, width2)], {0: 0.03, 1: 0.04, 2: 0.03, 3: 0.04})],
                  (0, 0), 0.5, amp * 0.8, uv)
        return [c]
    return make


def trunk(flat, radius_tiles, height, root):
    def make(mat):
        r = radius_tiles * mat.tile / (2 * np.pi)
        turn = 2 * np.pi * r
        path = Curve((0, r), 0, [(turn, -360)])
        # Turning right (towards -z) with the outside on the right: a full circle around (0, 0).
        profile = Curve((0, height), -90, [(height + 0.1, 0)])

        def swell(s, t, y):
            f = s / r
            low = np.exp(-np.clip(y, 0, None) / 0.38)
            lobes = 0.5 + 0.5 * np.cos(5 * f + 0.7 * np.sin(2 * f + 1))
            return root * (low * (0.25 + 0.95 * lobes ** 1.5) - 0.05 * y + 0.12 * np.sin(2 * f + 0.9 * y))
        extra = swell if root else None
        T = height + 0.1 if root else height
        # The picture climbs like a screw: no outline that repeats at every tile.
        screw = lambda P: np.stack([P[..., 0] + (0.31 if root else 0.0) * P[..., 1], P[..., 1]], -1)
        c = Chart(sweep(path, profile, extra), [ring([(0, 0), (turn, 0), (turn, T), (0, T)])], (0.2, 0.1), 0.6,
                  0.0 if flat else 1.0, screw)
        return [c]
    return make


def house():
    jobs = []
    for flat in (False, True):
        f = "piatto_" if flat else ""
        o = {"levels": (0.004,), "grid": 0.01} if flat else {}
        jobs += [(f + "muro", "mortared_fieldstone", walls(flat), o), (f + "basamento", "drystone_wall", plinth(flat), o),
                 (f + "tronco", "conifer_bark", trunk(flat, 2, 6.5, 0.3), o),
                 (f + "ciocco", "conifer_bark", trunk(flat, 1, 1.5, 0.0), o)]
        for kind, m in (("terracotta", "terracotta_tiles"), ("cedar", "cedar_shingles"), ("thatch", "thatch_layered")):
            jobs += [(f + "falda_" + kind, m, slope(flat, kind), o), (f + "colmo_" + kind, m, ridge(flat, kind), o)]
    return jobs


# --- meshes from a file ----------------------------------------------------------------------

def read_obj(path):
    v, vt, tri, uvt = [], [], [], []
    for line in open(path):
        w = line.split()
        if not w:
            continue
        if w[0] == "v":
            v.append([float(x) for x in w[1:4]])
        elif w[0] == "vt":
            vt.append([float(w[1]), 1 - float(w[2])])
        elif w[0] == "f":
            c = [[int(x) for x in q.split("/")[:2]] for q in w[1:]]
            c = [(a - 1 if a > 0 else a + len(v), b - 1 if b > 0 else b + len(vt)) for a, b in c]
            for i in range(1, len(c) - 1):
                tri.append([c[0][0], c[i][0], c[i + 1][0]])
                uvt.append([c[0][1], c[i][1], c[i + 1][1]])
    return np.array(v)[np.array(tri)], np.array(vt)[np.array(uvt)]


def read_glb(path):
    """Every primitive of every mesh, node transforms ignored: apply them before exporting."""
    raw = open(path, "rb").read()
    n = struct.unpack_from("<I", raw, 12)[0]
    doc, body = json.loads(raw[20:20 + n]), raw[28 + n:]

    def data(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        kind = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        size = np.dtype(kind).itemsize * wide
        at, step = view.get("byteOffset", 0) + a.get("byteOffset", 0), view.get("byteStride", size)
        rows = np.frombuffer(body, "u1", step * (a["count"] - 1) + size, at)
        rows = np.lib.stride_tricks.as_strided(rows, (a["count"], size), (step, 1))
        return np.frombuffer(rows.tobytes(), kind).reshape(-1, wide)
    p, t = [], []
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            i = data(prim["indices"]).ravel().astype(int).reshape(-1, 3)
            p.append(data(prim["attributes"]["POSITION"]).astype(float)[i])
            t.append(data(prim["attributes"]["TEXCOORD_0"]).astype(float)[i])
    return np.concatenate(p), np.concatenate(t)


def mesh_file(path, material, uv_m):
    """Every UV island becomes a chart. `uv_m` = metres of one UV unit; islands must not be mirrored."""
    pos, uv = read_glb(path) if path.endswith(".glb") else read_obj(path)
    uv = uv * uv_m
    p, q = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    if np.median(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]) < 0:  # glTF faces are counter clockwise
        pos, uv = pos[:, ::-1], uv[:, ::-1]
    n = len(pos)
    _, w = np.unique(np.round(pos.reshape(-1, 3) * 1e4).astype(int), axis=0, return_inverse=True)
    w = w.reshape(n, 3)
    _, c = np.unique(np.round(np.c_[pos.reshape(-1, 3), uv.reshape(-1, 2)] * 1e4).astype(int), axis=0, return_inverse=True)
    c = c.reshape(n, 3)
    face = np.cross(pos[:, 2] - pos[:, 0], pos[:, 1] - pos[:, 0])
    where = {}
    for f in range(n):
        for i in range(3):
            where[(c[f, i], c[f, (i + 1) % 3])] = (f, i)
    isle = np.full(n, -1)
    charts = []
    for seed in range(n):
        if isle[seed] >= 0:
            continue
        isle[seed], todo, mine = len(charts), [seed], []
        while todo:
            f = todo.pop()
            mine.append(f)
            for i in range(3):
                g = where.get((c[f, (i + 1) % 3], c[f, i]))
                if g and isle[g[0]] < 0:
                    isle[g[0]] = len(charts)
                    todo.append(g[0])
        nxt, at = {}, {}
        for f in mine:
            for i in range(3):
                a, b = c[f, i], c[f, (i + 1) % 3]
                at[a] = uv[f, i]
                if (b, a) not in where:
                    nxt[a] = b
        rings = []
        while nxt:
            a = next(iter(nxt))
            line = []
            while a in nxt:
                line.append(at[a])
                a = nxt.pop(a)
            rings.append(ring(line))
        rings.sort(key=lambda r: -np.ptp(np.array([s.pts[0] for s in r]), axis=0).prod())
        around = np.zeros((w.max() + 1, 3))  # smooth inside the island
        np.add.at(around, w[mine].ravel(), np.repeat(face[mine], 3, 0))
        geo, frame = soup(pos[mine], uv[mine], unit(around[w[mine]]))
        charts.append(Chart(geo, rings, frame=frame))
    return path.split("/")[-1].rsplit(".", 1)[0], material, charts, {}


def soup(pos, uv, smoothed):
    """Functions (s, t) -> position and frame of a set of triangles, by nearest triangle."""
    a, ab, ac = uv[:, 0], uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    det = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
    tan = unit(((pos[:, 1] - pos[:, 0]) * ac[:, 1:] - (pos[:, 2] - pos[:, 0]) * ab[:, 1:]) / det[:, None])

    def find(P):
        q = P.reshape(-1, 2)
        best, who, W = np.full(len(q), -1e9), np.zeros(len(q), int), np.zeros((len(q), 3))
        for f in range(len(a)):
            d = q - a[f]
            v = (d[:, 0] * ac[f, 1] - d[:, 1] * ac[f, 0]) / det[f]
            x = (ab[f, 0] * d[:, 1] - ab[f, 1] * d[:, 0]) / det[f]
            b = np.stack([1 - v - x, v, x], -1)
            m = b.min(1) > best + 1e-9
            best[m], who[m], W[m] = b.min(1)[m], f, b[m]
        return who, W

    def geo(P):
        f, W = find(P)
        return (pos[f] * W[..., None]).sum(1).reshape(P.shape[:-1] + (3,))

    def frame(P):
        f, W = find(P)
        s = P.shape[:-1] + (3,)
        return (pos[f] * W[..., None]).sum(1).reshape(s), unit((smoothed[f] * np.clip(W, 0, 1)[..., None]).sum(1)).reshape(s), tan[f].reshape(s)
    return geo, frame
