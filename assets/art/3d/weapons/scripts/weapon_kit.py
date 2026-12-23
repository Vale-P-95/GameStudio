"""Mesh kit for the modular weapon parts, v3 (used by build_weapon_parts_v3.py).

Shapes are built as grids in metres with +Y as the weapon's forward axis, and carry:
- UVs in metres that follow the material (V along the grain, U across it), so the shared
  surfaces of build_weapon_surfaces.py keep one density on every part;
- a vertex colour that weapon_part.gdshader reads: R exposed edge (rubbed bare or shiny),
  G open air (dark where pieces meet), B grime, A ground steel (the bright cutting bevel)."""

import math
import random

import bpy  # first: it brings bmesh and mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AO_REACH = 0.02
AO_RAYS = 24
SMOOTH_ANGLE = 42.0


class Shape:
    """Vertices, faces, per-corner UVs and per-vertex grime and ground-steel masks."""

    def __init__(self):
        self.verts = []
        self.faces = []
        self.uvs = []
        self.ground = []
        self.grime = []

    def add(self, other, matrix=None):
        """Append another shape, moved by `matrix`."""
        base = len(self.verts)
        flip = matrix is not None and matrix.determinant() < 0.0
        for v in other.verts:
            self.verts.append(tuple(matrix @ Vector(v)) if matrix is not None else tuple(v))
        for face, uv in zip(other.faces, other.uvs):
            order = range(len(face) - 1, -1, -1) if flip else range(len(face))
            self.faces.append([base + face[i] for i in order])
            self.uvs.append([uv[i] for i in order])
        self.ground += other.ground
        self.grime += other.grime
        return self

    def moved(self, matrix):
        return Shape().add(self, matrix)

    def dirty(self, amount):
        """Spread grime over the whole shape."""
        self.grime = [max(g, amount) for g in self.grime]
        return self


def join(*shapes):
    out = Shape()
    for shape in shapes:
        out.add(shape)
    return out


def turn(axis, degrees, at=(0, 0, 0)):
    """Rotation about an axis through a point."""
    move = Matrix.Translation(at)
    return move @ Matrix.Rotation(math.radians(degrees), 4, axis) @ move.inverted()


def aim(direction, at=(0, 0, 0)):
    """Matrix that takes +Y to `direction` and the origin to `at`."""
    spin = Vector((0, 1, 0)).rotation_difference(Vector(direction).normalized())
    return Matrix.Translation(at) @ spin.to_matrix().to_4x4()


def spline(points, count):
    """Catmull-Rom curve through the points, resampled to `count` even steps."""
    p = [np.array(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    dense = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False):
            a, b, c, d = p[i - 1 : i + 3]
            dense.append(
                0.5
                * (
                    2 * b
                    + (c - a) * t
                    + (2 * a - 5 * b + 4 * c - d) * t * t
                    + (3 * b - a - 3 * c + d) * t**3
                )
            )
    dense.append(p[-2])
    dense = np.array(dense)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))])
    want = np.linspace(0, run[-1], count)
    return np.stack([np.interp(want, run, dense[:, k]) for k in range(dense.shape[1])], axis=1)


def grid(rows, uv_rows, ring=False, ground=None, grime=None):
    """Quads between rows of points. With `ring`, each row closes on itself and its uv row has
    one entry more than its points."""
    out = Shape()
    n = len(rows[0])
    for j, row in enumerate(rows):
        out.verts += [tuple(float(c) for c in p) for p in row]
        out.ground += list(ground[j]) if ground is not None else [0.0] * n
        out.grime += list(grime[j]) if grime is not None else [0.0] * n
    for j in range(len(rows) - 1):
        for i in range(n if ring else n - 1):
            k = (i + 1) % n
            out.faces.append([j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i])
            out.uvs.append(
                [uv_rows[j][i], uv_rows[j][i + 1], uv_rows[j + 1][i + 1], uv_rows[j + 1][i]]
            )
    return out


