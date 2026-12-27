"""City surfaces for Scrivenhold and Eight Vales: veined marble, glazed roof tiles, brick,
cobblestones and worn gilt metal.

Painted offline by code (no image credits): flat colour per stone or tile, brush dabs, painted
light from the top left, violet-leaning shadows, as in the concepts 06-08. All noise and all
layouts are periodic, so every tile repeats with no seam by construction. Material Maker then
turns the painting and its height into the albedo and normal (+Y) exports.

Usage (from the repository root):
  python tools/art/material_maker/urban_materials.py <work_dir> [names]   paint, export, install
  python tools/art/material_maker/urban_materials.py --sheet <out.jpg>    2x2 sheet for review
Environment: MATERIAL_MAKER (sources folder), GODOT (executable). Without a display the export
runs under xvfb-run.
"""

import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(__file__))
from ptex import Graph  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SURFACES = os.path.join(ROOT, "assets", "art", "environments", "materials", "surfaces")
MATERIAL_MAKER = os.environ.get("MATERIAL_MAKER", "/home/user/rodzill4/material-maker")
GODOT = os.environ.get("GODOT", "/home/user/tools/godot/Godot_v4.7.2-stable_linux.x86_64")
F = np.float32


# Periodic building blocks ---------------------------------------------------------------
def noise(n, sx, sy, seed):
    """Periodic noise in about -1..1 with features sx by sy pixels."""
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft2(rng.standard_normal((n, n)).astype(F))
    fy = np.fft.fftfreq(n).astype(F)[:, None]
    fx = np.fft.rfftfreq(n).astype(F)[None, :]
    spec *= np.exp(-2 * np.pi**2 * ((fx * sx / 2) ** 2 + (fy * sy / 2) ** 2))
    spec[0, 0] = 0
    out = np.fft.irfft2(spec, s=(n, n)).astype(F)
    return np.clip(out / (out.std() * 2.5 + 1e-9), -1, 1)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(color):
    return np.array([int(color[i : i + 2], 16) for i in (1, 3, 5)], F) / 255


def mix(base, color, mask):
    """Blends a colour (hex or array) over base where mask is 1."""
    c = rgb(color) if isinstance(color, str) else color
    return base + (c - base) * np.clip(mask, 0, 1)[..., None]


def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(F)
    return x, y


def warped(n, seed, amount, size):
    x, y = grid(n)
    x = x + noise(n, size, size, seed) * amount
    y = y + noise(n, size, size, seed + 1) * amount
    return np.mod(x, n), np.mod(y, n)


def cells(n, count, seed, stretch=1.0, wob=0.0, size=60):
    """Periodic Voronoi: cell index per pixel, distance to the cell border (px), seeds."""
    rng = np.random.default_rng(seed)
    # jittered grid: cells of similar size, without the slivers of pure random seeds
    cols = max(1, int(round(np.sqrt(count / stretch))))
    rows = max(1, int(round(count / cols)))
    gx, gy = np.meshgrid(np.arange(cols), np.arange(rows))
    gx = gx + 0.5 * (gy % 2) + rng.uniform(0.1, 0.9, gx.shape)
    gy = gy + rng.uniform(0.15, 0.85, gy.shape)
    seeds = np.stack([gx.ravel() / cols * n, gy.ravel() / rows * n * stretch], -1)
    box = np.array([n, n * stretch], np.float64)
    seeds = np.mod(seeds, box)
    x, y = warped(n, seed + 5, wob, size) if wob else grid(n)
    pts = np.stack([x.ravel(), y.ravel() * stretch], -1)
    pts = np.mod(pts, box)
    dist, idx = cKDTree(seeds, boxsize=box).query(pts, k=2, workers=2)
    edge = ((dist[:, 1] - dist[:, 0]) / 2).reshape(n, n).astype(F)
    return idx[:, 0].reshape(n, n), edge, len(seeds)


def dabs(n, size, seed, stretch=1.0):
    """Brush dabs: flat patches of tone -1..1 with soft, broken borders."""
    idx, _, count = cells(n, (n / size) ** 2 * stretch, seed, stretch, size * 0.35, size * 0.7)
    tones = np.random.default_rng(seed + 9).uniform(-1, 1, count).astype(F)
    return tones[idx]


def shade(colour, amount):
    """Painted light (amount > 0, warm) and shadow (amount < 0, towards violet)."""
    colour = mix(colour, "#FFF2D4", np.clip(amount, 0, 1))
    return mix(colour, "#2C2340", np.clip(-amount, 0, 1))


