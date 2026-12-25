"""PROTOTYPE - NOT FOR PRODUCTION
Re-cuts the stones of the kit pieces that already exist: every loose stone of a GLB becomes a split
block (flat faces, narrow broken edges, chips, thin beds) inside its own old outline.

  python3 spacca.py <piece.glb> <out folder> [--seed 7] [--soil Y] [--map sandstone.webp]
                    [--boulder]          one big rock: more cuts, thicker beds, no atlas
Writes <name>.glb, <name>_LOD1.glb, <name>_prima.glb (the old one, no textures) and <name>.json.
Same surfaces, materials, UV cells and vertex colours as the source, so KitLibrary can load it."""
import argparse
import json
import struct
import time
import zlib
from pathlib import Path

import fast_simplification
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_erosion
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree

GROW = 0.004  # metres a cut stone may stand out of the old hull
JOINT = np.array([0.52, 0.40, 0.29])  # colour of the earth in the joints, over that of the stone
ROW = (1024 / 4096, 2048 / 4096)  # stone rows of the atlas (kit_surface.gdshader)
CELL = 512 / 4096
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


# ---------------------------------------------------------------- GLB
def read_glb(path):
    raw = Path(path).read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]

    def values(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        kind, wide = TYPES[a["componentType"]], WIDTH[a["type"]]
        assert view.get("byteStride", wide * kind().itemsize) == wide * kind().itemsize
        at = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        out = np.frombuffer(blob, kind, a["count"] * wide, at).reshape(-1, wide)
        return out / np.iinfo(kind).max if a.get("normalized") else out.astype(float)

    parts = []
    for node in doc["nodes"]:
        assert not {"matrix", "rotation", "scale", "translation"} & set(node), "node transform"
        for p in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            a = {k: values(v) for k, v in p["attributes"].items()}
            n = len(a["POSITION"])
            parts.append({"material": doc["materials"][p["material"]]["name"], "P": a["POSITION"],
                          "N": a["NORMAL"], "UV": a.get("TEXCOORD_0", np.zeros((n, 2))),
                          "C": a.get("COLOR_0", np.ones((n, 3)))[:, :3],
                          "F": values(p["indices"]).astype(int).reshape(-1, 3)})
    return parts


def looks(path):
    """Materials of a GLB with the textures they name, which stay files of their own."""
    raw = Path(path).read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
    assert all("uri" in i for i in doc.get("images", [])), "textures inside the GLB"
    return {k: doc[k] for k in ("materials", "textures", "images", "samplers", "extensionsUsed") if k in doc}


def write_glb(path, name, parts, look=None):
    """Colours as 8 bit and UV as 16 bit, 24 bytes of geometry a vertex; returns GPU bytes."""
    blob, views, accs, prims, weight = b"", [], [], [], 0

    def put(data, kind, component, target, **more):
        nonlocal blob
        raw = data.tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw), "target": target})
        accs.append({"bufferView": len(views) - 1, "componentType": component, "count": len(data),
                     "type": kind, **more})
        blob += raw + b"\0" * (-len(raw) % 4)
        return len(accs) - 1

    for i, p in enumerate(parts):
        P = p["P"].astype(np.float32)
        colour = np.c_[p["C"], np.ones(len(P))].clip(0, 1) * 255
        small = len(P) < 65536
        prims.append({"material": i, "attributes": {
            "POSITION": put(P, "VEC3", 5126, 34962, min=P.min(0).tolist(), max=P.max(0).tolist()),
            "NORMAL": put(p["N"].astype(np.float32), "VEC3", 5126, 34962),
            "TEXCOORD_0": put(p["UV"].astype(np.float32), "VEC2", 5126, 34962),
            "COLOR_0": put(colour.round().astype(np.uint8), "VEC4", 5121, 34962, normalized=True)},
            "indices": put(p["F"].reshape(-1, 1).astype(np.uint16 if small else np.uint32), "SCALAR",
                           5123 if small else 5125, 34963)})
        # Godot, compressed: position 8, normal and tangent 4, colour 4, UV 4; the depth passes
        # have an index of their own.
        weight += len(P) * 20 + p["F"].size * (2 if small else 4) * 2
    doc = {"asset": {"version": "2.0", "generator": "spacca.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
           "nodes": [{"mesh": 0, "name": name}], "meshes": [{"primitives": prims, "name": name}],
           "materials": [{"name": p["material"]} for p in parts], "accessors": accs,
           "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    if look:
        doc |= look
        labels = [m["name"] for m in look["materials"]]
        for p, prim in zip(parts, prims):
            prim["material"] = labels.index(p["material"])
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    Path(path).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob))
                           + struct.pack("<II", len(text), 0x4E4F534A) + text
                           + struct.pack("<II", len(blob), 0x004E4942) + blob)
    return weight


