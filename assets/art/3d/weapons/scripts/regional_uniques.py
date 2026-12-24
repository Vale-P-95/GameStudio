"""The two one-off weapons of plates 80 and 81: the wrecker's pick-pole and the warden's spear.

Same frame and kit as build_regional_weapons.py; each exists in one land only (ONLY)."""

import math

import numpy as np

import bpy  # noqa: F401  (first: it brings mathutils)
from mathutils import Matrix, Vector
from regional_kit import (
    EDGE_UP,
    TAU,
    Piece,
    chain,
    collar,
    crystal,
    gnarl,
    haft,
    hem,
    jagged_collar,
    line,
    loose_ends,
    plate_lash,
    rag,
    ribbon,
    weapon,
    x_lash,
)
from regional_ranged import scallop
from weapon_kit import (
    aim,
    blade,
    box,
    grid,
    helix,
    lathe,
    pebble,
    ring_band,
    rivet,
    rope,
    solid,
    spline,
    sweep,
    tassel,
    torus,
    whipping,
    wrap,
)

ONLY = {"wrecker_pick": "floe", "warden_spear": "stillmere"}


def around(r, y, a, lift=0.0):
    return Vector(((r + lift) * math.cos(a), y, (r + lift) * math.sin(a)))


# ---------------------------------------------------------------- plate 80
def barnacles(p, r, y, angle, count, seed):
    """Cluster of little cones with an open mouth, grown on the wood."""
    rng = np.random.default_rng(seed)
    for k in range(count):
        a, q = angle + rng.uniform(-0.55, 0.55), y + rng.uniform(-0.020, 0.020)
        s = rng.uniform(0.0050, 0.0095)
        d = around(1.0, 0, a) + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.3, 0.3), 0))
        prof = [(s * 1.05, -s * 0.4), (s, 0), (s * 0.86, s * 0.45), (s * 0.56, s * 0.95), (s * 0.44, s * 1.0), (s * 0.34, s * 0.86), (0, s * 0.55)]
        cone = lathe(prof, 18, 0.0, wobble=s * 0.05)
        cone.verts = [(x * (1 + 0.10 * math.cos(6 * math.atan2(z, x))), h, z * (1 + 0.10 * math.cos(6 * math.atan2(z, x)))) for x, h, z in cone.verts]
        m = aim(d, around(r(q) - 0.0008, q, a))
        p.put("barnacle", cone, m)
        for s_ in (1, -1):
            p.put("oldbone", crystal(s * 0.62, s * 0.17, 5, k), m @ Matrix.Translation((s_ * s * 0.12, s * 0.45, 0)))


def coral(p, m, size, seed):
    """Small branching coral."""
    rng = np.random.default_rng(seed)

    def grow(at, way, length, thick, depth):
        end = at + way * length
        p.put("coral", sweep(spline([at, (at + end) / 2 + Vector(rng.uniform(-0.08, 0.08, 3)) * length, end], 7), lambda f: thick * (1 - 0.25 * f), 7), m)
        p.put("coral", pebble(tuple(m @ end), (thick * 0.95,) * 3, 3, 0.1, 1))
        if depth:
            for s in (1, -1):
                turn = Matrix.Rotation(s * rng.uniform(0.45, 0.80), 4, "Z") @ Matrix.Rotation(rng.uniform(-0.4, 0.4), 4, "X")
                grow(end, (turn @ way).normalized(), length * 0.72, thick * 0.78, depth - 1)

    grow(Vector((0, 0, 0)), Vector((0, 1, 0)), size * 0.36, size * 0.055, 3)


