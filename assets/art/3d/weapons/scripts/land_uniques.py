"""The prizes of four hidden caches: Cedar Deep's marking maul, Hollow Plains' coulter blade,
Narrows' line-caster and Scrivenhold's parted dividers (plates in assets/art/concept/weapons/).

Same frame and kit as build_regional_weapons.py. Each exists in one land only (ONLY), and these
lands have no other weapon of their own yet: only the finishes that the four pieces need."""

import math

import bpy  # noqa: F401  (first: it brings mathutils)
import numpy as np
from mathutils import Matrix, Vector
from regional_kit import EDGE_UP, SLOTS, TAU, Piece, const, line, weapon
from weapon_kit import (
    Shape,
    aim,
    box,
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
    torus,
    whipping,
)

ONLY = {
    "marking_maul": "cedar",
    "coulter_blade": "plains",
    "line_caster": "narrows",
    "parted_dividers": "scrivenhold",
}
# What is built for each of these lands: the weapon and what goes with it.
CARRIES = {
    "cedar": ("marking_maul", "stow_frog"),
    "plains": ("coulter_blade",),
    "narrows": ("line_caster", "bolt", "stow_frog"),
    "scrivenhold": ("parted_dividers", "stow_frog"),
}
SLOTS.update(
    cedar=dict(wood="cedarhaft", iron="campiron", collar="campiron", cord="barkcord", dark="mosscord", leather="leather"),
    plains=dict(wood="thornwood", iron="fieldiron", collar="fieldiron", cord="strawcord", leather="rein"),
    narrows=dict(wood="saltoak", iron="castiron", collar="greenbronze", cord="palerope", dark="tarred", leather="leather"),
    scrivenhold=dict(wood="oak", iron="castiron", collar="oldbrass", cord="waxed", dark="nightleather", leather="leather"),
)


def around(r, y, a):
    return Vector((r * math.cos(a), y, r * math.sin(a)))


def noise(seed, count=7, low=20.0, high=90.0):
    """Smooth field over (u, v) in metres, about -1..1."""
    rng = np.random.default_rng(seed)
    waves = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(low, high), rng.uniform(0, TAU)) for _ in range(count)]
    return lambda u, v: sum(np.sin((a * u + b * v) * k + p) for a, b, k, p in waves) / count * 1.8


def cord_grip(p, role, y0, y1, r, cord):
    """Laid cord wound tight along a haft, its two ends tucked under the last turns."""
    r = const(r)
    pts, _ = helix(y0 + cord, y1 - cord, lambda y: r(y) + cord * 0.85, round((y1 - y0) / (cord * 2.02)), 20)
    p.put(role, rope(pts, cord, pitch=cord * 8))
    for y, way in ((y0 + cord * 3, 1), (y1 - cord * 3, -1)) if y1 - y0 > cord * 14 else ():
        q = r(y) + cord * 1.9
        tuck = [around(q, y, 0.9), around(q + cord * 0.5, y + way * cord * 2.2, 1.05), around(q, y + way * cord * 4.5, 1.25)]
        p.put(role, rope(spline(tuck, 9), cord * 0.7))


def pyramid(at, normal, size, spin=0.0):
    """Square nail with a four-sided head."""
    s = size
    prof = [(s * 1.38, -s * 0.5), (s * 1.38, s * 0.22), (s * 1.22, s * 0.36), (0, s * 1.05)]
    return lathe(prof, 4, 0.0, facets=4).moved(aim(normal, at) @ Matrix.Rotation(spin, 4, "Y"))


# ---------------------------------------------------------------- Cedar Deep
class Burl:
    """Barrel of cedar burl lying along X: knobs with rings of grain around each."""

    AXIS, X0, X1 = 0.690, -0.112, 0.112

    def __init__(self):
        rng = np.random.default_rng(12)
        self.knobs = []
        for k in range(58):
            x = self.X0 + (self.X1 - self.X0) * ((k * 0.618) % 1.0) + rng.uniform(-0.008, 0.008)
            a = k * 2.39996 + rng.uniform(-0.2, 0.2)
            self.knobs.append((x, a, rng.uniform(0.0060, 0.0125), rng.uniform(0.014, 0.022), rng.uniform(0, TAU)))
        self.warp = noise(4, 8, 40, 150)

    def base(self, x):
        """Radius of the barrel before the knobs."""
        t = (x - self.X0) / (self.X1 - self.X0)
        ends = 1 - 0.42 * abs(2 * t - 1) ** 9
        return (0.064 + 0.018 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.8) * ends

    def near(self, x, a):
        """Distance to the nearest knob, and which one."""
        best, which = 9.0, 0
        for k, (kx, ka, _, _, _) in enumerate(self.knobs):
            d = math.hypot(x - kx, 0.080 * ((a - ka + math.pi) % TAU - math.pi))
            if d < best:
                best, which = d, k
        return best, which

    def crack(self, x, a):
        """Distance from the crack on the front face, and how far along it (0..1)."""
        u, v = x, 0.083 * ((a - math.pi / 2 + math.pi) % TAU - math.pi)
        # From the eye of the haft, slanting down across the front to the left.
        p0, p1 = np.array((0.046, -0.066)), np.array((-0.060, 0.030))
        d = p1 - p0
        t = float(np.clip(np.dot((u, v) - p0, d) / np.dot(d, d), 0, 1))
        c = p0 + d * t + np.array((0.004, 0.004)) * math.sin(t * 17) + np.array((0.0025, 0.002)) * math.sin(t * 41)
        return float(np.hypot(u - c[0], v - c[1])), t

    def radius(self, x, a, carve=True):
        d, k = self.near(x, a)
        kx, ka, tall, wide, phase = self.knobs[k]
        lump = sum(h * math.exp(-((x - qx) ** 2 + (0.080 * ((a - qa + math.pi) % TAU - math.pi)) ** 2) / (w * w)) for qx, qa, h, w, _ in self.knobs)
        ripple = 0.00105 * math.cos(TAU * (d + 0.0022 * self.warp(x, a * 0.08)) / 0.0074 + phase)
        r = self.base(x) + min(lump, 0.0135) * 0.90 + ripple
        if carve:
            q, t = self.crack(x, a)
            open_ = 0.0088 * math.sin(math.pi * min(1.0, 0.10 + 0.88 * t)) ** 0.6
            r -= 0.0130 * math.exp(-((q / open_) ** 4))
        return r

    def at(self, x, a, lift=0.0):
        """Point of the surface; angle 0 is the top (+Y), a quarter turn is the front (+Z)."""
        r = self.radius(x, a) + lift
        return Vector((x, self.AXIS + r * math.cos(a), r * math.sin(a)))

    def shape(self, long=118, seg=264):
        xs = np.linspace(self.X0, self.X1, long)
        angles = np.linspace(0, TAU, seg, endpoint=False)
        rows = [[self.at(x, a) for a in angles] for x in xs]
        cap = lambda x: [Vector((x, self.AXIS, 0))] * seg  # noqa: E731
        rows = [cap(self.X0)] + rows + [cap(self.X1)]
        at = [self.X0, *xs, self.X1]
        out = grid(rows, [[(0.0, 0.0)] * (seg + 1)] * len(rows), ring=True)
        # Grain in rings around the knob each face belongs to.
        for n in range(len(out.faces)):
            j, i = divmod(n, seg)
            corners = [(at[j], TAU * i / seg), (at[j], TAU * (i + 1) / seg), (at[j + 1], TAU * (i + 1) / seg), (at[j + 1], TAU * i / seg)]
            mid = (sum(c[0] for c in corners) / 4, TAU * (i + 0.5) / seg)
            _, k = self.near(*mid)
            kx, ka, *_ = self.knobs[k]
            turn_ = []
            for x, a in corners:
                dx, da = x - kx, 0.083 * ((a - ka + math.pi) % TAU - math.pi)
                turn_.append((math.hypot(dx, da) + 0.0014 * self.warp(x, a * 0.08), math.atan2(da, dx)))
            first = turn_[0][1]
            out.uvs[n] = [(k * 0.137 + d, k * 0.31 + 0.022 * ((t - first + math.pi) % TAU - math.pi + first)) for d, t in turn_]
        return out


def double_axe(size, thick):
    """Felling mark: a double-bitted axe, upright, cut from one plate."""
    s = size
    half = [(0.10, 0.62), (0.16, 0.52), (0.62, 0.86), (0.84, 0.46), (0.90, 0.14), (0.80, -0.20), (0.56, -0.50), (0.18, -0.10), (0.10, -0.16), (0.10, -1.12), (0.0, -1.24)]
    outline = [(x * s * 0.62, y * s * 0.62) for x, y in half] + [(-x * s * 0.62, y * s * 0.62) for x, y in reversed(half[:-1])]
    outline.insert(0, (0.0, 0.74 * s * 0.62))
    return solid(outline[::-1], thick, 0.0011, 2)


