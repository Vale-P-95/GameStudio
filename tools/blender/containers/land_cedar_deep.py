"""Cedar Deep, the woodcutters of the great cedars (plates 00, 03, 04): red cedar boards and pale end
grain, twisted cord, dark green leather, forged iron, a little brass, amber resin and wax."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, surface, weapon_kit as wk

CONTAINERS = {}
TIERS = (("marshiron", "Tier_iron"), ("copper", "Tier_copper"))


def container(fn):
    CONTAINERS["cedar_deep_" + fn.__name__] = fn
    return fn


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(deg, axis):
    return Matrix.Rotation(math.radians(deg), 4, axis)


# ---------------------------------------------------------------- helpers
def cord(points, r, n=60, turns=20, seg=5):
    """Two-strand twisted cord with a fixed topology (safe for morph targets)."""
    core = [Vector(p) for p in wk.spline(points, n)]
    strands = ([], [])
    normal = Vector((0, 0, 1))
    for i, p in enumerate(core):
        t = (core[min(i + 1, n - 1)] - core[max(i - 1, 0)]).normalized()
        normal = normal - t * normal.dot(t)
        if normal.length < 1e-4:
            normal = t.orthogonal()
        normal.normalize()
        side = t.cross(normal)
        w = TAU * turns * i / (n - 1)
        off = (normal * math.cos(w) + side * math.sin(w)) * r * 0.45
        strands[0].append(p + off)
        strands[1].append(p - off)
    out = wk.sweep(strands[0], r * 0.68, seg)
    return out.add(wk.sweep(strands[1], r * 0.68, seg))


def circle(y, r, n=12, a0=0.0, a1=TAU, cx=0.0, cz=0.0):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), y, cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rope_ring(y, rx, rz, r, turns, n, seg=4, a0=0.0):
    pts = [(rx * math.cos(a0 + TAU * i / 24), y, rz * math.sin(a0 + TAU * i / 24)) for i in range(25)]
    return cord(pts, r, n, turns, seg)


def band(p, slot, path, up, width, thick=0.006, rivets=(), rr=0.006):
    """Flat forged strap along `path`, `up(q)` gives its outward side, rivets at fractions."""
    pts = [Vector(q) for q in path]
    ups = [Vector(up(q)).normalized() for q in pts]
    w, t = width / 2, thick
    section = [(-w, 0), (-w * 0.9, t), (w * 0.9, t), (w, 0)]
    p.put(slot, wk.sweep(pts, 1.0, section=section, up=ups))
    for f in rivets:
        i = min(len(pts) - 1, int(round(f * (len(pts) - 1))))
        p.put(slot, wk.rivet(pts[i] + ups[i] * thick, ups[i], rr))


def jar(p, spot, r, h, slot, cork="oak"):
    prof = [(0, 0), (r * 0.72, 0), (r, h * 0.2), (r * 1.02, h * 0.5), (r * 0.9, h * 0.7), (r * 0.55, h * 0.8), (r * 0.55, h * 0.86), (r * 0.66, h * 0.88), (r * 0.66, h * 0.91), (0, h * 0.91)]
    p.put(slot, wk.lathe(prof, 20, 0.004), T(*spot))
    p.put(cork, wk.lathe([(0, h * 0.9), (r * 0.46, h * 0.9), (r * 0.5, h), (0, h)], 14, 0.003), T(*spot))


def seal_disc(p, matrix, r, lid_slot=None):
    """Amber wax seal with a raised lip and a small pressed cedar."""
    p.put("wax", wk.lathe([(0, 0), (r * 1.02, 0), (r, 0.006), (r * 0.86, 0.011), (r * 0.74, 0.007), (0, 0.007)], 28, 0.002, wobble=0.0008), matrix)
    y = 0.0078
    p.put("glue", wk.sweep([(0, y, r * 0.55), (0, y, -r * 0.55)], r * 0.05, 5), matrix)
    for k in range(3):
        z = -r * 0.36 + r * 0.28 * k
        w = r * (0.2 + 0.13 * k)
        p.put("glue", wk.sweep([(-w, y, z + r * 0.13), (0, y, z - r * 0.06), (w, y, z + r * 0.13)], r * 0.045, 5), matrix)


# ---------------------------------------------------------------- bundle
@container
def bundle():
    """Coin bundle, 0.35 m: olive cloth tied with a twisted cord; the knot comes undone, the cord
    drops beside it and the cloth opens flat into a frilled round."""
    c = Container("cedar_deep_bundle", 21)

    def shut(u, v):
        a = -TAU * u
        pr = [(0.003, 0.0), (0.115, 0.001), (0.156, 0.022), (0.176, 0.085), (0.160, 0.152), (0.110, 0.200), (0.050, 0.226), (0.034, 0.243), (0.056, 0.268), (0.090, 0.296)]
        f = v * (len(pr) - 1)
        i = min(int(f), len(pr) - 2)
        (r0, y0), (r1, y1) = pr[i], pr[i + 1]
        r, y = r0 + (r1 - r0) * (f - i), y0 + (y1 - y0) * (f - i)
        gather = max(0.0, (v - 0.35) / 0.65)
        pleat = math.cos(9 * a)
        r *= 1 + (0.035 + 0.16 * gather) * pleat * min(1.0, v * 2.5) - 0.02 * abs(math.sin(4.5 * a)) ** 0.3
        if v > 0.85:
            y += 0.016 * math.cos(4 * a + 1) * (v - 0.85) / 0.15
        return (r * math.cos(a), y + 0.006, -r * math.sin(a))

    def flat(u, v):
        a = -TAU * u
        edge = 0.262 * (1 + 0.085 * abs(math.sin(4.5 * a)) - 0.03 + 0.02 * math.sin(18 * a))
        r = 0.003 + (edge - 0.003) * v
        outer = max(0.0, (v - 0.42) / 0.58)
        r *= 1 - 0.05 * outer
        y = 0.0015 + 0.062 * outer ** 1.5 * (0.55 + 0.30 * math.cos(9 * a) + 0.15 * math.sin(23 * a)) + 0.012 * math.sin(outer * math.pi) * (1 + math.cos(18 * a))
        return (r * math.cos(a), y, -r * math.sin(a))

    def dressed(f, piece):
        piece.put("canvas", surface(f, 90, 18, 0.006, ring=True))
        # Stitched seams running from the foot to the frill.
        for k in range(7):
            u = (k + 0.25) / 7
            seam = []
            for i in range(17):
                v = 0.18 + 0.80 * i / 16
                q = Vector(f(u, v))
                flat_now = f is flat
                out = Vector((0, 0.0075, 0)) if flat_now else Vector((q.x, 0, q.z)).normalized() * 0.0022
                seam.append(q + out)
            piece.put("hide", wk.sweep(seam, 0.0022, 4))
        return piece

    cloth = c.part("Cloth")
    dressed(shut, cloth)
    target = dressed(flat, Piece("stillmere", 1))
    cloth.morph(target, 0.30, 0.95)

    # Cord: two turns round the neck, the knot, two tails to the ground.
    def neck(y, r, a0):
        return [(r * math.cos(a0 + TAU * i / 12), y + 0.003 * math.sin(i), r * math.sin(a0 + TAU * i / 12)) for i in range(13)]

    def cords(state):
        p = Piece("stillmere", 2)
        if state == 0:
            p.put("hemp", cord(neck(0.232, 0.052, 1.6) + neck(0.245, 0.053, 1.6)[1:], 0.0085, 110, 34))
            for k, side in enumerate((1, -1)):
                knot = [(-0.034 * side, 0.246, 0.048), (0, 0.272 - 0.028 * k, 0.078), (0.036 * side, 0.240, 0.062), (0.006 * side, 0.208, 0.076), (-0.020 * side, 0.238, 0.072)]
                p.put("hemp", cord(knot, 0.0125, 34, 7))
            p.put("hemp", cord([(0.004, 0.228, 0.070), (0.030, 0.185, 0.158), (0.042, 0.095, 0.198), (0.070, 0.018, 0.205), (0.118, 0.010, 0.215)], 0.0085, 60, 17))
            p.put("hemp", cord([(-0.004, 0.228, 0.068), (0.004, 0.170, 0.165), (0.010, 0.085, 0.200), (0.018, 0.016, 0.214), (0.040, 0.010, 0.258)], 0.0085, 60, 17))
        else:
            lie = [(-0.24 + 0.010 * i, 0.009, 0.305 + 0.014 * math.sin(i * 0.35)) for i in range(25)]
            p.put("hemp", cord(lie, 0.0085, 110, 34))
            for k, side in enumerate((1, -1)):
                flatk = [(-0.04 + 0.02 * i, 0.010 + 0.001 * k, 0.335 + 0.018 * side * math.sin(i * 1.3)) for i in range(5)]
                p.put("hemp", cord(flatk, 0.0085, 34, 7))
            p.put("hemp", cord([(0.06, 0.010, 0.318), (0.11, 0.010, 0.300), (0.16, 0.010, 0.322), (0.21, 0.010, 0.300), (0.25, 0.010, 0.270)], 0.0085, 60, 17))
            p.put("hemp", cord([(0.04, 0.010, 0.345), (0.09, 0.010, 0.370), (0.15, 0.010, 0.362), (0.20, 0.010, 0.380), (0.25, 0.010, 0.355)], 0.0085, 60, 17))
        return p

    # The arc of the falling cord sits on an empty parent: the kit loses a morph on a part that also moves.
    lift = c.part("CordLift")
    tie = c.part("Cord", parent="CordLift")
    tie.take(cords(0))
    tie.morph(cords(1), 0.0, 0.55)
    # Swing forward while falling, so that the cord clears the belly of the sack.
    lift.move(0.0, 0.27, shift=(0, 0.06, 0.17))
    lift.move(0.27, 0.55, shift=(0, -0.06, -0.17))

    coins = c.part("Coins")
    rng = random.Random(8)
    for i in range(46):
        layer = 0 if i < 24 else (1 if i < 38 else 2)
        span = (0.084, 0.060, 0.034)[layer]
        a, r = i * 2.4, span * math.sqrt(((i - (0, 24, 38)[layer]) + 0.5) / (24, 14, 8)[layer])
        rad = rng.uniform(0.020, 0.025)
        m = T(r * math.cos(a), 0.0085 + 0.010 * layer, r * math.sin(a)) @ R(rng.uniform(-9, 9), "X") @ R(rng.uniform(-9, 9), "Z")
        slot = ("brass", "gold", "bronze")[i % 3]
        coins.put(slot, wk.lathe([(0, 0), (rad, 0), (rad, 0.006), (rad * 0.82, 0.006), (rad * 0.76, 0.0044), (rad * 0.34, 0.0044), (rad * 0.28, 0.0064), (0, 0.0064)], 12, 0.0008), m)

    for slot, name in TIERS:
        def trim(state, piece):
            f = shut if state == 0 else flat
            for k in range(9):
                u = k / 9
                q = Vector(f(u, 0.985))
                piece.put(slot, wk.pebble(q, (0.011, 0.008, 0.011), 3 + k, 0.05, 2))
            return piece

        low = c.part(name)
        trim(0, low)
        low.morph(trim(1, Piece("stillmere", 3)), 0.0, 0.95)
    return c


# ---------------------------------------------------------------- basket
@container
def basket():
    """Herb basket, 0.60 m: red cedar splint weave with twisted rims and hemp ties; the lid swings
    back on its cord hinge and the bunches spring up."""
    c = Container("cedar_deep_basket", 31)
    height = 0.34

    def radius(y):
        return float(__import__("numpy").interp(y, [0.0, 0.05, 0.14, 0.24, 0.34], [0.225, 0.268, 0.295, 0.284, 0.258]))

    body = c.part("Body")
    stakes = 22
    flat_section = [(-0.0152, -0.003), (-0.011, 0.005), (0.011, 0.005), (0.0152, -0.003)]
    for j in range(10):
        y = 0.030 + j * 0.031
        n = stakes * 4
        pts, ups = [], []
        for i in range(n):
            a = TAU * i / n
            rr = radius(y) - 0.005 + 0.0075 * math.sin(a * stakes / 2 + math.pi * j)
            pts.append((rr * math.cos(a), y, rr * math.sin(a)))
            ups.append((math.cos(a), 0, math.sin(a)))
        body.put("redwood" if j % 4 != 2 else "saddle", wk.sweep(pts, 1.0, closed=True, section=flat_section, up=ups))
    liner = [(0, 0.006), (0.21, 0.006)] + [(radius(y) - 0.016, y) for y in (0.05, 0.14, 0.24, 0.33)] + [(radius(0.33) - 0.026, 0.33), (radius(0.14) - 0.030, 0.14), (0.19, 0.03), (0, 0.03)]
    body.put("valewood", wk.lathe(liner, 36, 0.0))
    body.put("redwood", rope_ring(0.022, 0.238, 0.238, 0.020, 24, 100))
    body.put("redwood", rope_ring(height, 0.262, 0.262, 0.022, 28, 120))
    for k in range(5):
        a = math.pi / 2 + TAU * k / 5 + 0.62
        pts = [((radius(y) + 0.012) * math.cos(a), y, (radius(y) + 0.012) * math.sin(a)) for y in (0.012, 0.08, 0.16, 0.25, 0.345)]
        body.put("hemp", cord(pts, 0.012, 34, 8))
        knot = Vector((0.280 * math.cos(a), height, 0.280 * math.sin(a)))
        body.put("hemp", wk.torus((0, 0, 0), 0.016, 0.007, "Z", 12, 5), T(*knot) @ R(90 - math.degrees(a), "Y"))
    # Bedding of dry grass under the bunches.
    body.put("hide", wk.lathe([(0, 0.21), (0.245, 0.215), (0.24, 0.228), (0.12, 0.244), (0, 0.25)], 30, 0.0, wobble=0.004))
    shavings(body, -0.17, 0.17, 0.17, 0.243, 170, 12, "reed", "mossreed")

    lid = c.part("Lid", (0, height + 0.024, -0.255))
    base = height + 0.026

    def dome(r):
        return base + 0.040 * max(0.0, 1 - (r / 0.25) ** 2)

    lid.put("redwood", wk.lathe([(0, dome(0) - 0.006), (0.12, dome(0.12) - 0.006), (0.248, base - 0.004), (0.248, base - 0.016), (0.12, dome(0.12) - 0.022), (0, dome(0) - 0.022)], 36, 0.0))
    for lift, start, slot in ((-0.002, 0.0, "redwood"), (-0.002, math.pi, "saddle"), (-0.021, 0.0, "saddle")):
        pts = []
        turns = 5 if lift > -0.01 else 8
        for i in range(turns * 22 + 1):
            a = TAU * i / 22
            rr = 0.015 + 0.215 * i / (turns * 22)
            pts.append((rr * math.cos(a + start), dome(rr) + lift, rr * math.sin(a + start)))
        lid.put(slot, wk.sweep(pts, 0.0105 if lift > -0.01 else 0.011, 4))
    lid.put("redwood", rope_ring(base + 0.002, 0.252, 0.252, 0.021, 26, 112))
    # Cord loop at the back right.
    d = Vector((math.cos(-0.85), 0, math.sin(-0.85)))
    side = Vector((-d.z, 0, d.x))
    loop = [d * 0.245 + side * 0.055 + Vector((0, base + 0.01, 0)), d * 0.30 + side * 0.075 + Vector((0, base + 0.07, 0)), d * 0.32 + Vector((0, base + 0.11, 0)), d * 0.30 - side * 0.075 + Vector((0, base + 0.07, 0)), d * 0.245 - side * 0.055 + Vector((0, base + 0.01, 0))]
    lid.put("hemp", cord(loop, 0.014, 40, 11))
    lid.move(0.0, 0.66, turn=(-108, 0, 0), ease="lid")
    for x in (-0.08, 0.08):
        body.put("hemp", wk.torus((x, height + 0.022, -0.262), 0.028, 0.008, "X", 16, 5))

    rng = random.Random(5)

    def bunch(part, foot, head, flower):
        foot, head = Vector(foot), Vector(head)
        axis = head - foot
        for k in range(26):
            a, rr = k * 2.4, math.sqrt((k + 0.5) / 26)
            off = Vector((math.cos(a) * rr, 0, math.sin(a) * rr))
            tip = head + off * 0.088 + Vector((0, rng.uniform(-0.035, 0.025), 0))
            path = [foot + off * 0.040, foot + axis * 0.55 + off * 0.030, tip]
            part.put("mossreed" if k % 3 else "greenreed", wk.sweep(wk.spline(path, 6), 0.0046, 3))
            way = (tip - Vector(path[1])).normalized()
            for j in range(4):
                q = tip - way * (0.017 * j)
                if flower:
                    part.put("auroscale" if k % 3 else "plumcloth", wk.pebble(q + off * 0.004, (0.0095, 0.013, 0.0095), k + j, 0.2, 1))
                else:
                    leaf = Vector((math.cos(a + j * 2.1), 0.5, math.sin(a + j * 2.1))).normalized()
                    part.put("greenreed" if j % 2 else "mossreed", wk.sweep([q, q + leaf * 0.012, q + leaf * 0.024], lambda f: 0.0075 * math.sin(math.pi * min(0.95, f * 0.8 + 0.15)), 4))
        mid = foot + axis * 0.62
        for j in (-1, 0, 1):
            part.put("hemp", wk.torus((0, 0, 0), 0.036, 0.0058, "Y", 16, 5), wk.aim(axis, mid + axis.normalized() * 0.008 * j))

    herbs = c.part("Herbs")
    bunch(herbs, (-0.045, 0.06, 0.05), (-0.140, 0.345, 0.03), False)
    bunch(herbs, (0.02, 0.06, -0.06), (-0.035, 0.345, -0.13), True)
    herbs.move(0.42, 0.86, shift=(-0.012, 0.11, 0), ease="lid")
    jars = c.part("Jars")
    jar(jars, (0.045, 0.200, 0.120), 0.075, 0.138, "glue")
    jar(jars, (0.162, 0.200, 0.020), 0.064, 0.138, "greenwood")
    jars.move(0.5, 0.9, shift=(0, 0.075, 0), ease="lid")
    caps = c.part("Mushrooms")
    for x, z, h, r, lean in ((0.095, -0.09, 0.31, 0.050, -10), (0.165, -0.085, 0.285, 0.042, -26), (0.05, -0.035, 0.265, 0.040, 8)):
        m = T(x, 0.17, z) @ R(lean, "Z")
        top = h - 0.17
        caps.put("linen", wk.lathe([(0, 0), (0.018, 0), (0.013, top * 0.6), (0.016, top), (0, top)], 12, 0.0), m)
        caps.put("parchment", wk.lathe([(0, top - 0.004), (r * 1.1, top - 0.010), (r * 1.06, top), (r * 0.68, top + r * 0.34), (0, top + r * 0.44)], 22, 0.004), m)
        for k in range(16):
            a = TAU * k / 16
            caps.put("oak", wk.sweep([(0.016 * math.cos(a), top - 0.006, 0.016 * math.sin(a)), (r * 0.92 * math.cos(a), top - 0.009, r * 0.92 * math.sin(a))], 0.0014, 3), m)
    caps.move(0.46, 0.88, shift=(0, 0.085, 0), ease="lid")

    for slot, name in TIERS:
        low = c.part(name)
        for y, h in ((0.048, 0.022), (0.305, 0.018)):
            r = radius(y) + 0.008
            low.put(slot, wk.lathe([(r - 0.004, y - h), (r + 0.011, y - h * 0.7), (r + 0.013, y), (r + 0.011, y + h * 0.7), (r - 0.004, y + h)], 40, 0.0))
            for k in range(12):
                a = TAU * k / 12 + 0.2
                low.put(slot, wk.rivet(((r + 0.012) * math.cos(a), y, (r + 0.012) * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.008))
        plate = [(-0.035, 0.06), (0.035, 0.06), (0.04, 0.0), (0.0, -0.045), (-0.04, 0.0)]
        low.put(slot, wk.solid(plate, 0.012, 0.003), T(0, 0.27, radius(0.27) + 0.022))
    return c


# ---------------------------------------------------------------- long case
def shavings(part, x0, x1, z, y, count, seed, slot_a="reed", slot_b="linden"):
    rng = random.Random(seed)
    for i in range(count):
        q = Vector((rng.uniform(x0, x1), y + rng.uniform(-0.008, 0.016), rng.uniform(-z, z)))
        a = rng.uniform(-math.pi, math.pi)
        d = Vector((math.cos(a), rng.uniform(-0.12, 0.2), math.sin(a))) * rng.uniform(0.018, 0.04)
        d.z = max(-z - q.z, min(z - q.z, d.z))
        w = rng.uniform(0.0035, 0.0065)
        part.put(slot_a if i % 4 else slot_b, wk.sweep([q - d, q + Vector((0, 0.007, 0)), q + d], 1.0, section=[(-w, 0), (0, 0.002), (w, 0)], up=[(0, 1, 0)] * 3, ends=False))


@container
def long_case():
    """Weapon case, 1.40 m: a split cedar log with pale end grain, a cord on the seam and three
    iron bands; the ring hasp lifts, then the round lid swings back."""
    c = Container("cedar_deep_long_case", 41)
    L, h, d, rise = 1.32, 0.205, 0.42, 0.180
    body = c.part("Body")
    for side in (1, -1):
        for k in range(3):
            y = 0.036 + 0.064 * k
            body.put("redwood", binder.plank((0, y, side * (d / 2 - 0.016)), (L, 0.062, 0.030), 3 * k + side + 40, "X"))
    body.put("redwood", wk.box((0, 0.018, 0), (L, 0.032, d - 0.05), 0.004))
    for side in (1, -1):
        body.put("linden", wk.box((0, h - 0.008, side * (d / 2 - 0.018)), (L, 0.016, 0.036), 0.003))

    def arch(a, r=0.0):
        """Lid section: a from 0 (front) to pi (back)."""
        return h + (rise + r) * max(0.0, math.sin(a)) ** 0.85, (d / 2 + r) * math.cos(a)

    def ring_of(sign, f, upper):
        """Growth ring of the end grain, centred low on the log end."""
        cy, cz = h * 0.82, 0.018 * sign
        out = []
        for i in range(25):
            a = math.pi * i / 24 * (1 if upper else -1)
            wob = 1 + 0.035 * math.sin(3 * a + f * 9)
            z = cz + d / 2 * 0.92 * f * math.cos(a) * wob
            y = cy + h * 0.88 * f * math.sin(a) * wob
            if upper:
                zz = max(-d / 2 + 0.02, min(d / 2 - 0.02, z))
                top = h + (rise - 0.022) * math.sin(math.acos(zz / (d / 2))) ** 0.85
                y = min(max(y, h + 0.004), top)
            else:
                zz = max(-d / 2 + 0.02, min(d / 2 - 0.02, z))
                y = max(0.016, min(y, h - 0.004))
            out.append((sign * (L / 2 + 0.048), y, zz))
        return out

    lid = c.part("Lid", (0, h, -d / 2 - 0.012))
    for k in range(13):
        a0, a1 = math.pi * k / 13, math.pi * (k + 1) / 13
        lift = 0.004 if k % 2 else 0.0
        lid.put("redwood", surface(lambda u, v: (-L / 2 + L * u, *arch(a0 + (a1 - a0) * (0.03 + 0.94 * v), lift)), 6, 3, 0.026))
    lid.put("saddle", surface(lambda u, v: (-L / 2 + L * u, *arch(math.pi * v, -0.014)), 4, 20, 0.010))
    for sign in (-1, 1):
        x = sign * (L / 2 + 0.022)
        half = [(math.cos(math.pi * i / 24) * d / 2, arch(math.pi * i / 24)[0] - h) for i in range(25)]
        lid.put("linden", wk.solid([(z, y + 0.001) for z, y in half], 0.052, 0.005), T(x, h, 0) @ R(90, "Y"))
        low = [(-d / 2, h - 0.001), (-d / 2, 0.03), (-d / 2 + 0.03, 0.0), (d / 2 - 0.03, 0.0), (d / 2, 0.03), (d / 2, h - 0.001)]
        body.put("linden", wk.solid(low, 0.052, 0.005), T(x, 0, 0) @ R(90, "Y"))
        for f in (0.14, 0.34, 0.53, 0.72, 0.9):
            lid.put("oak", wk.sweep(ring_of(sign, f, True), 0.0038, 4))
            body.put("oak", wk.sweep(ring_of(sign, f, False), 0.0038, 4))
        # Bark-like twisted edge round the log ends.
        rim = [(sign * (L / 2 + 0.03), *arch(math.pi * i / 16, 0.006)) for i in range(17)]
        lid.put("redwood", cord(rim, 0.021, 80, 13, 5))
        for z in (-1, 1):
            body.put("redwood", cord([(sign * (L / 2 + 0.03), 0.018, z * (d / 2 + 0.004)), (sign * (L / 2 + 0.03), h - 0.012, z * (d / 2 + 0.004))], 0.021, 24, 4, 5))
    for z in (1, -1):
        body.put("waxed", cord([(-L / 2, h - 0.022, z * (d / 2 + 0.012)), (L / 2, h - 0.022, z * (d / 2 + 0.012))], 0.017, 180, 26, 5))
    for x in (-0.40, 0.0, 0.40):
        path = [(x, *arch(math.pi * i / 26, 0.009)) for i in range(27)]
        band(lid, "marshiron", path, lambda q: (0, (q[1] - h) / rise ** 2, q[2] / (d / 2) ** 2), 0.058, 0.007, (0.07, 0.24, 0.42, 0.58, 0.76, 0.93), 0.008)
        for z in (1, -1):
            zz = z * (d / 2 + 0.028)
            band(body, "marshiron", [(x, y, zz) for y in (0.008, 0.07, 0.13, h - 0.008)], lambda q: (0, 0, z), 0.052, 0.006, (0.12, 0.88), 0.008)
    # Ring hasp on the middle band.
    front = d / 2 + 0.038
    lid.put("marshiron", wk.box((0, h + 0.022, d / 2 + 0.026), (0.040, 0.026, 0.046), 0.005))
    body.put("marshiron", wk.box((0, h - 0.055, front), (0.062, 0.058, 0.012), 0.003))
    body.put("marshiron", wk.torus((0, h - 0.055, front + 0.010), 0.014, 0.006, "X", 14, 6))
    hasp = c.part("Hasp", (0, h + 0.022, front + 0.004))
    hasp.put("marshiron", wk.box((0, h - 0.006, front + 0.004), (0.050, 0.062, 0.010), 0.003))
    hasp.put("marshiron", wk.torus((0, h - 0.078, front + 0.024), 0.038, 0.008, "Z", 24, 8))
    hasp.move(0.0, 0.26, turn=(-112, 0, 0))
    hasp.move(0.55, 0.92, turn=(108, 0, 0), ease="drop")
    hasp.parent = "Lid"
    lid.move(0.24, 1.0, turn=(-108, 0, 0), ease="lid")

    # Contents: cedar shavings, two bearded double axes and a spear.
    body.put("oak", wk.box((0, 0.085, 0), (L - 0.02, 0.11, d - 0.07), 0.02))
    shavings(body, -L / 2 + 0.05, L / 2 - 0.05, d / 2 - 0.085, 0.147, 620, 6)
    arms = c.part("Weapons")

    def shaft(a, b, r):
        a, b = Vector(a), Vector(b)
        u = (b - a).normalized()
        arms.put("valewood", wk.sweep([a, b], r, 10))
        for f0, f1 in ((0.05, 0.36), (0.66, 0.80)):
            length = (b - a).length * (f1 - f0)
            arms.put("leather", wk.wrap(0, length, r, length / 0.032, 0.004, 1.1, 10), wk.aim(u, a + (b - a) * f0))
        for f in (0.012, 0.37, 0.82):
            arms.put("brass", wk.lathe([(r, -0.012), (r + 0.006, -0.01), (r + 0.006, 0.01), (r, 0.012)], 14, 0.001), wk.aim(u, a + (b - a) * f))

    def axe(a, b):
        shaft(a, b, 0.019)
        a, b = Vector(a), Vector(b)
        u = (b - a).normalized()
        head = b - u * 0.075
        angle = math.degrees(math.atan2(-u.z, u.x))
        m = T(*head) @ R(angle, "Y") @ R(-90, "X")
        bit = [(-0.028, 0.014), (-0.040, 0.050), (-0.082, 0.100), (-0.040, 0.118), (0.0, 0.124), (0.040, 0.118), (0.082, 0.100), (0.040, 0.050), (0.028, 0.014)]
        for s in (1, -1):
            out = [(x * 1.3, y * s * 1.3) for x, y in bit][::s]
            arms.put("iron", wk.solid(out, 0.016, 0.004), m)
            edge = [(x * 1.3, y * s * 1.3, 0.0) for x, y in ((-0.082, 0.100), (-0.040, 0.118), (0.0, 0.124), (0.040, 0.118), (0.082, 0.100))]
            arms.put("steel", wk.sweep(wk.spline(edge, 14), 0.0085, 6), m)
        arms.put("marshiron", wk.box((0, 0, 0), (0.078, 0.042, 0.046), 0.008), m)

    axe((0.54, 0.185, 0.050), (-0.47, 0.236, -0.030))
    axe((0.50, 0.188, 0.135), (-0.30, 0.215, 0.010))
    tip, butt = Vector((-0.61, 0.300, 0.085)), Vector((0.44, 0.195, -0.115))
    u = (tip - butt).normalized()
    neck = tip - u * 0.19
    shaft(butt, neck, 0.015)
    leaf = [(0.0, 0.0), (0.016, 0.014), (0.036, 0.055), (0.020, 0.12), (0.0, 0.19), (-0.020, 0.12), (-0.036, 0.055), (-0.016, 0.014)]
    arms.put("steel", wk.solid(leaf, 0.012, 0.005), wk.aim(u, neck))
    arms.put("iron", wk.sweep([neck, neck + u * 0.15], 0.0075, 6))

    for slot, name in TIERS:
        low = c.part(name)
        for x in (-1, 1):
            for z in (-1, 1):
                cx = x * (L / 2 + 0.028)
                low.put(slot, wk.box((cx, 0.045, z * (d / 2 + 0.008)), (0.064, 0.09, 0.064), 0.008))
                low.put(slot, wk.box((cx, h - 0.038, z * (d / 2 + 0.008)), (0.064, 0.060, 0.064), 0.008))
                for y in (0.045, h - 0.038):
                    low.put(slot, wk.rivet((cx, y, z * (d / 2 + 0.040)), (0, 0, z), 0.010))
                    low.put(slot, wk.rivet((x * (L / 2 + 0.060), y, z * (d / 2 + 0.008)), (x, 0, 0), 0.010))
        for z in (-1, 1):
            low.put(slot, wk.box((0, 0.018, z * (d / 2 + 0.031)), (L - 0.02, 0.030, 0.010), 0.003))
    return c


# ---------------------------------------------------------------- trunk
@container
def trunk():
    """Clothes trunk, 0.90 m: framed cedar boards, a barrel lid shingled like a cedar roof, two
    green leather straps and a brass lock plate; the strap tongues let go, then the lid."""
    c = Container("cedar_deep_trunk", 51)
    w, h, d, rise = 0.86, 0.285, 0.48, 0.22
    body = c.part("Body")
    for side in (1, -1):
        for k in range(9):
            x = -w / 2 + w / 9 * (k + 0.5)
            body.put("redwood" if k % 3 else "saddle", binder.plank((x, h / 2 + 0.004, side * (d / 2 - 0.016)), (w / 9 - 0.004, h - 0.03, 0.022), k + side + 60, "Y", 3))
        for k in range(5):
            z = -d / 2 + d / 5 * (k + 0.5)
            body.put("redwood", binder.plank((side * (w / 2 - 0.016), h / 2 + 0.004, z), (0.022, h - 0.03, d / 5 - 0.004), k + side + 70, "Y", 3))
        for y in (0.022, h - 0.017):
            body.put("redwood", binder.plank((0, y, side * (d / 2 - 0.006)), (w, 0.040, 0.030), int(y * 90) + side + 80, "X", 2))
            body.put("redwood", binder.plank((side * (w / 2 - 0.006), y, 0), (0.030, 0.040, d - 0.04), int(y * 90) + side + 85, "Z", 2))
        for z in (1, -1):
            body.put("redwood", binder.plank((side * (w / 2 - 0.012), h / 2, z * (d / 2 - 0.012)), (0.046, h, 0.046), 90 + side * 2 + z))
    body.put("valewood", wk.box((0, 0.035, 0), (w - 0.05, 0.05, d - 0.05), 0.004))

    def arch(a, r=0.0):
        return h + 0.012 + (rise + r) * max(0.0, math.sin(a)) ** 0.75, (d / 2 + r) * math.cos(a)

    def normal(a):
        y1, z1 = arch(a - 0.01)
        y2, z2 = arch(a + 0.01)
        n = Vector((0, -(z2 - z1), y2 - y1)).normalized()
        return n

    lid = c.part("Lid", (0, h + 0.004, -d / 2 - 0.014))
    lid.put("oak", surface(lambda u, v: (-w / 2 + w * u, *arch(math.pi * v)), 6, 22, 0.020))
    for k in range(1, 6):
        a = math.pi * k / 6
        lid.put("valewood", wk.sweep([(-w / 2 + 0.02, *arch(a, -0.022)), (w / 2 - 0.02, *arch(a, -0.022))], 0.004, 4))
    for z in (-1, 1):
        lid.put("linden", wk.box((0, h + 0.022, z * (d / 2 - 0.014)), (w - 0.01, 0.028, 0.030), 0.004))
    for side in (-1, 1):
        half = [(math.cos(math.pi * i / 22) * (d / 2 - 0.004), arch(math.pi * i / 22)[0] - h - 0.012) for i in range(23)]
        lid.put("redwood", wk.solid([(z, y) for z, y in half], 0.024, 0.004), T(side * (w / 2 - 0.012), h + 0.012, 0) @ R(90, "Y"))
        for k in range(-3, 4):
            z = k * 0.060
            top = arch(math.acos(z / (d / 2)))[0]
            lid.put("valewood", wk.sweep([(side * (w / 2 + 0.001), h + 0.02, z), (side * (w / 2 + 0.001), top - 0.035, z)], 0.0035, 4))
        lid.put("linden", wk.sweep([(side * (w / 2 - 0.004), *arch(math.pi * i / 22, -0.012)) for i in range(23)], 0.015, 5))
    # Shingles: five courses a side, laid from the eaves up to the ridge.
    rng = random.Random(9)
    courses = [(0.02, 0.19), (0.12, 0.29), (0.22, 0.39), (0.32, 0.47), (0.41, 0.515)]
    wide = (w + 0.05) / 10
    for side in (0, 1):
        for row, (low_f, high_f) in enumerate(courses):
            for k in range(11):
                x0 = -w / 2 - 0.025 + wide * (k - 0.5 * (row % 2))
                x1 = min(x0 + wide - 0.004, w / 2 + 0.025)
                x0 = max(x0, -w / 2 - 0.025)
                if x1 - x0 < 0.02:
                    continue
                xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
                outline = [(-hw, 1.0), (-hw, 0.3), (-hw * 0.78, 0.09), (-hw * 0.34, 0.0), (hw * 0.34, 0.0), (hw * 0.78, 0.09), (hw, 0.3), (hw, 1.0)]
                tile = wk.solid([(x, t * 0.1) for x, t in outline], 0.010, 0.002, 1)
                jitter = rng.uniform(-0.008, 0.008)
                verts = []
                for x, t, z in tile.verts:
                    f = low_f + (high_f - low_f) * t / 0.1 + jitter
                    a = math.pi * (f if side == 0 else 1 - f)
                    a = min(math.pi - 0.03, max(0.03, a))
                    lift = 0.022 - 0.14 * t + z + 0.0012 * row
                    q = Vector((xm + x, *arch(a))) + normal(a) * lift
                    verts.append(tuple(q))
                tile.verts = verts
                tile.uvs = [[(verts[i][0], verts[i][2] + verts[i][1]) for i in face] for face in tile.faces]
                lid.put("redwood" if rng.random() < 0.7 else "saddle", tile)
    lid.put("redwood", wk.sweep([(-w / 2 - 0.03, *arch(math.pi / 2, 0.024)), (w / 2 + 0.03, *arch(math.pi / 2, 0.024))], 0.014, 8))
    lid.move(0.34, 1.0, turn=(-104, 0, 0), ease="lid")

    front = d / 2 + 0.014
    for x in (-0.245, 0.245):
        over = [(x, *arch(math.pi * j / 30, 0.042)) for j in range(2, 29)]
        path = [(x, h + 0.012, front + 0.030)] + over + [(x, h + 0.02, -front - 0.012)]
        band(lid, "greenhide", path, lambda q: (0, q[1] - h - 0.01, q[2]), 0.056, 0.008, (0.1, 0.22, 0.38, 0.62, 0.78), 0.006)
        binder.buckle(lid, T(x, h + 0.040, front + 0.038), 0.072, 0.064, "brass")
        flap = c.part("Flap" + ("L" if x < 0 else "R"), (x, h - 0.085, front + 0.004))
        band(flap, "greenhide", [(x, y, front + 0.008) for y in (h - 0.09, h - 0.02, h + 0.030)], lambda q: (0, 0, 1), 0.048, 0.007)
        flap.put("greenhide", wk.solid([(-0.024, 0), (0.024, 0), (0.0, 0.032)], 0.007, 0.002), T(x, h + 0.029, front + 0.011))
        start = 0.08 if x < 0 else 0.14
        flap.move(start, start + 0.3, turn=(38, 0, 0))
        flap.move(start + 0.45, start + 0.8, turn=(-20, 0, 0), ease="drop")
        band(body, "greenhide", [(x, y, front + 0.001) for y in (0.004, 0.05, 0.12, h - 0.08)], lambda q: (0, 0, 1), 0.056, 0.007, (0.2, 0.55), 0.007)
        band(body, "greenhide", [(x, y, -front - 0.001) for y in (0.004, 0.1, h)], lambda q: (0, 0, -1), 0.056, 0.007, (0.2, 0.8))
        body.put("brass", wk.box((x, h - 0.085, front + 0.008), (0.068, 0.022, 0.018), 0.004))
    shield = [(-0.046, 0.042), (-0.02, 0.036), (0, 0.048), (0.02, 0.036), (0.046, 0.042), (0.038, -0.01), (0.02, -0.038), (0, -0.054), (-0.02, -0.038), (-0.038, -0.01)]
    body.put("brass", wk.solid(shield[::-1], 0.012, 0.003), T(0, h - 0.075, front + 0.004))
    body.put("pitch", wk.lathe([(0, 0), (0.008, 0), (0.007, 0.004), (0, 0.004)], 14, 0.001), T(0, h - 0.068, front + 0.009) @ R(90, "X"))
    body.put("pitch", wk.box((0, h - 0.084, front + 0.010), (0.006, 0.022, 0.004), 0.001))
    lid.put("brass", wk.solid([(x, -y) for x, y in shield], 0.012, 0.003), T(0, h + 0.050, front + 0.030))

    # Folded clothes and two rolls.
    def fold(slot, x, y, z, sx, sy, sz, seed):
        body.put(slot, binder.soft_box((x, y, z), (sx, sy, sz), 5, 0.12, seed, 18, 34))
        body.put(slot, wk.sweep([(x - sx * 0.47, y, z + sz * 0.47), (x, y + 0.004, z + sz * 0.505), (x + sx * 0.47, y - 0.002, z + sz * 0.47)], sy * 0.30, 8))

    body.put("linen", wk.box((0, 0.10, 0), (w - 0.07, 0.085, d - 0.07), 0.02))
    fold("hide", -0.12, 0.180, 0.0, 0.52, 0.075, 0.37, 3)
    fold("oxblood", -0.105, 0.248, -0.008, 0.53, 0.072, 0.35, 4)
    fold("greenhide", -0.14, 0.322, -0.035, 0.43, 0.085, 0.29, 5)
    for dz in (0.168, -0.168):
        body.put("goldthread", wk.sweep([(-0.34, 0.352, dz * 0.70 - 0.035), (-0.24, 0.362, dz * 0.77 - 0.035), (-0.07, 0.364, dz * 0.77 - 0.035), (0.06, 0.352, dz * 0.68 - 0.035)], 0.006, 6))
    body.put("goldthread", wk.sweep([(0.00, 0.366, -0.16), (0.01, 0.368, -0.04), (0.00, 0.366, 0.09)], 0.006, 6))
    body.put("navyhide", binder.rolled(0.058, 2.6, 0.013, 0.37, 4), T(0.212, 0.215, 0.0) @ R(90, "X"))
    body.put("linen", binder.rolled(0.040, 2.6, 0.010, 0.37, 6), T(0.318, 0.200, 0.0) @ R(90, "X"))
    for z in (-0.09, 0.09):
        body.put("oak", wk.torus((0.318, 0.200, z), 0.042, 0.004, "Z", 18, 5))

    for slot, name in TIERS:
        low = c.part(name)
        for x in (-1, 1):
            for z in (-1, 1):
                for y, tall in ((0.038, 0.076), (h - 0.033, 0.062)):
                    low.put(slot, wk.box((x * (w / 2 - 0.010), y, z * (d / 2 - 0.010)), (0.064, tall, 0.064), 0.008))
                    low.put(slot, wk.rivet((x * (w / 2 - 0.010), y, z * (d / 2 + 0.022)), (0, 0, z), 0.009))
                    if z > 0:
                        low.put(slot, wk.rivet((x * (w / 2 + 0.022), y, z * (d / 2 - 0.010)), (x, 0, 0), 0.009))
        for y in (0.020, h - 0.014):
            for z in (-1, 1):
                for x0, x1 in ((-w / 2, -0.275), (-0.215, 0.215), (0.275, w / 2)):
                    if y > 0.1 and z > 0 and x0 < 0 < x1:
                        for a, b in ((x0, -0.058), (0.058, x1)):
                            low.put(slot, wk.box(((a + b) / 2, y, z * (d / 2 + 0.012)), (b - a, 0.022, 0.008), 0.002))
                    else:
                        low.put(slot, wk.box(((x0 + x1) / 2, y, z * (d / 2 + 0.012)), (x1 - x0, 0.022, 0.008), 0.002))
            for x in (-1, 1):
                low.put(slot, wk.box((x * (w / 2 + 0.012), y, 0), (0.008, 0.022, d), 0.002))
    return c


# ---------------------------------------------------------------- casket
@container
def casket():
    """Keepsake casket, 0.25 m: a turned burl with a brass lip and a carved toggle (wood, not horn);
    the toggle turns free, then the domed lid tips back and stays."""
    c = Container("cedar_deep_casket", 61)
    ro, split = 0.125, 0.128
    body = c.part("Body")
    body.put("redwood", wk.lathe([(0, 0), (ro - 0.008, 0), (ro, 0.012), (ro + 0.002, 0.07), (ro, split), (ro - 0.016, split), (ro - 0.018, 0.022), (0, 0.022)], 56, 0.003))
    lid = c.part("Lid", (0, split + 0.002, -ro - 0.004))
    lid.put("redwood", wk.lathe([(0, 0.232), (0.055, 0.229), (0.095, 0.217), (0.117, 0.198), (ro, 0.175), (ro, split + 0.004), (ro - 0.016, split + 0.004), (ro - 0.018, 0.170), (0.098, 0.194), (0.06, 0.212), (0, 0.217)], 56, 0.003))
    rng = random.Random(14)

    def surf_r(y):
        return float(__import__("numpy").interp(y, [0, 0.012, 0.07, split, 0.175, 0.198, 0.217, 0.229, 0.232], [ro - 0.008, ro, ro + 0.002, ro, ro, 0.117, 0.095, 0.055, 0.0]))

    def figure(part, y0, y1, count):
        """Burl grain: whorls and the long wavy streaks between them."""
        for i in range(count):
            a, y = rng.uniform(0, TAU), rng.uniform(y0, y1)
            size = rng.uniform(0.014, 0.030)
            spin = rng.choice((-1, 1))
            phase = rng.uniform(0, TAU)
            pts = []
            for k in range(13):
                f = k / 12
                if i % 3:
                    t = phase + spin * f * 6.5
                    rr = size * (1 - 0.78 * f)
                    yy, aa = y + rr * math.sin(t), a + rr * math.cos(t) / ro
                else:
                    yy, aa = y + size * 0.45 * math.sin(phase + f * 8), a + (f - 0.5) * size * 4.5 / ro
                yy = min(y1, max(y0, yy))
                r = surf_r(yy) + 0.0001
                pts.append((r * math.cos(aa), yy, r * math.sin(aa)))
            part.put(("valewood", "saddle", "oak", "valewood")[i % 4], wk.sweep(pts, lambda f: 0.0022 * math.sin(math.pi * (0.12 + 0.8 * f)), 3))

    figure(body, 0.014, split - 0.010, 110)
    figure(lid, split + 0.014, 0.200, 75)
    for k in range(40):
        a, rr = k * 2.4, 0.098 * math.sqrt((k + 0.5) / 40)
        spot = Vector((rr * math.cos(a), 0, rr * math.sin(a)))
        pts = []
        for j in range(11):
            t = j * 0.6 + k
            q = spot + Vector((math.cos(t), 0, math.sin(t))) * 0.018 * (1 - j / 13)
            pts.append((q.x, surf_r_top(q.x, q.z) + 0.0001, q.z))
        lid.put(("valewood", "saddle", "oak")[k % 3], wk.sweep(pts, lambda f: 0.0020 * math.sin(math.pi * (0.12 + 0.8 * f)), 3))
    body.put("brass", wk.torus((0, split - 0.006, 0), ro + 0.001, 0.0048, "Y", 56, 6))
    lid.put("brass", wk.torus((0, split + 0.009, 0), ro + 0.0005, 0.0030, "Y", 56, 5))
    lid.put("brass", wk.box((0, split + 0.006, -ro - 0.002), (0.045, 0.020, 0.010), 0.002))
    body.put("brass", wk.sweep([(-0.028, split + 0.001, -ro - 0.003), (0.028, split + 0.001, -ro - 0.003)], 0.006, 10))
    # Clasp: a brass staple on the lid, a ring on the body, the carved toggle through them.
    front = ro + 0.004
    lid.put("brass", wk.torus((0, split + 0.016, front), 0.016, 0.0045, "Z", 18, 6))
    body.put("brass", wk.box((0, split - 0.030, front - 0.001), (0.030, 0.030, 0.010), 0.003))
    toggle = c.part("Toggle", (0, split - 0.012, front + 0.010))
    toggle.put("brass", wk.torus((0, split - 0.012, front + 0.010), 0.015, 0.0055, "Z", 18, 6))
    # A turned cedar pin with rounded knobs, standing through the staple.
    peg = [(0, -0.040), (0.008, -0.038), (0.0105, -0.030), (0.0065, -0.022), (0.0075, 0.0), (0.009, 0.020), (0.0125, 0.028), (0.0105, 0.037), (0, 0.040)]
    toggle.put("linden", wk.lathe(peg, 16, 0.001), T(0, split - 0.012, front + 0.020))
    for y in (-0.018, 0.015):
        toggle.put("brass", wk.torus((0, split - 0.012 + y, front + 0.020), 0.008, 0.0022, "Y", 16, 5))
    toggle.move(0.0, 0.34, turn=(0, 0, 95), ease="lid")
    lid.move(0.28, 1.0, turn=(-110, 0, 0), ease="lid")

    # Keepsakes: a carved wooden bird, a sealed letter, a rolled note and a dry sprig.
    body.put("hide", wk.lathe([(0, 0.022), (ro - 0.018, 0.022), (ro - 0.02, 0.05), (0.06, 0.062), (0, 0.064)], 32, 0.0, wobble=0.002))
    keep = c.part("Keepsakes")
    m = T(-0.040, 0.062, -0.014) @ R(18, "Y")

    def oval(slot, centre, size, tilt=0.0, seed=1):
        keep.put(slot, wk.pebble((0, 0, 0), size, seed, 0.0, 3), m @ T(*centre) @ R(tilt, "Z"))

    oval("oak", (0, 0.058, 0), (0.042, 0.028, 0.026), 48)
    oval("oak", (0.020, 0.096, 0), (0.021, 0.020, 0.019))
    keep.put("oak", wk.sweep([(0.004, 0.066, 0), (0.019, 0.092, 0)], 0.016, 10), m)
    keep.put("horn" if False else "blackwood", wk.lathe([(0, 0), (0.0075, 0), (0, 0.026)], 8, 0.0), m @ T(0.038, 0.095, 0) @ R(-98, "Z"))
    for z in (-1, 1):
        oval("pitch", (0.028, 0.101, z * 0.0165), (0.0035, 0.0035, 0.0035))
        oval("valewood", (-0.006, 0.057, z * 0.022), (0.036, 0.017, 0.007), 36, 3)
        keep.put("valewood", wk.sweep([(0.006, 0.040, z * 0.012), (0.012, 0.0, z * 0.013)], 0.0045, 6), m)
    keep.put("oak", wk.solid([(-0.022, 0.036), (-0.062, 0.004), (-0.050, 0.0), (-0.012, 0.028)], 0.020, 0.004), m)
    letter = T(0.038, 0.096, 0.046) @ R(-7, "Z") @ R(-20, "X")
    keep.put("parchment", wk.box((0, 0, 0), (0.092, 0.064, 0.008), 0.0015), letter)
    keep.put("parchment", wk.box((0.006, -0.006, -0.010), (0.092, 0.064, 0.006), 0.0015), letter)
    keep.put("oak", wk.sweep([(-0.045, 0.031, 0.0045), (0, -0.004, 0.005), (0.045, 0.031, 0.0045)], 0.0008, 4), letter)
    keep.put("glue", wk.lathe([(0, 0), (0.011, 0), (0.009, 0.005), (0, 0.004)], 14, 0.001, wobble=0.0006), letter @ T(0, -0.004, 0.004) @ R(90, "X"))
    note = T(0.040, 0.112, -0.020) @ R(-24, "Z")
    keep.put("parchment", binder.rolled(0.018, 2.2, 0.0045, 0.11, 3), note)
    keep.put("greenhide", wk.torus((0, 0, 0), 0.0195, 0.0042, "Y", 18, 5), note)
    for k, (dx, dy, dz) in enumerate(((0.075, 0.195, -0.01), (0.062, 0.165, 0.035), (0.085, 0.150, -0.045))):
        stem = wk.spline([(0.05, 0.06, 0.0), (0.066, 0.12, dz * 0.6), (dx, dy, dz)], 10)
        keep.put("mossreed", wk.sweep(stem, 0.0016, 4))
        for j in range(3, 10):
            q = Vector(stem[j])
            s = 1 if j % 2 else -1
            e = q + Vector((s * 0.014, 0.010, 0.004 * k - 0.004))
            keep.put("mossreed", wk.sweep([q, (q + e) / 2, e], lambda f: 0.0042 * math.sin(math.pi * (0.1 + 0.8 * f)), 4))

    for slot, name in TIERS:
        low = c.part(name)
        for y, hh in ((0.016, 0.012), (split - 0.022, 0.006)):
            low.put(slot, wk.lathe([(ro - 0.002, y - hh), (ro + 0.0065, y - hh * 0.7), (ro + 0.0065, y + hh * 0.7), (ro - 0.002, y + hh)], 56, 0.001))
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            pts = [((ro + 0.005) * math.cos(a), y, (ro + 0.005) * math.sin(a)) for y in (0.012, 0.05, 0.085, split - 0.02)]
            band(low, slot, pts, lambda q: (q[0], 0, q[2]), 0.022, 0.004, (0.3, 0.7), 0.0045)
    return c


def surf_r_top(x, z):
    """Height of the casket dome over (x, z)."""
    r = math.hypot(x, z)
    return float(__import__("numpy").interp(r, [0.0, 0.055, 0.095, 0.117, 0.125], [0.232, 0.229, 0.217, 0.198, 0.175]))


# ---------------------------------------------------------------- page case
@container
def page_case():
    """Map case, 0.60 m upright: cedar bark tube with brass hoops and a carrying strap; the amber
    seal cracks, the cap comes off and is set aside, the rolls slide up."""
    c = Container("cedar_deep_page_case", 71)
    r, top = 0.150, 0.505
    body = c.part("Body")
    body.put("redwood", wk.lathe([(0, 0.008), (r, 0.008), (r, 0.06), (r - 0.004, 0.26), (r, top - 0.04), (r, top), (r - 0.018, top), (r - 0.018, 0.04), (0, 0.04)], 56, 0.002))
    rng = random.Random(4)
    for i in range(96):
        a, y = rng.uniform(0, TAU), rng.uniform(0.075, top - 0.075)
        span = rng.uniform(0.08, 0.26)
        pts = [((r - 0.001) * math.cos(a + span * k / 4), y + rng.uniform(-0.002, 0.002), (r - 0.001) * math.sin(a + span * k / 4)) for k in range(5)]
        body.put("valewood" if i % 3 else "saddle", wk.sweep(pts, 0.0022, 3))
    for k in range(12):
        y = 0.085 + k * 0.031
        a = 1.28
        pts = [(r * math.cos(a + s), y + 0.008 * s, r * math.sin(a + s)) for s in (-0.07, 0.0, 0.07)]
        pts[1] = (pts[1][0] * 1.025, y, pts[1][2] * 1.025)
        body.put("cord", wk.sweep(pts, 0.0028, 5))
    body.put("valewood", wk.sweep([(r * math.cos(1.28), 0.07, r * math.sin(1.28)), (r * math.cos(1.28), top - 0.07, r * math.sin(1.28))], 0.003, 5))
    for y in (0.036, top - 0.040):
        body.put("brass", wk.lathe([(r - 0.004, y - 0.032), (r + 0.010, y - 0.030), (r + 0.010, y - 0.020), (r + 0.006, y - 0.016), (r + 0.006, y + 0.016), (r + 0.010, y + 0.020), (r + 0.010, y + 0.030), (r - 0.004, y + 0.032)], 56, 0.001))
        for k in range(10):
            a = TAU * k / 10 + 0.3
            body.put("brass", wk.rivet(((r + 0.006) * math.cos(a), y, (r + 0.006) * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.006))
    body.put("redwood", wk.lathe([(0, 0), (r - 0.006, 0), (r - 0.006, 0.01), (0, 0.01)], 40, 0.002))
    # Strap: a loop on each side, lying back on the ground behind.
    for s in (-1, 1):
        body.put("brass", wk.torus((s * (r + 0.020), top - 0.085, 0), 0.022, 0.0065, "Z", 18, 6))
        body.put("greenhide", wk.box((s * (r + 0.012), top - 0.060, 0), (0.018, 0.064, 0.044), 0.005))
        binder.buckle(body, T(s * (r + 0.040), top - 0.135, 0) @ R(s * 90, "Y"), 0.048, 0.044, "brass")
    for s in (-1, 1):
        path = [(s * (r + 0.026), top - 0.09, 0), (s * (r + 0.040), top - 0.20, 0), (s * (r + 0.075), 0.13, -0.01), (s * (r + 0.085), 0.012, -0.06), (s * (r + 0.040), 0.004, -0.19), (0.0, 0.004, -0.27)]
        binder.belt(body, path, lambda q: (s * min(1.0, q[1] / 0.08), max(0.05, 1 - q[1] / 0.08), 0), 0.042, 0.006, "greenhide")

    cap = c.part("Cap", (0, top, 0))
    cap.put("redwood", wk.lathe([(r - 0.016, top + 0.001), (r + 0.012, top + 0.001), (r + 0.014, top + 0.050), (r + 0.004, top + 0.068), (r * 0.6, top + 0.079), (0, top + 0.082), (0, top + 0.060), (r - 0.016, top + 0.050)], 56, 0.003))
    cap.put("brass", wk.torus((0, top + 0.012, 0), r + 0.013, 0.0055, "Y", 56, 6))
    seal_disc(cap, T(0, top + 0.081, 0), 0.085)
    cap.put("wax", wk.solid([(-0.022, 0.0), (0.022, 0.0), (0.019, 0.046), (0, 0.054), (-0.019, 0.046)], 0.009, 0.003), T(0, top + 0.002, r + 0.016))
    wax = c.part("Seal", (0, top - 0.002, r + 0.014))
    wax.put("wax", wk.solid([(-0.022, 0.0), (-0.017, -0.038), (0.003, -0.052), (0.022, -0.034), (0.022, 0.0), (0.008, -0.005), (-0.006, 0.0)], 0.009, 0.002), T(0, top - 0.002, r + 0.014))
    wax.move(0.02, 0.18, shift=(0.012, -0.012, 0.004), turn=(0, 0, -14))
    cap.move(0.12, 0.32, shift=(0, 0.13, 0))
    cap.move(0.26, 0.58, shift=(0.315, 0, 0.215), turn=(20, 0, -9))
    cap.move(0.38, 0.66, shift=(0, -(top + 0.13) + 0.085, 0), ease="drop")
    cap.move(0.66, 0.73, shift=(0, 0.02, 0))
    cap.move(0.73, 0.80, shift=(0, -0.02, 0), ease="drop")

    body.put("hide", wk.lathe([(0, 0.04), (r - 0.02, 0.04), (0, 0.05)], 24, 0.0))
    spots = ((-0.062, -0.040, 0.450, 0.040), (0.018, -0.062, 0.470, 0.042), (0.066, 0.010, 0.440, 0.040), (-0.010, 0.040, 0.425, 0.043), (-0.072, 0.046, 0.385, 0.030))
    for i, (x, z, high, rr) in enumerate(spots):
        roll = c.part("Roll%d" % i, (x, 0.05, z))
        m = T(x, (0.05 + high) / 2, z)
        roll.put("parchment", binder.rolled(rr, 2.3, 0.0065, high - 0.05, 3 + i), m)
        rl = random.Random(30 + i)
        for j in range(4):
            a, y = rl.uniform(0.3, 2.8), rl.uniform(0.02, 0.17)
            pts = []
            for k in range(6):
                a += rl.uniform(0.08, 0.2)
                y += rl.uniform(-0.014, 0.014)
                pts.append((x + (rr * 1.02) * math.cos(a), (0.05 + high) / 2 + y, z + (rr * 1.02) * math.sin(a)))
            roll.put("oak", wk.sweep(pts, 0.0007, 3))
        start = 0.62 + 0.035 * i
        roll.move(start, min(1.0, start + 0.24), shift=(x * 0.06, 0.200 - 0.008 * i, z * 0.06), turn=(z * 45, 0, -x * 45), ease="lid")

    for slot, name in TIERS:
        low = c.part(name)
        for y in (0.115, top - 0.125):
            low.put(slot, wk.lathe([(r - 0.006, y - 0.012), (r + 0.004, y - 0.009), (r + 0.004, y + 0.009), (r - 0.006, y + 0.012)], 56, 0.001))
        for k in range(3):
            a = math.pi / 2 + (k - 1) * 0.72
            pts = [((r + 0.004) * math.cos(a), y, (r + 0.004) * math.sin(a)) for y in (0.06, 0.16, 0.27, top - 0.07)]
            band(low, slot, pts, lambda q: (q[0], 0, q[2]), 0.022, 0.005, (0.12, 0.5, 0.88), 0.0055)
        for k in range(16):
            a = TAU * k / 16
            low.put(slot, wk.box((0, 0, 0), (0.035, 0.028, 0.016), 0.004), T((r + 0.008) * math.cos(a), 0.016, (r + 0.008) * math.sin(a)) @ R(90 - math.degrees(a), "Y"))
    return c


# ---------------------------------------------------------------- cache
def axe_notch(p, at, size, lean, wood="ash"):
    """Double-bitted axe cut into the bark: pale cut wood with a dark groove around it."""
    bit = [(0.05, 0.20), (0.16, 0.27), (0.34, 0.40), (0.40, 0.20), (0.41, 0.06), (0.36, -0.12), (0.30, -0.20), (0.16, -0.04), (0.05, 0.02)]
    haft = [(-0.045, -0.62), (0.045, -0.62), (0.036, 0.32), (-0.036, 0.32)]
    m = T(*at) @ R(lean, "Z")
    for k, outline in enumerate((bit, [(-x, y) for x, y in bit][::-1], haft)):
        pts = [(x * size, y * size) for x, y in outline]
        p.put(wood, wk.solid(pts, 0.030, 0.006), m @ T(0, 0, -0.006 + 0.002 * k))
        loop = [(x, y, 0.010) for x, y in pts]
        p.put("pitch", wk.sweep(loop, 0.016 * size, 4, closed=True), m)
    for s in (1, -1):
        p.put("oak", wk.sweep([(s * 0.30 * size, 0.30 * size, 0.014), (s * 0.36 * size, 0.08 * size, 0.014), (s * 0.27 * size, -0.12 * size, 0.014)], 0.008 * size, 4), m)


def bag(p, spot, r, slot):
    """Small gathered sack with a tied neck."""
    prof = [(0, 0), (r * 0.7, 0.002), (r, r * 0.35), (r * 0.95, r * 0.8), (r * 0.6, r * 1.15), (r * 0.26, r * 1.34), (r * 0.46, r * 1.62), (0, r * 1.55)]
    p.put(slot, wk.lathe(prof, 20, 0.008, wobble=r * 0.03), T(*spot))
    p.put("hemp", wk.torus((spot[0], spot[1] + r * 1.34, spot[2]), r * 0.30, r * 0.09, "Y", 14, 5))


def grounded(shape):
    shape.verts = [(x, max(0.0, y), z) for x, y, z in shape.verts]
    return shape


def drop(r, long):
    """Hanging resin drop, its top at the origin."""
    return wk.lathe([(0, -long), (r * 0.8, -long + r * 0.35), (r, -long + r), (r * 0.55, -long + r * 2.1), (r * 0.32, -long * 0.45), (r * 0.55, -r * 0.3), (0, 0)], 10, 0.0)


@container
def cache():
    """Larder in a hollow cedar, on a plank platform (deck 1.20 m). The resin that seals the round
    door softens and runs off, then the door swings out on its left hinges."""
    c = Container("cedar_deep_cache", 81, seconds=3.6)
    deck, hole, yc, face = 1.20, 0.72, 1.95, 1.245
    body = c.part("Body")
    body.put("redwood", wk.box((0, 0, 0), (0.01, 0.001, 0.01), 0), T(0, 0.02, 0))

    def radius(a, y):
        base = float(__import__("numpy").interp(y, [0.0, 0.25, 0.8, 1.6, 3.0, 4.3], [1.72, 1.52, 1.42, 1.38, 1.30, 1.22]))
        furrow = abs(math.sin(11 * a + 0.9 * math.sin(2.3 * y) + 0.5 * math.sin(5 * a))) ** 0.5
        flare = max(0.0, 1 - y / 0.9) ** 2 * 0.22 * max(0.0, math.sin(5 * a + 1))
        return base + 0.075 * (furrow - 0.6) + flare + 0.018 * math.sin(31 * a + 4 * y)

    def bark(a, y):
        r = radius(a, y)
        x, z = r * math.sin(a), r * math.cos(a)
        if z > 0:
            near = max(0.0, 1 - max(0.0, math.hypot(x, y - yc) - hole - 0.12) / 0.35)
            z += (min(z, face) - z) * near
            # A smoothed patch where the axe is cut.
            flat = max(0.0, 1 - max(0.0, math.hypot(x / 0.8, y - yc - 1.34) - 0.40) / 0.2)
            z += (1.33 * math.cos(a) - z) * flat if abs(a) < 0.6 else 0.0
        return (x, y, z)

    a_edge = math.asin(hole / 1.38)
    height = 4.3

    def angle(x, y):
        return math.asin(max(-1.0, min(1.0, x / math.sin(a_edge) * math.sin(a_edge) / 1.38)))

    # Trunk shell: all round except the door sector, then below and above the round opening.
    body.put("valewood", grounded(surface(lambda u, v: bark(a_edge + (TAU - 2 * a_edge) * u, height * v), 62, 21, 0.05)))

    def below(u, v):
        x = -hole * math.cos(math.pi * u)
        low = yc - math.sqrt(max(0.0, hole**2 - x**2))
        a = -a_edge * math.cos(math.pi * u) if u in (0.0, 1.0) else math.asin(x / 1.38)
        return bark(a, low * v)

    def above(u, v):
        x = -hole * math.cos(math.pi * u)
        high = yc + math.sqrt(max(0.0, hole**2 - x**2))
        return bark(math.asin(x / 1.38), high + (height - high) * v)

    body.put("valewood", grounded(surface(below, 20, 8, 0.05)))
    body.put("valewood", surface(above, 20, 14, 0.05))
    cap = [(1.20 * math.sin(TAU * i / 40), -1.20 * math.cos(TAU * i / 40)) for i in range(40)]
    body.put("oak", wk.solid(cap, 0.08, 0.01), T(0, height - 0.04, 0) @ R(-90, "X"))
    # Long ribs of bark give the cedar its grain.
    rng = random.Random(12)
    for i in range(96):
        a = rng.uniform(-math.pi, math.pi)
        y0 = rng.uniform(0.05, height - 0.7)
        y1 = min(height - 0.05, y0 + rng.uniform(0.6, 1.8))
        if abs(a) < 0.72:
            # Keep the door and the notch clear.
            if y0 < yc + 1.8 and y1 > yc - 0.95:
                if y1 > yc + 2.1:
                    y0 = yc + 1.85
                elif y0 < yc - 1.2:
                    y1 = yc - 0.85
                else:
                    continue
        pts = [bark(a + 0.02 * math.sin(k + i), y0 + (y1 - y0) * k / 5) for k in range(6)]
        pts = [(x * 1.012, y, z * 1.012) for x, y, z in pts]
        body.put(("redwood", "bark", "bark")[i % 3], wk.sweep(pts, lambda f: 0.028 * math.sin(math.pi * (0.08 + 0.84 * f)), 3))
    for r in (0.45, 0.85):
        body.put("valewood", wk.torus((0, height, 0), r, 0.010, "Y", 40, 4))
    # Hollow.
    def hollow(u, v):
        a = TAU * u
        rr = hole - 0.012 - 0.06 * v**2 + 0.008 * math.sin(14 * a)
        return (rr * math.cos(a), yc + rr * math.sin(a), face - 0.01 - 0.75 * v)

    body.put("oak", surface(hollow, 40, 4, 0.035, ring=True))
    back = [(0.70 * math.cos(TAU * i / 32), 0.70 * math.sin(TAU * i / 32)) for i in range(32)]
    body.put("valewood", wk.solid(back, 0.05, 0.01), T(0, yc, 0.47))
    body.put("redwood", wk.torus((0, yc, face - 0.015), hole + 0.035, 0.048, "Z", 56, 8))
    floor = deck + 0.20
    body.put("redwood", binder.plank((0, floor - 0.025, 0.85), (0.98, 0.05, 0.72), 5, "X"))
    shelf = yc + 0.05
    body.put("saddle", binder.plank((0, shelf - 0.025, 0.78), (1.32, 0.05, 0.56), 9, "X"))
    for x in (-0.55, 0.55):
        body.put("saddle", wk.sweep([(x, shelf - 0.05, 0.98), (x, shelf - 0.22, 0.60)], 0.028, 6))

    stock = c.part("Stores")
    jar(stock, (0.10, shelf, 0.86), 0.155, 0.36, "clay")
    jar(stock, (0.45, shelf, 0.78), 0.135, 0.33, "celadon")
    jar(stock, (0.30, shelf, 0.62), 0.07, 0.27, "greenwood")
    for k, (x, z) in enumerate(((-0.46, 0.80), (-0.33, 0.72), (-0.20, 0.82))):
        stock.put("oak", wk.sweep([(x - 0.04, shelf + 0.03, z), (x + 0.02, shelf + 0.20 - 0.03 * k, z - 0.05)], 0.018, 7))
        stock.put("iron", wk.box((x + 0.025, shelf + 0.21 - 0.03 * k, z - 0.053), (0.09, 0.035, 0.035), 0.008))
    stock.put("leather", binder.soft_box((-0.35, shelf + 0.05, 0.92), (0.28, 0.10, 0.18), 4, 0.1, 3, 14, 28))
    jar(stock, (0.33, floor, 0.66), 0.13, 0.34, "linden")
    for x, z, rr, hh, slot in ((-0.02, 0.60, 0.075, 0.30, "greenwood"), (-0.24, 0.62, 0.062, 0.27, "glue"), (0.12, 0.64, 0.055, 0.22, "greenwood")):
        jar(stock, (x, floor, z), rr, hh, slot)
    bag(stock, (-0.05, floor, 1.04), 0.105, "canvas")
    bag(stock, (-0.33, floor, 0.93), 0.085, "hide")
    # The wrapped long piece: the prize, resting across two blocks.
    a, b = Vector((-0.44, floor + 0.34, 0.82)), Vector((0.45, floor + 0.14, 0.99))
    u = (b - a).normalized()
    stock.put("steel", wk.sweep([a - u * 0.07, b + u * 0.02], 0.040, 10))
    stock.put("linen", wk.sweep([a + u * 0.08, a + u * 0.45, b - u * 0.12], lambda f: 0.074 + 0.006 * math.sin(f * 19), 14))
    for f in (0.12, 0.17, 0.48, 0.53, 0.77):
        stock.put("leather", wk.torus((0, 0, 0), 0.076, 0.012, "Y", 18, 5), wk.aim(u, a + (b - a) * f))
    stock.put("iron", wk.lathe([(0, -0.035), (0.052, -0.035), (0.052, 0.035), (0, 0.035)], 14, 0.006), wk.aim(u, a))
    for q, top in ((a.lerp(b, 0.22), floor), (a.lerp(b, 0.82), floor)):
        hh = q.y - 0.062 - top
        stock.put("oak", wk.box((q.x, top + hh / 2, q.z), (0.07, hh, 0.11), 0.01))

    # Platform: planks running out from the trunk, beams, braces and lashings.
    z_out = 2.55
    for k in range(13):
        x = -1.68 + 0.28 * k
        z0 = math.sqrt(max(0.0, 1.35**2 - x**2)) + 0.02 if abs(x) < 1.35 else 0.55
        z1 = z_out + rng.uniform(-0.07, 0.05)
        body.put("valewood" if k % 3 else "oak", binder.plank((x, deck - 0.035, (z0 + z1) / 2), (0.265, 0.07, z1 - z0), 100 + k, "Z"))
    for z in (1.55, z_out - 0.18):
        body.put("valewood", binder.plank((0, deck - 0.125, z), (3.55, 0.11, 0.14), int(z * 10), "X"))
    for x in (-1.15, 1.15):
        body.put("valewood", wk.sweep([(x, deck - 0.14, 1.0), (x, deck - 0.14, z_out - 0.05)], 0.075, 8))
        body.put("valewood", wk.sweep([(x * 0.9, 0.18, 1.28), (x, deck - 0.16, z_out - 0.22)], 0.072, 8))
        for q in ((x, deck - 0.14, z_out - 0.20), (x, deck - 0.14, 1.55)):
            body.put("hemp", wk.torus(q, 0.105, 0.022, "Z", 14, 4))
            body.put("hemp", wk.torus((q[0], q[1], q[2] + 0.045), 0.105, 0.022, "Z", 14, 4))
    for y, r_off in ((deck - 0.13, 0.04), (deck - 0.07, 0.035), (deck + 1.02, 0.045)):
        pts = []
        for i in range(29):
            a = 0.80 + (TAU - 1.60) * i / 28
            x, yy, z = bark(a, y)
            k = 1 + r_off / math.hypot(x, z)
            pts.append((x * k, y + 0.06 * math.cos(a), z * k))
        body.put("hemp", cord(pts, 0.032, 72, 24, 4))
    posts = [(-1.66, 2.44), (-1.66, 1.55)]
    for x, z in posts:
        body.put("valewood", wk.sweep([(x, deck - 0.16, z), (x, deck + 0.90, z)], 0.058, 9))
        for k in range(4):
            body.put("hemp", wk.torus((x, deck + 0.76 + 0.026 * k, z), 0.064, 0.014, "Y", 12, 4))
            body.put("hemp", wk.torus((x, deck + 0.02 + 0.026 * k, z), 0.064, 0.014, "Y", 12, 4))
    (x0, z0), (x1, z1) = posts
    body.put("hemp", cord([(x0, deck + 0.82, z0), (x0, deck + 0.70, (z0 + z1) / 2), (x1, deck + 0.82, z1), (-1.50, deck + 0.78, 0.95), (-1.22, deck + 0.86, 0.66)], 0.030, 60, 20, 4))
    coil = []
    for i in range(81):
        a = TAU * i / 20
        coil.append((-1.30 + (0.20 - 0.0007 * i) * math.cos(a), deck + 0.028 + 0.0013 * i, 1.62 + (0.20 - 0.0007 * i) * math.sin(a)))
    body.put("hemp", cord(coil, 0.028, 70, 20, 4))

    axe_notch(body, (0, yc + 1.36, bark(0.0, yc + 1.34)[2] + 0.012), 0.72, 22)

    # Resin seal: a thick ring round the seam and long drips, which melt away.
    def seam(melted):
        p = Piece("stillmere", 3)
        pts, n = [], 72
        for i in range(n):
            a = TAU * i / n
            sag = 0.014 * math.sin(7 * a) + 0.009 * math.sin(13 * a + 1)
            rr = hole - 0.012 + (0.0 if melted else sag)
            pts.append((rr * math.cos(a), yc + rr * math.sin(a), face + (-0.045 if melted else 0.012)))

        def thick(f):
            a = TAU * f
            up = max(0.0, math.sin(a))
            if melted:
                return 0.006
            return 0.022 + 0.040 * up**1.5 + 0.010 * math.sin(11 * a) * up

        p.put("resin", wk.sweep(pts, thick, 8, closed=True))
        return p

    ring = c.part("Seal")
    ring.take(seam(False))
    ring.morph(seam(True), 0.05, 0.48)
    for i, (deg, long, r) in enumerate(((58, 0.22, 0.030), (74, 0.40, 0.038), (90, 0.20, 0.028), (103, 0.55, 0.040), (118, 0.30, 0.034), (136, 0.42, 0.030), (158, 0.24, 0.028), (30, 0.20, 0.026))):
        a = math.radians(deg)
        q = ((hole - 0.01) * math.cos(a), yc + (hole - 0.01) * math.sin(a), face + 0.05)
        run = c.part("Drip%d" % i, q)
        run.put("resin", drop(r, long), T(*q))
        t = 0.02 + 0.012 * i
        run.move(t, t + 0.22, grow=(0.85, 1.7, 0.85))
        run.move(t + 0.22, t + 0.40, shift=(0, -(q[1] - deck - 0.05), 0.02), ease="drop")
        run.move(t + 0.36, t + 0.44, grow=(0.01, 0.01, 0.01))

    def puddle(k):
        p = Piece("stillmere", 4)

        def at(u, v):
            a = -TAU * u
            rr = 0.002 + v * (0.04 + 0.28 * k) * (1 + 0.09 * math.sin(3 * a + 1) + 0.06 * math.sin(7 * a + 2))
            y = deck + (0.002 + 0.030 * k * (1 - v**3)) * k - 0.012 * (1 - k)
            return (-0.05 + rr * 1.5 * math.cos(a), y, 1.56 - rr * 0.85 * math.sin(a))

        p.put("resin", surface(at, 36, 4, 0.008, ring=True))
        return p

    pool = c.part("Pool")
    pool.take(puddle(0.0))
    pool.morph(puddle(1.0), 0.22, 0.62)

    # The round door.
    door_r = hole - 0.022
    hinge = (-door_r, yc, face + 0.02)
    door = c.part("Door", hinge)
    for k in range(7):
        xa = -door_r + 2 * door_r * k / 7 + 0.004
        xb = -door_r + 2 * door_r * (k + 1) / 7 - 0.004
        xs = [xa + (xb - xa) * j / 6 for j in range(7)]
        ys = [math.sqrt(max(0.0016, door_r**2 - x**2)) for x in xs]
        outline = [(x, -y) for x, y in zip(xs, ys)] + [(x, y) for x, y in zip(xs, ys)][::-1]
        door.put(("redwood", "saddle", "redwood")[k % 3], wk.solid(outline, 0.075, 0.008), T(0, yc, face - 0.020))
        for j in range(3):
            x = xa + (xb - xa) * (0.22 + 0.28 * j)
            yy = math.sqrt(max(0.0, door_r**2 - x**2)) - 0.06
            if yy > 0.08:
                door.put("valewood", wk.sweep([(x + 0.012 * math.sin(y * 9 + j + k), yc + y, face + 0.019) for y in [-yy + 2 * yy * i / 8 for i in range(9)]], 0.0065, 4))
    door.put("linden", wk.torus((0, yc, face - 0.020), door_r - 0.018, 0.022, "Z", 56, 6))
    for y in (-0.36, 0.36):
        band(door, "marshiron", [(x, yc + y, face + 0.022) for x in (-door_r + 0.08, -0.34, -0.12, 0.04)], lambda q: (0, 0, 1), 0.075, 0.012, (0.1, 0.5, 0.9), 0.016)
        door.put("marshiron", wk.lathe([(0, -0.09), (0.028, -0.085), (0.028, 0.085), (0, 0.09)], 14, 0.004), T(-door_r - 0.004, yc + y, face + 0.022))
    door.put("marshiron", wk.torus((0.46, yc, face + 0.040), 0.085, 0.017, "Z", 24, 8))
    door.put("marshiron", wk.box((0.46, yc + 0.085, face + 0.030), (0.075, 0.06, 0.035), 0.008))
    rl = random.Random(2)
    for i in range(16):
        a = math.radians(-35 + 110 * i / 15)
        q = ((door_r - 0.035) * math.cos(a), yc + (door_r - 0.035) * math.sin(a), face + 0.022)
        door.put("resin", drop(rl.uniform(0.014, 0.022), rl.uniform(0.06, 0.15)), T(*q))
        door.put("resin", wk.pebble(q, (0.030, 0.030, 0.014), i, 0.2, 1))
    door.move(0.52, 0.95, turn=(0, -112, 0), ease="lid")
    return c


@container
def cache_sign():
    """The far sign: a weathered cedar snag, barked, with the axe notch and a bleed of resin."""
    c = Container("cedar_deep_cache_sign", 91)
    body = c.part("Body")
    height = 2.5

    def radius(a, y):
        base = float(__import__("numpy").interp(y, [0.0, 0.2, 0.7, height], [0.60, 0.44, 0.37, 0.31]))
        furrow = abs(math.sin(8 * a + 0.8 * math.sin(3 * y))) ** 0.5
        return base + 0.04 * (furrow - 0.6) + max(0.0, 1 - y / 0.5) * 0.12 * max(0.0, math.sin(5 * a))

    def top(a):
        return height + 0.20 * math.sin(a * 2 + 2) + 0.12 * abs(math.sin(5 * a)) - 0.1

    def bark(u, v):
        a = TAU * u
        y = top(a) * v
        r = radius(a, y)
        x, z = r * math.sin(a), r * math.cos(a)
        if z > 0.30:
            z = 0.30 + (z - 0.30) * min(1.0, max(0.0, abs(y - 1.65) - 0.45) / 0.25)
        return (x, y, z)

    body.put("bark", grounded(surface(bark, 72, 30, 0.05, ring=True)))
    body.put("oak", wk.lathe([(0, height - 0.55), (0.30, height - 0.50)], 24, 0.0))
    for x, z, tall in ((-0.10, -0.06, 0.62), (0.09, -0.11, 0.50), (0.03, 0.06, 0.40), (-0.14, 0.09, 0.34)):
        body.put("oak", wk.spike(tall, 0.085, 5, 0.0), T(x, height - 0.53, z) @ R(-x * 40, "Z"))
    rng = random.Random(6)
    for i in range(46):
        u = rng.random()
        v0 = rng.uniform(0.02, 0.6)
        v1 = min(0.97, v0 + rng.uniform(0.2, 0.55))
        if (u < 0.14 or u > 0.86) and v0 < 0.86 and v1 > 0.42:
            continue
        pts = [bark(u + 0.006 * math.sin(k + i), v0 + (v1 - v0) * k / 6) for k in range(7)]
        body.put("redwood" if i % 3 else "bark", wk.sweep([(x * 1.02, y, z * 1.02) for x, y, z in pts], lambda f: 0.018 * math.sin(math.pi * (0.1 + 0.8 * f)), 4))
    blaze = [(-0.17, -0.42), (-0.08, -0.56), (0.01, -0.47), (0.13, -0.58), (0.21, -0.34), (0.27, -0.02), (0.23, 0.30), (0.12, 0.38), (0.07, 0.55), (-0.04, 0.42), (-0.15, 0.50), (-0.24, 0.24), (-0.27, -0.14)]
    body.put("linden", wk.solid(blaze, 0.08, 0.02), T(0, 1.65, 0.280))
    axe_notch(body, (0.01, 1.70, 0.335), 0.55, 24, "oak")
    for x, y, long in ((0.02, 1.34, 0.26), (-0.05, 1.31, 0.14), (0.085, 1.36, 0.11)):
        body.put("resin", drop(0.022, long), T(x, y, 0.335))
        body.put("resin", wk.pebble((x, y - 0.004, 0.328), (0.040, 0.026, 0.018), 5, 0.2, 2))
    return c