def lit_edges(height, px):
    """Light from the top left: positive on the rising side of a form, negative behind it."""
    lit = height - np.roll(height, (px, px), (0, 1))
    return np.clip(lit, -1, 1)


# Materials ------------------------------------------------------------------------------
def marble(n=4096):
    """Pale marble with blue-grey veins and a few warm ochre ones, 2 m."""
    big = noise(n, 900, 900, 1)
    c = np.empty((n, n, 3), F)
    c[:] = rgb("#E4DCCD")
    c = mix(c, "#F3EDE1", smooth(-0.1, 0.6, big) * 0.9)
    c = mix(c, "#C9C3C6", smooth(0.0, 0.7, noise(n, 520, 380, 2)) * 0.55)
    c = mix(c, "#E6D2B0", smooth(0.25, 0.8, noise(n, 420, 420, 3)) * 0.45)
    c = shade(c, dabs(n, 70, 4) * 0.045 + noise(n, 14, 14, 5) * 0.03)
    x, y = warped(n, 6, 150, 520)
    x = np.mod(x + noise(n, 110, 110, 8) * 34 + noise(n, 24, 24, 9) * 7, n)
    y = np.mod(y + noise(n, 110, 110, 10) * 34 + noise(n, 24, 24, 11) * 7, n)
    relief = np.full((n, n), 0.6, F)
    u, v = x / n * 2 * np.pi, y / n * 2 * np.pi
    # (waves across, waves down, width px, colour, strength, seed): integers keep it periodic
    for kx, ky, width, color, power, seed in (
        (2, 1, 15.0, "#7C8099", 0.85, 20),
        (-1, 2, 8.0, "#8E90A8", 0.75, 30),
        (3, -2, 4.0, "#9C98A8", 0.6, 40),
        (1, 3, 5.0, "#C09A62", 0.65, 50),
    ):
        phase = kx * u + ky * v + noise(n, 620, 620, seed) * 3.6
        d = np.abs(np.angle(np.exp(1j * phase))).astype(F)
        d *= n / (2 * np.pi * np.hypot(kx, ky))
        fade = smooth(-0.45, 0.35, noise(n, 430, 430, seed + 1))
        w = width * 1.3 * (0.35 + 1.3 * smooth(-0.6, 0.8, noise(n, 190, 190, seed + 2)))
        core = (1 - smooth(w * 0.25, w, d)) * fade
        halo = (1 - smooth(w, w * 6, d)) * fade
        c = mix(c, color, halo * power * 0.28)
        c = mix(c, color, core * power)
        c = mix(c, "#FBF7EE", (1 - smooth(2, 5, np.abs(d - w * 1.7))) * fade * 0.45)
        relief -= core * 0.04
    fine = noise(n, 5, 5, 60)
    c = mix(c, "#8F8A9C", smooth(0.82, 1.0, fine) * 0.35)
    relief += noise(n, 60, 60, 61) * 0.008 + fine * 0.003
    return {"": c}, relief


