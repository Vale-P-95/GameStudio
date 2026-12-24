"""Painted atlas of the house kit of Hollow Plains (fences, dry stone, hay, watchtower, rocks).

Same layout as hp_house_kit (tools/blender/hollow_plains_house_atlas.py), so no model or UV
changes. The vertex colour of these pieces is almost neutral, so the atlas carries the colour:
boards stay brown, the stones are grey ochre under the warm stone tint of the land.
    python tools/art/material_maker/atlas_house_kit.py <dir with hp_house_kit_albedo.png and
    hp_house_kit_normal.png> <surfaces dir> <out_dir>
writes hollow_plains_house_albedo.png (4096), _relief.png (2048) and _orm.png (1024).
"""

import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from atlas_hollow_plains import HUES, stones, straws
from atlas_orm import orm
from land_atlas import mossy, rescale
from surface_atlas import Surface, joint_offset, wrapped
from village_surfaces import band, carve, smooth, tone

# Honey-brown timber and golden-brown hay of the repeatable elements sheet of the concepts.
TIMBER = ((122, 76, 44), (112, 72, 44), (128, 80, 44), (116, 76, 48))
HAY = (170, 119, 62)
MOSS = (104, 108, 48)


def disc(surfaces):
    """The largest round log end of the wood_cut painting, as a square crop with its bark."""
    painting = Image.open(f"{surfaces}/surface_wood_cut_albedo.png").convert("RGB")
    small = np.asarray(painting.resize((1024, 1024)), np.float32)
    face = ndi.binary_opening(small[..., 0] > 140, iterations=2)
    labels, _ = ndi.label(ndi.binary_fill_holes(face))
    best = (0, None)
    for index, (rows, cols) in enumerate(ndi.find_objects(labels), 1):
        h, w = rows.stop - rows.start, cols.stop - cols.start
        area = int((labels[rows, cols] == index).sum())
        inside = rows.start > 8 and cols.start > 8 and rows.stop < 1016 and cols.stop < 1016
        if inside and 0.85 < h / w < 1.18 and area > 0.7 * h * w and area > best[0]:
            best = (area, (rows.start, cols.start, rows.stop, cols.stop))
    top, left, bottom, right = best[1]
    scale = painting.width / 1024
    cy, cx = (top + bottom) / 2 * scale, (left + right) / 2 * scale
    half = max(bottom - top, right - left) / 2 * scale * 1.1
    return painting.crop((int(cx - half), int(cy - half), int(cx + half), int(cy + half)))


