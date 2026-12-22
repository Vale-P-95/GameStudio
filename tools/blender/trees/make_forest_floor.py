"""Builds what lies on the floor of a conifer wood: cut stumps, fallen logs with shelf fungi and
long roots that cross the ground, and the axe that the loggers leave standing. Same conventions and outputs as make_conifer.py, plus a third
surface, "cut" (texture tree_<species>_cut.png: growth rings on the left; fungi above
and steel below on the right).

Usage: python make_forest_floor.py <recipe> <out_dir> [--seed N] [--name NAME]
Logs and roots lie along +X. A log is centred on its middle; a root starts at the origin.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_conifer import trunk  # noqa: E402
from make_tree import UP, Mesh, to_object, unit  # noqa: E402

RECIPES = {
    "stump": {"kind": "stump", "radius": 0.62, "cut": 0.95, "height": 60.0, "roots": (6, 1.5, 0.9), "moss": 1.0},
    "stump_great": {"kind": "stump", "radius": 1.7, "cut": 1.55, "height": 90.0, "roots": (8, 1.3, 0.8),
                    "moss": 1.7, "bark_metres": 1.7},
    "log": {"kind": "log", "length": 13.0, "radius": 0.85, "bark_metres": 1.7, "fungi": 5, "stubs": 5},
    "root": {"kind": "root", "length": 9.0, "radius": 0.36, "bark_metres": 1.0, "forks": 2},
    "axe": {"kind": "axe", "length": 1.45},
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


def pipe(mesh, points, radii, sides, metres, share, rough=None):
    """A tube with a colour function; `share(point, out)` gives openness and mossy height."""
    tiles = max(1, round(math.tau * float(np.max(radii)) / metres))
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
    mesh.add(verts, norms, uvs, cols, faces)
    return rings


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
    top = trunk(bark, spec, rng, lod, lambda z: np.zeros(2))
    middle = top[:-1].mean(0)
    # The saw came from two sides: the face is tilted and a splinter stands on the hinge.
    tilt = np.array([0.10, 0.05])
    ring = top.copy()
    disc(cut, ring, middle + UP * (0.03 + 0.02 * tilt[0]), UP)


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

    rings = pipe(bark, points, radii, sides, spec["bark_metres"], share, rough)
    start = np.array(rings[0])
    disc(cut, start[::-1], start[:-1].mean(0), np.array([-1.0, 0, 0]))
    end = np.array(rings[-1])
    disc(cut, end, end[:-1].mean(0) - np.array([0.7, 0, 0]), np.array([1.0, 0, 0]))
    for _ in range(spec["stubs"]):
        at = rng.uniform(-0.3, 0.42) * length
        a = rng.uniform(-0.2, math.pi + 0.2)
        long = rng.uniform(0.35, 1.5)
        way = unit(np.array([0.45, math.cos(a), math.sin(a)]))
        base = np.array([at, 0, radius * 0.74]) + np.array([0, math.cos(a), math.sin(a)]) * radius * 0.6
        steps = np.linspace(0, 1, 4 if lod["step"] == 1 else 2)[:, None]
        thick = rng.uniform(0.09, 0.16)
        pipe(bark, base + way * long * steps, np.linspace(thick, thick * 0.35, len(steps)), max(4, sides // 3),
             0.6, lambda q, out: (0.9, 1.0))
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
        pipe(bark, points, r, max(5, lod["ring"] // 2), spec["bark_metres"], share)
        return points, r

    points, r = run(np.zeros(3), 0.0, length, radius)
    for k in range(spec["forks"]):
        i = int(len(points) * (0.28 + 0.24 * k))
        way = 1 if k % 2 else -1
        ahead = points[i + 1] - points[i]
        run(points[i], math.atan2(ahead[1], ahead[0]) + way * 0.7, length * (0.42 - 0.08 * k), r[i] * 0.72)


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


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe", choices=RECIPES)
    parser.add_argument("out")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--name", default="")
    args = parser.parse_args(argv)
    spec, name = RECIPES[args.recipe], args.name or f"tree_{args.recipe}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials = [bpy.data.materials.new(part) for part in ("bark", "cut")]
    report = {"name": name, "recipe": args.recipe, "seed": args.seed, "lods": []}
    for level, lod in enumerate(LODS):
        parts = [Mesh(), Mesh()]
        {"stump": stump, "log": log, "root": root, "axe": axe}[spec["kind"]](*parts, spec, np.random.default_rng(args.seed), lod)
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
        low, high = np.min(parts[0].v, 0), np.max(parts[0].v, 0)
        report.setdefault("size_m", [round(float(v), 2) for v in high - low])
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