@weapon("pole")
def wrecker_pick(land):
    """Driftwood pole of a wreck salvager: ship's pick, chain, teal sail and coral ties."""
    p = Piece(land, 80)
    r = line((-0.66, 0.0330), (-0.60, 0.0330), (-0.54, 0.0240), (-0.30, 0.0225), (0.0, 0.0225), (0.5, 0.0235), (0.90, 0.0245), (1.10, 0.0225))
    haft(p, r, -0.655, 1.085, 80, pale=True, knots=9, wobble=0.0013)
    # Flakes of old paint left in the grain.
    for k in range(26):
        a, y = k * 2.4, -0.46 + 1.48 * ((k * 0.618) % 1.0)
        n, long = 5, 0.022 + 0.030 * ((k * 0.37) % 1)
        rows = [[around(r(q), q, a + s * 0.16 * math.sin(math.pi * (0.08 + 0.84 * f)) * (1 + 0.4 * math.sin(9 * f + k)), 0.0007) for s in (-1, 0, 1)]
                for f in np.linspace(0, 1, n * 2) for q in (y + long * f,)]
        p.put("tealrag", grid(rows, [[(0.004 * s, long * j / 9) for s in (-1, 0, 1)] for j in range(len(rows))]))
    # Grip: stitched hide sleeve between two rope rings.
    p.put("leather", wrap(-0.125, 0.125, r, 7, 0.0026, 1.25))
    p.put("dark", x_lash(lambda y: r(y) + 0.0026, -0.075, 0.075, 0.0013, 1, 1.0))
    for y in (-0.130, 0.130):
        p.put("rope", rope([around(r(y), y, a, 0.0030) for a in np.linspace(0, TAU, 30, endpoint=False)], 0.0032, closed=True))
    # Teal sailcloth, torn at the lower hem.
    p.put("sailteal", wrap(0.215, 0.480, r, 4.5, 0.0030, 1.45))
    p.put("cord", x_lash(lambda y: r(y) + 0.0030, 0.235, 0.300, 0.0010, 1, 0.8))
    rag(p, (0, 0.250, r(0.25) + 0.004), 0.150, 0.034, 3, (0, 0, 1), "sailteal")
    rag(p, (r(0.25) + 0.003, 0.240, 0), 0.105, 0.030, 2, (1, 0, 0), "sailteal")
    # Coral-red ties with a loose tail.
    for y, tail in ((0.490, 0.120), (0.565, 0.0)):
        for k in range(2):
            p.put("coralcloth", torus((0, y + 0.0095 * k, 0), r(y) + 0.0030, 0.0046, "Y", 30, 8))
        p.put("coralcloth", pebble((0, y, r(y) + 0.0085), (0.0105, 0.0090, 0.0080), 5, 0.14, 3))
        if tail:
            rag(p, (0, y - 0.004, r(y) + 0.008), tail, 0.020, 4, (0, 0, 1), "coralcloth")
    # Rope and teal twine, twice; a chain sags between the two on both flanks.
    for y in (0.610, 0.790):
        p.put("hemp", whipping(y, y + 0.044, r, 0.0046))
        for way in (1, -1):
            pts, _ = helix(y - 0.006, y + 0.050, lambda q: r(q) + 0.0100, 1.0 * way, 34)
            p.put("sailteal" if way > 0 else "hemp", rope(pts, 0.0032))
    for s in (1, -1):
        hang = [(s * 0.030, 0.800, 0.0), (s * 0.075, 0.760, 0.010), (s * 0.098, 0.680, 0.012), (s * 0.085, 0.600, 0.010), (s * 0.060, 0.575, 0.006), (s * 0.032, 0.620, 0.0)]
        p.put("castiron", chain(hang, 0.0092, 0.0027, 1.45))
    # Long rope end with a stopper knot and a shell.
    tail = spline([(-0.026, 0.612, 0.010), (-0.052, 0.560, 0.016), (-0.060, 0.470, 0.018), (-0.055, 0.380, 0.020), (-0.050, 0.335, 0.020)], 40)
    p.put("hemp", rope(tail, 0.0050))
    p.put("hemp", gnarl((-0.050, 0.328, 0.020), (0.0135, 0.0150, 0.0125), 7, 4, 0.4, 3))
    for k in range(9):
        a = k * 2.4
        p.put("hemp", sweep(spline([(-0.050, 0.322, 0.020), (-0.050 + 0.006 * math.cos(a), 0.298, 0.020 + 0.006 * math.sin(a)), (-0.050 + 0.014 * math.cos(a), 0.272, 0.020 + 0.012 * math.sin(a))], 8), 0.0011, 5))
    p.put("shell", scallop(0.020), Matrix.Translation((-0.058, 0.300, 0.034)) @ Matrix.Rotation(math.pi, 4, "Z"))
    coral(p, Matrix.Translation((-0.036, 0.318, 0.030)) @ Matrix.Rotation(-2.4, 4, "Z"), 0.034, 3)
    # Iron collars, with barnacles beside them.
    for y in (-0.490, 0.880):
        p.put("castiron", collar(y, 0.0165, r, 0.0046, 6))
    barnacles(p, r, 0.930, 0.3, 7, 1)
    barnacles(p, r, 0.845, 3.0, 5, 2)
    barnacles(p, r, -0.600, 0.9, 12, 3)
    barnacles(p, r, -0.615, 3.6, 9, 4)
    # Ship's pick: two unequal flukes from one eye, a square point above, tied down with rope.
    y = 1.075
    for s, reach, drop in ((1, 0.205, 0.120), (-1, 0.170, 0.165)):
        back = [(s * 0.016, y + 0.036), (s * reach * 0.42, y + 0.028), (s * reach * 0.78, y - drop * 0.26), (s * reach, y - drop)]
        belly = [(s * 0.016, y - 0.040), (s * reach * 0.38, y - 0.028), (s * reach * 0.68, y - drop * 0.48), (s * reach, y - drop)]
        p.put("castiron", blade(back, belly, 0.0210, 0.34, None, 90, double=True, taper=0.42, nicks=6, seed=7 + s))
    p.put("castiron", box((0, y, 0), (0.062, 0.088, 0.046), 0.008, 3))
    p.put("castiron", lathe([(0.0200, y + 0.036), (0.0150, y + 0.052), (0.0125, y + 0.070), (0.0165, y + 0.074), (0.0165, y + 0.080), (0, y + 0.081)], 20))
    p.put("steel", lathe([(0, y + 0.078), (0.0120, y + 0.079), (0.0215, y + 0.094), (0, y + 0.178)], 4, 0.0010, facets=4))
    p.put("hemp", plate_lash((0, y, 0), 0.047, 0.0250, 0.0046, 2, (50, -50), True))
    loose_ends(p, (0.022, y - 0.046, 0.026), 0.055, "hemp", 0.0026, 2)
    return p.turned(EDGE_UP)


