"""Builds a weathered boulder of the plains: broad broken faces, beds that stand out one over the
other, open joints, cracks and dry lichen. Exports one GLB per level of detail.

Usage: python make_boulder.py <out_dir> <name> [--seed N] [--flat 0.7] [--beds 4]
Runs with the `bpy` module or with `blender -b --python make_boulder.py -- ...`. The boulder is
about 2 m wide and its foot goes under the ground. It has no texture: storybook_stone.gdshader
paints it and multiplies the colour of the vertices (dark in the joints, pale on the edges).
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_standing_stone import step, waves  # noqa: E402

CUTS = 16
TRIANGLES = (9000, 1700, 260)
LICHEN = np.array([0.86, 0.82, 0.46])
PALE = np.array([1.0, 0.96, 0.88])
FOOT = 0.34


def shape(points, seed, flat, beds):
    """Places and colours of the vertices of a unit sphere turned into the boulder."""
    rng = np.random.default_rng(seed)
    out = points * (1 + 0.12 * waves(points, rng, 1.3)[:, None])
    # A few broad breaks, steep at the sides, one gentle on top.
    for i in range(CUTS):
        normal = rng.normal(0, 1, 3) * np.array([1.0, 1.0, 0.45])
        if i < 2:
            normal = np.array([rng.normal(0, 0.18), rng.normal(0, 0.18), 1.0])
        normal /= np.linalg.norm(normal)
        over = out @ normal - rng.uniform(0.62, 0.90)
        out -= np.maximum(over, 0)[:, None] * normal * 0.97
    out *= np.array([1.0, rng.uniform(0.72, 0.92), flat])
    # Wider at the foot, and a corner that has fallen away.
    out[:, :2] *= (1.08 - 0.26 * step(-0.4, 1.0, out[:, 2] / flat))[:, None]
    chip = np.array([rng.normal(), rng.normal(), 0.9])
    over = out @ (chip / np.linalg.norm(chip)) - 0.46
    out -= np.maximum(over, 0)[:, None] * chip / np.linalg.norm(chip) * 0.9
    away = out / np.linalg.norm(out, axis=1)[:, None] * np.array([1.0, 1.0, 0.0])
    side = step(0.25, 0.75, np.linalg.norm(away, axis=1))
    # The beds: hard ones stand out, soft ones are eaten back. They dip a little.
    dip = rng.uniform(0.10, 0.24, 2) * rng.choice([-1, 1], 2)
    level = (out[:, 2] / flat + 1) * 0.5 * beds
    level += dip[0] * beds * out[:, 0] + dip[1] * beds * out[:, 1] + 0.16 * waves(out, rng, 2.2)
    # Thick beds and thin ones.
    level += 0.30 * np.sin(level * 2.4 + rng.uniform(0, 6.28)) + rng.uniform(0, 1)
    bed = np.clip(np.floor(level).astype(int) + 8, 0, 63)
    into = level - np.floor(level)
    ledge = rng.uniform(-0.10, 0.06, 64)[bed]
    round_edge = 0.045 * (2 * np.abs(into - 0.5)) ** 4
    joint = np.exp(-((np.minimum(into, 1 - into)) / 0.055) ** 2)
    joint *= step(-0.5, 0.5, waves(out, rng, 2.6))
    depth = side * (ledge - round_edge - 0.040 * joint)
    dark = 0.85 * joint * side
    # Cracks from top to foot: they shift from bed to bed, as blocks do.
    for _ in range(4):
        way = rng.normal(0, 1, 3) * np.array([1, 1, 0.12])
        line = out @ (way / np.linalg.norm(way)) - rng.uniform(-0.55, 0.55)
        line += rng.uniform(-0.10, 0.10, 64)[bed] * 0.8 + 0.03 * waves(out, rng, 6.0)
        crack = np.exp(-(line / 0.020) ** 2) * step(-0.5, 0.4, waves(out, rng, 1.5))
        depth -= 0.055 * crack
        dark = np.maximum(dark, crack)
    # Pits of the rain and grain.
    pits = step(0.75, 1.7, waves(out, rng, 9.0))
    depth += 0.012 * waves(out, rng, 5.0) - 0.022 * pits + 0.005 * waves(out, rng, 26.0)
    around = out / np.linalg.norm(out, axis=1)[:, None]
    out = out + around * depth[:, None]
    tone = 0.80 + 0.15 * np.clip(waves(out, rng, 1.8), -1, 1) + 0.05 * waves(out, rng, 15.0)
    tone += rng.uniform(-0.13, 0.10, 64)[bed] * side
    colour = np.repeat(np.clip(tone, 0.5, 1)[:, None], 3, axis=1)
    # Edges of the hard beds are worn pale.
    worn = side * step(0.02, 0.05, ledge) * step(0.62, 0.9, into) * (1 - joint)
    colour = colour * (1 - 0.55 * worn[:, None]) + PALE * 0.55 * worn[:, None]
    colour *= (1 - 0.62 * np.clip(dark + 0.5 * pits, 0, 1))[:, None]
    patch = step(0.5, 1.1, waves(out, rng, 5.0)) * step(0.2, 0.7, around[:, 2]) * (1 - dark)
    colour = colour * (1 - 0.6 * patch[:, None]) + LICHEN * 0.6 * patch[:, None]
    out[:, 2] = np.maximum(out[:, 2] + flat * (1 - 2 * FOOT) * 0.62, -FOOT * flat)
    return out, np.clip(colour, 0, 1)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--flat", type=float, default=0.7)
    parser.add_argument("--beds", type=float, default=4)
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for level, wanted in enumerate(TRIANGLES):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8, radius=1.0)
        stone = bpy.context.object
        stone.name = f"{args.name}_LOD{level}"
        mesh = stone.data
        points = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", points)
        places, colours = shape(points.reshape(-1, 3), args.seed, args.flat, args.beds)
        mesh.vertices.foreach_set("co", places.ravel())
        paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        paint.data.foreach_set("color", np.c_[colours, np.ones(len(colours))].ravel())
        mesh.color_attributes.active_color = paint
        thin = stone.modifiers.new("thin", "DECIMATE")
        thin.ratio = wanted / len(mesh.polygons)
        bpy.ops.object.modifier_apply(modifier="thin")
        mesh.materials.append(bpy.data.materials.new("stone"))
        bpy.ops.object.shade_smooth_by_angle(angle=0.6)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{stone.name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True,
                                  export_vertex_color="ACTIVE",
                                  export_all_vertex_colors=False)
        print(stone.name, len(mesh.polygons), "tris")


if __name__ == "__main__":
    main()
