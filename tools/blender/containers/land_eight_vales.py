"""Eight Vales, the terrace and cliff people (plates 00, 07, 08): navy cloth and red silk cord,
golden bamboo with grey strips, green lacquer with blue-grey iron, warm wood under blue roof tiles,
bronze bells. The cache is a chest hung under an eave over the void, brought down by a winch and
its counterweight.

Slot names that are also roles of regional_kit ("iron", "cord", "rope"...) are never used here:
Piece would remap them to the Stillmere finishes."""

import math
import random

from kit import TAU, Container, binder, surface, weapon_kit as wk
from mathutils import Matrix, Vector  # after kit: bpy brings it

CONTAINERS = {}
TIERS = (("floeiron", "Tier_iron"), ("copper", "Tier_copper"))


def container(fn):
    CONTAINERS["eight_vales_" + fn.__name__] = fn
    return fn


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(degrees, axis):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def stud(at, normal, r):
    """Small domed rivet, a quarter of the triangles of wk.rivet."""
    return wk.lathe([(r, -0.3 * r), (r, 0.1 * r), (0.62 * r, 0.55 * r), (0, 0.66 * r)], 8, 0.0).moved(wk.aim(normal, at))


def strap(p, path, up, width, thick, slot, count=14):
    """Leather strap along a smooth path (lighter than binder.belt)."""
    pts = wk.spline(path, count)
    ups = [up(q) for q in pts] if callable(up) else [up] * len(pts)
    section = [(s * width / 2, h * thick) for s, h in ((-1, 0), (-0.8, 1.0), (0.8, 1.0), (1, 0), (0.8, -0.3), (-0.8, -0.3))]
    p.put(slot, wk.sweep(pts, 1.0, section=section, up=ups))


def tube(points, radius, count=16, seg=6, **more):
    """Smooth cord through the points; the same `count` and `seg` give the same topology (morph)."""
    return wk.sweep(wk.spline(points, count), radius, seg, **more)


def band(p, slot, y, w, d, tall=0.03, thick=0.007, rivets=5, sides=("front", "back", "left", "right")):
    """Flat metal strip around a box of outer size w x d, riveted."""
    for name, centre, size, normal in (
        ("front", (0, y, d / 2 + thick / 2), (w + 2 * thick, tall, thick), (0, 0, 1)),
        ("back", (0, y, -d / 2 - thick / 2), (w + 2 * thick, tall, thick), (0, 0, -1)),
        ("left", (-w / 2 - thick / 2, y, 0), (thick, tall, d), (-1, 0, 0)),
        ("right", (w / 2 + thick / 2, y, 0), (thick, tall, d), (1, 0, 0)),
    ):
        if name not in sides:
            continue
        p.put(slot, wk.box(centre, size, 0.002, 1))
        span = w if normal[2] else d
        for k in range(rivets):
            s = span * (k / max(1, rivets - 1) - 0.5) * 0.86
            at = Vector(centre) + Vector(normal) * thick / 2 + Vector((s if normal[2] else 0, 0, 0 if normal[2] else s))
            p.put(slot, stud(tuple(at), normal, min(0.006, tall * 0.2)))


def corner(p, slot, x, y, z, size=0.06, thick=0.008):
    """Three plates hugging the corner of a box at (x, y, z); signs of x and z give the corner."""
    sx, sz = math.copysign(1, x), math.copysign(1, z)
    p.put(slot, wk.box((x - sx * size / 2, y, z + sz * thick / 2), (size, size, thick), 0.003, 1))
    p.put(slot, wk.box((x + sx * thick / 2, y, z - sz * size / 2), (thick, size, size), 0.003, 1))
    p.put(slot, wk.box((x + sx * thick / 2, y, z + sz * thick / 2), (thick * 1.6, size, thick * 1.6), 0.002, 1))
    p.put(slot, stud((x - sx * size * 0.6, y, z + sz * thick), (0, 0, sz), 0.0065))
    p.put(slot, stud((x + sx * thick, y, z - sz * size * 0.6), (sx, 0, 0), 0.0065))


def walls(p, slot, w, h, d, thick=0.024, courses=3, seed=1, floor=0.03):
    """Open plank box, its outer faces at +-w/2 and +-d/2, from y = 0 to h."""
    tall = h / courses
    for k in range(courses):
        y = tall * (k + 0.5)
        for s in (1, -1):
            p.put(slot, binder.plank((0, y, s * (d - thick) / 2), (w, tall - 0.002, thick), seed + 7 * k + s, "X", 2, 0.0025))
            p.put(slot, binder.plank((s * (w - thick) / 2, y, 0), (thick, tall - 0.002, d - 2 * thick), seed + 9 * k + s, "Z", 2, 0.0025))
    p.put(slot, wk.box((0, floor / 2 + 0.002, 0), (w - 2 * thick, floor, d - 2 * thick), 0.002, 1))


# ---------------------------------------------------------------- bundle
def _cloth(open_):
    def point(u, v):
        a = -TAU * u
        if open_:
            petal = max(0.0, math.cos(4 * a))
            r = 0.006 + v * (0.265 + 0.055 * petal**0.6 * v**3)
            y = 0.002 + 0.020 * v**6 * (1 - petal * 0.6) + 0.005 * v * (1 + math.sin(11 * a + 9 * v))
            return r * math.cos(a), y, r * math.sin(a)
        keys = ((0.0, 0.006, 0.0), (0.16, 0.105, 0.0), (0.27, 0.158, 0.022), (0.40, 0.176, 0.072), (0.52, 0.160, 0.128),
                (0.64, 0.108, 0.176), (0.74, 0.050, 0.203), (0.80, 0.036, 0.217), (0.87, 0.050, 0.236), (0.94, 0.082, 0.262), (1.0, 0.092, 0.268))
        for (v0, r0, y0), (v1, r1, y1) in zip(keys, keys[1:]):
            if v <= v1:
                f = (v - v0) / (v1 - v0)
                r, y = r0 + (r1 - r0) * f, y0 + (y1 - y0) * f
                break
        gather = math.exp(-(((v - 0.76) / 0.22) ** 2))
        ears = max(0.0, (v - 0.82) / 0.18)
        r *= 1 + (0.035 + 0.14 * gather) * math.cos(9 * a + 2 * math.sin(3 * a)) * min(1.0, v * 3) + 0.16 * ears * math.cos(2 * a) + 0.10 * ears
        y += 0.012 * ears * math.cos(5 * a + 1) - 0.010 * ears**4
        return r * math.cos(a), y, r * math.sin(a)

    return surface(point, 72, 32, 0.006)


def _knot(p, open_, tier=None):
    """Red cord around the neck, its knot and two tasselled ends (or, `tier`, their metal fittings)."""
    if open_:
        turns = [[(-0.19, 0.008, 0.36 + 0.022 * k), (-0.08, 0.008, 0.34 + 0.03 * k), (0.02, 0.008, 0.38 + 0.012 * k), (0.11, 0.008, 0.35 + 0.02 * k)] for k in (0, 1)]
        ends = [[(0.02, 0.009, 0.38), (0.09 * s + 0.05, 0.009, 0.415), (0.17 * s + 0.04, 0.012, 0.40)] for s in (-1, 1)]
    else:
        turns = []
        for k in (0, 1):
            y = 0.206 + 0.017 * k
            turns.append([(0.057 * math.sin(TAU * i / 8), y, 0.057 * math.cos(TAU * i / 8)) for i in range(9)])
        ends = [[(0.006 * s, 0.215, 0.064), (0.022 * s + 0.012, 0.170, 0.142), (0.040 * s + 0.018, 0.112, 0.190)] for s in (-1, 1)]
    if tier is None:
        for path in turns:
            p.put("redsilk", tube(path, 0.0095, 36, 8))
    for k, path in enumerate(ends):
        if tier is None:
            p.put("redsilk", tube(path, 0.0085, 16, 8))
        end = Vector(path[-1])
        m = T(*end)
        if open_:
            way = (end - Vector(path[-2])).normalized()
            m = m @ Vector((0, -1, 0)).rotation_difference(Vector((way.x, 0, way.z)).normalized()).to_matrix().to_4x4()
            m = T(0, 0.006, 0) @ m
        if tier is None:
            p.put("redsilk", wk.tassel((0, 0, 0), 0.085, 0.017, 18, 3 + k), m)
        else:
            p.put(tier, wk.torus((0, -0.012, 0), 0.0165, 0.004, "Y", 18, 6), m)
            p.put(tier, wk.lathe([(0, -0.006), (0.012, -0.004), (0.010, 0.006), (0, 0.008)], 12), m)
    # The knot itself: interlaced loops at the front of the neck.
    centre = Vector((0.02, 0.012, 0.37)) if open_ else Vector((0, 0.215, 0.066))
    for k in range(3):
        loop = []
        for i in range(9):
            a = TAU * i / 8
            q = Vector((0.030 * math.cos(a), 0.015 * math.sin(a), 0.007 * math.sin(2 * a)))
            q = R(60 * k - 60, "Z") @ q
            if open_:
                q = Vector((q.x * 1.9 + 0.02 * (k - 1), abs(q.z) * 0.3, q.y * 1.9))
            loop.append(tuple(centre + q))
        if tier is None:
            p.put("redsilk", tube(loop, 0.0078, 28, 7))
    if tier is not None:
        face = T(*(centre + Vector((0, 0.016 if open_ else 0, 0 if open_ else 0.016))))
        if open_:
            face = face @ R(-90, "X")
        p.put(tier, wk.lathe([(0, 0), (0.019, 0.001), (0.017, 0.006), (0.006, 0.009), (0, 0.010)], 16), face @ R(90, "X"))


@container
def bundle():
    """Navy cloth gathered under a red knot, 0.35 m: the knot slips off, the cloth opens flat."""
    c = Container("eight_vales_bundle", 21)
    cloth = c.part("Cloth")
    cloth.put("navycloth", _cloth(False))
    flat = c.part("_").piece.__class__("stillmere", 1).put("navycloth", _cloth(True))
    del c.parts["_"]
    cloth.morph(flat, 0.28, 1.0)
    knot = c.part("Knot")
    _knot(knot, False)
    loose = type(knot.piece)("stillmere", 1)
    _knot(loose, True)
    knot.morph(loose, 0.0, 0.46)
    # Coins with a square hole, two jade beads.
    coins = c.part("Coins")
    rng = random.Random(5)
    for i in range(46):
        layer = 0 if i < 26 else (1 if i < 39 else 2)
        reach = (0.088, 0.062, 0.032)[layer]
        r, a = reach * math.sqrt(rng.random()), rng.uniform(0, TAU)
        m = T(r * math.cos(a), 0.013 + 0.0072 * layer, r * math.sin(a)) @ R(rng.uniform(-9, 9), "X") @ R(rng.uniform(-9, 9), "Z") @ R(rng.uniform(0, 90), "Y")
        slot = ("brass", "brass", "bronze")[i % 3]
        coins.put(slot, wk.lathe([(0.005, -0.0024), (0.019, -0.0028), (0.022, 0), (0.019, 0.0030), (0.014, 0.0016), (0.005, 0.0024), (0.005, -0.0024)], 16, 0.0), m)
    for x, z in ((0.07, -0.05), (-0.065, 0.06)):
        coins.put("jade", wk.pebble((x, 0.028, z), (0.017, 0.016, 0.017), 4, 0.02, 3))
    for slot, tier in TIERS:
        low = c.part(tier)
        _knot(low, False, slot)
        target = type(low.piece)("stillmere", 1)
        _knot(target, True, slot)
        low.morph(target, 0.0, 0.46)
    return c


