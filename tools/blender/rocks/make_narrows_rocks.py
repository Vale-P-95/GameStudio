"""Small rocks of the Narrows, after the plate narrows-1-rocce-terreni: rounded sea cobbles,
broken grey-brown crags with violet flanks and barnacled rocks.

Usage: python make_narrows_rocks.py <out_dir> [name ...]
Writes the small rocks (nw_*, for environments/rocks) and the sea stacks (coast_reef_rock_*, for
environments/narrows/<name>/, beside the collision they keep). Three levels of detail each. The vertex colour is a tint that storybook_stone.gdshader multiplies
with its paint. Cobble, crag and barnacle keep the footprint of rock_field_a (1.9 x 1.4 m,
under 1 m tall), so they take its place in the dressing rules at the same scales.
"""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import make_cliff as cliff  # noqa: E402

# Triangle share kept by each level of detail.
LODS = {"cobble": (0.22, 0.05, 0.015), "crag": (0.100, 0.014, 0.0035),
        "barnacle": (0.160, 0.043, 0.011)}
# Sea cobbles of the plate: teal, slate blue, sea green, wet grey, warm buff, deep teal. Linear,
# and low in red: the light tone of the storybook stone adds a strong warm cast.
PEBBLE_TINTS = ((0.058, 0.236, 0.240), (0.052, 0.170, 0.260), (0.120, 0.320, 0.260),
                (0.130, 0.190, 0.240), (0.390, 0.320, 0.200), (0.045, 0.150, 0.185))


def ball(detail):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1.0)
    item = bpy.context.object
    points = np.array([v.co[:] for v in item.data.vertices])
    faces = np.array([p.vertices[:] for p in item.data.polygons])
    bpy.data.objects.remove(item)
    return points, faces


