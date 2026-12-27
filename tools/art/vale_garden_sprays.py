"""Paints the leaf atlas of the garden trees of Eight Vales: 2 x 2 sprays, twig at the bottom centre of its cell.

Usage: python tools/art/vale_garden_sprays.py [out.png]      (needs numpy and Pillow, about 20 s)
Cells: 0 and 1 (top row) cherry blossom, 2 and 3 (bottom row) orchard broadleaf. Worn by the crowns of
tools/blender/village_kit/spray_crown.py through the surface M_HP_Leaves_vale_garden.
"""

import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

CELL, OVER, EDGE = 1024, 2, 26
OUT = "assets/art/3d/environments/trees/textures/tree_vale_garden_leaves.png"
SEPIA = (92, 62, 44)
ROSE_EDGE = (150, 88, 92)
GREENS = ((70, 104, 46), (82, 118, 50), (60, 94, 48), (96, 126, 54))
# storybook_leaves.gdshader lights its leaves with a gold sun (light_tint 1.66, 1.52, 1.16): the sheet is
# painted in the colours of the board, then cooled by this much, so that pink stays pink and green stays green.
COOLED = {"cherry": (0.86, 0.90, 1.08), "orchard": (0.78, 1.28, 1.27)}
# Below 1 lifts the dark leaves more than the lit ones: seen in the land, the orchard crowns were nearly black.
LIFT = {"cherry": 1.0, "orchard": 0.80}
BRONZE = ((142, 88, 54), (126, 96, 52), (156, 104, 62))
PETALS = ((236, 178, 188), (242, 192, 198), (230, 164, 178), (245, 204, 206))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shade(c, k, warm=0.0):
    return tuple(int(max(0, min(255, v * k * w))) for v, w in zip(c, (1 + warm, 1, 1 - warm)))


class Cell:
    """One spray in a square of side 1, y upwards from the foot of the twig."""

    def __init__(self, seed):
        self.r = random.Random(seed)
        self.size = CELL * OVER
        self.image = Image.new("RGBA", (self.size, self.size), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)

    def px(self, p):
        return (p[0] + 0.5) * self.size, (1 - p[1]) * self.size

    def poly(self, points, colour):
        self.draw.polygon([self.px(p) for p in points], fill=(*(int(v) for v in colour), 255))

    def line(self, points, colour, width):
        at = [self.px(p) for p in points]
        w = max(1, round(width * self.size))
        self.draw.line(at, fill=(*(int(v) for v in colour), 255), width=w, joint="curve")
        for x, y in (at[0], at[-1]):
            self.draw.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=(*(int(v) for v in colour), 255))

    def fits(self, p, reach):
        lim = 0.5 - EDGE / CELL
        return abs(p[0]) + reach < lim and p[1] + reach < 1 - EDGE / CELL and p[1] - reach > 0.02


def along(points, t):
    k = min(len(points) - 2, int(t * (len(points) - 1)))
    f = t * (len(points) - 1) - k
    a, b = points[k], points[k + 1]
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), math.atan2(b[1] - a[1], b[0] - a[0])


def curve(start, angle, length, bend, n=14):
    out, x, y = [start], *start
    for i in range(n):
        a = angle + bend * (i / n)
        x, y = x + math.cos(a) * length / n, y + math.sin(a) * length / n
        out.append((x, y))
    return out


def twig(cell, points, width, colour):
    n = len(points) - 1
    for k, (extra, tone) in enumerate(((0.0035, SEPIA), (0.0, colour))):
        for i in range(n):
            cell.line(points[i : i + 2], shade(tone, 1.0 if not k else 0.9 + 0.25 * i / n), width * (1 - 0.72 * i / n) + extra)


