"""Finer leaves and fuller masses for the flora of the Narrows, the Floe and Scrivenhold.

Painters: `leaf` paints one leaf in facets (a gradient from root to tip, a lit half with a bright
rim, a cool half, a dark crease along the midrib, curved veins, a thin sepia edge). `same_mean`
repaints a region of an atlas in place and gives it back its old mean colour, so the models that
share the region, the tints of the lands and the far levels keep their tone.
Geometry: `blade3d` is a leaf bent along its length, `scatter` spreads points evenly over a
density field, `clamp` holds the outline of a rebuilt plant to the box of the old one."""

import copy
import math

import numpy as np
from PIL import Image
from atlas import SUPER, Piece
from make_tree import UP, unit
from scipy.interpolate import CubicSpline
from tree_textures import INK, lerp

WARM, COOL = (255, 244, 196), (30, 44, 64)


# --- paint ---------------------------------------------------------------------------------

def lance(wide, peak=0.45, blunt=0.75):
    """Half outline of a lance or oval leaf, `wide` across for a length of 1."""
    power = math.log(0.5) / math.log(peak)
    return [(0.5 * wide * math.sin(math.pi * min(1.0, t ** power)) ** blunt, t) for t in np.linspace(0, 1, 17)]


HEART = [(0.0, 0.10), (0.10, 0.02), (0.24, 0.0), (0.37, 0.06), (0.45, 0.20), (0.45, 0.37), (0.38, 0.53),
         (0.25, 0.68), (0.12, 0.81), (0.04, 0.92), (0.0, 1.0)]
IVY = [(0.0, 0.15), (0.10, 0.05), (0.20, 0.0), (0.32, 0.02), (0.31, 0.12), (0.25, 0.25), (0.34, 0.34), (0.49, 0.50),
       (0.36, 0.53), (0.22, 0.56), (0.15, 0.68), (0.07, 0.86), (0.0, 1.0)]


def _resample(half, steps):
    p = np.array(half, float)
    if half is HEART:
        # The heart is round: a curve through its points.
        p = CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, 60))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = np.linspace(0, s[-1], steps + 1)
    return np.stack([np.interp(at, s, p[:, 0]), np.interp(at, s, p[:, 1])], 1)


