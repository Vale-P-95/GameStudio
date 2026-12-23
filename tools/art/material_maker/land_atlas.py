"""Variants of the village atlas for the buildings of one land, with the same layout.

eight_vales (concepts 35 and 37): lacquer with chips and brush marks, deep aged timber, cleaved
blue slate and ashlar, warm ivory lime. cedar_deep (concept 36): red cedar with deep furrows,
split shakes, dark wet stone under thick moss, ochre daub.

Albedo and relief share the same height. Run after village_surfaces.py:
    python tools/art/material_maker/land_atlas.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <out_dir> <eight_vales|cedar_deep>
writes <out_dir>/<land>_kit_albedo.png and <land>_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from village_surfaces import LIT_CELL, band, carve, smooth, tone, veins


def rescale(part, rgb):
    """Moves the mean colour of `part` to `rgb` (sRGB 0..255), keeping its light and shade."""
    light = part.mean(-1, keepdims=True) / max(float(part.mean()), 1e-4)
    hue = part / np.maximum(part.mean(-1, keepdims=True), 1e-4)
    mean_hue = hue.reshape(-1, 3).mean(0)
    target = np.array(rgb, np.float32) / 255
    return target * light * (1 + (hue - mean_hue) * 0.5)


def mossy(rng, out, height, amount, colour=(86, 104, 44)):
    h, w = height.shape
    y = np.mgrid[0:h, 0:w][0] / h
    patch = band(rng, h, w, 120, 90) + band(rng, h, w, 24, 24) * 0.6 + smooth(0.55, 1.0, y) * 0.5
    moss = smooth(amount, amount + 0.4, patch + band(rng, h, w, 6, 6) * 0.35)
    tufts = band(rng, h, w, 5, 5)
    green = np.array(colour, np.float32) / 255 * (1 + tufts * 0.5)[..., None]
    green = tone(green, (150, 140, 62), np.clip(band(rng, h, w, 28, 28), 0, 1) * 0.6)
    out = out * (1 - np.clip(ndi.shift(moss, (7, 5), order=1) - moss, 0, 1) * 0.35)[..., None]
    out = out + (green - out) * (moss * 0.92)[..., None]
    return out, height + moss * (5.0 + tufts * 2.6)


def vale_timber(rng, part):
    """Aged dark timber, oiled: long grain, fine checks, pale rubbed arrises."""
    h, w = part.shape[:2]
    out = rescale(part, (104, 66, 46))
    grain = band(rng, h, w, 320, 3) * 0.7 + band(rng, h, w, 90, 2) * 0.5
    check = smooth(0.6, 0.85, band(rng, h, w, 200, 2.0)) * smooth(0.2, 0.7, band(rng, h, w, 300, 50))
    out = out * (1 + grain * 0.14 - check * 0.4)[..., None]
    out = tone(out, (60, 34, 24), smooth(0.2, 0.8, band(rng, h, w, 500, 70)) * 0.3)
    return out, grain * 1.1 - check * 3.5


def vale_lacquer(rng, part):
    """Paint and lacquer over wood (the strip the kit tints): brush marks, crazing and chips."""
    h, w = part.shape[:2]
    brush = band(rng, h, w, 180, 2.5) * 0.6 + band(rng, h, w, 40, 1.8) * 0.4
    chip = band(rng, h, w, 36, 16) + band(rng, h, w, 9, 6) * 0.5 + band(rng, h, w, 240, 90) * 0.6
    chipped = smooth(1.25, 1.33, chip)
    lip = smooth(1.12, 1.25, chip) * (1 - chipped)
    craze = veins(rng, h, w, 46, 0.2) * smooth(0.3, 0.8, band(rng, h, w, 200, 120))
    out = part * (1 + brush * 0.05 - craze * 0.14 + lip * 0.08)[..., None]
    bare = np.array((0.52, 0.46, 0.40), np.float32) * (1 + band(rng, h, w, 120, 2) * 0.25)[..., None]
    out = out + (bare - out) * (chipped * 0.9)[..., None]
    return out, brush * 0.5 + lip * 1.2 - chipped * 3.0 - craze * 0.8


def vale_stone(rng, part, warm):
    """Blue-grey rock that splits in layers, for ashlar and slate."""
    h, w = part.shape[:2]
    out = rescale(part, (148, 146, 148) if warm else (112, 124, 146))
    warp = band(rng, h, w, 120, 90) * 14 + band(rng, h, w, 20, 20) * 3
    row = np.mgrid[0:h, 0:w][0].astype(np.float32) + warp
    step = rng.uniform(34, 58)
    layer = np.floor(row / step).astype(int)
    lift = rng.uniform(-1, 1, layer.max() - layer.min() + 1)[layer - layer.min()]
    edge = np.clip(1 - ((row / step) % 1) * step / 5.0, 0, 1)
    out = out * (1 + lift * 0.07 - edge * 0.22)[..., None]
    out = tone(out, (196, 204, 214), np.clip(1 - np.abs(((row / step) % 1) * step - 8) / 4, 0, 1) * 0.3)
    rust = smooth(0.45, 0.8, band(rng, h, w, 70, 40)) * 0.3
    out = tone(out, (150, 112, 82), rust)
    return out, ndi.gaussian_filter(lift.astype(np.float32), 1.5) * 2.6 - edge * 2.4


def vale_lime(rng, part):
    """Ivory lime, smoother than the plains, with a soft green bloom low down."""
    h, w = part.shape[:2]
    y = np.mgrid[0:h, 0:w][0] / h
    out = part * np.array((1.0, 0.995, 0.93), np.float32)
    float_marks = band(rng, h, w, 46, 30)
    out = out * (1 + float_marks * 0.025)[..., None]
    bloom = smooth(0.7, 1.0, y + band(rng, h, w, 80, 50) * 0.16)
    out = tone(out, (132, 146, 100), bloom * 0.35)
    return out, float_marks * 0.9


def cedar_log(rng, part):
    """Red cedar: stringy bark ridges, deep furrows, moss along the underside."""
    h, w = part.shape[:2]
    out = rescale(part, (132, 70, 44))
    furrow = veins(rng, h // 1, w, 26, 0.5)
    furrow = ndi.gaussian_filter(furrow, (0.6, 3.0), mode="wrap")
    string = band(rng, h, w, 150, 2.5) * 0.7 + band(rng, h, w, 40, 1.8) * 0.5
    ridge = band(rng, h, w, 240, 9)
    out = out * (1 + string * 0.17 + ridge * 0.13 - furrow * 0.45)[..., None]
    silver = smooth(0.35, 0.85, band(rng, h, w, 260, 30))
    out = tone(out, (158, 138, 122), silver * 0.32)
    height = string * 1.6 + ridge * 2.6 - furrow * 4.0
    y = np.mgrid[0:h, 0:w][0] % 256
    low = smooth(196, 250, y + band(rng, h, w, 60, 20) * 34) * smooth(-0.1, 0.5, band(rng, h, w, 190, 60))
    green = np.array((80, 98, 40), np.float32) / 255 * (1 + band(rng, h, w, 4, 4) * 0.45)[..., None]
    out = out + (green - out) * (low * 0.85)[..., None]
    return out, height + low * 3.5


def cedar_shake(rng, part):
    """Split shake, the strip the kit tints: coarse open grain, splits and a silvered face."""
    h, w = part.shape[:2]
    out = part * np.array((1.07, 0.99, 0.88), np.float32)
    grain = band(rng, h, w, 110, 2.2) * 0.7 + band(rng, h, w, 36, 1.6) * 0.5
    split = smooth(0.62, 0.84, band(rng, h, w, 120, 2.4)) * smooth(0.1, 0.6, band(rng, h, w, 180, 40))
    broad = band(rng, h, w, 190, 60)
    out = out * (1 + grain * 0.15 + broad * 0.10 - split * 0.45)[..., None]
    out = tone(out, (214, 204, 190), smooth(0.3, 0.9, band(rng, h, w, 90, 40)) * 0.18)
    return out, grain * 2.0 + broad * 1.0 - split * 4.0


def cedar_stone(rng, part, warm):
    """Dark wet rock under moss. The second row is the one the kit tints (chimneys, moss
    cushions on the roofs): it keeps its brightness, or everything painted on it goes dull."""
    h, w = part.shape[:2]
    if not warm:
        wet = smooth(0.3, 0.9, band(rng, h, w, 80, 160))
        return part * (1 - wet * 0.08)[..., None], np.zeros((h, w), np.float32)
    out = rescale(part, (120, 112, 98))
    wet = smooth(0.2, 0.8, band(rng, h, w, 80, 160))
    out = out * (1 - wet * 0.18)[..., None]
    return mossy(rng, out, np.zeros((h, w), np.float32), 0.62)


def cedar_daub(rng, part):
    h, w = part.shape[:2]
    y = np.mgrid[0:h, 0:w][0] / h
    out = part * np.array((0.93, 0.82, 0.63), np.float32)
    straw = smooth(0.62, 0.86, band(rng, h, w, 14, 2))
    straw = np.maximum(straw, smooth(0.62, 0.86, band(rng, h, w, 2, 14)))
    out = tone(out, (214, 184, 112), straw * 0.35)
    moss = smooth(0.82, 1.02, y + band(rng, h, w, 60, 40) * 0.14 + band(rng, h, w, 8, 8) * 0.05)
    green = np.array((86, 100, 46), np.float32) / 255 * (1 + band(rng, h, w, 4, 4) * 0.4)[..., None]
    out = out + (green - out) * (moss * 0.8)[..., None]
    return out, straw * 1.2 + moss * 3.0


def cedar_end(rng, part):
    """Cut face of a red cedar log over the painted rings: deep heart, pale sapwood, checks."""
    h, w = part.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(x - w / 2, y - h / 2) / (w / 2 - 34) + band(rng, h, w, 40, 40) * 0.025
    wood = 1 - smooth(0.84, 0.9, r)
    light = part.mean(-1) / max(float(part[h // 4 : -h // 4, w // 4 : -w // 4].mean()), 1e-4)
    heart = np.array((150, 70, 46), np.float32) / 255
    sap = np.array((214, 160, 108), np.float32) / 255
    face = heart + (sap - heart) * smooth(0.55, 0.72, r)[..., None]
    rings = 0.5 + 0.5 * np.cos(r * 118 + band(rng, h, w, 60, 60) * 2.5)
    saw = band(rng, h, w, 3, 60)
    face = face * (light * (1 - rings * 0.14 + saw * 0.06))[..., None]
    out = part + (face - part) * wood[..., None]
    return out, (saw * 0.5 - rings * 0.7) * wood


def main(source, out_dir, land):
    albedo = np.asarray(Image.open(f"{source}/hp_village_kit_albedo.png").convert("RGB")).copy()
    normal = np.asarray(Image.open(f"{source}/hp_village_kit_relief.png").convert("RGB"))
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]
    lx, ly, side = LIT_CELL
    lit = albedo[ly : ly + side, lx : lx + side].copy()
    lit_normal = normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor]
    lit_normal = lit_normal.copy()

    def work(y0, x0, h, w, keep, recipe, *extra):
        part = albedo[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255
        out, height = recipe(np.random.default_rng(y0 * 11 + x0 + 5), part, *extra)
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
        carve(normal, y0, x0, height.astype(np.float32), factor, keep)

    vale = land == "eight_vales"
    for row in range(4):
        brown = row < 2
        recipe = (vale_timber if brown else vale_lacquer) if vale else (cedar_log if brown else cedar_shake)
        work(row * 256, 0, 256, 4096, 1.0, recipe)
    for k in range(16):
        work(1024 + (k // 8) * 512, (k % 8) * 512, 512, 512, 0.8,
             vale_stone if vale else cedar_stone, k < 8)
    work(2048, 0, 1024, 2048, 0.8, vale_lime if vale else cedar_daub)
    if not vale:  # the two cut ends of the logs
        work(3072, 2048, 512, 512, 1.0, cedar_end)
        work(3072, 2560, 512, 512, 1.0, cedar_end)

    albedo[ly : ly + side, lx : lx + side] = lit
    normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor] = lit_normal
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/{land}_kit_albedo.png")
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/{land}_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
