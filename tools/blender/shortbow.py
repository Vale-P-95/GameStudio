"""Builds Wren's hunting bow, its arrows and its quiver from the approved concept.

Concept: assets/art/concept/characters/wren/fantasy/wren_arco_fantasy.jpg.
Run: python tools/blender/shortbow.py <out_dir>  (needs bpy 5.3, Pillow, numpy).

Metres. Weapons lie along +Y (Godot -Z). The bow's upper limb points to +Y and it
shoots toward +Z (Godot +Y), so the string is on the -Z side. The shape key "Draw"
goes from the strung bow (0) to full draw (1): the limbs bend and the string keeps
its length. Arrows point to +Y with the origin at the nock.
"""

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

OUT = sys.argv[-1]
RNG = np.random.default_rng(11)
TAU = math.tau

# Full draw: distance from the grip to the pulled string.
DRAW = 0.60
# Upper limb, strung, from the grip to the tip: (y, z).
LIMB = [
    (0.0, 0.0),
    (0.09, 0.003),
    (0.2, 0.012),
    (0.32, -0.008),
    (0.43, -0.068),
    (0.52, -0.128),
    (0.58, -0.151),
    (0.625, -0.146),
    (0.655, -0.128),
]
NOCK_AT = 0.945  # part of the limb where the string sits
GRIP_END = 0.115  # half length of the leather grip, in parts of the limb
BIND_NEAR, BIND_FAR = 0.145, 0.565  # thread bindings


# --- Paint -------------------------------------------------------------------


def hexa(code):
    return np.array([int(code[i : i + 2], 16) for i in (1, 3, 5)], np.float32)


def noise(h, w, cells_h, cells_w, octaves=3, gain=1.7):
    """Smooth 0-1 noise; few cells along a side stretch it along that side."""
    out, weight = np.zeros((h, w), np.float32), 0.0
    for o in range(octaves):
        ch, cw = max(int(cells_h * 2**o), 2), max(int(cells_w * 2**o), 2)
        seed = Image.fromarray((RNG.random((ch, cw)) * 255).astype(np.uint8))
        out += np.asarray(seed.resize((w, h), Image.BICUBIC), np.float32) / 255 * 0.5**o
        weight += 0.5**o
    out /= weight
    return np.clip((out - 0.5) * gain + 0.5, 0, 1)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def grid(h, w):
    v, u = np.mgrid[0:h, 0:w].astype(np.float32)
    return (v + 0.5) / h, (u + 0.5) / w


def ink(col, amount):
    """Darkens toward sepia ink, never to black."""
    return col * (1 - amount[..., None]) + hexa("#2B1A12") * amount[..., None]


class Patch:
    """One painted region: colour, height, roughness and metal."""

    def __init__(self, col, height, rough, metal=0.0):
        shape = col.shape[:2]
        self.col = np.clip(col, 0, 255)
        self.height = height
        self.rough = np.broadcast_to(np.float32(rough), shape)
        self.metal = np.broadcast_to(np.float32(metal), shape)


def grain(h, w, cells_around, cells_along, dark, mid, light, rings=9.0):
    """Wood with carved growth lines running along u."""
    flow = noise(h, w, cells_around, cells_along, 2, 1.0)
    fine = noise(h, w, cells_around * 18, cells_along * 3, 2)
    ring = np.abs((flow * rings) % 1.0 - 0.5) * 2
    line = step(0.86, 0.99, ring) * (0.45 + 0.55 * noise(h, w, 5, 24))
    tone = np.clip(flow * 0.55 + fine * 0.45, 0, 1)
    col = mix(mix(dark, mid, step(0.05, 0.5, tone)), light, step(0.55, 0.95, tone) * 0.75)
    return ink(col, line * 0.5), fine * 0.25 - line * 0.7


def paint_limb(h, w):
    """Around v: 0 and 1 are the belly (string side), 0.5 is the back."""
    v, u = grid(h, w)
    red, h1 = grain(h, w, 5, 9, hexa("#5E2A1B"), hexa("#8A452C"), hexa("#B06A44"))
    pale, h2 = grain(h, w, 5, 9, hexa("#AD7F54"), hexa("#D0A578"), hexa("#E8C9A0"))
    wave = (noise(h, w, 2, 26, 3) - 0.5) * 0.05
    edge = np.abs(v - 0.5) - 0.17 + wave
    back = 1 - step(-0.006, 0.006, edge)
    col = red + (pale - red) * back[..., None]
    height = h1 + (h2 - h1) * back
    seam = np.exp(-((edge / 0.007) ** 2))
    col = ink(col, seam * 0.55)
    # Soft hand-painted light on the back, cooler shade on the belly.
    col = col * (0.86 + 0.2 * np.cos((v - 0.5) * TAU) * 0.5 + 0.1)[..., None]
    t = np.abs(u * 2 - 1)
    for at in (BIND_NEAR, BIND_FAR, 0.875):
        col = ink(col, np.exp(-(((t - at) / 0.03) ** 2)) * 0.6)
    return Patch(col, height - seam * 0.5, 0.52 + 0.14 * noise(h, w, 20, 60))


def paint_leather(h, w, base, light, cells=26):
    v, u = grid(h, w)
    big, small = noise(h, w, 5, 5, 3, 1.2), noise(h, w, cells * 3, cells * 3, 2)
    crease = np.abs(noise(h, w, cells, cells, 2) - 0.5) * 2
    crack = 1 - step(0.0, 0.12, crease)
    col = mix(base * 0.84, base, step(0.1, 0.6, big))
    col = mix(col, light, step(0.55, 0.95, big * 0.6 + small * 0.4) * 0.55)
    col = ink(col, crack * 0.16)
    return col, small * 0.3 - crack * 0.35, v, u


