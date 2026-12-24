"""The Narrows' hidden cache (plate 10): a hull-bellied barrel chest wedged in a cliff, opened
at low tide by its ship's wheel, and the cork float that marks it from far away."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, binder, surface, weapon_kit as wk
from land_narrows import at, rot, strap, stud

CONTAINERS = {}
HALF, R, YC = 0.575, 0.430, 0.430  # half length, belly radius, height of the axis
WX, WY, WZ = -0.140, YC - 0.020, R + 0.072  # the wheel


def container(fn):
    CONTAINERS["narrows_" + fn.__name__] = fn
    return fn


def coin(spot, r, seed):
    rng = random.Random(seed)
    disc = wk.lathe([(0, -0.002), (r, -0.0015), (r * 0.9, 0.0018), (0, 0.0024)], 9, 0.0)
    return disc.moved(at(*spot) @ rot("X", rng.uniform(-18, 18)) @ rot("Z", rng.uniform(-18, 18)))


def _r(x):
    return R - 0.075 * abs(x / HALF) ** 2.4


def _skin(x, a, off=0.0):
    """Point of the barrel: angle a from the front (0) over the top (pi/2)."""
    r = _r(x) + off
    return (x, YC + r * math.sin(a), r * math.cos(a))


def _outward(q):
    return Vector((0, q.y - YC, q.z)).normalized()


def _half(part, a0, seed):
    """Seven staves, the two ends and the iron hoops of one half (a0 = 0: lid, -pi: hull)."""
    rng = random.Random(seed)
    for j in range(7):
        b0, b1 = a0 + math.pi * j / 7, a0 + math.pi * (j + 1) / 7
        part.put(("oak", "oak", "tarwood", "oak", "bark", "oak", "oak")[(j + seed) % 7],
                 surface(lambda u, v: _skin(-HALF + 2 * HALF * u, b0 + 0.008 + (b1 - b0 - 0.012) * v, 0.006 * math.sin(math.pi * v)), 12, 3, 0.042))
    part.put("bark", surface(lambda u, v: _skin(-HALF + 0.02 + (2 * HALF - 0.04) * u, a0 + 0.02 + (math.pi - 0.04) * v, -0.040), 8, 16, 0.008))
    for s in (1, -1):
        x = s * (HALF - 0.050)
        r = _r(x) - 0.030
        outline = [(r * math.cos(a0 + math.pi * i / 20), YC + r * math.sin(a0 + math.pi * i / 20)) for i in range(21)]
        part.put("oak", wk.solid(outline, 0.040, 0.005, matrix=at(x, 0, 0) @ rot("Y", -90)))
        lid = a0 == 0
        for k in (1, 2, 3):
            h = r * k / 4 * (1 if lid else -1)
            w = math.sqrt(r * r - h * h) - 0.01
            part.put("bark", wk.sweep([(x + s * 0.021, YC + h, -w), (x + s * 0.021, YC + h, w)], 0.005, 5))
    for x in (-HALF + 0.035, -0.360, 0.175, HALF - 0.035):
        arc = [_skin(x, a0 + 0.015 + (math.pi - 0.03) * i / 8, 0.007) for i in range(9)]
        strap(part, arc, _outward, 0.064, 0.009, 7, "lead")


def _barnacle(part, spot, normal, r, seed):
    rng = random.Random(seed)
    m = wk.aim(Vector(normal) + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3))), spot)
    part.put("barnacle", wk.lathe([(r * 1.1, -r * 0.4), (r * 0.55, r * 0.9), (r * 0.30, r * 0.66), (0, r * 0.45)], 6, 0.0, wobble=r * 0.08, rng=rng), m)


def _crust(part, a_from, a_to, count, seed, where=None):
    """Barnacles gathered towards both ends."""
    rng = random.Random(seed)
    for k in range(count):
        side = 1 if k % 2 else -1
        x = side * (HALF - 0.004 - abs(rng.gauss(0, 0.045)))
        a = rng.uniform(a_from, a_to)
        if where and not where(x, a):
            continue
        n = Vector(_skin(x, a, 1.0)) - Vector(_skin(x, a, 0.0))
        _barnacle(part, _skin(x, a, 0.008), n, rng.uniform(0.010, 0.026), k + seed)


def _wheel(part):
    centre = Vector((WX, WY, WZ))
    part.put("oak", wk.torus(centre, 0.172, 0.027, "Z", 32, 8))
    for dz in (0.024, -0.024):
        part.put("bronze", wk.torus(centre + Vector((0, 0, dz)), 0.172, 0.0075, "Z", 32, 5))
    for k in range(8):
        a = TAU * k / 8 + math.pi / 8
        d = Vector((math.cos(a), math.sin(a), 0))
        part.put("oak", wk.lathe([(0, 0.035), (0.019, 0.04), (0.014, 0.075), (0.022, 0.11), (0.015, 0.155), (0, 0.16)], 10, 0.002), wk.aim(d, centre))
        for q in (0.150,):
            part.put("bronze", wk.rivet(centre + d * q * 1.147 + Vector((0, 0, 0.028)), (0, 0, 1), 0.010))
    part.put("bronze", wk.lathe([(0, -0.040), (0.058, -0.036), (0.062, 0.018), (0.046, 0.030), (0.030, 0.034), (0.026, 0.058), (0, 0.064)], 28, 0.003), at(*centre) @ rot("X", 90))
    for k in range(6):
        a = TAU * k / 6
        part.put("lead", wk.rivet(centre + Vector((0.044 * math.cos(a), 0.044 * math.sin(a), 0.030)), (0, 0, 1), 0.007))
    rng = random.Random(8)
    for k in range(16):
        a = rng.uniform(3.5, 5.6)
        _barnacle(part, centre + Vector((0.172 * math.cos(a), 0.172 * math.sin(a), 0.024)), (math.cos(a) * 0.4, math.sin(a) * 0.4, 1), rng.uniform(0.008, 0.015), k)


@container
def cache():
    """Barrel chest, 1.15 x 0.86 m: the wheel spins, the two bolts drop, the heavy upper half
    swings back on its hinges over coins, a chart, a spyglass and dry cloth."""
    c = Container("narrows_cache", 81, 3.6)
    body = c.part("Body")
    _half(body, -math.pi, 3)
    for s in (1, -1):
        body.put("oak", binder.plank((0, YC - 0.014, s * (R - 0.030)), (2 * HALF - 0.11, 0.028, 0.058), 5 + s, "X"))
        body.put("oak", binder.plank((s * (HALF - 0.050), YC - 0.014, 0), (0.058, 0.026, 2 * _r(HALF - 0.05) - 0.07), 9 + s, "Z"))
    # Band along the split, clear of the wheel.
    for x0, x1 in ((-HALF + 0.02, WX - 0.205), (WX + 0.205, HALF - 0.02)):
        strap(body, [_skin(x0 + (x1 - x0) * i / 8, -0.075, 0.010) for i in range(5)], _outward, 0.050, 0.009, 3, "lead")
    body.put("lead", wk.box((WX, WY, (R + WZ) / 2 - 0.020), (0.085, 0.085, WZ - R - 0.030), 0.008))
    body.put("oak", wk.lathe([(0, 0), (0.125, 0.0), (0.118, 0.022), (0, 0.026)], 32, 0.003), at(WX, WY, R - 0.012) @ rot("X", 90))
    _crust(body, -math.pi - 0.05, -0.10, 120, 40)
    rng = random.Random(12)
    for k in range(44):
        x = rng.uniform(-HALF * 0.85, HALF * 0.85)
        a = -math.pi / 2 + rng.gauss(0, 0.5) + (0.55 if k % 2 else 0.0)
        n = Vector(_skin(x, a, 1.0)) - Vector(_skin(x, a, 0.0))
        if _skin(x, a, 0.008)[1] > 0.035:
            _barnacle(body, _skin(x, a, 0.008), n, rng.uniform(0.008, 0.022), 300 + k)
    # Wedged on stones, weed about its foot.
    for k, (x, z, sx, sy) in enumerate(((-0.43, 0.245, 0.15, 0.085), (0.45, 0.235, 0.17, 0.100), (-0.45, -0.245, 0.16, 0.095), (0.42, -0.25, 0.15, 0.085), (0.02, 0.215, 0.11, 0.045))):
        body.put("slate", wk.pebble((x, sy * 0.75, z), (sx, sy, 0.12), 60 + k, 0.18, 3))
    for k in range(22):
        a = TAU * k / 22 + 0.1
        base = Vector((0.50 * math.cos(a), 0.010, 0.30 * math.sin(a)))
        way = Vector((math.cos(a + 0.8), 0, math.sin(a + 0.8)))
        pts = [base, base + way * 0.11 + Vector((0, 0.012, 0)), base + way * 0.16 + Vector((math.cos(a) * 0.12, 0, math.sin(a) * 0.12))]
        body.put("greenfeather" if k % 3 else "mossrag", binder.ribbon(pts, 0.040, k, 0.35, 0.002, (0, 1, 0), 10))
    # Hoard.
    hoard = c.part("Hoard")
    floor = YC - 0.170
    hoard.put("bark", wk.box((0, floor - 0.015, 0), (2 * HALF - 0.16, 0.030, 0.64), 0.005))
    hoard.put("brass", wk.pebble((0.20, floor + 0.035, 0.050), (0.255, 0.080, 0.235), 3, 0.08, 3))
    for k in range(115):
        a, q = k * 2.39996, math.sqrt((k + 0.5) / 115)
        x, z = 0.20 + 0.235 * q * math.cos(a), 0.050 + 0.215 * q * math.sin(a)
        y = floor + 0.040 + 0.082 * math.sqrt(max(0.0, 1 - q * q * 0.92)) + rng.uniform(-0.006, 0.012)
        hoard.put("gold" if k % 5 else "brass", coin((x, y, z), rng.uniform(0.025, 0.033), k))

    def chart(u, v, off=0.0):
        x = -0.385 + 0.44 * u + 0.03 * v
        z = -0.265 + 0.44 * v - 0.02 * u
        y = floor + 0.150 + 0.052 * (1 - v) + 0.014 * math.sin(3 * u + 2 * v) + 0.030 * max(0.0, abs(u - 0.5) * 2 - 0.8) * 3
        return (x, y + off, z)

    hoard.put("parchment", surface(lambda u, v: chart(u, 1 - v), 16, 16, 0.004))
    river = [(0.62, 0.02), (0.52, 0.18), (0.60, 0.34), (0.44, 0.50), (0.46, 0.66), (0.30, 0.82), (0.32, 0.97)]
    line = wk.spline([(u, v, 0) for u, v in river], 30)
    hoard.put("tealrag", wk.sweep([chart(u, v, 0.0022) for u, v, _ in line], lambda f: 0.007 + 0.009 * f, 6))
    for u0, v0, u1, v1 in ((0.08, 0.10, 0.92, 0.08), (0.92, 0.08, 0.92, 0.92), (0.92, 0.92, 0.08, 0.92), (0.08, 0.92, 0.08, 0.10), (0.50, 0.40, 0.82, 0.30), (0.20, 0.58, 0.40, 0.55)):
        hoard.put("barkcord", wk.sweep([chart(u0 + (u1 - u0) * i / 10, v0 + (v1 - v0) * i / 10, 0.0025) for i in range(11)], 0.0017, 4))
    for u, v in ((0.22, 0.24), (0.30, 0.34), (0.76, 0.55), (0.70, 0.72), (0.18, 0.72), (0.80, 0.18)):
        hoard.put("barkcord", wk.solid([(-0.012, -0.008), (0, 0.012), (0.012, -0.008)], 0.003, 0.0005), at(*chart(u, v, 0.004)) @ rot("X", -90))
    # Brass spyglass in three draws.
    a, b = Vector((-0.085, floor + 0.172, 0.215)), Vector((0.380, floor + 0.205, -0.045))
    m, length = wk.aim(b - a, a), (b - a).length
    for y0, y1, r in ((0.0, 0.34, 0.031), (0.34, 0.66, 0.038), (0.66, 1.0, 0.047)):
        hoard.put("brass", wk.lathe([(0, y0 * length), (r, y0 * length), (r, y1 * length), (0, y1 * length)], 22, 0.003), m)
        for y in (y0, y1):
            hoard.put("bronze", wk.ring_band(y * length + (0.012 if y == y0 else -0.012), 0.010, r, 0.004, 14), m)
    hoard.put("water", wk.lathe([(0, -0.004), (0.033, -0.002), (0, 0.002)], 18, 0.0), m @ at(0, length, 0))
    hoard.put("tealrag", binder.soft_box((-0.315, floor + 0.070, 0.085), (0.25, 0.135, 0.34), 3.5, 0.1, 8, 20, 36))
    for z in (0.02, 0.15):
        hoard.put("hemp", wk.rope([(-0.315 + 0.130 * math.cos(t), floor + 0.070 + 0.072 * math.sin(t), z) for t in (TAU * i / 30 for i in range(30))], 0.010, 2, 0.10, 4, True))
    coil = [(0.385 + (0.070 - 0.004 * i / 16) * math.cos(TAU * i / 16), floor + 0.105 + 0.011 * i / 16, -0.165 + (0.070 - 0.004 * i / 16) * math.sin(TAU * i / 16)) for i in range(49)]
    hoard.put("hemp", wk.rope(coil, 0.012, 2, 0.10, 4))
    # Upper half.
    hinge = (0, YC + 0.004, -R - 0.004)
    lid = c.part("Lid", hinge)
    _half(lid, 0.0, 6)
    for s in (1, -1):
        lid.put("oak", binder.plank((0, YC + 0.016, s * (R - 0.030)), (2 * HALF - 0.11, 0.026, 0.058), 15 + s, "X"))
    for x0, x1 in ((-HALF + 0.02, WX - 0.205), (WX + 0.205, HALF - 0.02)):
        strap(lid, [_skin(x0 + (x1 - x0) * i / 8, 0.075, 0.010) for i in range(5)], _outward, 0.050, 0.009, 3, "lead")
    _crust(lid, 0.05, math.pi - 0.05, 70, 90)
    for x in (-0.28, 0.28):
        body.put("lead", wk.sweep([(x - 0.065, hinge[1], hinge[2] - 0.008), (x + 0.065, hinge[1], hinge[2] - 0.008)], 0.017, 10))
        body.put("lead", wk.box((x, YC - 0.050, -_r(x) - 0.006), (0.060, 0.090, 0.014), 0.003))
        lid.put("lead", wk.box((x, YC + 0.052, -_r(x) - 0.006), (0.060, 0.090, 0.014), 0.003))
    lid.move(0.52, 0.97, turn=(-102, 0, 0), ease="lid")
    # Wheel and the two bolts it draws.
    wheel = c.part("Wheel", (WX, WY, WZ))
    _wheel(wheel)
    wheel.move(0.02, 0.48, turn=(0, 0, -405))
    wheel.move(0.48, 0.56, turn=(0, 0, 9)).move(0.56, 0.62, turn=(0, 0, -9))
    for name, s in (("BoltL", -1), ("BoltR", 1)):
        x = WX + s * 0.245
        bolt = c.part(name, (x, YC, R + 0.022))
        bolt.put("lead", wk.box((x, YC + 0.010, _r(x) + 0.028), (0.036, 0.150, 0.018), 0.005))
        bolt.put("bronze", wk.rivet((x, YC - 0.045, _r(x) + 0.038), (0, 0, 1), 0.014))
        bolt.move(0.34, 0.52, shift=(0, -0.105, 0), ease="lid")
        for y in (YC - 0.155, YC - 0.075):
            body.put("lead", wk.box((x, y, _r(x) + 0.026), (0.062, 0.024, 0.042), 0.004))
    return c


@container
def cache_sign():
    """Cork float netted in rope, riding the swell above the cache. Origin on the waterline."""
    c = Container("narrows_cache_sign", 91)
    body = c.part("Body")
    centre, r = Vector((0, 0.095, 0)), 0.225
    body.put("rawclay", wk.pebble(centre, (r, r * 0.97, r), 7, 0.015, 5))
    rng = random.Random(5)
    for k in range(230):
        d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
        body.put("bark" if k % 3 else "saddle", wk.pebble(centre + d * r * 0.992, (rng.uniform(0.006, 0.016),) * 3, k, 0.3, 1))
    tilt = Matrix.Rotation(math.radians(-22), 3, "Z")

    def globe(lat, lon, off=0.012):
        return centre + tilt @ (Vector((math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon))) * (r + off))

    for lon in (0.55, 0.55 + math.pi / 2):
        body.put("hemp", wk.rope([globe(TAU * i / 48, lon) for i in range(48)], 0.018, 2, 0.11, 6, True))
    for lat in (-0.12, -0.02):
        body.put("hemp", wk.rope([globe(lat, TAU * i / 48, 0.016) for i in range(48)], 0.016, 2, 0.10, 6, True))
    top = globe(math.pi / 2, 0, 0.02)
    body.put("hemp", wk.pebble(top, (0.040, 0.026, 0.040), 2, 0.2, 3))
    body.put("hemp", wk.torus(top + Vector((0.006, 0.038, 0)), 0.032, 0.012, "Z", 20, 8))
    foot = globe(-math.pi / 2, 0, 0.02)
    tail = [foot, (foot.x + 0.10, -0.135, 0.07), (0.33, -0.030, 0.16), (0.47, -0.004, 0.22), (0.64, -0.035, 0.22), (0.78, -0.13, 0.19)]
    body.put("hemp", wk.rope(wk.spline(tail, 50), 0.021, 3, 0.13, 6))
    body.put("hemp", wk.whipping(-0.035, 0.035, 0.022, 0.006), wk.aim(Vector(tail[2]) - Vector(tail[1]), Vector(tail[2])))
    return c
