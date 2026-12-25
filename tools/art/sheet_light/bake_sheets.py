"""Bakes the companion models of the pieces that have cloth, hide or paper: the ones the game loads
while LightInCloth is on (docs in README.md, beside this file).

For every piece it writes assets/art/3d/environments/sheets/<piece>/: one GLB for each level of
detail of the original and <piece>.json for the runtime. The model of the game is only read.

- The cloth becomes a surface of its own, M_SHEET. TEXCOORD_0 and the colours stay: the paint is
  that of today. TEXCOORD_1 = metres along the sheet. COLOR_0.a = distance from the hem (high half,
  steps of 4 mm) and other layers crossed (low half, quarters of a layer).
- LOD0: the cloth hangs. Finer mesh, a little slack, held where wood or a rope touches it, then
  gravity and wind until it rests. Folds are the shape a cloth takes, not a drawing.
- LOD1 and LOD2: today's triangles, moved to M_SHEET as they are.
- All the rest is copied number by number. No picture is stored: the runtime takes the materials
  from today's model, by name.

    python3 -I tools/art/sheet_light/bake_sheets.py list floe/floe_small_tent
    python3 -I tools/art/sheet_light/bake_sheets.py bake floe_small_tent [piece ...]
    python3 -I tools/art/sheet_light/bake_sheets.py bake --family floe

Exit code: 0 all baked and checked, 1 a check failed (nothing written), 2 a recipe that cannot work.
Needs numpy only.
"""
import argparse
import json
import pathlib
import shutil
import struct
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ENVIRONMENTS = HERE.parents[2] / "assets/art/3d/environments"
LEVELS = ("", "_LOD1", "_LOD2")
LOOKS = ("canvas", "linen", "paper", "hide", "wool")
SHEET = "M_SHEET"

# Zones of the shared 4K atlas, in pixels from the top left (tools/blender/hollow_plains_house_kit.py).
# The zone of the plaster is also that of every cloth of the kit. "flat" is one pixel in its middle:
# ropes, stitches and painted figures have only the colour of their vertices.
FLAT = (1023, 2559, 1025, 2561)
CELLS = {
    "wood": (0, 0, 4096, 1024), "stone": (0, 1024, 4096, 2048), "cloth": (0, 2048, 2048, 3072),
    "turf": (2048, 2048, 4096, 3072), "thatch": (0, 3072, 2048, 4096), "ends": (2048, 3072, 3072, 3584),
    "terracotta": (3072, 3072, 3584, 3584), "wick": (3584, 3072, 4096, 3584), "iron": (2048, 3584, 2560, 4096),
    "dark": (2560, 3584, 3072, 4096), "grass": (3072, 3584, 3584, 4096), "glass": (3584, 3584, 4096, 4096),
    "flat": FLAT,
}
HARD_CELLS = ("wood", "stone", "ends", "iron", "terracotta")
HARD_WORDS = ("wood", "rock", "stone", "bone", "ice", "iron", "brass", "crate")
GROUND_WORDS = ("grass",)

# slack: extra cloth between the pins. push: wind along the outer side, in shares of gravity.
# slack may be [across, down]: a banner is gathered at its top and keeps its length. memory: how much
# the cloth keeps the folds it was modelled with. stiff: how much the cloth resists a crease. foot:
# pegged every `pegs` metres under this height.
KINDS = {
    "tent": dict(look="canvas", slack=1.016, push=-0.35, stiff=0.10, foot=0.16),
    "canopy": dict(look="canvas", slack=1.005, push=0.0, stiff=0.10),
    "banner": dict(look="linen", slack=[1.03, 1.0], gravity=0.3, memory=0.003, stiff=0.12, max_move=0.12),
    "sail": dict(look="canvas", slack=1.030, push=2.2, stiff=0.10, max_move=0.35),
    "hide": dict(look="hide", slack=1.012, push=-0.3, stiff=0.30, foot=0.10),
    "still": dict(look="linen"),
    "lantern": dict(look="paper"),
}
DEFAULTS = dict(
    slack=1.0, push=0.0, gravity=1.0, wind=[0, 0, 0], memory=0.0, stiff=0.10,
    foot=None, pegs=0.5, pin=0.05, pins=[], pin_top=0.0, hem_held=False,
    edge=0.07, budget=1.8, max_move=0.25, box=0.06, steps=900, min_area=0.45, thickness=0.04, single=None, thick=None,
    exclude=[], exclude_colour=[], follow=[], hold=[], lamp=None, shader={}, ribs=None, source=None, land=None, paint=None, note="",
    max_bytes=2_000_000,
)
GAP = (0.006, 0.014)  # metres between the two faces of a sheet that has hung
HEM = 0.060  # what COLOR_0.a can hold: fifteen steps of 4 mm
PATCH = 0.06  # a cloth that lies this near to a larger one is sewn on it
LONG = 0.8  # a rope longer than this along the cloth holds it, a shorter one is sewn on it
CLEAR = 0.006  # metres kept between a patch and its sheet
DEEP = 0.010  # deepest a fold may go into what is hard
TILT = np.cos(np.radians(27))  # widest angle inside one flat chart of UV2: 0.89 of the length at worst


class Refused(Exception):
    """The recipe or the model cannot give a good sheet: the message says what to write."""


# --- GLB ------------------------------------------------------------------------------------------

KIND_OF = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}
CODE_OF = {np.dtype(v): k for k, v in KIND_OF.items()}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
NAME_OF = {v: k for k, v in WIDTH.items()}


class Surface:
    """One surface as it is in the file: `raw` holds every attribute with its own type."""

    def __init__(self, name, raw, scaled, faces):
        self.name, self.raw, self.scaled, self.F = name, raw, scaled, faces

    def real(self, key):
        a = self.raw[key].astype(np.float64)
        return a / np.iinfo(self.raw[key].dtype).max if self.scaled.get(key) else a

    @property
    def P(self):
        return self.raw["POSITION"].astype(np.float64)

    def soup(self, faces):
        """Triangles with corners of their own, columns: position 3, normal 3, UV 2, colour 4."""
        colour = self.real("COLOR_0") if "COLOR_0" in self.raw else np.ones((len(self.raw["POSITION"]), 4))
        if colour.shape[1] == 3:
            colour = np.column_stack([colour, np.ones(len(colour))])
        return np.concatenate([self.P, self.real("NORMAL"), self.real("TEXCOORD_0"), colour], 1)[faces]


def load(path):
    data = pathlib.Path(path).read_bytes()
    if data[:4] != b"glTF":
        raise Refused(f"{path} is not a model: a pointer of Git LFS? Give the real files with --models")
    size = struct.unpack("<I", data[12:16])[0]
    doc, blob = json.loads(data[20 : 20 + size]), data[20 + size + 8 :]

    def view(i):
        acc = doc["accessors"][i]
        if "sparse" in acc or "bufferView" not in acc:
            raise Refused(f"{path}: sparse accessors are not read")
        buf, kind, wide = doc["bufferViews"][acc["bufferView"]], np.dtype(KIND_OF[acc["componentType"]]), WIDTH[acc["type"]]
        start = buf.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.ndarray((acc["count"], wide), kind, blob, start, (buf.get("byteStride", kind.itemsize * wide), kind.itemsize)).copy()

    holders = [n for n in doc["nodes"] if "mesh" in n]
    if len(holders) != 1 or len(doc["meshes"]) != 1:
        raise Refused(f"{path}: {len(holders)} nodes with a mesh; the kit has one mesh in one node")
    if any(k in n for n in doc["nodes"] for k in ("translation", "rotation", "scale", "matrix", "skin")):
        raise Refused(f"{path}: its node is moved, turned, scaled or skinned; apply the transform first")
    surfaces = []
    for q in doc["meshes"][0]["primitives"]:
        if q.get("mode", 4) != 4 or q.get("targets") or "KHR_draco_mesh_compression" in q.get("extensions", {}):
            raise Refused(f"{path}: only plain triangles are read")
        raw = {k: view(i) for k, i in q["attributes"].items()}
        scaled = {k: bool(doc["accessors"][i].get("normalized")) for k, i in q["attributes"].items()}
        faces = view(q["indices"]).astype(np.int64).reshape(-1, 3) if "indices" in q else np.arange(len(raw["POSITION"])).reshape(-1, 3)
        surfaces.append(Surface(doc["materials"][q["material"]].get("name", ""), raw, scaled, faces))
    return doc, surfaces


