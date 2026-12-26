"""Finer leaves and fuller masses for the flora of Stillmere and the Cedar Deep.

Painters: a leaf is modelled in small quads (cool root, warm tip, a lit and a shaded half, panels that
swell between the veins, a lit rim) under the same thin sepia edge as before. `matched` keeps the mean
colour of the region it repaints, so the plants keep their place in the palette of the land.
Geometry: ribbons that take a slice of their picture, so a leaf has one size whatever the length of the
card, and normals that belong to the mass and not to the card.
"""

import math

import numpy as np
from atlas import Piece, edge_of, own_tone
from make_tree import UP, unit
from PIL import Image, ImageDraw, ImageFilter
from tree_textures import lerp

COOL, WARM = (26, 42, 62), (255, 242, 190)
LIGHT = (-0.52, 0.85)
GOLDEN = 2.39996


# --- painters ------------------------------------------------------------------------------

def matched(new, old):
    """Paints `new` and brings the mean colour of its opaque part to the one of `old`."""

    def paint(piece, rng):
        before = Piece(piece.w // 3, piece.h // 3)
        old(before, np.random.default_rng(7))
        new(piece, rng)
        want, have = _mean(before.image), _mean(piece.image)
        pixels = np.asarray(piece.image).astype(np.float32)
        pixels[..., :3] = np.clip(pixels[..., :3] * (want / np.maximum(have, 1.0)), 0, 255)
        piece.image = Image.fromarray(pixels.astype(np.uint8))
        piece.draw = ImageDraw.Draw(piece.image)

    return paint


def _mean(image):
    pixels = np.asarray(image).astype(np.float32)
    solid = pixels[..., 3] > 128
    return pixels[solid][:, :3].mean(0)


def shade_under(piece, points, amount=0.30, reach=0.014):
    """The soft shadow a leaf throws on what is already painted, before the leaf itself."""
    pts = [piece.at(x + reach * 0.6, y - reach) for x, y in points]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = int(reach * piece.w) + 4
    box = (max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad), min(piece.w, int(max(xs)) + pad),
           min(piece.h, int(max(ys)) + pad))
    if box[2] <= box[0] or box[3] <= box[1]:
        return
    mask = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
    ImageDraw.Draw(mask).polygon([(x - box[0], y - box[1]) for x, y in pts], fill=255)
    mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(reach * piece.w * 0.35))).astype(np.float32) / 255
    part = np.asarray(piece.image.crop(box)).astype(np.float32)
    k = (mask * amount)[..., None]
    part[..., :3] = part[..., :3] * (1 - k) + np.array(COOL, np.float32) * k
    piece.image.paste(Image.fromarray(part.astype(np.uint8)), box[:2])
    piece.draw = ImageDraw.Draw(piece.image)


def fine_leaf(piece, root, angle, length, wide, colour, curl=0.0, peak=0.42, veins=6, width=1.3, steps=16,
              rib=None, shadow=0.28, teeth=0.0, blunt=0.72, glow=1.0):
    """A pointed leaf from `root` along `angle`, in units of the piece width, `wide` of its length."""
    ux, uy = math.cos(angle), math.sin(angle)
    aspect = piece.w / piece.h
    power = math.log(0.5) / math.log(peak)

    def at(t, f):
        """`t` along the leaf, `f` across it from -1 to 1 (left of the way it grows is +)."""
        t = min(1.0, max(0.0, t))
        half = math.sin(math.pi * t ** power) ** blunt * wide * length * 0.5
        half *= 1 + teeth * ((t * 9) % 1 - 0.5)
        bend = curl * t * t * length
        x = ux * t * length - uy * (bend + f * half)
        y = uy * t * length + ux * (bend + f * half)
        return (root[0] + x, root[1] + y * aspect)

    outline = [at(i / 16, 1) for i in range(17)] + [at(i / 16, -1) for i in range(16, -1, -1)]
    if shadow:
        shade_under(piece, outline, shadow)
    sunny = 1 if (-uy) * LIGHT[0] + ux * LIGHT[1] > 0 else -1
    bands = 5 if wide * length * piece.w > 60 else 2
    steps = steps * 2 if length * piece.w > 180 else steps
    for side in (-1, 1):
        for i in range(steps):
            t = (i + 0.5) / steps
            for j in range(bands):
                f = (j + 0.5) / bands
                if side == sunny:
                    tone = lerp(colour, WARM, (0.07 + 0.15 * f + 0.07 * t) * glow)
                else:
                    tone = lerp(colour, COOL, 0.32 - 0.14 * f)
                tone = lerp(tone, COOL, 0.20 * (1 - t) ** 2)
                if veins:
                    # The blade swells between one vein and the next.
                    tone = lerp(tone, COOL, 0.05 + 0.05 * math.sin((t - 0.2 * f) * veins * math.tau))
                a, b = j / bands * side, (j + 1) / bands * side
                piece.shape([at(i / steps, a), at((i + 1.15) / steps, a), at((i + 1.15) / steps, b), at(i / steps, b)], tone)
    rib = rib or lerp(colour, (240, 232, 190), 0.50)
    for k in range(veins):
        t = 0.10 + 0.66 * k / veins
        for side in (-1, 1):
            tone = lerp(rib, colour, 0.35 if side == sunny else 0.60)
            piece.line([at(t, 0), at(t + 0.10, 0.45 * side), at(t + 0.17, 0.82 * side)], tone, width * 0.45)
    if length * piece.w > 60:
        piece.line([at(i / steps, 0) for i in range(int(steps * 0.55) + 1)], rib, width * 0.95)
        piece.line([at(i / steps, 0) for i in range(int(steps * 0.92) + 1)], rib, width * 0.55)
    piece.line(outline + outline[:1], edge_of(colour), width)
    piece.line([at(i / steps, sunny * 0.90) for i in range(int(steps * 0.28), int(steps * 0.94))],
               lerp(colour, WARM, 0.52 * glow), width * 0.55)


