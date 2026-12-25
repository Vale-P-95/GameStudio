"""Bakes how much crown lies between a leaf and the open air, for every direction.

For each tree of assets/art/3d/environments/trees it writes light/<model>.tres, a CrownField
(src/rendering/crown_field.gd) that crown_leaves.gdshader reads while LightInMatter is on.

How: the painted area of the leaves fills a grid of voxels, rays through the real cards calibrate
it, and from the middle of every cell the depth is marched in 144 directions. Four numbers per
cell keep the result (a chord, see crown_light.gdshaderinc):

    tau(w) = s + sqrt(s^2 + q^2),  s = d . w      stored as d.x, d.y, d.z, q

The field is a small volume and not a value per vertex, so every level of detail and the thinned
far trees read the same light, and the order the importer gives to the vertices does not matter.

Usage: python3 tools/art/crown_light/bake_crowns.py [--trees DIR] [model ...]
Needs numpy, scipy, pillow, embreex, and the real files of Git LFS.
"""
import argparse
import base64
import json
import pathlib
import struct
import time

import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, map_coordinates

ROOT = pathlib.Path(__file__).resolve().parents[3]
TREES = ROOT / "assets/art/3d/environments/trees"
SCRIPT = "res://src/rendering/crown_field.gd"
# Optical depth stored as a full byte.
RANGE = 8.0
ALPHA_CUT = 0.45
# Cells of a stored field at most: a giant gets larger cells, not a larger file.
MOST_CELLS = 15000
SMALLEST_CELL = 0.12

# Light that crosses one leaf over the light it gives back, by atlas: a thin or yellowing leaf
# passes more than it reflects, needles and leathery leaves much less (PROSPECT spectra).
PASSING = {
    "oak": 1.25, "shrub": 1.25, "maple": 1.25, "alder": 1.1, "cedar": 0.5,
    "hollow_plains_flora": 1.1, "stillmere_flora": 1.1, "cedar_deep_flora": 1.1,
}
# Every model with the atlases it wears; the bake reads the picture of the first one.
MODELS = {
    **{f"tree_oak_{n}": ("oak", "maple") for n in ("a", "bent_a", "small_a")},
    **{f"tree_oak_{n}": ("oak",) for n in ("b", "great_a", "tall_a", "tall_b")},
    **{f"tree_bush_{n}": ("shrub",) for n in "ab"},
    **{f"tree_alder_{n}": ("alder",) for n in ("a", "b", "bush_a", "high_a", "high_b", "lean_a", "tall_a", "tall_b")},
    **{f"tree_cedar_{n}": ("cedar",)
       for n in ("a", "b", "wide_a", "wide_b", "young_a", "column_a", "column_b", "giant_a", "giant_b", "great")},
    **{f"tree_{n}": ("hollow_plains_flora",) for n in ("poplar_banner_a", "almond_blossom_a")},
    **{f"tree_willow_{n}": ("stillmere_flora",) for n in ("lantern_a", "lantern_b", "pollard_a")},
    "tree_maple_shadow_a": ("cedar_deep_flora",),
}


def sphere(half):
    """Directions spread evenly, each followed by its opposite `half` places later."""
    i = np.arange(half) + 0.5
    y, a = 1 - 2 * i / half, i * 2.399963
    r = np.sqrt(1 - y * y)
    d = np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)
    return np.concatenate([d, -d])


DIRS = sphere(72)
# The sun goes from 11 to 62 degrees: those directions rule the fit. The rest is for the sky.
WEIGHT = np.select([DIRS[:, 1] > 0.88, DIRS[:, 1] > 0.10, DIRS[:, 1] > -0.2], [0.5, 1.0, 0.4], 0.12)