# ---------------------------------------------------------------- basket
def _oval(a, rx, rz, n=3.4):
    """Rounded square in plan, angle a from the front (+Z)."""
    s, c = math.sin(a), math.cos(a)
    e = (abs(s) ** n + abs(c) ** n) ** (-1 / n)
    return rx * s * e, rz * c * e


@container
def basket():
    """Carrying basket, 0.60 m with its rope shoulder straps: woven lid on a back hinge."""
    c = Container("eight_vales_basket", 31)
    body = c.part("Body")
    top, rows, stakes = 0.40, 9, 24

    def half(y):
        f = y / top
        return 0.165 + 0.052 * f, 0.150 + 0.048 * f

    def at(a, y, out=0.0):
        rx, rz = half(y)
        x, z = _oval(a, rx + out, rz + out)
        return x, y, z

    # Over-and-under weave: horizontal strips, gold and grey rows, around gold stakes.
    step = (top - 0.05) / rows
    flat = [(-step * 0.44, 0), (-step * 0.30, 0.0058), (step * 0.30, 0.0058), (step * 0.44, 0), (0, -0.003)]
    for j in range(rows):
        y = 0.028 + step * (j + 0.5)
        pts, ups = [], []
        for i in range(stakes * 4):
            a = TAU * i / (stakes * 4)
            wave = 0.0055 * math.cos(math.pi * (i / 4 + j))
            pts.append(at(a, y, wave))
            x, z = _oval(a, 1, 1)
            ups.append((x, 0, z))
        body.put("seareed" if j % 2 else "reed", wk.sweep(pts, 1.0, closed=True, section=flat, up=ups))
    for i in range(stakes):
        a = TAU * (i + 0.5) / stakes - TAU / stakes / 2
        x, z = _oval(a, 1, 1)
        path = [at(a, 0.012 + (top - 0.02) * k / 6, 0.001) for k in range(7)]
        across = Vector((z, 0, -x)).normalized()
        body.put("reed", wk.sweep(path, 0.0052 + 0.0008 * (i % 2), 5, up=[tuple(across)] * 7))
    # Inner wall and floor.
    body.put("linden", surface(lambda u, v: at(TAU * u, 0.015 + (top - 0.02) * v, -0.008), 36, 5, 0.008, True))
    body.put("linden", surface(lambda u, v: at(TAU * u, 0.022, -0.012 - (half(0)[1] - 0.016) * v), 48, 4, 0.01, True))
    for y, out, r, slot in ((0.016, 0.004, 0.016, "reed"), (top - 0.045, 0.011, 0.008, "greenreed"), (top - 0.066, 0.010, 0.0065, "greenreed"), (0.050, 0.009, 0.006, "greenreed")):
        body.put(slot, wk.sweep([at(TAU * i / 72, y, out) for i in range(48)], r, 6, closed=True))
    body.put("hemp", wk.rope([at(TAU * i / 48, top, 0.002) for i in range(48)], 0.019, seg=4, closed=True))
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        body.put("reed", tube([at(a, 0.015, 0.006), at(a, 0.20, 0.012), at(a, top - 0.02, 0.008)], 0.010, 12, 6))
    # Shoulder straps: braided rope, one hanging short on the left, one looping to the ground.
    left = [(-0.205, top - 0.01, 0.075), (-0.262, 0.30, 0.095), (-0.258, 0.17, 0.125), (-0.240, 0.105, 0.150)]
    body.put("hemp", wk.rope(wk.spline(left, 20), 0.016, seg=4))
    right = [(0.205, top - 0.01, 0.075), (0.250, 0.29, 0.105), (0.243, 0.16, 0.150), (0.228, 0.10, 0.165)]
    body.put("hemp", wk.rope(wk.spline(right, 20), 0.016, seg=4))
    loop = [(0.208, top - 0.03, -0.055), (0.285, 0.29, -0.05), (0.312, 0.11, -0.02), (0.282, 0.017, 0.04), (0.215, 0.017, 0.045), (0.175, 0.03, -0.01)]
    body.put("hemp", wk.rope(wk.spline(loop, 32), 0.016, seg=4))
    for x, y, z in ((-0.205, top - 0.035, 0.078), (0.205, top - 0.035, 0.078)):
        body.put("navycloth", wk.pebble((x * 1.05, y, z), (0.026, 0.028, 0.026), 3, 0.18, 2))
    for k, (x, z) in enumerate(((-0.243, 0.152), (0.231, 0.168))):
        for s, slot in ((-1, "navycloth" if k == 0 else "redsilk"), (1, "redsilk" if k == 0 else "navycloth")):
            body.put(slot, wk.pebble((x + 0.016 * s, 0.110, z), (0.019, 0.016, 0.019), 5 + s, 0.2, 2))
            body.put(slot, wk.tassel((x + 0.022 * s, 0.103, z + 0.004), 0.098, 0.019, 9, 7 + k + s))
    # Contents, on a layer of folded cloth.
    body.put("canvas", binder.soft_box((0, 0.250, 0), (0.335, 0.05, 0.300), 4, 0.0, 3, 14, 36))
    goods = c.part("Goods")
    loaded = type(goods.piece)("stillmere", 1)
    for k, (x, z) in enumerate(((0.015, -0.085), (0.015, -0.085), (0.02, -0.08))):
        for j in range(2 if k < 2 else 1):
            loaded.put("greenwood", wk.box((x + 0.052 * j - 0.03 + 0.006 * k, 0.375 + 0.038 * k, z), (0.092, 0.036, 0.075), 0.006, 2, R(4 * k - 4, "Y")))
    loaded.put("greenwood", wk.box((0.0, 0.318, -0.085), (0.13, 0.078, 0.078), 0.006, 2))
    jar = [(0, 0.27), (0.062, 0.272), (0.076, 0.31), (0.074, 0.385), (0.052, 0.418), (0.050, 0.425), (0, 0.425)]
    loaded.put("navyscale", wk.lathe(jar, 28), T(0.115, 0.0, 0.005))
    loaded.put("slatesteel", wk.lathe([(0, 0.424), (0.056, 0.424), (0.058, 0.442), (0.046, 0.452), (0, 0.454)], 24), T(0.115, 0.0, 0.005))
    loaded.put("redsilk", wk.torus((0.115, 0.418, 0.005), 0.054, 0.0055, "Y", 28, 6))
    for s in (-1, 1):
        loaded.put("redsilk", tube([(0.115, 0.418, 0.061), (0.115 + 0.012 * s, 0.39, 0.078), (0.115 + 0.022 * s, 0.355, 0.082)], 0.0045, 10, 6))
    pot = [(0, 0.27), (0.050, 0.272), (0.062, 0.31), (0.058, 0.37), (0.030, 0.395), (0.030, 0.405), (0.040, 0.408), (0.040, 0.425), (0, 0.427)]
    loaded.put("clay", wk.lathe(pot, 26), T(0.035, 0.005, 0.095))
    packet = T(-0.082, 0.352, 0.078) @ R(-24, "X") @ R(14, "Z")
    loaded.put("linen", binder.soft_box((0, 0, 0), (0.125, 0.135, 0.06), 5, 0.05, 8, 18, 36), packet)
    leaf = [(0, 0.030), (0.017, 0.006), (0.012, -0.016), (0, -0.028), (-0.012, -0.016), (-0.017, 0.006)]
    loaded.put("greenreed", wk.solid(leaf, 0.004, 0.001), packet @ T(0, 0, 0.0315))
    goods.take(loaded, T(0, -0.038, 0))
    goods.move(0.55, 0.92, shift=(0, 0.042, 0), ease="lid")
    rng = random.Random(8)
    foot = Vector((-0.105, 0.245, -0.03))
    sprigs = c.part("Herbs", tuple(foot))
    for i in range(38):
        lav = i % 4 == 0
        tip = Vector((-0.125 + rng.uniform(-0.035, 0.06) + (0.035 if lav else 0), 0.385 + rng.uniform(-0.028, 0.018) + (0.012 if lav else 0), -0.035 + rng.uniform(-0.035, 0.035)))
        mid = foot.lerp(tip, 0.55) + Vector((rng.uniform(-0.01, 0.01), 0, 0))
        sprigs.put("mossreed" if i % 2 else "greenreed", tube([tuple(foot), tuple(mid), tuple(tip)], 0.0024, 7, 4))
        for k in range(4):
            q = mid.lerp(tip, 0.28 + 0.23 * k)
            sprigs.put("plumcloth" if lav else ("greenreed" if k % 2 else "mossreed"), wk.pebble(tuple(q + Vector((rng.uniform(-0.008, 0.008), 0, rng.uniform(-0.008, 0.008)))), (0.0075, 0.012, 0.0075), i + k, 0.1, 1))
    for y in (0.350, 0.364):
        sprigs.put("hemp", wk.torus((-0.116, y, -0.032), 0.026, 0.006, "Y", 18, 5))
    sprigs.move(0.50, 1.0, grow=(1.25, 1.62, 1.25), ease="lid")
    # Toggle on the front of the rim.
    body.put("oak", wk.sweep([(-0.028, top - 0.028, 0.228), (0.028, top - 0.028, 0.228)], 0.008, 8))

    # Woven lid, hinged at the back, standing open.
    rz = half(top)[1]
    hinge = (0, top + 0.022, -rz - 0.004)
    lid = c.part("Lid", hinge)
    ly = top + 0.032

    def disc(a, f, lift=0.0):
        x, z = _oval(a, (half(top)[0] + 0.006) * f, (rz + 0.006) * f, 2.6)
        return x, ly + 0.018 * (1 - f * f) + lift, z

    lid.put("linden", surface(lambda u, v: disc(TAU * u, 1 - 0.97 * v, -0.008), 36, 4, 0.008, True))
    for k in range(9):
        f = 0.10 + k * 0.096
        n = 28 + 6 * k
        for face in (0.0, -0.016):
            path = [disc(TAU * i / n, f, face + 0.0028 * math.cos(math.pi * (i / 2 + k))) for i in range(n)]
            lid.put("reed" if k % 3 else "linden", wk.sweep(path, 0.0094, 4, closed=True))
    lid.put("hemp", wk.rope([disc(TAU * i / 48, 1.02) for i in range(48)], 0.017, seg=4, closed=True))
    lid.put("hemp", tube([disc(-0.10, 1.0), (-0.012, ly - 0.016, rz + 0.042), (0, ly - 0.055, rz + 0.037), (0.012, ly - 0.016, rz + 0.042), disc(0.10, 1.0)], 0.0055, 22, 6))
    for x in (-0.07, 0.07):
        lid.put("hemp", wk.torus((x, hinge[1], hinge[2] - 0.004), 0.016, 0.006, "X", 16, 6))
    lid.move(0.18, 1.0, turn=(-108, 0, 0), ease="lid")

    for slot, tier in TIERS:
        low = c.part(tier)
        for y, out, tall in ((0.040, 0.012, 0.028), (top - 0.092, 0.012, 0.022)):
            ups = [(_oval(TAU * i / 48, 1, 1)[0], 0, _oval(TAU * i / 48, 1, 1)[1]) for i in range(48)]
            sect = [(-tall / 2, 0), (-tall / 2, 0.005), (tall / 2, 0.005), (tall / 2, 0)]
            low.put(slot, wk.sweep([at(TAU * i / 48, y, out) for i in range(48)], 1.0, closed=True, section=sect, up=ups))
            for i in range(8):
                a = TAU * (i + 0.5) / 8
                x, z = _oval(a, 1, 1)
                low.put(slot, stud(at(a, y, out + 0.005), (x, 0, z), 0.0065))
        for i in range(4):
            a = TAU * (i + 0.5) / 4
            low.put(slot, tube([at(a, 0.030, 0.019), at(a, 0.17, 0.024), at(a, top - 0.10, 0.019)], 0.0085, 10, 6))
    return c


