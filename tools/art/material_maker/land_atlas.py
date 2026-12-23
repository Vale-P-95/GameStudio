"""Variants of the village atlas for the buildings of one land, with the same layout.

eight_vales (concepts 35 and 37): lacquer with chips and brush marks, deep aged timber, cleaved
blue slate and ashlar, warm ivory lime. cedar_deep (concept 36): red cedar with deep furrows,
split shakes, dark wet stone under thick moss, ochre daub. narrows (concept 09): sea-worn timber,
peeling boat paint, lichened and barnacled stone, flaked salt-bloomed lime.

Albedo and relief share the same height. Run after village_surfaces.py:
    python tools/art/material_maker/land_atlas.py <dir with hp_village_kit_albedo.png and
    hp_village_kit_relief.png> <out_dir> <eight_vales|cedar_deep|narrows>
writes <out_dir>/<land>_kit_albedo.png and <land>_kit_relief.png.
"""

import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from village_surfaces import LIT_CELL, band, carve, facets, smooth, tone, veins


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


def narrows_timber(rng, part):
    """Sea-worn harbour timber: raised grey grain, long checks, tar runs and salt crust."""
    h, w = part.shape[:2]
    out = rescale(part, (112, 80, 58))
    grain = band(rng, h, w, 280, 2.6) * 0.7 + band(rng, h, w, 70, 1.8) * 0.5
    check = smooth(0.55, 0.8, band(rng, h, w, 240, 2.2)) * smooth(0.1, 0.6, band(rng, h, w, 260, 40))
    out = out * (1 + grain * 0.26 - check * 0.6)[..., None]
    bleach = smooth(0.1, 0.9, band(rng, h, w, 420, 60) + grain * 0.4)
    out = tone(out, (166, 152, 132), bleach * 0.45)
    tar = smooth(0.75, 1.05, band(rng, h, w, 150, 16) + band(rng, h, w, 260, 130) * 0.5)
    out = tone(out, (34, 24, 22), tar * 0.75)
    salt = smooth(0.9, 1.3, band(rng, h, w, 3.5, 3.5) + band(rng, h, w, 120, 80) * 0.6)
    out = tone(out, (214, 208, 192), salt * 0.7)
    return out, grain * 2.2 - check * 4.0 + salt * 0.8 + tar * 0.5


def narrows_end(rng, part):
    """Cut head of a harbour pile: rings bleached silver, split by the salt."""
    h, w = part.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    turn = np.arctan2(y - h / 2, x - w / 2)
    reach = np.hypot(y - h / 2, x - w / 2) / (w / 2)
    split = smooth(0.93, 0.995, np.cos(turn * 7 + band(rng, h, w, 60, 60) * 2.5))
    split = split * smooth(0.1, 0.45, reach) * smooth(0.9, 0.7, reach)
    grey = part.mean(-1, keepdims=True) * np.array((0.92, 0.87, 0.79), np.float32)
    out = part + (grey - part) * 0.72
    out = out * (0.86 + band(rng, h, w, 7, 7) * 0.08 - split * 0.5)[..., None]
    out = tone(out, (92, 104, 64), smooth(0.5, 1.1, band(rng, h, w, 40, 40)) * 0.35)
    return out, band(rng, h, w, 9, 9) * 0.8 - split * 4.0


def narrows_paint(rng, part):
    """Boat paint over planks (the strip the kit tints): brush marks, lifting flakes, grain."""
    h, w = part.shape[:2]
    grain = band(rng, h, w, 260, 2.4) * 0.6 + band(rng, h, w, 60, 1.8) * 0.4
    brush = band(rng, h, w, 90, 3.0)
    flake = band(rng, h, w, 46, 11) + band(rng, h, w, 9, 4) * 0.55 + band(rng, h, w, 300, 90) * 0.5
    bare = smooth(0.82, 0.92, flake)
    lip = smooth(0.66, 0.82, flake) * (1 - bare)
    out = part * (1 + brush * 0.05 + grain * 0.05 + lip * 0.12)[..., None]
    wood = np.array((0.47, 0.41, 0.35), np.float32) * (1 + grain * 0.3)[..., None]
    out = out + (wood - out) * (bare * 0.95)[..., None]
    return out, grain * 0.9 + brush * 0.3 + lip * 1.4 - bare * 2.6


def narrows_stone(rng, part, warm):
    """Harbour stone: pitted warm rubble with ochre lichen; the grey strip keeps its
    brightness for the roofs, with salt runs and barnacle crust."""
    h, w = part.shape[:2]
    if warm:
        out = rescale(part, (142, 116, 94))
    else:
        out = part * np.array((0.97, 0.99, 1.02), np.float32)
    hewn = facets(rng, h, w, 70, 0.08)
    face = np.clip(hewn / 3.0, -1, 1)
    pits = smooth(0.7, 1.0, band(rng, h, w, 6, 6))
    out = out * (1 + face * 0.2 + band(rng, h, w, 3, 3) * 0.09 - pits * 0.34)[..., None]
    run = smooth(0.4, 1.0, band(rng, h, w, 14, 160)) * smooth(0.0, 0.8, band(rng, h, w, 90, 90))
    out = tone(out, (200, 196, 182), run * 0.35)
    lichen = smooth(0.8, 1.05, band(rng, h, w, 34, 34) + band(rng, h, w, 7, 7) * 0.5)
    out = tone(out, (190, 154, 68) if warm else (176, 180, 156), lichen * 0.8)
    y = np.mgrid[0:h, 0:w][0] / h
    shell = smooth(1.05, 1.3, band(rng, h, w, 4.5, 4.5) + smooth(0.62, 1.0, y) * 0.8)
    out = tone(out, (206, 198, 178), shell * 0.75)
    return out, hewn - pits * 2.2 + lichen * 0.8 + shell * 2.4


