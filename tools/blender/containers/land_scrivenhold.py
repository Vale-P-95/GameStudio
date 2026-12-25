"""Scrivenhold, the city of archives (plates 00, 13, 14): dark waxed walnut, indigo cloth and
blue leather, pale limed wood, old brass, black ink, parchment and dark amber wax.

The cache is not hung or sunk: its origin is the centre of the cabinet's footprint on the floor."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, surface, weapon_kit as wk

CONTAINERS = {}


def container(fn):
    CONTAINERS["scrivenhold_" + fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- shared small things
def smooth(a, b, x):
    f = min(1.0, max(0.0, (x - a) / (b - a)))
    return f * f * (3 - 2 * f)


def interp(x, pairs):
    if x <= pairs[0][0]:
        return pairs[0][1]
    for (a, p), (b, q) in zip(pairs, pairs[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return pairs[-1][1]


def block(p, slot, centre, size, bevel=0.003, segments=1):
    p.put(slot, wk.box(centre, size, bevel, segments))


def rod(p, slot, a, b, r, seg=8):
    p.put(slot, wk.sweep([a, b], r, seg))


def tape(p, slot, path, up, width, thick):
    p.put(slot, wk.sweep(path, 1.0, section=wk.strap(width, thick), up=[up] * len(path) if not callable(up) else [up(q) for q in path]))


def disc(p, slot, centre, r, thick, normal=(0, 1, 0), seg=14):
    prof = [(0, 0), (r * 0.92, 0), (r, thick * 0.3), (r, thick * 0.7), (r * 0.92, thick), (0, thick)]
    p.put(slot, wk.lathe(prof, seg, 0.0), wk.aim(normal, centre))


def stud(p, slot, at, normal, r):
    """A light rivet for the value trims."""
    p.put(slot, wk.lathe([(r, -r * 0.3), (r * 0.9, r * 0.3), (r * 0.5, r * 0.55), (0, r * 0.65)], 8, 0.0), wk.aim(normal, at))


def ink_bottle(p, at, r, h, cap="brass"):
    """Square-shouldered dark ink bottle with a metal screw cap."""
    m = Matrix.Translation(at)
    p.put("navyscale", wk.lathe([(0, 0), (r * 0.9, 0), (r, r * 0.12), (r, h * 0.62), (r * 0.8, h * 0.72), (r * 0.45, h * 0.76), (r * 0.45, h * 0.84), (0, h * 0.84)], 16, 0.002), m)
    p.put(cap, wk.lathe([(0, h * 0.82), (r * 0.62, h * 0.82), (r * 0.66, h * 0.86), (r * 0.62, h), (0, h)], 16, 0.0012), m)


def sprigs(p, base, tip, count, head, seed=1, spread=0.035):
    """Dried flowers: thin stems fanning from `base` towards `tip`, with small blossoms."""
    rng = random.Random(seed)
    base, tip = Vector(base), Vector(tip)
    for i in range(count):
        end = tip + Vector((rng.uniform(-spread, spread), rng.uniform(-spread, spread) * 0.4, rng.uniform(-spread, spread) * 0.5))
        mid = base.lerp(end, 0.55) + Vector((0, spread * 0.25, 0))
        line = wk.spline([base, mid, end], 8)
        p.put("mossreed", wk.sweep(line, 0.0016, 4))
        along = (end - mid).normalized()
        for k in range(head):
            q = end - along * k * 0.009 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.0042
            p.put("auroscale", wk.pebble(q, (0.0058, 0.0048, 0.0058), i * 9 + k, 0.25, 1))


def sheet_flat(p, slot, at, w, d, turn=0.0, thick=0.0025, ragged=0.0, seed=1):
    """A sheet lying flat; `ragged` tears its edges."""
    rng = random.Random(seed)
    pts = []
    for side, (a, b) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
        for k in range(5 if ragged else 1):
            f = k / (5 if ragged else 1)
            x = (a[0] + (b[0] - a[0]) * f) * w / 2
            y = (a[1] + (b[1] - a[1]) * f) * d / 2
            pts.append((x + rng.uniform(-ragged, ragged), y + rng.uniform(-ragged, ragged)))
    m = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X")
    p.put(slot, wk.solid(pts, thick, 0.0006, 1), m)


# ---------------------------------------------------------------- bundle
@container
def bundle():
    """Traveller's bundle, 0.35 m: indigo cloth folded square and gathered over the coins, tied
    with a grey linen tape. The tape comes loose, then the cloth opens flat."""
    c = Container("scrivenhold_bundle", 21, seconds=1.8)
    a0 = math.radians(22)  # turn of the square

    def square(t, p):
        """Radius factor of a rounded square of half diagonal 1 towards the angle t."""
        x, z = math.cos(t - a0), math.sin(t - a0)
        return (abs(x) ** p + abs(z) ** p) ** (-1 / p)

    def closed(u, v):
        t = -TAU * u
        rad = 0.187 * square(t, 1.08)
        r = interp(v, ((0, 0.0015), (0.36, 0.84 * rad), (0.50, 0.99 * rad), (0.60, rad), (0.68, 0.92 * rad), (0.82, 0.55 * rad + 0.012), (0.93, 0.074), (1.0, 0.068)))
        y = interp(v, ((0, 0.0), (0.36, 0.0), (0.50, 0.012), (0.60, 0.034), (0.68, 0.056), (0.82, 0.084), (0.93, 0.100), (1.0, 0.116)))
        # Pleats running into the gather, and the four creases where the flaps meet.
        pleat = math.sin(13 * t + 1.3 * math.sin(3 * t))
        y += 0.0028 * pleat * smooth(0.66, 0.9, v)
        # Each flap laps over the next one: a sharp step running from a corner to the gather.
        lap = ((t - a0 - 0.35 * v) / (math.pi / 2)) % 1.0
        y += 0.026 * (lap - 0.5) * smooth(0.45, 0.66, v) * (1 - 0.75 * smooth(0.9, 1.0, v))
        r += 0.004 * pleat * smooth(0.8, 1.0, v)
        crease = max(0.0, math.cos(4 * (t - a0 - math.pi / 4))) ** 6
        y -= 0.014 * crease * smooth(0.55, 0.72, v) * (1 - smooth(0.86, 1.0, v))
        return (r * math.cos(t), y, r * math.sin(t))

    def flat(u, v):
        t = -TAU * u
        r = 0.0015 + (0.33 * square(t, 1.0) - 0.0015) * v
        y = 0.0045 * abs(math.sin(9 * t + 7 * v)) * smooth(0.15, 0.5, v) + 0.006 * smooth(0.9, 1.0, v) * square(t, 1.0)
        return (r * math.cos(t), y, r * math.sin(t))

    def hems(q, shape, lift):
        """The hemmed edge of each flap, from its corner into the gather."""
        for k in range(4):
            line = []
            for j in range(22):
                v = 0.40 + 0.60 * j / 21
                t = a0 + 0.35 * v + k * math.pi / 2 + 0.035
                u = (-t / TAU) % 1.0
                line.append(Vector(shape(u, v)) + Vector((0, lift, 0)))
            q.put("navycloth", wk.sweep(line, lambda f: 0.0052 - 0.0022 * f, 6))

    cloth = c.part("Cloth")
    cloth.put("navycloth", surface(closed, 96, 30, 0.005, ring=True))
    hems(cloth, closed, 0.0015)
    target = Piece("stillmere", 1)
    target.put("navycloth", surface(flat, 96, 30, 0.005, ring=True))
    hems(target, flat, 0.002)
    cloth.morph(target, 0.22, 0.95)

    # The coins rest high inside the folds and settle onto the flat cloth.
    coins = c.part("Coins", (0, 0.07, 0))
    rng = random.Random(8)
    for k in range(46):
        a, rr = k * 2.4, 0.052 * math.sqrt((k % 23) / 23)
        y = 0.078 + 0.052 * (k / 46) * (1 - rr / 0.075)
        tilt = (rng.uniform(-0.35, 0.35), 1, rng.uniform(-0.35, 0.35))
        disc(coins, "gold", (rr * math.cos(a), y, rr * math.sin(a)), 0.0165, 0.0045, tilt, 12)
    coins.move(0.3, 0.8, shift=(0, -0.068, 0))

    def ties(state):
        """Tied across the gather (0) or lying loose at the front of the open cloth (1)."""
        q = Piece("stillmere", 2)
        n = 26
        if not state:
            band = wk.spline([(-0.098, 0.092, 0.016), (-0.060, 0.120, 0.056), (0.004, 0.128, 0.070), (0.062, 0.120, 0.052), (0.096, 0.090, 0.006)], n)
            tails = [wk.spline([(0.004, 0.133, 0.072), (0.038, 0.130, 0.086), (0.074, 0.110, 0.098), (0.108, 0.086, 0.112)], n),
                     wk.spline([(0.004, 0.133, 0.072), (-0.006, 0.122, 0.096), (0.008, 0.098, 0.118), (0.020, 0.072, 0.142)], n)]
            knot = ((0.004, 0.133, 0.072), (0.020, 0.013, 0.015))
        else:
            band = wk.spline([(-0.20, 0.014, 0.115), (-0.12, 0.012, 0.150), (-0.05, 0.012, 0.125), (0.02, 0.012, 0.150), (0.08, 0.012, 0.135)], n)
            tails = [wk.spline([(0.08, 0.014, 0.135), (0.11, 0.012, 0.118), (0.15, 0.012, 0.130), (0.19, 0.012, 0.100)], n),
                     wk.spline([(0.08, 0.014, 0.135), (0.09, 0.012, 0.165), (0.12, 0.012, 0.180), (0.16, 0.012, 0.170)], n)]
            knot = ((0.08, 0.014, 0.135), (0.012, 0.005, 0.012))
        for path, width in ((band, 0.030), (tails[0], 0.030), (tails[1], 0.030)):
            flat_tape = [(-width / 2, 0), (-width / 2, 0.0022), (-width * 0.16, 0.0032), (width * 0.16, 0.0018), (width / 2, 0.0028), (width / 2, 0)]
            q.put("palerope", wk.sweep([tuple(v) for v in path], 1.0, section=flat_tape, ends=False, up=[(0, 1, 0) if state else (0, 0.75, 0.66)] * len(path)))
        q.put("palerope", wk.pebble(knot[0], knot[1], 4, 0.14, 3))
        return q

    knot = c.part("Tape")
    knot.take(ties(0))
    knot.morph(ties(1), 0.0, 0.5)

    # Value trims: metal tags on the four cloth corners (they open out with the cloth).
    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        def tags(shape, lift):
            q = Piece("stillmere", 3)
            for k in range(4):
                u = (-(a0 + k * math.pi / 2) / TAU) % 1.0
                end, back = Vector(shape(u, 1.0)), Vector(shape(u, 0.93))
                along = (end - back).normalized()
                m = wk.aim(along, end + Vector((0, lift, 0)))
                q.put(slot, wk.box((0, -0.008, 0), (0.026, 0.030, 0.012), 0.003, 1), m)
                q.put(slot, wk.torus((0, 0.012, 0), 0.008, 0.0028, "Z", 12, 6), m)
            return q

        low = c.part(tier)
        low.take(tags(closed, 0.002))
        low.morph(tags(flat, 0.004), 0.22, 0.95)
    return c


# ---------------------------------------------------------------- basket
def checker(put, point, up, cell_u, cell_v, horizontal, slots, lift=0.0):
    """One square of basket weave: three flat strips, lying along u or along v."""
    (u0, u1), (v0, v1) = cell_u, cell_v
    for k in range(3):
        f = (k + 0.5) / 3
        pts = []
        for j in range(5):
            g = 0.02 + 0.96 * j / 4
            u, v = (u0 + (u1 - u0) * g, v0 + (v1 - v0) * f) if horizontal else (u0 + (u1 - u0) * f, v0 + (v1 - v0) * g)
            arch = lift + 0.0022 * math.sin(math.pi * j / 4)
            n = Vector(up(u, v))
            pts.append(tuple(Vector(point(u, v)) + n * arch))
        size = math.dist(point(u0, v0), point(u0, v1)) if horizontal else math.dist(point(u0, v0), point(u1, v0))
        w = size / 3 * 0.84
        section = [(-w / 2, 0), (-w * 0.28, 0.0034), (w * 0.28, 0.0034), (w / 2, 0)]
        mid = (v0 + (v1 - v0) * f) if horizontal else (u0 + (u1 - u0) * f)
        normals = [up(u0 + (u1 - u0) * j / 4, mid) if horizontal else up(mid, v0 + (v1 - v0) * j / 4) for j in range(5)]
        put(slots[0 if horizontal else 1], wk.sweep(pts, 1.0, section=section, up=normals))


@container
def basket():
    """Provisions basket, 0.60 m: chequer-woven oval, rope rims, a lid on a rope hinge. The lid
    lifts, the lavender springs up and the candle takes light."""
    c = Container("scrivenhold_basket", 31, seconds=1.8)
    A, B, H = 0.285, 0.225, 0.235
    body = c.part("Body")

    def ring(y, a=A, b=B, n=56):
        return [(a * math.cos(TAU * k / n), y, b * math.sin(TAU * k / n)) for k in range(n)]

    def wall(u, v, grow=0.0):
        t = -TAU * u
        s = 0.95 + 0.05 * smooth(0, 1, v)
        return ((A + grow) * s * math.cos(t), 0.022 + (H - 0.04) * v, (B + grow) * s * math.sin(t))

    def outward(u, v):
        t = -TAU * u
        return tuple(Vector((math.cos(t) / A, 0, math.sin(t) / B)).normalized())

    body.put("barkcord", surface(wall, 56, 4, 0.014, ring=True))
    n = 20
    for i in range(n):
        for j in range(3):
            checker(body.put, wall, outward, (i / n, (i + 1) / n), (j / 3, (j + 1) / 3), (i + j) % 2 == 0, ("bark", "horn"))
    body.put("bark", wk.lathe([(0, 0.008), (1, 0.008), (1, 0.03), (0, 0.03)], 56, 0.0), Matrix.Diagonal((A * 0.95, 1, B * 0.95, 1)))
    body.put("barkcord", wk.rope(ring(0.016, A * 0.955, B * 0.955), 0.016, closed=True))
    body.put("barkcord", wk.rope(ring(H - 0.012), 0.017, closed=True))
    # Rope hinge loops at the back.
    for x in (-0.09, 0.09):
        body.put("hemp", wk.torus((x, H, -B - 0.004), 0.018, 0.006, "X", 18, 7))
    # A folded cloth padding holds the provisions up to the rim.
    body.put("barkcord", wk.lathe([(0, 0.03), (0.985, 0.03), (0.985, 0.090), (0.9, 0.100), (0, 0.102)], 48, 0.0), Matrix.Diagonal((A - 0.02, 1, B - 0.02, 1)))
    floor = 0.100
    ink_bottle(body, (-0.150, floor, 0.062), 0.050, 0.132)
    ink_bottle(body, (-0.095, floor, -0.085), 0.046, 0.146)
    # Grey lidded jar.
    body.put("slate", wk.lathe([(0, 0), (0.05, 0), (0.062, 0.02), (0.062, 0.085), (0.045, 0.104), (0, 0.104)], 24, 0.003), Matrix.Translation((0.175, floor, -0.015)))
    body.put("castiron", wk.lathe([(0, 0.10), (0.050, 0.10), (0.052, 0.128), (0.044, 0.134), (0, 0.136)], 24, 0.002), Matrix.Translation((0.175, floor, -0.015)))
    # Candle.
    cx, cz = 0.045, -0.085
    body.put("bone", wk.lathe([(0, 0), (0.046, 0), (0.048, 0.02), (0.047, 0.128), (0.040, 0.135), (0.030, 0.127), (0, 0.125)], 24, 0.002, wobble=0.0008), Matrix.Translation((cx, floor, cz)))
    for a, drop in ((0.6, 0.05), (2.1, 0.03), (4.0, 0.07)):
        p = Vector((cx + 0.047 * math.cos(a), floor + 0.132, cz + 0.047 * math.sin(a)))
        body.put("bone", wk.sweep([p, p - Vector((0, drop, 0))], lambda f: 0.006 + 0.003 * f, 6))
    rod(body, "pitch", (cx, floor + 0.121, cz), (cx, floor + 0.141, cz), 0.0022, 5)
    # Flame: modelled as a speck on the wick, grows once the lid is up.
    base = (cx, floor + 0.139, cz)
    flame = c.part("Flame", base)
    k = 0.04
    flame.put("flame", wk.lathe([(0, 0), (0.010 * k, 0.006 * k), (0.012 * k, 0.018 * k), (0.007 * k, 0.034 * k), (0, 0.054 * k)], 10, 0.0), Matrix.Translation(base))
    flame.move(0.7, 0.95, grow=(1 / k, 1 / k, 1 / k), ease="lid")
    # Rolled bandage and folded cloths at the front.
    body.put("linen", binder.rolled(0.034, 3.2, 0.009, 0.14, 3), Matrix.Translation((-0.055, floor + 0.034, 0.095)) @ Matrix.Rotation(-0.5, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for j, slot in enumerate(("canvas", "palerope", "linen", "canvas", "palerope")):
        body.put(slot, binder.soft_box((0.082 - 0.004 * j, floor + 0.012 + 0.024 * j, 0.082), (0.15 - 0.006 * j, 0.026, 0.115 - 0.004 * j), 7, 0.1, j + 3, 10, 32), None)
    # Lavender, bent low under the lid; it springs up.
    stem = (-0.185, floor + 0.02, -0.004)
    lav = c.part("Lavender", stem)
    sprigs(lav, stem, (-0.205, floor + 0.114, -0.140), 17, 6, 5, 0.036)
    lav.put("palerope", wk.torus((-0.189, floor + 0.043, -0.036), 0.012, 0.004, "Y", 14, 6))
    lav.move(0.45, 0.85, turn=(58, 0, 0), grow=(1.3, 1.3, 1.3), ease="lid")

    hinge = (0, H + 0.004, -B - 0.004)
    lid = c.part("Lid", hinge)

    def top(x, z, lift=0.0):
        rr = min(1.0, (x / A) ** 2 + (z / B) ** 2)
        return (x, H + 0.030 + 0.016 * (1 - rr) + lift, z)

    def disc_point(u, v, lift=0.0):
        t = TAU * u
        return top(A * v * math.cos(t), B * v * math.sin(t), lift)

    lid.put("barkcord", surface(lambda u, v: disc_point(u, 0.02 + 0.98 * v), 56, 5, 0.016, ring=True))
    cell = 0.080
    for i in range(-4, 4):
        for j in range(-3, 3):
            x0, z0 = i * cell, j * cell
            if max((x / A) ** 2 + (z / B) ** 2 for x in (x0, x0 + cell) for z in (z0, z0 + cell)) > 1.12:
                continue
            clip = lambda x, z: (x, z) if (x / A) ** 2 + (z / B) ** 2 < 0.9 else (x * math.sqrt(0.9 / ((x / A) ** 2 + (z / B) ** 2)), z * math.sqrt(0.9 / ((x / A) ** 2 + (z / B) ** 2)))  # noqa: E731
            for side, offset in ((1, 0.0), (-1, -0.016)):
                checker(lid.put, lambda x, z: top(*clip(x, z), offset), lambda x, z: (0, side, 0), (x0, x0 + cell), (z0, z0 + cell), (i + j) % 2 == 0, ("bark", "horn"))
    lid.put("barkcord", wk.rope(ring(H + 0.020, A + 0.004, B + 0.004), 0.018, closed=True))
    tape(lid, "leather", [top(x, z, -0.025) for x, z in ((0.07, -0.19), (0.035, -0.10), (0.0, 0.0), (-0.035, 0.10), (-0.07, 0.19))], (0, -1, 0), 0.046, 0.004)
    lid.put("brass", wk.box((0, H + 0.022, B + 0.020), (0.055, 0.026, 0.012), 0.004, 1))
    lid.move(0.05, 0.62, turn=(-104, 0, 0), ease="lid")

    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for y, s in ((0.052, 0.958), (H - 0.043, 0.99)):
            path = [(x * 1.035, y, z * 1.042) for x, _, z in ring(0, A * s, B * s, 64)]
            low.put(slot, wk.sweep(path, 1.0, closed=True, section=wk.strap(0.022, 0.004), up=[Vector((x / A / A, 0, z / B / B)).normalized() for x, _, z in path]))
        for t in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4, math.pi / 2):
            out = Vector((math.cos(t) / A, 0, math.sin(t) / B)).normalized()
            path = [Vector((A * s * math.cos(t), y, B * s * math.sin(t))) + out * 0.010 for y, s in ((0.03, 0.953), (0.09, 0.968), (0.15, 0.988), (H - 0.03, 1.0))]
            tape(low, slot, [tuple(v) for v in path], tuple(out), 0.030, 0.004)
            for v in (path[1], path[2]):
                low.put(slot, wk.rivet(v + out * 0.004, out, 0.006))
    return c


# ---------------------------------------------------------------- long case
@container
def long_case():
    """Weapon case, 1.40 m: dark planks, iron corners and straps; a spear and a bearded axe in
    straw. The hasp flips out, then the lid goes up and stays."""
    c = Container("scrivenhold_long_case", 41, seconds=1.6)
    w, d, h, top = 1.39, 0.42, 0.285, 0.397
    body = c.part("Body")
    for side in (1, -1):
        for k in range(3):
            y = 0.012 + 0.089 * k + 0.045
            body.put("valewood", binder.plank((0, y, side * (d / 2 - 0.013)), (w - 0.02, 0.086, 0.026), 3 * k + side + 5, "X"))
            body.put("valewood", binder.plank((side * (w / 2 - 0.013), y, 0), (0.026, 0.086, d - 0.04), 3 * k + side + 9, "Z"))
    block(body, "tarwood", (0, 0.025, 0), (w - 0.03, 0.026, d - 0.03), 0.004)
    block(body, "tarwood", (0, 0.095, 0), (w - 0.06, 0.12, d - 0.06), 0.004)

    def corner(p, slot, x, y, z, sx, sz, size=(0.075, 0.075, 0.075), grow=0.0):
        block(p, slot, (x * (sx - size[0] / 2 + 0.006 + grow), y, z * (sz - size[2] / 2 + 0.006 + grow)), size, 0.008)
        p.put(slot, wk.rivet((x * (sx - 0.022), y, z * (sz + 0.006 + grow)), (0, 0, z), 0.009))

    for x in (-1, 1):
        for z in (-1, 1):
            corner(body, "castiron", x, 0.040, z, w / 2, d / 2, (0.078, 0.072, 0.078))
            corner(body, "castiron", x, h - 0.030, z, w / 2, d / 2, (0.070, 0.058, 0.070))
    for x in (-0.42, 0.42):
        for z in (-1, 1):
            block(body, "castiron", (x, h / 2 + 0.002, z * (d / 2 + 0.002)), (0.046, h - 0.006, 0.010), 0.003)
            for y in (0.045, h - 0.045):
                body.put("castiron", wk.rivet((x, y, z * (d / 2 + 0.008)), (0, 0, z), 0.010))
    # Keeper plate with its keyhole.
    block(body, "castiron", (0, h - 0.070, d / 2 + 0.003), (0.085, 0.10, 0.009), 0.004)
    disc(body, "pitch", (0, h - 0.066, d / 2 + 0.0065), 0.012, 0.003, (0, 0, 1))
    body.put("pitch", wk.solid([(-0.0045, -0.030), (0.0045, -0.030), (0.003, 0.0), (-0.003, 0.0)], 0.003, 0.0005), Matrix.Translation((0, h - 0.068, d / 2 + 0.008)))
    # Straw bed: a matted mound with loose stalks over it.
    rng = random.Random(6)
    bed = 0.168

    def matted(u, v):
        x, z = (u - 0.5) * (w - 0.075), (0.5 - v) * (d - 0.075)
        return (x, bed + 0.012 * math.sin(31 * u + 5 * v) * math.sin(9 * v + 2) + 0.006 * math.sin(97 * u) * math.sin(23 * v), z)

    body.put("reed", surface(matted, 40, 10, 0.006))
    for i in range(460):
        x, z = rng.uniform(-w / 2 + 0.085, w / 2 - 0.085), rng.uniform(-d / 2 + 0.075, d / 2 - 0.075)
        a, run = rng.uniform(-0.8, 0.8) + (math.pi / 2 if i % 7 == 0 else 0), rng.uniform(0.06, 0.13)
        y = bed + rng.uniform(0.004, 0.026)
        dx, dz = math.cos(a) * run / 2, math.sin(a) * run / 2
        ends = [(max(-w / 2 + 0.03, min(w / 2 - 0.03, x + s * dx)), y + s * rng.uniform(-0.008, 0.008), max(-d / 2 + 0.03, min(d / 2 - 0.03, z + s * dz))) for s in (-1, 1)]
        body.put("reed" if i % 3 else "linden", wk.sweep([ends[0], (x, y + 0.006, z), ends[1]], 0.0032, 3))
    # Spear: from the back left corner down to the front right.
    a, b = Vector((-0.635, 0.318, -0.110)), Vector((0.60, 0.228, 0.110))
    u = (b - a).normalized()
    neck = a + u * 0.27
    rod(body, "oak", tuple(neck), tuple(b), 0.017, 10)
    m = wk.aim(-u, neck)
    body.put("slatesteel", wk.lathe([(0, -0.03), (0.022, -0.028), (0.018, 0.035), (0.010, 0.055), (0, 0.055)], 12, 0.001), m)
    point = [(0, 0.045), (0.050, 0.105), (0.026, 0.175), (0, 0.268), (-0.026, 0.175), (-0.050, 0.105)]
    body.put("slatesteel", wk.solid(point, 0.012, 0.005, 1), wk.aim(-u, neck) @ Matrix.Rotation(math.radians(58), 4, "Y"))
    for at, length in ((0.06, 0.17), (0.88, 0.20)):
        start = neck + u * ((b - neck).length * at)
        body.put("leather", wk.wrap(0, length, 0.0165, length / 0.024, 0.003), wk.aim(u, start))
    body.put("castiron", wk.lathe([(0, 0), (0.021, 0.004), (0.021, 0.03), (0, 0.036)], 12, 0.001), wk.aim(u, b - u * 0.015))
    # Bearded axe with a top spike, lying in front of the spear.
    head, butt = Vector((-0.40, 0.246, 0.030)), Vector((0.32, 0.208, 0.135))
    u = (butt - head).normalized()
    rod(body, "oak", tuple(head - u * 0.03), tuple(butt), 0.0155, 10)
    flat = Matrix.Translation(head) @ Matrix.Rotation(math.atan2(-u.z, u.x), 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X")
    # x runs along the haft, +y towards the front of the case.
    blade = [(-0.005, 0.012), (-0.035, 0.055), (-0.055, 0.108), (-0.005, 0.090), (0.055, 0.092), (0.112, 0.115), (0.092, 0.055), (0.050, 0.030), (0.050, 0.012)]
    body.put("slatesteel", wk.solid([(x * 1.25, y * 1.2) for x, y in blade], 0.016, 0.004, 1), flat)
    body.put("slatesteel", wk.solid([(0.0, -0.012), (0.035, -0.012), (0.020, -0.058)], 0.014, 0.003, 1), flat)
    body.put("castiron", wk.box((0.024, 0, 0), (0.075, 0.040, 0.040), 0.006, 1), flat)
    body.put("slatesteel", wk.spike(0.10, 0.017), wk.aim(-u, head - u * 0.02))
    body.put("leather", wk.wrap(0, 0.20, 0.015, 8, 0.003), wk.aim(u, head + u * 0.46))
    for f in (0.10, 0.16):
        body.put("castiron", wk.ring_band(0, 0.008, 0.0155, 0.003, 12), wk.aim(u, head + u * f))

    hinge = (0, h + 0.003, -d / 2)
    lid = c.part("Lid", hinge)
    wall = top - h - 0.003
    for side in (1, -1):
        lid.put("valewood", binder.plank((0, h + 0.003 + wall / 2, side * (d / 2 - 0.013)), (w - 0.02, wall, 0.026), 20 + side, "X"))
        lid.put("valewood", binder.plank((side * (w / 2 - 0.013), h + 0.003 + wall / 2, 0), (0.026, wall, d - 0.04), 30 + side, "Z"))
    for k in range(3):
        lid.put("valewood", binder.plank((0, top - 0.011, (k - 1) * (d - 0.02) / 3), (w - 0.02, 0.022, (d - 0.02) / 3 - 0.004), 40 + k, "X", 2))
    for x in (-1, 1):
        for z in (-1, 1):
            corner(lid, "castiron", x, top - 0.025, z, w / 2, d / 2, (0.066, 0.052, 0.066))
    for x in (-0.42, 0.42):
        block(lid, "castiron", (x, top - 0.002, 0), (0.046, 0.009, d + 0.014), 0.003)
        for z in (-1, 1):
            block(lid, "castiron", (x, (h + top) / 2 + 0.003, z * (d / 2 + 0.002)), (0.046, wall - 0.004, 0.010), 0.003)
            lid.put("castiron", wk.rivet((x, top - 0.035, z * (d / 2 + 0.008)), (0, 0, z), 0.010))
        rod(lid, "castiron", (x - 0.045, h + 0.004, -d / 2 - 0.010), (x + 0.045, h + 0.004, -d / 2 - 0.010), 0.011, 10)
    block(lid, "castiron", (0, h + 0.045, d / 2 + 0.004), (0.085, 0.052, 0.009), 0.003)
    lid.move(0.24, 1.0, turn=(-103, 0, 0), ease="lid")
    hasp = (0, h + 0.030, d / 2 + 0.016)
    latch = c.part("Latch", hasp, "Lid")
    latch.put("castiron", wk.solid([(-0.022, 0.008), (0.022, 0.008), (0.022, -0.052), (0.010, -0.072), (-0.010, -0.072), (-0.022, -0.052)], 0.008, 0.002, 1), Matrix.Translation(hasp))
    rod(latch, "castiron", (-0.030, hasp[1], hasp[2]), (0.030, hasp[1], hasp[2]), 0.008, 10)
    latch.put("castiron", wk.rivet((0, hasp[1] - 0.055, hasp[2] + 0.004), (0, 0, 1), 0.009))
    latch.move(0.0, 0.28, turn=(-75, 0, 0))

    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for y in (0.095, h - 0.085):
            for z in (-1, 1):
                for x0, x1 in ((-w / 2 - 0.006, -0.05), (0.05, w / 2 + 0.006)):
                    block(low, slot, ((x0 + x1) / 2, y, z * (d / 2 + 0.009)), (x1 - x0, 0.026, 0.008), 0.002)
                for k in range(-6, 7):
                    if abs(k) > 0:
                        stud(low, slot, (k * w / 13.4, y, z * (d / 2 + 0.014)), (0, 0, z), 0.006)
            for x in (-1, 1):
                block(low, slot, (x * (w / 2 + 0.009), y, 0), (0.008, 0.026, d + 0.026), 0.002)
        for x in (-1, 1):
            for z in (-1, 1):
                block(low, slot, (x * (w / 2 + 0.004), h / 2, z * (d / 2 + 0.004)), (0.030, h - 0.02, 0.030), 0.005)
    return c


# ---------------------------------------------------------------- trunk
@container
def trunk():
    """Clothes trunk, 0.90 m: indigo leather over a barrel lid, brass corners, two buckled straps
    that come undone before the lid swings back."""
    c = Container("scrivenhold_trunk", 51, seconds=1.7)
    w, h, d = 0.88, 0.235, 0.44
    body = c.part("Body")
    for side in (1, -1):
        block(body, "navyhide", (0, h / 2 + 0.006, side * (d / 2 - 0.014)), (w - 0.004, h - 0.012, 0.028), 0.006, 2)
        block(body, "navyhide", (side * (w / 2 - 0.014), h / 2 + 0.006, 0), (0.028, h - 0.012, d - 0.05), 0.006, 2)
        block(body, "valewood", (0, h / 2 + 0.012, side * (d / 2 - 0.033)), (w - 0.06, h - 0.02, 0.008), 0.002)
        block(body, "valewood", (side * (w / 2 - 0.033), h / 2 + 0.012, 0), (0.008, h - 0.02, d - 0.07), 0.002)
    block(body, "tarwood", (0, 0.026, 0), (w - 0.05, 0.030, d - 0.05), 0.004)

    def rim(p, y, slot, r=0.008, grow=0.0):
        x, z = w / 2 - 0.004 + grow, d / 2 - 0.004 + grow
        p.put(slot, wk.sweep([(-x, y, -z), (x, y, -z), (x, y, z), (-x, y, z)], r, 7, closed=True))

    rim(body, h - 0.008, "navyhide", 0.010, 0.002)
    rim(body, 0.014, "navyhide", 0.012, 0.002)
    for x in (-1, 1):
        for z in (-1, 1):
            for y in (0.028, h - 0.030):
                block(body, "brass", (x * (w / 2 - 0.022), y, z * (d / 2 - 0.022)), (0.058, 0.056, 0.058), 0.010, 2)
                body.put("brass", wk.rivet((x * (w / 2 - 0.024), y, z * (d / 2 + 0.007)), (0, 0, z), 0.007))
    for x, y in ((0.0, h - 0.060), (-0.36, h - 0.10), (0.36, h - 0.10)):
        block(body, "brass", (x, y, d / 2 + 0.003), (0.046, 0.038, 0.009), 0.004)
        disc(body, "pitch", (x, y, d / 2 + 0.0065), 0.006, 0.002, (0, 0, 1), 10)
    # Folded clothes: two stacks, and a flat cap on the left one.
    y0 = 0.086
    body.put("canvas", binder.soft_box((0, y0 - 0.022, 0), (w - 0.08, 0.046, d - 0.08), 8, 0.1, 2, 10, 40))
    for x, slots in ((-0.20, ("canvas", "slate", "navycloth")), (0.20, ("navycloth", "palerope", "linen"))):
        for j, slot in enumerate(slots):
            body.put(slot, binder.soft_box((x + 0.012 * (j % 2), y0 + 0.024 + 0.050 * j, -0.012 * j), (0.355 - 0.022 * j, 0.052, 0.320 - 0.028 * j), 7, 0.15, j * 5 + int(x * 10) + 9, 14, 36))
            # The fold of each garment, along the front.
            rod(body, slot, (x - 0.150 + 0.012 * j, y0 + 0.030 + 0.050 * j, 0.152 - 0.026 * j), (x + 0.150 - 0.012 * j, y0 + 0.030 + 0.050 * j, 0.152 - 0.026 * j), 0.016, 8)
    topy = y0 + 0.146
    body.put("palerope", binder.soft_box((0.235, topy + 0.022, -0.030), (0.215, 0.046, 0.250), 6, 0.1, 31, 12, 34))
    body.put("navycloth", binder.soft_box((0.135, topy + 0.012, 0.030), (0.075, 0.026, 0.225), 6, 0.1, 33, 10, 30))
    for z in (-0.070, 0.015):
        rod(body, "canvas", (0.140, topy + 0.040, z), (0.325, topy + 0.040, z), 0.0075, 8)
    rod(body, "palerope", (-0.335, topy + 0.004, 0.100), (-0.065, topy + 0.004, 0.100), 0.013, 8)
    capy = y0 + 0.146
    body.put("slate", wk.lathe([(0, 0), (0.092, 0), (0.114, 0.018), (0.100, 0.038), (0.055, 0.052), (0, 0.056)], 32, 0.006), Matrix.Translation((-0.19, capy, -0.02)) @ Matrix.Diagonal((1.05, 1, 0.95, 1)))
    brim = [(0.085 * math.cos(math.pi * k / 12), 0.085 * math.sin(math.pi * k / 12)) for k in range(13)]
    body.put("slate", wk.solid(brim, 0.012, 0.004, 1), Matrix.Translation((-0.19, capy + 0.008, 0.055)) @ Matrix.Rotation(math.pi / 2 - 0.08, 4, "X"))
    body.put("slate", wk.pebble((-0.19, capy + 0.057, -0.02), (0.012, 0.008, 0.012), 3, 0.05, 2))
    for k in range(4):
        t = k * math.pi / 2 + 0.4
        seam = [(-0.19 + r * math.cos(t) * 1.05, capy + y, -0.02 + r * math.sin(t) * 0.95) for r, y in ((0.115, 0.019), (0.102, 0.040), (0.056, 0.054), (0.005, 0.058))]
        body.put("pitch", wk.sweep(wk.spline(seam, 10), 0.0018, 4))

    hinge = (0, h, -d / 2)
    lid = c.part("Lid", hinge)

    def dome(a, r=0.0):
        """Point (y, z) of the lid's section: a from 0 (front edge) to pi (back edge)."""
        s = math.sin(a)
        co = math.cos(a)
        return h + 0.004 + (0.165 + r) * max(0.0, s) ** 0.72, (d / 2 + r) * math.copysign(abs(co) ** 0.8, co)

    lid.put("navyhide", surface(lambda u, v: (-w / 2 + w * u, *dome(math.pi * v)), 4, 24, 0.016))
    lid.put("valewood", surface(lambda u, v: (-w / 2 + 0.03 + (w - 0.06) * u, *dome(math.pi * v, -0.020)), 2, 24, 0.006))
    half = [dome(math.pi * j / 24) for j in range(25)]
    for side in (-1, 1):
        outline = [(z, y - h) for y, z in half]
        turn = Matrix.Translation((side * (w / 2 - 0.012), h, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Y")
        lid.put("navyhide", wk.solid(outline, 0.022, 0.004, 1), turn)
        inner = [(z * 0.88, (y - h) * 0.86 + 0.004) for y, z in half]
        lid.put("valewood", wk.solid(inner, 0.008, 0.002, 1), Matrix.Translation((side * (w / 2 - 0.026), h, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Y"))
    for x in (-w / 2 + 0.004, -0.10, 0.10, w / 2 - 0.004):
        lid.put("navyhide", wk.sweep([(x, *dome(math.pi * j / 24, 0.002)) for j in range(25)], 0.0085, 7))
    for y_, z_ in (dome(0.0, -0.004), dome(math.pi, -0.004)):
        rod(lid, "navyhide", (-w / 2, y_ + 0.006, z_), (w / 2, y_ + 0.006, z_), 0.010, 8)
    for x in (-1, 1):
        for a in (0.13, math.pi - 0.13):
            y_, z_ = dome(a, 0.002)
            block(lid, "brass", (x * (w / 2 - 0.022), y_, z_ - math.copysign(0.014, z_)), (0.060, 0.052, 0.052), 0.012, 2)
    lid.move(0.40, 1.0, turn=(-104, 0, 0), ease="lid")

    for x in (-0.235, 0.235):
        over = [(x, *dome(math.pi * j / 24, 0.016)) for j in range(25)]
        binder.belt(lid, over, lambda q: (0, q[1] - h, q[2]), 0.050, 0.005, "leather")
        y_, z_ = dome(0.62, 0.027)
        tilt = math.atan2(z_, (y_ - h) * 1.6)
        binder.buckle(lid, Matrix.Translation((x, y_, z_)) @ Matrix.Rotation(tilt - math.pi / 2, 4, "X"), 0.070, 0.058, "brass")
        side = "L" if x < 0 else "R"
        flap = c.part("Flap" + side, (x, 0.095, d / 2 + 0.020))
        binder.belt(flap, [(x, 0.095, d / 2 + 0.020), (x, 0.170, d / 2 + 0.022), (x, h + 0.014, d / 2 + 0.020)], (0, 0, 1), 0.048, 0.005, "leather")
        flap.move(0.02 if x < 0 else 0.12, 0.36 if x < 0 else 0.46, turn=(122, 0, 0), ease="drop")
        binder.belt(body, [(x, 0.004, d / 2 + 0.013), (x, 0.100, d / 2 + 0.014)], (0, 0, 1), 0.054, 0.005, "leather")
        binder.buckle(body, Matrix.Translation((x, 0.100, d / 2 + 0.028)), 0.070, 0.060, "brass")
        binder.belt(body, [(x, 0.004, -d / 2 - 0.013), (x, h - 0.004, -d / 2 - 0.013)], (0, 0, -1), 0.050, 0.005, "leather")

    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for y in (0.058, h - 0.062):
            for z in (-1, 1):
                for x0, x1 in ((-w / 2 - 0.006, -0.268), (-0.202, -0.030), (0.030, 0.202), (0.268, w / 2 + 0.006)):
                    block(low, slot, ((x0 + x1) / 2, y, z * (d / 2 + 0.006)), (x1 - x0, 0.022, 0.008), 0.002)
                    for x in (x0 + 0.035, x1 - 0.035):
                        stud(low, slot, (x, y, z * (d / 2 + 0.011)), (0, 0, z), 0.006)
            for x in (-1, 1):
                block(low, slot, (x * (w / 2 + 0.006), y, 0), (0.008, 0.022, d + 0.020), 0.002)
        for x in (-1, 1):
            for z in (-1, 1):
                block(low, slot, (x * (w / 2 + 0.002), h / 2, z * (d / 2 + 0.002)), (0.026, h - 0.008, 0.026), 0.005)
    return c


# ---------------------------------------------------------------- casket
@container
def casket():
    """Keepsake casket, 0.25 m: limed oval box with brass rims; the star medallion turns its
    tongue off the lid, then the lid stands open."""
    c = Container("scrivenhold_casket", 61, seconds=1.8)
    A, B, H, T = 0.122, 0.092, 0.098, 0.142
    body = c.part("Body")

    def oval(u, y, s=0.0):
        t = -TAU * u
        return ((A + s) * math.cos(t), y, (B + s) * math.sin(t))

    def staves(p, y0, y1, seed):
        n = 30
        p.put("tarwood", surface(lambda u, v: oval(u, y0 + (y1 - y0) * v, -0.0025), 60, 1, 0.006, ring=True))
        for i in range(n):
            slot = "palewood" if (i * 7 + seed) % 6 == 0 else "driftwood"
            p.put(slot, surface(lambda u, v: oval((i + 0.04 + 0.92 * u) / n, y0 + (y1 - y0) * v), 2, 1, 0.004))

    def band(p, y, slot, width=0.010, s=0.001):
        path = [oval(k / 64, y, s) for k in range(64)]
        p.put(slot, wk.sweep(path, 1.0, closed=True, section=wk.strap(width, 0.0028), up=[Vector((x / A / A, 0, z / B / B)).normalized() for x, _, z in path]))

    def plate(p, y, sy, seed):
        p.put("palewood", wk.lathe([(0, y), (1, y), (1, y + sy), (0, y + sy)], 48, 0.0), Matrix.Diagonal((A - 0.003, 1, B - 0.003, 1)))

    staves(body, 0.004, H, 1)
    plate(body, 0.006, 0.010, 1)
    band(body, 0.010, "palewood", 0.014)
    band(body, H - 0.004, "palewood", 0.008)
    for t in (0.70, math.pi - 0.70, -0.70, math.pi + 0.70):
        for y in (0.014, H - 0.014):
            out = Vector((math.cos(t) / A, 0, math.sin(t) / B)).normalized()
            q = Vector((A * math.cos(t), y, B * math.sin(t)))
            body.put("brass", wk.box((0, 0, 0), (0.020, 0.022, 0.006), 0.0022, 1), Matrix.Translation(q + out * 0.002) @ Matrix.Rotation(math.atan2(out.x, out.z), 4, "Y"))
            body.put("brass", wk.rivet(q + out * 0.005, out, 0.0032))
    # A lining that lifts the keepsakes to the rim.
    body.put("oak", wk.lathe([(0, 0.014), (1, 0.014), (0.98, 0.048), (0, 0.050)], 40, 0.0), Matrix.Diagonal((A - 0.006, 1, B - 0.006, 1)))
    # Letters, spectacles and a small ink bottle.
    for j, (x, z, turn) in enumerate(((-0.008, 0.000, 8), (0.004, 0.006, -10), (-0.014, 0.012, 3), (-0.006, 0.020, -4))):
        sheet_flat(body, "parchment", (x, 0.053 + 0.006 * j, z), 0.130, 0.078, turn, 0.0055, 0, j)
        flap = [(x - 0.060, 0.0562 + 0.006 * j, z - 0.034), (x, 0.0562 + 0.006 * j, z + 0.008), (x + 0.060, 0.0562 + 0.006 * j, z - 0.034)]
        body.put("oldbone", wk.sweep(flap, 0.0009, 4), Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Translation((-x, 0, -z)))
    gy = 0.082
    for x in (-0.034, 0.022):
        body.put("brass", wk.torus((x, gy, 0.030), 0.0235, 0.0028, "Y", 28, 7))
    body.put("brass", wk.sweep(wk.spline([(-0.0105, gy, 0.030), (-0.006, gy + 0.008, 0.028), (-0.0015, gy, 0.030)], 9), 0.0022, 6))
    for x, x1 in ((-0.0575, -0.040), (0.0455, 0.028)):
        body.put("brass", wk.sweep(wk.spline([(x, gy, 0.030), (x, gy + 0.002, -0.004), (x1, gy - 0.004, -0.026)], 10), 0.0019, 6))
    ink_bottle(body, (0.078, 0.048, 0.004), 0.022, 0.066, "castiron")
    # Pressed flowers, leaning on the back.
    stem = (-0.030, 0.082, -0.016)
    flowers = c.part("Flowers", stem)
    sprigs(flowers, stem, (-0.056, 0.106, -0.070), 13, 4, 9, 0.028)
    for dx, dy, dz in ((-0.078, 0.108, -0.052), (-0.038, 0.114, -0.070), (-0.056, 0.100, -0.044), (-0.066, 0.116, -0.066)):
        for k in range(5):
            a = TAU * k / 5
            flowers.put("auroscale", wk.pebble((dx + 0.008 * math.cos(a), dy, dz + 0.008 * math.sin(a)), (0.0065, 0.0022, 0.0055), k, 0.1, 1))
        flowers.put("gold", wk.pebble((dx, dy + 0.002, dz), (0.003, 0.003, 0.003), 1, 0.1, 1))
    flowers.move(0.55, 0.92, turn=(40, 0, 0), ease="lid")

    hinge = (0, H + 0.002, -B - 0.002)
    lid = c.part("Lid", hinge)
    staves(lid, H + 0.003, T - 0.008, 3)
    lid.put("oak", wk.lathe([(0, T - 0.012), (1, T - 0.012), (1, T - 0.006), (0, T - 0.006)], 48, 0.0), Matrix.Diagonal((A - 0.003, 1, B - 0.003, 1)))
    # Slightly domed top of five limed boards.
    for i in range(5):
        def board(u, v, i=i):
            x = -A + 2 * A * (i + 0.02 + 0.96 * u) / 5
            zmax = B * math.sqrt(max(0.0, 1 - (x / A) ** 2))
            z = zmax * (1 - 2 * v)
            return (x, T - 0.006 + 0.010 * max(0.0, 1 - (x / A) ** 2 - (z / B) ** 2), z)

        lid.put("driftwood", surface(board, 6, 8, 0.004))
    band(lid, H + 0.007, "brass", 0.007)
    band(lid, T - 0.008, "palewood", 0.014)
    for x in (-0.045, 0.045):
        rod(lid, "brass", (x - 0.014, H + 0.002, -B - 0.004), (x + 0.014, H + 0.002, -B - 0.004), 0.0045, 10)
    lid.put("brass", wk.box((0, H + 0.014, B + 0.002), (0.030, 0.014, 0.005), 0.0018, 1))
    # The blue ribbon pinned inside the lid.
    under = T - 0.0125
    tape(lid, "navycloth", [(-A + 0.012 + k * (2 * A - 0.024) / 8, under, 0.004 * math.sin(k)) for k in range(9)], (0, -1, 0), 0.020, 0.0016)
    for s in (-1, 1):
        loop = [(0.010, under - 0.003, 0), (0.010 + s * 0.026, under - 0.005, -0.020), (0.010 + s * 0.040, under - 0.005, -0.002), (0.010 + s * 0.022, under - 0.005, 0.010), (0.010, under - 0.003, 0)]
        tape(lid, "navycloth", [tuple(v) for v in wk.spline(loop, 18)], (0, -1, 0), 0.012, 0.0016)
        tape(lid, "navycloth", [(0.010, under - 0.004, 0.0), (0.010 + s * 0.012, under - 0.004, 0.022), (0.010 + s * 0.022, under - 0.004, 0.046)], (0, -1, 0), 0.012, 0.0016)
    lid.put("navycloth", wk.pebble((0.010, under - 0.005, 0.0), (0.008, 0.005, 0.007), 2, 0.1, 2))
    lid.move(0.36, 0.95, turn=(-106, 0, 0), ease="lid")

    centre = (0, 0.050, B + 0.008)
    medal = c.part("Medallion", centre)
    disc(medal, "brass", (0, centre[1], B + 0.001), 0.032, 0.008, (0, 0, 1), 32)
    medal.put("brass", wk.torus((0, centre[1], B + 0.009), 0.027, 0.0028, "Z", 32, 6))
    star = [((0.022 if k % 4 == 0 else 0.014 if k % 2 == 0 else 0.0055) * math.sin(TAU * k / 16), (0.022 if k % 4 == 0 else 0.014 if k % 2 == 0 else 0.0055) * math.cos(TAU * k / 16)) for k in range(16)]
    medal.put("gold", wk.solid(star, 0.004, 0.0008, 1), Matrix.Translation((0, centre[1], B + 0.010)))
    medal.put("brass", wk.rivet((0, centre[1], B + 0.012), (0, 0, 1), 0.0045))
    # The tongue that rides up over the lid's catch.
    medal.put("brass", wk.solid([(-0.007, 0.026), (0.007, 0.026), (0.007, 0.060), (0.0, 0.068), (-0.007, 0.060)], 0.004, 0.001, 1), Matrix.Translation((0, centre[1], B + 0.0075)))
    medal.move(0.0, 0.36, turn=(0, 0, 130))

    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        band(low, 0.012, slot, 0.020, 0.0035)
        band(low, H - 0.010, slot, 0.016, 0.0030)
        for t in (0.22, math.pi - 0.22, -0.22, math.pi + 0.22, math.pi, 0.0, -math.pi / 2):
            out = Vector((math.cos(t) / A, 0, math.sin(t) / B)).normalized()
            q = Vector((A * math.cos(t), 0, B * math.sin(t))) + out * 0.0028
            tape(low, slot, [(q.x, y, q.z) for y in (0.012, 0.05, H - 0.012)], tuple(out), 0.011, 0.0024)
            for y in (0.030, 0.068):
                low.put(slot, wk.rivet(q + out * 0.0028 + Vector((0, y, 0)), out, 0.0035))
    return c


# ---------------------------------------------------------------- page case
@container
def page_case():
    """Page case, 0.60 m tall: stitched leather tube with brass bands and a shoulder strap. The
    wax seal cracks, the cap lifts off and is set down, the rolls slide up."""
    c = Container("scrivenhold_page_case", 71, seconds=2.4)
    R, lip = 0.108, 0.455
    body = c.part("Body")
    body.put("leather", wk.lathe([(0, 0.004), (R, 0.004), (R, lip - 0.01), (R - 0.004, lip), (R - 0.012, lip), (R - 0.012, 0.030), (0, 0.030)], 40, 0.002))
    for y0, y1, s in ((0.0, 0.050, 0.006), (lip - 0.052, lip - 0.022, 0.004)):
        body.put("brass", wk.lathe([(R - 0.002, y0), (R + s, y0), (R + s + 0.003, y0 + 0.006), (R + s, y0 + 0.012), (R + s, y1 - 0.008), (R + s + 0.003, y1 - 0.004), (R + s, y1), (R - 0.002, y1)], 40, 0.001))
    body.put("leather", wk.ring_band(0.085, 0.016, R, 0.004, 40))
    # Stitched seam down the front.
    a = math.radians(62)
    out = Vector((math.cos(a), 0, math.sin(a)))
    side = Vector((-math.sin(a), 0, math.cos(a)))
    tape(body, "leather", [tuple(out * (R - 0.001) + Vector((0, y, 0))) for y in (0.10, 0.25, lip - 0.055)], tuple(out), 0.022, 0.0035)
    for k in range(17):
        q = out * (R + 0.0045) + Vector((0, 0.112 + 0.0175 * k, 0))
        rod(body, "palerope", tuple(q - side * 0.007), tuple(q + side * 0.007 + Vector((0, 0.006, 0))), 0.0014, 4)
    # Shoulder strap: a ring high and low on each side, the leather looping down to the floor.
    for s in (-1, 1):
        hi = Vector((s * (R + 0.012), 0.350, 0))
        body.put("brass", wk.torus(tuple(hi), 0.022, 0.0048, "Z", 24, 8))
        block(body, "leather", (s * (R + 0.003), 0.368, 0), (0.012, 0.045, 0.042), 0.004)
        body.put("brass", wk.rivet((s * (R + 0.010), 0.383, 0), (s, 0, 0), 0.006))
        path = [(s * (R + 0.018), 0.335, 0), (s * (R + 0.050), 0.235, 0.004), (s * (R + 0.085), 0.110, 0.012), (s * (R + 0.098), 0.032, 0.020),
                (s * (R + 0.075), 0.008, 0.028), (s * (R + 0.042), 0.022, 0.022), (s * (R + 0.012), 0.070, 0.006), (s * (R + 0.004), 0.110, 0.0)]
        line = [tuple(v) for v in wk.spline(path, 40)]
        tape(body, "leather", line, lambda q, s=s: (s, 0.35, 0), 0.040, 0.006)
        binder.buckle(body, Matrix.Translation((s * (R + 0.050), 0.258, 0.002)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y") @ Matrix.Rotation(-0.4, 4, "X"), 0.052, 0.044, "brass")

    # Rolls inside: they stand hidden until the cap is off.
    for name, (x, z, r, turns, rise, t0) in {"RollA": (-0.034, -0.014, 0.033, 3.4, 0.150, 0.70), "RollB": (0.035, -0.035, 0.030, 3.0, 0.125, 0.76), "RollC": (0.022, 0.038, 0.031, 3.2, 0.105, 0.73)}.items():
        roll = c.part(name, (x, 0.232, z))
        roll.put("parchment", binder.rolled(r, turns, 0.0075, 0.400, len(name) + int(r * 1000)), Matrix.Translation((x, 0.232, z)))
        roll.put("palerope" if name != "RollB" else "navycloth", wk.ring_band(0.345, 0.010, r * 1.02, 0.0015, 24), Matrix.Translation((x, 0, z)))
        roll.move(t0, t0 + 0.23, shift=(0, rise, 0), ease="lid")

    def sheet(u, v):
        a = math.radians(115 + 105 * u)
        rr = 0.074 + 0.006 * v
        torn = 0.012 * math.sin(11 * u) * v
        return (rr * math.cos(a), 0.035 + (0.385 + torn) * v, rr * math.sin(a))

    chart = c.part("Chart", (-0.05, 0.23, 0.04))
    chart.put("parchment", surface(sheet, 14, 6, 0.002))
    for k, v0 in enumerate((0.80, 0.86, 0.92)):
        chart.put("pitch", wk.sweep([Vector(sheet(0.15 + 0.7 * j / 7, v0 + 0.025 * math.sin(j * 1.7 + k))) * 1.0 for j in range(8)], 0.0011, 4), Matrix.Diagonal((0.97, 1, 0.97, 1)))
    chart.move(0.72, 0.96, shift=(0, 0.14, 0), ease="lid")

    pivot = (0, lip, 0)
    cap = c.part("Cap", pivot)
    cap.put("brass", wk.lathe([(R - 0.010, lip + 0.001), (R + 0.008, lip + 0.001), (R + 0.011, lip + 0.008), (R + 0.008, lip + 0.014), (R + 0.008, lip + 0.028), (R + 0.011, lip + 0.034), (R + 0.006, lip + 0.040), (R - 0.010, lip + 0.040)], 40, 0.001))
    crown = lambda r: lip + 0.036 + 0.102 * math.sqrt(max(0.0, 1 - (r / (R + 0.004)) ** 2))  # noqa: E731
    cap.put("leather", wk.lathe([(R + 0.002, lip + 0.036)] + [((R + 0.004) * math.cos(t), crown((R + 0.004) * math.cos(t))) for t in [k * math.pi / 2 / 10 for k in range(1, 11)]], 40, 0.0))
    cap.move(0.22, 0.34, shift=(0, 0.21, 0))
    cap.move(0.34, 0.54, shift=(0.205, 0, 0.175), turn=(0, 50, 0))
    cap.move(0.54, 0.72, shift=(0, -(lip - 0.001) - 0.21, 0))
    # The seal, in two halves that part along a jagged crack.
    apex = crown(0)
    for name, s in (("SealL", -1), ("SealR", 1)):
        half = c.part(name, (0, apex - 0.05, 0), "Cap")

        def seal(x, z, lift, s=s):
            return (x, crown(math.hypot(x, z)) + lift, z)

        # A wax cake that follows the dome: rings from the crack out to the rim.
        def cake(u, v, lift=0.009, s=s):
            k = u * 12
            i = min(11, int(k))
            f = k - i
            rim = [(s * 0.055 * math.sin(math.pi * j / 12) * (1 + 0.07 * math.sin(j * 2.3 + s)), 0.055 * math.cos(math.pi * j / 12) * (1 + 0.06 * math.sin(j * 3.1))) for j in range(13)]
            x = rim[i][0] + (rim[i + 1][0] - rim[i][0]) * f
            z = rim[i][1] + (rim[i + 1][1] - rim[i][1]) * f
            cx = 0.0035 * math.sin(z * 260)
            return seal(cx + (x - cx) * v + s * 0.0006, z, lift)

        flip = (lambda u, v: cake(u, v)) if s > 0 else (lambda u, v: cake(1 - u, v))
        half.put("glue", surface(flip, 24, 5, 0.010))
        ring = [seal(0.037 * s * math.sin(math.pi * j / 14) + s * 0.004, 0.037 * math.cos(math.pi * j / 14), 0.010) for j in range(1, 14)]
        half.put("glue", wk.sweep(ring, 0.0045, 7))
        for j in range(3):
            t = math.pi * (j + 1) / 4
            half.put("glue", wk.sweep([seal(s * 0.006, 0.0, 0.010), seal(s * 0.022 * math.sin(t), 0.022 * math.cos(t), 0.010)], 0.0028, 6))
        half.move(0.04, 0.20, shift=(s * 0.007, -0.001, 0), turn=(0, 0, -s * 7), ease="lid")

    for slot, tier in (("marshiron", "Tier_iron"), ("copper", "Tier_copper")):
        low = c.part(tier)
        for y in (0.135, 0.300):
            low.put(slot, wk.ring_band(y, 0.015, R, 0.0055, 40))
            for k in range(10):
                out = Vector((math.cos(TAU * k / 10 + 1.2), 0, math.sin(TAU * k / 10 + 1.2)))
                stud(low, slot, out * (R + 0.0028) + Vector((0, y, 0)), out, 0.0045)
        for k in range(6):
            a = TAU * k / 6 + math.pi / 2
            out = Vector((math.cos(a), 0, math.sin(a)))
            tape(low, slot, [tuple(out * (R + 0.006) + Vector((0, y, 0))) for y in (0.012, 0.040, 0.066)], tuple(out), 0.022, 0.004)
            stud(low, slot, out * (R + 0.010) + Vector((0, 0.030, 0)), out, 0.006)
    return c


# ---------------------------------------------------------------- cache: the card cabinet
CW, CH_PLINTH, CELL_W, CELL_H, COLS, ROWS, CD = 1.86, 0.10, 0.22, 0.17, 8, 12, 0.46
FACE = CD / 2


def card_drawer(p, cx, cy, seed):
    w, h = CELL_W - 0.026, CELL_H - 0.026
    p.put("valewood", wk.box((cx, cy, FACE - 0.018), (w, h, 0.030), 0.004, 1))
    y, z = cy + 0.022, FACE - 0.0015
    frame = [(cx - 0.043, y - 0.022, z), (cx + 0.043, y - 0.022, z), (cx + 0.043, y + 0.022, z), (cx - 0.043, y + 0.022, z)]
    p.put("brass", wk.sweep(frame, 0.0036, 4, closed=True))
    p.put("brass", wk.lathe([(0, 0), (0.008, 0.001), (0.006, 0.010), (0.014, 0.018), (0.012, 0.027), (0, 0.030)], 9, 0.0), wk.aim((0, 0, 1), (cx, cy - 0.036, FACE - 0.005)))


@container
def cache():
    """The secret drawer of a card cabinet (plate 14), 1.86 x 2.22 m. Three sliding rulers carry
    pieces of an ink line; pushed until it joins, it glows and the drawer under them slides out."""
    c = Container("scrivenhold_cache", 81, seconds=3.8)
    body = c.part("Body")
    top = CH_PLINTH + ROWS * CELL_H
    half = COLS * CELL_W / 2
    left = -half + CELL_W  # ruler bay: five columns wide
    right = left + 5 * CELL_W
    low_row, secret = 4, 3
    for s in (-1, 1):
        block(body, "tarwood", (s * (half + 0.028), (top + 0.02) / 2, 0), (0.056, top + 0.02, CD), 0.008)
    block(body, "tarwood", (0, CH_PLINTH / 2, -0.012), (CW - 0.04, CH_PLINTH, CD - 0.03), 0.006)
    block(body, "valewood", (0, CH_PLINTH - 0.016, FACE - 0.012), (CW, 0.030, 0.040), 0.008)
    block(body, "tarwood", (0, top + 0.026, 0.010), (CW + 0.06, 0.052, CD + 0.05), 0.012)
    block(body, "valewood", (0, top + 0.064, 0.018), (CW + 0.10, 0.026, CD + 0.08), 0.008)
    block(body, "tarwood", (0, (top + CH_PLINTH) / 2, -FACE + 0.012), (2 * half, top - CH_PLINTH, 0.022), 0.002)
    # Shallow backing behind the card drawers, leaving the secret drawer's cavity free.
    bay_lo, bay_hi = CH_PLINTH + secret * CELL_H, CH_PLINTH + (low_row + 3) * CELL_H
    for x0, x1, y0, y1 in ((-half, half, CH_PLINTH, bay_lo), (-half, half, bay_hi, top), (-half, left, bay_lo, bay_hi), (right, half, bay_lo, bay_hi)):
        block(body, "pitch", ((x0 + x1) / 2, (y0 + y1) / 2, FACE - 0.045), (x1 - x0, y1 - y0, 0.014), 0.001)
    block(body, "tarwood", ((left + right) / 2, (CH_PLINTH + low_row * CELL_H + bay_hi) / 2, FACE - 0.045), (right - left, 3 * CELL_H, 0.014), 0.001)
    # Rails and stiles of the front.
    for j in range(ROWS + 1):
        y = CH_PLINTH + j * CELL_H
        in_bay = secret < j < low_row + 3 and j != low_row
        spans = ((-half, left), (right, half)) if in_bay else ((-half, half),)
        for x0, x1 in spans:
            block(body, "valewood", ((x0 + x1) / 2, y, FACE - 0.020), (x1 - x0, 0.020, 0.040), 0.003)
    for i in range(COLS + 1):
        x = -half + i * CELL_W
        spans = ((CH_PLINTH, bay_lo), (bay_hi, top)) if 1 < i < 6 else ((CH_PLINTH, top),)
        for y0, y1 in spans:
            block(body, "valewood", (x, (y0 + y1) / 2, FACE - 0.021), (0.020, y1 - y0, 0.040), 0.003)
    for i in range(COLS):
        for j in range(ROWS):
            if 1 <= i <= 5 and secret <= j < low_row + 3:
                continue
            card_drawer(body, -half + (i + 0.5) * CELL_W, CH_PLINTH + (j + 0.5) * CELL_H, i * 5 + j)
    # Dust boards above and below the secret drawer, and its runners.
    for y in (bay_lo + 0.005, CH_PLINTH + low_row * CELL_H - 0.005):
        block(body, "tarwood", ((left + right) / 2, y, -0.02), (right - left, 0.008, CD - 0.09), 0.001)
    for x in (left + 0.004, right - 0.004):
        block(body, "tarwood", (x, bay_lo + CELL_H / 2, -0.02), (0.010, CELL_H, CD - 0.09), 0.001)

    bay_x = (left + right) / 2
    y_mid = CH_PLINTH + (low_row + 1.5) * CELL_H
    front = FACE + 0.022
    bw, bh = 0.975, CELL_H - 0.010

    def ink_x(y):
        return bay_x + 0.04 - (y - y_mid) * 0.72

    def frame_ruler(p, cx, cy, width):
        """Brass slot with its graduations."""
        z = front + 0.001
        rect = [(cx - width / 2, cy - 0.036, z), (cx + width / 2, cy - 0.036, z), (cx + width / 2, cy + 0.036, z), (cx - width / 2, cy + 0.036, z)]
        p.put("brass", wk.sweep(rect, 0.007, 6, closed=True))
        for s in (-1, 1):
            block(p, "brass", (cx, cy + s * 0.022, front), (width - 0.014, 0.018, 0.006), 0.001)
        block(p, "pitch", (cx, cy, front), (width - 0.055, 0.020, 0.004), 0.0005)
        n = int((width - 0.04) / 0.022)
        for k in range(n + 1):
            x = cx - width / 2 + 0.020 + k * (width - 0.040) / n
            long = 0.014 if k % 5 == 0 else 0.008
            block(p, "pitch", (x, cy + 0.0310 - long / 2, front + 0.0034), (0.0028, long, 0.0014), 0)
        for sx in (-1, 1):
            p.put("brass", wk.rivet((cx + sx * (width / 2 - 0.012), cy, front + 0.002), (0, 0, 1), 0.007))

    def jag(y, seed):
        f = (y - (y_mid - 1.5 * CELL_H)) / CELL_H
        edge = abs(f - round(f))
        return 0.020 * math.sin(y * 61 + 1.7) * min(1.0, edge * 4) + 0.008 * math.sin(y * 173) * min(1.0, edge * 4)

    offsets = (0.050, -0.048, 0.044)  # bottom, middle, top
    times = ((0.02, 0.20), (0.18, 0.36), (0.34, 0.52))
    order = (2, 1, 0)  # the top ruler is pushed first
    knobs = (-0.30, -0.19, -0.27)
    for k in range(3):
        cy = CH_PLINTH + (low_row + k + 0.5) * CELL_H
        off = offsets[k]
        ruler = c.part("Ruler%d" % (k + 1), (bay_x + off, cy, front))
        block(ruler, "oak" if k != 1 else "valewood", (bay_x + off, cy, front - 0.022), (bw, bh, 0.040), 0.006, 2)
        frame_ruler(ruler, bay_x + off, cy, bw - 0.07)
        # Finger knob: a small brass barrel on a post in the slot.
        kx = bay_x + off + knobs[k]
        rod(ruler, "brass", (kx, cy, front), (kx, cy, front + 0.038), 0.011, 12)
        ruler.put("brass", wk.lathe([(0, -0.040), (0.020, -0.038), (0.027, -0.030), (0.021, -0.022), (0.021, 0.022), (0.027, 0.030), (0.020, 0.038), (0, 0.040)], 18, 0.0015),
                  Matrix.Translation((kx, cy, front + 0.052)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
        # This ruler's piece of the line, torn at both ends.
        ys = [cy - bh / 2 + bh * j / 9 for j in range(10)]
        pts = [(ink_x(y) + jag(y, k) + off, y, front + 0.0062) for y in ys]
        section = [(-1, -0.0062), (-0.6, 0.0016), (0.6, 0.0016), (1, -0.0062)]
        ruler.put("pitch", wk.sweep(pts, 1.0, section=[(s * 0.011, h) for s, h in section], up=[(0, 0, 1)] * len(pts)))
        rng = random.Random(k + 3)
        for j in (2, 6):
            x, y, z = pts[j]
            s = 1 if j == 2 else -1
            twig = [(x, y, z - 0.002), (x + s * 0.026, y + 0.006 * rng.uniform(-1, 1), z - 0.002), (x + s * 0.046, y + 0.018 * s, z - 0.003)]
            ruler.put("pitch", wk.sweep(twig, lambda f: 0.0048 * (1 - 0.8 * f), 5))
        t0, t1 = times[order[k]]
        ruler.move(t0, t1, shift=(-off, 0, 0), ease="lid")
    # The joined line lights up: gilt edges that rise out of the rulers.
    glow = c.part("Glow", (bay_x, y_mid, front))
    for k in range(3):
        cy = CH_PLINTH + (low_row + k + 0.5) * CELL_H
        ys = [cy - bh / 2 + 0.004 + (bh - 0.008) * j / 9 for j in range(10)]
        for s in (-1, 1):
            pts = [(ink_x(y) + jag(y, k) + s * 0.0155, y, front - 0.0050) for y in ys]
            glow.put("trace_plains", wk.sweep(pts, 1.0, section=[(-0.0036, -0.0015), (-0.0036, 0.0015), (0.0036, 0.0015), (0.0036, -0.0015)], up=[(0, 0, 1)] * len(pts)))
    rng = random.Random(12)
    for i in range(40):
        y = y_mid - 1.45 * CELL_H + 2.9 * CELL_H * i / 39
        glow.put("trace_plains", wk.pebble((ink_x(y) + rng.uniform(-0.07, 0.07), y, front - 0.008), (0.0045, 0.0045, 0.003), i, 0.1, 1))
    glow.move(0.53, 0.66, shift=(0, 0, 0.0085), ease="lid")

    # The secret drawer.
    dy0 = bay_lo + 0.012
    dw, dd, dh = right - left - 0.030, 0.39, 0.125
    z1 = FACE
    zc = z1 - dd / 2
    drawer = c.part("Drawer", (bay_x, dy0, z1))
    # Its front passes for five more card drawers: nothing tells it apart until it moves.
    block(drawer, "tarwood", (bay_x, bay_lo + CELL_H / 2, z1 - 0.030), (dw + 0.010, CELL_H - 0.022, 0.020), 0.003)
    for i in range(5):
        card_drawer(drawer, left + (i + 0.5) * CELL_W, bay_lo + CELL_H / 2, i)
    for s in (-1, 1):
        block(drawer, "valewood", (bay_x + s * (dw / 2 - 0.009), dy0 + dh / 2, zc - 0.012), (0.018, dh, dd - 0.026), 0.003)
    block(drawer, "valewood", (bay_x, dy0 + dh / 2, z1 - dd + 0.009), (dw, dh, 0.018), 0.003)
    block(drawer, "tarwood", (bay_x, dy0 + 0.007, zc - 0.012), (dw - 0.020, 0.012, dd - 0.030), 0.002)
    rng = random.Random(9)
    floor = dy0 + 0.014
    for i in range(34):
        x = bay_x + rng.uniform(-dw / 2 + 0.11, dw / 2 - 0.11)
        z = zc - 0.012 + rng.uniform(-0.075, 0.075)
        y = floor + 0.0015 * i + 0.004
        turn = rng.uniform(-60, 60)
        sheet_flat(drawer, "parchment" if i % 4 else "oldbone", (x, y, z), 0.13, 0.16, turn, 0.003, 0.014, i)
        if i > 22:
            m = Matrix.Translation((x, y + 0.0022, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y")
            for k in range(5):
                line = [(-0.045 + 0.09 * j / 6, 0, -0.045 + 0.02 * k + 0.0025 * math.sin(j * 2.3 + k + i)) for j in range(7)]
                drawer.put("pitch", wk.sweep(line, 0.0011, 3), m)
    # The scroll tube with its brass ends and dark amber seal.
    tube = Matrix.Translation((bay_x - 0.04, floor + 0.098, zc + 0.000)) @ Matrix.Rotation(math.radians(-18), 4, "Y") @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    drawer.put("leather", wk.lathe([(0, -0.24), (0.042, -0.24), (0.042, 0.24), (0, 0.24)], 28, 0.002), tube)
    for y in (-0.225, 0.225):
        drawer.put("brass", wk.ring_band(y, 0.028, 0.043, 0.004, 32), tube)
        drawer.put("brass", wk.lathe([(0, -0.010), (0.028, -0.008), (0.030, 0), (0.028, 0.008), (0, 0.010)], 20, 0.001), tube @ Matrix.Translation((0, y * 1.14, 0)))
    drawer.put("leather", wk.ring_band(0.02, 0.020, 0.043, 0.002, 32), tube)
    disc(drawer, "glue", (bay_x - 0.035, floor + 0.140, zc), 0.032, 0.009)
    drawer.put("glue", wk.torus((bay_x - 0.035, floor + 0.150, zc), 0.021, 0.0035, "Y", 24, 6))
    drawer.move(0.68, 1.0, shift=(0, 0, 0.335), ease="lid")
    return c


@container
def cache_sign():
    """What shows from far away: broken ink lines across the floor, from a tipped bottle among
    scattered index cards. Origin at the middle of the lines, on the floor."""
    c = Container("scrivenhold_cache_sign", 91)
    p = c.part("Body")
    rng = random.Random(2)
    for row, (z, width) in enumerate(((-0.17, 0.020), (0.0, 0.028), (0.17, 0.018))):
        for k, (x0, x1) in enumerate(((-0.62, -0.24), (-0.17, 0.20), (0.28, 0.64))):
            jump = (0.055, -0.045, 0.035)[(k + row) % 3]
            pts = [(x0 + (x1 - x0) * j / 9, 0.0, z + jump + 0.010 * math.sin(j * 1.9 + row * 3 + k)) for j in range(10)]
            ink = [(-0.6, 0.0), (-0.42, 0.16), (0.42, 0.16), (0.6, 0.0)]
            p.put("pitch", wk.sweep(wk.spline(pts, 22), lambda f, width=width: width * 1.5 * (0.35 + 0.65 * math.sin(math.pi * (0.08 + 0.84 * f))), section=ink, up=[(0, 1, 0)] * 22))
            for _ in range(3):
                q = (x1 + rng.uniform(0.01, 0.05), 0.0, z + jump + rng.uniform(-0.045, 0.045))
                disc(p, "pitch", q, rng.uniform(0.006, 0.013), 0.0035)
    for k in range(9):
        a = TAU * k / 9
        rr = 0.05 + 0.035 * rng.random()
        disc(p, "pitch", (-0.70 + rr * math.cos(a), 0.0, 0.02 + rr * 0.8 * math.sin(a)), 0.045, 0.0032 + 0.0001 * k, seg=18)
    # The tipped bottle, lying on its side.
    q = Piece("stillmere", 3)
    ink_bottle(q, (0, 0, 0), 0.055, 0.170, "brass")
    p.take(q, Matrix.Translation((-0.83, 0.055, -0.02)) @ Matrix.Rotation(math.radians(-10), 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((0, -0.17, 0)))
    for k, (x, z, turn) in enumerate(((-0.42, 0.34, 25), (0.05, -0.34, -40), (0.55, 0.30, 70), (0.74, -0.16, 10), (0.20, 0.33, -15))):
        sheet_flat(p, "parchment", (x, 0.004 + 0.001 * k, z), 0.15, 0.10, turn, 0.004, 0.003, k)
        m = Matrix.Translation((x, 0.0068 + 0.001 * k, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y")
        p.put("pitch", wk.sweep([(-0.055, 0, -0.012), (0.000, 0, -0.008), (0.050, 0, -0.014)], 0.0022, 4), m)
        p.put("pitch", wk.sweep([(-0.055, 0, 0.018), (-0.020, 0, 0.022)], 0.0022, 4), m)
    # A brass ruler left upright against a stack of cards: the glint seen from a distance.
    for j in range(7):
        sheet_flat(p, "parchment" if j % 2 else "oldbone", (0.88, 0.006 + 0.011 * j, 0.10), 0.17, 0.12, rng.uniform(-12, 12), 0.011, 0.002, j)
    lean = Matrix.Translation((0.775, 0.012, 0.10)) @ Matrix.Rotation(math.radians(-20), 4, "Z")
    p.put("brass", wk.box((0, 0.20, 0), (0.014, 0.40, 0.055), 0.003, 1), lean)
    for k in range(17):
        p.put("pitch", wk.box((-0.0078, 0.03 + 0.021 * k, 0.012 if k % 4 == 0 else 0.018), (0.0015, 0.003, 0.030 if k % 4 == 0 else 0.018), 0), lean)
    return c