# ---------------------------------------------------------------- plate 81
def lamella(p, r, y, half, long, out, seed):
    """Curved plate hung on the haft, pointed below, with a gilt lower edge and two studs."""
    n, m = 17, 9
    for face in (1, -1):
        def spot(u, v, lift):
            a = face * (math.pi / 2) + u * half
            chevron = 0.30 * (1 - abs(u)) + 0.05 * math.sin(3 * u + seed)
            q = y - v * long * (0.72 + chevron)
            flare = out * (0.25 + 0.75 * v)
            return around(r(y) + flare + lift + 0.0022 * (1 - abs(u)), q, a)

        rows = [[spot(u, v, 0.0032) for u in np.linspace(-1, 1, n)] for v in np.linspace(0, 1, m)]
        low = [[spot(u, v, 0.0) for u in np.linspace(-1, 1, n)] for v in np.linspace(0, 1, m)]
        uvs = [[(u * half * r(y) * 1.3, v * long) for u in np.linspace(-1, 1, n)] for v in np.linspace(0, 1, m)]
        p.put("wardscale", grid(rows, uvs))
        p.put("wardscale", grid(low[::-1], uvs[::-1]))
        p.put("wardscale", hem(rows, low, 0.003))
        rim = [spot(u, 0.965, 0.0020) for u in np.linspace(-1, 1, 33)]
        ups = [around(1.0, 0, face * math.pi / 2 + u * half) for u in np.linspace(-1, 1, 33)]
        p.put("gold", sweep(rim, 1.0, section=[(s * 0.0032, h * 0.0026) for s, h in ((-1, -0.7), (-0.8, 0.7), (0, 1), (0.8, 0.7), (1, -0.7))], up=ups))
        for u in (-0.55, 0.55):
            q = spot(u, 0.62, 0.0030)
            p.put("gold", rivet(q, around(1.0, 0, face * math.pi / 2 + u * half), 0.0034))


