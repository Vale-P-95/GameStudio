"""Streets seen from Wren's height, as tileable Terrain3D layers (4096 px, numpy).

Layers and the concepts they follow:
  hp_paving  warm cream flagstones with worn edges, moss and dry earth in the joints
             (hollow-plains-insieme-piazza-mercato, 08-scrivenhold-mercato)
  cobble     rows of rounded granite setts, polished tops (07-scrivenhold-viale)
  dirt       packed earth of tracks and yards: embedded pebbles, dry cracks, trodden straw
             (hollow-plains); the cart ruts are drawn by the terrain shader
  gravel     loose stones of two sizes over sandy earth

Writes terrain_<name>_albedo.png (RGB, height in alpha) and terrain_<name>_normal.png
(OpenGL normal, roughness in alpha), the pair Terrain3D reads. The mean colour of each layer
stays where the lands expect it, so their tints keep working.

Usage: python tools/art/material_maker/street_materials.py <out_dir> [names]
"""

import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import gorge_materials as gm  # noqa: E402

SIZE = gm.SIZE = 4096

# mean albedo (sRGB) the tints of the lands were tuned on
MEANS = {
    "hp_paving": (176, 160, 134),
    "cobble": (140, 130, 116),
    "dirt": (118, 95, 77),
    "gravel": (138, 127, 108),
}


