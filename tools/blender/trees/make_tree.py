"""Builds a game tree (trunk, limbs, leaf sprays) with its LODs and exports one GLB per LOD.

Usage: python make_tree.py <recipe> <out_dir> [--seed N] [--name NAME]
Runs with Blender (`blender -b --python make_tree.py -- ...`) or with the `bpy` module.

The crown is made of alpha-cut leaf sprays set on rounded clumps, like the masses of leaves of
the concepts. The normals of the leaves point out of the clump and of the crown, so the light
reads the clumps and not the single cards. Vertex colour of the leaves, read by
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

UP = np.array([0.0, 0.0, 1.0])

# crown: half width and half height of the dome (m) and height of its centre. masses: clumps on
# the dome; core: clumps inside it that close the holes. offset: how far the dome leans away.
RECIPES = {
    # Broad oak of the plains: stout trunk, heavy limbs, crown wider than tall.
    "oak": {
        "atlas": "oak", "trunk": 2.2, "radius": 0.46, "crown": (4.1, 2.6, 5.1), "offset": 0.25,
        "limbs": 7, "masses": 25, "core": 3, "floor": -0.46, "gnarl": 0.20,
        "clump": (0.78, 1.25), "flat": 0.66, "cards": 24, "card": 0.92,
    },
    # Old monumental oak, wide as a square.
    "great": {
        "atlas": "oak", "trunk": 2.5, "radius": 0.80, "crown": (6.0, 3.5, 6.3), "offset": 0.4,
        "limbs": 9, "masses": 40, "core": 3, "floor": -0.44, "gnarl": 0.24,
        "clump": (0.90, 1.50), "flat": 0.62, "cards": 23, "card": 1.0,
    },
    # Tall oak with a narrower crown, for the woods.
    "tall": {
        "atlas": "oak", "trunk": 2.9, "radius": 0.36, "crown": (2.5, 2.9, 5.7), "offset": 0.2,
        "limbs": 7, "masses": 23, "core": 2, "floor": -0.6, "gnarl": 0.18,
        "clump": (0.68, 1.10), "flat": 0.72, "cards": 24, "card": 0.86,
    },
    # Wind-bent tree with an open crown (concept of the farmstead).
    "bent": {
        "atlas": "oak", "trunk": 2.3, "radius": 0.31, "crown": (3.3, 1.35, 4.5), "offset": 2.1,
        "limbs": 5, "masses": 15, "core": 1, "floor": -0.35, "gnarl": 0.30,
        "clump": (0.72, 1.05), "flat": 0.6, "cards": 24, "card": 0.85,
    },
    # Young round tree of the courtyards.
    "small": {
        "atlas": "oak", "trunk": 1.25, "radius": 0.13, "crown": (1.35, 1.15, 2.45), "offset": 0.12,
        "limbs": 5, "masses": 12, "core": 3, "floor": -0.55, "gnarl": 0.22,
        "clump": (0.52, 0.72), "flat": 0.85, "cards": 26, "card": 0.6,
    },
    # Leafy bush about 1.6 m wide, for hedges, roadsides and heath.
    "bush": {
        "atlas": "shrub", "trunk": 0.16, "radius": 0.035, "crown": (0.80, 0.50, 0.46), "offset": 0.06,
        "limbs": 5, "masses": 10, "core": 1, "floor": -0.55, "gnarl": 0.26,
        "clump": (0.28, 0.42), "flat": 0.85, "cards": 26, "card": 0.32, "sides": 4, "skip": 2,
    },
    # Leafless thorny ball of twigs of the dry plain (concept, foreground).
    "dry": {
        "atlas": "oak", "trunk": 0.08, "radius": 0.022, "crown": (0.52, 0.40, 0.34), "offset": 0.03,
        "limbs": 11, "masses": 34, "core": 0, "floor": -0.35, "gnarl": 0.42,
        "clump": (0.16, 0.26), "flat": 0.9, "cards": 0, "card": 0.1, "sides": 3, "skip": 2,
        "min_radius": (0.0, 0.004, 0.007),
    },
}

# Share of the sprays kept, size of those kept, sides of the trunk, thinnest branch drawn (m).
LODS = [
    {"keep": 1.0, "grow": 1.0, "sides": 12, "min_radius": 0.0, "skip": 1, "fold": True},
    {"keep": 0.45, "grow": 1.36, "sides": 7, "min_radius": 0.022, "skip": 2, "fold": False},
    {"keep": 0.16, "grow": 2.05, "sides": 5, "min_radius": 0.06, "skip": 3, "fold": False},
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
    root = np.array([0, 0, -0.25])
    trunk, radii = reach_for(rng, root, UP + away * spec["offset"] * 0.1, fork, spec["radius"],
                             spec["radius"] * 0.78, spec["gnarl"] * 0.5, 10)
    radii[0] /= 1.3
    radii[1] /= 1.06
    branches, clumps = [{"p": trunk, "r": radii, "trunk": True}], []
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


class Mesh:
    def __init__(self):
        self.v, self.n, self.uv, self.c, self.f = [], [], [], [], []

    def add(self, v, n, uv, c, f):
        base = len(self.v)
        self.v += list(v)
        self.n += list(n)
        self.uv += list(uv)
        self.c += list(c)
        self.f += [tuple(i + base for i in face) for face in f]


def tube(mesh, branch, sides, skip, height, crown):
    points, radii = branch["p"], branch["r"]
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
    tiles = max(1, round(math.tau * float(np.mean(radii)) / 0.8))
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
                flare = math.exp(-max(p[2], 0) / 0.30)
                lobes = 0.5 + 0.5 * math.cos(5 * ang + phase + 0.6 * math.sin(2 * ang))
                r *= 1 + flare * (0.35 + 0.85 * lobes ** 2)
                r *= 1 + 0.07 * math.cos(3 * ang + phase * 2 + p[2] * 1.4)
            out = a * math.cos(ang) + b * math.sin(ang)
            verts.append(p + out * r)
            norms.append(unit(out + (d * -0.0)))
            uvs.append((s / sides * tiles, v_at / 1.6 / max(1.0, 1.0)))
            sway = min(1.0, max(0.0, p[2] / height)) ** 1.6 * (0.25 if is_trunk else 0.6)
            open_ = 1.0 if is_trunk else 0.55
            cols.append((sway, open_, min(1.0, max(0.0, p[2] / 1.2)), 1.0))
    w = sides + 1
    for i in range(len(points) - 1):
        for s in range(sides):
            q = i * w + s
            faces.append((q, q + 1, q + w + 1, q + w))
    mesh.add(verts, norms, uvs, cols, faces)


def sprays(spec, clumps, rng):
    """Every leaf spray of the full tree: base, direction, side axis, size, clump and tone."""
    crown = np.mean([c for c, _ in clumps], axis=0)
    out = []
    for index, (centre, radius) in enumerate(clumps):
        count = int(spec["cards"] * (radius / np.mean([r for _, r in clumps])) ** 2)
        for i in range(count):
            level = 1 - 1.72 * (i + 0.5) / count
            ring = math.sqrt(max(0.0, 1 - level * level))
            ang = i * 2.39996 + index
            d = np.array([math.cos(ang) * ring, math.sin(ang) * ring, level])
            d = unit(d + rng.normal(0, 0.16, 3))
            shell = rng.uniform(0.18, 0.62)
            at = centre + d * radius * shell * np.array([1, 1, spec["flat"]])
            grow_dir = unit(d + rng.normal(0, 0.32, 3) + np.array([0, 0, 0.12]))
            a, b = side_axes(grow_dir)
            spin = rng.uniform(0, math.tau)
            side = a * math.cos(spin) + b * math.sin(spin)
            size = spec["card"] * rng.uniform(0.8, 1.2)
            out.append({"at": at, "d": grow_dir, "s": side, "size": size, "c": centre, "r": radius,
                        "tone": rng.random(), "order": rng.random(), "cell": int(rng.integers(0, 4))})
    return out, crown


def card(mesh, spray, crown, extent, height, spec, grow_by, fold):
    size = spray["size"] * grow_by
    d, s = spray["d"], spray["s"]
    up = np.cross(d, s)
    at = spray["at"] - d * size * 0.10 * (grow_by - 1)
    cx, cy = spray["cell"] % 2 * 0.5, spray["cell"] // 2 * 0.5
    # A spray bends down at the tip and folds along its middle.
    rows = [(0.0, 0.0), (0.55, 0.05), (1.0, -0.10)] if fold else [(0.0, 0.0), (1.0, 0.0)]
    cols = [(-0.5, 0.0), (0.0, 0.10), (0.5, 0.0)] if fold else [(-0.5, 0.0), (0.5, 0.0)]
    verts, norms, uvs, colours, faces = [], [], [], [], []
    for t, sag in rows:
        for x, lift in cols:
            p = at + d * size * t + s * size * x + up * size * (lift + sag)
            clump_n = unit((p - spray["c"]) / np.array([1, 1, spec["flat"]]))
            crown_n = unit((p - crown) / extent)
            n = unit(clump_n * 0.62 + crown_n * 0.5 + UP * 0.22)
            reach = np.linalg.norm((p - crown) / extent)
            inside = np.linalg.norm((p - spray["c"]) / np.array([1, 1, spec["flat"]])) / spray["r"]
            openness = np.clip(0.18 + 0.44 * min(1.25, inside) + 0.42 * (reach - 0.55), 0, 1)
            openness *= 0.80 + 0.20 * np.clip(clump_n[2] * 0.8 + 0.6, 0, 1)
            verts.append(p)
            norms.append(n)
            uvs.append((cx + (x + 0.5) * 0.5, 1 - (cy + 0.5) + t * 0.5 + 0.0))
            sway = min(1.0, max(0.0, p[2] / height)) ** 1.4 * (0.6 + 0.4 * t)
            colours.append((sway, float(openness), spray["tone"], 1.0))
    w = len(cols)
    for i in range(len(rows) - 1):
        for j in range(w - 1):
            q = i * w + j
            faces.append((q, q + 1, q + w + 1, q + w))
    mesh.add(verts, norms, uvs, colours, faces)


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
    args = parser.parse_args(argv)
    spec = RECIPES[args.recipe]
    name = args.name or f"tree_{args.recipe}"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    branches, clumps = skeleton(spec, rng)
    leaves, crown = sprays(spec, clumps, rng)
    spec = dict(spec, height=round(max(float(c[2]) + r * spec["flat"] for c, r in clumps) + 0.3, 2))
    reach = np.array([np.abs(c - crown) + r for c, r in clumps]).max(0)
    leaves.sort(key=lambda s: s["order"])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials = [bpy.data.materials.new("bark"), bpy.data.materials.new("leaves")]
    report = {"name": name, "recipe": args.recipe, "seed": args.seed, "lods": []}
    for level, lod in enumerate(LODS):
        bark, foliage = Mesh(), Mesh()
        for branch in branches:
            if branch["r"][0] < spec.get("min_radius", [l["min_radius"] for l in LODS])[level]:
                continue
            thick = branch["r"][0]
            sides = lod["sides"] if branch.get("trunk") else max(3, round(lod["sides"] * min(1, 0.35 + thick * 2.2)))
            if branch.get("trunk") and level == 0:
                sides = 20
            sides = min(sides, spec.get("sides", sides))
            tube(bark, branch, sides, max(lod["skip"], spec.get("skip", 1)), spec["height"], crown)
        for spray in leaves[: int(len(leaves) * lod["keep"])]:
            card(foliage, spray, crown, reach, spec["height"], spec, lod["grow"], lod["fold"])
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
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