def save(doc, surfaces, path):
    """Materials keep name, colour and faces: their textures are those of the original model."""
    old = {m.get("name", ""): m for m in doc["materials"]}
    materials, views, accs, prims, chunks, at = [], [], [], [], [], 0

    def put(a, scaled=False, box=False, target=34962):
        nonlocal at
        raw = a.tobytes()
        views.append(dict(buffer=0, byteOffset=at, byteLength=len(raw), target=target))
        raw += b"\0" * (-len(raw) % 4)
        chunks.append(raw)
        at += len(raw)
        acc = dict(bufferView=len(views) - 1, componentType=CODE_OF[a.dtype], count=len(a), type=NAME_OF[a.shape[1]])
        if scaled:
            acc["normalized"] = True
        if box:
            acc.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        accs.append(acc)
        return len(accs) - 1

    for s in surfaces:
        if len(s.F) == 0:
            continue
        used, faces = np.unique(s.F, return_inverse=True)
        faces = faces.reshape(-1, 1).astype("u2" if len(used) < 65535 else "u4")
        attributes = {k: put(a[used], s.scaled.get(k, False), k == "POSITION") for k, a in s.raw.items()}
        was = old.get(s.name, {})
        paint = {k: was[k] for k in ("alphaMode", "alphaCutoff", "doubleSided", "emissiveFactor") if k in was}
        paint["pbrMetallicRoughness"] = dict(metallicFactor=0, roughnessFactor=1)
        base = was.get("pbrMetallicRoughness", {}).get("baseColorFactor")
        if base:
            paint["pbrMetallicRoughness"]["baseColorFactor"] = base
        materials.append(dict(name=s.name, **paint))
        prims.append(dict(attributes=attributes, indices=put(faces, target=34963), material=len(materials) - 1))
    name = next(n.get("name", "kit") for n in doc["nodes"] if "mesh" in n)
    out = dict(asset=dict(version="2.0", generator="GameStudio sheet_light"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)],
               meshes=[dict(name=name, primitives=prims)], materials=materials, accessors=accs, bufferViews=views, buffers=[dict(byteLength=at)])
    text = json.dumps(out, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    head = struct.pack("<4sIIII", b"glTF", 2, 28 + len(text) + at, len(text), 0x4E4F534A)
    pathlib.Path(path).write_bytes(head + text + struct.pack("<II", at, 0x004E4942) + b"".join(chunks))


# --- Geometry -------------------------------------------------------------------------------------


def weld(points, eps=2e-4):
    return np.unique(np.round(points / eps).astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def spread_labels(count, a, b):
    """Smallest index reachable from each of `count` things along the pairs a-b."""
    label = np.arange(count)
    while True:
        low = np.minimum(label[a], label[b])
        new = label.copy()
        np.minimum.at(new, a, low)
        np.minimum.at(new, b, low)
        new = new[new]
        if (new == label).all():
            return label
        label = new


def connected(ids):
    """Label of the connected piece of each triangle, from welded corners."""
    label = spread_labels(ids.max() + 1, np.r_[ids[:, 0], ids[:, 1]], np.r_[ids[:, 1], ids[:, 2]])
    return label[ids[:, 0]]


def cross_of(q):
    return np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])


def area_of(q):
    return 0.5 * np.linalg.norm(cross_of(q), axis=1)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def edge_table(ids):
    """Unique edges, the edge of each side of each triangle, and how many triangles share it."""
    sides = np.sort(ids[:, [[0, 1], [1, 2], [2, 0]]], axis=2).reshape(-1, 2)
    edges, which, count = np.unique(sides, axis=0, return_inverse=True, return_counts=True)
    return edges, which.reshape(-1, 3), count


def neighbours(which, count):
    """Pairs of triangles that share an edge."""
    order = np.argsort(which.ravel(), kind="stable")
    tri, edge = order // 3, which.ravel()[order]
    # Up to four: the two sides of a very thin cloth can share their edges.
    pairs = [(tri[:-k][edge[k:] == edge[:-k]], tri[k:][edge[k:] == edge[:-k]]) for k in (1, 2, 3)]
    return np.concatenate([x for x, _ in pairs]), np.concatenate([y for _, y in pairs])


def vertex_normals(p, f):
    n = np.zeros_like(p)
    face = cross_of(p[f])
    for k in range(3):
        for axis in range(3):
            n[:, axis] += np.bincount(f[:, k], face[:, axis], len(p))
    return unit(n)


def scatter(q, step=0.025):
    """Points spread evenly on triangles `q`: a distance to them is a distance to the surface."""
    if len(q) == 0:
        return np.zeros((0, 3))
    rng = np.random.default_rng(1)
    who = np.repeat(np.arange(len(q)), np.ceil(area_of(q) / step**2).astype(int) + 1)
    r, s = np.sqrt(rng.random(len(who)))[:, None], rng.random(len(who))[:, None]
    t = q[who]
    return np.concatenate([(1 - r) * t[:, 0] + r * (1 - s) * t[:, 1] + r * s * t[:, 2], q.reshape(-1, 3)])


def nearest(a, b, keep=1, block=0.25):
    """Distance and index of the `keep` points of `b` nearest to each point of `a`. Points of `a` go
    by small blocks, and each block meets only the part of `b` that can be nearest to it."""
    keep = min(keep, max(len(b), 1))
    if len(b) == 0:
        return np.full((len(a), keep), np.inf), np.zeros((len(a), keep), int)
    who = np.empty((len(a), keep), int)
    label = np.unique(np.floor(a / block).astype(int), axis=0, return_inverse=True)[1].ravel() if len(a) else np.zeros(0, int)
    order = np.argsort(label, kind="stable")
    single = np.asarray(b, np.float32)
    for rows in np.split(order, np.nonzero(np.diff(label[order]))[0] + 1) if len(a) else []:
        x = a[rows]
        middle = x.mean(0)
        far = np.sqrt(((single - middle.astype(np.float32)) ** 2).sum(1))
        reach = np.partition(far, keep - 1)[keep - 1] + 2 * np.linalg.norm(x - middle, axis=1).max() + 1e-4
        some = np.nonzero(far <= reach)[0]
        u, v = (x - middle).astype(np.float32), (b[some] - middle).astype(np.float32)
        d = (v * v).sum(1) - 2 * u @ v.T
        who[rows] = some[d.argmin(1)[:, None] if keep == 1 else np.argpartition(d, keep - 1, 1)[:, :keep]]
    return np.linalg.norm(a[:, None] - b[who], axis=2), who


def on_triangle(p, a, b, c):
    """Barycentric weights of the point of each triangle nearest to each `p`."""
    n = np.cross(b - a, c - a)
    size = np.maximum((n * n).sum(-1), 1e-18)
    v, w = (np.cross(p - a, c - a) * n).sum(-1) / size, (np.cross(b - a, p - a) * n).sum(-1) / size
    best = np.stack([1 - v - w, v, w], -1)
    out = (best < 0).any(-1)
    if out.any():
        corners, q = np.stack([a[out], b[out], c[out]], 1), p[out]
        far, keep = np.full(len(q), np.inf), np.zeros((len(q), 3))
        for i, j in ((0, 1), (1, 2), (2, 0)):
            side = corners[:, j] - corners[:, i]
            t = np.clip(((q - corners[:, i]) * side).sum(1) / np.maximum((side * side).sum(1), 1e-18), 0, 1)
            d = np.linalg.norm(q - corners[:, i] - side * t[:, None], axis=1)
            near = d < far
            far[near] = d[near]
            keep[near] = 0
            keep[near, i], keep[near, j] = 1 - t[near], t[near]
        best[out] = keep
    return best


class Bound:
    """Points tied to the nearest triangle of a sheet: `side` metres off it along its normal, plus
    `rest` for the points past its edge."""

    def __init__(self, points, p, f, tries=10):
        normal = vertex_normals(p, f)
        _, near = nearest(points, p[f].mean(1), tries)
        best = np.full(len(points), np.inf)
        self.f, self.w = np.zeros((len(points), 3), int), np.zeros((len(points), 3))
        for k in range(near.shape[1]):
            tri = f[near[:, k]]
            w = on_triangle(points, p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]])
            d = np.linalg.norm(points - (p[tri] * w[..., None]).sum(1), axis=1)
            closer = d < best - 1e-9
            best[closer], self.f[closer], self.w[closer] = d[closer], tri[closer], w[closer]
        self.far = best
        n = self.normal(normal)
        off = points - self.at(p)
        self.side = (off * n).sum(1)
        self.rest = off - n * self.side[:, None]

    def at(self, p):
        return (p[self.f] * self.w[..., None]).sum(1)

    def normal(self, n):
        return unit((n[self.f] * self.w[..., None]).sum(1))


def ray_hits(points, ways, q, reach, chunk=300):
    """For each ray: hits as (ray, triangle, distance) arrays."""
    a, e1, e2 = q[:, 0], q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    middle, wide = q.mean(1), np.linalg.norm(q - q.mean(1)[:, None], axis=2).max(1) if len(q) else np.zeros(0)
    found = []
    for i in range(0, len(points), chunk):
        p, d = points[i : i + chunk], ways[i : i + chunk]
        close = np.linalg.norm(p[:, None] - middle, axis=2) < reach + wide
        r, t = np.nonzero(close)
        s, dd = p[r] - a[t], d[r]
        x = np.cross(dd, e2[t])
        det = (e1[t] * x).sum(1)
        det = np.where(np.abs(det) < 1e-14, 1e-14, det)
        u = (s * x).sum(1) / det
        y = np.cross(s, e1[t])
        v = (dd * y).sum(1) / det
        far = (e2[t] * y).sum(1) / det
        ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (far > 0) & (far < reach)
        found.append((r[ok] + i, t[ok], far[ok]))
    return [np.concatenate(k) for k in zip(*found)] if found else [np.zeros(0, int), np.zeros(0, int), np.zeros(0)]


# --- Finer mesh -----------------------------------------------------------------------------------


def split(tri, ids, marked, where, which):
    """Cuts the marked edges at the share `where` (from their lower corner). `tri` are corners with
    all their attributes, `ids` the welded points: a cut edge is cut on both its sides, no hole."""
    hit = marked[which]
    new = ids.max() + 1 + np.cumsum(marked) - 1
    out_tri, out_ids = [tri[~hit.any(1)]], [ids[~hit.any(1)]]
    length = np.linalg.norm(tri[:, :, :3] - tri[:, [1, 2, 0], :3], axis=2)
    for many in (1, 2, 3):
        rows = np.nonzero(hit.sum(1) == many)[0]
        if len(rows) == 0:
            continue
        # Turned so that the first side is the longest of the cut ones; with two cuts the second is next.
        first = np.where(hit[rows], length[rows], -1).argmax(1)
        turn = (first[:, None] + [0, 1, 2]) % 3
        t, i = tri[rows[:, None], turn], ids[rows[:, None], turn]
        e, h = which[rows[:, None], turn], hit[rows[:, None], turn]

        def cut(k):
            a, b = t[:, k], t[:, (k + 1) % 3]
            s = np.where(i[:, k] < i[:, (k + 1) % 3], where[e[:, k]], 1 - where[e[:, k]])[:, None]
            return a * (1 - s) + b * s, new[e[:, k]]

        a, b, c = [(t[:, k], i[:, k]) for k in range(3)]
        m0, m1, m2 = cut(0), cut(1), cut(2)
        if many == 1:
            sets = [((a, m0, c), None), ((m0, b, c), None)]
        elif many == 3:
            sets = [((a, m0, m2), None), ((m0, b, m1), None), ((m0, m1, c), None), ((m2, m0, c), None)]
        else:
            one, two = h[:, 1], h[:, 2]
            sets = [((a, m0, c), one), ((m0, b, m1), one), ((m0, m1, c), one), ((a, m0, m2), two), ((m0, b, c), two), ((m2, m0, c), two)]
        for corners, only in sets:
            only = slice(None) if only is None else only
            out_tri.append(np.stack([x[0][only] for x in corners], 1))
            out_ids.append(np.stack([x[1][only] for x in corners], 1))
    return np.concatenate(out_tri), np.concatenate(out_ids)