def glazed_tiles(n=4096):
    """Scalloped glazed roof tiles, 10 across and 10 courses, 2 m."""
    cols, rows = 10, 10
    tw, th, drop = n / cols, n / rows, n / rows * 0.38
    x, y = grid(n)
    x = np.mod(x + noise(n, 180, 180, 1) * 5 + noise(n, 30, 30, 2) * 2, n)
    y = np.mod(y + noise(n, 180, 180, 3) * 5 + noise(n, 30, 30, 4) * 2, n)
    row = np.floor(y / th).astype(int)
    above = (row - 1) % rows
    u_above = np.mod(x / tw - 0.5 * (above % 2), 1)
    hang = drop * np.sqrt(np.clip(1 - (2 * u_above - 1) ** 2, 0, 1)).astype(F)
    low = y - row * th
    on_above = low < hang
    r = np.where(on_above, above, row % rows)
    u = x / tw - 0.5 * (r % 2)
    col = np.floor(u).astype(int) % cols
    u = np.mod(u, 1).astype(F)
    # 0 where the tile leaves the course above, 1 at the tip of its rounded end
    v = np.where(on_above, low + th, low) / (th + drop)
    v = v.astype(F)
    tip = np.where(on_above, hang - low, 1e4).astype(F)  # px above the rounded edge
    under = np.where(on_above, 1e4, low - hang).astype(F)  # px below the edge of the one above
    side = np.minimum(u, 1 - u) * tw
    tile = r * cols + col
    rng = np.random.default_rng(5)
    tone = rng.uniform(-1, 1, rows * cols).astype(F)[tile]
    pick = rng.random(rows * cols).astype(F)[tile]
    barrel = np.sin(np.pi * np.clip(u, 0.01, 0.99)) ** 0.7
    height = 0.2 + barrel * 0.35 + v * 0.3
    height = height * smooth(0, 9, side) + 0.1 * (1 - smooth(0, 9, side))
    height -= (1 - smooth(0, 22, tip)) * 0.12
    height += noise(n, 40, 40, 6) * 0.025

    brush = dabs(n, 46, 7, 0.45)
    streak = noise(n, 9, 130, 8)
    gloss = np.exp(-(((u - 0.3) / 0.07) ** 2)) * smooth(0.25, 0.55, v) * (1 - smooth(0.78, 0.95, v))
    gloss *= 0.6 + 0.4 * noise(n, 14, 60, 9)
    crackle_idx, crackle, _ = cells(n, 2600, 10, 1.0, 10, 40)
    del crackle_idx
    crackle = (1 - smooth(0.6, 2.2, crackle)) * smooth(0.0, 0.5, noise(n, 300, 300, 11))
    chip = smooth(0.45, 0.75, noise(n, 34, 26, 12)) * (1 - smooth(6, 34, tip))
    grime = (1 - smooth(0, 70, under)) * (~on_above)

    def paint(main, deep, pale, odd):
        c = np.empty((n, n, 3), F)
        c[:] = rgb(main)
        c = mix(c, deep, smooth(0.0, 0.9, -tone) * 0.8)
        c = mix(c, pale, smooth(0.15, 1.0, tone) * 0.65)
        c = mix(c, odd, (pick > 0.86) * 0.7)
        c = mix(c, deep, (1 - smooth(0.0, 0.45, v)) * 0.6)  # glaze pools under the overlap
        c = mix(c, pale, smooth(0.6, 0.95, v) * 0.3)
        c = shade(c, brush * 0.085 + streak * 0.055 + (barrel - 0.75) * 0.22)
        c = mix(c, "#E9F6F0", gloss * 0.55)
        c = mix(c, deep, crackle * 0.35)
        c = mix(c, pale, (1 - smooth(3, 13, tip)) * 0.75)  # lit lip of the rounded end
        c = mix(c, "#C08A62", chip * 0.9)  # bare clay at the chipped lip
        c = shade(c, -grime * 0.6)
        c = shade(c, -(1 - smooth(1, 8, side)) * 0.55)
        return c

    return {
        "": paint("#3E8E74", "#1F5A52", "#79BF98", "#5E8C4E"),
        "blu": paint("#2E4E8E", "#1A2A58", "#5C83BC", "#3F4C86"),
    }, height


