#!/usr/bin/env python3
"""Needles of rock seen from hundreds of metres: slate split into tall columns that broke off at
different heights, with shelves, clefts and a heap at the foot (board 35, src/levels/dressing/
far_spires.gd). Carved as a volume, then lightened, with its own shade in the vertices.

Usage: python3 make_far_needles.py <out_dir> [--triangles 5200] [--only a]
Writes far_needle_<a..e>.glb and far_needles.json, the places where trees can root on each one.
Vertex colours: red = sky seen, green = turf and moss, blue = worn edges. Metres; the foot is at 0.
"""

import argparse
import json
import math
from pathlib import Path

import bpy
import numpy as np
from numba import njit, prange
from skimage.measure import marching_cubes

STEP = 0.8  # side of a cell of the volume (m)
# Name: seed, height, radius at half height, number of columns, lean, how squat the top is.
SHAPES = {
    "a": (3, 118, 25, 17, 0.05, 0.35),
    "b": (11, 132, 20, 12, 0.09, 0.15),
    "c": (23, 100, 30, 20, 0.02, 0.60),
    "d": (37, 124, 23, 15, -0.07, 0.30),
    "e": (51, 108, 27, 18, 0.04, 0.45),
}
ROOTS = 150


@njit(cache=True)
def chance(x, y, z, seed):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


@njit(cache=True)
def noise(x, y, z, seed):
    """Smooth noise, -1 to 1."""
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    sx, sy, sz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    total = 0.0
    for dx in range(2):
        for dy in range(2):
            for dz in range(2):
                part = (sx if dx else 1 - sx) * (sy if dy else 1 - sy) * (sz if dz else 1 - sz)
                total += part * chance(ix + dx, iy + dy, iz + dz, seed)
    return total * 2 - 1


@njit(parallel=True, cache=True)
def carve(columns, high, reach, lean, seed):
    """Distance to the rock (m, negative inside) on a grid [x, y, z], z upwards."""
    n, m = int(2 * reach / STEP), int((high + 12) / STEP)
    field = np.empty((n, n, m), np.float32)
    for i in prange(n):
        for j in range(n):
            for k in range(m):
                x, y, z = i * STEP - reach, j * STEP - reach, k * STEP - 4.0
                up = z / high
                x -= lean * z
                # The walls wander, and more so across the bedding than along it.
                wx = x + 3.2 * noise(x * 0.035, y * 0.035, z * 0.022, seed)
                wy = y + 3.2 * noise(x * 0.035, y * 0.035, z * 0.022, seed + 1)
                best = 1e9
                for c in range(len(columns)):
                    cx, cy, half_a, half_b, turn, top, tilt = columns[c]
                    dx, dy = wx - cx, wy - cy
                    a = dx * math.cos(turn) + dy * math.sin(turn)
                    b = -dx * math.sin(turn) + dy * math.cos(turn)
                    # Every column is broken into blocks, each a little out of line.
                    tall = 24.0 + 14.0 * chance(c, 1, 0, seed)
                    row = math.floor((z + tilt * a) / tall + chance(c, 2, 0, seed))
                    a += 2.6 * (chance(c, row, 3, seed) - 0.5)
                    b += 2.6 * (chance(c, row, 4, seed) - 0.5)
                    grow = 0.92 + 0.5 * max(0.0, 0.5 - z / top) + 0.16 * chance(c, row, 5, seed)
                    da, db = abs(a) - half_a * grow, abs(b) - half_b * grow
                    # The corners are cut, as slate cuts them.
                    side = max(max(da, db), (da + db) * 0.7071 + 1.2)
                    over = z - (top + 0.45 * tilt * a * 2.0 + 0.22 * b)
                    best = min(best, max(side, over * 0.85))
                # Rubble and turf bank up between the feet.
                bank = math.hypot(wx, wy) - reach * 0.66 * max(0.0, 1.0 - up * 3.4) ** 0.8
                if up < 0.3:
                    blend = 6.0
                    h = max(blend - abs(best - bank), 0.0) / blend
                    best = min(best, bank) - h * h * blend * 0.25
                # Upright clefts, thin beds that stand out, and the grain of the stone.
                cleft = abs(noise(wx * 0.11, wy * 0.11, z * 0.012, seed + 2))
                best += 3.4 * max(0.0, 1.0 - cleft * 6.0)
                bed = (z * 0.23 + 0.5 * noise(x * 0.05, y * 0.05, z * 0.05, seed + 3)) % 1.0
                best += 0.28 * (abs(bed - 0.5) * 2.0) ** 5
                best += 1.2 * noise(x * 0.17, y * 0.17, z * 0.04, seed + 4)
                best += 0.45 * noise(x * 0.36, y * 0.36, z * 0.22, seed + 5)
                field[i, j, k] = best
    return field