# ---------------------------------------------------------------- long case
def _polearm(p):
    """Hooked spear lying along +X, butt at x = 0, 1.26 long."""
    lay = R(-90, "Z")  # turned things: +Y to +X
    p.put("valewood", wk.lathe([(0, 0.03), (0.020, 0.033), (0.022, 0.96), (0, 0.962)], 14), lay)
    p.put("slatesteel", wk.lathe([(0, 0), (0.016, 0.004), (0.024, 0.02), (0.021, 0.075), (0, 0.078)], 14), lay)
    for a, b in ((0.30, 0.44), (0.62, 0.70)):
        for k in range(int((b - a) / 0.015)):
            p.put("navycloth", wk.torus((0, a + 0.015 * k, 0), 0.023, 0.0082, "Y", 16, 5), lay)
    for y in (0.29, 0.45, 0.61, 0.71, 0.93):
        p.put("brass", wk.lathe([(0, y - 0.012), (0.028, y - 0.012), (0.031, y), (0.028, y + 0.012), (0, y + 0.012)], 14), lay)
    p.put("slatesteel", wk.lathe([(0, 0.94), (0.022, 0.945), (0.026, 1.04), (0.015, 1.07), (0, 1.072)], 14), lay)
    point = [(1.06, -0.012), (1.12, -0.048), (1.135, -0.020), (1.26, 0.0), (1.135, 0.020), (1.12, 0.048), (1.06, 0.012)]
    flat = R(90, "X")
    p.put("marshsteel", wk.solid([(x, y * 1.2) for x, y in point], 0.014, 0.004), flat)
    p.put("steel", wk.sweep([(1.055, 0, 0), (1.14, 0, 0), (1.235, 0, 0)], lambda f: 0.0095 * (1 - 0.8 * f), 6))
    hook = [(1.03, 0.018), (1.075, 0.055), (1.085, 0.11), (1.055, 0.155), (1.005, 0.175), (1.040, 0.135), (1.050, 0.095), (1.030, 0.052), (0.995, 0.018)]
    p.put("slatesteel", wk.solid([(1.02 + (x - 1.02) * 1.3, -z * 1.3) for x, z in hook][::-1], 0.014, 0.004), flat)


@container
def long_case():
    """Weapon case, 1.40 x 0.40 m: green lacquer, blue-grey iron, upturned eave ends on the lid;
    the hasp flips up, the lid stays open and the spear rises to rest on the end wall."""
    c = Container("eight_vales_long_case", 41, seconds=1.8)
    w, h, d = 1.32, 0.24, 0.40
    body = c.part("Body")
    walls(body, "jadecloth", w, h, d, 0.024, 3, 11)
    for x in (-1, 1):
        for z in (-1, 1):
            body.put("greenwood", wk.box((x * (w / 2 - 0.022), h / 2, z * (d / 2 - 0.022)), (0.052, h + 0.004, 0.052), 0.006, 2))
            corner(body, "floeiron", x * w / 2, 0.036, z * d / 2, 0.072)
            corner(body, "floeiron", x * w / 2, h - 0.034, z * d / 2, 0.066)
    for z in (-1, 1):
        for y in (0.012, h - 0.010):
            body.put("greenwood", wk.box((0, y, z * (d / 2 + 0.004)), (w, 0.022, 0.010), 0.003, 1))
        for x in (-0.40, 0.40):
            body.put("floeiron", wk.box((x, h / 2, z * (d / 2 + 0.007)), (0.052, h + 0.006, 0.010), 0.003, 1))
            for y in (0.03, h / 2, h - 0.03):
                body.put("floeiron", stud((x, y, z * (d / 2 + 0.012)), (0, 0, z), 0.008))
    plate = [(-0.035, 0.05), (0.035, 0.05), (0.035, -0.02), (0.018, -0.05), (-0.018, -0.05), (-0.035, -0.02)]
    body.put("floeiron", wk.solid(plate, 0.008, 0.002), T(0, h - 0.07, d / 2 + 0.006))
    body.put("slatesteel", wk.torus((0, h - 0.06, d / 2 + 0.018), 0.013, 0.0045, "X", 16, 6))
    for s in (-1, 1):
        body.put("floeiron", tube([(s * (w / 2 + 0.010), 0.15, 0.06), (s * (w / 2 + 0.034), 0.115, 0.035), (s * (w / 2 + 0.034), 0.115, -0.035), (s * (w / 2 + 0.010), 0.15, -0.06)], 0.008, 20, 7))
    # Straw bed.
    rng = random.Random(9)
    body.put("reed", binder.soft_box((0, 0.068, 0), (w - 0.14, 0.080, d - 0.13), 6, 0.0, 2, 12, 40))
    for i in range(430):
        x, z = rng.uniform(-w / 2 + 0.09, w / 2 - 0.09), rng.uniform(-d / 2 + 0.05, d / 2 - 0.05)
        y = 0.094 + rng.uniform(0, 0.046)
        a = rng.gauss(0, 0.6)
        length = rng.uniform(0.06, 0.13)
        dx, dz = math.cos(a) * length / 2, math.sin(a) * length / 2
        lim = d / 2 - 0.032
        path = [(max(-w / 2 + 0.03, x - dx), y - 0.006, max(-lim, min(lim, z - dz))), (x, y + 0.004, z), (min(w / 2 - 0.03, x + dx), y + rng.uniform(-0.008, 0.012), max(-lim, min(lim, z + dz)))]
        body.put("reed" if i % 4 else "linden", wk.sweep(path, 0.0028, 3))
    # The spear, flat inside while closed.
    butt = (-0.628, 0.185, 0.02)
    arm = c.part("Spear", butt)
    spear = type(arm.piece)("stillmere", 1)
    _polearm(spear)
    arm.take(spear, T(*butt))
    # Lifted out of the straw, slid past the end wall and laid across it.
    arm.move(0.50, 0.68, shift=(0, 0.11, 0)).move(0.54, 0.78, turn=(-55, 7, 8.2))
    arm.move(0.60, 0.86, shift=(0.40, 0, -0.01)).move(0.82, 1.0, shift=(0, -0.172, 0), ease="drop")
    # Lid: shallow box with the eave ends, hinged on the back edge.
    hinge = (0, h + 0.002, -d / 2 - 0.004)
    lid = c.part("Lid", hinge)
    lh, y0 = 0.112, h + 0.004
    for z in (-1, 1):
        lid.put("jadecloth", binder.plank((0, y0 + 0.048, z * (d / 2 - 0.012)), (w - 0.02, 0.092, 0.024), 40 + z, "X", 2))
        lid.put("greenwood", wk.box((0, y0 + 0.010, z * (d / 2 + 0.002)), (w, 0.020, 0.008), 0.002, 1))
    for x in (-1, 1):
        lid.put("jadecloth", binder.plank((x * (w / 2 - 0.012), y0 + 0.048, 0), (0.024, 0.092, d - 0.045), 44 + x, "Z", 2))
    for k in range(4):
        lid.put("jadecloth", binder.plank((0, y0 + lh - 0.012, -d / 2 + (k + 0.5) * d / 4), (w, 0.022, d / 4 - 0.002), 50 + k, "X", 2))
    for x in (-1, 1):
        for z in (-1, 1):
            lid.put("greenwood", wk.box((x * (w / 2 - 0.020), y0 + lh / 2, z * (d / 2 - 0.020)), (0.048, lh, 0.048), 0.007, 2))
            corner(lid, "floeiron", x * w / 2, y0 + 0.030, z * d / 2, 0.056)
    for x in (-0.40, 0.40):
        for z in (-1, 1):
            lid.put("floeiron", wk.box((x, y0 + lh / 2, z * (d / 2 + 0.004)), (0.052, lh, 0.010), 0.003, 1))
            lid.put("floeiron", stud((x, y0 + lh * 0.55, z * (d / 2 + 0.009)), (0, 0, z), 0.008))
        lid.put("floeiron", wk.box((x, y0 + lh + 0.002, 0), (0.052, 0.008, d + 0.016), 0.003, 1))
        lid.put("brass", wk.box((x, y0 + 0.012, -d / 2 - 0.008), (0.080, 0.040, 0.008), 0.002, 1))
    eave = [(0.0, 0.0), (0.105, 0.004), (0.150, 0.022), (0.172, 0.056), (0.135, 0.040), (0.098, 0.033), (0.0, 0.032)]
    for x in (-1, 1):
        outline = [(x * (u + w / 2 - 0.157), v) for u, v in eave]
        outline = outline if x > 0 else outline[::-1]
        lid.put("floeiron", wk.solid(outline, d + 0.055, 0.007), T(0, y0 + lh - 0.008, 0))
        for k in range(3):
            z = -d / 2 + 0.06 + k * (d - 0.12) / 2
            lid.put("slatesteel", tube([(x * (w / 2 - 0.145), y0 + lh + 0.027, z), (x * (w / 2 - 0.025), y0 + lh + 0.028, z), (x * (w / 2 + 0.008), y0 + lh + 0.048, z)], 0.011, 10, 7))
    lid.move(0.20, 0.72, turn=(-104, 0, 0), ease="lid")
    hasp = c.part("Hasp", (0, y0 + 0.02, d / 2 + 0.016), "Lid")
    tongue = [(-0.022, 0.012), (0.022, 0.012), (0.022, -0.075), (0.010, -0.092), (-0.010, -0.092), (-0.022, -0.075)]
    hasp.put("slatesteel", wk.solid(tongue, 0.006, 0.0015), T(0, y0 + 0.02, d / 2 + 0.028))
    hasp.put("floeiron", wk.sweep([(-0.028, y0 + 0.03, d / 2 + 0.016), (0.028, y0 + 0.03, d / 2 + 0.016)], 0.009, 8))
    hasp.move(0.0, 0.2, turn=(-95, 0, 0)).move(0.3, 0.72, turn=(95, 0, 0))
    for slot, tier in TIERS:
        low = c.part(tier)
        for x in (-0.59, -0.22, 0.22, 0.59):
            low.put(slot, wk.box((x, h / 2, d / 2 + 0.008), (0.026, h - 0.05, 0.008), 0.002, 1))
            for y in (0.06, h - 0.06):
                low.put(slot, stud((x, y, d / 2 + 0.012), (0, 0, 1), 0.0075))
        band(low, slot, 0.082, w, d, 0.022, 0.008, 4)
        band(low, slot, h - 0.078, w, d, 0.022, 0.008, 4)
    return c