def leaf(piece, half, root, angle, length, colour, curl=0.0, width=2.0, steps=14, veins=4, lit=-1,
         rim=0.16, depth=1.0, gloss=0.0, rib=0.45, base=0.0):
    """One leaf from `root` along `angle` (pi/2 = up). `length` is in widths of the piece, `half`
    the right half of its outline, `lit` the side in the sun, `depth` the strength of the shading, `base`
    how dark the leaf is at its root, where its neighbours crowd over it."""
    aspect = piece.w / piece.h
    ux, uy = math.cos(angle), math.sin(angle)

    def place(x, y):
        x = x + curl * y * y
        return (root[0] + (ux * y + uy * x) * length, root[1] + (uy * y - ux * x) * length * aspect)

    edge = _resample(half, steps)
    y0, y1 = edge[0][1], edge[-1][1]
    mid = np.stack([np.zeros(steps + 1), np.linspace(y0, y1, steps + 1)], 1)
    bands = (0.0, 0.14, 0.52, 0.84, 1.0)
    for side in (-lit, lit):
        for u0, u1 in zip(bands, bands[1:]):
            u = (u0 + u1) / 2
            for i in range(steps):
                t = (i + 0.5) / steps
                if side == lit:
                    tone = lerp(colour, COOL, depth * 0.20 * max(0.0, 0.45 - t))
                    tone = lerp(tone, WARM, depth * (0.03 + 0.15 * t + (rim if u > 0.84 else 0.0)))
                else:
                    tone = lerp(colour, COOL, depth * (0.34 - 0.16 * t - 0.08 * u))
                if u0 == 0.0:
                    tone = lerp(tone, COOL, 0.16 * depth)
                tone = lerp(tone, (10, 18, 34), base * (1 - t) ** 2)
                quad = []
                for k, v in ((i, u0), (i + 1, u0), (i + 1, u1), (i, u1)):
                    p = mid[k] + (edge[k] - mid[k]) * v
                    quad.append(place(side * p[0], p[1]))
                piece.shape(quad, tone)
    pale = lerp(colour, (240, 236, 190), rib)
    for k in range(veins):
        i = int(steps * (0.10 + 0.62 * k / max(1, veins)))
        j = min(steps - 1, i + max(2, steps // 5))
        for side in (-1, 1):
            a, b = mid[i], edge[j]
            bow = (a[0] + (b[0] - a[0]) * 0.55, a[1] + (b[1] - a[1]) * 0.35)
            end = a + (b - a) * 0.88
            line = [place(side * a[0], a[1]), place(side * bow[0], bow[1]), place(side * end[0], end[1])]
            piece.line(line, lerp(pale, colour, 0.45 if side == lit else 0.62), width * 0.5)
    if gloss:
        streak = [place(lit * edge[k][0] * f, edge[k][1] * 0.8 + mid[k][1] * 0.2)
                  for k, f in ((int(steps * 0.30), 0.45), (int(steps * 0.5), 0.62), (int(steps * 0.72), 0.5),
                               (int(steps * 0.5), 0.40))]
        piece.shape(streak, lerp(colour, (255, 255, 240), gloss))
    piece.line([place(0, y) for y in np.linspace(y0, y0 + (y1 - y0) * 0.9, 6)], pale, width * 0.75)
    outline = [place(x, y) for x, y in edge] + [place(-x, y) for x, y in edge[::-1]]
    piece.line(outline + outline[:1], lerp(colour, INK, 0.60), width)


def same_mean(new, old, gain=1.0):
    """`new` painted in the place of `old`, moved to the mean colour the region had; `gain` corrects
    it where the cards of the model overlap and hide the darker part of the piece."""

    def paint(piece, rng):
        before = Piece(piece.w // SUPER, piece.h // SUPER)
        old(before, copy.deepcopy(rng))
        new(piece, rng)
        a, b = (np.asarray(p.image).astype(np.float32) for p in (before, piece))
        ma, mb = (np.average(x[..., :3].reshape(-1, 3), axis=0, weights=x[..., 3].reshape(-1)) for x in (a, b))
        out = b.copy()
        # A gain and not a shift: the shades keep their hue.
        out[..., :3] = np.clip(b[..., :3] * (gain * ma / np.maximum(mb, 1.0)), 0, 255)
        piece.image = Image.fromarray(out.astype(np.uint8))

    return paint


def spots(count, reach):
    """Even points of a disc of radius `reach` round the middle of a piece: x, y, angle, radius."""
    for i in range(count):
        r = reach * math.sqrt((i + 0.5) / count)
        a = i * 2.39996
        yield 0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r, a, r


# --- geometry ------------------------------------------------------------------------------

def blade3d(plant, piece, root, along, normal, length, width, tone, share=0.5, openness=0.9, steps=2, sag=0.12,
            fold=0.0, flip=False):
    """A leaf from `root` along `along`, its face to `normal`; it bows by `sag` of its length.
    `flip` for pieces painted with the tip at the bottom."""
    along = unit(along)
    normal = unit(normal - along * np.dot(normal, along))
    side = np.cross(along, normal)
    points, normals, uvs = [], [], []
    cols = 3 if fold else 2
    for i in range(steps + 1):
        t = i / steps
        # Bows up in the middle and falls at the tip.
        p = root + along * length * t + normal * length * sag * (1.6 * t - 2.6 * t * t)
        n = unit(normal + along * sag * (5.2 * t - 1.6))
        row, nrow, urow = [], [], []
        for j in range(cols):
            x = j / (cols - 1) - 0.5
            row.append(p + side * width * x - normal * fold * width * (1 - 2 * abs(x)))
            nrow.append(n)
            urow.append((x + 0.5, 1 - t if flip else t))
        points.append(row)
        normals.append(nrow)
        uvs.append(urow)
    plant.grid(piece, points, normals, uvs, tone, share, openness)


def scatter(rng, count, draw, density, tries=9):
    """`count` points of `draw()` accepted by `density` (0 to 1), each the farthest of a few from
    those already laid: even like leaves that look for light, never in rows."""
    out = np.zeros((count, 2))
    for k in range(count):
        best, far = None, -1.0
        for _ in range(tries):
            while True:
                p = np.asarray(draw(rng), float)
                if rng.random() < density(p):
                    break
            d = float(np.min(np.sum((out[:k] - p) ** 2, 1))) if k else 1.0
            if d > far:
                best, far = p, d
        out[k] = best
    return out


def clamp(mesh, low, high):
    """Holds the leaves inside the outline of the plant (metres, Blender axes)."""
    mesh.v = [np.clip(v, low, high) for v in mesh.v]
