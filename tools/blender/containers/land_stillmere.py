"""Stillmere, the fishing people of the reed marsh (plates 00, 01, 02): wet dark boat wood,
golden reed, rush cord, waxed reed-green cloth, pale alder, amber wax.
The hidden cache and its sign live in land_stillmere_cache.py."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, surface, weapon_kit as wk

CONTAINERS = {}
# Value trims: (material slot, part name).
TIERS = (("marshiron", "Tier_iron"), ("copper", "Tier_copper"))


def container(fn):
    CONTAINERS["stillmere_" + fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- shared shapes
def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(degrees, axis="Y"):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def stud(at, normal, r=0.007):
    """Low-poly rivet head (about 40 triangles): the trims need dozens of them."""
    head = wk.lathe([(r, -r * 0.3), (r * 0.8, r * 0.35), (0.0, r * 0.6)], 8, 0.0)
    return head.moved(wk.aim(normal, at))


def stick(path, r, seg=4, n=0):
    """Straw, reed or thread along a few points."""
    return wk.sweep(wk.spline(path, n) if n else path, r, seg)


def laid(path, radius, twists, n=80, seg=5):
    """Three-strand rope with a fixed number of samples, so that two poses of it can morph."""
    core = [Vector(p) for p in wk.spline(path, n)]
    frames, normal = [], Vector((0, 0, 1))
    for i, p in enumerate(core):
        t = (core[min(i + 1, n - 1)] - core[max(i - 1, 0)]).normalized()
        normal = (normal - t * normal.dot(t)).normalized()
        frames.append((p, normal.copy(), t.cross(normal)))
    out = wk.Shape()
    for s in range(3):
        line = []
        for i, (p, a, b) in enumerate(frames):
            w = TAU * (twists * i / (n - 1) + s / 3)
            line.append(p + (a * math.cos(w) + b * math.sin(w)) * radius * 0.5)
        out.add(wk.sweep(line, radius * 0.58, seg))
    return out


def straw(part, rng, count, x, z, y0, y1, length=0.11, r=0.0032, slots=("reed", "reed", "limewood")):
    """Loose straw filling the box |x|, |z| between the heights y0 and y1."""
    for i in range(count):
        a = rng.gauss(0.2, 0.7)
        half = length * rng.uniform(0.35, 0.6)
        cx = rng.uniform(-x + half, x - half)
        cz = rng.uniform(-z + half * 0.8, z - half * 0.8)
        cy = rng.uniform(y0, y1)
        d = Vector((math.cos(a) * half, rng.uniform(-0.012, 0.012), math.sin(a) * half * 0.8))
        mid = Vector((cx, cy + rng.uniform(-0.006, 0.01), cz))
        part.put(slots[i % len(slots)], wk.sweep([mid - d, mid, mid + d], r, 3))


def bandage(part, slot, m, r, h):
    """Standing roll of bandage: the turns show as a spiral on its top (a cheap `rolled`)."""
    part.put(slot, wk.lathe([(0, 0), (r, 0), (r, h), (r * 0.9, h + 0.002), (0, h + 0.002)], 24, 0.004), m)
    spiral = [(r * (0.12 + 0.76 * i / 60) * math.cos(i * 0.31), h + 0.003, r * (0.12 + 0.76 * i / 60) * math.sin(i * 0.31)) for i in range(61)]
    part.put("canvas", wk.sweep(spiral, 0.0030, 4), m)


def round_weave(part, radius, y0, rows, pitch, stakes, slot="waxed", depth=0.0055, n=80):
    """Basket wall: flat weavers that pass alternately outside and inside the stakes."""
    half = pitch * 0.52
    section = [(-half, 0), (-half * 0.6, depth), (half * 0.6, depth), (half, 0), (half * 0.6, -depth * 0.7), (-half * 0.6, -depth * 0.7)]
    for k in range(rows):
        y = y0 + pitch * k
        pts, ups = [], []
        for i in range(n):
            a = TAU * i / n
            rr = radius(y) + depth * math.sin(stakes / 2 * a + k * math.pi)
            pts.append((rr * math.cos(a), y, rr * math.sin(a)))
            ups.append((math.cos(a), 0, math.sin(a)))
        part.put(slot if k % 4 else "ochrecord", wk.sweep(pts, 1.0, closed=True, section=section, up=ups))


def circle(r, y, n=40, x=0.0, z=0.0):
    return [(x + r * math.cos(TAU * i / n), y, z + r * math.sin(TAU * i / n)) for i in range(n)]


# ---------------------------------------------------------------- 1. bundle
SACK = [(0.004, 0.004), (0.100, 0.004), (0.152, 0.022), (0.175, 0.072), (0.172, 0.122), (0.146, 0.170),
        (0.098, 0.202), (0.052, 0.218), (0.040, 0.236), (0.058, 0.258), (0.088, 0.276), (0.096, 0.296)]


def _cloth(opened):
    """The wrapping cloth: a gathered sack, or laid flat as an eight-petalled flower."""
    nu, nv = 112, 30
    profile = wk.spline([(r, y, 0) for r, y in SACK], nv + 1)

    def point(u, v):
        a = -TAU * u
        j = int(round(v * nv))
        if not opened:
            r, y = float(profile[j][0]) * 1.03, float(profile[j][1]) * 0.90
            high = min(1.0, max(0.0, (y - 0.10) / 0.12))
            fold = abs(math.cos(5.5 * a + 0.4)) ** 0.35 - 0.75
            r *= 1 + fold * (0.07 + 0.22 * high) * min(1.0, v * 3)
            if y > 0.214:
                ruffle = (y - 0.214) / 0.052
                r *= 1 + 0.20 * ruffle * math.cos(4 * a + 0.6)
                y += 0.009 * ruffle * math.cos(4 * a + 0.6)
        else:
            petal = abs(math.sin(4 * a)) ** 0.4
            r = 0.004 + v * (0.205 + 0.082 * petal)
            y = 0.004 + 0.030 * math.exp(-(((r - 0.118) / 0.020) ** 2))
            tip = max(0.0, (v - 0.72) / 0.28)
            y += 0.030 * tip * tip * petal + 0.006 * math.sin(11 * a) ** 2 * min(1.0, v * 1.5)
        return r * math.cos(a), y, r * math.sin(a)

    return surface(point, nu, nv, 0.006, ring=True)


def _cord(opened, part):
    """Rush cord: two turns round the neck, a fat knot, two tails; or all of it slack."""
    if opened:
        ring = []
        for i in range(17):
            f = i / 16
            a = math.radians(100) + TAU * 1.0 * f * 0.94
            r = 0.318 + 0.030 * math.sin(3 * a + 1) + 0.018 * math.sin(7 * a) + 0.030 * (f - 0.5)
            ring.append((r * math.cos(a), 0.013 + 0.004 * math.sin(9 * a) ** 2, r * math.sin(a)))
    else:
        ring = []
        for i in range(17):
            f = i / 16
            a = math.radians(80) + TAU * 2.0 * f
            ring.append((0.060 * math.cos(a), 0.184 + 0.028 * f, 0.060 * math.sin(a)))
    part.put("hemp", laid(ring, 0.0115, 22, 110))
    # Knot: two loops crossing each other in front of the neck.
    for side in (-1, 1):
        loop = []
        for i in range(9):
            t = TAU * i / 8
            if opened:
                loop.append((side * 0.050 + 0.026 * math.cos(t) * side, 0.013 + 0.006 * math.sin(t) ** 2, 0.330 + 0.022 * math.sin(t)))
            else:
                loop.append((side * 0.024 + 0.038 * math.cos(t) * side, 0.188 + 0.036 * math.sin(t) + side * 0.010 * math.cos(t), 0.102 + 0.018 * math.sin(2 * t) * side))
        part.put("hemp", laid(loop, 0.0150, 5, 40))
    core = Vector((0, 0.016, 0.332)) if opened else Vector((0, 0.188, 0.106))
    part.put("hemp", wk.pebble(core, (0.030, 0.014 if opened else 0.028, 0.024), 5, 0.22, 2))
    ends = []
    for side in (-1, 1):
        if opened:
            path = [(side * 0.03, 0.014, 0.330), (side * 0.07, 0.013, 0.355), (side * 0.13, 0.014, 0.340),
                    (side * 0.17, 0.013, 0.375), (side * 0.22, 0.014, 0.385)]
        else:
            path = [(side * 0.008, 0.182, 0.096), (side * 0.022, 0.176, 0.132), (side * 0.034, 0.150, 0.170),
                    (side * 0.045, 0.100, 0.198), (side * 0.060, 0.042, 0.206), (side * 0.082, 0.014, 0.228),
                    (side * 0.104, 0.013, 0.262 + side * 0.012)]
        part.put("hemp", laid(path, 0.0110, 8, 48))
        d = (Vector(path[-1]) - Vector(path[-2])).normalized()
        ends.append((Vector(path[-1]), d))
    return ends


def _ferrule(r, length):
    return wk.lathe([(0, 0), (r, 0), (r, length * 0.2), (r * 0.86, length * 0.3), (r * 0.9, length), (0, length * 0.9)], 12, 0.0008)


def _bundle_trim(opened, part, slot):
    ends = _cord(opened, Piece("stillmere", 1))
    for end, d in ends:
        part.put(slot, _ferrule(0.017, 0.040), wk.aim(d, end - d * 0.012))
    # A forged token threaded on the knot.
    at = Vector((0, 0.013, 0.362)) if opened else Vector((0, 0.158, 0.166))
    turn = R(0) if opened else R(58, "X")
    token = wk.lathe([(0, 0), (0.030, 0), (0.028, 0.008), (0.016, 0.009), (0.012, 0.006), (0, 0.009)], 24, 0.001)
    part.put(slot, token, T(*at) @ turn)
    part.put(slot, wk.torus((0, 0.009, 0), 0.020, 0.0028, "Y", 24, 6), T(*at) @ turn)


@container
def bundle():
    """Wayfarer's bundle, 0.35 m: the knot comes undone and the cloth opens flat over the coins."""
    c = Container("stillmere_bundle", 21, 1.6)
    wrap, cord = c.part("Cloth"), c.part("Cord")
    wrap.put("reedcloth", _cloth(False))
    open_wrap = Piece("stillmere", 1)
    open_wrap.put("reedcloth", _cloth(True))
    wrap.morph(open_wrap, 0.30, 1.0)
    _cord(False, cord)
    slack = Piece("stillmere", 1)
    _cord(True, slack)
    cord.morph(slack, 0.0, 0.55)
    coins = c.part("Coins")
    rng = random.Random(8)
    coin = [(0, 0), (0.019, 0), (0.021, 0.0015), (0.021, 0.0045), (0.019, 0.0060), (0.014, 0.0048), (0.0, 0.0055)]
    for layer, (count, reach) in enumerate(((22, 0.072), (14, 0.050), (8, 0.030), (3, 0.012))):
        for i in range(count):
            a = i * 2.4 + layer
            r = reach * math.sqrt((i + 0.5) / count)
            m = T(r * math.cos(a), 0.0115 + layer * 0.0075 + rng.uniform(0, 0.0015), r * math.sin(a))
            m = m @ R(rng.uniform(-11, 11), "X") @ R(rng.uniform(-11, 11), "Z")
            coins.put(("gold", "brass", "bronze", "brass")[(i + layer) % 4], wk.lathe(coin, 16, 0.0), m)
    for slot, tier in TIERS:
        low = c.part(tier)
        _bundle_trim(False, low, slot)
        other = Piece("stillmere", 1)
        _bundle_trim(True, other, slot)
        low.morph(other, 0.0, 0.55)
    return c