def vertebra(p, r, y, size, spin, seed):
    """One bone of the spine: waisted body, chipped rims and six blunt processes, none alike."""
    core = r(y) + 0.0012
    tilt = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(0.10 * math.sin(seed * 2.3), 4, "X") @ Matrix.Rotation(0.09 * math.cos(seed * 1.7), 4, "Z")
    prof = [(core - 0.003, -size * 0.50), (core + 0.0030, -size * 0.47), (core + 0.0062, -size * 0.36), (core + 0.0050, -size * 0.22), (core + 0.0012, -size * 0.02),
            (core + 0.0034, size * 0.20), (core + 0.0056, size * 0.34), (core + 0.0030, size * 0.47), (core - 0.003, size * 0.50)]
    body = lathe(prof, 40, 0.0006)
    body.verts = [(x * (1 + 0.050 * math.sin(3 * math.atan2(z, x) + seed) + 0.030 * math.sin(7 * math.atan2(z, x) + 40 * h)), h + 0.0014 * math.sin(4 * math.atan2(z, x) + seed),
                   z * (1 + 0.050 * math.sin(3 * math.atan2(z, x) + seed) + 0.030 * math.sin(7 * math.atan2(z, x) + 40 * h))) for x, h, z in body.verts]
    p.put("wardbone", body, tilt)
    for k in range(6):
        a = TAU * k / 6 + spin + 0.16 * math.sin(k * 3 + seed)
        reach = (0.0230 if k % 3 == 0 else 0.0135) * (1 + 0.16 * math.sin(k * 7 + seed * 3))
        d = around(1.0, 0.42 + 0.20 * math.sin(k + seed), a)
        w = 0.0062 + 0.0012 * math.sin(k * 5 + seed)
        knob = [(w * 1.60, -0.005), (w * 1.18, reach * 0.18), (w * 0.80, reach * 0.52), (w * 1.02, reach * 0.78), (w * 0.92, reach * 0.95), (w * 0.45, reach * 1.04), (0, reach * 1.05)]
        p.put("wardbone", lathe(knob, 16, 0.0004, squash=0.78, wobble=0.0008), tilt @ aim(d, around(core, 0, a)))