# ---------------------------------------------------------------- the old stones
def loose(P, F):
    """Component of every triangle, with vertices joined by position."""
    _, same = np.unique(np.round(P, 4), axis=0, return_inverse=True)
    G = same.ravel()[F]
    e = np.r_[G[:, :2], G[:, 1:]]
    n = G.max() + 1
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][G[:, 0]]


def is_closed(T):
    _, g = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True)
    g = g.reshape(-1, 3)
    e = np.sort(np.r_[g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]], axis=1)
    return (np.unique(e, axis=0, return_counts=True)[1] > 1).all()


def face_data(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    l = np.linalg.norm(n, axis=1)
    return n / np.maximum(l, 1e-12)[:, None], l / 2


def sample(T, step):
    """Points spread on the triangles, `step` metres apart."""
    out = []
    for t, area in zip(T, face_data(T)[1]):
        k = int(np.ceil(np.sqrt(2 * area) / step)) + 1
        a, b = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k)
        ok = a + b <= 1.0001
        a, b = a[ok][:, None], b[ok][:, None]
        out.append(t[0] * (1 - a - b) + t[1] * a + t[2] * b)
    return np.concatenate(out)


class Block:
    """A stone as flat cuts seen from its middle: distance along a ray = smallest of the cuts."""

    def __init__(self, T, rng, spread, big):
        self.T, pts = T, T.reshape(-1, 3)
        hull = ConvexHull(pts, qhull_options="QJ")
        self.volume = hull.volume
        self.c = (pts[hull.vertices].min(0) + pts[hull.vertices].max(0)) / 2
        self.hull_n = hull.equations[:, :3]
        self.hull_d = -hull.equations[:, 3] - self.hull_n @ self.c
        n, area = face_data(pts[hull.simplices])
        n = np.where((n * hull.equations[:, :3]).sum(1, keepdims=True) < 0, -n, n)
        mid = pts[hull.simplices].mean(1) - self.c
        # Main faces: greedy by area, then the level that takes the top off a cushion.
        left, planes = np.ones(len(n), bool), []
        total = area.sum()
        while left.any():
            seed = np.argmax(np.where(left, area, -1))
            axis = n[seed]
            for _ in range(3):
                near = left & (n @ axis > np.cos(np.radians(spread)))
                if not near.any():
                    break
                axis = (n[near] * area[near, None]).sum(0)
                axis /= np.linalg.norm(axis)
            near[seed] = True
            left &= ~near
            w = area[near].sum()
            if w > 0.012 * total:
                rise = mid[near] @ axis
                level = np.average(rise, weights=area[near])
                level = max(level, rise.max() - (0.12 if big else 0.045))
                planes.append((axis, level + 0.55 * (rise.max() - level) if big else level, w))
        self.n = np.array([p[0] for p in planes])
        self.d = np.array([p[1] for p in planes])
        self.w = np.array([p[2] for p in planes])
        # A frame of its own for the grain: beds across the shortest side.
        first = self.n[np.argmax(self.w)]
        others = self.n - np.outer(self.n @ first, first)
        k = np.argmax(self.w * np.linalg.norm(others, axis=1))
        second = others[k] / max(np.linalg.norm(others[k]), 1e-9)
        if np.linalg.norm(second) < 0.5:
            second = np.cross(first, [0.3, 0.9, 0.2])
            second /= np.linalg.norm(second)
        frame = np.array([first, second, np.cross(first, second)])
        ext = np.ptp((pts - self.c) @ frame.T, axis=0)
        order = np.argsort(-ext)
        self.frame, self.size = frame[order], ext[order]  # rows: long, middle, bed normal
        if big:  # beds of a rock in the open lie almost level
            up = np.array([rng.uniform(-0.2, 0.2), 1, rng.uniform(-0.2, 0.2)])
            up /= np.linalg.norm(up)
            a = np.cross(up, [1, 0, 0.2])
            a /= np.linalg.norm(a)
            self.frame = np.array([a, np.cross(up, a), up])
            self.size = np.ptp((pts - self.c) @ self.frame.T, axis=0)
        if np.linalg.det(self.frame) < 0:
            self.frame[1] *= -1
        self.chips = self._chips(rng, big)

    def _chips(self, rng, big):
        """Pieces broken off edges: a wedge between a slanting cut and a cut along the bed."""
        found = []
        u = rng.normal(size=(600, 3))
        u /= np.linalg.norm(u, axis=1)[:, None]
        self.shell = u * self.far(u, chips=False)[0][:, None]
        m = self.size[2]
        for _ in range(rng.integers(3, 5) if big else rng.integers(2, 5)):
            i, j = rng.choice(len(self.n), 2, p=self.w / self.w.sum(), replace=False) if len(self.n) > 1 else (0, 0)
            if not -0.75 < self.n[i] @ self.n[j] < 0.8:
                continue
            a = self.n[i] * rng.uniform(0.5, 1) + self.n[j] * rng.uniform(0.5, 1) + rng.normal(0, 0.22, 3)
            a /= np.linalg.norm(a)
            along = self.frame[0] if rng.random() < 0.6 else self.frame[1]
            b = along * np.sign(rng.normal()) + rng.normal(0, 0.25, 3)
            b -= a * (a @ b)
            b += a * (0.8 if big else 0.4)  # the step leans, or its wall would be a sliver on the ray
            b /= np.linalg.norm(b)
            # Measured from the outermost point that way: a chip never eats into the block.
            top = (self.shell @ a).max()
            deep = min(rng.uniform(0.10, 0.26) * m, 0.2 if big else 0.05)
            start = b @ self.shell[np.argmax(self.shell @ a)]
            found.append((a, top - deep, b, start - rng.uniform(0.15, 0.5) * self.size[0]))
        return found

    def far(self, u, chips=True):
        """Along the unit rays u: distance of the surface, its flat normal, metres to the next cut."""
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(u @ self.n.T > 1e-3, self.d / (u @ self.n.T), 1e9)
            two = np.sort(np.partition(r, 1, axis=1)[:, :2], axis=1) if r.shape[1] > 1 else np.c_[r, r + 1]
            best = two[:, 0]
            normal = self.n[np.argmin(r, axis=1)]
            near_edge = (two[:, 1] - two[:, 0]) * np.abs((normal * u).sum(1))
            bevel = np.clip(0.009 - near_edge, 0, None) * 0.5  # narrow broken edge
            best = best - bevel
            hull = np.where(u @ self.hull_n.T > 1e-3, self.hull_d / (u @ self.hull_n.T), 1e9)
            k = np.argmin(hull, axis=1)
            limit = hull[np.arange(len(u)), k] + GROW
            cut = limit < best
            best = np.where(cut, limit, best)
            normal = np.where(cut[:, None], self.hull_n[k], normal)
            for a, da, b, db in self.chips if chips else []:
                ra = np.where(u @ a > 1e-3, da / (u @ a), 1e9)
                rb = np.where(u @ b > 1e-3, db / (u @ b), 1e9)
                rb = np.where((u @ b < 0) & (db < 0), 0.0, rb)
                go = np.maximum(ra, rb)
                cut = go < best
                best = np.where(cut, go, best)
                normal = np.where(cut[:, None], np.where((ra > rb)[:, None], a, b), normal)
        return best, normal, near_edge


