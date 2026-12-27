"""Builds a game tree (trunk, limbs, leaf sprays) with its LODs and exports one GLB per LOD.

Usage: python make_tree.py <recipe> <out_dir> [--seed N] [--name NAME] [--bark NAME]
--bark takes a bark of tools/art/bark (textures/bark/tree_bark_<NAME>_*): its width sets the UVs
of every limb and its relief is cut into the trunk of the first level (bark_relief.py).
Runs with Blender (`blender -b --python make_tree.py -- ...`) or with the `bpy` module.
Afterwards root_feet.py gives the model its roots and the collars of its limbs.

The crown is made of alpha-cut leaf sprays set on rounded clumps, like the masses of leaves of
the concepts. Most sprays lie on their clump like tiles, tips down; small ones stand out of its
edge, dark ones cross its middle and close the holes, others follow the limbs and the twigs, and a
bush has a skirt to the ground. Leaves draw from a random generator of their own: the wood of a
seed never moves. The normals of the leaves point out of the clump and of the crown, so the light
reads the clumps and not the single cards. A model made again keeps the box of its leaves, read
from `leaf_box_m` of its .json: distances, colliders and neighbours rely on it. Vertex colour of the leaves, read by
storybook_leaves.gdshader:
    R = how much the wind moves it, G = openness (0 deep inside the crown, 1 outside),
    B = random value of the spray, for the variation of tone.
Vertex colour of the bark: R = wind, G = openness, B = height on the trunk (moss, dirt).
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bark_relief  # noqa: E402
import limb_joint  # noqa: E402

BARKS = Path(__file__).resolve().parents[3] / "assets/art/3d/environments/trees/textures/bark"
UP = np.array([0.0, 0.0, 1.0])

# crown: half width and half height of the dome (m) and height of its centre. masses: clumps on
# the dome; core: clumps inside it that close the holes. offset: how far the dome leans away.
# sprays: how many in all; card: their size (m); habit: share of each kind (see KINDS);
# grow: how much larger the sprays of the second and third level are.
RECIPES = {
    # Broad oak of the plains: stout trunk, heavy limbs, crown wider than tall.
    "oak": {
        "atlas": "oak", "trunk": 2.2, "radius": 0.46, "crown": (4.1, 2.6, 5.1), "offset": 0.25,
        "limbs": 7, "masses": 25, "core": 3, "floor": -0.46, "gnarl": 0.20,
        "clump": (0.78, 1.25), "flat": 0.66, "sprays": 1005, "card": 0.9, "grow": (1.23, 2.03),
        "habit": "round",
    },
    # Old monumental oak, wide as a square.
    "great": {
        "atlas": "oak", "trunk": 2.5, "radius": 0.80, "crown": (6.0, 3.5, 6.3), "offset": 0.4,
        "limbs": 9, "masses": 40, "core": 3, "floor": -0.44, "gnarl": 0.24,
        "clump": (0.90, 1.50), "flat": 0.62, "sprays": 1480, "card": 0.98, "grow": (1.23, 2.03),
        "habit": "round",
    },
    # Tall oak with a narrower crown, for the woods.
    "tall": {
        "atlas": "oak", "trunk": 2.9, "radius": 0.36, "crown": (2.5, 2.9, 5.7), "offset": 0.2,
        "limbs": 7, "masses": 23, "core": 2, "floor": -0.6, "gnarl": 0.18,
        "clump": (0.68, 1.10), "flat": 0.72, "sprays": 895, "card": 0.84, "grow": (1.23, 2.03),
        "habit": "round",
    },
    # Wind-bent tree with an open crown (concept of the farmstead).
    "bent": {
        "atlas": "oak", "trunk": 2.3, "radius": 0.31, "crown": (3.3, 1.35, 4.5), "offset": 2.1,
        "limbs": 5, "masses": 15, "core": 1, "floor": -0.35, "gnarl": 0.30,
        "clump": (0.72, 1.05), "flat": 0.6, "sprays": 565, "card": 0.83, "grow": (1.27, 2.00),
        "habit": "layered",
    },
    # Young round tree of the courtyards.
    "small": {
        "atlas": "oak", "trunk": 1.25, "radius": 0.13, "crown": (1.35, 1.15, 2.45), "offset": 0.12,
        "limbs": 5, "masses": 12, "core": 3, "floor": -0.55, "gnarl": 0.22,
        "clump": (0.52, 0.72), "flat": 0.85, "sprays": 575, "card": 0.585, "grow": (1.18, 2.08),
        "habit": "layered",
    },
    # Leafy bush about 1.6 m wide, for hedges, roadsides and heath.
    "bush": {
        "atlas": "shrub", "trunk": 0.16, "radius": 0.035, "crown": (0.80, 0.50, 0.46), "offset": 0.06,
        "limbs": 5, "masses": 10, "core": 1, "floor": -0.55, "gnarl": 0.26,
        "clump": (0.28, 0.42), "flat": 0.85, "sprays": 424, "card": 0.297, "grow": (1.29, 1.62),
        "habit": "bush", "sides": 4, "skip": 2,
    },
    # Alder of the marsh (concept 03): a winding trunk on stilt roots, bare limbs, sparse crown.
    "alder": {
        "atlas": "alder", "trunk": 4.0, "radius": 0.27, "crown": (3.3, 1.9, 7.4), "offset": 1.5,
        "limbs": 8, "masses": 24, "core": 0, "floor": -0.75, "gnarl": 0.46,
        "clump": (0.40, 0.78), "flat": 0.55, "sprays": 390, "card": 0.72, "grow": (1.30, 2.02),
        "habit": "airy", "wind": 0.42,
        "stilts": {"count": 10, "height": 1.55, "reach": (1.1, 2.5), "radius": 0.105, "forks": 5},
    },
    # The tall alder of concept 03: a bare winding trunk, the thin crown high over the water.
    "alder_high": {
        "atlas": "alder", "trunk": 7.4, "radius": 0.29, "crown": (3.3, 2.1, 10.9), "offset": 1.3,
        "limbs": 8, "masses": 21, "core": 0, "floor": -0.85, "gnarl": 0.44,
        "clump": (0.38, 0.72), "flat": 0.55, "sprays": 306, "card": 0.72, "grow": (1.30, 2.02),
        "habit": "airy", "wind": 0.62,
        "stilts": {"count": 12, "height": 2.3, "reach": (1.3, 2.9), "radius": 0.12, "forks": 7},
    },
    # Old alder that leans far over the water or the boardwalk.
    "alder_lean": {
        "atlas": "alder", "trunk": 3.7, "radius": 0.33, "crown": (3.7, 1.5, 6.6), "offset": 3.4,
        "limbs": 8, "masses": 23, "core": 0, "floor": -0.8, "gnarl": 0.52,
        "clump": (0.40, 0.78), "flat": 0.5, "sprays": 372, "card": 0.74, "grow": (1.30, 2.02),
        "habit": "airy", "wind": 0.55,
        "stilts": {"count": 11, "height": 1.8, "reach": (1.3, 3.0), "radius": 0.125, "forks": 6},
    },
    # Slender alder of the woods on dry ground, several storeys of small masses.
    "alder_tall": {
        "atlas": "alder", "trunk": 4.6, "radius": 0.25, "crown": (2.3, 3.2, 8.6), "offset": 0.7,
        "limbs": 7, "masses": 25, "core": 1, "floor": -0.8, "gnarl": 0.34,
        "clump": (0.62, 1.05), "flat": 0.62, "sprays": 740, "card": 0.86, "habit": "boughs", "wind": 0.34,
    },
    # Young alder shoots, from the root or around the water.
    "alder_bush": {
        "atlas": "alder", "trunk": 0.35, "radius": 0.05, "crown": (0.95, 0.95, 1.35), "offset": 0.12,
        "limbs": 7, "masses": 13, "core": 0, "floor": -0.8, "gnarl": 0.26,
        "clump": (0.30, 0.48), "flat": 0.8, "sprays": 334, "card": 0.395, "grow": (1.25, 1.62),
        "habit": "shoots", "sides": 5, "skip": 2,
    },
    # Leafless thorny ball of twigs of the dry plain (concept, foreground).
    "dry": {
        "atlas": "oak", "trunk": 0.08, "radius": 0.022, "crown": (0.52, 0.40, 0.34), "offset": 0.03,
        "limbs": 11, "masses": 34, "core": 0, "floor": -0.35, "gnarl": 0.42,
        "clump": (0.16, 0.26), "flat": 0.9, "sprays": 0, "card": 0.1, "habit": "round", "sides": 3, "skip": 2,
        "min_radius": (0.0, 0.004, 0.007),
    },
}

# Share of each kind of spray by habit. tile: on the clump, tips down; tuft: small, out of its
# edge; core: dark, across its middle; bough: along the end of the limb that carries the clump;
# twig: on the twigs that stand out of the leaves; skirt: around the foot, to the ground.
KINDS = ("tile", "tuft", "core", "bough", "twig", "skirt")
HABITS = {
    "round": (0.52, 0.17, 0.11, 0.08, 0.12, 0.0),
    "bush": (0.35, 0.25, 0.16, 0.0, 0.05, 0.19),
    "shoots": (0.48, 0.26, 0.18, 0.0, 0.08, 0.0),
    "layered": (0.30, 0.18, 0.07, 0.33, 0.12, 0.0),
    "airy": (0.26, 0.12, 0.05, 0.40, 0.17, 0.0),
    "boughs": (0.38, 0.14, 0.08, 0.28, 0.12, 0.0),
}
# How much the tiles hang: 1 like thatch, under 0 they stand like the shoots of a bush.
HANG = {"round": 0.30, "layered": 0.05, "bush": -0.35, "shoots": -0.30, "airy": 0.40, "boughs": 0.35}
# From this growth on a level has so few sprays that all of them wear the fullest picture.
FULL_FROM = 1.5
# Where the player looks from: height of the eye, distance from the edge of the crown (m).
EYE = (1.65, 2.5)
# Plants no taller than the player, seen from a step away: their sprays are arched more, so none
# is a line from its side, and none hangs alone under the clumps.
LOW = ("bush", "shoots")
# Half width of a spray at its foot, half way and at its tip: FRAME of tree_textures.py.
FRAME = ((0.0, 0.36), (0.5, 0.49), (1.0, 0.40))

# Share of the sprays kept, size of those kept, sides of the trunk, thinnest branch drawn (m).
LODS = [
    {"keep": 1.0, "grow": 1.0, "sides": 12, "min_radius": 0.0, "skip": 1, "fold": True},
    {"keep": 0.42, "grow": 1.20, "sides": 7, "min_radius": 0.022, "skip": 2, "fold": False},
    {"keep": 0.133, "grow": 1.95, "sides": 5, "min_radius": 0.06, "skip": 3, "fold": False},
]


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def side_axes(direction):
    a = np.cross(direction, UP if abs(direction[2]) < 0.95 else np.array([1.0, 0, 0]))
    a = unit(a)
    return a, np.cross(direction, a)


def reach_for(rng, start, leave, target, r0, r1, gnarl, steps):
    """A limb that leaves `start` along `leave` and bends to `target`, wandering on the way."""
    span = np.linalg.norm(target - start)
    middle = start + unit(leave) * span * 0.52
    t = np.linspace(0, 1, steps + 1)[:, None]
    points = (1 - t) ** 2 * start + 2 * t * (1 - t) * middle + t ** 2 * target
    drift = np.cumsum(rng.normal(0, 1, (steps + 1, 3)), 0)
    drift -= drift[0] + (drift[-1] - drift[0]) * t
    points = points + drift * gnarl * span / steps * 0.75
    radii = r0 + (r1 - r0) * t[:, 0] ** 0.75
    # The collar where a limb leaves its parent.
    radii[0] *= 1.3
    radii[1] *= 1.06
    return points, radii


def skeleton(spec, rng):
    wide, tall, middle = spec["crown"]
    turn = rng.uniform(0, math.tau)
    away = np.array([math.cos(turn), math.sin(turn), 0.0])
    dome = away * spec["offset"] + UP * middle
    fork = away * spec["offset"] * 0.42 + UP * spec["trunk"]
    stilts = spec.get("stilts")
    root = np.array([0, 0, stilts["height"] * 0.62 if stilts else -0.25])
    trunk, radii = reach_for(rng, root, UP + away * spec["offset"] * 0.1, fork, spec["radius"],
                             spec["radius"] * 0.78, spec["gnarl"] * 0.5, 10)
    radii[0] /= 1.3
    radii[1] /= 1.06
    if "wind" in spec:
        # The trunk winds from side to side, in two planes, and ends where it should.
        t = np.linspace(0, 1, len(trunk))
        across, phase = np.cross(UP, away), rng.uniform(0, 6.28)
        swing = np.sin(t * math.pi) ** 0.7 * spec["wind"]
        trunk = (trunk + np.outer(swing * np.sin(t * 7.0 + phase), across)
                 + np.outer(swing * 0.8 * np.sin(t * 5.6 + phase * 2), away))
    branches, clumps = [{"p": trunk, "r": radii, "trunk": True, "aloft": bool(stilts)}], []
    if stilts:
        branches += stilt_roots(stilts, trunk, radii, rng)
    targets = []
    for i in range(spec["masses"]):
        level = 1 - (1 - spec["floor"]) * (i + 0.5) / spec["masses"]
        ring = math.sqrt(max(0.0, 1 - level * level))
        angle = i * 2.39996 + rng.normal(0, 0.16)
        push = rng.uniform(0.80, 1.06)
        d = np.array([math.cos(angle) * ring * wide, math.sin(angle) * ring * wide, level * tall])
        size = rng.uniform(*spec["clump"])
        # The masses stay inside the dome: their own radius is taken off.
        targets.append((dome + d * push * (1 - 0.55 * size / wide), size))
    heading = unit(trunk[-1] - trunk[-2])
    mains = [targets[int((k + 0.5) * len(targets) / spec["limbs"])] for k in range(spec["limbs"])]
    limbs = []
    for k, (target, size) in enumerate(mains):
        start = trunk[-1 - (k % 3 if k > 1 else 0)]
        side = target - start
        side[2] = 0
        leave = heading * 0.75 + unit(side) * (0.8 if k else 0.3)
        r0 = spec["radius"] * rng.uniform(0.42, 0.56)
        points, lr = reach_for(rng, start, leave, target, r0, r0 * 0.24, spec["gnarl"], 10)
        limbs.append((points, lr))
        branches.append({"p": points, "r": lr})
        clumps.append((target, size))
    for target, size in targets:
        if any(target is t for t, _ in mains):
            continue
        best = min(((np.linalg.norm(p[i] - target), k, i) for k, (p, _) in enumerate(limbs)
                    for i in range(3, 8)), key=lambda c: c[0])
        points, lr = limbs[best[1]]
        along = unit(points[best[2] + 1] - points[best[2]])
        sub, sr = reach_for(rng, points[best[2]], along + unit(target - points[best[2]]) * 0.6, target,
                            lr[best[2]] * 0.68, 0.018, spec["gnarl"] * 1.3, 7)
        branches.append({"p": sub, "r": sr})
        clumps.append((target, size))
    # Twigs that carry each mass, seen in the gaps of the crown.
    for branch in list(branches[1:]):
        points, br = branch["p"], branch["r"]
        for _ in range(3):
            at = int(rng.integers(len(points) // 2, len(points) - 1))
            along = unit(points[at + 1] - points[at])
            a, b = side_axes(along)
            spin = rng.uniform(0, math.tau)
            d = along * 0.7 + a * math.cos(spin) + b * math.sin(spin) + UP * 0.2
            span = float(np.mean(spec["clump"])) * rng.uniform(0.7, 1.05)
            twig, tr = reach_for(rng, points[at], along, points[at] + unit(d) * span, br[at] * 0.5, 0.007,
                                 spec["gnarl"] * 1.6, 4)
            branches.append({"p": twig, "r": tr})
    for i in range(spec["core"]):
        angle = i * 2.39996 + turn
        spread = 0.42 * math.sqrt((i + 0.5) / max(1, spec["core"]))
        at = dome + np.array([math.cos(angle) * spread * wide, math.sin(angle) * spread * wide,
                              tall * rng.uniform(-0.05, 0.30)])
        clumps.append((at, spec["clump"][1]))
    return branches, clumps


def stilt_roots(spec, trunk, radii, rng):
    """Roots that leave the foot of the trunk above the water, arch out and dive into the mud;
    some fork half way, as the soil that held them was washed out."""
    out, foot = [], trunk[0]
    for i in range(spec["count"]):
        angle = math.tau * (i + rng.uniform(-0.3, 0.3)) / spec["count"]
        way = np.array([math.cos(angle), math.sin(angle), 0.0])
        reach = rng.uniform(*spec["reach"])
        leave = foot + UP * rng.uniform(0.0, 0.62) * spec["height"] + way * radii[0] * 0.35
        t = np.linspace(0, 1, 9)
        drop = leave[2] + 0.7
        bow = rng.uniform(0.30, 0.55)
        side = np.cross(UP, way) * rng.uniform(-0.35, 0.35) * reach
        far = reach * (bow * t + (1 - bow) * np.sin(t * math.pi / 2))
        points = (leave + np.outer(far, way) + np.outer(np.sin(t * math.pi * rng.uniform(0.8, 1.6)) * 0.5, side)
                  - np.outer(drop * t ** rng.uniform(1.25, 1.9), UP))
        points[1:-1] += rng.normal(0, 0.035, (7, 3))
        thick = spec["radius"] * rng.uniform(0.7, 1.35)
        out.append({"p": points, "r": thick * (1.45 - 1.0 * t ** 0.6), "stilt": True})
    for branch in [out[int(k)] for k in rng.choice(len(out), spec["forks"], replace=False)]:
        points, r = branch["p"], branch["r"]
        at = int(rng.integers(3, 5))
        ahead = unit(points[at + 1] - points[at])
        turn = np.cross(UP, ahead) * rng.choice([-1.0, 1.0]) * rng.uniform(0.7, 1.1)
        end = points[at] + (ahead * np.array([1, 1, 0]) + turn) * points[at][2] * 0.7
        end[2] = -0.7
        fork, fr = reach_for(rng, points[at], ahead + turn * 0.6, end, r[at] * 0.72, r[at] * 0.4, 0.12, 5)
        out.append({"p": fork, "r": fr, "stilt": True})
    return out


class Mesh:
    """`coat`: bark of bark_relief.py worn by the tubes added here; `relief`: cut it into the trunks."""

    def __init__(self, coat=None, relief=False):
        self.coat, self.relief = coat, relief
        self.v, self.n, self.uv, self.c, self.f = [], [], [], [], []

    def add(self, v, n, uv, c, f):
        base = len(self.v)
        self.v += list(v)
        self.n += list(n)
        self.uv += list(uv)
        self.c += list(c)
        self.f += [tuple(i + base for i in face) for face in f]


def rounded(points, radii, times):
    """More rings on the same path: a curve through the points, without the knees between them."""
    t = np.linspace(0, 1, len(points))
    fine = np.linspace(0, 1, (len(points) - 1) * times + 1)
    if times > 2:
        # Close rings only where the limb leaves its parent; further on every second one is enough.
        early = np.searchsorted(fine, 0.3)
        fine = np.r_[fine[:early], fine[early:-1:2], 1.0]
    return CubicSpline(t, points)(fine), PchipInterpolator(t, radii)(fine)


def tube(mesh, branch, sides, skip, height, crown, metres=0.8, times=1, shaped=False, joints=None):
    points, radii = branch["p"], branch["r"]
    if mesh.coat:
        metres, shaped = mesh.coat.wide, True
    if times > 1:
        points, radii = rounded(points, radii, times)
    if skip > 1:
        pick = sorted(set(list(range(0, len(points), skip)) + [len(points) - 1]))
        points, radii = points[pick], radii[pick]
    is_trunk = branch.get("trunk", False)
    if is_trunk:
        # More rings near the ground, where the roots flare.
        t = np.linspace(0, 1, len(points))
        fine = np.concatenate([np.linspace(0, 0.3, 5 if skip == 1 else 3), t[t > 0.3]])
        points = np.stack([np.interp(fine, t, points[:, i]) for i in range(3)], 1)
        radii = np.interp(fine, t, radii)
        # A rounded end closes the trunk between the limbs.
        d = unit(points[-1] - points[-2])
        points = np.vstack([points, points[-1] + d * radii[-1] * 0.45, points[-1] + d * radii[-1] * 0.7])
        radii = np.concatenate([radii, [radii[-1] * 0.72, 0.01]])
    girth = math.tau * float(np.mean(radii))
    tiles = max(1, round(girth / metres))
    # A limb thinner than the picture wears it smaller, not squeezed: young bark is finer.
    tall = 1.6 if metres == 0.8 else 2 * max(girth / tiles, 0.3 * metres)
    d0 = unit(points[1] - points[0])
    a, _ = side_axes(d0)
    rows, v_at = [], 0.0
    verts, norms, uvs, cols, faces = [], [], [], [], []
    phase = float(points[0][0]) * 3.1 + 1.3
    for i, p in enumerate(points):
        d = unit(points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)])
        a = unit(a - d * np.dot(a, d))
        b = np.cross(d, a)
        if i:
            v_at += np.linalg.norm(p - points[i - 1])
        for s in range(sides + 1):
            ang = math.tau * s / sides
            r = radii[i]
            if is_trunk:
                flare = 0.0 if branch.get("aloft") else math.exp(-max(p[2], 0) / 0.30)
                lobes = 0.5 + 0.5 * math.cos(5 * ang + phase + 0.6 * math.sin(2 * ang))
                r *= 1 + flare * (0.35 + 0.85 * lobes ** 2)
                r *= 1 + 0.07 * math.cos(3 * ang + phase * 2 + p[2] * 1.4)
            out = a * math.cos(ang) + b * math.sin(ang)
            verts.append(p + out * r)
            norms.append(unit(out + (d * -0.0)))
            # `twist`: widths of the bark the grain turns per metre, for wood that grew in a spiral.
            uvs.append((s / sides * tiles + branch.get("twist", 0.0) * v_at, v_at / tall))
            sway = min(1.0, max(0.0, p[2] / height)) ** 1.6 * (0.25 if is_trunk else 0.6)
            sway = 0.0 if branch.get("stilt") else sway
            open_ = 1.0 if is_trunk else 0.85 if branch.get("stilt") else 0.55
            cols.append((sway, open_, min(1.0, max(0.0, p[2] / 1.2)), 1.0))
    w = sides + 1
    for i in range(len(points) - 1):
        for s in range(sides):
            q = i * w + s
            faces.append((q, q + 1, q + w + 1, q + w))
    if shaped and is_trunk:
        # The foot flares into roots: a normal that only points outwards would show their sides
        # as an edge seen from the eye, and the ink of the outline would fill them.
        grid = np.array(verts).reshape(len(points), w, 3)
        along = np.gradient(grid, axis=0)
        ring = np.concatenate([grid[:, -2:-1], grid, grid[:, 1:2]], 1)
        true = np.cross(ring[:, 2:] - ring[:, :-2], along)
        true /= np.maximum(np.linalg.norm(true, axis=2, keepdims=True), 1e-9)
        true[-2:] = np.array(norms).reshape(true.shape)[-2:]
        norms = list(true.reshape(-1, 3))
    # The relief of a trunk is cut first: its fine points are the ones that join the limbs.
    relief = is_trunk and mesh.relief and girth > 0.5
    if joints and not relief:
        moved, faced, _ = joints.join(branch, np.array(verts), np.array(norms))
        verts, norms = list(moved), list(faced)
        if not is_trunk and not branch.get("stilt"):
            # A limb leaves the trunk with the shade and the sway of the trunk.
            far = np.clip(joints.distance(moved, 0) / max(radii[0] * 2.5, 0.05), 0, 1)
            cols = [(c[0] * (0.42 + 0.58 * k), 1.0 + (c[1] - 1.0) * k, c[2], c[3]) for c, k in zip(cols, far)]
    start = len(mesh.v)
    mesh.add(verts, norms, uvs, cols, faces)
    if relief:
        bark_relief.roughen(mesh, start, len(points), sides, mesh.coat, round(9000 * min(1.0, girth / 2.5)), 1e3,
                            max(0.012, girth / 180), joints and (lambda p, n: joints.join(branch, p, n)))
    return len(points)


def ball(i, count, turn, low=-0.72):
    """Direction `i` of `count` spread evenly from the top of a ball down to `low`."""
    level = 1 - (1 - low) * (i + 0.5) / count
    ring = math.sqrt(max(0.0, 1 - level * level))
    angle = i * 2.39996 + turn
    return np.array([math.cos(angle) * ring, math.sin(angle) * ring, level])


def facing(grow_dir, out, roll):
    """Side axis of a spray along `grow_dir` whose painted face looks to `out`, turned by `roll`."""
    side = np.cross(out - grow_dir * np.dot(out, grow_dir), grow_dir)
    if np.linalg.norm(side) < 1e-3:
        side = side_axes(grow_dir)[0]
    side = unit(side)
    return side * math.cos(roll) + np.cross(grow_dir, side) * math.sin(roll)


def sprays(spec, branches, clumps, rng):
    """Every leaf spray of the full tree: base, direction, side axis, size, clump, kind and tone."""
    crown = np.mean([c for c, _ in clumps], axis=0)
    out, flat = [], np.array([1, 1, spec["flat"]])
    if not spec["sprays"]:
        return out, crown
    extent = np.array([np.abs(c - crown) + r for c, r in clumps]).max(0)
    share, hang = dict(zip(KINDS, HABITS[spec["habit"]])), HANG[spec["habit"]]
    if spec["habit"] == "layered":
        flat = flat * np.array([1.12, 1.12, 0.72])
    weight = np.array([r for _, r in clumps]) ** 2
    weight /= weight.sum()

    def add(kind, at, grow_dir, side, size, clump, open_=1.0):
        out.append({"at": at, "d": unit(grow_dir), "s": side, "size": size, "c": clump[0], "r": clump[1],
                    "kind": kind, "open": open_, "tone": rng.random(), "cell": int(rng.integers(0, 4))})

    def size_of(scale=1.0):
        return spec["card"] * scale * rng.uniform(0.80, 1.20)

    for index, (centre, radius) in enumerate(clumps):
        clump = (centre, radius)
        # The leaves reach out of the clump by most of a spray.
        reach = radius * 0.42 + spec["card"] * 0.86
        away = (centre - crown) / extent
        limb = min((b for b in branches if not b.get("stilt")), key=lambda b: np.linalg.norm(b["p"][-1] - centre))
        ahead = limb["p"][-1] - limb["p"][-3]
        ahead = unit(unit(ahead) * np.array([1, 1, 0.45]) + away * np.array([0.8, 0.8, 0.1]))
        many = {k: spec["sprays"] * v * weight[index] for k, v in share.items()}
        many = {k: int(v + rng.random()) for k, v in many.items()}
        # Tiles: more where the clump looks out of the crown, none where another clump hides it.
        spots = [ball(i, int(many["tile"] * 1.45) + 1, index) for i in range(int(many["tile"] * 1.45) + 1)]
        spots.sort(key=lambda d: -float(np.dot(d, away)) - 0.35 * d[2] + rng.uniform(0, 0.35))
        for i, d in enumerate(spots[: many["tile"]]):
            d = unit(d + rng.normal(0, 0.10, 3))
            size = size_of()
            down = -UP * hang + rng.normal(0, 0.45, 3) + away * 0.5
            down = unit(down - d * np.dot(down, d))
            grow_dir = unit(down * 0.80 + d * (rng.uniform(0.30, 0.75) + max(0.0, 0.3 - hang) * 0.6))
            at = centre + d * flat * reach * rng.uniform(0.62, 0.80) - grow_dir * size * 0.42
            add("tile", at, grow_dir, facing(grow_dir, d, rng.normal(0, 0.42)), size, clump)
        for i in range(many["tuft"]):
            d = unit(ball(i, many["tuft"], index * 1.7, -0.5) + away * 0.55 + rng.normal(0, 0.15, 3))
            size = size_of(0.74)
            grow_dir = unit(d + rng.normal(0, 0.28, 3) + UP * 0.10)
            at = centre + d * flat * reach * rng.uniform(0.94, 1.02) - grow_dir * size * 0.92
            add("tuft", at, grow_dir, facing(grow_dir, UP, rng.uniform(-1.3, 1.3)), size, clump)
        for i in range(many["core"]):
            look = unit(np.array([math.cos(i * 2.4 + index), math.sin(i * 2.4 + index), rng.uniform(-0.6, 0.3)]))
            size = size_of(1.10)
            grow_dir = unit(np.cross(look, rng.normal(0, 1, 3)))
            # Every second one stands between its clump and the middle of the crown.
            deep = 0.0 if i % 2 or spec["habit"] == "airy" else rng.uniform(0.35, 0.65)
            at = centre + (crown - centre) * deep + look * flat * reach * 0.22 - grow_dir * size * 0.5
            if deep and spec["habit"] in LOW:
                # A bush is seen through its clumps: these stand upright around its wood, low down.
                look = unit(look * np.array([1, 1, 0]) - UP * rng.uniform(-0.15, 0.9))
                grow_dir = unit(UP + np.cross(UP, look) * rng.normal(0, 0.4))
                at = crown + look * extent * rng.uniform(0.28, 0.55) - grow_dir * size * 0.5
            add("core", at, grow_dir, facing(grow_dir, look, 0.0), size, clump, 0.42)
        # A bough: sprays on both sides of the limb, flat and hanging at the ends, over the sticks.
        across = unit(np.cross(UP, ahead))
        for i in range(many["bough"]):
            t = (i + rng.uniform(0.2, 0.8)) / many["bough"]
            hand = 1 if i % 2 else -1
            size = size_of(1.08 - 0.28 * t)
            grow_dir = unit(ahead * (0.35 + 1.0 * t) + across * hand * rng.uniform(0.55, 1.0) * (1.15 - t)
                            + UP * (rng.uniform(-0.15, 0.25) if spec["habit"] == "layered" else rng.uniform(-0.42, 0.22)))
            at = (centre + ahead * (t * 2.0 - 1.25) * reach * 0.62 + UP * rng.normal(0.10, 0.30) * reach * spec["flat"]
                  - grow_dir * size * 0.12)
            add("bough", at, grow_dir, facing(grow_dir, UP, rng.normal(0, 0.62)), size, clump)

    def nearest(p):
        return min(clumps, key=lambda c: np.linalg.norm((p - c[0]) / flat) / c[1])

    # Twigs and ends of limbs, first those that stand out of the clumps; not those of the roots.
    ends, lowest = [], min(float(c[2]) - r * 0.4 for c, r in clumps)
    for b in branches:
        if b.get("stilt") or b.get("trunk"):
            continue
        for back in (1, 2):
            p, q = b["p"][-back], b["p"][-back - 1]
            if p[2] < lowest:
                continue
            clump = nearest(p)
            bare = np.linalg.norm((p - clump[0]) / flat) / (clump[1] * 0.42 + spec["card"] * 0.86)
            ends.append((bare - 0.25 * back + rng.uniform(0, 0.3), p, q, clump))
    ends.sort(key=lambda e: -e[0])
    many = round(spec["sprays"] * share["twig"])
    for i in range(many):
        _, p, q, clump = ends[i % len(ends)]
        size = size_of(0.88)
        grow_dir = unit(unit(p - q) + rng.normal(0, 0.38, 3) - UP * 0.18)
        at = q + (p - q) * rng.uniform(0.2, 0.9) - grow_dir * size * 0.10
        add("twig", at, grow_dir, facing(grow_dir, UP, rng.normal(0, 0.7)), size, clump)
    many = round(spec["sprays"] * share["skirt"])
    low = min(float(c[2]) for c, _ in clumps)
    for i in range(many):
        angle = i * 2.39996 + rng.normal(0, 0.12)
        way = np.array([math.cos(angle), math.sin(angle), 0.0])
        # The edge of the crown on this side, seen from above.
        edge = max(float(np.dot(c - crown, way)) + r for c, r in clumps
                   if np.linalg.norm(np.cross(c - crown, way)[2]) < r + spec["card"] or r == clumps[0][1])
        # Two outer sprays that lie down for each tall one behind them, before the bare foot.
        size = size_of(1.0 if i % 3 else 1.30)
        tilt = rng.uniform(0.55, 1.25) if i % 3 else rng.uniform(1.2, 1.5)
        grow_dir = unit(way * math.cos(tilt) - UP * math.sin(tilt) + np.cross(UP, way) * rng.normal(0, 0.45))
        far = rng.uniform(0.78, 1.0) if i % 3 else rng.uniform(0.45, 0.65)
        tip = crown * np.array([1, 1, 0]) + way * edge * far + UP * rng.uniform(-0.07, 0.05)
        clump = nearest(np.array([tip[0], tip[1], low]))
        side = facing(grow_dir, way * 0.8 + UP * 0.6, rng.normal(0, 0.40))
        add("skirt", tip - grow_dir * size, grow_dir, side, size, clump, 0.80)
    if spec["habit"] == "shoots":
        out = [s for s in out if (s["at"] + s["d"] * s["size"])[2] > lowest and s["at"][2] > lowest]
    for spray in out:
        if spray["kind"] != "core":
            show(spray, crown, extent)
    return evenly([s for s in out if s["kind"] != "core"], [s for s in out if s["kind"] == "core"]), crown


def show(spray, crown, extent):
    """Turns a spray that a player around the tree would see from its side: a card along the line
    of sight is a streak. It rolls on its stem, or lifts a little, no more than it must."""
    middle = spray["at"] + spray["d"] * spray["size"] * 0.5
    out = (middle - crown) * np.array([1, 1, 0])
    angle = math.atan2(out[1], out[0])
    away = max(extent[0], extent[1]) + EYE[1]
    eyes = [np.array([crown[0] + math.cos(angle + a) * away, crown[1] + math.sin(angle + a) * away, EYE[0]])
            for a in (-1.25, -0.6, 0.0, 0.6, 1.25)]
    views = np.array([unit(eye - middle) for eye in eyes])
    d, s = spray["d"], spray["s"]
    up = np.cross(d, s)
    best = (-9.0, d, s)
    for lift in (0.0, 0.45, -0.45):
        along = unit(d + up * lift)
        over = np.cross(along, s)
        for roll in np.radians([0, 20, -20, 40, -40, 60, -60, 80, -80]):
            side = s * math.cos(roll) + over * math.sin(roll)
            seen = np.abs(views @ np.cross(along, side))
            score = float(np.clip((seen - 0.10) / 0.45, 0, 1) @ [0.16, 0.21, 0.26, 0.21, 0.16])
            score -= 0.22 * abs(roll) / 1.4 + 0.12 * abs(lift)
            if score > best[0] + 1e-6:
                best = (score, along, side)
    spray["at"] = middle - best[1] * spray["size"] * 0.5
    spray["d"], spray["s"] = best[1], best[2]


def evenly(*groups):
    """The sprays in such an order that the first ones, however many, are spread over the whole
    crown: each is the farthest from those before it. The levels that keep fewer thin it evenly."""
    ranked = []
    for group in groups:
        if not group:
            continue
        middle = np.array([s["at"] + s["d"] * s["size"] * 0.5 for s in group])
        gap, own = np.full(len(group), np.inf), 0
        for rank in range(len(group)):
            ranked.append(((rank + 0.5) / len(group), len(ranked), group[own]))
            gap = np.minimum(gap, np.linalg.norm(middle - middle[own], axis=1))
            gap[own] = -1.0
            own = int(np.argmax(gap))
    return [s for _, _, s in sorted(ranked, key=lambda r: r[:2])]


def alike(chosen, few, grow_by):
    """The `few` sprays that, `grow_by` times larger, show the outline of all the `chosen` best:
    one at a time, the one that brings the shape seen from the sides nearest to the whole crown.
    They all get the same size, or the largest would be taken and cost more pixels."""
    alone = math.sqrt(np.mean([s["size"] ** 2 for s in chosen]))
    chosen = [dict(s, size=alone, at=s["at"] + s["d"] * (s["size"] - alone) * 0.5) for s in chosen]
    middle = np.array([s["at"] + s["d"] * s["size"] * 0.5 for s in chosen])
    along = np.array([s["d"] * s["size"] * 0.5 for s in chosen])
    aside = np.array([s["s"] * s["size"] * 0.5 for s in chosen])
    low, high = (middle - 0.5 * np.ptp(along)).min(0), (middle + 0.5 * np.ptp(along)).max(0)
    centre, wide = (low + high) / 2, float(np.linalg.norm(high - low)) / 2
    ticks = (np.arange(36) + 0.5) / 18 - 1
    gx, gy = (g.ravel() * wide for g in np.meshgrid(ticks, ticks))

    def seen(grown):
        shapes = []
        for turn in np.radians([0, 36, 72, 108, 144]):
            right = np.array([math.cos(turn), math.sin(turn), 0.0])
            ahead = np.array([-math.sin(turn), math.cos(turn), -0.2]) / math.hypot(1, 0.2)
            above = np.cross(right, ahead)
            c, a, b = ((m @ right, m @ above) for m in (middle - centre, along * grown, aside * grown))
            det = a[0] * b[1] - a[1] * b[0]
            det = np.where(np.abs(det) < 1e-5, 1e-5, det)[:, None]
            x, y = gx[None] - c[0][:, None], gy[None] - c[1][:, None]
            u = (x * b[1][:, None] - y * b[0][:, None]) / det
            v = (y * a[0][:, None] - x * a[1][:, None]) / det
            shapes.append(((u * u + v * v) < 1.0) * np.float32(0.75))
        return np.concatenate(shapes, 1)

    goal = 1 - np.exp(np.log1p(-seen(1.0)).sum(0))
    one = seen(grow_by)
    now, taken, free = np.zeros(goal.shape, np.float32), [], np.ones(len(chosen), bool)
    for _ in range(few):
        left = 1 - now
        # How much nearer to the goal (least squares) each spray would bring the picture.
        gain = one @ (left * (2 * (goal - now) - 0.75 * left))
        own = int(np.argmax(np.where(free, gain, -np.inf)))
        free[own] = False
        taken.append(chosen[own])
        now = now + one[own] * left
    return taken


def card(mesh, spray, crown, extent, height, spec, grow_by, fold, shift=None):
    size = spray["size"] * grow_by
    d, s = spray["d"], spray["s"]
    up = np.cross(d, s)
    # A larger spray grows around its middle, so the outline of the crown stays.
    held = 0.68 if spray.get("kind") in ("tuft", "twig", "skirt") else 0.5
    at = spray["at"] - d * spray["size"] * held * (grow_by - 1)
    if shift:
        at = shift(at + d * size * 0.5) - d * size * 0.5
    # The farthest level wears only the fullest picture, half of the times mirrored.
    cell, mirror = (0, 1 - 2 * (spray["cell"] % 2)) if grow_by > FULL_FROM else (spray["cell"], 1)
    cx, cy = cell % 2 * 0.5, cell // 2 * 0.5
    # A spray hangs at the tip, follows its clump and is arched across.
    bend = (up * 0.13 + UP * 0.10) * size
    rows = FRAME if fold else ((0.0, 0.5), (1.0, 0.5))
    arch = 0.20 if spec.get("habit") in LOW else 0.14
    cols = [(-1, 0.0), (0, arch), (1, 0.0)] if fold else [(-1, 0.0), (1, 0.0)]
    verts, norms, uvs, colours, faces = [], [], [], [], []
    for t, half in rows:
        for x, lift in cols:
            x = x * half
            # The one square of a far level is bent on its diagonal: seen from its side it is no line.
            lift = lift if fold else 0.13 * (1 if x * (t - 0.5) > 0 else -1) * (1 - 2 * (spray["cell"] % 2))
            p = at + d * size * t + s * size * x + up * size * lift - bend * (t * t - 0.3 * t)
            clump_n = unit((p - spray["c"]) / np.array([1, 1, spec["flat"]]))
            crown_n = unit((p - crown) / extent)
            n = unit(clump_n * 0.62 + crown_n * 0.5 + UP * 0.22)
            reach = np.linalg.norm((p - crown) / extent)
            inside = np.linalg.norm((p - spray["c"]) / np.array([1, 1, spec["flat"]])) / spray["r"]
            openness = np.clip(0.18 + 0.44 * min(1.25, inside) + 0.42 * (reach - 0.55), 0, 1)
            openness *= (0.80 + 0.20 * np.clip(clump_n[2] * 0.8 + 0.6, 0, 1)) * spray.get("open", 1.0)
            verts.append(p)
            norms.append(n)
            uvs.append((cx + (x * mirror + 0.5) * 0.5, 1 - (cy + 0.5) + t * 0.5))
            sway = min(1.0, max(0.0, p[2] / height)) ** 1.4 * (0.6 + 0.4 * t)
            colours.append((sway, float(openness), spray["tone"], 1.0))
    w = len(cols)
    for i in range(len(rows) - 1):
        for j in range(w - 1):
            q = i * w + j
            faces.append((q, q + 1, q + w + 1, q + w))
    mesh.add(verts, norms, uvs, colours, faces)


def foliage_in(box, chosen, crown, *form):
    """The sprays as one mesh whose bounds are `box` (low, high; None: as they come). The feet of
    the sprays move away from the middle of the crown or towards it, each side on its own."""
    scale = np.ones((2, 3))

    def shift(at):
        away = at - crown
        return crown + away * np.where(away < 0, scale[0], scale[1])

    for _ in range(7):
        mesh = Mesh()
        for spray in chosen:
            card(mesh, spray, crown, *form, shift)
        if box is None or not chosen:
            break
        points = np.array(mesh.v)
        now = np.array([points.min(0), points.max(0)])
        if np.abs(now - box).max() < 0.004 * np.ptp(box):
            break
        scale = np.clip(scale + (np.abs(box - crown) - np.abs(now - crown)) / np.maximum(np.abs(now - crown), 0.1) * 1.1,
                        0.3, 1.35)
    return mesh


def to_object(name, parts, materials):
    data = bpy.data.meshes.new(name)
    verts, faces, norms, uvs, cols, slots = [], [], [], [], [], []
    for slot, part in enumerate(parts):
        base = len(verts)
        verts += [tuple(float(x) for x in v) for v in part.v]
        faces += [tuple(i + base for i in f) for f in part.f]
        slots += [slot] * len(part.f)
        norms += part.n
        uvs += part.uv
        cols += part.c
    data.from_pydata(verts, [], faces)
    for material in materials:
        data.materials.append(material)
    data.polygons.foreach_set("material_index", slots)
    data.polygons.foreach_set("use_smooth", [True] * len(faces))
    loops = np.empty(len(data.loops), int)
    data.loops.foreach_get("vertex_index", loops)
    layer = data.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array(uvs, np.float32)[loops].ravel())
    colour = data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    # The bytes must reach the engine unchanged: glTF stores vertex colour as linear.
    colour.data.foreach_set("color", np.array(cols, np.float32)[loops].ravel())
    data.normals_split_custom_set_from_vertices([tuple(float(x) for x in n) for n in norms])
    data.update()
    data.color_attributes.active_color = colour
    data.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe")
    parser.add_argument("out")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--name", default="")
    parser.add_argument("--bark", default="")
    args = parser.parse_args(argv)
    spec = RECIPES[args.recipe]
    name = args.name or f"tree_{args.recipe}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    branches, clumps = skeleton(spec, rng)
    leaves, crown = sprays(spec, branches, clumps, np.random.default_rng((args.seed, 77)))
    spec = dict(spec, height=round(max(float(c[2]) + r * spec["flat"] for c, r in clumps) + 0.3, 2))
    reach = np.array([np.abs(c - crown) + r for c, r in clumps]).max(0)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coat = bark_relief.Bark(BARKS, args.bark) if args.bark else None
    joints = limb_joint.Joints(branches, spec["radius"]) if coat else None
    materials = [bpy.data.materials.new("bark"), bpy.data.materials.new("leaves")]
    report = {"name": name, "recipe": args.recipe, "seed": args.seed, "lods": []}
    past = out / f"{name}.json"
    box = json.loads(past.read_text()).get("leaf_box_m") if past.exists() else None
    box = np.array(box) if box else None
    for level, lod in enumerate(LODS):
        bark = Mesh()
        for branch in branches:
            if branch["r"][0] < spec.get("min_radius", [l["min_radius"] for l in LODS])[level]:
                continue
            thick = branch["r"][0]
            sides = lod["sides"] if branch.get("trunk") else max(3, round(lod["sides"] * min(1, 0.35 + thick * 2.2)))
            if branch.get("trunk") and level == 0:
                sides = 20
            sides = min(sides, spec.get("sides", sides))
            # With a coat the limbs wide enough to show a knee from near are bent smoothly.
            times = 1
            if coat and level == 0 and not branch.get("trunk"):
                times = 3 if branch.get("stilt") else 4 if thick > 0.12 else 2 if thick > 0.06 else 1
                sides = max(sides, 14) if thick > 0.12 and "sides" not in spec else sides
            start = len(bark.v)
            rings = tube(bark, branch, sides, max(lod["skip"], spec.get("skip", 1)), spec["height"], crown,
                         coat.wide if coat else 0.8, times, bool(coat), None if level == 0 and branch.get("trunk") else joints)
            # A bush has no trunk wide enough to show a relief; a thin trunk needs fewer triangles.
            if coat and level == 0 and branch.get("trunk") and spec["radius"] > 0.08:
                bark_relief.roughen(bark, start, rings, sides, coat, round(9000 * min(1.0, spec["radius"] / 0.4)),
                                    spec["trunk"] * 1.2, max(0.012, spec["radius"] * 0.035),
                                    lambda p, n, b=branch: joints.join(b, p, n))
        grow = (1.0, *spec["grow"])[level] if "grow" in spec else lod["grow"]
        few = int(len(leaves) * lod["keep"])
        # The game widens the sprays of a level with less surface than the first (GradualLevels.cover):
        # a thin crown would close up, so its second level is chosen by its outline too.
        wider = min(1.15, max(1.0, 1 / max(lod["keep"] * grow * grow * 1.15, 0.01)))
        matched = leaves and (level == 2 or level == 1 and spec["habit"] in ("airy", "layered", *LOW))
        chosen = alike(leaves, few, grow * wider) if matched else leaves[:few]
        # The corners of a card are empty: larger ones reach a little out, or the crown would shrink.
        roomy = box
        if box is not None and (level == 2 and spec["habit"] not in ("airy", "layered")
                                or level == 1 and spec["habit"] in LOW):
            out_by = 0.09 * spec["card"] * (grow - 1)
            if spec["habit"] in LOW:
                out_by = (0.010, 0.019)[level - 1] * np.ptp(box, axis=0)
            roomy = box + np.array([[-1.0], [1.0]]) * out_by
        foliage = foliage_in(roomy, chosen, crown, reach, spec["height"], spec, grow, lod["fold"])
        if box is None and leaves:
            box = np.array([np.min(foliage.v, 0), np.max(foliage.v, 0)])
        obj = to_object(f"{name}_LOD{level}", [bark, foliage], materials)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        path = out / f"{name}_LOD{level}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB",
                                  export_yup=True, export_tangents=False, export_vertex_color="ACTIVE",
                                  export_materials="EXPORT", export_apply=False)
        tris = sum(len(f) - 2 for f in bark.f), sum(len(f) - 2 for f in foliage.f)
        report["lods"].append({"bark_tris": tris[0], "leaf_tris": tris[1], "bytes": path.stat().st_size})
    report["size_m"] = [round(float(x), 2) for x in (reach[0] * 2, reach[1] * 2, spec["height"])]
    report["trunk_radius_m"] = spec["radius"]
    if box is not None:
        report["leaf_box_m"] = [[round(float(x), 3) for x in side] for side in box]
    if coat:
        report["bark"] = coat.name
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