def leaf(cell, foot, angle, length, width, colour, k=1.0, bend=0.5, turn=0.0, gloss=1.0):
    """A bent leaf seen a little from its side: two halves of unlike width, veins, a lit rim and a soft shine."""
    nu, nv = 22, 9
    mid = curve(foot, angle, length, bend, nu)
    grid = []
    for i, p in enumerate(mid):
        u = i / nu
        a = math.atan2(mid[min(nu, i + 1)][1] - mid[max(0, i - 1)][1], mid[min(nu, i + 1)][0] - mid[max(0, i - 1)][0])
        across = (-math.sin(a), math.cos(a))
        # Round shoulder, drawn-out tip, a gently waved margin.
        body = (math.sin(math.pi * u**0.80) ** 0.78) * (1 - 0.32 * u) if 0 < u < 1 else 0.0
        body *= 1 + 0.05 * math.sin(u * 19 + length * 90)
        grid.append([(p[0] + across[0] * v * body * width * (1 + turn * (1 if v > 0 else -1)),
                      p[1] + across[1] * v * body * width * (1 + turn * (1 if v > 0 else -1)))
                     for v in np.linspace(-1, 1, 2 * nv + 1)])
    outline = [row[0] for row in grid] + [row[-1] for row in reversed(grid)]
    light_side = 1 if math.cos(angle + bend * 0.5) < 0.15 else -1  # the light falls from above, a little from the left
    for i in range(nu):
        u = (i + 0.5) / nu
        for j in range(2 * nv):
            v = (j + 0.5) / nv - 1
            side = 1 if v > 0 else -1
            tone = 0.74 + 0.30 * u + (0.13 if side == light_side else -0.10)
            tone += 0.10 * gloss * math.exp(-(((abs(v) - 0.42) / 0.20) ** 2)) * (0.4 + 0.6 * math.sin(math.pi * u)) * (side == light_side)
            warm = 0.05 * (side == light_side) + 0.05 * u
            if abs(v) > 0.82:
                tone, warm = tone * (1.30 if side == light_side else 1.10), warm + 0.04
            cell.poly([grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]], shade(colour, tone * k, warm))
    for i in range(3, nu - 4, 3):  # side veins: a dark thread with a lit one beside it
        for j, side in ((0, -1), (2 * nv, 1)):
            a, b = grid[i][nv], grid[min(nu - 1, i + 3)][j]
            tip = (a[0] + (b[0] - a[0]) * 0.84, a[1] + (b[1] - a[1]) * 0.84)
            lit = 1.0 if side == light_side else 0.82
            cell.line([(a[0], a[1] + 0.0022), (tip[0], tip[1] + 0.0022)], shade(mix(colour, (190, 206, 120), 0.22), 1.12 * k * lit), 0.0018)
            cell.line([a, tip], shade(colour, 0.70 * k * lit), 0.0018)
    cell.line(outline + outline[:1], shade(SEPIA, 0.55 + 0.45 * k), 0.0030)
    cell.line(mid[: nu - 1], shade(mix(colour, (214, 214, 150), 0.42), 1.02 * k), 0.0040)


def petal(cell, centre, angle, r, colour, squash, k):
    """One notched petal, rosy at the heart and pale at the rim; `squash` = (axis, amount) of a flower turned aside."""
    c, s = math.cos(squash[0]), math.sin(squash[0])

    def at(a, q):
        x, y = math.cos(a) * q * r, math.sin(a) * q * r
        along_, over = x * c + y * s, (-x * s + y * c) * squash[1]
        return centre[0] + along_ * c - over * s, centre[1] + along_ * s + over * c

    half = 0.70
    rim = []
    for i in range(17):
        w = i / 8 - 1
        reach = (1 - 0.34 * abs(w) ** 2.6) - 0.13 * math.exp(-((w / 0.16) ** 2))
        rim.append((angle + half * w * (0.94 - 0.16 * abs(w)), reach))
    shine = 1.0 + 0.10 * math.sin(angle + 0.5)
    for q0, q1 in zip(np.linspace(1, 0.12, 9)[:-1], np.linspace(1, 0.12, 9)[1:]):
        heart = max(0.0, 1 - q0 / 0.62) ** 1.1
        tone = mix(mix(colour, (250, 226, 222), 0.55 * max(0.0, q0 - 0.55) / 0.45), (188, 74, 98), 0.80 * heart)
        fan = [at(angle, 0.02)] + [at(angle + (a - angle) * (0.55 + 0.45 * q0), reach * q0) for a, reach in rim]
        cell.poly(fan, shade(tone, k * shine))
    for w in (-0.30, 0.0, 0.30):
        cell.line([at(angle + w * 0.6, 0.28), at(angle + w, 0.70)], shade(mix(colour, (196, 96, 116), 0.38), k), 0.0016)
    cell.line([at(angle, 0.05)] + [at(a, q) for a, q in rim] + [at(angle, 0.05)], shade(ROSE_EDGE, 0.50 + 0.42 * k), 0.0036)