def rounded(profile, radius=0.0012, steps=3):
    """Round the corners of an (r, y) profile so that they catch the light."""
    out = [profile[0]]
    for before, here, after in zip(profile, profile[1:], profile[2:]):
        a, b, c = (np.array(p, float) for p in (before, here, after))
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        if la < 1e-6 or lc < 1e-6:
            continue
        bend = np.dot((b - a) / la, (c - b) / lc)
        if bend > 0.97:
            out.append(tuple(b))
            continue
        cut = min(radius, la * 0.45, lc * 0.45)
        start, end = b + (a - b) / la * cut, b + (c - b) / lc * cut
        for t in np.linspace(0, 1, steps):
            out.append(tuple((1 - t) ** 2 * start + 2 * t * (1 - t) * b + t * t * end))
    out.append(profile[-1])
    return out


def lathe(profile, seg=24, bevel=0.0012, squash=1.0, facets=0, wobble=0.0, rng=None):
    """Turned shape from (r, y) pairs. `squash` flattens it on Z, `facets` cuts flat sides
    (8 for an octagonal shaft), `wobble` is hand-made unevenness in metres."""
    rng = rng or random.Random(3)
    prof = rounded(profile, bevel) if bevel else list(profile)
    phase = [rng.uniform(0, 6.28) for _ in range(6)]
    if facets:
        seg = facets * 4
    rows, uvs = [], []
    run = 0.0
    big = max(p[0] for p in prof)
    turns = max(1.0, round(2 * math.pi * big / 0.02)) * 0.02
    for j, (r, y) in enumerate(prof):
        if j:
            run += math.hypot(r - prof[j - 1][0], y - prof[j - 1][1])
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = r
            if facets:
                side = 2 * math.pi / facets
                off = (a + side / 2) % side - side / 2
                corner = side / 2 * 0.86
                rr = r * math.cos(side / 2 * 0.9) / math.cos(min(abs(off), corner))
            if wobble and r > 0:
                rr += wobble * (
                    math.sin(a * 2 + y * 19 + phase[0])
                    + 0.6 * math.sin(a * 3 - y * 41 + phase[1])
                    + 0.7 * math.sin(y * 27 + phase[2])
                )
            row.append((rr * math.cos(a), y, rr * math.sin(a) * squash))
        rows.append(row)
        uvs.append([(turns * i / seg, run) for i in range(seg + 1)])
    # +X to +Z turns against the outward normal when Y grows, so the rows go in reverse.
    return grid(rows[::-1], uvs[::-1], ring=True)


def shaft(r_of_y, y0, y1, seg=20, step=0.02, wobble=0.0006, knots=(), facets=0, seed=1, caps=0.004):
    """A long wooden pole: radius function, slight unevenness and knots at (y, angle, size)."""
    n = max(2, int((y1 - y0) / step))
    prof = [(0.0, y0), (r_of_y(y0) - caps, y0), (r_of_y(y0), y0 + caps)]
    prof += [(r_of_y(y), y) for y in np.linspace(y0 + caps, y1 - caps, n)[1:-1]]
    prof += [(r_of_y(y1), y1 - caps), (r_of_y(y1) - caps, y1), (0.0, y1)]
    out = lathe(prof, seg, 0.0, 1.0, facets, wobble, random.Random(seed))
    verts = []
    for x, y, z in out.verts:
        push = 0.0
        a = math.atan2(z, x)
        for ky, ka, size in knots:
            d = math.hypot((y - ky) / 1.8, ((a - ka + math.pi) % (2 * math.pi) - math.pi) * 0.022)
            push += size * math.exp(-((d / 0.011) ** 2))
        r = math.hypot(x, z) or 1.0
        verts.append((x * (1 + push / r), y, z * (1 + push / r)))
    out.verts = verts
    return out


