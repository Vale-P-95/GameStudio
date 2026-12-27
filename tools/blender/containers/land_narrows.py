"""The Narrows, the sea cliffs and the tide people (plates 00, 09, 10): weathered olive wood,
verdigris fittings, hemp and teal net cord, cork, patched sailcloth, salmon wood with pearl.
The hidden cache and its sign are in land_narrows_cache.py."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, pose, surface, weapon_kit as wk

CONTAINERS = {}
VERDIGRIS = "scale"
UP = Vector((0, 1, 0))


def container(fn):
    CONTAINERS["narrows_" + fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- shared shapes
def at(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def rot(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def laid(points, r, count, turns, seg=5):
    """Two-strand rope of fixed topology (so it can morph): `count` steps, `turns` twists."""
    core = [Vector(p) for p in wk.spline(points, count)]
    normal = Vector((0.3, 0.2, 1)).normalized()
    frames = []
    for i, p in enumerate(core):
        t = (core[min(i + 1, count - 1)] - core[max(i - 1, 0)]).normalized()
        normal = (normal - t * normal.dot(t)).normalized()
        frames.append((p, normal.copy(), t.cross(normal)))
    out = wk.Shape()
    for s in range(2):
        line = []
        for i, (p, a, b) in enumerate(frames):
            w = TAU * turns * i / (count - 1) + math.pi * s
            line.append(p + (a * math.cos(w) + b * math.sin(w)) * r * 0.42)
        out.add(wk.sweep(line, r * 0.66, seg))
    return out


def stud(spot, normal, r):
    return wk.lathe([(r, -r * 0.3), (r * 0.82, r * 0.36), (0, r * 0.58)], 7, 0.0).moved(wk.aim(normal, spot))


def lite_roll(r, turns, thick, length, seed=1):
    """Cloth or parchment rolled round Y, its spiral showing at both ends."""
    def point(u, v):
        a = -TAU * turns * u + seed
        rr = thick * 0.6 + (r - thick * 0.6) * u
        return (rr * math.cos(a), (v - 0.5) * length, rr * math.sin(a))

    return surface(point, int(turns * 15), 1, thick * 0.8)


def strap(part, path, up, width=0.04, thick=0.005, rivets=0, slot=VERDIGRIS):
    """Metal band along a path, studded."""
    pts = [Vector(p) for p in wk.spline(path, max(10, len(path) * 2))]
    normal = up if callable(up) else (lambda q: up)
    part.put(slot, wk.sweep(pts, 1.0, section=[(s * width / 2, h * thick) for s, h in binder.BELT],
                            up=[normal(q) for q in pts]))
    for k in range(rivets):
        q = pts[round((k + 0.5) / rivets * (len(pts) - 1))]
        n = Vector(normal(q)).normalized()
        part.put(slot, stud(q + n * thick, n, width * 0.13))


def coin(spot, r, seed):
    rng = random.Random(seed)
    disc = wk.lathe([(0, -0.0017), (r * 0.94, -0.0017), (r, 0), (r * 0.94, 0.0017), (r * 0.62, 0.0011), (0, 0.0022)], 12, 0.0)
    return disc.moved(at(*spot) @ rot("X", rng.uniform(-18, 18)) @ rot("Z", rng.uniform(-18, 18)))


def cork(part, spot, axis, r, length, seed):
    """Cork float: a fat rounded cylinder with its pits."""
    m = wk.aim(axis, spot)
    half = length / 2
    part.put("rawclay", wk.lathe([(0, -half), (r * 0.82, -half), (r, -half * 0.6), (r * 1.03, 0), (r, half * 0.6), (r * 0.82, half), (0, half)], 14, 0.003), m)
    rng = random.Random(seed)
    for _ in range(9):
        a, y = rng.uniform(0, TAU), rng.uniform(-half * 0.6, half * 0.6)
        part.put("bark", wk.pebble((r * 0.99 * math.cos(a), y, r * 0.99 * math.sin(a)), (0.004, 0.006, 0.004), seed, 0.1, 1), m)


# ---------------------------------------------------------------- bundle
NECK = [(0.020, 0.0), (0.115, 0.002), (0.162, 0.032), (0.175, 0.080), (0.160, 0.135), (0.112, 0.182), (0.062, 0.208), (0.037, 0.224), (0.037, 0.242), (0.060, 0.264), (0.082, 0.292)]
_PROFILE = wk.spline([(r, y, 0) for r, y in NECK], 121)


def _sack(u, v, off=0.0, opened=False):
    """A point of the cloth: round the sack (u) and from the base to the hem (v), `off` metres
    outwards. Opened, the same cloth lies flat as eight petals."""

    def base(u, v):
        a = -TAU * u
        if opened:
            petal = abs(math.cos(4 * a)) ** 0.45
            edge = max(0.0, (v - 0.55) / 0.45)
            rho = 0.02 + 0.265 * v * (1 - 0.30 * edge**2 * (1 - petal))
            y = 0.0055 + edge**2 * (0.012 + 0.040 * petal) + 0.004 * edge * math.sin(9 * a)
            return Vector((rho * math.cos(a), y, rho * math.sin(a)))
        k = min(v, 1.0) * 120
        i = min(int(k), 119)
        r, y = (_PROFILE[i] + (_PROFILE[i + 1] - _PROFILE[i]) * (k - i))[:2]
        gather = max(0.0, min(1.0, (v - 0.42) / 0.35))
        fold = 1 + (0.02 + 0.13 * gather) * math.cos(11 * a) * min(1.0, v * 5) + 0.025 * math.sin(3 * a + 7 * v)
        flounce = max(0.0, (v - 0.86) / 0.14)
        y += 0.014 * flounce * math.sin(6 * a)
        r *= fold * (1 + 0.14 * flounce * math.sin(5 * a + 1))
        return Vector((r * math.cos(a), y, r * math.sin(a)))

    p = base(u, v)
    if off:
        du = base(u + 0.004, v) - base(u - 0.004, v)
        dv = base(u, min(v + 0.01, 1.0)) - base(u, max(v - 0.01, 0.0))
        p += du.cross(dv).normalized() * off
    return p


def _cloth(opened):
    p = Piece("stillmere", 1)
    p.put("linen", surface(lambda u, v: _sack(u, v * 0.90, 0, opened), 88, 22, 0.0035, True))
    p.put("sailteal", surface(lambda u, v: _sack(u, 0.90 + v * 0.10, 0, opened), 88, 3, 0.0035, True))
    # Patches, stitched (u = 0.75 faces the front).
    for u0, u1, v0, v1 in ((0.60, 0.73, 0.14, 0.46), (0.87, 0.97, 0.30, 0.58), (0.20, 0.34, 0.20, 0.50)):
        p.put("sailteal", surface(lambda u, v: _sack(u0 + (u1 - u0) * u + 0.012 * v, v0 + (v1 - v0) * v + 0.04 * u, 0.0042, opened), 8, 8, 0.0022))
        for k in range(8):
            f = (k + 0.5) / 8
            for a, b in (((f, -0.06), (f, 0.08)), ((f, 0.92), (f, 1.06)), ((-0.08, f), (0.10, f)), ((0.90, f), (1.08, f))):
                pts = [_sack(u0 + (u1 - u0) * x + 0.012 * y, v0 + (v1 - v0) * y + 0.04 * x, 0.0055, opened) for x, y in (a, b)]
                p.put("barkcord", wk.sweep(pts, 0.0012, 4))
    return p


def _cord(opened):
    """The knotted cord: two turns round the neck, a fat knot in front and two tails."""
    if opened:
        pts = [(-0.34, 0.012, 0.13), (-0.30, 0.012, 0.22), (-0.22, 0.012, 0.29), (-0.12, 0.012, 0.31), (-0.04, 0.012, 0.34), (0.05, 0.012, 0.33), (0.13, 0.012, 0.30), (0.21, 0.012, 0.31), (0.29, 0.012, 0.24), (0.33, 0.012, 0.15), (0.36, 0.012, 0.05)]
    else:
        pts = [(-0.010, 0.016, 0.250), (-0.035, 0.040, 0.205), (-0.030, 0.100, 0.192), (-0.022, 0.160, 0.155), (-0.010, 0.205, 0.084), (0.012, 0.228, 0.056)]
        for k in range(1, 25):
            a = math.pi / 2 - TAU * 2 * k / 24
            pts.append((0.052 * math.cos(a), 0.222 + 0.018 * k / 24, 0.052 * math.sin(a)))
        # The knot: two crossed loops.
        pts += [(0.040, 0.252, 0.066), (0.022, 0.208, 0.092), (-0.034, 0.214, 0.078), (-0.030, 0.252, 0.082), (0.022, 0.244, 0.102), (0.036, 0.212, 0.084),
                (0.000, 0.222, 0.104), (-0.014, 0.242, 0.092), (0.012, 0.204, 0.108), (0.036, 0.165, 0.156), (0.050, 0.100, 0.199), (0.064, 0.044, 0.210), (0.098, 0.016, 0.234)]
    p = Piece("stillmere", 2)
    p.put("hemp", laid(pts, 0.0135, 210, 28))
    for end, way in ((pts[0], Vector(pts[0]) - Vector(pts[1])), (pts[-1], Vector(pts[-1]) - Vector(pts[-2]))):
        p.put("hemp", wk.lathe([(0, -0.012), (0.012, -0.012), (0.0145, 0.004), (0.010, 0.010), (0, 0.006)], 10, 0.001), wk.aim(way, end))
    return p


def _bundle_trim(slot, opened):
    p = Piece("stillmere", 3)
    for k, y in enumerate((0.209, 0.255)):
        centre, big = ((0.0, 0.016, 0.30), 0.040 - 0.008 * k) if opened else ((0.0, y, 0.0), 0.056 - 0.006 * k)
        p.put(slot, wk.torus((centre[0] + (0.09 * k if opened else 0), centre[1], centre[2] + (0.07 if opened else 0)), big, 0.006, "Y", 28, 8))
    ends = (((-0.34, 0.012, 0.13), (-1, 0, -2)), ((0.36, 0.012, 0.05), (1, 0, -3))) if opened else (((-0.010, 0.014, 0.250), (0.5, -0.6, 1)), ((0.098, 0.014, 0.232), (1, -0.6, 0.7)))
    for spot, way in ends:
        p.put(slot, wk.lathe([(0.012, -0.016), (0.017, -0.014), (0.0155, 0.014), (0.018, 0.018), (0.010, 0.018)], 12, 0.001), wk.aim(way, spot))
    return p


@container
def bundle():
    """Patched sailcloth bundle, 0.35 m: the knot slips and the cloth falls open flat."""
    c = Container("narrows_bundle", 21, 1.6)
    c.part("Cloth").take(_cloth(False)).morph(_cloth(True), 0.30, 1.0)
    # A node cannot both move and morph in the export: the cord rides on an empty that hops.
    hop = c.part("CordHop")
    hop.move(0.0, 0.22, shift=(0, 0.080, 0.03)).move(0.24, 0.55, shift=(0, -0.080, -0.03), ease="drop")
    c.part("Cord", parent="CordHop").take(_cord(False)).morph(_cord(True), 0.0, 0.50)
    heap = c.part("Coins")
    rng = random.Random(4)
    for k in range(46):
        a, r = k * 2.39996, 0.082 * math.sqrt((k + 0.5) / 46)
        y = 0.014 + 0.038 * (1 - (r / 0.09) ** 2) * rng.uniform(0.55, 1.0)
        heap.put(("gold", "gold", "brass", "copper")[k % 4], coin((r * math.cos(a), y, r * math.sin(a)), rng.uniform(0.016, 0.020), k))
    heap.put("brass", wk.pebble((0, 0.022, 0), (0.060, 0.012, 0.060), 5, 0.1, 2))
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        c.part(tier, parent="CordHop").take(_bundle_trim(slot, False)).morph(_bundle_trim(slot, True), 0.0, 0.50)
    return c


# ---------------------------------------------------------------- basket
def _bask(y):
    """Outer radius of the woven wall at height y."""
    return 0.232 + 0.040 * math.sin(math.pi * min(1.0, max(0.0, y / 0.36)) * 0.9 + 0.15)


def fish(p, tail, head, roll=0.0):
    tail, head = Vector(tail), Vector(head)
    way = head - tail
    length = way.length
    m = wk.aim(way, tail) @ rot("Y", roll)
    r = length * 0.115
    body = [(0, 0.10), (r * 0.18, 0.12), (r * 0.42, 0.24), (r * 0.82, 0.42), (r, 0.62), (r * 0.90, 0.76), (r * 0.66, 0.86), (r * 0.32, 0.96), (0, 1.0)]
    p.put("slatesteel", wk.lathe([(a, b * length) for a, b in body], 14, 0.0, 0.55), m)
    p.put("floesteel", wk.sweep([(-r * 0.55, length * 0.2, 0), (-r * 0.95, length * 0.55, 0), (-r * 0.70, length * 0.82, 0), (-r * 0.2, length * 0.97, 0)], r * 0.36, 7), m)
    tail_fin = [(0, length * 0.14), (r * 1.15, -length * 0.02), (0.0, length * 0.05), (-r * 1.15, -length * 0.02)]
    p.put("floesteel", wk.solid(tail_fin, 0.004, 0.001), m)
    p.put("floesteel", wk.solid([(-r * 0.8, length * 0.45), (-r * 1.55, length * 0.45), (-r * 0.9, length * 0.62)], 0.003, 0.001), m)
    for s in (1, -1):
        p.put("feather", wk.pebble((-r * 0.22, length * 0.88, s * r * 0.42), (r * 0.22, r * 0.22, r * 0.10), 2, 0.0, 1), m)
        p.put("pitch", wk.pebble((-r * 0.22, length * 0.885, s * r * 0.50), (r * 0.10, r * 0.10, r * 0.06), 2, 0.0, 1), m)


def jar(p, spot, r, h, slot):
    p.put(slot, binder.turned([(0, 0), (r * 0.82, 0), (r, h * 0.12), (r, h * 0.62), (r * 0.82, h * 0.74), (r * 0.52, h * 0.80), (r * 0.52, h * 0.86), (r * 0.66, h * 0.87), (r * 0.66, h * 0.90), (0, h * 0.90)], 18, 2), at(*spot))
    p.put("rawclay", wk.lathe([(0, h * 0.88), (r * 0.44, h * 0.88), (r * 0.52, h * 1.06), (0, h * 1.07)], 14, 0.0015), at(*spot))


def _basket_wall(body):
    courses = 9
    for j in range(courses):
        y = 0.024 + j * 0.034
        pts = []
        for i in range(54):
            a = TAU * i / 54
            r = _bask(y) - 0.018 + 0.006 * math.sin(18 * a + math.pi * j)
            pts.append((r * math.cos(a), y + 0.004 * math.sin(9 * a + j), r * math.sin(a)))
        body.put("oak" if j % 3 else "bark", wk.sweep(pts, 0.019, 5, closed=True))
    for i in range(18):
        a = TAU * (i + 0.5) / 18
        body.put("bark", wk.sweep([((_bask(y) - 0.012) * math.cos(a), y, (_bask(y) - 0.012) * math.sin(a)) for y in (0.012, 0.09, 0.17, 0.25, 0.32)], 0.008, 5))
    body.put("bark", wk.lathe([(0, 0.004), (0.215, 0.004), (0.225, 0.028), (0, 0.032)], 40, 0.003))


@container
def basket():
    """Net-bound catch basket, 0.60 m: the cork toggle turns, the woven lid tips back."""
    c = Container("narrows_basket", 31)
    body = c.part("Body")
    _basket_wall(body)
    rim_y, rim_r = 0.325, _bask(0.325) - 0.004
    ring = [(rim_r * math.cos(t), rim_y, rim_r * math.sin(t)) for t in (TAU * i / 48 for i in range(48))]
    body.put("ochrecord", wk.rope(ring, 0.022, 3, 0.13, 4, True))
    # Teal net: two families of slanting cords with a knot at every crossing.
    n, y0, y1 = 16, 0.035, 0.305
    step = TAU / n
    for i in range(n):
        for way in (1, -1):
            pts = []
            for k in range(11):
                f = k / 10
                a = step * i + way * step * 2 * f
                y = y0 + (y1 - y0) * f
                pts.append(((_bask(y) + 0.010) * math.cos(a), y, (_bask(y) + 0.010) * math.sin(a)))
            body.put("jadesilk", wk.sweep(pts, 0.0062, 4))
        for k in range(5):
            f = k / 4
            y = y0 + (y1 - y0) * f
            a = step * (i + 0.5 * (k % 2))
            body.put("jadesilk", wk.pebble(((_bask(y) + 0.014) * math.cos(a), y, (_bask(y) + 0.014) * math.sin(a)), (0.012, 0.011, 0.012), i + k, 0.08, 1))
        a = step * i
        hoop = [(rim_r + 0.026 * math.cos(t), rim_y + 0.026 * math.sin(t)) for t in (TAU * j / 8 for j in range(8))]
        for off in (-0.022, 0.022):
            b = a + off / rim_r
            body.put("jadesilk", wk.sweep([(r * math.cos(b), y, r * math.sin(b)) for r, y in hoop], 0.0055, 4, closed=True))
    low = [((_bask(y0) + 0.012) * math.cos(t), y0, (_bask(y0) + 0.012) * math.sin(t)) for t in (TAU * i / 48 for i in range(48))]
    body.put("jadesilk", wk.sweep(low, 0.0065, 5, closed=True))
    for k, (deg, y) in enumerate(((150, rim_y), (30, 0.070), (150, 0.070), (268, rim_y), (268, 0.07))):
        a = math.radians(deg)
        r = _bask(y) + (0.014 if y < 0.2 else 0.0)
        cork(body, (r * math.cos(a), y, r * math.sin(a)), (-math.sin(a), 0, math.cos(a)), 0.033, 0.085, k)
    # The catch and the provisions.
    goods = c.part("Goods")
    goods.move(0.52, 0.94, shift=(0, 0.048, 0), ease="lid")  # the packed load springs up
    goods.put("reed", wk.pebble((0, 0.11, 0), (0.205, 0.075, 0.205), 3, 0.12, 3))
    fish(goods, (-0.215, 0.300, -0.010), (0.035, 0.268, 0.130), 15)
    fish(goods, (-0.195, 0.325, -0.065), (0.040, 0.305, 0.075), -10)
    fish(goods, (-0.160, 0.345, -0.110), (0.035, 0.335, 0.025), 5)
    fish(goods, (-0.205, 0.262, 0.045), (0.000, 0.220, 0.180), 0)
    jar(goods, (0.095, 0.165, 0.105), 0.060, 0.160, "coral")
    jar(goods, (0.180, 0.170, 0.015), 0.053, 0.165, "water")
    jar(goods, (-0.010, 0.190, -0.130), 0.050, 0.165, "water")
    jar(goods, (0.055, 0.180, 0.005), 0.030, 0.150, "seareed")
    goods.put("greenreed", lite_roll(0.030, 3.0, 0.007, 0.140, 2), at(0.120, 0.240, -0.055))
    for k, (x, z, y) in enumerate(((0.085, -0.140, 0.265), (0.160, -0.095, 0.245), (0.020, -0.075, 0.260))):
        goods.put("linen", lite_roll(0.034, 3.4, 0.008, 0.130, 6 + k), at(x, y, z) @ rot("X", 14) @ rot("Z", -6))
    weed = c.part("Weed")
    weed.move(0.55, 0.98, shift=(0, 0.125, 0), ease="lid")
    rng = random.Random(9)
    for k in range(9):
        x, z = -0.11 + 0.028 * (k % 4) + 0.12 * (k // 6), -0.13 + 0.02 * (k % 3)
        top = Vector((x + rng.uniform(-0.05, 0.03), 0.368 + rng.uniform(-0.035, 0.012), z + rng.uniform(-0.02, 0.01)))
        pts = [Vector((x, 0.16, z)), Vector((x, 0.16, z)).lerp(top, 0.55) + Vector((rng.uniform(-0.025, 0.025), 0, 0)), top]
        weed.put("greenfeather" if k % 3 else "mossrag", binder.ribbon(pts, 0.034, k, 0.2, 0.0016, (0, 0.1, 1), 9))
        for j in (3, 5, 7):
            q = Vector(wk.spline(pts, 10)[j])
            weed.put("greenfeather" if k % 3 else "mossrag", binder.ribbon([q, q + Vector(((-1) ** j * 0.030, 0.016, 0)), q + Vector(((-1) ** j * 0.050, 0.040, 0))], 0.018, k + j, 0.2, 0.0012, (0, 0.1, 1), 5))
    # Lid: a coiled disc, slightly domed, roped round; hinged on two cord loops.
    top, hinge_z = 0.350, -rim_r
    hinge = (0, top, hinge_z)
    lid = c.part("Lid", hinge)

    def crown(r):
        return top + 0.004 + 0.058 * max(0.0, 1 - (r / 0.262) ** 2)

    lid.put("bark", wk.lathe([(0, crown(0) - 0.014), (0.10, crown(0.10) - 0.016), (0.20, crown(0.20) - 0.016), (0.262, top - 0.004), (0.262, top + 0.006), (0.20, crown(0.20)), (0.10, crown(0.10)), (0, crown(0))], 44, 0.002))
    for k in range(9):
        r = 0.028 + 0.026 * k
        pts = [(r * math.cos(t), crown(r) + 0.003 + 0.002 * math.sin(14 * t + k), r * math.sin(t)) for t in (TAU * i / 28 for i in range(28))]
        lid.put("oak" if k % 2 else "bark", wk.sweep(pts, 0.012, 5, closed=True))
    edge = [(0.265 * math.cos(t), top + 0.006, 0.265 * math.sin(t)) for t in (TAU * i / 48 for i in range(48))]
    lid.put("ochrecord", wk.rope(edge, 0.019, 3, 0.12, 4, True))
    for k in range(5):
        r = 0.045 + 0.043 * k
        lid.put("oak", wk.sweep([(r * math.cos(t), crown(r) - 0.017, r * math.sin(t)) for t in (TAU * i / 32 for i in range(32))], 0.007, 4, closed=True))
    for a in (0.0, math.pi / 2):
        lid.put("hemp", wk.sweep([(0.25 * q * math.cos(a), crown(0.25 * abs(q)) - 0.025, 0.25 * q * math.sin(a)) for q in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)], 0.008, 6))
    across = [(-0.268, top + 0.012, 0.0)] + [(x, crown(abs(x)) + 0.020, 0.0) for x in (-0.18, -0.09, 0, 0.09, 0.18)] + [(0.268, top + 0.012, 0.0)]
    lid.put("hemp", wk.rope(wk.spline(across, 24), 0.013))
    lid.put("hemp", wk.pebble((0, crown(0) + 0.028, 0), (0.030, 0.020, 0.028), 3, 0.15, 3))
    lid.put("hemp", wk.torus((0, crown(0) + 0.028, 0), 0.026, 0.008, "X", 18, 6))
    for k, deg in enumerate((18, 162)):
        a = math.radians(deg)
        cork(lid, (0.270 * math.cos(a), top + 0.012, 0.270 * math.sin(a)), (-math.sin(a), 0, math.cos(a)), 0.026, 0.065, 8 + k)
    # A rope eye on the lid drops over a toggle on the rim.
    front = rim_r + 0.030
    lid.put("hemp", wk.sweep(wk.spline([(-0.014, top + 0.008, 0.265), (-0.016, 0.318, front + 0.012), (0, 0.276, front + 0.012), (0.016, 0.318, front + 0.012), (0.014, top + 0.008, 0.265)], 20), 0.006, 6))
    lid.move(0.34, 1.0, turn=(-128, 0, 0), ease="lid")
    toggle = c.part("Toggle", (0, 0.296, front + 0.012))
    toggle.put("oak", wk.lathe([(0, -0.036), (0.011, -0.034), (0.013, 0), (0.011, 0.034), (0, 0.036)], 12, 0.001), at(0, 0.296, front + 0.012) @ rot("Z", 90))
    toggle.move(0.0, 0.28, turn=(0, 0, 90)).move(0.24, 0.42, shift=(0, -0.022, 0.0))
    for x in (-0.085, 0.085):
        body.put("hemp", wk.torus((x, top - 0.012, hinge_z - 0.004), 0.022, 0.007, "X", 16, 6))
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        part = c.part(tier)
        for y in (0.018, 0.285):
            strap(part, [((_bask(y) + 0.024) * math.cos(t), y, (_bask(y) + 0.024) * math.sin(t)) for t in (TAU * i / 24 for i in range(25))],
                  lambda q: Vector((q.x, 0, q.z)).normalized(), 0.026, 0.004, 14, slot)
        for deg in (60, 120, 240, 300):
            a = math.radians(deg)
            strap(part, [((_bask(y) + 0.026) * math.cos(a), y, (_bask(y) + 0.026) * math.sin(a)) for y in (0.018, 0.10, 0.19, 0.285)],
                  Vector((math.cos(a), 0, math.sin(a))), 0.024, 0.004, 3, slot)
    return c


# ---------------------------------------------------------------- long case (boat hull)
HL, HH = 0.685, 0.250  # half length, height of the gunwale


def _beam(x):
    return 0.058 + 0.164 * max(0.0, 1 - abs(x / HL) ** 2.6) ** 0.8


def _keel(x):
    return 0.004 + 0.075 * abs(x / HL) ** 4


def _hull(x, f, side, off=0.0):
    """Planking: f from keel (0) to gunwale (1), `off` outwards."""
    z = _beam(x) * (0.50 + 0.50 * math.sin(f * math.pi / 2) ** 0.75) + off
    return (x, _keel(x) + (HH - _keel(x)) * f, side * z)


def _dome(x, a, off=0.0):
    """Lid: a from 0 (front edge) to pi (back edge)."""
    t = abs(x / HL)
    return (x, HH + 0.008 + (0.128 * (1 - 0.40 * t**4) + off) * max(0.0, math.sin(a)) ** 0.75, (_beam(x) + 0.004 + off) * math.cos(a))


def harpoon(p, tail, head):
    tail, head = Vector(tail), Vector(head)
    way = head - tail
    length = way.length
    m = wk.aim(way, tail)
    p.put("tarwood", wk.lathe([(0, 0.14), (0.017, 0.14), (0.019, length * 0.5), (0.017, length - 0.19), (0, length - 0.19)], 14, 0.002), m)
    # Barbed iron head, its flat towards the sky.
    flat = wk.aim(way, head) @ rot("Y", 90)
    barbed = [(0, 0.012), (0.020, -0.052), (0.066, -0.135), (0.026, -0.112), (0.033, -0.158), (0.008, -0.128), (-0.008, -0.128), (-0.033, -0.158), (-0.026, -0.112), (-0.066, -0.135), (-0.020, -0.052)]
    barbed = [(x * 1.28, y * 1.28 + 0.0) for x, y in barbed]
    p.put("slatesteel", wk.solid(barbed[::-1], 0.013, 0.004), flat)
    p.put("slatesteel", wk.solid([(0.006, -0.02), (0, 0.0), (-0.006, -0.02), (-0.006, -0.13), (0.006, -0.13)], 0.022, 0.006), flat)
    p.put("marshiron", wk.lathe([(0.012, -0.205), (0.020, -0.200), (0.015, -0.125), (0.008, -0.115)], 12, 0.001), wk.aim(way, head))
    # Foot fork.
    for s in (1, -1):
        p.put("slatesteel", wk.sweep(wk.spline([(0, 0.15, 0), (s * 0.010, 0.085, 0), (s * 0.032, 0.040, 0), (s * 0.040, 0.0, 0)], 12), lambda f: 0.009 * (1 - 0.8 * f), 7), wk.aim(way, tail) @ rot("Y", 90))
    p.put("marshiron", wk.lathe([(0.017, 0.12), (0.022, 0.128), (0.021, 0.165), (0.017, 0.17)], 12, 0.001), m)
    for y0, y1 in ((0.20, 0.33), (length - 0.30, length - 0.215)):
        p.put("jadesilk", wk.whipping(y0, y1, 0.0185, 0.0042), m)


@container
def long_case():
    """Hull-shaped case, 1.40 m: the hasp flips up, the keel lid swings back; a harpoon on
    straw and coiled line."""
    c = Container("narrows_long_case", 41, 1.6)
    body = c.part("Body")
    xs = lambda u, side: side * (-HL + 2 * HL * u)  # noqa: E731
    rng = random.Random(6)
    for side in (1, -1):
        for j in range(5):
            f0, f1 = j / 5, min(1.0, (j + 1) / 5 + 0.03)
            body.put("bark" if j in (1, 3) else "oak", surface(lambda u, v: _hull(xs(u, side), f0 + (f1 - f0) * v, side, 0.009 * (1 - v)), 30, 2, 0.017))
            line = [_hull(x, f0 + 0.11, side, 0.008) for x in (-HL + 2 * HL * i / 20 for i in range(21))]
            body.put("bark", wk.sweep(line[rng.randrange(0, 6):rng.randrange(13, 21)], 0.0022, 4))
        rim = [_hull(x, 1.0, side, -0.002) for x in (-HL + 2 * HL * i / 30 for i in range(31))]
        body.put("oak", wk.sweep(rim, 0.016, 8))
    body.put("tarwood", surface(lambda u, v: (-HL + 2 * HL * u, _keel(-HL + 2 * HL * u) + 0.004, (2 * v - 1) * _beam(-HL + 2 * HL * u) * 0.52), 24, 2, 0.012))
    for s in (1, -1):
        x = s * (HL - 0.006)
        end = [(_hull(x, f, 1)[2], _hull(x, f, 1)[1]) for f in (i / 8 for i in range(9))]
        outline = end + [(-z, y) for z, y in end[::-1]]
        body.put("oak", wk.solid(outline, 0.022, 0.004, matrix=at(x, 0, 0) @ rot("Y", 90)))
    # Verdigris: ribs, end caps, lock plate.
    for x in (-0.44, 0.02 - 0.25, 0.40):
        for side in (1, -1):
            strap(body, [_hull(x, f, side, 0.011) for f in (1.0, 0.8, 0.6, 0.4, 0.2, 0.0)],
                  lambda q: Vector((0, q.y - 0.20, q.z)).normalized(), 0.048, 0.0055, 3)
    for s in (1, -1):
        x = s * (HL + 0.012)
        for side in (1, -1):
            strap(body, [_hull(s * (HL - 0.085), 0.93, side, 0.013), _hull(s * (HL - 0.04), 0.93, side, 0.014), _hull(s * (HL + 0.002), 0.93, side, 0.010)],
                  Vector((s * 0.25, 0, side)).normalized(), 0.06, 0.006, 2)
        strap(body, [(x, _keel(HL) + 0.01, 0), (x, 0.16, 0), (x, HH + 0.008, 0)], Vector((s, 0, 0)), 0.075, 0.006, 3)
    lock_z = _beam(0.09) + 0.014
    body.put(VERDIGRIS, wk.solid([(-0.052, 0.228), (0.052, 0.228), (0.052, 0.158), (0.030, 0.150), (0.018, 0.128), (-0.018, 0.128), (-0.030, 0.150), (-0.052, 0.158)], 0.014, 0.003), at(0.09, 0, lock_z))
    body.put("pitch", wk.solid([(-0.005, 0.162), (0.005, 0.162), (0.005, 0.182), (0.010, 0.190), (0.006, 0.199), (-0.006, 0.199), (-0.010, 0.190), (-0.005, 0.182)], 0.004, 0.0005), at(0.09, 0, lock_z + 0.008))
    for x in (-0.036, 0.036):
        for y in (0.170, 0.214):
            body.put(VERDIGRIS, wk.rivet((0.09 + x, y, lock_z + 0.007), (0, 0, 1), 0.006))
    # Straw, line and the harpoon.
    body.put("reed", surface(lambda u, v: (-0.58 + 1.16 * u, 0.105 + 0.022 * math.sin(9 * u + 4 * v) * math.sin(3 * u), (1 - 2 * v) * -(_beam(-0.58 + 1.16 * u) * 0.72)), 24, 6, 0.02))
    for k in range(240):
        x = rng.uniform(-0.56, 0.56) if k % 3 else rng.uniform(-0.58, -0.22)
        z = rng.uniform(-0.8, 0.8) * _beam(x) * 0.80
        a, l = rng.uniform(-0.8, 0.8), rng.uniform(0.04, 0.075)
        y = 0.125 + rng.uniform(0, 0.050)
        d = Vector((math.cos(a) * l, rng.uniform(-0.018, 0.018), math.sin(a) * l * 0.55))
        mid = Vector((x, y + 0.012, z))
        body.put("reed" if k % 4 else "linden", wk.sweep([mid - d, mid, mid + d * 0.9], 0.0026, 3))
    for cx, cz, turns in ((0.24, 0.00, 3), (0.40, -0.02, 2)):
        pts = []
        for i in range(turns * 18 + 1):
            t = TAU * i / 18
            r = 0.095 - 0.006 * i / 18
            pts.append((cx + r * math.cos(t) * 1.25, 0.160 + 0.010 * i / 18 + 0.008 * math.sin(3 * t), cz + r * math.sin(t)))
        body.put("hemp", wk.rope(pts, 0.011, 2, 0.06, 5))
    tail, head = (-0.630, 0.248, 0.070), (0.612, 0.306, -0.058)
    harpoon(body, tail, head)
    body.put("hemp", wk.rope(wk.spline([(0.47, 0.262, -0.036), (0.49, 0.215, 0.040), (0.42, 0.190, 0.085), (0.31, 0.180, 0.080)], 20), 0.008, 2, 0.05, 5))
    # Lid.
    hinge = (0, HH + 0.006, -0.236)
    lid = c.part("Lid", hinge)
    cuts = (0.0, 0.14, 0.30, 0.44, 0.56, 0.70, 0.86, 1.0)
    for j, (a0, a1) in enumerate(zip(cuts, cuts[1:])):
        lid.put("oak" if j % 3 != 1 else "bark", surface(lambda u, v: _dome(-HL + 2 * HL * u, math.pi * (a0 + (a1 - a0 + 0.008) * v), 0.006 * (1 - v) if a0 < 0.5 else 0.006 * v), 30, 3, 0.015))
    for s in (1, -1):
        x = s * (HL - 0.006)
        outline = [(_dome(x, math.pi * i / 16)[2], _dome(x, math.pi * i / 16)[1]) for i in range(17)]
        lid.put("oak", wk.solid(outline, 0.022, 0.004, matrix=at(x, 0, 0) @ rot("Y", 90)))
    for a in (0.0, math.pi):
        lid.put("oak", wk.sweep([_dome(-HL + 2 * HL * i / 30, a) for i in range(31)], 0.010, 7))
    for x in (-0.44, -0.23, 0.40):
        strap(lid, [_dome(x, math.pi * i / 12, 0.010) for i in range(13)], lambda q: Vector((0, q.y - HH, q.z)).normalized(), 0.048, 0.0055, 5)
    for x in (-0.23, 0.40):
        body.put(VERDIGRIS, wk.box((x, HH - 0.022, -_beam(x) - 0.012), (0.05, 0.05, 0.012), 0.002))
        body.put("marshiron", wk.sweep([(x - 0.03, hinge[1], hinge[2]), (x + 0.03, hinge[1], hinge[2])], 0.009, 8))
        body.put(VERDIGRIS, wk.box((x, HH - 0.004, (-_beam(x) - 0.236) / 2), (0.028, 0.010, max(0.012, 0.236 - _beam(x))), 0.002))
    lid.move(0.28, 1.0, turn=(-108, 0, 0), ease="lid")
    front = _beam(0.09) + 0.020
    hasp = c.part("Hasp", (0.09, 0.272, front), "Lid")
    strap(hasp, [(0.09, 0.274, front - 0.002), (0.09, 0.235, front + 0.008), (0.09, 0.192, front + 0.006)], Vector((0, 0, 1)), 0.040, 0.005, 1)
    hasp.move(0.0, 0.26, turn=(-75, 0, 0))
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for side in (1, -1):
            for f in (0.12, 0.985):
                strap(low, [_hull(-HL + 2 * HL * i / 20, f, side, 0.019) for i in range(17)], Vector((0, 0, side)), 0.022, 0.004, 8, slot)
        for x in (-0.55, 0.19, 0.55):
            for side in (1, -1):
                strap(low, [_hull(x, f, side, 0.013) for f in (0.97, 0.7, 0.45, 0.2, 0.02)], lambda q: Vector((0, q.y - 0.20, q.z)).normalized(), 0.030, 0.004, 4, slot)
    return c


# ---------------------------------------------------------------- trunk
W, D, BH, LH = 0.90, 0.50, 0.310, 0.175


def _arch(x, a, off=0.0):
    return (x, BH + 0.012 + (LH + off) * max(0.0, math.sin(a)) ** 0.62, (D / 2 + off) * math.cos(a))


def _folded(p, centre, size, slot, seed, stripe=None, stripes=()):
    """Folded cloth: two soft leaves meeting in a round fold, with woven stripes over it."""
    x, y, z = centre
    sx, sy, sz = size
    p.put(slot, binder.soft_box((x, y - sy * 0.24, z), (sx, sy * 0.54, sz), 7, 0.0, seed, 14, 30))
    p.put(slot, binder.soft_box((x + 0.004, y + sy * 0.24, z - 0.004), (sx * 0.97, sy * 0.52, sz * 0.97), 7, 0.0, seed + 1, 14, 30))
    for dx, width in stripes:
        path = [(x + dx, y + sy * 0.49, z - sz * 0.46), (x + dx, y + sy * 0.505, z), (x + dx, y + sy * 0.49, z + sz * 0.40),
                (x + dx, y + sy * 0.36, z + sz * 0.49), (x + dx, y + sy * 0.10, z + sz * 0.49)]
        strap(p, path, lambda q: Vector((0, max(0.0, q.y - y - sy * 0.3), max(0.0, q.z - z - sz * 0.35))).normalized(), width, 0.0022, 0, stripe)


@container
def trunk():
    """Sea trunk, 0.90 m: upright planks in a frame, barrel lid. The toggle turns, the hasp
    lifts, the lid swings up and its two rope stays run out."""
    c = Container("narrows_trunk", 51, 1.8)
    body = c.part("Body")
    for side in (1, -1):
        for k in range(10):
            x = -0.3825 + 0.085 * k
            body.put("oak", binder.plank((x, BH / 2, side * (D / 2 - 0.022)), (0.082, BH - 0.05, 0.024), 60 + k + side, "Y", 3, 0.004))
        for k in range(5):
            z = -0.164 + 0.082 * k
            body.put("oak", binder.plank((side * (W / 2 - 0.022), BH / 2, z), (0.024, BH - 0.05, 0.079), 80 + k + side, "Y", 3, 0.004))
        for y in (0.030, BH - 0.028):
            body.put("oak", binder.plank((0, y, side * (D / 2 - 0.012)), (W - 0.04, 0.056, 0.032), 90 + side + int(y * 10), "X"))
            body.put("oak", binder.plank((side * (W / 2 - 0.012), y, 0), (0.032, 0.056, D - 0.04), 95 + side + int(y * 10), "Z"))
        for z in (1, -1):
            body.put("oak", binder.plank((side * (W / 2 - 0.022), BH / 2, z * (D / 2 - 0.022)), (0.054, BH, 0.054), 99 + side + z, "Y"))
    body.put("bark", wk.box((0, 0.045, 0), (W - 0.06, 0.03, D - 0.06), 0.003))
    body.put("bark", wk.box((0, 0.11, 0), (W - 0.09, 0.10, D - 0.09), 0.02))

    def corner(part, sx, y, sz, up, slot=VERDIGRIS):
        x, z = sx * (W / 2 + 0.008), sz * (D / 2 + 0.008)
        part.put(slot, wk.box((x - sx * 0.035, y, z), (0.082, 0.062, 0.010), 0.003))
        part.put(slot, wk.box((x, y, z - sz * 0.035), (0.010, 0.062, 0.082), 0.003))
        part.put(slot, wk.rivet((x - sx * 0.042, y, z + sz * 0.005), (0, 0, sz), 0.011))
        part.put(slot, wk.rivet((x + sx * 0.005, y, z - sz * 0.042), (sx, 0, 0), 0.011))

    for sx in (1, -1):
        for sz in (1, -1):
            corner(body, sx, 0.034, sz, 1)
            corner(body, sx, BH - 0.032, sz, -1)
    # Lock plate with its staple.
    front = D / 2 + 0.012
    body.put(VERDIGRIS, wk.box((0, BH - 0.055, front), (0.090, 0.090, 0.012), 0.004))
    for x in (-0.028, 0.028):
        for y in (-0.028, 0.028):
            body.put(VERDIGRIS, wk.rivet((x, BH - 0.055 + y, front + 0.007), (0, 0, 1), 0.007))
    body.put("marshiron", wk.torus((0, BH - 0.062, front + 0.018), 0.016, 0.005, "Y", 18, 7))
    body.put("hemp", wk.rope(wk.spline([(0.004, BH - 0.066, front + 0.022), (0.012, 0.16, front + 0.012), (-0.004, 0.06, front + 0.016), (0, 0.022, front + 0.014)], 18), 0.008, 2, 0.04, 5))
    peg = c.part("Toggle", (0, BH - 0.062, front + 0.038))
    peg.put("linden", wk.lathe([(0, -0.050), (0.012, -0.048), (0.015, 0), (0.012, 0.048), (0, 0.050)], 12, 0.0015), at(0, BH - 0.062, front + 0.038) @ rot("Z", 90))
    peg.put("hemp", wk.whipping(-0.009, 0.009, 0.0145, 0.003), at(0, BH - 0.062, front + 0.038) @ rot("Z", 90))
    peg.move(0.0, 0.20, turn=(0, 0, 90)).move(0.16, 0.30, shift=(0, -0.085, 0.004))
    # Contents.
    goods = c.part("Goods")
    _folded(goods, (-0.200, 0.195, 0.015), (0.36, 0.075, 0.37), "coralcloth", 11, "linen", ((0.09, 0.014),))
    _folded(goods, (-0.205, 0.268, 0.010), (0.36, 0.070, 0.36), "tealrag", 14, "coral", ((0.10, 0.020),))
    _folded(goods, (-0.205, 0.343, 0.000), (0.35, 0.078, 0.34), "linen", 17, "sailteal", ((-0.12, 0.045), (-0.035, 0.045), (0.05, 0.045), (0.13, 0.040)))
    _folded(goods, (0.200, 0.232, 0.030), (0.36, 0.140, 0.36), "tealrag", 19, "coral", ((0.07, 0.030),))
    roll = at(0.145, 0.338, 0.060) @ rot("Y", -24) @ rot("X", 90)
    goods.put("linen", lite_roll(0.050, 3.6, 0.013, 0.25, 5), roll)
    hat = at(0.135, 0.372, -0.078) @ rot("Z", 9) @ rot("X", 12)
    goods.put("greenhide", binder.turned([(0, 0), (0.085, 0.002), (0.150, -0.008), (0.156, 0.000), (0.150, 0.006), (0.092, 0.014), (0.080, 0.022), (0.072, 0.072), (0.050, 0.088), (0.022, 0.080), (0, 0.074)], 36, 3), hat)
    goods.put("mossrag", wk.ring_band(0.030, 0.012, 0.078, 0.004, 32), hat)
    goods.put("coral", binder.ribbon([(0.078, 0.035, 0.02), (0.092, 0.050, 0.03), (0.100, 0.030, 0.04)], 0.018, 3, 0.2, 0.002, (1, 0, 0)), hat)
    # Barrel lid.
    hinge = (0, BH + 0.008, -D / 2)
    lid = c.part("Lid", hinge)
    cuts = [i / 9 for i in range(10)]
    for j, (a0, a1) in enumerate(zip(cuts, cuts[1:])):
        lid.put("bark" if j in (2, 6) else "oak", surface(lambda u, v: _arch(-W / 2 + 0.012 + (W - 0.024) * u, math.pi * (a0 + 0.004 + (a1 - a0 - 0.006) * v), 0.0035 * math.sin(math.pi * v)), 14, 4, 0.022))
    lid.put("tarwood", surface(lambda u, v: _arch(W / 2 - 0.02 - (W - 0.04) * u, math.pi * (0.02 + 0.96 * v), -0.026), 6, 16, 0.004))
    for s in (1, -1):
        x = s * (W / 2 - 0.018)
        outline = [(_arch(x, math.pi * i / 18, -0.010)[2], _arch(x, math.pi * i / 18, -0.010)[1]) for i in range(19)]
        lid.put("bark", wk.solid(outline, 0.024, 0.004, matrix=at(x, 0, 0) @ rot("Y", 90)))
        lid.put("oak", wk.sweep([_arch(s * (W / 2 - 0.010), math.pi * i / 24, -0.006) for i in range(25)], 0.018, 8))
        for k in (-1, 0, 1):
            top = BH + 0.012 + LH * (0.80 if k else 0.94)
            lid.put("oak", wk.sweep([(s * (W / 2 - 0.003), BH + 0.02, k * 0.095), (s * (W / 2 - 0.003), top, k * 0.095)], 0.008, 6))
        for sz in (1, -1):
            strap(lid, [_arch(s * (W / 2 - 0.050), math.pi * (0.5 - sz * f), 0.012) for f in (0.5, 0.44, 0.38)],
                  lambda q: Vector((0, q.y - BH, q.z)).normalized(), 0.072, 0.006, 2)
    for z in (D / 2 - 0.016, -D / 2 + 0.016):
        lid.put("oak", binder.plank((0, BH + 0.020, z), (W - 0.03, 0.028, 0.034), 33, "X"))
    round_ = lambda q: Vector((0, q.y - BH, q.z)).normalized()  # noqa: E731
    strap(lid, [_arch(0, math.pi * i / 16, 0.012) for i in range(17)], round_, 0.078, 0.007, 6)
    hasp = c.part("Hasp", (0, BH + 0.030, D / 2 + 0.020), "Lid")
    hasp.put(VERDIGRIS, wk.solid([(-0.030, BH + 0.036), (0.030, BH + 0.036), (0.030, BH - 0.030), (0.020, BH - 0.040), (0.018, BH - 0.082), (-0.018, BH - 0.082), (-0.020, BH - 0.040), (-0.030, BH - 0.030)], 0.008, 0.002), at(0, 0, D / 2 + 0.028))
    hasp.put("marshiron", wk.sweep([(-0.038, BH + 0.032, D / 2 + 0.026), (0.038, BH + 0.032, D / 2 + 0.026)], 0.008, 8))
    hasp.put("pitch", wk.solid([(-0.004, BH - 0.020), (0.004, BH - 0.020), (0.004, BH + 0.001), (0.009, BH + 0.009), (0, BH + 0.016), (-0.009, BH + 0.009), (-0.004, BH + 0.001)], 0.004, 0.0005), at(0, 0, D / 2 + 0.033))
    hasp.move(0.14, 0.34, turn=(-70, 0, 0))
    lid.move(0.34, 1.0, turn=(-100, 0, 0), ease="lid")
    # Rope stays: over the lid to a wooden toggle, then down to a cleat on the rim.
    angle = 0.055 * math.pi
    for name, x in (("StayL", -0.315), ("StayR", 0.315)):
        lid.put("hemp", wk.rope([_arch(x, angle + (math.pi - angle - 0.3) * i / 24, 0.014) for i in range(25)], 0.0105, 2, 0.06, 5))
        knot = Vector(_arch(x, angle, 0.030))
        lid.put("linden", wk.lathe([(0, -0.050), (0.020, -0.048), (0.023, 0), (0.020, 0.048), (0, 0.050)], 14, 0.002), at(*knot) @ rot("Z", 90))
        lid.put("hemp", wk.pebble(knot + Vector((0, -0.024, 0.006)), (0.015, 0.015, 0.015), 4, 0.15, 2))
        foot = Vector((x, BH - 0.040, knot.z))
        body.put("linden", wk.box((x, foot.y - 0.006, (D / 2 + knot.z) / 2), (0.030, 0.040, knot.z - D / 2 + 0.012), 0.004))
        body.put("linden", wk.lathe([(0, -0.030), (0.011, -0.028), (0.013, 0), (0.011, 0.028), (0, 0.030)], 10, 0.0015), at(*foot) @ rot("Z", 90))
        closed = knot.y - 0.018 - foot.y
        stay = c.part(name, tuple(foot))
        stay.put("hemp", wk.rope([foot + Vector((0, closed * i / 40, 0)) for i in range(41)], 0.0095, 2, closed / 13, 5))
        _follow(stay, lid, foot, knot + Vector((0, -0.018, 0)))
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for y in (0.078, BH - 0.082):
            for side in (1, -1):
                for x0, x1 in ((-W / 2 - 0.004, -0.058), (0.058, W / 2 + 0.004)):
                    strap(low, [(x0, y, side * (D / 2 + 0.008)), (x1, y, side * (D / 2 + 0.008))], Vector((0, 0, side)), 0.028, 0.004, 5, slot)
                strap(low, [(side * (W / 2 + 0.008), y, -D / 2), (side * (W / 2 + 0.008), y, D / 2)], Vector((side, 0, 0)), 0.028, 0.004, 5, slot)
        for x in (-0.175, 0.175):
            for side in (1, -1):
                strap(low, [(x, 0.012, side * (D / 2 + 0.012)), (x, BH - 0.01, side * (D / 2 + 0.012))], Vector((0, 0, side)), 0.034, 0.004, 4, slot)
    return c


def _follow(stay, lid, foot, knot, steps=12):
    """Keys a straight rope, modelled upright from `foot`, so that its end stays on `knot`
    while the lid swings."""
    last_angle, last_length = 0.0, knot.y - foot.y
    t0 = lid.steps[0][0]
    for i in range(steps):
        a = t0 + (1 - t0) * i / steps
        b = t0 + (1 - t0) * (i + 1) / steps
        turn = pose(lid, b)[1]
        way = lid.pivot + Matrix.Rotation(math.radians(turn.x), 3, "X") @ (knot - lid.pivot) - foot
        angle, length = math.degrees(math.atan2(way.z, way.y)), math.hypot(way.y, way.z)
        stay.move(a, b, turn=(angle - last_angle, 0, 0), grow=(1, length / last_length, 1), ease="linear")
        last_angle, last_length = angle, length


# ---------------------------------------------------------------- casket
CW, CD, CB, CT, CH = 0.232, 0.196, 0.030, 0.128, 0.094  # width, depth, foot, rim, dome


def _round(a, k=1.0, off=0.0):
    """Plan of the casket: a rounded square, scaled by k and grown by off."""
    c, s = math.cos(a), math.sin(a)
    e = (abs(c) ** 3.6 + abs(s) ** 3.6) ** (-1 / 3.6)
    return (c * e * (CW / 2 * k + off), s * e * (CD / 2 * k + off))


def _wall(a, y, off=0.0):
    f = (y - CB) / (CT - CB)
    x, z = _round(a, 0.94 + 0.07 * math.sin(math.pi * min(1, max(0, f)) * 0.8), off)
    return (x, y, z)


def _cup(a, v, off=0.0, k=1.0):
    """Lid dome: v from the rim (0) to the crown (1)."""
    x, z = _round(a, max(1e-5, math.cos(v * math.pi / 2)) ** 0.62 * k, off)
    return (x, CT + 0.004 + (CH + off) * math.sin(v * math.pi / 2) * k, z)


def _wave(point, a0, a1, mid, rise, width):
    """Mother-of-pearl wave laid on a curved wall: a swell that rises and curls over."""
    span = a1 - a0

    def swell(u, v):
        curve = mid + rise * (-0.35 + 1.25 * u**2 + 0.18 * math.sin(u * math.pi * 2.6))
        w = width * (0.06 + 0.70 * u**0.8)
        return point(a0 + span * 0.66 * u, curve + (v - 0.5) * w)

    # The curl: a tapering hook turning back under the crest.
    top = mid + rise * (-0.35 + 1.25 + 0.18 * math.sin(math.pi * 2.6))
    reach = width * 1.15

    def curl(u, v):
        t = math.pi * 0.62 - u * math.pi * 1.75
        rr = reach * (1 - 0.55 * u)
        thick = width * 0.46 * (1 - 0.90 * u)
        q = rr + (v - 0.5) * thick
        return point(a0 + span * (0.64 + 0.34 * q / reach * math.cos(t)), top - reach * 0.55 + q * math.sin(t))

    out = surface(swell, 18, 3, 0.003)
    # The hook is mirrored when the wave runs the other way.
    return out.add(surface(curl if span < 0 else (lambda u, v: curl(u, 1 - v)), 24, 3, 0.0034))


@container
def casket():
    """Keepsake casket, 0.25 m: the wave latch turns, then the domed lid; a glass float in
    its cord net on a sea-green cushion."""
    c = Container("narrows_casket", 61, 1.5)
    body = c.part("Body")
    front = math.pi / 2  # +Z
    body.put("clay", surface(lambda u, v: _wall(-TAU * u, CB + (CT - CB) * v), 56, 7, 0.013, True))
    body.put("clay", wk.solid([(x, -z) for x, z in (_round(TAU * i / 40, 0.90) for i in range(40))], 0.016, 0.003), at(0, CB + 0.008, 0) @ rot("X", -90))
    for y, r in ((CB + 0.006, 0.0062), (CT - 0.004, 0.0068)):
        body.put("seareed", wk.sweep([_wall(TAU * i / 56, y, 0.002) for i in range(56)], r, 8, closed=True))
    body.put(VERDIGRIS, wk.sweep([_wall(TAU * i / 56, CB - 0.003, 0.0) for i in range(56)], 0.0065, 8, closed=True))
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        x, z = _round(a, 0.93)
        body.put(VERDIGRIS, wk.lathe([(0, 0), (0.016, 0.001), (0.019, 0.007), (0.010, 0.014), (0.014, 0.024), (0.017, 0.034), (0, 0.036)], 16, 0.0015), at(x, 0, z))
        body.put("clay", wk.sweep([_wall(a, y, 0.001) for y in (CB + 0.006, (CB + CT) / 2, CT - 0.006)], 0.0055, 7))
        body.put("linden", wk.sweep([_wall(a, y, 0.004) for y in (CB + 0.010, (CB + CT) / 2, CT - 0.010)], 0.0024, 5))
    body.put("feather", _wave(lambda a, y: _wall(a, y, 0.0035), front + 0.82, front - 0.62, CB + 0.040, 0.016, 0.020))
    body.put("seareed", _wave(lambda a, y: _wall(a, y, 0.0025), front + 0.70, front - 0.50, CB + 0.026, 0.008, 0.008))
    for side in (0.0, math.pi):
        body.put("feather", _wave(lambda a, y: _wall(a, y, 0.0035), side + 0.55, side - 0.45, CB + 0.042, 0.012, 0.016))
    body.put("tealrag", surface(lambda u, v: _wall(TAU * u, CB + 0.014 + (CT - CB - 0.018) * v, -0.0145), 48, 4, 0.002, True))
    body.put("sailteal", binder.soft_box((0, 0.082, 0), (CW - 0.040, 0.050, CD - 0.040), 3.5, 0.0, 4, 18, 40))
    body.put("sailteal", wk.torus((0, 0.107, 0), 0.058, 0.016, "Y", 32, 9))
    # The glass float in its knotted net.
    centre, r = Vector((0, 0.136, 0.004)), 0.058
    body.put("jade", wk.pebble(centre, (r, r * 0.97, r), 2, 0.0, 4))

    def globe(lat, lon):
        return centre + Vector((math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon))) * (r + 0.0022)

    tilt = Matrix.Rotation(math.radians(14), 3, "Z")
    lean = lambda p: centre + tilt @ (p - centre)  # noqa: E731
    for lat in (-0.35, 0.25, 0.82):
        body.put("hemp", wk.sweep([lean(globe(lat, TAU * i / 36)) for i in range(36)], 0.0028, 6, closed=True))
    for k in range(4):
        lon = k * math.pi / 4 + 0.35
        pts = [lean(globe(-0.9 + (math.pi + 1.8) * i / 30, lon)) for i in range(31)]
        body.put("hemp", wk.sweep(pts, 0.0028, 6))
        for lat in (-0.35, 0.25, 0.82):
            for way in (0, math.pi):
                body.put("hemp", wk.pebble(lean(globe(lat, lon + way)), (0.0054, 0.0054, 0.0054), k, 0.1, 1))
    # Lid.
    hinge = (0, CT + 0.003, -CD / 2 - 0.006)
    lid = c.part("Lid", hinge)
    lid.put("clay", surface(lambda u, v: _cup(-TAU * u, v), 56, 12, 0.011, True))
    lid.put("tealrag", surface(lambda u, v: _cup(TAU * u, v, -0.0125), 48, 9, 0.002, True))
    lid.put("seareed", wk.sweep([_cup(TAU * i / 56, 0.03, 0.001) for i in range(56)], 0.0072, 8, closed=True))
    lid.put("seareed", wk.sweep([_cup(TAU * i / 56, 0.22, 0.0005) for i in range(56)], 0.0030, 6, closed=True))
    on_lid = lambda a, v: _cup(a, v, 0.0035)  # noqa: E731
    lid.put("feather", _wave(on_lid, front + 0.95, front - 0.75, 0.46, 0.17, 0.24))
    lid.put("feather", _wave(on_lid, -front + 0.8, -front - 0.6, 0.45, 0.13, 0.18))
    lid.move(0.30, 1.0, turn=(-104, 0, 0), ease="lid")
    for x in (-0.05, 0.05):
        body.put(VERDIGRIS, wk.sweep([(x - 0.016, hinge[1], hinge[2]), (x + 0.016, hinge[1], hinge[2])], 0.0075, 10))
    # Wave-shaped latch over a small staple on the lid.
    face = _wall(front, CT - 0.010)[2] + 0.010
    lid.put(VERDIGRIS, wk.torus((0, CT + 0.016, face - 0.008), 0.008, 0.0032, "Y", 16, 7))
    latch = c.part("Latch", (0, CT - 0.012, face))
    latch.put(VERDIGRIS, wk.sweep(wk.spline([(0.0, CT - 0.016, face), (-0.004, CT + 0.004, face + 0.008), (0.002, CT + 0.020, face + 0.008), (0.014, CT + 0.024, face + 0.006)], 16), lambda f: 0.0058 * (1 - 0.45 * f), 8))
    latch.put("seareed", wk.pebble((0, CT - 0.012, face + 0.002), (0.011, 0.011, 0.006), 1, 0.0, 2))
    latch.move(0.0, 0.30, turn=(0, 0, 112))
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        low.put(slot, wk.sweep([_wall(TAU * i / 56, CT - 0.016, 0.004) for i in range(56)], 0.0042, 6, closed=True))
        low.put(slot, wk.sweep([_wall(TAU * i / 56, CB + 0.016, 0.004) for i in range(56)], 0.0042, 6, closed=True))
        for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
            strap(low, [_wall(a, y, 0.008) for y in (CB, (CB + CT) / 2, CT - 0.004)], Vector((math.cos(a), 0, math.sin(a))), 0.022, 0.003, 3, slot)
    return c


# ---------------------------------------------------------------- page case
PR = 0.108


def _seal(part, a0, a1, y, radius):
    """Dark amber wax seal pressed on the tube, between the angles a0..a1 of its face (no emblem)."""
    def point(u, v):
        a = a0 + (a1 - a0) * u
        r = radius * (1 + 0.07 * math.sin(7 * a + 1) + 0.05 * math.sin(3 * a)) * (0.03 + 0.97 * v)
        lift = 0.013 - 0.004 * math.exp(-((v - 0.45) / 0.14) ** 2) + 0.003 * math.exp(-((v - 0.74) / 0.10) ** 2)
        lift *= 1 - max(0.0, (v - 0.82) / 0.18) ** 2 * 0.85
        x, dy = r * math.cos(a), r * math.sin(a)
        turn = x / PR
        return ((PR + lift) * math.sin(turn), y + dy, (PR + lift) * math.cos(turn))

    part.put("resin", surface(point, 18, 9, 0.006))


@container
def page_case():
    """Upright page case, 0.60 m: the seal cracks, the cap lifts off and comes to rest beside
    it, the rolls slide out."""
    c = Container("narrows_page_case", 71, 2.0)
    body = c.part("Body")
    body.put("bark", wk.lathe([(0, 0.004), (PR, 0.004), (PR, 0.498), (PR - 0.012, 0.498), (PR - 0.012, 0.030), (0, 0.030)], 48, 0.002, wobble=0.0006))
    for k in range(14):
        a = TAU * (k + 0.5) / 14
        body.put("tarwood", wk.sweep([((PR + 0.0003) * math.cos(a + 0.012 * math.sin(k + y * 9)), y, (PR + 0.0003) * math.sin(a + 0.012 * math.sin(k + y * 9))) for y in (0.08, 0.18, 0.28, 0.36, 0.43)], 0.0016, 4))
    for y, half in ((0.046, 0.044), (0.455, 0.042)):
        body.put(VERDIGRIS, wk.ring_band(y, half, PR + 0.001, 0.007, 48, 10))
    body.put(VERDIGRIS, wk.torus((0, 0.497, 0), PR - 0.004, 0.0065, "Y", 48, 8))
    for s in (1, -1):
        x = s * (PR + 0.012)
        body.put("leather", wk.box((s * (PR + 0.005), 0.368, 0), (0.014, 0.056, 0.042), 0.004))
        body.put("bronze", wk.torus((x + s * 0.004, 0.335, 0), 0.020, 0.0048, "X", 20, 8))
        for y in (0.352, 0.384):
            body.put("bronze", wk.rivet((s * (PR + 0.013), y, 0), (s, 0, 0), 0.006))
    path = [(-PR - 0.018, 0.320, 0), (-0.168, 0.220, -0.008), (-0.175, 0.080, -0.040), (-0.140, 0.008, -0.095), (-0.040, 0.006, -0.200),
            (0.090, 0.006, -0.215), (0.190, 0.006, -0.155), (0.200, 0.010, -0.075), (0.170, 0.100, -0.035), (0.150, 0.230, -0.008), (PR + 0.018, 0.320, 0)]
    binder.belt(body, path, lambda q: Vector((q[0] * min(1.0, max(0.0, (q[1] - 0.02) / 0.09)), max(0.0, 1 - q[1] / 0.07) * 0.2, -0.001)).normalized(), 0.036, 0.006, "leather")
    for x, y, z in ((0.156, 0.19, -0.015), (-0.170, 0.20, -0.012)):
        body.put("bronze", wk.rivet((x + 0.006 * math.copysign(1, x), y, z), (x, 0, 0), 0.006))
    # Seal, in two halves that crack apart.
    for name, a0, a1, way in (("SealL", math.pi / 2, 3 * math.pi / 2, -1), ("SealR", -math.pi / 2, math.pi / 2, 1)):
        half = c.part(name, (0, 0.278, PR))
        _seal(half, a0, a1, 0.320, 0.044)
        half.move(0.02 + 0.03 * (way > 0), 0.20, shift=(way * 0.006, -0.004, 0.002), turn=(0, 0, -way * 9), ease="lid")
    # Rolls, a chart and two ties.
    for k, (x, z, r, length, lean) in enumerate(((-0.040, 0.022, 0.035, 0.415, 3.0), (0.038, 0.032, 0.031, 0.385, -3.0), (0.028, -0.038, 0.035, 0.435, -2.0))):
        foot = (x, 0.032, z)
        roll = c.part("Roll%d" % k, foot)
        m = at(x, 0.032 + length / 2, z)
        roll.put("parchment", lite_roll(r, 3.2, 0.0055, length, 3 + k), m)
        roll.put("hemp", wk.whipping(-0.010, 0.010, r * 1.03, 0.0028), at(x, 0.032 + length * 0.66, z))
        roll.put("linden", wk.lathe([(0, -length / 2 - 0.002), (r * 0.3, -length / 2), (r * 0.3, length / 2), (r * 0.45, length / 2 + 0.008), (0, length / 2 + 0.012)], 10, 0.001), m)
        t = 0.30 + 0.09 * k
        roll.move(t, t + 0.34, shift=(0, 0.172 - 0.018 * k, 0), ease="lid")
        roll.move(t + 0.26, t + 0.42, turn=(lean * (k == 2), 0, lean * (k != 2) * 0.9))
    chart = c.part("Chart", (-0.01, 0.032, -0.02))
    chart.put("parchment", surface(lambda u, v: (0.072 * math.cos(3.5 - 1.7 * u), 0.05 + (0.385 + 0.016 * math.sin(11 * u) - 0.02 * u) * v, 0.072 * math.sin(3.5 - 1.7 * u)), 14, 6, 0.002))
    chart.move(0.34, 0.72, shift=(0, 0.150, 0), ease="lid")
    # Cap.
    cap = c.part("Cap", (0, 0.500, 0))
    r = PR + 0.006
    cap.put("bark", wk.lathe([(0, 0.578), (0.050, 0.574), (0.088, 0.558), (PR - 0.001, 0.532), (PR + 0.001, 0.503), (PR - 0.010, 0.503), (PR - 0.016, 0.530), (0.060, 0.556), (0, 0.566)], 48, 0.0))
    cap.put(VERDIGRIS, wk.ring_band(0.520, 0.018, PR + 0.001, 0.007, 48, 10))

    def crown(u, v):
        a = -TAU * u
        rr = 0.043 * (1 + 0.07 * math.sin(6 * a) + 0.05 * math.sin(3 * a + 1)) * (1.0 - 0.97 * v)
        y = 0.578 - 0.022 * (rr / 0.05) ** 2
        y += 0.010 - 0.004 * math.exp(-((v - 0.5) / 0.14) ** 2) + 0.003 * math.exp(-((v - 0.22) / 0.1) ** 2) - 0.007 * max(0.0, 1 - v / 0.2)
        return (rr * math.cos(a), y, rr * math.sin(a))

    cap.put("resin", surface(crown, 36, 9, 0.008, True))
    cap.put("resin", wk.pebble((0, 0.586, 0), (0.008, 0.004, 0.008), 1, 0.0, 2))
    cap.move(0.14, 0.30, shift=(0, 0.150, 0))
    cap.move(0.26, 0.60, shift=(0.285, 0, 0.085), turn=(0, 0, -16))
    cap.move(0.38, 0.70, shift=(0, -0.624 + 0.008, 0), ease="drop")
    cap.move(0.70, 0.84, shift=(0, 0.012, 0), turn=(0, 0, 4)).move(0.84, 0.96, shift=(0, -0.012, 0), turn=(0, 0, -4))
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for y in (0.094, 0.408):
            low.put(slot, wk.ring_band(y, 0.012, PR, 0.006, 32))
            for k in range(12):
                a = TAU * k / 12
                low.put(slot, stud(((PR + 0.0055) * math.cos(a), y, (PR + 0.0055) * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.0045))
        for k in range(4):
            a = TAU * k / 4 + math.pi / 4
            strap(low, [((PR + 0.004) * math.cos(a), y, (PR + 0.004) * math.sin(a)) for y in (0.10, 0.25, 0.40)], Vector((math.cos(a), 0, math.sin(a))), 0.018, 0.004, 4, slot)
    return c
