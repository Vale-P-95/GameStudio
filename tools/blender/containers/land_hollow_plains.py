"""Hollow Plains, the grain people of the dry grassland (plates 00, 05, 06): sun-bleached plank,
ochre clay plaster, straw rope, shaggy hide, terracotta, aged copper, pale canvas."""

import math
import random

from mathutils import Matrix, Vector

from kit import TAU, Container, Piece, binder, surface, weapon_kit as wk

CONTAINERS = {}
TIERS = (("castiron", "Tier_iron"), ("copper", "Tier_copper"))


def container(fn):
    CONTAINERS["hollow_plains_" + fn.__name__] = fn
    return fn


# ---------------------------------------------------------------- shared helpers
def at(x, y, z, rx=0, ry=0, rz=0):
    """Placement: turn about X, then Y, then Z (degrees), then move."""
    m = Matrix.Translation((x, y, z))
    for axis, a in (("Z", rz), ("Y", ry), ("X", rx)):
        if a:
            m = m @ Matrix.Rotation(math.radians(a), 4, axis)
    return m


def cord(part, slot, pts, r, seg=6, count=None, closed=False):
    path = wk.spline(pts, count or max(8, len(pts) * 6))
    part.put(slot, wk.sweep(path[:-1] if closed else path, r, seg, closed=closed))


def braid(pts, r, twists, n, seg=4):
    """Three strands twisted along a path with a fixed point count, so that two paths give the
    same topology (needed by `morph`)."""
    core = [Vector(p) for p in wk.spline(pts, n)]
    normal = Vector((0.31, 0.21, 0.93)).normalized()
    lines = [[], [], []]
    for i, p in enumerate(core):
        t = (core[min(i + 1, n - 1)] - core[max(i - 1, 0)]).normalized()
        normal = (normal - t * normal.dot(t)).normalized()
        side = t.cross(normal)
        for s in range(3):
            a = TAU * (twists * i / (n - 1) + s / 3)
            lines[s].append(p + (normal * math.cos(a) + side * math.sin(a)) * r * 0.5)
    out = wk.Shape()
    for line in lines:
        out.add(wk.sweep(line, r * 0.58, seg))
    return out


def ring_points(r, y, count=25, squash=1.0, start=0.0):
    return [(r * math.cos(start + TAU * i / (count - 1)), y, r * squash * math.sin(start + TAU * i / (count - 1))) for i in range(count)]


def coin(part, spot, r=0.022, slot="brass", tilt=(0, 0), seg=12):
    disc = wk.lathe([(0, 0), (r * 0.92, 0), (r, r * 0.14), (r * 0.92, r * 0.28), (r * 0.7, r * 0.2), (0, r * 0.2)], seg, 0.0)
    disc.add(wk.torus((0, r * 0.23, 0), r * 0.36, r * 0.07, seg=8, tube=4))
    part.put(slot, disc, at(*spot, rx=tilt[0], rz=tilt[1]))


def oval(profile, hw, hd, n=4.0, seg=56):
    """Shell of rounded-rectangle section: `profile` is (scale, y), from the bottom centre out,
    up the outside and back down the inside."""
    rows, uvs, run = [], [], 0.0
    for j, (k, y) in enumerate(profile):
        if j:
            run += math.hypot((k - profile[j - 1][0]) * hw, y - profile[j - 1][1])
        row = []
        for i in range(seg):
            a = TAU * i / seg
            c, s = math.cos(a), math.sin(a)
            e = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
            row.append((k * hw * c * e, y, k * hd * s * e))
        rows.append(row)
        uvs.append([(4 * (hw + hd) * i / seg, run) for i in range(seg + 1)])
    return wk.grid(rows[::-1], uvs[::-1], ring=True)


def blade_of_grass(shape, base, tip, width, turn=0.0):
    """A closed three sided spike: the cheapest grass, straw or fur tuft."""
    base, tip = Vector(base), Vector(tip)
    d = (tip - base).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    start = len(shape.verts)
    for k in range(3):
        w = turn + TAU * k / 3
        shape.verts.append(tuple(base + (a * math.cos(w) + b * math.sin(w)) * width))
    shape.verts.append(tuple(tip))
    shape.ground += [0.0] * 4
    shape.grime += [0.0] * 4
    length = (tip - base).length
    for k in range(3):
        j = (k + 1) % 3
        shape.faces.append([start + k, start + j, start + 3])
        shape.uvs.append([(0, 0), (width * 1.7, 0), (width * 0.85, length)])
    shape.faces.append([start + 2, start + 1, start])
    shape.uvs.append([(0, 0), (width, 0), (width, width)])


def straw(part, centre, half, count, seed=1, length=0.12, width=0.0032, slot="reed"):
    """Loose straw filling a flat bed: centre of the bed, half sizes (x, height, z)."""
    rng = random.Random(seed)
    shape = wk.Shape()
    cx, cy, cz = centre
    for _ in range(count):
        a = rng.uniform(0, math.pi)
        ln = length * rng.uniform(0.6, 1.2)
        dx, dz = math.cos(a) * ln / 2, math.sin(a) * ln / 2
        x = cx + rng.uniform(-1, 1) * max(0.0, half[0] - abs(dx))
        z = cz + rng.uniform(-1, 1) * max(0.0, half[2] - abs(dz))
        y = cy + rng.uniform(-1, 1) * half[1]
        rise = rng.uniform(-0.3, 0.3) * half[1]
        blade_of_grass(shape, (x - dx, y - rise, z - dz), (x + dx, y + rise, z + dz), width, a)
    part.put(slot, shape)


def fur_line(part, path, out, count, length, seed=1, slot="saddle", spread=0.7):
    """Short tufts along an edge, standing roughly towards `out`."""
    rng = random.Random(seed)
    pts = [Vector(p) for p in wk.spline(path, count)]
    out = Vector(out).normalized()
    shape = wk.Shape()
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, count - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(out)
        for _ in range(2):
            d = (out + side * rng.uniform(-spread, spread) * 1.6 + t * rng.uniform(-spread, spread) + Vector((0, -0.35, 0))).normalized()
            blade_of_grass(shape, p - d * 0.004, p + d * length * rng.uniform(0.6, 1.25), length * 0.24, rng.uniform(0, 6))
    part.put(slot, shape)


def patch(part, outline, face, slot="parchment", thick=0.004, cracks=2, seed=1):
    """Ochre clay plaster laid on a flat face; `face` places its XY plane, +Z outwards."""
    rng = random.Random(seed)
    pts = []
    for i, (x, y) in enumerate(outline):
        nx, ny = outline[(i + 1) % len(outline)]
        pts.append((x, y))
        for f in (0.33, 0.66):
            jx, jy = rng.uniform(-0.008, 0.008), rng.uniform(-0.008, 0.008)
            # Jitter only across the patch's own edges, never outside the board.
            pts.append((x + (nx - x) * f + jx * (abs(nx - x) < abs(ny - y)), y + (ny - y) * f + jy * (abs(ny - y) < abs(nx - x))))
    part.put(slot, wk.solid(pts, thick, 0.0012, 1), face)
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    for k in range(cracks):
        x, y = outline[(k * 2 + 1) % len(outline)]
        line = [(x * 0.95 + cx * 0.05, y * 0.95 + cy * 0.05, thick / 2)]
        for f in (0.3, 0.55, 0.75):
            line.append((x + (cx - x) * f + rng.uniform(-0.014, 0.014), y + (cy - y) * f + rng.uniform(-0.01, 0.01), thick / 2))
        part.put("rawclay", wk.sweep(line, 0.0022, 4), face)


def rivets(part, slot, spots, normal, r=0.008):
    for spot in spots:
        part.put(slot, wk.rivet(spot, normal, r))


def studs(part, slot, spots, r=0.009):
    for spot in spots:
        part.put(slot, wk.pebble(spot, (r, r, r), 2, 0.0, 1))


def sack(part, spot, r, slot, seed=1, cord_slot="hemp", seg=36):
    """Drawstring bag, far lighter than the binder's: about 2 500 triangles."""
    prof = [(0, 0), (0.62, 0.02), (0.92, 0.16), (1.0, 0.45), (0.94, 0.85), (0.72, 1.22), (0.42, 1.48), (0.29, 1.58), (0.34, 1.68), (0.52, 1.90), (0.34, 1.82), (0, 1.66)]
    bag = wk.lathe([(a * r, b * r) for a, b in prof], seg, r * 0.12)
    verts = []
    for x, y, z in bag.verts:
        a = math.atan2(z, x)
        k = 1 + (0.025 + 0.12 * min(1.0, max(0.0, (y / r - 0.95) / 0.65))) * math.cos(9 * a + seed)
        verts.append((x * k, y, z * k))
    bag.verts = verts
    m = at(*spot)
    part.put(slot, bag, m)
    for k in range(2):
        part.put(cord_slot, wk.torus((0, r * (1.55 + 0.075 * k), 0), r * 0.33, r * 0.045, seg=24, tube=5), m)
    for s in (1, -1):
        path = [(s * r * 0.30, r * 1.58, r * 0.16), (s * r * 0.72, r * 1.48, r * 0.52), (s * r * 0.78, r * 0.95, r * 0.78)]
        part.put(cord_slot, wk.sweep(wk.spline(path, 10), r * 0.04, 5), m)