@njit(parallel=True, cache=True)
def sky_seen(points, normals, field, reach):
    """Share of the sky each point sees past its own rock."""
    n, _, m = field.shape
    found = np.empty(len(points), np.float32)
    ways = 40
    for p in prange(len(points)):
        free, whole = 0.0, 0.0
        for w in range(ways):
            up = 1.0 - (w + 0.5) / ways * 1.15
            turn = w * 2.399963
            flat = math.sqrt(max(0.0, 1.0 - up * up))
            dx, dy, dz = math.cos(turn) * flat, math.sin(turn) * flat, up
            faces = dx * normals[p, 0] + dy * normals[p, 1] + dz * normals[p, 2]
            if faces <= 0.02:
                continue
            weight = faces * (0.55 + 0.45 * max(up, 0.0))
            whole += weight
            far, light = 1.6, 1.0
            while far < 46.0:
                i = int((points[p, 0] + dx * far + reach) / STEP)
                j = int((points[p, 1] + dy * far + reach) / STEP)
                k = int((points[p, 2] + dz * far + 4.0) / STEP)
                if i < 0 or j < 0 or k < 0 or i >= n or j >= n or k >= m:
                    break
                gap = field[i, j, k]
                light = min(light, max(0.0, 0.1 + gap * 2.4 / far))
                if light <= 0.0:
                    break
                far += max(gap * 0.8, 0.9)
            free += weight * light
        up_share = 0.5 + 0.5 * normals[p, 2]
        found[p] = (free / max(whole, 1e-6)) * (0.5 + 0.5 * up_share)
    return found


def columns_of(rng, high, radius, count, squat):
    """The columns of a needle: the tallest stand in the middle."""
    made = []
    grain = rng.uniform(0, math.pi)
    for i in range(count):
        out = radius * 0.92 * math.sqrt((i + 0.15) / count)
        turn = i * 2.399963 + rng.uniform(-0.35, 0.35)
        fall = (out / radius) ** 1.5 * (0.62 - 0.4 * squat)
        top = high * (0.97 - fall - rng.uniform(0.0, 0.2) * (i > 0))
        half = radius * rng.uniform(0.23, 0.36)
        made.append([
            math.cos(turn) * out, math.sin(turn) * out, half, half * rng.uniform(0.65, 1.0),
            grain + rng.normal(0, 0.16), max(top, high * 0.2), rng.uniform(-0.3, 0.3),
        ])
    return np.array(made)


