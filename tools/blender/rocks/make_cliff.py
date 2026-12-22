"""Builds the pieces of a layered rock face and of the debris at its foot, with three LODs.

Usage: python make_cliff.py <out_dir> <name> [--seed N] [--kind face|scree]
Runs with the `bpy` module or with `blender -b --python make_cliff.py -- ...`.
A face is 8 m wide and about 5 m tall, looks along -Y (+Z in Godot), stands on the origin and
sinks 1.5 m below it. Its beds are horizontal, so pieces placed at the same height line up. A
scree is a fan of broken blocks about 5 m wide. Vertex colour feeds storybook_cliff.gdshader:
R = tone of the block, G = cavity (cracks and joints), B = random per bed.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np

WIDTH = 8.0
FOOT = -1.5
STEP = 0.07
FACE_LODS = (0.30, 0.09, 0.022)
SCREE_LODS = (0.10, 0.03, 0.007)
SCREE_STONES = 18


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def waves(rng, scale, count=6):
    """Cheap smooth 2D noise in -1..1: a few random waves."""
    ways = rng.normal(0, scale, (count, 2))
    phases = rng.uniform(0, 6.28, count)
    return lambda a, b: np.mean([np.sin(a * w[0] + b * w[1] + p) for w, p in zip(ways, phases)],
                                axis=0) * 1.6


def make_beds(rng):
    """Beds from the foot to the top: [low, high, how far it stands out, blocks]."""
    beds, level = [], FOOT
    while level < 5.0:
        hard = rng.random() < 0.68
        thick = rng.uniform(0.55, 2.1) if hard else rng.uniform(0.22, 0.45)
        out = rng.uniform(0.05, 0.45) if hard else rng.uniform(-0.40, -0.15)
        blocks, at = [], -WIDTH / 2 - rng.uniform(0, 1)
        while at < WIDTH / 2 + 1:
            wide = thick * rng.uniform(0.7, 3.2) if hard else rng.uniform(0.6, 3.0)
            push = rng.uniform(-0.24, 0.30)
            if hard and rng.random() < 0.13:
                push -= rng.uniform(0.35, 0.7)  # a block that has fallen out
            blocks.append((at, at + wide, push, rng.uniform(-0.10, 0.10), rng.uniform(-0.10, 0.10),
                           rng.random()))
            at += wide
        beds.append((level, level + thick, out, blocks, rng.random()))
        level += thick
    return beds


def face(seed):
    """Vertices, faces and colours of a rock face at full detail."""
    rng = np.random.default_rng(seed)
    beds = make_beds(rng)
    big, middle, small = waves(rng, 0.55), waves(rng, 1.7), waves(rng, 5.5)
    sag = waves(rng, 0.5)
    top = beds[-1][1]
    xs = np.arange(-WIDTH / 2, WIDTH / 2 + STEP / 2, STEP)
    rise = []
    for low, high, *_ in beds:
        inner = max(3, int((high - low) / STEP))
        rise += list(low + (high - low) * np.concatenate(
            [[0.015], np.linspace(0.07, 0.93, inner), [0.985]]))
    rise = np.array(rise)
    x, z = np.meshgrid(xs, rise)
    out = np.zeros_like(x)
    colour = np.zeros(x.shape + (3,))
    for low, high, stand, blocks, bed_tone in beds:
        row = (z >= low) & (z < high)
        up = (z - low) / (high - low)
        for start, end, push, turn, lean, tone in blocks:
            # Joints lean and wobble: the blocks never look like bricks.
            wander = 0.16 * middle(z * 2.0, x * 0.3) + lean * (up - 0.5) * (high - low) * 5.0
            inside = row & (x + wander >= start) & (x + wander < end)
            if not inside.any():
                continue
            away = np.minimum(x + wander - start, end - x - wander)
            edge = np.minimum(np.minimum(up, 1 - up) * (high - low), 1.0)
            corner = 0.16 * (1 - smooth(0, 0.13, away)) + 0.13 * (1 - smooth(0, 0.11, edge))
            crack = (1 - smooth(0.0, 0.05, away)) * 0.22
            depth = stand + push + turn * (x - (start + end) / 2) + lean * (up - 0.5) - corner - crack
            out[inside] = depth[inside]
            colour[..., 0][inside] = tone
            colour[..., 1][inside] = np.maximum(1 - smooth(0.0, 0.10, away),
                                                (1 - smooth(0.0, 0.09, edge)) * 0.8)[inside]
            colour[..., 2][inside] = bed_tone
    out += 0.85 * big(x, z * 0.4) + 0.07 * middle(x, z) + 0.022 * small(x, z)
    out -= 0.16 * np.maximum(z, 0)                       # the wall leans back
    out -= 2.2 * smooth(0.72, 1.0, np.abs(x) / (WIDTH / 2))  # the ends turn into the hill
    height = z + 0.24 * sag(x, z * 0.2) * smooth(0, 2, z + 1)
    points = np.stack([x, -out, height], axis=-1)
    # The top runs back into the ground above, a little broken.
    back = []
    for i, way in enumerate((0.25, 0.8, 1.7, 3.0)):
        line = points[-1].copy()
        line[:, 1] += way
        line[:, 2] += 0.10 * small(xs, xs * 0 + i) - 0.10 * way
        back.append(line)
    points = np.concatenate([points, np.array(back)])
    colour = np.concatenate([colour, np.repeat(colour[-1:] * [1, 0.2, 1], 4, axis=0)])
    rows, cols = points.shape[:2]
    index = np.arange(rows * cols).reshape(rows, cols)
    quads = np.stack([index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]], -1)
    print("top", round(float(top), 2), "beds", len(beds))
    return points.reshape(-1, 3), quads.reshape(-1, 4), colour.reshape(-1, 3)


def weather(rng, points, size):
    """Cuts the beds of the wall into a block: ledges, joints between them, chips and a crack."""
    low, high = points[:, 2].min(), points[:, 2].max()
    joints = [low - 0.01]
    while joints[-1] < high:
        joints.append(joints[-1] + rng.uniform(0.10, 0.34) * max(size, 0.35))
    joints = np.array(joints)
    chips, wander = waves(rng, 5.0 / size), waves(rng, 1.6 / size)
    level = points[:, 2] + 0.05 * size * wander(points[:, 0], points[:, 1])
    bed = np.clip(np.searchsorted(joints, level) - 1, 0, len(joints) - 2)
    away = np.minimum(np.abs(level - joints[bed]), np.abs(joints[bed + 1] - level)) / size
    groove = 1 - smooth(0.0, 0.055, away)
    way = rng.uniform(0, 6.28)
    across = np.abs(points[:, 0] * np.cos(way) + points[:, 1] * np.sin(way)
                    + 0.12 * size * wander(points[:, 2] * 2, points[:, 0]) - rng.uniform(-0.3, 0.3) * size)
    crack = 1 - smooth(0.0, 0.05, across / size)
    stand = rng.uniform(-0.11, 0.07, len(joints))[bed]
    grow = 1 + stand - 0.10 * groove - 0.07 * crack
    grow = grow + 0.030 * chips(points[:, 0] + points[:, 2], points[:, 1] - points[:, 2])
    worn = points * np.stack([grow, grow, 1 - 0.06 * crack], axis=-1)
    tones = np.full(len(points), rng.random()) * 0.6 + rng.random(len(joints))[bed] * 0.4
    return worn, np.stack([tones, np.maximum(groove * 0.85, crack), rng.random(len(joints))[bed]], -1)


def stone(rng, size, detail):
    """One broken block: a ball cut by planes, mostly across its three axes."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1.0)
    ball = bpy.context.object
    points = np.array([v.co[:] for v in ball.data.vertices])
    faces = np.array([p.vertices[:] for p in ball.data.polygons])
    bpy.data.objects.remove(ball)
    ways = np.concatenate([np.eye(3), -np.eye(3), rng.normal(0, 1, (7, 3))])
    for way in ways + rng.normal(0, 0.16, ways.shape):
        way = way / np.linalg.norm(way)
        over = points @ way - rng.uniform(0.50, 0.80)
        points = points - np.maximum(over, 0)[:, None] * way
    points = points * [1.0, rng.uniform(0.6, 0.95), rng.uniform(0.4, 0.75)] * size
    points, colours = weather(rng, points, size)
    spin, tip = rng.uniform(0, 6.28), rng.uniform(-0.45, 0.45)
    points = points @ np.array([[1, 0, 0], [0, np.cos(tip), -np.sin(tip)],
                                [0, np.sin(tip), np.cos(tip)]])
    points = points @ np.array([[np.cos(spin), -np.sin(spin), 0], [np.sin(spin), np.cos(spin), 0],
                                [0, 0, 1]])
    return points, faces, colours


