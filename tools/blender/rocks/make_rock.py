"""Builds a field stone cut by planes, with two LODs, and exports one GLB per LOD.

Usage: python make_rock.py <out_dir> <name> [--seed N] [--flat 0.7]
Runs with the `bpy` module or with `blender -b --python make_rock.py -- ...`. The stone is about
2 m wide, stands on the origin and has no texture: storybook_stone.gdshader paints it.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np

CUTS = 22


def noise(points, rng, scale):
    """Cheap smooth noise: a few random waves."""
    total = np.zeros(len(points))
    for _ in range(7):
        wave = rng.normal(0, scale, 3)
        total += np.sin(points @ wave + rng.uniform(0, 6.28))
    return total / 7


def shape(points, seed, flat):
    rng = np.random.default_rng(seed)
    stretch = np.array([1.0, rng.uniform(0.7, 0.95), flat])
    out = points * (1 + 0.16 * noise(points, rng, 1.6)[:, None])
    for _ in range(CUTS):
        normal = rng.normal(0, 1, 3)
        normal /= np.linalg.norm(normal)
        over = out @ normal - rng.uniform(0.70, 0.94)
        # Points past a plane fall back on it: broad chiselled faces with crisp edges.
        out -= np.maximum(over, 0)[:, None] * normal * 0.94
    out *= 1 + 0.025 * noise(points, rng, 7.0)[:, None]
    out = out * stretch
    out[:, 2] = np.maximum(out[:, 2], -0.35 * flat)
    out[:, 2] += 0.22 * flat
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("name")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--flat", type=float, default=0.7)
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for level, detail in enumerate((5, 3)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1.0)
        stone = bpy.context.object
        stone.name = f"{args.name}_LOD{level}"
        points = np.array([v.co[:] for v in stone.data.vertices])
        stone.data.vertices.foreach_set("co", shape(points, args.seed, args.flat).ravel())
        stone.data.materials.append(bpy.data.materials.new("stone"))
        bpy.ops.object.shade_smooth_by_angle(angle=0.42)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{stone.name}.glb"), export_format="GLB",
                                  export_yup=True, export_tangents=False, export_apply=True)
        print(stone.name, len(stone.data.polygons), "tris")


if __name__ == "__main__":
    main()