# ---------------------------------------------------------------- 2. basket
def _basket_radius(y):
    pts = ((0.0, 0.215), (0.05, 0.252), (0.13, 0.272), (0.22, 0.266), (0.31, 0.248))
    for (y0, r0), (y1, r1) in zip(pts, pts[1:]):
        if y <= y1:
            return r0 + (r1 - r0) * max(0.0, (y - y0) / (y1 - y0))
    return pts[-1][1]


def _herbs(part, rng, foot, lean, length, leaf, flower=None):
    """A tied bunch of dried herbs: stems, leaves and, sometimes, flower heads."""
    m = T(*foot) @ R(lean, "Z")
    for k in range(18):
        a, d = k * 2.4, 0.034 * math.sqrt((k + 0.5) / 18)
        base = Vector((d * math.cos(a), 0, d * math.sin(a)))
        waist = base * 0.55 + Vector((0, length * 0.42, 0))
        top = base * rng.uniform(1.7, 2.6) + Vector((0, length * rng.uniform(0.84, 1.04), 0))
        part.put("mossreed" if k % 3 else "seareed", wk.sweep([base * 1.5, waist, (waist + top) / 2 + base * 0.3, top], 0.0042, 4), m)
        for j in range(2):
            at = waist.lerp(top, 0.55 + 0.30 * j)
            side = Vector((math.cos(a + j * 2), 0.9, math.sin(a + j * 2))).normalized()
            part.put(leaf, wk.sweep([at, at + side * 0.016, at + side * 0.032], lambda f: 0.0078 * math.sin(math.pi * (0.1 + 0.85 * f)), 4), m)
        if flower and k % 2 == 0:
            for j in range(3):
                part.put(flower, wk.pebble(top + Vector((0.004 * math.sin(j * 4), 0.008 * j - 0.004, 0.004 * math.cos(j * 4))), (0.0070, 0.0085, 0.0070), k + j, 0.2, 1), m)
    for y in (length * 0.38, length * 0.45):
        part.put("ochrecord", wk.torus((0, y, 0), 0.030, 0.0042, "Y", 22, 6), m)