def load_leaves(path):
    """Points, normals, UVs, colours and triangles of the surface "leaves" of a GLB."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    kinds = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
    wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def read(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        kind = kinds[a["componentType"]]
        data = np.frombuffer(blob, kind, a["count"] * wide[a["type"]], at).reshape(a["count"], -1)
        return data / float(np.iinfo(kind).max) if a.get("normalized") else data

    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            if doc["materials"][p["material"]]["name"] == "leaves":
                part = p["attributes"]
                names = ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")
                return (*(read(part[n]).astype(float) for n in names), read(p["indices"]).reshape(-1, 3).astype(int))
    raise ValueError(f"{path.name}: no leaves")


class Crown:
    """The leaves of a tree, as painted points, as a grid of leaf area and as cards to shoot at."""

    def __init__(self, trees, model, atlas):
        self.v, self.n, self.uv, self.colour, self.f = load_leaves(trees / f"{model}_LOD0.glb")
        picture = np.asarray(Image.open(trees / f"textures/tree_{atlas}_leaves.png").convert("RGBA")) / 255.0
        self.alpha, self.paint = picture[..., 3], picture[..., :3]
        span = self.v.max(0) - self.v.min(0)
        self.voxel = voxel = float(np.clip(np.linalg.norm(span) / 60, 0.06, 0.45))
        self.low = self.v.min(0) - 2 * voxel
        self.size = np.ceil((span + 4 * voxel) / voxel).astype(int) + 1
        a, b, c = (self.v[self.f[:, k]] for k in range(3))
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
        k = 12
        g = (np.arange(k) + 0.5) / k
        u, w = (x.ravel() for x in np.meshgrid(g, g))
        u, w = np.where(u + w > 1, 1 - u, u), np.where(u + w > 1, 1 - w, w)
        bar = np.stack([1 - u - w, u, w], 1)

        def spread(values):
            return np.einsum("sk,fkx->fsx", bar, values[self.f]).reshape(-1, values.shape[1])

        tex, share = spread(self.uv), np.repeat(area / k / k, k * k)
        on = self.opaque(tex)
        self.points, self.share = spread(self.v)[on], share[on]
        self.normals, self.open = spread(self.n)[on], spread(self.colour)[on, 1]
        self.normals /= np.maximum(np.linalg.norm(self.normals, axis=1, keepdims=True), 1e-6)
        self.tex = tex[on]
        self.density = self.spread_on_grid(self.low, voxel, self.size)
        self.scale = 1.0
        self.scene = rtcs.EmbreeScene()
        TriangleMesh(self.scene, self.v[self.f].astype(np.float32))

    def spread_on_grid(self, low, voxel, size):
        """Leaf area per cubic metre."""
        p = (self.points - low) / voxel
        cell, t = np.floor(p).astype(int), p % 1.0
        grid = np.zeros(size)
        for o in np.ndindex(2, 2, 2):
            part = np.prod(np.where(np.array(o) == 1, t, 1 - t), axis=1)
            np.add.at(grid, tuple(np.minimum(cell + o, np.array(size) - 1).T), self.share * part / voxel ** 3)
        return grid

    def texel(self, uv):
        h, w = self.alpha.shape
        x, y = np.clip(((uv % 1.0) * (w, h)).astype(int), 0, (w - 1, h - 1)).T
        return y, x

    def opaque(self, uv):
        return self.alpha[self.texel(uv)] > ALPHA_CUT

    def march(self, points, dirs):
        """Optical depth from every point to the open air, in every direction."""
        step = self.voxel * 0.8
        steps = int(np.linalg.norm((self.size - 1) * self.voxel) * 0.85 / step)
        t = (np.arange(steps) + 0.5) * step
        grid = self.density.astype(np.float32)
        tau = np.empty((len(points), len(dirs)), np.float32)
        for k, w in enumerate(dirs):
            at = (points[:, None, :] + w * t[None, :, None] - self.low) / self.voxel
            d = map_coordinates(grid, at.reshape(-1, 3).T, order=1).reshape(len(points), steps)
            tau[:, k] = d.sum(1) * 0.5 * step * self.scale
        return tau

    def clear(self, start, way):
        """True where no painted leaf stands between a point and the open air."""
        start, free, live = start.astype(np.float32).copy(), np.ones(len(start), bool), np.arange(len(start))
        way = way.astype(np.float32)
        for _ in range(80):
            if not len(live):
                break
            hit = self.scene.run(start[live], way[live], output=1)
            got = hit["primID"] >= 0
            live, prim, u, v, far = live[got], hit["primID"][got], hit["u"][got], hit["v"][got], hit["tfar"][got]
            uv = self.uv[self.f[prim]]
            stop = self.opaque(uv[:, 0] * (1 - u - v)[:, None] + uv[:, 1] * u[:, None] + uv[:, 2] * v[:, None])
            free[live[stop]] = False
            start[live] += way[live] * (far + 0.004)[:, None]
            live = live[~stop]
        return free

    def pick(self, n, rng):
        return rng.choice(len(self.points), n, p=self.share / self.share.sum())

    def calibrate(self, rng, count=3000, rays=16):
        """One factor, so that the grid lets as much light through as the cards."""
        up = np.flatnonzero(DIRS[:, 1] > 0.1)
        p, w = self.points[self.pick(count, rng)], rng.choice(up, count)
        start = np.repeat(p, rays, 0) + rng.normal(0, 0.55 * self.voxel, (count * rays, 3))
        way = np.repeat(DIRS[w], rays, 0) + rng.normal(0, 0.05, (count * rays, 3))
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        truth = self.clear(start + way * 0.02, way).mean()
        tau = np.empty(count)
        for d in np.unique(w):
            tau[w == d] = self.march(p[w == d], DIRS[d][None])[:, 0]
        low, high = 0.02, 4.0
        for _ in range(30):
            mid = (low + high) / 2
            low, high = (mid, high) if np.exp(-tau * mid).mean() > truth else (low, mid)
        self.scale *= mid

    def across(self):
        """Depth straight up, mean over the ground the crown covers: what a forester measures."""
        column = self.density.sum(1) * 0.5 * self.voxel * self.scale
        return float(column[column > 0.05].mean())

    def colour_of(self, picture):
        """Mean linear colour of the painted leaves."""
        rgb = picture[..., :3][self.texel(self.tex)]
        linear = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        return (linear * self.share[:, None]).sum(0) / self.share.sum()


def chord(f, d):
    s = f[:, :3] @ d.T
    return s + np.sqrt(s * s + f[:, 3:4] ** 2)


def fit_chord(tau, steps=14):
    """Closed form of the two ends of a chord, then Gauss-Newton on the light, exp(-tau)."""
    half = len(DIRS) // 2
    a, b = tau[:, :half], tau[:, half:]
    f = np.concatenate([np.linalg.lstsq(2 * DIRS[:half], (a - b).T, rcond=None)[0].T,
                        np.sqrt(np.maximum((a * b).mean(1), 2.5e-3))[:, None]], 1).astype(float)
    t, lam = np.exp(-tau), np.full(len(tau), 1e-2)
    err = (WEIGHT * (np.exp(-chord(f, DIRS)) - t) ** 2).sum(1)
    for _ in range(steps):
        s = f[:, :3] @ DIRS.T
        h = np.sqrt(s * s + f[:, 3:4] ** 2)
        e = np.exp(-s - h)
        J = -e[..., None] * np.concatenate([DIRS[None] * (1 + s / h)[..., None], (f[:, 3:4] / h)[..., None]], 2)
        A = np.einsum("nki,k,nkj->nij", J, WEIGHT, J) + lam[:, None, None] * np.eye(4)
        g = f - np.linalg.solve(A, np.einsum("nki,k,nk->ni", J, WEIGHT, e - t)[..., None])[..., 0]
        g[:, 3] = np.clip(np.abs(g[:, 3]), 0.02, RANGE)
        g[:, :3] = np.clip(g[:, :3], -RANGE, RANGE)
        new = (WEIGHT * (np.exp(-chord(g, DIRS)) - t) ** 2).sum(1)
        ok = new < err
        f[ok], err[ok] = g[ok], new[ok]
        lam = np.where(ok, lam * 0.3, lam * 6)
    return f


def pack(f):
    """Square root steps: fine where the light still gets through."""
    v = np.sign(f[..., :3]) * np.sqrt(np.clip(abs(f[..., :3]) / RANGE, 0, 1))
    q = np.sqrt(np.clip(f[..., 3:4] / RANGE, 0, 1))
    return np.concatenate([np.round((v * 0.5 + 0.5) * 254), np.round(q * 255)], -1).astype(np.uint8)


def unpack(b):
    v = b[..., :3] / 127.0 - 1
    return np.concatenate([v * abs(v), (b[..., 3:4] / 255.0) ** 2], -1) * RANGE


def read_field(volume, low, cell, points):
    """The shader's lookup: linear filter between the centres of the cells, on the stored bytes."""
    at = ((points - low) / cell - 0.5).T
    return unpack(np.stack([map_coordinates(volume[..., k].astype(np.float32), at, order=1, mode="nearest")
                            for k in range(4)], -1))


