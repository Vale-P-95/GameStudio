"""Building atlas of the Eight Vales: hand-painted surfaces in the layout of the village atlas.

Every kit piece wears it without a new UV (concepts 35 and 37). The faces of a piece only see a
small window of the atlas (about 0.2 to 0.8 m), so each region is painted with brush strokes of
that size: lacquer with dragged strokes and worn gold patches, deep red-brown beams, cleaved
blue slate that changes tone tile by tile, ivory lime with ochre stains and green damp.
    python tools/art/material_maker/atlas_eight_vales.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <surfaces dir> <out_dir>
writes <out_dir>/eight_vales_kit_albedo.png and eight_vales_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from surface_atlas import Surface, joint_offset, wrapped
from village_surfaces import LIT_CELL, band, carve, smooth, tone, veins


def strokes(rng, width, height, count, length, thick, lean=0.06, soft=1.0):
    """A layer of flat brush strokes, values -1..1 around 0, wrapping on both edges."""
    layer = Image.new("L", (width, height), 128)
    pen = ImageDraw.Draw(layer)
    for _ in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        run, wide = rng.uniform(*length), rng.uniform(*thick)
        turn = rng.normal(0, lean)
        ux, uy = np.cos(turn), np.sin(turn)
        value = int(rng.uniform(0, 255))
        for dx in (-width, 0, width):
            for dy in (-height, 0, height):
                cx, cy = x + dx, y + dy
                if not (-run < cx < width + run and -run < cy < height + run):
                    continue
                # a flat brush: blunt at the start, drawn out to a point at the end
                ax, ay = cx - ux * run / 2, cy - uy * run / 2
                bx, by = cx + ux * run / 2, cy + uy * run / 2
                nx, ny = -uy * wide / 2, ux * wide / 2
                pen.polygon(
                    [
                        (ax + nx, ay + ny),
                        (cx + nx * 1.1, cy + ny * 1.1),
                        (bx, by),
                        (cx - nx * 0.9, cy - ny * 0.9),
                        (ax - nx, ay - ny),
                    ],
                    fill=value,
                )
    out = np.asarray(layer, np.float32) / 127.5 - 1
    return ndi.gaussian_filter(out, soft, mode="wrap") if soft else out


def normalised(light, spread):
    """Zero-mean copy of a luminance with the given standard deviation."""
    return (light - light.mean()) / max(float(light.std()), 1e-4) * spread


def main(source, surfaces, out_dir):
    albedo = np.asarray(
        Image.open(f"{source}/hp_village_kit_albedo.png").convert("RGB")
    ).copy()
    normal = np.asarray(
        Image.open(f"{source}/hp_village_kit_relief.png").convert("RGB")
    )
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    village = albedo.copy()
    lx, ly, side = LIT_CELL

    def put(y0, x0, colour, bumps, height=None, keep=1.0):
        h, w = colour.shape[:2]
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(colour, 0, 1) * 255 + 0.5).astype(
            np.uint8
        )
        bh, bw = h // factor, w // factor
        normal[y0 // factor : y0 // factor + bh, x0 // factor : x0 // factor + bw] = (
            bumps
        )
        if height is not None:
            carve(normal, y0, x0, height.astype(np.float32), factor, keep)

    def old(y0, x0, h, w):
        return village[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255

    # Beams: deep red-brown cedar, oiled, with dragged strokes and honey lights.
    wood = Surface(surfaces, "wood_cedar").at(4096, 4096, factor, turned=True)
    start = joint_offset(wood[0], 256)
    for n, pick in enumerate((1, 6)):
        rng = np.random.default_rng(40 + n)
        top = start + pick * 256
        light = wrapped(wood[0], top, 0, 256, 4096).mean(-1)
        grain = np.clip(light / light.mean() - 1, -0.7, 0.8)
        long = strokes(rng, 4096, 256, 700, (200, 700), (5, 18), 0.025, 4.0)
        broad = strokes(rng, 4096, 256, 160, (150, 500), (30, 80), 0.05, 4)
        colour = (
            np.array((128, 72, 46), np.float32)
            / 255
            * (1 + grain * 0.75 + long * 0.22 + broad * 0.2)[..., None]
        )
        colour = tone(colour, (196, 128, 72), smooth(0.3, 0.9, long) * 0.45)
        colour = tone(colour, (62, 30, 34), smooth(0.3, 0.9, -broad) * 0.45)
        check = veins(rng, 256, 4096, 60, 0.12)
        check = ndi.gaussian_filter(check, (0.4, 5.0), mode="wrap")
        colour = colour * (1 - check * 0.5)[..., None]
        bumps = wrapped(wood[1], top // factor, 0, 256 // factor, 4096 // factor)
        put(n * 256, 0, colour, bumps, long * 1.3 + grain * 2.0 - check * 3.0)

    # Lacquer (the kit brings the colour): thick dragged coats, pale rubbed lights, dark
    # pooling, and patches worn through to warm gilded wood.
    paint = Surface(surfaces, "hp_painted").at(3072, 3072, factor, turned=True)
    start = joint_offset(paint[0], 256)
    level = float(old(512, 0, 512, 4096).mean())
    for n, pick in enumerate((2, 7)):
        rng = np.random.default_rng(60 + n)
        top, y0 = start + pick * 256, 512 + n * 256
        source_paint = wrapped(paint[0], top, 0, 256, 4096)
        light = source_paint.mean(-1)
        light = ndi.gaussian_filter(light, (2.0, 7.0), mode="wrap")
        flat = ndi.uniform_filter(light, (1, 700), mode="wrap")
        detail = np.clip((light - flat) / max(float(light.mean()), 1e-4), -0.5, 0.5)
        dragged = strokes(rng, 4096, 256, 520, (220, 900), (6, 22), 0.02, 1.5)
        broad = strokes(rng, 4096, 256, 220, (120, 420), (30, 90), 0.08, 5)
        boards = band(rng, 256, 4096, 260, 90)
        value = 1 + detail * 0.24 + dragged * 0.12 + broad * 0.06 + boards * 0.2
        colour = level * 0.93 * value[..., None] * np.ones(3, np.float32)
        colour = tone(colour, (255, 250, 232), smooth(0.45, 0.95, dragged) * 0.4)
        sheen = strokes(rng, 4096, 256, 260, (260, 800), (3, 8), 0.012, 1.2)
        colour = tone(colour, (255, 248, 226), smooth(0.45, 0.9, sheen) * 0.5)
        # warm in the lights, cool in the shade, as the painters of the concepts do
        colour = colour * (
            1 + np.clip(boards, -1, 1)[..., None] * np.array((0.07, 0.0, -0.07))
        )
        ragged = band(rng, 256, 4096, 170, 26) + band(rng, 256, 4096, 34, 9) * 0.45
        worn = smooth(1.28, 1.36, ragged)
        lip = smooth(1.14, 1.28, ragged) * (1 - worn)
        gilt = (
            np.array((0.98, 0.80, 0.46), np.float32)
            * (1 + detail * 0.7 + dragged * 0.15)[..., None]
        )
        colour = colour * (1 - lip * 0.16)[..., None]
        colour = colour + (gilt - colour) * (worn * 0.85)[..., None]
        bumps = wrapped(paint[1], top // factor, 0, 256 // factor, 4096 // factor)
        bumps = bumps * np.array((0.35, 0.35, 1.0), np.float32)
        put(y0, 0, colour, bumps, dragged * 0.6 + detail * 0.8 + lip * 1.2 - worn * 2.0)

    # Stone: blue slate and ashlar cleaved in facets; every face of the kit shows a window of
    # about a hundred pixels, so the tone turns at that size and each tile has its own.
    rock = Surface(surfaces, "rock_mountain").at(2048, 2048, factor)
    rock_light = rock[0].mean(-1)
    for k in range(16):
        y0, x0 = 1024 + (k // 8) * 512, (k % 8) * 512
        rng = np.random.default_rng(300 + k)
        top, left = (int(v) * factor for v in rng.integers(0, 2048 // factor, 2))
        light = wrapped(rock_light, top, left, 512, 512)
        facet = np.clip(light / rock_light.mean() - 1, -0.55, 0.6)
        lines = old(y0, x0, 512, 512).mean(-1)
        lines = np.clip(lines - ndi.gaussian_filter(lines, 6), -0.2, 0.2)
        # slates about a hand wide, each with its own tone and colour
        yy, xx = np.mgrid[0:512, 0:512]
        warp_x = xx + band(rng, 512, 512, 30, 30) * 14
        warp_y = yy + band(rng, 512, 512, 30, 30) * 14
        course = np.floor(warp_y / 85).astype(int) % 7
        column = np.floor((warp_x + course * 53) / 128).astype(int) % 5
        tile = course * 5 + column
        value = rng.uniform(-1, 1, 35)[tile]
        which = rng.integers(0, 5, 35)[tile]
        value = ndi.gaussian_filter(value, 2.0)
        fine = strokes(rng, 512, 512, 260, (40, 130), (5, 16), 0.12, 1.2)
        base = np.array((152, 146, 140) if k < 8 else (132, 148, 176), np.float32) / 255
        colour = (
            base
            * (1 + facet * 0.28 + value * 0.3 + fine * 0.11 + lines * 0.5)[..., None]
        )
        # azure, violet-grey and sea-green slates side by side
        for index, rgb, amount in (
            (1, (108, 164, 214), 0.34),
            (2, (132, 118, 150), 0.3),
            (3, (150, 136, 118), 0.28),
        ):
            colour = tone(
                colour,
                rgb,
                ndi.gaussian_filter((which == index).astype(float), 2) * amount,
            )
        # a pale stroke along the top of each slate, shadow under the one above
        inside = (warp_y % 85) / 85
        ragged = band(rng, 512, 512, 24, 5) * 0.05
        lit = smooth(0.2, 0.08, inside + ragged) * smooth(-0.3, 0.3, fine + 0.3)
        under = smooth(0.82, 0.97, inside + ragged)
        colour = tone(colour, (224, 232, 236), lit * 0.45)
        colour = colour * (1 - under * 0.28)[..., None]
        lichen = smooth(
            0.85, 1.05, band(rng, 512, 512, 22, 18) + band(rng, 512, 512, 4, 4) * 0.5
        )
        colour = tone(colour, (208, 196, 132), lichen * 0.6)
        height = facet * 1.6 + value * 0.8 + fine * 0.6 - under * 1.6 + lichen
        if k % 4 == 1:
            y = np.mgrid[0:512, 0:512][0] / 512
            moss = band(rng, 512, 512, 90, 70) + band(rng, 512, 512, 14, 14) * 0.5
            moss = smooth(0.55, 0.85, moss + smooth(0.55, 1.0, y) * 0.7)
            green = np.array((96, 122, 46), np.float32) / 255
            green = green * (1 + band(rng, 512, 512, 6, 6) * 0.6)[..., None]
            colour = colour + (green - colour) * (moss * 0.9)[..., None]
            height = height + moss * 3.0
        bumps = wrapped(
            rock[1], top // factor, left // factor, 512 // factor, 512 // factor
        )
        bumps = bumps * np.array((0.3, 0.3, 1.0), np.float32)
        put(y0, x0, colour, bumps, height, 0.8)

    # Walls: ivory lime floated by hand, ochre and rose stains, hairline cracks, fallen
    # patches from the village wall and the green damp of the vales at the foot.
    plaster = Surface(surfaces, "hp_plaster").at(1024, 1024, factor)
    rng = np.random.default_rng(17)
    mottle = np.tile(plaster[0].mean(-1), (1, 2))
    mottle = normalised(mottle, 0.035)
    before = old(2048, 0, 1024, 2048)
    cracks = before.mean(-1)
    cracks = np.clip(cracks - ndi.gaussian_filter(cracks, 9), -0.4, 0.1)
    trowel = strokes(rng, 2048, 1024, 1500, (40, 170), (14, 46), 0.5, 2.0)
    fine = strokes(rng, 2048, 1024, 2600, (10, 46), (3, 8), 0.8, 0.8)
    colour = (
        np.array((228, 222, 204), np.float32)
        / 255
        * (1 + mottle + trowel * 0.065 + fine * 0.025 + cracks * 1.3)[..., None]
    )
    broad = band(rng, 1024, 2048, 130, 110)
    colour = tone(colour, (212, 164, 92), smooth(0.15, 0.95, broad) * 0.24)
    colour = tone(
        colour, (200, 144, 120), smooth(0.4, 1.0, band(rng, 1024, 2048, 80, 90)) * 0.14
    )
    colour = tone(colour, (250, 244, 226), smooth(0.3, 0.95, -broad) * 0.5)
    run = smooth(0.35, 1.0, band(rng, 1024, 2048, 12, 130)) * smooth(
        0.0, 0.8, band(rng, 1024, 2048, 90, 90)
    )
    colour = tone(colour, (150, 128, 96), run * 0.28)
    patch = band(rng, 1024, 2048, 70, 45) + band(rng, 1024, 2048, 12, 10) * 0.28
    fallen = smooth(1.12, 1.18, patch)
    lip = smooth(0.98, 1.12, patch) * (1 - fallen)
    earth = (
        np.array((0.60, 0.46, 0.31), np.float32)
        * (1 + fine * 0.28 + trowel * 0.1)[..., None]
    )
    colour = colour * (1 + lip * 0.1)[..., None]
    colour = colour + (earth - colour) * (fallen * 0.9)[..., None]
    y = np.mgrid[0:1024, 0:2048][0] / 1024
    damp = smooth(0.68, 1.02, y + band(rng, 1024, 2048, 90, 45) * 0.15 + trowel * 0.04)
    colour = tone(colour, (122, 138, 90), damp * 0.6)
    village_bumps = normal[2048 // factor : 3072 // factor, : 2048 // factor].copy()
    bumps = village_bumps + np.tile(plaster[1], (1, 2, 1)) * np.array(
        (0.5, 0.5, 0), np.float32
    )
    put(
        2048,
        0,
        colour,
        bumps,
        trowel * 0.6 + fine * 0.2 + lip * 1.5 - fallen * 3.0 + damp * 0.3,
    )

    albedo[ly : ly + side, lx : lx + side] = village[ly : ly + side, lx : lx + side]
    normal[
        ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor
    ] = (
        np.asarray(
            Image.open(f"{source}/hp_village_kit_relief.png").convert("RGB"), np.float32
        )[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor]
        / 127.5
        - 1
    )
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/eight_vales_kit_albedo.png")
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/eight_vales_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