@container
def basket():
    """Provisions basket, 0.60 m: woven reed with rope bindings; the lid swings up on its rope
    hinge and the herbs, bandages and jars come into view."""
    c = Container("stillmere_basket", 31, 1.6)
    rng = random.Random(31)
    body = c.part("Body")
    round_weave(body, _basket_radius, 0.022, 13, 0.0222, 26)
    body.put("barkcord", wk.lathe([(0, 0.004), (0.205, 0.004), (0.243, 0.05), (0.262, 0.13), (0.256, 0.22), (0.236, 0.298), (0.226, 0.298), (0.246, 0.22), (0.252, 0.13), (0.233, 0.05), (0.195, 0.022), (0, 0.022)], 48, 0.0))
    body.put("hemp", wk.rope(circle(0.226, 0.014, 48), 0.014, closed=True))
    body.put("hemp", wk.rope(circle(0.256, 0.306, 56), 0.019, closed=True))
    for k in range(5):
        a = math.radians(90 + 72 * k + 36)
        path = [(math.cos(a) * (_basket_radius(y) + 0.015), y, math.sin(a) * (_basket_radius(y) + 0.015)) for y in (0.012, 0.07, 0.14, 0.22, 0.30)]
        body.put("ochrecord", wk.rope(path, 0.013))
        body.put("ochrecord", wk.torus((math.cos(a) * 0.262, 0.306, math.sin(a) * 0.262), 0.022, 0.0075, "X" if abs(math.cos(a)) < 0.6 else "Z", 16, 6))
    straw(body, rng, 50, 0.19, 0.19, 0.105, 0.150)
    body.put("reed", wk.lathe([(0, 0.03), (0.218, 0.03), (0.232, 0.105), (0, 0.112)], 32, 0.004))
    goods = c.part("Goods")
    _herbs(goods, rng, (-0.105, 0.120, 0.035), 17, 0.230, "mossreed")
    _herbs(goods, rng, (-0.040, 0.125, -0.095), 5, 0.232, "seareed", "auroscale")
    for x, z, h in ((0.060, -0.095, 0.205), (0.145, -0.030, 0.175)):
        bandage(goods, "linen", T(x, 0.135, z), 0.046, h)
        for y in (0.45, 0.72):
            goods.put("canvas", wk.torus((x, 0.135 + h * y, z), 0.047, 0.0028, "Y", 24, 6))
    for x, z, s, slot in ((0.022, 0.082, 1.0, "clay"), (0.138, 0.072, 0.84, "celadon")):
        m = T(x, 0.128, z) @ Matrix.Scale(s, 4)
        goods.put(slot, binder.turned([(0, 0), (0.048, 0), (0.066, 0.035), (0.068, 0.085), (0.050, 0.125), (0.032, 0.138), (0.032, 0.150), (0.041, 0.156), (0.041, 0.168), (0, 0.168)], 30, 3), m)
        goods.put("ash", wk.lathe([(0, 0.166), (0.027, 0.166), (0.033, 0.196), (0.028, 0.202), (0, 0.202)], 18, 0.002), m)
        goods.put("hemp", wk.torus((0, 0.145, 0), 0.034, 0.0035, "Y", 24, 6), m)
    goods.move(0.45, 0.95, shift=(0, 0.075, 0))
    # Lid: coiled reed, rope edge and a loop to lift it by, hinged at the back.
    hinge = (0, 0.326, -0.262)
    lid = c.part("Lid", hinge)

    def dome(r):
        return 0.338 + 0.082 * max(0.0, 1 - (r / 0.255) ** 2)

    for k in range(11):
        r = 0.022 + 0.0212 * k
        lid.put("waxed" if k % 3 else "ochrecord", wk.sweep(circle(r, dome(r), 44), 0.0122, 5, closed=True))
    lid.put("ochrecord", wk.pebble((0, dome(0) - 0.002, 0), (0.022, 0.012, 0.022), 2, 0.05, 2))
    for k in range(10):
        a = TAU * k / 10
        for lift in (0.0115, -0.0115):
            lid.put("barkcord" if lift > 0 else "ochrecord", stick([(r * math.cos(a), dome(r) + lift, r * math.sin(a)) for r in (0.03, 0.09, 0.15, 0.21, 0.245)], 0.0038, 4, 10))
    lid.put("hemp", wk.rope(circle(0.250, 0.337, 56), 0.017, closed=True))
    loop = [(-0.035, 0.345, -0.250), (-0.052, 0.378, -0.290), (0, 0.400, -0.318), (0.052, 0.378, -0.290), (0.035, 0.345, -0.250)]
    lid.put("hemp", wk.rope(wk.spline(loop, 24), 0.012))
    lid.put("ochrecord", wk.box((0, 0.338, 0.266), (0.045, 0.030, 0.022), 0.008))
    for x in (-0.07, 0.07):
        lid.put("ochrecord", wk.torus((x, 0.318, -0.262), 0.024, 0.0075, "X", 18, 6))
    lid.move(0.05, 0.70, turn=(-100, 0, 0), ease="lid")
    for slot, tier in TIERS:
        low = c.part(tier)
        for y in (0.055, 0.262):
            r = _basket_radius(y) + 0.031
            low.put(slot, wk.sweep(circle(r, y, 56), 1.0, closed=True, section=[(-0.012, -0.002), (-0.012, 0.003), (0.012, 0.003), (0.012, -0.002)], up=[(math.cos(TAU * i / 56), 0, math.sin(TAU * i / 56)) for i in range(56)]))
            for k in range(14):
                a = TAU * (k + 0.5) / 14
                low.put(slot, stud((math.cos(a) * (r + 0.004), y, math.sin(a) * (r + 0.004)), (math.cos(a), 0, math.sin(a)), 0.008))
        low.put(slot, wk.box((0, 0.262, _basket_radius(0.262) + 0.036), (0.06, 0.062, 0.010), 0.004))
    return c


