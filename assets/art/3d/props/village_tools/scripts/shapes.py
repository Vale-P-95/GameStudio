"""Hand-made shapes for the village tools: every part is a loft of closed loops.

Space of the glb: metres, +Y along the handle towards the thumb, +Z the front.
Each part reads one lane of the shared atlas (lanes.py): U runs along the part, V goes
around it and back again, so that a handle has no visible seam.
"""

import math
import random

import numpy as np
from lanes import END_DISCS, LANES, MARGIN, SIZE

DENSITY = 2048.0  # texels per metre on a big tool


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def ellipse(rx, ry=None, n=10, turn=0.0):
    a = np.arange(n) * 2 * math.pi / n + turn
    return np.stack([np.cos(a) * rx, np.sin(a) * (rx if ry is None else ry)], 1)


def slab(w, h, bevel, corner=2):
    """Rectangle w x h with real, rounded bevels."""
    out = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(corner):
            a = math.radians(start + 90 * k / max(corner - 1, 1))
            out.append(
                (
                    sx * (w / 2 - bevel) + math.cos(a) * bevel,
                    sy * (h / 2 - bevel) + math.sin(a) * bevel,
                )
            )
    return np.array(out)


def plane(points, origin, across, up):
    """Puts a flat section in space."""
    points = np.asarray(points, float)
    return (
        np.asarray(origin, float)
        + points[:, :1] * np.asarray(across, float)
        + points[:, 1:2] * np.asarray(up, float)
    )


