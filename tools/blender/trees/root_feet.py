"""Gives a finished tree the roots that hold it and the collars its limbs grow from.

The trunks end in a flare cut by the ground, and the boughs of the conifers come out of the bole
like nails. This step works on the exported .glb of any generator (make_tree.py, make_conifer.py,
flora/*.py), so no tree changes its seed. It adds to the bark of each level:
- roots: from the lobes of the flare each root runs out over the soil, forks and dives into it.
  On a slope the game lays them along the ground (TreeLibrary.rooted);
- collars: a short cone of bark at the base of each limb, with the light of the trunk where they meet.

Usage: python3 root_feet.py <folder of the trees> [model ...]
The step replaces what it added before: running it twice gives the same file. Numpy and scipy only.
"""

import json
import math
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

TYPES = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# Trunks that end over their stilts, and how high the hem turns (m).
STILTS = ("willow_lantern_a", "willow_lantern_b")
HEM = 0.30
# Trunks that fork into limbs as thick as they are: a knot covers the cut ends of the limbs.
FORKED = ("persimmon_a",)
# Many stems from one foot: each has its own roots.
CLUMPS = ("birch_catkin_a",)
# Collars on one tree.
SEEN = 24
UP = np.array([0.0, 1.0, 0.0])
MARK = "root_feet"
# Told in the file, so that running the step twice does not move the same bark twice.
SHAPED = "root_feet_shaped"
# Sides and rings of a root, sides and rings of a collar, by level of detail.
LEVELS = [((8, 11), (8, 5)), ((5, 7), (5, 3)), ((3, 4), None)]
# model: roots, their reach and thickness in radii of the trunk, collars or not.
TREES = {
    "cedar_a": (6, 2.3, 0.40, True),
    "cedar_b": (6, 2.3, 0.40, True),
    "cedar_column_a": (7, 2.6, 0.36, True),
    "cedar_column_b": (7, 2.6, 0.36, True),
    "cedar_wide_a": (6, 2.0, 0.38, True),
    "cedar_wide_b": (6, 2.0, 0.38, True),
    "oak_a": (7, 2.4, 0.36, False),
    "oak_b": (7, 2.4, 0.36, False),
    "oak_bent_a": (7, 2.4, 0.36, False),
    "oak_great_a": (8, 2.0, 0.32, False),
    "oak_small_a": (6, 2.6, 0.40, False),
    "oak_tall_a": (7, 2.4, 0.36, False),
    "oak_tall_b": (7, 2.4, 0.36, False),
    "alder_tall_a": (7, 3.0, 0.44, False),
    "alder_tall_b": (7, 3.0, 0.44, False),
    "willow_pollard_a": (7, 2.2, 0.36, False),
    "willow_lantern_a": (0, 0, 0, True),
    "willow_lantern_b": (0, 0, 0, True),
    "thorn_a": (6, 4.2, 0.62, True),
    "poplar_banner_a": (6, 2.8, 0.40, True),
    "almond_blossom_a": (6, 3.0, 0.42, True),
    "birch_catkin_a": (5, 6.0, 0.80, True),
    "pine_frost_a": (6, 2.8, 0.40, True),
    "linden_lantern_a": (7, 3.6, 0.58, True),
    "persimmon_a": (6, 2.8, 0.40, False),
    "maple_shadow_a": (5, 2.4, 0.34, True),
}


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Glb:
    """The meshes of a .glb as arrays, written back with the same accessors and nodes."""

    def __init__(self, path):
        raw = path.read_bytes()
        size = struct.unpack("<I", raw[12:16])[0]
        self.tree = json.loads(raw[20 : 20 + size])
        data = raw[28 + size :]
        self.arrays = []
        for entry in self.tree["accessors"]:
            view = self.tree["bufferViews"][entry["bufferView"]]
            start = view.get("byteOffset", 0) + entry.get("byteOffset", 0)
            wide = WIDE[entry["type"]]
            kind = np.dtype(TYPES[entry["componentType"]])
            step = view.get("byteStride", wide * kind.itemsize)
            if step != wide * kind.itemsize:
                raise ValueError(f"{path.name}: interleaved data")
            self.arrays.append(np.frombuffer(data, kind, entry["count"] * wide, start).reshape(-1, wide))

    def write(self, path):
        data, views = b"", []
        for entry, array in zip(self.tree["accessors"], self.arrays):
            old = self.tree["bufferViews"][entry["bufferView"]]
            views.append(
                {"buffer": 0, "byteLength": array.nbytes, "byteOffset": len(data)}
                | ({"target": old["target"]} if "target" in old else {})
            )
            entry["bufferView"], entry["count"] = len(views) - 1, len(array)
            entry.pop("byteOffset", None)
            if "min" in entry:
                entry["min"], entry["max"] = array.min(0).tolist(), array.max(0).tolist()
            data += array.tobytes()
            data += b"\0" * (-len(data) % 4)
        self.tree["bufferViews"], self.tree["buffers"] = views, [{"byteLength": len(data)}]
        text = json.dumps(self.tree, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        path.write_bytes(
            struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(data))
            + struct.pack("<I4s", len(text), b"JSON")
            + text
            + struct.pack("<I4s", len(data), b"BIN\0")
            + data
        )