def refine(tri, ids, limit):
    """Halves the longest sides until none is over `limit`, neighbours together."""
    while True:
        edges, which, _ = edge_table(ids)
        point = np.zeros((ids.max() + 1, 3))
        point[ids] = tri[:, :, :3]
        size = np.linalg.norm(point[edges[:, 0]] - point[edges[:, 1]], axis=1)
        longest = which[np.arange(len(which)), (size[which] + which * 1e-10).argmax(1)]
        marked = np.zeros(len(edges), bool)
        marked[longest[size[longest] > limit]] = True
        if not marked.any():
            return tri, ids
        while True:
            more = longest[marked[which].any(1) & ~marked[longest]]
            if len(more) == 0:
                break
            marked[more] = True
        tri, ids = split(tri, ids, marked, np.full(len(edges), 0.5), which)


def points_of(tri, ids):
    p = np.zeros((ids.max() + 1, 3))
    p[ids] = tri[:, :, :3]
    return p


def hem_distance(p, ids):
    """Metres from each point to the free edge of the sheet."""
    edges, _, count = edge_table(ids)
    rim = edges[count == 1]
    if len(rim) == 0:
        return np.full(len(p), 1.0)
    x, y = p[rim[:, 0]], p[rim[:, 1]] - p[rim[:, 0]]
    out = np.empty(len(p))
    for i in range(0, len(p), 500):
        q = p[i : i + 500, None] - x
        k = np.clip((q * y).sum(2) / np.maximum((y * y).sum(1), 1e-12), 0, 1)
        out[i : i + 500] = np.linalg.norm(q - k[..., None] * y, axis=2).min(1)
    return out


def cut_hem(tri, ids):
    """Puts points on the line where the hem code ends. The code is read between points: on a coarse
    mesh a hem of 26 mm would spread over the whole first triangle."""
    p = points_of(tri, ids)
    d = hem_distance(p, ids)
    edges, which, count = edge_table(ids)
    size = np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
    # A side from rim to rim across the cloth: its middle is not hem.
    bridge = (d[edges] < 1e-4).all(1) & (count == 2) & (size > 3 * HEM)
    if bridge.any():
        tri, ids = split(tri, ids, bridge, np.full(len(edges), 0.5), which)
        p = points_of(tri, ids)
        d = hem_distance(p, ids)
        edges, which, _ = edge_table(ids)
    a, b = d[edges[:, 0]], d[edges[:, 1]]
    cross = (np.minimum(a, b) < HEM - 0.014) & (np.maximum(a, b) > HEM + 0.014)
    # `where` counts from the end with the lower number, which is the first of the pair.
    where = np.clip((HEM - a) / np.where(cross, b - a, 1), 0.02, 0.98)
    return split(tri, ids, cross, where, which)


# --- UV2 and COLOR.a ------------------------------------------------------------------------------


def charts(q, ids):
    """Parts of the sheet flat enough to be measured on a plane, grown from the largest triangle."""
    normal, area = unit(cross_of(q)), area_of(q)
    _, which, count = edge_table(ids)
    x, y = neighbours(which, count)
    x, y = np.r_[x, y], np.r_[y, x]
    chart, axes = np.full(len(q), -1), []
    while (chart < 0).any():
        free = chart < 0
        seed = np.argmax(np.where(free, area, -1))
        axis = normal[seed]
        for _ in range(3):
            ok = free & (normal @ axis > TILT)
            ok[seed] = True
            mine = np.zeros(len(q), bool)
            mine[seed] = True
            while True:
                grown = mine.copy()
                grown[y[mine[x] & ok[y]]] = True
                if (grown == mine).all():
                    break
                mine = grown
            mean = unit((normal[mine] * area[mine, None]).sum(0))
            if (normal[mine] @ mean).min() < TILT:
                break
            axis = mean
        chart[mine] = len(axes)
        axes.append(axis)
    return chart, np.array(axes)


def metres(q, chart, axes):
    """UV2 of every corner: along the level of its chart, and down its slope."""
    level = np.cross([0, 1.0, 0], axes)
    flat = np.linalg.norm(level, axis=1) < 0.2
    level[flat] = np.cross([0, 0, -1.0], axes[flat])
    level = unit(level)
    down = np.cross(level, axes)
    return np.stack([(q * level[chart][:, None]).sum(2), (q * down[chart][:, None]).sum(2)], 2)


def code(hem, layers):
    return (np.clip(np.round(hem / 0.004), 0, 15) * 16 + np.clip(np.round(layers * 4), 0, 15)) / 255


def layers_behind(p, n, own, fronts, groups=None, reach=0.2):
    """Other sheets met going in from each point. `own`: the sheet of each point; its own back and
    front do not count, a fold of it further than 3 cm does. `groups`: the sheets that count as one."""
    q = np.concatenate(fronts)
    whose = np.repeat(np.arange(len(fronts)) if groups is None else groups, [len(k) for k in fronts])
    ray, tri, far = ray_hits(p, -n, q, reach)
    good = ((whose[tri] != own[ray]) & (far > 0.0015)) | (far > 0.03)
    ray, far, tri = ray[good], far[good], tri[good]
    # A ray through a side meets two triangles of one sheet.
    seen = np.unique(np.stack([ray, whose[tri], np.round(far / 0.02).astype(int)], 1), axis=0)
    return np.bincount(seen[:, 0], minlength=len(p)).astype(float)


# --- Pieces ---------------------------------------------------------------------------------------


class Piece:
    def __init__(self, surface, faces, q, uv):
        self.surface, self.faces, self.q = surface, faces, q
        self.areas = area_of(q)
        self.area = self.areas.sum()
        self.centre = (q.mean(1) * self.areas[:, None]).sum(0) / max(self.area, 1e-12)
        self.low, self.high = q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0)
        self.normal = (unit(cross_of(q)) * self.areas[:, None]).sum(0) / max(self.area, 1e-12)
        pixel = uv.reshape(-1, 2) * 4096
        self.uv = np.r_[pixel.min(0), pixel.max(0)]
        self.cell = cell_name(self.uv, surface.name)
        self.ids = weld(q.reshape(-1, 3)).reshape(-1, 3)
        _, _, count = edge_table(self.ids)
        self.closed = (count == 1).sum() <= 0.01 * len(count)
        self.role, self.back, self.gap, self.front = "", [], 0.012, None

    def __str__(self):
        return f"[{', '.join(f'{v:.2f}' for v in self.centre)}, {self.area:.3f}] ({self.surface.name}, cell {self.cell}, {len(self.q)} triangles)"

    @property
    def colour(self):
        """Mean colour of the vertices, as it is in the file."""
        return self.surface.soup(self.surface.F[self.faces])[:, :, 8:11].mean((0, 1))

    @property
    def hard(self):
        """Wood, stone, metal. A board may wear any part of the atlas: a closed body that is not one
        flat colour (a rope is) counts as one."""
        name = self.surface.name.lower()
        kit = "housekit" in name and self.cell != "flat"
        return any(w in name for w in HARD_WORDS) or (kit and (self.cell in HARD_CELLS or (self.closed and self.area > 0.02)))

    @property
    def ground(self):
        return any(w in self.surface.name.lower() for w in GROUND_WORDS)


def cell_name(uv, material):
    if "HouseKit" not in material and "HouseLeaf" not in material and "HouseCloth" not in material:
        return "-"
    middle = (uv[:2] + uv[2:]) / 2
    for name in ("flat", *CELLS):
        x0, y0, x1, y1 = CELLS[name]
        inside = x0 <= middle[0] <= x1 and y0 <= middle[1] <= y1
        if inside and (name != "flat" or np.ptp(uv.reshape(2, 2), 0).max() < 4):
            return name
    return "-"


def all_pieces(surfaces):
    out = []
    for s in surfaces:
        q = s.P[s.F]
        uv = s.real("TEXCOORD_0")[s.F]
        label = connected(weld(q.reshape(-1, 3)).reshape(-1, 3))
        order = np.argsort(label, kind="stable")
        for rows in np.split(order, np.nonzero(np.diff(label[order]))[0] + 1):
            out.append(Piece(s, rows, q[rows], uv[rows]))
    return out


def match(entries, pieces, what, needed=True):
    """Pieces named by centre and area, [x, y, z, area] as `list` prints them. Twins share both.
    A level of detail moves a centre by some centimetres, hence the tolerance."""
    out = []
    for entry in entries:
        at, area = np.array(entry[:3], float), float(entry[3])
        near = [p for p in pieces if np.linalg.norm(p.centre - at) < 0.12 and abs(p.area - area) < 0.25 * area + 0.004]
        if near:
            first = min(np.linalg.norm(p.centre - at) for p in near)
            out += [p for p in near if np.linalg.norm(p.centre - at) < first + 0.03]
        elif needed:
            raise Refused(f"{what}: no piece at {entry}. See: bake_sheets.py list")
    return out


