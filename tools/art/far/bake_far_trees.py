#!/usr/bin/env python3
"""Portraits of the trees of a land, for the woods hundreds of metres away: each tree of the game is
photographed whole from one side, with the way its needles face and how much sky they see. Drawn on
one upright card a tree costs two triangles and still turns its lit side to the sun of the hour.

Usage: python3 bake_far_trees.py <out_stem> [--size 256]
Writes <out_stem>_albedo.png (colour, cover) and <out_stem>_normal.png (facing right, facing up,
sky seen), and <out_stem>.json (metres from foot to top of each cell). Eight portraits, four to a row, each as tall as twice its width; the foot of the tree is
at the bottom of its cell.
"""

import argparse
import json
import math
import struct
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image

TREES = Path(__file__).resolve().parents[3] / "assets/art/3d/environments/trees"
# Model and the side it is seen from (degrees).
PORTRAITS = [
    ("tree_cedar_a", 0), ("tree_cedar_wide_a", 0), ("tree_cedar_b", 40), ("tree_cedar_wide_b", 0),
    ("tree_cedar_wide_b", 130), ("tree_cedar_young_a", 0), ("tree_cedar_wide_a", 110),
    ("tree_cedar_b", 200),
]
FINER = 4  # samples along each side of a pixel
KINDS = {"VEC2": 2, "VEC3": 3, "VEC4": 4, "SCALAR": 1}
NUMBERS = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}