def make(name, triangles, out):
    seed, high, radius, count, lean, squat = SHAPES[name]
    rng = np.random.default_rng(seed)
    reach = radius * 2.1 + 6
    field = carve(columns_of(rng, high, radius, count, squat), high, reach, lean, seed)
    field[[0, -1]] = field[:, [0, -1]] = 5.0
    field[..., -1] = 5.0
    points, faces, _, _ = marching_cubes(field, 0.0, spacing=(STEP,) * 3)
    points = points - [reach, reach, 4.0]
    mesh = bpy.data.meshes.new(f"far_needle_{name}")
    mesh.from_pydata(points, [], faces[:, ::-1])
    body = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(body)
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # Loose chips in the air go; so does the underside, which stands in the clouds.
    keep_whole(body)
    less = body.modifiers.new("Less", "DECIMATE")
    less.ratio = triangles / len(body.data.polygons)
    bpy.ops.object.modifier_apply(modifier="Less")
    mesh = body.data
    mesh.shade_smooth()
    at = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", at)
    facing = np.empty_like(at)
    mesh.vertices.foreach_get("normal", facing)
    at, facing = at.reshape(-1, 3), facing.reshape(-1, 3)
    sky = sky_seen(at + facing * 0.9, facing, field, reach)
    low, top = np.percentile(sky, [3, 93])
    sky = np.clip((sky - low) / (top - low), 0, 1)
    lumps = np.array([noise(*(p * 0.09), seed + 9) for p in at])
    turf = np.clip((facing[:, 2] - 0.42 + 0.22 * lumps) * 3.2, 0, 1) * np.clip(sky * 2.0, 0, 1)
    worn = worn_edges(mesh, at, facing)
    tint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    tint.data.foreach_set("color", np.column_stack([sky, turf, worn, np.ones(len(at))]).ravel())
    mesh.color_attributes.active_color = tint
    bpy.ops.export_scene.gltf(
        filepath=str(out / f"far_needle_{name}.glb"), use_selection=True, export_format="GLB",
        export_yup=True, export_vertex_color="ACTIVE", export_materials="NONE",
        export_all_vertex_colors=False, export_animations=False,
    )
    print(name, len(mesh.polygons), "triangles, sky", np.percentile(sky, [5, 50, 95]).round(2))
    bpy.data.objects.remove(body)
    return roots_of(rng, at, facing, turf, high)


def keep_whole(body):
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = sorted(bpy.context.selected_objects, key=lambda o: -len(o.data.vertices))
    for extra in parts[1:]:
        if extra != body:
            bpy.data.objects.remove(extra)
    if parts[0] != body:
        body.data = parts[0].data
        bpy.data.objects.remove(parts[0])
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body


def worn_edges(mesh, at, facing):
    """Where the rock stands out (1) and where it folds in (0)."""
    ends = np.empty(len(mesh.edges) * 2, np.int64)
    mesh.edges.foreach_get("vertices", ends)
    a, b = ends.reshape(-1, 2).T
    way = at[b] - at[a]
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
    bend = ((facing[b] - facing[a]) * way).sum(1)
    total, count = np.zeros(len(at)), np.zeros(len(at))
    for end in (a, b):
        np.add.at(total, end, bend)
        np.add.at(count, end, 1)
    return np.clip(0.5 + 0.7 * total / np.maximum(count, 1), 0, 1)


def roots_of(rng, at, facing, turf, high):
    """Places for trees: shelves and heads first, a few on cracks of the walls, never crowded."""
    weight = (turf + 0.05 * (facing[:, 2] > 0.05)) * (at[:, 2] > high * 0.16)
    order = rng.permutation(len(at))
    order = order[np.argsort(-weight[order] * rng.uniform(0.35, 1.0, len(at)), kind="stable")]
    chosen = []
    for i in order:
        if weight[i] <= 0 or len(chosen) >= ROOTS:
            break
        if all(np.linalg.norm(at[i] - at[k]) > 3.0 for k in chosen):
            chosen.append(i)
    # Godot's axes: y up. The last number says how well the place feeds a tree.
    return [
        [round(float(v), 2) for v in (at[i][0], at[i][2], -at[i][1], min(1.0, 0.45 + turf[i]))]
        for i in chosen
    ]


def main():
    ask = argparse.ArgumentParser(description=__doc__)
    ask.add_argument("out", type=Path)
    ask.add_argument("--triangles", type=int, default=5200)
    ask.add_argument("--only")
    told = ask.parse_args()
    told.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    listed = {}
    for name in [told.only] if told.only else SHAPES:
        roots = make(name, told.triangles, told.out)
        listed[name] = {"high": SHAPES[name][1], "radius": SHAPES[name][2], "roots": roots}
    if not told.only:
        text = json.dumps(listed, separators=(",", ":")).replace('},"', '},\n"')
        (told.out / "far_needles.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
