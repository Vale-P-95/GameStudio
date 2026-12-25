"""The Floe, the ice people (plates 00, 11, 12): pale fur and stitched hide, weathered driftwood,
pale rope, old bone and antler only where the plate builds the container itself with it, navy wax,
the teal glow of the carved inlays. Metres, +Y up, front +Z."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, surface, weapon_kit as wk
from regional_kit import crystal

CONTAINERS = {}
TIERS = (("floeiron", "Tier_iron"), ("copper", "Tier_copper"))
UP = Vector((0, 1, 0))


def container(fn):
    CONTAINERS["floe_" + fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- shared shapes
def V(*p):
    return Vector(p)


def fit(c, x=1.0, y=1.0, z=1.0):
    """Brings a finished container to its brief size (before export, shape keys included)."""
    scale = Matrix.Diagonal((x, y, z, 1.0))
    for part in c.parts.values():
        part.piece.turned(scale)
        if part.target:
            part.target.turned(scale)
        part.pivot = scale @ part.pivot
    return c


def at(x=0.0, y=0.0, z=0.0, turn=0.0, axis="Y"):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, axis)


def tube(p, slot, points, r, seg=8, n=0):
    """Smooth tube through the points; `r` a number or a function of 0..1."""
    p.put(slot, wk.sweep(wk.spline(points, n or max(8, len(points) * 6)), r, seg))


def twisted(p, slot, points, r, turns, n=90, strands=3, seg=5):
    """Laid cord with a fixed topology, so that two layouts of it can morph into each other."""
    core = [Vector(q) for q in wk.spline(points, n)]
    normal, frames = V(0.3, 0.1, 1).normalized(), []
    for i, q in enumerate(core):
        t = (core[min(i + 1, n - 1)] - core[max(i - 1, 0)]).normalized()
        normal = (normal - t * normal.dot(t)).normalized()
        frames.append((q, normal.copy(), t.cross(normal)))
    for s in range(strands):
        line = []
        for i, (q, a, b) in enumerate(frames):
            w = TAU * (turns * i / (n - 1) + s / strands)
            line.append(q + (a * math.cos(w) + b * math.sin(w)) * r * 0.5)
        p.put(slot, wk.sweep(line, r * 0.58, seg))


def tuft(p, slot, base, way, length, r, droop=0.3):
    """One pointed lock of fur."""
    base, way = Vector(base), Vector(way).normalized()
    path = [base, base + way * length * 0.55, base + way * length - V(0, length * droop, 0)]
    p.put(slot, wk.sweep(path, lambda f: r * (1.0 - 0.92 * f), 4))


def stitches(p, points, normal, size=0.012, step=0.026, slot="hidecord", r=0.0018, count=0):
    """Short cross stitches along a seam; `normal(q)` points out of the surface. `count` fixes
    their number, for seams that morph."""
    line = [Vector(q) for q in wk.spline(points, 200)]
    picks, run = [], step / 2
    if count:
        picks = [int((k + 0.5) * 199 / count) for k in range(count)]
    else:
        for i in range(199):
            run += (line[i + 1] - line[i]).length
            if run >= step:
                run = 0.0
                picks.append(i)
    for i in picks:
        a, b = line[i], line[i + 1]
        n = Vector(normal(a)).normalized()
        side = (b - a).normalized().cross(n).normalized() * size / 2
        p.put(slot, wk.sweep([a - side + n * 0.001, a + n * (r * 2.2), a + side + n * 0.001], r, 4))


def coin(p, slot, spot, r, tilt=0.0, turn=0.0):
    prof = [(0, -0.0022), (r, -0.0022), (r, 0.0022), (r * 0.8, 0.0022), (r * 0.72, 0.001), (0, 0.001)]
    m = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Rotation(tilt, 4, "X")
    p.put(slot, wk.lathe(prof, 14, 0.0), m)


def folded(p, slot, centre, size, seed, turn=0.0, rows=14, seg=28):
    """A folded garment: full corners, lying flat."""
    p.put(slot, binder.soft_box((0, 0, 0), size, 6, 0.12, seed, rows, seg), at(*centre, turn))


def fur_edge(p, slot, points, way, count, length, r, seed, droop=0.3):
    """Row of locks along a hem, pointing `way`."""
    rng = random.Random(seed)
    line = wk.spline(points, count)
    for q in line:
        j = V(rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.5), rng.uniform(-0.5, 0.5))
        tuft(p, slot, q, Vector(way) + j, length * rng.uniform(0.7, 1.2), r, droop)


def superring(a, hx, hz, n=6.0):
    c, s = math.cos(a), math.sin(a)
    e = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
    return c * e * hx, s * e * hz


def turned(profile, seg=48, steps=4):
    """Lathe of a profile whose doubled points mark sharp corners; the runs between them are
    smoothed. The doubles are dropped before turning, so that no corner is lost."""
    runs, run = [], [profile[0]]
    for a, b in zip(profile, profile[1:]):
        if a == b:
            runs.append(run)
            run = [b]
        else:
            run.append(b)
    runs.append(run)
    line = []
    for run in runs:
        if len(run) > 2:
            run = [(max(0.0, q[0]), q[1]) for q in wk.spline([(x, y, 0) for x, y in run], (len(run) - 1) * steps + 1)]
        line += [q for q in run if not line or math.dist(q, line[-1]) > 1e-6]
    return wk.lathe(line, seg, 0.0)


# ---------------------------------------------------------------- bundle
@container
def bundle():
    """Fur sack tied with pale rope, 0.35 m: the knot slips and lies beside, the hide opens flat
    into ten petals with the coins in the middle."""
    c = Container("floe_bundle", 101)
    hide = c.part("Hide")
    rope_part = c.part("Cord")
    # Closed profile, from the middle of the base to the lip of the ruff: (v, radius, height).
    prof = [(0.00, 0.002, 0.000), (0.14, 0.100, 0.000), (0.24, 0.146, 0.012), (0.36, 0.175, 0.060),
            (0.48, 0.168, 0.112), (0.60, 0.132, 0.153), (0.70, 0.085, 0.180), (0.76, 0.052, 0.194),
            (0.82, 0.049, 0.208), (0.90, 0.070, 0.228), (1.00, 0.092, 0.240)]
    curve = wk.spline([(v, r, y) for v, r, y in prof], 120)

    def closed(u, v):
        a = -TAU * u
        r = float(_interp(v, curve[:, 0], curve[:, 1]))
        y = float(_interp(v, curve[:, 0], curve[:, 2]))
        gather = math.exp(-((v - 0.73) / 0.2) ** 2)
        ruff = min(1.0, max(0.0, (v - 0.80) / 0.2))
        r *= 1 + (0.035 + 0.13 * gather) * math.cos(10 * a) * min(1.0, v * 3) + 0.16 * ruff * math.cos(10 * a + 0.4)
        y += 0.012 * ruff * math.sin(5 * a)
        return V(r * math.cos(a), max(0.0, y), r * math.sin(a))

    def opened(u, v):
        a = -TAU * u
        petal = abs(math.cos(5 * a)) ** 0.45
        tip = min(1.0, max(0.0, (v - 0.45) / 0.55))
        r = 0.002 + 0.295 * v * (1 - 0.30 * tip * (1 - petal))
        cup = 0.030 * math.exp(-((v - 0.46) / 0.10) ** 2)
        curl = 0.030 * tip ** 3 * petal + 0.012 * tip * math.sin(10 * a + 1)
        return V(r * math.cos(a), 0.006 + cup + max(0.0, curl), r * math.sin(a))

    def skin(fn):
        p = Piece("stillmere", 1)
        p.put("greyfur", surface(fn, 80, 34, 0.009, ring=True))
        rng = random.Random(7)
        # Locks on the ruff and around the hem of every petal.
        for k in range(150):
            u = k / 150
            v = (0.985, 0.93)[k % 2]
            q = fn(u, v)
            way = (q - fn(u, v - 0.08)).normalized()
            jit = V(rng.uniform(-0.25, 0.25), rng.uniform(0.0, 0.35), rng.uniform(-0.25, 0.25))
            q.y = max(q.y, 0.014)
            tuft(p, "greyfur" if k % 3 else "palerope", q, way + jit, 0.026 * rng.uniform(0.75, 1.2), 0.0065, 0.05)
        # Seams down the sides, stitched with hide thong.
        for k in range(5):
            u = k / 5 + 0.05
            line = [fn(u, 0.27 + 0.40 * j / 10) for j in range(11)]

            def out(q, u=u):
                v = min(line_v, key=lambda t: (fn(u, t) - q).length)
                du = fn(u + 0.004, v) - fn(u - 0.004, v)
                dv = fn(u, v + 0.004) - fn(u, v - 0.004)
                return du.cross(dv)

            line_v = [0.27 + 0.40 * j / 24 for j in range(25)]
            stitches(p, line, out, 0.014, 0.028, "hidecord", 0.0019, count=6)
        return p

    hide.piece = skin(closed)
    hide.morph(skin(opened), 0.28, 1.0)

    def cords(tied):
        p = Piece("stillmere", 2)
        if tied:
            ring = lambda y, r, a0: [(r * math.cos(a0 + TAU * k / 16), y + 0.004 * math.sin(k), r * math.sin(a0 + TAU * k / 16)) for k in range(17)]  # noqa: E731
            paths = [ring(0.190, 0.064, 1.5), ring(0.208, 0.062, 1.2)]
            knot = [(-0.030, 0.196, 0.070), (0.006, 0.222, 0.082), (0.028, 0.196, 0.078), (-0.002, 0.178, 0.086),
                    (-0.022, 0.202, 0.090), (0.008, 0.208, 0.092), (0.014, 0.188, 0.078)]
            tails = [[(0.008, 0.192, 0.082), (0.030, 0.165, 0.118), (0.050, 0.130, 0.170), (0.066, 0.075, 0.196), (0.082, 0.020, 0.200), (0.120, 0.016, 0.212)],
                     [(-0.008, 0.190, 0.082), (0.006, 0.160, 0.122), (0.014, 0.120, 0.177), (0.018, 0.062, 0.198), (0.020, 0.014, 0.212), (0.046, 0.016, 0.245)]]
        else:
            cx, cz = 0.28, 0.20
            loop = lambda r, y, a0: [(cx + r * math.cos(a0 + TAU * k / 16), y, cz + r * 0.8 * math.sin(a0 + TAU * k / 16)) for k in range(17)]  # noqa: E731
            paths = [loop(0.060, 0.009, 1.5), loop(0.048, 0.021, 2.8)]
            knot = [(0.250, 0.030, 0.240), (0.275, 0.040, 0.260), (0.300, 0.028, 0.250), (0.280, 0.018, 0.232),
                    (0.262, 0.028, 0.252), (0.288, 0.034, 0.262), (0.296, 0.020, 0.240)]
            tails = [[(0.285, 0.020, 0.250), (0.320, 0.012, 0.280), (0.335, 0.010, 0.320), (0.320, 0.010, 0.355), (0.285, 0.010, 0.370), (0.245, 0.018, 0.372)],
                     [(0.265, 0.020, 0.250), (0.230, 0.012, 0.265), (0.200, 0.010, 0.290), (0.185, 0.010, 0.325), (0.160, 0.010, 0.345), (0.125, 0.018, 0.350)]]
        for path in paths:
            twisted(p, "palerope", path, 0.0090, 14)
        twisted(p, "palerope", knot, 0.0100, 8, 60)
        for path in tails:
            twisted(p, "palerope", path, 0.0090, 11, 70)
            end, before = Vector(path[-1]), Vector(path[-2])
            end.y = max(end.y, 0.018)
            way = (end - before).normalized()
            p.put("palewood", wk.lathe([(0, -0.016), (0.0115, -0.015), (0.0125, 0.012), (0.009, 0.016), (0, 0.016)], 12, 0.001), wk.aim(way, end + way * 0.008))
        return p

    rope_part.piece = cords(True)
    rope_part.morph(cords(False), 0.0, 0.42)
    # Coins, trade beads of amber and two shell toggles, heaped on the inner side of the base.
    body = c.part("Contents")
    rng = random.Random(5)
    for k in range(46):
        layer = 0 if k < 24 else (1 if k < 39 else 2)
        r = (0.082, 0.055, 0.028)[layer] * math.sqrt(rng.random())
        a = k * 2.4
        coin(body, ("gold", "brass", "copper", "gold")[k % 4], (r * math.cos(a), 0.019 + 0.008 * layer, r * math.sin(a)), 0.017, rng.uniform(-0.25, 0.25), a)
    for k, (x, z) in enumerate(((-0.064, 0.050), (0.070, -0.030), (0.010, -0.072))):
        body.put("resin", wk.pebble((x, 0.030, z), (0.014, 0.012, 0.012), k + 2, 0.12, 2))
    # Value trims: beads bound on the lips of the petals, riding the unfolding.
    for slot, name in TIERS:
        def beads(fn, slot=slot):
            p = Piece("stillmere", 3)
            for k in range(10):
                u = k / 10
                q, b = fn(u, 0.90), fn(u, 0.86)
                n = (fn(u + 0.004, 0.9) - fn(u - 0.004, 0.9)).cross(fn(u, 0.904) - fn(u, 0.896)).normalized()
                way = (q - b).normalized()
                # Closed: outside of the ruff; open: the inner face, which looks up.
                lift = -n * 0.012 if fn is opened else n * 0.004
                p.put(slot, wk.sweep([q - way * 0.016 + lift, q + lift * 1.15, q + way * 0.016 + lift], 0.0065, 8))
            return p

        trim = c.part(name)
        trim.piece = beads(closed)
        trim.morph(beads(opened), 0.28, 1.0)
    return c


def _interp(x, xs, ys):
    import numpy as np

    return np.interp(x, xs, ys)


# ---------------------------------------------------------------- basket
@container
def basket():
    """Stitched hide pot on bone hoops, 0.60 m: the round lid swings up on its thong hinge and
    stays; dressings, stoppered jars, frost herbs and wrapped provisions inside."""
    c = Container("floe_basket", 102)
    body = c.part("Body")
    h = 0.300
    outer = [(0.0, 0.004), (0.150, 0.004), (0.225, 0.022), (0.268, 0.085), (0.276, 0.150), (0.266, 0.225), (0.248, h)]
    inner = [(0.230, h), (0.248, 0.225), (0.256, 0.150), (0.248, 0.090), (0.210, 0.045), (0.140, 0.030), (0.0, 0.030)]
    body.put("saddle", turned(outer + [outer[-1]] + [inner[0]] + inner, 48, 4))

    def radius(y):
        return float(_interp(y, [p[1] for p in outer[1:]], [p[0] for p in outer[1:]]))

    def hoop(p, slot, y, r, thick, seed, seg=8):
        rng = random.Random(seed)
        pts = []
        for k in range(40):
            a = TAU * k / 40
            rr = r + rng.uniform(-0.0025, 0.0025)
            pts.append((rr * math.cos(a), y + 0.003 * math.sin(3 * a + seed), rr * math.sin(a)))
        p.put(slot, wk.sweep(pts, thick, seg, closed=True))

    hoop(body, "oldbone", h - 0.004, 0.258, 0.022, 3)
    out = lambda q: (q[0], 0, q[2])  # noqa: E731
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        d = V(math.cos(a), 0, math.sin(a))
        rib = [d * (radius(y) + 0.012) + V(0, y, 0) for y in (0.022, 0.070, 0.130, 0.200, 0.260, h)]
        tube(body, "oldbone", rib, lambda f: 0.016 + 0.004 * abs(f - 0.5) * 2, 8)
        body.put("oldbone", wk.pebble(rib[0], (0.020, 0.018, 0.020), k, 0.1, 2))
        for dy in (-0.034, -0.020):
            body.put("palerope", wk.torus(d * (radius(h + dy) + 0.012) + V(0, h + dy, 0), 0.020, 0.0050, "Y", 16, 6))
        for turn in (-1, 1):
            side = V(-d.z, 0, d.x) * 0.026 * turn
            tube(body, "palerope", [d * 0.262 + side + V(0, h - 0.030, 0), d * 0.283 + V(0, h - 0.004, 0), d * 0.262 - side + V(0, h + 0.020, 0)], 0.0048, 6, 10)
        # A stitched seam between every other pair of ribs.
        if k % 2 == 0:
            b = TAU * k / 6
            e = V(math.cos(b), 0, math.sin(b))
            line = [e * (radius(y) + 0.001) + V(0, y, 0) for y in (0.03, 0.08, 0.14, 0.21, 0.27)]
            stitches(body, line, out, 0.030, 0.030, "linen", 0.0026)
    # Lid: a shallow hide dome in a bone hoop, hinged at the back.
    hinge = (0, h + 0.022, -0.262)
    lid = c.part("Lid", hinge)
    top = [(0.0, h + 0.112), (0.090, h + 0.104), (0.175, h + 0.082), (0.240, h + 0.034)]
    under = [(0.232, h + 0.022), (0.175, h + 0.064), (0.090, h + 0.087), (0.0, h + 0.094)]
    lid.put("saddle", turned(top + [top[-1]] + [under[0]] + under, 48, 4))
    hoop(lid, "oldbone", h + 0.034, 0.252, 0.019, 9)

    def dome(x, z):
        return float(_interp(math.hypot(x, z), [p[0] for p in top], [p[1] for p in top]))

    for start, end in (((-0.22, -0.02), (0.21, 0.06)), ((0.02, -0.02), (-0.03, -0.22)), ((0.01, 0.03), (0.07, 0.22))):
        line = []
        for j in range(9):
            x, z = (start[i] + (end[i] - start[i]) * j / 8 for i in (0, 1))
            line.append((x, dome(x, z) + 0.001, z))
        tube(lid, "hidecord", line, 0.0028, 5)
        stitches(lid, line, lambda q: (q[0] * 0.3, 1, q[2] * 0.3), 0.034, 0.036, "linen", 0.0028)
    for start, end in (((-0.17, -0.02), (0.16, 0.05)), ((0.01, 0.0), (-0.02, -0.17))):
        line = []
        for j in range(9):
            x, z = (start[i] + (end[i] - start[i]) * j / 8 for i in (0, 1))
            line.append((x, float(_interp(math.hypot(x, z), [q[0] for q in under[::-1]], [q[1] for q in under[::-1]])) - 0.002, z))
        tube(lid, "hidecord", line, 0.0028, 5)
        stitches(lid, line, lambda q: (0, -1, 0), 0.030, 0.042, "linen", 0.0026)
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        lid.put("palerope", wk.torus((0, 0, 0), 0.022, 0.0052, "Y", 16, 6), at(0.252 * math.cos(a), h + 0.034, 0.252 * math.sin(a)) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    handle = [(-0.052, h + 0.040, 0.262), (-0.050, h + 0.040, 0.298), (0, h + 0.042, 0.322), (0.050, h + 0.040, 0.298), (0.052, h + 0.040, 0.262)]
    twisted(lid, "palerope", handle, 0.0095, 7, 50)
    lid.move(0.10, 1.0, turn=(-108, 0, 0), ease="lid")
    for x in (-0.07, 0.07):
        body.put("hidecord", wk.torus((x, h + 0.014, -0.264), 0.020, 0.0055, "X", 18, 6))
    # Contents, resting on a bed of dry grass.
    body.put("hide", wk.lathe([(0, 0.030), (0.200, 0.040), (0.238, 0.130), (0.200, 0.160), (0, 0.172)], 28, 0.004))
    rng = random.Random(12)
    for k in range(48):
        a, r = rng.uniform(0, TAU), 0.19 * math.sqrt(rng.random())
        q = V(r * math.cos(a), 0.170, r * math.sin(a))
        d = V(rng.uniform(-1, 1), 0.12, rng.uniform(-1, 1)).normalized() * 0.04
        body.put("palerope", wk.sweep([q - d, q + V(0, 0.012, 0), q + d], 0.0022, 4))
    for x, z, y1, tilt in ((0.060, -0.105, 0.342, -4), (0.150, -0.050, 0.318, -9)):
        m = at(x, y1 - 0.080, z, tilt, "Z")
        body.put("linen", binder.rolled(0.047, 2.6, 0.012, 0.160, 3), m)
        body.put("palerope", wk.torus((0, 0.018, 0), 0.048, 0.0045, "Y", 28, 6), m)
    for x, z, slot, r in ((0.035, 0.085, "rawclay", 0.060), (0.140, 0.055, "stone", 0.052)):
        jar = [(0, 0), (r * 0.8, 0), (r, r * 0.45), (r, r * 1.55), (r * 0.62, r * 2.0), (r * 0.42, r * 2.15), (r * 0.52, r * 2.35), (0, r * 2.35)]
        body.put(slot, turned(jar, 28, 3), at(x, 0.160, z))
        body.put("oak", wk.lathe([(0, 0), (r * 0.42, 0), (r * 0.48, r * 0.42), (0, r * 0.46)], 14, 0.002), at(x, 0.160 + r * 2.33, z))
        body.put("palerope", wk.torus((x, 0.160 + r * 2.1, z), r * 0.47, 0.0042, "Y", 20, 6))
    # Provisions wrapped in waxed hide, tied twice.
    for x, z, length, tilt in ((-0.135, 0.050, 0.200, 20), (-0.080, 0.110, 0.170, 8)):
        m = at(x, 0.232, z, tilt, "Z")
        body.put("canvas", wk.lathe([(0, -length / 2), (0.030, -length / 2 + 0.012), (0.043, -0.02), (0.038, length / 2 - 0.03), (0.016, length / 2), (0.026, length / 2 + 0.026), (0, length / 2 + 0.018)], 18, 0.004, wobble=0.002), m)
        for y in (-length * 0.24, length * 0.28):
            body.put("hidecord", wk.torus((0, y, 0), 0.042, 0.0042, "Y", 24, 6), m)
    for k in range(46):
        a = rng.uniform(0, TAU)
        root = V(-0.055 + 0.02 * math.cos(a), 0.165, -0.095 + 0.02 * math.sin(a))
        tip = root + V(rng.uniform(-0.085, 0.075), rng.uniform(0.11, 0.165), rng.uniform(-0.055, 0.050))
        mid = root.lerp(tip, 0.5) + V(0, 0.015, 0)
        slot = "seareed" if k % 3 else "mossreed"
        body.put(slot, wk.sweep(wk.spline([root, mid, tip], 8), lambda f: 0.0030 * (1.1 - 0.6 * f), 4))
        for j in range(3):
            q = mid.lerp(tip, j / 3)
            tuft(body, slot, q, V(rng.uniform(-1, 1), 0.8, rng.uniform(-1, 1)), 0.030, 0.0045, 0.0)
    for slot, name in TIERS:
        low = c.part(name)
        for y in (0.048, 0.205):
            hoop(low, slot, y, radius(y) + 0.028, 0.0075, 1, 8)
            for k in range(6):
                a = TAU * (k + 0.5) / 6
                d = V(math.cos(a), 0, math.sin(a))
                low.put(slot, wk.rivet(d * (radius(y) + 0.035) + V(0, y, 0), d, 0.011))
    return fit(c, 1.05, 1.0, 1.05)


# ---------------------------------------------------------------- long case
@container
def long_case():
    """Driftwood weapon case on its little sled, 1.40 m: the two front thongs drop, the lid stands
    up; a barbed harpoon and a wooden gaff lie on dry grass."""
    c = Container("floe_long_case", 103)
    body = c.part("Body")
    w, d = 1.14, 0.40
    y0, h = 0.092, 0.312
    # Sled: two runners with upturned noses, cross bearers lashed under the box.
    for z in (-0.175, 0.175):
        run = [(-0.690, 0.112, z), (-0.668, 0.060, z), (-0.610, 0.028, z), (-0.45, 0.022, z), (0, 0.022, z),
               (0.45, 0.022, z), (0.610, 0.028, z), (0.668, 0.060, z), (0.690, 0.112, z)]
        line = wk.spline(run, 60)
        body.put("driftwood", wk.sweep(line, 1.0, section=[(s * 0.028, k * 0.021) for s, k in ((-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7), (1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7))], up=[_updir(line, i) for i in range(len(line))]))
        for x in (-0.690, 0.690):
            body.put("driftwood", wk.pebble((x, 0.114, z), (0.022, 0.024, 0.030), 3, 0.06, 3))
    for x in (-0.40, 0.40):
        body.put("driftwood", binder.plank((x, 0.066, 0), (0.070, 0.050, 0.45), 5, "Z"))
        for z in (-0.175, 0.175):
            for k in (-1, 1):
                body.put("hidecord", wk.sweep([(x - 0.038, 0.090, z + k * 0.012 - 0.032), (x, 0.030, z + k * 0.012 + 0.033), (x + 0.038, 0.090, z + k * 0.012 - 0.032)], 0.0065, 6))
                body.put("hidecord", wk.torus((x + k * 0.012, 0.047, z), 0.036, 0.0058, "X", 20, 6))
    # Box of weathered planks with corner posts.
    body.put("driftwood", wk.box((0, y0 + 0.012, 0), (w - 0.03, 0.024, d - 0.03), 0.004))
    third = (h - y0) / 3
    for side in (1, -1):
        for k in range(3):
            y = y0 + third * (k + 0.5)
            body.put("driftwood", binder.plank((0, y, side * (d / 2 - 0.012)), (w - 0.02, third - 0.003, 0.026), 7 * k + side + 3, "X"))
            body.put("driftwood", binder.plank((side * (w / 2 - 0.013), y, 0), (0.026, third - 0.003, d - 0.04), 7 * k + side + 8, "Z"))
        for z in (1, -1):
            body.put("driftwood", binder.plank((side * (w / 2 - 0.006), (y0 + h) / 2, z * (d / 2 - 0.006)), (0.046, h - y0 + 0.008, 0.046), 3 + side * 2 + z))
            for y in (y0 + 0.035, h - 0.035):
                body.put("palewood", wk.rivet((side * (w / 2 - 0.006), y, z * (d / 2 + 0.017)), (0, 0, z), 0.010))
    # Lid: four boards and two end battens, hinged on the back edge.
    hinge = (0, h + 0.004, -d / 2 - 0.006)
    lid = c.part("Lid", hinge)
    for k in range(4):
        lid.put("driftwood", binder.plank((0, h + 0.024, -d / 2 + d / 8 + k * d / 4), (w - 0.01, 0.028, d / 4 - 0.003), 40 + k, "X"))
    for x in (-w / 2 + 0.020, w / 2 - 0.020):
        lid.put("driftwood", binder.plank((x, h + 0.030, 0), (0.052, 0.046, d + 0.018), 50, "Z"))
        for z in (-0.13, 0.13):
            lid.put("palewood", wk.rivet((x, h + 0.053, z), (0, 1, 0), 0.010))
    for x in (-0.36, 0.36):
        over = [(x, h + 0.006, d / 2 + 0.022), (x, h + 0.040, d / 2 + 0.010), (x, h + 0.044, d / 2 - 0.03), (x, h + 0.042, 0), (x, h + 0.044, -d / 2 + 0.03), (x, h + 0.030, -d / 2 - 0.008)]
        binder.belt(lid, over, (0, 1, 0), 0.056, 0.006, "leather")
        binder.belt(lid, [(x, h + 0.008, d / 2 - 0.01), (x, h + 0.009, 0), (x, h + 0.008, -d / 2 + 0.02)], (0, -1, 0), 0.050, 0.004, "leather")
        for z in (-0.12, 0.12):
            for dy in (0.003, 0.049):
                lid.put("hidecord", wk.box((x, h + dy, z), (0.066, 0.005, 0.016), 0.001))
    loop = [(-0.055, h + 0.030, d / 2 + 0.006), (-0.058, h + 0.040, d / 2 + 0.042), (0, h + 0.042, d / 2 + 0.066), (0.058, h + 0.040, d / 2 + 0.042), (0.055, h + 0.030, d / 2 + 0.006)]
    twisted(lid, "palerope", loop, 0.0090, 8, 50)
    # The antler toggle under the lid's front board, as on the plate.
    tube(lid, "oldbone", [(-0.47, h + 0.004, 0.155), (-0.45, h - 0.006, 0.065), (-0.452, h + 0.000, -0.02)], 0.011, 8)
    for x, z in ((-0.47, 0.155), (-0.452, -0.02)):
        lid.put("oldbone", wk.pebble((x, h, z), (0.018, 0.012, 0.018), 4, 0.1, 2))
    lid.move(0.34, 1.0, turn=(-104, 0, 0), ease="lid")
    # Front thongs: they loop over a wooden peg on the body and fall free.
    for x in (-0.36, 0.36):
        name = "ThongL" if x < 0 else "ThongR"
        thong = c.part(name, (x, 0.190, d / 2 + 0.020))
        binder.belt(thong, [(x, 0.190, d / 2 + 0.020), (x, 0.260, d / 2 + 0.024), (x, h + 0.008, d / 2 + 0.026)], (0, 0, 1), 0.050, 0.006, "leather")
        thong.put("palewood", wk.lathe([(0, -0.040), (0.011, -0.038), (0.014, 0), (0.011, 0.038), (0, 0.040)], 12, 0.001), at(x, h - 0.012, d / 2 + 0.042, 90, "Z"))
        start = 0.02 if x < 0 else 0.12
        thong.move(start, start + 0.34, turn=(148, 0, 0), ease="drop")
        binder.belt(body, [(x, y0 - 0.004, d / 2 + 0.010), (x, 0.140, d / 2 + 0.012), (x, 0.192, d / 2 + 0.010)], (0, 0, 1), 0.060, 0.006, "leather")
        for y in (0.130, 0.178):
            body.put("hidecord", wk.box((x, y, d / 2 + 0.019), (0.070, 0.016, 0.008), 0.002))
        binder.belt(body, [(x, y0, -d / 2 - 0.010), (x, h, -d / 2 - 0.010)], (0, 0, -1), 0.056, 0.006, "leather")
    # Dry grass bed.
    body.put("hide", wk.box((0, y0 + 0.055, 0), (w - 0.06, 0.070, d - 0.06), 0.02, 3))
    rng = random.Random(21)
    for k in range(420):
        q = V(rng.uniform(-0.50, 0.50), rng.uniform(y0 + 0.088, y0 + 0.115), rng.uniform(-0.13, 0.13))
        a = rng.uniform(-0.9, 0.9) + (math.pi if k % 2 else 0)
        dirn = V(math.cos(a), rng.uniform(-0.08, 0.22), math.sin(a) * 0.55).normalized() * rng.uniform(0.030, 0.055)
        if abs((q + dirn).z) > 0.165:
            dirn.z *= -1
        body.put("palerope" if k % 4 else "seareed", wk.sweep([q - dirn, q + V(0, 0.010, 0), q + dirn], lambda f: 0.0030 * (1 - 0.7 * f), 4))
    # Harpoon: shaft lying aslant, barbed head to the left.
    a, b = V(-0.33, 0.252, -0.070), V(0.50, 0.246, 0.095)
    way = (b - a).normalized()
    body.put("palewood", wk.sweep([a, a.lerp(b, 0.5), b], 0.017, 12))
    for f0, f1, slot in ((0.02, 0.20, "hidecord"), (0.60, 0.74, "blackwood"), (0.93, 0.99, "hidecord")):
        for k in range(int((f1 - f0) * (b - a).length / 0.011)):
            q = a.lerp(b, f0 + k * 0.011 / (b - a).length)
            body.put(slot, wk.torus((0, 0, 0), 0.0185, 0.0055, "Y", 16, 6), wk.aim(way, q))
    head = [(-0.008, 0.0), (0.012, 0.0), (0.014, 0.060), (0.058, 0.035), (0.046, 0.085), (0.000, 0.185), (-0.046, 0.085), (-0.058, 0.035), (-0.014, 0.060), (-0.012, 0.0)]
    side = way.cross(UP).normalized()
    frame = Matrix((side, -way, side.cross(-way))).transposed().to_4x4()
    body.put("floesteel", wk.solid(head, 0.012, 0.004, matrix=Matrix.Translation(a + way * 0.008) @ frame))
    body.put("floeiron", wk.lathe([(0, -0.030), (0.022, -0.026), (0.020, 0.030), (0, 0.034)], 14, 0.002), wk.aim(way, a + way * 0.010))
    # Gaff: a steamed wooden hook with an iron point, its grip crossing the harpoon from above.
    hook = [(0.445, 0.268, -0.085), (0.385, 0.270, 0.000), (0.330, 0.276, 0.075), (0.318, 0.276, 0.125)]
    tube(body, "palewood", [(0.335, 0.262, 0.130), (0.415, 0.262, -0.035), (0.470, 0.262, -0.110), (0.455, 0.262, -0.145), (0.385, 0.262, -0.150), (0.300, 0.262, -0.120)], lambda f: 0.019 - 0.008 * f, 10, 40)
    body.put("floeiron", wk.lathe([(0, 0), (0.012, 0), (0.009, 0.035), (0, 0.080)], 10, 0.001), wk.aim((-0.94, 0, 0.34), (0.308, 0.262, -0.123)))
    tube(body, "palewood", [(0.338, 0.264, 0.128), (hook[2][0] - 0.01, 0.262, 0.140), (0.300, 0.258, 0.150)], 0.019, 10)
    for k in range(9):
        q = V(0.340, 0.262, 0.122).lerp(V(0.384, 0.262, 0.028), k / 8)
        body.put("hidecord", wk.torus((0, 0, 0), 0.020, 0.0055, "Y", 16, 6), wk.aim((-0.42, 0, 0.9), q))
    for slot, name in TIERS:
        low = c.part(name)
        for x in (-w / 2 + 0.045, w / 2 - 0.045):
            for z in (-1, 1):
                for y in (y0 + 0.022, h - 0.022):
                    low.put(slot, wk.box((x, y, z * (d / 2 + 0.005)), (0.085, 0.032, 0.008), 0.002))
                    low.put(slot, wk.box((math.copysign(w / 2 + 0.012, x), y, z * (d / 2 - 0.040)), (0.008, 0.032, 0.088), 0.002))
                    for dx in (-0.025, 0.020):
                        low.put(slot, wk.rivet((x + dx, y, z * (d / 2 + 0.010)), (0, 0, z), 0.0065))
        for y in (y0 + 0.010,):
            for z in (-1, 1):
                low.put(slot, wk.box((0, y, z * (d / 2 + 0.004)), (0.60, 0.018, 0.006), 0.002))
    return fit(c, 0.986, 1.08)


def _updir(line, i):
    a, b = Vector(line[max(i - 1, 0)]), Vector(line[min(i + 1, len(line) - 1)])
    t = (b - a).normalized()
    n = V(0, 0, 1).cross(t)
    return n if n.y >= 0 else -n


# ---------------------------------------------------------------- trunk
@container
def trunk():
    """Winter-clothes trunk, 0.90 m: hide-grey body and domed lid in a frame of antler; the two
    antler claws flip up, then the lid rises and stays."""
    c = Container("floe_trunk", 104)
    body = c.part("Body")
    w, h, d = 0.84, 0.290, 0.500
    hw, hd = w / 2, d / 2
    body.put("driftwood", wk.box((0, 0.040, 0), (w - 0.03, 0.045, d - 0.03), 0.012, 3))
    for s in (1, -1):
        body.put("driftwood", wk.box((0, h / 2 + 0.012, s * (hd - 0.018)), (w - 0.01, h - 0.035, 0.032), 0.012, 3))
        body.put("driftwood", wk.box((s * (hw - 0.018), h / 2 + 0.012, 0), (0.032, h - 0.035, d - 0.05), 0.012, 3))
        stitches(body, [(-hw + 0.04, h - 0.055, s * (hd - 0.002)), (0, h - 0.060, s * (hd - 0.002)), (hw - 0.04, h - 0.055, s * (hd - 0.002))], lambda q, s=s: (0, 0, s), 0.022, 0.040)
        stitches(body, [(s * (hw - 0.002), h - 0.055, -hd + 0.04), (s * (hw - 0.002), h - 0.060, hd - 0.04)], lambda q, s=s: (s, 0, 0), 0.022, 0.040)

    def antler(p, points, r, seed, tip=0.45, n=28):
        p.put("oldbone", wk.sweep(wk.spline(points, n), lambda f: r * (1 - (1 - tip) * abs(2 * f - 1) ** 2), 9))

    # Frame: rims, and a curved tine at every corner.
    for s in (1, -1):
        antler(body, [(-hw - 0.006, h - 0.014, s * (hd + 0.004)), (0, h - 0.020, s * (hd + 0.008)), (hw + 0.006, h - 0.014, s * (hd + 0.004))], 0.018, 1, 0.8)
        antler(body, [(-hw, 0.038, s * (hd + 0.002)), (0, 0.030, s * (hd + 0.006)), (hw, 0.038, s * (hd + 0.002))], 0.018, 2, 0.8)
        antler(body, [(s * (hw + 0.004), h - 0.014, -hd), (s * (hw + 0.008), h - 0.020, 0), (s * (hw + 0.004), h - 0.014, hd)], 0.018, 3, 0.8, 18)
        antler(body, [(s * (hw + 0.002), 0.038, -hd), (s * (hw + 0.006), 0.030, 0), (s * (hw + 0.002), 0.038, hd)], 0.018, 4, 0.8, 18)
        for z in (1, -1):
            antler(body, [(s * (hw - 0.020), h, z * (hd + 0.002)), (s * (hw + 0.016), h - 0.080, z * (hd + 0.016)), (s * (hw + 0.020), 0.110, z * (hd + 0.018)), (s * (hw - 0.010), 0.030, z * (hd + 0.014)), (s * (hw - 0.090), 0.014, z * (hd + 0.006))], 0.026, 5, 0.35)
        # Forked tine sweeping along the foot of the front.
        antler(body, [(s * (hw - 0.010), 0.200, hd + 0.022), (s * (hw - 0.045), 0.100, hd + 0.026), (s * (hw - 0.130), 0.056, hd + 0.022), (s * (hw - 0.245), 0.070, hd + 0.014)], 0.019, 6, 0.25)
        antler(body, [(s * (hw - 0.060), 0.085, hd + 0.024), (s * (hw - 0.085), 0.125, hd + 0.028), (s * (hw - 0.085), 0.170, hd + 0.022)], 0.012, 7, 0.3, 14)
    # Brown straps round the body, pegged.
    for x in (-0.135, 0.230):
        binder.belt(body, [(x, 0.014, hd + 0.016), (x, 0.14, hd + 0.014), (x, h - 0.012, hd + 0.022)], (0, 0, 1), 0.058, 0.006, "leather")
        binder.belt(body, [(x, 0.014, -hd - 0.016), (x, h - 0.012, -hd - 0.022)], (0, 0, -1), 0.058, 0.006, "leather")
        for y in (0.075, 0.215):
            body.put("oak", wk.rivet((x, y, hd + 0.022), (0, 0, 1), 0.011))
    # The domed lid.
    hinge = (0, h + 0.012, -hd - 0.010)
    lid = c.part("Lid", hinge)
    H = 0.185

    def dome(a, r=0.0):
        s = max(0.0, math.sin(a)) ** 0.72
        return h + 0.012 + (H + r) * s, (hd + r) * math.cos(a)

    lid.put("driftwood", surface(lambda u, v: (-hw + w * u, *dome(math.pi * v)), 10, 28, 0.016))
    for s in (1, -1):
        ring = [dome(math.pi * j / 28, -0.008) for j in range(29)]
        lid.put("driftwood", wk.solid([(z, y - h) for y, z in ring], 0.026, 0.004), at(s * (hw - 0.010), h, 0, -90))
        antler(lid, [(s * (hw + 0.004), *dome(math.pi * j / 10, 0.006)) for j in range(11)], 0.022, 8, 0.75, 40)
        antler(lid, [(s * (hw + 0.004), h + 0.020, -hd), (s * (hw + 0.004), h + 0.020, 0), (s * (hw + 0.004), h + 0.020, hd)], 0.015, 9, 0.85, 14)
        antler(lid, [(s * (0.245 + 0.015 * j / 10), *dome(math.pi * j / 10, 0.010)) for j in range(11)], 0.015, 10, 0.8, 40)
        antler(lid, [(-hw, h + 0.022, s * (hd + 0.004)), (0, h + 0.016, s * (hd + 0.008)), (hw, h + 0.022, s * (hd + 0.004))], 0.016, 11, 0.8)
        for k in range(4):
            x = s * 0.33
            stitches(lid, [(x, *dome(math.pi * (0.16 + 0.17 * k), 0.001)), (x, *dome(math.pi * (0.26 + 0.17 * k), 0.001))], lambda q: (0, q[1] - h, q[2]), 0.026, 0.040)
    binder.belt(lid, [(0.010, *dome(math.pi * j / 24, 0.004)) for j in range(25)], lambda q: (0, q[1] - h, q[2]), 0.085, 0.008, "leather")
    stitches(lid, [(-0.245, *dome(math.pi * 0.28, 0.001)), (0, *dome(math.pi * 0.27, 0.002)), (0.235, *dome(math.pi * 0.28, 0.001))], lambda q: (0, q[1] - h, q[2]), 0.022, 0.040)
    for x in (-0.11, 0.11):
        lid.put("hidecord", wk.torus((x, h + 0.014, -hd - 0.012), 0.016, 0.0065, "X", 16, 6))
    lid.move(0.34, 1.0, turn=(-102, 0, 0), ease="lid")
    # Antler claws: three tines lashed to the front of the lid, hooking over the body's rim.
    for x in (-0.255, 0.255):
        name = "ClawL" if x < 0 else "ClawR"
        y, z = dome(0.30, 0.030)
        claw = c.part(name, (x, y, z), "Lid")
        antler(claw, [(x, y + 0.014, z - 0.006), (x, y - 0.040, z + 0.022), (x, h - 0.030, hd + 0.046), (x, h - 0.082, hd + 0.030)], 0.016, 12, 0.3, 22)
        for side in (-1, 1):
            antler(claw, [(x, y - 0.026, z + 0.016), (x + side * 0.040, y - 0.028, z + 0.030), (x + side * 0.054, y + 0.024, z + 0.020)], 0.0115, 13, 0.25, 14)
        for dy in (-0.010, 0.006):
            claw.put("hidecord", wk.torus((x, y - 0.014 + dy, z + 0.012 - dy * 0.4), 0.019, 0.006, "Y", 18, 6))
        start = 0.0 if x < 0 else 0.07
        claw.move(start, start + 0.30, turn=(-128, 0, 0))
        claw.move(0.50, 0.95, turn=(88, 0, 0), ease="drop")
    # Folded winter clothes, on a lining that lifts them towards the rim.
    body.put("hide", wk.box((0, 0.120, 0), (w - 0.07, 0.115, d - 0.07), 0.02, 3))
    heap = Piece("stillmere", 3)
    folded(heap, "oxblood", (-0.205, 0.185, 0.030), (0.340, 0.070, 0.370), 2)
    folded(heap, "navycloth", (-0.200, 0.268, -0.040), (0.360, 0.095, 0.320), 3, 3)
    fur_edge(heap, "greyfur", [(-0.040, 0.300, -0.19), (-0.030, 0.308, 0), (-0.040, 0.300, 0.175)], (0.5, 0.45, 0), 34, 0.040, 0.011, 4)
    fur_edge(heap, "greyfur", [(-0.042, 0.268, -0.18), (-0.034, 0.270, 0), (-0.042, 0.268, 0.190)], (0.55, 0.05, 0.1), 34, 0.038, 0.011, 5)
    stitches(heap, [(-0.345, 0.317, 0.05), (-0.20, 0.318, 0.065), (-0.075, 0.317, 0.05)], lambda q: (0, 1, 0), 0.016, 0.030, "linen")
    folded(heap, "waxed", (0.070, 0.168, 0.110), (0.185, 0.050, 0.200), 5, -6)
    folded(heap, "tealrag", (0.072, 0.220, 0.055), (0.200, 0.058, 0.300), 6, 4)
    folded(heap, "linen", (0.075, 0.280, 0.015), (0.190, 0.064, 0.280), 7, -5)
    fur_edge(heap, "greyfur", [(-0.005, 0.292, 0.155), (0.075, 0.300, 0.160), (0.160, 0.292, 0.148)], (0, 0.2, 0.7), 22, 0.028, 0.0095, 6)
    fur_edge(heap, "greyfur", [(0.170, 0.282, -0.10), (0.172, 0.290, 0.02), (0.170, 0.282, 0.14)], (0.7, 0.2, 0), 20, 0.024, 0.009, 8)
    folded(heap, "navyhide", (0.290, 0.165, -0.040), (0.200, 0.060, 0.330), 8)
    # A pair of mittens with fur cuffs.
    for k, (x, y, z, turn, seed) in enumerate(((0.262, 0.238, 0.070, -38, 9), (0.300, 0.305, -0.040, 26, 11))):
        m = at(x, y, z, turn)
        q = Piece("stillmere", seed)
        q.put("navycloth", binder.soft_box((0, 0, 0.022), (0.125, 0.074, 0.165), 2.6, 0.0, seed, 16, 28))
        tube(q, "navycloth", [(-0.040, 0.004, 0.015), (-0.076, 0.012, 0.050), (-0.072, 0.012, 0.085)], lambda f: 0.026 - 0.006 * f, 10)
        q.put("navycloth", wk.pebble((-0.072, 0.012, 0.085), (0.021, 0.020, 0.022), 1, 0.03, 2))
        q.put("waxed", wk.torus((0, 0, -0.055), 0.048, 0.013, "Z", 28, 8))
        q.put("greyfur", wk.sweep([(0, 0, -0.064), (0, 0, -0.095)], 0.050, 16))
        for j in range(30):
            a = TAU * j / 30
            tuft(q, "greyfur", (0.046 * math.cos(a), 0.038 * math.sin(a), -0.082 - 0.008 * (j % 2)), (math.cos(a) * 0.6, math.sin(a) * 0.4 + 0.15, -0.5), 0.022, 0.009, 0.0)
        heap.take(q, m)
    body.take(heap, Matrix.Translation((0, 0.026, 0)))
    for slot, name in TIERS:
        low = c.part(name)
        for x in (-0.135, 0.230):
            for y in (0.105, 0.180):
                low.put(slot, wk.box((x, y, hd + 0.026), (0.074, 0.028, 0.008), 0.002))
                for dx in (-0.025, 0.025):
                    low.put(slot, wk.rivet((x + dx, y, hd + 0.030), (0, 0, 1), 0.0065))
        for s in (1, -1):
            for y in (0.085, 0.220):
                low.put(slot, wk.box((s * (hw + 0.002), y, 0), (0.008, 0.030, d - 0.09), 0.002))
                for k in (-1, 0, 1):
                    low.put(slot, wk.rivet((s * (hw + 0.006), y, k * 0.15), (s, 0, 0), 0.0075))
            for z in (1, -1):
                for y in (0.096, 0.130):
                    low.put(slot, wk.torus((s * (hw + 0.019), y, z * (hd + 0.017)), 0.0265, 0.0065, "Y", 12, 4))
    return fit(c, 0.957)


# ---------------------------------------------------------------- casket
@container
def casket():
    """Round carved casket, 0.25 m, with teal inlays: the clasp turns half round, the lid rises on
    its back hinge and stays; a carved seal pup, ribboned letters and a frost sprig inside."""
    c = Container("floe_casket", 105)
    body = c.part("Body")
    R, h = 0.116, 0.084
    wall = [(0.0, 0.0), (0.103, 0.0), (0.103, 0.0), (0.113, 0.006), (R, 0.014), (R + 0.001, 0.045), (R, 0.074), (R + 0.005, 0.077), (R + 0.005, 0.077), (R + 0.004, h), (R + 0.004, h),
            (R - 0.012, h), (R - 0.012, h), (R - 0.013, 0.016), (R - 0.013, 0.016), (0.0, 0.014)]
    body.put("oldbone", turned(wall, 56, 3))

    def circle(p, slot, y, r, thick, seg=6):
        p.put(slot, wk.torus((0, y, 0), r, thick, "Y", 64, seg))

    def wave(p, slot, y, r, amp, count, thick, phase=0.0):
        pts = []
        for k in range(120):
            a = TAU * k / 120
            pts.append((r * math.cos(a), y + amp * (1 - 2 * abs(math.sin(count * a / 2 + phase))) , r * math.sin(a)))
        p.put(slot, wk.sweep(pts, thick, 5, closed=True))

    circle(body, "trace_floe", 0.064, R + 0.0006, 0.0021)
    circle(body, "trace_floe", 0.024, R + 0.0006, 0.0018)
    for y in (0.0705, 0.0565, 0.014):
        circle(body, "oldbone", y, R + 0.0012, 0.0023)
    wave(body, "palewood", 0.045, R + 0.0009, 0.0075, 14, 0.0017)
    wave(body, "oldbone", 0.035, R + 0.0009, 0.0055, 14, 0.0016, 0.5)
    hinge = (0, h + 0.003, -R - 0.006)
    lid = c.part("Lid", hinge)
    rim = [(R + 0.005, h + 0.001), (R + 0.006, h + 0.022), (R + 0.001, h + 0.028), (R - 0.008, h + 0.030)]
    top = [(R - 0.022, h + 0.040), (0.050, h + 0.052), (0.0, h + 0.055)]
    under = [(0.0, h + 0.046), (0.050, h + 0.043), (R - 0.016, h + 0.030), (R - 0.012, h + 0.001)]
    lid.put("oldbone", turned([(R - 0.012, h + 0.001), rim[0], rim[0]] + rim + [rim[-1]] + top + [top[-1]] + under + [under[-1]], 56, 3))
    circle(lid, "trace_floe", h + 0.012, R + 0.0062, 0.0020)
    circle(lid, "oldbone", h + 0.023, R + 0.0060, 0.0026)
    circle(lid, "oldbone", h + 0.0305, R - 0.008, 0.0030)
    circle(lid, "palewood", h + 0.047, 0.068, 0.0022)
    wave(lid, "trace_floe", h + 0.0435, 0.0855, 0.0022, 10, 0.0014)
    # The wave carved inside the lid, seen when it stands.
    wave(lid, "trace_floe", h + 0.0395, 0.066, 0.0028, 7, 0.0014, 0.3)
    tube(lid, "oldbone", [(-0.092, h + 0.024, -0.064), (-0.122, h + 0.040, -0.082), (-0.140, h + 0.066, -0.078)], lambda f: 0.0095 * (1 - 0.75 * f), 8)
    for x in (-0.030, 0.030):
        body.put("oldbone", wk.lathe([(0, -0.013), (0.0085, -0.012), (0.0085, 0.012), (0, 0.013)], 12, 0.001), at(x, h + 0.002, -R - 0.007, 90, "Z"))
    lid.move(0.34, 1.0, turn=(-106, 0, 0), ease="lid")
    # The clasp: a carved peg over the seam, turning on the body.
    z = R + 0.009
    clasp = c.part("Clasp", (0, 0.063, z))
    diamond = [(0, -0.030), (0.022, 0.0), (0, 0.030), (-0.022, 0.0)]
    clasp.put("oldbone", wk.solid(diamond, 0.010, 0.0025), at(0, 0.063, z))
    clasp.put("trace_floe", wk.solid([(x * 0.5, y * 0.55) for x, y in diamond], 0.006, 0.002), at(0, 0.063, z + 0.007))
    tube(clasp, "oldbone", [(0, 0.080, z + 0.002), (0, 0.096, z + 0.006), (0, 0.106, z + 0.004)], 0.0080, 8)
    clasp.put("oldbone", wk.pebble((0, 0.107, z + 0.004), (0.012, 0.009, 0.009), 2, 0.06, 2))
    clasp.move(0.0, 0.36, turn=(0, 0, 180))
    # Navy cloth lining, folded scarf at the front.
    body.put("navycloth", wk.lathe([(0, 0.014), (0.100, 0.016), (0.102, 0.058), (0.088, 0.070), (0.050, 0.064), (0, 0.066)], 40, 0.004, wobble=0.0018))
    folded(body, "navyhide", (0.040, 0.076, 0.058), (0.070, 0.018, 0.048), 3, 24)
    for k in range(7):
        a = 0.5 + TAU * k / 7
        body.put("navycloth", binder.soft_box((0, 0, 0), (0.058, 0.026, 0.036), 3, 0.1, k, 10, 18), at(0.072 * math.cos(a), 0.066, 0.072 * math.sin(a), -math.degrees(a) + 90))
    # The seal pup, a toy carved in pale wood.
    pup = Piece("stillmere", 4)
    belly = wk.spline([(0.030, 0.008, -0.030), (0.012, 0.012, -0.004), (-0.004, 0.022, 0.012), (-0.008, 0.042, 0.020)], 18)
    pup.put("limewood", wk.sweep(belly, lambda f: 0.007 + 0.016 * math.sin(math.pi * min(1.0, f * 0.8 + 0.12)), 14))
    pup.put("limewood", wk.pebble((-0.008, 0.048, 0.022), (0.0185, 0.0175, 0.018), 1, 0.02, 3))
    pup.put("limewood", wk.pebble((-0.008, 0.043, 0.037), (0.0105, 0.0085, 0.009), 2, 0.02, 3))
    for s in (-1, 1):
        pup.put("pitch", wk.pebble((-0.008 + s * 0.0085, 0.053, 0.0375), (0.0028, 0.0032, 0.0026), 3, 0.0, 2))
        tube(pup, "limewood", [(-0.004 + s * 0.016, 0.022, 0.012), (-0.004 + s * 0.028, 0.008, 0.026), (-0.004 + s * 0.036, 0.004, 0.038)], lambda f: 0.0075 * (1 - 0.4 * f), 8)
        tube(pup, "limewood", [(0.030, 0.008, -0.030), (0.036 + s * 0.008, 0.006, -0.042), (0.040 + s * 0.016, 0.006, -0.048)], lambda f: 0.0065 * (1 - 0.3 * f), 8)
    pup.put("pitch", wk.pebble((-0.008, 0.046, 0.046), (0.0036, 0.0028, 0.0026), 3, 0.0, 2))
    body.take(pup, at(-0.040, 0.057, 0.014, 8))
    letters = Piece("stillmere", 5)
    for k, (dx, tilt) in enumerate(((0.000, 0), (0.006, 5), (-0.003, -6))):
        letters.put("parchment", wk.box((dx, 0.0, -0.007 * k), (0.066, 0.066 - 0.004 * k, 0.005), 0.001), Matrix.Rotation(math.radians(tilt), 4, "Z"))
    letters.put("tealrag", wk.box((-0.004, -0.004, -0.0055), (0.009, 0.070, 0.022), 0.001))
    letters.put("tealrag", wk.box((0.0, -0.006, -0.0055), (0.074, 0.008, 0.022), 0.001))
    for s in (-1, 1):
        tube(letters, "tealrag", [(-0.004, -0.006, 0.008), (-0.004 + s * 0.018, 0.006, 0.010), (-0.004 + s * 0.008, -0.008, 0.009)], 0.0026, 6)
        tube(letters, "tealrag", [(-0.004, -0.006, 0.008), (-0.004 + s * 0.010, -0.022, 0.011), (-0.004 + s * 0.014, -0.032, 0.008)], 0.0023, 6)
    body.take(letters, at(0.032, 0.092, -0.010, -12) @ Matrix.Rotation(math.radians(-24), 4, "X"))
    rng = random.Random(3)
    for k in range(16):
        root = V(-0.006, 0.066, -0.060)
        tip = root + V(rng.uniform(-0.032, 0.028), rng.uniform(0.030, 0.052), rng.uniform(-0.012, 0.022))
        body.put("seareed" if k % 3 else "mossreed", wk.sweep([root, root.lerp(tip, 0.5) + V(0, 0.006, 0), tip], 0.0013, 4))
        tuft(body, "seareed", tip - V(0, 0.008, 0), (rng.uniform(-1, 1), 0.6, rng.uniform(-1, 1)), 0.012, 0.0026, 0.0)
    for slot, name in TIERS:
        low = c.part(name)
        circle(low, slot, 0.006, 0.1145, 0.0042, 8)
        circle(low, slot, 0.0785, R + 0.0055, 0.0032, 8)
        for k in range(6):
            a = TAU * (k + 0.5) / 6 + math.pi / 2
            n = V(math.cos(a), 0, math.sin(a))
            low.put(slot, wk.box((0, 0, 0), (0.008, 0.066, 0.014), 0.002), at(*(n * (R + 0.003) + V(0, 0.043, 0)), -math.degrees(a)))
            for y in (0.022, 0.064):
                low.put(slot, wk.rivet(n * (R + 0.007) + V(0, y, 0), n, 0.0048))
    return fit(c, 0.94, 1.0, 0.94)


# ---------------------------------------------------------------- page case
@container
def page_case():
    """Hide scroll tube, 0.60 m upright, in carved bone collars: the navy wax seal cracks, the cap
    lifts off and is set down beside, the rolls slide up."""
    c = Container("floe_page_case", 106, seconds=1.8)
    body = c.part("Body")
    R = 0.108
    tubing = [(0.0, 0.010), (R, 0.010), (R, 0.010), (R + 0.002, 0.230), (R, 0.450), (R, 0.450), (R - 0.012, 0.450), (R - 0.012, 0.450), (R - 0.012, 0.030), (R - 0.012, 0.030), (0.0, 0.030)]
    body.put("saddle", turned(tubing, 40, 3))

    def collar(p, y0, y1, r):
        prof = [(R - 0.002, y0), (r - 0.006, y0), (r, y0 + 0.008), (r, y1 - 0.008), (r - 0.006, y1), (R - 0.002, y1)]
        p.put("oldbone", wk.lathe(prof, 40, 0.0025))

    def carve(p, y, r, count, amp):
        pts = []
        for k in range(100):
            a = TAU * k / 100
            pts.append((r * math.cos(a), y + amp * (abs(math.sin(count * a / 2)) - 0.5), r * math.sin(a)))
        p.put("palewood", wk.sweep(pts, 0.0024, 5, closed=True))

    collar(body, 0.000, 0.072, R + 0.015)
    collar(body, 0.424, 0.450, R + 0.011)
    for y, amp in ((0.026, 0.020), (0.050, 0.014)):
        carve(body, y, R + 0.0152, 9, amp)
    front = lambda q: (q[0], 0, q[2])  # noqa: E731
    a = math.radians(62)
    seam = [((R + 0.002) * math.cos(a), y, (R + 0.002) * math.sin(a)) for y in (0.078, 0.23, 0.382)]
    tube(body, "hidecord", seam, 0.0026, 5)
    stitches(body, seam, front, 0.026, 0.026, "hidecord", 0.0024)
    body.put("hidecord", wk.box((0, 0, 0), (0.046, 0.026, 0.008), 0.002), at((R + 0.004) * math.cos(a), 0.255, (R + 0.004) * math.sin(a), 90 - 62))
    body.put("palewood", wk.lathe([(0, -0.026), (0.008, -0.024), (0.009, 0.024), (0, 0.026)], 10, 0.001), at((R + 0.012) * math.cos(a), 0.255, (R + 0.012) * math.sin(a)))
    # Carrying strap on both flanks, through two rings.
    for s in (1, -1):
        for y in (0.350, 0.085):
            body.put("oldbone", wk.torus((s * (R + 0.024), y, 0), 0.022, 0.0065, "Z", 22, 8))
            body.put("hidecord", wk.box((s * (R + 0.008), y, 0), (0.020, 0.030, 0.042), 0.003))
        path = [(s * (R + 0.026), 0.352, 0.004), (s * (R + 0.058), 0.330, 0.030), (s * (R + 0.080), 0.220, 0.066),
                (s * (R + 0.076), 0.090, 0.074), (s * (R + 0.050), 0.040, 0.060), (s * (R + 0.026), 0.084, 0.006)]
        binder.belt(body, path, (s * 0.8, 0.15, 0.55), 0.036, 0.006, "leather")
    # Rolls inside, then sliding up.
    scrolls = c.part("Scrolls")
    for k, (x, z, length, r) in enumerate(((-0.040, -0.014, 0.385, 0.036), (0.036, -0.036, 0.400, 0.030), (0.020, 0.040, 0.365, 0.033), (-0.028, 0.050, 0.330, 0.024))):
        m = at(x, 0.052 + length / 2, z, (3.0, -2.4, -3.0, 2.0)[k], "Z")
        scrolls.put("parchment", binder.rolled(r, 3.2, 0.0052, length, 3 + k), m)
        scrolls.put("palewood", wk.lathe([(0, -length / 2 - 0.006), (0.008, -length / 2 - 0.004), (0.008, length / 2 + 0.012), (0, length / 2 + 0.016)], 10, 0.001), m)
        if k % 2 == 0:
            scrolls.put("hidecord", wk.torus((0, length * 0.33, 0), r * 1.06, 0.004, "Y", 24, 6), m)
    scrolls.move(0.66, 0.96, shift=(0, 0.135, 0), ease="lid")
    # The cap: hide dome in a bone collar, teal line under it.
    cap = c.part("Cap", (0, 0.452, 0))
    collar(cap, 0.452, 0.502, R + 0.020)
    carve(cap, 0.466, R + 0.0202, 9, 0.016)
    carve(cap, 0.485, R + 0.0202, 9, 0.010)
    dome = [(R + 0.010, 0.496), (R + 0.006, 0.522), (0.092, 0.556), (0.052, 0.582), (0.0, 0.592)]
    under = [(0.0, 0.572), (0.060, 0.562), (R - 0.008, 0.520), (R - 0.004, 0.454), (R + 0.004, 0.452)]
    cap.put("saddle", turned(dome + [dome[-1]] + under, 40, 4))
    cap.put("trace_floe", wk.torus((0, 0.502, 0), R + 0.011, 0.0034, "Y", 64, 6))
    stitches(cap, [(-0.085 * math.sin(0.9), 0.558, -0.085 * math.cos(0.9)), (0, 0.591, 0), (0.085 * math.sin(0.9), 0.558, 0.085 * math.cos(0.9))], lambda q: (q[0], 0.1, q[2]), 0.018, 0.024)
    cap.move(0.22, 0.44, shift=(0, 0.170, 0))
    cap.move(0.38, 0.70, shift=(0.340, 0, 0.080), turn=(0, 0, -12))
    cap.move(0.62, 0.90, shift=(0, -0.622, 0), turn=(0, 0, 12), ease="drop")
    cap.move(0.90, 0.95, shift=(0, 0.012, 0))
    cap.move(0.95, 1.0, shift=(0, -0.012, 0), ease="drop")
    # Navy wax seal on the front of the dome, cracking in two.
    normal = V(0, 0.55, 0.84).normalized()
    centre = V(0, 0.548, 0.098)
    face = wk.aim(normal, centre)
    for s, name in ((-1, "SealL"), (1, "SealR")):
        half = c.part(name, tuple(centre), "Cap")
        outline = []
        for k in range(17):
            t = -math.pi / 2 + math.pi * k / 16
            r = 0.043 * (1 + 0.07 * math.sin(7 * t * s + 1))
            outline.append((s * r * math.cos(t), r * math.sin(t)))
        jag = [(s * 0.0012, 0.024), (-s * 0.004 if s > 0 else s * 0.004, 0.006), (s * 0.0012, -0.012), (s * 0.003, -0.028)]
        outline += jag
        if s < 0:
            outline = outline[::-1]
        flat = face @ Matrix.Rotation(-math.pi / 2, 4, "X")
        half.put("navyscale", wk.solid(outline, 0.012, 0.004), flat @ Matrix.Translation((0, 0, 0.006)))
        arc = [(s * 0.027 * math.cos(t), 0.027 * math.sin(t), 0.0125) for t in [-1.35 + 2.7 * k / 12 for k in range(13)]]
        half.put("navyscale", wk.sweep(arc, 0.0030, 6), flat)
        for ang in (0.0, 0.9, -0.9):
            half.put("navyscale", wk.sweep([(s * 0.004, 0.0, 0.0125), (s * 0.019 * math.cos(ang), 0.019 * math.sin(ang), 0.0125)], 0.0024, 6), flat)
        half.move(0.02, 0.20, shift=(s * 0.011, -0.004, 0.002), turn=(0, 0, -s * 9), ease="lid")
    for slot, name in TIERS:
        low = c.part(name)
        for y in (0.010, 0.066, 0.430, 0.444):
            low.put(slot, wk.torus((0, y, 0), R + 0.0155, 0.0048, "Y", 48, 8))
        for k in range(7):
            b = TAU * k / 7 + 0.2
            n = V(math.cos(b), 0, math.sin(b))
            low.put(slot, wk.rivet(n * (R + 0.017) + V(0, 0.037, 0), n, 0.0068))
    return c


# ---------------------------------------------------------------- cache
@container
def cache():
    """A fur-draped chest frozen in a block of ice (plate 12), 1.25 x 1.0 m. Wren's grease lamp
    melts it: the block slumps into a puddle, the chest settles on its pelt and opens. Origin: on
    the ground where the chest rests once the ice is gone."""
    c = Container("floe_cache", 107, seconds=4.0)
    melt = (0.06, 0.70)
    HX, HZ, TOP, STEP = 0.56, 0.47, 0.98, 0.190
    # (v, half-x, half-z, height): top centre, shoulder, wall, the step and its foot.
    keys = [(0.00, 0.002, 0.002, TOP), (0.20, 0.50, 0.41, TOP - 0.004), (0.25, HX, HZ, TOP - 0.035),
            (0.50, HX + 0.012, HZ + 0.010, 0.60), (0.70, HX + 0.020, HZ + 0.020, STEP + 0.035),
            (0.74, HX + 0.050, HZ + 0.085, STEP), (0.82, HX + 0.095, HZ + 0.170, STEP - 0.012),
            (0.87, HX + 0.110, HZ + 0.185, STEP - 0.050), (1.00, HX + 0.125, HZ + 0.200, 0.004)]
    vs = [k[0] for k in keys]

    def noise(a, v):
        return 0.55 * math.sin(3 * a + 9 * v) + 0.30 * math.sin(7 * a - 14 * v + 1.3) + 0.25 * math.sin(13 * a + 23 * v + 2)

    def frozen(u, v):
        a = TAU * u
        hx, hz, y = (float(_interp(v, vs, [k[i] for k in keys])) for i in (1, 2, 3))
        x, z = superring(a, hx, hz, 9.0)
        rough = 0.016 * noise(a, v) * min(1.0, v * 5) * min(1.0, (1 - v) * 8)
        return V(x * (1 + rough), y + 0.010 * noise(a + 2, v * 1.7) * min(1.0, (1 - v) * 8), z * (1 + rough))

    def melted(u, v):
        a = TAU * u
        r = 0.66 + 0.24 * v + 0.05 * math.sin(3 * a + 1) * v + 0.03 * math.sin(8 * a) * v
        return V(r * math.cos(a), 0.008 + 0.014 * math.sin(math.pi * v) * (1 + 0.4 * math.sin(5 * a)), r * 0.88 * math.sin(a))

    def ice(fn, open_):
        p = Piece("stillmere", 6)
        p.put("clearice", surface(fn, 56, 32, 0.006 if open_ else 0.012, ring=True))
        # Bright broken edges and cracks, frozen white-blue.
        edge = lambda pts, r: p.put("ice", wk.sweep(pts, r, 5))  # noqa: E731
        edge([fn(k / 56, 0.235) for k in range(57)], 0.0012 if open_ else 0.011)
        edge([fn(k / 56, 0.80) for k in range(57)], 0.0012 if open_ else 0.009)
        for u in (0.125, 0.375, 0.625, 0.875):
            edge([fn(u, 0.24 + 0.46 * j / 12) for j in range(13)], 0.0008 if open_ else 0.008)
        rng = random.Random(31)
        for k in range(20):
            u, v = rng.random(), rng.uniform(0.0, 0.66) if k > 6 else rng.uniform(0.0, 0.18)
            du, pts = rng.uniform(-0.06, 0.06), []
            for j in range(9):
                pts.append(fn(u + du * j / 8 + rng.uniform(-0.008, 0.008), v + 0.16 * j / 8) * 1.0)
            p.put("ice", wk.sweep(pts, lambda f: (0.0006 if open_ else 0.0046) * (1 - 0.8 * f), 4))
        # Icicles under the shoulder and under the step.
        for k in range(44):
            upper = k < 28
            u = (k + rng.uniform(-0.3, 0.3)) / (28 if upper else 16)
            v = 0.262 if upper else 0.845
            length = rng.uniform(0.05, 0.17) if upper else rng.uniform(0.04, 0.09)
            q = fn(u, v)
            out = V(q.x, 0, q.z).normalized() * 0.012
            if open_:
                # Same spot of the skin as when frozen, so that each one rides it down.
                length, r = 0.004, 0.001
            else:
                r = 0.017 * (0.6 + length * 3)
            base = q + out
            p.put("ice", wk.sweep([base, base + V(0, -length * 0.5, 0), base + V(0, -length, 0)], lambda f, r=r: r * (1 - 0.95 * f), 6))
        return p

    block = c.part("Ice")
    block.piece = ice(frozen, False)
    block.morph(ice(melted, True), *melt)
    # The pelt under everything.
    pelt = c.part("Pelt")
    def fleece(u, v):
        a = TAU * u
        r = 0.002 + v * (1 + 0.10 * math.sin(5 * a + 1) * v + 0.06 * math.sin(11 * a) * v)
        return (0.60 * r * math.cos(-a), 0.013 - 0.008 * v ** 3, 0.50 * r * math.sin(-a))

    pelt.put("greyfur", surface(fleece, 44, 6, 0.005, ring=True).moved(Matrix.Translation((0, 0.003, 0))))
    rng = random.Random(17)
    for k in range(130):
        u = k / 130
        q = Vector(fleece(u, rng.uniform(0.92, 1.0)))
        tuft(pelt, "greyfur", q + V(0, 0.006, 0), (q.x, 0.0, q.z), rng.uniform(0.035, 0.070), 0.010, 0.0)
    # The chest, raised on the ice step while frozen.
    base = 0.020
    lift = STEP + 0.004
    chest = c.part("Chest", (0, base + lift, 0))
    lid = c.part("ChestLid", (0, base + lift + 0.262, -0.215), "Chest")
    w, h, d = 0.66, 0.250, 0.40
    y0 = base + lift
    for s in (1, -1):
        for k in range(3):
            y = y0 + h / 6 + k * h / 3
            chest.put("valewood", binder.plank((0, y, s * (d / 2 - 0.012)), (w - 0.02, h / 3 - 0.003, 0.026), 60 + k + s, "X"))
            chest.put("valewood", binder.plank((s * (w / 2 - 0.013), y, 0), (0.026, h / 3 - 0.003, d - 0.04), 70 + k + s, "Z"))
        for z in (1, -1):
            chest.put("oak", wk.box((s * (w / 2 - 0.008), y0 + h / 2, z * (d / 2 - 0.008)), (0.042, h + 0.006, 0.042), 0.006))
            for y in (y0 + 0.028, y0 + h - 0.028):
                chest.put("bronze", wk.box((s * (w / 2 - 0.008), y, z * (d / 2 - 0.008)), (0.052, 0.050, 0.052), 0.007))
                chest.put("bronze", wk.rivet((s * (w / 2 - 0.008), y, z * (d / 2 + 0.018)), (0, 0, z), 0.008))
    chest.put("valewood", wk.box((0, y0 + 0.014, 0), (w - 0.03, 0.026, d - 0.03), 0.004))
    chest.put("bronze", wk.box((0, y0 + h - 0.050, d / 2 + 0.004), (0.070, 0.070, 0.008), 0.003))
    chest.put("bronze", wk.torus((0, y0 + h - 0.064, d / 2 + 0.014), 0.016, 0.0045, "Z", 20, 8))
    # Fur drape hanging over the rim at the front and sides.
    def drape(side_x):
        fn = lambda u, v: (side_x * (w / 2 + 0.010 + 0.014 * v + 0.006 * math.sin(14 * u)), y0 + h + 0.004 - v * (0.12 + 0.03 * math.sin(9 * u)), side_x * (d / 2 - 0.03 - (d - 0.06) * u))  # noqa: E731
        chest.put("greyfur", surface(fn, 10, 4, 0.007))
        for k in range(22):
            q = Vector(fn(k / 21, 0.96))
            tuft(chest, "greyfur", q, (side_x * 0.25, -1, 0), 0.040, 0.010, 0.0)

    drape(1)
    drape(-1)
    for x0, x1 in ((-0.29, -0.09), (0.09, 0.29)):
        fn = lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, y0 + h + 0.006 - v * (0.105 + 0.04 * math.sin(math.pi * u) + 0.012 * math.sin(17 * u)), d / 2 + 0.012 + 0.016 * math.sin(math.pi * v * 0.8))  # noqa: E731
        chest.put("greyfur", surface(lambda u, v: fn(1 - u, v), 10, 5, 0.007))
        for k in range(14):
            q = Vector(fn(k / 13, 0.96))
            tuft(chest, "greyfur", q, (0, -1, 0.3), 0.038, 0.010, 0.0)
    # Contents.
    chest.put("greyfur", wk.box((0, y0 + 0.080, 0), (w - 0.06, 0.110, d - 0.06), 0.03, 3))
    fur_edge(chest, "greyfur", [(-0.26, y0 + 0.135, 0.12), (0, y0 + 0.140, 0.05), (0.26, y0 + 0.135, 0.12)], (0, 1, 0), 30, 0.028, 0.009, 9, 0.0)
    for k, (x, z, turn) in enumerate(((0.10, 0.02, -18), (0.135, 0.05, 9), (0.085, 0.06, 30))):
        chest.put("parchment", wk.box((0, 0, 0), (0.160, 0.008, 0.110), 0.002), at(x, y0 + 0.150 + 0.009 * k, z, turn))
    chest.put("navyhide", wk.box((0, 0, 0), (0.170, 0.046, 0.125), 0.008), at(-0.130, y0 + 0.162, -0.010, 14))
    chest.put("parchment", wk.box((0, 0, 0), (0.158, 0.030, 0.128), 0.002), at(-0.128, y0 + 0.162, -0.007, 14))
    chest.put("bronze", wk.box((0, 0, 0), (0.024, 0.052, 0.134), 0.003), at(-0.085, y0 + 0.162, -0.021, 14))
    chest.put("palewood", wk.lathe([(0, -0.085), (0.024, -0.083), (0.022, 0.083), (0, 0.085)], 16, 0.003), at(0.02, y0 + 0.162, -0.105, 90, "Z"))
    for x in (-0.05, 0.05):
        chest.put("bronze", wk.torus((x + 0.02, y0 + 0.162, -0.105), 0.025, 0.005, "X", 20, 8))
    for k in range(14):
        a, r = k * 2.4, 0.055 * math.sqrt(k / 20)
        coin(chest, "gold" if k % 3 else "brass", (-0.02 + r * math.cos(a) * 1.4, y0 + 0.142 + 0.004 * (k % 4), 0.095 + r * math.sin(a) * 0.6), 0.019, 0.2 * math.sin(k), a)
    chest.move(melt[0], melt[1], shift=(0, -lift, 0))
    # Its lid: a low barrel of boards under the frozen fur, with the strap and hasp.
    top = y0 + h + 0.006

    def arch(a, r=0.0):
        return top + 0.010 + (0.095 + r) * max(0.0, math.sin(a)) ** 0.7, (d / 2 + r) * math.cos(a)

    lid.put("valewood", surface(lambda u, v: (-w / 2 + w * u, *arch(math.pi * v)), 8, 20, 0.018))
    for s in (1, -1):
        ring = [arch(math.pi * j / 20, -0.008) for j in range(21)]
        lid.put("oak", wk.solid([(z, y - top) for y, z in ring], 0.024, 0.003), at(s * (w / 2 - 0.008), top, 0, -90))
        binder.belt(lid, [(s * (w / 2 - 0.010), *arch(math.pi * j / 16, 0.001)) for j in range(17)], lambda q: (0, q[1] - top, q[2]), 0.040, 0.007, "bronze")
        lid.put("oak", wk.box((0, top + 0.010, s * (d / 2 - 0.006)), (w + 0.004, 0.022, 0.024), 0.004))
    # Fur over both shoulders of the lid, the middle left bare for the strap.
    for x0, x1 in ((-0.305, -0.050), (0.050, 0.305)):
        fn = lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, *arch(math.pi * (0.04 + 0.62 * v), 0.010 + 0.004 * math.sin(23 * u + 9 * v)))  # noqa: E731
        lid.put("greyfur", surface(fn, 9, 10, 0.008))
        rng = random.Random(int(x0 * 100) + 50)
        for k in range(28):
            u, v = rng.random(), rng.uniform(0.0, 0.95)
            q = Vector(fn(u, v))
            tuft(lid, "greyfur", q, (0, -0.35, 1.0 - 1.8 * v), 0.036, 0.009, 0.2)
    binder.belt(lid, [(0, *arch(math.pi * j / 20, 0.012)) for j in range(21)], lambda q: (0, q[1] - top, q[2]), 0.052, 0.006, "leather")
    binder.belt(lid, [(0, top + 0.014, d / 2 + 0.018), (0, top - 0.020, d / 2 + 0.032), (0, top - 0.064, d / 2 + 0.032)], (0, 0, 1), 0.046, 0.006, "leather")
    binder.buckle(lid, Matrix.Translation((0, top - 0.046, d / 2 + 0.043)), 0.060, 0.052, "bronze")
    lid.move(0.74, 1.0, turn=(-100, 0, 0), ease="lid")
    return c


@container
def cache_sign():
    """The far sign of the cache (design: a squared shadow in the ice): a tall clear slab among
    shards and drifted snow with a dark square caught inside. Still."""
    c = Container("floe_cache_sign", 108)
    p = c.part("Body")
    outline = [(-0.70, 0.0), (0.72, 0.0), (0.66, 0.62), (0.70, 1.12), (0.42, 1.30), (0.05, 1.22), (-0.34, 1.38), (-0.66, 1.08), (-0.62, 0.55)]
    p.put("clearice", wk.solid(outline, 0.46, 0.05, 2))
    for z in (-0.232, 0.232):
        edge = [(x, y, z * 0.93) for x, y in outline + outline[:1]]
        for a, b in zip(edge[1:], edge[2:]):
            p.put("ice", wk.sweep([a, b], 0.015, 6))
    for pts in (((-0.62, 1.05, 0.235), (-0.30, 0.92, 0.237), (-0.40, 0.60, 0.236)), ((0.66, 0.55, 0.235), (0.45, 0.72, 0.237), (0.50, 1.00, 0.236)), ((0.05, 1.21, 0.235), (0.14, 1.02, 0.237), (0.02, 0.92, 0.236))):
        p.put("ice", wk.sweep(pts, lambda f: 0.007 * (1 - 0.8 * f), 5))
    # The squared shadow: a crisp dark box with a softer halo around it.
    p.put("navyhide", wk.box((0.02, 0.560, 0.0), (0.56, 0.40, 0.30), 0.012))
    p.put("clearice", wk.box((0.02, 0.560, 0.0), (0.68, 0.51, 0.38), 0.04, 3))
    rng = random.Random(8)
    for k, (x, z, length, r, lean) in enumerate((
        (-0.82, 0.10, 0.70, 0.13, 14), (-0.66, 0.30, 0.34, 0.08, 24), (0.84, 0.02, 0.92, 0.15, -12),
        (0.72, 0.28, 0.40, 0.09, -28), (-0.20, -0.30, 0.55, 0.12, 6), (0.48, -0.28, 0.75, 0.11, -8),
    )):
        p.put("ice", crystal(length, r, 6, k + 2), at(x, abs(r * math.sin(math.radians(lean))) + 0.008 + 0.07 * length, z, lean, "Z"))
    for k in range(16):
        a = TAU * k / 16
        x, z = 0.82 * math.cos(a), 0.40 * math.sin(a)
        r = rng.uniform(0.12, 0.24)
        p.put("feather", wk.pebble((x, r * 0.35, z), (r, r * 0.34, r * 0.8), k, 0.08, 3))
    return c