def backs(pieces, thickness):
    """How much of each piece has a face looking the other way right behind it, and on which piece."""
    if not pieces:
        return
    q = np.concatenate([p.q for p in pieces])
    whose = np.repeat(np.arange(len(pieces)), [len(p.q) for p in pieces])
    n, area = unit(cross_of(q)), area_of(q)

    def behind(rows, ahead):
        """First face that looks the other way for each triangle, from `ahead` metres in front of it."""
        ray, tri, far = ray_hits(q[rows].mean(1) + n[rows] * ahead, -n[rows], q, thickness + ahead)
        ray, far = rows[ray], far - ahead
        good = ((n[ray] * n[tri]).sum(1) < -0.5) & (np.abs(far) > 1e-5)
        ray, tri, far = ray[good], tri[good], far[good]
        order = np.lexsort((np.abs(far), ray))
        ray, tri, far = ray[order], tri[order], far[order]
        first = np.unique(ray, return_index=True)[1]
        return ray[first], tri[first], far[first]

    ray, tri, far = behind(np.arange(len(q)), 0.0)
    # Some sheets of the kit have their faces swapped: each lies a little behind the other.
    found = np.bincount(whose[ray], area[ray], len(pieces)) > 0.6 * np.bincount(whose, area)
    lone = np.nonzero(~found[whose])[0]
    if len(lone):
        ray2, tri2, far2 = behind(lone, 0.6 * thickness)
        old = found[whose[ray]]
        ray, tri, far = np.r_[ray[old], ray2], np.r_[tri[old], tri2], np.r_[far[old], far2]
    share = np.zeros((len(pieces), len(pieces)))
    np.add.at(share, (whose[ray], whose[tri]), area[ray])
    for i, p in enumerate(pieces):
        hit = whose[ray] == i
        p.faced = np.zeros(len(p.q), bool)
        p.faced[ray[hit] - np.nonzero(whose == i)[0][0]] = True
        p.gap = float(np.median(np.abs(far[hit]))) if hit.any() else 0.0
        mine = share[i] / max(p.area, 1e-12)
        p.self_back = mine[i]
        p.twins = [pieces[j] for j in np.nonzero(mine > 0.03)[0] if j != i]
        p.twin_back = mine.sum() - mine[i]
        if p.twin_back > 0.6:
            p.shape = "twin"
        elif p.self_back > 0.6:
            p.shape = "shell"
        else:
            p.shape = "thick" if p.closed else "single"


def outer_score(p, q, kind, middle):
    """Which of two faces is the outer one: the upper of a canopy, the bulging one of a sail, the
    one away from the middle elsewhere."""
    n, a, c = unit(cross_of(q)), area_of(q)[:, None], q.mean(1)
    mean = (n * a).sum(0) / a.sum()
    if kind == "sail":
        return ((c - (c * a).sum(0) / a.sum()) * n * a).sum()
    if abs(mean[1]) > 0.5:
        return mean[1]
    return (n * (c - middle) * a).sum()


def shell_sides(p):
    """The two sides of a thin closed cloth, without the strip along its edge."""
    q, ids = p.q, p.ids
    n = unit(cross_of(q))
    _, which, count = edge_table(ids)
    x, y = neighbours(which, count)
    ok = p.faced[x] & p.faced[y] & ((n[x] * n[y]).sum(1) > 0.5)
    label = spread_labels(len(q), x[ok], y[ok])
    label[~p.faced] = -1
    names = [k for k in np.unique(label) if k >= 0]
    names.sort(key=lambda k: -p.areas[label == k].sum())
    if len(names) < 2:
        raise Refused(f"cannot tell the two sides of the closed cloth {p}")
    one, two = label == names[0], label == names[1]
    if abs(p.areas[one].sum() / p.areas[two].sum() - 1) > 0.1 or p.areas[one | two].sum() < 0.85 * p.area:
        raise Refused(f"the closed cloth {p} is not two equal sides: use kind \"still\" or \"thick\": \"split\"")
    return one, two


def find_cloth(pieces, r, level, near_one=None):
    """Marks every piece of cloth: "front", "back" (kept as today unless the cloth hangs), "patch".
    `near_one`: the large pieces of LOD0 with what was decided for them. In a far level a face has few
    triangles and may not see its twin any more: it is known again by its place."""
    pick = r["cloth"]
    unknown = set(pick) - {"cells", "materials", "pieces"}
    if unknown or not pick:
        raise Refused(f"cloth: use cells, materials or pieces, not {sorted(unknown)}")
    chosen = match(pick.get("pieces", []), pieces, "cloth.pieces", level == 0)
    boxes = [CELLS[c] if isinstance(c, str) else c for c in pick.get("cells", [])]
    for p in pieces:
        x0, y0, x1, y1 = p.uv
        in_cell = p.cell != "flat" and p.cell != "-" and any(a - 1 <= x0 and b - 1 <= y0 and x1 <= c + 1 and y1 <= d + 1 for a, b, c, d in boxes)
        wide = (p.high - p.low).max()
        if p not in chosen and wide > 0.05 and ((in_cell and "HouseKit" in p.surface.name) or p.surface.name in pick.get("materials", [])):
            chosen.append(p)
    gone = match(r["exclude"], pieces, "exclude", False)
    # Snow on a tent wears the same zone of the atlas as the cloth: only its colour tells.
    gone += [p for p in chosen if any(np.abs(p.colour - c).max() < 0.04 for c in r["exclude_colour"])]
    chosen = [p for p in chosen if not any(p is g for g in gone)]
    if not chosen:
        raise Refused("no cloth found: see the cells and materials printed by: bake_sheets.py list")
    if len({p.surface.name for p in chosen}) > 1:
        raise Refused(f"cloth of several materials {sorted({p.surface.name for p in chosen})}: M_SHEET wears one paint, choose one")
    if r["kind"] == "lantern":
        # The figures painted on the paper lie on it: light crosses both.
        paper = np.concatenate([p.q for p in chosen])
        for p in pieces:
            if not any(p is c for c in chosen + gone) and p.surface is chosen[0].surface and ((p.low + p.high) / 2 > paper.min((0, 1))).all():
                away = Bound(scatter(p.q, 0.03), paper.reshape(-1, 3), np.arange(3 * len(paper)).reshape(-1, 3), 6).far
                if away.max() < 0.03 and p.area < 0.3 * max(c.area for c in chosen):
                    chosen.append(p)
        for p in chosen:
            p.role, p.shape, p.large = "front", "paper", True
        return chosen
    backs(chosen, r["thickness"])
    named = match(pick.get("pieces", []), pieces, "cloth.pieces", False)
    strange, left = [], []
    for p in chosen:
        if level and p.shape == "single":
            same = [k for k in near_one if np.linalg.norm(k.centre - p.centre) < 0.12 and abs(p.area - k.area) < 0.3 * k.area]
            pair = [k for k in chosen if k is not p and np.linalg.norm(k.centre - p.centre) < 0.05 and abs(p.area - k.area) < 0.05 * p.area]
            if pair and any(k.shape == "twin" for k in same):
                p.shape, p.twins = "twin", pair[:1]
        large = p.area >= r["min_area"] or any(p is k for k in named)
        if p.shape == "thick" and not large:
            left.append(p)  # a board, a jar, a stone in the colours of the cloth
        elif p.shape in ("single", "thick") and large:
            answer = "take" if p.shape == "single" and any(p is k for k in named) else r[p.shape]
            if answer == "skip":
                left.append(p)
            elif answer not in ("take", "split"):
                strange.append(p)
    if strange:
        raise Refused(
            "not sure these are cloth. A sheet with no back face: add \"single\": \"take\", or \"skip\" to leave them; a thick closed body: "
            "\"thick\": \"split\" (its paint gets the light, its shape stays) or \"skip\"; or list them in \"exclude\":\n"
            + "\n".join(f"    {p.shape}: {p}" for p in strange)
        )
    chosen = [p for p in chosen if not any(p is k for k in left)]
    for p in left:
        if p.area >= r["min_area"] and level == 0:
            print(f"        left as it is, {p.shape}: {p}")
    middle = np.mean([p.centre for p in chosen], 0)
    # Twins: two colours, the outer one is the front.
    done = set()
    for p in chosen:
        if p.shape != "twin" or id(p) in done:
            continue
        sides, queue = {id(p): (p, 0)}, [p]
        while queue:
            a = queue.pop()
            for b in a.twins:
                if id(b) not in sides:
                    sides[id(b)] = (b, 1 - sides[id(a)][1])
                    queue.append(b)
        done |= set(sides)
        groups = [[b for b, k in sides.values() if k == side] for side in (0, 1)]
        score = [sum(outer_score(b, b.q, r["kind"], middle) for b in g) for g in groups]
        front, back = groups if score[0] >= score[1] else groups[::-1]
        for b in front:
            b.role = "front"
        for b in back:
            b.role = "back"
    for p in chosen:
        p.role = p.role or "front"
    fronts = sorted([p for p in chosen if p.role == "front"], key=lambda p: -p.area)
    # What lies all along a larger sheet is sewn on it; small cloth elsewhere is no sheet.
    large = []
    for p in fronts:
        near = [k for k in large if (k.low - PATCH < p.high).all() and (p.low < k.high + PATCH).all()]
        lies = body = False
        if near:
            under = np.concatenate([k.q for k in near]).reshape(-1, 3)
            b = Bound(scatter(p.q, 0.05), under, np.arange(len(under)).reshape(-1, 3))
            lies = np.quantile(b.far, 0.9) < PATCH
            body = np.ptp(np.quantile(b.side, [0.1, 0.9])) > 0.03
        if lies and not body:
            p.role = "patch"
        elif lies and p.area < r["min_area"]:
            p.role = ""  # a clump of snow, not a patch: it stays what it is and goes with the cloth
        elif p.area >= r["min_area"] or any(p is k for k in named):
            large.append(p)
        else:
            p.role = ""
    for p in chosen:
        if p.role == "back":
            # The nearest face behind the back of a patch may be the sheet between: same place and size tell.
            faces = [k for k in chosen if k.role in ("front", "patch")]
            same = [k for k in faces if np.linalg.norm(k.centre - p.centre) < 0.05 and abs(k.area - p.area) < 0.06 * p.area]
            owner = same or [k for k in p.twins if k in faces]
            p.role = "back" if owner else ""
            p.owner = owner
        p.large = p.role == "front" or (p.role == "back" and any(k.role == "front" for k in p.owner))
    if not large:
        raise Refused(f"no sheet of at least {r['min_area']} m2 (min_area) among {len(chosen)} pieces of cloth")
    return [p for p in chosen if p.role]


