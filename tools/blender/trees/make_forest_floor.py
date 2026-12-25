"""Builds what lies on the floor of a conifer wood: cut stumps, fallen logs with shelf fungi and
long roots that cross the ground, and the axe that the loggers leave standing. Same conventions and outputs as make_conifer.py, plus a third
surface, "cut" (texture tree_<species>_cut.png: growth rings on the left; fungi above
and steel below on the right).

Usage: python make_forest_floor.py <recipe> <out_dir> [--seed N] [--name NAME] [--bark NAME]
--bark: as in make_tree.py; the relief is cut into stumps, logs and roots of the first level.
Logs and roots lie along +X. A log and an arched root are centred on their middle; a root starts at the origin.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bark_relief  # noqa: E402
from make_conifer import trunk  # noqa: E402
from make_tree import BARKS, UP, Mesh, card, reach_for, side_axes, to_object, tube, unit  # noqa: E402

RECIPES = {
    "stump": {"kind": "stump", "radius": 0.62, "cut": 0.95, "height": 60.0, "roots": (6, 1.5, 0.9), "moss": 1.0},
    "stump_great": {"kind": "stump", "radius": 1.7, "cut": 1.55, "height": 90.0, "roots": (8, 1.3, 0.8),
                    "moss": 1.7, "bark_metres": 1.7},
    "log": {"kind": "log", "length": 13.0, "radius": 0.85, "bark_metres": 1.7, "fungi": 5, "stubs": 5},
    "root": {"kind": "root", "length": 9.0, "radius": 0.36, "bark_metres": 1.0, "forks": 2},
    # Roots with no trunk in sight (concept cedar-deep.jpg): they come out of the ground, arch and dive again.
    "root_arch": {"kind": "arch", "length": 6.4, "radius": 0.23, "rise": 0.50, "bark_metres": 0.8, "strands": 3},
    "axe": {"kind": "axe", "length": 1.45},
    # The cut alders of Stillmere: mossy stumps that sprout again, thinner logs and roots.
    "stump_alder": {"kind": "stump", "radius": 0.46, "cut": 0.80, "height": 60.0, "roots": (6, 1.6, 1.0),
                    "moss": 1.2, "shoots": 5},
    "log_alder": {"kind": "log", "length": 8.0, "radius": 0.40, "bark_metres": 0.9, "fungi": 3, "stubs": 7},
    # Boardwalk of the marsh: worn boards (texture tree_boards_cut.png) and the posts that hold them.
    "board": {"kind": "board", "length": 2.05, "width": 0.265, "thick": 0.07},
    "post": {"kind": "post", "radius": 0.095, "low": -1.9, "high": 0.42},
    "root_alder": {"kind": "root", "length": 5.0, "radius": 0.17, "bark_metres": 0.6, "forks": 3},
}
LODS = [
    {"sides": 2.6, "rings": 1.0, "ring": 18, "step": 1, "fungi": True},
    {"sides": 1.2, "rings": 0.5, "ring": 10, "step": 2, "fungi": True},
    {"sides": 0.8, "rings": 0.34, "ring": 6, "step": 5, "fungi": False},
]


def disc(mesh, ring, middle, facing):
    """A sawn face: the growth rings follow the outline of the trunk."""
    verts, norms, uvs, cols, faces = [middle], [facing], [(0.25, 0.5)], [(0, 1, 1, 1)], []
    count = len(ring) - 1
    for i, p in enumerate(ring):
        a = math.tau * i / count
        verts.append(p)
        norms.append(unit(facing + unit(p - middle) * 0.12))
        uvs.append((0.25 + 0.235 * math.cos(a), 0.5 + 0.47 * math.sin(a)))
        cols.append((0, 1, 1, 1))
    for i in range(count):
        faces.append((0, i + 1, i + 2))
    mesh.add(verts, norms, uvs, cols, faces)


def hollow(bark, cut, ring, facing):
    """A broken end: a rim of splintered wood around a rotten hole, dark inside."""
    middle = ring[:-1].mean(0)
    inner = middle + (ring - middle) * 0.70 - facing * 0.16
    deep = middle + (ring - middle) * 0.34 - facing * 1.1
    count = len(ring)
    turn = np.arange(count) / (count - 1)
    for mesh, near, far, u, open_near, open_far in [
        (cut, ring, inner, (0.30, 0.42), 0.75, 0.40), (bark, inner, deep, (0.0, 0.8), 0.28, 0.0)
    ]:
        verts = [*near, *far]
        norms = [unit(facing + unit(middle - p) * 0.5) for p in verts]
        uvs = [(u[0], v) for v in turn] + [(u[1], v) for v in turn]
        cols = [(0, open_near, 1, 1)] * count + [(0, open_far, 1, 1)] * count
        faces = [(i, i + 1, count + i + 1, count + i) for i in range(count - 1)]
        mesh.add(verts, norms, uvs, cols, faces)
    mesh = bark
    mesh.add([*deep, middle - facing * 1.2], [facing] * (count + 1), [(0.5, 0.5)] * (count + 1),
             [(0, 0.0, 1, 1)] * (count + 1), [(i, i + 1, count) for i in range(count - 1)])


def pipe(mesh, points, radii, sides, metres, share, rough=None, relief=None):
    """A tube with a colour function; `share(point, out)` gives openness and mossy height.
    `relief`: bark of bark_relief.py and the triangles it may spend, for the first level."""
    if relief:
        metres = relief[0].wide
    girth = math.tau * float(np.max(radii))
    tiles = max(1, round(girth / metres))
    if relief:
        # A root thinner than the picture wears it smaller, not squeezed.
        metres = max(girth / tiles, 0.3 * metres)
    verts, norms, uvs, cols, faces, along = [], [], [], [], [], 0.0
    rings = []
    for i, p in enumerate(points):
        d = unit(points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)])
        side = unit(np.cross(UP, d)) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
        top = np.cross(d, side)
        if i:
            along += float(np.linalg.norm(p - points[i - 1]))
        ring = []
        for s in range(sides + 1):
            a = math.tau * s / sides
            out = side * math.cos(a) + top * math.sin(a)
            r = radii[i] * (1 + 0.06 * math.cos(3 * a + i * 0.3) + 0.04 * math.cos(7 * a + i * 0.5))
            q = p + out * r + (d * rough[s] if rough is not None and i == len(points) - 1 else 0.0)
            ring.append(q)
            verts.append(q)
            norms.append(out)
            uvs.append((s / sides * tiles, along / (2 * metres)))
            openness, height = share(q, out)
            cols.append((0.0, openness, height, 1.0))
        rings.append(ring)
    w = sides + 1
    for i in range(len(points) - 1):
        for s in range(sides):
            q = i * w + s
            faces.append((q, q + 1, q + w + 1, q + w))
    start = len(mesh.v)
    mesh.add(verts, norms, uvs, cols, faces)
    if relief and relief[1]:
        bark_relief.roughen(mesh, start, len(points), sides, relief[0], relief[1], 1e3, max(0.012, girth / 220))
    return rings


def relief_of(spec, lod, budget):
    """What `pipe` needs for a bark: its picture at every level, its relief at the first."""
    return (spec["coat"], budget if lod["step"] == 1 else 0) if spec.get("coat") else None


def shelf(mesh, at, out, size, detail):
    """A half moon of orange fungus, domed, that stands out from the bark."""
    side = unit(np.cross(UP, out))
    steps = 8 if detail else 4
    verts, norms, uvs, cols, faces = [], [], [], [], []
    for level, (reach, up, u) in enumerate([(0.0, 0.34, 0.54), (0.62, 0.28, 0.76), (1.0, 0.0, 0.93), (0.1, -0.10, 0.56)]):
        for i in range(steps + 1):
            a = math.pi * i / steps - math.pi / 2
            way = out * math.cos(a) + side * math.sin(a) * 1.15
            verts.append(at + way * reach * size + UP * up * size)
            norms.append(unit(UP * (1.0 if level < 3 else -1.0) + way * reach * 0.8))
            uvs.append((u, 0.75))
            cols.append((0, 1.0 if level < 3 else 0.45, 1, 1))
    for level in range(3):
        for i in range(steps):
            q = level * (steps + 1) + i
            faces.append((q, q + steps + 1, q + steps + 2, q + 1))
    mesh.add(verts, norms, uvs, cols, faces)


def stump(bark, cut, spec, rng, lod):
    top = trunk(bark, spec, rng, lod, lambda z: np.zeros(2), spec.get("coat"))
    middle = top[:-1].mean(0)
    # The saw came from two sides: the face is tilted and a splinter stands on the hinge.
    tilt = np.array([0.10, 0.05])
    ring = top.copy()
    disc(cut, ring, middle + UP * (0.03 + 0.02 * tilt[0]), UP)


def shoots(bark, leaves, spec, lod):
    """New twigs that rise around the cut, each with a few sprays of leaves."""
    rng = np.random.default_rng(spec["shoots"] * 17)
    crown, extent = UP * (spec["cut"] + 0.6), np.array([0.9, 0.9, 0.9])
    look = {"flat": 1.0}
    for i in range(spec["shoots"]):
        angle = i * 2.39996 + rng.uniform(-0.4, 0.4)
        way = np.array([math.cos(angle), math.sin(angle), 0.0])
        start = way * spec["radius"] * 0.95 + UP * spec["cut"] * rng.uniform(0.55, 0.9)
        end = start + way * rng.uniform(0.12, 0.35) + UP * rng.uniform(0.55, 1.15)
        points, radii = reach_for(rng, start, way + UP * 0.5, end, 0.022, 0.006, 0.12, 6)
        tube(bark, {"p": points, "r": radii}, 4 if lod["step"] == 1 else 3, min(lod["step"], 3), 3.0, crown)
        for k in range(12):
            at = points[2 + k * 5 // 12]
            d = unit(way * rng.uniform(0.2, 0.9) + UP * 0.6 + rng.normal(0, 0.45, 3))
            a, b = side_axes(d)
            spin = rng.uniform(0, math.tau)
            spray = {"at": at, "d": d, "s": a * math.cos(spin) + b * math.sin(spin), "size": rng.uniform(0.16, 0.27),
                     "c": points[4], "r": 0.5, "tone": rng.random(), "cell": int(rng.integers(0, 4))}
            if k % lod["step"] == 0:
                card(leaves, spray, crown, extent, 3.0, look, 1.0 + 0.25 * (lod["step"] - 1), lod["step"] == 1)


def log(bark, cut, spec, rng, lod):
    length, radius = spec["length"], spec["radius"]
    count = 15
    x = np.linspace(-length / 2, length / 2, count)[:: lod["step"]]
    if x[-1] < length / 2:
        x = np.append(x, length / 2)
    phase = rng.uniform(0, 6)
    radii = radius * (1.06 - 0.30 * (x / length + 0.5))
    points = np.stack([x, 0.16 * np.sin(x * 0.5 + phase), radii * 0.74 + 0.04 * np.sin(x + phase)], 1)
    sides = lod["ring"]
    rough = np.random.default_rng(3).uniform(-0.1, 0.75, sides + 1)
    rough[-1] = rough[0]

    def share(q, out):
        return 0.55 + 0.45 * min(1.0, max(0.0, out[2] * 0.6 + 0.6)), 0.55 + 0.45 * abs(out[2])

    rings = pipe(bark, points, radii, sides, spec["bark_metres"], share, rough, relief_of(spec, lod, 9000))
    start = np.array(rings[0])
    disc(cut, start[::-1], start[:-1].mean(0), np.array([-1.0, 0, 0]))
    end = np.array(rings[-1])
    hollow(bark, cut, end, np.array([1.0, 0, 0]))
    for _ in range(spec["stubs"]):
        at = rng.uniform(-0.3, 0.42) * length
        a = rng.uniform(-0.2, math.pi + 0.2)
        long = rng.uniform(0.35, 1.5)
        way = unit(np.array([0.45, math.cos(a), math.sin(a)]))
        base = np.array([at, 0, radius * 0.74]) + np.array([0, math.cos(a), math.sin(a)]) * radius * 0.6
        steps = np.linspace(0, 1, 4 if lod["step"] == 1 else 2)[:, None]
        thick = rng.uniform(0.09, 0.16)
        pipe(bark, base + way * long * steps, np.linspace(thick, thick * 0.35, len(steps)), max(4, sides // 3),
             0.6, lambda q, out: (0.9, 1.0), None, relief_of(spec, lod, 0))
    if not lod["fungi"]:
        return
    for _ in range(spec["fungi"]):
        at, flank = rng.uniform(-0.42, 0.36) * length, rng.choice([-1.0, 1.0])
        for k in range(int(rng.integers(3, 7))):
            a = rng.uniform(-0.15, 0.75)
            spot = at + rng.uniform(-0.55, 0.55)
            r = np.interp(spot, points[:, 0], radii) * 0.97
            out = np.array([0, flank * math.cos(a), math.sin(a)])
            middle = np.array([spot, np.interp(spot, points[:, 0], points[:, 1]), np.interp(spot, points[:, 0], points[:, 2])])
            shelf(cut, middle + out * r, unit(np.array([0, flank, 0.12])), rng.uniform(0.16, 0.36), lod["step"] == 1)


def root(bark, _cut, spec, rng, lod):
    length, radius = spec["length"], spec["radius"]

    def share(q, out):
        return 0.45 + 0.55 * max(0.0, min(1.0, out[2] + 0.5)), 0.45

    def run(start, turn, long, thick):
        t = np.linspace(0, 1, 25)[:: lod["step"]]
        t = np.append(t, 1.0) if t[-1] < 1 else t
        phase, waves = rng.uniform(0, 6.28), rng.uniform(1.3, 2.0)
        heading = turn + 0.55 * np.sin(waves * math.pi * t + phase) - 0.55 * math.sin(phase)
        steps = np.gradient(t) * long
        x, y = np.cumsum(np.cos(heading) * steps), np.cumsum(np.sin(heading) * steps)
        r = thick * (1 - t) ** 0.75 + 0.03
        # In and out of the soil, last a dive under it.
        z = r * 0.35 + 0.20 * thick / 0.36 * np.sin(2.3 * math.pi * t + phase * 0.5) * (1 - t) - 0.22 * t ** 4
        z[0] = start[2] if start[2] else z[0] + thick * 0.8
        points = np.stack([start[0] + x - x[0], start[1] + y - y[0], z], 1)
        pipe(bark, points, r, max(5, lod["ring"] // 2), spec["bark_metres"], share, None,
             relief_of(spec, lod, 5000 * long / length))
        return points, r

    points, r = run(np.zeros(3), 0.0, length, radius)
    for k in range(spec["forks"]):
        i = int(len(points) * (0.28 + 0.24 * k))
        way = 1 if k % 2 else -1
        ahead = points[i + 1] - points[i]
        run(points[i], math.atan2(ahead[1], ahead[0]) + way * 0.7, length * (0.42 - 0.08 * k), r[i] * 0.72)


def arch(bark, _cut, spec, rng, lod):
    """A few roots twisted together. Both ends of each lie under the ground, so no cut shows."""
    def share(q, out):
        # Moss on the back of the root, earth on its flanks.
        return 0.40 + 0.60 * max(0.0, min(1.0, out[2] + 0.5)), 0.62 - 0.34 * max(0.0, out[2])

    for k in range(spec["strands"]):
        big = 1.0 - 0.27 * k
        long, thick = spec["length"] * (big if k else 1.0), spec["radius"] * big
        t = np.linspace(0, 1, 29)[:: lod["step"]]
        t = np.append(t, 1.0) if t[-1] < 1 else t
        phase, humps = rng.uniform(0, 6.28), rng.uniform(1.6, 2.5)
        x = (t - 0.5) * long + rng.uniform(-0.5, 0.5) * k
        y = 0.42 * np.sin(1.5 * math.pi * t + phase) * (1 + 0.3 * k) + rng.uniform(-0.6, 0.6) * k
        up = np.clip(np.sin(math.pi * t), 0, 1) ** 0.55
        z = spec["rise"] * big * up * (0.30 + 0.70 * np.abs(np.sin(humps * math.pi * t + phase)))
        z -= (thick + 0.16) * (1 - up) ** 1.2 + thick * 0.35
        r = thick * (0.62 + 0.38 * np.sin(math.pi * t)) * (1 + 0.12 * np.sin(9 * t + phase)) * (1 - 0.35 * t)
        pipe(bark, np.stack([x, y, z], 1), r, max(5, lod["ring"] // 2), spec["bark_metres"], share, None,
             relief_of(spec, lod, 3000 * big))


def axe(bark, cut, spec, _rng, lod):
    """Handle in the ground, head up. The curved handle is a little forward of the head."""
    t = np.linspace(0, 1, 9)[:: min(lod["step"], 4)]
    length = spec["length"]
    points = np.stack([0.05 * np.sin(t * 2.6), np.zeros(len(t)), -0.18 + length * t], 1)
    radii = np.interp(t, [0, 0.12, 0.8, 1], [0.036, 0.026, 0.024, 0.032])
    pipe(bark, points, radii, max(5, lod["ring"] // 2), 0.5, lambda q, out: (0.95, 1.0))
    middle = np.array([points[-1][0], 0, points[-1][2] - 0.09])
    # Outline of a face: from the poll to the edge, above and below; half thickness; steel tone.
    rows = [(-0.085, 0.052, -0.052, 0.034, 0.60), (0.045, 0.056, -0.060, 0.038, 0.70),
            (0.150, 0.082, -0.110, 0.020, 0.80), (0.255, 0.135, -0.205, 0.008, 0.90), (0.285, 0.120, -0.190, 0.0, 0.98)]
    for side in (-1.0, 1.0):
        verts, norms, uvs, cols, faces = [], [], [], [], []
        for x, high, low, thick, u in rows:
            for z in (high, low):
                verts.append(middle + np.array([x, side * thick, z]))
                norms.append(unit(np.array([0.1, side, 0.15 if z > 0 else -0.15])))
                uvs.append((u, 0.25))
                cols.append((0, 1, 1, 1))
        for i in range(len(rows) - 1):
            q = i * 2
            faces.append((q, q + 1, q + 3, q + 2) if side < 0 else (q, q + 2, q + 3, q + 1))
        cut.add(verts, norms, uvs, cols, faces)
    # Upper and lower rims, and the back of the poll.
    for which, way in ((1, UP), (2, -UP)):
        verts, faces = [], []
        for row in rows:
            for side in (-1.0, 1.0):
                verts.append(middle + np.array([row[0], side * row[3], row[which]]))
        for i in range(len(rows) - 1):
            q = i * 2
            faces.append((q, q + 2, q + 3, q + 1) if which == 1 else (q, q + 1, q + 3, q + 2))
        cut.add(verts, [way] * len(verts), [(0.62, 0.25)] * len(verts), [(0, 1, 1, 1)] * len(verts), faces)
    x, high, low, thick, _ = rows[0]
    back = [middle + np.array([x, side * thick, z]) for side, z in ((-1, high), (1, high), (1, low), (-1, low))]
    cut.add(back, [np.array([-1.0, 0, 0])] * 4, [(0.58, 0.25)] * 4, [(0, 1, 1, 1)] * 4, [(0, 1, 2, 3)])


def board(_bark, cut, spec, rng, lod):
    """A board across the path (+X), its top at the origin: ends sawn askew, edges worn, a little
    cupped and twisted."""
    count = {1: 9, 2: 5, 5: 2}[lod["step"]]
    length, wide, thick = spec["length"] * rng.uniform(0.93, 1.06), spec["width"], spec["thick"]
    row = int(rng.integers(0, 4))
    low, high = 1 - (row + 0.985) / 4, 1 - (row + 0.015) / 4
    skew, twist = rng.uniform(-0.05, 0.05, 2), rng.uniform(-0.035, 0.035)
    fray = np.random.default_rng(int(rng.integers(1, 99))).uniform(0.86, 1.0, (9, 2))
    sag = rng.uniform(-0.012, 0.022)
    rows = []
    for i in range(count):
        t = i / (count - 1)
        k = round(t * 8)
        x = (t - 0.5) * length
        worn = 1.0 if 0 < i < count - 1 else 0.93
        ring = []
        # Section: over the top from edge to edge with a rounded shoulder, then under.
        for y, z, v in ((-0.5, -0.35, 0.0), (-0.46, -0.05, 0.06), (0.0, 0.0, 0.5), (0.46, -0.05, 0.94), (0.5, -0.35, 1.0),
                        (0.47, -1.0, 0.9), (-0.47, -1.0, 0.1)):
            edge = fray[k][0 if y < 0 else 1]
            end = x + (skew[0] if t < 0.5 else skew[1]) * y * 2 * (abs(t - 0.5) * 2) ** 6
            ring.append((np.array([end, y * wide * edge * worn, z * thick + sag * (1 - (2 * t - 1) ** 2) + twist * y * (t - 0.5) * 2]), v))
        rows.append((t, ring))
    n = len(rows[0][1])
    for s in range(n):
        verts, norms, uvs, cols, faces = [], [], [], [], []
        for t, ring in rows:
            for p, v in (ring[s], ring[(s + 1) % n]):
                a, b = ring[s][0], ring[(s + 1) % n][0]
                flat = unit(np.array([0.0, -(b - a)[2], (b - a)[1]]))
                verts.append(p)
                norms.append(flat)
                uvs.append((t, low + (high - low) * v))
                cols.append((0, 1.0 if s in (1, 2) else 0.6 if s < 5 else 0.3, 1, 1))
        for i in range(len(rows) - 1):
            q = i * 2
            faces.append((q, q + 2, q + 3, q + 1))
        cut.add(verts, norms, uvs, cols, faces)
    for t, ring, way in ((0.0, rows[0][1], -1.0), (1.0, rows[-1][1], 1.0)):
        verts = [p for p, _ in ring]
        order = tuple(range(n)) if way < 0 else tuple(range(n))[::-1]
        cut.add(verts, [np.array([way, 0, 0])] * n, [(abs(t - 0.02), low + (high - low) * v) for _, v in ring],
                [(0, 0.8, 1, 1)] * n, [order])


def post(bark, cut, spec, rng, lod):
    """A driven stake with a sawn head, its foot deep in the mud."""
    z = np.linspace(spec["low"], spec["high"], 7)[:: min(lod["step"], 3)]
    points = np.stack([0.03 * np.sin(z * 1.9), 0.03 * np.cos(z * 1.5), z], 1)
    radii = spec["radius"] * (1.12 - 0.12 * (z - spec["low"]))
    rings = pipe(bark, points, radii, max(5, lod["ring"] // 2), 0.6, lambda q, out: (0.9, min(1.0, max(0.0, q[2] + 0.6))))
    ring = np.array(rings[-1])
    disc(cut, ring, ring[:-1].mean(0) + UP * 0.012, UP)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe", choices=RECIPES)
    parser.add_argument("out")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--name", default="")
    parser.add_argument("--bark", default="")
    args = parser.parse_args(argv)
    spec, name = RECIPES[args.recipe], args.name or f"tree_{args.recipe}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if args.bark:
        spec = dict(spec, coat=bark_relief.Bark(BARKS, args.bark))
    materials = [bpy.data.materials.new(part) for part in ("bark", "cut") + (("leaves",) if "shoots" in spec else ())]
    report = {"name": name, "recipe": args.recipe, "seed": args.seed, "lods": []}
    for level, lod in enumerate(LODS):
        parts = [Mesh() for _ in materials]
        {"stump": stump, "log": log, "root": root, "arch": arch, "axe": axe, "board": board, "post": post}[spec["kind"]](*parts[:2], spec, np.random.default_rng(args.seed), lod)
        if "shoots" in spec:
            shoots(parts[0], parts[2], spec, lod)
        obj = to_object(f"{name}_LOD{level}", parts, materials)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        path = out / f"{name}_LOD{level}.glb"
        bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB",
                                  export_yup=True, export_tangents=False, export_vertex_color="ACTIVE",
                                  export_materials="EXPORT", export_apply=False)
        report["lods"].append({"bark_tris": sum(len(f) - 2 for f in parts[0].f),
                               "cut_tris": sum(len(f) - 2 for f in parts[1].f), "bytes": path.stat().st_size})
        every = parts[0].v or parts[1].v
        low, high = np.min(every, 0), np.max(every, 0)
        report.setdefault("size_m", [round(float(v), 2) for v in high - low])
    if args.bark:
        report["bark"] = args.bark
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
