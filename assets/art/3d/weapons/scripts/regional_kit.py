"""Pieces shared by the regional weapons (plates 49-81): how each land binds, caps and adorns.

Built on weapon_kit.py: metres, +Y forward, grip at the origin, edge on +Z. A Piece gathers one
Shape per material, so a whole weapon is a single model with one surface per material. The
materials are slots of link_weapon_materials.py."""

import math
import random

import bpy  # noqa: F401  (first: it brings bmesh and mathutils)
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from weapon_kit import (
    Shape,
    aim,
    blade,
    box,
    from_bmesh,
    grid,
    helix,
    lathe,
    pebble,
    ring_band,
    rivet,
    rope,
    shaft,
    solid,
    spline,
    sweep,
    tassel,
    torus,
    turn,
    whipping,
    wrap,
)

TAU = 2 * math.pi
EDGE_UP = turn("Y", -90)
LANDS = ("stillmere", "vales", "floe")
# Material slot of each role, land by land.
SLOTS = {
    "stillmere": dict(wood="tarwood", pale="ash", iron="marshiron", steel="marshsteel", collar="marshiron",
                      cord="ochrecord", dark="barkcord", wrap="reedcloth", rag="mossrag", rope="hemp",
                      scale_a="marshscale", scale_b="mudscale", bone="bone", horn="horn"),
    "vales": dict(wood="valewood", pale="ash", iron="slatesteel", steel="slatesteel", collar="bronze",
                  cord="cord", dark="navycloth", wrap="jadecloth", rag="jadesilk", rope="cord",
                  scale_a="navyscale", scale_b="jadescale", bone="bone", horn="horn", lacquer="vermilion",
                  silk="redsilk"),
    "floe": dict(wood="driftwood", pale="palewood", iron="floeiron", steel="floesteel", collar="floeiron",
                 cord="hidecord", dark="hidecord", wrap="navycloth", rag="tealrag", rope="palerope",
                 scale_a="icescale", scale_b="auroscale", bone="oldbone", horn="oldbone", fur="greyfur",
                 fur_b="navyfur", ice="ice"),
}


def const(r):
    return r if callable(r) else (lambda y: r)


def line(*pairs):
    """Radius along Y from (y, r) pairs."""
    ys, rs = zip(*pairs)
    return lambda y: float(np.interp(y, ys, rs))


class Piece:
    """One Shape per material slot, addressed by role ("wood", "cord") or by slot name."""

    def __init__(self, land, seed=1):
        self.land = land
        self.slot = SLOTS[land]
        self.shapes = {}
        self.rng = random.Random(seed)

    def put(self, role, shape, matrix=None):
        name = self.slot.get(role, role)
        self.shapes.setdefault(name, Shape()).add(shape, matrix)
        return self

    def take(self, other, matrix=None):
        for name, shape in other.shapes.items():
            self.put(name, shape, matrix)
        return self

    def layers(self):
        return list(self.shapes.items())

    def turned(self, matrix):
        for shape in self.shapes.values():
            shape.verts = [tuple(matrix @ Vector(v)) for v in shape.verts]
        return self

    def bend(self, move):
        """Move every vertex by `move(x, y, z) -> (x, y, z)`; keeps all parts together."""
        for shape in self.shapes.values():
            shape.verts = [move(*v) for v in shape.verts]


