"""Shared painted surfaces of the Floe: stitched hide, short fur and wind-packed snow (4096 px).

Procedural recipes, tileable by construction (periodic noise, wrapped strokes and panels), in the
colours of concept 10-floe-costa. Normals are +Y (Blender style), like the other shared surfaces.
Real size of one tile: hide 2 m, fur 1 m, snow 3 m.
    python tools/art/material_maker/floe_cloth.py <out_dir> [hide fur snow]
writes surface_<name>_albedo.png and surface_<name>_normal.png.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE = 4096


def noise(rng, fx, fy):
    """Periodic noise (mean 0, deviation 1) with features of about fx by fy pixels."""
    y = np.fft.fftfreq(SIZE)[:, None].astype(np.float32)
    x = np.fft.rfftfreq(SIZE)[None, :].astype(np.float32)
    spectrum = np.fft.rfft2(rng.standard_normal((SIZE, SIZE)).astype(np.float32))
    spectrum *= np.exp(-2.0 * np.pi**2 * ((x * fx / 2) ** 2 + (y * fy / 2) ** 2))
    spectrum[0, 0] = 0
    field = np.fft.irfft2(spectrum, s=(SIZE, SIZE)).astype(np.float32)
    return field / field.std()


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def toward(colour, target, amount):
    """Mixes `colour` toward an RGB triple (0..255) by `amount` (a number or a map)."""
    target = np.array(target, np.float32) / 255
    return colour + (target - colour) * np.asarray(amount, np.float32)[..., None]


def flat(rgb):
    return np.ones((SIZE, SIZE, 3), np.float32) * (np.array(rgb, np.float32) / 255)


def wrapped_lines(lines):
    """Grey map (0..1) of strokes (x0, y0, x1, y1, width, value) that wrap around the tile."""
    image = Image.new("L", (SIZE, SIZE), 128)
    draw = ImageDraw.Draw(image)
    for x0, y0, x1, y1, width, value in lines:
        for dx in (-SIZE, 0, SIZE):
            if max(x0, x1) + dx < -width or min(x0, x1) + dx > SIZE + width:
                continue
            for dy in (-SIZE, 0, SIZE):
                if max(y0, y1) + dy < -width or min(y0, y1) + dy > SIZE + width:
                    continue
                draw.line((x0 + dx, y0 + dy, x1 + dx, y1 + dy), fill=int(value), width=int(width))
    return np.asarray(image, np.float32) / 255


def courses(rng, rows):
    """Long skins sewn in courses: id of each pixel, distance to the seam, place along it."""
    ys, xs = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    xs = xs + noise(rng, 500, 500) * 40 + noise(rng, 90, 90) * 8
    ys = ys + noise(rng, 700, 500) * 45 + noise(rng, 90, 90) * 8
    period = SIZE / rows
    # half a course down, so no seam falls on the edge of the tile
    ys = (ys + period / 2) % SIZE
    row = (ys // period).astype(np.int16) % rows
    across = np.minimum(ys % period, period - ys % period)
    # one upright joint in each course, staggered
    joints = (np.arange(rows) * 0.41 + rng.uniform(0, 1, rows) * 0.2) % 1 * SIZE
    upright = np.abs((xs - joints[row] + SIZE / 2) % SIZE - SIZE / 2)
    seam = np.minimum(across, upright).astype(np.float32)
    along = np.where(across <= upright, xs, ys).astype(np.float32)
    which = row * 2 + ((xs - joints[row]) % SIZE < SIZE / 2)
    return which, seam, along


def hide(rng):
    which, seam, along = courses(rng, 4)
    count = int(which.max()) + 1
    colour = flat((150, 108, 76))
    tones = np.array(((128, 88, 62), (166, 124, 88), (146, 100, 68), (176, 142, 106)), np.float32)
    own = tones[rng.integers(0, len(tones), count)] / 255
    colour = colour * 0.3 + own[which] * 0.7
    broad = noise(rng, 420, 420)
    patch = noise(rng, 130, 130)
    brush = noise(rng, 16, 90)
    grain = noise(rng, 7, 7)
    colour *= (1 + broad * 0.055 + patch * 0.05 + brush * 0.028 + grain * 0.022)[..., None]
    colour = toward(colour, (88, 58, 42), smooth(0.7, 2.2, noise(rng, 70, 70)) * 0.4)
    colour = toward(colour, (204, 178, 144), smooth(1.0, 2.4, noise(rng, 190, 110)) * 0.45)
    # creases of the leather, gathered near the seams where the skins are pulled
    crease = np.exp(-(noise(rng, 260, 70) ** 2) * 14) * smooth(0.2, 1.4, noise(rng, 340, 340))
    colour = toward(colour, (80, 54, 40), crease * 0.22)
    # the seam: a dark furrow, a lit lip on each side and pale sinew stitches across it
    furrow = 1 - smooth(5, 17, seam)
    lip = smooth(14, 26, seam) * (1 - smooth(34, 70, seam))
    shade = 1 - smooth(20, 150, seam)
    colour = toward(colour, (92, 62, 46), shade * 0.22)
    colour = toward(colour, (212, 186, 150), lip * 0.25)
    colour = toward(colour, (48, 32, 26), furrow * 0.7)
    phase = np.abs((along + noise(rng, 60, 60) * 9) / 88 % 1 - 0.5)
    stitch = (1 - smooth(0.07, 0.13, phase)) * (1 - smooth(34, 46, seam))
    colour = toward(colour, (226, 206, 166), stitch * 0.95)
    height = broad * 0.5 + patch * 0.35 + brush * 0.12 + grain * 0.1
    height = height * 3.0 - crease * 4 - furrow * 11 + lip * 3 - shade * 6 + stitch * 9
    return colour, height


def fur(rng):
    flow = noise(rng, 1100, 1100)
    clump = noise(rng, 240, 240)
    pale = noise(rng, 600, 600)
    lines = []
    cells = 190
    step = SIZE / cells
    for j in range(cells):
        for i in range(cells):
            for _ in range(2):
                x, y = (i + rng.random()) * step, (j + rng.random()) * step
                row, column = int(y) % SIZE, int(x) % SIZE
                angle = np.pi / 2 + float(flow[row, column]) * 0.55 + rng.normal(0, 0.18)
                length = rng.uniform(55, 120)
                value = 128 + float(clump[row, column]) * 30 + rng.normal(0, 34)
                dx, dy = np.cos(angle) * length, np.sin(angle) * length
                lines.append((x, y, x + dx * 0.55, y + dy * 0.55, 9, np.clip(value - 12, 0, 255)))
                tip = np.clip(value + 30, 0, 255)
                lines.append((x + dx * 0.5, y + dy * 0.5, x + dx, y + dy, 4, tip))
    rng.shuffle(lines)
    hairs = wrapped_lines(lines) - 0.5
    colour = toward(flat((132, 110, 92)), (196, 180, 158), smooth(0.3, 2.0, pale) * 0.75)
    colour = toward(colour, (86, 66, 52), smooth(0.5, 2.2, -pale) * 0.7)
    colour *= (1 + hairs * 0.95 + clump * 0.07)[..., None]
    height = hairs * 14 + clump * 5
    return colour, height


def snow(rng):
    warp = noise(rng, 800, 800) * 0.7 + noise(rng, 240, 240) * 0.1
    y = np.mgrid[0:SIZE, 0:SIZE][0].astype(np.float32) / SIZE
    x = np.mgrid[0:SIZE, 0:SIZE][1].astype(np.float32) / SIZE
    # wind ripples: whole periods across the tile, so it still wraps
    wave = (2 * x + 7 * y + warp * 0.55) % 1
    ripple = np.where(wave < 0.72, wave / 0.72, (1 - wave) / 0.28).astype(np.float32)
    where = smooth(-0.6, 0.9, noise(rng, 600, 600))
    drift = noise(rng, 520, 340)
    lumps = noise(rng, 110, 90)
    grain = noise(rng, 8, 8)
    past = (wave - 0.72) % 1
    lee = smooth(0.0, 0.14, past) * (1 - smooth(0.14, 0.6, past)) * where
    colour = flat((222, 232, 246))
    colour = toward(colour, (168, 190, 228), smooth(0.0, 2.0, -drift) * 0.7)
    colour = toward(colour, (176, 196, 230), lee * 0.65)
    colour = toward(colour, (246, 248, 252), smooth(0.3, 1.8, drift) * 0.7)
    colour = toward(colour, (188, 205, 234), smooth(0.6, 2.2, -lumps) * 0.45)
    colour *= (1 + grain * 0.012)[..., None]
    colour = toward(colour, (255, 255, 255), smooth(2.6, 3.4, noise(rng, 6, 6)) * 0.9)
    height = drift * 16 + lumps * 4 + ripple * where * 14 + grain * 0.35
    return colour, height


def normals(height):
    """Unit normals (+Y) of a periodic height map given in pixels of rise."""
    nx = -(np.roll(height, -2, 1) - np.roll(height, 2, 1)) / 4
    ny = (np.roll(height, -2, 0) - np.roll(height, 2, 0)) / 4
    bumps = np.stack((nx, ny, np.ones_like(height)), -1)
    return bumps / np.linalg.norm(bumps, axis=-1, keepdims=True)


RECIPES = {"hide": (hide, 21), "fur": (fur, 33), "snow": (snow, 47)}


def main(out_dir, names):
    os.makedirs(out_dir, exist_ok=True)
    for name in names or RECIPES:
        recipe, seed = RECIPES[name]
        colour, height = recipe(np.random.default_rng(seed))
        data = (np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(data).save(f"{out_dir}/surface_{name}_albedo.png")
        data = np.clip((normals(height) + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)
        Image.fromarray(data).save(f"{out_dir}/surface_{name}_normal.png")
        print("wrote", name)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
