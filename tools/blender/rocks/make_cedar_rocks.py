"""Rocks of Cedar Deep, after the plate cedar-deep-1-rocce-terreni: great broken blocks that
cracks have parted, with split planes and hard edges, moss cushions over the
tops; river stones; the bank of red earth that the roots hold.

Usage: python make_cedar_rocks.py <out_dir> <cd_name> [--seed N] [--kind KIND]
KIND: face, scree (vertex data and sizes of make_cliff.py, for storybook_cliff.gdshader), mound,
slabs, split (boulders: they fill the box of boulder_a, _b and _c of make_boulder.py), wet (one flat
river stone), all for storybook_stone.gdshader, which multiplies its paint by the colour, and bank
(masks for red_bank.gdshader).
Seeds in the game: cd_face_a to _d 1, 2, 5 and 4, cd_boulder_a mound 1, _b slabs 2, _c split 1.

Every piece is a solid field on a grid: the hull of the rock is parted in uneven cells, each cell is
cut by a plane of its own, and the cracks go only a hand deep. The surface is then drawn from the
field, thinned to three levels of detail, and each level takes the normals of the full surface.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).parent))
import make_cliff as cliff  # noqa: E402

smooth = cliff.smooth
# Box of the boulder each kind replaces (Blender axes), so that colliders keep their size.
BOXES = {"mound": ((-0.76, -0.74, -0.24), (0.76, 0.73, 0.67)),
         "slabs": ((-0.97, -0.69, -0.14), (0.82, 0.53, 0.41)),
         "split": ((-0.84, -0.65, -0.34), (0.86, 0.68, 0.77))}
TRIANGLES = {"face": (8700, 2600, 640), "scree": (5800, 1700, 420),
             "mound": (6000, 1500, 280), "slabs": (5000, 1300, 260), "split": (6000, 1500, 280),
             "wet": (900, 260, 80), "bank": (6000, 1600, 400)}
# Kinds that keep their split edges.
HARD = ("face", *BOXES)
# Masks of the bank for red_bank.gdshader: earth, root, turf, stone (red and green of the vertices).
BANK_MASKS = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], float)


class Grid:
    """A box of points and the values on them."""

    def __init__(self, low, high, step):
        self.low, self.step = np.array(low, float), step
        self.size = np.ceil((np.array(high) - low) / step).astype(int) + 1
        axes = [low[k] + step * np.arange(self.size[k]) for k in range(3)]
        self.x, self.y, self.z = (a.astype(np.float32) for a in
                                  np.meshgrid(*axes, indexing="ij"))

    def read(self, field, points):
        """Values of `field` at `points`, between the grid points."""
        at = np.clip((points - self.low) / self.step, 0, self.size - 1.001)
        base = at.astype(int)
        part = at - base
        total = 0
        for corner in np.ndindex(2, 2, 2):
            share = np.prod(np.where(corner, part, 1 - part), axis=1)
            total = total + share * field[tuple((base + corner).T)]
        return total


def noise(rng, scale, octaves=3):
    """Smooth 3D noise in about -1..1 with features of `scale` metres and smaller ones in it."""
    turns = [(rng.normal(0, 1, (7, 3)) * 2.2 / (scale * 0.5 ** o), rng.uniform(0, 6.28, 7))
             for o in range(octaves)]

    def at(x, y, z):
        total = 0
        for o, (ways, phases) in enumerate(turns):
            for way, phase in zip(ways, phases):
                total = total + np.sin(x * way[0] + y * way[1] + z * way[2] + phase) * 0.55 ** o / 2.6
        return total
    return at


def smax(a, b, r):
    h = np.clip(0.5 + 0.5 * (a - b) / r, 0, 1)
    return b + (a - b) * h + r * h * (1 - h)


def smin(a, b, r):
    return -smax(-a, -b, r)


def blur(field, cells):
    """A soft average over about `cells` grid points."""
    for _ in range(3):
        for axis in range(3):
            pad = [(0, 0)] * 3
            pad[axis] = (cells + 1, cells)
            run = np.cumsum(np.pad(field, pad, mode="edge"), axis=axis, dtype=np.float64)
            n = field.shape[axis]
            wide = 2 * cells + 1
            field = ((np.take(run, range(wide, wide + n), axis) - np.take(run, range(n), axis))
                     / wide).astype(np.float32)
    return field


def parted(rng, g, hull, seeds, stretch, tilt, worn, crack, deep, jut=None, reach=None):
    """The hull broken in blocks round `seeds`: field, distance to the crack, tone of the block.

    `stretch` widens the cells per axis, `tilt` leans the planes, `worn` rounds the edges, `crack` is
    half its width and `deep` how far it goes in (m); each block stands out or back by `jut` (m).
    `reach` (m, one per seed) makes some blocks greater: they take room from the ones beside them."""
    wander = noise(rng, 0.9 * np.ptp(seeds, axis=0).max() / 3)
    bend = 0.35 * worn * 2
    p = np.stack([g.x + bend * wander(g.x, g.y, g.z), g.y + bend * wander(g.y, g.z, g.x),
                  g.z + bend * wander(g.z, g.x, g.y)], -1) / np.array(stretch, np.float32)
    s = (seeds / np.array(stretch)).astype(np.float32)
    more = np.zeros(len(s), np.float32) if reach is None else (reach ** 2).astype(np.float32)
    first = np.full(g.x.shape, np.inf, np.float32)
    mine = np.zeros(g.x.shape, np.int32)
    for i, seed in enumerate(s):
        away = ((p - seed) ** 2).sum(-1) - more[i]
        near = away < first
        first[near], mine[near] = away[near], i
    wall = np.full(g.x.shape, -np.inf, np.float32)
    for j, seed in enumerate(s):
        away = ((p - seed) ** 2).sum(-1) - more[j]
        apart = np.linalg.norm(s[mine] - seed, axis=-1)
        side = (first - away) / np.maximum(2 * apart, 1e-3)
        side[mine == j] = -np.inf
        wall = np.maximum(wall, side)
    wall = wall * min(stretch)
    # The slope of the hull, where each block has its outer face.
    grad = np.stack(np.gradient(hull, g.step), -1)
    n = np.stack([g.read(grad[..., k], seeds) for k in range(3)], -1)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-6
    behind = g.read(hull, seeds)
    face = seeds - n * behind[:, None]
    ways = n + rng.normal(0, tilt, n.shape)
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    push = rng.uniform(-2.2, 1.0, len(seeds)) * (worn if jut is None else jut / 1.6)
    q = np.stack([g.x, g.y, g.z], -1)
    plane = ((q - face[mine]) * ways[mine]).sum(-1) - push[mine]
    # A second, steeper cut: a broken shoulder.
    ways2 = n + rng.normal(0, 0.75, n.shape)
    ways2 /= np.linalg.norm(ways2, axis=1)[:, None]
    size = np.array([np.sort(np.linalg.norm(seeds - k, axis=1))[1] for k in seeds])
    if reach is not None:  # the great masses keep a whole front and stand out over the rubble
        size = np.maximum(size, 2.6 * reach)
        push = push + (jut or 0) * (1.1 * reach / reach.max() - 0.45)
    shoulder = ((q - face[mine]) * ways2[mine]).sum(-1) - (0.22 * size)[mine]
    body = smax(plane, shoulder, worn)
    body = smax(body, hull - max(worn * 1.5, (jut or 0) * 0.6), worn)
    blocks = smax(body, wall + crack, worn)
    core = np.maximum(hull, body) + deep
    tone = rng.random(len(seeds))[mine]
    return np.minimum(blocks, core).astype(np.float32), -wall, tone.astype(np.float32)


def weathered(rng, g, d, big, fine):
    """Swells, hollows and grain (m) of a stone left in the rain."""
    d = d + big * noise(rng, 0.9 if big > 0.03 else 0.45, 2)(g.x, g.y, g.z)
    pits = np.clip(noise(rng, fine * 14, 2)(g.x, g.y, g.z), -1, 1)
    return (d + fine * pits + fine * 1.4 * smooth(0.55, 0.95, pits)).astype(np.float32)


def veined(rng, g, d, crack, size, deep):
    """Thin cracks that wander over the broken faces, so that no split plane is one smooth sheet:
    new field and distance to the nearest crack (m)."""
    away = np.abs(noise(rng, size, 2)(g.x, g.y, g.z)) * size * 0.24
    d = d + deep * (1 - smooth(0.0, 1.6 * g.step, away))
    return d.astype(np.float32), np.minimum(crack, away + 0.008).astype(np.float32)


def mossed(rng, g, d, thick, low=0.45, high=0.8):
    """Cushions over what looks up: new field and share of moss (0-1)."""
    soft = blur(d, max(1, round(thick / g.step)))
    up = np.gradient(soft, g.step, axis=2)
    ragged = noise(rng, 0.5, 3)(g.x, g.y, g.z)
    where = smooth(low, high, up + 0.35 * ragged)
    tuft = 0.35 * thick * np.clip(noise(rng, thick * 3.2, 2)(g.x, g.y, g.z), -1, 1)
    cushion = soft - (thick * 1.3 + tuft) * where + 0.2 * (1 - where)
    cushion = np.maximum(cushion, d - thick * 1.1)  # never a loose flap
    out = smin(d, cushion.astype(np.float32), thick * 0.35)
    return out, smooth(0.15 * thick, 0.6 * thick, d - out) * where


def surface(g, d):
    """Points and quads of the zero level of the field (naive surface nets)."""
    inside = d < 0
    corners = [inside[i:inside.shape[0] - 1 + i, j:inside.shape[1] - 1 + j,
                      k:inside.shape[2] - 1 + k] for i, j, k in np.ndindex(2, 2, 2)]
    count = sum(c.astype(int) for c in corners)
    cells = np.argwhere((count > 0) & (count < 8))
    total, hits = np.zeros((len(cells), 3)), np.zeros(len(cells))
    edges = [(a, b) for a in np.ndindex(2, 2, 2) for b in np.ndindex(2, 2, 2)
             if a < b and sum(np.abs(np.subtract(a, b))) == 1]
    for a, b in edges:
        va, vb = d[tuple((cells + a).T)], d[tuple((cells + b).T)]
        cut = (va < 0) != (vb < 0)
        t = np.where(cut, va / np.where(cut, va - vb, 1), 0)
        total += cut[:, None] * (np.array(a) + t[:, None] * np.subtract(b, a))
        hits += cut
    points = g.low + (cells + total / hits[:, None]) * g.step
    index = np.full(np.array(d.shape), -1)
    index[tuple(cells.T)] = np.arange(len(cells))
    quads = []
    for axis in range(3):
        u, v = [k for k in range(3) if k != axis]
        ahead = np.eye(3, dtype=int)[axis]
        lo = inside[tuple(slice(0, -1) if k == axis else slice(None) for k in range(3))]
        hi = inside[tuple(slice(1, None) if k == axis else slice(None) for k in range(3))]
        at = np.argwhere(lo != hi)
        at = at[(at[:, u] > 0) & (at[:, v] > 0) & (at[:, u] < d.shape[u] - 1)
                & (at[:, v] < d.shape[v] - 1)]
        eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]
        quad = np.stack([index[tuple((at - s).T)] for s in (eu + ev, ev, 0 * ev, eu)], -1)
        flip = inside[tuple(at.T)] == (axis == 1)
        quad[flip] = quad[flip][:, ::-1]
        quads.append(quad[(quad >= 0).all(1)])
        del ahead
    return points, np.concatenate(quads)


def spread(rng, count, low, high, room, taken=None):
    """`count` seeds in a box, each where there is most room among some tries."""
    seeds = list(taken) if taken is not None else []
    for _ in range(count):
        tries = rng.uniform(low, high, (24, 3))
        if not seeds:
            seeds.append(tries[0])
            continue
        gap = np.linalg.norm((tries[:, None] - np.array(seeds)[None]) / room, axis=-1).min(1)
        seeds.append(tries[gap.argmax()])
    return np.array(seeds)


def lean(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    return points @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T


def face(seed):
    """An outcrop that stands proud of the slope: three great masses at uneven heights that lean one
    way, plain blocks between them, small rubble where the joints have crumbled, two ledges."""
    rng = np.random.default_rng(seed)
    g = Grid((-4.05, -1.2, cliff.FOOT), (4.05, 6.2, 6.6), 0.048)
    broad, middle = noise(rng, 5.0, 1), noise(rng, 1.8, 2)
    front = 0.12 + 0.09 * np.maximum(g.z, 0) + 0.34 * broad(g.x, 0 * g.x, g.z * 0.6)
    front += 0.12 * middle(g.x, 0 * g.x, g.z)
    for i, level in enumerate((rng.uniform(1.8, 2.8), rng.uniform(3.6, 4.6))):  # ledges
        climb = g.z - level - 0.22 * (g.x if i else -g.x)
        front += 0.55 * smooth(-0.05, 0.12, climb)
    front += 1.0 * smooth(0.70, 1.0, np.abs(g.x) / 4.0)
    top = 5.75 + 0.40 * broad(g.x + 9, g.y * 0.5, 0 * g.x)
    top -= 0.7 * smooth(0.55, 1.0, np.abs(g.x) / 4.0)
    hull = smax((front - g.y) * 0.95, (g.z - top) * 0.97, 0.15).astype(np.float32)
    hull = smax(hull, np.abs(g.x) - 3.72, 0.10).astype(np.float32)  # closed at the sides
    dip = rng.choice([-1, 1]) * rng.uniform(0.14, 0.30)
    low, high = np.array([-4.2, 0, -1.2]), np.array([4.2, 0.2, 5.9])
    third = rng.permutation(3)  # the masses stand side by side, never at one height
    masses = np.array([[-2.5 + 2.5 * k + rng.uniform(-0.5, 0.5), 0.1,
                        (0.7, 2.6, 4.3)[third[k]] + rng.uniform(-0.4, 0.4)] for k in range(3)])
    seeds = spread(rng, 6, low, high, np.array([1.25, 1, 1.0]), masses)
    reach = np.concatenate([rng.uniform(1.5, 2.0, 3), rng.uniform(0.2, 0.8, 6)])
    for _ in range(4):  # rubble in the joints beside the masses
        way = rng.uniform(0, 6.28)
        here = masses[rng.integers(3)] + np.array([np.cos(way), 0, np.sin(way)]) * 1.9
        crumbs = here + rng.normal(0, 0.42, (4, 3)) * [1.2, 0, 0.8]
        seeds = np.concatenate([seeds, crumbs])
        reach = np.concatenate([reach, rng.uniform(0.0, 0.3, 4)])
    seeds = lean(seeds - [0, 0, 2.5], dip) + [0, 0, 2.5]
    # Each seed sits a little behind the face of the hull; more blocks lie behind along the top.
    line = np.argmax(hull < 0, axis=1) * g.step + g.low[1]
    ix = np.clip(((seeds[:, 0] - g.low[0]) / g.step).astype(int), 0, g.size[0] - 1)
    iz = np.clip(((seeds[:, 2] - g.low[2]) / g.step).astype(int), 0, g.size[2] - 1)
    seeds[:, 2] = np.minimum(seeds[:, 2], 5.3)
    seeds[:, 1] = np.minimum(line[ix, iz], 2.0) + rng.uniform(0.25, 0.6, len(seeds))
    back = spread(rng, 6, np.array([-3.8, 2.6, 5.0]), np.array([3.8, 6.0, 5.3]), np.ones(3))
    seeds = np.concatenate([seeds, back])
    reach = np.concatenate([reach, rng.uniform(0.2, 0.9, len(back))])
    d, crack, tone = parted(rng, g, hull, seeds, (1.15, 1.4, 1.0), 0.15, 0.012, 0.075, 0.22, 0.34,
                            reach)
    d = np.minimum(d, hull + 0.6)  # no gap goes through the outcrop
    d = weathered(rng, g, d, 0.030, 0.016)
    d, crack = veined(rng, g, d, crack, 1.7, 0.035)
    d, moss = mossed(rng, g, d, 0.17, 0.34, 0.60)
    return g, d, dict(crack=crack, tone=tone, moss=moss)


def scree(seed):
    """Fallen blocks: the big ones near the wall, the crumbs further out (-Y)."""
    rng = np.random.default_rng(seed)
    g = Grid((-2.75, -3.1, -0.45), (2.75, 1.75, 1.35), 0.045)
    d = np.full(g.x.shape, 9.0, np.float32)
    tone = np.zeros_like(d)
    q = np.stack([g.x, g.y, g.z], -1)
    for i in range(30):
        size = 1.45 * (1 - i / 30) ** 1.8 + 0.20
        far = rng.uniform(0, 1) * (1.4 + 1.9 * i / 30)
        half = size * np.array([1, rng.uniform(0.6, 0.95), rng.uniform(0.45, 0.72)]) / 2
        room = 2.6 - half[0]
        at = np.array([rng.uniform(-room, room), 0.9 - far, half[2] * 0.35])
        near = np.where((np.abs(q - at) < size * 0.95).all(-1))
        p = q[near] - at
        ways = np.concatenate([np.eye(3), -np.eye(3)]) + rng.normal(0, 0.16, (6, 3))
        ways = np.concatenate([ways, rng.normal(0, 1, (5, 3))])
        ways /= np.linalg.norm(ways, axis=1)[:, None]
        spin = np.linalg.qr(np.eye(3) + rng.normal(0, 0.30, (3, 3)))[0]
        yaw = rng.uniform(0, 6.28)
        turn = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])
        p = p @ (turn @ spin)
        stone = np.full(len(p), -9.0)
        for k, way in enumerate(ways):
            limit = np.abs(way) @ half * (0.98 if k < 6 else rng.uniform(0.62, 0.85))
            stone = smax(stone, p @ way - limit, 0.05 * size + 0.01)
        nearer = stone < d[near]
        d[near] = np.minimum(d[near], stone)
        tone[near] = np.where(nearer, rng.random(), tone[near])
    d = weathered(rng, g, np.minimum(d, 0.4), 0.02, 0.009)
    crack = smooth(0.0, 0.30, g.z + 0.12) * 0.4
    d, moss = mossed(rng, g, d, 0.05, 0.75, 1.0)
    return g, d, dict(crack=crack, tone=tone, moss=moss)


def dome(rng, g, half, power, at=(0, 0, 0)):
    """A rounded hull in a box of half sides `half` round `at`, squarer as `power` grows."""
    n = noise(rng, 0.9, 2)
    r = (np.abs((g.x - at[0]) / half[0]) ** power + np.abs((g.y - at[1]) / half[1]) ** power
         + np.abs((g.z - at[2]) / half[2]) ** power) ** (1 / power)
    return ((r - 1) * min(half) + 0.12 * min(half) * n(g.x, g.y, g.z)).astype(np.float32)


def hewn(rng, g, half, at=(0, 0, 0), cuts=7, skew=0.16):
    """A stone broken along planes: a skewed box in half sides `half` round `at`, its corners split
    off by `cuts` more planes."""
    ways = np.concatenate([np.eye(3), -np.eye(3)]) + rng.normal(0, skew, (6, 3))
    more = np.sign(rng.normal(0, 1, (cuts, 3))) * rng.uniform(0.25, 1.0, (cuts, 3))
    ways = np.concatenate([ways, more])
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    q = np.stack([g.x - at[0], g.y - at[1], g.z - at[2]], -1)
    d = np.full(g.x.shape, -9.0, np.float32)
    for k, way in enumerate(ways):
        limit = np.abs(way) @ half * (0.97 if k < 6 else rng.uniform(0.60, 0.80))
        d = smax(d, (q @ way.astype(np.float32) - limit).astype(np.float32), 0.012)
    return d


def boulder(seed, kind):
    """The three boulders of the forest: split planes, broken edges, a few deep joints."""
    rng = np.random.default_rng(seed)
    low, high = np.array(BOXES[kind])
    middle, half = (low + high) / 2, (high - low) / 2
    g = Grid(low - middle - 0.2, high - middle + 0.2, 0.0175)
    h = half - 0.02
    if kind == "mound":  # steps of blocks up to the top one
        hull = hewn(rng, g, h * [0.78, 0.82, 1.0], h * [-0.20, 0.16, 0.0], 10, 0.24)
        for size, at in [((0.60, 0.60, 0.72), (0.40, -0.32, -0.26)),
                         ((0.50, 0.52, 0.52), (-0.44, -0.46, -0.46))]:
            hull = np.minimum(hull, hewn(rng, g, h * size, h * at, 10, 0.26))
        count, stretch, tilt = 9, (1.1, 1.1, 1.0), 0.17
    elif kind == "slabs":  # a ledge of flat beds, one set back over the other
        hull = hewn(rng, g, h * [1.0, 1.0, 0.56], h * [0.0, 0.0, -0.44], 5, 0.10)
        hull = np.minimum(hull, hewn(rng, g, h * [0.74, 0.72, 0.56], h * [-0.20, 0.22, 0.42], 5, 0.10))
        count, stretch, tilt = 8, (1.6, 1.6, 0.8), 0.12
    else:  # a rock cloven from top to foot
        hull = hewn(rng, g, h, cuts=9)
        cleft = np.abs(g.x + 0.05 + 0.22 * g.y) - 0.014 - 0.05 * (g.z + 0.42)
        hull = np.maximum(hull, np.minimum(-cleft, g.z + 0.42)).astype(np.float32)
        count, stretch, tilt = 8, (1.0, 1.0, 1.3), 0.18
    out = np.maximum(np.maximum(np.abs(g.x) - half[0], np.abs(g.y) - half[1]), np.abs(g.z) - half[2])
    hull = np.maximum(hull, out).astype(np.float32)  # no plane may leave the box
    seeds = spread(rng, count, -h * 0.75, h * 0.75, np.array(stretch))
    reach = rng.uniform(0.0, 0.30, count) * np.linspace(1, 0.3, count)  # no two blocks alike
    d, crack, tone = parted(rng, g, hull, seeds, stretch, tilt, 0.010, 0.014, 0.05, 0.05, reach)
    d = np.minimum(d, hull + 0.13).astype(np.float32)  # no gap goes through the stone
    d = weathered(rng, g, d, 0.010, 0.012)
    d, crack = veined(rng, g, d, crack, 0.75, 0.020)
    d, crack = veined(rng, g, d, crack, 0.38, 0.010)
    d, moss = mossed(rng, g, d, 0.035, 0.70, 1.0)
    return g, d, dict(crack=crack, tone=tone, moss=moss)


def wet(seed):
    """A flat stone the stream has turned round, one metre long; moss only on the dry crown."""
    rng = np.random.default_rng(seed)
    g = Grid((-0.7, -0.6, -0.36), (0.7, 0.6, 0.36), 0.022)
    hull = dome(rng, g, np.array([0.50, rng.uniform(0.34, 0.42), 0.17]), 2.6)
    d = hull
    for _ in range(7):
        way = rng.normal(0, 1, 3) * [1, 1, 0.5]
        way /= np.linalg.norm(way)
        limit = np.abs(way) @ np.array([0.5, 0.38, 0.17]) * rng.uniform(0.80, 0.98)
        d = smax(d, g.x * way[0] + g.y * way[1] + g.z * way[2] - limit, 0.07)
    d = weathered(rng, g, d, 0.012, 0.005)
    d, moss = mossed(rng, g, d, 0.022, 0.93, 1.15)
    return g, d, dict(crack=np.full_like(d, 1.0), tone=np.full_like(d, rng.random()), moss=moss)


def capsule(g, a, b, ra, rb):
    way = b - a
    t = np.clip(((g.x - a[0]) * way[0] + (g.y - a[1]) * way[1] + (g.z - a[2]) * way[2])
                / (way @ way), 0, 1)
    away = np.sqrt((g.x - a[0] - t * way[0]) ** 2 + (g.y - a[1] - t * way[1]) ** 2
                   + (g.z - a[2] - t * way[2]) ** 2)
    return away - (ra + (rb - ra) * t)


BANK_SLOPE = 0.70


def bank(seed):
    """Red earth cut in steps on a slope of 0.7 that climbs along +Y, held by roots; it comes out
    of the ground by 35 cm at most and dies into it at the sides."""
    rng = np.random.default_rng(seed)
    g = Grid((-2.35, -1.0, -0.5), (2.35, 3.9, 2.35), 0.036)
    lie = 1 / np.sqrt(1 + BANK_SLOPE ** 2)
    broad, middle, gouge = noise(rng, 2.2, 1), noise(rng, 0.7, 2), noise(rng, 0.35, 2)
    over = (g.z - BANK_SLOPE * g.y) * lie  # height over the slope
    along = (g.y + BANK_SLOPE * g.z) * lie  # way up the slope
    zero = 0 * g.x
    # Three risers with their treads, uneven: steep in front, flat behind.
    wander = 0.16 * broad(g.x, zero, zero) + 0.05 * middle(g.x, zero, zero)
    rise = (along - 0.15 + wander) / 0.85
    part = rise - np.floor(rise)
    saw = np.where(part < 0.16, part / 0.16, 1 - (part - 0.16) / 0.84)
    cut = 0.03 + 0.30 * saw * (0.75 + 0.35 * middle(g.x, along * 0.3, zero))
    cut += 0.035 * gouge(g.x * 1.6, along * 0.35, zero)
    fade = (1 - smooth(0.62, 0.98, np.abs(g.x) / 2.3 + 0.10 * middle(zero, along, zero)))
    ends = smooth(-0.15, 0.25, along) * (1 - smooth(2.75, 3.15, along + wander))
    earth = (over - (cut + 0.15) * fade * ends + 0.15).astype(np.float32)
    d = weathered(rng, g, earth, 0.012, 0.007)
    paint = np.zeros(g.x.shape, np.int8)
    # Stones caught in the earth.
    for _ in range(9):
        up, x, size = rng.uniform(0.2, 2.3), rng.uniform(-1.6, 1.6), rng.uniform(0.05, 0.12)
        lift = 0.18
        at = np.array([x, (up - BANK_SLOPE * lift) * lie, (up * BANK_SLOPE + lift) * lie])
        stone = np.sqrt(((g.x - at[0]) / 1.3) ** 2 + (g.y - at[1]) ** 2 + (g.z - at[2]) ** 2) - size
        paint[stone < d] = 3
        d = np.minimum(d, stone)
    # Roots leave the turf at the top, run down over the steps and part in two and in two again.
    hold = blur(d, 3)

    def on_ground(x, up, lift):
        """The point `lift` over the earth at x, `up` metres along the slope."""
        tries = np.linspace(-0.2, 0.6, 81)
        line = np.stack([np.full(81, x), (up - BANK_SLOPE * tries) * lie,
                         (up * BANK_SLOPE + tries) * lie], -1)
        air = np.argmax(g.read(hold, line) > 0)
        return line[air] + (line[1] - line[0]) / 0.01 * lift

    def run(x, up, way, radius, depth):
        nonlocal d
        length = 0.16
        last = on_ground(x, up, radius * 0.5)
        while up > 0.0 and radius > 0.012 and abs(x) < 2.1:
            way = way * 0.93 + rng.normal(0, 0.16)
            x, up = x + np.sin(way) * length, up - np.cos(way) * length
            thinner = radius * 0.945
            here = on_ground(x, up, thinner * 0.45)
            root = capsule(g, last, here, radius, thinner)
            paint[root < np.minimum(d, 0.02)] = 1
            d = smin(d, root.astype(np.float32), 0.018)
            if depth < 3 and rng.random() < 0.20:
                run(x, up, way + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0), thinner * 0.68, depth + 1)
                thinner *= 0.88
            last, radius = here, thinner

    for x in np.linspace(-1.35, 1.35, 3) + rng.uniform(-0.3, 0.3, 3):
        run(x, 2.75, rng.uniform(-0.4, 0.4), rng.uniform(0.10, 0.15), 0)
    # The turf hangs over the edge.
    edge = 2.42 + 0.22 * broad(g.x, zero + 4, zero) + 0.16 * gouge(g.x * 0.6, zero, zero)
    lump = 0.05 * middle(g.x * 1.6, g.y * 1.6, g.z * 1.6) + 0.02 * gouge(g.x * 2, g.y * 2, g.z * 2)
    turf = np.maximum(over - (0.43 * (1 - smooth(2.6, 3.15, along)) * fade - 0.17) - lump,
                      edge - along).astype(np.float32)
    turf = smax(turf, (edge - along).astype(np.float32), 0.10)
    paint[turf < np.minimum(d, 0.03)] = 2
    d = smin(d, turf, 0.03)
    return g, d, dict(paint=paint)


def colours_of(kind, g, d, marks, points, normals, rng):
    """Colour of the vertices of the full surface."""
    soft = blur(d, 3)
    bulge = g.read(soft, points) / g.step  # over 0 on edges, under 0 in hollows
    if kind == "bank":
        near = np.clip(np.round((points - normals * g.step * 0.6 - g.low) / g.step).astype(int), 0,
                       g.size - 1)
        what = marks["paint"][tuple(near.T)]
        shade = np.clip(0.86 + 0.32 * np.clip(bulge, -1.6, 0.8), 0.35, 1.0)
        return np.column_stack([BANK_MASKS[what], shade])
    crack = 1 - smooth(0.0, 0.06 if kind == "face" else 0.03, g.read(marks["crack"], points))
    near = np.clip(np.round((points - g.low) / g.step).astype(int), 0, g.size - 1)
    tone = marks["tone"][tuple(near.T)]
    moss = np.clip(g.read(marks["moss"], points), 0, 1)
    hollow = np.clip(-bulge * 0.9, 0, 1)
    edge = np.clip(bulge * 0.8 - 0.15, 0, 1)
    if kind in ("face", "scree"):
        stain = noise(rng, 1.3, 2)(*points.T) * 0.16 + noise(rng, 0.3, 2)(*points.T) * 0.16
        red = np.clip(0.34 + 0.50 * tone - 0.70 * edge + stain, 0, 1) * (1 - moss) + 0.5 * moss
        green = np.clip(np.maximum(crack * 0.9, hollow), 0, 1) * (1 - 0.7 * moss)
        return np.stack([red, green, tone], -1)
    # Broad stains and small pits of weather, so that no broken face is one flat tone.
    stain = noise(rng, 0.40, 2)(*points.T) * 0.15 + noise(rng, 0.12, 2)(*points.T) * 0.17
    grey = (0.50 + 0.22 * tone + 0.42 * edge + stain) * (1 - 0.68 * np.maximum(crack, hollow * 0.85))
    stone = np.repeat(np.clip(grey, 0.12, 1)[:, None], 3, axis=1)
    green = np.array([0.72, 0.86, 0.40]) * np.clip(0.95 + 0.25 * bulge, 0.5, 1.1)[:, None]
    return np.clip(stone * (1 - moss[:, None]) + green * moss[:, None], 0, 1)


def biggest(points, quads):
    """Only the largest connected piece: no crumb hangs in the air."""
    mark = np.arange(len(points))
    while True:
        low = mark[quads].min(1)
        new = mark.copy()
        for k in range(4):
            np.minimum.at(new, quads[:, k], low)
        new = new[new]
        if (new == mark).all():
            break
        mark = new
    ids, count = np.unique(mark, return_counts=True)
    keep = mark == ids[count.argmax()]
    index = np.cumsum(keep) - 1
    return points[keep], index[quads[keep[quads[:, 0]]]]


def normals_of(points, quads):
    across = np.cross(points[quads[:, 2]] - points[quads[:, 0]], points[quads[:, 3]] - points[quads[:, 1]])
    total = np.zeros_like(points)
    for k in range(4):
        np.add.at(total, quads[:, k], across)
    return total / (np.linalg.norm(total, axis=1)[:, None] + 1e-9)


def relaxed(points, quads, rounds):
    """Takes the steps of the grid and the folds of the thin cracks out, without shrinking (Taubin)."""
    ways = np.concatenate([quads[:, [k, (k + 1) % 4]] for k in range(4)])
    ways = np.concatenate([ways, ways[:, ::-1]])
    count = np.maximum(np.bincount(ways[:, 0], minlength=len(points)), 1)[:, None]
    for _ in range(rounds):
        for pull in (0.55, -0.57):
            middle = np.zeros_like(points)
            np.add.at(middle, ways[:, 0], points[ways[:, 1]])
            points = points + pull * (middle / count - points)
    return points


def level_surface(g, d, level, kind):
    """The surface of a level of detail: the far ones come from a softer field with fewer points,
    where the cracks have closed."""
    if level:
        step = level + 1
        d = (blur(d, level) - 0.35 * level * g.step)[::step, ::step, ::step]
        rare = Grid.__new__(Grid)
        rare.low, rare.step, rare.size = g.low, g.step * step, np.array(d.shape)
        g = rare
    elif kind not in ("mound", "split"):  # rain has closed what is thinner than the grid
        d = blur(d, 1)
    points, quads = surface(g, d)
    if kind == "bank":  # what stays under the ground is not worth its triangles
        over = (points[:, 2] - BANK_SLOPE * points[:, 1]) / np.hypot(1, BANK_SLOPE)
        quads = quads[(over[quads] > -0.09).any(1)]
    if kind != "scree":
        points, quads = biggest(points, quads)
    return relaxed(points, quads, 2 - level if kind in HARD else 3 - level), quads


def thinned(item, wanted):
    """Collapses the mesh of `item` to about `wanted` triangles."""
    mesh = item.data
    for _ in range(4):  # one pass stops early where the cracks fold
        mesh.calc_loop_triangles()
        if len(mesh.loop_triangles) <= wanted * 1.02:
            break
        thin = item.modifiers.new("thin", "DECIMATE")
        thin.ratio = wanted / len(mesh.loop_triangles)
        bpy.ops.object.modifier_apply(modifier=thin.name)
        mesh.validate()
    return mesh


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--kind", choices=tuple(TRIANGLES), default="face")
    args = parser.parse_args(argv)
    kind, out = args.kind, Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    makers = {"face": face, "scree": scree, "wet": wet, "bank": bank}
    g, d, marks = makers[kind](args.seed) if kind in makers else boulder(args.seed, kind)
    box = None
    for level, wanted in enumerate(TRIANGLES[kind]):
        points, quads = level_surface(g, d, level, kind)
        normals = normals_of(points, quads)
        colours = colours_of(kind, g, d, marks, points, normals,
                             np.random.default_rng(args.seed + 77))
        if kind in BOXES:  # exactly the box of the boulder it replaces
            low, high = np.array(BOXES[kind])
            box = box or (points.min(0), np.ptp(points, axis=0))
            points = low + (points - box[0]) / box[1] * (high - low)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        name = f"{args.name}_LOD{level}"
        item = cliff.add_mesh(name, points, quads, colours)
        mesh = thinned(item, wanted)
        bpy.ops.object.shade_smooth()
        # The normals of the full surface: a thin mesh keeps the edges and the swells of the rock.
        tree = KDTree(len(points))
        for i, point in enumerate(points):
            tree.insert(point, i)
        tree.balance()
        own = np.array([v.normal[:] for v in mesh.vertices])
        near = [tree.find(v.co)[1] for v in mesh.vertices]
        blend = normals[near] + (0.9 if kind in HARD else 0.35) * own
        blend /= np.linalg.norm(blend, axis=1)[:, None] + 1e-9
        if kind == "face":  # the shader lays moss on what looks up: so do the cushions, to their hem
            soft = smooth(0.25, 0.65, g.read(marks["moss"], points[near]))[:, None]
            blend = blend * [1, 1, 0.8] + soft * [0, 0, 2.2]
            blend /= np.linalg.norm(blend, axis=1)[:, None] + 1e-9
        mesh.normals_split_custom_set_from_vertices(blend.tolist())
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False)
        mesh.calc_loop_triangles()
        where = np.array([v.co[:] for v in mesh.vertices])
        print(name, len(mesh.loop_triangles), "tris", where.min(0).round(2), where.max(0).round(2))


if __name__ == "__main__":
    main()
