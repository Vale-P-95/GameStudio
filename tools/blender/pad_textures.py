"""Fills the empty texels around the UV islands with the colour of the nearest island.

An image-to-3D base has thousands of tiny UV islands with leftover colour between them. Godot shrinks
the textures for distance (mipmaps) and mixes that leftover in: light crumbs on dark brows, dark
dots on skin. Blender and a runtime GLB do not show it. Run it last, before the export to the game.

  blender -b --python tools/blender/pad_textures.py -- <in.glb> <out.glb>
"""

import sys

import bpy
import numpy as np


def coverage(uv, width, height):
    """Texels touched by at least one triangle. uv: (triangles, 3, 2), in 0..1."""
    grid = np.zeros((height, width), bool)
    p = (uv % 1.0000001) * (width, height)
    low = np.clip(np.floor(p.min(1) - 0.5), 0, None).astype(int)
    high = np.ceil(p.max(1) + 0.5).astype(int)
    for (a, b, c), (x0, y0), (x1, y1) in zip(p, low, high):
        x1, y1 = min(x1, width), min(y1, height)
        x, y = np.arange(x0, x1) + 0.5, np.arange(y0, y1)[:, None] + 0.5
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        inside = np.ones((max(y1 - y0, 0), max(x1 - x0, 0)), bool)
        if abs(area) > 1e-9:
            sign = np.sign(area)
            for (px, py), (qx, qy) in ((a, b), (b, c), (c, a)):
                edge = np.hypot(qx - px, qy - py)
                inside &= sign * ((qx - px) * (y - py) - (qy - py) * (x - px)) > -0.5 * edge
        grid[y0:y1, x0:x1] |= inside
    return grid


def fill(pixels, covered):
    """Pull the covered colours down a pyramid, then push them into the holes."""
    levels = [(pixels * covered[..., None], covered.astype(np.float32))]
    while min(levels[-1][1].shape) > 1:
        color, weight = levels[-1]
        h, w = weight.shape[0] // 2, weight.shape[1] // 2
        total = weight.reshape(h, 2, w, 2).sum((1, 3))
        mixed = color.reshape(h, 2, w, 2, -1).sum((1, 3)) / np.maximum(total, 1e-6)[..., None]
        known = (total > 0).astype(np.float32)
        levels.append((mixed * known[..., None], known))
    result = levels[-1][0]
    for color, weight in reversed(levels[:-1]):
        result = np.where(weight[..., None] > 0, color, result.repeat(2, 0).repeat(2, 1))
    return result


def main():
    source, target = sys.argv[sys.argv.index("--") + 1 :][:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=source)
    for obj in [o for o in bpy.context.scene.objects if o.name.startswith("Icosphere")]:
        bpy.data.objects.remove(obj)
    islands = {}
    for mesh in {o.data for o in bpy.context.scene.objects if o.type == "MESH"}:
        mesh.calc_loop_triangles()
        loops = np.empty(len(mesh.loop_triangles) * 3, np.int32)
        mesh.loop_triangles.foreach_get("loops", loops)
        slot = np.empty(len(mesh.loop_triangles), np.int32)
        mesh.loop_triangles.foreach_get("material_index", slot)
        uv = np.empty(len(mesh.loops) * 2, np.float32)
        mesh.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)[loops].reshape(-1, 3, 2)
        for index, material in enumerate(mesh.materials):
            for node in material.node_tree.nodes if material else ():
                if node.type == "TEX_IMAGE" and node.image:
                    islands.setdefault(node.image, []).append(uv[slot == index])
    grids = {}
    for image, parts in islands.items():
        width, height = image.size
        if width != height or width & (width - 1):
            print("PAD saltata, non quadrata a potenza di due:", image.name)
            continue
        uv = np.concatenate(parts)
        key = (width, len(uv), float(uv.sum()))
        if key not in grids:
            grids[key] = coverage(uv, width, height)
        covered = grids[key]
        pixels = np.empty(width * height * 4, np.float32)
        image.pixels.foreach_get(pixels)
        image.pixels.foreach_set(fill(pixels.reshape(height, width, 4), covered).ravel())
        image.update()
        image.pack()
        print(f"PAD {image.name} {width} usati {covered.mean():.2f}")
    bpy.ops.export_scene.gltf(filepath=target, export_format="GLB", export_tangents=False)


if __name__ == "__main__":
    main()