def stitches(col, height, dist, along, count, width, colour):
    """A row of waxed stitches: `dist` from the row, `along` 0-1 on it."""
    k = (along * count) % 1.0
    body = (1 - step(width * 0.7, width, np.abs(dist))) * step(0.12, 0.2, k) * step(0.12, 0.2, 1 - k)
    hole = np.exp(-((dist / (width * 1.2)) ** 2)) * np.exp(-((np.minimum(k, 1 - k) / 0.09) ** 2))
    groove = np.exp(-((dist / (width * 2.4)) ** 2))
    col = ink(col, np.clip(groove * 0.4 + hole * 0.7, 0, 0.9))
    lit = 0.8 + 0.3 * np.sin(np.clip(k, 0, 1) * math.pi)
    col = col + (colour * lit[..., None] - col) * body[..., None]
    return col, height - groove * 0.5 - hole + body * 1.6


def paint_grip(h, w):
    """u along the grip, v around it (0.25 is the side the arrow passes)."""
    col, height, v, u = paint_leather(h, w, hexa("#642420"), hexa("#8C4038"))
    # Cord under the leather.
    turns = np.cos((u * 15 + v) * TAU)
    height = height + turns * 0.55
    col = col * (1 + turns * 0.045)[..., None]
    # Crossed lacing on the back, as in the close-up of the concept.
    span = step(0.16, 0.19, u) * (1 - step(0.7, 0.73, u))
    zig = np.abs(((u * 13) % 1.0) * 2 - 1) * 0.055 - 0.0275
    lace = np.minimum(np.abs(v - 0.56 - zig), np.abs(v - 0.56 + zig))
    body = (1 - step(0.0055, 0.0085, lace)) * span
    slit = np.exp(-(((v - 0.56) / 0.007) ** 2)) * span
    near = np.exp(-((lace / 0.017) ** 2)) * span
    col = ink(col, np.clip(near * 0.55 + slit * 0.7, 0, 0.9))
    col = col + (hexa("#54201A") * 1.35 - col) * body[..., None]
    height = height - near * 0.8 - slit + body * 2.4
    # The one line of gold ink, curving round the top of the grip.
    path = 0.845 + 0.055 * np.sin((v - 0.12) * TAU)
    arc = step(0.07, 0.13, v) * (1 - step(0.72, 0.8, v))
    d = np.abs(u - path)
    taper = 0.011 * np.sqrt(np.clip(np.sin(np.clip((v - 0.07) / 0.73, 0, 1) * math.pi), 0, 1))
    gold = (1 - step(taper * 0.75, taper + 0.0015, d)) * arc
    halo = np.exp(-((d / 0.019) ** 2)) * arc
    col = ink(col, halo * 0.5 * (1 - gold))
    shine = 0.82 + 0.32 * noise(h, w, 14, 14)
    col = col + (hexa("#E2AE48") * shine[..., None] - col) * gold[..., None]
    height = height + gold * 1.2
    ends = np.exp(-((np.minimum(u, 1 - u) / 0.05) ** 2))
    col = ink(col, ends * 0.6)
    rough = 0.6 - gold * 0.3
    return Patch(col, height, rough, gold * 0.85)


def paint_thread(h, w, tint="#E3D3AE", turns=1, slant=90):
    """Waxed thread running along v; `turns` strands side by side in u."""
    v, u = grid(h, w)
    k = (u * turns) % 1.0
    round_ = np.sqrt(np.clip(1 - (k * 2 - 1) ** 2, 0, 1))
    ply = 0.5 + 0.5 * np.cos((v * slant + k * 1.3) * TAU)
    tone = 0.45 + 0.4 * round_ + 0.2 * ply
    col = hexa(tint) * tone[..., None]
    col = mix(col, hexa("#8C6F48"), (1 - step(0.0, 0.5, round_)) * 0.6)
    col = mix(col, hexa("#A98F62"), noise(h, w, 8, 8) * 0.22)
    return Patch(col, round_ * 2.0 + ply * 0.8, 0.85)


def paint_horn(h, w):
    v, u = grid(h, w)
    flow = noise(h, w, 9, 2, 3)
    col = mix(hexa("#2A1F19"), hexa("#5B4636"), step(0.3, 0.8, flow))
    col = mix(col, hexa("#A08464"), step(0.8, 1.0, flow) * 0.6)
    return Patch(col, flow * 0.4, 0.32 + 0.12 * noise(h, w, 10, 10))


def paint_ash(h, w):
    col, height = grain(h, w, 3, 5, hexa("#A07C52"), hexa("#CDA878"), hexa("#E6CBA0"), 5.0)
    return Patch(col, height * 0.6, 0.6)


def paint_feather(h, w):
    """u from the front of the vane to the nock, v from the quill to the edge."""
    v, u = grid(h, w)
    barbs = (u * 46 + v * 6.0) % 1.0
    line = 1 - step(0.0, 0.22, np.minimum(barbs, 1 - barbs))
    grey = step(0.34, 0.75, noise(h, w, 3, 5, 3) * 0.6 + v * 0.55)
    col = mix(hexa("#EFEAE0"), hexa("#77767A"), grey)
    col = mix(col, hexa("#4A4850"), step(0.7, 1.0, grey * v) * 0.6)
    col = ink(col, line * 0.28 + (1 - step(0.02, 0.09, v)) * 0.35)
    return Patch(col, line * -0.8, 0.85)