# ---------------------------------------------------------------- small shapes
def crystal(length, r, sides=6, seed=1, both=False):
    """Hexagonal shard growing along +Y from the origin."""
    rng = random.Random(seed)
    bm = bmesh.new()
    low = -length * 0.35 if both else 0.0
    rows = [(low, 0.12 if both else 0.8), (length * 0.08, 1.0), (length * 0.55, 0.86)]
    spin = rng.uniform(0, 6)
    for y, w in rows:
        for k in range(sides):
            a = TAU * k / sides + spin
            rr = r * w * rng.uniform(0.86, 1.08)
            bm.verts.new((rr * math.cos(a), y + rng.uniform(-0.06, 0.06) * length, rr * math.sin(a)))
    bm.verts.new((r * rng.uniform(-0.25, 0.25), length, r * rng.uniform(-0.25, 0.25)))
    made = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    loose = [v for v in made["geom_interior"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    out = from_bmesh(bm, r * 0.05, 1)
    return out


def gnarl(centre, size, lobes=16, seed=1, rough=0.34, detail=5):
    """Burl of a root: one skin over many knobs, with folds between them."""
    rng = random.Random(seed)
    knobs = []
    for _ in range(lobes):
        d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
        knobs.append((d, rng.uniform(5.0, 16.0), rng.uniform(0.5, 1.0)))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized()
        near = sorted((h * math.exp(k * (d.dot(q) - 1.0)) for q, k, h in knobs), reverse=True)
        fold = min(0.0, (near[0] - near[1]) * 1.6 - 0.10) if near[0] > 0.15 else 0.0
        grain = 0.018 * math.sin(d.x * 31 + 5 * d.y) * math.sin(d.z * 27 - 7 * d.y)
        r = 1.0 - rough * 0.45 + rough * near[0] + fold * rough * 0.8 + grain
        v.co = Vector((d.x * r * size[0], d.y * r * size[1], d.z * r * size[2])) + Vector(centre)
    return from_bmesh(bm)


def hem(top, low, thick=0.001):
    """The four narrow sides between two layers of the same sheet, so that it closes."""
    out = Shape()
    left, right = ([[row[i] for row in layer] for layer in (top, low)] for i in (0, -1))
    for a, b in ((top[0], low[0]), (low[-1], top[-1]), left[::-1], right):
        out.add(grid([a, b], [[(0.004 * k, v) for k in range(len(a))] for v in (0.0, thick)]))
    return out


def ribbon(points, width, seed=1, ragged=0.35, thick=0.0008, normal=(0, 0, 1), stations=14):
    """Strip of cloth or reed leaf along a path, narrowing to a torn end."""
    rng = random.Random(seed)
    pts = [Vector(p) for p in spline(points, stations)]
    n, last = Vector(normal), stations - 1
    out, faces = Shape(), []
    for face in (1, -1):
        rows, uvs, run = [], [], 0.0
        for j, p in enumerate(pts):
            f = j / last
            t = (pts[min(j + 1, last)] - pts[max(j - 1, 0)]).normalized()
            side = t.cross(n).normalized()
            up = side.cross(t)
            half = width / 2 * (0.62 + 0.55 * math.sin(math.pi * min(1, 0.25 + f * 0.75)) ** 0.8)
            row, uv = [], []
            for i in range(5):
                s = i / 2 - 1
                pull = t * (rng.uniform(-1, 1) * width * ragged if j == last else 0.0)
                curl = 0.14 * width * math.sin(f * 7 + s * 1.7)
                row.append(p + side * s * half + up * (curl + face * thick / 2) + pull)
                uv.append((s * half, run))
            rows.append(row)
            uvs.append(uv)
            if j < last:
                run += (pts[j + 1] - p).length
        rng = random.Random(seed)
        out.add(grid(rows if face > 0 else rows[::-1], uvs if face > 0 else uvs[::-1]))
        faces.append(rows)
    # Closed edges: an open sheet would lose one of its sides when normals are rebuilt.
    out.add(hem(*faces))
    return out


def fur(y, r, length, rows=3, around=26, lean=0.5, seed=1, thick=0.0042, step=None):
    """Collar of tapered tufts standing on radius `r`, swept back to -Y."""
    rng = random.Random(seed)
    r = const(r)
    step = step or length * 0.38
    out = lathe([(r(y) - 0.002, y - step * rows * 0.5), (r(y) + 0.003, y - step * rows * 0.4),
                 (r(y) + 0.004, y), (r(y) + 0.003, y + step * rows * 0.4), (r(y) - 0.002, y + step * rows * 0.5)], 20, 0.0)
    flat = [(math.sin(TAU * k / 5), 0.45 * math.cos(TAU * k / 5)) for k in range(5)]
    for j in range(rows):
        y0 = y + step * ((rows - 1) / 2 - j)
        for k in range(around):
            a = TAU * (k + 0.5 * (j % 2) + rng.uniform(-0.3, 0.3)) / around
            d, side = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            size = length * rng.uniform(0.7, 1.2)
            drift = side * rng.uniform(-0.25, 0.25) * size
            base = d * (r(y0) + 0.001) + Vector((0, y0, 0))
            path = [base, base + d * size * lean * 0.7 + Vector((0, -size * 0.30, 0)) + drift * 0.3,
                    base + d * size * lean * 0.8 + Vector((0, -size * 0.70, 0)) + drift * 0.7,
                    base + d * size * lean * 0.55 + Vector((0, -size, 0)) + drift]
            w = thick * rng.uniform(0.8, 1.25)
            tuft = sweep(spline(path, 6), lambda f: 1.0, section=[(s * w, h * w) for s, h in flat], ends=False)
            tuft = _taper(tuft, 5, 6)
            out.add(tuft)
    return out


def _taper(shape, sides, rings):
    """Close a tube of `rings` rings to a point."""
    verts = [Vector(v) for v in shape.verts]
    for j in range(rings):
        ring = verts[j * sides:(j + 1) * sides]
        mid = sum(ring, Vector()) / sides
        f = j / (rings - 1)
        k = (0.75 + 0.6 * f) if f < 0.4 else max(0.02, 1.0 - ((f - 0.4) / 0.6) ** 1.3)
        for i in range(sides):
            verts[j * sides + i] = mid + (ring[i] - mid) * k
    shape.verts = [tuple(v) for v in verts]
    return shape


def jagged_collar(y0, y1, r, thick=0.004, jag=0.006, seed=1, seg=40):
    """Broken sleeve of bone: thick, chipped along both rims."""
    rng = random.Random(seed)
    r = const(r)
    ph = [rng.uniform(0, TAU) for _ in range(6)]

    def rim(a, k):
        saw = abs((a * 1.6 + ph[k]) % 1.0 - 0.5) * 2
        return jag * (0.5 * math.sin(2 * a + ph[k]) + 0.35 * math.sin(5 * a + ph[k + 2]) + 0.6 * (saw - 0.5))

    prof = [(-0.0015, 0.0), (0.5, 0.0), (0.92, 0.02), (1.0, 0.08), (1.05, 0.30), (0.96, 0.5), (1.06, 0.72), (1.0, 0.92), (0.90, 0.98), (0.5, 1.0), (-0.0015, 1.0)]
    rows, uvs = [], []
    for h, f in prof:
        row, uv = [], []
        for i in range(seg + 1):
            a = TAU * i / seg
            lo, hi = y0 + rim(a % TAU, 0), y1 + rim(a % TAU, 1)
            y = lo + (hi - lo) * f
            rr = r(y) + thick * h * (1 + 0.10 * math.sin(3 * a + ph[4]))
            if i < seg:
                row.append((rr * math.cos(a), y, rr * math.sin(a)))
            uv.append((r(y) * a, y))
        rows.append(row)
        uvs.append(uv)
    return grid(rows[::-1], uvs[::-1], ring=True)


def collar(y, half, r, thick=0.0034, rivets=4, facets=0):
    """Cast collar: two rolled lips and a raised middle band with studs."""
    r = const(r)(y)
    p = [(r - 0.002, y - half), (r + thick, y - half), (r + thick * 1.15, y - half * 0.80), (r + thick, y - half * 0.62),
         (r + thick * 0.45, y - half * 0.55), (r + thick * 0.62, y), (r + thick * 0.45, y + half * 0.55),
         (r + thick, y + half * 0.62), (r + thick * 1.15, y + half * 0.80), (r + thick, y + half), (r - 0.002, y + half)]
    out = lathe(p, 32, 0.0008, facets=facets)
    for k in range(rivets):
        a = TAU * k / rivets + math.pi / 2
        d = Vector((math.cos(a), 0, math.sin(a)))
        out.add(rivet(d * (r + thick * 0.55) + Vector((0, y, 0)), d, min(half * 0.34, 0.0048)))
    return out


def loop(at, length, width, cord=0.0016, side=(1, 0, 0), sag=0.0, laid=True):
    """Lanyard hanging along -Y from `at`: a closed loop with a knot and two loose ends."""
    at, s = Vector(at), Vector(side).normalized()
    out_dir = s.cross(Vector((0, 1, 0)))
    pts = []
    for k in range(30):
        a = TAU * k / 30
        w = math.sin(a) * width / 2 * (1 - 0.25 * math.cos(a))
        pts.append(at + s * w + Vector((0, -length * (1 - math.cos(a)) / 2, 0)) + out_dir * sag * (1 - math.cos(a)) / 2)
    out = rope(pts, cord, closed=True) if laid else sweep(pts, cord, 8, closed=True)
    knot = at + Vector((0, -length * 0.74, 0)) + out_dir * sag * 0.74
    out.add(pebble(knot, (width * 0.30 + cord * 2, cord * 2.4, cord * 2.4), 3, 0.10, 2))
    return out


def chain(points, big=0.0085, thick=0.0026, stretch=1.55):
    """Forged links following a path."""
    pitch = 2 * (big * stretch - thick)
    line_ = [Vector(p) for p in points]
    total = sum((b - a).length for a, b in zip(line_, line_[1:]))
    n = max(2, round(total / pitch))
    pts = [Vector(p) for p in spline(points, n + 1)]
    out = Shape()
    for k in range(n):
        d = pts[k + 1] - pts[k]
        m = aim(d, (pts[k] + pts[k + 1]) / 2) @ Matrix.Rotation(math.pi / 2 * (k % 2) + 0.2 * math.sin(k * 1.9), 4, "Y")
        out.add(torus((0, 0, 0), big, thick, "Z", 18, 7, stretch).moved(m))
    return out


def x_lash(r, y0, y1, cord=0.0016, strands=3, laps=1.0):
    """Two bundles of cord crossing over a shaft, closed by tight turns at both ends."""
    r = const(r)
    out = Shape()
    for way in (1, -1):
        for k in range(strands):
            off = (k - (strands - 1) / 2) * cord * 2.1
            pts, ups = helix(y0 + off, y1 + off, lambda y: r(y) + cord * (0.9 if way > 0 else 2.4), laps * way, 30, 0.4)
            out.add(sweep(pts, cord, 7, up=ups))
    edge = max(0.006, cord * 6)
    out.add(whipping(y0 - edge / 2, y0 + edge / 2, lambda y: r(y) + cord * 0.6, cord))
    out.add(whipping(y1 - edge / 2, y1 + edge / 2, lambda y: r(y) + cord * 0.6, cord))
    return out


def plate_lash(centre, reach, half_z, cord=0.0022, strands=3, angles=(45, -45), laid=False):
    """Cords tied across a flat head, front and back, along each angle in the XY plane."""
    out = Shape()
    c = Vector(centre)
    for j, degrees in enumerate(angles):
        a = math.radians(degrees)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        for k in range(strands):
            off = side * (k - (strands - 1) / 2) * cord * 2.05
            pts = []
            for i in range(36):
                t = TAU * i / 36
                ct, st = math.cos(t), math.sin(t)
                long = math.copysign(abs(ct) ** 0.45, ct) * reach
                high = math.copysign(abs(st) ** 0.45, st) * (half_z + cord * (0.9 + 1.7 * j))
                pts.append(c + off + d * long + Vector((0, 0, high)))
            out.add(rope(pts, cord, closed=True) if laid else sweep(pts, cord, 7, closed=True))
    return out


def beads(points, radii):
    out = Shape()
    for p, r in zip(points, radii):
        out.add(pebble(p, (r, r, r), 3, 0.05, 2))
    return out


# ---------------------------------------------------------------- blades with a worked face
class Leaf:
    """A single-edged blade and the skins laid on its flat: scales, lacquer, inlays."""

    def __init__(self, spine, edge, thick, bevel=0.3, fuller=None, stations=100, nicks=6, seed=1, taper=0.5):
        self.thick, self.bevel, self.taper = thick, bevel, taper
        self.shape = blade(spine, edge, thick, bevel, fuller, stations, False, taper, nicks, seed)
        self.a, self.b = spline(spine, 200), spline(edge, 200)

    def at(self, s, f, lift=0.0, face=1):
        j = min(max(f, 0.0), 1.0) * 199
        i = min(int(j), 198)
        a = self.a[i] + (self.a[i + 1] - self.a[i]) * (j - i)
        b = self.b[i] + (self.b[i + 1] - self.b[i]) * (j - i)
        across = b - a
        width = float(np.linalg.norm(across))
        half = self.thick / 2 * (1 - (1 - self.taper) * f**1.4) * min(1.0, width / (self.thick * 1.3))
        edge = 1.0 - self.bevel
        h = np.interp(s, [0.0, 0.018, 0.05, 0.14, edge - 0.015, edge + 0.012, edge + self.bevel * 0.5, 0.975, 1.0],
                      [0.55, 0.86, 0.96, 1.0, 0.99, 0.94, 0.52, 0.10, 0.0])
        p = a + across * s
        return Vector((p[0], p[1], face * (half * float(h) + lift)))

    def skin(self, low, high, f0, f1, lift=0.0003, rows=90, cols=7):
        """Thin coat between s = low(f) and high(f) on both faces."""
        out = Shape()
        for face in (1, -1):
            pts, uvs, run = [], [], 0.0
            for j in range(rows):
                f = f0 + (f1 - f0) * j / (rows - 1)
                s0, s1 = low(f), high(f)
                row = [self.at(s0 + (s1 - s0) * i / (cols - 1), f, lift if 0 < i < cols - 1 else -0.0002, face) for i in range(cols)]
                if pts:
                    run += (Vector(row[cols // 2]) - Vector(pts[-1][cols // 2])).length
                pts.append(row)
                uvs.append([((Vector(p) - Vector(row[0])).length, run) for p in row])
            out.add(grid(pts if face < 0 else pts[::-1], uvs if face < 0 else uvs[::-1]))
        return out

    def scales(self, low, high, f0, f1, size=0.017, seed=1, share=0.3, lift=0.0024):
        """Overlapping scales whose free ends point to the tip. Returns two Shapes (colours)."""
        rng = random.Random(seed)
        out = (Shape(), Shape())
        length = float(np.linalg.norm(np.diff(self.a, axis=0), axis=1).sum()) * (f1 - f0)
        rows = max(3, int(length / (size * 0.62)))
        tint = [rng.random() for _ in range(64)]
        for face in (1, -1):
            for j in range(rows):
                f = f0 + (f1 - f0) * j / rows
                mid0, mid1 = self.at(low(f), f), self.at(high(f), f)
                span = (mid1 - mid0).length
                count = max(1, round(span / (size * 0.80)))
                ahead = (self.at(0.35, min(1, f + 0.02)) - self.at(0.35, f)).normalized()
                side = Vector((mid1.x - mid0.x, mid1.y - mid0.y, 0)).normalized()
                pitch = 1.0 / count
                for i in range(count + (j % 2)):
                    t = (i + (0.0 if j % 2 else 0.5)) * pitch
                    s = low(f) + (high(f) - low(f)) * min(max(t, 0.02), 0.98)
                    root = self.at(s, f, 0.0, face)
                    w, l = span * pitch * 0.58, size * rng.uniform(1.05, 1.2)
                    patch = tint[(int(f * 23) * 7 + int(t * 3)) % 64] + rng.uniform(-0.12, 0.12)
                    out[1 if patch < share else 0].add(self._scale(root, ahead, side, w, l, lift, face))
        return out

    @staticmethod
    def _scale(root, ahead, side, w, l, lift, face):
        rows, uvs = [], []
        up = Vector((0, 0, face))
        for u in (0.0, 0.3, 0.6, 0.82, 0.95, 1.0):
            reach = w * (math.sqrt(max(0.0, 1 - ((u - 0.45) / 0.56) ** 2)) if u > 0.45 else 1.0)
            row, uv = [], []
            for v in (-1, -0.8, -0.35, 0, 0.35, 0.8, 1):
                dome = (1 - abs(v) ** 2.6) * (1 - max(0.0, (u - 0.8) / 0.2) ** 2)
                keel = 0.18 * max(0, 1 - abs(v) * 3) * (1 - u)
                z = lift * (0.10 + 0.75 * u) * dome + lift * keel - 0.0004
                row.append(root + ahead * (l * u - l * 0.3) + side * v * reach + up * z)
                uv.append((v * reach, l * u))
            rows.append(row)
            uvs.append(uv)
        return grid(rows if face < 0 else rows[::-1], uvs if face < 0 else uvs[::-1])


# ---------------------------------------------------------------- what each land adds
def loose_ends(p, at, length, role="cord", cord=0.0014, count=2, out=(0, 0, 1)):
    """Free ends of a knot, lying back along the shaft."""
    at, o = Vector(at), Vector(out)
    s = o.cross(Vector((0, 1, 0)))
    p.put(role, pebble(at, (cord * 3.4, cord * 2.6, cord * 2.6), 5, 0.1, 2))
    for k in range(count):
        way = -1 if k % 2 else 1
        l = length * p.rng.uniform(0.75, 1.1)
        path = [at, at + s * way * l * 0.16 + Vector((0, -l * 0.35, 0)) + o * 0.003, at + s * way * l * 0.24 + Vector((0, -l, 0)) + o * 0.001]
        p.put(role, sweep(spline(path, 9), lambda f: cord * (1.0 + 0.25 * f), 6))


def rag(p, at, length, width=0.013, count=2, out=(0, 0, 1), role="rag"):
    """Strips of reed leaf or cloth tied under a binding."""
    at, o = Vector(at), Vector(out)
    s = o.cross(Vector((0, 1, 0)))
    for k in range(count):
        way = (k - (count - 1) / 2) * 0.5
        l = length * p.rng.uniform(0.75, 1.1)
        path = [at, at + s * way * l * 0.35 + Vector((0, -l * 0.4, 0)) + o * l * 0.14, at + s * way * l * 0.75 + Vector((0, -l, 0)) + o * l * 0.08]
        p.put(role, ribbon(path, width * p.rng.uniform(0.8, 1.2), p.rng.randrange(999), normal=o))


def charm(p, at, length=0.05, out=(0, 0, 1)):
    """What hangs from a knot: reed leaves, a silk tassel, or a shard of ice with fur."""
    at, o = Vector(at), Vector(out)
    if p.land == "stillmere":
        loose_ends(p, at, length * 0.7, "cord", out=out)
        rag(p, at, length, 0.012, 2, out)
        return
    s = at + o * 0.004 + Vector((0, -length * 0.35, 0))
    p.put("cord", sweep(spline([at, (at + s) / 2 + o * 0.003, s], 8), 0.0014, 7))
    if p.land == "vales":
        p.put("rag", tassel(s, length, length * 0.13, 22, p.rng.randrange(99)))
        p.put("cord", pebble(at, (0.0045, 0.0036, 0.0036), 5, 0.1, 2))
    else:
        p.put("bone", pebble(s, (0.0042, 0.0050, 0.0042), 7, 0.12, 2))
        tip = Matrix.Translation(s + Vector((0, -0.006, 0))) @ Matrix.Rotation(math.pi, 4, "X")
        p.put("ice", crystal(length * 0.52, length * 0.105, 6, p.rng.randrange(99), True), tip)
        rag(p, at, length * 0.9, 0.012, 1, o, "rag")


def joint(p, y, r, size=0.05, wide=1.0, adorn=True):
    """Binding where the head meets the haft; it covers y - size .. y."""
    r = const(r)
    if p.land == "stillmere":
        p.put("cord", x_lash(r, y - size * 0.92, y - size * 0.12, 0.0017 * wide, 3))
        p.put("dark", whipping(y - size * 0.66, y - size * 0.36, lambda q: r(q) + 0.0004, 0.0018 * wide))
        if adorn:
            charm(p, (0, y - size * 0.8, r(y) + 0.004), 0.055 * wide)
    elif p.land == "vales":
        p.put("collar", collar(y - size * 0.25, size * 0.24, r, 0.0036 * wide, 6))
        p.put("cord", whipping(y - size * 0.70, y - size * 0.50, r, 0.0021 * wide))
        p.put("wrap", whipping(y - size * 1.0, y - size * 0.71, r, 0.0019 * wide))
        if adorn:
            charm(p, (0, y - size * 0.62, r(y) + 0.005), 0.055 * wide)
    else:
        p.put("bone", jagged_collar(y - size * 0.42, y + size * 0.05, r, 0.0052 * wide, 0.007 * wide, p.rng.randrange(99)))
        for k in range(3):
            a = 0.5 + TAU * k / 3
            d = Vector((math.cos(a), 0, math.sin(a)))
            p.put("collar", rivet(d * (r(y) + 0.0052 * wide) + Vector((0, y - size * 0.18, 0)), d, 0.0040 * wide))
        p.put("cord", x_lash(r, y - size * 0.92, y - size * 0.50, 0.0017 * wide, 3))
        p.put("fur", fur(y - size * 1.02, r, 0.024 * wide, 2, 24, 0.55, p.rng.randrange(99)))
        if adorn:
            charm(p, (0, y - size * 0.72, r(y) + 0.005), 0.060 * wide)


def grip(p, y0, y1, r, coarse=1.0):
    """Hand wrap of the land between y0 and y1."""
    r = const(r)
    n = (y1 - y0)
    if p.land == "stillmere":
        p.put("wrap", wrap(y0, y1, r, max(3, n / (0.019 * coarse)), 0.0018, 1.18))
        p.put("cord", x_lash(lambda y: r(y) + 0.0018, y0 + 0.004, y1 - 0.004, 0.0013 * coarse, 2, max(1, round(n / 0.05)) * 0.5))
    elif p.land == "vales":
        mid0, mid1 = y0 + n * 0.10, y1 - n * 0.10
        p.put("wrap", whipping(mid0, mid1, r, 0.0021 * coarse))
        p.put("cord", whipping(y0, mid0, r, 0.0024 * coarse))
        p.put("cord", whipping(mid1, y1, r, 0.0024 * coarse))
    else:
        p.put("leather", wrap(y0, y1, r, max(3, n / (0.021 * coarse)), 0.0022, 1.22))
        p.put("dark", x_lash(lambda y: r(y) + 0.0022, y0 + 0.004, y1 - 0.004, 0.0013 * coarse, 2, max(1, round(n / 0.06)) * 0.5))


def pommel(p, y, r, small=False, hang=True):
    """Lower end of a haft of radius `r` that stops at `y`."""
    k = 0.72 if small else 1.0
    if p.land == "stillmere":
        p.put("iron", ring_band(y + 0.012 * k, 0.010 * k, r, 0.0028, 28, rivets=2))
        p.put("wood", pebble((0, y, 0), (r * 0.98, 0.006, r * 0.98), 4, 0.08, 3))
        if hang:
            p.put("dark", loop((0, y + 0.006, r * 0.7), 0.060 * k, 0.022 * k, 0.0017, sag=0.004))
    elif p.land == "vales":
        head = [(0, y - 0.024 * k), (r * 0.55, y - 0.021 * k), (r * 1.18, y - 0.008 * k), (r * 1.22, y + 0.004 * k), (r * 1.06, y + 0.008 * k)]
        p.put("collar", lathe(head, 24, 0.0008, facets=6))
        p.put("collar", collar(y + 0.018 * k, 0.012 * k, r, 0.0034, 4))
        if hang:
            p.put("cord", loop((0, y - 0.004, r * 0.9), 0.045 * k, 0.018 * k, 0.0015, sag=0.002))
            p.put("rag", tassel((0, y - 0.047 * k, r * 0.9 - 0.002), 0.036 * k, 0.0060 * k, 20))
    else:
        for s in (1, -1):
            p.put("bone", pebble((s * r * 0.62, y - 0.012 * k, 0), (r * 0.80, 0.017 * k, r * 0.92), 40 + s, 0.09, 3))
        p.put("bone", lathe([(r * 0.7, y - 0.012 * k), (r * 1.10, y - 0.004 * k), (r * 1.05, y + 0.012 * k), (r * 0.98, y + 0.022 * k), (r * 0.6, y + 0.024 * k)], 24, 0.001, wobble=0.0006))
        p.put("cord", whipping(y + 0.018 * k, y + 0.034 * k, r, 0.0018))
        if hang:
            p.put("dark", loop((0, y + 0.020 * k, r * 0.9), 0.052 * k, 0.018 * k, 0.0017, sag=0.004))
            charm(p, (0, y - 0.026 * k, r * 0.9 + 0.002), 0.042 * k)


def haft(p, r, y0, y1, seed=1, pale=False, knots=4, facets=0, wobble=0.0007):
    """Shaft of the land's wood."""
    rng = random.Random(seed)
    lumps = []
    for _ in range(knots):
        y = rng.uniform(y0 + 0.06, y1 - 0.06)
        if abs(y) > 0.09:
            lumps.append((y, rng.uniform(0, 6), rng.uniform(0.001, 0.0024)))
    rough = {"stillmere": 1.5, "vales": 0.6, "floe": 1.3}[p.land]
    p.put("pale" if pale else "wood", shaft(const(r), y0, y1, 24, 0.012, wobble * rough, lumps, facets, seed))


def lacquered(p, r, y0, y1, ribbon_turns=0):
    """Vermilion sleeve on a haft, with an optional pale cord spiralling over it."""
    r = const(r)
    prof = [(r(y0) - 0.001, y0), (r(y0) + 0.0008, y0 + 0.001)]
    prof += [(r(y) + 0.0008, y) for y in np.linspace(y0 + 0.004, y1 - 0.004, max(4, int((y1 - y0) / 0.012)))]
    prof += [(r(y1) + 0.0008, y1 - 0.001), (r(y1) - 0.001, y1)]
    p.put("lacquer", lathe(prof, 24, 0.0, wobble=0.0003))
    if ribbon_turns:
        for way in (1, -1) if ribbon_turns < 0 else (1,):
            pts, _ = helix(y0, y1, lambda y: r(y) + 0.0036, abs(ribbon_turns) * way, 26)
            p.put("cord", rope(pts, 0.0036))


def langets(p, y0, y1, r, wide=0.012, thick=0.0035, role="iron", rivets=3, sides=(1, -1)):
    """Iron straps down both flanks of the haft."""
    r = const(r)
    for s in sides:
        out = [(-wide * 0.8, y0 + 0.006), (0, y0 - 0.006), (wide * 0.8, y0 + 0.006), (wide, y0 + 0.03), (wide, y1), (-wide, y1), (-wide, y0 + 0.03)]
        p.put(role, solid(out, thick, 0.0009), Matrix.Translation((0, 0, s * (r((y0 + y1) / 2) - thick * 0.1))))
        for y in np.linspace(y0 + 0.018, y1 - 0.012, rivets):
            p.put("collar", rivet((0, y, s * (r(y) + thick * 0.35)), (0, 0, s), 0.0040))


# ---------------------------------------------------------------- shared by the builders
WEAPONS = {}


def weapon(family):
    """Register a builder `fn(land) -> Piece`."""

    def keep(fn):
        WEAPONS[fn.__name__] = (family, fn)
        return fn

    return keep


def pick(land, stillmere, vales, floe):
    return dict(zip(LANDS, (stillmere, vales, floe)))[land]


def short_haft(p, r, y0, y1, seed, curve=0.0, wrap_from=None, hang=True):
    """Handle of a short weapon, wrapped where the fist closes."""
    haft(p, r, y0, y1, seed, knots=0, wobble=0.0005)
    a, b = wrap_from or (-0.062, 0.050)
    if p.land == "vales":
        rr = r if callable(r) else (lambda y: r)
        lacquered(p, rr, b + 0.004, y1 - 0.014)
        lacquered(p, rr, y0 + 0.030, a - 0.004)
    grip(p, a, b, r)
    pommel(p, y0, r(y0) if callable(r) else r, True, hang)


def guard_block(p, y, half, deep, tall=0.024):
    """Riveted block that holds the blade in the haft."""
    p.put("collar", box((0, y, 0), (half * 2, tall, deep * 2), 0.0035, 3))
    for s in (1, -1):
        for x in (-half * 0.6, half * 0.6):
            p.put("collar", rivet((x, y, s * deep), (0, 0, s), 0.0046))


GRIP_R = line((-0.115, 0.0185), (-0.06, 0.0182), (0.0, 0.0190), (0.06, 0.0178), (0.13, 0.0185))