def brick(n=4096):
    """Hand-made bricks in lime mortar, running bond, 8 across and 24 courses, 2 m."""
    cols, rows = 8, 24
    bw, bh = n / cols, n / rows
    x, y = grid(n)
    x = np.mod(x + noise(n, 90, 90, 1) * 6 + noise(n, 16, 16, 2) * 2.5, n)
    y = np.mod(y + noise(n, 90, 90, 3) * 6 + noise(n, 16, 16, 4) * 2.5, n)
    r = np.floor(y / bh).astype(int) % rows
    u = x / bw + 0.5 * (r % 2)
    col = np.floor(u).astype(int) % cols
    du = np.minimum(np.mod(u, 1), 1 - np.mod(u, 1)) * bw
    dv = np.minimum(np.mod(y / bh, 1), 1 - np.mod(y / bh, 1)) * bh
    # rounded, chipped corners
    d = 26 - np.hypot(np.clip(26 - du, 0, None), np.clip(26 - dv, 0, None))
    d = np.minimum(d, np.minimum(du, dv)).astype(F)
    d += noise(n, 26, 26, 5) * 6 - smooth(0.4, 0.9, noise(n, 60, 40, 6)) * 9
    face = smooth(8, 13, d)
    bid = r * cols + col
    rng = np.random.default_rng(7)
    tone = rng.uniform(-1, 1, rows * cols).astype(F)[bid]
    pick = rng.random(rows * cols).astype(F)[bid]
    lift = rng.uniform(-1, 1, rows * cols).astype(F)[bid]
    pits = smooth(0.72, 0.95, noise(n, 9, 9, 8))
    height = 0.55 + lift * 0.07 + smooth(8, 34, d) * 0.2 + noise(n, 55, 55, 9) * 0.07
    height = height * face + (0.3 + noise(n, 12, 12, 10) * 0.05) * (1 - face) - pits * 0.05

    c = np.empty((n, n, 3), F)
    c[:] = rgb("#B7634A")
    c = mix(c, "#8E4438", smooth(0.0, 0.9, -tone))
    c = mix(c, "#D08A5E", smooth(0.1, 1.0, tone))
    c = mix(c, "#73434A", (pick > 0.88) * 0.8)  # over-fired
    c = mix(c, "#D9A578", (pick < 0.09) * 0.75)  # pale
    c = shade(c, dabs(n, 44, 11, 0.55) * 0.09 + noise(n, 70, 22, 12) * 0.05)
    c = shade(c, -pits * 0.22)
    c = shade(c, lit_edges(smooth(8, 24, d), 6) * 0.3)
    mortar = np.empty((n, n, 3), F)
    mortar[:] = rgb("#CDBBA0")
    mortar = shade(mortar, dabs(n, 24, 13) * 0.1 + noise(n, 7, 7, 14) * 0.08)
    mortar = shade(mortar, -(1 - smooth(-8, 8, np.roll(d, 7, 0))) * 0.12)
    cast = np.clip(np.roll(face, (9, 5), (0, 1)) - face, 0, 1)
    mortar = shade(mortar, -cast * 0.4)
    c = mortar + (c - mortar) * face[..., None]
    lime = smooth(0.35, 0.8, noise(n, 260, 200, 15)) * smooth(-0.2, 0.7, noise(n, 30, 30, 16))
    c = mix(c, "#E3D5BC", lime * 0.45)
    c = shade(c, -smooth(0.2, 0.9, noise(n, 130, 500, 17)) * 0.14)  # rain streaks
    return {"": c}, height


def cobblestone(n=4096):
    """Rounded city cobbles bedded in sand, 3 m."""
    idx, edge, count = cells(n, 270, 1, 1.12, 24, 130)
    edge = edge + noise(n, 40, 40, 2) * 7 + noise(n, 12, 12, 3) * 2.5
    rng = np.random.default_rng(4)
    gap = rng.uniform(7, 15, count).astype(F)[idx]
    d = gaussian_filter(np.minimum(edge - gap, 70), 14, mode="wrap")  # rounded corners
    stone = smooth(-2, 3, d)
    tone = rng.uniform(-1, 1, count).astype(F)[idx]
    pick = rng.random(count).astype(F)[idx]
    lift = rng.uniform(-1, 1, count).astype(F)[idx]
    dome = np.sqrt(np.clip(d / 52, 0, 1))
    worn = noise(n, 70, 70, 5)
    facet = dabs(n, 80, 6)
    grit = noise(n, 8, 8, 7)
    height = 0.42 + dome * 0.36 + lift * 0.06 + worn * 0.05 + facet * 0.025
    sand_h = 0.25 + noise(n, 22, 22, 8) * 0.07 + grit * 0.04
    height = height * stone + sand_h * (1 - stone)

    def paint(main, cool, warm, rose, sand, weed, wet):
        c = np.empty((n, n, 3), F)
        c[:] = rgb(main)
        c = mix(c, cool, smooth(0.0, 0.8, -tone))
        c = mix(c, warm, smooth(0.0, 0.9, tone))
        c = mix(c, rose, (pick > 0.84) * 0.75)
        c = shade(c, facet * 0.085 + worn * 0.05 + (dome - 0.8) * 0.2 + lift * 0.03)
        c = shade(c, lit_edges(dome, 11) * 0.55)
        c = shade(c, -smooth(0.75, 1.0, grit) * 0.18)
        ground = np.empty((n, n, 3), F)
        ground[:] = rgb(sand)
        ground = shade(ground, dabs(n, 20, 9) * 0.13 + grit * 0.1)
        cast = np.clip(np.roll(stone, (13, 9), (0, 1)) - stone, 0, 1)
        ground = shade(ground, -cast * 0.42)
        c = ground + (c - ground) * stone[..., None]
        green = smooth(0.35, 0.75, noise(n, 340, 340, 10)) * (1 - smooth(-4, 9, d))
        c = mix(c, weed, green * smooth(-0.3, 0.6, noise(n, 14, 14, 11)) * 0.9)
        if wet:
            # painted reflections of the sky on the crowns, as on the night avenue
            glint = smooth(0.15, 0.65, noise(n, 24, 90, 12)) * smooth(0.55, 1.0, dome)
            c = mix(c, "#9DAEDC", glint * stone * 0.45)
        return c

    return {
        "": paint("#AA9C8E", "#87838F", "#C9B89E", "#B08D80", "#8A7058", "#77803C", False),
        "notte": paint("#555C76", "#3A4260", "#747689", "#6A566C", "#2A2638", "#3C4A3A", True),
    }, height