def flower(cell, p, r, colour, k=1.0, tilt=None):
    squash = tilt or (cell.r.uniform(0, math.pi), cell.r.uniform(0.62, 1.0))
    a0, order = cell.r.uniform(0, 6.28), [0, 2, 4, 1, 3]
    for i in order:
        petal(cell, p, a0 + i * 1.2566 + cell.r.uniform(-0.07, 0.07), r * cell.r.uniform(0.92, 1.05), colour, squash, k * cell.r.uniform(0.95, 1.05))
    for i in range(9):
        a, q = a0 + i * 0.70, r * cell.r.uniform(0.20, 0.36)
        tip = (p[0] + math.cos(a) * q, p[1] + math.sin(a) * q)
        cell.line([p, tip], shade((206, 104, 116), k), 0.0018)
        x, y = cell.px(tip)
        d = 0.0050 * cell.size
        cell.draw.ellipse((x - d, y - d, x + d, y + d), fill=(*shade((248, 214, 122), k), 255))


def bud(cell, p, angle, r, k):
    tip = (p[0] + math.cos(angle) * r * 2.0, p[1] + math.sin(angle) * r * 2.0)
    cell.line([p, tip], shade((112, 92, 50), k), 0.005)
    for i in range(3):
        a = angle + (i - 1) * 0.5
        petal(cell, tip, a, r * 1.25, (222, 124, 146), (angle, 0.8), k * (0.86 + 0.08 * i))


def boughs(cell, wide, count, wood, width, longer=0.0):
    """A bent main twig and side twigs left and right of it, longer in the middle."""
    r = cell.r
    main = curve((0, 0.0), math.pi / 2 + r.uniform(-0.12, 0.12), 0.80, r.uniform(-0.25, 0.25))
    out = [main]
    for i in range(count):
        t = 0.14 + 0.66 * i / (count - 1)
        p, a = along(main, t)
        hand = 1 if i % 2 else -1
        out.append(curve(p, a + hand * (wide - 0.35 * t) + r.uniform(-0.10, 0.10), 0.47 + longer * r.uniform(0.0, 1.0) - 0.26 * abs(t - 0.32) - 0.10 * t, -hand * 0.45))
    for b in out[1:]:
        twig(cell, b, width * 0.55, wood)
    twig(cell, main, width, wood)
    return out


def orchard(seed):
    """Glossy leaves on every twig, in three depths: the ones behind darker and bluer, the front ones lit."""
    cell = Cell(seed)
    r = cell.r
    boughs_ = boughs(cell, 1.12, 7, (112, 84, 58), 0.019)
    slots = []
    for j, b in enumerate(boughs_):
        n = 9 if j == 0 else 6
        for i in range(n):
            t = (0.20 if j == 0 else 0.16) + (1.0 - (0.20 if j == 0 else 0.16)) * i / (n - 1)
            p, a = along(b, min(0.999, t))
            hand = 1 if (i + j) % 2 else -1
            slots.append((p, a if i == n - 1 else a + hand * r.uniform(0.60, 1.05), hand, 1.0 if i < n - 1 else 1.08))
    for depth, (share, k) in enumerate(((0.80, 0.72), (0.80, 0.86), (1.0, 1.0))):
        r.shuffle(slots)
        for p, a, hand, big in slots[: int(len(slots) * share * (0.62 if depth < 2 else 0.74))]:
            q = (p[0] + r.gauss(0, 0.018), p[1] + r.gauss(0, 0.018))
            a2, length = a + r.gauss(0, 0.32), r.uniform(0.155, 0.225) * big
            tip = (q[0] + math.cos(a2) * length, q[1] + math.sin(a2) * length)
            if not (cell.fits(tip, 0.035) and cell.fits(q, 0.02)) or q[1] < 0.07:
                continue
            tone = r.choice(GREENS) if depth else (58, 86, 58)
            leaf(cell, q, a2, length, length * r.uniform(0.23, 0.30), tone, k * r.uniform(0.94, 1.08), r.uniform(-0.75, 0.75), r.uniform(-0.38, 0.38))
    return cell