def pieces(points, faces):
    """Which connected piece each vertex belongs to; vertices split by a seam count as one."""
    _, same = np.unique(np.round(points, 4), axis=0, return_inverse=True)
    same = same.reshape(-1)
    ends = same[faces]
    a = np.concatenate([ends[:, 0], ends[:, 1]])
    b = np.concatenate([ends[:, 1], ends[:, 2]])
    count = same.max() + 1
    _, label = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (count, count)), directed=False)
    return label[same]


class Bark:
    """The trunk that roots and collars grow from: its skin, its picture and its colours."""

    def __init__(self, points, normals, uvs, colours, faces):
        self.points, self.normals, self.colours = points, normals, colours
        self.skin = cKDTree(points)
        # A coarse trunk has few rings: its edges, cut in six, tell its shape at any height.
        ends = points[np.concatenate([faces[:, :2], faces[:, 1:], faces[:, ::2]])]
        share = np.linspace(0, 1, 7)[:, None, None]
        self.shape = (ends[:, 0] * (1 - share) + ends[:, 1] * share).reshape(-1, 3)
        edge = points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]]
        turn = uvs[faces[:, 1]] - uvs[faces[:, 0]], uvs[faces[:, 2]] - uvs[faces[:, 0]]
        wide = np.linalg.norm(np.cross(*edge), axis=1)
        flat = np.abs(turn[0][:, 0] * turn[1][:, 1] - turn[0][:, 1] * turn[1][:, 0])
        # The picture is twice as tall as wide on every bark: one density is enough.
        dense = math.sqrt(float(np.median(flat[wide > 1e-7] / wide[wide > 1e-7])))
        self.density = np.array([dense * math.sqrt(2), dense / math.sqrt(2)])
        self.window = (uvs.min(0), uvs.max(0))

    def width(self, height):
        """Middle and radius of the trunk at a height (m)."""
        near = np.abs(self.shape[:, 1] - height)
        ring = self.shape[near <= max(0.12, np.partition(near, 24)[24])]
        middle = (ring.min(0) + ring.max(0)) / 2
        return middle, float(np.median(np.linalg.norm((ring - middle)[:, [0, 2]], axis=1)))

    def girth(self):
        """Radius (m) that the roots are measured on: the trunk, or half of its foot if it is short."""
        _, foot = self.width(0.05)
        return max(self.width(min(1.0, self.points[:, 1].max() * 0.6))[1], foot * 0.5)