SKY_K = np.array([0.53, 0.84, 0.84, 0.38])
SKY_M = np.array([0.95, 0.98, 0.98, 0.72])
SKY_SHARE = np.array([0.30, 0.20, 0.20, 0.30])


def sky_share(field, normals, passing, albedo):
    """crown_sky() of crown_light.gdshaderinc under a sky of one colour, the sun at the side."""
    axes = np.array([[0, 1.0, 0], [0.985, 0.174, 0], [-0.985, 0.174, 0], [0, -1.0, 0]])
    s = field[:, :3] @ axes.T * SKY_K
    seen = np.exp(-(s + np.sqrt(s * s + (field[:, 3:4] * SKY_M) ** 2)) * np.sqrt(1 - 0.9 * albedo))
    front = 0.5 + 0.5 * normals @ np.array([[0, 1.0, 0], [1, 0, 0], [-1, 0, 0], [0, -1, 0]]).T
    behind = 0.45 * passing
    return (seen * (behind + (1 - behind) * front)) @ SKY_SHARE


def bake(trees, model, atlases):
    start, rng = time.time(), np.random.default_rng(5)
    crown = Crown(trees, model, atlases[0])
    passing = PASSING[atlases[0]]
    crown.calibrate(rng)
    span = crown.v.max(0) - crown.v.min(0)
    cell = max((np.prod(span) / MOST_CELLS) ** (1 / 3), SMALLEST_CELL)
    size = np.maximum(np.ceil(span / cell).astype(int), 2)
    low = (crown.v.max(0) + crown.v.min(0) - size * cell) / 2
    index = np.minimum(((crown.points - low) / cell).astype(int), size - 1)
    full = np.zeros(size, bool)
    full[tuple(index.T)] = True
    # A linear filter reads the neighbours: they are marched too. Beyond them a corner of a large
    # far card, where no leaf grows, borrows the light of the nearest leaves.
    near = binary_dilation(full, np.ones((3, 3, 3)))
    cells = np.argwhere(near)
    field = np.zeros((*size, 4))
    middle = low + (cells + 0.5) * cell
    field[near] = np.concatenate([fit_chord(crown.march(part, DIRS)) for part in np.array_split(middle, len(cells) // 2000 + 1)])
    field = field[tuple(distance_transform_edt(~near, return_distances=False, return_indices=True))]
    volume = pack(field)

    # What is conserved: the mean light of the sky on the leaves that can be seen from outside,
    # against the ambient of today with its openness (AO of storybook_leaves).
    some = crown.pick(6000, rng)
    p = read_field(volume, low, cell, crown.points[some])
    level = (abs(DIRS[:, 1]) < 0.35)
    shown = np.exp(-chord(p, DIRS[level])).mean(1)
    openness = np.clip((crown.open[some] - 0.15) / 0.7, 0, 1)
    openness = 0.7 + 0.3 * openness * openness * (3 - 2 * openness)
    paints = {}
    for atlas in atlases:
        picture = np.asarray(Image.open(trees / f"textures/tree_{atlas}_leaves.png").convert("RGBA")) / 255.0
        paints[atlas] = crown.colour_of(picture)
    albedo = float(paints[atlases[0]].max()) * 1.5 * (1 + passing)
    sky = sky_share(p, crown.normals[some], passing, min(albedo, 0.98))
    open_mean = np.average(openness, weights=shown)
    gain = 1.0 / np.average(sky, weights=shown)

    check = crown.points[rng.choice(some, 1200)]
    up = DIRS[:, 1] > 0.1
    lost = np.exp(-chord(read_field(volume, low, cell, check), DIRS[up])) - np.exp(-crown.march(check, DIRS[up]))
    out = trees / "light" / f"{model}.tres"
    out.parent.mkdir(exist_ok=True)
    data = np.transpose(volume, (2, 1, 0, 3)).tobytes()  # x runs first, then y, then z
    lines = [
        '[gd_resource type="Resource" script_class="CrownField" format=4]', "",
        f'[ext_resource type="Script" path="{SCRIPT}" id="1"]', "", "[resource]", 'script = ExtResource("1")',
        "cells = Vector3i(%d, %d, %d)" % tuple(size),
        "low = Vector3(%.4f, %.4f, %.4f)" % tuple(low),
        f"cell = {cell:.5f}", f"sky_gain = {gain:.4f}", f"openness = {open_mean:.4f}",
        "paints = {" + ", ".join('"%s": Vector3(%.4f, %.4f, %.4f)' % (a, *c) for a, c in paints.items()) + "}",
        "passing = {" + ", ".join(f'"{a}": {PASSING[a]}' for a in atlases) + "}",
        f'data = PackedByteArray("{base64.b64encode(data).decode()}")', "",
    ]
    out.write_text("\n".join(lines))
    print(f"{model}: {tuple(size)} cells of {cell:.2f} m, {len(data) / 1024:.0f} KB, depth straight up {crown.across():.1f}, "
          f"light on a leaf rms {np.sqrt((lost ** 2).mean()):.3f} bias {lost.mean():+.3f}, sky gain {gain:.2f}, "
          f"openness {open_mean:.2f}, paint {np.round(paints[atlases[0]], 3)}, {time.time() - start:.0f} s", flush=True)
    return crown, volume, low, cell


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--trees", type=pathlib.Path, default=TREES, help="folder with the GLB files")
    ask.add_argument("models", nargs="*", default=[])
    given = ask.parse_args()
    for name in given.models or MODELS:
        bake(given.trees, name, MODELS[name])