def paint_iron(h, w):
    v, u = grid(h, w)
    hammer, fine = noise(h, w, 9, 9, 2), noise(h, w, 50, 50, 2)
    col = mix(hexa("#4C5056"), hexa("#747A80"), step(0.1, 0.9, hammer))
    col = mix(col, hexa("#A3A9AD"), step(0.7, 1.1, hammer * 0.7 + fine * 0.3))
    return Patch(col, hammer * 1.4 + fine * 0.3, 0.45 + 0.15 * fine, 0.45)


def paint_brass(h, w):
    hammer, fine = noise(h, w, 7, 14, 2), noise(h, w, 40, 40, 2)
    col = mix(hexa("#6E4D1D"), hexa("#B98B3C"), step(0.15, 0.65, hammer))
    col = mix(col, hexa("#EBCB7E"), step(0.7, 0.98, hammer * 0.75 + fine * 0.25))
    return Patch(col, hammer * 0.9, 0.36 + 0.2 * fine, 0.75)


def paint_quiver(h, w):
    """u along the quiver (0 the foot, 1 the rim), v around it."""
    col, height, v, u = paint_leather(h, w, hexa("#64402A"), hexa("#9A6A46"), 34)
    for at in (0.93, 0.975):
        edge = np.exp(-(((u - 0.952) / 0.03) ** 2))
        col = ink(col, edge * 0.08)
        col, height = stitches(col, height, u - at, v, 34, 0.0032, hexa("#D8BE8C"))
    # The seam that closes the tube, stitched on both lips.
    lip = v - 0.3
    col = ink(col, np.exp(-((lip / 0.004) ** 2)) * 0.8)
    height = height - np.exp(-((lip / 0.005) ** 2)) * 2
    for side in (-0.022, 0.022):
        col, height = stitches(col, height, lip - side, u, 30, 0.0042, hexa("#D8BE8C"))
    for at in (0.3, 0.68):
        col = ink(col, np.exp(-(((u - at) / 0.045) ** 2)) * 0.4)
    wear = step(0.62, 0.9, noise(h, w, 6, 6)) * np.exp(-((u / 0.12) ** 2))
    col = mix(col, hexa("#B58A62"), wear * 0.6)
    col = ink(col, np.exp(-(((1 - u) / 0.05) ** 2)) * 0.35)
    return Patch(col, height, 0.62)


def paint_strap(h, w):
    """u along the strap, stitched near both edges."""
    col, height, v, u = paint_leather(h, w, hexa("#54331F"), hexa("#8A5C3B"), 20)
    for at in (0.14, 0.86):
        col, height = stitches(col, height, v - at, u, w / h * 5, 0.024, hexa("#CDB07C"))
    rim = np.exp(-((np.minimum(v, 1 - v) / 0.05) ** 2))
    return Patch(ink(col, rim * 0.5), height, 0.62)


def paint_knob(h, w):
    col, height, v, u = paint_leather(h, w, hexa("#6B4226"), hexa("#A6754A"), 12)
    k = np.abs(((v * 4) % 1.0) - 0.5)
    col, height = stitches(col, height, k * 0.5, u, 11, 0.018, hexa("#D8BE8C"))
    return Patch(col, height, 0.66)


class Atlas:
    """Packs patches in one square picture and maps local UVs into them."""

    def __init__(self, name, size, layout, flat=0.5):
        self.rects = {}
        self.size = size
        bc = np.zeros((size, size, 3), np.float32) + 90
        height = np.zeros((size, size), np.float32)
        rough = np.zeros((size, size), np.float32) + 0.7
        metal = np.zeros((size, size), np.float32)
        for key, (x, y, w, h, paint) in layout.items():
            patch = paint(h, w)
            box = (slice(y, y + h), slice(x, x + w))
            bc[box], height[box] = patch.col, patch.height
            rough[box], metal[box] = patch.rough, patch.metal
            self.rects[key] = (x, y, w, h)
        tone = height
        for axis in (0, 1, 0, 1):
            tone = (np.roll(tone, 1, axis) + tone * 2 + np.roll(tone, -1, axis)) / 4
        dx = (np.roll(tone, -1, 1) - np.roll(tone, 1, 1)) * flat * 2
        dy = (np.roll(tone, -1, 0) - np.roll(tone, 1, 0)) * flat * 2
        n = np.dstack([-dx, -dy, np.ones_like(tone)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        orm = np.dstack([np.ones_like(rough), rough, metal])
        self.mat = self._material(name, bc, (n * 0.5 + 0.5) * 255, orm * 255)

    def _material(self, name, bc, normal, orm):
        mat = bpy.data.materials.new(f"M_{name}")
        mat.use_nodes = True
        tree = mat.node_tree
        bsdf = tree.nodes["Principled BSDF"]
        links = tree.links
        for kind, data in (("BC", bc), ("N", normal), ("ORM", orm)):
            path = os.path.join("/tmp", f"T_{name}_{kind}.png")
            # Rows go up like V does, pictures go down.
            Image.fromarray(np.clip(data[::-1], 0, 255).astype(np.uint8)).save(path)
            node = tree.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(path)
            if kind == "BC":
                links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
                continue
            node.image.colorspace_settings.name = "Non-Color"
            if kind == "N":
                bump = tree.nodes.new("ShaderNodeNormalMap")
                links.new(node.outputs["Color"], bump.inputs["Color"])
                links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            else:
                split = tree.nodes.new("ShaderNodeSeparateColor")
                links.new(node.outputs["Color"], split.inputs["Color"])
                links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
                links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])
        return mat

    def uv(self, key, u, v):
        x, y, w, h = self.rects[key]
        pad = 3
        u, v = min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0)
        return (
            (x + pad + u * (w - 2 * pad)) / self.size,
            (y + pad + v * (h - 2 * pad)) / self.size,
        )