def turned(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    return points @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def joined(parts):
    points, faces, colours, count = [], [], [], 0
    for p, f, c in parts:
        points.append(p)
        faces.append(f + count)
        colours.append(c)
        count += len(p)
    return np.concatenate(points), np.concatenate(faces), np.concatenate(colours)


def cobble(rng, size):
    """A sea-worn stone: a flattened ball with worn flats and dents, mottled, with a pale vein in
    some, its crown bleached by the sun and its foot dark with wet sand."""
    points, faces = ball(4)
    # The old faces of the block it was, rounded but still there.
    for way in rng.normal(0, 1, (7, 3)):
        way = way / np.linalg.norm(way)
        over = np.maximum(points @ way - rng.uniform(0.62, 0.85), 0)
        points = points - 0.75 * over[:, None] * way
    a, b, c = points.T
    lumps, dents = cliff.waves(rng, 1.8, 5), cliff.waves(rng, 6.0, 7)
    points = points * (1 + 0.13 * lumps(a + c, b - c) + 0.035 * dents(a - c, b + c))[:, None]
    up = np.clip(points[:, 2], -1, 1)
    points = points * np.array([1.0, rng.uniform(0.66, 0.92), rng.uniform(0.42, 0.62)]) * size
    tint = np.array(PEBBLE_TINTS[rng.integers(len(PEBBLE_TINTS))])
    tint = tint * 0.90 + 0.10 * tint.mean() * np.array([1.0, 1.0, 1.05])
    blots, specks = cliff.waves(rng, 3.4, 7), cliff.waves(rng, 11.0, 9)
    tone = 0.62 + 0.48 * np.clip(up, 0, 1)
    tone = tone + 0.26 * np.tanh(2.5 * blots(a + 0.7 * c, b - 0.6 * c)) + 0.13 * specks(a - c, b + c)
    colours = tint * np.clip(tone, 0.28, 1.35)[:, None]
    if rng.random() < 0.4:
        way = rng.normal(0, 1, 3)
        off = points @ (way / np.linalg.norm(way)) / size + 0.10 * blots(b, c)
        vein = np.exp(-(off / 0.07) ** 2)[:, None] * 0.55
        colours = colours * (1 - vein) + vein * np.array([0.42, 0.42, 0.38])
    return turned(points, rng.uniform(0, 6.28)), faces, colours


def facets(rng, detail, cuts, deep=(0.55, 0.82)):
    """A ball broken by flat planes, split by a few cracks and chipped along its ridges."""
    points, faces = ball(detail)
    ways = np.concatenate([np.eye(3), -np.eye(3), rng.normal(0, 1, (cuts, 3))])
    for way in ways + rng.normal(0, 0.26, ways.shape):
        way = way / np.linalg.norm(way)
        points = points - np.maximum(points @ way - rng.uniform(*deep), 0)[:, None] * way
    out = points / np.linalg.norm(points, axis=1)[:, None]
    broad, rough, fine = cliff.waves(rng, 2.6), cliff.waves(rng, 7.0), cliff.waves(rng, 17.0, 9)
    a, b, c = points.T
    # Hollows and swells on the broken faces, then the bite of the weather.
    lift = 0.045 * broad(a + c, b - c) + 0.022 * rough(a - b, c * 1.6) + 0.009 * fine(a + b, c)
    gap = np.zeros(len(points))
    # Two joints from top to foot and a bed that runs across, all of them wandering.
    for way, wide, depth in ((rng.normal(0, 1, 3) * [1, 1, 0.25], 0.045, 0.085),
                             (rng.normal(0, 1, 3) * [1, 1, 0.25], 0.030, 0.050),
                             (rng.normal(0, 0.3, 3) + [0, 0, 1], 0.032, 0.055)):
        way = way / np.linalg.norm(way)
        off = points @ way - rng.uniform(-0.35, 0.35) + 0.09 * rough(a + c, b + c)
        near = np.exp(-(off / wide) ** 2) * np.clip(0.75 + 0.6 * broad(c - a, b + a), 0, 1)
        # One side of the joint stands a little proud of the other.
        lift = lift - depth * near + 0.022 * np.tanh(off / wide)
        gap = np.maximum(gap, near)
    return points + out * lift[:, None], faces, gap


def rock_tint(rng, points, faces, gap, flank=(-0.15, 0.55)):
    """Warm grey-brown on top, violet-blue on the faces that turn down past `flank`, ink in the cracks and pale worn ridges."""
    normals = np.zeros_like(points)
    a, b, c = (points[faces[:, i]] for i in range(3))
    face_normals = np.cross(b - a, c - a)
    around, count = np.zeros_like(points), np.zeros(len(points))
    for i in range(3):
        np.add.at(normals, faces[:, i], face_normals)
        np.add.at(around, faces[:, i], a + b + c - points[faces[:, i]])
        np.add.at(count, faces[:, i], 2)
    normals /= np.linalg.norm(normals, axis=1)[:, None] + 1e-9
    edge = np.linalg.norm(b - a, axis=1).mean()
    worn = np.clip(((points - around / count[:, None]) * normals).sum(1) / edge * 6 - 0.15, 0, 1)
    strokes = cliff.waves(rng, 9.0, 8)(points[:, 0] + points[:, 1], points[:, 2] * 0.5)
    top = cliff.smooth(*flank, normals[:, 2] + 0.18 * strokes)[:, None]
    warm = np.array([0.55, 0.45, 0.42])
    cool = np.array([0.11, 0.123, 0.333])
    colours = (cool + (warm - cool) * top) * rng.uniform(0.85, 1.12) * (1 + 0.14 * strokes)[:, None]
    colours *= 1 + 0.55 * worn[:, None]
    return colours * (1 - 0.72 * cliff.smooth(0.25, 0.9, gap))[:, None]


def crag_block(rng, size, tall, detail=5):
    points, faces, gap = facets(rng, detail, 7)
    points *= np.array([1.0, rng.uniform(0.65, 0.95), tall]) * size
    points = turned(points, rng.uniform(0, 6.28))
    return points, faces, rock_tint(rng, points, faces, gap)


def crag(seed):
    """One broken rock with its chips: 1.9 m wide, 0.9 m tall."""
    rng = np.random.default_rng(seed)
    parts = []
    for size, tall, x, y, z in ((0.86, 0.72, -0.06, 0.02, 0.30), (0.52, 0.80, 0.52, 0.22, 0.14),
                                (0.40, 0.65, -0.55, -0.35, 0.06), (0.22, 0.7, 0.40, -0.52, 0.04),
                                (0.16, 0.7, -0.70, 0.40, 0.02), (0.12, 0.7, 0.85, -0.20, 0.02)):
        p, f, c = crag_block(rng, size, tall, 6 if size > 0.45 else 5 if size > 0.3 else 4)
        parts.append((p + [x, y, z], f, c))
    return joined(parts)


def barnacle(rng, at, way, size, sides=7):
    """A little open cone on the rock at `at`, pointing along `way`."""
    way = way / np.linalg.norm(way)
    a = np.cross(way, [0.3, 0.9, 0.2])
    a /= np.linalg.norm(a)
    b = np.cross(way, a)
    turns = np.arange(sides) * 2 * np.pi / sides
    ring = np.outer(np.cos(turns), a) + np.outer(np.sin(turns), b)
    base = at + ring * size - way * size * 0.2
    lip = at + ring * size * 0.45 + way * size * 0.9
    hole = at + way * size * 0.45
    points = np.concatenate([base, lip, hole[None]])
    faces = []
    for i in range(sides):
        j = (i + 1) % sides
        faces += [(i, j, sides + j), (i, sides + j, sides + i), (sides + i, sides + j, 2 * sides)]
    pale = np.array([1.20, 1.08, 0.90]) * rng.uniform(0.75, 1.1)
    colours = np.concatenate([np.tile(pale * 0.75, (sides, 1)), np.tile(pale, (sides, 1)),
                              [[0.16, 0.12, 0.16]]])
    return points, np.array(faces), colours


def crusted(rng, block, count, size, low, high, sides=7):
    """Clumps of barnacles on the faces of `block` between the heights `low` and `high`."""
    points, faces, _ = block
    a, b, c = (points[faces[:, i]] for i in range(3))
    normals = np.cross(b - a, c - a)
    middle = (a + b + c) / 3
    good = np.flatnonzero((middle[:, 2] > low) & (middle[:, 2] < high) &
                          (normals[:, 2] > -0.2 * np.linalg.norm(normals, axis=1)))
    parts = []
    if not len(good):
        return parts
    for seat in rng.choice(good, max(1, count // 9)):
        for _ in range(9):
            near = np.flatnonzero(np.linalg.norm(middle[good] - middle[seat], axis=1) < size * 4.5)
            i = good[rng.choice(near)]
            parts.append(barnacle(rng, middle[i], normals[i], size * rng.uniform(0.5, 1.4), sides))
    return parts


def barnacle_rock(seed):
    rng = np.random.default_rng(seed)
    parts = []
    for size, tall, x, y, z in ((0.72, 0.80, 0.0, 0.0, 0.26), (0.44, 0.85, 0.55, 0.20, 0.14),
                                (0.38, 0.7, -0.60, -0.25, 0.08)):
        p, f, c = crag_block(rng, size, tall, 6 if size > 0.6 else 5)
        # Wet through at every tide: the dark blue-violet rock of the plate, its crowns still paler.
        block = (p + [x, y, z], f, c * 0.42 + np.array([0.02, 0.045, 0.085]))
        parts.append(block)
        parts += crusted(rng, block, int(size * 110), 0.055, 0.02, 0.8)
    return joined(parts)


# Sea stacks: blocks as (radius x, radius y, height, x, y), triangles and barnacles by level of
# detail. They stand inside the collision of the older reef rocks they take the place of.
STACKS = {
    "coast_reef_rock_a": (((0.92, 0.80, 2.20, 0.0, 0.0), (0.66, 0.56, 1.24, -0.78, 0.30),
                           (0.64, 0.56, 1.12, 0.80, -0.24), (0.52, 0.46, 1.00, 0.56, 0.66),
                           (0.50, 0.46, 0.84, -0.46, -0.74), (0.40, 0.36, 0.52, 1.16, 0.36),
                           (0.36, 0.34, 0.42, -1.16, -0.34)), (3200, 780, 230), (56, 14, 0), 17),
    "coast_reef_rock_b": (((0.58, 0.50, 0.86, 0.0, 0.0), (0.42, 0.38, 0.54, -0.48, 0.20),
                           (0.40, 0.36, 0.48, 0.50, -0.20), (0.32, 0.30, 0.40, 0.32, 0.46),
                           (0.30, 0.28, 0.32, -0.28, -0.48)), (2650, 740, 230), (49, 14, 0), 23),
}


def split_block(rng):
    """A block split along flat planes, as frost and waves split it: a ball chopped by many cuts, a few of them
    nearly level (the beds), each broken face with its own tone. Gives points, faces, cracks and tones."""
    points, faces = ball(5)
    tone = np.ones(len(points))
    ways = rng.normal(0, 1, (22, 3)) * [1, 1, 0.55]
    ways[:4] = rng.normal(0, 0.22, (4, 3)) + [0, 0, 1]
    for i, way in enumerate(ways):
        way = way / np.linalg.norm(way)
        over = points @ way - (rng.uniform(0.80, 0.94) if i < 4 else rng.uniform(0.62, 0.86))
        points = points - np.maximum(over, 0)[:, None] * way
        tone = np.where(over > 0, rng.uniform(0.68, 1.14), tone)
    # Smaller slabs have come off the big faces: each patch is a plane of its own, a step above or below the next.
    far = np.linalg.norm(points, axis=1)
    out = points / far[:, None]
    seeds = rng.normal(0, 1, (34, 3))
    seeds /= np.linalg.norm(seeds, axis=1)[:, None]
    patch = (out * [1, 1, 0.75] @ seeds.T).argmax(1)
    for k, seed in enumerate(seeds):
        mine = patch == k
        if mine.sum() < 4:
            continue
        way = seed + rng.normal(0, 0.20, 3)
        way /= np.linalg.norm(way)
        reach = far[mine].mean() * rng.uniform(0.93, 1.05) / np.clip(out[mine] @ way, 0.6, 1)
        points[mine] = out[mine] * np.clip(reach, far[mine] * 0.86, far[mine] * 1.10)[:, None]
        tone[mine] = tone[mine] * 0.4 + 0.6 * rng.uniform(0.62, 1.16)
    rough, fine = cliff.waves(rng, 6.0), cliff.waves(rng, 15.0, 9)
    a, b, c = points.T
    lift = 0.014 * rough(a - b, c * 1.6) + 0.006 * fine(a + b, c)
    gap = np.zeros(len(points))
    # Joints from top to foot and the beds: here the rock has let go, and one side stands proud.
    for level, wide, depth, step in ((0.25, 0.035, 0.085, 0.045), (0.25, 0.03, 0.06, 0.035), (0, 0.03, 0.06, 0.05),
                                     (0, 0.03, 0.05, 0.05)):
        way = rng.normal(0, 1, 3) * [1, 1, level] if level else rng.normal(0, 0.16, 3) + [0, 0, 1]
        way = way / np.linalg.norm(way)
        off = points @ way - rng.uniform(-0.45, 0.45) + 0.05 * rough(a + c, b + c)
        near = np.exp(-(off / wide) ** 2)
        lift = lift - depth * near + step * np.tanh(off / wide)
        gap = np.maximum(gap, near)
    return points + out * lift[:, None], faces, gap, tone


def stack(name, level):
    """A sea stack as one mesh of rock and one of barnacles, coloured apart: the game shows only
    the barnacles that the high water reaches (assets/art/shaders/narrows_reef.gdshader)."""
    blocks, budget, crust, seed = STACKS[name]
    rng = np.random.default_rng(seed)
    parts = []
    for wide, deep, tall, x, y in blocks:
        points, faces, gap, tone = split_block(rng)
        points = points / np.abs(points).max(0)
        colours = rock_tint(rng, points * [wide, deep, tall], faces, gap, (-0.75, 0.10)) * tone[:, None]
        # Broad below, worn thin above, and sunk under the foot of the others.
        up = (points[:, 2] + 1) / 2
        points = points * (1.10 - 0.38 * up ** 1.6)[:, None] * [1, 1, 0] + points * [0, 0, 1]
        points = turned(points, rng.uniform(-0.5, 0.5)) * [wide, deep, 0] + [x, y, 0]
        points[:, 2] = -0.35 + up * (tall + 0.35)
        parts.append((points, faces, colours))
    rock = cliff.add_mesh(name, *joined(parts))
    thin = rock.modifiers.new("thin", "DECIMATE")
    thin.ratio = budget[level] / sum(len(f) for _, f, _ in parts)
    bpy.ops.object.modifier_apply(modifier=thin.name)
    shells = []
    for block in parts[:crust[level] // 9]:
        share = max(9, crust[level] // len(parts))
        top = block[0][:, 2].max()
        shells += crusted(rng, block, share, 0.042, 0.20 * top, 0.92 * top, 5)
    if shells:
        cluster = cliff.add_mesh("barnacles", *joined(shells))
        paint = cluster.data.color_attributes["Color"].data
        for spot in paint:
            spot.color[3] = 0.0
        bpy.ops.object.select_all(action="SELECT")
        bpy.context.view_layer.objects.active = rock
        rock.data.materials[0] = cluster.data.materials[0]
        bpy.ops.object.join()
    return rock


def export(item, path, angle):
    bpy.ops.object.shade_smooth_by_angle(angle=angle)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True,
                              export_tangents=False, export_apply=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    item.data.calc_loop_triangles()
    print(path.stem, len(item.data.loop_triangles), "tris")


def cobbles(seed):
    """A nest of sea cobbles over 1.9 x 1.4 m."""
    rng = np.random.default_rng(seed)
    parts = []
    for size, x, y in ((0.36, -0.30, 0.05), (0.30, 0.42, 0.20), (0.24, 0.16, -0.40),
                       (0.22, -0.72, -0.28), (0.17, 0.78, -0.22), (0.19, -0.18, 0.50),
                       (0.14, 0.55, -0.50), (0.12, -0.55, 0.42), (0.11, 0.85, 0.30),
                       (0.10, -0.32, -0.55), (0.09, 0.14, 0.14), (0.08, -0.9, 0.12),
                       (0.08, 0.3, 0.62), (0.07, 0.95, -0.02), (0.07, -0.02, -0.64)):
        p, f, c = cobble(rng, size)
        parts.append((p + [x, y, size * 0.22], f, c))
    return joined(parts)


PIECES = (("nw_cobble_a", "cobble", cobbles, 3), ("nw_crag_a", "crag", crag, 11),
          ("nw_crag_b", "crag", crag, 29), ("nw_barnacle_a", "barnacle", barnacle_rock, 5))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    for name, kind, build, seed in PIECES:
        if argv[1:] and name not in argv[1:]:
            continue
        for level, share in enumerate(LODS[kind]):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            item = cliff.add_mesh(f"{name}_LOD{level}", *build(seed))
            thin = item.modifiers.new("thin", "DECIMATE")
            thin.ratio = share
            bpy.ops.object.modifier_apply(modifier=thin.name)
            export(item, out / f"{name}_LOD{level}.glb", 1.1 if kind == "cobble" else 0.5)
    for name in STACKS:
        if argv[1:] and name not in argv[1:]:
            continue
        for level, suffix in enumerate(("", "_LOD1", "_LOD2")):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            export(stack(name, level), out / f"{name}{suffix}.glb", 0.3)


if __name__ == "__main__":
    main()