def main(source, surfaces, out_dir):
    albedo = np.asarray(Image.open(f"{source}/hp_house_kit_albedo.png").convert("RGB")).copy()
    normal = np.asarray(Image.open(f"{source}/hp_house_kit_normal.png").convert("RGB"))
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    village = albedo.copy()

    def put(y0, x0, colour, bumps=None, height=None):
        h, w = colour.shape[:2]
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)
        if bumps is not None:
            bh, bw = h // factor, w // factor
            normal[y0 // factor : y0 // factor + bh, x0 // factor : x0 // factor + bw] = bumps
        if height is not None:
            carve(normal, y0, x0, height.astype(np.float32), factor, 1.0)

    def old(y0, x0, h, w):
        return village[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255

    # Poles and boards: eight different planks of the warm timber, each with its own brown,
    # a dark joint along both sides and pale rubbed arrises.
    colour, bumps = Surface(surfaces, "hp_timber").at(4096, 2048, factor)
    start = joint_offset(colour, 256)
    rows = np.arange(256, dtype=np.float32)
    edge = np.minimum(rows, 255 - rows)[:, None]
    for i in range(8):
        rng = np.random.default_rng(40 + i)
        top, left = start + (i % 8) * 256, (i % 2) * 2048
        plank = wrapped(colour, top, left, 256, 2048)
        relief = wrapped(bumps, top // factor, left // factor, 256 // factor, 2048 // factor)
        part = rescale(plank, TIMBER[i % 4])
        part = np.clip(part.mean((0, 1)) + (part - part.mean((0, 1))) * 1.12, 0, 1)
        grain = band(rng, 256, 2048, 240, 3)
        part = part * (1 + grain * 0.07 + band(rng, 256, 2048, 420, 90) * 0.08)[..., None]
        worn = (1 - smooth(10, 36, edge)) * smooth(-0.1, 0.6, band(rng, 256, 2048, 90, 20))
        part = tone(part, (214, 182, 136), worn * 0.34)
        part = part * (0.62 + 0.38 * smooth(0, 16, edge))[..., None]
        put((i // 2) * 256, (i % 2) * 2048, part, relief, grain * 0.8)

    # Stones: each square is one painted field stone, toned to the grey ochre of the boulders.
    stone = Surface(surfaces, "hp_fieldstone")
    boxes = stones(stone, 16)
    grit = Surface(surfaces, "rock_sandstone").at(2048, 2048, factor)
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(100 + k)
        scale = stone.albedo.width / 1024
        top, left, bottom, right = (int(v * scale) for v in boxes[k % len(boxes)])
        inset_y, inset_x = (bottom - top) // 9, (right - left) // 9
        box = (left + inset_x, top + inset_y, right - inset_x, bottom - inset_y)
        cut = stone.albedo.crop(box).resize((512, 512), Image.Resampling.LANCZOS)
        colour = np.asarray(cut, np.float32) / 255
        cut = stone.normal.crop(box).resize((512 // factor,) * 2, Image.Resampling.LANCZOS)
        bumps = np.asarray(cut, np.float32) / 127.5 - 1
        a, b = (int(v) for v in rng.integers(0, 1500, 2))
        fine = grit[0][a : a + 512, b : b + 512].mean(-1)
        fine = fine - ndi.gaussian_filter(fine, 9)
        colour = colour * (1 + fine * 0.6)[..., None]
        mean = old(y0, x0, 512, 512).mean((0, 1)) * np.array((0.64, 0.62, 0.58), np.float32)
        colour = rescale(colour, mean * 255) * (1 + HUES[(k * 5) % len(HUES)])
        chips = smooth(0.7, 0.95, band(rng, 512, 512, 7, 5))
        broad = band(rng, 512, 512, 150, 110)
        colour = colour * (1 - chips * 0.2 + broad * 0.1)[..., None]
        # broad painted light and shade, and darker arrises, so the stone reads from afar
        yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
        arris = np.minimum(np.minimum(xx, 511 - xx), np.minimum(yy, 511 - yy))
        arris = arris + band(rng, 512, 512, 40, 40) * 22
        colour = colour * (0.76 + 0.24 * smooth(40, 110, arris))[..., None]
        colour = colour.mean((0, 1)) + (colour - colour.mean((0, 1))) * 1.2
        height = fine * 6.0 - chips * 2.0
        if k % 3 == 2:  # pale lichen, as on the boulder of the concept sheet
            lichen = smooth(
                0.6, 0.85, band(rng, 512, 512, 28, 22) + band(rng, 512, 512, 5, 5) * 0.5
            )
            colour = tone(colour, (224, 222, 194), lichen * 0.7)
            height = height + lichen
        if k % 4 == 1:
            colour, moss = mossy(rng, colour, np.zeros((512, 512)), 0.95, MOSS)
            height = height + moss * 0.8
        bumps[..., :2] *= 0.7  # hewn faces, not crumpled paper
        put(y0, x0, colour, bumps, height)

    # Cloth of the scarecrow and earth core of the dry walls: same colour, plaster mottling.
    plaster = Surface(surfaces, "hp_plaster").at(1024, 1024, factor)
    light = np.tile(plaster[0].mean(-1), (1, 2))
    mottle = light / light.mean() - 1
    colour = old(2048, 0, 1024, 2048) * (1 + mottle * 0.9)[..., None]
    bumps = normal[2048 // factor : 3072 // factor, 0 : 2048 // factor].copy()
    bumps[..., :2] += np.tile(plaster[1][..., :2], (1, 2, 1)) * 0.6
    put(2048, 0, colour, bumps)

    # Hay: small painted bundles gone golden brown, with single straws laid over them.
    reed = Surface(surfaces, "hp_thatch").at(2048, 2048, factor)
    colour = rescale(reed[0][:1024], HAY)
    colour = np.clip(0.55 + (colour - 0.55) * 1.2, 0, 1)
    rng = np.random.default_rng(11)
    lit, shadow = straws(rng, 2048, 1024, 900)
    colour = colour * (1 - shadow * 0.4)[..., None]
    colour = tone(colour, (240, 202, 122), lit * 0.55)
    colour = tone(colour, (134, 92, 52), smooth(0.2, 0.9, band(rng, 1024, 2048, 140, 90)) * 0.28)
    put(3072, 0, colour, reed[1][: 1024 // factor], lit * 3.5 - shadow * 1.5)

    # Log ends: a painted cut with its rings and bark.
    end = disc(surfaces)
    for k, x0 in enumerate((2048, 2560)):
        cut = end.rotate(130 * k, Image.Resampling.BICUBIC).resize(
            (512, 512), Image.Resampling.LANCZOS
        )
        part = np.asarray(cut, np.float32) / 255
        yy, xx = np.mgrid[0:512, 0:512] - 255.5
        bark = smooth(228, 240, np.hypot(xx, yy).astype(np.float32))
        part = tone(part, (78, 54, 36), bark)
        light = part.mean(-1)
        rings = light - ndi.gaussian_filter(light, 6)
        part = rescale(part, old(3072, x0, 512, 512).mean((0, 1)) * 255)
        put(3072, x0, part, np.tile(np.array((0, 0, 1), np.float32), (256, 256, 1)), rings * 8)

    # Wicker and iron: their painted surfaces, at the colour they had.
    for name, y0, x0 in (("hp_wicker", 3072, 3584), ("hp_iron", 3584, 2048)):
        colour, bumps = Surface(surfaces, name).at(1024, 1024, factor)
        colour, bumps = colour[:512, :512], bumps[: 512 // factor, : 512 // factor]
        put(y0, x0, rescale(colour, old(y0, x0, 512, 512).mean((0, 1)) * 255), bumps)

    os.makedirs(out_dir, exist_ok=True)
    painted = Image.fromarray(albedo)
    painted.save(f"{out_dir}/hollow_plains_house_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    relief = Image.fromarray(data)
    relief.save(f"{out_dir}/hollow_plains_house_relief.png")
    packed = orm(painted, relief).resize((1024, 1024), Image.Resampling.LANCZOS)
    packed.save(f"{out_dir}/hollow_plains_house_orm.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