# ---------------------------------------------------------------- trunk
def _quilt(p, slot, centre, size, seed, stitch):
    """Folded padded cloth with its quilting seams."""
    x, y, z = centre
    w, t, d = size
    p.put(slot, binder.soft_box(centre, size, 5, 0.0, seed, 14, 40))
    for k in range(-1, 2):
        u = k * w * 0.24
        p.put(stitch, tube([(x + u, y + t * 0.40, z - d * 0.42), (x + u, y + t * 0.505, z), (x + u, y + t * 0.40, z + d * 0.42), (x + u, y, z + d * 0.505)], 0.0024, 14, 4))
    for k in (-1, 1):
        v = k * d * 0.18
        p.put(stitch, tube([(x - w * 0.43, y + t * 0.40, z + v), (x, y + t * 0.505, z + v), (x + w * 0.43, y + t * 0.40, z + v)], 0.0024, 12, 4))
    p.put(stitch, tube([(x - w * 0.46, y, z + d * 0.49), (x, y, z + d * 0.515), (x + w * 0.46, y, z + d * 0.49)], 0.003, 12, 4))


@container
def trunk():
    """Clothes trunk, 0.90 m: warm wood framed in vermilion, barrel lid of blue roof tiles; the two
    strap tongues jump out of their buckles, then the lid swings back."""
    c = Container("eight_vales_trunk", 51, seconds=1.7)
    w, h, d, rise = 0.82, 0.24, 0.46, 0.185
    body = c.part("Body")
    walls(body, "oak", w, h, d, 0.026, 3, 61)
    for z in (-1, 1):
        for y in (0.020, h - 0.014):
            body.put("vermilion", wk.box((0, y, z * (d / 2 + 0.004)), (w, 0.036, 0.012), 0.004, 2))
            body.put("vermilion", wk.box((z * (w / 2 + 0.004), y, 0), (0.012, 0.036, d), 0.004, 2))
        for x in (-1, 1):
            body.put("vermilion", wk.box((x * (w / 2 - 0.012), h / 2, z * (d / 2 - 0.012)), (0.040, h + 0.004, 0.040), 0.006, 2))
            for y in (0.026, h - 0.022):
                corner(body, "floeiron", x * w / 2, y, z * d / 2, 0.046)
    for x in (-0.23, 0.23):
        for z in (-1, 1):
            strap(body, [(x, 0.012, z * (d / 2 + 0.012)), (x, h / 2, z * (d / 2 + 0.012)), (x, h - 0.075, z * (d / 2 + 0.012))], (0, 0, z), 0.052, 0.006, "vermilion")
        binder.buckle(body, T(x, h - 0.082, d / 2 + 0.024), 0.066, 0.058, "slatesteel")
        body.put("floeiron", stud((x, 0.05, d / 2 + 0.019), (0, 0, 1), 0.01))
    plate = [(-0.05, 0.022), (0.05, 0.022), (0.04, -0.012), (0.018, -0.018), (0, -0.038), (-0.018, -0.018), (-0.04, -0.012)]
    body.put("floeiron", wk.solid(plate, 0.008, 0.002), T(0, h - 0.038, d / 2 + 0.013))
    body.put("pitch", wk.lathe([(0, 0), (0.008, 0), (0.008, 0.002), (0, 0.003)], 12), T(0, h - 0.042, d / 2 + 0.016) @ R(90, "X"))
    for s in (-1, 1):
        body.put("slatesteel", tube([(s * (w / 2 + 0.012), 0.155, 0.065), (s * (w / 2 + 0.032), 0.110, 0.040), (s * (w / 2 + 0.032), 0.110, -0.040), (s * (w / 2 + 0.012), 0.155, -0.065)], 0.008, 20, 7))
    # Folded quilts: red, navy and jade on the left, cream on the right.
    body.put("canvas", wk.box((0, 0.055, 0), (w - 0.07, 0.05, d - 0.07), 0.01, 2))
    _quilt(body, "redsilk", (-0.18, 0.112, 0.008), (0.37, 0.064, 0.36), 3, "oxblood")
    _quilt(body, "navycloth", (-0.185, 0.176, -0.004), (0.36, 0.066, 0.345), 5, "slatesteel")
    _quilt(body, "jadecloth", (-0.18, 0.244, -0.01), (0.34, 0.072, 0.32), 7, "jadesilk")
    body.put("goldthread", tube([(-0.265, 0.236, 0.150), (-0.255, 0.278, 0.118), (-0.215, 0.285, -0.01), (-0.175, 0.278, -0.135), (-0.165, 0.240, -0.172)], 0.008, 20, 6))
    body.put("goldthread", tube([(-0.235, 0.236, 0.152), (-0.225, 0.279, 0.120), (-0.185, 0.286, -0.01), (-0.145, 0.279, -0.135), (-0.135, 0.240, -0.172)], 0.008, 20, 6))
    _quilt(body, "linen", (0.195, 0.135, 0.01), (0.35, 0.105, 0.36), 9, "parchment")
    _quilt(body, "linen", (0.19, 0.228, 0.0), (0.33, 0.080, 0.34), 11, "parchment")

    hinge = (0, h + 0.004, -d / 2 - 0.006)
    lid = c.part("Lid", hinge)
    y0 = h + 0.006

    def arc(a, out=0.0):
        """Section of the barrel lid, a from 0 (front edge) to pi (back edge): (y, z)."""
        return y0 + (rise + out) * math.sin(a) ** 0.75 if 0 < a < math.pi else y0, (d / 2 + out) * math.cos(a)

    lid.put("oak", surface(lambda u, v: (-w / 2 + w * u, *arc(math.pi * v, -0.004)), 6, 24, 0.016))
    for side in (-1, 1):
        outline = [(-z, y - y0) for y, z in (arc(math.pi * j / 24) for j in range(25))]
        lid.put("oak", wk.solid(outline, 0.028, 0.004), T(side * (w / 2 - 0.014), y0, 0) @ R(90, "Y"))
        rim = [(side * (w / 2 + 0.002), *arc(math.pi * j / 24, -0.008)) for j in range(25)]
        strap(lid, rim, lambda q: (side, 0, 0), 0.030, 0.006, "vermilion", 22)
    for z in (-1, 1):
        lid.put("vermilion", wk.box((0, y0 + 0.014, z * (d / 2 + 0.002)), (w + 0.01, 0.030, 0.014), 0.004, 2))
    # Roof tiles: columns of round covers over flat pans, in three overlapping courses.
    columns = 10
    pitch = (w + 0.01) / columns
    half_round = [(math.cos(math.pi * k / 7) * 0.031, math.sin(math.pi * k / 7) * 0.026 - 0.007) for k in range(8)]
    pan = [(pitch * 0.5, 0.007), (pitch * 0.25, 0.002), (-pitch * 0.25, 0.002), (-pitch * 0.5, 0.007), (-pitch * 0.5, -0.005), (pitch * 0.5, -0.005)]
    for i in range(columns):
        x = -(w + 0.01) / 2 + pitch * (i + 0.5)
        for k, (a0, a1) in enumerate(((0.16, 1.14), (1.06, 2.08), (2.00, 2.98))):
            angles = [a0 + (a1 - a0) * j / 8 for j in range(9)]
            for section, out, slot in ((pan, 0.005, "slate"), (half_round[::-1], 0.019, "floeiron" if (i + k) % 4 == 0 else "slate")):
                pts, ups = [], []
                for j, a in enumerate(angles):
                    y, z = arc(a, out + 0.006 * (1 - j / 8 if a < math.pi / 2 else j / 8))
                    pts.append((x, y, z))
                    ups.append((0, math.sin(a) / rise, math.cos(a) / (d / 2)))
                lid.put(slot, wk.sweep(pts, 1.0, section=section, up=ups))
    ridge = [(-w / 2 - 0.004, y0 + rise + 0.036, 0), (w / 2 + 0.004, y0 + rise + 0.036, 0)]
    lid.put("slate", wk.sweep(ridge, 0.020, 10))
    for x in (-w / 2 - 0.004, w / 2 + 0.004):
        lid.put("floeiron", wk.pebble((x, y0 + rise + 0.036, 0), (0.022, 0.028, 0.028), 2, 0.05, 2))
    for x in (-0.23, 0.23):
        path = [(x, *arc(0.02 + (math.pi - 0.04) * j / 24, 0.046)) for j in range(25)]
        strap(lid, path, lambda q: (0, (q[1] - y0) / rise**2, q[2] / (d / 2) ** 2), 0.054, 0.007, "vermilion", 24)
        for a in (0.55, 1.25, math.pi - 0.7):
            y, z = arc(a, 0.056)
            lid.put("slatesteel", stud((x, y, z), (0, math.sin(a), math.cos(a)), 0.01))
    for x in (0.0,):
        for z in (-1, 1):
            lid.put("floeiron", wk.solid(plate, 0.008, 0.002), T(x, y0 + 0.020, z * (d / 2 + 0.014)))
    lid.move(0.34, 1.0, turn=(-74, 0, 0), ease="lid")
    # Strap tongues, carried by the lid: they spring out of the buckles and then hang.
    for x in (-0.23, 0.23):
        side = "L" if x < 0 else "R"
        pivot = (x, y0 + 0.045, d / 2 + 0.040)
        flap = c.part("Tongue" + side, pivot, "Lid")
        front = d / 2
        worn = [(y0 + 0.048, front + 0.040), (y0 - 0.03, front + 0.030), (h - 0.082, front + 0.038), (h - 0.135, front + 0.030)]
        # Draped over the lip of the open lid: given as seen in the world, brought back into the lid.
        back = T(*hinge) @ R(74, "X") @ T(*(-Vector(hinge)))
        draped = [tuple(back @ Vector((x, y, z))) for y, z in ((0.742, -0.140), (0.734, -0.092), (0.680, -0.074), (0.575, -0.078))]
        hung = type(flap.piece)("stillmere", 1)
        for piece, path, spots in (
            (flap, [(x, y, z) for y, z in worn], [((x, y0 + 0.02, front + 0.043), (0, 0, 1)), ((x, y0 - 0.016, front + 0.040), (0, 0, 1))]),
            (hung, draped, [(tuple(back @ Vector((x, 0.690, -0.066))), tuple(back.to_3x3() @ Vector((0, 0, 1)))), (tuple(back @ Vector((x, 0.630, -0.068))), tuple(back.to_3x3() @ Vector((0, 0, 1))))]),
        ):
            strap(piece, path, tuple(back.to_3x3() @ Vector((0, 0, 1))) if piece is hung else (0, 0, 1), 0.046, 0.006, "vermilion")
            piece.put("slatesteel", stud(spots[0][0], spots[0][1], 0.01))
            piece.put("slatesteel", stud(spots[1][0], spots[1][1], 0.008))
        start = 0.0 if x < 0 else 0.07
        flap.move(start, start + 0.24, turn=(-48, 0, 0)).move(0.36, 0.80, turn=(48, 0, 0))
        flap.morph(hung, 0.40, 1.0)
    for slot, tier in TIERS:
        low = c.part(tier)
        band(low, slot, 0.062, w, d, 0.022, 0.010, 4)
        band(low, slot, h - 0.062, w, d, 0.022, 0.010, 4, ("back", "left", "right"))
        for x in (-0.33, -0.11, 0.11, 0.33):
            low.put(slot, wk.box((x, h / 2 + 0.004, d / 2 + 0.008), (0.028, h - 0.075, 0.010), 0.003, 1))
            low.put(slot, stud((x, h / 2, d / 2 + 0.013), (0, 0, 1), 0.008))
    return c