def rgb(code):
    return np.array([int(code[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def pick(ident, colours, seed):
    """One colour of the list for each cell."""
    table = np.stack([rgb(c) for c in colours])
    which = np.random.default_rng(seed).integers(0, len(colours), ident.max() + 1)
    return table[which][ident]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def pebbles(n, seed, share, size):
    """Rounded stones scattered on an n by n grid: (dome 0..1, cell id)."""
    _, ident, off = gm.cells(n, n, seed, gm.noise(40, 40, seed + 1) * 0.25 / n,
                             gm.noise(40, 40, seed + 2) * 0.25 / n)
    radius = size * (1 + 0.6 * gm.per_cell(ident, seed + 3))
    turn = gm.per_cell(ident, seed + 4, 0, np.pi)
    u = off[..., 0] * np.cos(turn) + off[..., 1] * np.sin(turn)
    v = off[..., 1] * np.cos(turn) - off[..., 0] * np.sin(turn)
    r = np.hypot(u, v * 1.45) / radius
    present = gm.per_cell(ident, seed + 5, 0, 1) < share
    return np.sqrt(np.clip(1 - r * r, 0, 1)) * present, ident


def hp_paving():
    warp_x = gm.noise(220, 220, 1) * 0.030 + gm.noise(60, 60, 2) * 0.008
    warp_y = gm.noise(220, 220, 3) * 0.030 + gm.noise(60, 60, 4) * 0.008
    edge, ident, off = gm.cells(9, 9, 5, warp_x, warp_y, 0.85)
    chip = gm.noise(34, 34, 6) * 0.035 + gm.noise(11, 11, 7) * 0.014
    gap = 0.055 + gm.noise(500, 500, 8) * 0.025 + chip
    stone = smooth(gap, gap + 0.018, edge)
    bevel = np.sqrt(np.clip((edge - gap) / 0.17, 0, 1))

    colour = pick(ident, ["#D9C7A2", "#CBB691", "#BDAC93", "#E3D4B1", "#B6A189", "#CDB189",
                          "#AFA79A", "#D6BE96"], 9)
    mottle = gm.noise(150, 150, 10) * 0.6 + gm.noise(45, 45, 11) * 0.4
    colour = colour * (1 + mottle[..., None] * 0.11)
    colour = mix(colour, rgb("#A98E6C"), smooth(0.25, 0.8, gm.noise(90, 130, 12)) * 0.55)
    colour *= (1 + gm.noise(5, 5, 13) * 0.07 + gm.noise(2, 2, 14) * 0.05)[..., None]
    pits = smooth(0.55, 0.9, gm.noise(6, 6, 15))
    colour *= (1 - pits * 0.22)[..., None]
    # hairline cracks across some of the stones
    fine, _, _ = gm.cells(14, 14, 16, gm.noise(90, 90, 17) * 0.009, gm.noise(90, 90, 18) * 0.009)
    crack = (1 - smooth(0.004, 0.016, fine)) * smooth(0.15, 0.55, gm.noise(300, 300, 19)) * stone
    colour *= (1 - crack * 0.38)[..., None]
    # feet have polished the rim light; the rim against the joint is shaded
    rim = stone * (1 - smooth(0.04, 0.12, edge - gap))
    colour = mix(colour, rgb("#F0E4C6"), rim * smooth(-0.1, 0.6, gm.noise(70, 70, 20)) * 0.45)

    earth = gm.ramp(gm.unit(gm.noise(9, 9, 21) + gm.noise(40, 40, 22)),
                    [(0, "#4E3D2C"), (0.6, "#7C6648"), (1, "#A38C66")])
    grit, _ = pebbles(150, 23, 0.35, 0.36)
    earth = mix(earth, rgb("#BBAA8A"), np.clip(grit * 1.4, 0, 1))
    tufts = gm.noise(7, 7, 30) * 0.5 + gm.noise(3, 3, 31) * 0.5
    moss = smooth(0.05, 0.40, gm.noise(260, 260, 32) + gm.noise(60, 60, 33) * 0.5)
    green = gm.ramp(gm.unit(tufts), [(0, "#3F4A22"), (0.55, "#6F7C34"), (1, "#A5A657")])
    earth = mix(earth, green, moss)
    colour = mix(earth, colour, stone)
    # moss creeps a little onto the stones
    creep = moss * stone * (1 - smooth(0.02, 0.09, edge - gap)) * smooth(-0.2, 0.4, tufts)
    colour = mix(colour, green, creep * 0.85)

    tilt = off[..., 0] * gm.per_cell(ident, 24) + off[..., 1] * gm.per_cell(ident, 25)
    top = (0.62 + bevel * 0.26 + tilt * 0.10 + gm.per_cell(ident, 26) * 0.05
           + gm.noise(70, 70, 27) * 0.045 + gm.noise(8, 8, 28) * 0.012
           - pits * 0.02 - crack * 0.04)
    low = 0.34 + grit * 0.10 + moss * (0.12 + tufts * 0.09) + gm.noise(6, 6, 29) * 0.03
    height = low + (top - low) * stone + creep * 0.05
    rough = 0.96 - stone * (0.18 + rim * 0.06) + creep * 0.18
    return colour, height, rough, 60.0


def cobble():
    rows, per_row = 36, 28
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) / SIZE
    # the courses waver as laid by hand
    v = (y + gm.noise(700, 700, 40) * 0.010 + gm.noise(120, 120, 41) * 0.0022) * rows
    u = (x + gm.noise(500, 500, 42) * 0.006 + gm.noise(90, 90, 43) * 0.0020) * per_row
    row = np.floor(v).astype(int) % rows
    rng = np.random.default_rng(44)
    u = u + rng.uniform(0, 1, rows).astype(np.float32)[row]
    col = np.floor(u).astype(int)
    # joints along the row move by up to a third of a sett
    shift = rng.uniform(-0.3, 0.3, (rows, per_row)).astype(np.float32)
    fu = u - col
    left = shift[row, col % per_row]
    right = 1 + shift[row, (col + 1) % per_row]
    col = np.where(fu < left, col - 1, np.where(fu >= right, col + 1, col))
    fu = u - col
    left = shift[row, col % per_row]
    right = 1 + shift[row, (col + 1) % per_row]
    ident = row * per_row + col % per_row
    wide = (right - left) * (SIZE / per_row)
    tall = SIZE / rows
    du = np.minimum(fu - left, right - fu) * (SIZE / per_row)
    fv = v - np.floor(v)
    dv = np.minimum(fv, 1 - fv) * tall
    # rounded corners: distance to a rectangle with the corners cut by a circle
    corner = 30.0
    a = np.clip(corner - du, 0, None)
    b = np.clip(corner - dv, 0, None)
    inside = np.where((a > 0) & (b > 0), corner - np.hypot(a, b), np.minimum(du, dv))
    inside = inside + gm.noise(26, 26, 45) * 3.0 + gm.noise(8, 8, 46) * 1.4
    gap = 5.5 + gm.noise(300, 300, 47) * 2.0
    stone = smooth(gap, gap + 3.0, inside)
    bevel = np.sqrt(np.clip((inside - gap) / 34.0, 0, 1))

    colour = pick(ident, ["#8E8981", "#7D7A76", "#9C948A", "#6F6E70", "#A39787", "#857B70"], 48)
    colour = colour * (1 + (gm.noise(60, 60, 49) * 0.10 + gm.noise(4, 4, 50) * 0.11
                            + gm.noise(2, 2, 51) * 0.06)[..., None])
    speck = smooth(0.5, 0.85, gm.noise(5, 5, 52))
    colour = mix(colour, rgb("#C9C2B4"), speck * 0.35)
    dark = smooth(0.55, 0.85, gm.noise(4, 4, 53))
    colour = colour * (1 - dark[..., None] * 0.28)
    polish = smooth(0.45, 0.95, bevel)
    colour = colour * (1 + polish[..., None] * 0.07)

    joint = gm.ramp(gm.unit(gm.noise(10, 10, 54) + gm.noise(3, 3, 55)),
                    [(0, "#221C16"), (0.7, "#4B3F30"), (1, "#75664C")])
    moss = smooth(0.30, 0.60, gm.noise(400, 400, 56) + gm.noise(50, 50, 57) * 0.5)
    joint = mix(joint, rgb("#55622C"), moss * 0.8)
    colour = mix(joint, colour, stone)

    across = (fu - (left + right) / 2) * wide / tall
    tilt = across * gm.per_cell(ident, 58) + (fv - 0.5) * gm.per_cell(ident, 59)
    top = (0.55 + bevel * 0.34 + tilt * 0.09 + gm.per_cell(ident, 60) * 0.06
           + gm.noise(20, 20, 61) * 0.02 + gm.noise(4, 4, 62) * 0.006)
    low = 0.30 + gm.noise(5, 5, 63) * 0.04 + moss * 0.08
    height = low + (top - low) * stone
    rough = 0.95 - stone * (0.25 + polish * 0.20 - speck * 0.05)
    return colour, height, rough, 75.0


def dirt():
    broad = gm.noise(600, 600, 70)
    mid = gm.noise(130, 130, 71)
    grain = gm.noise(7, 7, 72) * 0.6 + gm.noise(2, 2, 73) * 0.4
    colour = gm.ramp(gm.unit(broad * 0.5 + mid * 0.5 + grain * 0.45),
                     [(0, "#55402F"), (0.45, "#765F4B"), (0.8, "#8F785F"), (1, "#A99276")])
    crumbs, _ = pebbles(130, 74, 0.55, 0.42)
    colour = colour * (1 + crumbs[..., None] * 0.14)
    small, small_id = pebbles(52, 80, 0.20, 0.28)
    large, large_id = pebbles(17, 90, 0.22, 0.27)
    stones = ["#998870", "#847360", "#725F4C", "#A5937A", "#685543"]
    s_on = smooth(0.05, 0.35, small)
    l_on = smooth(0.05, 0.30, large)
    lit = (1 + gm.noise(9, 9, 91) * 0.12)[..., None]
    colour = mix(colour, pick(small_id, stones, 81) * lit, s_on)
    colour = mix(colour, pick(large_id, stones, 92) * lit, l_on)
    # the earth darkens where it meets a stone
    halo = np.clip(smooth(0.0, 0.05, large) - l_on, 0, 1)
    colour = colour * (1 - halo[..., None] * 0.3)
    fine, _, _ = gm.cells(11, 11, 93, gm.noise(70, 70, 94) * 0.02, gm.noise(70, 70, 95) * 0.02)
    crack = ((1 - smooth(0.006, 0.035, fine)) * smooth(0.0, 0.45, gm.noise(350, 350, 96))
             * (1 - s_on) * (1 - l_on))
    colour = colour * (1 - crack[..., None] * 0.42)
    # trodden straw lying two ways
    straw = np.zeros_like(broad)
    row, column = np.mgrid[0:SIZE, 0:SIZE]
    for sx, sy, seed, lean in ((46, 2, 97, 1), (30, 2, 98, -2)):
        # shearing by whole turns keeps the layer tileable
        lines = smooth(0.62, 0.86, gm.noise(sx, sy, seed)[(row + column * lean) % SIZE, column])
        straw = np.maximum(straw, lines * smooth(0.25, 0.6, gm.noise(170, 170, seed + 10)))
    colour = mix(colour, rgb("#C6A96E"), straw * 0.75 * (1 - l_on))
    height = (0.42 + broad * 0.06 + mid * 0.05 + grain * 0.025 + crumbs * 0.04 + small * 0.14
              + large * 0.28 - crack * 0.07 + straw * 0.02)
    rough = 0.96 - (s_on + l_on) * 0.12
    return colour, height, rough, 55.0


def gravel():
    base = gm.ramp(gm.unit(gm.noise(300, 300, 100) + gm.noise(6, 6, 101) * 0.8),
                   [(0, "#5B4C3C"), (0.6, "#877660"), (1, "#A99780")])
    colour = base
    height = 0.30 + gm.noise(5, 5, 102) * 0.03 + gm.noise(200, 200, 103) * 0.04
    cover = np.zeros_like(height)
    stones = ["#A89C88", "#8F8575", "#B9AB92", "#77706A", "#9D866C", "#C4BBA9"]
    for n, share, size, tall, seed in ((110, 0.8, 0.50, 0.16, 110), (56, 0.55, 0.46, 0.30, 120),
                                       (24, 0.18, 0.34, 0.44, 130)):
        dome, ident = pebbles(n, seed, share, size)
        on = smooth(0.05, 0.25, dome)
        face = pick(ident, stones, seed + 8) * (1 + gm.noise(8, 8, seed + 9) * 0.13)[..., None]
        shadow = np.clip(smooth(0.0, 0.04, np.roll(dome, (14, 8), (0, 1))) - on, 0, 1)
        colour = colour * (1 - shadow[..., None] * 0.30)
        level = 0.30 + dome * tall
        above = on * (level > height)
        colour = mix(colour, face * (0.86 + dome[..., None] * 0.2), above)
        height = np.where(above > 0.5, level, height)
        cover = np.maximum(cover, above)
    rough = 0.96 - cover * 0.14
    return colour, height, rough, 65.0


RECIPES = {"hp_paving": hp_paving, "cobble": cobble, "dirt": dirt, "gravel": gravel}


def save(out, name, colour, height, rough, strength):
    colour = np.clip(colour * (np.array(MEANS[name], np.float32) / 255
                               / colour.reshape(-1, 3).mean(0)), 0, 1)
    normal = gm.normal_of(height, strength) * 0.5 + 0.5
    for kind, three, alpha in (("albedo", colour, np.clip(height, 0, 1)),
                               ("normal", normal, np.clip(rough, 0, 1))):
        data = np.dstack([three, alpha])
        image = Image.fromarray((data * 255 + 0.5).astype(np.uint8), "RGBA")
        image.save(os.path.join(out, "terrain_%s_%s.png" % (name, kind)))


if __name__ == "__main__":
    target = sys.argv[1]
    os.makedirs(target, exist_ok=True)
    for name in sys.argv[2:] or RECIPES:
        save(target, name, *RECIPES[name]())
        print("wrote", name, flush=True)