class Rock:
    """Height of the library sandstone, read on three axes: beds on the sides, soft waves on top."""

    def __init__(self, path):
        h = np.asarray(Image.open(path).getchannel("A").resize((1024, 1024), Image.BOX), float) / 255
        self.h = h

    def _read(self, x, y):
        n = len(self.h)
        x, y = x * n, y * n
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - i, y - j
        h = self.h
        return ((h[j % n, i % n] * (1 - fx) + h[j % n, (i + 1) % n] * fx) * (1 - fy)
                + (h[(j + 1) % n, i % n] * (1 - fx) + h[(j + 1) % n, (i + 1) % n] * fx) * fy)

    def depth(self, q, n, tile, shift):
        """0 on the outermost skin, 1 in the deepest cut. q, n in the frame of the stone."""
        w = np.abs(n) ** 4
        w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        q = q / tile
        side = w[:, 0] * self._read(q[:, 1] + shift[0], -q[:, 2] + shift[1]) \
            + w[:, 1] * self._read(q[:, 0] + shift[1], -q[:, 2] + shift[0])
        flat = w[:, 2] * (0.75 + 0.25 * self._read(q[:, 0] * 0.7 + shift[2], q[:, 1] * 0.7))
        return 1 - np.clip((side + flat - 0.25) / 0.65, 0, 1)