# --- The cloth hangs ------------------------------------------------------------------------------


class Sheet:
    """One front face, finer than today: `tri` its corners with paint, `ids` its points."""

    def __init__(self, piece, rows, has_back, gap):
        self.piece, self.has_back = piece, has_back
        self.gap = float(np.clip(gap, *GAP)) if has_back else 0.0
        self.tri0 = piece.surface.soup(piece.surface.F[piece.faces[rows]])
        self.ids0 = weld(self.tri0[:, :, :3].reshape(-1, 3)).reshape(-1, 3)
        good = (self.ids0[:, 0] != self.ids0[:, 1]) & (self.ids0[:, 1] != self.ids0[:, 2]) & (self.ids0[:, 2] != self.ids0[:, 0])
        self.tri0, self.ids0 = self.tri0[good], self.ids0[good]
        self.patch, self.group, self.up = piece.role == "patch", piece, None

    def finer(self, limit):
        self.tri, self.ids = cut_hem(*refine(self.tri0, self.ids0, limit))
        return len(self.tri) * (2 if self.has_back else 1)


def fit(sheets, room, smallest):
    """The finest mesh the budget allows."""
    low, high = smallest, 1.5
    for _ in range(12):
        middle = np.sqrt(low * high)
        if sum(s.finer(middle) for s in sheets) <= room:
            high = middle
        else:
            low = middle
        if high / low < 1.04:
            break
    if sum(s.finer(high) for s in sheets) > room:
        raise Refused(f"the cloth alone needs more than the {room} triangles left by the budget: use kind \"still\"")
    return high


def slack_of(r):
    """Extra cloth across (level) and down."""
    return r["slack"] if isinstance(r["slack"], list) else (r["slack"], r["slack"])


def hang(p0, f, sheet_of, held, ties, solid, floor, r):
    """Position based cloth. Sides keep their length times the slack, a weak tie across every side
    keeps the cloth from creasing like tin foil. `ties`: the seams between two sheets. `solid`:
    points of what is hard, that must stay on their side of the cloth."""
    n = len(p0)
    edges, which, count = edge_table(f)
    order = np.argsort(which.ravel(), kind="stable")
    e = which.ravel()[order]
    far_corner = f[:, [2, 0, 1]].ravel()[order]
    same = np.nonzero(e[1:] == e[:-1])[0]
    bends = np.stack([far_corner[same], far_corner[same + 1]], 1)
    pair = np.concatenate([edges, bends])
    across, down = slack_of(r)
    size = np.linalg.norm((p0[pair[:, 0]] - p0[pair[:, 1]]) * [across, down, across], axis=1)
    stiff = np.r_[np.ones(len(edges)), np.full(len(bends), r["stiff"])]
    free = (~held).astype(float)
    ends = np.maximum(free[pair[:, 0]] + free[pair[:, 1]], 1)
    share = 0.9 / np.maximum(np.bincount(pair.ravel(), np.repeat(stiff, 2), n), 1) * free
    wa, wb = 2 * free[pair[:, 0]] / ends * stiff, 2 * free[pair[:, 1]] / ends * stiff
    i, j = pair[:, 0], pair[:, 1]
    # Seeds of the folds: long waves, or the smallest triangles would choose them.
    rng = np.random.default_rng(7)
    seed = sum(np.sin(p0 @ rng.normal(0, 7, 3) + rng.random() * 6.3) for _ in range(6))
    p = p0 + vertex_normals(p0, f) * (seed * 0.004 * free)[:, None]
    old, wind = p.copy(), np.array([0, -r["gravity"], 0]) + np.array(r["wind"], float)
    keep = np.minimum(np.abs(solid.side), 0.010) if solid is not None else None
    for step in range(r["steps"]):
        # A light pull: with a full one the ties would stretch before they have settled.
        pull = wind + vertex_normals(p, f) * r["push"]
        p, old = p + ((p - old) * 0.985 + pull * 1.2 / 90**2) * free[:, None], p
        for _ in range(10):
            d = p[j] - p[i]
            far = np.sqrt((d * d).sum(1))
            d *= (1 - size / np.maximum(far, 1e-9))[:, None]
            fix = np.stack([np.bincount(i, d[:, k] * wa, n) - np.bincount(j, d[:, k] * wb, n) for k in range(3)], 1)
            p = p + fix * share[:, None]
            if ties is not None:
                who, bound = ties
                d = (bound.at(p) + bound.gap0 - p[who]) * 0.5
                give = np.maximum(np.bincount(bound.f.ravel(), bound.w.ravel(), n), 1)
                for k in range(3):
                    p[:, k] -= np.bincount(bound.f.ravel(), (d[:, k, None] * bound.w).ravel(), n) / give * free
                p[who] += d * free[who, None]
        if solid is not None and step % 5 == 4:
            if step % 100 == 99:
                solid.touch = solid.bind(p)
            t = solid.touch
            normal = t.normal(vertex_normals(p, f))
            off = solid.points - t.at(p)
            side = (off * normal).sum(1)
            sign = np.sign(solid.side)
            beside = np.linalg.norm(off - normal * side[:, None], axis=1) < 0.02
            short = np.where(beside & (np.abs(side) < 0.15), np.clip(keep - sign * side, 0, 0.02), 0)
            if short.any():
                move = -(normal * (sign * short)[:, None])
                weight = np.maximum(np.bincount(t.f.ravel(), (t.w * (short > 0)[:, None]).ravel(), n), 0.3)
                for k in range(3):
                    p[:, k] += np.bincount(t.f.ravel(), (move[:, k, None] * t.w).ravel(), n) / weight * free
        p = p + (p0 - p) * (r["memory"] * free)[:, None]
        low = p[:, 1] < floor
        p[low, 1] = floor[low]
    return p


class Solid:
    """Points of what is hard near the sheets, with the side of the cloth each is on. A point meets
    every sheet by itself: a rope between two sheets has one on each side."""

    def __init__(self, points, p, f, sheet_of):
        near = points[nearest(points, p)[0][:, 0] < 0.22]
        whose = sheet_of[f[:, 0]]
        self.faces, self.groups, self.side = [f[whose == i] for i in range(whose.max() + 1)], [], np.zeros(0)
        for faces in self.faces:
            b = Bound(near, p, faces)
            inside = (np.linalg.norm(b.rest, axis=1) < 0.01) & (np.abs(b.side) > 0.004) & (np.abs(b.side) < 0.2)
            self.groups.append(near[inside])
            self.side = np.r_[self.side, b.side[inside]]
        self.points = np.concatenate(self.groups)
        self.touch = self.bind(p)

    def bind(self, p, tries=6):
        some = [Bound(q, p, faces, tries) for q, faces in zip(self.groups, self.faces) if len(q)]
        if not some:
            return None
        whole = some[0]
        for key in ("f", "w", "side", "rest", "far"):
            setattr(whole, key, np.concatenate([getattr(k, key) for k in some]))
        return whole

    def depth(self, p):
        """How deep each point went through the cloth, in metres (0: still on its side)."""
        b = self.bind(p, 10)
        through = np.where(np.linalg.norm(b.rest, axis=1) < 0.01, -np.sign(self.side) * b.side, 0)
        return np.where(through < 0.12, np.maximum(through, 0), 0)


def followers(pieces, cloth, p, f, r):
    """What is sewn on the sheets ("sewn": bends with them), what hangs from them ("hung": moves
    whole) and what holds them ("hard": never moves, and pins them)."""
    others = [k for k in pieces if not any(k is c for c in cloth) and not k.ground]
    forced = match(r["follow"], pieces, "follow", False)
    held = match(r["hold"], pieces, "hold", False)
    hard, unsure = [], []
    for k in others:
        if (k.low > p.max(0) + 0.06).any() or (k.high < p.min(0) - 0.06).any():
            hard.append(k)
        elif any(k is x for x in forced):
            k.role = "sewn"
        elif k.hard or (k.high - k.low).max() > LONG or any(k is x for x in held):
            hard.append(k)
        else:
            unsure.append(k)
    if unsure:
        points = [scatter(k.q, 0.05) for k in unsure]
        whose = np.repeat(np.arange(len(unsure)), [len(x) for x in points])
        points = np.concatenate(points)
        far = Bound(points, p, f, 6).far
        nearest_of, farthest = np.full(len(unsure), np.inf), np.zeros(len(unsure))
        np.minimum.at(nearest_of, whose, far)
        np.maximum.at(farthest, whose, far)
        # Snow or a hide thrown over the cloth rides on it, whatever it touches.
        rides = np.array([k.cell != "flat" and not k.closed and np.quantile(far[whose == i], 0.9) < 0.08 for i, k in enumerate(unsure)])
        tied = (nearest_of > 0.03) & ~rides
        fresh = [k.q for k in hard]
        # What touches a post, or a rope tied to it, holds the cloth; the rest belongs to the cloth.
        while True:
            open_ = ~tied[whose]
            if not open_.any() or not fresh:
                break
            solid = scatter(np.concatenate(fresh))
            touch = np.unique(whose[open_][nearest(points[open_], solid)[0][:, 0] < 0.012])
            touch = [i for i in touch if not rides[i] and not (farthest[i] < 0.05 and unsure[i].area < 0.02)]
            if not touch:
                break
            tied[touch] = True
            fresh = [unsure[i].q for i in touch]
        for i, k in enumerate(unsure):
            if tied[i]:
                hard.append(k)
            else:
                k.role = "sewn" if farthest[i] < 0.05 or rides[i] else "hung"
    return hard, [k for k in others if k.role in ("sewn", "hung")]