# ---------------------------------------------------------------- casket
@container
def casket():
    """Round wooden keepsake box, 0.25 m, with a notched rim: the red loop slips off, the lid lifts
    and the little wind chime under it swings free."""
    c = Container("eight_vales_casket", 61, seconds=1.8)
    r, wall = 0.121, 0.016
    top, crown = 0.112, 0.134
    body = c.part("Body")
    body.put("oak", wk.lathe([(0, 0), (r - 0.006, 0), (r, 0.008), (r - 0.002, top), (r - wall, top), (r - wall, 0.014), (0, 0.014)], 56, 0.0015))
    for y in (0.012, 0.046, 0.088):
        body.put("valewood", wk.torus((0, y, 0), r - 0.0005, 0.0042, "Y", 56, 6))
    for i in range(12):
        a = TAU * i / 12 + TAU / 24
        m = R(math.degrees(a), "Y")
        body.put("oak", wk.box((0, (top + crown) / 2 - 0.001, r - wall / 2 - 0.001), (0.040, crown - top + 0.002, wall), 0.003, 2), m)
    star = [((0.012 if i % 2 == 0 else 0.0055) * math.cos(TAU * i / 12), (0.012 if i % 2 == 0 else 0.0055) * math.sin(TAU * i / 12)) for i in range(12)]
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        body.put("pitch", wk.solid(star, 0.004, 0.0006), R(math.degrees(a), "Y") @ T(0, 0.067, r - 0.0012))
    # Toys on the floor, clear of the chime.
    body.put("linden", wk.lathe([(0, 0), (0.004, 0.002), (0.022, 0.024), (0.022, 0.030), (0.005, 0.038), (0.004, 0.052), (0, 0.053)], 18), T(-0.060, 0.020, 0.030) @ R(62, "Z") @ T(0, -0.008, 0))
    body.put("redwood", wk.torus((-0.060, 0.034, 0.030), 0.017, 0.0035, "X", 18, 6))
    for k, (x, z, turn) in enumerate(((0.055, 0.040, 20), (0.070, -0.012, -35), (0.052, -0.052, 12))):
        body.put(("linden", "ash", "oak")[k], wk.box((0, 0.027, 0), (0.028, 0.026, 0.028), 0.004, 2), T(x, 0, z) @ R(turn, "Y"))
    # Peg, knot and the two tassels on the front.
    front = r + 0.004
    body.put("oak", wk.sweep([(0, 0.082, r - 0.006), (0, 0.082, front + 0.012)], 0.0085, 10))
    for k in range(3):
        body.put("redsilk", wk.torus((0, 0.078 - 0.010 * k, front + 0.008), 0.011 - 0.001 * k, 0.0048, "Z" if k % 2 == 0 else "X", 18, 6))
    for s in (-1, 1):
        body.put("redsilk", tube([(0.006 * s, 0.072, front + 0.008), (0.017 * s, 0.056, front + 0.010), (0.022 * s, 0.043, front + 0.010)], 0.0038, 10, 6))
        body.put("redsilk", wk.tassel((0.022 * s, 0.044, front + 0.012), 0.043, 0.0085, 14, 4 + s))
    hinge = (0, crown, -r)
    lid = c.part("Lid", hinge)
    ly = crown
    lid.put("oak", wk.lathe([(0, ly), (r + 0.001, ly), (r + 0.003, ly + 0.006), (r + 0.001, ly + 0.020), (r - 0.012, ly + 0.026), (r - 0.022, ly + 0.021), (0, ly + 0.021)], 56, 0.0015))
    for k, rr in enumerate((0.032, 0.062)):
        lid.put("valewood", wk.torus((0, ly + 0.0215, 0), rr, 0.0022, "Y", 44, 5))
    lid.put("oak", wk.torus((0, ly - 0.001, 0), r - 0.028, 0.0035, "Y", 56, 6))
    for x in (-0.034, 0.034):
        lid.put("brass", wk.sweep([(x - 0.012, crown - 0.001, -r - 0.001), (x + 0.012, crown - 0.001, -r - 0.001)], 0.0062, 8))
    lid.put("oak", wk.sweep([(0, ly + 0.010, r - 0.004), (0, ly + 0.010, r + 0.016)], 0.0065, 10))
    lid.put("oak", wk.pebble((0, ly + 0.010, r + 0.018), (0.0095, 0.0095, 0.0065), 2, 0.03, 2))
    peg = ly - 0.036
    lid.put("oak", wk.sweep([(0, ly + 0.002, 0), (0, peg, 0)], 0.0048, 8))
    lid.move(0.24, 0.90, turn=(-106, 0, 0), ease="lid")
    # The chime hangs from the peg and stays upright while the lid turns.
    chime = c.part("Chime", (0, peg, 0), "Lid")
    chime.put("redsilk", wk.sweep([(0, peg + 0.003, 0), (0, peg - 0.012, 0)], 0.0022, 6))
    disc = peg - 0.015
    chime.put("oak", wk.lathe([(0, disc - 0.004), (0.031, disc - 0.004), (0.033, disc), (0.026, disc + 0.004), (0, disc + 0.005)], 28))
    for i, (slot, length) in enumerate((("steel", 0.056), ("steel", 0.064), ("slatesteel", 0.060), ("slatesteel", 0.050), ("steel", 0.047))):
        a = TAU * i / 5 + 0.5
        x, z = 0.022 * math.cos(a), 0.022 * math.sin(a)
        chime.put("hemp", wk.sweep([(x, disc - 0.003, z), (x, disc - 0.014, z)], 0.0009, 4))
        chime.put(slot, wk.lathe([(0, disc - 0.013 - length), (0.0052, disc - 0.013 - length), (0.0052, disc - 0.013), (0, disc - 0.013)], 10, 0.0006), T(x, 0, z))
    chime.put("redsilk", wk.sweep([(0, disc - 0.003, 0), (0, disc - 0.050, 0)], 0.0011, 5))
    for k in range(3):
        chime.put("oak", wk.pebble((0, disc - 0.022 - 0.011 * k, 0), (0.0055, 0.0055, 0.0055), 3, 0.02, 2))
    chime.put("redsilk", wk.tassel((0, disc - 0.048, 0), 0.034, 0.0065, 12, 9))
    chime.move(0.24, 0.90, turn=(106, 0, 0), grow=(1.3, 1.38, 1.3), ease="lid").move(0.66, 0.82, turn=(0, 0, 9)).move(0.80, 0.93, turn=(0, 0, -14)).move(0.91, 1.0, turn=(0, 0, 5))
    # Red loop from the body's peg over the lid's button.
    loop = c.part("Loop")

    def cord(points):
        return tube(points, 0.0042, 26, 6)

    loop.put("redsilk", cord([(-0.010, 0.082, front + 0.005), (-0.015, 0.115, front + 0.008), (-0.012, ly + 0.012, r + 0.012), (0, ly + 0.024, r + 0.012), (0.012, ly + 0.012, r + 0.012), (0.015, 0.115, front + 0.008), (0.010, 0.082, front + 0.005)]))
    hung = type(loop.piece)("stillmere", 1)
    hung.put("redsilk", cord([(-0.010, 0.082, front + 0.009), (-0.030, 0.070, front + 0.018), (-0.036, 0.042, front + 0.022), (0, 0.022, front + 0.024), (0.036, 0.042, front + 0.022), (0.030, 0.070, front + 0.018), (0.010, 0.082, front + 0.009)]))
    loop.morph(hung, 0.0, 0.28)
    for slot, tier in TIERS:
        low = c.part(tier)
        for y in (0.026, 0.104):
            low.put(slot, wk.ring_band(y, 0.008, r + 0.0005, 0.0045, 44))
        for k in range(6):
            a = TAU * k / 6 + TAU / 12
            m = R(math.degrees(a), "Y")
            low.put(slot, wk.box((0, 0.065, r + 0.003), (0.018, 0.078, 0.005), 0.0015, 1), m)
            low.put(slot, stud((0, 0.090, r + 0.0055), (0, 0, 1), 0.0042), m)
    return c


