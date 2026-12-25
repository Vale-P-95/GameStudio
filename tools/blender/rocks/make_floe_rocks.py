"""Ice, snow and rocks of the Floe, after the plate floe-1-rocce-terreni: pressure ridges of tilted
slabs, floating plates, wind-carved drifts, black basalt columns in frozen spray, lichen rocks
split by blue ice, dark stones of the old beach and ice rubble.

Usage: python make_floe_rocks.py <repo root> [name ...]
The colours are linear, in the vertices. Ice wears floe_ice.gdshader (veins and snow on the flat
tops come from there), the rest storybook_stone.gdshader with a white paint. No textures.
"""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import make_cliff as cliff  # noqa: E402


def lin(code):
    c = np.array([int(code[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


SNOW, SNOW_SHADE = lin("F1ECEA"), lin("B2BDE6")
ICE_PALE, ICE, ICE_DEEP = lin("C4E2F2"), lin("66AEDC"), lin("1F62B0")
BASALT, BASALT_PALE = lin("26252B"), lin("55545C")
GREY, GREY_DARK = lin("6E7686"), lin("454B5A")
LICHEN, RUST = lin("9A9E72"), lin("8A6248")


def joined(parts):
    starts = np.cumsum([0] + [len(p[0]) for p in parts])
    return (np.concatenate([p[0] for p in parts]),
            np.concatenate([p[1] + at for p, at in zip(parts, starts)]),
            np.concatenate([p[2] for p in parts]))


def turned(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    return points @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def mix(a, b, t):
    t = np.clip(t, 0, 1)[:, None]
    return a * (1 - t) + b * t


def normals(points, faces):
    out = np.zeros_like(points)
    flat = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
    for i in range(faces.shape[1]):
        np.add.at(out, faces[:, i], flat)
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]


def tipped(points, angle):
    c, s = np.cos(angle), np.sin(angle)
    return points @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def rock(rng, size, detail, base, dark, snow=0.55, moss=0.0):
    """An angular stone: dark in the joints, lichen in patches, snow where it looks up."""
    points, faces, data = cliff.stone(rng, size, detail)
    colour = mix(base, dark, data[:, 1] + (data[:, 0] - 0.5) * 0.8)
    up = normals(points, faces)[:, 2]
    a, b = cliff.waves(rng, 3.2 / max(size, 0.3)), cliff.waves(rng, 8.0 / max(size, 0.3))
    n = a(points[:, 0] + points[:, 2], points[:, 1] - points[:, 2]) + 0.5 * b(points[:, 0], points[:, 2] + points[:, 1])
    if moss:
        colour = mix(colour, LICHEN, (n - 0.15) * 4 * moss)
        colour = mix(colour, RUST, (-n - 0.45) * 3 * moss)
    colour = mix(colour, SNOW, (up - 1 + snow + 0.22 * n) * 5)
    return points, faces, colour


def broken_plate(rng, wide, deep, thick, level):
    """A plate of ice snapped off the shelf: straight broken sides, sharp corners, a face with
    shallow steps. Few points far away, the same corners at every level of detail."""
    corners = rng.integers(5, 8)
    turn = np.sort((np.arange(corners) + rng.uniform(-0.28, 0.28, corners)) / corners * 2 * np.pi)
    reach = rng.uniform(0.80, 1.10, corners)
    slant = rng.uniform(-0.10, 0.10, (corners, 2))
    bits = np.random.default_rng(rng.integers(1 << 30))
    shape = np.stack([np.cos(turn) * reach * wide / 2, np.sin(turn) * reach * deep / 2], -1)
    steps = (5, 2, 1)[level]
    outline, lean = [], []
    for i in range(corners):
        a, b = shape[i], shape[(i + 1) % corners]
        across = np.array([b[1] - a[1], a[0] - b[0]]) / max(np.hypot(*(b - a)), 1e-6)
        for k in range(steps):
            t = 0 if k == 0 else (k + bits.uniform(-0.3, 0.3)) / steps
            nick = 0 if k == 0 else bits.uniform(-0.07, 0.035) * min(wide, deep) * 0.5
            outline.append(a + (b - a) * t + across * nick)
            lean.append(slant[i] * (1 - t) + slant[(i + 1) % corners] * t)
    outline, lean, n = np.array(outline), np.array(lean), len(outline)
    small = min(wide, deep)
    # Height share and inset of every ring, from the foot to the lip.
    rings = {0: ((0, 0.05), (0.34, 0.0), (0.72, 0.02), (0.94, 0.005), (1.0, 0.03)),
             1: ((0, 0.05), (0.92, 0.0), (1.0, 0.03)), 2: ((0, 0.04), (1.0, 0.0))}[level]
    points, colour = [], []
    streak = bits.uniform(-0.20, 0.20, n)  # ice splits upright: a tone runs from the lip to the foot
    for share, inset in rings:
        ring = outline * (1 - inset * 2) + lean * thick * (share - 0.5) * 2
        rise = np.full(n, (share - 0.5) * thick)
        if 0 < share < 0.9 and level == 0:
            ring = ring * (1 + bits.uniform(-0.025, 0.035, n))[:, None]
            rise = rise + bits.uniform(-0.05, 0.05, n) * thick
        points.append(np.column_stack([ring, rise]))
        tone = share + (streak if level == 0 else 0) * np.ones(n)
        colour.append(mix(ICE_DEEP, ICE, 0.05 + tone * 0.95))
        colour[-1] = mix(colour[-1], ICE_PALE, (tone - 0.80) * 3.0)
    faces = []
    for r in range(len(rings) - 1):
        for j in range(n):
            a, b = r * n + j, r * n + (j + 1) % n
            faces += [[a, b, b + n], [a, b + n, a + n]]
    top = (len(rings) - 1) * n
    if level == 0:  # a broken step on the upper face
        inner = outline * bits.uniform(0.45, 0.72, n)[:, None]
        way = bits.uniform(0, 6.28)
        shed = outline @ [np.cos(way), np.sin(way)] > small * 0.12
        points.append(np.column_stack([inner, thick * 0.5 + 0.004 - shed * min(0.03, thick * 0.08)]))
        colour.append(mix(ICE_PALE, ICE, shed * 0.45 + bits.uniform(-0.1, 0.1, n)))
        for j in range(n):
            a, b = top + j, top + (j + 1) % n
            faces += [[a, b, b + n], [a, b + n, a + n]]
        top += n
    points.append([[0, 0, thick * 0.5 + 0.015], [0, 0, -thick * 0.5]])
    colour.append([ICE_PALE, ICE_DEEP])
    end = top + n
    faces += [[top + j, top + (j + 1) % n, end] for j in range(n)]
    faces += [[(j + 1) % n, j, end + 1] for j in range(n)]
    return np.concatenate(points), np.array(faces), np.concatenate(colour)


def put(piece, at, lean=0.0, turn=0.0, roll=0.0):
    """Leans a piece over its own axes, turns it and moves it."""
    points, faces, colour = piece
    c, s = np.cos(roll), np.sin(roll)
    points = tipped(points, lean) @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    return turned(points, turn) + np.array(at), faces, colour


def crumbs(rng, count, spots, size, level):
    """Broken bits lying where `spots` puts them, big ones first."""
    parts = []
    for i in range(count):
        wide = size[1] * (1 - i / count) ** 1.6 + size[0]
        tall = wide * rng.uniform(0.35, 0.75)
        x, y = spots(rng)
        lean, turn = rng.uniform(-0.6, 0.6), rng.uniform(0, 6.28)
        piece = broken_plate(rng, wide, wide * rng.uniform(0.55, 0.95), tall, min(level + 1, 2))
        if i < count // (1, 2, 4)[level]:
            parts.append(put(piece, (x, y, tall * 0.25), lean, turn))
    return parts


def ridge(seed, level):
    """A pressure ridge: the pack has pushed the sheet over itself, so the slabs lean one way and
    overlap like tiles, taller in the middle, over the sheet that still floats."""
    rng = np.random.default_rng(seed)
    parts = []
    for x in (-1.7, 1.5):
        parts.append(put(broken_plate(rng, 4.2, rng.uniform(3.0, 3.6), 0.55, level),
                         (x, rng.uniform(-0.15, 0.15), 0.02), 0, rng.uniform(-0.1, 0.1)))
    count = 8
    for i in range(count):
        t = i / (count - 1)
        tall = np.sin(np.pi * (0.12 + 0.76 * t))
        long = 1.7 + 2.0 * tall + rng.uniform(-0.4, 0.5)
        lean = -(0.18 + 0.50 * tall + rng.uniform(-0.16, 0.22))
        if i == 1:
            lean = 0.32  # one slab has slid back
        piece = broken_plate(rng, long, rng.uniform(1.7, 2.9), rng.uniform(0.30, 0.52), level)
        rise = abs(np.sin(lean)) * long * 0.42 + 0.24
        parts.append(put(piece, (-2.5 + 4.6 * t, rng.uniform(-0.55, 0.55), rise), lean,
                         rng.uniform(-0.45, 0.45), rng.uniform(-0.16, 0.16)))

    def foot(r):
        way, far = r.uniform(0, 6.28), r.uniform(0.75, 1.12)
        return np.cos(way) * far * 3.4, np.sin(way) * far * 1.9
    parts += crumbs(rng, 34, foot, (0.16, 0.85), level)
    parts += crumbs(rng, 14, lambda r: (r.uniform(-2.2, 2.4), r.uniform(-1.1, 1.1)), (0.25, 0.5), level)
    return joined(parts)


def rubble(seed, level):
    """What a ridge throws over the edge as it closes: a low spill of splinters."""
    rng = np.random.default_rng(seed)

    def spill(r):
        far = r.uniform(0, 1) ** 0.7 * 1.5
        way = r.normal(0.0, 0.55)
        return np.cos(way) * far - 0.7, np.sin(way) * far
    return joined(crumbs(rng, 18, spill, (0.10, 0.42), level))


def kit_plate_a(level):
    """The big plate she can stand on: as wide as its collider (3 x 2.3 m, top at 0.34)."""
    rng = np.random.default_rng(41)
    parts = [put(broken_plate(rng, 4.1, 3.2, 0.74, level), (0, 0, -0.03), 0, 0.1)]
    for x, y, size in ((2.25, 0.55, 0.95), (-2.15, -0.85, 1.1), (0.7, -1.85, 0.8)):
        bit = put(broken_plate(rng, size, size * 0.75, 0.34, max(level, 1)), (x, y, -0.04),
                  rng.uniform(-0.12, 0.12), rng.uniform(0, 6))
        if level < 2 or size < 1.1:  # far away a splinter stands in for the third bit
            parts.append(bit)
    # Splinters the pressure has stood up against the short sides, clear of the collider.
    for x, y, size, lean, turn in ((-1.98, 0.35, 1.25, -0.62, 0.15), (-1.85, -0.75, 0.8, -0.45, -0.3),
                                   (2.02, -0.35, 0.85, 0.42, 0.2)):
        if level < 2 or size > 1.0:
            splinter = broken_plate(rng, size * 0.8, size, 0.20, 2 if level else 1)
            parts.append(put(splinter, (x, y, 0.27), lean, turn))
    return joined(parts)


def kit_plate_b(level):
    """Six small plates of one sheet that broke in place: their sides still match."""
    rng = np.random.default_rng(57)
    parts = []
    for x, y, size in ((-1.25, 0.5, 1.45), (0.15, 0.95, 1.05), (1.25, 0.15, 1.6), (-0.15, -0.5, 1.25),
                       (-1.45, -0.9, 0.85), (0.95, -1.15, 0.95)):
        piece = broken_plate(rng, size, size * rng.uniform(0.7, 0.9), rng.uniform(0.26, 0.36),
                             0 if level == 0 and size > 1.3 else max(level, 1))
        tipped_up = 0.15 if size == 0.85 else 0.0  # one has caught on its neighbour
        parts.append(put(piece, (x, y, -0.05 + rng.uniform(-0.03, 0.03) + tipped_up * 0.35),
                         rng.uniform(-0.07, 0.07) - tipped_up, rng.uniform(0, 6)))
    return joined(parts)


def drift(level):
    """Snow carved by a wind that blows along +Y: a long fluted back, hooks on the crest, a lip
    over a violet hollow."""
    nx = (34, 16, 7)[level]
    v = {0: (0, .10, .22, .34, .46, .58, .70, .80, .88, .92, .95, .97, .985, 1),
         1: (0, .25, .5, .75, .88, .94, .97, 1), 2: (0, .45, .88, .95, 1)}[level]
    # The section, from the toe in the wind to the lee: distance and height of the crest line.
    at = np.interp(v, (0, .30, .60, .80, .88, .92, .95, .97, 1), (-1.15, -.66, -.10, .30, .50, .36, .30, .48, .95))
    up = np.interp(v, (0, .30, .60, .80, .88, .92, .95, .97, 1), (-.12, .22, .60, .88, 1.0, .74, .34, .08, -.12))
    lee = np.interp(v, (0, .84, .90, .97, 1), (0, 0, 1, 1, .45))
    wave = cliff.waves(np.random.default_rng(3), 1.7)
    points, colour = [], []
    for i in range(nx + 1):
        u = i / nx
        x = -2.3 + 4.6 * u
        swell = np.sin(np.pi * u) ** 0.75
        hook = np.abs(np.cos(u * 9.0 + 0.9 * np.sin(u * 5))) ** 3
        tall = 0.94 * swell * (0.60 + 0.34 * hook + 0.10 * np.sin(u * 7 + 0.8))
        line = 0.22 * np.sin(u * 4.4) + 0.30 * hook * swell
        for k in range(len(v)):
            back = v[k] < 0.88
            flute = 0.045 * np.sin(x * 7.5 + 2.2 * at[k] + 1.5 * wave(x, at[k])) * swell * (0.15 < v[k] < 0.86)
            z = up[k] * tall + flute if up[k] > 0 else up[k]
            y = at[k] * (0.45 + 0.55 * swell) + line * np.clip(v[k] * 1.4, 0, 1)
            points.append([x + 0.10 * np.sin(at[k] * 3) * swell, y, z])
            shade = lee[k] * (0.55 + 0.45 * swell) if not back else max(0.0, -flute * 9)
            colour.append(SNOW * (1 - shade) + SNOW_SHADE * shade)
    n = len(v)
    index = np.arange((nx + 1) * n).reshape(nx + 1, n)
    quads = np.stack([index[:-1, :-1], index[1:, :-1], index[1:, 1:], index[:-1, 1:]], -1)
    return np.array(points), quads.reshape(-1, 4), np.array(colour)


def column(rng, radius, height, level):
    """A six-sided basalt column: flat faces, crisp corners, cross joints, a broken head."""
    corners = np.arange(6) * np.pi / 3 + np.pi / 6 + rng.uniform(-0.09, 0.09, 6)
    reach = radius * rng.uniform(0.95, 1.06, 6)
    shape = np.stack([np.cos(corners) * reach, np.sin(corners) * reach], -1)
    bits = np.random.default_rng(rng.integers(1 << 30))
    tilt, tone = rng.uniform(-0.16, 0.16, 2), rng.uniform(0.0, 0.55)
    outline = shape
    if level == 0:
        half = (shape + np.roll(shape, -1, 0)) / 2 * rng.uniform(0.97, 1.02, 6)[:, None]
        outline = np.stack([shape, half], 1).reshape(-1, 2)
    n = len(outline)
    rings = [(-0.45, 1.0, 0.0)]
    if level < 2:  # the joints a column breaks along
        for z in np.cumsum(rng.uniform(0.38, 0.95, 6)):  # at uneven heights, never in rows
            if z > height - 0.25:
                break
            shift = rng.uniform(0.965, 1.03)
            rings += [(z - 0.02, rings[-1][1], 0.1), (z, 0.955, 0.7), (z + 0.02, shift, 0.0)]
            if level == 1:
                rings = rings[:-3] + [(z, shift, 0.3)]
    rings += [(height - 0.07, rings[-1][1], 0.0), (height, 0.93, -0.8)]
    points, colour = [], []
    for i, (z, share, dark) in enumerate(rings):
        ring = np.column_stack([outline * share, np.full(n, z)])
        if i >= len(rings) - 2:
            ring[:, 2] += outline @ tilt + bits.uniform(-0.025, 0.012, n) * (level == 0)
        points.append(ring)
        shade = tone + 0.25 * (np.arange(n) % (2 if level == 0 else 1) == 0) - dark
        colour.append(mix(BASALT, BASALT_PALE, shade * np.ones(n)) * (1 - 0.55 * max(dark, 0)))
    if level == 0:
        ring = np.column_stack([outline * bits.uniform(0.45, 0.68, n)[:, None], np.full(n, height)])
        ring[:, 2] += outline @ tilt * 0.55 + bits.uniform(-0.02, 0.012, n)
        points.append(ring)
        # Snow stays in the lower half of the head.
        low = np.clip(-(outline @ tilt) / (radius * 0.08) + bits.uniform(-1.2, 0.4, n), 0, 1)
        colour.append(mix(mix(BASALT, BASALT_PALE, tone + bits.uniform(0.1, 0.6, n)), SNOW, low))
    count = len(points)
    points.append([[0, 0, height + 0.01]])
    colour.append([BASALT_PALE if level == 0 else BASALT_PALE * 0.6 + SNOW * 0.4])
    faces = []
    for i in range(count - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces += [[a, b, b + n], [a, b + n, a + n]]
    last = (count - 1) * n
    faces += [[last + j, last + (j + 1) % n, count * n] for j in range(n)]
    return np.concatenate(points), np.array(faces), np.concatenate(colour)


def skirt(rng, reach, height, level):
    """The frozen spray around the foot of a rock: it ran down in ribs and froze in a sheet."""
    around, out = ((66, 9), (32, 5), (14, 3))[level]
    a, t = np.meshgrid(np.linspace(0, 2 * np.pi, around, endpoint=False), np.linspace(0, 1, out))
    lumps, edge = cliff.waves(rng, 4.0), cliff.waves(rng, 1.8)
    r = reach * (0.42 + 0.58 * t) * (1 + 0.20 * edge(np.cos(a) * 2, np.sin(a) * 2) * t)
    x, y = r * np.cos(a), r * np.sin(a)
    drip = np.abs(np.sin(a * 11 + 2 * lumps(x, y)))
    z = height * np.maximum(1 - t * 1.35, 0) ** 1.3 * (0.45 + 0.55 * drip) + 0.05 * (1 - t) - 0.06 * t
    points = np.stack([x, y, z], -1).reshape(-1, 3)
    index = np.arange(around * out).reshape(out, around)
    nxt = np.roll(index, -1, axis=1)
    faces = np.concatenate([np.stack([index[:-1], index[1:], nxt[1:]], -1).reshape(-1, 3),
                            np.stack([index[:-1], nxt[1:], nxt[:-1]], -1).reshape(-1, 3)])
    colour = mix(SNOW, ICE_PALE, (1 - drip.ravel()) * 1.2 + t.ravel() * 0.5)
    colour = mix(colour, ICE, (0.45 - drip.ravel()) * 1.6 * (t.ravel() < 0.7))
    return points, faces, colour


def basalt(seed, level):
    """The stump of a colony of columns in the sea: tall in the middle, worn in steps outside."""
    rng = np.random.default_rng(seed)
    parts = [skirt(rng, 3.0, 1.05, level)]
    peak = rng.uniform(-0.35, 0.35, 2)
    for row in range(-3, 4):
        for col in range(-3, 4):
            x, y = col * 0.88 + (row % 2) * 0.44, row * 0.762
            far = np.hypot(x - peak[0], y - peak[1])
            tall = 2.45 - 1.05 * max(far - 0.45, 0) + rng.choice([-0.42, -0.12, 0.10, 0.26])
            piece = column(rng, 0.505, max(tall, 0.3), level)
            if far < 2.0 + rng.uniform(-0.35, 0.1):
                parts.append(put(piece, (x, y, 0)))
    for _ in range(8):
        piece = column(rng, rng.uniform(0.10, 0.24), 0.1, max(level, 1))
        way, far = rng.uniform(0, 6.28), rng.uniform(2.1, 3.0)
        if level < 2:
            parts.append(put(piece, (np.cos(way) * far, np.sin(way) * far, 0.12), rng.uniform(0.3, 1.5), way))
    return joined(parts)


def split(seed, level):
    """A grey rock cleft by the ice that still fills it: flat broken faces look at each other."""
    rng = np.random.default_rng(seed)
    parts = []
    for side, size, lean in ((1, 1.75, -0.10), (-1, 1.95, 0.11)):
        points, faces, _ = cliff.stone(rng, size, 5)
        points = points / np.abs(points).max(0)
        # A boulder that stands on its foot: straight below the middle, narrower towards the top.
        z = points[:, 2]
        stand = 1 / np.sqrt(np.maximum(1 - np.minimum(z, 0) ** 2, 0.22)) * (0.92 - 0.24 * z)
        points = points * np.stack([stand, stand, np.ones_like(z)], -1) * [1.0, 1.1, 1.45] * size / 1.8
        # The cleft: everything past a plane is gone.
        cut = 0.45
        inner = points[:, 0] * side > cut
        points[:, 0] = np.where(inner, side * (cut + 0.04 * np.sin(points[:, 2] * 5)), points[:, 0])
        n = cliff.waves(rng, 1.8)(points[:, 0] + points[:, 2], points[:, 1] - points[:, 2])
        fine = cliff.waves(rng, 6.0)(points[:, 1] + points[:, 0], points[:, 2])
        up = normals(points, faces)[:, 2]
        colour = mix(GREY, GREY_DARK, 0.4 + 0.5 * n - 0.4 * up)
        colour = mix(colour, LICHEN, (n + 0.7 * fine - 0.35) * 5 * ~inner)
        colour = mix(colour, RUST, (-points[:, 2] - 0.55 + 0.5 * fine) * 1.6 * ~inner)
        colour = mix(colour, SNOW, (up - 0.80 + 0.25 * fine) * 6)
        parts.append(put((points, faces, colour), (-side * (cut + 0.13), rng.uniform(-0.12, 0.12), 0.85), lean))
    wedge = broken_plate(rng, 1.9, 1.7, 0.24, max(level, 1))
    parts.append(put(wedge, (0.0, 0.0, 0.85), 1.57))
    for i in range(12):
        size = 0.55 * (1 - i / 12) ** 1.5 + 0.10
        piece = rock(rng, size, 3, GREY, GREY_DARK, 0.45, 0.5)
        way = rng.uniform(0, 6.28)
        parts.append(put(piece, (np.cos(way) * rng.uniform(1.7, 2.6), np.sin(way) * 1.9, size * 0.2)))
    return joined(parts)


def shingle(seed, level):
    """The big stones the waves of the old beach left on top, half sunk, frost on their backs."""
    rng = np.random.default_rng(seed)
    tones = (BASALT, lin("4B4A52"), GREY_DARK, lin("5A5048"))
    parts = []
    for i in range(16):
        size = 0.27 * (1 - i / 16) ** 1.4 + 0.07
        tone = tones[rng.integers(len(tones))]
        piece = rock(rng, size, 2, tone, tone * 0.55, 0.26 if i % 5 == 3 else -1.0)
        far = rng.uniform(0.1, 1.0) * (0.5 + i / 16)
        way = rng.uniform(0, 6.28)
        if level < 2 or i < 8:
            parts.append(put(piece, (np.cos(way) * far * 1.4, np.sin(way) * far * 0.8, size * 0.12)))
    return joined(parts)


ROCKS, KIT = "assets/art/3d/environments/rocks", "assets/art/3d/environments/floe"
ICE_PAINT, SNOW_PAINT = "M_HP_FloeIce", "M_FL_Snow"
# name: (builder, triangles per level (0: as built), shading angle, folder, material)
MODELS = {
    "fl_ridge_a": (lambda i: ridge(11, i), (0, 0, 0), 0.10, ROCKS, ICE_PAINT),
    "fl_ridge_b": (lambda i: ridge(27, i), (0, 0, 0), 0.10, ROCKS, ICE_PAINT),
    "fl_rubble": (lambda i: rubble(5, i), (0, 0, 0), 0.10, ROCKS, ICE_PAINT),
    "fl_basalt": (lambda i: basalt(8, i), (0, 0, 0), 0.16, ROCKS, "stone"),
    "fl_split": (lambda i: split(4, i), (6000, 1600, 400), 0.28, ROCKS, "stone"),
    "fl_shingle": (lambda i: shingle(2, i), (1500, 500, 130), 0.35, ROCKS, "stone"),
    "floe_ice_plate_a": (kit_plate_a, (0, 0, 0), 0.26, KIT, ICE_PAINT),
    "floe_ice_plate_b": (kit_plate_b, (0, 0, 0), 0.26, KIT, ICE_PAINT),
    "floe_snow_drift": (drift, (0, 0, 0), 9.0, KIT, SNOW_PAINT),
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    for name in argv[1:] or MODELS:
        build, targets, angle, folder, paint = MODELS[name]
        for level, target in enumerate(targets):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            points, faces, colours = build(level)
            of_kit = folder == KIT
            piece = name + (("", "_LOD1", "_LOD2")[level] if of_kit else f"_LOD{level}")
            item = cliff.add_mesh(piece, points, faces, np.clip(colours, 0, 1))
            item.data.materials[0].name = paint
            full = len(faces) * (faces.shape[1] - 2)
            if 0 < target < full:
                thin = item.modifiers.new("thin", "DECIMATE")
                thin.ratio = target / full
                bpy.ops.object.modifier_apply(modifier=thin.name)
            item.data.shade_smooth()
            if angle < 1.0:  # broken faces stay crisp, only nearly flat neighbours are smoothed
                item.data.set_sharp_from_angle(angle=angle)
            path = Path(argv[0]) / folder / (name if of_kit else "") / f"{piece}.glb"
            bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB",
                                      export_yup=True, export_tangents=False, export_apply=True,
                                      export_vertex_color="ACTIVE", export_all_vertex_colors=False)
            item.data.calc_loop_triangles()
            low, high = points.min(0), points.max(0)
            print(piece, len(item.data.loop_triangles), "tris", np.round(low, 2), np.round(high, 2))


if __name__ == "__main__":
    main()