# ---------------------------------------------------------------- bundle
@container
def bundle():
    """Wayfarer's bundle, 0.35 m: pale canvas gathered in a braided straw cord. The knot comes
    undone, the cord drops beside it and the cloth opens into eight petals around the coins."""
    c = Container("hollow_plains_bundle", 21, 1.7)
    profile = [(0, 0.0), (0.10, 0.002), (0.158, 0.03), (0.175, 0.09), (0.16, 0.155), (0.108, 0.206), (0.052, 0.234), (0.040, 0.248), (0.052, 0.264), (0.084, 0.290), (0.096, 0.306)]
    n_u, n_v = 96, 30
    line = wk.spline([(r, y, 0) for r, y in profile], n_v + 1)

    def closed(u, v):
        a = -TAU * u
        j = min(int(v * n_v + 0.5), n_v)
        r, y = float(line[j][0]), float(line[j][1])
        pleat = math.cos(8 * a)
        neck = math.exp(-(((v - 0.74) / 0.16) ** 2))
        frill = max(0.0, (v - 0.80) / 0.2)
        r *= 1 + pleat * (0.035 * min(1.0, v * 3) + 0.15 * neck + 0.11 * frill) - 0.05 * max(0.0, -pleat) ** 8 * min(1.0, v * 3)
        y += frill * (0.008 * pleat + 0.003 * math.sin(3 * a))
        return (r * math.cos(a), y, r * math.sin(a))

    def opened(u, v):
        a = -TAU * u
        lobe = abs(math.sin(4 * a + math.pi / 2)) ** 0.45
        s = max(0.0, (v - 0.42) / 0.58)
        r = 0.262 * v ** 0.92 * (1 - 0.36 * s**1.5 * (1 - lobe))
        lip = 0.026 * math.exp(-(((r - 0.120) / 0.027) ** 2))
        edge = 0.020 * s**3 * lobe + 0.007 * s * math.cos(16 * a)
        crease = 0.008 * s * (1 - s) * (1 - abs(math.cos(8 * a))) * 3
        return (r * math.cos(a), 0.001 + lip + edge + crease, r * math.sin(a))

    cloth = c.part("Cloth")
    target = Piece("stillmere", 21)
    shapes = (surface(closed, n_u, n_v, 0.006, ring=True), surface(opened, n_u, n_v, 0.006, ring=True))
    cloth.put("parchment", shapes[0])
    target.put("parchment", shapes[1])
    # The seams between the eight panels, and the hem of the frill.
    for state, out, up, lift in ((closed, cloth.piece, 0.0, 0.0012), (opened, target, 0.0072, 0.0)):
        for k in range(8):
            u = (k + 0.5) / 8
            pts = []
            for j in range(2, 21):
                x, y, z = state(u, j / n_v)
                pts.append((x * (1 + lift / 0.1), y + up, z * (1 + lift / 0.1)))
            out.put("hemp", wk.sweep(pts, 0.0016, 4))
        hem = [state(i / n_u, 0.985) for i in range(n_u)]
        out.put("hemp", wk.sweep([(x, y + up * 0.8, z) for x, y, z in hem], 0.0028, 4, closed=True))
    cloth.morph(target, 0.28, 1.0)
    # Cord: two turns round the neck, the knot, two tails with their bound ends.
    arc = c.part("CordArc")
    cloth_cord = c.part("Cord", parent="CordArc")
    loose = Piece("stillmere", 22)
    lie = (0.285, 0.0, 0.185)
    for k, y in enumerate((0.241, 0.256)):
        closed_path = ring_points(0.052, y, 25, start=1.2 + k)
        open_path = [(lie[0] + (0.062 - 0.012 * k) * math.cos(TAU * i / 24) + 0.006 * math.sin(i), 0.009 + 0.012 * k, lie[2] + (0.048 - 0.008 * k) * math.sin(TAU * i / 24)) for i in range(25)]
        cloth_cord.put("ochrecord", braid(closed_path, 0.0085, 9, 56))
        loose.put("ochrecord", braid(open_path, 0.0085, 9, 56))
    knot = lambda s: [(0.024 * math.cos(t) * math.cos(s), 0.0 + 0.020 * math.sin(t), 0.024 * math.cos(t) * math.sin(s)) for t in (TAU * i / 12 for i in range(13))]  # noqa: E731
    for k, s in enumerate((0.0, 1.1, 2.2)):
        cloth_cord.put("ochrecord", braid([(x, y + 0.248, z + 0.064) for x, y, z in knot(s)], 0.0085, 5, 30))
        loose.put("ochrecord", braid([(x * 0.6 + lie[0] + 0.05, abs(y) * 0.5 + 0.011 + k * 0.002, z * 0.6 + lie[2] + 0.02) for x, y, z in knot(s)], 0.0085, 5, 30))
    tails = (
        ([(0.004, 0.243, 0.072), (0.016, 0.208, 0.130), (0.026, 0.160, 0.176), (0.032, 0.092, 0.194), (0.036, 0.036, 0.190), (0.050, 0.011, 0.215), (0.066, 0.010, 0.255)],
         [(0.33, 0.012, 0.20), (0.36, 0.010, 0.235), (0.34, 0.010, 0.275), (0.30, 0.010, 0.29), (0.26, 0.010, 0.275), (0.22, 0.010, 0.29), (0.19, 0.010, 0.315)]),
        ([(0.012, 0.240, 0.070), (0.042, 0.205, 0.124), (0.064, 0.158, 0.165), (0.080, 0.092, 0.180), (0.090, 0.036, 0.174), (0.112, 0.011, 0.190), (0.142, 0.010, 0.215)],
         [(0.34, 0.012, 0.185), (0.37, 0.010, 0.165), (0.385, 0.010, 0.125), (0.37, 0.010, 0.09), (0.34, 0.010, 0.07), (0.345, 0.010, 0.035), (0.37, 0.010, 0.01)]),
    )
    for a, b in tails:
        for path, out in ((a, cloth_cord.piece), (b, loose)):
            out.put("ochrecord", braid(path, 0.0085, 8, 44))
            end, before = Vector(path[-1]), Vector(path[-2])
            d = (end - before).normalized()
            out.put("waxed", wk.sweep([end - d * 0.012, end + d * 0.004], 0.0118, 8))
            out.put("hemp", wk.sweep([end + d * 0.002, end + d * 0.022], lambda f: 0.010 + 0.003 * f, 7))
    cloth_cord.morph(loose, 0.0, 0.42)
    arc.move(0.0, 0.2, shift=(0, 0.11, 0.02)).move(0.2, 0.46, shift=(0, -0.11, -0.02), ease="drop")
    # The coins, inside the cloth.
    coins = c.part("Coins")
    rng = random.Random(5)
    for layer, (count, radius) in enumerate(((12, 0.084), (8, 0.058), (3, 0.028))):
        for i in range(count):
            a = i * 2.399 + layer
            r = radius * math.sqrt((i + 0.5) / count)
            coin(coins, (r * math.cos(a), 0.011 + layer * 0.0095 + rng.uniform(0, 0.002), r * math.sin(a)), 0.026, ("brass", "bronze", "brass", "copper")[(i + layer) % 4],
                 (rng.uniform(-8, 8), rng.uniform(-8, 8)))
    for slot, name in TIERS:
        low = c.part(name)
        after = Piece("stillmere", 23)
        for k in range(8):
            u = k / 8
            for v, size in ((0.93, 0.012), (0.56, 0.010)):
                x, y, z = closed(u, v)
                low.put(slot, wk.pebble((x * 1.02, y, z * 1.02), (size, size, size), 2, 0.0, 2))
                x, y, z = opened(u, v)
                after.put(slot, wk.pebble((x, y + 0.008, z), (size * 1.2, size * 0.55, size * 1.2), 2, 0.0, 2))
        low.morph(after, 0.28, 1.0)
    return c


