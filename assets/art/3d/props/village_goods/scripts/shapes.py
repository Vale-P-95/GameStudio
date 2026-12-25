"""Building blocks of the goods: everything is a closed solid of quads, in metres.

Axes as in Godot: X right, Y up, +Z the front. Colours are sRGB hex and multiply the atlas cell.
"""

import contextlib
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

from atlas import CELLS, SIZE

TAU = math.tau
# Rows of single boards and ropes inside their cells: shares of the height.
ROWS = {
    "wood": ((0.088, 0.238), (0.325, 0.483), (0.567, 0.718), (0.727, 0.883)),
    "board": ((0.012, 0.243), (0.268, 0.493), (0.518, 0.742), (0.768, 0.988)),
    "grey": ((0.012, 0.150), (0.178, 0.322), (0.350, 0.486), (0.515, 0.655), (0.685, 0.815)),
    "rope": ((0.066, 0.146), (0.189, 0.269), (0.291, 0.371), (0.569, 0.649), (0.737, 0.817)),
}


def hue(code: str) -> np.ndarray:
    """sRGB hex to the linear colour that glTF vertices carry."""
    c = np.array([int(code[k:k + 2], 16) for k in (1, 3, 5)]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def curve(points, count: int) -> np.ndarray:
    """Smooth line through the points (Catmull-Rom), `count` samples."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    made = []
    for t in np.linspace(0, len(p) - 3 - 1e-9, count):
        k, f = int(t), t - int(t)
        a, b, c, d = p[k:k + 4]
        made.append(0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f
                           + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(made)


def loop(centre, wide, deep, count: int, axis="y", tilt=0.0) -> np.ndarray:
    """Closed ring of points: `wide` and `deep` are its half sizes in the plane across `axis`."""
    a = np.linspace(0, TAU, count + 1)
    zero = np.sin(a) * tilt
    flat = {"y": (np.cos(a) * wide, zero, np.sin(a) * deep),
            "z": (np.cos(a) * wide, np.sin(a) * deep, zero),
            "x": (zero, np.sin(a) * wide, np.cos(a) * deep)}[axis]
    return np.stack(flat, 1) + np.array(centre)


class Solid:
    def __init__(self, name: str, level: int):
        self.level, self.detail = level, (1.0, 0.62, 0.36)[level]
        self.rng = random.Random(name)
        self.verts, self.faces, self.uvs, self.cols = [], [], [], []
        self.frame = Matrix()

    # --- helpers
    def n(self, count: int, least=3) -> int:
        return max(least, round(count * self.detail))

    def near(self, level=0) -> bool:
        """True where the finest details are built."""
        return self.level <= level

    @contextlib.contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
        """Moves what is built inside; angles in degrees about Y, X and Z."""
        kept = self.frame
        turn = (Matrix.Rotation(math.radians(yaw), 4, "Y") @ Matrix.Rotation(math.radians(pitch), 4, "X")
                @ Matrix.Rotation(math.radians(roll), 4, "Z"))
        self.frame = kept @ Matrix.Translation((x, y, z)) @ turn @ Matrix.Scale(scale, 4)
        yield
        self.frame = kept

    def shade(self, colour, spread=0.10) -> np.ndarray:
        """Hex colour, a little lighter or darker and warmer or cooler each time."""
        value, warm = 1 + self.rng.uniform(-spread, spread * 0.6), self.rng.uniform(-0.04, 0.04)
        return hue(colour) * value * np.array([1 + warm, 1, 1 - warm])

    def _row(self, cell: str):
        """One board or rope row of the cell, else the whole cell: u0, v0, u1, v1 shares."""
        if cell in ROWS:
            low, high = self.rng.choice(ROWS[cell])
            return (0.0, low, 1.0, high)
        return (0.0, 0.0, 1.0, 1.0)

    def _uv(self, cell: str, window, u, v):
        x, y, side = CELLS[cell]
        pad = 6 / side
        u = window[0] + (window[2] - window[0]) * min(max(u, 0), 1)
        v = window[1] + (window[3] - window[1]) * min(max(v, 0), 1)
        u, v = min(max(u, pad), 1 - pad), min(max(v, pad), 1 - pad)
        return ((x + u * side) / SIZE, 1 - (y + v * side) / SIZE)

    def part(self, verts, faces, uvs, cols):
        """Adds a closed piece; the winding is turned outwards by its signed volume."""
        moved = [self.frame @ Vector(v) for v in verts]
        middle = sum(moved, Vector()) / len(moved)
        volume = 0.0
        for f in faces:
            a = moved[f[0]] - middle
            for k in range(1, len(f) - 1):
                volume += a.dot((moved[f[k]] - middle).cross(moved[f[k + 1]] - middle))
        base = len(self.verts)
        self.verts += moved
        self.cols += [np.clip(np.broadcast_to(c, 3), 0, 1) for c in cols]
        for f, w in zip(faces, uvs):
            if volume < 0:
                f, w = f[::-1], w[::-1]
            self.faces.append([base + i for i in f])
            self.uvs.append(list(w))

    def grid(self, points, cell, us, vs, colours, window=None, caps=(None, None), wrap=True):
        """Rings of points (rows, sides, 3), closed around; `us` per row, `vs` per side + 1.
        A row shrunk to a point becomes a pole. `caps`: atlas cell of the flat ends."""
        points = np.asarray(points, float)
        rows, sides = points.shape[:2]
        window = window or self._row(cell)
        colours = np.asarray(colours, float)
        if colours.ndim == 1:
            colours = np.broadcast_to(colours, (rows, sides, 3))
        elif colours.ndim == 2:
            colours = np.broadcast_to(colours[:, None], (rows, sides, 3))
        pole = [np.ptp(points[i], axis=0).max() < 1e-6 for i in range(rows)]
        index = lambda i, j: i * sides + (0 if pole[i] else j % sides)
        faces, uvs = [], []
        for i in range(rows - 1):
            for j in range(sides if wrap else sides - 1):
                corners = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
                low_u = math.floor(min(us[i], us[i + 1]) + 1e-6)
                low_v = math.floor(min(vs[j], vs[j + 1]) + 1e-6)
                face, where = [], []
                for a, b in corners:
                    q = index(a, b)
                    if q not in face:
                        face.append(q)
                        where.append(self._uv(cell, window, us[a] - low_u, vs[b] - low_v))
                if len(face) > 2:
                    faces.append(face)
                    uvs.append(where)
        for end, skin in ((0, caps[0]), (rows - 1, caps[1])):
            if skin is None or pole[end]:
                continue
            ring = points[end]
            middle = ring.mean(0)
            _, _, axes = np.linalg.svd(ring - middle)
            flat = (ring - middle) @ axes[:2].T
            reach = np.abs(flat).max() * (1.22 if skin.startswith("ring") else 1.02)
            face = [index(end, j) for j in range(sides)]
            where = [self._uv(skin, (0, 0, 1, 1), 0.5 + a / reach / 2, 0.5 + b / reach / 2)
                     for a, b in flat]
            if end == 0:
                face, where = face[::-1], where[::-1]
            faces.append(face)
            uvs.append(where)
        self.part(points.reshape(-1, 3), faces, uvs, colours.reshape(-1, 3))

    # --- solids
    def tube(self, path, radius, cell="wood", sides=8, colour="#FFFFFF", metres=1.0, caps="ring_a",
             flat=1.0, wobble=0.0, up=(0, 1, 0), spread=0.10, twist=0.0, section=None):
        """Round stick, log or rope along a path. `radius`: number or list spread over the length;
        `metres`: length covered by one width of the cell; `caps`: cell, "round" or None."""
        path = np.asarray(path, float)
        count = len(path)
        sides = self.n(sides)
        radius = np.interp(np.linspace(0, 1, count), np.linspace(0, 1, np.size(radius)), np.atleast_1d(radius))
        along = np.gradient(path, axis=0)
        along /= np.linalg.norm(along, axis=1, keepdims=True)
        side = np.cross(up, along[0])
        if np.linalg.norm(side) < 1e-3:
            side = np.cross((0, 0, 1), along[0])
        rings = []
        seed = self.rng.uniform(0, 99)
        angles = np.linspace(0, TAU, sides, endpoint=False)
        for k in range(count):
            side = side - along[k] * side.dot(along[k])
            side /= np.linalg.norm(side)
            over = np.cross(along[k], side)
            ring = []
            for a in angles:
                r = radius[k] * (section(a) if section else 1.0)
                if wobble:
                    q = Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, k * 0.6 + seed))
                    r *= 1 + wobble * noise.noise(q)
                b = a + twist * k
                ring.append(path[k] + r * (math.cos(b) * side + math.sin(b) * over * flat))
            rings.append(ring)
        rings = np.array(rings)
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        us = length / metres
        if us[-1] < 1:
            us = us + self.rng.uniform(0, 1 - us[-1])
        ends = (caps, caps) if isinstance(caps, str) or caps is None else caps
        if caps == "round":
            tips = [path[0] - along[0] * radius[0] * 0.5, path[-1] + along[-1] * radius[-1] * 0.5]
            rings = np.concatenate([np.repeat(tips[0][None, None], sides, 1), rings,
                                    np.repeat(tips[1][None, None], sides, 1)])
            us = np.concatenate([[us[0]], us, [us[-1]]])
            ends = (None, None)
        half = sides // 2
        vs = [1 - abs(1 - 2 * j / sides) for j in range(sides + 1)] if half else None
        self.grid(rings, cell, us, vs, self.shade(colour, spread), caps=ends)

    def rope(self, path, radius=0.008, colour="#E8D8B8", sides=5):
        self.tube(path, radius, "rope", sides, colour, metres=max(radius * 55, 0.2), caps="round")

    def board(self, start, end, wide, thick, cell="wood", up=(0, 1, 0), colour="#FFFFFF", worn=0.006,
              rings=3, bend=0.0, spread=0.12, metres=1.5):
        """Sawn board with chamfered, uneven edges; `up` is the normal of its wide face."""
        start, end, up = (np.array(q, float) for q in (start, end, up))
        length = np.linalg.norm(end - start)
        along = (end - start) / length
        side = np.cross(up, along)
        side /= np.linalg.norm(side)
        up = np.cross(along, side)
        c = min(worn, thick * 0.35, wide * 0.35)
        w, t = wide / 2, thick / 2
        outline = np.array([(-w + c, t), (w - c, t), (w, t - c), (w, -t + c), (w - c, -t),
                            (-w + c, -t), (-w, -t + c), (-w, t - c)])
        inner = max(1, round(rings * self.detail)) if self.level < 2 else 0
        stops = [0, c / length, *[(k + 1) / (inner + 1) for k in range(inner)], 1 - c / length, 1]
        if self.level == 2:
            stops = [0, 1]
        elif rings == 0:
            stops = [0, 1]
        elif rings == 1:
            stops = [0, c / length, 1 - c / length, 1]
        rows = []
        for t_ in stops:
            shrink = 1 - c / max(w, t) * 0.9 if t_ in (0, 1) and len(stops) > 2 else 1.0
            sway = [self.rng.uniform(-1, 1) * min(0.0045, thick * 0.10) for _ in range(2)]
            middle = start + along * length * t_ + up * (bend * 4 * t_ * (1 - t_) + sway[0]) + side * sway[1]
            grow = shrink * self.rng.uniform(0.965, 1.0)
            rows.append([middle + side * a * grow + up * b * shrink for a, b in outline])
        vs = [0.08, 0.92, 0.98, 0.86, 0.80, 0.14, 0.10, 0.02, 0.08]
        us = np.array(stops) * length / metres
        if us[-1] < 1:
            us = us + self.rng.uniform(0, 1 - us[-1])
        else:
            us = us / us[-1]
        self.grid(rows, cell, us, _Folded(vs), self.shade(colour, spread), caps=("ring_a", "ring_b"))

    def lathe(self, profile, cell="clay", sides=16, colour="#FFFFFF", around=2, centre=(0, 0, 0),
              deep=1.0, wobble=0.0, tints=None, flutes=0.0, spread=0.06, upright=False, share=1.0):
        """Turned around Y. `profile`: (radius, height) from the bottom; start and end at radius 0.
        `around`: widths of the cell in one turn; `deep`: Z over X; `tints`: hex per profile point."""
        around = max(1, around)
        sides = max(around * max(1, round(sides * self.detail / around)), 4)
        seed = self.rng.uniform(0, 99)
        rows = []
        for r, y in profile:
            ring = []
            for j in range(sides):
                a = TAU * j / sides
                k = 1 + wobble * noise.noise(Vector((math.cos(a) * 1.4, y * 5, math.sin(a) * 1.4 + seed)))
                k *= 1 + flutes * (j % 2)
                lift = wobble * 0.25 * r * noise.noise(Vector((math.cos(a) * 2, seed, math.sin(a) * 2)))
                ring.append((centre[0] + r * k * math.cos(a), centre[1] + y + lift,
                             centre[2] + r * k * math.sin(a) * deep))
            rows.append(ring)
        p = np.array(profile, float)
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        us = 1 - length / length[-1] * share * 0.999
        base = self.shade(colour, spread)
        cols = np.array([base * hue(t) for t in tints]) if tints else base
        vs = [j * around / sides for j in range(sides + 1)]
        if upright:  # the grain of the cell (its u) runs up the wall
            self.grid(rows, cell, us, vs, cols, window=(0, 0, 1, 1))
        else:
            self._across(rows, cell, us, vs, cols)

    def _across(self, rows, cell, up_share, turn_share, cols):
        """Grid whose picture stands upright: u around, v from top to bottom."""
        plain = self._uv
        self._uv = lambda c, w, u, v: plain(c, w, v, u)
        self.grid(rows, cell, up_share, turn_share, cols, window=(0, 0, 1, 1))
        self._uv = plain

    def blob(self, centre, size, cell="plain", colour="#FFFFFF", sides=9, rows=5, wobble=0.15,
             tints=None, yaw=None, pitch=0.0, roll=0.0, pinch=0.0, spread=0.10, around=1):
        """Rounded lump: loaf, turnip, dumpling, coal. `size` full width, height, depth; `tints`
        from the bottom up; `pinch` pulls the top to a tip. Its origin is its middle."""
        rows = max(4, round(rows * self.detail)) + 1
        profile = []
        for k in range(rows + 1):
            a = -math.pi / 2 + math.pi * k / rows
            r, y = math.cos(a) * 0.5, math.sin(a) * 0.5
            if pinch and y > 0:
                r, y = r * (1 - pinch * y * 1.2), y * (1 + pinch * 0.5)
            profile.append((max(r, 0) if 0 < k < rows else 0, y))
        if tints:
            hexes = [tints[min(len(tints) - 1, int(k / (rows + 1) * len(tints)))] for k in range(rows + 1)]
        yaw = self.rng.uniform(0, 360) if yaw is None else yaw
        with self.at(*centre, yaw=yaw, pitch=pitch, roll=roll):
            self.frame = self.frame @ Matrix.Diagonal((size[0], size[1], size[2], 1))
            self.lathe(profile, cell, sides, colour, around, wobble=wobble, spread=spread,
                       tints=hexes if tints else None)

    def sheet(self, points, thick=0.006, cell="linen", colour="#FFFFFF", scale=(1, 1), shades=None,
              turn=False):
        """Cloth or hide with its own thickness through a grid of points (rows, columns, 3).
        `scale`: how much of the cell it covers; `shades`: brightness per point."""
        p = np.asarray(points, float)
        m, k = p.shape[:2]
        across, down = np.gradient(p, axis=1), np.gradient(p, axis=0)
        normal = np.cross(across, down)
        normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
        tone = self.shade(colour, 0.06)
        shades = np.ones((m, k)) if shades is None else np.asarray(shades)
        verts = np.concatenate([(p + normal * thick / 2).reshape(-1, 3), (p - normal * thick / 2).reshape(-1, 3)])
        cols = np.concatenate([(shades[..., None] * tone).reshape(-1, 3)] * 2)
        su, sv = self.rng.uniform(0, 1 - scale[0]), self.rng.uniform(0, 1 - scale[1])

        def where(i, j):
            u, v = su + scale[0] * j / (k - 1), sv + scale[1] * i / (m - 1)
            return self._uv(cell, (0, 0, 1, 1), v if turn else u, u if turn else v)

        faces, uvs, half = [], [], m * k
        for i in range(m - 1):
            for j in range(k - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                faces.append([a * k + b for a, b in q])
                uvs.append([where(a, b) for a, b in q])
                faces.append([half + a * k + b for a, b in q[::-1]])
                uvs.append([where(a, b) for a, b in q[::-1]])
        rim = ([(0, j) for j in range(k)] + [(i, k - 1) for i in range(1, m)]
               + [(m - 1, j) for j in range(k - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)])
        for a, b in zip(rim, rim[1:] + rim[:1]):
            q = [a[0] * k + a[1], half + a[0] * k + a[1], half + b[0] * k + b[1], b[0] * k + b[1]]
            faces.append(q)
            uvs.append([where(*a), where(*a), where(*b), where(*b)])
        # Outwards by construction: `part` measures volumes, too small to trust on a cloth.
        flip = np.dot(np.cross(verts[1] - verts[0], verts[k] - verts[0]), normal[0, 0]) < 0
        base = len(self.verts)
        self.verts += [self.frame @ Vector(v) for v in verts]
        self.cols += [np.clip(c, 0, 1) for c in cols]
        for f, w in zip(faces, uvs):
            self.faces.append([base + i for i in (f[::-1] if flip else f)])
            self.uvs.append(w[::-1] if flip else w)

    def fish(self, length, variant=0, bend=0.0, thick=1.0, colour="#FFFFFF"):
        """Along +X from the tail to the head, back up (+Y), centred; `bend` curls it sideways."""
        shape = ((0.0, 0.004, 0.004), (0.035, 0.075, 0.05), (0.15, 0.118, 0.085), (0.33, 0.142, 0.095),
                 (0.56, 0.112, 0.068), (0.78, 0.052, 0.030), (0.89, 0.034, 0.016))
        if self.level == 2:
            shape = shape[:1] + shape[2:4] + shape[-1:]
        sides = 8 if self.level == 0 else 6 if self.level == 1 else 4
        rows, us = [], []
        curl = lambda t: bend * length * (t - 0.4) ** 2
        for t, tall, wide in shape:
            ring = []
            for j in range(sides):
                a = TAU * j / sides
                ring.append(((0.5 - t) * length, math.cos(a) * tall * length,
                             math.sin(a) * wide * length * thick + curl(t)))
            rows.append(ring)
            us.append(t)
        vs = [1 - abs(1 - 2 * j / sides) for j in range(sides + 1)]
        top = 0.4375 * variant
        window = (0, top + 0.004, 1, top + 0.433)
        tone = self.shade(colour, 0.08)
        self.grid(rows, "fish", us, _Folded(vs), tone, window=window, caps=(None, "fish"))
        skin = np.array([0.55, 0.60, 0.62]) if variant == 0 else np.array([0.60, 0.50, 0.32])
        tail = [(0.86, 0.02), (1.02, 0.115), (0.95, 0.0), (1.02, -0.105), (0.86, -0.02)]
        self._fin(tail, length, curl, skin * tone)
        if self.near(1):
            self._fin([(0.30, 0.13), (0.40, 0.19), (0.58, 0.115), (0.45, 0.10)], length, curl, skin * tone)
            self._fin([(0.55, -0.10), (0.63, -0.15), (0.70, -0.07), (0.62, -0.06)], length, curl, skin * tone)

    def _fin(self, outline, length, curl, colour):
        t = 0.007 * length
        ring = [[((0.5 - a) * length, b * length, curl(a) + s) for a, b in outline] for s in (-t, t)]
        k = len(outline)
        window = (0.1, 0.88, 0.9, 0.99)
        flat = [self._uv("fish", window, a, 0.5 + b * 3) for a, b in outline]
        if k == 5:  # the tail is hollow: cut it in two along the middle
            pieces = ([0, 1, 2], [0, 2, 4], [2, 3, 4])
        else:
            pieces = ([0, 1, 2], [0, 2, 3])
        faces, uvs = [], []
        for q in pieces:
            faces += [q, [k + i for i in q[::-1]]]
            uvs += [[flat[i] for i in q], [flat[i] for i in q[::-1]]]
        for j in range(k):
            i = (j + 1) % k
            faces.append([i, j, k + j, k + i])
            uvs.append([flat[i], flat[j], flat[j], flat[i]])
        self.part([*ring[0], *ring[1]], faces, uvs, [colour] * (2 * k))

    def slab(self, wide, tall, deep, side_cell, top_cell, colour="#FFFFFF", side_colour=None,
             worn=0.006, skew=0.0, top_window=None, spread=0.05):
        """Block standing on y=0: the sides take one cell and the two faces another."""
        sway = [self.rng.uniform(-skew, skew) for _ in range(2)]
        c = min(worn, tall * 0.4)
        w, d = wide / 2, deep / 2
        corner = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d),
                  (-w, d - c), (-w, -d + c)]
        rows = []
        for y, inset in ((0, c), (c, 0), (tall - c, 0), (tall, c)):
            k = y / tall
            rows.append([(x * (1 - inset / w) + sway[0] * k, y, z * (1 - inset / d) + sway[1] * k)
                         for x, z in corner])
        us = np.array([0, c, tall - c, tall]) / tall
        run = np.cumsum([0, wide - 2 * c, c, deep - 2 * c, c, wide - 2 * c, c, deep - 2 * c, c])
        vs = run / run[-1] * 2
        vs = [v if v <= 1 else 2 - v for v in vs]
        self._across_folded(rows, side_cell, us, vs, self.shade(side_colour or colour, spread))
        window = top_window or (0, 0, 1, 1)
        tone = self.shade(colour, spread)
        for row, sign in ((rows[0], -1), (rows[-1], 1)):
            lifted = [(x, y + sign * 0.0006, z) for x, y, z in row]
            face = list(range(8)) if sign < 0 else list(range(8))[::-1]
            where = [self._uv(top_cell, window, 0.5 + x / wide, 0.5 + z / deep) for x, y, z in lifted]
            base = len(self.verts)
            self.verts += [self.frame @ Vector(v) for v in lifted]
            self.cols += [np.clip(tone, 0, 1)] * 8
            self.faces.append([base + i for i in face])
            self.uvs.append([where[i] for i in face])

    def _across_folded(self, rows, cell, us, vs, cols):
        plain = self._uv
        self._uv = lambda c, w, u, v: plain(c, w, v, u)
        self.grid(rows, cell, us, _Folded(vs), cols, window=(0, 0, 1, 1))
        self._uv = plain

    # --- finish
    def finish(self, name: str, ground: bool, material) -> bpy.types.Object:
        mesh = bpy.data.meshes.new(name)
        turned = [(v.x, -v.z, v.y) for v in self.verts]
        mesh.from_pydata(turned, [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [q for f in self.uvs for w in f for q in w])
        mesh.polygons.foreach_set("use_smooth", [True] * len(self.faces))
        mesh.set_sharp_from_angle(angle=math.radians(52))
        light = self._contact(mesh, ground)
        cols = np.array(self.cols) * np.stack([light, light ** 1.12, light ** 1.28], 1)
        paint = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        paint.data.foreach_set("color", np.hstack([cols, np.ones((len(cols), 1))]).ravel())
        mesh.materials.append(material)
        made = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(made)
        firm = made.modifiers.new("firm", "WEIGHTED_NORMAL")
        firm.keep_sharp, firm.weight = True, 60
        return made

    def _contact(self, mesh, ground: bool, rays=26, reach=0.16) -> np.ndarray:
        """Soft dark in the joints and under the parts, baked in the vertex colours."""
        points = [v.co.copy() for v in mesh.vertices]
        faces = [tuple(p.vertices) for p in mesh.polygons]
        if ground:
            k = len(points)
            points += [Vector(q) for q in ((-9, -9, -0.002), (9, -9, -0.002), (9, 9, -0.002), (-9, 9, -0.002))]
            faces.append((k, k + 1, k + 2, k + 3))
        tree = BVHTree.FromPolygons(points, faces)
        ways = []
        for k in range(rays):
            y = 1 - (k + 0.5) / rays
            r, a = math.sqrt(1 - y * y), k * 2.399963
            ways.append(Vector((r * math.cos(a), r * math.sin(a), y)))
        made = np.empty(len(mesh.vertices))
        for i, v in enumerate(mesh.vertices):
            turn = Vector((0, 0, 1)).rotation_difference(v.normal)
            shut = total = 0.0
            for w in ways:
                hit = tree.ray_cast(v.co + v.normal * 0.003, turn @ w, reach)[3]
                total += w.z
                if hit is not None:
                    shut += w.z * (1 - hit / reach) ** 0.7
            made[i] = 1 - 0.62 * min(1, shut / total * 1.15)
        return made


class _Folded(list):
    """Side coordinates that go up and come back: no tile to subtract."""

    def __init__(self, values):
        super().__init__(min(v, 0.9999) for v in values)