class Added:
    """What is added to the bark of one level."""

    def __init__(self):
        self.points, self.normals, self.uvs, self.colours, self.faces, self.count = [], [], [], [], [], 0

    def tube(self, bark, spine, wide, tall, keel, sides, melt, atlas, open_):
        """A tube around `spine`, `wide` and `tall` half widths; `keel` is how far its underside
        goes down. Within `melt` metres of the trunk it takes the light of the trunk."""
        along = unit(np.gradient(spine, axis=0))
        side = unit(np.cross(along, UP) + 1e-6)
        over = np.cross(side, along)
        angle = np.linspace(0, math.tau, sides + 1) - math.pi / 2
        ring_x, ring_y = np.cos(angle), np.sin(angle)
        grid = (
            spine[:, None]
            + side[:, None] * (ring_x[None] * wide[:, None])[..., None]
            + over[:, None] * (ring_y[None] * tall[:, None])[..., None]
        )
        grid[:, :, 1] -= keel[:, None] * np.maximum(-ring_y, 0)[None] ** 0.6
        around = np.gradient(grid, axis=1)
        around[:, 0] = around[:, -1] = (grid[:, 1] - grid[:, -2]) / 2
        normal = unit(np.cross(around, np.gradient(grid, axis=0)))
        out = grid - spine[:, None]
        normal *= np.sign((normal * out).sum(2).mean() or 1.0)
        points, normal = grid.reshape(-1, 3), normal.reshape(-1, 3)
        gap, near = bark.skin.query(points, k=4)
        gap = gap.mean(1)
        close = (1 - np.clip(gap / melt, 0, 1)) ** 1.5
        trunk_light = unit(bark.normals[near].mean(1))
        normal = unit(normal * (1 - close)[:, None] + trunk_light * close[:, None])
        steps = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spine, axis=0), axis=1))])
        girth = np.concatenate(
            [np.zeros((len(spine), 1)), np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2), 1)], 1
        ).mean(0)
        uv = np.stack(np.broadcast_arrays(girth[None] * bark.density[0], steps[:, None] * bark.density[1]), -1)
        uv = uv.reshape(-1, 2)
        colour = bark.colours[near[:, 0]].copy()
        if atlas:
            low, high = bark.window
            span = high - low
            uv = low + span * (0.1 + 0.8 * np.abs((uv / span * 0.5) % 1.0 * 2 - 1))
        else:
            colour[:, 1] = open_ + (colour[:, 1] - open_) * close
            colour[:, 2] = np.clip(points[:, 1] / 1.2, 0, 1)
            colour[:, 3] = 1.0
        w = sides + 1
        q = (np.arange(len(spine) - 1)[:, None] * w + np.arange(sides)[None]).reshape(-1)
        faces = np.concatenate([np.stack([q, q + 1, q + w + 1], 1), np.stack([q, q + w + 1, q + w], 1)])
        corner = points[faces]
        turned = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
        if (turned * normal[faces].mean(1)).sum() < 0:
            faces = faces[:, ::-1]
        self.points.append(points)
        self.normals.append(normal)
        self.uvs.append(uv)
        self.colours.append(colour)
        self.faces.append(faces + self.count)
        self.count += len(points)


class Foot:
    """The flare of the trunk seen from above: how far it runs out and how high it is there."""

    def __init__(self, bark):
        self.middle, _ = bark.width(0.05)
        self.girth = bark.girth()
        low = bark.shape[(bark.shape[:, 1] > -0.05) & (bark.shape[:, 1] < self.girth * 1.1)] - self.middle
        self.angle, self.far = np.arctan2(low[:, 2], low[:, 0]), np.hypot(low[:, 0], low[:, 2])
        self.high = low[:, 1] + self.middle[1]
        self.sole = self.high < 0.22

    def ways(self, count):
        """Directions of the roots: where the flare already runs out, never two too close."""
        chosen, angle = [], self.angle[self.sole]
        for i in np.argsort(-self.far[self.sole]):
            if all(abs(math.remainder(angle[i] - c, math.tau)) > math.tau / count * 0.72 for c in chosen):
                chosen.append(float(angle[i]))
            if len(chosen) == count:
                break
        return chosen

    def near(self, way):
        return np.abs(np.angle(np.exp(1j * (self.angle - way)))) < 0.26

    def edge(self, way):
        return float(np.percentile(self.far[self.near(way) & self.sole], 85))

    def slope(self, way, out):
        """Height of the flare at the distances `out` along a direction, 0 past its edge."""
        near = self.near(way)
        far, high = self.far[near], self.high[near]
        return np.array(
            [max(0.0, float(np.percentile(high[far > d], 80))) if (far > d).sum() > 2 else 0.0 for d in out]
        )