def lift(s, p, f, way, thick):
    """Raises a patch where the sheet would come through it: their triangles do not match. Looks
    from both, the points of one against the faces of the other; returns the least clearance."""
    for step in range(9):
        n = vertex_normals(s.p, s.ids)
        if step == 0:
            n0 = n
            facing = np.sign((n * Bound(s.p, p, f, 4).normal(vertex_normals(p, f))).sum(1).mean()) * way
        spots = np.concatenate([s.p[s.ids].mean(1), *[(s.p[s.ids[:, k]] + s.p[s.ids[:, k - 1]]) / 2 for k in range(3)]])
        corners = np.concatenate([s.ids] + [np.stack([s.ids[:, k], s.ids[:, k - 1], s.ids[:, k]], 1) for k in range(3)])
        over = Bound(spots, p, f, 6)
        one = np.where(np.linalg.norm(over.rest, axis=1) < 0.004, over.side * way - thick, 1.0)
        near = p[nearest(p, s.p)[0][:, 0] < 0.15]
        under = Bound(near, s.p, s.ids, 6)
        two = np.where((np.linalg.norm(under.rest, axis=1) < 0.004) & (np.abs(under.side) < 0.05), -under.side * facing - thick, 1.0)
        least = min(one.min(), two.min() if len(two) else 1.0)
        if least > CLEAR / 2 or step == 8:
            return float(least)
        more = np.zeros(len(s.p))
        np.maximum.at(more, corners, np.maximum(CLEAR * 0.7 - one, 0)[:, None])
        np.maximum.at(more, under.f, np.maximum(CLEAR * 0.7 - two, 0)[:, None])
        s.p = s.p + n0 * (more * facing)[:, None]


def drape(doc, surfaces, pieces, cloth, r):
    """LOD0: gives the triangles of M_SHEET and moves what follows the cloth."""
    total = sum(len(s.F) for s in surfaces)
    sheets, taken = [], sum(len(k.q) for k in cloth)
    large = np.concatenate([k.q for k in cloth if k.role == "front"]).reshape(-1, 3)

    def side_of(k):
        return Bound(scatter(k.q, 0.1), large, np.arange(len(large)).reshape(-1, 3)).side

    for k in cloth:
        if k.role == "back":
            # A patch may go through its sheet and show below too. Its back is hidden only on the same side.
            front = next((o for o in k.owner if o.role == "patch"), None)
            if front is not None:
                up, side = np.median(side_of(front)) >= 0, side_of(k)
                thick = max((o.gap for o in cloth if o.role == "front" and o.shape != "single"), default=0.0)
                if ((side < -thick) if up else (side > 0)).mean() > 0.15:
                    sheets.append(Sheet(k, slice(None), False, 0.0))
                    sheets[-1].patch, sheets[-1].group, sheets[-1].up = True, front, not up
            continue
        if k.shape == "shell":
            one, two = shell_sides(k)
            middle = np.mean([c.centre for c in cloth], 0)
            rows = one if outer_score(k, k.q[one], r["kind"], middle) >= outer_score(k, k.q[two], r["kind"], middle) else two
            sheets.append(Sheet(k, rows, True, k.gap))
        else:
            sheets.append(Sheet(k, slice(None), k.shape == "twin" and k.role == "front", k.gap))
    room = int(total * r["budget"]) - (total - taken)
    edge = fit(sheets, room, r["edge"])
    base = [s for s in sheets if not s.patch]
    shift = np.cumsum([0] + [s.ids.max() + 1 for s in base])
    p0 = np.concatenate([points_of(s.tri, s.ids) for s in base])
    f = np.concatenate([s.ids + o for s, o in zip(base, shift)])
    sheet_of = np.repeat(np.arange(len(base)), np.diff(shift))
    hard, moving = followers(pieces, cloth, p0, f, r)
    solid_points = scatter(np.concatenate([k.q for k in hard])) if hard else np.zeros((0, 3))
    away = nearest(p0, solid_points)[0][:, 0]
    held = away < r["pin"]
    for x, y, z, radius in r["pins"]:
        held |= np.linalg.norm(p0 - [x, y, z], axis=1) < radius
    for i in range(len(base)):
        mine = sheet_of == i
        held |= mine & (p0[:, 1] > p0[mine, 1].max() - r["pin_top"]) if r["pin_top"] > 0 else False
        if r["foot"] is not None:
            chart = metres(p0[mine][None], np.zeros(1, int), unit(base[i].piece.normal + [1e-9, 0, 0])[None])[0]
            low = np.zeros(len(p0), bool)
            low[np.nonzero(mine)[0][np.abs((chart[:, 0] / r["pegs"]) % 1 - 0.5) < 0.12]] = True
            held |= low & (p0[:, 1] < r["foot"])
    # Seams: the free edge of a sheet that touches another one stays on it.
    ties = None
    edges, _, count = edge_table(f)
    rim = np.unique(edges[count == 1])
    if r["hem_held"]:
        held[rim] = True
    seams = []
    for i in range(len(base)):
        mine, rest = rim[sheet_of[rim] == i], f[sheet_of[f[:, 0]] != i]
        if len(rest) and len(mine):
            b = Bound(p0[mine], p0, rest, 6)
            ok = b.far < 0.02
            seams.append((mine[ok], b.f[ok], b.w[ok]))
    if seams and sum(len(s[0]) for s in seams):
        bound = Bound.__new__(Bound)
        who, bound.f, bound.w = [np.concatenate(k) for k in zip(*seams)]
        bound.gap0 = p0[who] - bound.at(p0)
        ties = (who, bound)
    tied = np.zeros(len(base), bool)
    tied[np.unique(sheet_of[held])] = True
    if ties is not None:
        tied[np.unique(sheet_of[ties[0]])] = True
    if not tied.all():
        lost = "; ".join(str(base[i].piece) for i in np.nonzero(~tied)[0])
        raise Refused(f"nothing holds these sheets, they would fall: add \"pins\": [[x, y, z, radius]] \"pin_top\" or \"hem_held\": {lost}")
    solid = Solid(solid_points, p0, f, sheet_of) if len(solid_points) else None
    if solid is not None and len(solid.points) == 0:
        solid = None
    p = hang(p0, f, sheet_of, held, ties, solid, np.minimum(p0[:, 1], 0.0), r)
    if not np.isfinite(p).all():
        raise Refused("the cloth blew up: less slack or push, or more stiff")
    normal = vertex_normals(p, f)
    # Patches lie on the sheet as it is now, on the same side and a little clear of it.
    out, fronts, clear = [], [], [1.0]
    for i, s in enumerate(base):
        s.p0, s.p = p0[shift[i] : shift[i + 1]], p[shift[i] : shift[i + 1]]
    for s in sheets:
        if s.patch:
            s.p0 = points_of(s.tri, s.ids)
            b = Bound(s.p0, p0, f)
            on = np.linalg.norm(b.rest, axis=1) < 0.02
            up = np.median(b.side) >= 0 if s.up is None else s.up
            thick = max((k.gap for k in base), default=0)
            side = np.where(on, np.maximum(b.side, CLEAR) if up else np.minimum(b.side, -thick - CLEAR), b.side)
            s.p = b.at(p) + b.normal(normal) * side[:, None] + b.rest
            clear.append(lift(s, p, f, 1 if up else -1, 0.0 if up else thick))
        fronts.append(s.p[s.ids])
    groups = [next(i for i, k in enumerate(sheets) if k.group is s.group) for s in sheets]
    for number, s in zip(groups, sheets):
        n = vertex_normals(s.p, s.ids)
        rest = s.p0[s.ids]
        uv2 = metres(rest, *charts(rest, s.ids))
        hem = hem_distance(s.p0, s.ids)
        # Both faces meet at the hem: no slit to look through, seen edge on.
        inner = s.p - n * (s.gap * np.clip(hem / 0.01, 0, 1))[:, None]
        for point, side in ((s.p, 1), (inner, -1))[: 2 if s.has_back else 1]:
            layers = layers_behind(point, n * side, np.full(len(point), number), fronts, groups)
            t = s.tri.copy()
            t[:, :, :3], t[:, :, 3:6], t[:, :, 11] = point[s.ids], (n * side)[s.ids], code(hem, layers)[s.ids]
            out.append(np.concatenate([t, uv2], 2)[:, ::side])
    rows = [np.unique(k.surface.F[k.faces]) for k in moving]
    if moving:
        at = np.concatenate([k.surface.P[i] for k, i in zip(moving, rows)])
        b = Bound(at, p0, f)
        new, step = b.at(p) + b.normal(normal) * b.side[:, None] + b.rest, b.at(p) - b.at(p0)
        first = 0
        for k, i in zip(moving, rows):
            mine = slice(first, first + len(i))
            first += len(i)
            if k.role == "hung":
                new[mine] = at[mine] + step[mine][b.far[mine].argmin()]
            store = k.surface.raw["POSITION"]
            store[i] = new[mine].astype(store.dtype)
    most = np.linalg.norm(p - p0, axis=1)
    depth = solid.depth(p) if solid else np.zeros(1)
    facts = dict(deep=float(depth.max()), where=solid.points[depth.argmax()].round(2).tolist() if solid else None, edge=edge, held=int(held.sum()), points=len(p), moved=float(most.mean()), most=float(most.max()), clear=min(clear),
                 sheets=len(base), patches=len(sheets) - len(base),
                 sewn=sum(k.role == "sewn" for k in moving), hung=sum(k.role == "hung" for k in moving), moving=moving,
                 seams=0 if ties is None else len(ties[0]))
    # Area the check expects: fronts as they were, the hidden faces of patches and the rims are gone.
    facts["dropped"] = sum(k.area for k in cloth) - sum(area_of(s.tri0[:, :, :3]).sum() * (2 if s.has_back else 1) for s in sheets)
    return np.concatenate(out), facts


