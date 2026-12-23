"""Close-up finish of the village atlas, seen from Wren's height.

Runs after village_kit/atlas.py, relief.py and light.py and rewrites, in place, only the pixels
of the zones named below (same layout, so no model or UV changes):
  wood     8 strips: grain ridges, seasoning checks, knots, nail heads, edges worn pale
  stone    16 squares painted anew: chipped arrises, chisel strokes, pits, fissures, moss, lichen
  plaster  painted anew: trowel relief, fallen patches down to the rough undercoat,
           hairline cracks, rain streaks and damp rising from the foot of the wall
Albedo and relief come from the same height, so light and colour agree.

Usage: python tools/art/material_maker/village_surfaces.py <dir with hp_village_kit_albedo.png
and hp_village_kit_relief.png>
"""

import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

LIT_CELL = (2012, 1500, 72)  # x, y, side of the glowing cell that light.py paints


def band(rng, h, w, sx, sy):
    """Tileable noise in about -1..1 with features sx by sy pixels."""
    white = rng.standard_normal((h, w)).astype(np.float32)
    out = ndi.gaussian_filter(white, (sy / 2, sx / 2), mode="wrap")
    return np.clip(out / (out.std() * 2.5), -1, 1)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tone(colour, target, amount):
    return colour + (np.array(target, np.float32) / 255 - colour) * amount[..., None]


def veins(rng, h, w, size, wander):
    """Thin winding lines, 1 on the line: the borders between patches of noise."""
    n = band(rng, h, w, size, size) + band(rng, h, w, size / 5, size / 5) * wander
    gy, gx = np.gradient(n)
    return np.clip(1.4 - np.abs(n) / (np.hypot(gx, gy) + 1e-5), 0, 1)