# --- Meshes ------------------------------------------------------------------


class Builder:
    """Collects rings, sheets and tubes into one mesh with UVs."""

    def __init__(self, atlas):
        self.atlas = atlas
        self.verts, self.faces, self.uvs = [], [], []

    def skin(self, key, rows, us, vs, closed=True, caps=(False, False), flip=False):
        """Joins `rows` of points. `us` one per row, `vs` one per column (plus one if closed)."""
        base, cols = len(self.verts), len(rows[0])
        for row in rows:
            self.verts.extend(Vector(p) for p in row)
        for i in range(len(rows) - 1):
            for k in range(cols if closed else cols - 1):
                m = (k + 1) % cols
                a, b = base + i * cols + k, base + i * cols + m
                quad = [a, b, b + cols, a + cols]
                corner = [
                    self.atlas.uv(key, us[i], vs[k]),
                    self.atlas.uv(key, us[i], vs[k + 1]),
                    self.atlas.uv(key, us[i + 1], vs[k + 1]),
                    self.atlas.uv(key, us[i + 1], vs[k]),
                ]
                if flip:
                    quad.reverse()
                    corner.reverse()
                self.faces.append(quad)
                self.uvs.append(corner)
        for end, row in ((0, 0), (1, len(rows) - 1)):
            if not caps[end]:
                continue
            ring = [base + row * cols + k for k in range(cols)]
            uv = self.atlas.uv(key, us[row], 0.5)
            if (end == 0) != flip:
                ring.reverse()
            self.faces.append(ring)
            self.uvs.append([uv] * cols)

    def tube(self, key, path, radius, sides=10, closed=False, caps=True, turns=1.0):
        pts = [Vector(p) for p in path]
        n = len(pts)
        rows, us = [], []
        side = None
        for i, p in enumerate(pts):
            ahead = pts[(i + 1) % n] if closed or i + 1 < n else p
            behind = pts[i - 1] if closed or i > 0 else p
            axis = (ahead - behind).normalized()
            if side is None:
                side = axis.orthogonal().normalized()
            side = (side - axis * side.dot(axis)).normalized()
            up = axis.cross(side)
            r = radius(i / max(n - 1, 1)) if callable(radius) else radius
            ring = [
                p + (side * math.cos(TAU * k / sides) + up * math.sin(TAU * k / sides)) * r
                for k in range(sides)
            ]
            rows.append(ring)
            us.append(i / max(n - 1, 1) * turns % 1.0001)
        if closed:
            rows.append(rows[0])
            us.append(1.0)
        vs = [k / sides for k in range(sides + 1)]
        self.skin(key, rows, us, vs, True, (caps and not closed,) * 2)

    def mesh(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap")
        for poly, corner in zip(mesh.polygons, self.uvs):
            poly.use_smooth = True
            for loop, uv in zip(poly.loop_indices, corner):
                layer.data[loop].uv = uv
        mesh.materials.append(self.atlas.mat)
        mesh.set_sharp_from_angle(angle=math.radians(50))
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


# --- The bow -----------------------------------------------------------------


class Limbs:
    """Centre line of the bow, strung or bent by the draw."""

    def __init__(self):
        pts = [Vector((0, *LIMB[0])) * -1 + Vector((0, 0, 2 * LIMB[1][1]))]
        pts[0] = Vector((0, -LIMB[1][0], LIMB[1][1]))
        pts += [Vector((0, y, z)) for y, z in LIMB]
        pts.append(pts[-1] * 2 - pts[-2])
        fine = []
        for i in range(1, len(pts) - 2):
            a, b, c, d = pts[i - 1 : i + 3]
            for k in range(60):
                t = k / 60
                fine.append(
                    0.5
                    * (
                        2 * b
                        + (c - a) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (3 * b - 3 * c + d - a) * t**3
                    )
                )
        fine.append(pts[-2])
        seg = [fine[i + 1] - fine[i] for i in range(len(fine) - 1)]
        run = np.concatenate([[0], np.cumsum([s.length for s in seg])])
        ang = np.array([math.atan2(-s.z, s.y) for s in seg])
        self.length = float(run[-1])
        self.n = 600
        mids = (np.arange(self.n) + 0.5) / self.n
        self.rest = np.interp(mids * self.length, (run[1:] + run[:-1]) / 2, ang)
        self.flex = step(0.13, 0.8, mids)
        self.bend = 0.0
        self._trace()
        nock = self.string_seat(1)
        self.half_string = nock.y
        self.brace = nock.z
        lo, hi = 0.0, 2.0
        for _ in range(50):
            self.bend = (lo + hi) / 2
            self._trace()
            reach = (self.string_seat(1) - Vector((0, 0, -DRAW))).length
            lo, hi = (self.bend, hi) if reach > self.half_string else (lo, self.bend)
        self.full = self.bend
        self.pose(0.0)

    def pose(self, draw):
        self.bend = self.full * draw
        self._trace()

    def _trace(self):
        self.ang = self.rest + self.bend * self.flex
        ds = self.length / self.n
        self.y = np.concatenate([[0], np.cumsum(np.cos(self.ang) * ds)])
        self.z = np.concatenate([[0], np.cumsum(-np.sin(self.ang) * ds)])

    def frame(self, t):
        """Point and back direction at `t` (-1 lower tip, 1 upper tip)."""
        s = min(abs(t), 1.0) * self.n
        knots = np.arange(self.n + 1)
        y, z = np.interp(s, knots, self.y), np.interp(s, knots, self.z)
        ang = np.interp(s - 0.5, np.arange(self.n), self.ang) * step(0.0, 0.03, abs(t))
        sign = 1 if t >= 0 else -1
        return Vector((0, y * sign, z)), Vector((0, math.sin(ang) * sign, math.cos(ang)))

    def section(self, t):
        """Half width (x) and half thickness (z) of the wood."""
        a = abs(t)
        wide = np.interp(a, [0, 0.12, 0.2, 0.4, 0.7, 0.87, 1], [16, 17, 24, 25, 18, 12, 11])
        thick = np.interp(a, [0, 0.12, 0.2, 0.4, 0.7, 0.87, 1], [17, 18, 18, 15, 12, 9.5, 9])
        return wide / 1000, thick / 1000

    def ring(self, t, sides, grow=0.0, scale=1.0, power=2.6, shape=None):
        """Rounded section; column 0 is the belly, half way round is the back."""
        centre, back = self.frame(t)
        wide, thick = self.section(t)
        pts = []
        for k in range(sides):
            a = TAU * k / sides
            ca, sa = -math.cos(a), math.sin(a)
            norm = (abs(ca) ** power + abs(sa) ** power) ** (-1 / power)
            extra = grow + (shape(k / sides) if shape else 0.0)
            x = sa * norm * (wide * scale + extra)
            z = ca * norm * (thick * scale + extra)
            pts.append(centre + Vector((x, 0, 0)) + back * z)
        return pts

    def string_seat(self, sign):
        centre, back = self.frame(NOCK_AT * sign)
        return centre - back * 0.0085


def build_bow(atlas, limbs, draw):
    limbs.pose(draw)
    b = Builder(atlas)
    sides = 24
    vs = [k / sides for k in range(sides + 1)]
    ts = np.linspace(-0.9, 0.9, 97)
    b.skin("limb", [limbs.ring(t, sides) for t in ts], [(t + 1) / 2 for t in ts], vs)

    # Grip: leather over cord, with the shelf the arrow rests on (+X side).
    def shelf(u):
        cut = step(0.70, 0.725, np.float32(u))

        def shape(v):
            side = math.exp(-(((v - 0.27) / 0.12) ** 2))
            lip = math.exp(-(((u - 0.68) / 0.05) ** 2))
            return side * (0.0045 * lip - 0.0035 * float(cut))

        return shape

    us = sorted(set(np.linspace(0, 1, 40).tolist() + [0.695, 0.7, 0.705, 0.71, 0.715, 0.72, 0.725]))
    rows = []
    for u in us:
        swell = 0.0035 + 0.0022 * math.sin(u * math.pi)
        rows.append(limbs.ring((u * 2 - 1) * GRIP_END * 1.12, sides * 2, swell, shape=shelf(u)))
    fine = [k / (sides * 2) for k in range(sides * 2 + 1)]
    b.skin("grip", rows, us, fine)

    # Waxed thread bindings: a sleeve with one ridge per turn.
    for at, turns, high in ((BIND_NEAR, 6, 0.0034), (BIND_FAR, 5, 0.0026)):
        half = turns * 0.0021 / limbs.length * 1.45
        for sign in (-1, 1):
            rows, us = [], []
            for i in range(turns * 6 + 1):
                k = i / 6
                ridge = abs(math.sin(k * math.pi)) ** 0.7
                t = sign * at + (i / (turns * 6) * 2 - 1) * half
                base = 0.0035 if at == BIND_NEAR else 0.0006
                rows.append(limbs.ring(t, sides, base + high * ridge))
                us.append(i / (turns * 6))
            rows.insert(0, limbs.ring(sign * at - half, sides, -0.002))
            rows.append(limbs.ring(sign * at + half, sides, -0.002))
            b.skin("thread", rows, [0.0, *us, 1.0], vs)

    # Horn tips with the notch for the string.
    for sign in (-1, 1):
        rows, us = [], []
        for i in range(31):
            k = i / 30
            swell = 1.12 + 0.55 * math.sin(min(k * 1.15, 1) * math.pi) ** 1.5
            notch = math.exp(-(((0.86 + 0.14 * k - NOCK_AT) / 0.008) ** 2))
            close = math.sqrt(max(1 - max((k - 0.72) / 0.28, 0) ** 2, 0.004))
            rows.append(
                limbs.ring(sign * (0.86 + 0.14 * k), sides, 0.0, (swell - notch * 0.4) * close, 2.2)
            )
            us.append(k)
        b.skin("horn", rows, us, vs, True, (True, True), flip=sign < 0)

    # String: two straight halves, a loop on each tip and the serving.
    top, low = limbs.string_seat(1), limbs.string_seat(-1)
    pull = Vector((0, 0, limbs.brace + (-DRAW - limbs.brace) * draw))
    path = [low.lerp(pull, i / 20) for i in range(20)] + [pull.lerp(top, i / 20) for i in range(21)]
    b.tube("string", path, 0.0017, 8, turns=6.0)
    serve = [pull + (low - pull).normalized() * (0.05 - i * 0.005) for i in range(10)]
    serve += [pull + (top - pull).normalized() * (i * 0.005) for i in range(11)]
    b.tube("serving", serve, 0.0026, 10)
    for sign in (-1, 1):
        centre, back = limbs.frame(NOCK_AT * sign)
        wide, thick = limbs.section(NOCK_AT * sign)
        loop = []
        for k in range(20):
            a = TAU * k / 20
            off = Vector((math.sin(a) * wide * 1.32, 0, 0)) - back * math.cos(a) * thick * 1.32
            loop.append(centre + off)
        b.tube("string", loop, 0.0019, 8, closed=True)
    return b


# --- Arrows ------------------------------------------------------------------


def blade_sheet(b, key, outline, thick, turn):
    """A flat vane standing on the shaft: `outline` is (y, foot, top)."""
    side = Vector((math.cos(turn), 0, math.sin(turn)))
    face = Vector((-math.sin(turn), 0, math.cos(turn)))
    span = outline[-1][0] - outline[0][0]
    tall = max(top for _, _, top in outline)
    for sign in (-1, 1):
        rows, us = [], []
        for y, foot, top in outline:
            row = []
            for k in range(4):
                r = foot + (top - foot) * k / 3
                row.append(Vector((0, y, 0)) + side * r + face * sign * thick * (1 - k / 3 * 0.85))
            rows.append(row)
            us.append(1 - (y - outline[0][0]) / span)
        ends = [k / 3 * tall / tall for k in range(4)]
        b.skin(key, rows, us, ends, False, flip=sign > 0)


def build_arrow(b, kind, origin=None, turn=0.0, short=0.0):
    """One arrow along +Y; `short` leaves out the hidden part inside the quiver."""
    start = len(b.verts)
    shaft = [Vector((0, 0.012 + i / 12 * (0.648 - short), 0)) for i in range(13)]
    b.tube("shaft", shaft, 0.0042, 10)
    # Horn nock with a slot for the string (open along X).
    body = [(0, 0.03, 0), (0, 0.022, 0), (0, 0.013, 0), (0, 0.011, 0)]
    b.tube("nock", body, lambda t: 0.0052 + 0.0012 * math.sin(t * math.pi), 10)
    for sign in (-1, 1):
        prong = [(0, 0.012, sign * 0.0036), (0, 0.004, sign * 0.0042), (0, -0.005, sign * 0.0038)]
        b.tube("nock", prong, lambda t: 0.0026 - 0.001 * t, 8)
    # Red thread before and after the feathers.
    for y0, turns in ((0.034, 5), (0.172, 7)):
        rows, us = [], []
        for i in range(turns * 4 + 1):
            r = 0.0044 + 0.0016 * abs(math.sin(i / 4 * math.pi))
            y = y0 + i / 4 * 0.0032
            rows.append([(math.sin(TAU * k / 10) * r, y, math.cos(TAU * k / 10) * r) for k in range(10)])
            us.append(i / (turns * 4))
        b.skin("red", rows, us, [k / 10 for k in range(11)])
    outline = []
    for i in range(25):
        k = i / 24
        rise = 0.022 * (math.sin(min(k * 2.4 + 0.18, 1) * math.pi / 2)) * (1 - k) ** 0.45
        rag = 1 - 0.12 * ((i * 7) % 5 == 0) - 0.06 * ((i * 3) % 4 == 0)
        outline.append((0.05 + k * 0.122, 0.0035, 0.0045 + rise * rag))
    for k in range(3):
        blade_sheet(b, "feather", outline, 0.0009, TAU * k / 3 + math.pi / 2)
    if short == 0.0 and kind == "hunting":
        hunting_head(b)
    elif short == 0.0:
        profile = [(0.0052, 0.632), (0.0075, 0.636), (0.008, 0.645), (0.0066, 0.65), (0.012, 0.655)]
        profile += [(0.0185, 0.664), (0.0215, 0.676), (0.0205, 0.688), (0.016, 0.698), (0.008, 0.704)]
        profile += [(0.0005, 0.706)]
        rows = [
            [(math.sin(TAU * k / 20) * r, y, math.cos(TAU * k / 20) * r) for k in range(20)]
            for r, y in profile
        ]
        us = [i / (len(profile) - 1) for i in range(len(profile))]
        b.skin("knob", rows, us, [k / 20 for k in range(21)], True, (True, True))
    if origin is not None:
        for i in range(start, len(b.verts)):
            p = b.verts[i]
            c, s = math.cos(turn), math.sin(turn)
            b.verts[i] = origin @ Vector((p.x * c + p.z * s, p.y, p.z * c - p.x * s))


def hunting_head(b):
    """Forged head: socket, then a barbed blade with a raised middle rib."""
    socket = [(0, 0.63 + i * 0.006, 0) for i in range(7)]
    b.tube("iron", socket, lambda t: 0.0068 - 0.0018 * t + 0.0012 * (t < 0.2), 12)
    # (y, half width) of the edge; the barbs sweep back past the root.
    root, tip = 0.662, 0.742
    edge = [(0.648, 0.0165), (0.66, 0.0158), (0.678, 0.0128), (0.698, 0.0092), (0.72, 0.005)]
    edge.append((tip, 0.0004))
    for flat in (-1, 1):
        for sign in (-1, 1):
            rows, us = [], []
            for i, (y, half) in enumerate(edge):
                k = i / (len(edge) - 1)
                rib_y = max(y, root)
                rib = 0.0052 * (1 - k) + 0.0006
                rows.append(
                    [
                        (0, rib_y, flat * rib),
                        (sign * half * 0.45, (rib_y + y) / 2, flat * rib * 0.5),
                        (sign * half, y, 0),
                    ]
                )
                us.append(k)
            b.skin("iron", rows, us, [0.0, 0.45, 0.95], False, flip=flat * sign > 0)


# --- Quiver ------------------------------------------------------------------


def oval(y, rx, rz, sides):
    """Column 0 at the back; +X is a quarter of the way round."""
    return [
        (math.sin(TAU * k / sides) * rx, y, -math.cos(TAU * k / sides) * rz) for k in range(sides)
    ]


def quiver_radius(y):
    """Half widths (x, z) of the quiver at height `y` (0 is the foot)."""
    t = y / 0.46
    bow_ = 0.0025 * math.sin(t * math.pi)
    return 0.037 + 0.022 * t + bow_, 0.029 + 0.018 * t + bow_


def sheet(b, key, rows, normals, thick, us, vs):
    """A strip of leather with thickness and closed edges."""
    out = [[Vector(p) + Vector(n) * thick for p, n in zip(r, m)] for r, m in zip(rows, normals)]
    inn = [[Vector(p) for p in r] for r in rows]
    loop = [o + i[::-1] for o, i in zip(out, inn)]
    around = vs + [v for v in vs[::-1]] + [vs[0]]
    b.skin(key, loop, us, around, True, (True, True))


def build_quiver(b):
    sides = 40
    vs = [k / sides for k in range(sides + 1)]
    foot = [(0.0, 0.25), (0.001, 0.75), (0.006, 0.95), (0.014, 1.0)]
    rows, us = [], []
    for y, part in foot + [(0.014 + i / 24 * 0.446, 1.0) for i in range(1, 25)]:
        rx, rz = quiver_radius(y)
        rows.append(oval(y, rx * part, rz * part, sides))
        us.append(y / 0.46)
    # Over the rim and down inside.
    rx, rz = quiver_radius(0.46)
    inside = [(0.463, -0.002), (0.46, -0.004), (0.40, -0.006), (0.30, -0.01)]
    for y, grow in inside:
        rows.append(oval(y, rx + grow, rz + grow, sides))
        us.append(1.0 if y > 0.45 else 0.97 - (0.46 - y))
    b.skin("quiver", rows, us, vs, True, (True, False))
    rx, rz = quiver_radius(0.33)
    b.skin("dark", [oval(0.32, rx, rz, sides), oval(0.32, 0.001, 0.001, sides)], [0, 1], vs)
    # Brass band on the mouth: rolled lip above, bead below.
    band = [(0.430, 0.0005), (0.431, 0.0042), (0.435, 0.005), (0.438, 0.0032), (0.455, 0.0034)]
    band += [(0.458, 0.0055), (0.463, 0.0066), (0.468, 0.005), (0.4695, 0.0015), (0.467, -0.002)]
    band += [(0.45, -0.0045)]
    rows = []
    for y, grow in band:
        rx, rz = quiver_radius(min(y, 0.46))
        rows.append(oval(y, rx + grow, rz + grow, sides))
    b.skin("brass", rows, [i / (len(band) - 1) for i in range(len(band))], vs)
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        rx, rz = quiver_radius(0.446)
        at = Vector((math.sin(a) * (rx + 0.003), 0.4465, -math.cos(a) * (rz + 0.003)))
        out = Vector((math.sin(a) / rx, 0, -math.cos(a) / rz)).normalized()
        b.tube("brass", [at, at + out * 0.0015, at + out * 0.003], lambda t: 0.0042 * (1.05 - t * t), 10)

    # Flap folded back outside the mouth.
    rows, normals = [], []
    for i in range(13):
        t = i / 12
        row, norm = [], []
        for k in range(11):
            side = k / 10 * 2 - 1
            a = math.pi + side * 0.62 * (1 - 0.35 * t**2)
            y = 0.452 - t * (0.125 - 0.035 * side**2) if t > 0.12 else 0.452 + 0.01 * math.sin(t / 0.12 * math.pi)
            rx, rz = quiver_radius(min(y, 0.46))
            lift = 0.0065 + 0.02 * math.sin(t * math.pi * 0.5) ** 2 * (1 - 0.3 * t)
            row.append((math.sin(a) * (rx + lift), y, -math.cos(a) * (rz + lift)))
            norm.append((math.sin(a), 0, -math.cos(a)))
        rows.append(row)
        normals.append(norm)
    sheet(b, "flap", rows, normals, 0.0035, [i / 12 for i in range(13)], [k / 10 for k in range(11)])

    for y in (0.14, 0.315):
        strap(b, y)


def strap(b, y):
    """A belt strap round the quiver whose tail runs out to +X through a buckle."""
    rx, rz = quiver_radius(y)
    half = 0.0125
    path, outs = [], []
    for i in range(41):
        a = math.pi / 2 + TAU * i / 40 * 0.985
        path.append(Vector((math.sin(a) * (rx + 0.001), 0, -math.cos(a) * (rz + 0.001))))
        outs.append(Vector((math.sin(a) / rx, 0, -math.cos(a) / rz)).normalized())
    rows = [[p + Vector((0, y - half, 0)), p + Vector((0, y + half, 0))] for p in path]
    sheet(b, "strap", rows, [[o, o] for o in outs], 0.0032, [i / 40 for i in range(41)], [0.0, 1.0])
    rows, normals = [], []
    for i in range(15):
        t = i / 14
        x, z = rx - 0.004 + t * 0.078, 0.004 + 0.012 * math.sin(t * math.pi * 0.8)
        narrow = half * (1 if t < 0.85 else math.sqrt(max(1 - ((t - 0.85) / 0.16) ** 2, 0.02)))
        drop = -0.006 * t * t
        rows.append([(x, y - narrow + drop, z), (x, y + narrow + drop, z)])
        slope = Vector((-0.012 * 0.8 * math.pi * math.cos(t * math.pi * 0.8), 0, 0.078)).normalized()
        normals.append([slope, slope])
    sheet(b, "strap", rows, normals, 0.0034, [i / 14 * 0.45 for i in range(15)], [0.0, 1.0])
    # Buckle: rounded frame, middle bar and prong.
    cx, cz = rx + 0.042, 0.0185
    frame = []
    for k in range(32):
        a = TAU * k / 32
        ca, sa = math.cos(a), math.sin(a)
        n = (abs(ca) ** 6 + abs(sa) ** 6) ** (-1 / 6)
        frame.append((cx + ca * n * 0.0135, y - 0.002 + sa * n * 0.0185, cz))
    b.tube("brass", frame, 0.0026, 10, closed=True)
    bar = [(cx - 0.0125, y - 0.002 + (i / 6 * 2 - 1) * 0.0175, cz - 0.0005) for i in range(7)]
    b.tube("brass", bar, 0.0026, 8)
    prong = [(cx - 0.0125 + i / 6 * 0.0275, y - 0.002, cz + 0.003 + 0.0012 * math.sin(i)) for i in range(7)]
    b.tube("brass", prong, lambda t: 0.0021 - 0.0006 * t, 8)


# --- Output ------------------------------------------------------------------


def export(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT, name + ".glb"),
        use_selection=True,
        export_image_format="WEBP",
        export_image_quality=90,
        export_yup=True,
        export_morph=True,
        export_morph_normal=True,
    )
    tris = sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)
    print(name, "tris", tris)