# ---------------------------------------------------------------- page case
@container
def page_case():
    """Scroll canister, 0.60 m upright: green lacquer with a red strap. The amber medallion turns,
    the domed cap lifts off and is set down, the three scrolls slide up."""
    c = Container("eight_vales_page_case", 71, seconds=2.2)
    r, top = 0.138, 0.488
    body = c.part("Body")
    body.put("jade", wk.lathe([(0, 0), (r, 0), (r, top), (r - 0.014, top), (r - 0.014, 0.05), (0, 0.05)], 48, 0.002))
    for y, half, slot in ((0.030, 0.030, "floeiron"), (top - 0.040, 0.026, "floeiron")):
        body.put(slot, wk.ring_band(y, half, r, 0.006, 48))
    for y in (0.004, 0.064, top - 0.068, top - 0.008):
        body.put("brass", wk.torus((0, y, 0), r + 0.004, 0.0055, "Y", 56, 6))
    for y in (0.20, 0.31):
        body.put("greenwood", wk.torus((0, y, 0), r - 0.001, 0.0028, "Y", 56, 5))
    ly = 0.36
    for s in (-1, 1):
        body.put("brass", wk.box((s * (r + 0.006), ly, 0), (0.016, 0.075, 0.048), 0.005, 2))
        body.put("brass", wk.torus((s * (r + 0.022), ly, 0), 0.022, 0.0065, "Z", 22, 7))
        for y in (ly - 0.026, ly + 0.026):
            body.put("bronze", stud((s * (r + 0.014), y, 0), (s, 0, 0), 0.007))
    for k in range(4):
        body.put("redcord", wk.torus((-r - 0.028, ly - 0.020 - 0.013 * k, 0), 0.012, 0.0058, "Y", 16, 6))
    line_ = [(-r - 0.028, ly - 0.02, 0), (-r - 0.052, 0.19, -0.012), (-r - 0.070, 0.020, -0.050), (-0.150, 0.008, -0.185), (0.0, 0.008, -0.235), (0.160, 0.008, -0.200), (0.235, 0.012, -0.115), (r + 0.070, 0.15, -0.035), (r + 0.028, ly - 0.012, 0)]
    pts = wk.spline(line_, 40)

    def face(q):
        if q[1] < 0.03:
            return (0, 1, 0)
        lift = min(1.0, max(0.0, (q[1] - 0.03) / 0.10))
        out = Vector((q[0], 0, q[2])).normalized()
        return tuple((out * lift + Vector((0, 1 - lift, 0))).normalized())

    strap(body, [tuple(q) for q in pts], face, 0.042, 0.006, "redcord", 44)
    # Three scrolls with a brushed mountain on each.
    rise = 0.175
    for k, (x, z, height, turns) in enumerate(((-0.062, 0.006, 0.425, 14), (0.006, -0.058, 0.462, 0), (0.060, 0.026, 0.405, -18))):
        roll = c.part("Scroll%d" % (k + 1), (x, 0.06, z))
        y = 0.06 + height / 2
        roll.put("parchment", binder.rolled(0.043, 2.2, 0.007, height, k + 2), T(x, y, z) @ R(turns, "Y"))
        roll.put("linden", wk.lathe([(0, -height / 2 - 0.008), (0.011, -height / 2 - 0.006), (0.011, height / 2 + 0.006), (0, height / 2 + 0.008)], 12), T(x, y, z))
        base = 0.06 + height - 0.135
        line = [(-44, 0.0), (-24, 0.042), (-12, 0.022), (4, 0.068), (20, 0.028), (30, 0.040), (46, 0.004)]
        for scale, off in ((1.0, 0.0), (0.55, -0.022)):
            path = []
            for deg, v in line:
                a = math.radians(deg * scale)
                path.append((x + 0.0452 * math.sin(a), base + off + v * scale, z + 0.0452 * math.cos(a)))
            roll.put("bark", wk.sweep(path, 0.0017, 4))
        roll.move(0.62 + 0.04 * k, 0.92 + 0.04 * k, shift=(0, rise - 0.012 * k, 0), ease="lid")
    # Domed cap and its medallion.
    cap = c.part("Cap", (0, top, 0))
    dome = [(r - 0.016, top), (r + 0.010, top), (r + 0.010, top + 0.030), (r + 0.002, top + 0.040), (r - 0.012, top + 0.070), (r - 0.045, top + 0.092), (0.062, top + 0.102), (0, top + 0.102),
            (0, top + 0.090), (0.055, top + 0.088), (r - 0.052, top + 0.078), (r - 0.022, top + 0.050), (r - 0.016, top)]
    cap.put("jade", wk.lathe(dome, 48, 0.0015))
    cap.put("floeiron", wk.ring_band(top + 0.018, 0.016, r + 0.008, 0.006, 48))
    cap.put("brass", wk.torus((0, top + 0.038, 0), r + 0.006, 0.0055, "Y", 56, 6))
    cap.put("brass", wk.torus((0, top + 0.101, 0), 0.066, 0.0065, "Y", 44, 7))
    seal = c.part("Medallion", (0, top + 0.103, 0), "Cap")
    y = top + 0.102
    seal.put("wax", wk.lathe([(0, y), (0.058, y), (0.060, y + 0.007), (0.052, y + 0.011), (0, y + 0.011)], 40))
    seal.put("gold", wk.torus((0, y + 0.011, 0), 0.043, 0.0032, "Y", 40, 6))
    for off, scale in ((-0.012, 1.0), (0.012, 0.8)):
        seal.put("gold", wk.sweep([(u * scale, y + 0.012, (v + off)) for u, v in ((-0.030, 0.010), (-0.012, -0.012), (-0.002, 0.000), (0.012, -0.018), (0.030, 0.010))], 0.0027, 6))
    seal.move(0.0, 0.22, turn=(0, 130, 0))
    cap.move(0.18, 0.42, shift=(0, 0.25, 0)).move(0.38, 0.66, shift=(0.315, 0, 0.085), turn=(0, 40, 0)).move(0.52, 0.80, shift=(0, -0.25 - top, 0), ease="drop")
    cap.move(0.80, 0.90, shift=(0, 0.014, 0), turn=(0, 0, 5)).move(0.90, 1.0, shift=(0, -0.014, 0), turn=(0, 0, -5))
    for slot, tier in TIERS:
        low = c.part(tier)
        for y in (0.115, top - 0.105):
            low.put(slot, wk.ring_band(y, 0.015, r, 0.006, 44))
            for i in range(8):
                way = (math.cos(TAU * i / 8), 0, math.sin(TAU * i / 8))
                low.put(slot, stud((way[0] * (r + 0.0055), y, way[2] * (r + 0.0055)), way, 0.005))
        for k in range(4):
            m = R(45 + 90 * k, "Y")
            low.put(slot, wk.box((0, (0.13 + top - 0.12) / 2, r + 0.003), (0.022, top - 0.25, 0.007), 0.002, 1), m)
            for y in (0.17, 0.33):
                low.put(slot, stud((0, y, r + 0.0065), (0, 0, 1), 0.0065), m)
    return c


# ---------------------------------------------------------------- cache
def _bell(p, at, size, lean=0.0, turn=0.0):
    """Bronze bell hung from its crown at `at`."""
    m = T(*at) @ R(turn, "Y") @ R(lean, "Z")
    s = size
    p.put("bronze", wk.lathe([(0, -1.45 * s), (0.66 * s, -1.50 * s), (0.82 * s, -1.56 * s), (0.86 * s, -1.42 * s), (0.64 * s, -1.20 * s), (0.54 * s, -0.55 * s), (0.34 * s, -0.30 * s), (0, -0.26 * s)], 10, 0.0), m)
    p.put("bronze", wk.torus((0, -0.14 * s, 0), 0.17 * s, 0.07 * s, "Z", 8, 4), m)
    p.put("brass", wk.torus((0, -1.26 * s, 0), 0.68 * s, 0.06 * s, "Y", 10, 3), m)
    p.put("castiron", wk.pebble((0, -1.55 * s, 0), (0.20 * s, 0.20 * s, 0.20 * s), 2, 0.02, 1), m)


def _bell_string(p, x, y0, y1, z, count, size):
    """Cord from y0 to y1 with bells on short arms, alternating sides."""
    p.put("hemp", wk.sweep([(x, y0 + (y1 - y0) * k / 8, z) for k in range(9)], 0.013, 6))
    for k in range(count):
        s = 1 if k % 2 else -1
        y = y1 - 0.05 - (y1 - y0 - 0.12) * k / max(1, count - 1)
        end = (x + s * 0.062, y - 0.012, z + 0.018 * math.sin(k * 2.2))
        p.put("hemp", tube([(x, y + 0.012, z), (x + s * 0.035, y + 0.008, z), end], 0.0045, 5, 4))
        _bell(p, end, size, s * 9, k * 25)


def _pulley(p, x, y, z, top):
    p.put("oak", wk.lathe([(0, -0.020), (0.040, -0.020), (0.052, -0.014), (0.038, 0), (0.052, 0.014), (0.040, 0.020), (0, 0.020)], 20), T(x, y, z) @ R(90, "X"))
    p.put("castiron", wk.sweep([(x, y, z - 0.038), (x, y, z + 0.038)], 0.010, 8))
    for s in (-1, 1):
        p.put("castiron", wk.box((x, (y + top) / 2, z + s * 0.030), (0.028, top - y + 0.028, 0.008), 0.002, 1))


def _eave(p, x0, x1, y, depth, columns, seed=1):
    """Short tiled roof over a beam running along X: two slopes of round blue tiles."""
    pitch = (x1 - x0) / columns
    for s in (-1, 1):
        deck = [(0.0, y + 0.095), (s * depth * 0.6, y + 0.030), (s * depth, y + 0.022)]
        p.put("valewood", wk.box((0, 0, 0), (x1 - x0, 0.022, math.hypot(depth, 0.085)), 0.004, 1), T((x0 + x1) / 2, y + 0.050, s * depth / 2) @ R(s * math.degrees(math.atan2(0.085, depth)), "X"))
        for i in range(columns):
            x = x0 + pitch * (i + 0.5)
            path = [(x, v + 0.030, u) for u, v in deck] + [(x, y + 0.072, s * (depth + 0.040))]
            p.put("slate" if (i + seed) % 4 else "floeiron", wk.sweep(wk.spline(path, 9), pitch * 0.36, 6))
            p.put("floeiron", wk.pebble((x, y + 0.072, s * (depth + 0.042)), (pitch * 0.42, pitch * 0.42, 0.014), i, 0.03, 1))
    p.put("slate", wk.sweep([(x0 - 0.02, y + 0.128, 0), (x1 + 0.02, y + 0.128, 0)], 0.034, 10))
    for x, s in ((x0 - 0.02, -1), (x1 + 0.02, 1)):
        p.put("floeiron", tube([(x, y + 0.128, 0), (x + s * 0.07, y + 0.142, 0), (x + s * 0.115, y + 0.195, 0)], 0.022, 10, 8))