# ---------------------------------------------------------------- 3. long case
@container
def long_case():
    """Weapon case, 1.40 x 0.40 m: tarred boat planks with iron corners; the hasp flips up and
    the lid stays standing over the reed knife and the gaff hook on their straw."""
    c = Container("stillmere_long_case", 41, 1.6)
    rng = random.Random(41)
    w, h, d = 1.36, 0.270, 0.46
    body = c.part("Body")
    for side in (1, -1):
        for k in range(3):
            y = 0.048 + 0.0745 * k
            body.put("valewood", binder.plank((0, y, side * d / 2), (w, 0.0725, 0.030), 3 * k + side + 40, "X", 3))
            body.put("valewood", binder.plank((side * (w / 2 - 0.008), y, 0), (0.030, 0.0725, d - 0.030), 3 * k + side + 50, "Z"))
        body.put("valewood", binder.plank((0, 0.245, side * d / 2), (w + 0.012, 0.042, 0.040), 60 + side, "X", 2))
        body.put("valewood", binder.plank((side * (w / 2 - 0.008), 0.245, 0), (0.040, 0.042, d - 0.03), 62 + side, "Z"))
    body.put("valewood", wk.box((0, 0.022, 0), (w + 0.012, 0.036, d + 0.012), 0.005))
    body.put("reed", wk.box((0, 0.085, 0), (w - 0.05, 0.095, d - 0.04), 0.02))
    for x in (-1, 1):
        for z in (-1, 1):
            body.put("marshiron", wk.box((x * (w / 2 - 0.022), 0.134, z * (d / 2 + 0.019)), (0.060, 0.268, 0.008), 0.003))
            body.put("marshiron", wk.box((x * (w / 2 + 0.014), 0.134, z * (d / 2 - 0.020)), (0.008, 0.268, 0.062), 0.003))
            for y in (0.030, 0.135, 0.240):
                body.put("marshiron", stud((x * (w / 2 - 0.022), y, z * (d / 2 + 0.024)), (0, 0, z), 0.010))
                body.put("marshiron", stud((x * (w / 2 + 0.019), y, z * (d / 2 - 0.020)), (x, 0, 0), 0.010))
        # Ring pull on each end.
        body.put("marshiron", wk.box((x * (w / 2 + 0.013), 0.175, 0), (0.008, 0.048, 0.085), 0.003))
        body.put("marshiron", wk.torus((x * (w / 2 + 0.026), 0.130, 0), 0.040, 0.0085, "X", 24, 8))
    body.put("marshiron", wk.box((0, 0.190, d / 2 + 0.022), (0.075, 0.120, 0.008), 0.003))
    body.put("marshiron", wk.torus((0, 0.180, d / 2 + 0.030), 0.014, 0.0050, "Y", 16, 6))
    for x in (-0.028, 0.028):
        for y in (0.150, 0.232):
            body.put("marshiron", stud((x, y, d / 2 + 0.026), (0, 0, 1), 0.0065))
    straw(body, rng, 420, w / 2 - 0.028, d / 2 - 0.022, 0.125, 0.180, 0.17, 0.0034)
    # Reed knife: broad blade, cord-bound grip, butt cap.
    goods = c.part("Goods")  # taken away once found
    knife = T(0.02, 0.205, 0.045) @ R(-104) @ R(90, "X") @ Matrix.Scale(1.14, 4)
    goods.put("marshsteel", wk.blade([(-0.040, 0), (-0.046, 0.26), (-0.044, 0.47), (0.004, 0.600)], [(0.040, 0), (0.052, 0.24), (0.050, 0.42), (0.004, 0.600)], 0.012, 0.3, None, 40, False, 0.45, 3, 4), knife)
    goods.put("marshiron", wk.box((0, -0.006, 0), (0.096, 0.030, 0.034), 0.006), knife)
    goods.put("oak", wk.lathe([(0, -0.270), (0.022, -0.270), (0.020, -0.15), (0.024, -0.02), (0, -0.02)], 18, 0.002), knife)
    goods.put("ochrecord", wk.whipping(-0.245, -0.035, 0.0215, 0.0060), knife)
    goods.put("marshiron", wk.lathe([(0, -0.300), (0.022, -0.298), (0.028, -0.280), (0.022, -0.262), (0, -0.262)], 18, 0.002), knife)
    # Gaff: wooden haft and a forged hook.
    foot, neck = Vector((0.090, 0.200, 0.150)), Vector((0.420, 0.222, -0.040))
    along = (neck - foot).normalized()
    haft = wk.aim(along, foot)
    reach = (neck - foot).length
    goods.put("oak", wk.lathe([(0, 0), (0.021, 0.004), (0.017, reach * 0.5), (0.019, reach), (0, reach)], 16, 0.002), haft)
    for a, b in ((0.02, 0.12), (reach - 0.13, reach - 0.01)):
        goods.put("ochrecord", wk.whipping(a, b, 0.0180, 0.0055), haft)
    hook = [neck, neck + along * 0.07, (0.540, 0.222, -0.135), (0.600, 0.222, -0.110), (0.600, 0.222, -0.050), (0.548, 0.222, -0.022), (0.512, 0.222, -0.048)]
    goods.put("marshiron", wk.sweep(wk.spline([tuple(p) for p in hook], 40), lambda f: 0.0135 * (1 - f ** 4) + 0.0008, 8))
    goods.put("marshiron", wk.ring_band(reach - 0.005, 0.016, 0.019, 0.004, 16), haft)
    # Lid: a shallow plank tray that stands open behind the box.
    hinge = (0, h, -d / 2 - 0.016)
    lid = c.part("Lid", hinge)
    for side in (1, -1):
        lid.put("valewood", binder.plank((0, h + 0.048, side * d / 2), (w, 0.090, 0.030), 70 + side, "X", 2))
        lid.put("valewood", binder.plank((side * (w / 2 - 0.008), h + 0.048, 0), (0.032, 0.090, d - 0.030), 72 + side, "Z"))
        lid.put("valewood", binder.plank((0, h + 0.012, side * (d / 2 + 0.004)), (w + 0.012, 0.022, 0.034), 76 + side, "X", 4))
    for k in range(4):
        z = -d / 2 + 0.058 + 0.1147 * k
        lid.put("valewood", binder.plank((0, h + 0.108, z), (w + 0.010, 0.030, 0.1135), 80 + k, "X", 2))
    for x in (-1, 1):
        for z in (-1, 1):
            lid.put("marshiron", wk.box((x * (w / 2 - 0.022), h + 0.064, z * (d / 2 + 0.019)), (0.060, 0.118, 0.008), 0.003))
            lid.put("marshiron", wk.box((x * (w / 2 - 0.022), h + 0.126, z * (d / 2 - 0.022)), (0.060, 0.008, 0.075), 0.003))
            lid.put("marshiron", stud((x * (w / 2 - 0.022), h + 0.092, z * (d / 2 + 0.024)), (0, 0, z), 0.010))
    for x in (-0.36, 0.36):
        lid.put("marshiron", wk.box((x, h + 0.030, d / 2 + 0.018), (0.075, 0.040, 0.008), 0.003))
        lid.put("marshiron", wk.sweep([(x - 0.045, h, -d / 2 - 0.019), (x + 0.045, h, -d / 2 - 0.019)], 0.011, 8))
    lid.move(0.24, 1.0, turn=(-103, 0, 0), ease="lid")
    hasp = c.part("Hasp", (0, h + 0.050, d / 2 + 0.034), "Lid")
    hasp.put("marshiron", wk.solid([(-0.026, 0.014), (0.026, 0.014), (0.022, -0.062), (0.0, -0.080), (-0.022, -0.062)], 0.008, 0.002), T(0, h + 0.050, d / 2 + 0.036))
    hasp.put("marshiron", wk.sweep([(-0.036, h + 0.058, d / 2 + 0.030), (0.036, h + 0.058, d / 2 + 0.030)], 0.009, 8))
    hasp.put("pitch", wk.box((0, h + 0.000, d / 2 + 0.041), (0.012, 0.034, 0.003), 0.001))
    hasp.move(0.0, 0.26, turn=(-125, 0, 0), ease="lid")
    for slot, tier in TIERS:
        low = c.part(tier)
        for x in (-0.36, 0.36):
            for z in (-1, 1):
                low.put(slot, wk.box((x, 0.134, z * (d / 2 + 0.024)), (0.058, 0.268, 0.008), 0.003))
                for y in (0.035, 0.100, 0.170, 0.235):
                    low.put(slot, stud((x, y, z * (d / 2 + 0.029)), (0, 0, z), 0.009))
        for z in (-1, 1):
            low.put(slot, wk.box((0, 0.020, z * (d / 2 + 0.025)), (w + 0.050, 0.034, 0.008), 0.003))
        for x in (-1, 1):
            low.put(slot, wk.box((x * (w / 2 + 0.021), 0.020, 0), (0.008, 0.034, d + 0.050), 0.003))
    return c


