"""Builds a standing stone: chiselled faces, beds of the rock, cracks, a groove worn by the
mooring ropes and cushions of moss. Exports one GLB per level of detail.

Usage: python make_standing_stone.py <out_dir> <name> [--seed N] [--height 2.1]
Runs with the `bpy` module or with `blender -b --python make_standing_stone.py -- ...`. The stone
stands on the origin and has no texture: storybook_stone.gdshader paints it and multiplies the
colour of the vertices (dark in the cracks, green on the moss).
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np

CUTS = 34
TRIANGLES = (16000, 3600, 700)
ROPE_AT = 0.56
BEDS = 5
MOSS = np.array([0.60, 0.80, 0.26])
WORN = np.array([0.98, 0.93, 0.84])


def waves(points, rng, scale, count=9):
    total = np.zeros(len(points))
    for _ in range(count):
        total += np.sin(points @ rng.normal(0, scale, 3) + rng.uniform(0, 6.28))
    return total / count ** 0.5


def step(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def shape(points, seed, height):
    """Places and colours of the vertices of a unit sphere turned into the stone."""
    rng = np.random.default_rng(seed)
    unit = points.copy()
    out = points * (1 + 0.10 * waves(points, rng, 1.5)[:, None])
    for _ in range(CUTS):
        normal = rng.normal(0, 1, 3) * np.array([1.0, 1.0, 0.75])
        normal /= np.linalg.norm(normal)
        over = out @ normal - rng.uniform(0.58, 0.90)
        out -= np.maximum(over, 0)[:, None] * normal * 0.96
    # From a boulder to a slab that narrows and leans, broad side to the boats.
    up = (out[:, 2] + 0.9) / 1.8
    narrow = 1.0 - 0.40 * step(0.30, 1.05, up)
    # A sphere ends in a point: the foot keeps the width of the slab down in the mud.
    ring = np.maximum(np.hypot(out[:, 0], out[:, 1]), 0.02)
    foot = np.maximum(1.0, 0.80 / ring) ** (1 - step(0.10, 0.50, up))
    out[:, :2] *= foot[:, None]
    out[:, 0] = out[:, 0] * 0.60 * narrow + 0.10 * up
    out[:, 1] *= 0.40 * narrow
    out[:, 2] = up * height - 0.22
    around = unit / np.linalg.norm(unit, axis=1)[:, None]
    away = around * np.array([1.0, 1.0, 0.25])
    # Beds of the rock: slanted ledges, each with its own overhang.
    bed = up * BEDS + 2.3 * out[:, 0] + 1.1 * out[:, 1] + 0.42 * waves(out, rng, 2.0)
    into = bed - np.floor(bed)
    ledge = rng.uniform(-0.016, 0.018, 64)[np.clip(np.floor(bed).astype(int) + 8, 0, 63)]
    joint = np.exp(-((np.minimum(into, 1 - into)) / 0.06) ** 2)
    # A joint opens and closes along the stone.
    joint *= step(-0.15, 0.75, waves(out, rng, 3.2))
    depth = ledge - 0.024 * joint
    # Two long cracks.
    dark = 0.75 * joint
    for _ in range(3):
        side = rng.normal(0, 1, 3) * np.array([1, 1, 0.25])
        line = out @ (side / np.linalg.norm(side)) - rng.uniform(-0.2, 0.2)
        line += 0.035 * waves(out, rng, 6.0)
        crack = np.exp(-(line / 0.016) ** 2) * step(-0.2, 0.7, waves(out, rng, 1.7))
        depth -= 0.034 * crack
        dark = np.maximum(dark, crack)
    # Chips of the chisel and grain.
    chips = np.abs(waves(out, rng, 9.0))
    depth += 0.010 * waves(out, rng, 5.0) - 0.010 * chips + 0.004 * waves(out, rng, 30.0)
    # The ropes of a hundred years.
    rope = np.exp(-(((up - ROPE_AT) - 0.03 * out[:, 0]) / 0.030) ** 2)
    depth -= 0.046 * rope
    out += away * depth[:, None]
    # Moss: on the shoulders, in the north foot, never where the ropes rub.
    patch = 0.5 + 0.5 * waves(out, rng, 4.5) * 0.8
    moss = step(0.42, 0.85, around[:, 2] + 0.55 * (patch - 0.5))
    foot = (1 - step(0.10, 0.42, up + 0.22 * (patch - 0.5))) * step(0.2, 0.6, patch)
    moss = np.clip(np.maximum(moss, foot) + 0.55 * joint * step(0.5, 0.8, patch), 0, 1)
    moss *= 1 - rope
    tufts = 0.5 + 0.5 * np.abs(waves(out, rng, 24.0))
    out += around * (0.030 * moss * tufts)[:, None]
    tone = 0.66 + 0.16 * np.clip(waves(out, rng, 2.2), -1, 1) + 0.05 * waves(out, rng, 16.0)
    colour = np.repeat(np.clip(tone, 0.45, 1)[:, None], 3, axis=1)
    colour = colour * (1 - 0.62 * np.clip(dark, 0, 1))[:, None]
    colour = colour * (1 - rope[:, None]) + WORN * 0.92 * rope[:, None]
    green = MOSS * (0.55 + 0.45 * tufts)[:, None]
    colour = colour * (1 - 0.88 * moss[:, None]) + green * 0.88 * moss[:, None]
    return out, np.clip(colour, 0, 1)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--height", type=float, default=2.1)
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
        places, colours = shape(points.reshape(-1, 3), args.seed, args.height)
        mesh.vertices.foreach_set("co", places.ravel())
        paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        paint.data.foreach_set("color", np.c_[colours, np.ones(len(colours))].ravel())
        mesh.color_attributes.active_color = paint
        thin = stone.modifiers.new("thin", "DECIMATE")
        thin.ratio = wanted / len(mesh.polygons)
        bpy.ops.object.modifier_apply(modifier="thin")
        mesh.materials.append(bpy.data.materials.new("stone"))
        bpy.ops.object.shade_smooth_by_angle(angle=0.7)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{stone.name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True,
                                  export_vertex_color="ACTIVE",
                                  export_all_vertex_colors=False)
        print(stone.name, len(mesh.polygons), "tris")


if __name__ == "__main__":
    main()