def _roll(p, slot, at, r, length, seed):
    """Rolled cloth lying along Z: a round body with the turns of the cloth drawn on its ends."""
    half = length / 2
    p.put(slot, wk.lathe([(0, -half), (r * 0.86, -half), (r, -half + 0.014), (r * 0.975, 0), (r, half - 0.014), (r * 0.86, half), (0, half)], 24, 0.0008), T(*at) @ R(90, "X"))
    for z in (-half - 0.001, half + 0.001):
        spiral = []
        for k in range(29):
            a, rr = k * 0.5 + seed, r * (0.08 + 0.72 * k / 28)
            spiral.append((at[0] + rr * math.cos(a), at[1] + rr * math.sin(a), at[2] + z))
        p.put(slot, wk.sweep(spiral, 0.004, 4))


@container
def cache():
    """The chest hung under the eave (plate 08). Origin: where the chest rests once brought down.
    Closed it hangs 1.35 m up; the winch turns, the counterweight rises, the chest lands, its two
    slings fall slack, the hasp lifts and the lid opens."""
    c = Container("eight_vales_cache", 81, seconds=4.0)
    drop, w, h, d = 1.35, 0.62, 0.26, 0.42
    wx, axle, high = -1.25, 0.76, 2.93
    fall = (0.08, 0.60)
    static = c.part("Body")
    # Gantry: post, beams, braces and the eave.
    static.put("valewood", binder.plank((wx, 1.56, -0.46), (0.15, 3.12, 0.15), 3, "Y", 8, 0.008))
    static.put("valewood", binder.plank((wx, 3.07, -0.23), (0.11, 0.11, 0.56), 4, "Z", 4, 0.006))
    static.put("valewood", binder.plank((-0.72, 3.07, 0), (1.95, 0.12, 0.12), 5, "X", 8, 0.008))
    static.put("valewood", tube([(wx, 2.45, -0.45), (wx + 0.22, 2.78, -0.30), (wx + 0.36, 3.04, -0.06)], 0.038, 10, 6))
    static.put("valewood", tube([(wx, 2.30, -0.46), (wx, 2.75, -0.38), (wx, 3.02, -0.12)], 0.038, 10, 6))
    _eave(static, -1.74, 0.34, 3.10, 0.30, 11)
    for x in (-1.70, -0.60, 0.22):
        static.put("floeiron", wk.box((x, 3.07, 0), (0.05, 0.135, 0.135), 0.006, 1))
    for s in (-1, 1):
        static.put("slate", wk.box((wx, 0.05, -0.46 + 0.10 * s), (0.34, 0.10, 0.14), 0.02, 2))
    for x, out in ((-1.66, -1), (0.28, 1)):
        static.put("redsilk", wk.sweep([(x, 3.11, 0.22), (x, 3.02, 0.24)], 0.004, 5))
        static.put("redsilk", wk.tassel((x, 3.03, 0.24), 0.24, 0.04, 7, 5 + out))
    for x in (0.0 - 0.05, -1.06, -1.50):
        _pulley(static, x, high, 0, 3.01)
    # The rope along the beam, down to the drum, and the counterweight's run.
    static.put("hemp", wk.sweep(wk.spline([(wx + 0.14, axle, 0.0), (-1.11, high - 0.01, 0), (-1.075, high + 0.045, 0), (-0.90, high + 0.055, 0), (-0.20, high + 0.055, 0), (-0.035, high + 0.045, 0), (0.0, high, 0)], 40), 0.013, 6))
    static.put("hemp", wk.sweep(wk.spline([(wx - 0.14, axle, -0.10), (-1.45, high + 0.015, 0), (-1.50, high + 0.055, 0), (-1.55, high, 0)], 24), 0.013, 6))
    # Winch frame.
    for z in (-0.30, 0.30):
        for s in (-1, 1):
            foot, head = (wx + s * 0.27, 0.0, z), (wx + s * 0.07, axle + 0.10, z)
            static.put("oak", wk.sweep([foot, head], 0.046, 4, up=[(0.7, 0.0, 0.7)] * 2))
        static.put("oak", wk.box((wx, axle, z), (0.21, 0.24, 0.085), 0.035, 3))
        static.put("oak", wk.box((wx, 0.22, z), (0.50, 0.075, 0.065), 0.01, 2))
        for x in (-0.20, 0.20):
            static.put("castiron", stud((wx + x, 0.22, z + math.copysign(0.034, z)), (0, 0, z), 0.018))
        static.put("castiron", wk.torus((wx, axle, z + math.copysign(0.046, z)), 0.055, 0.012, "Z", 22, 6))
    static.put("oak", wk.box((wx, 0.22, 0), (0.09, 0.07, 0.56), 0.01, 2))
    # Stone block with its iron strap, in front.
    static.put("stone", binder.hewn((wx, 0.14, 0.52), (0.30, 0.28, 0.20), 14, 0.14, 6, 0.02))
    static.put("stone", binder.hewn((wx - 0.02, 0.37, 0.52), (0.24, 0.18, 0.17), 10, 0.14, 8, 0.018))
    static.put("castiron", tube([(wx - 0.11, 0.33, 0.615), (wx - 0.04, 0.472, 0.60), (wx + 0.04, 0.472, 0.55), (wx + 0.09, 0.33, 0.615)], 0.012, 16, 6))
    static.put("mossrag", wk.pebble((wx - 0.09, 0.272, 0.57), (0.09, 0.018, 0.07), 9, 0.4, 2))
    static.put("mossrag", wk.pebble((wx + 0.07, 0.458, 0.50), (0.07, 0.014, 0.06), 11, 0.4, 2))
    for k in range(9):
        a, rr = k * 2.4, 0.30 + 0.06 * (k % 4)
        static.put("stone", wk.box((wx + rr * math.cos(a) * 1.3, 0.016 + 0.001 * k, rr * math.sin(a)), (0.24, 0.032, 0.19), 0.008, 1, None))
    # Drum with rope turns and the crank: it turns as the rope pays out.
    drum = c.part("Drum", (wx, axle, 0))
    to_z = T(wx, axle, 0) @ R(90, "X")
    drum.put("oak", wk.lathe([(0, -0.25), (0.15, -0.25), (0.165, -0.23), (0.165, -0.205), (0.11, -0.19), (0.11, 0.19), (0.165, 0.205), (0.165, 0.23), (0.15, 0.25), (0, 0.25)], 28), to_z)
    for k in range(13):
        drum.put("hemp", wk.torus((wx, axle, -0.162 + 0.027 * k), 0.126, 0.0145, "Z", 22, 4))
    for z in (-0.228, 0.228):
        drum.put("castiron", wk.torus((wx, axle, z), 0.166, 0.011, "Z", 30, 6))
    drum.put("castiron", wk.sweep([(wx, axle, -0.37), (wx, axle, 0.43)], 0.032, 12))
    drum.put("castiron", wk.box((wx + 0.085, axle, 0.385), (0.21, 0.045, 0.026), 0.008, 2))
    drum.put("oak", wk.sweep([(wx + 0.17, axle, 0.385), (wx + 0.17, axle, 0.51)], 0.028, 10))
    for z in (0.41, 0.51):
        drum.put("castiron", wk.torus((wx + 0.17, axle, z), 0.027, 0.007, "Z", 16, 6))
    drum.move(fall[0], fall[1], turn=(0, 0, 720))
    # Counterweight and its stretch of rope.
    weight = c.part("Weight", (-1.55, 0.55, 0))
    weight.put("stone", binder.hewn((-1.55, 0.42, 0), (0.17, 0.26, 0.17), 10, 0.12, 31, 0.02))
    for y in (0.34, 0.50):
        band_w = type(weight.piece)("stillmere", 1)
        band(band_w, "castiron", 0, 0.172, 0.172, 0.03, 0.008, 2)
        weight.take(band_w, T(-1.55, y, 0))
    weight.put("castiron", wk.torus((-1.55, 0.58, 0), 0.034, 0.011, "Z", 18, 7))
    weight.move(fall[0], fall[1], shift=(0, drop, 0))
    run = c.part("WeightRope", (-1.55, high, 0))
    run.put("hemp", wk.sweep([(-1.55, high - (high - 0.61) * k / 4, 0) for k in range(5)], 0.013, 7))
    run.move(fall[0], fall[1], grow=(1, (high - 0.61 - drop) / (high - 0.61), 1))
    # Main line from the eave to the string of bells.
    hook = drop + 0.73
    bells_top = hook + 0.55
    back = 0.20
    line = c.part("Line", (0, high, 0))
    line.put("hemp", wk.sweep([(0, high - (high - bells_top) * k / 4, 0) for k in range(5)], 0.013, 7))
    length = high - bells_top
    line.move(*fall, grow=(1, (length + drop) / length, 1))
    line.move(0.70, 0.86, grow=(1, (length + drop - back) / (length + drop), 1))
    bells = c.part("Bells", (0, hook, 0))
    _bell_string(bells, 0, hook, bells_top, 0, 11, 0.040)
    bells.put("castiron", wk.torus((0, hook, 0), 0.036, 0.010, "Z", 16, 6))
    bells.move(*fall, shift=(0, -drop, 0)).move(0.70, 0.86, shift=(0, back, 0))

    # The chest, modelled where it hangs.
    chest = c.part("Chest", (0, drop, 0))
    chest.move(*fall, shift=(0, -drop, 0))
    hung = type(chest.piece)("stillmere", 1)
    walls(hung, "greenwood", w, h, d, 0.026, 3, 91)
    for x in (-1, 1):
        for z in (-1, 1):
            corner(hung, "brass", x * w / 2, 0.032, z * d / 2, 0.058)
            corner(hung, "brass", x * w / 2, h - 0.030, z * d / 2, 0.052)
            hung.put("jade", wk.box((x * (w / 2 - 0.045), h / 2, z * (d / 2 + 0.001)), (0.030, h - 0.09, 0.006), 0.002, 1))
    for y in (0.010, h - 0.009):
        band(hung, "bronze", y, w, d, 0.016, 0.005, 3)
    for x in (-0.19, 0.19):
        for z in (-1, 1):
            hung.put("bronze", wk.box((x, h / 2, z * (d / 2 + 0.006)), (0.034, h, 0.008), 0.0025, 1))
            for y in (0.04, h - 0.04):
                hung.put("brass", stud((x, y, z * (d / 2 + 0.010)), (0, 0, z), 0.007))
    shield = [(-0.045, 0.040), (-0.020, 0.052), (0, 0.044), (0.020, 0.052), (0.045, 0.040), (0.040, -0.018), (0.018, -0.030), (0, -0.052), (-0.018, -0.030), (-0.040, -0.018)]
    hung.put("brass", wk.solid(shield, 0.010, 0.0025), T(0, h - 0.07, d / 2 + 0.006))
    hung.put("bronze", wk.torus((0, h - 0.072, d / 2 + 0.014), 0.014, 0.005, "Z", 16, 6))
    for s in (-1, 1):
        hung.put("brass", wk.torus((s * (w / 2 + 0.018), 0.17, 0), 0.026, 0.0075, "X", 14, 6))
        hung.put("brass", wk.box((s * (w / 2 + 0.006), 0.19, 0), (0.012, 0.05, 0.05), 0.003, 1))
    for x in (-0.24, 0.24):
        for z in (-0.14, 0.14):
            hung.put("bronze", wk.box((x, -0.004, z), (0.07, 0.012, 0.07), 0.004, 1))
    # Inside: rolled cloths, one tied with red silk, and a short sword across them.
    hung.put("canvas", wk.box((0, 0.062, 0), (w - 0.06, 0.07, d - 0.06), 0.012, 2))
    for k, (x, slot) in enumerate(((-0.208, "jadecloth"), (-0.070, "navycloth"), (0.068, "navycloth"), (0.206, "linen"))):
        _roll(hung, slot, (x, 0.160, 0), 0.0645, d - 0.075, k)
        for z in (-0.11, 0.11):
            hung.put("goldthread" if k % 3 == 0 else "slatesteel", wk.torus((x, 0.160, z), 0.066, 0.0028, "Z", 20, 4))
    hung.put("redsilk", wk.torus((-0.070, 0.160, 0.035), 0.067, 0.008, "Z", 30, 6))
    for s in (-1, 1):
        hung.put("redsilk", tube([(-0.07, 0.229, 0.035), (-0.07 + 0.040 * s, 0.240, 0.062), (-0.07 + 0.052 * s, 0.215, 0.105)], 0.0085, 12, 5))
    hung.put("redsilk", wk.pebble((-0.07, 0.232, 0.035), (0.020, 0.014, 0.018), 4, 0.15, 2))
    lay = T(0.015, 0.243, 0.0) @ R(24, "Y")
    flat = lay @ R(-90, "X")
    hung.put("marshsteel", wk.blade([(-0.215, 0.0), (-0.12, 0.030), (0.07, 0.030)], [(-0.215, 0.0), (-0.12, -0.030), (0.07, -0.030)], 0.011, 0.3, None, 30, True, 0.5, 0), flat)
    hung.put("brass", wk.solid([(0.065, -0.078), (0.092, -0.066), (0.100, 0), (0.092, 0.066), (0.065, 0.078), (0.076, 0.030), (0.072, 0), (0.076, -0.030)], 0.022, 0.005), flat)
    hung.put("blackwood", wk.sweep([(0.095, 0, 0), (0.215, 0, 0)], 0.0165, 10), lay)
    for k in range(5):
        hung.put("brass", wk.torus((0.115 + 0.021 * k, 0, 0), 0.0165, 0.0032, "X", 14, 5), lay)
    hung.put("brass", wk.pebble((0.230, 0, 0), (0.022, 0.022, 0.026), 2, 0.04, 3), lay)
    for x, rr in ((0.084, 0.013), (0.230, 0.008), (-0.01, 0.007)):
        hung.put("jade", wk.pebble((x, 0.011 if x < 0.2 else 0.022, 0), (rr, rr * 0.55, rr), 3, 0.02, 2), lay)
    chest.take(hung, T(0, drop, 0))
    # Domed lid.
    hinge = (0, drop + h + 0.003, -d / 2 - 0.004)
    lid = c.part("Lid", hinge, "Chest")
    y0 = drop + h + 0.005

    def arc(a, out=0.0):
        return y0 + (0.125 + out) * max(0.0, math.sin(a)) ** 0.6, (d / 2 + out) * math.cos(a)

    lid.put("greenwood", surface(lambda u, v: (-w / 2 + w * u, *arc(math.pi * v)), 8, 20, 0.022))
    for side in (-1, 1):
        outline = [(-z, y - y0) for y, z in (arc(math.pi * j / 20, -0.004) for j in range(21))]
        lid.put("greenwood", wk.solid(outline, 0.026, 0.004), T(side * (w / 2 - 0.013), y0, 0) @ R(90, "Y"))
    for x in (-w / 2 + 0.015, -0.19, 0.19, w / 2 - 0.015):
        path = [(x, *arc(math.pi * j / 20, 0.004)) for j in range(21)]
        strap(lid, path, lambda q: (0, q[1] - y0, q[2]), 0.034, 0.006, "bronze", 18)
        for a in (0.5, 2.65):
            y, z = arc(a, 0.011)
            lid.put("brass", stud((x, y, z), (0, math.sin(a), math.cos(a)), 0.007))
    for z in (-1, 1):
        lid.put("bronze", wk.box((0, y0 + 0.010, z * (d / 2 + 0.002)), (w + 0.008, 0.022, 0.010), 0.003, 1))
    lid.move(0.74, 0.98, turn=(-108, 0, 0), ease="lid")
    hasp = c.part("Hasp", (0, y0 + 0.012, d / 2 + 0.014), "Lid")
    tongue = [(-0.024, 0.012), (0.024, 0.012), (0.024, -0.040), (0, -0.062), (-0.024, -0.040)]
    hasp.put("brass", wk.solid(tongue, 0.007, 0.002), T(0, y0 + 0.012, d / 2 + 0.022))
    hasp.put("bronze", wk.sweep([(-0.030, y0 + 0.016, d / 2 + 0.014), (0.030, y0 + 0.016, d / 2 + 0.014)], 0.009, 8))
    hasp.move(0.64, 0.74, turn=(-100, 0, 0)).move(0.78, 0.98, turn=(100, 0, 0))
    # Two slings from the hook to the side rings; they fall slack once the chest has landed.
    for s in (-1, 1):
        sling = c.part("Sling" + ("L" if s < 0 else "R"), (s * (w / 2 + 0.02), drop + 0.17, 0), "Chest")
        a, b = Vector((s * (w / 2 + 0.028), drop + 0.18, 0)), Vector((s * 0.022, hook - 0.02, 0))
        sling.put("hemp", wk.rope(wk.spline([tuple(a.lerp(b, k / 5)) for k in range(6)], 36), 0.0125, pitch=0.11, seg=4))
        ground = [(s * (w / 2 + 0.028), 0.17, 0.0), (s * 0.385, 0.090, 0.015), (s * 0.43, 0.016, 0.05), (s * 0.54, 0.014, 0.13), (s * 0.60, 0.014, 0.07), (s * 0.58, 0.014, -0.05)]
        slack = type(sling.piece)("stillmere", 1)
        slack.put("hemp", wk.rope(wk.spline([(x, y + drop, z) for x, y, z in ground], 36), 0.0125, pitch=_pitch(a, b, ground), seg=4))
        sling.morph(slack, 0.60, 0.74)
    # Red tassel under the chest; it flops forward as the ground comes up.
    pivot = (0, drop + 0.055, d / 2 + 0.055)
    tail = c.part("Tassel", pivot, "Chest")
    tail.put("bronze", wk.sweep([(0, drop + 0.055, d / 2 + 0.008), (0, drop + 0.055, d / 2 + 0.058)], 0.008, 8))
    tail.put("redsilk", wk.sweep([(0, drop + 0.055, d / 2 + 0.055), (0, drop - 0.045, d / 2 + 0.055)], 0.008, 7))
    for k, y in enumerate((0.022, -0.012)):
        tail.put("redsilk" if k else "bronze", wk.pebble((0, drop + y, d / 2 + 0.055), (0.022, 0.022, 0.022), 3 + k, 0.08, 2))
    tail.put("redsilk", wk.tassel((0, drop - 0.038, d / 2 + 0.055), 0.27, 0.042, 12, 6))
    tail.move(0.36, 0.56, turn=(-79, 0, 0))
    return c


