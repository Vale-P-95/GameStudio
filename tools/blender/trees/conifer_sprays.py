"""Painted sprays of the conifers: the 2x2 atlas tree_cedar_leaves.png (1024 px each, foot at the
bottom centre), worn by the cards of make_conifer.py.

Usage: python conifer_sprays.py <out_dir>

A spray is a thin sepia twig with side twigs that shorten to the tip, so it fills the pointed
outline of the card and little of the card is empty. Each twig carries its needles in tufts:
cool and dark ones behind, a green mass, then a lit rim on the side of the sky. Every twig drops a
soft cool shade on those under it, so the spray has depth from near. The mean colour of each cell
is brought to MEAN, the one the tints of the lands were chosen on. Everything is seeded.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tree_textures import ATLAS, CELL, INK, SUPER, dilate, lerp  # noqa: E402

MEAN = (43.0, 80.4, 60.4)
DEEP, SHADE, BODY, LIGHT, RIM = (17, 41, 50), (25, 58, 55), (42, 86, 60), (82, 126, 70), (142, 170, 92)
# What a twig of its own leans to, as factors: the blue of old needles, the yellow of the young.
OLD, YOUNG = np.array([0.72, 0.86, 1.16], np.float32), np.array([1.34, 1.13, 0.82], np.float32)
EDGE = lerp(INK, SHADE, 0.55)
TWIG = lerp(INK, (112, 54, 40), 0.35)
# Half width of the spray along its length, as shares of the cell: the card is cut on it.
OUTLINE = ((0.0, 0.035), (0.38, 0.50), (1.0, 0.12))


def path(start, angle, reach, bend, steps):
    points, (x, y) = [start], start
    for k in range(steps):
        turn = angle + bend * (k / steps) ** 1.3
        x += math.cos(turn) * reach / steps
        y += math.sin(turn) * reach / steps
        points.append((x, y))
    return points


def inside(points, size, room):
    """Whether a twig and its needles (`room`, share of the cell) stay within OUTLINE."""
    for x, y in points:
        half = np.interp(1 - y / size, [p[0] for p in OUTLINE], [p[1] for p in OUTLINE])
        if abs(x / size - 0.5) > half - room or y < size * 0.07:
            return False
    return True


def fitting(size, start, angle, reach, bend, steps):
    """The longest twig up to `reach` that keeps its tip in the card."""
    while True:
        points = path(start, angle, reach, bend, steps)
        if reach < size * 0.05 or inside(points[-3:], size, 0.052):
            return points, reach
        reach *= 0.95


def at_path(points, t):
    place = min(t, 0.9999) * (len(points) - 1)
    k = int(place)
    p, q, part = points[k], points[k + 1], place - k
    return ((p[0] + (q[0] - p[0]) * part, p[1] + (q[1] - p[1]) * part), math.atan2(q[1] - p[1], q[0] - p[0]))


def needle(draw, at, angle, length, wide, colour, curl):
    """A slim blade, widest near its foot, that bends a little."""
    cos, sin = math.cos(angle), math.sin(angle)
    spots = []
    for x, w in ((0, 0.35), (0.3, 1.0), (0.66, 0.78), (1.0, 0.0), (0.66, -0.78), (0.3, -1.0), (0, -0.35)):
        a, b = x * length, w * wide / 2 + curl * length * x * x
        spots.append((at[0] + a * cos - b * sin, at[1] + a * sin + b * cos))
    draw.polygon(spots, fill=colour + (255,))


def twig_layer(points, size, rng, thick, tip_light, full=1.0):
    """One twig with its tufts of needles on a clear sheet."""
    sheet = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    reach = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    tufts = max(4, int(reach / size * 40))
    blades = []
    for k in range(tufts + 1):
        t = k / tufts
        spot, along = at_path(points, t)
        grown = (0.72 + 0.5 * math.sin(math.pi * min(1.0, 0.18 + t * 0.72))) * full
        for side in (-1, 1):
            # Which way is the sky: the side of the twig that turns to the top of the picture.
            sky = -math.sin(along + side * math.pi / 2)
            for j in range(5):
                fan = (0.30 + 0.17 * j + rng.normal(0, 0.05)) * (1 - 0.55 * t ** 5)
                length = size * 0.066 * grown * rng.uniform(0.78, 1.14) * (1 - 0.05 * j)
                foot = (spot[0] + rng.normal(0, size * 0.0022), spot[1] + rng.normal(0, size * 0.0022))
                layer = (j * 7 % 5) / 5
                blades.append((layer + rng.uniform(0, 0.25) + t * 0.6, foot, along + side * fan, length,
                               0.22 + 0.36 * layer + 0.20 * sky + tip_light * t ** 2.2 + rng.normal(0, 0.06),
                               rng.uniform(-0.12, 0.12) + side * 0.05))
        if k == tufts:
            for fan in (-0.32, -0.16, 0.0, 0.16, 0.32):
                blades.append((1.9, spot, along + fan, size * 0.054 * grown * (1.1 - abs(fan)),
                               0.55 + tip_light, rng.uniform(-0.08, 0.08)))
    wide = size * 0.0098
    for _, foot, angle, length, _, curl in blades:
        needle(draw, foot, angle, length + size * 0.0035, wide + size * 0.0045, EDGE, curl)
    for a, b, k in zip(points, points[1:], range(len(points))):
        draw.line([a, b], fill=TWIG + (255,), width=max(2, int(thick * (1 - 0.7 * k / len(points)))))
    ramp = [DEEP, SHADE, BODY, LIGHT, RIM]
    for _, foot, angle, length, tone, curl in sorted(blades, key=lambda b: b[0]):
        place = min(max(tone, 0.0), 0.999) * (len(ramp) - 1)
        base = lerp(ramp[int(place)], ramp[int(place) + 1], place % 1)
        needle(draw, foot, angle, length, wide, base, curl)
        # The light runs along the upper edge of the blades that catch it.
        if tone > 0.42:
            up = -1 if math.cos(angle) > 0 else 1
            shift = (foot[0] - math.sin(angle) * up * wide * 0.22, foot[1] + math.cos(angle) * up * wide * 0.22)
            needle(draw, shift, angle, length * 0.9, wide * 0.36, lerp(base, RIM, 0.45), curl)
    return sheet


def spray(rng, size):
    """The main twig, its side twigs and, on the long ones, twigs of the second order."""
    foot, top = 0.985, 0.075
    lean = rng.uniform(-0.05, 0.05)
    axis = [(size * (0.5 + lean * t * t + 0.010 * math.sin(t * 7 + lean * 90)), size * (foot + (top - foot) * t))
            for t in np.linspace(0, 1, 30)]
    layers = []
    pairs = 8
    for i in range(pairs * 2):
        t = 0.045 + 0.83 * max(0.0, (i + rng.uniform(-0.28, 0.28)) / (pairs * 2)) ** 0.94
        side = 1 if i % 2 else -1
        start, along = at_path(axis, t)
        spread = rng.uniform(0.72, 0.98) - 0.10 * t
        reach = size * 0.60 * min(1.0, 0.56 + t * 2.1) * (1 - t) ** 0.62 * rng.uniform(0.86, 1.08)
        points, reach = fitting(size, start, along + side * spread, reach, -side * rng.uniform(0.25, 0.5), 14)
        layers.append((t + rng.uniform(-0.05, 0.05), points, size * 0.0085, 0.24, 1.0))
        if reach > size * 0.24:
            for part in (0.42, 0.66) if reach > size * 0.36 else (0.55,):
                way = side if rng.random() < 0.7 else -side
                s, a = at_path(points, part + rng.uniform(-0.05, 0.05))
                small, _ = fitting(size, s, a + way * rng.uniform(0.5, 0.75),
                                   reach * 0.36 * rng.uniform(0.8, 1.15), -way * 0.35, 8)
                layers.append((t + rng.uniform(-0.09, 0.02), small, size * 0.005, 0.20, 0.86))
    layers.append((0.62, axis, size * 0.012, 0.20, 0.92))
    layers.sort(key=lambda item: item[0])
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    own = np.random.default_rng([int(axis[-1][0] * 16), 7])
    for order, points, thick, tip, full in layers:
        sheet = twig_tone(twig_layer(points, size, rng, thick, tip, full), points, own, size)
        # Its shade on the twigs that are already there, a little lower.
        mask = sheet.getchannel("A").resize((size // 4, size // 4)).filter(ImageFilter.GaussianBlur(size * 0.0035))
        cast = np.zeros((size // 4, size // 4), np.float32)
        drop = int(size * 0.016 / 4)
        cast[drop:] = np.asarray(mask, np.float32)[:-drop]
        cast = np.asarray(Image.fromarray(cast.astype(np.uint8)).resize((size, size)), np.float32)[..., None] / 255 * 0.52
        done = np.asarray(image, np.float32)
        rgb = done[..., :3] * (1 - cast) + np.array(DEEP, np.float32) * cast
        image = Image.fromarray(np.dstack([rgb, done[..., 3]]).astype(np.uint8))
        image.alpha_composite(sheet)
    return image


def twig_tone(sheet, points, rng, size):
    """One twig in its own green, from blue to yellow, and paler towards its tip."""
    lean = float(np.clip(rng.normal(0.0, 0.55), -1, 1))
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    foot, way = np.array(points[0]), np.array(points[-1]) - np.array(points[0])
    along = np.clip(((xs - foot[0]) * way[0] + (ys - foot[1]) * way[1]) / max(float(way @ way), 1.0), 0, 1)[..., None]
    push = np.clip(lean + 0.75 * along ** 1.8 - 0.22, -1, 1)
    paint = np.asarray(sheet, np.float32)
    tone = 1 + np.where(push < 0, (OLD - 1) * -push, (YOUNG - 1) * push)
    return Image.fromarray(np.dstack([np.clip(paint[..., :3] * tone, 0, 255), paint[..., 3]]).astype(np.uint8))


def to_mean(cell):
    """Moves the mean colour of the painted pixels to MEAN and keeps the contrast."""
    out = cell.astype(np.float32)
    seen = out[..., 3] > 128
    for _ in range(4):
        out[..., :3] = np.clip(out[..., :3] * (np.array(MEAN) / out[seen][:, :3].mean(0)), 0, 255)
    return out.astype(np.uint8)


def trim(cell):
    """Clears what lies outside of the card, so no needle is cut short by its edge."""
    v = 1 - (np.arange(CELL) + 0.5) / CELL
    half = np.interp(v, [p[0] for p in OUTLINE], [p[1] for p in OUTLINE]) * CELL
    away = np.abs(np.arange(CELL) + 0.5 - CELL / 2)
    cell[away[None] > half[:, None] - 5] = 0
    cell[:6] = 0
    return cell


def atlas():
    sheet = np.zeros((ATLAS, ATLAS, 4), np.uint8)
    for i in range(4):
        image = spray(np.random.default_rng(300 + i), CELL * SUPER).resize((CELL, CELL), Image.LANCZOS)
        cell = np.asarray(image).copy()
        before = (cell[..., 3] > 128).mean()
        cell = to_mean(trim(cell))
        seen = cell[..., 3] > 128
        print(f"cell {i}: cover {seen.mean():.3f} (cut {before - seen.mean():.4f}), mean {cell[seen][:, :3].mean(0).round(1)}")
        x, y = i % 2 * CELL, i // 2 * CELL
        sheet[y:y + CELL, x:x + CELL] = cell
    return Image.fromarray(dilate(sheet))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    atlas().save(folder / "tree_cedar_leaves.png")
