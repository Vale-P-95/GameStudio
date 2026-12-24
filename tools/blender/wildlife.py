"""Builds the small ambient animals and exports one GLB each.

Run: python tools/blender/wildlife.py [out_dir] [sheet.png]  (needs bpy 5.3).
Every animal is one mesh, one material, colours in "Col", facing +Y (Godot -Z).

Rig data for the vertex shader, as read from the exported glTF:
TEXCOORD_0.x = part id, TEXCOORD_0.y = weight 0..1.
0 rigid, 1 wing (root to tip), 2 tail / rear of fish, 3 head and neck
(0 at neck base), 4 front legs (hip to foot), 5 hind legs. Wing side = sign of x.
The exporter flips V, so Blender stores uv = (part, 1 - weight).
"""

import math
import os
import sys

import bpy
from mathutils import Euler, Vector, noise

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets/art/3d/wildlife")
SHEET = sys.argv[2] if len(sys.argv) > 2 else ""

BODY, WING, TAIL, HEAD, FORE, HIND = range(6)


def V(*c):
    return Vector(c)


def mix(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def step(lo, hi, x):
    t = min(max((x - lo) / (hi - lo), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def grain(p, scale):
    """Stable value noise in about -1..1, for brushy colour variation."""
    return noise.noise(Vector(p) * scale)


class Animal:
    """Accumulates vertices, rig data and per-corner colours for one mesh."""

    def __init__(self, mottle=0.12, scale=60.0):
        self.verts, self.rig, self.faces, self.colours = [], [], [], []
        self.mottle, self.scale = mottle, scale

    def vert(self, p, rig):
        self.verts.append(Vector(p))
        self.rig.append(rig)
        return len(self.verts) - 1

    def face(self, ids, colours, want=None):
        """Adds a face; flips it if its normal disagrees with `want`."""
        if want is not None:
            pts = [self.verts[i] for i in ids]
            n = Vector()
            for i, p in enumerate(pts):
                n += p.cross(pts[(i + 1) % len(pts)])
            if n.dot(want) < 0:
                ids, colours = ids[::-1], colours[::-1]
        out = []
        for i, c in zip(ids, colours):
            k = 1.0 + self.mottle * grain(self.verts[i], self.scale)
            out.append((c[0] * k, c[1] * k, c[2] * k, 1.0))
        self.faces.append(tuple(ids))
        self.colours.append(out)

    def tube(self, stations, sides, colour, rig=(BODY, 0.0), sub=1, root_cap=True):
        """Loft through stations (centre, half width, half height).

        colour(point, up) gets up = -1 (underside) .. 1 (top) of the section.
        rig is (part, weight), a list with one per station, or f(point).
        """
        pts = [(Vector(c), w, h) for c, w, h in stations]
        rigs = rig if isinstance(rig, list) else None
        if sub > 1:  # Catmull-Rom in-between rings
            dense, dense_rig, n = [], [], len(pts)
            for i in range(n - 1):
                q = [pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]]
                for s in range(sub):
                    t = s / sub
                    vals = []
                    for j in range(3):
                        a, b, c, d = (x[j] for x in q)
                        val = (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t
                               + (b * 3 - a - c * 3 + d) * t * t * t) * 0.5
                        vals.append(val if j == 0 else max(val, 0.0002))
                    dense.append(tuple(vals))
                    if rigs:
                        r0, r1 = rigs[i], rigs[i + 1]
                        part = r0[0] if r0[0] == r1[0] else (r0[0] or r1[0])
                        w0 = r0[1] if r0[0] == part else 0.0
                        w1 = r1[1] if r1[0] == part else 0.0
                        dense_rig.append(r0 if s == 0 else (part, w0 + (w1 - w0) * t))
            dense.append(pts[-1])
            pts = dense
            if rigs:
                rigs = dense_rig + [rigs[-1]]

        def rig_at(i, p):
            if rigs:
                return rigs[i]
            return rig(p) if callable(rig) else rig

        rings, cols = [], []
        for i, (c, w, h) in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
            u = V(1, 0, 0) - t * t.x
            if u.length < 0.2:
                u = V(0, 1, 0) - t * t.y
            u.normalize()
            v = u.cross(t)
            ring, col = [], []
            for k in range(sides):
                a = math.tau * (k + 0.5) / sides
                off = u * (math.cos(a) * w) + v * (math.sin(a) * h)
                p = c + off
                ring.append(self.vert(p, rig_at(i, p)))
                col.append(colour(p, off.z / max(w, h, 1e-6) if h >= w else off.z / h))
            rings.append(ring)
            cols.append(col)
        for i in range(len(pts) - 1):
            for k in range(sides):
                j = (k + 1) % sides
                self.face(
                    [rings[i][k], rings[i + 1][k], rings[i + 1][j], rings[i][j]],
                    [cols[i][k], cols[i + 1][k], cols[i + 1][j], cols[i][j]])
        for end, flip in ((0, False), (len(pts) - 1, True))[0 if root_cap else 1:]:
            c = pts[end][0]
            mid = self.vert(c, rig_at(end, c))
            mc = colour(c, 0.0)
            for k in range(sides):
                j = (k + 1) % sides
                a, b = (j, k) if flip else (k, j)
                self.face([mid, rings[end][a], rings[end][b]], [mc, cols[end][a], cols[end][b]])

    def blade(self, spine, normal, colour, rig=(BODY, 0.0), thick=0.001, under=None, lean=False):
        """Two-sided leaf shape from spine [(point, half-width vector)].

        colour(i, col, point): i = station, col = -1/0/1 across the blade.
        """
        normal = Vector(normal).normalized()
        under = under or colour
        for sign, paint in ((1, colour), (-1, under)):
            rows = []
            for i, (p, w) in enumerate(spine):
                p, w = Vector(p), Vector(w)
                # lean: the underside skips the midrib to save triangles
                wide = (-1, 1) if lean and sign < 0 else (-1, 0, 1)
                cols = (0,) if w.length < 1e-6 else wide
                row = []
                for s in cols:
                    q = p + w * s + normal * (sign * thick * (1.0 if s == 0 else 0.25))
                    r = rig(q) if callable(rig) else rig
                    row.append((self.vert(q, r), paint(i, s, q)))
                rows.append(row if len(row) > 1 else row * len(wide))
            for a, b in zip(rows, rows[1:]):
                for s in range(len(a) - 1):
                    quad = [a[s], a[s + 1], b[s + 1], b[s]]
                    seen, uniq = set(), []
                    for item in quad:
                        if item[0] not in seen:
                            seen.add(item[0])
                            uniq.append(item)
                    if len(uniq) > 2:
                        self.face([x[0] for x in uniq], [x[1] for x in uniq], normal * sign)

    def eye(self, centre, out, radius, iris, rig=(HEAD, 1.0), pupil=(0.006, 0.005, 0.006),
            glint=True, sides=8):
        """A domed eye looking along `out`: iris ring, dark pupil, a catchlight."""
        c, n = Vector(centre), Vector(out).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        rings = []
        for r, d, col in ((1.0, -0.15, mix(iris, pupil, 0.6)), (0.82, 0.36, iris),
                          (0.56, 0.55, pupil)):
            rings.append([(self.vert(c + (u * math.cos(math.tau * k / sides)
                                          + v * math.sin(math.tau * k / sides)) * radius * r
                                     + n * radius * d, rig), col) for k in range(sides)])
        top = (self.vert(c + n * radius * 0.66, rig), pupil)
        for k in range(sides):
            j = (k + 1) % sides
            for a, b in zip(rings, rings[1:]):
                self.face([a[k][0], a[j][0], b[j][0], b[k][0]],
                          [a[k][1], a[j][1], b[j][1], b[k][1]], n)
            last = rings[-1]
            self.face([last[k][0], last[j][0], top[0]], [pupil, pupil, pupil], n)
        if glint:
            g = c + n * radius * 0.7 + V(0, 0, radius * 0.3)
            s = radius * 0.17
            ids = [self.vert(g + d, rig) for d in (V(0, 0, s), V(0, s, -s * 0.6), V(0, -s, -s * 0.6))]
            self.face(ids, [(0.7, 0.72, 0.7)] * 3, n)

    def build(self, name, material):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()
        colour = mesh.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        uv = mesh.uv_layers.new(name="UVMap")
        for poly, cols in zip(mesh.polygons, self.colours):
            poly.use_smooth = True
            for loop, col in zip(poly.loop_indices, cols):
                part, weight = self.rig[mesh.loops[loop].vertex_index]
                colour.data[loop].color = col
                uv.data[loop].uv = (part, 1.0 - min(max(weight, 0.0), 1.0))
        mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def shaded(back, belly, lo=-0.45, hi=0.15):
    """Counter-shading: belly colour below, back colour above."""
    return lambda _p, up: mix(belly, back, step(lo, hi, up))


def flat(colour):
    return lambda _p, _up: colour


def limb(a, points, sides, colour, part, start=0.0, end=1.0, sub=1):
    """A tapered leg through (point, radius); weight runs start..end along it."""
    lengths = [0.0]
    for (p, _), (q, _) in zip(points, points[1:]):
        lengths.append(lengths[-1] + (Vector(q) - Vector(p)).length)
    rig = [(part, start + (end - start) * d / lengths[-1]) for d in lengths]
    a.tube([(p, r, r) for p, r in points], sides, colour, rig, sub, root_cap=False)


def bird_foot(a, hip_x, y, z0, colour, scale=1.0, toes_z=0.0):
    """Three front toes and a hind toe on the ground, part 5 weight 1."""
    for dx, dy in ((-0.55, 1.0), (0.0, 1.15), (0.55, 1.0), (0.0, -0.8)):
        tip = V(hip_x + dx * 0.014 * scale, y + dy * 0.016 * scale, toes_z + 0.001 * scale)
        a.tube([(V(hip_x, y, z0), 0.0017 * scale, 0.0017 * scale),
                (tip.lerp(V(hip_x, y, z0), 0.4) + V(0, 0, 0.001 * scale),
                 0.0014 * scale, 0.0014 * scale),
                (tip, 0.0004 * scale, 0.0004 * scale)], 3, flat(colour), (HIND, 1.0),
               root_cap=False)


# --- songbird ---------------------------------------------------------------

SB_BACK = (0.085, 0.062, 0.043)
SB_CAP = (0.032, 0.036, 0.046)
SB_BREAST = (0.42, 0.17, 0.055)
SB_BELLY = (0.50, 0.45, 0.34)
SB_DARK = (0.022, 0.018, 0.018)
SB_BAR = (0.52, 0.46, 0.32)
SB_LEG = (0.13, 0.075, 0.045)
SB_BEAK = (0.05, 0.042, 0.04)


def songbird_colour(origin):
    def colour(p, up):
        y, z = p.y - origin.y, p.z - origin.z
        front = step(0.0, 0.028, y)
        under = mix(SB_BELLY, SB_BREAST, front * step(-0.028, 0.002, z + 0.01))
        c = mix(under, SB_BACK, step(-0.25, 0.3, up - front * 0.15))
        if y > 0.03:
            if z > 0.026 - max(y - 0.055, 0) * 0.3:
                c = SB_CAP
            if 0.015 < z < 0.026 and y > 0.038:
                c = SB_BAR if y < 0.05 else SB_DARK
        return c
    return colour


def songbird_body(a, o, flying):
    """Body, head, beak, eyes and tail about origin o (body centre)."""
    colour = songbird_colour(o)
    lift = -0.008 if flying else 0.0
    st = [(-0.040, -0.008, 0.008, 0.007), (-0.026, -0.008, 0.019, 0.019),
          (-0.004, -0.006, 0.027, 0.029), (0.018, 0.000, 0.026, 0.028),
          (0.033, 0.012, 0.0185, 0.020), (0.046, 0.021, 0.0205, 0.0205),
          (0.058, 0.022, 0.016, 0.0165), (0.067, 0.019, 0.0065, 0.0065)]
    rig = [(BODY, 0)] * 3 + [(BODY, 0), (HEAD, 0.35), (HEAD, 1), (HEAD, 1), (HEAD, 1)]
    a.tube([(o + V(0, y, z + lift * step(0.01, 0.05, y)), w, h) for y, z, w, h in st],
           12, colour, rig, sub=2)
    head = o + V(0, 0, lift)
    a.tube([(head + V(0, 0.064, 0.020), 0.0062, 0.0058), (head + V(0, 0.074, 0.0185), 0.0032, 0.0030),
            (head + V(0, 0.084, 0.0168), 0.0004, 0.0004)], 6,
           lambda p, up: SB_BEAK if up > -0.2 else (0.28, 0.17, 0.05), (HEAD, 1.0))
    for s in (-1, 1):
        a.eye(head + V(s * 0.0165, 0.052, 0.024), (s, 0.3, 0.1), 0.0046, (0.05, 0.022, 0.012))
    # tail: five overlapping feathers, forked outline
    for i in (-2, 2, -1, 1, 0):
        root = o + V(i * 0.003, -0.030, -0.005 - abs(i) * 0.0006)
        tip = o + V(i * 0.012, -0.090 + (2 - abs(i)) * 0.004, -0.006 - abs(i) * 0.001)
        side = V(0.0065, 0, 0)
        a.blade([(root, side * 0.6), (root.lerp(tip, 0.55), side), (root.lerp(tip, 0.88), side * 0.85),
                 (tip, V(0, 0, 0))], (0, 0, 1),
                lambda j, c, q, i=i: SB_DARK if (j > 1 or i % 2) else mix(SB_CAP, SB_BACK, 0.4),
                lambda q, y0=root.y, y1=tip.y: (TAIL, (y0 - q.y) / (y0 - y1)), thick=0.0008)


def songbird_perched():
    a = Animal(0.14, 110)
    o = V(0, 0.006, 0.060)
    # body sits tilted: build level then pitch about the hips
    first = len(a.verts)
    songbird_body(a, V(0, 0, 0), False)
    pitch = Euler((math.radians(17), 0, 0)).to_matrix()
    for i in range(first, len(a.verts)):
        a.verts[i] = pitch @ a.verts[i] + o
    for s in (-1, 1):
        # folded wing lying on the flank: coverts, pale bar, dark primaries
        path = [(0.022, 0.0245, 0.006, 0.004), (0.006, 0.0285, 0.008, 0.012),
                (-0.014, 0.0270, 0.004, 0.0115), (-0.034, 0.0185, -0.001, 0.008),
                (-0.052, 0.010, -0.003, 0.004), (-0.068, 0.006, -0.003, 0.0)]
        spine = [(pitch @ V(s * x, y, z) + o, pitch @ V(s * h * 0.12, 0, h)) for y, x, z, h in path]
        cols = [SB_BACK, SB_BACK, SB_BAR, SB_DARK, SB_DARK, SB_DARK]
        a.blade(spine, (s, 0, 0.15),
                lambda j, c, q, cols=cols: mix(cols[j], SB_DARK, 0.6 if c < 0 and j != 2 else 0.0),
                lambda q: (WING, step(0, 1, (o.y + 0.02 - q.y) / 0.085)), thick=0.0035)
        hip = pitch @ V(s * 0.012, -0.002, -0.022) + o
        ankle = V(s * 0.0135, -0.004, 0.015)
        limb(a, [(hip, 0.0075), (hip.lerp(ankle, 0.55) + V(0, -0.006, 0), 0.0028),
                 (ankle, 0.0021), (V(s * 0.014, 0.006, 0.0025), 0.0019)], 5,
             lambda p, up: SB_LEG if p.z < 0.030 else SB_BELLY, HIND)
        bird_foot(a, s * 0.014, 0.006, 0.0028, SB_LEG)
    return a


def songbird_fly():
    a = Animal(0.14, 110)
    songbird_body(a, V(0, 0, 0), True)
    tip_x = 0.125
    rig = lambda q: (WING, (abs(q.x) - 0.018) / (tip_x - 0.018))
    for s in (-1, 1):
        # (x, leading y, trailing y)
        rows = [(0.018, 0.020, -0.022), (0.040, 0.030, -0.028), (0.064, 0.027, -0.029),
                (0.088, 0.018, -0.028), (0.108, 0.006, -0.025), (tip_x, -0.012, -0.012)]
        spine = [(V(s * x, (f + b) / 2, 0.006), V(0, (f - b) / 2, 0)) for x, f, b in rows]
        cols = [(SB_BACK, SB_BACK, SB_BACK), (SB_BAR, SB_BACK, SB_BACK), (SB_DARK, SB_BAR, SB_CAP),
                (SB_DARK, SB_CAP, SB_CAP), (SB_DARK, SB_DARK, SB_CAP), (SB_DARK,) * 3]
        a.blade(spine, (0, 0, 1), lambda j, c, q: cols[j][c + 1], rig, thick=0.0022,
                under=lambda j, c, q: mix(SB_BELLY, SB_CAP, j / 4))
        # fingered primaries and scalloped secondaries break the outline
        for x, y, dx, dy, ln in ((0.103, -0.012, 1.0, -0.45, 0.028), (0.096, -0.018, 0.75, -0.75, 0.028),
                                 (0.085, -0.021, 0.45, -1.0, 0.027), (0.070, -0.022, 0.25, -1.0, 0.022),
                                 (0.052, -0.022, 0.1, -1.0, 0.018), (0.034, -0.020, 0.0, -1.0, 0.017)):
            root = V(s * x, y, 0.0055)
            d = V(s * dx, dy, 0).normalized()
            side = V(-d.y, d.x, 0) * 0.0062
            a.blade([(root, side), (root + d * ln * 0.7, side * 0.8), (root + d * ln, V(0, 0, 0))],
                    (0, 0, 1), lambda j, c, q: SB_DARK, rig, thick=0.0005)
        for x in (s * 0.006,):
            limb(a, [(V(x, -0.012, -0.031), 0.0032), (V(x * 1.2, -0.030, -0.028), 0.0018),
                     (V(x * 1.4, -0.042, -0.022), 0.0006)], 4, flat(SB_LEG), HIND)
    return a


# --- mammals ----------------------------------------------------------------

def squirrel():
    a = Animal(0.2, 75)
    fur, dark = (0.205, 0.078, 0.028), (0.085, 0.036, 0.019)
    cream, pale = (0.52, 0.42, 0.27), (0.34, 0.17, 0.07)
    coat = lambda p, up: mix(cream, mix(fur, dark, step(0.6, 1.0, up)),
                             step(-0.6, 0.0, up - step(0.0, 0.05, p.y) * 0.75))
    # upright torso from rump to nape, then the head
    a.tube([(V(0, -0.055, 0.020), 0.012, 0.012), (V(0, -0.038, 0.038), 0.038, 0.037),
            (V(0, -0.012, 0.062), 0.040, 0.043), (V(0, 0.012, 0.092), 0.032, 0.035),
            (V(0, 0.028, 0.117), 0.024, 0.025), (V(0, 0.036, 0.134), 0.020, 0.020)],
           9, coat, [(BODY, 0)] * 4 + [(HEAD, 0.0), (HEAD, 0.6)], sub=2)
    a.tube([(V(0, 0.012, 0.140), 0.008, 0.008), (V(0, 0.027, 0.145), 0.027, 0.026),
            (V(0, 0.047, 0.146), 0.029, 0.027), (V(0, 0.065, 0.141), 0.020, 0.019),
            (V(0, 0.079, 0.136), 0.011, 0.010), (V(0, 0.085, 0.135), 0.003, 0.003)],
           8, lambda p, up: mix(cream, fur if up < 0.7 else dark, step(-0.55, -0.05, up)),
           (HEAD, 1.0))
    a.eye(V(0, 0.0845, 0.1365), (0, 1, 0), 0.0042, (0.03, 0.018, 0.016), glint=False, sides=5)
    for s in (-1, 1):
        a.eye(V(s * 0.0245, 0.054, 0.151), (s, 0.45, 0.12), 0.0068, (0.035, 0.018, 0.012), sides=6)
        # tufted ear
        root = V(s * 0.016, 0.034, 0.165)
        a.blade([(root, V(0.0085, 0, 0)), (root + V(s * 0.005, -0.003, 0.018), V(0.0075, 0, 0)),
                 (root + V(s * 0.008, -0.006, 0.033), V(0.0022, 0, 0)),
                 (root + V(s * 0.010, -0.009, 0.046), V(0, 0, 0))], (0, 1, 0),
                lambda j, c, q: pale if (c == 0 and j < 2) else (dark if j > 1 else fur), (HEAD, 1.0),
                thick=0.003, under=lambda j, c, q: dark if j > 1 else fur)
        # haunch, long hind foot
        a.tube([(V(s * 0.020, -0.048, 0.040), 0.006, 0.008), (V(s * 0.034, -0.030, 0.037), 0.018, 0.030),
                (V(s * 0.037, -0.006, 0.033), 0.016, 0.027), (V(s * 0.033, 0.010, 0.022), 0.008, 0.012)],
               6, coat, lambda p: (HIND, 0.45 * step(0.055, 0.015, p.z)))
        limb(a, [(V(s * 0.033, -0.022, 0.014), 0.009), (V(s * 0.034, 0.012, 0.008), 0.0075),
                 (V(s * 0.036, 0.038, 0.005), 0.005)], 5, shaded(fur, pale), HIND, 0.6)
        # forearm held up to the chest
        limb(a, [(V(s * 0.026, 0.014, 0.098), 0.012), (V(s * 0.028, 0.027, 0.070), 0.0085),
                 (V(s * 0.015, 0.050, 0.074), 0.0055), (V(s * 0.006, 0.058, 0.078), 0.0045)],
             5, lambda p, up: pale if p.y > 0.045 else fur, FORE)
    # plume of a tail: up behind the back, curling over
    path = [(-0.052, 0.022, 0.010), (-0.090, 0.027, 0.022), (-0.118, 0.055, 0.032),
            (-0.122, 0.100, 0.041), (-0.104, 0.143, 0.046), (-0.080, 0.170, 0.043),
            (-0.077, 0.197, 0.034), (-0.100, 0.208, 0.020), (-0.124, 0.196, 0.003)]
    rig = [(TAIL, i / (len(path) - 1)) for i in range(len(path))]

    def brush(p, up):
        g = grain(p, 90)
        return mix(dark, (0.33, 0.14, 0.045), 0.5 + g * 1.3)

    a.tube([(V(0, y, z), r * 0.72, r) for y, z, r in path], 7, brush, rig, sub=2)
    # loose fur locks around the tail soften the silhouette
    for i in range(1, len(path) - 1):
        y, z, r = path[i]
        t = V(0, path[i + 1][0] - path[i - 1][0], path[i + 1][1] - path[i - 1][1]).normalized()
        out = V(0, -t.z, t.y)
        for sign in (1, -1):
            d = out * sign
            root = V(0, y, z) + d * r * 0.62
            tip = root + d * r * 0.50 + t * r * 0.75
            # flat in the side plane, so the fringe shows in silhouette
            a.blade([(root, (tip - root).cross(V(1, 0, 0)).normalized() * r * 0.45),
                     (tip, V(0, 0, 0))], (1, 0, 0),
                    lambda j, c, q: (0.30, 0.135, 0.05), (TAIL, i / (len(path) - 1)),
                    thick=0.001)
    return a


def hare():
    a = Animal(0.2, 38)
    back, dark = (0.165, 0.105, 0.058), (0.06, 0.042, 0.030)
    flank, belly = (0.30, 0.205, 0.11), (0.55, 0.50, 0.40)

    def coat(p, up):
        c = mix(belly, flank, step(-0.65, -0.2, up))
        c = mix(c, back, step(0.1, 0.65, up))
        return mix(c, dark, max(grain(p, 75), 0) * step(0.0, 0.6, up) * 1.4)

    a.tube([(V(0, -0.185, 0.095), 0.020, 0.022), (V(0, -0.155, 0.110), 0.066, 0.075),
            (V(0, -0.095, 0.130), 0.083, 0.094), (V(0, -0.020, 0.130), 0.070, 0.084),
            (V(0, 0.055, 0.135), 0.057, 0.069), (V(0, 0.100, 0.172), 0.042, 0.048),
            (V(0, 0.125, 0.205), 0.033, 0.036)],
           9, coat, [(BODY, 0)] * 4 + [(HEAD, 0.0), (HEAD, 0.5), (HEAD, 0.9)], sub=2)
    a.tube([(V(0, 0.095, 0.208), 0.012, 0.012), (V(0, 0.118, 0.220), 0.040, 0.042),
            (V(0, 0.155, 0.225), 0.043, 0.044), (V(0, 0.192, 0.212), 0.029, 0.031),
            (V(0, 0.219, 0.197), 0.018, 0.019), (V(0, 0.230, 0.192), 0.005, 0.006)],
           9, lambda p, up: mix(belly, coat(p, up), step(-0.55, -0.1, up)), (HEAD, 1.0))
    a.eye(V(0, 0.2275, 0.196), (0, 1, 0.15), 0.0075, (0.10, 0.045, 0.035), glint=False, sides=5)
    for s in (-1, 1):
        a.eye(V(s * 0.0385, 0.164, 0.234), (s, 0.3, 0.12), 0.0115, (0.20, 0.085, 0.012), sides=7)
        root = V(s * 0.017, 0.130, 0.255)
        lean = V(s * 0.030, -0.062, 0.135)
        width = V(0.017, -s * 0.012, 0)
        spine = [(root, width * 0.6), (root + lean * 0.3 + V(0, 0.006, 0), width),
                 (root + lean * 0.62 + V(0, 0.006, 0), width * 1.02),
                 (root + lean * 0.86, width * 0.68), (root + lean, V(0, 0, 0))]
        a.blade(spine, (s * 0.7, 1, 0.45),
                lambda j, c, q: dark if j >= 3 else ((0.34, 0.19, 0.14) if c == 0 else flank),
                (HEAD, 1.0), thick=-0.005,
                under=lambda j, c, q: dark if j >= 3 else back)
        # great folded haunch and long hind foot
        a.tube([(V(s * 0.048, -0.178, 0.100), 0.014, 0.022), (V(s * 0.070, -0.135, 0.100), 0.036, 0.068),
                (V(s * 0.077, -0.085, 0.090), 0.034, 0.064), (V(s * 0.072, -0.042, 0.064), 0.022, 0.038),
                (V(s * 0.064, -0.028, 0.042), 0.010, 0.014)],
               10, coat, lambda p: (HIND, 0.45 * step(0.15, 0.04, p.z)))
        limb(a, [(V(s * 0.064, -0.135, 0.030), 0.024), (V(s * 0.068, -0.070, 0.019), 0.018),
                 (V(s * 0.070, 0.005, 0.014), 0.015), (V(s * 0.071, 0.030, 0.010), 0.008)],
             5, shaded(flank, belly), HIND, 0.55)
        limb(a, [(V(s * 0.038, 0.055, 0.125), 0.028), (V(s * 0.038, 0.078, 0.066), 0.017),
                 (V(s * 0.036, 0.096, 0.018), 0.012), (V(s * 0.036, 0.120, 0.010), 0.010)],
             6, shaded(flank, belly, -0.7, 0.0), FORE)
    a.tube([(V(0, -0.172, 0.118), 0.018, 0.018), (V(0, -0.205, 0.138), 0.027, 0.027),
            (V(0, -0.224, 0.160), 0.010, 0.010)], 8,
           lambda p, up: dark if p.z > 0.158 else belly,
           lambda p: (TAIL, (-0.172 - p.y) / 0.052))
    return a


# --- insects ----------------------------------------------------------------

def butterfly():
    a = Animal(0.1, 260)
    black, rust, ochre = (0.018, 0.012, 0.012), (0.36, 0.095, 0.018), (0.55, 0.33, 0.05)
    cream, blue = (0.62, 0.55, 0.38), (0.06, 0.12, 0.22)
    a.tube([(V(0, -0.026, 0), 0.0007, 0.0007), (V(0, -0.016, 0), 0.0026, 0.0026),
            (V(0, -0.002, 0), 0.0018, 0.0018), (V(0, 0.005, 0), 0.0032, 0.0032),
            (V(0, 0.012, 0), 0.0018, 0.0018), (V(0, 0.016, 0), 0.0028, 0.0027),
            (V(0, 0.019, 0), 0.0008, 0.0008)], 5,
           lambda p, up: (0.05, 0.034, 0.025), (BODY, 0))
    for s in (-1, 1):
        a.blade([(V(s * 0.001, 0.018, 0.001), V(0.0003, 0, 0)), (V(s * 0.008, 0.030, 0.004), V(0.0003, 0, 0)),
                 (V(s * 0.011, 0.036, 0.005), V(0.0011, 0, 0)), (V(s * 0.012, 0.039, 0.005), V(0, 0, 0))],
                (0, 0, 1), lambda j, c, q: black, (HEAD, 1.0), thick=0.0002)
        fore = [(0.012, 0.024), (0.034, 0.038), (0.050, 0.038), (0.055, 0.031), (0.049, 0.018),
                (0.044, 0.006), (0.028, 0.001), (0.010, 0.000)]
        hind = [(0.012, -0.001), (0.031, -0.002), (0.040, -0.011), (0.037, -0.023),
                (0.028, -0.032), (0.022, -0.030), (0.012, -0.033), (0.004, -0.016)]
        for root, outline, z, is_fore in (((0.002, 0.007), fore, 0.0011, True),
                                          ((0.002, -0.001), hind, 0.0003, False)):
            for top in (1, -1):
                rings = []
                for t in ((0.52, 0.80, 1.0) if top > 0 else (1.0,)):
                    ring = []
                    for x, y in outline:
                        q = V(s * (root[0] + (x - root[0]) * t), root[1] + (y - root[1]) * t,
                              z + top * 0.00025)
                        ring.append(a.vert(q, (WING, (abs(q.x) - 0.002) / 0.053)))
                    rings.append(ring)
                hub = a.vert(V(s * root[0], root[1], z + top * 0.0004), (WING, 0.0))
                up = V(0, 0, top)
                for i in range(len(outline) - 1):
                    if is_fore:
                        inner = rust if i else mix(rust, black, 0.5)
                        band = black if i in (1, 3) else ochre
                        edge = cream if i == 2 else black
                    else:
                        inner = ochre if i % 3 else rust
                        band = blue if i in (2, 4) else rust
                        edge = black
                    if top < 0:
                        edge = mix(inner, (0.13, 0.09, 0.05), 0.6)
                    base = mix(inner, black, 0.55)
                    if top < 0:
                        a.face([hub, rings[0][i], rings[0][i + 1]], [base, edge, edge], up)
                        continue
                    a.face([hub, rings[0][i], rings[0][i + 1]], [base, inner, inner], up)
                    a.face([rings[0][i], rings[1][i], rings[1][i + 1], rings[0][i + 1]],
                           [inner, band, band, inner], up)
                    a.face([rings[1][i], rings[2][i], rings[2][i + 1], rings[1][i + 1]],
                           [black, edge, edge, black], up)
    return a


def dragonfly():
    a = Animal(0.08, 300)
    teal, dark, lime = (0.018, 0.13, 0.14), (0.012, 0.022, 0.022), (0.17, 0.24, 0.045)
    # banded abdomen
    st, y = [(V(0, -0.066, 0), 0.0007, 0.0007)], -0.064
    for i in range(4):
        r = 0.0020 + 0.00022 * i
        st += [(V(0, y, 0), r * 0.75, r * 0.75), (V(0, y + 0.008, 0), r, r)]
        y += 0.0163
    a.tube(st, 4, lambda p, up: dark if ((p.y + 0.064) % 0.0163) < 0.0035 else
           mix((0.09, 0.13, 0.08), teal, step(-0.4, 0.2, up)),
           lambda p: (TAIL, (-0.007 - p.y) / 0.059))
    a.tube([(V(0, -0.009, 0), 0.0025, 0.0025), (V(0, -0.001, 0.001), 0.0058, 0.0064),
            (V(0, 0.010, 0.001), 0.0050, 0.0054), (V(0, 0.014, 0), 0.0026, 0.0026)], 6,
           lambda p, up: lime if abs(p.x) > 0.002 and up < 0.6 else dark, (BODY, 0))
    a.tube([(V(0, 0.013, 0), 0.003, 0.003), (V(0, 0.018, 0), 0.0045, 0.0038),
            (V(0, 0.0225, -0.001), 0.0015, 0.0018)], 4, flat(lime), (HEAD, 1.0))
    for s in (-1, 1):
        a.eye(V(s * 0.0043, 0.0183, 0.0012), (s, 0.45, 0.45), 0.0048, (0.035, 0.24, 0.20),
              pupil=(0.015, 0.075, 0.085), sides=5, glint=False)
        for y0, sweep, span, chord, z in ((0.009, 0.010, 0.060, 0.0062, 0.0062),
                                          (-0.002, -0.010, 0.056, 0.0078, 0.0054)):
            spine = []
            for t, c in ((0.0, 0.35), (0.25, 0.8), (0.55, 1.0), (0.82, 0.9), (1.0, 0.0)):
                spine.append((V(s * (0.003 + (span - 0.003) * t), y0 + sweep * t, z + 0.002 * t),
                              V(0, chord * c, 0)))

            def paint(j, c, q):
                lead = 1 if sweep > -1 else -1
                if c == 1:
                    return dark if j == 3 else (0.06, 0.10, 0.11)
                if c == 0:
                    return (0.25, 0.34, 0.37) if j % 2 else (0.36, 0.46, 0.48)
                return (0.50, 0.60, 0.62) if j % 2 else (0.34, 0.45, 0.50)

            a.blade(spine, (0, 0, 1), paint,
                    lambda q, span=span: (WING, (abs(q.x) - 0.003) / (span - 0.003)), thick=0.0002, lean=True)
        for k, y in enumerate((0.010, 0.005, 0.000)):
            a.blade([(V(s * 0.004, y, -0.004), V(0, 0.0005, 0)),
                     (V(s * 0.012, y + 0.006 - k * 0.005, -0.012), V(0, 0, 0))],
                    (s, 0, 1), lambda j, c, q: dark, (BODY, 0), thick=0.0002)
    return a


# --- water ------------------------------------------------------------------

def trout():
    a = Animal(0.14, 90)
    back, side = (0.050, 0.068, 0.038), (0.25, 0.23, 0.14)
    belly, rose, fin = (0.56, 0.52, 0.40), (0.34, 0.11, 0.075), (0.16, 0.12, 0.055)

    def rear(p):
        w = (0.01 - p.y) / 0.17
        return (TAIL, w) if w > 0 else (BODY, 0.0)

    def skin(p, up):
        c = mix(belly, side, step(-0.65, -0.25, up))
        c = mix(c, rose, max(0.0, 1 - abs(up + 0.02) / 0.3) * step(0.11, 0.05, p.y) * 0.8)
        c = mix(c, back, step(0.15, 0.7, up))
        if up > -0.1 and grain(p, 170) > 0.08 and p.y < 0.10:
            c = mix(c, (0.012, 0.012, 0.010), 0.8)
        if 0.093 < p.y < 0.101 and up < 0.5:
            c = mix(c, back, 0.55)
        return c

    st = [(-0.128, 0.000, 0.0055, 0.0125), (-0.095, 0.000, 0.0085, 0.0175),
          (-0.055, 0.000, 0.015, 0.029), (-0.005, 0.000, 0.022, 0.039),
          (0.045, 0.000, 0.0245, 0.040), (0.088, 0.000, 0.022, 0.034),
          (0.125, -0.001, 0.0165, 0.024), (0.150, -0.003, 0.0095, 0.012),
          (0.160, -0.004, 0.0025, 0.0030)]
    a.tube([(V(0, y, z), w, h) for y, z, w, h in st], 14, skin, rear, sub=2)
    for s in (-1, 1):
        a.eye(V(s * 0.0135, 0.129, 0.006), (s, 0.15, 0.05), 0.0068, (0.45, 0.29, 0.05), (BODY, 0))
        # pectoral and pelvic fins
        for root, d, ln, wd in ((V(s * 0.019, 0.080, -0.022), V(s * 0.45, -1, -0.45), 0.042, 0.010),
                                (V(s * 0.012, 0.000, -0.033), V(s * 0.3, -1, -0.45), 0.030, 0.008)):
            d.normalize()
            w = d.cross(V(s * 0.3, 0, 1)).normalized() * wd
            a.blade([(root, w * 0.4), (root + d * ln * 0.65, w), (root + d * ln, V(0, 0, 0))],
                    V(s * 0.3, 0, 1), lambda j, c, q: mix(fin, rose, j * 0.3), rear, thick=0.0008)
    # forked tail and median fins are vertical blades
    for up in (1, -1):
        a.blade([(V(0, -0.118, up * 0.006), V(0, 0, 0.008)), (V(0, -0.142, up * 0.018), V(0, 0, 0.0135)),
                 (V(0, -0.162, up * 0.029), V(0, 0, 0.0095)), (V(0, -0.180, up * 0.041), V(0, 0, 0))],
                (1, 0, 0), lambda j, c, q: mix(back, fin, 0.3 + 0.35 * abs(c)), rear, thick=0.0016)
    for spine, col in (
            ([(0.030, 0.032, 0.016), (0.008, 0.046, 0.013), (-0.016, 0.049, 0.004), (-0.020, 0.035, 0.0)], back),
            ([(-0.075, 0.022, 0.006), (-0.090, 0.029, 0.004), (-0.102, 0.027, 0.0)], rose),
            ([(-0.052, -0.026, 0.014), (-0.076, -0.040, 0.011), (-0.096, -0.043, 0.0)], fin)):
        a.blade([(V(0, y, z), V(0, w, 0)) for y, z, w in spine], (1, 0, 0),
                lambda j, c, q, col=col: mix(col, fin, j * 0.3) if c else col, rear, thick=0.0012)
    return a


def frog():
    a = Animal(0.14, 150)
    olive, moss, dark = (0.095, 0.135, 0.032), (0.16, 0.17, 0.045), (0.022, 0.030, 0.012)
    belly, stripe = (0.50, 0.47, 0.27), (0.30, 0.23, 0.08)

    def skin(p, up):
        c = mix(belly, moss, step(-0.55, -0.05, up))
        c = mix(c, olive, step(0.2, 0.8, up))
        if up > 0.0 and grain(p, 150) > 0.08:
            c = mix(c, dark, 0.75)
        return c

    a.tube([(V(0, -0.040, 0.016), 0.006, 0.006), (V(0, -0.028, 0.022), 0.019, 0.016),
            (V(0, -0.008, 0.029), 0.026, 0.021), (V(0, 0.012, 0.035), 0.025, 0.019),
            (V(0, 0.027, 0.042), 0.024, 0.015), (V(0, 0.042, 0.041), 0.016, 0.0105),
            (V(0, 0.052, 0.039), 0.004, 0.004)], 11, skin,
           [(BODY, 0)] * 3 + [(HEAD, 0.0), (HEAD, 1), (HEAD, 1), (HEAD, 1)], sub=2)
    for s in (-1, 1):
        # eye mound with lid, golden eye on top
        a.tube([(V(s * 0.013, 0.017, 0.048), 0.004, 0.003), (V(s * 0.0145, 0.029, 0.052), 0.0095, 0.0088),
                (V(s * 0.013, 0.041, 0.047), 0.003, 0.003)], 6, skin, (HEAD, 1.0))
        a.eye(V(s * 0.0195, 0.030, 0.0548), (s, 0.3, 0.35), 0.0068, (0.55, 0.34, 0.035), sides=7)
        a.blade([(V(s * 0.004, 0.0515, 0.0392), V(0, 0, 0.0007)),
                 (V(s * 0.0165, 0.042, 0.0385), V(0, 0, 0.0009)),
                 (V(s * 0.0245, 0.026, 0.0375), V(0, 0, 0))], (s, 1, 0),
                lambda j, c, q: dark, (HEAD, 1.0), thick=0.0006)
        a.blade([(V(s * 0.015, 0.018, 0.0495), V(0.0026, 0, -0.0006)), (V(s * 0.0165, -0.006, 0.0455), V(0.0022, 0, -0.0008)),
                 (V(s * 0.010, -0.029, 0.0345), V(0, 0, 0))], (s * 0.4, 0, 1),
                lambda j, c, q: stripe, (BODY, 0), thick=0.0003)
        # folded hind leg: thigh forward, shank back, foot forward
        hip, knee = V(s * 0.015, -0.028, 0.018), V(s * 0.043, 0.004, 0.022)
        heel = V(s * 0.030, -0.036, 0.008)
        ankle = V(s * 0.040, -0.016, 0.0035)
        limb(a, [(hip, 0.008), (hip.lerp(knee, 0.5), 0.0105), (knee, 0.0055)], 6, skin, HIND, 0.0, 0.35)
        limb(a, [(knee, 0.0055), (knee.lerp(heel, 0.45), 0.0065), (heel, 0.0036)], 5, skin, HIND, 0.35, 0.7)
        limb(a, [(heel, 0.0038), (ankle, 0.003)], 4, shaded(moss, belly), HIND, 0.7, 0.8)
        for dx, dy in ((0.026, 0.006), (0.021, 0.019), (0.009, 0.027)):
            limb(a, [(ankle, 0.0024), (V(ankle.x + s * dx, ankle.y + dy, 0.0014), 0.0015)], 3,
                 flat(moss), HIND, 0.8)
        elbow, wrist = V(s * 0.028, 0.014, 0.015), V(s * 0.020, 0.031, 0.004)
        limb(a, [(V(s * 0.017, 0.018, 0.029), 0.0072), (elbow, 0.0046), (wrist, 0.003)],
             5, shaded(moss, belly), FORE, 0.0, 0.8)
        for dx, dy in ((-0.010, 0.010), (0.000, 0.015), (0.011, 0.009)):
            limb(a, [(wrist, 0.0022), (V(wrist.x + s * dx, wrist.y + dy, 0.0012), 0.0012)],
                 3, flat(moss), FORE, 0.8)
    return a


# --- fowl -------------------------------------------------------------------

def folded_wing(a, path, colour, origin_y, length, thick):
    """A folded wing on each flank from [(y, x, z, half height)]."""
    for s in (-1, 1):
        spine = [(V(s * x, y, z), V(s * h * 0.18, 0, h)) for y, x, z, h in path]
        a.blade(spine, (s, 0, 0.15), colour,
                lambda q: (WING, step(0, 1, (origin_y - q.y) / length)), thick=thick)


def hen():
    a = Animal(0.22, 55)
    body, dark, gold = (0.22, 0.085, 0.030), (0.040, 0.022, 0.018), (0.44, 0.22, 0.055)
    pale, red, shank = (0.38, 0.22, 0.10), (0.33, 0.020, 0.014), (0.48, 0.30, 0.045)

    def plumage(p, up):
        c = mix(pale, body, step(-0.5, 0.3, up))
        if p.y > 0.07 and p.z > 0.23:  # hackles
            c = mix(gold, body, 0.5 + 1.2 * grain((p.x * 3, p.y * 3, p.z * 0.6), 60))
        if grain(p, 70) > 0.28:
            c = mix(c, dark, 0.55)
        return c

    a.tube([(V(0, -0.150, 0.235), 0.014, 0.030), (V(0, -0.115, 0.215), 0.052, 0.068),
            (V(0, -0.050, 0.190), 0.092, 0.092), (V(0, 0.025, 0.182), 0.090, 0.090),
            (V(0, 0.080, 0.205), 0.066, 0.075), (V(0, 0.110, 0.262), 0.038, 0.044),
            (V(0, 0.130, 0.315), 0.027, 0.029), (V(0, 0.142, 0.340), 0.024, 0.025)],
           9, plumage, [(BODY, 0)] * 4 + [(HEAD, 0.0), (HEAD, 0.4), (HEAD, 0.8), (HEAD, 1)], sub=2)
    a.tube([(V(0, 0.118, 0.345), 0.008, 0.008), (V(0, 0.135, 0.354), 0.027, 0.028),
            (V(0, 0.162, 0.354), 0.025, 0.025), (V(0, 0.183, 0.346), 0.014, 0.014)],
           8, lambda p, up: red if p.y > 0.158 and up < 0.75 else mix(gold, body, 0.3), (HEAD, 1.0))
    a.tube([(V(0, 0.178, 0.347), 0.0115, 0.0105), (V(0, 0.197, 0.342), 0.006, 0.0055),
            (V(0, 0.212, 0.334), 0.0008, 0.0008)], 6, flat((0.50, 0.33, 0.08)), (HEAD, 1.0))
    for y, z, h in ((0.166, 0.377, 0.019), (0.150, 0.381, 0.024), (0.133, 0.379, 0.020)):
        a.blade([(V(0, y, z - 0.008), V(0, 0.010, 0)), (V(0, y - 0.003, z + h * 0.5), V(0, 0.007, 0)),
                 (V(0, y - 0.007, z + h * 0.8), V(0, 0, 0))], (1, 0, 0),
                lambda j, c, q: red, (HEAD, 1.0), thick=0.003)
    for s in (-1, 1):
        a.blade([(V(s * 0.008, 0.178, 0.335), V(0, 0.005, 0)), (V(s * 0.010, 0.175, 0.315), V(0, 0.008, 0)),
                 (V(s * 0.010, 0.172, 0.303), V(0, 0, 0))], (s, 0, 0),
                lambda j, c, q: red, (HEAD, 1.0), thick=0.003)
        a.eye(V(s * 0.0232, 0.162, 0.358), (s, 0.25, 0.05), 0.0068, (0.55, 0.19, 0.012), sides=6)
        a.tube([(V(s * 0.040, -0.010, 0.150), 0.026, 0.028), (V(s * 0.043, 0.000, 0.108), 0.020, 0.022),
                (V(s * 0.043, 0.000, 0.078), 0.008, 0.008)], 6, plumage,
               lambda p: (HIND, 0.4 * step(0.16, 0.07, p.z)), root_cap=False)
        limb(a, [(V(s * 0.043, 0.000, 0.086), 0.0075), (V(s * 0.045, -0.006, 0.045), 0.0058),
                 (V(s * 0.046, 0.006, 0.008), 0.0058)], 5, flat(shank), HIND, 0.45, 1.0)
        bird_foot(a, s * 0.046, 0.006, 0.009, shank, scale=3.0)
    folded_wing(a, [(0.085, 0.066, 0.225, 0.016), (0.055, 0.090, 0.215, 0.044),
                    (0.000, 0.102, 0.203, 0.050), (-0.055, 0.092, 0.200, 0.040),
                    (-0.105, 0.064, 0.212, 0.024), (-0.150, 0.040, 0.228, 0.0)],
                lambda j, c, q: mix(body, dark, (0.8 if j > 2 else 0.0) if c <= 0 else 0.15 + 0.1 * j)
                if j < 4 else dark, 0.06, 0.23, 0.011)
    # arched tail fan
    for s in (-1, 1):
        for k, (y, z, w) in enumerate(((-0.215, 0.355, 0.030), (-0.245, 0.310, 0.028), (-0.245, 0.258, 0.024))):
            root = V(s * (0.012 + 0.006 * k), -0.105, 0.240 - k * 0.012)
            tip = V(s * (0.022 + 0.010 * k), y, z)
            mid = root.lerp(tip, 0.55) + V(0, 0.004, 0.016)
            side = (tip - root).cross(V(1, 0, 0)).normalized() * w
            a.blade([(root, side * 0.6), (mid, side), (root.lerp(tip, 0.88) + V(0, 0, 0.008), side * 0.75),
                     (tip, V(0, 0, 0))], (s, 0, 0.1),
                    lambda j, c, q, k=k: dark if (j > 1 or c > 0) else mix(dark, body, 0.45),
                    lambda q: (TAIL, (-0.105 - q.y) / 0.14), thick=0.004)
    return a


def duck():
    a = Animal(0.16, 60)
    breast, flank = (0.12, 0.040, 0.022), (0.33, 0.31, 0.27)
    mantle, black, green = (0.135, 0.105, 0.078), (0.014, 0.013, 0.014), (0.012, 0.085, 0.050)
    white, bill, blue = (0.62, 0.60, 0.54), (0.54, 0.36, 0.035), (0.025, 0.040, 0.17)

    def plumage(p, up):
        c = mix(flank, mantle, step(0.35, 0.8, up))
        if up < -0.75:
            c = mix(c, white, 0.45)
        if p.y > 0.085:
            c = breast
        if p.y < -0.13:
            c = black if up > -0.3 else mix(black, white, 0.2)
        return mix(c, mantle, max(grain(p, 120), 0) * 0.7)

    a.tube([(V(0, -0.200, 0.060), 0.008, 0.006), (V(0, -0.165, 0.042), 0.045, 0.030),
            (V(0, -0.100, 0.032), 0.085, 0.062), (V(0, -0.010, 0.028), 0.100, 0.070),
            (V(0, 0.075, 0.030), 0.087, 0.067), (V(0, 0.130, 0.040), 0.055, 0.052),
            (V(0, 0.152, 0.052), 0.018, 0.022)], 12, plumage, sub=2)
    neck = [(0.095, 0.060, 0.040), (0.128, 0.105, 0.028), (0.135, 0.130, 0.025),
            (0.137, 0.141, 0.0245), (0.140, 0.158, 0.0235), (0.147, 0.182, 0.023)]
    a.tube([(V(0, y, z), r, r) for y, z, r in neck], 10,
           lambda p, up: breast if p.z < 0.128 else (white if p.z < 0.143 else green),
           [(HEAD, w) for w in (0.0, 0.3, 0.55, 0.65, 0.8, 1.0)])
    a.tube([(V(0, 0.115, 0.188), 0.008, 0.008), (V(0, 0.136, 0.190), 0.031, 0.032),
            (V(0, 0.166, 0.190), 0.033, 0.031), (V(0, 0.194, 0.181), 0.019, 0.019),
            (V(0, 0.204, 0.176), 0.006, 0.007)], 12,
           lambda p, up: mix(green, (0.010, 0.030, 0.065), 0.5 + grain(p, 45)), (HEAD, 1.0))
    a.tube([(V(0, 0.188, 0.180), 0.018, 0.015), (V(0, 0.215, 0.170), 0.0165, 0.0085),
            (V(0, 0.240, 0.165), 0.0145, 0.0058), (V(0, 0.253, 0.164), 0.0055, 0.003)], 8,
           lambda p, up: black if p.y > 0.247 and up > 0 else bill, (HEAD, 1.0))
    for s in (-1, 1):
        a.eye(V(s * 0.0292, 0.172, 0.196), (s, 0.3, 0.12), 0.0062, (0.09, 0.040, 0.015), sides=7)
    folded_wing(a, [(0.092, 0.074, 0.062, 0.012), (0.050, 0.098, 0.065, 0.030),
                    (-0.010, 0.107, 0.062, 0.032), (-0.070, 0.092, 0.062, 0.028),
                    (-0.125, 0.064, 0.068, 0.018), (-0.205, 0.024, 0.078, 0.0)],
                lambda j, c, q: ((blue if j == 3 else white) if c < 0 and j in (2, 3, 4) else
                                 (black if j >= 4 else mix(mantle, black, 0.3 if c > 0 else 0.0))),
                0.06, 0.26, 0.008)
    for x in (-0.028, 0.0, 0.028):
        a.blade([(V(x * 0.5, -0.170, 0.055), V(0.017, 0, 0)), (V(x, -0.198, 0.066), V(0.014, 0, 0)),
                 (V(x * 1.3, -0.222, 0.078), V(0, 0, 0))], (0, 0, 1),
                lambda j, c, q: white if x else mantle,
                lambda q: (TAIL, (-0.170 - q.y) / 0.052), thick=0.002)
    for y, z, dy in ((-0.158, 0.082, 0.0), (-0.166, 0.080, -0.006)):  # drake's curl
        a.blade([(V(0, y, z - 0.012), V(0.006, 0, 0)), (V(0, y - 0.014 + dy, z + 0.012), V(0.004, 0, 0)),
                 (V(0, y - 0.002 + dy, z + 0.022), V(0, 0, 0))], (0, 1, 0.4),
                lambda j, c, q: black, (TAIL, 0.3), thick=0.0015)
    return a


ANIMALS = (songbird_perched, songbird_fly, squirrel, hare, butterfly, dragonfly,
           trout, frog, hen, duck)


def plumage_material():
    mat = bpy.data.materials.new("Wildlife")
    mat.use_nodes = True
    attribute = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    attribute.layer_name = "Col"
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    mat.node_tree.links.new(attribute.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    return mat


def export(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True,
                              export_apply=True, use_selection=True)


def contact_sheet(objects, path):
    """Each animal twice (side, three-quarter), scaled to fill its cell."""
    scene = bpy.context.scene
    cols = 4
    rows = math.ceil(len(objects) * 2 / cols)
    flat_ones = {"songbird_fly", "butterfly", "dragonfly"}
    for n, obj in enumerate(objects):
        for view in range(2):
            tilt = 62 if obj.name in flat_ones else (6 if view == 0 else 20)
            yaw = (90 if view == 0 else 142)
            if obj.name in flat_ones:
                yaw = 180 if view == 0 else 130
            rot = (Euler((math.radians(tilt), 0, 0)).to_matrix()
                   @ Euler((0, 0, math.radians(yaw))).to_matrix())
            pts = [rot @ v.co for v in obj.data.vertices]
            lo = Vector([min(p[i] for p in pts) for i in range(3)])
            hi = Vector([max(p[i] for p in pts) for i in range(3)])
            k = 0.9 / max(hi.x - lo.x, hi.z - lo.z)
            index = n * 2 + view
            cell = V(index % cols + 0.5, 0, rows - index // cols - 0.5)
            copy = obj.copy()
            copy.rotation_euler = rot.to_euler()
            copy.scale = (k, k, k)
            copy.location = cell - (lo + hi) * 0.5 * k
            scene.collection.objects.link(copy)
        obj.hide_render = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(cols, rows)
    cam.location = (cols / 2, -20, rows / 2)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for energy, angle in ((2.6, (0.75, -0.55, 0.0)), (0.8, (1.2, 0.9, 0.0))):
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = energy
        sun.rotation_euler = angle
        scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.42, 0.44, 1)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = cols * 420, rows * 420
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = plumage_material()
    os.makedirs(OUT, exist_ok=True)
    objects = []
    for make in ANIMALS:
        obj = make().build(make.__name__, material)
        export(obj, os.path.join(OUT, make.__name__ + ".glb"))
        tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        size = [max(v.co[i] for v in obj.data.vertices) - min(v.co[i] for v in obj.data.vertices)
                for i in range(3)]
        low = min(v.co.z for v in obj.data.vertices)
        print(f"{obj.name}: {tris} tris, size {size[0]:.3f} {size[1]:.3f} {size[2]:.3f}, zmin {low:.3f}")
        objects.append(obj)
    if SHEET:
        contact_sheet(objects, SHEET)


main()