def plume(p, at, way, length, width, seed, face=(0, 0, 1)):
    """Long feather: quill, two vanes of barbs, dark with a gilt tip."""
    at, way, up = Vector(at), Vector(way).normalized(), Vector(face)
    side = way.cross(up).normalized()
    up = side.cross(way)
    rng = np.random.default_rng(seed)
    spine = lambda f: at + way * length * f + up * length * 0.10 * f * f  # noqa: E731
    p.put("oldbone", sweep([spine(f) for f in np.linspace(0, 0.97, 18)], lambda f: 0.0016 * (1.08 - f), 6))
    for s in (1, -1):
        for k in range(58):
            f = 0.10 + 0.88 * k / 58
            if rng.random() < 0.04:
                continue
            wide = width * min(1.0, (f - 0.06) * 4.5) ** 0.7 * (1 - max(0.0, f - 0.62) / 0.40) ** 0.75
            q = spine(f)
            lean = side * s * 0.82 + way * 0.60
            path = [q, q + lean * wide * 0.5 + up * 0.0020, q + lean * wide + way * wide * 0.25]
            tint = "gilttip" if f > 0.80 + 0.05 * math.sin(k * 2.0) else ("greenfeather" if (k // 7) % 3 == 1 else "darkfeather")
            p.put(tint, ribbon(path, length * 0.027, seed * 100 + k, 0.10, 0.0005, up, 5))


def horn(p):
    """Carved horn tied to the flank, curving up along the haft."""
    path = spline([(0.012, 0.395, 0), (0.060, 0.375, 0), (0.115, 0.385, 0), (0.160, 0.435, 0), (0.182, 0.505, 0), (0.186, 0.560, 0)], 90)
    pts = [Vector(q) for q in path]
    radius = lambda t: 0.0265 * (1 - t) ** 0.62 * (1 + 0.012 * math.sin(t * 95)) + 0.0012  # noqa: E731

    def skin(t, a, lift=0.0):
        k = min(max(t, 0.0), 1.0) * 89
        i = min(int(k), 88)
        c = pts[i].lerp(pts[i + 1], k - i)
        w = (pts[min(i + 2, 89)] - pts[max(i - 1, 0)]).normalized()
        n = Vector((-w.y, w.x, 0))
        return c + (n * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * (radius(t) + lift)

    seg = 32
    rows = [[skin(t, a) for a in np.linspace(0, TAU, seg, endpoint=False)] for t in np.linspace(0, 1, 100)]
    uvs = [[(0.026 * TAU * i / seg, 0.27 * t) for i in range(seg + 1)] for t in np.linspace(0, 1, 100)]
    p.put("bone", grid(rows[::-1], uvs[::-1], ring=True))
    ink = lambda line_: p.put("barkcord", sweep(line_, 0.00095, 5))  # noqa: E731
    for t in (0.16, 0.30, 0.44, 0.57, 0.69, 0.79):
        for d in (0.0, 0.014):
            p.put("barkcord", sweep([skin(t + d, a) for a in np.linspace(0, TAU, 36, endpoint=False)], 0.00095, 5, closed=True))
    # Key pattern between the rings.
    key = [(0.0, 0.1), (0.0, 0.9), (0.55, 0.9), (0.55, 0.35), (0.28, 0.35), (0.28, 0.62)]
    for t0, t1, count in ((0.185, 0.292, 7), (0.325, 0.432, 7), (0.465, 0.562, 6), (0.594, 0.682, 5)):
        for k in range(count):
            line_ = []
            for (u0, v0), (u1, v1) in zip(key, key[1:]):
                for f in np.linspace(0, 1, 6)[:-1]:
                    u, v = u0 + (u1 - u0) * f, v0 + (v1 - v0) * f
                    line_.append(skin(t0 + (t1 - t0) * v, TAU * (k + 0.2 + 0.8 * u) / count))
            ink(line_)


@weapon("pole")
def warden_spear(land):
    """Spear of the last wardens: red wood under dark plates, a spine, a carved horn."""
    p = Piece(land, 81)
    r = line((-0.60, 0.0225), (0.0, 0.0225), (0.60, 0.0225), (1.04, 0.0205))
    p.slot = {**p.slot, "wood": "redwood"}
    haft(p, r, -0.60, 1.04, 81, knots=6, wobble=0.0012)
    # Foot: a cut block of dark stone in a gilt ring.
    p.put("wardstone", lathe([(0, -0.735), (0.026, -0.733), (0.046, -0.695), (0.049, -0.630), (0.036, -0.592), (0.022, -0.590)], 7, 0.0022, facets=7, wobble=0.0016))
    p.put("gold", collar(-0.572, 0.0125, r, 0.0062, 0))
    p.put("hemp", whipping(-0.556, -0.520, r, 0.0036))
    # Bindings of the haft and the grip: dark hide crossed by copper-red cord.
    for y0, y1 in ((-0.460, -0.330), (-0.115, 0.125)):
        p.put("greenhide", wrap(y0, y1, r, 6 if y1 > 0 else 4, 0.0024, 1.25))
        p.put("redcord", x_lash(lambda y: r(y) + 0.0024, y0 + 0.012, y1 - 0.012, 0.0021, 1, 1.5 if y1 > 0 else 1.0))
    # Charm at the foot: plates and a bead.
    p.put("hemp", rope(spline([(0.024, -0.535, 0.006), (0.044, -0.560, 0.010), (0.050, -0.600, 0.012)], 14), 0.0028))
    p.put("copper", pebble((0.050, -0.606, 0.012), (0.0085, 0.0080, 0.0085), 3, 0.03, 3))
    for k, (x, tilt) in enumerate(((0.038, 16), (0.056, -8), (0.068, -26))):
        chip = solid([(-0.009, 0), (0.009, 0), (0.011, -0.046), (0, -0.056), (-0.011, -0.044)][::-1], 0.0042, 0.0010)
        p.put("redwood" if k == 2 else "wardscale", chip, Matrix.Translation((x, -0.614, 0.012 + 0.004 * k)) @ Matrix.Rotation(math.radians(-tilt), 4, "Z"))
        p.put("gold", rivet((x, -0.626, 0.0145 + 0.004 * k), (0, 0, 1), 0.0024))
    # Resin poured over a split, still dripping.
    p.put("resin", gnarl((0, 0.298, 0), (0.0262, 0.046, 0.0262), 9, 8, 0.12, 4))
    for k in range(9):
        a = k * 2.4
        low = 0.262 - 0.085 * ((k * 0.618) % 1)
        flow = [around(r(q), q, a + 0.10 * math.sin(q * 60 + k), 0.0010) for q in np.linspace(0.300, low, 18)]
        p.put("resin", sweep(flow, lambda f: (0.0078 * (1 - f) ** 1.4 + 0.0024) * min(1.0, 0.25 + 5 * f), 10))
        p.put("resin", pebble(flow[-1], (0.0036, 0.0066, 0.0036), k, 0.03, 3))
    p.put("hemp", whipping(0.330, 0.366, r, 0.0040))
    # Plates, lowest first.
    for k in range(5):
        lamella(p, r, 0.445 + 0.046 * k, 1.42, 0.074, 0.0140 - 0.0008 * k, k)
    p.put("gold", collar(0.640, 0.0080, r, 0.0070, 0))
    horn(p)
    for way in (1, -1):
        ring = [Vector((0.030 + 0.030 * math.cos(a) + 0.004 * way, 0.388 + way * 0.010 * math.sin(a) + 0.006 * way, 0.034 * math.sin(a))) for a in np.linspace(0, TAU, 40, endpoint=False)]
        for d in (-0.0065, 0.0, 0.0065):
            p.put("hemp", rope([q + Vector((0, d, 0)) for q in ring], 0.0034, closed=True))
    # Feathers and a bead with a straw tassel.
    knot = Vector((0.030, 0.338, 0.016))
    p.put("hemp", gnarl(knot, (0.0120, 0.0110, 0.0110), 6, 3, 0.35, 3))
    for k, (a, long) in enumerate(((-0.62, 0.185), (-0.36, 0.225), (-0.12, 0.205), (-0.48, 0.170))):
        way = Vector((-math.sin(a), -math.cos(a), 0.05 * (k - 1)))
        plume(p, knot + Vector((0, -0.006, 0.004 * (k - 1.5))), way, long, 0.024, k + 1)
    cord_ = [(-0.004, 0.338, 0.026), (-0.012, 0.300, 0.034), (-0.014, 0.262, 0.036)]
    p.put("hemp", rope(spline(cord_, 20), 0.0036))
    p.put("vermilion", pebble((-0.014, 0.252, 0.036), (0.0115, 0.0110, 0.0115), 3, 0.02, 3))
    p.put("hemp", pebble((-0.014, 0.236, 0.036), (0.0070, 0.0070, 0.0070), 5, 0.10, 2))
    p.put("reed", tassel(Vector((-0.014, 0.232, 0.036)), 0.082, 0.0110, 44, 5))
    # Spine up to the head.
    p.put("hemp", whipping(0.652, 0.674, r, 0.0036))
    for k in range(9):
        vertebra(p, r, 0.694 + 0.0285 * k, 0.0285, 0.35 * (k % 2), k)
    p.put("hemp", whipping(0.940, 0.966, r, 0.0036))
    for y, a in ((0.660, 1.0), (0.665, 3.6), (0.952, 2.2), (-0.545, 2.4)):
        for k in range(14):
            q = around(r(y), y + 0.008 * math.sin(k * 3.1), a + 0.05 * (k - 7), 0.005)
            d = around(1.0, 0.5 * math.sin(k * 2.3), a + 0.4 * math.sin(k * 5.0))
            p.put("mossrag", sweep([q, q + d * 0.006, q + d * 0.011 - Vector((0, 0.002, 0))], lambda f: 0.0011 * (1.1 - f), 4))
    # Head: two broken wings of plate, red wood showing between, and the long blade.
    for s in (1, -1):
        wing = [(0.0, 0.985), (s * 0.034, 0.972), (s * 0.078, 0.934), (s * 0.066, 0.984), (s * 0.090, 1.006), (s * 0.048, 1.030), (0.0, 1.040)]
        p.put("wardscale", solid(wing if s > 0 else wing[::-1], 0.0150, 0.0024))
        p.put("redwood", solid([(s * 0.010, 0.962), (s * 0.050, 0.944), (s * 0.040, 0.990), (s * 0.010, 1.000)][::s], 0.0210, 0.0020))
    p.put("wardsteel", box((0, 1.010, 0), (0.050, 0.075, 0.040), 0.007, 3))
    side = [(0.020, 1.030), (0.031, 1.060), (0.060, 1.084), (0.046, 1.130), (0.048, 1.220), (0.036, 1.330), (0.0, 1.470)]
    p.put("wardsteel", blade([(-x, y) for x, y in side], side, 0.0180, 0.34, None, 120, double=True, taper=0.40, nicks=9, seed=81))
    for f in (1, -1):
        m = Matrix.Translation((0, 0, f * 0.0088))
        p.put("gold", solid([(0, 1.052), (0.010, 1.078), (0.0055, 1.130), (0.0050, 1.230), (0, 1.300), (-0.0050, 1.230), (-0.0055, 1.130), (-0.010, 1.078)], 0.0042, 0.0014), m)
        for s in (1, -1):
            p.put("gold", solid([(s * 0.006, 1.108), (s * 0.026, 1.140), (s * 0.022, 1.152), (s * 0.005, 1.128)][::s], 0.0040, 0.0012), m)
    p.put("redcord", plate_lash((0, 1.018, 0), 0.052, 0.0205, 0.0036, 2, (48, -48)))
    p.put("hemp", jagged_collar(0.966, 0.978, r, 0.0060, 0.002, 4))
    p.put("copper", ring_band(0.958, 0.0060, r, 0.0070, 30))
    return p.turned(EDGE_UP)