def box_grid(size, step, most):
    """Closed quad box of [-1, 1]^3 with even cells on a stone of `size` metres."""
    k = np.clip(np.ceil(size / step), 4, most).astype(int)
    pts, tris, base = [], [], 0
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            x, y = np.meshgrid(np.linspace(-1, 1, k[b] + 1), np.linspace(-1, 1, k[c] + 1))
            p = np.zeros((x.size, 3))
            p[:, a], p[:, b], p[:, c] = s, x.ravel(), y.ravel()
            i = np.arange(x.size).reshape(x.shape)
            q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            if s < 0:
                q = q[:, ::-1]
            tris.append(np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]] + base)
            pts.append(p)
            base += len(p)
    P, F = np.concatenate(pts), np.concatenate(tris)
    _, first, same = np.unique(np.round(P, 6), axis=0, return_index=True, return_inverse=True)
    return P[first], same.ravel()[F]


def carve(block, rock, shift, step, relief, tile, most):
    """Dense skin of one stone."""
    P, F = box_grid(block.size, step, most)
    u = (P * block.size / 2) @ block.frame
    u /= np.linalg.norm(u, axis=1)[:, None]
    r, n, edge = block.far(u)
    p = u * r[:, None]
    q, m = p @ block.frame.T, n @ block.frame.T
    # Flat in the middle of a face, broken along its rim.
    # Only the deepest beds bite the rim: a drop all along it would make a cushion again.
    big = tile > 2
    rim = np.exp(-np.clip(edge, 0, None) / (0.12 if big else 0.03))
    bed = rock.depth(q, m, tile, shift)
    bite = np.clip((bed - 0.55) / 0.2, 0, 1)
    deep = relief * (0.75 * bed + 0.25 * rim * bite if big else 0.22 * bed + 0.78 * rim * bite)
    r = r - deep / np.maximum((n * u).sum(1), 0.45)
    r = np.maximum(r, 0.35 * block.size[2] / 2)
    P = u * r[:, None]
    e = np.r_[F[:, :2], F[:, 1:]]
    for _ in range(2 if big else 0):  # opens the slivers where a chip ends in a step
        near, count = np.zeros_like(P), np.zeros(len(P))
        for a, b in (e.T, e.T[::-1]):
            np.add.at(near, a, P[b])
            np.add.at(count, a, 1)
        P = P * 0.6 + near / count[:, None] * 0.4
    return block.c + P, F, deep


def smooth_normals(P, F):
    """Weighted by area: a big flat face keeps its own normal and the narrow edges take the turn.
    One normal a corner, so the ink hull stays closed."""
    T = P[F]
    c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    c *= np.linalg.norm(c, axis=1)[:, None]
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, F[:, k], c)
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


def bend(P, F, N, span):
    """-1 in a hollow, 1 on an edge that stands out: how far the neighbours lie under the vertex."""
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
    e = np.r_[e, e[:, ::-1]]
    d = P[e[:, 1]] - P[e[:, 0]]
    l = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
    drop = -(d * N[e[:, 0]]).sum(1) / l * np.minimum(l / span, 1)
    total, count = np.zeros(len(P)), np.zeros(len(P))
    np.add.at(total, e[:, 0], drop)
    np.add.at(count, e[:, 0], 1)
    return np.clip(total / np.maximum(count, 1) * 3.2, -1, 1)


def thin(P, F, want):
    if len(F) <= want:
        return P, F
    p, f = P.astype(np.float32), F.astype(np.int32)
    for agg in (3, 5, 7, 9):
        if len(f) > want * 1.05:
            p, f = fast_simplification.simplify(p, f, target_count=int(want), agg=agg)
    return p.astype(float), f.astype(int)