# ---------------------------------------------------------------- basket
@container
def basket():
    """Provision basket, 0.60 m with its loop: woven straw, rope stays, coiled lid on a rope
    hinge that swings back and stays up."""
    c = Container("hollow_plains_basket", 31, 1.5)
    body = c.part("Body")
    shape = [(0.0, 0.205), (0.04, 0.235), (0.10, 0.253), (0.17, 0.257), (0.25, 0.246), (0.32, 0.232)]

    def radius(y):
        for (y0, r0), (y1, r1) in zip(shape, shape[1:]):
            if y <= y1:
                return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return shape[-1][1]

    stakes = 24
    for k in range(16):
        y = 0.017 + 0.0196 * k
        pts = []
        for i in range(72):
            a = TAU * i / 72
            r = radius(y) - 0.006 + 0.0065 * math.cos(stakes / 2 * a + math.pi * k)
            pts.append((r * math.cos(a), y, r * math.sin(a)))
        body.put("waxed" if k % 5 else "ochrecord", wk.sweep(pts, 0.0102, 4, closed=True))
    body.put("barkcord", wk.lathe([(0, 0.004), (0.19, 0.004), (0.225, 0.05), (0.236, 0.12), (0.230, 0.25), (0.215, 0.318), (0.206, 0.318), (0.222, 0.24), (0.225, 0.12), (0.205, 0.05), (0, 0.03)], 40, 0.0))
    body.put("waxed", braid(ring_points(0.212, 0.012, 33), 0.014, 16, 80))
    body.put("ochrecord", braid(ring_points(0.230, 0.322, 33), 0.019, 20, 120))
    for k in range(6):
        a = TAU * (k + 0.3) / 6
        pts = [((radius(y) + 0.008) * math.cos(a), y, (radius(y) + 0.008) * math.sin(a)) for y in (0.012, 0.08, 0.16, 0.24, 0.31)]
        body.put("ochrecord", braid(pts, 0.012, 7, 24))
    # Loop handle on the right, outside the sweep of the lid.
    loop = [(0.238, 0.315, -0.015), (0.300, 0.368, -0.045), (0.318, 0.435, -0.075), (0.288, 0.462, -0.095), (0.262, 0.420, -0.11), (0.258, 0.360, -0.12), (0.226, 0.305, -0.13)]
    loop = [(x + 0.022, y, z) for x, y, z in loop[1:-1]]
    body.put("ochrecord", braid([(0.228, 0.318, -0.015)] + loop + [(0.215, 0.300, -0.135)], 0.017, 10, 56))
    # Rope hinge at the back.
    hinge = (0, 0.340, -0.250)
    for x in (-0.085, 0.085):
        cord(body, "hemp", [(x, 0.305, -0.242), (x, 0.330, -0.262), (x, 0.346, -0.250), (x, 0.334, -0.232)], 0.008, 6, 14)
    lid = c.part("Lid", hinge)
    spiral = []
    for i in range(300):
        f = i / 299
        a = TAU * 11 * f
        r = 0.006 + 0.208 * f
        spiral.append((r * math.cos(a), 0.394 - 0.030 * (r / 0.214) ** 2, r * math.sin(a)))
    lid.put("waxed", wk.sweep(spiral, 0.0105, 4))
    lid.put("barkcord", wk.lathe([(0, 0.374), (0.12, 0.370), (0.222, 0.348), (0.222, 0.358), (0.12, 0.386), (0, 0.392)][::-1], 40, 0.0))
    inner = []
    for i in range(170):
        f = i / 169
        a = TAU * 7 * f
        r = 0.01 + 0.195 * f
        inner.append((r * math.cos(a), 0.372 - 0.028 * (r / 0.21) ** 2, r * math.sin(a)))
    lid.put("ochrecord", wk.sweep(inner, 0.0075, 4))
    lid.put("ochrecord", braid(ring_points(0.232, 0.360, 33), 0.019, 20, 120))
    lid.put("waxed", wk.sweep(ring_points(0.212, 0.374, 41)[:-1], 0.011, 5, closed=True))
    for x in (-0.085, 0.085):
        cord(lid, "hemp", [(x, 0.368, -0.205), (x, 0.385, -0.245), (x, 0.352, -0.262), (x, 0.336, -0.248)], 0.008, 6, 14)
    lid.move(0.12, 0.85, turn=(-108, 0, 0), ease="lid")
    # Straw that fills the bottom, and the provisions on their own bed.
    straw(body, (0, 0.14, 0), (0.15, 0.03, 0.15), 110, 3, 0.14)
    body.put("reedcloth", wk.lathe([(0, 0.11), (0.212, 0.11), (0.212, 0.125), (0, 0.13)], 32, 0.0))
    goods = c.part("Goods")
    straw(goods, (0, 0.172, 0), (0.198, 0.014, 0.198), 150, 4, 0.13)
    goods.put("hemp", wk.lathe([(0, 0.135), (0.19, 0.14), (0.195, 0.162), (0, 0.17)], 32, 0.0))
    # Patched sack of grain.
    sack_at = (-0.085, 0.168, 0.035)
    sack(goods, sack_at, 0.087, "linen", 4)
    face = at(sack_at[0] - 0.008, sack_at[1] + 0.052, sack_at[2] + 0.0885, ry=-6, rz=8)
    goods.put("canvas", wk.box((0, 0, 0), (0.044, 0.042, 0.008), 0.002), face)
    for k in range(4):
        for dx, dy, lx, ly in ((-0.022, -0.014 + 0.010 * k, 0.009, 0.001), (0.022, -0.014 + 0.010 * k, 0.009, 0.001), (-0.015 + 0.010 * k, 0.021, 0.001, 0.009), (-0.015 + 0.010 * k, -0.021, 0.001, 0.009)):
            goods.put("barkcord", wk.sweep([(dx - lx / 2, dy - ly / 2, 0.006), (dx + lx / 2, dy + ly / 2, 0.006)], 0.0012, 4), face)
    # Flat breads standing at the back, scored like a wheel.
    for k, (x, y, z, r) in enumerate(((0.055, 0.268, -0.105, 0.078), (0.088, 0.262, -0.075, 0.072), (0.118, 0.248, -0.045, 0.062))):
        face = at(x, y, z, rx=-12, ry=-14 - 4 * k)
        loaf = face @ at(0, 0, 0, rx=90)
        goods.put("linden", wk.lathe([(0, -0.012), (r * 0.82, -0.012), (r, -0.004), (r * 0.99, 0.005), (r * 0.82, 0.012), (0, 0.013)], 28, 0.002), loaf)
        goods.put("limewood", wk.lathe([(0, 0.010), (r * 0.74, 0.010), (r * 0.70, 0.0165), (0, 0.018)], 28, 0.001), loaf)
        for i in range(8):
            a = TAU * i / 8
            goods.put("linden", wk.sweep([(0.016 * math.cos(a), 0.016 * math.sin(a), 0.0185), (r * 0.6 * math.cos(a), r * 0.6 * math.sin(a), 0.0175)], 0.0028, 4), face)
        goods.put("linden", wk.torus((0, 0, 0.018), 0.013, 0.003, "Z", 12, 4), face)
    # Terracotta jar, blue-grey flask and a small glass bottle.
    jar = [(0, 0), (0.040, 0), (0.058, 0.025), (0.060, 0.075), (0.048, 0.108), (0.030, 0.118), (0.030, 0.132), (0.038, 0.136), (0.038, 0.142), (0, 0.142)]
    goods.put("clay", wk.lathe(jar, 24), at(0.030, 0.170, 0.108))
    goods.put("bark", wk.lathe([(0, 0.138), (0.025, 0.14), (0.028, 0.168), (0, 0.17)], 14, 0.002), at(0.030, 0.170, 0.108))
    goods.put("hemp", wk.torus((0, 0.127, 0), 0.033, 0.004, seg=20, tube=5), at(0.030, 0.170, 0.108))
    goods.put("slate", wk.lathe([(r * 0.82, y * 1.05) for r, y in jar], 24), at(0.135, 0.170, 0.055))
    goods.put("bark", wk.lathe([(0, 0.145), (0.022, 0.147), (0.024, 0.176), (0, 0.178)], 14, 0.002), at(0.135, 0.170, 0.055))
    tall = at(0.165, 0.20, -0.04, rz=-12)
    goods.put("glass", wk.lathe([(0, 0), (0.024, 0.004), (0.026, 0.07), (0.011, 0.095), (0.011, 0.125), (0.014, 0.13), (0, 0.13)], 16), tall)
    goods.put("bark", wk.lathe([(0, 0.126), (0.011, 0.127), (0.012, 0.148), (0, 0.149)], 10, 0.001), tall)
    # Lavender.
    rng = random.Random(7)
    foot = Vector((-0.02, 0.19, -0.085))
    heads = wk.Shape()
    for i in range(34):
        tip = Vector((-0.075 + rng.uniform(-0.07, 0.07), 0.318 + rng.uniform(-0.028, 0.022), -0.115 + rng.uniform(-0.045, 0.035)))
        mid = foot.lerp(tip, 0.55) + Vector((rng.uniform(-0.012, 0.012), 0.015, rng.uniform(-0.012, 0.012)))
        goods.put("mossreed", wk.sweep([foot + Vector((rng.uniform(-0.02, 0.02), 0, 0)), mid, tip], 0.0024, 3, ends=False))
        d = (tip - mid).normalized()
        for k in range(4):
            p = tip - d * 0.010 * k
            heads.add(wk.pebble((p.x + rng.uniform(-0.004, 0.004), p.y, p.z + rng.uniform(-0.004, 0.004)), (0.0062, 0.0075, 0.0062), 2, 0.0, 1))
    goods.put("auroscale", heads)
    goods.move(0.6, 1.0, shift=(0, 0.068, 0))
    for slot, name in TIERS:
        low = c.part(name)
        for y in (0.052, 0.262):
            band = [((radius(y) + 0.022) * math.cos(TAU * i / 48), y, (radius(y) + 0.022) * math.sin(TAU * i / 48)) for i in range(48)]
            up = [(math.cos(TAU * i / 48), 0, math.sin(TAU * i / 48)) for i in range(48)]
            low.put(slot, wk.sweep(band, 1.0, closed=True, section=[(-0.016, 0), (-0.012, 0.005), (0.012, 0.005), (0.016, 0), (0.012, -0.004), (-0.012, -0.004)], up=up))
            for i in range(8):
                a = TAU * (i + 0.1) / 8
                low.put(slot, wk.rivet(((radius(y) + 0.026) * math.cos(a), y, (radius(y) + 0.026) * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.008))
    return c


# ---------------------------------------------------------------- long case
@container
def long_case():
    """Long case, 1.40 x 0.40 m: pale plank patched with cracked ochre clay, rusty bands, a
    hasp that flips up, then the flat lid that stays open. A hay fork rises on its straw with
    a reaping hook beside it."""
    c = Container("hollow_plains_long_case", 41, 1.8)
    w, h, d = 1.40, 0.27, 0.54
    body = c.part("Body")
    for side in (1, -1):
        for k in range(3):
            y = 0.012 + 0.0433 + 0.0862 * k
            body.put("ash", binder.plank((0, y, side * (d / 2 - 0.016)), (w - 0.02, 0.0845, 0.030), 3 * k + side + 4, "X", 6))
            body.put("ash", binder.plank((side * (w / 2 - 0.016), y, 0), (0.030, 0.0845, d - 0.062), 3 * k + side + 14, "Z"))
    body.put("oak", wk.box((0, 0.018, 0), (w - 0.06, 0.030, d - 0.06), 0.004))
    front = at(0, 0, d / 2 - 0.001)
    patch(body, [(-0.66, 0.255), (-0.45, 0.245), (-0.40, 0.19), (-0.52, 0.16), (-0.50, 0.10), (-0.66, 0.08)], front, seed=1, cracks=3)
    patch(body, [(0.30, 0.015), (0.66, 0.015), (0.66, 0.17), (0.56, 0.155), (0.50, 0.09), (0.38, 0.075)], front, seed=2, cracks=3)
    patch(body, [(-0.24, 0.015), (-0.02, 0.015), (-0.09, 0.07), (-0.2, 0.062)], front, seed=3, cracks=1)
    patch(body, [(-0.22, 0.02), (0.05, 0.02), (0.12, 0.12), (-0.02, 0.20), (-0.2, 0.15)], at(w / 2 - 0.001, 0, 0, ry=90), seed=4)
    for x in (-1, 1):
        for z in (-1, 1):
            body.put("rustcap", wk.box((x * (w / 2 - 0.030), h / 2 + 0.002, z * (d / 2 + 0.004)), (0.064, h - 0.004, 0.009), 0.003))
            body.put("rustcap", wk.box((x * (w / 2 + 0.004), h / 2 + 0.002, z * (d / 2 - 0.030)), (0.009, h - 0.004, 0.064), 0.003))
            rivets(body, "rustcap", [(x * (w / 2 - 0.030), y, z * (d / 2 + 0.009)) for y in (0.035, 0.13, 0.215)], (0, 0, z))
            rivets(body, "rustcap", [(x * (w / 2 + 0.009), y, z * (d / 2 - 0.030)) for y in (0.035, 0.215)], (x, 0, 0))
    # Band under the lid.
    for z in (-1, 1):
        body.put("rustcap", wk.box((0, h - 0.024, z * (d / 2 + 0.005)), (w - 0.10, 0.040, 0.008), 0.003))
        rivets(body, "rustcap", [(-0.56 + 0.16 * i, h - 0.024, z * (d / 2 + 0.010)) for i in range(8) if i not in (3, 4)], (0, 0, z), 0.007)
    for x in (-1, 1):
        body.put("rustcap", wk.box((x * (w / 2 + 0.005), h - 0.024, 0), (0.008, 0.040, d - 0.12), 0.003))
    # Staple plate with its hanging ring.
    body.put("rustcap", wk.box((0, 0.195, d / 2 + 0.012), (0.085, 0.085, 0.010), 0.004))
    rivets(body, "rustcap", [(x, y, d / 2 + 0.018) for x in (-0.028, 0.028) for y in (0.168, 0.222)], (0, 0, 1), 0.006)
    body.put("rustcap", wk.torus((0, 0.197, d / 2 + 0.028), 0.014, 0.007, "X", 16, 7))
    ring = c.part("Ring", (0, 0.197, d / 2 + 0.040))
    ring.put("rustcap", wk.torus((0, 0.150, d / 2 + 0.040), 0.045, 0.0085, "Z", 28, 8))
    ring.move(0.02, 0.22, turn=(-28, 0, 0)).move(0.30, 0.55, turn=(28, 0, 0))
    for x in (-0.47, 0.47):
        body.put("rustcap", wk.box((x, h - 0.012, -d / 2 - 0.010), (0.085, 0.030, 0.012), 0.003))
    # Lid: a shallow box, hinged at the back.
    top = 0.40
    hinge = (0, h, -d / 2 - 0.012)
    lid = c.part("Lid", hinge)
    for side in (1, -1):
        lid.put("ash", binder.plank((0, h + 0.051, side * (d / 2 - 0.016)), (w - 0.02, 0.100, 0.030), 31 + side, "X", 6))
        lid.put("ash", binder.plank((side * (w / 2 - 0.016), h + 0.051, 0), (0.030, 0.100, d - 0.062), 35 + side, "Z"))
    board = (d - 0.004) / 4
    for k in range(4):
        lid.put("ash", binder.plank((0, top - 0.016, -d / 2 + 0.002 + board * (k + 0.5)), (w - 0.006, 0.028, board - 0.002), 40 + k, "X", 6))
    patch(lid, [(-0.63, -0.25), (-0.18, -0.25), (-0.24, -0.12), (-0.33, -0.09), (-0.38, 0.06), (-0.55, 0.12), (-0.63, 0.10)], at(0, top - 0.001, 0, rx=90), seed=5, cracks=4)
    patch(lid, [(0.20, 0.25), (0.62, 0.25), (0.62, 0.05), (0.50, 0.09), (0.42, 0.18), (0.30, 0.16)], at(0, top - 0.001, 0, rx=90), seed=6, cracks=3)
    patch(lid, [(-0.65, -0.20), (-0.05, -0.20), (-0.16, -0.11), (-0.30, -0.02), (-0.42, 0.14), (-0.65, 0.18)], at(0, top - 0.030, 0, rx=90), seed=7, cracks=4)
    patch(lid, [(0.28, 0.22), (0.65, 0.22), (0.65, -0.08), (0.52, -0.02), (0.44, 0.10)], at(0, top - 0.030, 0, rx=90), seed=8, cracks=3)
    patch(lid, [(-0.66, 0.375), (-0.34, 0.378), (-0.45, 0.33), (-0.55, 0.335), (-0.66, 0.30)], at(0, 0, d / 2 - 0.001), seed=9)
    for x in (-w / 2 + 0.045, w / 2 - 0.045):
        lid.put("rustcap", wk.box((x, top + 0.002, 0), (0.066, 0.009, d + 0.012), 0.003))
        for z in (-1, 1):
            lid.put("rustcap", wk.box((x, h + 0.066, z * (d / 2 + 0.004)), (0.066, 0.128, 0.009), 0.003))
            rivets(lid, "rustcap", [(x, y, z * (d / 2 + 0.009)) for y in (h + 0.025, h + 0.105)], (0, 0, z))
        rivets(lid, "rustcap", [(x, top + 0.007, -0.20 + 0.10 * i) for i in range(5)], (0, 1, 0))
    for z in (-1, 1):
        lid.put("rustcap", wk.box((0, h + 0.024, z * (d / 2 + 0.005)), (w - 0.16, 0.040, 0.008), 0.003))
        rivets(lid, "rustcap", [(-0.56 + 0.16 * i, h + 0.024, z * (d / 2 + 0.010)) for i in range(8) if i not in (3, 4)], (0, 0, z), 0.007)
    for x in (-1, 1):
        lid.put("rustcap", wk.box((x * (w / 2 + 0.005), h + 0.024, 0), (0.008, 0.040, d - 0.02), 0.003))
    lid.put("rustcap", wk.sweep([(-0.028, h + 0.075, d / 2 + 0.016), (0.028, h + 0.075, d / 2 + 0.016)], 0.012, 8))
    hasp = c.part("Hasp", (0, h + 0.075, d / 2 + 0.022), "Lid")
    hasp.put("rustcap", wk.solid([(-0.030, 0.0), (0.030, 0.0), (0.030, -0.075), (0.014, -0.098), (-0.014, -0.098), (-0.030, -0.075)], 0.010, 0.003), at(0, h + 0.075, d / 2 + 0.028))
    rivets(hasp, "rustcap", [(0, h + 0.05, d / 2 + 0.034), (0, h - 0.004, d / 2 + 0.034)], (0, 0, 1), 0.007)
    hasp.move(0.10, 0.34, turn=(-75, 0, 0)).move(0.55, 0.9, turn=(60, 0, 0))
    lid.move(0.28, 0.82, turn=(-103, 0, 0), ease="lid")
    # Straw bed.
    straw(body, (0, 0.085, 0), (0.64, 0.045, 0.215), 620, 11, 0.17, 0.0038)
    straw(body, (0, 0.135, 0), (0.62, 0.014, 0.20), 230, 12, 0.15, 0.0034)
    body.put("hemp", wk.box((0, 0.07, 0), (w - 0.09, 0.08, d - 0.09), 0.02))
    # The fork, on a long ash-brown shaft.
    pivot = Vector((0.27, 0.178, 0.065))
    end = Vector((-0.60, 0.178, -0.085))
    way = (pivot - end).normalized()
    side = Vector((-way.z, 0, way.x))
    fork = c.part("Fork", pivot)
    fork.put("oak", wk.sweep([end, end.lerp(pivot, 0.5), pivot], lambda f: 0.022 - 0.003 * f, 12))
    fork.put("oak", wk.pebble(end, (0.026, 0.024, 0.026), 3, 0.04, 2))
    for f, turns in ((0.50, 9), (0.82, 8)):
        base = end.lerp(pivot, f)
        for k in range(turns):
            fork.put("hemp", wk.torus((0, 0, 0), 0.0235, 0.0055, "Y", 14, 5), wk.aim(way, base + way * 0.0112 * k) @ at(0, 0, 0, rx=8))
    fork.put("marshsteel", wk.sweep([pivot - way * 0.03, pivot + way * 0.09], 0.024, 10))
    neck = pivot + way * 0.09
    for k in (-1, 0, 1):
        pts = [neck, neck + way * 0.035 + side * 0.064 * k, neck + way * 0.09 + side * 0.082 * k - Vector((0, 0.012, 0)), neck + way * 0.24 + side * 0.082 * k - Vector((0, 0.008, 0))]
        fork.put("marshsteel", wk.sweep(wk.spline(pts, 22), lambda f: 0.0135 if f < 0.7 else 0.0135 * (1 - (f - 0.7) / 0.31), 8))
    fork.move(0.52, 0.86, shift=(0, 0.095, 0), turn=(0, 0, -16), ease="lid").move(0.72, 0.96, shift=(-0.15, 0, 0))
    # The reaping hook lies flat behind the fork, then stands against the back.
    foot = Vector((0.50, 0.180, -0.075))
    hook = c.part("Hook", foot)
    centre = (foot.x - 0.085, foot.z - 0.07)
    outer, inner = [], []
    for i in range(23):
        a = math.radians(10 - 225 * i / 22)
        width = 0.040 * (1 - i / 22) ** 0.6 + 0.001
        outer.append((centre[0] + 0.108 * math.cos(a), centre[1] + 0.108 * math.sin(a)))
        inner.append((centre[0] + (0.108 - width) * math.cos(a), centre[1] + (0.108 - width) * math.sin(a)))
    flat = at(0, foot.y, 0, rx=90)
    hook.put("marshsteel", wk.solid(outer + inner[::-1][1:], 0.008, 0.002, 1), flat)
    tang = Vector((outer[0][0] - 0.012, foot.y, outer[0][1]))
    hook.put("marshsteel", wk.sweep([tang, foot + Vector((0.022, 0, -0.04))], 0.009, 8))
    hook.put("oak", wk.sweep([foot + Vector((0.022, 0, -0.04)), foot + Vector((0.075, 0, 0.012))], 0.018, 10))
    for k in range(5):
        p = (foot + Vector((0.028, 0, -0.034))).lerp(foot + Vector((0.048, 0, -0.014)), k / 4)
        hook.put("hemp", wk.torus((0, 0, 0), 0.019, 0.004, "Y", 12, 5), wk.aim((0.053, 0, 0.052), p))
    hook.move(0.64, 1.0, turn=(68, 0, 0), ease="lid")
    for slot, name in TIERS:
        low = c.part(name)
        for x in (-0.36, 0.36):
            for z in (-1, 1):
                low.put(slot, wk.box((x, (h - 0.044) / 2, z * (d / 2 + 0.006)), (0.055, h - 0.046, 0.009), 0.003))
                rivets(low, slot, [(x, y, z * (d / 2 + 0.012)) for y in (0.03, 0.11, 0.19)], (0, 0, z))
        for x in (-1, 1):
            for z in (-1, 1):
                low.put(slot, wk.box((x * (w / 2 - 0.066), 0.030, z * (d / 2 + 0.010)), (0.15, 0.050, 0.010), 0.004))
                low.put(slot, wk.box((x * (w / 2 + 0.010), 0.030, z * (d / 2 - 0.066)), (0.010, 0.050, 0.15), 0.004))
                rivets(low, slot, [(x * (w / 2 - 0.10), 0.030, z * (d / 2 + 0.016))], (0, 0, z))
        low.put(slot, wk.solid([(-0.085, 0.14), (0.085, 0.14), (0.085, 0.225), (0.048, 0.225), (0.048, 0.152), (-0.048, 0.152), (-0.048, 0.225), (-0.085, 0.225)], 0.010, 0.003), at(0, 0, d / 2 + 0.010))
    return c


# ---------------------------------------------------------------- trunk
@container
def trunk():
    """Clothes trunk, 0.90 m: shaggy stitched hide, domed lid, two pale straps whose buckles
    come undone before the lid swings back."""
    c = Container("hollow_plains_trunk", 51, 1.8)
    w, h, d = 0.90, 0.29, 0.52
    body = c.part("Body")
    for side in (1, -1):
        body.put("saddle", wk.box((0, h / 2, side * (d / 2 - 0.018)), (w, h, 0.036), 0.015, 3))
        body.put("saddle", wk.box((side * (w / 2 - 0.018), h / 2, 0), (0.036, h - 0.002, d - 0.04), 0.012, 3))
        body.put("leather", wk.box((0, h / 2 + 0.012, side * (d / 2 - 0.040)), (w - 0.08, h - 0.05, 0.008), 0.002))
        body.put("leather", wk.box((side * (w / 2 - 0.040), h / 2 + 0.012, 0), (0.008, h - 0.05, d - 0.09), 0.002))
    body.put("leather", wk.box((0, 0.022, 0), (w - 0.05, 0.035, d - 0.05), 0.004))
    x0, z0 = w / 2 - 0.008, d / 2 - 0.008
    for k, z in enumerate((-z0, z0)):
        fur_line(body, [(-x0, h - 0.004, z), (0, h - 0.004, z), (x0, h - 0.004, z)], (0, 0.45, z), 68, 0.031, k + 1)
        fur_line(body, [(-x0, 0.022, z), (0, 0.022, z), (x0, 0.022, z)], (0, -0.1, z), 44, 0.022, k + 3)
        for j, x in enumerate((-x0, x0)):
            fur_line(body, [(x, 0.02, z), (x, h / 2, z), (x, h, z)], (x, 0, z * w / d), 24, 0.028, 7 + 2 * k + j)
    for j, x in enumerate((-x0, x0)):
        fur_line(body, [(x, h - 0.004, -z0), (x, h - 0.004, 0), (x, h - 0.004, z0)], (x, 0.45, 0), 40, 0.031, 20 + j)
        fur_line(body, [(x, 0.022, -z0), (x, 0.022, 0), (x, 0.022, z0)], (x, -0.1, 0), 26, 0.022, 24 + j)

    def stitch(part, a, b, across, count):
        a, b, s = Vector(a), Vector(b), Vector(across).normalized() * 0.011
        for i in range(count):
            p = a.lerp(b, (i + 0.5) / count)
            part.put("barkcord", wk.sweep([p - s, p + s], 0.0028, 4))

    for x in (-0.41, 0.0, 0.41):
        stitch(body, (x, 0.04, d / 2 + 0.001), (x, h - 0.03, d / 2 + 0.001), (1, 0.25, 0), 8)
    for side in (-1, 1):
        stitch(body, (side * (w / 2 + 0.001), 0.045, d / 2 - 0.05), (side * (w / 2 + 0.001), h - 0.045, d / 2 - 0.05), (0, 0.3, 1), 7)
    # Lock plate.
    body.put("rustcap", wk.solid([(-0.038, 0.185), (-0.030, 0.263), (0.030, 0.263), (0.038, 0.185), (0.016, 0.168), (-0.016, 0.168)], 0.012, 0.004), at(0, 0, d / 2 + 0.006))
    body.put("rustcap", wk.torus((0, 0.212, d / 2 + 0.013), 0.017, 0.005, "Z", 16, 6, 1.4))
    body.put("blackwood", wk.box((0, 0.212, d / 2 + 0.010), (0.008, 0.030, 0.006), 0.001))

    def dome(a, r=0.0):
        """Point of the lid's section: a from 0 (front edge) to pi (back edge)."""
        cs, sn = math.cos(a), max(0.0, math.sin(a))
        return h + 0.004 + (0.235 + r) * sn**0.62, (d / 2 - 0.004 + r) * math.copysign(abs(cs) ** 0.72, cs)

    hinge = (0, h + 0.004, -d / 2 - 0.006)
    lid = c.part("Lid", hinge)
    lid.put("saddle", surface(lambda u, v: (-w / 2 + 0.008 + (w - 0.016) * u, *dome(math.pi * v)), 8, 28, 0.020))
    lid.put("leather", surface(lambda u, v: (-w / 2 + 0.035 + (w - 0.07) * u, *dome(math.pi * v, -0.022)), 6, 22, 0.004))
    for side in (-1, 1):
        outline = [(dome(math.pi * j / 28)[1], dome(math.pi * j / 28)[0]) for j in range(29)]
        lid.put("saddle", wk.solid(outline, 0.028, 0.006), at(side * (w / 2 - 0.018), 0, 0, ry=-90))
        x = side * (w / 2 - 0.006)
        rim = [(x, *dome(math.pi * j / 12)) for j in range(13)]
        fur_line(lid, rim, (side, 0.0, 0), 40, 0.030, 30 + side)
        fur_line(lid, [(x, dome(math.pi * j / 12, -0.004)[0], dome(math.pi * j / 12, -0.004)[1]) for j in range(13)], (side * 0.7, 0.8, 0), 40, 0.028, 33 + side)
        fur_line(lid, [(x, h + 0.022, -z0), (x, h + 0.022, 0), (x, h + 0.022, z0)], (side, -0.2, 0), 26, 0.021, 36 + side)
    for k, z in enumerate((-z0 + 0.004, z0 - 0.004)):
        fur_line(lid, [(-x0, h + 0.022, z), (0, h + 0.022, z), (x0, h + 0.022, z)], (0, 0.0, z), 54, 0.026, 40 + k)
    for j in range(17):
        a = math.pi * (j + 0.7) / 18.4
        y, z = dome(a, 0.002)
        lid.put("barkcord", wk.sweep([(-0.012, y, z), (0.012, *dome(a + 0.03, 0.002))], 0.0028, 4))
    cord(lid, "barkcord", [(0.0, *dome(math.pi * j / 20, 0.001)) for j in range(21)], 0.0016, 4, 40)
    rng = random.Random(9)
    pelt = wk.Shape()
    for _ in range(520):
        x, a = rng.uniform(-w / 2 + 0.02, w / 2 - 0.02), rng.uniform(0.1, math.pi - 0.1)
        if 0.15 < abs(x) < 0.27:
            continue
        y, z = dome(a, -0.001)
        y1, z1 = dome(a - 0.11 if a < math.pi / 2 else a + 0.11, 0.004)
        blade_of_grass(pelt, (x, y, z), (x + rng.uniform(-0.01, 0.01), y1, z1), 0.0035, rng.uniform(0, 6))
    lid.put("saddle", pelt)
    lid.move(0.34, 0.96, turn=(-104, 0, 0), ease="lid")
    for x in (-0.21, 0.21):
        over = [(x, *dome(math.pi * j / 24, 0.012)) for j in range(25)]
        lid.put("reed", wk.sweep(over, 1.0, section=[(a * 0.031, b * 0.006) for a, b in binder.BELT], up=[(0, q[1] - h, q[2]) for q in over]))
        for edge in (-0.022, 0.022):
            cord(lid, "ochrecord", [(x + edge, *dome(math.pi * j / 24, 0.019)) for j in range(25)], 0.0022, 4, 60)
        # Hinge loops at the back.
        lid.put("reed", wk.sweep([(x - 0.034, h + 0.012, -d / 2 - 0.012), (x + 0.034, h + 0.012, -d / 2 - 0.012)], 0.012, 8))
        flap = c.part("Flap" + ("L" if x < 0 else "R"), (x, h + 0.01, d / 2 + 0.014))
        binder.belt(flap, [(x, h + 0.012, d / 2 + 0.010), (x, 0.24, d / 2 + 0.022), (x, 0.17, d / 2 + 0.022), (x, 0.11, d / 2 + 0.020)], (0, 0, 1), 0.056, 0.006, "reed")
        flap.put("reed", wk.solid([(x - 0.028, 0.114), (x + 0.028, 0.114), (x, 0.082)], 0.007, 0.002), at(0, 0, d / 2 + 0.021))
        t0 = 0.14 if x < 0 else 0.22
        flap.move(t0, t0 + 0.24, turn=(-62, 0, 0), ease="lid").move(0.55, 0.9, turn=(48, 0, 0))
        binder.belt(body, [(x, 0.0, d / 2 + 0.008), (x, 0.09, d / 2 + 0.008), (x, 0.17, d / 2 + 0.008)], (0, 0, 1), 0.062, 0.006, "reed")
        tongue = c.part("Buckle" + ("L" if x < 0 else "R"), (x, 0.172, d / 2 + 0.03))
        binder.buckle(body, at(x, 0.172, d / 2 + 0.034), 0.084, 0.074, "rustcap")
        tongue.put("rustcap", wk.sweep([(x, 0.172, d / 2 + 0.040), (x, 0.210, d / 2 + 0.040)], 0.0036, 6))
        tongue.move(t0 - 0.12, t0, turn=(62, 0, 0))
        binder.belt(body, [(x, 0.0, -d / 2 - 0.006), (x, h, -d / 2 - 0.006)], (0, 0, -1), 0.062, 0.006, "reed")
    # Folded clothes on the left, roll and grey blanket on the right, the straw hat on top.
    body.put("hemp", wk.box((0, 0.12, 0), (w - 0.10, 0.18, d - 0.10), 0.025, 3))

    def folded(slot, centre, size, seed, turn=0.0):
        x, y, z = centre
        sx, sy, sz = size
        for k in (-1, 1):
            body.put(slot, binder.soft_box((0, k * sy * 0.23, 0), (sx, sy * 0.54, sz), 5, 0.1, seed + k, 9, 28), at(x, y, z, ry=turn))
        body.put(slot, wk.sweep([(-sx / 2 + 0.03, 0, sz / 2 - 0.016), (sx / 2 - 0.03, 0, sz / 2 - 0.016)], sy * 0.40, 10), at(x, y, z, ry=turn))

    for k, (slot, turn) in enumerate((("redcord", 1), ("golddust", -2), ("navycloth", 3))):
        folded(slot, (-0.215, 0.258 + 0.053 * k, 0.012), (0.37, 0.056, 0.36), 60 + k, turn)
    folded("hemp", (-0.245, 0.411, -0.035), (0.25, 0.040, 0.24), 70, 8)
    for k, z in enumerate((-0.08, 0.02)):
        body.put("linen", wk.sweep([(-0.36, 0.430 + 0.001 * k, z), (-0.12, 0.430, z + 0.01)], 0.004, 6))
    folded("greyfur", (0.20, 0.215, 0.055), (0.36, 0.075, 0.30), 66, -4)
    folded("greyfur", (0.20, 0.275, 0.060), (0.34, 0.055, 0.28), 68, 3)
    roll = at(0.19, 0.350, 0.105, ry=-8, rz=90)
    body.put("linen", binder.rolled(0.058, 3.2, 0.013, 0.30, 5), roll)
    body.put("linen", wk.lathe([(0, -0.146), (0.018, -0.146), (0.018, 0.146), (0, 0.146)], 12, 0.0), roll)
    folded("canvas", (0.19, 0.265, -0.11), (0.36, 0.15, 0.13), 72)
    hat = at(0.165, 0.400, -0.048, rx=9, rz=-7)
    body.put("reed", wk.lathe([(0, 0), (0.092, 0.002), (0.160, -0.006), (0.168, 0.004), (0.160, 0.013), (0.09, 0.013), (0.082, 0.02), (0.072, 0.082), (0.052, 0.097), (0.028, 0.092), (0, 0.084)], 40, 0.004), hat)
    for k in range(7):
        r = 0.096 + 0.0092 * k
        body.put("ochrecord", wk.torus((0, 0.0135 - 0.0075 * max(0.0, (r - 0.09) / 0.07), 0), r, 0.0022, seg=32, tube=3), hat)
    for k in (0, 1):
        band = [(0.0855 * math.cos(t), 0.026 + 0.007 * math.sin(9 * t + k * math.pi), 0.0855 * math.sin(t)) for t in (TAU * i / 72 for i in range(72))]
        body.put("ochrecord", wk.sweep(band, 0.0062, 6, closed=True), hat)
    for slot, name in TIERS:
        low = c.part(name)
        for z in (-1, 1):
            low.put(slot, wk.box((0, 0.058, z * (d / 2 + 0.012)), (w + 0.03, 0.036, 0.008), 0.003))
            rivets(low, slot, [(-0.36 + 0.09 * i, 0.058, z * (d / 2 + 0.017)) for i in (0, 1, 4, 7, 8)], (0, 0, z), 0.008)
        for x in (-1, 1):
            low.put(slot, wk.box((x * (w / 2 + 0.012), 0.058, 0), (0.008, 0.036, d + 0.03), 0.003))
            for z in (-1, 1):
                for y in (0.040, h - 0.055):
                    low.put(slot, wk.box((x * (w / 2 - 0.024), y, z * (d / 2 + 0.014)), (0.085, 0.070, 0.009), 0.004))
                    low.put(slot, wk.box((x * (w / 2 + 0.014), y, z * (d / 2 - 0.024)), (0.009, 0.070, 0.085), 0.004))
                    if y < 0.1:
                        rivets(low, slot, [(x * (w / 2 - 0.03), y, z * (d / 2 + 0.020))], (0, 0, z))
    return c


# ---------------------------------------------------------------- casket
@container
def casket():
    """Keepsake casket, 0.25 m: terracotta-red box with a wooden lid; the sun disc turns, then
    the lid swings up on its copper hinges over a clay whistle."""
    c = Container("hollow_plains_casket", 61, 1.7)
    hw, hd, h = 0.125, 0.095, 0.110
    body = c.part("Body")
    body.put("clay", oval([(0, 0), (0.88, 0), (0.95, 0.006), (0.96, 0.018), (1.0, 0.032), (1.02, 0.062), (0.99, 0.092), (0.96, 0.102), (0.97, h), (0.86, h), (0.84, 0.098), (0.84, 0.028), (0, 0.026)], hw, hd, 4.0, 64))
    for y, k in ((0.020, 0.965), (0.102, 0.968)):
        body.put("rustcap", oval([(k - 0.01, y - 0.006), (k + 0.022, y - 0.004), (k + 0.022, y + 0.004), (k - 0.01, y + 0.006)], hw, hd, 4.0, 64))
    # Leather loop on the right.
    loop = [(hw - 0.002, 0.090, 0), (hw + 0.030, 0.104, 0), (hw + 0.058, 0.080, 0), (hw + 0.050, 0.046, 0), (hw + 0.024, 0.032, 0), (hw, 0.034, 0)]
    binder.belt(body, loop, lambda q: (q[0] - hw - 0.022, q[1] - 0.066, 0), 0.030, 0.007, "leather")
    for y in (0.088, 0.036):
        body.put("copper", wk.rivet((hw + 0.008, y + (0.009 if y > 0.06 else 0.004), 0), (0.4, 0.9 if y > 0.06 else -0.3, 0), 0.008))
    body.put("linen", binder.soft_box((0, 0.052, 0), (0.190, 0.056, 0.135), 4, 0.15, 3, 22, 48))
    hinge = (0, h + 0.004, -hd - 0.004)
    lid = c.part("Lid", hinge)
    lid.put("oak", oval([(0, 0.122), (0.80, 0.122), (0.84, 0.113), (0.99, 0.112), (1.03, 0.120), (1.02, 0.136), (0.95, 0.142), (0, 0.143)], hw, hd, 3.4, 64))
    lid.put("ash", oval([(0, 0.1205), (0.74, 0.1205), (0.74, 0.1225), (0, 0.1225)], hw, hd, 3.4, 64))
    for x in (-0.055, 0.055):
        body.put("copper", wk.box((x, h - 0.012, -hd - 0.001), (0.022, 0.026, 0.006), 0.002))
        body.put("copper", wk.sweep([(x - 0.012, h + 0.002, -hd - 0.004), (x + 0.012, h + 0.002, -hd - 0.004)], 0.0048, 8))
        lid.put("copper", wk.box((x, h + 0.011, -hd - 0.001), (0.018, 0.016, 0.006), 0.002))
    lid.move(0.34, 0.96, turn=(-106, 0, 0), ease="lid")
    disc = c.part("Medallion", (0, 0.143, 0), "Lid")
    disc.put("linden", wk.lathe([(0, 0.141), (0.071, 0.141), (0.074, 0.146), (0.068, 0.150), (0.062, 0.148), (0, 0.148)], 48, 0.001))
    spiral = []
    for i in range(70):
        f = i / 69
        a = TAU * 2.1 * f
        r = 0.003 + 0.028 * f
        spiral.append((r * math.cos(a), 0.149, r * math.sin(a)))
    disc.put("waxed", wk.sweep(spiral, 0.0033, 5))
    for i in range(14):
        a = TAU * i / 14
        disc.put("waxed", wk.sweep([(0.040 * math.cos(a), 0.149, 0.040 * math.sin(a)), (0.049 * math.cos(a + 0.09), 0.149, 0.049 * math.sin(a + 0.09)), (0.057 * math.cos(a + 0.2), 0.149, 0.057 * math.sin(a + 0.2))], lambda f: 0.0046 - 0.0026 * f, 5))
    disc.move(0.04, 0.32, turn=(0, -140, 0), ease="lid")
    # Clay whistle: round chamber, mouthpiece, sound hole.
    w_at = at(0.005, 0.090, 0.004, ry=-24)
    body.put("redwood", wk.pebble((-0.014, 0, 0), (0.028, 0.017, 0.023), 2, 0.02, 3), w_at)
    body.put("redwood", wk.sweep([(-0.01, 0.002, 0), (0.024, 0.0, 0), (0.052, -0.004, 0)], lambda f: 0.0135 - 0.004 * f, 10), w_at)
    body.put("blackwood", wk.box((0.052, -0.004, 0), (0.004, 0.006, 0.013), 0.001), w_at)
    body.put("blackwood", wk.box((0.006, 0.0125, 0), (0.014, 0.004, 0.011), 0.001), w_at)
    body.put("redwood", wk.torus((-0.022, 0.014, 0), 0.008, 0.0035, "Y", 14, 6), w_at)
    body.put("blackwood", wk.pebble((-0.022, 0.0145, 0), (0.0055, 0.002, 0.0055), 2, 0.0, 2), w_at)
    for slot, name in TIERS:
        low = c.part(name)
        low.put(slot, oval([(1.0, 0.052), (1.045, 0.055), (1.045, 0.072), (1.0, 0.075)], hw, hd, 4.0, 64))
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            cs, sn = math.cos(a), math.sin(a)
            e = (abs(cs) ** 4 + abs(sn) ** 4) ** -0.25 * 1.05
            low.put(slot, wk.rivet((hw * cs * e, 0.0635, hd * sn * e), (cs, 0, sn), 0.005))
        for x in (-1, 1):
            for z in (-1, 1):
                low.put(slot, wk.pebble((x * hw * 0.80, 0.012, z * hd * 0.80), (0.017, 0.012, 0.017), 2, 0.0, 2))
        low.put(slot, wk.solid([(-0.017, 0.082), (0.017, 0.082), (0.017, 0.105), (-0.017, 0.105)], 0.007, 0.002), at(0, 0, hd + 0.001))
    return c


# ---------------------------------------------------------------- page case
@container
def page_case():
    """Page case, 0.60 m upright: aged leather-brown tube with copper-red bands, braided straps
    and a dark wax cap. The seal cracks, the cap comes off and the rolls slide up."""
    c = Container("hollow_plains_page_case", 71, 2.0)
    r = 0.140
    body = c.part("Body")
    body.put("leather", wk.lathe([(0, 0), (0.132, 0), (r, 0.012), (r, 0.495), (0.134, 0.500), (0.128, 0.495), (0.128, 0.030), (0, 0.028)], 48, 0.002))
    body.put("blackwood", wk.lathe([(0, 0.031), (0.1265, 0.031), (0.1265, 0.040), (0, 0.040)], 32, 0.0))
    for y0, y1 in ((0.004, 0.066), (0.432, 0.498)):
        body.put("rustcap", wk.lathe([(r - 0.002, y0), (r + 0.008, y0 + 0.004), (r + 0.008, y0 + 0.014), (r + 0.004, y0 + 0.018), (r + 0.004, y1 - 0.018), (r + 0.008, y1 - 0.014), (r + 0.008, y1 - 0.004), (r - 0.002, y1)], 48, 0.0015))
    for k in range(20):
        y = 0.085 + 0.017 * k
        body.put("hidecord", wk.sweep([(-0.009, y, r * 0.999), (0.009, y + 0.007, r * 0.999)], 0.0022, 4))
    body.put("hidecord", wk.sweep([(0, 0.068, r), (0, 0.430, r)], 0.003, 5))
    for s in (-1, 1):
        # Ring lugs and the braided strap that loops down to the ground.
        for y in (0.452,):
            body.put("rustcap", wk.box((s * (r + 0.014), y, 0), (0.022, 0.050, 0.046), 0.005))
            body.put("copper", wk.torus((s * (r + 0.034), y - 0.008, 0), 0.020, 0.0055, "Z", 20, 7))
        path = [(s * (r + 0.036), 0.425, 0), (s * 0.214, 0.360, 0.004), (s * 0.245, 0.215, 0.010), (s * 0.272, 0.080, 0.016), (s * 0.252, 0.014, 0.022), (s * 0.206, 0.016, 0.022), (s * 0.180, 0.090, 0.012), (s * 0.160, 0.200, 0.004), (s * (r + 0.011), 0.270, 0)]
        pts = wk.spline(path, 70)
        ups = []
        for i in range(70):
            t = Vector(pts[min(i + 1, 69)]) - Vector(pts[max(i - 1, 0)])
            ups.append(Vector((-t.y, t.x, 0)).normalized() * -s)
        body.put("ochrecord", wk.sweep(pts, 1.0, section=[(a * 0.019, b * 0.007) for a, b in binder.BELT], up=ups))
        for i in range(1, 68, 2):
            p, q, u = Vector(pts[i]), Vector(pts[i + 1]), ups[i]
            across = (q - p).normalized().cross(u).normalized()
            for k in (-1, 1):
                body.put("waxed", wk.sweep([p + across * 0.015 * k + u * 0.008, q + u * 0.0095], 0.0034, 4))
        body.put("rustcap", wk.box((s * (r + 0.010), 0.268, 0), (0.014, 0.040, 0.048), 0.004))
        rivets(body, "copper", [(s * (r + 0.017), 0.268, 0)], (s, 0, 0), 0.009)
    # The cap, domed and dark, with the wheat ear pressed in its seal.
    cap = c.part("Cap", (0, 0.500, 0))
    cap.put("horn", wk.lathe([(0.129, 0.501), (0.150, 0.501), (0.151, 0.535), (0.142, 0.562), (0.115, 0.580), (0.070, 0.590), (0, 0.593), (0, 0.572), (0.090, 0.566), (0.127, 0.535)], 48, 0.003))
    cap.put("rustcap", wk.torus((0, 0.511, 0), 0.150, 0.0065, seg=48, tube=6))
    seal = wk.lathe([(0, 0.588), (0.082, 0.586), (0.088, 0.593), (0.080, 0.601), (0.070, 0.598), (0.064, 0.594), (0, 0.595)], 48, 0.002)
    seal.verts = [(x * (1 + 0.045 * math.sin(7 * math.atan2(z, x))), y, z * (1 + 0.045 * math.sin(7 * math.atan2(z, x)))) for x, y, z in seal.verts]
    cap.put("glue", seal)
    cap.put("brass", wk.sweep([(-0.004, 0.597, 0.046), (0, 0.598, -0.030)], 0.0030, 5))
    for k in range(5):
        for s in (-1, 1):
            z = 0.022 - 0.016 * k
            cap.put("brass", wk.pebble((0, 0, 0), (0.0052, 0.0042, 0.014), 2, 0.0, 2), at(s * 0.0095, 0.598, z, ry=s * -34))
    cap.put("brass", wk.pebble((0, 0.598, -0.048), (0.0055, 0.0042, 0.015), 2, 0.0, 2))
    # The wax bead that seals the joint, in two halves that break away.
    for name, s in (("SealL", -1), ("SealR", 1)):
        centre = Vector((s * 0.022, 0.500, r + 0.014))
        half = c.part(name, centre)
        half.put("glue", wk.pebble(centre, (0.026, 0.030, 0.011), 4 + s, 0.16, 3))
        half.put("glue", wk.torus((centre.x, centre.y, centre.z + 0.009), 0.012, 0.0035, "Z", 14, 5))
        half.move(0.06, 0.16, shift=(s * 0.022, 0.006, 0.012), turn=(0, 0, -s * 25))
        half.move(0.16, 0.46, shift=(s * 0.040, -0.489, 0.075), turn=(-90, 0, -s * 60), ease="drop")
    cap.move(0.16, 0.36, shift=(0, 0.13, 0))
    cap.move(0.30, 0.60, shift=(0.255, 0, 0.245), turn=(0, 40, 0))
    cap.move(0.48, 0.70, shift=(0, -0.630, 0), ease="drop")
    cap.move(0.70, 0.77, shift=(0, 0.014, 0)).move(0.77, 0.84, shift=(0, -0.014, 0), ease="drop")
    # Three rolled pages and a map.
    rolls = (("RollA", -0.060, 0.012, 0.034, 0.170, (-2, 0, 5.5), "parchment"),
             ("RollB", 0.036, 0.050, 0.031, 0.185, (5, 0, -4), "linen"),
             ("RollC", 0.062, -0.018, 0.029, 0.150, (-3, 0, -6.5), "parchment"))
    for i, (name, x, z, radius, rise, tilt, slot) in enumerate(rolls):
        part = c.part(name, (x, 0.041, z))
        part.put(slot, binder.rolled(radius, 2.6, 0.006, 0.440, 3 + i), at(x, 0.262, z, ry=50 * i))
        part.put("linen", wk.lathe([(0, 0.05), (radius * 0.34, 0.048), (radius * 0.34, 0.478), (0, 0.476)], 12, 0.0), at(x, 0, z))
        for k in range(3):
            part.put("ochrecord", wk.torus((x, 0.318 + 0.009 * k, z), radius * 1.02, 0.0042, seg=24, tube=5))
        t0 = 0.66 + 0.06 * i
        part.move(t0, t0 + 0.20, shift=(0, rise, 0), turn=tilt, ease="lid")
    sheet = c.part("Map", (-0.01, 0.041, -0.085))

    def page(u, v):
        a = math.radians(216 + 98 * u)
        y = 0.045 + v * (0.425 + 0.018 * math.sin(u * 11) * (v > 0.9) - 0.03 * u * (v > 0.9))
        return (0.104 * math.cos(a), y, 0.104 * math.sin(a))

    sheet.put("parchment", surface(page, 18, 10, 0.0025))
    rng = random.Random(13)
    for i in range(9):
        u, v = rng.uniform(0.1, 0.8), 0.45 + 0.055 * i
        line = []
        for k in range(5):
            x, y, z = page(min(1, max(0, u + 0.06 * k + rng.uniform(-0.02, 0.02))), min(0.9, v + rng.uniform(-0.035, 0.035)))
            line.append((x * 0.985, y, z * 0.985))
        sheet.put("hidecord", wk.sweep(line, 0.0011, 3))
    sheet.move(0.70, 0.95, shift=(0, 0.160, 0), turn=(-3, 0, 2), ease="lid")
    for slot, name in TIERS:
        low = c.part(name)
        for y in (0.095, 0.385):
            low.put(slot, wk.ring_band(y, 0.017, r - 0.001, 0.006, 32))
            for i in range(6):
                a = TAU * (i + 0.25) / 6
                low.put(slot, wk.rivet(((r + 0.007) * math.cos(a), y, (r + 0.007) * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.007))
        for a in (math.pi / 2 - 0.62, math.pi / 2 + 0.62, -math.pi / 2):
            low.put(slot, wk.sweep([((r + 0.003) * math.cos(a), y, (r + 0.003) * math.sin(a)) for y in (0.108, 0.372)], 0.008, 5))
    return c


# ---------------------------------------------------------------- cache
def turf(part, inner, outer, count, height, seed, slots=("mossreed", "greenreed"), y=0.004):
    """Short grass in a ring."""
    rng = random.Random(seed)
    shapes = [wk.Shape() for _ in slots]
    for i in range(count):
        a = rng.uniform(0, TAU)
        r = math.sqrt(rng.uniform(inner**2, outer**2))
        p = Vector((r * math.cos(a), y, r * math.sin(a)))
        for _ in range(3):
            tip = p + Vector((rng.uniform(-0.025, 0.025), height * rng.uniform(0.5, 1.2), rng.uniform(-0.025, 0.025)))
            blade_of_grass(shapes[i % len(slots)], p + Vector((rng.uniform(-0.01, 0.01), -0.003, rng.uniform(-0.01, 0.01))), tip, 0.0055, rng.uniform(0, 6))
    for slot, shape in zip(slots, shapes):
        part.put(slot, shape)


def annulus(part, slot, inner, outer, y0, y1, seg=56, wobble=0.0, seed=1):
    part.put(slot, wk.lathe([(inner, y0), (outer, y0), (outer, y1), (inner, y1), (inner, y0)], seg, 0.0, 1.0, 0, wobble, random.Random(seed)))


def pot(part, slot, spot, size, seed):
    """A provision jar with a wooden bung under a tied cloth."""
    s = size
    m = at(*spot, ry=seed * 37)
    part.put(slot, wk.lathe([(0, 0), (0.62 * s, 0), (0.92 * s, 0.30 * s), (1.0 * s, 0.85 * s), (0.86 * s, 1.35 * s), (0.56 * s, 1.60 * s), (0.60 * s, 1.72 * s), (0, 1.72 * s)], 28, 0.01), m)
    frill = wk.lathe([(0, 1.83 * s), (0.62 * s, 1.80 * s), (0.70 * s, 1.68 * s), (0.86 * s, 1.44 * s), (0.82 * s, 1.43 * s), (0.62 * s, 1.60 * s), (0, 1.70 * s)], 40, 0.0)
    frill.verts = [(x, y + (0.07 * s * math.sin(9 * math.atan2(z, x) + seed) if math.hypot(x, z) > 0.75 * s else 0), z) for x, y, z in frill.verts]
    part.put("linen", frill, m)
    part.put("hemp", wk.torus((0, 1.67 * s, 0), 0.69 * s, 0.07 * s, seg=28, tube=6), m)
    part.put("linden", wk.lathe([(0, 1.80 * s), (0.54 * s, 1.80 * s), (0.56 * s, 2.0 * s), (0.50 * s, 2.04 * s), (0, 2.04 * s)], 28, 0.006), m)
    part.put("ash", wk.torus((0, 2.04 * s, 0), 0.34 * s, 0.015 * s, seg=20, tube=4), m)


def sod(part, seed=23):
    """The strip of sod round the pit. The ground of the level has one height for each metre, so
    the hollow dug for the pit is 3 m wide: this covers it, level with the ground, and thins out
    into it (design/mechanics/scrigni-e-ricompense.md)."""
    rng = random.Random(seed)
    # Green only by the damp clay of the pit, then the bare dry earth of the plain.
    for slot, rows in (("mossreed", [(0.80, -0.05), (0.80, -0.008), (1.02, -0.004), (1.12, 0.004)]),
                       ("plainsoil", [(1.12, 0.004), (1.28, 0.010), (1.50, 0.012), (1.68, 0.0), (1.86, -0.05)])):
        lip = wk.lathe(rows[::-1], 72,  # from outside in: the face looks up
                       0.0, 1.0, 0, 0.0)
        lip.verts = [(x * k, y, z * k) for x, y, z in lip.verts for k in [1 + (0.035 * math.sin(5 * math.atan2(z, x) + 1) + 0.022 * math.sin(11 * math.atan2(z, x))) * min(1.0, max(0.0, math.hypot(x, z) - 0.95) / 0.3)]]
        part.put(slot, lip)
    turf(part, 1.00, 1.22, 330, 0.066, seed, ("mossreed", "greenreed", "reed"), 0.006)
    # Longer and drier outwards, until it is the grass of the plain.
    for inner, outer, count, height, slots in ((1.12, 1.50, 620, 0.09, ("plainstraw", "plainstraw", "reed")), (1.30, 1.80, 820, 0.15, ("plainstraw",)), (1.50, 1.95, 520, 0.24, ("plainstraw",))):
        turf(part, inner, outer, count, height, rng.randrange(99), slots, 0.004)


@container
def cache():
    """Hidden cache (plate 06), a clay-lined pit 1.12 m wide and 0.44 m deep under a turfed stone
    slab. A pole lying by is set under the front edge, levers it, and the slab slides back off.
    Origin: ground level at the centre of the pit; the pit goes BELOW the ground, in the hollow
    that the level digs for it ("hollow" in its row), and a strip of sod closes the gap."""
    c = Container("hollow_plains_cache", 81, 4.0)
    body = c.part("Body")
    rng = random.Random(17)
    floor = -0.44
    body.put("rawclay", wk.lathe([(0, floor - 0.03), (0.59, floor - 0.03), (0.59, floor), (0, floor + 0.004)], 40, 0.0))
    for course, (y0, y1) in enumerate(((floor, -0.23), (-0.23, -0.02))):
        for k in range(15):
            a0 = TAU * (k + 0.5 * course) / 15 + 0.006
            a1 = a0 + TAU / 15 - 0.012
            r = 0.558 + rng.uniform(-0.006, 0.008)
            face = lambda u, v: (r * math.cos(a1 - (a1 - a0) * u), y0 + 0.004 + (y1 - y0 - 0.006) * v, r * math.sin(a1 - (a1 - a0) * u))  # noqa: E731, B023
            body.put("clay", surface(face, 3, 2, -0.045))
    annulus(body, "rawclay", 0.59, 0.63, floor - 0.03, -0.005, 40)
    for k in range(22):
        a = TAU * k / 22
        body.put("clay", wk.box((0, 0, 0), (0.105, 0.052, 0.150), 0.018, 2), at((0.625) * math.cos(a), 0.006 + rng.uniform(-0.004, 0.003), 0.625 * math.sin(a), ry=-math.degrees(a)))
    annulus(body, "mossreed", 0.68, 0.82, -0.006, 0.006, 56, 0.004, 3)
    turf(body, 0.69, 0.83, 170, 0.048, 5)
    sod(c.part("Sod"))
    straw(body, (0, floor + 0.022, 0), (0.37, 0.014, 0.37), 220, 6, 0.20, 0.0045)
    straw(body, (0, floor + 0.022, 0), (0.24, 0.012, 0.50), 90, 8, 0.18, 0.0045)
    y = floor + 0.02
    pot(body, "clay", (-0.035, y, -0.285), 0.155, 1)
    pot(body, "canvas", (-0.30, y, -0.02), 0.158, 2)
    # Little basket with coins and a sickle handle.
    bx, bz = 0.245, -0.30
    for k in range(5):
        ring = [(bx + (0.13 + 0.004 * k) * math.cos(t), y + 0.012 + 0.022 * k, bz + (0.13 + 0.004 * k) * math.sin(t)) for t in (TAU * i / 32 for i in range(32))]
        body.put("barkcord" if k % 2 else "hidecord", wk.sweep(ring, 0.012, 5, closed=True))
    body.put("barkcord", wk.lathe([(0, y), (0.125, y), (0.125, y + 0.06), (0, y + 0.065)], 24, 0.0), at(0, 0, 0))
    body.put("hidecord", braid([(bx + 0.15 * math.cos(t), y + 0.125, bz + 0.15 * math.sin(t)) for t in (TAU * i / 24 for i in range(25))], 0.015, 16, 110))
    for i in range(18):
        a, rr = i * 2.4, 0.09 * math.sqrt((i + 0.5) / 18)
        coin(body, (bx + rr * math.cos(a), y + 0.066 + 0.0028 * (18 - i), bz + rr * math.sin(a)), 0.032, "brass", (rng.uniform(-18, 18), rng.uniform(-18, 18)), 9)
    body.put("oak", wk.sweep([(bx - 0.08, y + 0.13, bz - 0.04), (bx + 0.06, y + 0.17, bz + 0.02)], 0.020, 8))
    # Checked blanket, folded, over a small wooden box.
    body.put("valewood", wk.box((0, 0, 0), (0.20, 0.13, 0.15), 0.008), at(0.27, y + 0.065, 0.27, ry=-24))
    for x in (-0.055, 0.055):
        body.put("rustcap", wk.box((x, 0, 0), (0.022, 0.136, 0.156), 0.003), at(0.27, y + 0.065, 0.27, ry=-24))
    turn = at(0.20, y + 0.17, 0.045, ry=-22, rz=5)
    for k in range(3):
        body.put("linen", binder.soft_box((0, -0.050 + 0.048 * k, 0), (0.37 - 0.008 * k, 0.054, 0.31 - 0.01 * k), 6, 0.05, 80 + k, 12, 48), turn)
    body.put("linen", wk.sweep([(-0.15, -0.004, 0.150), (0.15, -0.004, 0.150)], 0.052, 12), turn)
    top = 0.075
    for slot, xs, width in (("coralcloth", (-0.085, 0.085), 0.030), ("navycloth", (-0.015,), 0.018), ("navycloth", (0.135,), 0.014)):
        for x in xs:
            body.put(slot, wk.box((x, top, 0), (width, 0.004, 0.25), 0.001), turn)
            body.put(slot, wk.box((x, 0.012, 0.201), (width, 0.085, 0.004), 0.001), turn)
    for slot, zs, width in (("coralcloth", (-0.055,), 0.030), ("navycloth", (0.05,), 0.020), ("coralcloth", (0.095,), 0.012)):
        for z in zs:
            body.put(slot, wk.box((0, top + 0.001, z), (0.31, 0.004, width), 0.001), turn)
    # Cloth roll, drawstring sack and a little pile of coins in front.
    body.put("linen", binder.rolled(0.055, 2.8, 0.013, 0.23, 9), at(-0.27, y + 0.057, 0.235, ry=58, rz=90))
    for x in (-0.05, 0.05):
        body.put("hemp", wk.torus((0, x, 0), 0.059, 0.005, seg=24, tube=5), at(-0.27, y + 0.057, 0.235, ry=58, rz=90))
    sack(body, (-0.035, y - 0.004, 0.19), 0.125, "linen", 6, "waxed")
    for i, (x, z, n) in enumerate(((0.025, 0.375, 4), (0.085, 0.345, 3), (0.055, 0.42, 2), (-0.015, 0.425, 1), (0.11, 0.405, 1))):
        for k in range(n):
            coin(body, (x + rng.uniform(-0.005, 0.005), y + 0.01 + 0.013 * k, z), 0.036, "brass")
    # The slab, resting on the clay curb, hinging about its back edge while it is levered.
    slab = c.part("Slab", (0, 0.032, -0.66))
    outline = []
    for i in range(22):
        a = TAU * i / 22
        r = 0.67 + rng.uniform(-0.028, 0.022)
        outline.append((r * math.cos(a), r * math.sin(a)))
    slab.put("stone", wk.solid(outline, 0.125, 0.035, 2), at(0, 0.096, 0, rx=90))
    for k in range(26):
        a = TAU * k / 26 + rng.uniform(-0.05, 0.05)
        slab.put("stone", wk.pebble((0.645 * math.cos(a), rng.uniform(0.070, 0.115), 0.645 * math.sin(a)), (0.055, 0.038, 0.055), 100 + k, 0.2, 2))
    slab.put("bark", wk.lathe([(0, 0.150), (0.655, 0.150), (0.665, 0.172), (0.60, 0.200), (0.35, 0.215), (0, 0.222)], 44, 0.0, 1.0, 0, 0.006, random.Random(4)))
    slab.put("mossreed", wk.lathe([(0, 0.196), (0.585, 0.196), (0.56, 0.214), (0.35, 0.229), (0, 0.236)], 44, 0.0, 1.0, 0, 0.005, random.Random(5)))
    turf(slab, 0.0, 0.62, 250, 0.08, 7, ("mossreed", "reed", "greenreed"), 0.215)
    turf(slab, 0.15, 0.62, 80, 0.17, 12, ("reed",), 0.21)
    roots = wk.Shape()
    for i in range(130):
        a = rng.uniform(0, TAU)
        p = Vector((0.652 * math.cos(a), rng.uniform(0.150, 0.176), 0.652 * math.sin(a)))
        out = Vector((math.cos(a), 0, math.sin(a)))
        blade_of_grass(roots, p - out * 0.015, p + out * rng.uniform(0.015, 0.05) - Vector((0, rng.uniform(0.02, 0.095), 0)), 0.0055, rng.uniform(0, 6))
    slab.put("bark", roots)
    slab.move(0.24, 0.46, turn=(-12, 0, 0))
    slab.move(0.50, 0.90, shift=(0, 0, -1.40), turn=(12, 0, 0))
    slab.move(0.80, 0.92, shift=(0, -0.032, 0), ease="drop")
    # The lever: lies on the grass to the right, then goes under the front edge.
    tip = Vector((0.98, 0.034, 0.10))
    lever = c.part("Lever", tip)
    lever.put("oak", wk.sweep([tip + Vector((0, -0.006, 0.0)), tip + Vector((0, 0, 0.14))], lambda f: 0.014 + 0.014 * f, 10))
    lever.put("oak", wk.sweep(wk.spline([tip + Vector((0, 0, 0.13)), tip + Vector((0.008, 0, 0.62)), tip + Vector((-0.006, 0, 1.05)), tip + Vector((0, 0, 1.45))], 24), lambda f: 0.028 + 0.004 * math.sin(f * 9), 10))
    lever.put("marshiron", wk.sweep([tip + Vector((0, -0.004, 0.035)), tip + Vector((0, -0.002, 0.085))], 0.023, 10))
    home = (-0.98, 0.0, 0.60)
    lever.move(0.02, 0.22, shift=(home[0], 0.0, home[2]), turn=(-22, 0, 0))
    lever.move(0.02, 0.12, shift=(0, 0.20, 0)).move(0.12, 0.23, shift=(0, -0.20, 0))
    lever.move(0.24, 0.46, shift=(0, 0.245, -0.012), turn=(8, 0, 0))
    lever.move(0.54, 0.74, shift=(-home[0], -0.245, 0.012 - home[2]), turn=(14, 0, 0))
    return c


# ---------------------------------------------------------------- the far-away sign
@container
def cache_sign():
    """A ring of short grass round the spot and a forked stake with a ribbon. Origin: centre of
    the ring, on the ground (the same as the cache)."""
    c = Container("hollow_plains_cache_sign", 91)
    body = c.part("Body")
    annulus(body, "greenreed", 0.85, 0.99, -0.006, 0.005, 72, 0.006, 8)
    turf(body, 0.84, 1.0, 620, 0.058, 9, ("greenreed", "greenreed", "mossreed"))
    base = Vector((1.14, 0.0, 0.10))
    pts = [base + Vector(p) for p in ((0, -0.02, 0), (0.012, 0.28, 0.004), (-0.008, 0.55, 0), (0.022, 0.80, -0.004), (0.040, 0.99, 0))]
    body.put("driftwood", wk.sweep(wk.spline(pts, 30), lambda f: 0.034 - 0.012 * f, 10))
    for branch, r in ((((0.030, 0.91, -0.002), (0.085, 1.04, 0.0), (0.105, 1.11, 0.006)), 0.020), (((0.040, 0.98, 0.0), (0.022, 1.08, 0.0), (0.018, 1.15, -0.004)), 0.018), (((-0.004, 0.50, 0), (-0.048, 0.56, 0.01), (-0.062, 0.61, 0.012)), 0.012)):
        body.put("driftwood", wk.sweep(wk.spline([base + Vector(p) for p in branch], 10), lambda f, r=r: r * (1 - 0.45 * f), 8))
    for i in range(7):
        a = TAU * i / 7
        body.put("bark", wk.pebble(base + Vector((0.052 * math.cos(a), 0.006, 0.052 * math.sin(a))), (0.030, 0.018, 0.030), i, 0.2, 2))
    # Ribbon: two turns, the knot, two tails hanging in the wind.
    knot = base + Vector((0.016, 0.76, 0))
    for k in range(3):
        body.put("redsilk", wk.torus((knot.x - 0.002, knot.y - 0.018 + 0.018 * k, knot.z), 0.029, 0.010, seg=20, tube=6))
    body.put("redsilk", wk.pebble(knot + Vector((0.028, 0, 0.020)), (0.026, 0.024, 0.022), 3, 0.18, 2))
    for k, path in enumerate((((0.03, 0, 0.02), (0.11, -0.03, 0.04), (0.14, -0.15, 0.03), (0.21, -0.27, 0.05), (0.22, -0.37, 0.04)),
                              ((0.03, -0.01, 0.022), (0.065, -0.09, 0.05), (0.06, -0.21, 0.04), (0.10, -0.31, 0.06)))):
        line = wk.spline([knot + Vector(p) for p in path], 24)
        body.put("redsilk", wk.sweep(line, 1.0, section=[(s * (0.026 - 0.004 * k), h * 0.0035) for s, h in binder.BELT], up=[(0.05, 0.25, 1)] * 24))
    return c