# ---------------------------------------------------------------- 4. clothes trunk
@container
def trunk():
    """Clothes trunk, 0.90 m: plank box, domed lid thatched with reed bundles, two eel-leather
    straps with buckles that come undone before the lid swings back."""
    c = Container("stillmere_trunk", 11)
    w, h, d = 0.90, 0.26, 0.46
    body = c.part("Body")
    for side in (1, -1):
        for k in range(3):
            y = 0.045 + 0.078 * k
            body.put("valewood", binder.plank((0, y, side * d / 2), (w - 0.02, 0.075, 0.026), 3 * k + side + 5, "X"))
            body.put("valewood", binder.plank((side * w / 2, y, 0), (0.026, 0.075, d - 0.02), 3 * k + side + 9, "Z"))
    body.put("tarwood", wk.box((0, 0.016, 0), (w - 0.012, 0.028, d - 0.012), 0.004))
    for x in (-1, 1):
        for z in (-1, 1):
            body.put("tarwood", wk.box((x * (w / 2 - 0.016), h / 2 - 0.006, z * (d / 2 - 0.016)), (0.042, h - 0.016, 0.042), 0.004))
            for y in (0.035, h - 0.03):
                body.put("marshiron", wk.box((x * (w / 2 - 0.012), y, z * (d / 2 - 0.012)), (0.052, 0.062, 0.052), 0.005))
                body.put("marshiron", stud((x * (w / 2 - 0.012), y, z * (d / 2 + 0.014)), (0, 0, z), 0.008))
    # Folded clothes: two stacks, a rolled towel and the rolled reed mat with its strap.
    body.put("barkcord", wk.box((0, 0.055, 0), (w - 0.05, 0.05, d - 0.05), 0.012))

    def fold(slot, x, y, z, sx, sy, sz, seed):
        body.put(slot, binder.soft_box((x, y, z), (sx, sy, sz), 7, 0.12, seed, 13, 28))

    for j, slot in enumerate(("saddle", "clay", "mossrag")):
        fold(slot, -0.215 + 0.006 * j, 0.112 + 0.062 * j, 0.015 - 0.008 * j, 0.37 - 0.012 * j, 0.064, 0.35, 3 + j)
    for x in (-0.30, -0.13):
        body.put("ochrecord", wk.box((x, 0.2685, -0.001), (0.014, 0.004, 0.31), 0.001))
    for j, slot in enumerate(("linen", "navycloth")):
        fold(slot, 0.065, 0.112 + 0.064 * j, -0.01, 0.20, 0.064, 0.34, 20 + j)
    body.put("linen", binder.rolled(0.058, 3.2, 0.013, 0.31, 4), T(0.065, 0.262, 0.012) @ R(90, "X"))
    fold("navycloth", 0.300, 0.105, 0.0, 0.25, 0.052, 0.37, 30)
    mat = T(0.305, 0.208, 0.0) @ R(90, "X")
    body.put("waxed", binder.rolled(0.080, 2.6, 0.015, 0.36, 7), mat)
    for i in range(30):
        a = TAU * i / 30
        p = (0.305 + 0.082 * math.cos(a), 0.208 + 0.082 * math.sin(a))
        body.put("reed", stick([(p[0], p[1], -0.178), (p[0], p[1], 0.0), (p[0], p[1], 0.178)], 0.0055, 4))
    body.put("leather", wk.torus((0.305, 0.208, 0.04), 0.087, 0.0085, "Z", 36, 8))
    # Domed lid, hinged on the back edge.
    hinge = (0, h, -d / 2)
    lid = c.part("Lid", hinge)
    rng = random.Random(3)

    def dome(a, r=0.0):
        """Point of the lid's section: a from 0 (front edge) to pi (back edge)."""
        return h + (0.17 + r) * math.sin(a) ** 0.8, (d / 2 + 0.01 + r) * math.cos(a)

    lid.put("bark", surface(lambda u, v: (-w / 2 + w * u, *dome(math.pi * v, -0.006)), 6, 18, 0.014))
    # Thatch: a close bed of reeds running front to back, and a looser layer over it.
    for step, lift, radius, ragged in ((0.0108, 0.001, 0.0078, 0.03), (0.0128, 0.0105, 0.0058, 0.16)):
        count = int(w / step)
        for i in range(count + 1):
            x = -w / 2 + w * i / count + rng.uniform(-0.002, 0.002)
            a0, a1 = rng.uniform(0.01, ragged), math.pi - rng.uniform(0.01, ragged)
            run = rng.uniform(-0.007, 0.007)
            up = lift + rng.uniform(0.0, 0.004)
            pts = [(x + run * f, *dome(a0 + (a1 - a0) * f, up)) for f in (j / 8 for j in range(9))]
            slot = ("reed", "ochrecord", "reed", "ochrecord", "reed", "waxed")[rng.randrange(6)]
            lid.put(slot, wk.sweep(pts, radius * rng.uniform(0.85, 1.1), 4))
    # Ragged tips over the front eave.
    for i in range(78):
        x = -w / 2 + w * (i + 0.5) / 78
        y0, z0 = dome(rng.uniform(0.10, 0.20), 0.012)
        lid.put("reed", wk.sweep([(x, y0, z0), (x + rng.uniform(-0.006, 0.006), h + rng.uniform(-0.004, 0.012), d / 2 + rng.uniform(0.030, 0.042))], lambda f: 0.0042 * (1 - 0.7 * f), 4))
    # Inside of the lid: the ties that hold the bundles.
    for x in (-0.33, -0.11, 0.11, 0.33):
        lid.put("barkcord", wk.sweep([(x, *dome(math.pi * j / 16, -0.022)) for j in range(1, 16)], 0.0065, 4))
    for side in (-1, 1):
        ring = [dome(math.pi * j / 20, -0.010) for j in range(21)]
        lid.put("tarwood", wk.solid([(z, y - h) for y, z in ring], 0.016, 0.002), T(side * (w / 2 - 0.010), h, 0) @ R(-90, "Y"))
    # Gable ends: upright reeds, a bound reed roll round the edge and stitched bands.
    for side in (-1, 1):
        for i in range(29):
            a = math.radians(8 + 164 * i / 28)
            top_y, z = dome(a, -0.004)
            lid.put("reed" if i % 4 else "ochrecord", wk.sweep([(side * (w / 2 + 0.002), h + 0.012, z), (side * (w / 2 + 0.006), top_y, z)], 0.0075, 4))
        edge = [(side * (w / 2 + 0.008), *dome(math.pi * j / 28, 0.006)) for j in range(29)]
        lid.put("reed", wk.sweep(edge, 0.019, 8))
        for j in range(2, 28, 2):
            tangent = (Vector(edge[j + 1]) - Vector(edge[j - 1])).normalized()
            lid.put("ochrecord", wk.torus((0, 0, 0), 0.0205, 0.0032, "Y", 9, 4), wk.aim(tangent, edge[j]))
        band = [(side * (w / 2 - 0.085), *dome(math.pi * f, 0.019)) for f in (j / 24 for j in range(1, 24))]
        lid.put("ochrecord", wk.sweep(band, 0.0055, 5))
    for z in (d / 2 + 0.016, -d / 2 - 0.016):
        lid.put("reed", wk.sweep([(-w / 2 - 0.008, h + 0.012, z), (w / 2 + 0.008, h + 0.012, z)], 0.018, 9))
        for i in range(19):
            lid.put("ochrecord", wk.torus((-w / 2 + 0.02 + i * (w - 0.04) / 18, h + 0.012, z), 0.0195, 0.0030, "X", 9, 4))
    lid.move(0.38, 1.0, turn=(-100, 0, 0), ease="lid")
    # Straps: the part over the lid travels with it; the front tongues drop.
    for x in (-0.22, 0.22):
        over = [(x, *dome(math.pi * j / 12, 0.030)) for j in range(13)]
        binder.belt(lid, over, lambda q: (0, q[1] - h, q[2]), 0.058, 0.006, "leather")
        for a in (0.55, 1.25, 1.90, 2.55):
            y, z = dome(a, 0.037)
            lid.put("marshiron", stud((x, y, z), (0, y - h, z), 0.0075))
        side = "L" if x < 0 else "R"
        flap = c.part("Flap" + side, (x, 0.10, d / 2 + 0.028))
        binder.belt(flap, [(x, 0.10, d / 2 + 0.028), (x, 0.19, d / 2 + 0.032), (x, h + 0.020, d / 2 + 0.038)], (0, 0, 1), 0.055, 0.006, "leather")
        flap.move(0.12 if x < 0 else 0.2, 0.42 if x < 0 else 0.5, turn=(112, 0, 0), ease="drop")
        binder.belt(body, [(x, 0.0, d / 2 + 0.018), (x, 0.11, d / 2 + 0.018)], (0, 0, 1), 0.062, 0.006, "leather")
        binder.buckle(body, T(x, 0.11, d / 2 + 0.036), 0.076, 0.064, "bronze")
        binder.belt(body, [(x, 0.0, -d / 2 - 0.018), (x, h, -d / 2 - 0.018)], (0, 0, -1), 0.055, 0.005, "leather")
    # Value trims.
    for slot, tier in TIERS:
        low = c.part(tier)
        for y in (0.022, h - 0.016):
            for z in (-1, 1):
                low.put(slot, wk.box((0, y, z * (d / 2 + 0.017)), (w + 0.04, 0.03, 0.006), 0.002))
                for x in range(-3, 4):
                    low.put(slot, stud((x * w / 7, y, z * (d / 2 + 0.020)), (0, 0, z), 0.007))
            for x in (-1, 1):
                low.put(slot, wk.box((x * (w / 2 + 0.017), y, 0), (0.006, 0.03, d + 0.04), 0.002))
    return c