# --- Cloth and paper that do not move -------------------------------------------------------------


def split_only(cloth):
    """Today's triangles with metres and layers. No hem: its code would smear over these large
    triangles, and from the distance of LOD1 a hem is thinner than a pixel."""
    out, own = [], [k for k in cloth if k.role != "back"]
    fronts = [k.q for k in own]
    for k in cloth:
        t = k.surface.soup(k.surface.F[k.faces])
        me = own.index(k) if k in own else next((own.index(o) for o in k.owner if o in own), -1)
        flat = t.reshape(-1, 12)
        layers = layers_behind(flat[:, :3], unit(flat[:, 3:6]), np.full(len(flat), me), fronts)
        t[:, :, 11] = code(np.full(len(flat), HEM), layers).reshape(-1, 3)
        out.append(np.concatenate([t, metres(k.q, *charts(k.q, k.ids))], 2))
    return np.concatenate(out)


class Paper:
    """Shape of a paper lantern, taken from the nearest level: axis, radius by height, and metres of
    paper from the top. The far levels read the same one, so the rings stay in place."""

    def __init__(self, cloth):
        q = max(cloth, key=lambda k: k.area).q
        low, high = q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0)
        self.centre, self.low, self.high = (low + high) / 2, low[1], high[1]
        flat = np.unique(np.round(q.reshape(-1, 3), 4), axis=0)
        r = np.hypot(flat[:, 0] - self.centre[0], flat[:, 2] - self.centre[2])
        levels = np.unique(np.round(flat[:, 1], 3))[::-1]
        wide = np.array([r[np.abs(flat[:, 1] - y) < 6e-4].max() for y in levels])
        self.y, self.r = levels, wide
        self.v = np.r_[0, np.cumsum(np.hypot(np.diff(levels), np.diff(wide)))]

    def sheet(self, cloth, gores=12):
        out = []
        for k in cloth:
            t = k.surface.soup(k.surface.F[k.faces])
            d = t[:, :, :3] - self.centre
            turn = np.arctan2(d[..., 2], d[..., 0])
            c = d.mean(1)
            # Gores, as in a real lantern: each strip of paper is measured from its own middle.
            mid = (np.floor(np.arctan2(c[:, 2], c[:, 0]) / (2 * np.pi / gores)) + 0.5) * (2 * np.pi / gores)
            off = (turn - mid[:, None] + np.pi) % (2 * np.pi) - np.pi
            y = t[:, :, 1]
            across = np.interp(-y, -self.y, self.r)
            v = np.interp(-y, -self.y, self.v)
            t[:, :, 11] = code(HEM, 0.0)
            out.append(np.concatenate([t, np.stack([off * across + mid[:, None] * self.r.max(), v], 2)], 2))
        return np.concatenate(out)


def room(cloth, r, paper):
    """Where a flame burns inside, and how far the walls are."""
    if r["lamp"] is None:
        return None
    if r["lamp"] != "auto":
        if len(r["lamp"]) != 4:
            raise Refused("lamp: \"auto\" or [x, y, z, radius of the room]")
        return [float(v) for v in r["lamp"]]
    if paper is not None:
        # The candle of a lantern stands low.
        x, y, z = paper.centre - [0, 0.17 * (paper.high - paper.low), 0]
        return [round(float(v), 3) for v in (x, y, z, paper.r.max())]
    p = np.concatenate([scatter(k.q, 0.06) for k in cloth if k.role == "front"])
    low, high = p.min(0), p.max(0)
    x, z = (low[0] + high[0]) / 2, (low[2] + high[2]) / 2
    y = max(low[1], 0) + 0.38 * (high[1] - max(low[1], 0))
    wall = np.hypot(p[:, 0] - x, p[:, 2] - z)[np.abs(p[:, 1] - y) < 0.35]
    return [round(float(v), 3) for v in (x, y, z, wall.mean())]


def as_surface(tri):
    """M_SHEET from corners: position 3, normal 3, UV 2, colour 4, UV2 2."""
    table, faces = np.unique(np.round(tri.reshape(-1, 14), 5), axis=0, return_inverse=True)
    raw = dict(POSITION=table[:, :3].astype("f4"), NORMAL=unit(table[:, 3:6]).astype("f4"), TEXCOORD_0=table[:, 6:8].astype("f4"),
               TEXCOORD_1=table[:, 12:14].astype("f4"), COLOR_0=np.round(np.clip(table[:, 8:12], 0, 1) * 65535).astype("u2"))
    faces = faces.reshape(-1, 3)
    return Surface(SHEET, raw, dict(COLOR_0=True), faces)


# --- Checks ---------------------------------------------------------------------------------------


def stretch(q, uv):
    """Largest and smallest metres of cloth for a metre of UV2, by triangle."""
    e = np.stack([q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]], 2)
    d = np.stack([uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]], 2)
    det = d[:, 0, 0] * d[:, 1, 1] - d[:, 0, 1] * d[:, 1, 0]
    safe = np.where(np.abs(det) < 1e-12, np.nan, det)
    turned = np.stack([np.stack([d[:, 1, 1], -d[:, 0, 1]], 1), np.stack([-d[:, 1, 0], d[:, 0, 0]], 1)], 1) / safe[:, None, None]
    j = e @ turned
    g = j.transpose(0, 2, 1) @ j
    half, prod = (g[:, 0, 0] + g[:, 1, 1]) / 2, np.linalg.det(g)
    root = np.sqrt(np.maximum(half**2 - prod, 0))
    return np.sqrt(np.maximum(half - root, 0)), np.sqrt(half + root)


def check(source, target, cloth, facts, r, level, cloth_area):
    """Reads the written file again and compares it with the model of the game."""
    wrong, (_, before), (doc, after) = [], load(source), load(target)
    say = wrong.append
    text = json.dumps(doc).lower()
    if "images" in doc or "textures" in doc or "image" in text:
        say("a picture is stored in the file")
    names = [s.name for s in after]
    sheet = next((s for s in after if s.name == SHEET), None)
    if sheet is None or names.count(SHEET) != 1:
        return ["no surface M_SHEET"], {}
    for s in after:
        for key, a in s.raw.items():
            if a.dtype.kind == "f" and not np.isfinite(a).all():
                say(f"NaN or infinite {key} in {s.name}")
    length = np.linalg.norm(sheet.real("NORMAL"), axis=1)
    if (np.abs(length - 1) > 0.01).any():
        say("normals of M_SHEET are not unit vectors")
    # Everything that is not cloth: same triangles, same numbers, but for what follows the cloth.
    taken = {}
    for k in cloth:
        taken.setdefault(k.surface.name, []).append(k.faces)
    loose = {}
    for k in facts.get("moving", []):
        loose.setdefault(k.surface.name, []).append(k.faces)
    most = 0.0
    for s in before:
        keep = np.ones(len(s.F), bool)
        for rows in taken.get(s.name, []):
            keep[rows] = False
        moves = np.zeros(len(s.F), bool)
        for rows in loose.get(s.name, []):
            moves[rows] = True
        now = next((k for k in after if k.name == s.name), None)
        if now is None:
            if keep.any():
                say(f"surface {s.name} is lost")
            continue
        if len(now.F) != keep.sum():
            say(f"{s.name}: {keep.sum()} triangles that are not cloth, {len(now.F)} written")
            continue
        for key in s.raw:
            a, b = s.raw[key][s.F[keep]], now.raw[key][now.F]
            still = ~moves[keep]
            if (a[still] != b[still]).any():
                say(f"{s.name}: {key} changed on something that must stay as it is")
            if key == "POSITION" and moves.any():
                a, b = a[~still].astype(float), b[~still].astype(float)
                most = max(most, np.linalg.norm(a - b, axis=2).max())
                if abs(area_of(b).sum() / max(area_of(a).sum(), 1e-9) - 1) > 0.08:
                    say(f"{s.name}: what follows the cloth is stretched")
    if any(k.hard for k in facts.get("moving", [])) and not r["follow"]:
        say("wood, stone or metal moved")
    if most > r["max_move"] + 0.02:
        say(f"something sewn on the cloth went {most:.2f} m away")
    q, was = sheet.P[sheet.F], sum(k.area for k in cloth)
    now_area = area_of(q).sum()
    share = now_area / max(was - facts.get("dropped", 0.0), 1e-9)
    low, high = (0.97, max(slack_of(r)) ** 2 + 0.06) if facts else (0.9999, 1.0001)
    if not low <= share <= high:
        say(f"area of the cloth is {share:.3f} of today's")
    if facts and abs(facts["dropped"]) > 0.25 * was:
        say(f"{facts['dropped']:.2f} of {was:.2f} m2 of cloth were left out as hidden")
    large = sum(k.area for k in cloth if k.large and k.role == "front")
    if cloth_area and not 0.7 < large / cloth_area < 1.3:
        say(f"{large:.2f} m2 of cloth here, {cloth_area:.2f} in LOD0: the recipe finds other pieces")

    def box(all_):
        p = np.concatenate([s.P[np.unique(s.F)] for s in all_])
        return np.r_[p.min(0), p.max(0)]

    grown = np.abs(box(after) - box(before)).max()
    old_cloth = np.concatenate([k.q for k in cloth]).reshape(-1, 3)
    cloth_grown = np.abs(np.r_[q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0)] - np.r_[old_cloth.min(0), old_cloth.max(0)]).max()
    if grown > r["box"]:
        say(f"the bounding box moved {grown:.3f} m (box: {r['box']})")
    if cloth_grown > max(r["box"], r["max_move"]):
        say(f"the box of the cloth moved {cloth_grown:.3f} m")
    small, large = stretch(q, sheet.raw["TEXCOORD_1"].astype(float)[sheet.F])
    area = area_of(q)
    solid = area > 1e-7
    bad = solid & ~((small > 0.8) & (large < 1.25))
    poor = area[bad].sum() / max(area.sum(), 1e-9)
    if poor > 0.03:
        say(f"UV2 is not in metres on {poor:.1%} of the cloth")
    uv0 = np.array([k.uv for k in cloth])
    pixel = sheet.real("TEXCOORD_0") * 4096
    if (pixel.min(0) < uv0[:, :2].min(0) - 1).any() or (pixel.max(0) > uv0[:, 2:].max(0) + 1).any():
        say("the paint of the cloth left its cell of the atlas")
    count_was, count_now = sum(len(s.F) for s in before), sum(len(s.F) for s in after)
    if count_now > (r["budget"] if facts else 1) * count_was:
        say(f"{count_now} triangles, over the budget of {r['budget']} x {count_was}")
    if facts:
        if facts["most"] > r["max_move"]:
            say(f"the cloth moved {facts['most']:.2f} m (max_move {r['max_move']})")
        if facts["deep"] > DEEP:
            say(f"a fold goes {facts['deep'] * 100:.1f} cm through something hard at {facts['where']}")
        if facts["clear"] < 0.0015:
            say(f"a patch sinks into its sheet ({facts['clear'] * 1000:.1f} mm)")
    size = pathlib.Path(target).stat().st_size
    if size > r["max_bytes"]:
        say(f"{size} bytes, over max_bytes {r['max_bytes']}")
    order_small, order_large = np.argsort(np.where(solid, small, 1)), np.argsort(np.where(solid, large, 1))
    limits = [float(k[o][np.searchsorted(np.cumsum(area[o]), share_ * area.sum())]) for k, o, share_ in ((small, order_small, 0.01), (large, order_large, 0.99))]
    return wrong, dict(before=count_was, after=count_now, sheet=len(sheet.F), bytes=size, area=share, box=grown, stretch=limits, followed=most)