def gilded(n=2048):
    """Hammered gilt metal, rubbed through to bronze, 1 m."""
    idx, edge, count = cells(n, 150, 1, 1.0, 18, 110)
    rng = np.random.default_rng(2)
    tone = rng.uniform(-1, 1, count).astype(F)[idx]
    hammer = gaussian_filter(smooth(0, 70, edge), 7, mode="wrap")
    broad = noise(n, 420, 420, 3)
    height = 0.55 + hammer * 0.06 + noise(n, 90, 90, 4) * 0.03
    wear = noise(n, 240, 180, 5) * 0.75 + noise(n, 42, 42, 6) * 0.45 + noise(n, 9, 9, 7) * 0.18
    bare = smooth(0.50, 0.58, wear)
    rim = smooth(0.38, 0.50, wear) * (1 - bare)
    scratch = np.zeros((n, n), F)
    for k, seed in enumerate((8, 9)):
        s = noise(n, 70, 2.5, seed) if k == 0 else noise(n, 2.5, 55, seed)
        scratch += smooth(0.7, 0.95, s) * smooth(0.15, 0.7, noise(n, 130, 130, seed + 10))
    height -= bare * 0.04 + scratch * 0.012

    c = np.empty((n, n, 3), F)
    c[:] = rgb("#D5A23E")
    c = mix(c, "#B27B2C", smooth(-0.1, 0.8, -broad) * 0.45)
    c = mix(c, "#EBC160", smooth(0.0, 0.8, broad) * 0.5)
    c = shade(c, dabs(n, 46, 10) * 0.07 + gaussian_filter(tone, 8, mode="wrap") * 0.06)
    c = shade(c, lit_edges(hammer, 14) * 0.42)
    c = mix(c, "#FFE9A8", smooth(0.45, 0.95, noise(n, 130, 50, 11)) * hammer * 0.4)
    c = mix(c, "#FBE49A", rim * 0.6)
    under = np.empty((n, n, 3), F)
    under[:] = rgb("#7E4F30")
    under = mix(under, "#4E3138", smooth(0.0, 0.8, noise(n, 60, 60, 12)))
    under = shade(under, dabs(n, 18, 13) * 0.12)
    under = mix(under, "#5F8A74", smooth(0.55, 0.85, noise(n, 30, 30, 14)) * 0.55)
    c = c + (under - c) * (bare * 0.93)[..., None]
    c = shade(c, scratch * 0.24)
    c = shade(c, -np.clip(np.roll(bare, (-4, -4), (0, 1)) - bare, 0, 1) * 0.3)
    return {"": c}, height


# name: (painter, metres per tile, normal strength, roughness, metallic)
MATERIALS = {
    "marble": (marble, 2.0, 0.35, 0.45, 0.0),
    "glazed_tiles": (glazed_tiles, 2.0, 0.70, 0.35, 0.0),
    "brick": (brick, 2.0, 0.50, 1.0, 0.0),
    "cobblestone": (cobblestone, 3.0, 0.50, 1.0, 0.0),
    "gilded": (gilded, 1.0, 0.70, 0.45, 1.0),
}


