"""The dead bough of the Watch Ridge on which the sasabonsam sits: a thick broken branch with
stubs of side branches and a splintered end. It wears the bark of the cedars (TreeLibrary).

    python make_bough.py -- <out dir>

X runs along the bough and is 0 at the bark of the trunk; the first metre sits inside it. Where
the feet are (X from 1.8 to 3.5) the axis is level and the radius is GRIP, so the hooks close on
it. Vertex colour as in make_tree.py: R sway, G occlusion, B height for the moss, A plates.
"""

import math
import random
import sys

import bpy
from mathutils import Vector

GRIP = 0.42
LENGTH = 6.4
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
        self.uvs.append((0.5, 0.5))
        self.cols.append((0.0, 0.7, 0.75, 1.0))
        for ring, (share, out) in enumerate([(0.55, 0.55), (0.93, 0.0)]):
            for k in range(around):
                a = math.tau * k / around
                push = jag * out * rnd.uniform(0.1, 1.6)
                self.verts.append(centre(x) + ahead * push + (up * math.cos(a) + side * math.sin(a)) * rad(x) * share)
                self.uvs.append((0.5 + 0.45 * share * math.cos(a), 0.5 + 0.45 * share * math.sin(a)))
                self.cols.append((0.0, 0.9 - 0.3 * ring, 0.75, 1.0))
        for k in range(around):
            n = (k + 1) % around
            self.faces.append((base, base + 1 + n, base + 1 + k))
            self.faces.append((base + 1 + k, base + 1 + n, base + 1 + around + n))
            self.faces.append((base + 1 + k, base + 1 + around + n, base + 1 + around + k))


def spread(a, b, count):
    return [a + (b - a) * i / (count - 1) for i in range(count)]


def build(level):
    around, rings, stubs = LEVELS[level]
    bark, cut = Part(), Part()
    bark.tube(axis, radius, spread(-1.0, LENGTH, rings), around, 3, lambda x: 0.55 + 0.45 * smooth(-0.1, 0.7, x), 0.55)
    cut.torn_end(axis, radius, LENGTH, around, 0.5, 5)
    for n, (x, angle, length, thick) in enumerate(STUBS[:stubs]):
        start, a = axis(x), math.radians(angle)
        out = Vector((0.55, -math.sin(a), math.cos(a))).normalized()
        reach = radius(x) * 0.7

        def stem(t, start=start, out=out, reach=reach):
            return start + out * (reach + t) + Vector((0.12 * t * t, 0, 0.1 * t * t))

        def thin(t, thick=thick, length=length):
            return thick * (1.5 - 0.5 * smooth(0.0, 0.3, t)) * (1 - 0.35 * t / length)

        ring = max(around // 2, 5)
        bark.tube(stem, thin, spread(0.0, length, max(rings // 6, 3)), ring, 11 + n, lambda t: 0.6 + 0.4 * smooth(0.0, 0.3, t), 0.14)
        cut.torn_end(stem, thin, length, ring, 0.12, 21 + n)
    return bark, cut


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    for level in range(len(LEVELS)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        parts = build(level)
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
        name = "tree_cedar_bough_LOD%d" % level
        thing = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(thing)
        # `color` above and ACTIVE here give the raw values that the bark shader reads.
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (out, name), export_vertex_color="ACTIVE", export_yup=True)
        print(name, sum(len(p.vertices) - 2 for p in mesh.polygons))


main()