def dark(h, w):
    return Patch(np.zeros((h, w, 3), np.float32) + hexa("#1D130D"), np.zeros((h, w), np.float32), 1.0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    bow_paint = Atlas(
        "Shortbow",
        4096,
        {
            "limb": (0, 0, 4096, 900, paint_limb),
            "grip": (0, 920, 2400, 1900, paint_grip),
            "thread": (2420, 920, 1000, 1900, lambda h, w: paint_thread(h, w, turns=6)),
            "horn": (3440, 920, 640, 1900, paint_horn),
            "string": (0, 2840, 4096, 160, lambda h, w: twist(h, w, "#D9C79E", 60)),
            "serving": (0, 3020, 2048, 300, lambda h, w: twist(h, w, "#7A5636", 34, 0.0)),
        },
        0.9,
    )
    limbs = Limbs()
    strung, drawn = build_bow(bow_paint, limbs, 0.0), build_bow(bow_paint, limbs, 1.0)
    bow = strung.mesh("Shortbow")
    bow.shape_key_add(name="Basis")
    key = bow.shape_key_add(name="Draw")
    for i, p in enumerate(drawn.verts):
        key.data[i].co = p
    key.value = 0.0
    print("brace", round(limbs.brace, 4), "tip", round(float(limbs.y[-1]), 4), "bend", limbs.full)
    export([bow], "wpn_hero_shortbow")

    parts = {
        "shaft": (0, 0, 2048, 200, paint_ash),
        "feather": (0, 220, 1200, 420, paint_feather),
        "red": (1220, 220, 420, 420, lambda h, w: paint_thread(h, w, "#B23A2C", 6, 40)),
        "nock": (1660, 220, 388, 420, paint_horn),
        "iron": (0, 660, 1000, 700, paint_iron),
        "knob": (1020, 660, 1000, 700, paint_knob),
    }
    arrow_paint = Atlas("Arrow", 2048, parts, 0.9)
    for kind in ("hunting", "blunt"):
        b = Builder(arrow_paint)
        build_arrow(b, kind)
        export([b.mesh(f"Arrow_{kind}")], f"wpn_arrow_{kind}")

    quiver_paint = Atlas(
        "Quiver",
        4096,
        {
            "quiver": (0, 0, 4096, 2300, paint_quiver),
            "strap": (0, 2320, 3000, 340, paint_strap),
            "brass": (0, 2680, 1500, 1400, paint_brass),
            "flap": (1520, 2680, 1400, 1400, paint_flap),
            "dark": (3020, 2320, 200, 200, dark),
        },
        0.9,
    )
    b = Builder(quiver_paint)
    build_quiver(b)
    pieces = [b.mesh("Quiver")]
    # Eight arrows, each its own node so the game can empty the quiver.
    from mathutils import Matrix

    for i in range(8):
        a = TAU * (i / 8 + 0.03)
        ring = 0.62 if i % 2 else 0.5
        x, z = math.sin(a) * 0.052 * ring, -math.cos(a) * 0.041 * ring
        lean = Matrix.Rotation(-x * 2.6, 4, "Z") @ Matrix.Rotation(z * 2.6, 4, "X")
        top = 0.655 + 0.02 * math.sin(i * 2.4)
        flip = Matrix.Rotation(math.pi, 4, "Z")
        where = Matrix.Translation((x * 1.5, top, z * 1.5)) @ lean @ flip
        b = Builder(arrow_paint)
        build_arrow(b, "hunting", where, i * 0.9, short=0.36)
        pieces.append(b.mesh(f"QuiverArrow{i + 1}"))
    export(pieces, "wpn_quiver")
    for obj in bpy.data.objects:
        obj.select_set(False)
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/shortbow.blend")


def twist(h, w, tint, count, slant=1.0):
    """Twisted cord along u."""
    v, u = grid(h, w)
    ply = 0.5 + 0.5 * np.cos((u * count + v * slant * 2) * TAU)
    col = hexa(tint) * (0.55 + 0.5 * ply**0.7)[..., None]
    return Patch(mix(col, hexa("#6B5233"), (1 - step(0, 0.3, ply)) * 0.5), ply * 2.0, 0.8)


def paint_flap(h, w):
    col, height, v, u = paint_leather(h, w, hexa("#64402A"), hexa("#9A6A46"), 26)
    near = np.minimum(np.minimum(v, 1 - v), 1 - u)
    col, height = stitches(col, height, near - 0.07, np.where(near == 1 - u, v, u), 20, 0.008, hexa("#D8BE8C"))
    return Patch(ink(col, np.exp(-((near / 0.03) ** 2)) * 0.5), height, 0.62)


if __name__ == "__main__":
    main()