def grow_roots(added, skin, bark, plan, form, atlas, seed):
    count, reach, thick, _ = plan
    if not count:
        return
    sides, rings = form
    rng = np.random.default_rng(seed)
    foot = Foot(bark)
    middle, girth = foot.middle, foot.girth
    for way in foot.ways(count):
        share, phase = rng.uniform(0.72, 1.18), rng.uniform(0, 6)
        edge = foot.edge(way)
        length = girth * reach * share
        fork, bent = rng.uniform(0.42, 0.6), rng.choice([-1, 1]) * rng.uniform(0.35, 0.6)
        for branch in (0, 1):
            if branch and (share < 0.85 or sides < 5):
                continue
            start = edge * 0.62
            out = start + (edge - start + length) * np.linspace(0, 1, rings) ** 1.15
            past = np.clip((out - edge * 0.8) / length, 0, 1.2)
            turn = way + 0.20 * np.sin(phase + past * 4.2) * past * share
            size = girth * thick * share * (1 - 0.72 * np.clip(past, 0, 1) ** 0.8)
            if branch:
                turn = turn + bent * np.clip(past - fork, 0, 1) * 1.4
                size = size * 0.72
            # The back of the root carries on the slope of the flare, lies on the soil and dives.
            back = np.maximum(
                foot.slope(way, out) + girth * 0.05,
                size * 1.05 * np.exp(-past * 1.4) + girth * 0.05 * np.sin(phase * 2 + past * 9) * past,
            )
            dive = np.clip((past - 0.62) / 0.4, 0, 1) ** 1.6
            high = back - size * 0.85 - dive * (size * 1.9 + girth * 0.10)
            size *= np.clip((1.10 - past) / 0.35, 0.12, 1)
            spine = np.stack([middle[0] + np.cos(turn) * out, high, middle[2] + np.sin(turn) * out], 1)
            if branch:
                late = past > fork - 0.12
                spine, size, past = spine[late], size[late], past[late]
                if len(spine) < 3:
                    continue
            keel = 0.08 + 0.12 * past * length
            added.tube(skin, spine, size, size * 0.85, keel, sides, girth * 0.45, atlas, 0.85)


def grow_collars(added, skin, bark, limbs, form, atlas):
    sides, rings = form
    heights = np.linspace(0, bark.points[:, 1].max(), 24)
    done = 0
    axis = np.array([bark.width(h)[0] for h in heights])
    # The lowest are the ones in sight; the others are inside the crown.
    for limb in sorted(limbs, key=lambda b: b[:, 1].min()):
        if done == SEEN:
            break
        middles = np.stack([np.interp(limb[:, 1], heights, axis[:, k]) for k in range(3)], 1)
        from_axis = np.linalg.norm((limb - middles)[:, [0, 2]], axis=1)
        # The foot of a limb is its end opposite to the tip.
        tip = limb[np.argmax(np.linalg.norm(limb - middles, axis=1))]
        base = limb[np.argsort(-np.linalg.norm(limb - tip, axis=1))[:6]]
        foot = base.mean(0)
        reach = float(np.linalg.norm(limb - foot, axis=1).max())
        thick = float(np.linalg.norm(base - foot, axis=1).mean())
        # A twig of another limb, a root or a thorn has no collar on the trunk.
        if from_axis.min() > bark.width(float(foot[1]))[1] * 1.25 or foot[1] < bark.girth() * 1.2:
            continue
        if tip[1] < 0.25:
            continue
        if thick < 0.012 or reach < max(thick * 4, 0.35):
            continue
        away = np.linalg.norm(limb - foot, axis=1)
        # The limb itself tells where it goes and how thin it gets: one middle for each ring of it.
        order = np.argsort(away)
        cuts = np.flatnonzero(np.diff(away[order]) > thick * 0.8) + 1
        rings_of = [g for g in np.split(limb[order], cuts) if len(g) > 3][:5]
        if len(rings_of) < 2:
            continue
        line = np.array([(g.min(0) + g.max(0)) / 2 for g in rings_of])
        line[0] = foot
        girths = [float(np.median(np.linalg.norm(g - m, axis=1))) for g, m in zip(rings_of, line)]
        steps = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        middle, girth = bark.width(float(foot[1]))
        # Starts just under the skin of the trunk, swollen most below, where the wood is pressed.
        inside = max(0.0, girth * 0.92 - float(np.linalg.norm((foot - middle)[[0, 2]])))
        t = np.linspace(0, 1, rings)
        # A thin bough swells a lot where it leaves the bole, a fork as thick as the trunk hardly.
        swell = 1.25 * max(0.08, 1 - thick / girth) ** 1.6
        at = np.minimum(inside + t * thick * 6.0, steps[-1])
        spine = np.stack([np.interp(at, steps, line[:, k]) for k in range(3)], 1)
        spine[:, 1] -= thick * 0.55 * (1 - t) ** 2
        # The far end closes inside the limb, so no sleeve shows; the near one inside the trunk.
        size = np.interp(at, steps, girths) * (0.86 + 0.24 * np.minimum(1, (1 - t) * 5) + swell * (1 - t) ** 2.2)
        # A limb that climbs along the trunk would lift the wide end of its collar off the skin.
        lift = max(abs(float(unit(line[1] - foot)[1])), 0.05)
        off = np.linalg.norm((spine - middle)[:, [0, 2]], axis=1)
        room = np.where(off < girth, (girth * 1.02 - off) / lift, np.inf)
        size = np.minimum(size, np.maximum(room, np.interp(at, steps, girths) * 1.03))
        spine = np.vstack([spine[0] - unit(spine[1] - spine[0]) * size[0] * 0.8, spine])
        size, t = np.concatenate([[size[0] * 0.3], size]), np.concatenate([[0], t])
        added.tube(skin, spine, size, size * 1.12, thick * 0.9 * (1 - t) ** 2, sides, thick * 3.2, atlas, 0.75)
        done += 1