class Tool:
    def __init__(self, name, density=DENSITY, seed=1):
        self.name, self.density = name, density
        self.rng = random.Random(seed)
        self.points, self.faces, self.uvs, self.tints = [], [], [], []

    # -- mesh -----------------------------------------------------------------

    def loft(self, loops, lane, tint=1.0, caps=("flat", "flat"), side_lane=None, u0=None):
        """Skin over closed loops. `side_lane(i, j)` may give another lane to a single face.

        `tint` is a number, a colour, or a function (point, i, j) -> number or colour."""
        loops = [np.asarray(q, float) for q in loops]
        n, first = len(loops[0]), len(self.points)
        middles = [q.mean(0) for q in loops]
        # Outside is on the right of the direction of travel: check it once on the fattest loop.
        fat = max(range(len(loops)), key=lambda i: np.ptp(loops[i], 0).sum())
        q, travel = loops[fat], middles[-1] - middles[0]
        if len(loops) > 2 and np.linalg.norm(travel) < 1e-6:
            travel = middles[min(fat + 1, len(loops) - 1)] - middles[max(fat - 1, 0)]
        area = sum(np.cross(q[j] - middles[fat], q[(j + 1) % n] - middles[fat]) for j in range(n))
        turned = float(np.dot(area, travel)) < 0
        for i, q in enumerate(loops):
            for j, p in enumerate(q):
                self.points.append(p)
                self.tints.append(self._tint(tint, p, i, j))
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(middles, axis=0), axis=1))])
        # Loops that open like a dish travel sideways, not along the axis.
        side = [
            np.linalg.norm(loops[i + 1] - loops[i], axis=1).mean() for i in range(len(loops) - 1)
        ]
        run = np.maximum(run, np.concatenate([[0], np.cumsum(side)]))
        start = self.rng.random() if u0 is None else u0
        step = np.linalg.norm(np.roll(loops[fat], -1, 0) - loops[fat], axis=1)
        round_ = np.concatenate([[0], np.cumsum(step)])
        whole = round_[-1]
        for i in range(len(loops) - 1):
            for j in range(n):
                k = (j + 1) % n
                a, b = first + i * n, first + (i + 1) * n
                quad = [(a + j, i, j), (a + k, i, j + 1), (b + k, i + 1, j + 1), (b + j, i + 1, j)]
                which = (side_lane(i, j) if side_lane else None) or lane
                uv = []
                for _, row, col in quad:
                    s = round_[col]
                    uv.append(self._uv(which, start, run[row], min(s, whole - s), whole / 2))
                self._face([v for v, _, _ in quad], uv, turned)
        for end, kind in enumerate(caps):
            if kind:
                ring = list(range(first, first + n)) if end == 0 else None
                ring = ring or list(range(first + (len(loops) - 1) * n, first + len(loops) * n))
                self._cap(ring, lane, kind, turned if end else not turned)
        return self

    def _tint(self, tint, p, i, j):
        value = tint(p, i, j) if callable(tint) else tint
        value = np.ones(3) * np.asarray(value, float)
        return value * (1 + self.rng.uniform(-0.035, 0.035))

    def _uv(self, lane, start, along, across, widest):
        at = LANES[lane]
        room = at["height"] - 2 * MARGIN
        scale = min(self.density, room / max(widest, 1e-6))
        # Lanes that are one object wide (a rope, a feather) are always filled.
        if lane in ("rope", "cord", "feather"):
            scale = room / max(widest, 1e-6)
        slack = room - widest * scale
        lift = (start * 7.31 % 1.0) * slack
        v = at["top"] + MARGIN + lift + across * scale
        return (start + along * scale / SIZE, 1 - v / SIZE)

    def _face(self, ids, uv, turned):
        if turned:
            ids, uv = ids[::-1], uv[::-1]
        self.faces.append(ids)
        self.uvs.append(uv)

    def _cap(self, ring, lane, kind, turned):
        points = np.array([self.points[i] for i in ring])
        middle = points.mean(0)
        across = unit(points[0] - middle)
        out = unit(
            sum(
                np.cross(points[k] - middle, points[(k + 1) % len(ring)] - middle)
                for k in range(len(ring))
            )
        )
        up = np.cross(out, across)
        flat = np.stack([(points - middle) @ across, (points - middle) @ up], 1)
        reach = np.abs(flat).max()
        if kind in ("ash", "dark"):  # sawn wood: the rings of a log
            disc = self.rng.randrange(1, 8) + (8 if kind == "dark" else 0)
            at, r = LANES["end_grain"], 0.44 * 256 / reach
            u0, v0 = (disc + 0.5) * SIZE / END_DISCS, at["top"] + 128
            uv = [((u0 + x * r) / SIZE, 1 - (v0 + y * r) / SIZE) for x, y in flat]
        else:
            at = LANES[lane if kind == "flat" else kind]
            room = at["height"] / 2 - MARGIN
            r = min(self.density, room / reach)
            u0, v0 = self.rng.random(), at["top"] + at["height"] / 2
            uv = [(u0 + x * r / SIZE, 1 - (v0 + y * r) / SIZE) for x, y in flat]
        self._face(list(ring), uv, turned)

    # -- shapes ---------------------------------------------------------------

    def tube(
        self,
        path,
        radii,
        lane,
        n=10,
        tint=1.0,
        caps=("flat", "flat"),
        wobble=0.0,
        round_=0.0,
        squash=1.0,
        side_lane=None,
    ):
        """Round bar along a path. `wobble` is the hand of the turner, `round_` softens the ends."""
        path = [np.asarray(p, float) for p in path]
        radii = list(np.broadcast_to(radii, len(path)).astype(float))
        if round_:
            a, b = unit(path[1] - path[0]), unit(path[-1] - path[-2])
            path = [path[0], path[0] + a * round_, *path[1:-1], path[-1] - b * round_, path[-1]]
            radii = [
                radii[0] - round_ * 0.75,
                radii[0],
                *radii[1:-1],
                radii[-1],
                radii[-1] - round_ * 0.75,
            ]
        loops, side = [], None
        for i, p in enumerate(path):
            ahead = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
            if side is None:
                pick = np.array([1.0, 0, 0]) if abs(ahead[0]) < 0.8 else np.array([0, 0, 1.0])
                side = pick
            side = unit(side - ahead * np.dot(side, ahead))
            over = np.cross(ahead, side)
            shape = ellipse(radii[i], radii[i] * squash, n)
            if wobble:
                shape = shape * (1 + np.array([[self.rng.uniform(-wobble, wobble)] for _ in shape]))
            loops.append(plane(shape, p, side, over))
        return self.loft(loops, lane, tint, caps, side_lane)

    def handle(
        self,
        y0,
        y1,
        r,
        lane,
        bend=0.0,
        steps=9,
        n=10,
        tint=None,
        swell=0.06,
        caps=("ash", "ash"),
        squash=1.0,
        profile=None,
    ):
        """Turned or shaved handle along Y: slightly bent, never perfectly round."""
        ys = np.linspace(y0, y1, steps)
        phase = self.rng.uniform(0, 6)
        path, radii = [], []
        for y in ys:
            t = (y - y0) / (y1 - y0)
            away = bend * (
                math.sin(math.pi * t) - (math.sin(math.pi * -y0 / (y1 - y0)) if y0 < 0 < y1 else 0)
            )
            path.append((away * 0.6, y, away))
            wide = profile(t) if profile else 1.0
            radii.append(
                r
                * wide
                * (
                    1
                    + swell * math.sin(phase + t * 11) * 0.5
                    + self.rng.uniform(-swell, swell) * 0.4
                )
            )
        self.axis = lambda y: np.array(
            [np.interp(y, ys, [p[0] for p in path]), y, np.interp(y, ys, [p[2] for p in path])]
        )
        return self.tube(path, radii, lane, n, tint or gripped(), caps, 0.025, r * 0.28, squash)

    def coil(
        self, y0, y1, turns, rx, rz, cord, lane="rope", centre=None, tint=1.0, sides=10, basis=None
    ):
        """Cord wound around an axis: one open strip that follows a true helix.

        rx, rz: numbers or functions of y. basis: (x, y, z) axes when it is not around Y."""
        ax, ay, az = basis or (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))
        centre = centre or (lambda y: np.array([0, y, 0]))
        steps = int(turns * sides)
        fx = rx if callable(rx) else lambda y: rx
        fz = rz if callable(rz) else lambda y: rz
        begin, first, run = self.rng.uniform(0, 6.28), len(self.points), 0.0
        start = self.rng.random()
        profile = [(-0.95, 0.0), (-0.45, 0.95), (0.45, 0.95), (0.95, 0.0)]
        if lane == "leather":  # a flat strip whose turns overlap
            profile = [(-1.1, 0.12), (-0.8, 0.34), (0.8, 0.26), (1.1, 0.0)]
        rows, last = [], None
        for i in range(steps + 1):
            t = i / steps
            a, y = begin + t * turns * 2 * math.pi, y0 + (y1 - y0) * t
            c, s = math.cos(a), math.sin(a)
            thick = cord * (0.35 if i in (0, steps) else 1.0) * self.rng.uniform(0.93, 1.06)
            mid = centre(y)
            row = []
            for along, high in profile:
                p = (
                    mid
                    + ax * c * (fx(y) + high * thick * 1.7)
                    + az * s * (fz(y) + high * thick * 1.7)
                )
                row.append(p + ay * along * thick)
            here = (row[1] + row[2]) / 2
            run += 0 if last is None else np.linalg.norm(here - last)
            last = here
            rows.append(run)
            for k, p in enumerate(row):
                self.points.append(p)
                self.tints.append(self._tint(tint, p, i, k) * (0.72 if k in (0, 3) else 1.0))
        for i in range(steps):
            for k in range(3):
                quad = [(i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)]
                uv = [self._uv(lane, start, rows[r], c * cord, cord * 3) for r, c in quad]
                self._face([first + r * 4 + c for r, c in quad], uv, False)
        return self

    def string(self, path, r, lane="rope", tint=1.0, n=4):
        return self.tube(path, r, lane, n, tint, ("flat", "flat"))

    def rivet(self, at, out, r=0.004, high=0.0025, lane="iron", tint=1.25, n=6):
        """Head of a hammered nail: a low, uneven dome."""
        out = unit(out)
        side = unit(np.cross(out, (0.31, 0.87, 0.4)))
        over, at = np.cross(out, side), np.asarray(at, float)
        turn = self.rng.uniform(0, 1)
        shape = [(1.0, -0.3), (0.95, 0.45), (0.5, 1.0)]
        loops = [
            plane(ellipse(r * w, None, n, turn), at + out * high * h, side, over) for w, h in shape
        ]
        return self.loft(loops, lane, tint, (None, "flat"))

    # -- delivery -------------------------------------------------------------

    def triangles(self):
        return sum(len(f) - 2 for f in self.faces)


def gripped(base=1.0, at=0.0, reach=0.09, dark=0.24, second=None):
    """Wood darkened by the hands where it is held, paler in between."""

    def tint(p, i, j):
        hold = math.exp(-(((p[1] - at) / reach) ** 2))
        if second is not None:
            hold = max(hold, math.exp(-(((p[1] - second) / (reach * 1.5)) ** 2)))
        return np.array([1, 1 - 0.03 * hold, 1 - 0.09 * hold]) * base * (1 - dark * hold)

    return tint


def curve(points, steps):
    """Smooth path through a few points (Catmull-Rom)."""
    p = [np.asarray(q, float) for q in points]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps
            a, b, c, d = p[i - 1 : i + 3]
            out.append(
                0.5
                * (
                    2 * b
                    + (c - a) * t
                    + (2 * a - 5 * b + 4 * c - d) * t * t
                    + (3 * b - a - 3 * c + d) * t**3
                )
            )
    return [*out, p[-2]]