# ---------------------------------------------------------------- 5. casket
def _oval(a, scale=1.0):
    """Point of the casket's plan: a rounded oval 0.25 x 0.18."""
    c, s = math.cos(a), math.sin(a)
    e = 2 / 2.5
    return 0.122 * scale * math.copysign(abs(c) ** e, c), 0.088 * scale * math.copysign(abs(s) ** e, s)


def _band(part, slot, y, scale, half, thick=0.004):
    pts, ups = [], []
    for i in range(64):
        x, z = _oval(TAU * i / 64, scale)
        pts.append((x, y, z))
        ups.append((x / 0.122 ** 2, 0, z / 0.088 ** 2))
    part.put(slot, wk.sweep(pts, 1.0, closed=True, section=[(-half, -0.002), (-half, thick * 0.6), (-half * 0.5, thick), (half * 0.5, thick), (half, thick * 0.6), (half, -0.002)], up=ups))


@container
def casket():
    """Keepsake casket, 0.25 m: pale alder staves; the medallion turns its latch off the lid,
    then the lid lifts on the toy boat, the shell, the pebbles and the knotted straw."""
    c = Container("stillmere_casket", 51, 1.6)
    rng = random.Random(51)
    body = c.part("Body")

    def wall(u, v):
        a = -TAU * u
        groove = max(0.0, math.cos(26 * a)) ** 12
        x, z = _oval(a, 0.955 + 0.045 * math.sin(v * math.pi * 0.8 + 0.3) - 0.022 * groove)
        return x, 0.006 + 0.104 * v, z

    body.put("linden", surface(wall, 156, 6, 0.011, ring=True))
    body.put("oak", wk.lathe([(0, 0.0), (0.112, 0.0), (0.118, 0.008), (0.112, 0.022), (0, 0.022)], 48, 0.002, 0.73))
    body.put("tarwood", wk.lathe([(0, 0.056), (0.107, 0.056), (0.107, 0.066), (0, 0.070)], 40, 0.002, 0.71))
    _band(body, "leather", 0.020, 0.982, 0.0055)
    _band(body, "limewood", 0.104, 0.990, 0.0065, 0.0035)
    for x in (-0.082, 0.082):
        for front in (1, -1):
            z = _oval(math.acos(math.copysign((abs(x) / 0.122) ** 1.25, x)), 1.0)[1] * front
            binder.belt(body, [(x, 0.006, z), (x, 0.056, z * 1.01), (x, 0.108, z)], (x * 4, 0, front), 0.011, 0.0035, "leather")
    # Pebble bed.
    for i in range(62):
        a, r = i * 2.4, math.sqrt((i + 0.5) / 62)
        x, z = _oval(a, 0.82 * r)
        body.put(("stone", "slate", "stone", "clay", "barnacle")[i % 5], wk.pebble((x, 0.074 + rng.uniform(-0.002, 0.006), z), (rng.uniform(0.008, 0.013), 0.007, rng.uniform(0.007, 0.011)), i, 0.1, 2))
    # Toy boat: hollow hull, thwart, mast and yard.
    boat = T(-0.040, 0.099, -0.004) @ R(16)
    arc = [(math.cos(t), -math.sin(t)) for t in (math.pi * k / 10 for k in range(11))]
    hull = arc + [(0.80 * s, 0.78 * q) for s, q in reversed(arc)]
    body.put("oak", wk.sweep([(-0.058 + 0.0116 * k, 0.006 * (abs(k - 5) / 5) ** 3, 0) for k in range(11)], lambda f: 0.0030 + 0.024 * math.sin(math.pi * f) ** 0.6, section=hull, up=[(0, 1, 0)] * 11), boat)
    body.put("linden", wk.box((0.012, -0.004, 0), (0.014, 0.004, 0.044), 0.001), boat)
    body.put("linden", wk.sweep([(-0.004, -0.018, 0), (-0.004, 0.047, 0)], 0.0046, 8), boat)
    body.put("linden", wk.sweep([(-0.030, 0.041, 0), (0.026, 0.032, 0)], 0.0024, 6), boat)
    body.put("hemp", stick([(-0.055, 0.008, 0), (-0.028, 0.041, 0), (-0.004, 0.046, 0)], 0.0008, 3, 8), boat)
    # Scallop shell, ribbed, propped on the pebbles.
    shell = T(0.022, 0.092, 0.040) @ R(-36, "X") @ Matrix.Scale(1.25, 4)

    def fan(u, v):
        a = math.radians(-68 + 136 * u)
        r = v * (0.036 + 0.0018 * abs(math.sin(u * math.pi * 9)))
        return r * math.sin(a), 0.010 * math.sin(v * math.pi * 0.85) * math.cos(a * 0.9) + 0.0022 * math.cos(u * TAU * 9) * v, -r * math.cos(a) + 0.014

    body.put("shell", surface(fan, 54, 7, 0.003), shell)
    # Knotted straw tassel.
    knot = Vector((0.062, 0.100, -0.008))
    body.put("reed", wk.pebble(knot, (0.014, 0.013, 0.014), 4, 0.25, 3))
    for k in range(3):
        body.put("ochrecord", wk.torus((0, 0, 0), 0.0115, 0.0035, "Y", 14, 6), T(*knot) @ R(60 * k, "Z") @ R(35, "X") @ T(0, 0.004 * (k - 1), 0))
    for k in range(26):
        a = k * 2.4
        end = knot + Vector((0.022 + 0.014 * math.cos(a), -0.022 + 0.004 * math.sin(a * 3), 0.022 * math.sin(a)))
        body.put("reed", stick([knot, knot.lerp(end, 0.5) + Vector((0, 0.006, 0)), end], 0.0018, 3))
        if k < 12:
            body.put("reed", stick([knot, knot + Vector((0.008 * math.cos(a), 0.024 + 0.004 * (k % 3), 0.008 * math.sin(a)))], 0.0018, 3))
    # Domed lid with its cork knob, hinged at the back.
    hinge = (0, 0.114, -0.090)
    lid = c.part("Lid", hinge)
    profile = wk.spline([(1.020, 0.112, 0), (1.040, 0.128, 0), (0.965, 0.146, 0), (0.740, 0.159, 0), (0.420, 0.166, 0), (0.060, 0.169, 0)], 13)

    def cover(u, v):
        scale, y = profile[int(round(v * 12))][:2]
        x, z = _oval(-TAU * u, float(scale))
        return x, float(y), z

    lid.put("linden", surface(cover, 72, 12, 0.010, ring=True))
    lid.put("linden", wk.lathe([(0, 0.157), (0.011, 0.158), (0.011, 0.1685), (0, 0.169)], 16, 0.001))
    _band(lid, "limewood", 0.118, 1.028, 0.0050, 0.0035)
    lid.put("ash", wk.lathe([(0, 0.166), (0.017, 0.166), (0.019, 0.172), (0.023, 0.196), (0.020, 0.200), (0, 0.200)], 20, 0.002))
    for x in (-0.045, 0.045):
        lid.put("bronze", wk.sweep([(x - 0.014, 0.113, -0.091), (x + 0.014, 0.113, -0.091)], 0.0048, 8))
    lid.move(0.34, 1.0, turn=(-105, 0, 0), ease="lid")
    # Medallion latch: a rosette whose tongue hooks over the lid.
    centre = (0, 0.072, 0.098)
    medal = c.part("Medallion", centre)
    facing = wk.aim((0, 0, 1), (0, 0.072, 0.092))
    medal.put("bronze", wk.lathe([(0, 0), (0.028, 0), (0.028, 0.007), (0.024, 0.010), (0.021, 0.007), (0, 0.008)], 32, 0.001), facing)
    for k in range(8):
        a = TAU * k / 8
        tip = (0.019 * math.sin(a), 0.072 + 0.019 * math.cos(a), 0.1015)
        medal.put("brass", wk.sweep([(0, 0.072, 0.1015), tip], lambda f: 0.0042 * (1 - 0.8 * f), 6))
    medal.put("brass", stud((0, 0.072, 0.102), (0, 0, 1), 0.0075))
    binder.belt(medal, [(0, 0.092, 0.101), (0, 0.108, 0.103), (0, 0.126, 0.101)], (0, 0, 1), 0.012, 0.004, "bronze")
    medal.move(0.0, 0.30, turn=(0, 0, -100))
    for slot, tier in TIERS:
        low = c.part(tier)
        for y in (0.010, 0.088):
            _band(low, slot, y, 1.004 if y > 0.05 else 0.992, 0.0075, 0.0045)
            for k in range(10):
                x, z = _oval(TAU * (k + 0.5) / 10, 1.045)
                low.put(slot, stud((x, y, z), (x / 0.122 ** 2, 0, z / 0.088 ** 2), 0.0048))
        low.put(slot, wk.torus((0, 0.072, 0.096), 0.033, 0.0038, "Z", 32, 8))
    return c