def narrows_lime(rng, part):
    """Sea-house lime: trowel marks, flaked patches down to rubble, salt bloom and damp."""
    h, w = part.shape[:2]
    y = np.mgrid[0:h, 0:w][0] / h
    trowel = band(rng, h, w, 58, 24) * 0.7 + band(rng, h, w, 16, 9) * 0.3
    grit = band(rng, h, w, 2.5, 2.5)
    out = part * (1 + trowel * 0.11 + grit * 0.07)[..., None]
    patch = band(rng, h, w, 110, 70) + band(rng, h, w, 18, 14) * 0.2 + smooth(0.6, 1.0, y) * 0.6
    fallen = smooth(1.05, 1.11, patch)
    lip = smooth(0.92, 1.05, patch) * (1 - fallen)
    course = np.mgrid[0:h, 0:w][0] + band(rng, h, w, 60, 40) * 12
    joint = smooth(0.82, 0.96, np.abs(((course / 46.0) % 1.0) * 2 - 1))
    rubble = np.array((0.62, 0.72, 0.70), np.float32) * (1 + np.clip(facets(rng, h, w, 34, 0.08) / 3.0, -1, 1) * 0.2 - joint * 0.45)[..., None]
    crack = veins(rng, h, w, 90, 0.18) * smooth(0.4, 0.9, band(rng, h, w, 220, 160))
    out = out * (1 + lip * 0.1 - crack * 0.22)[..., None]
    out = out + (rubble - out) * fallen[..., None]
    bloom = smooth(0.35, 1.0, band(rng, h, w, 46, 70)) * smooth(0.45, 0.8, y)
    out = tone(out, (226, 224, 210), bloom * 0.3)
    damp = smooth(0.78, 1.0, y + band(rng, h, w, 90, 40) * 0.12)
    out = tone(out, (84, 92, 74), damp * 0.55)
    relief = trowel * 1.0 + grit * 0.25 + lip * 1.2 - fallen * 4.5 - joint * fallen * 2.0 - crack * 1.5
    return out, relief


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
    turn = np.arctan2(y - h / 2, x - w / 2)
    wobble = band(rng, h, w, 30, 30)
    ray = smooth(0.93, 1.0, np.cos(turn * 71 + wobble * 5)) * smooth(0.12, 0.35, r)
    ray = ray * smooth(-0.2, 0.7, band(rng, h, w, 46, 46))
    # the arcs the frame saw leaves, struck from far below the log
    pass_ = np.hypot(x - w * rng.uniform(0.2, 0.8), y - h * 2.6) + wobble * 3
    tooth = smooth(0.72, 1.0, np.cos(pass_ / 3.6)) * smooth(-0.3, 0.6, band(rng, h, w, 90, 60))
    grime = smooth(0.35, 1.0, band(rng, h, w, 90, 70) + (y / h - 0.6))
    face = face * (1 + ray * 0.16 - tooth * 0.11)[..., None]
    face = tone(face, (96, 66, 46), grime * 0.3)
    out = part + (face - part) * wood[..., None]
    ridge = band(rng, h, w, 9, 9) + np.cos(turn * 38 + wobble * 6) * 0.8
    bark = smooth(1.06, 1.11, r) * (1 - smooth(1.22, 1.3, r))
    out = out * (1 + ridge * bark * 0.22)[..., None]
    moss = smooth(0.7, 1.1, band(rng, h, w, 26, 26) + band(rng, h, w, 5, 5) * 0.4) * bark
    out = tone(out, (84, 104, 46), moss * 0.85)
    height = (saw * 0.5 - rings * 0.7 - tooth * 0.9 + ray * 0.4) * wood
    return out, height + (ridge * 2.6 + moss * 1.5) * bark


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

    timber, paint, stone, lime = {
        "eight_vales": (vale_timber, vale_lacquer, vale_stone, vale_lime),
        "cedar_deep": (cedar_log, cedar_shake, cedar_stone, cedar_daub),
        "narrows": (narrows_timber, narrows_paint, narrows_stone, narrows_lime),
    }[land]
    for row in range(4):
        work(row * 256, 0, 256, 4096, 1.0, timber if row < 2 else paint)
    for k in range(16):
        work(1024 + (k // 8) * 512, (k % 8) * 512, 512, 512, 0.8, stone, k < 8)
    work(2048, 0, 1024, 2048, 0.8, lime)
    ends = {"cedar_deep": cedar_end, "narrows": narrows_end}.get(land)
    if ends:  # the two cut ends of the logs
        work(3072, 2048, 512, 512, 1.0, ends)
        work(3072, 2560, 512, 512, 1.0, ends)


    albedo[ly : ly + side, lx : lx + side] = lit
    normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor] = lit_normal
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(albedo).save(f"{out_dir}/{land}_kit_albedo.png")
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{out_dir}/{land}_kit_relief.png")


if __name__ == "__main__":
    main(*sys.argv[1:4])
