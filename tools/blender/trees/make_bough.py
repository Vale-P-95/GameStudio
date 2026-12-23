"""The dead bough of the Watch Ridge on which the sasabonsam sits: a thick broken branch with
stubs of side branches and a splintered end. It wears the bark of the cedars (TreeLibrary).

    python make_bough.py -- <out dir>

X runs along the bough and is 0 at the bark of the trunk; the first metre sits inside it. Where
the feet are (X from 1.8 to 3.5) the axis is level and the radius is GRIP, so the hooks close on
it. The same bough also comes out snapped, for the fight: `tree_cedar_bough_stub` stays on the
trunk and `tree_cedar_bough_snapped` falls. Both keep the origin of the whole one and their
splinters fit into each other at BREAK. Vertex colour as in make_tree.py: R sway, G occlusion, B height for the moss, A plates.
"""

import math
import random
import sys

import bpy
from mathutils import Vector

GRIP = 0.42
LENGTH = 6.4
# Where it snaps under him: between the trunk and his feet.
BREAK = 1.28
# Segments around the snapped pieces for each level of detail, and pale fibres in the break.
SNAPPED = [(48, 34, 70), (24, 16, 28), (10, 8, 6)]
# Segments around, rings along, side stubs drawn, for each level of detail.
LEVELS = [(28, 44, 5), (14, 20, 5), (8, 9, 2)]
# Where the side stubs leave: X, angle around the axis (0 = up), length, radius.
STUBS = [(1.1, 205, 0.55, 0.13), (3.95, 60, 0.9, 0.12), (4.5, 235, 0.7, 0.1), (5.1, 320, 1.1, 0.11), (1.45, 110, 0.35, 0.09)]


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def radius(x):
    root = 0.42 * (1.0 - smooth(-0.6, 1.8, x))
    return (GRIP + root) * (1.0 - 0.38 * smooth(3.5, LENGTH, x))


def axis(x):
    rise = 0.55 * smooth(3.5, LENGTH + 1.0, x)
    drop = -0.25 * (1.0 - smooth(-1.0, 1.8, x))
    return Vector((x, 0.18 * math.sin((x - 2.6) * 0.9) * smooth(0.0, 1.2, abs(x - 2.6)), rise + drop))


def ring_uv(turn, share):
    """A point of the sawn face in the left half of tree_cedar_cut.png; the right half is fungus."""
    return (0.25 + 0.2 * share * math.cos(turn), 0.5 + 0.42 * share * math.sin(turn))


class Part:
    def __init__(self):
        self.verts, self.faces, self.uvs, self.cols = [], [], [], []

    def tube(self, centre, rad, xs, around, seed, shade=lambda t: 1.0, jag=0.0):
        rnd = random.Random(seed)
        phase = [rnd.uniform(0, math.tau) for _ in range(4)]
        teeth = [rnd.uniform(0.15, 1.0) for _ in range(around)]
        base = len(self.verts)
        for i, x in enumerate(xs):
            here = centre(x)
            ahead = (centre(x + 0.02) - centre(x - 0.02)).normalized()
            side = ahead.cross(Vector((0, 0, 1))).normalized()
            up = side.cross(ahead)
            for k in range(around + 1):
                a = math.tau * (k % around) / around
                bump = 0.05 * math.sin(3 * a + phase[0] + x * 0.5) + 0.03 * math.sin(7 * a + phase[1] - x * 0.8)
                bump += 0.03 * math.sin(x * 4.1 + phase[2] + a)
                r = rad(x) * (1 + bump)
                p = here + (up * math.cos(a) + side * math.sin(a)) * r
                if jag and i == len(xs) - 1:
                    p += ahead * jag * teeth[k % around]
                self.verts.append(p)
                self.uvs.append((k / around, x * 0.45))
                low = 0.75 + 0.25 * math.cos(a)
                self.cols.append((0.0, (0.55 + 0.45 * low) * shade(x), 0.75, 1.0))
        for i in range(len(xs) - 1):
            for k in range(around):
                q = base + i * (around + 1) + k
                self.faces.append((q, q + around + 1, q + around + 2, q + 1))

    def torn_end(self, centre, rad, x, around, jag, seed):
        """The pale wood inside a break: a hollow cone behind the splinters."""
        rnd = random.Random(seed)
        ahead = (centre(x) - centre(x - 0.02)).normalized()
        side = ahead.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(ahead)
        base = len(self.verts)
        self.verts.append(centre(x) + ahead * jag * 0.3)
        self.uvs.append(ring_uv(0.0, 0.0))
        self.cols.append((0.0, 0.7, 0.75, 1.0))
        for ring, (share, out) in enumerate([(0.55, 0.55), (0.93, 0.0)]):
            for k in range(around):
                a = math.tau * k / around
                push = jag * out * rnd.uniform(0.1, 1.6)
                self.verts.append(centre(x) + ahead * push + (up * math.cos(a) + side * math.sin(a)) * rad(x) * share)
                self.uvs.append(ring_uv(a, share))
                self.cols.append((0.0, 0.9 - 0.3 * ring, 0.75, 1.0))
        for k in range(around):
            n = (k + 1) % around
            self.faces.append((base, base + 1 + n, base + 1 + k))
            self.faces.append((base + 1 + k, base + 1 + n, base + 1 + around + n))
            self.faces.append((base + 1 + k, base + 1 + around + n, base + 1 + around + k))