def facets(rng, h, w, count, slope):
    """Broad hewn planes: irregular cells, each one tilted its own way, edges softly broken."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x = x + band(rng, h, w, 40, 40) * 22 + band(rng, h, w, 9, 9) * 5
    y = y + band(rng, h, w, 40, 40) * 22 + band(rng, h, w, 9, 9) * 5
    seeds = rng.uniform(0, (w, h), (count, 2))
    _, index = cKDTree(seeds).query(np.stack([x, y], -1))
    lift = rng.uniform(-1, 1, count) * slope * 9
    lean = rng.uniform(-1, 1, (count, 2)) * slope
    plane = (lift[index] + lean[index, 0] * (x - seeds[index, 0])
             + lean[index, 1] * (y - seeds[index, 1]))
    return ndi.gaussian_filter(plane.astype(np.float32), 3.0)


def wood(rng, colour):
    h, w = colour.shape[:2]
    ridges = band(rng, h, w, 260, 4) * 0.7 + band(rng, h, w, 70, 2.5) * 0.5
    checks = smooth(0.55, 0.8, band(rng, h, w, 150, 2.2)) * smooth(0.1, 0.6, band(rng, h, w, 260, 40))
    height = ridges * 1.3 - checks * 4.0 + band(rng, h, w, 3, 3) * 0.25
    colour = colour * (1 + ridges * 0.13 - checks * 0.45)[..., None]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(w * h // 90000):
        cx, cy = rng.uniform(40, w - 40), rng.uniform(50, h - 50)
        rx, ry = rng.uniform(14, 34), rng.uniform(8, 17)
        d = np.hypot((x - cx) / rx, (y - cy) / ry)
        knot = 1 - smooth(0.75, 1.1, d)
        rings = (0.5 + 0.5 * np.cos(d * 9)) * (1 - smooth(1.0, 2.2, d))
        colour *= (1 - knot * 0.38 - rings * 0.10)[..., None]
        height += knot * 1.6 - rings * 0.5
    for _ in range(w * h // 150000):
        cx, cy = rng.uniform(20, w - 20), rng.uniform(30, h - 30)
        d = np.hypot(x - cx, y - cy)
        head = 1 - smooth(5.5, 7.5, d)
        rust = (1 - smooth(8, 26, np.hypot(x - cx, (y - cy - 14) * 0.45))) * (1 - head)
        colour = tone(colour, (74, 60, 52), head * 0.9)
        colour = tone(colour, (120, 78, 48), rust * 0.35)
        colour = tone(colour, (214, 200, 176), head * smooth(0, 4, (cx - x) + (cy - y)) * 0.6)
        height += head * np.sqrt(np.clip(1 - (d / 7.5) ** 2, 0, 1)) * 3.5
    # the arrises of each plank: pale where hands and boots rub, dark where they are broken
    edge = np.minimum(y % 256, 255 - y % 256) + band(rng, h, w, 40, 14) * 9
    worn = (1 - smooth(8, 30, edge)) * smooth(-0.1, 0.5, band(rng, h, w, 90, 20))
    colour = tone(colour, (222, 204, 170), worn * 0.34)
    height -= (1 - smooth(6, 34, edge)) * 2.5
    return colour, height


def stone(rng, colour, k):
    """A dressed limestone block, painted anew around the mean colour of the old square."""
    h, w = colour.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    mean = colour.mean((0, 1))
    broken = band(rng, h, w, 34, 34) * 17 + band(rng, h, w, 9, 9) * 6
    # distance from the border of the square, which is the border of the stone face (margin 40)
    edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) - 40 + broken
    rim = 1 - smooth(2, 42, edge)
    broad = band(rng, h, w, 190, 130)
    medium = band(rng, h, w, 48, 40)
    hewn = facets(rng, h, w, (9, 6, 14, 8)[k % 4], 0.085)
    ledge = np.clip((hewn - ndi.gaussian_filter(hewn, 7)) / 1.6, -1, 1)
    strata = band(rng, h, w, 240, 12) * (k % 3 == 0)
    speck = smooth(0.55, 0.9, band(rng, h, w, 4, 4))
    fleck = smooth(0.5, 0.82, band(rng, h, w, 3, 3))
    pits = smooth(0.5, 0.85, band(rng, h, w, 8, 6))
    grain = band(rng, h, w, 1.6, 1.6)
    # short parallel strokes left by the mason's chisel
    angle = rng.uniform(-0.6, 0.6)
    turned = ndi.rotate(band(rng, h, w, 3, 22), np.degrees(angle), reshape=False, order=1, mode="wrap")
    chisel = turned * smooth(-0.1, 0.5, band(rng, h, w, 90, 90))
    fissure = veins(rng, h, w, 230, 0.12) * smooth(0.0, 0.45, band(rng, h, w, 260, 200))
    light = (1 + broad * 0.12 + medium * 0.07 + grain * 0.07 + chisel * 0.07
             + ledge * 0.12 + strata * 0.11 - speck * 0.09 - pits * 0.15 - fissure * 0.36)
    out = mean * light[..., None]
    out = tone(out, (196, 156, 112), np.clip(band(rng, h, w, 150, 110) - 0.15, 0, 1) * 0.45)
    out = tone(out, (148, 150, 156), np.clip(band(rng, h, w, 120, 160) - 0.2, 0, 1) * 0.40)
    out = tone(out, (240, 234, 220), fleck * 0.22)
    out = tone(out, (244, 232, 206), rim * smooth(-0.3, 0.4, band(rng, h, w, 60, 60)) * 0.50)
    height = (hewn + strata * 2.4 + broad * 4.0 + medium * 2.6 + chisel * 1.2 + grain * 0.45
              - rim * rim * 13.0 - pits * 2.6 - fissure * 4.0)
    if k % 4 == 1:  # moss gathered in a few hollows and along the foot
        patch = band(rng, h, w, 110, 80) + band(rng, h, w, 22, 22) * 0.6 + smooth(0.62, 0.95, y / h)
        moss = smooth(0.55, 1.0, patch + band(rng, h, w, 6, 6) * 0.35)
        tufts = band(rng, h, w, 5, 5)
        green = np.array((98, 108, 50), np.float32) / 255 * (1 + tufts * 0.45)[..., None]
        green = tone(green, (158, 152, 70), np.clip(band(rng, h, w, 30, 30), 0, 1) * 0.6)
        shadow = np.clip(ndi.shift(moss, (7, 5), order=1) - moss, 0, 1)
        out = out * (1 - shadow * 0.35)[..., None]
        green = green * (0.72 + 0.4 * np.clip(band(rng, h, w, 12, 12) + 0.5, 0, 1))[..., None]
        out += (green - out) * (moss * 0.92)[..., None]
        height += moss * (4.0 + tufts * 2.4)
    if k % 5 == 2:  # round pale lichen
        lichen = smooth(0.62, 0.72, band(rng, h, w, 20, 20) + band(rng, h, w, 4, 4) * 0.25)
        lichen *= smooth(0.1, 0.5, band(rng, h, w, 180, 180))
        out = tone(out, (190, 196, 164), lichen * 0.8)
        height += lichen * 0.9
    return out, height


def plaster(rng, colour):
    """Lime plaster painted anew. Image bottom is the foot of the wall."""
    h, w = colour.shape[:2]
    rows, cols = np.mgrid[0:h, 0:w]
    y = rows.astype(np.float32) / h
    mean = colour.mean((0, 1))
    # the part of the zone that the kit reuses for hanging cloth must stay clean
    cloth = ((cols > 70) & (cols < 915) & (rows > 195) & (rows < 830)).astype(np.float32)
    sound = 1 - ndi.gaussian_filter(cloth, 14)
    trowel = band(rng, h, w, 120, 60) * 3.0 + band(rng, h, w, 34, 24) * 1.2
    sand = band(rng, h, w, 2.5, 2.5)
    patch = (band(rng, h, w, 210, 150) + band(rng, h, w, 40, 40) * 0.45
             + band(rng, h, w, 10, 10) * 0.12 + smooth(0.6, 1.0, y) * 0.35)
    fallen = smooth(0.80, 0.83, patch) * sound
    lip = smooth(0.73, 0.80, patch) * (1 - fallen) * sound
    rubble = band(rng, h, w, 18, 14) + band(rng, h, w, 6, 6) * 0.5
    height = trowel + sand * 0.55 + lip * 1.5 - fallen * (9.0 - rubble * 3.0)
    cracks = (veins(rng, h, w, 260, 0.14) * smooth(0.15, 0.55, band(rng, h, w, 400, 300))
              + veins(rng, h, w, 80, 0.16) * smooth(0.55, 0.9, band(rng, h, w, 200, 200)))
    cracks = np.clip(cracks, 0, 1) * (1 - fallen) * sound
    height -= cracks * 2.6
    light = (1 + sand * 0.045 + band(rng, h, w, 90, 90) * 0.055 + band(rng, h, w, 320, 220) * 0.05
             + np.clip(trowel / 6, -1, 1) * 0.02 - cracks * 0.32)
    out = mean * light[..., None]
    under = np.array((168, 152, 128), np.float32) / 255 * (1 + rubble * 0.22 + sand * 0.12)[..., None]
    out += (under - out) * (fallen * 0.92)[..., None]
    out = tone(out, (250, 246, 236), lip * 0.40)
    streaks = smooth(0.35, 0.85, band(rng, h, w, 14, 200)) * (1 - smooth(0.1, 0.65, y))
    out = tone(out, (150, 134, 112), streaks * 0.16 * sound)
    damp = smooth(0.70, 1.0, y + band(rng, h, w, 70, 50) * 0.10)
    out = tone(out, (136, 124, 92), damp * 0.42 * sound)
    return out, height


def carve(normal, y0, x0, height, factor, keep):
    """Adds the slopes of `height` (atlas pixels) to the relief, which is `factor` times smaller."""
    h, w = height.shape[0] // factor, height.shape[1] // factor
    small = height.reshape(h, factor, w, factor).mean((1, 3)) / factor
    part = normal[y0 // factor : y0 // factor + h, x0 // factor : x0 // factor + w]
    gy, gx = np.gradient(small)
    z = np.maximum(part[..., 2], 0.2)
    a = part[..., 0] / z * keep - gx
    b = part[..., 1] / z * keep + gy  # green upwards (OpenGL)
    k = 1 / np.sqrt(a * a + b * b + 1)
    part[..., 0], part[..., 1], part[..., 2] = a * k, b * k, k


def main(folder):
    albedo = np.asarray(Image.open(f"{folder}/hp_village_kit_albedo.png").convert("RGB"))
    normal = np.asarray(Image.open(f"{folder}/hp_village_kit_relief.png").convert("RGB"))
    albedo = albedo.copy()
    normal = normal.astype(np.float32) / 127.5 - 1
    factor = albedo.shape[0] // normal.shape[0]

    def work(y0, x0, h, w, keep, recipe, *extra):
        part = albedo[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255
        colour, height = recipe(np.random.default_rng(y0 * 7 + x0 + 3), part, *extra)
        albedo[y0 : y0 + h, x0 : x0 + w] = (np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)
        carve(normal, y0, x0, height.astype(np.float32), factor, keep)

    lx, ly, side = LIT_CELL
    lit = albedo[ly : ly + side, lx : lx + side].copy()
    lit_normal = normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor]
    lit_normal = lit_normal.copy()
    for row in range(4):
        work(row * 256, 0, 256, 4096, 1.0, wood)
    for k in range(16):
        work(1024 + (k // 8) * 512, (k % 8) * 512, 512, 512, 0.0, stone, k)
    work(2048, 0, 1024, 2048, 0.0, plaster)
    albedo[ly : ly + side, lx : lx + side] = lit
    normal[ly // factor : (ly + side) // factor, lx // factor : (lx + side) // factor] = lit_normal
    Image.fromarray(albedo).save(f"{folder}/hp_village_kit_albedo.png")
    data = np.clip((normal + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(data).save(f"{folder}/hp_village_kit_relief.png")


if __name__ == "__main__":
    main(sys.argv[1])