# ---------------------------------------------------------------- 6. page case
def _wax_half(side):
    """Half of the seal that bridges the joint of the cap; the other half mirrors it."""
    outline = [(0.0, -0.036)]
    for k in range(9):
        a = -math.pi / 2 + math.pi * k / 8
        r = 0.034 + 0.004 * math.sin(k * 2.7)
        outline.append((r * math.cos(a), r * math.sin(a)))
    outline += [(0.0, 0.036), (0.006, 0.012), (-0.001, -0.004), (0.005, -0.020)]
    pts = [(side * x, y) for x, y in outline]
    return wk.solid(pts if side > 0 else pts[::-1], 0.012, 0.004)


@container
def page_case():
    """Page case, 0.60 m: waxed reed tube with a shoulder strap. The wax seal breaks in two,
    the cap comes off and is set down, and the rolled pages slide up."""
    c = Container("stillmere_page_case", 61, 2.0)
    r, joint = 0.130, 0.462
    body = c.part("Body")
    body.put("reedcloth", wk.lathe([(0, 0.012), (r - 0.004, 0.012), (r, 0.03), (r, joint - 0.004), (r - 0.004, joint), (r - 0.012, joint), (r - 0.012, 0.035), (0, 0.035)], 48, 0.0015))
    for y, half in ((0.024, 0.024), (0.085, 0.009), (0.385, 0.007)):
        body.put("marshbronze", wk.ring_band(y, half, r, 0.0055, 48))
    body.put("barkcord", wk.lathe([(r - 0.003, 0.400), (r + 0.001, 0.402), (r + 0.001, 0.456), (r - 0.003, 0.458)], 48, 0.0))
    for k in range(60):
        a = TAU * k / 60
        x, z = (r + 0.003) * math.cos(a), (r + 0.003) * math.sin(a)
        body.put("reed", wk.sweep([(x, 0.398, z), (x, 0.428, z), (x, 0.458, z)], 0.0052, 4))
    body.put("ochrecord", wk.torus((0, 0.400, 0), r + 0.007, 0.0045, "Y", 48, 6))
    for y in (0.090, 0.165, 0.240, 0.315):
        body.put("marshbronze", stud((0.04, y + 0.02, math.sqrt(r * r - 0.04 ** 2) + 0.001), (0.3, 0, 1), 0.006))
    body.put("barkcord", wk.sweep([(0.028, 0.095, 0.128), (0.028, 0.378, 0.128)], 0.0035, 6))
    # Shoulder strap: one loop on each side, resting on the ground.
    for s in (-1, 1):
        body.put("marshiron", wk.box((s * (r + 0.006), 0.370, 0), (0.014, 0.050, 0.040), 0.004))
        body.put("bronze", wk.torus((s * (r + 0.022), 0.378, 0), 0.019, 0.0050, "Z", 20, 8))
        path = [(s * (r + 0.028), 0.362, 0.0), (s * (r + 0.072), 0.270, 0.012), (s * (r + 0.092), 0.110, 0.030),
                (s * (r + 0.080), 0.030, 0.035), (s * (r + 0.045), 0.024, -0.005), (s * (r + 0.022), 0.040, -0.030), (s * (r + 0.003), 0.085, -0.030)]
        binder.belt(body, path, (s * 0.75, 0.25, 0.65), 0.040, 0.0055, "leather")
        binder.belt(body, [(s * (r + 0.014), 0.388, 0), (s * (r + 0.036), 0.378, 0.004), (s * (r + 0.030), 0.340, 0.002)], (s, 0.4, 0.6), 0.038, 0.0055, "saddle")
        body.put("marshiron", stud((s * (r - 0.010), 0.085, -0.084), (s * 0.7, 0, -0.7), 0.010))
    # The pages: rolled sheets and a folded map standing inside.
    pages = c.part("Pages")
    for k, (x, z, h, rr) in enumerate(((-0.050, 0.030, 0.405, 0.038), (0.042, 0.048, 0.385, 0.036), (0.052, -0.035, 0.420, 0.034))):
        pages.put("parchment", binder.rolled(rr, 3.2, 0.0070, h, 3 + k), T(x, 0.046 + h / 2, z))
        pages.put("ochrecord", wk.torus((x, 0.046 + h * 0.80 - 0.02 * k, z), rr + 0.002, 0.0028, "Y", 24, 6))
    pages.put("parchment", surface(lambda u, v: (
        -0.088 * math.cos(2.2 * u - 0.2), 0.05 + (0.440 - 0.018 * abs(math.sin(u * 11)) - 0.02 * u) * v,
        -0.088 * math.sin(2.2 * u - 0.2)), 18, 6, 0.0025))
    pages.move(0.60, 1.0, shift=(0, 0.150, 0), ease="lid")
    # Cap with the amber seal disc and its pressed reed leaves.
    cap = c.part("Cap", (0, joint, 0))
    cap.put("marshbronze", wk.lathe([(r - 0.010, joint), (r + 0.010, joint), (r + 0.010, joint + 0.022), (r + 0.004, joint + 0.030), (r + 0.003, joint + 0.085), (r + 0.008, joint + 0.094), (r + 0.004, joint + 0.104), (0, joint + 0.104), (0, joint + 0.096), (r - 0.012, joint + 0.094), (r - 0.010, joint)], 48, 0.0015))
    cap.put("resin", wk.lathe([(0, joint + 0.103), (r - 0.002, joint + 0.103), (r + 0.002, joint + 0.116), (r - 0.010, joint + 0.129), (r - 0.026, joint + 0.130), (r - 0.032, joint + 0.124), (0, joint + 0.126)], 56, 0.003, 1.0, 0, 0.0022, random.Random(4)))
    y = joint + 0.1275
    cap.put("wax", wk.sweep([(0, y, 0.070), (0.004, y, 0.0), (-0.002, y, -0.050)], 0.0040, 6))
    for z, side, lean, size in ((-0.050, 0, 0.0, 0.058), (-0.008, -1, 0.75, 0.064), (-0.008, 1, 0.75, 0.064), (0.038, -1, 0.95, 0.052), (0.038, 1, 0.95, 0.052)):
        a = side * lean
        tip = Vector((math.sin(a) * size, 0, -math.cos(a) * size))
        base = Vector((0, y, z))
        leaf = [(-0.004, 0), (0, 0.011), (0.55, 0.0)]
        cap.put("wax", wk.sweep([base, base + tip * 0.45, base + tip], lambda f: 0.0010 + 0.0095 * math.sin(math.pi * min(1, f * 0.92)), section=[(1, 0), (0, 0.42), (-1, 0), (0, -0.2)]))
    cap.move(0.22, 0.44, shift=(0, 0.215, 0))
    cap.move(0.42, 0.66, shift=(0.285, 0, 0.215), turn=(0, 35, 0))
    cap.move(0.55, 0.86, shift=(0, -(joint + 0.215), 0))
    for side, name in ((-1, "SealL"), (1, "SealR")):
        at = (side * 0.001, joint + 0.002, r + 0.016)
        half = c.part(name, at)
        half.put("resin", _wax_half(side), T(*at))
        half.put("wax", wk.sweep([(side * 0.004, joint - 0.018, r + 0.023), (side * 0.020, joint + 0.008, r + 0.023)], lambda f: 0.0035 * math.sin(math.pi * (0.1 + 0.8 * f)), 6))
        half.move(0.0 if side < 0 else 0.03, 0.16, shift=(side * 0.022, 0.004, 0.016), turn=(0, 0, side * -18))
        half.move(0.14, 0.34, shift=(side * 0.040, -(joint - 0.006), 0.045), turn=(-90, side * 25, 0), ease="drop")
    for slot, tier in TIERS:
        low = c.part(tier)
        for y, h in ((0.058, 0.012), (0.352, 0.014)):
            low.put(slot, wk.ring_band(y, h, r, 0.0085, 48))
            for k in range(12):
                a = TAU * (k + 0.5) / 12
                low.put(slot, stud(((r + 0.0075) * math.cos(a), y, (r + 0.0075) * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.0062))
        for k in range(4):
            a = TAU * k / 4 + math.pi / 4
            low.put(slot, wk.sweep([((r + 0.003) * math.cos(a), y, (r + 0.003) * math.sin(a)) for y in (0.06, 0.21, 0.35)], 0.0060, 6))
    return c