@weapon("maul")
def marking_maul(land):
    """Lumber crew's maul: one end splits, the other stamps the crew's mark in the butt of a log."""
    p = Piece(land, 101)
    r = line((-0.21, 0.0205), (-0.10, 0.0200), (0.0, 0.0195), (0.34, 0.0198), (0.60, 0.0215), (0.80, 0.0225))
    knots = [(0.20, 1.1, 0.0016), (0.27, 4.0, 0.0012)]
    p.put("wood", shaft(r, -0.205, 0.792, 28, 0.010, 0.0008, knots, 0, 101))
    # Flared knob, banded, so that the hand cannot slip off.
    knob = [(0, -0.2580), (0.0140, -0.2560), (0.0250, -0.2490), (0.0310, -0.2380), (0.0318, -0.2250), (0.0318, -0.2130),
            (0.0290, -0.1980), (0.0250, -0.1800), (0.0222, -0.1600), (0.0206, -0.1400), (0.0196, -0.1300)]
    p.put("wood", lathe(knob, 36, 0.0, wobble=0.0006))
    p.put("iron", ring_band(-0.2190, 0.0065, 0.0312, 0.0026, 36))
    # Two grips of moss-green bark cord with bare wood between, polished by the sliding hand.
    cord_grip(p, "dark", -0.110, 0.095, r, 0.0040)
    cord_grip(p, "dark", 0.375, 0.545, r, 0.0040)
    cord_grip(p, "cord", 0.547, 0.588, r, 0.0050)
    burl = Burl()
    top = burl.AXIS
    p.put("cedarburl", burl.shape())
    # Socket: a collar under the head, held to the middle strap by a square nail.
    p.put("iron", lathe([(0.0205, 0.584), (0.0330, 0.584), (0.0350, 0.587), (0.0350, 0.606), (0.0375, 0.611), (0.0400, 0.622), (0.0360, 0.640), (0.0200, 0.640)], 40, 0.0012))
    for a in (math.pi / 2, -math.pi / 2, 0.0, math.pi):
        p.put("iron", pyramid(around(0.0350, 0.5965, a), around(1, 0, a), 0.0058, math.pi / 4))
    # Three straps drawn tight over the knobs.
    for x, half in ((-0.074, 0.0100), (0.004, 0.0105), (0.074, 0.0100)):
        smooth = []
        n = 96
        for k in range(n):
            a = TAU * k / n
            smooth.append(max(burl.radius(x + dx, a, False) for dx in (-half * 0.8, 0.0, half * 0.8)))
        smooth = [sum(smooth[(k + j) % n] for j in range(-3, 4)) / 7 + 0.0002 for k in range(n)]
        rows, uvs = [], []
        flat = [(-1.0, -0.0040), (-1.0, 0.0024), (-0.88, 0.0038), (0.0, 0.0042), (0.88, 0.0038), (1.0, 0.0024), (1.0, -0.0040)]
        for k in range(n + 1):
            a, q = TAU * k / n, smooth[k % n]
            hammer = 0.0004 * math.sin(k * 1.7) * math.sin(k * 0.61)
            rows.append([(x + s * half * (1 + 0.03 * math.sin(k * 0.9)), top + (q + h + hammer) * math.cos(a), (q + h + hammer) * math.sin(a)) for s, h in flat])
            uvs.append([(s * half, q * a) for s, _ in flat] + [(half * 1.2, q * a)])
        p.put("iron", grid(rows, uvs, ring=True))
        for k in range(8):
            a = TAU * (k + 0.5) / 8
            q = smooth[int(round(a / TAU * n)) % n] + 0.0040
            d = Vector((0, math.cos(a), math.sin(a)))
            p.put("iron", pyramid(Vector((x, top, 0)) + d * q, d, 0.0072, math.pi / 4 + 0.12 * math.sin(k * 2.0 + x * 90)))
    # Resin that filled the crack, and set while it ran.
    path = []
    for t in np.linspace(0.02, 0.97, 60):
        u = 0.046 - 0.106 * t + 0.004 * math.sin(t * 17) + 0.0025 * math.sin(t * 41)
        v = -0.066 + 0.096 * t + 0.004 * math.sin(t * 17) + 0.002 * math.sin(t * 41)
        path.append((u, math.pi / 2 + v / 0.083, t))
    out_dir = [Vector((0, math.cos(a), math.sin(a))) for _, a, _ in path]
    rim = [Vector((u, top, 0)) + d * (burl.radius(u, a, False) - 0.0032) for (u, a, _), d in zip(path, out_dir)]
    wide = lambda f: 0.0098 * math.sin(math.pi * min(1.0, 0.06 + 0.92 * f)) ** 0.7 * (1 + 0.20 * math.sin(f * 29) + 0.12 * math.sin(f * 61))  # noqa: E731
    rows = []
    for j, (c, d) in enumerate(zip(rim, out_dir)):
        f = j / (len(rim) - 1)
        along = (rim[min(j + 1, 59)] - rim[max(j - 1, 0)]).normalized()
        side = along.cross(d).normalized()
        w = wide(f)
        rows.append([c + side * w * math.cos(b) + d * (0.0034 + 0.0008 * math.sin(f * 47)) * math.sin(b) for b in np.linspace(0, TAU, 16, endpoint=False)])
    p.put("resin", grid([[rim[0]] * 16] + rows + [[rim[-1]] * 16], [[(0.002 * i, 0.0025 * j) for i in range(17)] for j in range(len(rows) + 2)], ring=True))
    for t, long, fat in ((0.30, 0.020, 0.0030), (0.62, 0.034, 0.0042), (0.74, 0.020, 0.0032), (0.88, 0.024, 0.0028)):
        u, a, _ = path[int(t * 59)]
        run = [burl.at(u + 0.0012 * math.sin(k), a + (0.004 + long * k / 9) / 0.085, 0.0008) for k in range(10)]
        p.put("resin", sweep(run, lambda f, g=fat: g * (0.75 - 0.25 * math.sin(math.pi * f) + 0.35 * f), 12))
        p.put("resin", pebble(run[-1], (fat * 1.12, fat * 1.45, fat * 1.05), 3, 0.02, 3))
    # Haft end above the head, spread by crossed wedges.
    p.put("wood", lathe([(0.0225, 0.755), (0.0250, 0.768), (0.0252, 0.7850), (0.0238, 0.7885), (0, 0.7890)], 30, 0.0, wobble=0.0005))
    for spin in (0.0, math.pi / 2):
        m = Matrix.Rotation(spin + 0.10, 4, "Y")
        p.put("iron", box((0, 0.7895, 0), (0.0520, 0.0036, 0.0070), 0.0010, 2, m))
        for s in (1, -1):
            p.put("iron", box((s * 0.0262, 0.7780, 0), (0.0030, 0.0240, 0.0070), 0.0010, 2, m))
    p.put("iron", pyramid((0, 0.7905, 0), (0, 1, 0), 0.0046, 0.10 + math.pi / 4))
    # Splitting end: an iron wedge that drives into the burl, blunt and beaten.
    outline = [(-0.098, 0.052), (-0.118, 0.064), (-0.178, 0.086), (-0.186, 0.083)]
    beat = noise(9, 9, 60, 190)
    rows, uvs, ground = [], [], []
    n = 30
    for j, x in enumerate(np.linspace(-0.092, -0.1880, 34)):
        f = j / 33
        tall = float(np.interp(-x, [-q[0] for q in outline], [q[1] for q in outline]))
        deep = 0.050 * (1 - f**1.7) + 0.0060
        row = []
        for i in range(n * 2):
            side = 1 if i < n else -1
            s = -1 + 2 * (i % n) / (n - 1)
            s *= side
            ease = 1 - 0.22 * abs(s) ** 12
            z = side * deep * ease
            dent = 0.0011 * beat(x + side * 0.4, s * tall)
            nick = 0.0024 * max(0.0, beat(s * tall * 1.7, 0.3) - 0.55) if f > 0.96 else 0.0
            row.append((x + nick, top + s * tall, z - side * abs(dent)))
        rows.append(row)
        uvs.append([(0.004 * i, 0.10 * f) for i in range(n * 2 + 1)])
        ground.append([1.0 if f > 0.90 + 0.07 * beat(i * 0.011, 0.7) else 0.0 for i in range(n * 2)])
    shut = lambda x: [(x, top, 0.0)] * (n * 2)  # noqa: E731
    p.put("iron", grid([shut(-0.092)] + rows + [shut(-0.1895)], [uvs[0]] + uvs + [uvs[-1]], ring=True, ground=[ground[0]] + ground + [ground[-1]]))
    # Stamping end: a round die with the mark standing proud and wood fibre caught round it.
    m = Matrix.Translation((0.100, top, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    die = [(0, 0), (0.0600, 0.0), (0.0615, 0.010), (0.0645, 0.013), (0.0655, 0.018), (0.0655, 0.050), (0.0630, 0.0535), (0.0565, 0.0540), (0.0545, 0.0520), (0.0540, 0.0490), (0.0300, 0.0488), (0, 0.0488)]
    p.put("iron", lathe(die, 72, 0.0010, wobble=0.0005), m)
    face = Matrix.Translation((0.1510, top + 0.008, 0)) @ Matrix((((0, 0, 1, 0)), ((0, 1, 0, 0)), ((-1, 0, 0, 0)), ((0, 0, 0, 1))))
    p.put("iron", double_axe(0.060, 0.0080), face)
    rng = np.random.default_rng(3)
    for k in range(64):
        a = float(rng.choice((0.7, 1.9, 2.6, 4.0, 5.1, 5.7)) + rng.normal(0, 0.13))
        q = rng.uniform(0.046, 0.0535)
        c = Vector((0.1492, top + q * math.cos(a), q * math.sin(a)))
        way = Vector((rng.uniform(0.10, 0.55), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        long = rng.uniform(0.005, 0.013)
        p.put("limewood", sweep([c - way * long * 0.3, c + way * long * 0.4, c + way * long * 0.8 + Vector((0, -0.0010, 0))], lambda f: 0.00075 * (1.15 - f), 4))
    return p.turned(EDGE_UP)


# ---------------------------------------------------------------- Hollow Plains
def plait(y, r, cord=0.0024, squash=(1.0, 1.0), bites=15):
    """Three straws plaited into a ring that sits round a handle."""
    out = Shape()
    n = bites * 14
    for k in range(3):
        path = []
        for i in range(n):
            a = TAU * i / n
            w = bites * a + TAU * k / 3
            q = r + cord * (1.15 + 0.85 * math.cos(2 * w))
            path.append((q * math.cos(a) * squash[0], y + cord * 1.75 * math.sin(w), q * math.sin(a) * squash[1]))
        out.add(sweep(path, cord, 7, closed=True))
    return out


@weapon("blade")
def coulter_blade(land):
    """Coulter of a dead plough: the iron that opened the furrow, set in a thorn root."""
    p = Piece(land, 102)
    # Handle: a thorn branch, split from below around the tang.
    r = line((-0.075, 0.0185), (-0.040, 0.0182), (0.0, 0.0188), (0.050, 0.0195), (0.100, 0.0225))
    grain = [(0.075, 1.0, 0.0014), (0.066, 3.9, 0.0010)]
    p.put("wood", shaft(r, -0.052, 0.108, 28, 0.006, 0.0011, grain, 0, 102))
    for s in (1, -1):
        rows, uvs = [], []
        for j, y in enumerate(np.linspace(-0.038, -0.1500, 26)):
            f = j / 25
            wide, deep = 0.0098 + 0.0062 * f, 0.0186 + 0.0040 * f
            x = s * (0.0086 + 0.0112 * f**1.3)
            row = []
            for i in range(26):
                a = TAU * i / 26
                rough = 1 + 0.045 * math.sin(7 * a + s) + 0.03 * math.sin(13 * a + 40 * y)
                row.append((x + wide * rough * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), y - 0.004 * f * math.sin(3 * a + s) * f, deep * rough * math.sin(a)))
            rows.append(row)
            uvs.append([(0.0045 * i, y) for i in range(27)])
        ends = [[tuple(np.mean(row, axis=0))] * 26 for row in (rows[0], rows[-1])]
        p.put("wood", grid([ends[0]] + rows + [ends[1]], [uvs[0]] + uvs + [uvs[-1]], ring=True))
    p.put("iron", box((0, -0.105, 0), (0.0110, 0.110, 0.0100), 0.0012, 2))
    # Wide leather band between two plaits of straw, stitched along both rims.
    skin = lambda y: r(y) + 0.0022 + 0.0005 * math.sin(y * 190) + 0.0003 * math.sin(y * 410 + 1)  # noqa: E731
    band = [(r(-0.040) - 0.001, -0.0405), (skin(-0.040), -0.0400)] + [(skin(y), y) for y in np.linspace(-0.037, 0.041, 34)] + [(skin(0.044), 0.0440), (r(0.044) - 0.001, 0.0445)]
    p.put("leather", lathe(band, 40, 0.0, wobble=0.0005))
    for y in (-0.0355, 0.0395):
        for k in range(26):
            a = TAU * k / 26
            p.put("cord", sweep([around(skin(y) + 0.0001, y, a), around(skin(y) + 0.0009, y, a + 0.06), around(skin(y) + 0.0001, y, a + 0.12)], 0.0006, 5))
    for k in range(13):
        y = -0.030 + 0.0052 * k
        p.put("cord", sweep([around(skin(y), y, 2.05), around(skin(y) + 0.0010, y + 0.0016, 2.14), around(skin(y), y + 0.0032, 2.23)], 0.0006, 5))
    p.put("cord", plait(-0.0460, r(-0.046) + 0.0002))
    p.put("cord", plait(0.0505, r(0.0505) + 0.0002))
    # The branch grew crooked: the butt leans to the edge side, the neck back.
    p.bend(lambda x, y, z: (x + (1.35 * (min(0.0, y + 0.030)) ** 2) + 0.55 * max(0.0, y - 0.03) ** 2, y, z))
    lean = 1.35 * 0.123**2
    m = Matrix.Translation((lean, -0.1555, 0)) @ Matrix.Rotation(0.20, 4, "Z")
    p.put("iron", box((0, 0, 0), (0.0640, 0.0085, 0.0480), 0.0014, 2), m)
    p.put("iron", box((0, -0.0065, 0), (0.0130, 0.0080, 0.0130), 0.0014, 2), m)
    # Clamp of the beam, with its big square bolt.
    p.put("iron", hewn_block((0.002, 0.1300, 0), (0.1080, 0.0560, 0.0500), 5))
    for s in (1, -1):
        turn_ = Matrix.Translation((0.004, 0.1300, s * 0.0275)) @ Matrix.Rotation(0.48 * s, 4, "Z")
        p.put("iron", box((0, 0, 0), (0.0250, 0.0250, 0.0140), 0.0022, 2), turn_)
        if s > 0:
            p.put("pitch", box((0, 0, 0.0068), (0.0030, 0.0262, 0.0010), 0.0002, 1), turn_)
    bar, bright = parted(coulter())
    p.put("iron", bar)
    p.put("whetted", bright)
    # Copper patch riveted over the crack that ended its work.
    m = Matrix.Translation((-0.0080, 0.4000, 0)) @ Matrix.Rotation(-0.03, 4, "Z")
    for s in (1, -1):
        plate = [(-0.0230, -0.0320), (0.0200, -0.0325), (0.0235, -0.0290), (0.0240, 0.0060), (0.0215, 0.0085), (0.0232, 0.0120), (0.0228, 0.0290), (0.0190, 0.0325), (-0.0215, 0.0320), (-0.0245, 0.0285), (-0.0240, -0.0290)]
        p.put("patina", solid(plate, 0.0026, 0.0007, 2), m @ Matrix.Translation((0, 0, s * 0.0094)))
        for x, y in ((-0.0175, -0.0255), (0.0170, -0.0255), (-0.0175, 0.0255), (0.0165, 0.0250)):
            p.put("copper", rivet((x, y, s * 0.0106), (0, 0, s), 0.0036), m)
        crack = [(-0.0170, -0.0170), (-0.0100, -0.0140), (-0.0060, -0.0060), (0.0010, -0.0040), (0.0050, 0.0050), (0.0130, 0.0100), (0.0180, 0.0200)]
        p.put("pitch", sweep(spline([(x, y, s * 0.0106) for x, y in crack], 30), lambda f: 0.0007 * math.sin(math.pi * (0.06 + 0.9 * f)) + 0.0002, 5), m)
        far = [(0.0140, 0.0300), (0.0180, 0.0400), (0.0160, 0.0480), (0.0215, 0.0560), (0.0200, 0.0680), (0.0245, 0.0760)]
        p.put("pitch", sweep(spline([(x, y, s * 0.0083) for x, y in far], 24), lambda f: 0.0010 * (1.05 - f), 5), m)
    return p.turned(EDGE_UP)


def hewn_block(centre, size, seed):
    """Forged block: soft corners, hammer marks, pits."""
    import bmesh
    from weapon_kit import from_bmesh

    dent = noise(seed, 9, 90, 320)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=15, use_grid_fill=True)
    half = Vector(size) / 2
    for v in bm.verts:
        q = Vector([c * s for c, s in zip(v.co, size)])
        # Rounded box: pull the corners onto a small radius.
        core = Vector([max(-h + 0.0035, min(h - 0.0035, c)) for c, h in zip(q, half)])
        out = q - core
        if out.length > 1e-6:
            q = core + out.normalized() * min(out.length, 0.0035)
        n = max(range(3), key=lambda k: abs(v.co[k]))
        a, b = (q[k] for k in range(3) if k != n)
        q[n] -= math.copysign(0.0009 * abs(dent(a + n, b)), v.co[n])
        v.co = q + Vector(centre)
    return from_bmesh(bm)


def parted(shape):
    """The faces of `shape` left as they are, and those ground bright, as two shapes."""
    out = []
    for bright in (False, True):
        part, index = Shape(), {}
        for face, uv in zip(shape.faces, shape.uvs):
            if (sum(shape.ground[v] for v in face) > 0.5 * len(face)) != bright:
                continue
            for v in face:
                if v not in index:
                    index[v] = len(part.verts)
                    part.verts.append(shape.verts[v])
                    part.ground.append(0.0)
                    part.grime.append(shape.grime[v])
            part.faces.append([index[v] for v in face])
            part.uvs.append(uv)
        out.append(part)
    return out


def coulter():
    """Bar of the plough: notches of the depth clamp low on the back, a beak at the tip, and the
    inner side ground hollow and bright by the soil."""
    spine = [(-0.0420, 0.112), (-0.0425, 0.200), (-0.0430, 0.330), (-0.0425, 0.450), (-0.0370, 0.560), (-0.0180, 0.655), (0.0190, 0.722), (0.0680, 0.7560), (0.1150, 0.7540), (0.1600, 0.7280), (0.1980, 0.6780)]
    edge = [(0.0440, 0.112), (0.0440, 0.170), (0.0420, 0.290), (0.0390, 0.400), (0.0400, 0.490), (0.0520, 0.570), (0.0780, 0.6330), (0.1080, 0.6680), (0.1400, 0.6850), (0.1720, 0.6880), (0.1980, 0.6780)]
    count = 330
    a, b = np.array(spline(spine, count)), np.array(spline(edge, count))
    # Along the straight part the cuts run square across the bar.
    rise = b[:, 1] < 0.64
    square = 1 - np.clip((a[:, 1] - 0.42) / 0.16, 0.0, 1.0)
    level = np.stack([np.interp(a[:, 1], b[rise][:, 1], b[rise][:, i]) for i in range(2)], axis=1)
    b[:, :2] += (level - b[:, :2]) * square[:, None]
    pits, broad = noise(21, 14, 150, 620), noise(22, 8, 40, 140)
    cuts = [(0.1960 + 0.0285 * k, 0.2090 + 0.0285 * k) for k in range(7)]
    deep = 0.17
    stations = []
    for j in range(count):
        y = a[j][1]
        inside = j < count * 0.6 and any(lo <= y <= hi for lo, hi in cuts)
        before = j < count * 0.6 and any(lo <= a[j - 1][1] <= hi for lo, hi in cuts) if j else False
        if inside != before:
            stations.append((j, before))
        stations.append((j, inside))
    s_mid = [0.17, 0.20, 0.25, 0.31, 0.37, 0.43, 0.49, 0.55, 0.61, 0.655, 0.69]
    s_edge = [0.705, 0.74, 0.78, 0.83, 0.88, 0.93, 0.97, 1.0]
    rows, uvs, ground = [], [], []
    run = 0.0
    for m, (j, cut) in enumerate(stations):
        f = j / (count - 1)
        across = b[j] - a[j]
        width = float(np.linalg.norm(across))
        if m:
            i = stations[m - 1][0]
            run += float(np.linalg.norm((a[j] + b[j] - a[i] - b[i]) / 2))
        half = 0.0084 * (1 - 0.45 * max(0.0, f - 0.55) / 0.45) * min(1.0, width / 0.020)
        rim = 0.0014 / max(width, 0.004)
        back = [deep, deep + rim, deep + rim * 2] if cut else [0.0, min(rim, 0.05), 0.10]
        row, uv, g_row = [], [], []
        for k, s in enumerate(back + s_mid + s_edge):
            if k < 3 and cut:
                s = min(s, 0.169 + 0.0004 * k) if k else deep
            z = half
            worn = 0.0
            if k == 0:
                z = half - 0.0013
            if s > 0.70:
                t = (s - 0.70) / 0.30
                # Hollow ground: concave from the shoulder to a thin edge.
                z = half * (1 - t) ** 1.0 * (1 - 0.42 * math.sin(math.pi * t)) + 0.00015 * (1 - t)
                worn = 1.0 if s > 0.715 + 0.012 * math.sin(run * 60) else 0.4
            elif k:
                bite = max(0.0, pits(run, s * width) - 0.28) * 0.0016 + 0.0005 * abs(broad(run, s * width))
                z -= bite * min(1.0, width / 0.03)
            c = a[j] + across * s
            row.append((c[0], c[1], max(z, 0.0)))
            uv.append((s * width, run))
            g_row.append(worn)
        other = []
        for k, (x, y, z) in enumerate(row):
            s_width = uv[k][0]
            bite = 0.0 if g_row[k] or k == 0 else max(0.0, pits(run + 3.0, s_width) - 0.28) * 0.0016
            other.append((x, y, -max(z - bite, 0.0)))
        rows.append(row + other[::-1][1:])
        uvs.append(uv + [(2 * width - u, v) for u, v in uv[::-1][1:]] + [(2 * width, run)])
        ground.append(g_row + g_row[::-1][1:])
    n = len(rows[0])
    mid = tuple(np.mean([rows[0][0], rows[0][n // 2]], axis=0))
    return grid([[mid] * n] + rows, [uvs[0]] + uvs, ring=True, ground=[[0.0] * n] + ground)


# ---------------------------------------------------------------- Narrows
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # outline (y, z) cut across X
NUT = 0.130
ROOT = Vector((0.040, 0.470, 0.030))
REACH = 0.345


def loft(rows, pitch=0.0045):
    """Closed skin over rings of points, with a cap at both ends."""
    n = len(rows[0])
    ends = [[tuple(np.mean([tuple(q) for q in row], axis=0))] * n for row in (rows[0], rows[-1])]
    run, uvs = 0.0, []
    for j, row in enumerate(rows):
        if j:
            run += (Vector(row[0]) - Vector(rows[j - 1][0])).length
        uvs.append([(pitch * i, run) for i in range(n + 1)])
    return grid([ends[0]] + rows + [ends[1]], [uvs[0]] + uvs + [uvs[-1]], ring=True)


def limb_frames(bend, count=70):
    """Centre line of the right-hand oar: (point, outward direction, back direction) from the
    bracket to the tip. `bend` is how far the loom gives, in radians, near the bracket."""
    out, at = [], ROOT.copy()
    step = REACH / (count - 1)
    for j in range(count):
        s = j * step
        give = min(1.0, s / 0.15)
        angle = 0.10 + bend * give * give * (3 - 2 * give) + 0.10 * (s / REACH) ** 2
        way = Vector((math.cos(angle), -math.sin(angle), 0.04)).normalized()
        out.append((at.copy(), way, Vector((-way.y, way.x, 0)).normalized() * -1))
        at += way * step
    return out


def limb_size(s):
    """Half width and half thickness of the oar `s` metres from the bracket."""
    t = min(1.0, max(0.0, (s - 0.075) / 0.105))
    t = t * t * (3 - 2 * t)
    end = max(0.0, (s - (REACH - 0.012)) / 0.012)
    wide = 0.0128 + 0.0392 * t + 0.004 * max(0.0, (s - 0.18) / 0.165)
    return wide * (1 - 0.10 * end * end), 0.0128 - 0.0068 * t


def limb_point(frame, s, u, face, lift=0.0):
    """Point of the oar's skin: `u` from -1 (front) to 1 (back edge), on the upper or lower face."""
    c, way, back = frame
    wide, thick = limb_size(s)
    up = way.cross(back).normalized()
    if up.z < 0:
        up = -up
    t = min(1.0, max(0.0, (s - 0.075) / 0.105))
    round_ = math.sqrt(max(0.0, 1 - u * u))
    flat = max(0.0, 1 - abs(u) ** 5) ** 0.5 * (0.72 + 0.28 * math.exp(-((u / 0.20) ** 2)))
    h = round_ * (1 - t) + flat * t
    return c + back * wide * u + up * face * (thick * h + lift)


def clip(values, corners, level):
    """Part of a quad where the field is above `level`."""
    out = []
    for i in range(4):
        j = (i + 1) % 4
        if values[i] >= level:
            out.append(corners[i])
        if (values[i] >= level) != (values[j] >= level):
            f = (level - values[i]) / (values[j] - values[i])
            out.append(tuple(a + (b - a) * f for a, b in zip(corners[i], corners[j])))
    return out


def paint(frames, field, u0, u1, s0, s1, lift):
    """Coat of paint on the oar where `field(s, u)` is positive, closed below so that it has an
    edge one can see. `frames` gives the shape, the field only the outline, so that the slack and
    the drawn limb keep the same faces."""
    out = Shape()
    na, nu = 92, 26
    ss, us = np.linspace(s0, s1, na), np.linspace(u0, u1, nu)
    last = len(frames) - 1
    for face in (1, -1):
        def place(s, u, high, face=face):
            k = min(max(s / REACH * last, 0.0), last - 1e-6)
            i, f = int(k), k - int(k)
            a = limb_point(frames[i], s, u, face, high)
            return a.lerp(limb_point(frames[i + 1], s, u, face, high), f)

        value = [[field(s + (0 if face > 0 else 2.0), u) for u in us] for s in ss]
        polygons, edges = [], {}
        for j in range(na - 1):
            for i in range(nu - 1):
                corners = [(ss[j], us[i]), (ss[j], us[i + 1]), (ss[j + 1], us[i + 1]), (ss[j + 1], us[i])]
                poly = clip([value[j][i], value[j][i + 1], value[j + 1][i + 1], value[j + 1][i]], corners, 0.0)
                poly = [q for k, q in enumerate(poly) if k == 0 or math.dist(q, poly[k - 1]) > 1e-6]
                if len(poly) < 3:
                    continue
                polygons.append(poly)
                for k in range(len(poly)):
                    e = tuple(sorted((tuple(np.round(poly[k], 7)), tuple(np.round(poly[(k + 1) % len(poly)], 7)))))
                    edges[e] = edges.get(e, 0) + 1
        for poly in polygons:
            for high, way in ((lift, 1), (-0.0006, -1)):
                base = len(out.verts)
                out.verts += [tuple(place(s, u, high)) for s, u in poly]
                order = list(range(len(poly)))[::way]
                out.faces.append([base + k for k in order])
                out.uvs.append([(poly[k][1] * 0.05, poly[k][0]) for k in order])
        for (q0, q1), n in edges.items():
            if n == 1:
                base = len(out.verts)
                out.verts += [tuple(place(*q0, lift)), tuple(place(*q1, lift)), tuple(place(*q1, -0.0006)), tuple(place(*q0, -0.0006))]
                out.faces.append([base, base + 1, base + 2, base + 3])
                out.uvs.append([(0, q0[0]), (0, q1[0]), (0.001, q1[0]), (0.001, q0[0])])
    out.ground = [0.0] * len(out.verts)
    out.grime = [0.0] * len(out.verts)
    return out


def string_ends(bend):
    """Where the string leaves the hook of the right-hand oar."""
    frame = limb_frames(bend)[-3]
    wide, _ = limb_size(REACH * 0.97)
    return frame[0] + frame[2] * (wide + 0.0100)


def full_bend():
    """How far the oars give for the same string to reach the nut."""
    ends = string_ends(0.0)
    slack = (ends - Vector((0, ends.y - 0.018, 0.0530))).length
    low, high = 0.0, 1.0
    for _ in range(40):
        mid = (low + high) / 2
        reach = (string_ends(mid) - Vector((0, NUT - 0.004, 0.0530))).length
        low, high = (mid, high) if reach > slack else (low, mid)
    return low


FULL_BEND = full_bend()


def limpets(p, at, normal, count, spread, seed):
    """Barnacles on a flat of the stock."""
    rng = np.random.default_rng(seed)
    n = Vector(normal)
    a = n.orthogonal().normalized()
    b = n.cross(a)
    for _ in range(count):
        s = rng.uniform(0.0036, 0.0070)
        c = Vector(at) + a * rng.normal(0, spread) + b * rng.normal(0, spread)
        prof = [(s * 1.10, -s * 0.5), (s, 0), (s * 0.84, s * 0.50), (s * 0.56, s * 0.95), (s * 0.44, s), (s * 0.34, s * 0.84), (0, s * 0.50)]
        cone = lathe(prof, 18, 0.0)
        cone.verts = [(x * (1 + 0.10 * math.cos(6 * math.atan2(z, x))), h, z * (1 + 0.10 * math.cos(6 * math.atan2(z, x)))) for x, h, z in cone.verts]
        tilt = n + a * rng.uniform(-0.2, 0.2) + b * rng.uniform(-0.2, 0.2)
        p.put("barnacle", cone, aim(tilt, c))


def eyelet(at, normal, way, big=0.0062):
    """Screw eye: a ring standing on a short stem."""
    n = Vector(normal).normalized()
    out = lathe([(0.0042, -0.002), (0.0042, 0.0012), (0.0022, 0.0020), (0.0022, 0.0060), (0, 0.0062)], 14).moved(aim(n, at))
    pts = []
    c, w = Vector(at) + n * (0.0050 + big), Vector(way).normalized()
    for k in range(26):
        a = TAU * k / 26
        pts.append(c + n * big * math.cos(a) + w * big * math.sin(a))
    return out.add(sweep(pts, 0.0019, 8, closed=True))


EYE = Vector((0.0235, 0.392, 0.0200))
STOCK = [(-0.258, -0.0540, 0.0165, 0.0170), (-0.225, -0.0500, 0.0170, 0.0180), (-0.160, -0.0370, 0.0175, 0.0190), (-0.100, -0.0195, 0.0175, 0.0190), (-0.050, -0.0060, 0.0170, 0.0185),
         (0.0, 0.0020, 0.0170, 0.0185), (0.045, 0.0095, 0.0185, 0.0205), (0.085, 0.0155, 0.0200, 0.0250), (0.130, 0.0180, 0.0205, 0.0270), (0.250, 0.0190, 0.0205, 0.0265), (0.400, 0.0205, 0.0205, 0.0250), (0.500, 0.0220, 0.0200, 0.0235)]


def stock_at(y):
    """Middle height, half width and half height of the tiller at `y`."""
    ys = [q[0] for q in STOCK]
    k = spline([(q[0], q[1], q[2] * 10, q[3] * 10) for q in STOCK], 200)
    return tuple(float(np.interp(y, k[:, 0], k[:, i])) / (1 if i == 1 else 10) for i in (1, 2, 3)) if ys else None


def line_caster(land, draw):
    """Salvager's line-caster: a boat's tiller for the stock, two broken oars for the bow."""
    p = Piece(land, 103)
    bend = FULL_BEND * draw
    # ---- tiller, squared under the rail and round in the hand
    ys = np.linspace(-0.258, 0.500, 170)
    knob = [stock_at(y) for y in ys]
    dent = noise(31, 8, 25, 110)
    rows = []
    for y, (mid, half_w, half_h) in zip(ys, knob):
        square = float(np.interp(y, [0.02, 0.09], [1.0, 0.42]))
        row = []
        for i in range(48):
            a = TAU * i / 48
            c, s = math.cos(a), math.sin(a)
            x, z = half_w * math.copysign(abs(c) ** square, c), half_h * math.copysign(abs(s) ** square, s)
            grain = 1 + 0.018 * math.sin(9 * a + 11 * y) * math.sin(17 * a - 6 * y) + 0.012 * dent(y, a * 0.02)
            z = z * grain
            # Groove for the bolt, open to the front.
            if y > 0.095 and s > 0 and abs(x) < 0.0050:
                z -= 0.0055 * min(1.0, (y - 0.095) / 0.006)
            row.append((x * grain, y, mid + z))
        rows.append(row)
    p.put("wood", loft(rows, 0.0028))
    back_z = stock_at(-0.258)[0]
    p.put("wood", pebble((0, -0.268, back_z - 0.002), (0.0225, 0.0230, 0.0225), 5, 0.06, 4))
    p.put("wood", lathe([(0.0160, -0.006), (0.0195, -0.004), (0.0200, 0.002), (0.0165, 0.006)], 28), Matrix.Translation((0, -0.247, back_z + 0.002)))
    # Rail strips either side of the groove.
    for s in (1, -1):
        p.put("wood", box((s * 0.0085, 0.300, 0.0462), (0.0050, 0.392, 0.0050), 0.0011, 2))
    # ---- sailcloth over the wrist end, whipped with coral cord
    cloth, last = [], []
    ruck = noise(33, 9, 60, 200)
    for j, y in enumerate(np.linspace(-0.212, -0.098, 34)):
        mid, half_w, half_h = stock_at(y)
        tight = 1.0 - 0.75 * max(math.exp(-(((y + 0.192) / 0.008) ** 2)), math.exp(-(((y + 0.118) / 0.008) ** 2)))
        row = []
        for i in range(44):
            a = TAU * i / 44
            q = 0.0022 + tight * (0.0016 + 0.0013 * ruck(y, a * 0.02) + 0.0008 * math.sin(6 * a + 60 * y))
            torn = 0.0040 * math.sin(5 * a) + 0.0024 * math.sin(11 * a + 1) if j in (0, 33) else 0.0
            row.append(((half_w + q) * math.cos(a), y + torn, mid + (half_h + q) * math.sin(a)))
        cloth.append(row)
        last.append(j)
    p.put("sailcloth", loft(cloth, 0.0030))
    for y in (-0.192, -0.118):
        mid, half_w, half_h = stock_at(y)
        for k in range(3):
            ring = [((half_w + 0.0045) * math.cos(a), y + 0.0052 * (k - 1), mid + (half_h + 0.0045) * math.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)]
            p.put("coralcord", rope(ring, 0.0027, closed=True))
        p.put("coralcord", pebble((half_w + 0.0075, y, mid), (0.0050, 0.0068, 0.0062), 5, 0.12, 3))
        for w in (1, -1):
            tail = [(half_w + 0.0085, y, mid), (half_w + 0.0110, y + w * 0.006, mid - 0.010), (half_w + 0.0070, y + w * 0.009, mid - 0.025)]
            p.put("coralcord", rope(spline(tail, 10), 0.0018))
    for k in range(9):
        y = -0.178 + 0.0075 * k
        mid, half_w, half_h = stock_at(y)
        q = [Vector(((half_w + 0.0050) * math.cos(a), y + d, mid + (half_h + 0.0050) * math.sin(a))) for a, d in ((2.3, -0.002), (2.45, 0.0), (2.6, 0.002))]
        p.put("tarred", sweep(q, 0.0006, 5))
    # ---- string catch: a bone roller between bronze cheeks
    for s in (1, -1):
        cheek = [(0.076, 0.054), (0.080, 0.012), (0.106, 0.004), (0.166, 0.010), (0.174, 0.034), (0.156, 0.059), (0.112, 0.068), (0.090, 0.066)]
        p.put("collar", solid(cheek[::-1], 0.0034, 0.0009, 2), Matrix.Translation((s * 0.0218, 0, 0)) @ SIDE)
        for y, z in ((0.090, 0.030), (0.158, 0.028), (0.114, 0.056)):
            p.put("collar", rivet((s * 0.0234, y, z), (s, 0, 0), 0.0040))
    nut = [(0, -0.0165), (0.0128, -0.0165), (0.0138, -0.0150), (0.0138, 0.0150), (0.0128, 0.0165), (0, 0.0165)]
    p.put("oldbone", lathe(nut, 28, 0.0006), Matrix.Translation((0, NUT - 0.006, 0.0490)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    # Long release lever, hinged on the cheeks and running back under the hand.
    lever = spline([(0, 0.128, -0.0140), (0, 0.100, -0.0220), (0, 0.040, -0.0470), (0, -0.040, -0.0660), (0, -0.120, -0.0850)], 46)
    rows = []
    for j, c in enumerate(lever):
        f = j / 45
        w = 0.0066 + 0.0030 * f + 0.0020 * max(0, f - 0.9) * 10 * (1 - max(0, f - 0.97) / 0.03 * 0.5)
        t = Vector(lever[min(j + 1, 45)]) - Vector(lever[max(j - 1, 0)])
        n = t.cross(Vector((1, 0, 0))).normalized()
        rows.append([Vector(c) + Vector((w * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 0, 0)) + n * 0.0048 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)])
    p.put("collar", loft(rows))
    p.put("collar", lathe([(0, -0.0250), (0.0052, -0.0250), (0.0060, -0.0235), (0.0036, -0.0215), (0.0036, 0.0215), (0.0060, 0.0235), (0.0052, 0.0250), (0, 0.0250)], 20), Matrix.Translation((0, 0.128, -0.0120)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    for s in (1, -1):
        p.put("collar", solid([(0.112, 0.012), (0.114, -0.014), (0.122, -0.021), (0.134, -0.021), (0.142, -0.014), (0.144, 0.012)][::-1], 0.0030, 0.0008, 2), Matrix.Translation((s * 0.0205, 0, 0)) @ SIDE)
    # ---- rowlock bracket: a block on the stock and two pairs of horns for the looms
    p.put("collar", solid([(0.438, 0.048), (0.434, 0.030), (0.438, -0.004), (0.450, -0.012), (0.490, -0.010), (0.502, 0.002), (0.504, 0.040), (0.498, 0.048)][::-1], 0.0470, 0.0030, 3), SIDE)
    for s in (1, -1):
        x = s * 0.0350
        c = ROOT
        horn = [(c.y - 0.031, c.z + 0.042), (c.y - 0.0245, c.z + 0.031), (c.y - 0.0190, c.z + 0.014), (c.y - 0.0165, c.z - 0.004), (c.y - 0.008, c.z - 0.0160), (c.y, c.z - 0.0185),
                (c.y + 0.008, c.z - 0.0160), (c.y + 0.0165, c.z - 0.004), (c.y + 0.0190, c.z + 0.014), (c.y + 0.0245, c.z + 0.031), (c.y + 0.031, c.z + 0.042)]
        pts = spline([(x, y, z) for y, z in horn], 54)
        rows = []
        for j, q in enumerate(pts):
            f = j / 53
            t = (Vector(pts[min(j + 1, 53)]) - Vector(pts[max(j - 1, 0)])).normalized()
            n = t.cross(Vector((1, 0, 0))).normalized()
            thin = 0.42 + 0.58 * math.sin(math.pi * f) ** 0.55
            rows.append([Vector(q) + Vector((0.0090 * (0.62 + 0.38 * thin) * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)), 0, 0)) + n * 0.0062 * thin * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)) for a in np.linspace(0, TAU, 18, endpoint=False)])
        p.put("collar", loft(rows))
        for end in (0, -1):
            p.put("collar", pebble(tuple(pts[end]), (0.0062, 0.0052, 0.0050), 3, 0.05, 3))
        p.put("collar", box((s * 0.0265, c.y, c.z - 0.0155), (0.0190, 0.0260, 0.0080), 0.0016, 2))
        for y in (0.4500, 0.4900):
            p.put("copper", rivet((s * 0.0232, y, 0.004), (s, 0, 0), 0.0040))
        # Tarred line over each loom and its horns, and butt of the loom inside the cradle.
        for off in (-0.0052, 0.0, 0.0052):
            ring = [(s * 0.0520 + off * s, c.y - 0.0012 + 0.0158 * math.cos(a), c.z + 0.0158 * math.sin(a)) for a in np.linspace(0, TAU, 34, endpoint=False)]
            p.put("dark", rope(ring, 0.0028, closed=True))
        for way in (1, -1):
            ring = []
            for a in np.linspace(0, TAU, 40, endpoint=False):
                ring.append((s * (0.0350 + 0.0150 * math.cos(a) * way), c.y + 0.0235 * math.cos(a), c.z + 0.0050 + 0.0270 * math.sin(a)))
            p.put("dark", rope(ring, 0.0024, closed=True))
        p.put("wood", lathe([(0, 0), (0.0100, 0.0005), (0.0118, 0.003), (0.0120, 0.018), (0, 0.0182)], 24), aim((s, 0, 0), (s * 0.0245, c.y, c.z)))
    # Tarred turns that tie the bracket to the stock.
    for k in range(5):
        y = 0.4080 + 0.0054 * k
        mid, half_w, half_h = stock_at(y)
        ring = [((half_w + 0.0028) * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), y + 0.0012 * math.sin(a), mid + (half_h + 0.0042) * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))) for a in np.linspace(0, TAU, 44, endpoint=False)]
        p.put("dark", rope(ring, 0.0027, closed=True))
    # ---- the two oars
    frames = limb_frames(bend)
    chips = noise(41, 11, 60, 330)
    streak = noise(42, 6, 30, 120)
    flakes = noise(43, 12, 120, 420)

    def field(s, u, side):
        """Where the paint still holds: worn at the rims and rubbed off in long flakes, not the
        same on the two oars."""
        base = s if s < 1.0 else s - 2.0
        s += 7.0 * side
        rim = 1.0 - abs(u) ** 4 * 1.15
        ends = min(1.0, (base - 0.118) / 0.022)
        return 0.40 * rim + 0.50 * ends - 0.50 + 0.55 * chips(s * 0.40, u * 0.06) + 0.30 * streak(s * 0.5, u * 0.05) + 0.42 * flakes(s * 0.55, u * 0.10)

    for s in (1, -1):
        mirror = None if s > 0 else Matrix.Diagonal((-1, 1, 1, 1))
        rows = []
        for j, frame in enumerate(frames):
            at = REACH * j / (len(frames) - 1)
            row = []
            for i in range(40):
                a = TAU * i / 40
                row.append(limb_point(frame, at, math.cos(a), 1 if math.sin(a) >= 0 else -1))
            rows.append(row)
        p.put("wood", loft(rows, 0.0030), mirror)
        p.put("oarpaint", paint(frames, lambda q, u, s=s: field(q, u, s), -0.96, 0.96, 0.105, REACH - 0.020, 0.00055), mirror)
        p.put("oarstripe", paint(frames, lambda q, u, s=s: field(q, u, s) * 0.85 + 0.03 - 3.0 * max(0.0, abs(u) - 0.16), -0.20, 0.20, 0.100, REACH - 0.020, 0.00100), mirror)
        # Copper round the end of the blade, tacked, with the hook of the string.
        band = []
        for j in range(10):
            q = REACH - 0.0190 + 0.0150 * j / 9
            k = q / REACH * (len(frames) - 1)
            i = int(k)
            lift = 0.0014 if 0 < j < 9 else -0.0010
            ring = []
            for n in range(44):
                a = TAU * n / 44
                u, face = math.cos(a), 1 if math.sin(a) >= 0 else -1
                c = limb_point(frames[i], q, u, face, lift).lerp(limb_point(frames[i + 1], q, u, face, lift), k - i)
                ring.append(c + frames[i][2] * u * max(0.0, lift))
            band.append(ring)
        p.put("copper", loft(band, 0.0030), mirror)
        for u in (-0.75, -0.35, 0.05, 0.45, 0.80):
            k = int((REACH - 0.0115) / REACH * (len(frames) - 1))
            for face in (1, -1):
                q = limb_point(frames[k], REACH - 0.0115, u, face, 0.0016)
                p.put("copper", rivet(q, (0, 0, face), 0.0022), mirror)
        c, way, back = frames[-3]
        edge = c + back * limb_size(REACH * 0.97)[0]
        hook = [edge - back * 0.006, edge + back * 0.004, edge + back * 0.011 + way * 0.001, edge + back * 0.0150 + way * 0.0070, edge + back * 0.0110 + way * 0.0130, edge + back * 0.0050 + way * 0.0125]
        p.put("copper", sweep(spline(hook, 22), lambda f: 0.0030 - 0.0010 * f, 9), mirror)
    # ---- string: laid line from hook to hook, on the nut when drawn
    right = string_ends(bend)
    left = Vector((-right.x, right.y, right.z))
    slack = Vector((0, string_ends(0.0).y - 0.018, 0.0530))
    mid = slack.lerp(Vector((0, NUT - 0.004, 0.0530)), draw)
    path = [left.lerp(mid, i / 20) for i in range(20)] + [mid.lerp(right, i / 20) for i in range(21)]
    total = sum((b - a).length for a, b in zip(path, path[1:]))
    p.put("cord", rope(path, 0.0036, pitch=total / 34))
    middle = path[18:23]
    p.put("dark", sweep(middle, 0.0037, 10, up=[(0, 0, 1)] * 5))
    for end, other in ((left, path[2]), (right, path[-3])):
        d = (other - end).normalized()
        for k in range(3):
            p.put("cord", torus((0, 0, 0), 0.0032, 0.0016, "Y", 14, 6), aim(d, end + d * (0.005 + 0.0030 * k)))
        p.put("cord", torus((0, 0, 0), 0.0046, 0.0018, "Z", 18, 6), Matrix.Translation(end))
    # ---- reel of line under the fore-end
    c = Vector((0, 0.3420, -0.0420))
    at = Matrix.Translation(c)
    for s in (1, -1):
        flange = [(0, 0.0), (0.0270, 0.0), (0.0285, 0.0015), (0.0285, 0.0075), (0.0270, 0.0090), (0.0120, 0.0095), (0.0100, 0.0120), (0, 0.0120)]
        p.put("wood", lathe(flange, 40, 0.0008, wobble=0.0005), at @ aim((0, s, 0), (0, s * 0.0215, 0)))
        arm = [(c.y + s * 0.0335, c.z - 0.009), (c.y + s * 0.0350, c.z + 0.002), (c.y + s * 0.0400, c.z + 0.020), (c.y + s * 0.0380, c.z + 0.036), (c.y + s * 0.0300, c.z + 0.044)]
        pts = spline([(0, y, z) for y, z in arm], 20)
        p.put("collar", sweep(pts, 1.0, section=[(a * 0.0085, b * 0.0028) for a, b in ((-1, -0.6), (-0.85, -1), (0.85, -1), (1, -0.6), (1, 0.6), (0.85, 1), (-0.85, 1), (-1, 0.6))], up=[(0, 1, 0.3)] * 20))
        p.put("collar", box((0, c.y + s * 0.0340, -0.0060), (0.0240, 0.0260, 0.0050), 0.0012, 2))
        for x in (-0.0080, 0.0080):
            p.put("copper", rivet((x, c.y + s * 0.0390, -0.0085), (0, 0, -1), 0.0030))
        p.put("copper", rivet((0, c.y + s * 0.0370, c.z), (0, s, 0), 0.0050))
    core = Piece(land, 5)
    pts, _ = helix(-0.0195, 0.0195, 0.0150, 7, 22)
    core.put("cord", rope(pts, 0.0028))
    pts, _ = helix(-0.0180, 0.0180, 0.0192, 6.5, 22)
    core.put("cord", rope(pts, 0.0028))
    core.put("wood", lathe([(0, -0.024), (0.0130, -0.024), (0.0130, 0.024), (0, 0.024)], 20))
    p.take(core, at)
    # The line comes off the reel and through an eye on the flank; the bolt carries on from there.
    p.put("collar", eyelet(EYE - Vector((0.0030, 0, 0)), (1, 0, 0), (0, 0.4, 1)))
    ring = EYE + Vector((0.0082, 0, 0))
    feed = [c + Vector((0.0215, 0.006, 0.0)), c + Vector((0.0265, 0.018, 0.022)), ring + Vector((0.002, -0.010, -0.012)), ring, ring + Vector((0.001, 0.006, 0.010))]
    p.put("cord", rope(spline(feed, 26), 0.0024))
    limpets(p, (0.0205, 0.300, 0.024), (1, 0, 0), 9, 0.010, 1)
    limpets(p, (-0.0205, 0.372, 0.022), (-1, 0, 0), 8, 0.010, 2)
    limpets(p, (-0.0205, 0.282, 0.012), (-1, 0, 0), 4, 0.007, 3)
    return p


def line_bolt(p):
    """Bolt of the line-caster, nock at the origin: barbed iron, a float that shows at night, and
    the line tied to its ring, leading back to the eye on the stock."""
    p.put("ash", lathe([(0, 0), (0.0052, 0.0006), (0.0052, 0.342), (0, 0.343)], 14, 0.0004))
    p.put("dark", whipping(0.004, 0.018, 0.0052, 0.0010))
    ring = Vector((0.0095, 0.2700, 0.0))
    p.put("collar", torus((0, 0.2700, 0), 0.0062, 0.0014, "Y", 20, 7))
    p.put("collar", torus(ring, 0.0045, 0.0013, "Z", 18, 6))
    for y in (0.258, 0.264, 0.276):
        p.put("cord", torus((0, y, 0), 0.0064, 0.0016, "Y", 20, 6))
    # In the frame of the bolt the eye of the stock is here (CrossbowVisual.REST).
    eye = EYE + Vector((0.0092, 0.006, 0.010)) - Vector((0.0, 0.138, 0.054))
    run = spline([ring + Vector((0.004, 0, 0)), ring + Vector((0.011, 0.004, -0.007)), eye + Vector((0.004, 0.006, 0.010)), eye], 18)
    p.put("cord", rope(run, 0.0022))
    p.put("cord", pebble(ring + Vector((0.005, 0, 0)), (0.0040, 0.0048, 0.0040), 5, 0.12, 3))
    p.put("moonfloat", lathe([(0, 0.352), (0.0120, 0.3520), (0.0142, 0.3550), (0.0146, 0.3680), (0.0142, 0.3810), (0.0120, 0.3840), (0, 0.384)], 30, 0.0010, wobble=0.0003))
    for y in (0.3555, 0.3805):
        p.put("copper", ring_band(y, 0.0026, 0.0140, 0.0010, 30))
    p.put("iron", lathe([(0, 0.340), (0.0052, 0.340), (0.0052, 0.404), (0.0066, 0.407), (0.0066, 0.414), (0, 0.415)], 14))
    p.put("cord", whipping(0.386, 0.402, 0.0052, 0.0014))
    for spin in (0.0, math.pi / 2):
        for s in (1, -1):
            barb = [(0.0, 0.478), (s * 0.0075, 0.448), (s * 0.0265, 0.4000), (s * 0.0140, 0.4110), (s * 0.0040, 0.4260), (0.0, 0.4280)]
            p.put("iron", solid(barb if s < 0 else barb[::-1], 0.0044, 0.0014, 2), Matrix.Rotation(spin, 4, "Y"))
    p.put("steel", lathe([(0.0062, 0.446), (0.0048, 0.456), (0, 0.486)], 4, 0.0, facets=4))
    return p


# ---------------------------------------------------------------- Scrivenhold
def leg(p, s):
    """What the two halves share: grip, collar, three-edged point, shoulder and half a hinge.
    `s` is 1 when the outer flank (away from the other leg) is on +X."""
    # Point: a flat back, two hollow faces and a ridge.
    rows, uvs, ground = [], [], []
    marks = {int(f * 90): d for f, d in ((0.30, 0.0024), (0.44, 0.0016), (0.63, 0.0012))}
    run = 0.0
    for j in range(91):
        f = j / 90
        y = 0.068 + 0.262 * f
        w = 0.0200 * (1 - f) ** 0.92 + 0.0004
        t = 0.0134 * (1 - f) ** 0.86 + 0.0005
        base = 1 - max(0.0, 1 - f / 0.10)
        row, g_row = [], []
        bite = marks.get(j, 0.0) + 0.5 * marks.get(j - 1, 0.0) + 0.5 * marks.get(j + 1, 0.0)
        for k, (u, v) in enumerate(((-1.0, -0.30), (-0.97, -0.34), (-0.5, -0.38), (0.0, -0.40), (0.5, -0.38), (0.97, -0.34), (1.0, -0.30),
                                    (0.96, -0.22), (0.70, 0.02), (0.42, 0.30), (0.16, 0.62), (0.05, 0.76), (0.0, 0.78), (-0.05, 0.76), (-0.16, 0.62), (-0.42, 0.30), (-0.70, 0.02), (-0.96, -0.22))):
            hollow = -0.05 * math.sin(math.pi * min(1, abs(u))) * base if v > -0.2 else 0.0
            x = w * u
            if u * s > 0.9:
                x -= s * bite
            row.append((x, y, t * (v + hollow)))
            g_row.append(1.0 if abs(u) > 0.93 or (abs(u) < 0.06 and v > 0 and f > 0.08) else 0.0)
        rows.append(row)
        run = y
        uvs.append([(run, 0.003 * k) for k in range(19)])
        ground.append(g_row)
    n = 18
    tip = [(0.0, 0.3315, 0.0)] * n
    p.put("slatesteel", grid([[(0, 0.068, 0)] * n] + rows + [tip], [uvs[0]] + uvs + [uvs[-1]], ring=True, ground=[[0.0] * n] + ground + [[1.0] * n]))
    # Block at the root of the point: cut facets that die into the ridge.
    p.put("slatesteel", lathe([(0, 0.060), (0.0205, 0.060), (0.0202, 0.080), (0.0182, 0.092), (0.0060, 0.1130), (0, 0.1135)], 4, 0.0008, squash=0.60, facets=4), Matrix.Identity(4))
    # Eight-sided collar.
    p.put("collar", box((0, 0.0620, 0), (0.0540, 0.0180, 0.0360), 0.0050, 1))
    p.put("collar", box((0, 0.0510, 0), (0.0440, 0.0060, 0.0300), 0.0020, 2))
    # Grip: one hide, stretched wet and wound, thickest under the middle fingers.
    swell = line((-0.066, 0.0118), (-0.050, 0.0136), (-0.036, 0.0172), (-0.016, 0.0192), (0.010, 0.0196), (0.035, 0.0176), (0.050, 0.0160))
    crease = noise(51, 8, 60, 260)
    rows, uvs = [], []
    for y in np.linspace(-0.0660, 0.0500, 74):
        row = []
        for i in range(44):
            a = TAU * i / 44
            lap = ((y / 0.0230 + a / TAU) % 1.0)
            fold = 0.0007 * lap**4 + 0.0004 * crease(y, a * 0.018)
            row.append(((swell(y) + fold) * math.cos(a) * 1.02, y, (swell(y) + fold) * math.sin(a) * 0.92))
        rows.append(row)
        uvs.append([(0.0027 * i, y) for i in range(45)])
    p.put("nightleather", loft(rows, 0.0027))
    seam = [(0.0, y, -(swell(y) * 0.92 + 0.0006)) for y in np.linspace(-0.060, 0.046, 30)]
    p.put("dark", sweep(seam, 0.0011, 7))
    # Shoulder: the tapering brass of the leg, with the marks of a scale.
    inner = -s
    outline = [(s * 0.0150, -0.0480), (s * 0.0190, -0.0560), (s * 0.0200, -0.0640), (s * 0.0150, -0.0960), (s * 0.0135, -0.1060), (inner * 0.0095, -0.1060), (inner * 0.0125, -0.0900), (inner * 0.0165, -0.0620), (inner * 0.0100, -0.0520), (0.0, -0.0450)]
    if s > 0:
        outline = outline[::-1]
    p.put("collar", solid(outline, 0.0270, 0.0030, 3))
    for k in range(6):
        long = 0.0130 if k % 5 == 0 else 0.0085
        for face in (1, -1):
            p.put("pitch", box((s * (0.0160 - 0.0009 * k) - s * long / 2, -0.0600 - 0.0046 * k, face * 0.0135), (long, 0.0009, 0.0004), 0.0001, 1))
    # Half of the hinge: two half discs, one longer than the other, so that the halves lock.
    c = Vector((inner * 0.0100, -0.1190, 0))
    for face, step in ((1, 0.0), (-1, 0.0050)):
        d = step * (1 if s > 0 else 1)
        arc = []
        for a in np.linspace(-math.pi / 2, math.pi / 2, 40):
            arc.append((c.x + s * 0.0350 * math.cos(a), c.y + 0.0350 * math.sin(a)))
        cut = [(c.x - s * d, c.y + 0.0350), (c.x - s * d, c.y + 0.0078)]
        hole = [(c.x + s * 0.0078 * math.cos(a), c.y + 0.0078 * math.sin(a)) for a in np.linspace(math.pi / 2, -math.pi / 2, 14)]
        low = [(c.x - s * d, c.y - 0.0078), (c.x - s * d, c.y - 0.0350)]
        # A nick on the parting line, where the pin was forced out.
        low.insert(1, (c.x + s * 0.0016, c.y - 0.0170))
        low.insert(1, (c.x - s * d, c.y - 0.0145))
        low.insert(3, (c.x - s * d, c.y - 0.0195))
        shape = arc + (cut if d else []) + hole + (low if d else low[1:4])
        if s < 0:
            shape = shape[::-1]
        p.put("collar", solid(shape, 0.0152, 0.0012, 2), Matrix.Translation((0, 0, face * 0.0078)))
        for q in (0.0315, 0.0135):
            path = [(c.x + s * q * math.cos(a), c.y + q * math.sin(a), face * 0.0154) for a in np.linspace(-1.42, 1.42, 40)]
            p.put("pitch" if q > 0.02 else "collar", sweep(path, 0.0005 if q > 0.02 else 0.0014, 6))


def dividers(land, half):
    """One leg of a map-maker's great dividers, parted at the hinge. `half` "arc" keeps the slotted
    quadrant, which guards the knuckles; "screw" keeps the thumbscrew that once held it."""
    p = Piece(land, 104)
    leg(p, 1)
    if half == "arc":
        curve = spline([(0.0160, -0.0960, 0), (0.0340, -0.0830, 0), (0.0500, -0.0500, 0), (0.0560, -0.0050, 0), (0.0500, 0.0340, 0), (0.0345, 0.0610, 0)], 96)
        pts = [Vector(q) for q in curve]
        sides = [(pts[min(i + 1, 95)] - pts[max(i - 1, 0)]).normalized().cross(Vector((0, 0, 1))) for i in range(96)]
        
        def bar(i0, i1, off, half_w, thick=0.0036):
            path = [pts[i] + sides[i] * off for i in range(i0, i1)]
            sec = [(a * half_w, b * thick) for a, b in ((-1, -0.7), (-0.8, -1), (0.8, -1), (1, -0.7), (1, 0.7), (0.8, 1), (-0.8, 1), (-1, 0.7))]
            p.put("collar", sweep(path, 1.0, section=sec, up=[(0, 0, 1)] * len(path)))
        bar(2, 94, 0.0047, 0.0019)
        bar(2, 94, -0.0047, 0.0019)
        for i0, i1 in ((0, 13), (45, 51), (84, 96)):
            bar(i0, i1, 0.0, 0.0056, 0.0031)
        p.put("collar", lathe([(0, -0.0044), (0.0082, -0.0044), (0.0088, -0.0036), (0.0088, 0.0036), (0.0082, 0.0044), (0, 0.0044)], 28), Matrix.Translation(pts[-1]) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        for face in (1, -1):
            p.put("brass", rivet(pts[-1] + Vector((0, 0, face * 0.0044)), (0, 0, face), 0.0040))
        for i in range(16, 82, 3):
            for off in (0.0047, -0.0047):
                q = pts[i] + sides[i] * off
                p.put("pitch", box(q + Vector((0, 0, 0.0036)), (0.0022, 0.0006, 0.0003), 0.0001, 1))
    else:
        at = aim((1, 0, 0), (0.0145, -0.0760, 0))
        p.put("collar", lathe([(0, -0.003), (0.0105, -0.003), (0.0112, 0.0), (0.0112, 0.0062), (0.0098, 0.0080), (0, 0.0080)], 32), at)
        p.put("collar", lathe([(0, 0.006), (0.0050, 0.006), (0.0050, 0.026), (0, 0.026)], 20), at)
        for k in range(6):
            p.put("collar", torus((0, 0.0100 + 0.0024 * k, 0), 0.0052, 0.0009, "Y", 24, 6), at)
        head = [(0, 0.0245), (0.0110, 0.0245), (0.0122, 0.0258), (0.0122, 0.0375), (0.0110, 0.0390), (0.0060, 0.0402), (0, 0.0405)]
        p.put("collar", lathe(head, 48, 0.0004), at)
        for k in range(24):
            a = TAU * k / 24
            p.put("collar", box((0.0122, 0.0316, 0), (0.0016, 0.0112, 0.0017), 0.0004, 1), at @ Matrix.Rotation(a, 4, "Y"))
    return p.turned(EDGE_UP)


@weapon("twin")
def parted_dividers(land):
    return dividers(land, "arc")