# --- Recipes and commands -------------------------------------------------------------------------


def recipes(folder):
    out = {}
    for path in sorted(pathlib.Path(folder).glob("*.json")):
        family = json.loads(path.read_text())
        for name, given in family["pieces"].items():
            if name in out:
                raise Refused(f"{name} is in {out[name]['family']}.json and in {path.name}")
            if given.get("kind") not in KINDS:
                raise Refused(f"{name}: kind must be one of {', '.join(KINDS)}")
            r = {**DEFAULTS, **KINDS[given["kind"]], "land": family.get("land"), **given, "family": path.stem, "name": name}
            unknown = set(given) - set(DEFAULTS) - {"kind", "look", "cloth"}
            if unknown:
                raise Refused(f"{name}: unknown fields {sorted(unknown)}")
            if r["look"] not in LOOKS:
                raise Refused(f"{name}: look must be one of {', '.join(LOOKS)}")
            if "cloth" not in given:
                raise Refused(f"{name}: say how the cloth is found (cloth)")
            r["source"] = r["source"] or f"{r['land']}/{name}/{name}"
            out[name] = r
    return out


def bake(r, models, target):
    """Returns the messages of the checks that failed; writes in `target` only when none did."""
    temp = pathlib.Path(tempfile.mkdtemp(prefix=f"sheet_{r['name']}_"))
    try:
        return bake_in(temp, r, models, target)
    except Refused:
        shutil.rmtree(temp)
        raise


def bake_in(temp, r, models, target):
    name, started = r["name"], time.time()
    wrong, cloth_area, near, paper, lamp, paint = [], 0.0, [], None, None, None
    print(f"{name} ({r['kind']}, {r['look']})")
    for level, suffix in enumerate(LEVELS):
        source = pathlib.Path(models) / f"{r['source']}{suffix}.glb"
        if not source.exists():
            if level == 0:
                raise Refused(f"{source} does not exist (field \"source\")")
            continue
        doc, surfaces = load(source)
        pieces = all_pieces(surfaces)
        cloth = find_cloth(pieces, r, level, near)
        facts = {}
        if r["kind"] == "lantern":
            paper = paper or Paper(cloth)
            tri = paper.sheet(cloth)
        elif level == 0 and r["kind"] != "still":
            tri, facts = drape(doc, surfaces, pieces, cloth, r)
        else:
            tri = split_only(cloth)
        if level == 0:
            near = cloth
            paint, lamp = cloth[0].surface.name, room(cloth, r, paper)
        for s in surfaces:
            keep = np.ones(len(s.F), bool)
            for k in cloth:
                if k.surface is s:
                    keep[k.faces] = False
            s.F = s.F[keep]
        path = temp / f"{name}{suffix}.glb"
        save(doc, [*surfaces, as_surface(tri)], path)
        bad, seen = check(source, path, cloth, facts, r, level, cloth_area)
        cloth_area = cloth_area or sum(k.area for k in cloth if k.large and k.role == "front")
        wrong += [f"{name}{suffix}: {m}" for m in bad]
        if seen:
            print(f"  LOD{level}: {seen['before']} -> {seen['after']} triangles, {seen['sheet']} of cloth, {seen['bytes']} bytes, area x{seen['area']:.3f}, "
                  f"box {seen['box'] * 100:.1f} cm, UV2 {seen['stretch'][0]:.2f}-{seen['stretch'][1]:.2f}")
        if facts:
            print(f"        {facts['sheets']} sheets, {facts['patches']} patches; {facts['points']} points every {facts['edge'] * 100:.0f} cm, {facts['held']} held, "
                  f"{facts['seams']} on seams; moved {facts['moved'] * 100:.1f} cm, most {facts['most'] * 100:.1f}; {facts['sewn']} pieces sewn, "
                  f"{facts['hung']} hung, most {seen.get('followed', 0) * 100:.1f} cm; into wood {facts['deep'] * 1000:.1f} mm, patches clear {min(facts['clear'], 1) * 1000:.1f} mm")
    note = {"look": r["look"], "paint": r["paint"] or paint}
    if r["shader"]:
        note["shader"] = r["shader"]
    if lamp:
        note["lamp"] = lamp
        print(f"        lamp {lamp}")
    if r["ribs"]:
        note["ribs"] = r["ribs"]
    (temp / f"{name}.json").write_text(json.dumps(note, indent="\t") + "\n")
    if wrong:
        print("  FAILED, nothing written (what came out is in %s):" % temp)
        print("\n".join(f"    {m}" for m in wrong))
        return wrong
    out = pathlib.Path(target) / name
    out.mkdir(parents=True, exist_ok=True)
    for path in temp.iterdir():
        shutil.copyfile(path, out / path.name)
    shutil.rmtree(temp)
    print(f"  written in {out}, {time.time() - started:.0f} s")
    return []


def show(source, level, smallest):
    _, surfaces = load(f"{source}{LEVELS[level]}.glb")
    pieces = [p for p in all_pieces(surfaces) if p.area >= smallest]
    pieces.sort(key=lambda p: -p.area)
    backs(pieces, DEFAULTS["thickness"])
    print("back: twin = a second face right behind; shell = thin and closed; thick = closed body; single = one face only")
    print(f"{'piece [x, y, z, area m2]':36} {'size m':18} {'tri':>5} {'back':7}{'gap mm':>6}  {'colour':15} {'cell':10} {'facing':18} material")
    for p in pieces:
        where = "[" + ", ".join(f"{v:.2f}" for v in p.centre) + f", {p.area:.3f}]"
        colour = " ".join(f"{v:.2f}" for v in p.colour)
        size, facing = (" ".join(f"{v:.2f}" for v in k) for k in (p.high - p.low, p.normal))
        print(f"{where:36} {size:18} {len(p.q):5} {p.shape:7}{p.gap * 1000:6.0f}  {colour:15} {p.cell:10} {facing:18} {p.surface.name}")


def main(args):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", type=pathlib.Path, default=ENVIRONMENTS, help="environments folder with the real models")
    parser.add_argument("--recipes", type=pathlib.Path, default=HERE / "recipes")
    parser.add_argument("--out", type=pathlib.Path, default=ENVIRONMENTS / "sheets")
    todo = parser.add_subparsers(dest="command", required=True)
    one = todo.add_parser("list", help="prints the connected pieces of a model")
    one.add_argument("piece", help="land/piece, land/folder/file, or the name of a recipe")
    one.add_argument("--level", type=int, default=0)
    one.add_argument("--min-area", type=float, default=0.03)
    many = todo.add_parser("bake", help="bakes the pieces and checks them")
    many.add_argument("pieces", nargs="*")
    many.add_argument("--family", help="all the pieces of recipes/<family>.json")
    many.add_argument("--all", action="store_true")
    given = parser.parse_args(args)
    try:
        known = recipes(given.recipes)
        if given.command == "list":
            parts = known[given.piece]["source"].split("/") if given.piece in known else given.piece.split("/")
            show(given.models / "/".join(parts if len(parts) > 2 else [*parts, parts[-1]]), given.level, given.min_area)
            return 0
        names = given.pieces or [n for n, r in known.items() if given.all or r["family"] == given.family]
        if not names or set(names) - set(known):
            raise Refused(f"no recipe for {sorted(set(names) - set(known)) or 'nothing asked'}; there are: {', '.join(known)}")
    except (Refused, FileNotFoundError) as wrong:
        print(f"REFUSED {wrong}", file=sys.stderr)
        return 2
    result = 0
    for name in names:
        try:
            result = max(result, 1 if bake(known[name], given.models, given.out) else 0)
        except Refused as wrong:
            print(f"REFUSED {name}: {wrong}", file=sys.stderr)
            result = 2
    return result


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