def scree(seed, level):
    """A fan of blocks: the big ones near the wall, the crumbs further out (-Y)."""
    rng = np.random.default_rng(seed)
    points, faces, colours, count = [], [], [], 0
    for i in range(SCREE_STONES):
        size = 1.35 * (1 - i / SCREE_STONES) ** 1.5 + 0.13
        detail = 5 if size > 0.6 else 4 if size > 0.25 else 3
        p, f, c = stone(rng, size, detail)
        far = rng.uniform(0, 1) * (1.6 + 1.6 * i / SCREE_STONES)
        p += [rng.uniform(-2.5, 2.5), 0.9 - far, size * 0.22]
        if level == 2 and size < 0.3:
            continue
        points.append(p)
        faces.append(f + count)
        colours.append(c)
        count += len(p)
    return np.concatenate(points), np.concatenate(faces), np.concatenate(colours)


def add_mesh(name, points, faces, colours):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(), [], faces.tolist())
    paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    paint.data.foreach_set("color", np.column_stack([colours, np.ones(len(colours))]).ravel())
    mesh.materials.append(bpy.data.materials.new("stone"))
    item = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(item)
    bpy.context.view_layer.objects.active = item
    item.select_set(True)
    return item


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--kind", choices=("face", "scree"), default="face")
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for level, share in enumerate(FACE_LODS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        name = f"{args.name}_LOD{level}"
        if args.kind == "face":
            item = add_mesh(name, *face(args.seed))
        else:
            item = add_mesh(name, *scree(args.seed, level))
            share = SCREE_LODS[level]
        thin = item.modifiers.new("thin", "DECIMATE")
        thin.ratio = share
        bpy.ops.object.modifier_apply(modifier=thin.name)
        bpy.ops.object.shade_smooth_by_angle(angle=0.50)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False)
        item.data.calc_loop_triangles()
        print(name, len(item.data.loop_triangles), "tris")


if __name__ == "__main__":
    main()