class Level:
    """One level of detail of a tree, with what this step added before taken away."""

    def __init__(self, path):
        self.path, self.file = path, Glb(path)
        mesh = self.file.tree["meshes"][0]
        wood = mesh["primitives"][0]
        self.atlas = len(mesh["primitives"]) == 1
        self.slots = [wood["attributes"][k] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")]
        self.index = wood["indices"]
        data = [self.file.arrays[i] for i in self.slots]
        faces = self.file.arrays[self.index].reshape(-1, 3).astype(np.int64)
        extras = self.file.tree["asset"].setdefault("extras", {})
        if MARK in extras:
            vertices, tris = extras[MARK]
            data, faces = [d[:vertices] for d in data], faces[:tris]
        self.shaped = SHAPED in extras
        extras[MARK] = [len(data[0]), len(faces)]
        self.data, self.faces, self.extras = data, faces, extras
        self.top = float(np.iinfo(data[3].dtype).max) if data[3].dtype.kind == "u" else 1.0
        points = data[0].astype(float)
        label = pieces(points, faces)
        # The trunk is the largest piece that stands on the ground near the origin.
        low = {}
        for k in np.unique(label):
            part = points[label == k]
            if part[:, 1].min() < 0.05 and np.hypot(part[:, 0], part[:, 2]).min() < 1.5:
                low[k] = np.ptp(part, axis=0).prod()
        trunk = max(low, key=low.get)
        self.bark = self.piece(label == trunk)
        self.trunk = np.flatnonzero(label == trunk)
        self.stems = [self.piece(label == k) for k in low if k != trunk and np.ptp(points[label == k][:, 1]) > 1.5]
        self.limb_at = [np.flatnonzero(label == k) for k in np.unique(label) if k != trunk and (label == k).sum() > 8]
        self.limbs = [points[at] for at in self.limb_at]

    def piece(self, mine):
        order = np.cumsum(mine) - 1
        points, normals, uvs, colours = (d[mine].astype(float) for d in self.data)
        return Bark(points, normals, uvs, colours / self.top, order[self.faces[mine[self.faces].all(1)]])

    def tuck_hem(self):
        """The trunk of a tree on stilts ends in a skirt cut over them: its hem turns in and under."""
        at, light = self.data[0][self.trunk].astype(float), self.data[1][self.trunk].astype(float)
        turn = np.arctan2(at[:, 2], at[:, 0])
        low = at[:, 1] < 1.4
        sector = ((turn + math.pi) / math.tau * 28).astype(int) % 28
        hem = np.array([at[(sector == k) & low][:, 1].min(initial=9.0) for k in range(28)])
        near = (1 - np.clip((at[:, 1] - hem[sector]) / HEM, 0, 1)) ** 2
        near[hem[sector] > 1.4] = 0
        at[:, [0, 2]] *= (1 - 0.5 * near)[:, None]
        at[:, 1] -= 0.10 * near
        light = unit(light - UP * near[:, None])
        for slot, new in ((0, at), (1, light)):
            self.data[slot] = self.data[slot].copy()
            self.data[slot][self.trunk] = new
        mine = np.zeros(len(self.data[0]), bool)
        mine[self.trunk] = True
        self.bark = self.piece(mine)

    def draw_in(self):
        """The cut ends of thick limbs came out of the trunk under the fork: they draw back into it."""
        self.data[0] = self.data[0].copy()
        for at, limb in zip(self.limb_at, self.limbs):
            tip = limb[np.argmax(limb[:, 1])]
            away = np.linalg.norm(limb - tip, axis=1)
            if self.bark.skin.query(limb)[0].min() > 0.12 or away.max() < 1.0:
                continue
            for i in np.argsort(-away)[:8]:
                middle, girth = self.bark.width(min(float(limb[i, 1]), self.bark.points[:, 1].max()))
                out = (limb[i] - middle) * [1, 0, 1]
                far = np.linalg.norm(out)
                self.data[0][at[i]] = limb[i] - out * max(0.0, 1 - girth * 0.75 / max(far, 1e-6))

    def add(self, added):
        if not added.count:
            for slot, old in zip(self.slots, self.data):
                self.file.arrays[slot] = old
            self.file.write(self.path)
            return len(self.faces)
        new = [np.concatenate(x) for x in (added.points, added.normals, added.uvs, added.colours)]
        new[3] = np.round(np.clip(new[3], 0, 1) * self.top)
        for slot, old, extra in zip(self.slots, self.data, new):
            self.file.arrays[slot] = np.concatenate([old, extra.astype(old.dtype)])
        count = len(self.data[0])
        faces = np.concatenate([self.faces, np.concatenate(added.faces) + count])
        big = count + added.count > 65535
        self.file.tree["accessors"][self.index]["componentType"] = 5125 if big else 5123
        self.file.arrays[self.index] = faces.reshape(-1, 1).astype("<u4" if big else "<u2")
        self.file.write(self.path)
        return len(faces)


def grow_knot(added, skin, bark, form, atlas):
    """The old wood that closes over a trunk where all its limbs part."""
    sides, rings = form
    top = float(bark.points[:, 1].max())
    end, girth = bark.width(top - 0.08)
    low, _ = bark.width(top - 0.5)
    way = unit(end - low)
    t = np.linspace(0, 1, rings + 2)
    spine = end + way * ((t[:, None] - 0.70) * girth * 3.8)
    size = girth * np.interp(t, [0, 0.25, 0.6, 0.85, 1], [0.86, 1.18, 1.56, 1.1, 0.1])
    added.tube(skin, spine, size, size, np.zeros(len(t)), sides, girth * 0.7, atlas, 0.8)


def dress(folder, model):
    """Every level takes its roots and collars from the closest one, so they never move."""
    levels = [Level(folder / f"tree_{model}_LOD{i}.glb") for i in range(len(LEVELS))]
    plan, first = TREES[model], levels[0]
    for level in levels:
        if model in STILTS and not level.shaped:
            level.extras[SHAPED] = True
            level.tuck_hem()
        if model in FORKED and not level.shaped:
            level.extras[SHAPED] = True
            level.draw_in()
    report = []
    for level, (root_form, collar_form) in zip(levels, LEVELS):
        added = Added()
        thin = (max(3, root_form[0] - 3), max(3, root_form[1] - 3))
        form = thin if model in CLUMPS else root_form
        grow_roots(added, level.bark, first.bark, plan, form, level.atlas, zlib.crc32(model.encode()))
        if model in CLUMPS:
            for i, stem in enumerate(first.stems):
                grow_roots(added, stem, stem, plan, thin, level.atlas, i)
        roots = sum(map(len, added.faces))
        if model in FORKED and collar_form:
            grow_knot(added, level.bark, first.bark, (collar_form[0] + 2, collar_form[1]), level.atlas)
        if plan[3] and collar_form:
            kept = cKDTree(np.concatenate(level.limbs)) if level.limbs else None
            limbs = [b for b in first.limbs if kept and np.median(kept.query(b)[0]) < 0.12]
            grow_collars(added, level.bark, first.bark, limbs, collar_form, level.atlas)
        extra = sum(map(len, added.faces))
        report.append((level.add(added), roots, extra - roots))
    return report


def main():
    folder, wanted = Path(sys.argv[1]), sys.argv[2:] or list(TREES)
    for model in wanted:
        print(model, "tris, roots, collars by level:", *dress(folder, model))


if __name__ == "__main__":
    main()