# Material Maker ---------------------------------------------------------------------------
def save_png(array, path, **kw):
    Image.fromarray((np.clip(array, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, **kw)


def paint(name, work):
    painter, _, strength, roughness, _ = MATERIALS[name]
    albedos, height = painter()
    n = height.shape[0]
    size = int(np.log2(n))
    albedo_path = os.path.join(work, "%s_painting.png" % name)
    height_path = os.path.join(work, "%s_height.png" % name)
    save_png(albedos[""], albedo_path, compress_level=1)
    save_png(np.repeat(height[..., None], 3, -1), height_path, compress_level=1)
    for variant, colour in albedos.items():
        if variant:
            path = os.path.join(SURFACES, "surface_%s_%s_albedo.jpg" % (name, variant))
            save_png(colour, path, quality=93, subsampling=0)
    g = Graph("surface_%s" % name)
    src = g.node("image", image=albedo_path)
    hgt = g.node("image", image=height_path)
    g.material(src, hgt, normal_strength=strength, roughness_value=roughness,
               depth_scale=0.3, size=size)
    ptex = os.path.join(work, "surface_%s.ptex" % name)
    g.save(ptex)
    return ptex, n


def export(ptex, n, out):
    cmd = [GODOT, "--path", ".", "--export-material", "-t", "Godot/Godot 4 Standard",
           "-o", out, "--size", str(n), ptex]
    env = dict(os.environ)
    if not env.get("DISPLAY") and shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a"] + cmd
        if os.path.exists("/opt/lavapipe/lvp_icd.json"):
            env["VK_ICD_FILENAMES"] = "/opt/lavapipe/lvp_icd.json"
    with open(os.path.join(out, "export.log"), "a") as log:
        subprocess.run(cmd, cwd=MATERIAL_MAKER, env=env, stdout=log, stderr=log,
                       check=True, timeout=900)


def build(name, work):
    out = os.path.join(work, "export")
    os.makedirs(out, exist_ok=True)
    ptex, n = paint(name, work)
    export(ptex, n, out)
    for kind in ("albedo", "normal"):
        src = os.path.join(out, "surface_%s_%s.png" % (name, kind))
        image = Image.open(src).convert("RGB")
        assert image.size == (n, n), (src, image.size)
        image.save(os.path.join(SURFACES, "surface_%s_%s.png" % (name, kind)), optimize=False)
    print("built", name, n)


# Review ---------------------------------------------------------------------------------
def seam(path):
    """Jump across the wrap edge divided by the usual jump between pixels (1 = no seam)."""
    a = np.asarray(Image.open(path).convert("RGB"), F)
    result = []
    for axis in (0, 1):
        step = np.abs(a - np.roll(a, 1, axis)).mean((1 - axis, 2))
        result.append(float(step[0] / np.percentile(step[1:], 99)))
    return result


def sheet(out):
    labels = {
        "marble": "Marmo chiaro venato",
        "glazed_tiles": "Tegole smaltate (verde rame)",
        "glazed_tiles_blu": "Tegole smaltate (blu)",
        "brick": "Mattoni e calce",
        "cobblestone": "Ciottoli (giorno)",
        "cobblestone_notte": "Ciottoli (notte, bagnati)",
        "gilded": "Metallo dorato consumato",
    }
    side, pad, head = 640, 20, 46
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("DejaVuSans.ttf", 17)
    width = pad + 3 * (side + pad)
    canvas = Image.new("RGB", (width, len(labels) * (side + head) + 60), "#17161B")
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 14), "Superfici di città: affiancate 2x2 | dettaglio 1:1 | normale 2x2",
              "#F4E7C8", font)
    for i, (key, label) in enumerate(labels.items()):
        name = key if key in MATERIALS else key.rsplit("_", 1)[0]
        ext = "png" if key in MATERIALS else "jpg"
        albedo = Image.open(os.path.join(SURFACES, "surface_%s_albedo.%s" % (key, ext)))
        albedo = albedo.convert("RGB")
        normal = Image.open(os.path.join(SURFACES, "surface_%s_normal.png" % name)).convert("RGB")
        top = 60 + i * (side + head)
        n = albedo.width
        text = "%s   -   %g m per tile, %d px" % (label, MATERIALS[name][1], n)
        draw.text((pad, top + 10), text, "#FFFFFF", font)
        for j, image in enumerate((albedo, None, normal)):
            left = pad + j * (side + pad)
            if image is None:
                a = n // 2 - side // 2
                canvas.paste(albedo.crop((a, a, a + side, a + side)), (left, top + head))
                continue
            half = image.resize((side // 2, side // 2), Image.LANCZOS)
            for cx in (0, 1):
                for cy in (0, 1):
                    canvas.paste(half, (left + cx * side // 2, top + head + cy * side // 2))
    draw.text((width - 520, 18), "le giunture cadrebbero al centro di ogni riquadro 2x2",
              "#A9A4B5", small)
    canvas.save(out, quality=90)


def main():
    if sys.argv[1] == "--sheet":
        sheet(sys.argv[2])
        return
    work = os.path.abspath(sys.argv[1])
    os.makedirs(work, exist_ok=True)
    for name in sys.argv[2:] or list(MATERIALS):
        build(name, work)
        for kind in ("albedo", "normal"):
            path = os.path.join(SURFACES, "surface_%s_%s.png" % (name, kind))
            print("  %s seam down/across: %.2f %.2f" % (kind, *seam(path)))


if __name__ == "__main__":
    main()