def read_glb(path):
    """The parts of a model: (material, points, normals, uv, vertex colours, triangles)."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    told, data = json.loads(raw[20 : 20 + size]), raw[28 + size :]

    def column(index):
        about = told["accessors"][index]
        view = told["bufferViews"][about["bufferView"]]
        start = view.get("byteOffset", 0) + about.get("byteOffset", 0)
        wide = KINDS[about["type"]]
        found = np.frombuffer(data, NUMBERS[about["componentType"]], about["count"] * wide, start)
        return found.reshape(-1, wide) if wide > 1 else found

    for part in told["meshes"][0]["primitives"]:
        has = part["attributes"]
        yield (
            told["materials"][part["material"]]["name"],
            *(column(has[n]).astype(np.float64) for n in ("POSITION", "NORMAL", "TEXCOORD_0")),
            column(has["COLOR_0"]) / 65535.0,
            column(part["indices"]).reshape(-1, 3).astype(np.int64),
        )


@njit(cache=True)
def draw(at, facing, uv, tone, faces, picture, cut, colour, normal, depth):
    """Fills colour (r, g, b, cover) and normal (x, y, sky) of the nearest leaf in each sample."""
    high, wide = depth.shape
    ph, pw = picture.shape[:2]
    for f in range(len(faces)):
        a, b, c = faces[f]
        ax, ay, bx, by, cx, cy = at[a, 0], at[a, 1], at[b, 0], at[b, 1], at[c, 0], at[c, 1]
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-9:
            continue
        for y in range(max(int(min(ay, by, cy)), 0), min(int(max(ay, by, cy)) + 2, high)):
            for x in range(max(int(min(ax, bx, cx)), 0), min(int(max(ax, bx, cx)) + 2, wide)):
                px, py = x + 0.5, y + 0.5
                wb = ((px - ax) * (cy - ay) - (py - ay) * (cx - ax)) / area
                wc = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / area
                wa = 1.0 - wb - wc
                if wa < 0.0 or wb < 0.0 or wc < 0.0:
                    continue
                z = wa * at[a, 2] + wb * at[b, 2] + wc * at[c, 2]
                if z <= depth[y, x]:
                    continue
                u = wa * uv[a, 0] + wb * uv[b, 0] + wc * uv[c, 0]
                v = wa * uv[a, 1] + wb * uv[b, 1] + wc * uv[c, 1]
                seen = picture[int(v % 1.0 * ph) % ph, int(u % 1.0 * pw) % pw]
                if seen[3] < cut:
                    continue
                depth[y, x] = z
                for k in range(3):
                    colour[y, x, k] = seen[k]
                    normal[y, x, k] = wa * facing[a, k] + wb * facing[b, k] + wc * facing[c, k]
                colour[y, x, 3] = 1.0
                normal[y, x, 3] = wa * tone[a] + wb * tone[b] + wc * tone[c]


@njit(cache=True)
def openness(depth, reach):
    """Share of the sky in front of each sample that nearer boughs leave free."""
    high, wide = depth.shape
    free = np.ones((high, wide))
    for y in range(high):
        for x in range(wide):
            if depth[y, x] < -1e8:
                continue
            shut = 0.0
            for way in range(12):
                turn = way * math.tau / 12
                steep = 0.0
                for step in range(1, 9):
                    far = reach * (step / 8.0) ** 1.6
                    sx, sy = int(x + math.cos(turn) * far), int(y + math.sin(turn) * far)
                    if 0 <= sx < wide and 0 <= sy < high and depth[sy, sx] > -1e8:
                        steep = max(steep, min((depth[sy, sx] - depth[y, x]) / far, 3.0))
                # What stands over it hides more of the sky than what is under it.
                shut += steep / math.hypot(1.0, steep) * (1.0 - 0.55 * math.sin(turn))
            free[y, x] = 1.0 - shut / 12
    return free


def linear(colour):
    return np.where(colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4)


def screen(colour):
    return np.where(colour <= 0.0031308, colour * 12.92, 1.055 * colour ** (1 / 2.4) - 0.055)


def portrait(name, turn, size, pictures):
    wide, high = size * FINER, size * 2 * FINER
    colour, normal = np.zeros((high, wide, 4)), np.zeros((high, wide, 4))
    depth = np.full((high, wide), -1e9)
    parts = list(read_glb(TREES / f"{name}_LOD0.glb"))
    way = math.radians(turn)
    spin = np.array(
        [[math.cos(way), 0, math.sin(way)], [0, 1, 0], [-math.sin(way), 0, math.cos(way)]]
    )
    points = np.vstack([p[1] @ spin.T for p in parts])
    tall = points[:, 1].max()
    scale = min((high - 8 * FINER) / tall, (wide - 8 * FINER) / (2 * np.abs(points[:, 0]).max()))
    for material, at, facing, uv, tone, faces in parts:
        at = at @ spin.T * scale
        spot = np.column_stack([at[:, 0] + wide / 2, high - 2 - at[:, 1], at[:, 2]])
        picture = pictures["leaves" if material == "leaves" else "bark"]
        cut = 0.45 if material == "leaves" else 0.0
        open_ = tone[:, 1] if material == "leaves" else np.full(len(tone), 0.6)
        draw(spot, facing @ spin.T, uv, open_, faces, picture, cut, colour, normal, depth)
    normal[..., 3] = openness(depth, 0.16 * size * FINER)
    print(f"{name}@{turn}: {high / scale:.1f} m to the top of the cell, {tall:.1f} m tall")

    def shrink(values):
        return values.reshape(size * 2, FINER, size, FINER, -1).mean((1, 3))

    cover = shrink(colour[..., 3:])
    share = np.maximum(cover, 1e-4)
    face = normal[..., :3]
    face = face / np.maximum(np.linalg.norm(face, axis=2, keepdims=True), 1e-6)
    # A leaf that looks away shows its back, lit from the same side of the sky.
    face[..., 2] = np.abs(face[..., 2])
    seen = shrink(colour[..., :3] * colour[..., 3:]) / share
    facing = shrink(face * colour[..., 3:]) / share
    sky = shrink(normal[..., 3:] * colour[..., 3:])[..., 0] / share[..., 0]
    return seen, cover[..., 0], facing, sky, high / scale


def spread(values, cover):
    """Carries the colours past the edge, so that smaller pictures do not darken there."""
    known = cover > 0.02
    values = values * known[..., None]
    weight = known.astype(float)
    for _ in range(24):
        total, count = np.zeros_like(values), np.zeros_like(weight)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            total += np.roll(values, (dy, dx), (0, 1))
            count += np.roll(weight, (dy, dx), (0, 1))
        fresh = (weight == 0) & (count > 0)
        values[fresh] = total[fresh] / count[fresh][:, None]
        weight[fresh] = 1.0
    if (weight == 0).any():
        values[weight == 0] = values[known].mean(0)
    return values


def main():
    ask = argparse.ArgumentParser(description=__doc__)
    ask.add_argument("out")
    ask.add_argument("--size", type=int, default=256)
    told = ask.parse_args()
    pictures = {}
    for part in ("leaves", "bark"):
        read = Image.open(TREES / f"textures/tree_cedar_{part}.png").convert("RGBA")
        found = np.asarray(read, np.float64) / 255.0
        found[..., :3] = linear(found[..., :3])
        pictures[part] = found
    size = told.size
    sheet, facing = np.zeros((size * 4, size * 4, 4)), np.zeros((size * 4, size * 4, 3))
    metres = []
    for i, (name, turn) in enumerate(PORTRAITS):
        seen, cover, face, sky, tall = portrait(name, turn, size, pictures)
        metres.append(round(tall, 2))
        cell = np.s_[i // 4 * size * 2 : (i // 4 + 1) * size * 2, i % 4 * size : (i % 4 + 1) * size]
        sheet[cell] = np.dstack([screen(spread(seen, cover)), cover])
        about = np.dstack([face[..., 0] * 0.5 + 0.5, face[..., 1] * 0.5 + 0.5, sky])
        facing[cell] = spread(about, cover)
    Path(f"{told.out}.json").write_text(json.dumps({"metres": metres}) + "\n")
    for kind, values in (("albedo", sheet), ("normal", facing)):
        Image.fromarray((values.clip(0, 1) * 255 + 0.5).astype(np.uint8)).save(
            f"{told.out}_{kind}.png", optimize=True
        )


if __name__ == "__main__":
    main()