def cherry(seed):
    """Bunches of flowers along the twigs, a few bronze young leaves and buds at the ends."""
    cell = Cell(seed)
    r = cell.r
    boughs_ = boughs(cell, 1.22, 9, (104, 70, 62), 0.018, 0.09)
    spots = []
    for j, b in enumerate(boughs_):
        for i in range(7 if j == 0 else 5):
            t = 0.20 + 0.79 * i / (6 if j == 0 else 4)
            spots.append(along(b, min(0.999, t)))
    for p, a in r.sample(spots, 20):
        a2, length = a + r.choice((-1, 1)) * r.uniform(0.5, 1.1), r.uniform(0.13, 0.19)
        tip = (p[0] + math.cos(a2) * length, p[1] + math.sin(a2) * length)
        if cell.fits(tip, 0.02):
            leaf(cell, p, a2, length, length * 0.24, r.choice(BRONZE), r.uniform(0.85, 1.05), r.uniform(-0.5, 0.5), r.uniform(-0.3, 0.3), 0.7)
    for depth, (each, spread, k) in enumerate(((1, 0.050, 0.60), (1, 0.045, 0.80), (1, 0.036, 1.0), (1, 0.030, 1.06))):
        r.shuffle(spots)
        for p, _ in spots[: int(len(spots) * (0.95, 0.60, 0.42, 0.34)[depth])]:
            for _i in range(each):
                q = (p[0] + r.uniform(-spread, spread) * 0.8, p[1] + r.uniform(-spread, spread) * 0.8)
                size = r.uniform(0.074, 0.104)
                if cell.fits(q, size) and q[1] > 0.12:
                    flower(cell, q, size, r.choice(PETALS) if depth else (216, 150, 172), k * r.uniform(0.95, 1.04))
    for b in boughs_:
        p, a = along(b, 0.999)
        for i in range(3):
            if cell.fits(p, 0.080):
                bud(cell, p, a + (i - 1) * 0.55, r.uniform(0.013, 0.019), 0.98)
    return cell


PAINTERS = {"cherry": cherry, "orchard": orchard}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    sheet = Image.new("RGBA", (CELL * 2, CELL * 2), (0, 0, 0, 0))
    for i, (kind, cell) in enumerate((k, PAINTERS[k](seed)) for k, seed in (("cherry", 11), ("cherry", 29), ("orchard", 41), ("orchard", 57))):
        data = np.asarray(cell.image, float)
        # Average with the cover as weight, so the rims do not darken.
        data = data.reshape(CELL, OVER, CELL, OVER, 4)
        cover = data[..., 3:].sum((1, 3))
        colour = (data[..., :3] * data[..., 3:]).sum((1, 3)) / np.maximum(cover, 1)
        colour = np.minimum(255 * (colour / 255) ** LIFT[kind] * COOLED[kind], 255)
        tile = np.concatenate([colour, cover / OVER**2], -1).round().astype(np.uint8)
        sheet.paste(Image.fromarray(tile, "RGBA"), (i % 2 * CELL, i // 2 * CELL))
        print("cell", i, "cover", round(float((tile[..., 3] > 115).mean()), 3), "mean", colour[cover[..., 0] > 0].mean(0).round())
    sheet.save(out)


if __name__ == "__main__":
    main()