def dress(P, F, N, block, cell, flip):
    """Box projection inside the atlas cell of the stone, cut only where the ruling side changes."""
    lo, hi = np.array(cell) + 0.19 * CELL, np.array(cell) + 0.81 * CELL
    q = (P - block.c) @ block.frame.T
    side = np.argmax(np.abs(face_data(P[F])[0] @ block.frame.T), axis=1)
    keys = F * 3 + side[:, None]
    uniq, new = np.unique(keys, return_inverse=True)
    v, s = uniq // 3, uniq % 3
    pair = np.array([[1, 2], [0, 2], [0, 1]])[s]
    at = np.take_along_axis(q[v], pair, 1)
    scale = min(620 / 4096, (hi - lo)[0] / max(np.abs(q).max() * 2.02, 1e-6))
    room = (hi - lo) / 2 - scale * np.abs(q).max(0).max()
    uv = (lo + hi) / 2 + at * [flip[0], -1] * scale + room * np.array([[0.7, -0.6], [-0.5, 0.4], [0.2, 0.8]])[s] * flip[1]
    return v, new.reshape(-1, 3), uv


def occlusion(P, N, owner, blocks, soil):
    """Open sky of a point, 0..1, against the flat cuts of the stones around (no rays to cast)."""
    centres = np.array([b.c for b in blocks])
    reach = np.array([np.linalg.norm(b.size) / 2 for b in blocks])
    tree = cKDTree(centres)
    dark, inside = np.zeros(len(P)), np.zeros(len(P), bool)
    steps = ((0.012, 1.0), (0.035, 0.9), (0.08, 0.7), (0.16, 0.5))
    for i in np.unique(owner):
        mine = np.where(owner == i)[0]
        close = [j for j in tree.query_ball_point(centres[i], reach[i] + reach.max() + 0.2)
                 if j != i and np.linalg.norm(centres[j] - centres[i]) < reach[i] + reach[j] + 0.2]
        for t, w in steps:
            x = P[mine] + N[mine] * t
            free = x[:, 1] - soil
            for j in close:
                free = np.minimum(free, ((x - blocks[j].c) @ blocks[j].n.T - blocks[j].d).max(1))
            dark[mine] += w * np.clip((t - free) / t, 0, 1.6) / 1.6
        for j in close:
            inside[mine] |= ((P[mine] - blocks[j].c) @ blocks[j].n.T - blocks[j].d).max(1) < -0.03
    return 1 - np.clip(dark / 1.9, 0, 1), inside


def curtain(old, new, cell):
    """Flat sheet of earth in the middle of a straight wall, where the thinner stones would let the
    sky through: None when nothing opened. Rectangles of the old outline, drawn in by 16 cm."""
    points = sample(old, 0.02)
    ext = np.ptp(points, axis=0)
    a, b = (0, 2) if ext[0] > ext[2] else (2, 0)  # along, across
    if ext[b] > 0.5 * ext[a] or ext[b] > 0.6 * ext[1]:
        return None
    side, low = 0.04, points.min(0)
    shape = (np.ceil(ext[[a, 1]] / side) + 1).astype(int)

    def seen(p):
        grid = np.zeros(shape, bool)
        i = ((p[:, [a, 1]] - low[[a, 1]]) / side).astype(int)
        grid[tuple(i[((i >= 0) & (i < shape)).all(1)].T)] = True
        return grid

    was = seen(points)
    solid = binary_erosion(binary_closing(np.pad(was, 3), iterations=2)[3:-3, 3:-3], iterations=4)
    if (solid & was & ~seen(sample(new, 0.02))).sum() < 4:
        return None
    P, F = [], []
    left = solid.copy()
    while left.any():
        x, y = np.argwhere(left)[0]
        x1, y1 = x, y
        while y1 + 1 < shape[1] and left[x, y1 + 1]:
            y1 += 1
        while x1 + 1 < shape[0] and left[x1 + 1, y:y1 + 1].all():
            x1 += 1
        left[x:x1 + 1, y:y1 + 1] = False
        q = np.zeros((4, 3))
        q[:, a] = low[a] + np.array([x, x1 + 1, x1 + 1, x]) * side
        q[:, 1] = low[1] + np.array([y, y, y1 + 1, y1 + 1]) * side
        q[:, b] = np.median(points[:, b])
        for turn in ([0, 1, 2, 3], [3, 2, 1, 0]):
            base = len(P) * 4
            P.append(q[turn])
            F += [[base, base + 1, base + 2], [base, base + 2, base + 3]]
    P, F = np.concatenate(P), np.array(F)
    N = np.repeat(face_data(P[F[::2]])[0], 4, axis=0)
    uv = np.array(cell) + CELL * (0.45 + 0.1 * ((P[:, [a, 1]] - low[[a, 1]]) / ext[[a, 1]].max()))
    return {"P": P, "N": N, "UV": uv, "C": np.tile(JOINT * 0.75, (len(P), 1)), "F": F}