def lobed_leaf(piece, heart, outline, ribs, colour, vein, width=2.0, bands=6, shadow=0.0, forks=2, relief=0.16):
    """A leaf whose veins spread from `heart` (maple, heart, kidney): every panel between two veins
    has a lit flank and a shaded one. `ribs` are the ends of the main veins."""
    if shadow:
        # One leaf of a spray: its own green, and veins that stand out of it.
        shade_under(piece, outline, shadow, 0.016)
        colour = own_tone(colour, heart)
        vein = lerp(vein, colour, 0.15)
        relief *= 1.35
    aspect = piece.w / piece.h

    def way(p):
        return math.atan2((p[1] - heart[1]) / aspect, p[0] - heart[0])

    def turn(a):
        return math.atan2(math.sin(a), math.cos(a))

    angles = sorted(way(r) for r in ribs)
    n = len(outline)
    for k in range(n):
        a, b = outline[k], outline[(k + 1) % n]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        d = way(mid)
        gaps = [turn(d - r) for r in angles]
        near = min(gaps, key=abs)
        slope = math.sin(min(1.0, abs(near) / 0.30) * math.pi * 0.5) * (1 if near > 0 else -1)
        # The flank that looks at the light of the picture.
        flank = slope * (-math.sin(d) * LIGHT[0] + math.cos(d) * LIGHT[1])
        half = math.cos(d) * LIGHT[0] + math.sin(d) * LIGHT[1]
        for j in range(bands):
            r0, r1 = j / bands, (j + 1) / bands
            r = (j + 0.5) / bands
            tone = lerp(colour, COOL, 0.26 * (1 - r) ** 1.5)
            push = relief * flank * (0.35 + 0.65 * r) + 0.10 * half
            tone = lerp(tone, WARM, min(0.5, push + 0.05)) if push > 0 else lerp(tone, COOL, min(0.5, -push * 1.5))
            q = [(heart[0] + (p[0] - heart[0]) * s, heart[1] + (p[1] - heart[1]) * s)
                 for p, s in ((a, r0), (b, r0), (b, min(1.0, r1 + 0.02)), (a, min(1.0, r1 + 0.02)))]
            piece.shape(q, tone)

    def on(end, t, off=0.0):
        dx, dy = end[0] - heart[0], (end[1] - heart[1]) / aspect
        return (heart[0] + dx * t - dy * off, heart[1] + (dy * t + dx * off) * aspect)

    for i, end in enumerate(ribs):
        bend = 0.03 * math.sin(i * 2.1)
        for f in range(forks):
            t = 0.34 + 0.46 * f / max(1, forks)
            for s in (-1, 1):
                piece.line([on(end, t, bend), on(end, t + 0.13, bend + s * 0.10), on(end, t + 0.22, bend + s * 0.21)],
                           lerp(vein, colour, 0.45), width * 0.45)
        piece.line([heart, on(end, 0.5, bend), on(end, 0.93)], vein, width * 0.55)
        piece.line([heart, on(end, 0.42, bend)], vein, width * 0.95)
    piece.line(outline + outline[:1], edge_of(colour), width)
    # Light caught by the rim that looks at the sun of the picture.
    for k in range(n):
        a, b = outline[k], outline[(k + 1) % n]
        m = way(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        if math.cos(m) * LIGHT[0] + math.sin(m) * LIGHT[1] > 0.30:
            q = [(heart[0] + (p[0] - heart[0]) * 0.955, heart[1] + (p[1] - heart[1]) * 0.955) for p in (a, b)]
            piece.line(q, lerp(colour, WARM, 0.50), width * 0.5)


def willow_whip(piece, rng, front, back):
    """A hanging whip: from the top a thin twig, long narrow leaves that fall along it in two depths,
    the odd one turned to its silver back."""
    pts = []
    sway = rng.uniform(0.7, 1.3)
    for i in range(41):
        t = i / 40
        pts.append((0.5 + 0.07 * math.sin(t * math.pi * 2 * sway + 0.4) * min(1, t * 3), 1.0 - 0.86 * t))
    for depth, count in ((0, 17), (1, 30)):
        if depth:
            piece.line(pts, (104, 92, 62), 2.6)
        for k in range(count):
            t = min(0.99, (k + rng.uniform(0, 0.8)) / count)
            at = pts[int(t * 40)]
            side = 1 if k % 2 else -1
            angle = -math.pi / 2 + side * (rng.uniform(0.16, 0.80) if depth else rng.uniform(0.30, 1.0))
            length = rng.uniform(0.50, 0.88) * (1.0 - 0.15 * t)
            colour = lerp(front, (206, 204, 128), rng.uniform(0, 0.24) + 0.10 * t)
            if depth and rng.random() < 0.13:
                colour = lerp(back, front, 0.25)
            if not depth:
                colour = lerp(colour, COOL, 0.30)
            fine_leaf(piece, at, angle, length, rng.uniform(0.12, 0.165), colour, curl=-side * rng.uniform(0.05, 0.42),
                      veins=0, width=1.1, peak=0.40, steps=12, shadow=0.24 if depth else 0)
    fine_leaf(piece, pts[-1], -math.pi / 2 + 0.1, 0.5, 0.17, lerp(front, (206, 204, 128), 0.3), veins=0, width=1.1)


def sprig(piece, rng, colours, twig, count=15, long=(0.34, 0.46), wide=0.27, peak=0.52, spread=(0.35, 1.0), top=0.62,
          veins=5, base=0.05, tip=None, droop=0.0, glow=1.0, loose=0.0):
    """A shoot from the bottom centre: leaves behind it, the shoot, leaves before it."""
    bow = rng.uniform(-0.05, 0.05)

    def on(t):
        return (0.5 + bow * math.sin(math.pi * t), base + (top - base) * t)

    order = [(0, k) for k in range(count // 3)] + [(1, k) for k in range(count - count // 3)]
    drawn = False
    for depth, k in order:
        if depth and not drawn:
            piece.line([(0.5, 0.0)] + [on(t) for t in np.linspace(0, 1, 8)], twig, 3.6)
            drawn = True
        many = count - count // 3 if depth else count // 3
        t = (k + rng.uniform(0.1, 0.7)) / many
        side = 1 if (k + depth) % 2 else -1
        side = -side if rng.random() < loose else side
        angle = math.pi / 2 - side * rng.uniform(*spread) * (1.15 - 0.55 * t)
        colour = colours[int(rng.integers(0, len(colours)))]
        if tip:
            colour = lerp(colour, tip, 0.45 * t ** 2)
        colour = lerp(colour, COOL, 0.30) if not depth else colour
        fine_leaf(piece, on(t), angle, rng.uniform(*long) * (1.0 - 0.15 * t), wide * rng.uniform(0.85, 1.15), colour,
                  curl=side * rng.uniform(-0.05, 0.12) - side * droop, peak=peak, veins=veins if depth else 0, width=1.4, glow=glow)
    fine_leaf(piece, on(1.0), math.pi / 2 + rng.uniform(-0.2, 0.2), min(long[1], (0.97 - top) / (piece.w / piece.h)),
              wide, lerp(colours[0], tip or colours[0], 0.5), peak=peak, veins=veins, width=1.4, glow=glow)


def round_outline(rng, notch, lobes, wave, reach=0.478):
    """The rim of a kidney leaf, its notch at the bottom, with fine teeth."""
    pts = []
    for i in range(145):
        a = -math.pi / 2 + math.tau * i / 145
        away = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
        r = reach * (1 - notch * math.exp(-((away / 0.24) ** 2)))
        r *= 1 - wave * (1 - abs(math.sin(a * lobes / 2))) - rng.uniform(0, 0.007)
        pts.append((0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r))
    return pts


def round_leaf(piece, rng, colour, vein, notch=0.60, lobes=17, wave=0.05):
    pts = round_outline(rng, notch, lobes, wave)
    ends = [pts[int(10 + 124 * i / 8)] for i in range(9)]
    lobed_leaf(piece, (0.5, 0.34), pts, ends, colour, vein, 2.0, 7, forks=3)


# --- geometry ------------------------------------------------------------------------------

def ribbon(plant, piece, path, widths, side, tone, mass, openness, share=0.8, v=(0.0, 1.0), u=(0.0, 1.0), twist=0.0,
           fold=0.0, own=0.30):
    """A card along `path` that wears the slice `u`, `v` of its picture and turns by `twist` radians
    from root to tip. `mass(p)` gives the normal of the crown there; `own` is the share of the card."""
    cols = 3 if fold else 2
    last = len(path) - 1
    points, normals, uvs = [], [], []
    for i, p in enumerate(path):
        t = i / last
        along = unit(path[min(i + 1, last)] - path[max(i - 1, 0)])
        flat = side - along * np.dot(side, along)
        if np.linalg.norm(flat) < 1e-3:
            flat = np.cross(along, UP) + np.array([1e-3, 0, 0])
        across = unit(flat)
        face = np.cross(across, along)
        a = twist * (t - 0.5)
        across, face = across * math.cos(a) + face * math.sin(a), face * math.cos(a) - across * math.sin(a)
        n = mass(p)
        if np.dot(face, n) < 0:
            face = -face
        row, nrow, urow = [], [], []
        for j in range(cols):
            x = j / (cols - 1) - 0.5
            row.append(p + across * widths[i] * x + face * fold * (0.5 - abs(x) * 2) * math.sin(math.pi * min(1, t + 0.1)))
            nrow.append(unit(n * (1 - own) + face * own + across * x * 0.35))
            urow.append((u[0] + (u[1] - u[0]) * (x + 0.5), v[0] + (v[1] - v[0]) * t))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, float(np.clip(openness, 0.02, 1.0)))


def leaf_disc(plant, piece, centre, axis, turn, radius, rings, sectors, tone, cup=0.12, rim=0.16, wave=0.05, share=0.45,
              openness=None):
    """A round leaf on its stalk: hollow in the middle, its rim rolls down and waves. The notch lies
    towards `turn`, like Plant.disc."""
    axis = unit(axis)
    from make_tree import side_axes
    a, b = side_axes(axis)
    a2 = a * math.cos(turn) + b * math.sin(turn)
    b2 = np.cross(axis, a2)
    grid = np.zeros((rings + 1, sectors + 1, 3))
    uvs = []
    for i in range(rings + 1):
        r = (i / rings) ** 0.85
        urow = []
        for j in range(sectors + 1):
            ang = math.tau * j / sectors
            lift = cup * math.sin(math.pi * min(1.0, r * 0.72)) - rim * r ** 4 \
                + wave * math.sin(ang * 4 + tone * 20) * r ** 2 + wave * 0.6 * math.sin(ang * 7 + tone * 50) * r ** 4
            grid[i, j] = centre + (a2 * math.cos(ang) + b2 * math.sin(ang)) * r * radius + axis * lift * radius
            urow.append((0.5 + 0.488 * r * math.sin(ang), 0.5 - 0.488 * r * math.cos(ang)))
        uvs.append(urow)
    dr = np.gradient(grid, axis=0)
    wide = np.concatenate([grid[:, -2:-1], grid, grid[:, 1:2]], 1)
    da = wide[:, 2:] - wide[:, :-2]
    n = np.cross(dr, da)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    n[0] = axis
    n[(n @ axis) < 0] *= -1
    normals = [[n[i, j] * 0.8 + UP * 0.2 for j in range(sectors + 1)] for i in range(rings + 1)]
    plant.grid(piece, list(grid), normals, uvs, tone, share, openness)