def sweep(path, radius, seg=10, closed=False, section=None, ends=True, up=None, uv_turns=1):
    """Tube along a path. `radius` is a number or a function of 0..1; `section` replaces the
    circle with (side, normal) pairs in metres; `up` fixes the normal of each point."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    tangents = []
    for i in range(n):
        a = pts[i - 1] if (closed or i > 0) else pts[i]
        b = pts[(i + 1) % n] if (closed or i < n - 1) else pts[i]
        tangents.append((b - a).normalized())
    normal = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    normal = (normal - tangents[0] * normal.dot(tangents[0])).normalized()
    normals = [normal]
    for i in range(1, n):
        spin = tangents[i - 1].rotation_difference(tangents[i])
        normals.append((spin @ normals[-1]).normalized())
    if closed and up is None:
        # Spread the twist left at the seam over the loop.
        last = tangents[-1].rotation_difference(tangents[0]) @ normals[-1]
        gap = math.atan2(tangents[0].dot(last.cross(normals[0])), last.dot(normals[0]))
        normals = [
            Matrix.Rotation(gap * i / n, 3, tangents[i]) @ normals[i] for i in range(n)
        ]
    if up is not None:
        normals = [
            (Vector(u) - t * Vector(u).dot(t)).normalized() for u, t in zip(up, tangents)
        ]
    if section is None:
        circle = [2 * math.pi * k / seg for k in range(seg)]
        shape = [(math.sin(a), math.cos(a)) for a in circle]
    else:
        shape = section
    around = [0.0]
    for a, b in zip(shape, shape[1:] + shape[:1]):
        around.append(around[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    rows, uvs, run = [], [], 0.0
    count = n + 1 if closed else n
    for j in range(count):
        i = j % n
        if j:
            run += (pts[i] - pts[i - 1]).length
        f = j / max(1, count - 1)
        r = radius(f) if callable(radius) else radius
        side = tangents[i].cross(normals[i])
        rows.append([pts[i] + (side * s + normals[i] * h) * r for s, h in shape])
        size = r if section is None else 1.0
        uvs.append([(u * size * uv_turns, run) for u in around])
    if ends and not closed:
        for at, where in ((0, 0), (len(rows), n - 1)):
            rows.insert(at, [pts[where]] * len(shape))
            uvs.insert(at, [(u, uvs[0 if at == 0 else -1][0][1]) for u, _ in uvs[0]])
    return grid(rows, uvs, ring=True)


def rope(path, radius, strands=3, pitch=None, seg=5, closed=False, taper=None):
    """Laid rope: strands twisted around the path."""
    pitch = pitch or radius * 7.0
    pts = [Vector(p) for p in path]
    lengths = [0.0]
    for a, b in zip(pts, pts[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    total = lengths[-1] + ((pts[0] - pts[-1]).length if closed else 0.0)
    twists = max(1, round(total / pitch))
    n = max(8, int(twists * 6))
    dense = []
    want = np.linspace(0, total, n, endpoint=not closed)
    loop = pts + ([pts[0]] if closed else [])
    marks = lengths + ([total] if closed else [])
    for k in range(3):
        dense.append(np.interp(want, marks, [p[k] for p in loop]))
    core = [Vector(p) for p in zip(*dense)]
    frames = []
    normal = None
    for i, p in enumerate(core):
        a = core[i - 1] if (closed or i) else p
        b = core[(i + 1) % n] if (closed or i < n - 1) else p
        t = (b - a).normalized()
        if normal is None:
            normal = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        normal = (normal - t * normal.dot(t)).normalized()
        frames.append((p, normal.copy(), t.cross(normal)))
    out = Shape()
    inner = radius * 0.50
    for s in range(strands):
        line = []
        for i, (p, a, b) in enumerate(frames):
            f = i / n if closed else i / (n - 1)
            shrink = taper(f) if taper else 1.0
            w = 2 * math.pi * (twists * f + s / strands)
            line.append(p + (a * math.cos(w) + b * math.sin(w)) * inner * shrink)
        thick = (lambda f: radius * 0.56 * taper(f)) if taper else radius * 0.56
        out.add(sweep(line, thick, seg, closed))
    return out


def helix(y0, y1, r, turns, step=22, start=0.0, squash=1.0):
    """Points and outward normals of a helix around Y. `r` is a number or a function of y."""
    n = max(6, int(abs(turns) * step))
    pts, ups = [], []
    for i in range(n + 1):
        f = i / n
        y = y0 + (y1 - y0) * f
        a = start + 2 * math.pi * turns * f
        rr = r(y) if callable(r) else r
        pts.append((rr * math.cos(a), y, rr * math.sin(a) * squash))
        ups.append((math.cos(a), 0.0, math.sin(a)))
    return pts, ups


def strap(width, thick, crown=0.35):
    """Cross-section of a leather strap: flat underside, soft edges, slightly domed back."""
    w, t = width / 2, thick
    return [
        (-w, 0.0),
        (-w, t * 0.45),
        (-w * 0.86, t * 0.92),
        (-w * 0.4, t * (1.0 + crown * 0.6)),
        (w * 0.4, t * (1.0 + crown * 0.6)),
        (w * 0.86, t * 0.92),
        (w, t * 0.45),
        (w, 0.0),
    ]


def wrap(y0, y1, r, turns, thick=0.002, cover=1.12, step=24, start=0.0):
    """Leather strip wound around a grip, each turn lapping over the last one."""
    width = abs(y1 - y0) / abs(turns) * cover
    pts, ups = helix(y0 + width / 2, y1 - width / 2, r, turns, step, start)
    lean = []
    for k, (s, h) in enumerate(strap(width, thick)):
        lean.append((s, h + (s / width + 0.5) * thick * 0.75))
    return sweep(pts, 1.0, section=lean, up=ups)


def whipping(y0, y1, r, cord=0.0011, rng=None):
    """Tight turns of thin cord, closed by a small tuck."""
    turns = max(2, round((y1 - y0) / (cord * 1.95)))
    pts, ups = helix(y0 + cord, y1 - cord, (lambda y: r(y) + cord * 0.8) if callable(r) else r + cord * 0.8, turns, 18)
    out = sweep(pts, cord, 6, up=ups)
    rr = r((y0 + y1) / 2) if callable(r) else r
    tail = [(0.0, y0 + cord, rr + cord * 2.4), (0.0006, (y0 + y1) / 2, rr + cord * 2.9), (0.0, y1 - cord, rr + cord * 2.4)]
    return out.add(sweep(spline(tail, 8), cord * 0.8, 6))


def ring_band(y, half, r, thick=0.0025, seg=28, rivets=0, squash=1.0):
    """Forged band with a raised lip on both sides."""
    r = r(y) if callable(r) else r
    p = [
        (r - 0.002, y - half),
        (r + thick, y - half),
        (r + thick, y - half * 0.62),
        (r + thick * 0.55, y - half * 0.45),
        (r + thick * 0.55, y + half * 0.45),
        (r + thick, y + half * 0.62),
        (r + thick, y + half),
        (r - 0.002, y + half),
    ]
    out = lathe(p, seg, 0.0008, squash)
    for k in range(rivets):
        a = 2 * math.pi * k / rivets + math.pi / 2
        d = Vector((math.cos(a), 0, math.sin(a)))
        out.add(rivet((r + thick * 0.45) * d + Vector((0, y, 0)), d, min(half * 0.42, 0.0045)))
    return out


def rivet(at, normal, r=0.004, tall=0.55):
    """Hammered dome with a shallow skirt."""
    prof = [(r * 1.0, -r * 0.3), (r, r * 0.10)]
    for k in range(1, 6):
        a = math.pi / 2 * k / 5
        prof.append((r * math.cos(a) if k < 5 else 0.0, r * 0.10 + r * tall * math.sin(a)))
    return lathe(prof, 14, 0.0).moved(aim(normal, at))


def spike(length, r, facets=4, base=0.0):
    """Square or faceted point with crisp corners."""
    rows = [(0.0, base), (r, base), (r * 0.94, base + length * 0.12), (0.0, base + length)]
    prof = [rows[0], rows[1], rows[2]]
    for f in np.linspace(0.12, 1.0, 9)[1:]:
        prof.append((r * 0.94 * (1 - ((f - 0.12) / 0.88) ** 1.12), base + length * f))
    prof[-1] = (0.0, base + length)
    out = lathe(prof, facets * 4, 0.0, facets=facets)
    out.ground = [max(0.0, min(1.0, ((v[1] - base) / length - 0.72) * 5)) for v in out.verts]
    return out


def blade(spine, edge, thick, bevel=0.35, fuller=None, stations=90, double=False, taper=0.45,
          nicks=5, seed=1):
    """Forged blade in the XY plane between two curves that meet at the tip.

    `bevel` is the share of the width ground to a bright edge (each side when `double`),
    `fuller` is (from, to, depth) along the blade, `taper` the thickness left at the tip."""
    rng = random.Random(seed)
    a, b = spline(spine, stations), spline(edge, stations)
    marks = [rng.randrange(int(stations * 0.2), int(stations * 0.92)) for _ in range(nicks)]
    if double:
        prof = [(0.0, 0.0, 1), (0.02, 0.10, 1), (bevel - 0.03, 0.72, 1), (bevel, 0.80, 0)]
        prof += [(0.38, 0.92, 0), (0.5, 1.0, 0), (0.62, 0.92, 0)]
        prof += [(1 - s, h, g) for s, h, g in reversed(prof[:4])]
        lane = (0.40, 0.60)
    else:
        shoulder = 1.0 - bevel
        prof = [(0.0, 0.55, 0), (0.018, 0.86, 0), (0.05, 0.96, 0), (0.14, 1.0, 0)]
        prof += [(0.19, 1.0, 0), (0.25, 1.0, 0), (0.33, 1.0, 0), (0.41, 1.0, 0), (0.47, 1.0, 0)]
        prof += [(shoulder - 0.015, 0.99, 0), (shoulder + 0.012, 0.94, 1)]
        prof += [(shoulder + bevel * 0.5, 0.52, 1), (0.975, 0.10, 1), (1.0, 0.0, 1)]
        lane = (0.17, 0.49)
    rows, uvs, ground = [], [], []
    run = 0.0
    for j in range(stations):
        if j:
            run += np.linalg.norm((a[j] + b[j] - a[j - 1] - b[j - 1]) / 2)
        f = j / (stations - 1)
        across = b[j] - a[j]
        width = np.linalg.norm(across)
        half = thick / 2 * (1 - (1 - taper) * f**1.4) * min(1.0, width / (thick * 1.3))
        groove = 0.0
        if fuller and fuller[0] < f < fuller[1]:
            ends = min(f - fuller[0], fuller[1] - f) / 0.06
            groove = fuller[2] * min(1.0, ends) ** 0.5
        bite = 0.0
        if j in marks:
            bite = rng.uniform(0.0006, 0.0016) / max(width, 0.004)
        front, uv_row, g_row = [], [], []
        for s, h, g in prof:
            z = half * h
            if groove and lane[0] < s < lane[1]:
                mid = (s - lane[0]) / (lane[1] - lane[0])
                z -= groove * math.sin(math.pi * mid) ** 0.6
            at = s
            if not double and s > 0.95:
                at = s - bite
            p = a[j] + across * at
            front.append((p[0], p[1], z))
            uv_row.append((s * width, run))
            g_row.append(float(g))
        inner = [k for k in range(len(prof)) if prof[k][1] > 0.0]
        back = [(front[k][0], front[k][1], -front[k][2]) for k in reversed(inner)]
        rows.append(front + back)
        back_uv = [(2 * width - uv_row[k][0], run) for k in reversed(inner)]
        uvs.append(uv_row + back_uv + [(2 * width, run)])
        ground.append(g_row + [g_row[k] for k in reversed(inner)])
    centre = [((r[0][0] + r[len(prof) - 1][0]) / 2, (r[0][1] + r[len(prof) - 1][1]) / 2, 0.0) for r in (rows[0],)]
    rows.insert(0, centre * len(rows[0]))
    uvs.insert(0, uvs[0])
    ground.insert(0, [0.0] * len(rows[0]))
    return grid(rows, uvs, ring=True, ground=ground)


def solid(outline, thick, bevel=0.0015, segments=2, matrix=None):
    """Plate cut from an outline in XY, thickness on Z, with bevelled edges."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, y, -thick / 2)) for x, y in outline])
    pushed = bmesh.ops.extrude_face_region(bm, geom=[face])
    for v in pushed["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z += thick
    return from_bmesh(bm, bevel, segments, matrix)


def box(centre, size, bevel=0.0015, segments=2, matrix=None, taper=None):
    """Bevelled box. `taper` scales the far (+Y) end on X and Z."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        if taper and v.co.y > 0:
            v.co.x *= taper
            v.co.z *= taper
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(centre)
    return from_bmesh(bm, bevel, segments, matrix)


def from_bmesh(bm, bevel=0.0, segments=2, matrix=None):
    """Turn a bmesh into a Shape, bevelled, with box-projected UVs in metres."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > 0.5]
        bmesh.ops.bevel(
            bm, geom=sharp, offset=bevel, segments=segments, affect="EDGES", profile=0.6,
            clamp_overlap=True,
        )
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.normal_update()
    bm.verts.index_update()
    out = Shape()
    out.verts = [tuple(v.co) for v in bm.verts]
    out.ground = [0.0] * len(out.verts)
    out.grime = [0.0] * len(out.verts)
    for f in bm.faces:
        n = f.normal
        out.faces.append([v.index for v in f.verts])
        axis = max(range(3), key=lambda k: abs(n[k]))
        uv = []
        for v in f.verts:
            x, y, z = v.co
            uv.append({0: (z, y), 1: (x, z), 2: (x, y)}[axis])
        out.uvs.append(uv)
    bm.free()
    return out.moved(matrix) if matrix is not None else out


def pebble(centre, size, seed=1, rough=0.12, detail=4):
    """River stone: a rounded lump with a few flats."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.0)
    waves = [
        (Vector([rng.gauss(0, 1) for _ in range(3)]).normalized(), rng.uniform(1.4, 3.6), rng.uniform(0, 6))
        for _ in range(6)
    ]
    flats = [(Vector([rng.gauss(0, 1) for _ in range(3)]).normalized(), rng.uniform(0.78, 0.92)) for _ in range(4)]
    for v in bm.verts:
        d = v.co.normalized()
        r = 1.0 + rough * sum(math.sin(d.dot(w) * k * 2 + p) for w, k, p in waves) / 3
        for n, limit in flats:
            over = d.dot(n) * r - limit
            if over > 0:
                r -= over * 0.8
        v.co = Vector((d.x * r * size[0], d.y * r * size[1], d.z * r * size[2])) + Vector(centre)
    return from_bmesh(bm)


def torus(centre, big, small, axis="Y", seg=28, tube=10, stretch=1.0):
    """Ring around an axis; `stretch` lengthens it on its second direction."""
    pts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = big * math.cos(a), big * math.sin(a) * stretch
        pts.append(Vector({"Y": (c, 0, s), "Z": (c, s, 0), "X": (0, s, c)}[axis]) + Vector(centre))
    return sweep(pts, small, tube, closed=True)


def tassel(at, length, r, strands=26, seed=2):
    """Silk tassel hanging along -Y: a bound head and many loose threads."""
    rng = random.Random(seed)
    head = lathe([(0, 0), (r * 0.5, 0), (r * 0.8, -r * 0.6), (r * 0.62, -r * 1.5), (0, -r * 1.5)][::-1], 14, 0.0006)
    out = head.add(torus((0, -r * 1.25, 0), r * 0.62, r * 0.16))
    for k in range(strands):
        a = 2 * math.pi * k / strands * 2.4
        d = r * (0.25 + 0.4 * (k % 3) / 2)
        spread = r * rng.uniform(0.7, 1.25)
        end = length * rng.uniform(0.86, 1.0)
        path = [
            (d * math.cos(a), -r * 1.3, d * math.sin(a)),
            (spread * math.cos(a), -length * 0.5, spread * math.sin(a)),
            (spread * 0.95 * math.cos(a + 0.2), -end, spread * 0.95 * math.sin(a + 0.2)),
        ]
        out.add(sweep(spline(path, 7), lambda f: r * 0.11 * (1 - 0.5 * f), 5))
    return out.moved(Matrix.Translation(at))


# ---------------------------------------------------------------- to Blender
def _object(name, shape, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(shape.verts, [], shape.faces)
    uv = me.uv_layers.new(name="UVMap")
    flat = [c for face in shape.uvs for c in face]
    uv.data.foreach_set("uv", np.array(flat, np.float32).ravel())
    masks = me.attributes.new("masks", "FLOAT_COLOR", "POINT")
    data = np.ones((len(shape.verts), 4), np.float32)
    data[:, 2], data[:, 3] = shape.grime, shape.ground
    masks.data.foreach_set("color", data.ravel())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(SMOOTH_ANGLE))
    return ob


def _bake_masks(objects):
    """Fill R (exposed edges) and G (open air) from the shape of the whole part."""
    verts, faces = [], []
    for ob in objects:
        base = len(verts)
        verts += [v.co.copy() for v in ob.data.vertices]
        faces += [[base + i for i in p.vertices] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(verts, faces)
    rng = random.Random(5)
    rays = []
    while len(rays) < AO_RAYS:
        d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
        rays.append(d)
    for ob in objects:
        me = ob.data
        co = np.array([v.co for v in me.vertices])
        no = np.array([v.normal for v in me.vertices])
        ends = np.array([e.vertices for e in me.edges])
        gap = co[ends[:, 0]] - co[ends[:, 1]]
        gap /= np.linalg.norm(gap, axis=1)[:, None] + 1e-12
        bend, count = np.zeros(len(co)), np.zeros(len(co))
        np.add.at(bend, ends[:, 0], (gap * no[ends[:, 0]]).sum(1))
        np.add.at(bend, ends[:, 1], (-gap * no[ends[:, 1]]).sum(1))
        np.add.at(count, ends.ravel(), 1)
        masks = np.empty(len(co) * 4, np.float32)
        layer = me.attributes["masks"].data
        layer.foreach_get("color", masks)
        masks = masks.reshape(-1, 4)
        masks[:, 0] = np.clip(bend / np.maximum(count, 1) * 1.6, 0, 1)
        for i in range(len(co)):
            n = Vector(no[i])
            start = Vector(co[i]) + n * 0.0004
            open_air = 0.0
            for ray in rays:
                d = (n + ray).normalized() if (n + ray).length > 1e-4 else n
                hit = tree.ray_cast(start, d, AO_REACH)
                open_air += 1.0 if hit[0] is None else (hit[3] / AO_REACH) ** 0.7
            masks[i, 1] = open_air / AO_RAYS
        layer.foreach_set("color", masks.ravel())
        me.attributes.active_color = me.attributes["masks"]


def _material(name):
    m = bpy.data.materials.get("M_" + name)
    if m is None:
        m = bpy.data.materials.new("M_" + name)
        m.use_nodes = True
    return m


def export_part(path, layers, sockets=None, tangents=True):
    """Write a GLB from (material, Shape[, node name]) layers and {name: Matrix} sockets."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objects = []
    for i, (name, shape, *label) in enumerate(layers):
        node = label[0] if label else "%d_%s" % (i, name)
        objects.append(_object(node, shape, _material(name)))
    _bake_masks(objects)
    for name, matrix in (sockets or {}).items():
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.matrix_world = matrix
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_tangents=tangents,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=True,
    )
    return sum(len(p.vertices) - 2 for ob in objects for p in ob.data.polygons)