def _pitch(a, b, ground):
    """Rope pitch that gives the slack sling as many twists as the taut one (same topology)."""
    taut = (b - a).length
    path = wk.spline(ground, 36)
    slack = sum(math.dist(p, q) for p, q in zip(path, path[1:]))
    return 0.11 * slack / round(taut / 0.11) * round(taut / 0.11) / taut


@container
def cache_sign():
    """Seen from the valley: a bracket with a tiled cap, a string of bells and a great red tassel.
    Origin on the ground under the middle of the post."""
    c = Container("eight_vales_cache_sign", 91)
    p = c.part("Body")
    p.put("valewood", binder.plank((0, 1.35, 0), (0.13, 2.70, 0.13), 7, "Y", 8, 0.008))
    p.put("valewood", binder.plank((0.36, 2.62, 0), (0.95, 0.10, 0.10), 9, "X", 6, 0.007))
    p.put("valewood", tube([(0.03, 2.17, 0), (0.20, 2.40, 0), (0.44, 2.59, 0)], 0.032, 12, 6))
    _eave(p, -0.14, 0.86, 2.66, 0.20, 7, 2)
    for k in range(9):
        a, rr = k * 2.4, 0.11 + 0.025 * (k % 3)
        p.put("stone", wk.pebble((rr * math.cos(a), 0.075, rr * math.sin(a)), (0.09, 0.07, 0.085), 40 + k, 0.2, 3))
    x = 0.72
    p.put("castiron", wk.torus((x, 2.54, 0), 0.040, 0.012, "Z", 18, 7))
    _bell_string(p, x, 1.50, 2.52, 0, 9, 0.066)
    p.put("redsilk", wk.pebble((x, 1.47, 0), (0.060, 0.060, 0.060), 3, 0.08, 3))
    p.put("bronze", wk.torus((x, 1.42, 0), 0.040, 0.012, "Y", 22, 7))
    p.put("redsilk", wk.tassel((x, 1.43, 0), 0.82, 0.125, 60, 4))
    for s in (-1, 1):
        p.put("redsilk", wk.sweep([(-0.10, 2.66, s * 0.17), (-0.10, 2.52, s * 0.18)], 0.005, 5))
        p.put("redsilk", wk.tassel((-0.10, 2.53, s * 0.18), 0.30, 0.048, 18, 8 + s))
    return c