def tear(turn):
    """How far from BREAK the wood lets go at `turn` (0 to 1 around, 0 = up): long tongues on the
    upper side, which was pulled apart, short bites on the lower one, which was crushed."""
    a = math.tau * turn
    pulled = 0.5 + 0.5 * math.cos(a)
    wave = 0.55 * math.sin(5 * a + 0.7) + 0.45 * math.sin(11 * a + 2.1) + 0.5 * math.sin(19 * a + 4.0)
    return (0.07 + 0.34 * pulled) * wave + 0.10 * pulled


def spread(a, b, count):
    return [a + (b - a) * i / (count - 1) for i in range(count)]


def side_stub(bark, cut, n, stub, level):
    x, angle, length, thick = stub
    start, a = axis(x), math.radians(angle)
    out = Vector((0.55, -math.sin(a), math.cos(a))).normalized()
    reach = radius(x) * 0.7

    def stem(t, start=start, out=out, reach=reach):
        return start + out * (reach + t) + Vector((0.12 * t * t, 0, 0.1 * t * t))

    def thin(t, thick=thick, length=length):
        return thick * (1.5 - 0.5 * smooth(0.0, 0.3, t)) * (1 - 0.35 * t / length)

    ring = max(LEVELS[level][0] // 2, 5)
    bark.tube(stem, thin, spread(0.0, length, max(LEVELS[level][1] // 6, 3)), ring, 11 + n, lambda t: 0.6 + 0.4 * smooth(0.0, 0.3, t), 0.14)
    cut.torn_end(stem, thin, length, ring, 0.12, 21 + n)


def build(level):
    around, rings, stubs = LEVELS[level]
    bark, cut = Part(), Part()
    bark.tube(axis, radius, spread(-1.0, LENGTH, rings), around, 3, lambda x: 0.55 + 0.45 * smooth(-0.1, 0.7, x), 0.55)
    cut.torn_end(axis, radius, LENGTH, around, 0.5, 5)
    for n, stub in enumerate(STUBS[:stubs]):
        side_stub(bark, cut, n, stub, level)
    return bark, cut


def ring_point(x, a, share):
    ahead = (axis(x + 0.02) - axis(x - 0.02)).normalized()
    side = ahead.cross(Vector((0, 0, 1))).normalized()
    return axis(x) + (side.cross(ahead) * math.cos(a) + side * math.sin(a)) * radius(x) * share


def snapped_tube(part, xs, around, falls):
    """The bark up to the tear (the stub) or from it (the piece that falls)."""
    rnd = random.Random(3)
    phase = [rnd.uniform(0, math.tau) for _ in range(4)]
    base = len(part.verts)
    for x0 in xs:
        near = 1.0 - smooth(0.0, 0.55, abs(x0 - BREAK))
        for k in range(around + 1):
            turn = (k % around) / around
            a = math.tau * turn
            x = x0 + tear(turn) * near
            bump = 0.05 * math.sin(3 * a + phase[0] + x * 0.5) + 0.03 * math.sin(7 * a + phase[1] - x * 0.8)
            bump += 0.03 * math.sin(x * 4.1 + phase[2] + a)
            part.verts.append(ring_point(x, a, 1 + bump))
            part.uvs.append((k / around, x * 0.45))
            shade = 0.55 + 0.45 * smooth(-0.1, 0.7, x) if not falls else 1.0
            part.cols.append((0.0, (0.55 + 0.45 * (0.75 + 0.25 * math.cos(a))) * shade, 0.75, 1.0))
    for i in range(len(xs) - 1):
        for k in range(around):
            q = base + i * (around + 1) + k
            part.faces.append((q, q + around + 1, q + around + 2, q + 1))


def torn_wood(part, around, fibres, falls):
    """The pale wood of the break: rings that go from the bark into the heart, and fibres that
    stand out of them. The heart of one piece is the hollow of the other."""
    rnd = random.Random(9)
    out = -1.0 if falls else 1.0
    base = len(part.verts)
    rings = [1.0, 0.8, 0.56, 0.3]
    for n, share in enumerate(rings):
        for k in range(around):
            turn = k / around
            a = math.tau * turn
            grain = random.Random(k * 7 + n * 131).uniform(-1.0, 1.0)
            x = BREAK + tear(turn) * (1.0 if n == 0 else 0.55 - 0.15 * n) + (0.0 if n == 0 else 0.11 * grain)
            part.verts.append(ring_point(x, a, share))
            part.uvs.append(ring_uv(a, share))
            part.cols.append((0.0, 0.62 + 0.3 * abs(grain), 0.75, 1.0))
    heart = len(part.verts)
    part.verts.append(axis(BREAK + 0.05))
    part.uvs.append(ring_uv(0.0, 0.0))
    part.cols.append((0.0, 0.6, 0.75, 1.0))
    faces = []
    for n in range(len(rings) - 1):
        for k in range(around):
            m = (k + 1) % around
            a, b = base + n * around, base + (n + 1) * around
            faces.append((a + k, b + k, b + m, a + m))
    last = base + (len(rings) - 1) * around
    faces += [(last + k, heart, last + (k + 1) % around) for k in range(around)]
    part.faces += [tuple(reversed(f)) for f in faces] if falls else faces
    for _ in range(fibres):
        a = rnd.gauss(0.0, 1.1)
        share = math.sqrt(rnd.uniform(0.03, 0.86))
        pulled = 0.5 + 0.5 * math.cos(a)
        long = rnd.uniform(0.12, 0.30) + 0.34 * pulled * rnd.random() ** 2
        wide = rnd.uniform(0.014, 0.042)
        foot = BREAK + tear((a / math.tau) % 1.0) * 0.4 - out * 0.10
        tip = ring_point(foot + out * long, a + rnd.uniform(-0.12, 0.12), share * rnd.uniform(0.82, 1.08))
        start = len(part.verts)
        for corner in range(3):
            c = math.tau * corner / 3 + a
            shift = Vector((0, math.cos(c) * wide * 1.7, math.sin(c) * wide))
            part.verts.append(ring_point(foot, a, share) + shift)
            part.uvs.append(ring_uv(a + 0.1 * corner, 0.35))
            part.cols.append((0.0, 0.7, 0.75, 1.0))
        part.verts.append(tip)
        part.uvs.append(ring_uv(a, 0.8))
        part.cols.append((0.0, 1.0, 0.75, 1.0))
        for corner in range(3):
            tri = (start + corner, start + (corner + 1) % 3, start + 3)
            part.faces.append(tuple(reversed(tri)) if falls else tri)


def build_snapped(level, falls):
    around, rings, fibres = SNAPPED[level]
    bark, cut = Part(), Part()
    if falls:
        xs = [BREAK + (LENGTH - BREAK) * (i / (rings - 1)) ** 1.35 for i in range(rings)]
    else:
        xs = [BREAK - (BREAK + 1.0) * (i / (rings - 1)) ** 1.35 for i in reversed(range(rings))]
    snapped_tube(bark, xs, around, falls)
    if falls:
        cut.torn_end(axis, radius, LENGTH, LEVELS[level][0], 0.5, 5)
    torn_wood(cut, around, fibres, falls)
    for n, stub in enumerate(STUBS[: LEVELS[level][2]]):
        if (stub[0] > BREAK) == falls:
            side_stub(bark, cut, n, stub, level)
    return bark, cut


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    shapes = {
        "": build,
        "_stub": lambda level: build_snapped(level, False),
        "_snapped": lambda level: build_snapped(level, True),
    }
    for level, shape in [(level, shape) for shape in shapes for level in range(len(LEVELS))]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = shapes[shape](level)
        mesh = bpy.data.meshes.new("bough")
        verts, faces, owner = [], [], []
        for index, part in enumerate(parts):
            base = len(verts)
            verts += part.verts
            faces += [tuple(base + v for v in f) for f in part.faces]
            owner += [index] * len(part.faces)
        mesh.from_pydata(verts, [], faces)
        uvs = sum((p.uvs for p in parts), [])
        cols = sum((p.cols for p in parts), [])
        layer = mesh.uv_layers.new(name="UVMap")
        paint = mesh.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for loop in mesh.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
            paint.data[loop.index].color = cols[loop.vertex_index]
        for name in ("bark", "cut"):
            mesh.materials.append(bpy.data.materials.new(name))
        for polygon, index in zip(mesh.polygons, owner):
            polygon.material_index = index
            polygon.use_smooth = index == 0
        name = "tree_cedar_bough%s_LOD%d" % (shape, level)
        thing = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(thing)
        # `color` above and ACTIVE here give the raw values that the bark shader reads.
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (out, name), export_vertex_color="ACTIVE", export_yup=True)
        print(name, sum(len(p.vertices) - 2 for p in mesh.polygons))


main()
