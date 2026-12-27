"""Surfaces of the Narrows fishing village: coral plaster, sea slate, coast flags, salt crust,
verdigris copper, fish net (alpha) and the painted wave frieze.

No image credits: the albedo and height sources are painted here with numpy (periodic by
construction) or recombined from the existing paintings (painted/), then a Material Maker graph
per surface builds the normal map (+Y, Godot 4 Standard export). Fixed seeds: reproducible.

Usage:
  python tools/art/material_maker/narrows_materials.py <work_dir> [names]
      [--godot <godot binary>] [--mm <material-maker project>] [--sheet <contact.jpg>]
Writes surface_<name>_{albedo,normal}.png and surface_<name>_<variant>_albedo.jpg into
assets/art/environments/materials/surfaces/. Needs numpy, Pillow and, headless, xvfb-run.
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from grade import load, patches, saturation, seam, toward  # noqa: E402
from ptex import Graph  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MATERIALS = os.path.join(ROOT, "assets", "art", "environments", "materials")
PAINTED = os.path.join(MATERIALS, "painted")
OUT = os.path.join(MATERIALS, "surfaces")

# name: (export px, metres per tile, normal strength, roughness, metallic)
SPECS = {
    "coral_plaster": (4096, 4, 0.35, 1.0, 0.0),
    "sea_slate": (4096, 4, 0.60, 0.95, 0.0),
    "flag_coast": (4096, 6, 0.45, 1.0, 0.0),
    "salt_crust": (2048, 2, 0.40, 0.85, 0.0),
    "copper_dome": (4096, 4, 0.40, 0.75, 0.5),
    "fish_net": (2048, 1, 0.45, 1.0, 0.0),
    "wave_frieze": (4096, 2, 0.20, 1.0, 0.0),
}


def save_exr(a, path):
    """Uncompressed float EXR: an 8-bit height map leaves contour lines in the normal map."""
    h, w = a.shape

    def attr(name, kind, data):
        return name.encode() + b"\0" + kind.encode() + b"\0" + struct.pack("<i", len(data)) + data

    channels = b"".join(c + b"\0" + struct.pack("<iiii", 2, 0, 1, 1) for c in (b"B", b"G", b"R")) + b"\0"
    box = struct.pack("<4i", 0, 0, w - 1, h - 1)
    head = (struct.pack("<ii", 20000630, 2) + attr("channels", "chlist", channels)
            + attr("compression", "compression", b"\0") + attr("dataWindow", "box2i", box)
            + attr("displayWindow", "box2i", box) + attr("lineOrder", "lineOrder", b"\0")
            + attr("pixelAspectRatio", "float", struct.pack("<f", 1))
            + attr("screenWindowCenter", "v2f", struct.pack("<2f", 0, 0))
            + attr("screenWindowWidth", "float", struct.pack("<f", 1)) + b"\0")
    length, start = w * 4 * 3, len(head) + 8 * h
    with open(path, "wb") as f:
        f.write(head + np.array([start + i * (length + 8) for i in range(h)], "<u8").tobytes())
        for y in range(h):
            f.write(struct.pack("<ii", y, length) + np.tile(a[y].astype("<f4"), 3).tobytes())


def rgb(hexcolor):
    return np.array([int(hexcolor[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


# Periodic painting primitives -------------------------------------------------------------
def vnoise(size, cells, seed):
    """Periodic smooth value noise 0..1 with `cells` lattice cells across the tile."""
    lattice = np.random.default_rng(seed).random((cells, cells)).astype(np.float32)
    t = np.arange(size, dtype=np.float32) * cells / size
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    j = (i + 1) % cells
    a = lattice[i][:, i] * (1 - f) + lattice[i][:, j] * f
    b = lattice[j][:, i] * (1 - f) + lattice[j][:, j] * f
    return a * (1 - f[:, None]) + b * f[:, None]


def fbm(size, cells, seed, octaves=4, gain=0.55):
    out = np.zeros((size, size), dtype=np.float32)
    total, w = 0.0, 1.0
    for o in range(octaves):
        out += w * vnoise(size, cells * 2 ** o, seed + 101 * o)
        total += w
        w *= gain
    return out / total


def step(x, edge, soft):
    t = np.clip((x - edge) / soft + 0.5, 0, 1)
    return t * t * (3 - 2 * t)


def mix(img, color, mask):
    return img + (np.asarray(color, dtype=np.float32) - img) * mask[..., None]


def strokes(size, count, length, width, seed, angle=0.6, spread=0.5):
    """Field of flat brush dabs (-1..1, mean about 0), wrapped around the tile edges."""
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), dtype=np.float32)
    r = int(length) + 2
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    for _ in range(count):
        a = angle + rng.uniform(-spread, spread)
        u = xx * np.cos(a) + yy * np.sin(a)
        v = -xx * np.sin(a) + yy * np.cos(a)
        ln, wd = length * rng.uniform(0.5, 1.0), width * rng.uniform(0.6, 1.2)
        alpha = np.clip((1.0 - ((u / ln) ** 2) - ((v / wd) ** 2)) * 2.5, 0, 1)
        cx, cy = rng.integers(0, size, 2)
        ix = np.ix_(np.arange(cy - r, cy + r + 1) % size, np.arange(cx - r, cx + r + 1) % size)
        value = rng.uniform(-1, 1)
        out[ix] = out[ix] * (1 - alpha * 0.8) + value * alpha * 0.8
    return out


def brush(img, seed, amount=0.07, scale=1.0):
    """Hand-painted value and temperature variation laid over flat colour."""
    size = img.shape[0]
    k = size / 4096.0 * scale
    big = strokes(size, int(1400 / scale ** 2), 150 * k, 55 * k, seed)
    small = strokes(size, int(5000 / scale ** 2), 60 * k, 16 * k, seed + 1, angle=1.0, spread=0.8)
    value = 1.0 + amount * (0.8 * big + 0.5 * small)
    warm = (fbm(size, 7, seed + 2) - 0.5)[..., None] * np.array([14, 2, -12], dtype=np.float32)
    return img * value[..., None] + warm * (amount / 0.07)


def voronoi(size, cells, seed, jitter=0.9, warp=0.0):
    """Periodic Voronoi: (distance to the cell border in px, cell id, offset from site y)."""
    rng = np.random.default_rng(seed)
    pts = (rng.random((cells, cells, 2)) - 0.5) * jitter + 0.5
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) * (cells / size)
    if warp:
        x = x + (fbm(size, cells * 2, seed + 1) - 0.5) * warp
        y = y + (fbm(size, cells * 2, seed + 2) - 0.5) * warp
    cx, cy = np.floor(x).astype(int), np.floor(y).astype(int)
    d1 = np.full((size, size), 1e9, dtype=np.float32)
    d2, ids, off = d1.copy(), np.zeros((size, size), dtype=int), np.zeros((size, size), dtype=np.float32)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            gx, gy = cx + dx, cy + dy
            p = pts[gy % cells, gx % cells]
            oy = y - (gy + p[..., 1])
            d = np.hypot(x - (gx + p[..., 0]), oy).astype(np.float32)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            ids = np.where(near, (gy % cells) * cells + gx % cells, ids)
            off = np.where(near, oy, off).astype(np.float32)
            d1 = np.where(near, d, d1)
    return (d2 - d1) * 0.5 * size / cells, ids, off


# Surfaces: each returns (albedo uint8-like float HxWx3, height 0..1, variants) -------------
def coral_plaster(size):
    painting = load(os.path.join(PAINTED, "surface_hp_plaster_muse.png"))
    painting = seam(painting)
    lum = np.asarray(Image.fromarray(painting.clip(0, 255).astype(np.uint8)).convert("L")
                     .resize((size // 2, size // 2), Image.LANCZOS), dtype=np.float32)
    lum = np.tile(lum / lum.mean(), (2, 2))
    big = fbm(size, 4, 3)
    base = mix(np.ones((size, size, 3), np.float32) * rgb("D98A7C"), rgb("E6A48C"), step(big, 0.55, 0.22))
    base = mix(base, rgb("C87470"), step(fbm(size, 9, 5), 0.60, 0.14) * 0.45)
    base = brush(base * (1 + (lum - 1) * 0.9)[..., None], 7, 0.055)
    height = 0.75 + (big - 0.5) * 0.1 + (fbm(size, 40, 8) - 0.5) * 0.05

    # damp stains: olive-mauve washes with a darker drying edge
    damp = fbm(size, 8, 11, 5)
    wet = step(damp, 0.67, 0.09)
    rim = np.clip(1 - np.abs(damp - 0.67) / 0.014, 0, 1)
    base = base * (1 - (wet * 0.07 + rim * 0.04))[..., None]
    base = mix(base, rgb("8E6E62"), wet * 0.10)

    # chips down to the ochre-brown undercoat, lit lower lip and shaded upper edge
    field = fbm(size, 11, 23, 5, 0.62) * 0.9 + fbm(size, 5, 24) * 0.1
    edge = np.quantile(field[::4, ::4], 0.955)
    chip = step(field, edge, 0.006)
    under = brush(np.ones_like(base) * rgb("B5805C"), 31, 0.12, 0.6)
    under = mix(under, rgb("8C5E48"), step(fbm(size, 24, 33), 0.55, 0.1))
    base = mix(base, under, chip)
    shift = size // 340
    shade = np.clip(chip - np.roll(chip, shift, 0), 0, 1)
    light = np.clip(chip - np.roll(chip, -shift, 0), 0, 1)
    halo = np.clip(step(field, edge - 0.018, 0.012) - chip, 0, 1)
    base = mix(base, rgb("EDB7A0"), halo * 0.45)
    base = mix(base, rgb("6E4238"), shade * 0.75)
    base = mix(base, rgb("F2C79C"), light * 0.7)
    height = height - chip * 0.35
    variants = {
        "pesca": mix(toward(base, (0xE2, 0x98, 0x74), 0.95), base, chip),
        "corallo_scuro": mix(saturation(toward(base, (0xB0, 0x5E, 0x54), 0.95), 1.05), base * 0.82, chip),
    }
    return base, height, variants


def sea_slate(size):
    """Courses of irregular shakes, lower edge lit, each overlapping the course below."""
    rng = np.random.default_rng(41)
    rows = 12
    rh = size / rows
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    wob_x = x + (fbm(size, 24, 42) - 0.5) * rh * 0.16
    wob_y = y + (fbm(size, 20, 43) - 0.5) * rh * 0.16
    palette = [rgb(c) for c in ("4C5668", "56606F", "444D60", "606672", "4F5C66", "5B5A66")]
    img = np.zeros((size, size, 3), np.float32)
    height = np.zeros((size, size), np.float32)
    done = np.zeros((size, size), bool)
    courses = []
    for r in range(rows):
        widths = rng.uniform(0.55, 1.25, int(rng.integers(12, 15)))
        cuts = np.concatenate([[0], np.cumsum(widths / widths.sum())]) * size
        n = len(widths)
        courses.append((cuts, rng.uniform(0, size), rng.uniform(-0.14, 0.14, n) * rh,
                        rng.integers(0, len(palette), n), rng.uniform(0.9, 1.1, n),
                        rng.uniform(-0.05, 0.05, n), rng.uniform(0.12, 0.3, n) * rh))
    tex = strokes(size, 9000, size * 0.022, size * 0.0042, 44, angle=1.57, spread=0.18)
    # Upper course first (it lies on top); each row hangs past its line into the next one.
    for dr in (-1, 0, 1):
        base_row = np.floor(wob_y / rh).astype(int) + dr
        for r in range(rows):
            cuts, shift, drop, col, val, slope, radius = courses[r]
            sel = (base_row % rows == r) & ~done
            px = (wob_x[sel] + shift) % size
            i = np.searchsorted(cuts, px, side="right") - 1
            left, right = px - cuts[i], cuts[i + 1] - px
            side = np.minimum(left, right)
            corner = np.clip(1 - side / radius[i], 0, 1) ** 2 * radius[i] * 0.8
            bottom = (base_row[sel] + 1) * rh + rh * 0.18 + drop[i] + slope[i] * (left - right) - corner
            d = bottom - wob_y[sel]
            inside = d > 0
            idx = np.flatnonzero(sel.ravel())[inside]
            i, d, side = i[inside], d[inside], side[inside]
            left = left[inside]
            done.ravel()[idx] = True
            # position down the shake: 0 at its upper (covered) end, 1 at its lower edge
            t = np.clip(1 - d / (rh * 1.2), 0, 1)
            c = np.stack([palette[k] for k in range(len(palette))])[col[i]] * val[i][:, None]
            c *= (0.62 + 0.55 * t)[:, None]
            lip = np.clip(1 - d / (rh * 0.11), 0, 1)
            c += (rgb("A9B4C2") - c) * (np.clip(lip * 1.6, 0, 1) * 0.75)[:, None]
            c += (rgb("2A2E3C") - c) * (np.clip(1 - d / (size * 0.0022), 0, 1) * 0.8)[:, None]
            gap = np.clip(1 - side / (size * 0.0028), 0, 1)
            c += (rgb("252835") - c) * (gap * 0.85)[:, None]
            bevel = np.clip(1 - (left - size * 0.0028) / (size * 0.006), 0, 1) * (1 - gap)
            c += (rgb("8C97A8") - c) * (bevel * 0.45)[:, None]
            img.reshape(-1, 3)[idx] = c
            height.ravel()[idx] = (0.25 + 0.65 * t) * (1 - gap * 0.7)
    # contact shadow cast by the course above
    occl = np.ones((size, size), np.float32)
    for k in range(1, 9):
        s = int(size * 0.0016 * k)
        occl -= np.clip(np.roll(height, s, 0) - height - 0.2, 0, 1) * 0.09
    img *= np.clip(occl, 0.5, 1)[..., None]
    img = brush(img * (1 + tex * 0.09)[..., None], 45, 0.05, 0.7)

    def moss(a, h, cover, seed):
        m = fbm(size, 16, seed, 4) + (fbm(size, 90, seed + 1, 2) - 0.5) * 0.35 - height * 0.12
        mask = step(m, np.quantile(m[::4, ::4], 1 - cover), 0.03)
        tone = mix(np.ones_like(a) * rgb("5F6E34"), rgb("9AA04A"), step(fbm(size, 60, seed + 2), 0.55, 0.2))
        tone = tone * (0.85 + 0.3 * fbm(size, 220, seed + 3, 2))[..., None]
        return mix(a, tone, mask * 0.82), h + mask * 0.06

    mossy_base, height_base = moss(img, height, 0.028, 51)
    muschio = moss(img, height, 0.24, 51)[0]
    pale = saturation(toward(img, (0x90, 0x94, 0x98)), 0.7)
    salt = fbm(size, 6, 61, 5) + (fbm(size, 160, 62, 2) - 0.5) * 0.3
    pale = mix(pale, rgb("D8DCD8"), step(salt, np.quantile(salt[::4, ::4], 0.72), 0.12) * 0.6)
    return mossy_base, height_base, {"muschio": muschio, "salso": pale}


def flag_coast(size):
    """Large flags: a warped Voronoi layout (no repeat in 6 m) painted with hp_paving's stone."""
    cells = 8
    border, ids, off = voronoi(size, cells, 71, jitter=0.95, warp=0.45)
    rng = np.random.default_rng(72)
    tones = np.stack([rgb(c) for c in ("D9BE94", "CDB089", "E2C9A0", "C4A583", "D4B48A", "CBB59A")])
    tone = tones[rng.integers(0, len(tones), cells * cells)][ids]
    paint = load(os.path.join(PAINTED, "surface_hp_plaster_muse.png"))
    paint = seam(paint)
    lum = Image.fromarray(paint.clip(0, 255).astype(np.uint8)).convert("L")
    lum = np.tile(np.asarray(lum.resize((size // 2,) * 2, Image.LANCZOS), np.float32), (2, 2))
    img = tone * (1 + (lum / lum.mean() - 1) * 1.1)[..., None]
    img = brush(img, 73, 0.075)
    img *= (1 + np.clip(-off / (size / cells), -0.6, 0.6) * 0.1)[..., None]

    joint_w = size * (0.0045 + 0.006 * fbm(size, 16, 74))
    edge = border + (fbm(size, 90, 75) - 0.5) * size * 0.006
    joint = 1 - step(edge, joint_w, 4)
    up, down = size // 300, -(size // 300)
    lit = np.clip(joint_shift(joint, up) - joint, 0, 1)
    dark = np.clip(joint_shift(joint, down) - joint, 0, 1)
    img = mix(img, rgb("F2DEB4"), lit * 0.7)
    img = mix(img, rgb("93765E"), dark * 0.65)

    cracks, _, _ = voronoi(size, 13, 76, warp=1.0)
    crack = (1 - step(cracks, size * 0.0010, 2)) * step(fbm(size, 9, 77), 0.66, 0.06)
    img = mix(img, rgb("8E705A"), crack * 0.6)

    sand = brush(np.ones_like(img) * rgb("A8845C"), 78, 0.12, 0.45)
    sand *= (0.85 + 0.3 * fbm(size, 300, 79, 2))[..., None]
    moss = step(fbm(size, 12, 80) + (fbm(size, 120, 81, 2) - 0.5) * 0.4, 0.54, 0.05)
    green = mix(np.ones_like(img) * rgb("76803A"), rgb("AAA44C"), step(fbm(size, 80, 82), 0.55, 0.2))
    sand = mix(sand, green, moss)
    img = mix(img, sand, joint)
    tuft = moss * (1 - step(edge, joint_w * 2.3, size * 0.006)) * step(fbm(size, 150, 83), 0.54, 0.05)
    img = mix(img, green, tuft * 0.9)
    height = 0.2 + 0.6 * step(edge, joint_w + size * 0.004, size * 0.01) * (0.9 + 0.2 * rng.random(cells * cells)[ids])
    height = height + (fbm(size, 14, 84) - 0.5) * 0.12 - crack * 0.1
    return img, height.astype(np.float32), {}


def joint_shift(mask, pixels):
    return np.roll(mask, pixels, 0)


def salt_crust(size):
    img = mix(np.ones((size, size, 3), np.float32) * rgb("E6DFD0"), rgb("F8F0E0"), step(fbm(size, 5, 91), 0.55, 0.2))
    img = mix(img, rgb("C9D8E2"), step(fbm(size, 7, 92), 0.52, 0.15) * 0.8)
    height = 0.45 + (fbm(size, 10, 93) - 0.5) * 0.35
    # raised ridges of the drying polygons
    ridge, _, _ = voronoi(size, 6, 94, warp=0.6)
    r = np.exp(-(ridge / (size * 0.012)) ** 2)
    img = mix(img, rgb("FFFBF0"), r * 0.85)
    img = mix(img, rgb("AFC0D2"), np.clip(np.roll(r, size // 90, 0) - r, 0, 1) * 0.8)
    height = height + r * 0.25
    for cells, seed, cover, strength in ((38, 95, 0.55, 1.0), (90, 97, 0.35, 0.7)):
        border, ids, off = voronoi(size, cells, seed, warp=0.25)
        rng = np.random.default_rng(seed)
        clump = fbm(size, 9, seed + 1) + 0.25 * r
        mask = step(clump, np.quantile(clump, 1 - cover), 0.04) * step(border, size / cells * 0.05, 3) * strength
        shade = rng.uniform(-1, 1, cells * cells)[ids]
        facet = mix(np.ones_like(img) * rgb("EDF0EE"), rgb("B7CBDC"), np.clip(-shade, 0, 1))
        facet = mix(facet, rgb("FFF9EA"), np.clip(shade, 0, 1))
        facet = mix(facet, rgb("9FB4CC"), np.clip(off / (size / cells) * 2, 0, 1) * 0.6)
        img = mix(img, facet, mask)
        under = np.clip(np.roll(mask, size // 340, 0) - mask, 0, 1)
        img = mix(img, rgb("8FA2BC"), under * 0.6)
        height = height + mask * np.clip(border / (size / cells * 0.35), 0, 1) * 0.16
    img = brush(img, 98, 0.028)
    # wet brine pools: darker teal water with a pale lip and a few glints
    w = fbm(size, 7, 99, 4)
    level = np.quantile(w, 0.045)
    pool = 1 - step(w, level, 0.012)
    water = mix(np.ones_like(img) * rgb("8DB8BC"), rgb("4F8794"), 1 - step(w, level - 0.07, 0.09))
    water = brush(water, 100, 0.05)
    img = mix(img, img * rgb("C4D2D8") / 255.0, (1 - step(w, level + 0.045, 0.02)) * 0.85)
    img = mix(img, water, pool * 0.85)
    lip = np.exp(-((w - level) / 0.008) ** 2)
    img = mix(img, rgb("FDFAF2"), lip * 0.8)
    glint = np.clip(strokes(size, 260, size * 0.012, size * 0.0022, 101, angle=0.0, spread=0.15), 0, 1)
    img = mix(img, rgb("E6F4F2"), glint * pool * 0.8)
    height = height * (1 - pool) + 0.2 * pool
    return img, height.astype(np.float32), {}


def copper_dome(size):
    rng = np.random.default_rng(111)
    rows, cols = 5, 5
    ph, pw = size / rows, size / cols
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    row = (y // ph).astype(int)
    offset = np.array([0.0, 0.5, 0.2, 0.7, 0.35], np.float32)[row] * pw
    lx = (x + offset) % pw
    ly = y % ph
    col = ((x + offset) // pw).astype(int) % cols
    tones = np.stack([rgb(c) for c in ("4F9C8E", "458C83", "5AA896", "3F837E", "56A08C")])
    img = tones[rng.integers(0, len(tones), (rows, cols))][row, col]
    img = img * (1.1 - 0.2 * ly / ph)[..., None]
    # verdigris bloom and darker bare copper showing through
    bloom = fbm(size, 8, 112, 5)
    img = mix(img, rgb("86C4AC"), step(bloom, 0.58, 0.08) * 0.75)
    bare = fbm(size, 7, 113, 5) + (fbm(size, 70, 114, 2) - 0.5) * 0.25
    img = mix(img, rgb("8A6A48"), step(bare, 0.73, 0.06) * 0.45)
    img = mix(img, rgb("2F6664"), step(fbm(size, 6, 115), 0.60, 0.15) * 0.55)
    # vertical rain streaks
    streak = strokes(size, 1100, size * 0.04, size * 0.0035, 116, angle=1.5708, spread=0.03)
    img = mix(img, rgb("A4D6C0"), np.clip(streak, 0, 1) * 0.4)
    img = mix(img, rgb("2C5A58"), np.clip(-streak, 0, 1) * 0.35)
    img = brush(img, 117, 0.075, 0.8)
    height = 0.55 + 0.12 * ly / ph + (fbm(size, 10, 118) - 0.5) * 0.08

    seam_w = size * 0.0028
    # standing seams: a raised lip along the upper and left edge of every plate
    for d in (ly, lx):
        groove = np.clip(1 - d / seam_w, 0, 1) + np.clip(1 - (ph - d if d is ly else pw - d) / seam_w, 0, 1)
        lip = np.exp(-((d - size * 0.008) / (size * 0.004)) ** 2)
        img = mix(img, rgb("9CD0BA"), lip * 0.55)
        img = mix(img, rgb("1F4446"), np.clip(groove, 0, 1) * 0.85)
        height = height + lip * 0.18 - np.clip(groove, 0, 1) * 0.3
    # rivets along the seams
    pitch_x, pitch_y, inset = pw / 6, ph / 6, size * 0.018
    for dx, dy in (((lx % pitch_x) - pitch_x / 2, ly - inset), (lx - inset, (ly % pitch_y) - pitch_y / 2)):
        rad = size * 0.0062
        d = np.hypot(dx, dy)
        head = 1 - step(d, rad, 3)
        shadow = np.clip((1 - step(np.hypot(dx - rad * 0.25, dy - rad * 0.55), rad * 1.15, 6)) - head, 0, 1)
        img = mix(img, rgb("214A4A"), shadow * 0.75)
        dome = mix(np.ones_like(img) * rgb("4E8F82"), rgb("B7DCC4"),
                   np.clip(1 - np.hypot(dx + rad * 0.3, dy + rad * 0.35) / rad, 0, 1))
        img = mix(img, dome, head)
        height = height + head * np.sqrt(np.clip(1 - (d / rad) ** 2, 0, 1)) * 0.3
    return img, height.astype(np.float32), {}


def fish_net(size):
    """Diamond knotted net, 6 meshes per metre; returns an RGBA albedo."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    n = 6
    pitch = size / n
    sway_x = (fbm(size, 6, 121, 3) - 0.5) * size * 0.022
    sway_y = (fbm(size, 6, 122, 3) - 0.5) * size * 0.022
    u = (x + sway_x + y + sway_y) / pitch
    v = (x + sway_x - y - sway_y) / pitch
    half = size * 0.0110
    img = np.zeros((size, size, 3), np.float32)
    alpha = np.zeros((size, size), np.float32)
    height = np.zeros((size, size), np.float32)
    order = (np.floor(u).astype(int) + np.floor(v).astype(int)) % 2
    for k, (across, along) in enumerate(((u, v), (v, u))):
        d = (across - np.round(across)) * pitch / np.sqrt(2)
        cover = 1 - step(np.abs(d), half, 2.5)
        round_ = np.sqrt(np.clip(1 - (d / half) ** 2, 0, 1))
        twist = np.sin((along * pitch / np.sqrt(2) + d * 1.4) / (size * 0.0062) * np.pi)
        lit = np.clip(0.55 - d / half * 0.45, 0, 1)
        col = mix(np.ones_like(img) * rgb("6E4C30"), rgb("C9A26C"), lit)
        col = col * (0.72 + 0.32 * round_ + 0.14 * twist)[..., None]
        col = mix(col, rgb("4A3222"), step(np.abs(d), half * 0.78, 2.5) * 0.75)
        h = cover * (round_ * 0.45 + 0.1 * twist + (0.25 if k == 0 else 0.2))
        top = (cover > 0) & ((h > height) | (alpha == 0))
        img = np.where(top[..., None], col, img)
        height = np.where(top, h, height)
        alpha = np.maximum(alpha, cover)
    del order
    # knots on the crossings
    du = (u - np.round(u)) * pitch / np.sqrt(2)
    dv = (v - np.round(v)) * pitch / np.sqrt(2)
    kx, ky = (du + dv) / np.sqrt(2), (du - dv) / np.sqrt(2)
    rad = half * 1.85
    r = np.hypot(kx / 1.0, ky / 0.85)
    knot = 1 - step(r, rad, 2.5)
    lit = np.clip(1 - np.hypot(kx + rad * 0.3, ky + rad * 0.35) / (rad * 1.2), 0, 1)
    col = mix(np.ones_like(img) * rgb("77522F"), rgb("DDB980"), lit)
    col *= (1 + 0.16 * np.sin((kx * 0.6 + ky) / (size * 0.0045) * np.pi))[..., None]
    col = mix(col, rgb("3E2A1C"), step(r, rad * 0.82, 3) * 0.8)
    img = mix(img, col, knot)
    height = height * (1 - knot) + knot * (0.6 + 0.4 * np.sqrt(np.clip(1 - (r / rad) ** 2, 0, 1)))
    alpha = np.maximum(alpha, knot)
    img *= (1 + 0.12 * (fbm(size, 24, 123) - 0.5) * 2)[..., None]
    # bleed the rope colour under the transparent part, so mipmaps get no dark fringe
    img = mix(img, rgb("8A6440"), (alpha == 0).astype(np.float32))
    teal = toward(img, (0x4C, 0x8C, 0x7E), 0.95)
    rgba = np.dstack([img, alpha * 255])
    return rgba, height.astype(np.float32), {"verde_acqua": np.dstack([teal, alpha * 255])}


def wave_frieze(size):
    """Curling waves on cream lime plaster; the band fills v 0.33..0.67 of a 2 m tile."""
    painting = seam(load(os.path.join(PAINTED, "surface_hp_plaster_muse.png")))
    lum = Image.fromarray(painting.clip(0, 255).astype(np.uint8)).convert("L")
    lum = np.tile(np.asarray(lum.resize((size // 2,) * 2, Image.LANCZOS), np.float32), (2, 2))
    shade = 1 + (lum / lum.mean() - 1) * 0.9
    cream = np.ones((size, size, 3), np.float32) * rgb("E8D6B0")
    cream = mix(cream, rgb("D9C096"), step(fbm(size, 5, 131), 0.58, 0.2) * 0.8)
    img = brush(cream * shade[..., None], 132, 0.045)
    height = 0.6 + (fbm(size, 30, 133) - 0.5) * 0.08

    # masks are drawn with PIL, three periods wide so strokes wrap, at half resolution
    half = size // 2
    top, bottom = 0.33, 0.67

    def mask(draw_fn):
        canvas = Image.new("L", (half * 3, half), 0)
        d = ImageDraw.Draw(canvas)
        for shift in range(3):
            draw_fn(d, shift * half)
        m = canvas.crop((half, 0, half * 2, half)).resize((size, size), Image.BICUBIC)
        return np.asarray(m, np.float32) / 255.0

    count = 4
    period = half / count

    def bez(p, steps=60):
        t = np.linspace(0, 1, steps)[:, None]
        p = np.array(p, np.float32)
        return ((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3])

    def pts(ox, coords):
        return [(ox + a * period, (top + b * (bottom - top)) * half) for a, b in coords]

    # one wave in units (period, band height): back rising from the trough, curl rolling over
    back = [(0.0, 0.72), (0.25, 0.70), (0.30, 0.20), (0.62, 0.18)]
    crest = [(0.62, 0.18), (0.90, 0.17), (0.98, 0.52), (0.76, 0.57)]
    curl = [(0.76, 0.57), (0.60, 0.60), (0.55, 0.40), (0.70, 0.39)]
    face = [(0.70, 0.39), (0.56, 0.52), (0.66, 0.76), (1.0, 0.72)]

    def body(d, x0):
        for i in range(count):
            ox = x0 + i * period
            line = []
            for seg in (back, crest, curl, face):
                line += [tuple(q) for q in bez(pts(ox, seg))]
            d.polygon(line + pts(ox, [(1.0, 0.90), (0.0, 0.90)]), fill=255)

    def foam(d, x0):
        for i in range(count):
            ox = x0 + i * period
            for seg, w in ((back, 0.030), (crest, 0.040), (curl, 0.028)):
                for k, q in enumerate(bez(pts(ox, seg), 160)):
                    rad = half * (bottom - top) * w * (0.35 + 0.65 * k / 160 if seg is back else 1.0)
                    d.ellipse([q[0] - rad, q[1] - rad, q[0] + rad, q[1] + rad], fill=255)

    def inner(d, x0):
        for i in range(count):
            ox = x0 + i * period
            for seg in ([(0.06, 0.82), (0.36, 0.80), (0.38, 0.38), (0.62, 0.32)],
                        [(0.56, 0.70), (0.68, 0.84), (0.86, 0.84), (1.0, 0.80)]):
                for k, q in enumerate(bez(pts(ox, seg), 120)):
                    rad = half * (bottom - top) * 0.022 * np.sin(np.pi * (k + 1) / 122)
                    d.ellipse([q[0] - rad, q[1] - rad, q[0] + rad, q[1] + rad], fill=255)

    def lines(d, x0):
        for a, b in ((0.03, 0.075), (0.925, 0.97)):
            d.rectangle([x0, (top + a * (bottom - top)) * half, x0 + half, (top + b * (bottom - top)) * half], fill=255)

    jx = ((fbm(size, 60, 134, 2) - 0.5) * size * 0.007).astype(int)
    jy = ((fbm(size, 60, 135, 2) - 0.5) * size * 0.007).astype(int)
    gy, gx = np.mgrid[0:size, 0:size]
    gy, gx = (gy + jy) % size, (gx + jx) % size
    water, white, detail, rails = (mask(f)[gy, gx] for f in (body, foam, inner, lines))
    v = np.linspace(0, 1, size, endpoint=False, dtype=np.float32)[:, None]
    depth = np.clip((v - top) / (bottom - top), 0, 1) * np.ones((1, size), np.float32)
    teal = mix(np.ones_like(img) * rgb("58A89C"), rgb("24666C"), step(depth, 0.6, 0.6))
    teal = brush(teal, 136, 0.09, 0.6) * (1 + (shade - 1) * 0.5)[..., None]
    wear = step(fbm(size, 22, 137, 4) + (fbm(size, 140, 138, 2) - 0.5) * 0.3, 0.69, 0.025)
    paint = 1 - wear * 0.8
    img = mix(img, teal, np.maximum(water, rails) * paint)
    img = mix(img, rgb("A9D6C4"), detail * paint * 0.85)
    img = mix(img, rgb("F4ECD4"), white * paint)
    edge = np.clip(np.maximum(water, rails) - np.roll(np.maximum(water, rails), size // 500, 0), 0, 1)
    img = mix(img, rgb("1E5258"), edge * paint * (1 - white) * 0.5)
    height = height + np.maximum(water, rails) * paint * 0.05 + white * paint * 0.03
    return img, height.astype(np.float32), {}


PAINTERS = {f.__name__: f for f in (coral_plaster, sea_slate, flag_coast, salt_crust,
                                    copper_dome, fish_net, wave_frieze)}


def to_image(a):
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8))


def build(name, work, args):
    size, _, strength, roughness, metallic = SPECS[name]
    albedo, height, variants = PAINTERS[name](size)
    src_a = os.path.join(work, "src_%s_albedo.png" % name)
    src_h = os.path.join(work, "src_%s_height.exr" % name)
    to_image(albedo[..., :3]).save(src_a)
    save_exr(np.clip(height, 0, 1), src_h)
    g = Graph("surface_%s" % name)
    a = g.node("image", image=src_a)
    h = g.node("image", image=src_h)
    g.material(a, h, normal_strength=strength, roughness_value=roughness, depth_scale=0.3,
               size=int(np.log2(size)))
    next(n for n in g.nodes if n["name"] == "Material")["parameters"]["metallic"] = metallic
    ptex = os.path.join(work, "surface_%s.ptex" % name)
    g.save(ptex)
    export = os.path.join(work, "export")
    os.makedirs(export, exist_ok=True)
    subprocess.run(["xvfb-run", "-a", args.godot, "--path", args.mm, "--export-material", "-t",
                    "Godot/Godot 4 Standard", "-o", export, "--size", str(size), ptex],
                   check=True, timeout=500, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    final = os.path.join(OUT, "surface_%s" % name)
    shutil.copyfile(os.path.join(export, "surface_%s_normal.png" % name), final + "_normal.png")
    if albedo.shape[2] == 4:
        # the MM export drops alpha: the painted RGBA is the albedo
        to_image(albedo).save(final + "_albedo.png", optimize=True)
    else:
        with Image.open(os.path.join(export, "surface_%s_albedo.png" % name)) as out:
            out.convert("RGB").save(final + "_albedo.png")
    for variant, arr in variants.items():
        path = "%s_%s_albedo" % (final, variant)
        if arr.shape[2] == 4:
            # JPEG has no alpha channel: cutout variants are PNG
            to_image(arr).save(path + ".png", optimize=True)
        else:
            to_image(arr).save(path + ".jpg", quality=92, subsampling=0)
    print("wrote", name, flush=True)


def contact_sheet(path):
    """Each albedo tiled 2x2 (cutouts over sea blue), variants included."""
    files = []
    for name in SPECS:
        prefix = "surface_%s_" % name
        files += sorted((f for f in os.listdir(OUT) if f.startswith(prefix) and "_albedo." in f),
                        key=lambda f: (f != prefix + "albedo.png", f))
    cell, cols = 500, 4
    sheet = Image.new("RGB", (cols * (cell + 10), -(-len(files) // cols) * (cell + 34)), "#F6EBD2")
    draw = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(os.path.join(OUT, f)).convert("RGBA").resize((cell // 2,) * 2, Image.LANCZOS)
        tile = Image.new("RGBA", (cell, cell), "#2F7F8C")
        for dx in (0, 1):
            for dy in (0, 1):
                tile.alpha_composite(im, (dx * cell // 2, dy * cell // 2))
        x, y = i % cols * (cell + 10), i // cols * (cell + 34)
        sheet.paste(tile.convert("RGB"), (x, y))
        draw.text((x + 4, y + cell + 8), f[8:].rsplit(".", 1)[0].replace("_albedo", ""), fill="black")
    sheet.save(path, quality=90)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("work")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--godot", default="/tmp/mmtool/Godot_v4.7.2-stable_linux.x86_64")
    ap.add_argument("--mm", default="/tmp/mmtool/material-maker")
    ap.add_argument("--sheet")
    args = ap.parse_args()
    work = os.path.abspath(args.work)
    os.makedirs(work, exist_ok=True)
    for name in args.names or list(SPECS):
        build(name, work, args)
    contact_sheet(args.sheet or os.path.join(work, "narrows_contact.jpg"))


if __name__ == "__main__":
    main()