# ---------------------------------------------------------------- a whole piece
def bake(path, out, seed, soil, rock, big, density):
    started = time.time()
    name = Path(path).stem.replace("_LOD0", "")
    parts = read_glb(path)
    weight = write_glb(out / f"{name}_prima.glb", name, parts)
    stats = {"name": name, "before": sum(len(p["F"]) for p in parts), "before_KB": round(weight / 1024)}
    stone = max((p for p in parts if big or p["material"] == "M_HP_HouseKit"), key=lambda p: len(p["F"]))
    label = loose(stone["P"], stone["F"])
    row = stone["UV"][stone["F"]].mean(1)
    is_stone = big | ((row[:, 1] > ROW[0]) & (row[:, 1] < ROW[1]))
    blocks, info, kept = [], [], np.ones(len(label), bool)
    rng = np.random.default_rng(seed + zlib.crc32(name.encode()))
    for i in range(label.max() + 1):
        mine = label == i
        if not mine.any() or not is_stone[mine].all():
            continue
        T = stone["P"][stone["F"][mine]]
        ext = np.sort(np.ptp(T.reshape(-1, 3), axis=0))
        if ext[1] < 0.07 or ext[0] < 0.01 or len(T) < 6:
            continue
        b = Block(T, rng, 42 if big else 30, big)
        surface = sample(T, 0.02 if big else 0.012)
        # Only blocks: a bowl or an arch is not the skin of its hull.
        gap = np.max((surface - b.c) @ b.hull_n.T - b.hull_d, axis=1)
        turned = np.hypot(b.c[0], b.c[2]) < 0.06 and np.ptp(ext[1:]) < 0.1 * ext[2] and len(T) > 40
        if not big and (turned or np.percentile(-gap, 90) > 0.3 * ext[0]):
            continue
        idx = np.unique(stone["F"][mine])
        cu = np.floor(np.median(row[mine], axis=0) / CELL) * CELL
        colour = np.percentile(stone["C"][idx], 85, axis=0)
        kept &= ~mine
        blocks.append(b)
        info.append((cu, colour, cKDTree(surface), is_closed(T)))
    area = sum(face_data(b.T)[1].sum() for b in blocks)
    levels = {0: [], 1: []}
    out_far, in_far, shifts = [], [], rng.random((len(blocks), 3))
    for k, (b, (cell, colour, tree, closed)) in enumerate(zip(blocks, info)):
        P, F, deep = carve(b, rock, shifts[k], *((0.02, 0.11, 2.6, 110) if big else (0.012, 0.024, 1.3, 56)))
        # Old stones are often shells: nothing where they had no back.
        away = tree.query(P[F].mean(1), k=1)[0]
        if not closed:
            F = F[away < max(0.07, 0.22 * b.size[2])]
        F = F[P[F][:, :, 1].max(1) > soil - 0.02]
        used, F = np.unique(F, return_inverse=True)
        P, F = P[used], F.reshape(-1, 3)
        if len(F) < 8:
            continue
        hull = np.max((P - b.c) @ b.hull_n.T - b.hull_d, axis=1)
        out_far.append(hull.max())
        in_far.append(np.percentile(tree.query(P)[0], [50, 99, 100]))
        share = face_data(b.T)[1].sum()
        for level, per in ((0, density[0]), (1, density[1])):
            low, most = ((40, 180), (14, 50))[level] if not big else ((0, 9999), (0, 9999))[level]
            p, f = thin(P, F, np.clip(per * share ** 0.6, low, most))
            levels[level].append((p, f, k))
    result = {}
    flips = rng.choice([-1, 1], (len(blocks), 2))
    for level, stones in levels.items():
        P = np.concatenate([s[0] for s in stones])
        owner = np.concatenate([np.full(len(s[0]), s[2]) for s in stones])
        N = np.concatenate([smooth_normals(s[0], s[1]) for s in stones])
        edges = np.concatenate([bend(s[0], s[1], smooth_normals(s[0], s[1]), 0.05 if big else 0.02) for s in stones])
        sky, inside = occlusion(P, N, owner, blocks, soil)
        at, base = [], 0
        new = {"P": [], "N": [], "UV": [], "C": [], "F": []}
        for p, f, k in stones:
            hid = inside[base:base + len(p)]
            f = f[~hid[f].all(1)]
            if len(f):
                v, g, uv = dress(p, f, N[base:base + len(p)], blocks[k], info[k][0], flips[k])
                open_sky = sky[base:base + len(p)][v][:, None]
                n = N[base:base + len(p)][v]
                # Edges turned to the light are paler, as on the painted boards.
                worn = edges[base:base + len(p)][v][:, None]
                tone = info[k][1] * (0.97 + 0.06 * n[:, 1:2]) * (1 + np.where(worn > 0, 0.20, 0.30) * worn)
                if big:  # the shader of the rocks has no texture: the beds are told by the tone
                    bed = rock.depth((p[v] - blocks[k].c) @ blocks[k].frame.T, n @ blocks[k].frame.T, 2.6, shifts[k])
                    tone = np.array([1.0, 0.97, 0.92]) * (0.86 + 0.24 * worn) * (1 - 0.42 * bed[:, None])
                new["C"].append(tone * (JOINT + (1 - JOINT) * open_sky ** 0.8))
                new["P"].append(p[v]), new["N"].append(n), new["UV"].append(uv)
                new["F"].append(g + sum(len(x) for x in new["P"][:-1]))
            base += len(p)
        done = {k: np.concatenate(v) for k, v in new.items()}
        rest = stone["F"][kept]
        if len(rest):  # the core of the wall and what is not a block
            used, rest = np.unique(rest, return_inverse=True)
            done = {**{k: np.r_[done[k], stone[k][used]] for k in ("P", "N", "UV", "C")},
                    "F": np.r_[done["F"], rest.reshape(-1, 3) + len(done["P"])]}
        if len(blocks) > 11:
            sheet = curtain(stone["P"][stone["F"]], done["P"][done["F"]], info[0][0])
            if sheet is not None:
                stats["core_triangles"] = len(sheet["F"])
                sheet["F"] = sheet["F"] + len(done["P"])
                done = {k: np.r_[done[k], sheet[k]] for k in done}
        done["material"] = stone["material"]
        far_file = Path(path).with_name(Path(path).stem.replace("_LOD0", "") + "_LOD1.glb")
        others = parts  # grass and the like come from the level they belong to
        if level and not big and far_file.exists():
            others = [stone] + [p for p in read_glb(far_file) if p["material"] != stone["material"]]
        whole = [done if p is stone else p for p in others]
        weight = write_glb(out / f"{name}{('', '_LOD1')[level]}.glb", name, whole, looks(path))
        result[level] = [sum(len(p["F"]) for p in whole), round(weight / 1024)]
    far = np.array(in_far)
    stats |= {"stones": len(blocks), "kept_triangles": int(kept.sum()), "area_m2": round(float(area), 1),
              "after": result[0][0], "after_KB": result[0][1], "lod1": result[1][0], "lod1_KB": result[1][1],
              "out_mm": round(float(max(out_far) * 1000), 1), "moved_mm_median": round(float(np.median(far[:, 0]) * 1000), 1),
              "moved_mm_p99": round(float(np.percentile(far[:, 1], 95) * 1000), 1), "moved_mm_max": round(float(far[:, 2].max() * 1000), 1),
              "seconds": round(time.time() - started, 1)}
    (out / f"{name}.json").write_text(json.dumps(stats, indent=1))
    print(stats, flush=True)


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("piece")
    ask.add_argument("out")
    ask.add_argument("--seed", type=int, default=7)
    ask.add_argument("--soil", type=float, default=-0.45)
    ask.add_argument("--map", default="/home/user/rocce_lav/lib/hollow_sandstone.webp")
    ask.add_argument("--boulder", action="store_true")
    ask.add_argument("--density", type=float, nargs=2, help="triangles of a 1 m2 stone, near and LOD1")
    a = ask.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    bake(a.piece, Path(a.out), a.seed, a.soil, Rock(a.map), a.boulder,
         a.density or ((1500, 330) if a.boulder else (140, 45)))
