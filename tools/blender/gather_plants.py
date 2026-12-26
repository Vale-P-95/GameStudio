"""Builds the models of the gathering points (D-057): one glb per item, origin on
the ground, vertex colours only, each with its own silhouette so they read from
far away. No credits.

    python tools/blender/gather_plants.py [out_dir]     (needs bpy)
"""

import math
import random
import sys
from pathlib import Path

import bpy  # must come first: it provides bmesh and mathutils
import bmesh
from mathutils import Matrix, Vector

OUT = Path("assets/art/3d/props/gather")


def rgb(code):
    """sRGB hex to the linear colour stored in the vertex attribute."""
    srgb = [int(code[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in srgb] + [1.0]


class Model:
    def __init__(self):
        self.verts, self.faces, self.colours = [], [], []

    def add(self, verts, faces, colour, shade=0.12):
        base = len(self.verts)
        k = 1.0 + random.uniform(-shade, shade)
        tint = [c * k for c in rgb(colour)[:3]] + [1.0]
        self.verts += [Vector(v) for v in verts]
        self.faces += [[base + i for i in f] for f in faces]
        self.colours += [tint] * len(verts)

    def tube(self, points, radii, colour, sides=6, cap_colour=None):
        rings, verts = len(points), []
        for i, p in enumerate(points):
            p = Vector(p)
            ahead = Vector(points[min(i + 1, rings - 1)]) - Vector(points[max(i - 1, 0)])
            side = ahead.orthogonal().normalized()
            other = ahead.normalized().cross(side)
            for s in range(sides):
                a = math.tau * s / sides
                verts.append(p + (side * math.cos(a) + other * math.sin(a)) * radii[i])
        faces = [
            [r * sides + s, r * sides + (s + 1) % sides, (r + 1) * sides + (s + 1) % sides, (r + 1) * sides + s]
            for r in range(rings - 1)
            for s in range(sides)
        ]
        self.add(verts, faces, colour)
        ends = [list(reversed(range(sides))), list(range(sides))]
        for ring, face in zip((0, rings - 1), ends):
            self.add(verts[ring * sides : (ring + 1) * sides], [face], cap_colour or colour, 0.05)

    def blob(self, centre, size, colour, rough=0.12, detail=2):
        mesh = bmesh.new()
        bmesh.ops.create_icosphere(mesh, subdivisions=detail, radius=1.0)
        mesh.verts.ensure_lookup_table()
        turn = Matrix.Rotation(random.uniform(0, math.tau), 3, "Z")
        verts = []
        for v in mesh.verts:
            co = v.co * (1.0 + random.uniform(-rough, rough))
            co = turn @ Vector((co.x * size[0], co.y * size[1], co.z * size[2]))
            verts.append(co + Vector(centre))
        faces = [[v.index for v in f.verts] for f in mesh.faces]
        mesh.free()
        self.add(verts, faces, colour)

    def leaf(self, root, tip, width, colour, droop=0.0, steps=5):
        root, tip = Vector(root), Vector(tip)
        along = tip - root
        side = along.cross(Vector((0, 0, 1)))
        side = (side if side.length > 1e-4 else Vector((1, 0, 0))).normalized()
        verts = []
        for i in range(steps + 1):
            t = i / steps
            mid = root + along * t + Vector((0, 0, -droop * t * t + 0.0))
            half = side * (width * math.sin(math.pi * min(0.95, 0.1 + 0.9 * t)) * 0.5)
            crease = Vector((0, 0, width * 0.12))
            verts += [mid - half + crease, mid, mid + half + crease]
        faces = []
        for i in range(steps):
            a = i * 3
            for j in (0, 1):
                face = [a + j, a + j + 1, a + j + 4, a + j + 3]
                faces += [face, list(reversed(face))]
        # Back faces need their own vertices, or the glTF normals cancel out.
        back = len(verts)
        verts = verts + [v - Vector((0, 0, 0.002)) for v in verts]
        faces = [f if n % 2 == 0 else [i + back for i in f] for n, f in enumerate(faces)]
        self.add(verts, faces, colour)

    def export(self, name, out=None):
        out = out or OUT
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        attr = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(self.colours):
            attr.data[i].color = c
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        nodes = material.node_tree.nodes
        bsdf = nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.85
        colour = nodes.new("ShaderNodeVertexColor")
        colour.layer_name = "Color"
        material.node_tree.links.new(colour.outputs["Color"], bsdf.inputs["Base Color"])
        mesh.materials.append(material)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        out.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB", export_yup=True)
        print(name, len(self.faces), "faces")


def around(i, n, radius, jitter=0.3):
    a = math.tau * i / n + random.uniform(-jitter, jitter)
    r = radius * random.uniform(0.5, 1.0)
    return Vector((math.cos(a) * r, math.sin(a) * r, 0.0))


def herbs(m):
    """Yarrow: feathery stems under flat white flower heads."""
    for i in range(9):
        foot = around(i, 9, 0.16)
        top = foot * 1.9 + Vector((0, 0, random.uniform(0.34, 0.52)))
        m.tube([foot, (foot + top) / 2 + Vector((0, 0, 0.03)), top], [0.009, 0.007, 0.005], "5E7F3E")
        for j in range(4):
            at = foot.lerp(top, 0.15 + 0.18 * j)
            out = around(j * 2 + i, 7, 0.12, 0.8)
            m.leaf(at, at + out + Vector((0, 0, 0.05)), 0.05, "6F9A4C", 0.04, 3)
        for k in range(9):
            off = around(k, 9, 0.055, 0.5) if k else Vector()
            m.blob(top + off + Vector((0, 0, 0.012)), (0.022, 0.022, 0.013), "F2EBD0", 0.2, 1)
            m.blob(top + off + Vector((0, 0, 0.024)), (0.007, 0.007, 0.006), "D9A441", 0.1, 1)
    for i in range(12):
        foot = around(i, 12, 0.1)
        m.leaf(foot, foot * 3.2 + Vector((0, 0, 0.13)), 0.07, "5E8C4A", 0.07)


def rush(m):
    """Soft rush: a dense fountain of dark round stems with brown seed tufts."""
    for i in range(64):
        foot = around(i, 64, 0.14, 1.0)
        height = random.uniform(0.55, 0.9)
        lean = foot.normalized() if foot.length > 0.01 else Vector((1, 0, 0))
        mid = foot + lean * 0.07 + Vector((0, 0, height * 0.6))
        top = foot + lean * random.uniform(0.1, 0.32) + Vector((0, 0, height))
        m.tube([foot, mid, top], [0.009, 0.007, 0.002], "3F6238" if i % 4 else "57783F", 4)
        if i % 3 == 0:
            m.blob(mid.lerp(top, 0.55), (0.024, 0.024, 0.038), "7A4A28", 0.35, 1)


def reed(m):
    """Common reed: tall canes, long blades and pale feathery plumes."""
    for i in range(11):
        foot = around(i, 11, 0.22, 0.6)
        height = random.uniform(1.2, 1.65)
        lean = Vector((random.uniform(-0.12, 0.2), random.uniform(-0.1, 0.1), 0))
        top = foot + lean + Vector((0, 0, height))
        m.tube([foot, foot.lerp(top, 0.5), top], [0.014, 0.011, 0.006], "BCA766", 5)
        for j in range(3):
            at = foot.lerp(top, 0.2 + 0.2 * j)
            out = around(i + j * 3, 8, 0.36, 0.9)
            m.leaf(at, at + out + Vector((0, 0, 0.24)), 0.05, "8FA055", 0.18)
        for k in range(14):
            at = top + Vector((0, 0, -0.012 * k))
            out = Vector((0.09 + random.uniform(-0.03, 0.05), random.uniform(-0.06, 0.06), 0.11 - 0.008 * k))
            m.leaf(at, at + out, 0.035, "D8C49A" if k % 3 else "B4946A", 0.07, 3)


def clay(m):
    """A cut bank of red clay with lumps dug out of it."""
    m.blob((0, 0.05, 0.02), (0.46, 0.34, 0.2), "A4573A", 0.1, 3)
    m.blob((-0.2, 0.12, 0.1), (0.24, 0.2, 0.17), "8E4630", 0.14, 3)
    m.blob((0.16, -0.02, 0.15), (0.17, 0.14, 0.09), "C57A52", 0.18, 2)
    for i in range(8):
        at = around(i, 8, 0.55, 0.3) + Vector((0, -0.16, 0.05))
        size = random.uniform(0.045, 0.085)
        m.blob(at, (size, size, size * 0.8), "BB6B45" if i % 2 else "D08A60", 0.28, 1)


def river_stone(m):
    """Smooth grey stones heaped by the water, one pale with a quartz band."""
    spots = [((0, 0, 0.09), 0.17), ((0.25, 0.05, 0.06), 0.12), ((-0.23, 0.1, 0.07), 0.13),
             ((0.08, -0.23, 0.05), 0.11), ((-0.14, -0.18, 0.04), 0.09), ((0.03, 0.02, 0.24), 0.11),
             ((-0.06, 0.25, 0.04), 0.09), ((0.27, -0.18, 0.03), 0.06), ((-0.34, -0.06, 0.03), 0.06)]
    for i, (at, size) in enumerate(spots):
        colour = ["8C908C", "6F767A", "A9A69C", "7E8580"][i % 4]
        m.blob(at, (size, size * 0.82, size * 0.56), colour, 0.05, 3)
    m.tube([(-0.08, 0.02, 0.28), (0.03, 0.01, 0.303), (0.13, 0.03, 0.28)], [0.008, 0.01, 0.008], "E8E4D8", 4)


def cord(m, x, radius, height, colour):
    ring = [(x, math.cos(a) * radius, height + math.sin(a) * radius) for a in
            [math.tau * i / 14 for i in range(15)]]
    m.tube(ring, [0.012] * 15, colour, 5)


def hemp(m):
    """Hemp left to dry by the nets: two tied sheaves of pale stalks lying crossed, a coil of combed fibre."""
    for sheaf, (yaw, lift) in enumerate(((0.15, 0.09), (0.95, 0.24))):
        along = Vector((math.cos(yaw), math.sin(yaw), 0.0))
        across = Vector((-along.y, along.x, 0.0))
        for i in range(34):
            a, r = random.uniform(0, math.tau), 0.085 * math.sqrt(random.random())
            y, z = math.cos(a) * r, math.sin(a) * r
            points = []
            for t in (-1.0, -0.32, 0.0, 0.34, 1.0):
                spread = 0.72 + 0.75 * abs(t) ** 1.5 + random.uniform(-0.06, 0.06)
                end = along * (t * random.uniform(0.46, 0.56)) + across * (y * spread)
                points.append(end + Vector((0, 0, max(0.012, lift + z * spread - 0.03 * t * t))))
            m.tube(points, [0.009, 0.010, 0.010, 0.009, 0.006], ("C9B27A", "B79C62", "D8C592", "9C8A50")[i % 4], 5, "E6D6A8")
            if i % 3 == 0:
                tip = points[-1]
                m.leaf(tip, tip + along * random.uniform(0.08, 0.14) + across * random.uniform(-0.09, 0.09), 0.03, "8E9A55", 0.05, 3)
        for t in (-0.17, 0.19):
            ring = [along * (t + 0.01 * k) + across * (math.cos(b) * 0.088) + Vector((0, 0, lift + math.sin(b) * 0.088))
                    for k in range(3) for b in [math.tau * j / 14 for j in range(14)]]
            m.tube(ring, [0.009] * len(ring), "7A5A34", 5)
    for turn in range(4):  # the combed fibre, coiled on the ground
        ring = [(-0.30 + math.cos(b) * (0.13 - 0.016 * turn), -0.36 + math.sin(b) * (0.13 - 0.016 * turn),
                 0.028 + 0.034 * turn + 0.004 * math.sin(b * 5 + turn)) for b in [math.tau * j / 22 for j in range(23)]]
        m.tube(ring, [0.026] * 23, ("E2D3A6", "D3C08C")[turn % 2], 7)


def ash_wood(m):
    """A tied bundle of straight pale ash poles."""
    spots = [(-0.1, 0.04), (0, 0.04), (0.1, 0.04), (-0.05, 0.12), (0.05, 0.12), (0, 0.2)]
    for i, (y, z) in enumerate(spots):
        x0 = random.uniform(-0.62, -0.54)
        m.tube([(x0, y, z), (0, y, z + 0.004), (x0 + 1.16, y, z)], [0.047, 0.044, 0.041], "BFA98A", 8, "E9D6AE")
        m.tube([(x0 + 0.3, y, z + 0.04), (x0 + 0.34, y + 0.02, z + 0.085)], [0.015, 0.006], "9C8568", 5)
    for x in (-0.3, 0.32):
        cord(m, x, 0.165, 0.11, "7A4A28")


def oak_wood(m):
    """Three cut oak logs, dark furrowed bark and pale ringed ends."""
    logs = [((-0.14, 0.13), 0.13), ((0.15, 0.12), 0.12), ((0.01, 0.34), 0.11)]
    for (y, z), r in logs:
        m.tube([(-0.36, y, z), (0, y, z), (0.36, y, z)], [r, r * 0.95, r], "5A4330", 12, "C99A62")
        for k in range(9):
            a = math.tau * k / 9 + 0.2
            off = Vector((0, math.cos(a) * r, math.sin(a) * r))
            m.tube([Vector((-0.34, y, z)) + off, Vector((0.02, y, z)) + off * 1.04, Vector((0.34, y, z)) + off],
                   [0.012, 0.016, 0.012], "3F2E20", 4)
        for end in (-0.362, 0.362):
            for ring in (0.65, 0.33):
                loop = [(end, y + math.cos(a) * r * ring, z + math.sin(a) * r * ring) for a in
                        [math.tau * i / 16 for i in range(17)]]
                m.tube(loop, [0.006] * 17, "8A5E36", 4)


def beeswax(m):
    """A sawn stump with slabs of golden honeycomb on it."""
    m.tube([(0, 0, 0), (0, 0, 0.14), (0, 0, 0.3)], [0.24, 0.19, 0.18], "6B5036", 12, "C4975F")
    for slab, (cx, cy, lift, tilt) in enumerate([(-0.05, 0.0, 0.31, 0.1), (0.06, 0.04, 0.37, -0.25)]):
        for i in range(-2, 3):
            for j in range(-2, 3):
                x, y = i * 0.052 + (j % 2) * 0.026, j * 0.045
                if x * x + y * y > 0.012:
                    continue
                z = lift + x * tilt
                m.tube([(cx + x, cy + y, z), (cx + x, cy + y, z + 0.05)], [0.029, 0.029],
                       "E0A52C", 6, "A86E14" if (i + j + slab) % 3 else "F2C95A")
    for k in range(3):
        m.blob((0.17 - 0.03 * k, -0.1 - 0.02 * k, 0.29 - 0.08 * k), (0.022, 0.022, 0.035), "F0B93A", 0.1, 2)


def heron_feather(m):
    """Three long slate feathers stuck upright in a tussock."""
    for i, (dx, dy, height) in enumerate([(-0.24, 0.02, 0.62), (0.02, 0.06, 0.78), (0.25, -0.03, 0.58)]):
        foot = Vector((dx * 0.25, dy, 0.02))
        tip = Vector((dx, dy * 1.5, height))
        m.tube([foot, foot.lerp(tip, 0.5), tip], [0.011, 0.007, 0.002], "F1EEE2", 5)
        for k in range(16):
            t = 0.22 + 0.048 * k
            at = foot.lerp(tip, t)
            width = 0.12 * math.sin(math.pi * min(0.93, (t - 0.15)))
            for side in (-1, 1):
                end = at + Vector((side * width, 0.004 * side, width * 0.85))
                m.leaf(at, end, 0.038, "3F4C63" if k > 11 else "9AA8BA" if i == 1 else "8494A8", 0.0, 2)
    for i in range(22):
        foot = around(i, 22, 0.09)
        m.leaf(foot, foot * 3.0 + Vector((0, 0, random.uniform(0.1, 0.2))), 0.03, "7E8F5A", 0.06, 3)


def offering(m):
    """A cucumber vine: broad leaves, yellow flowers and three ripe fruits."""
    for i, turn in enumerate([0.3, 2.3, 4.4]):
        axis = Vector((math.cos(turn), math.sin(turn), 0))
        start = axis * 0.2 + Vector((0, 0, 0.055))
        bend = axis.orthogonal() * 0.04
        points = [start, start + axis * 0.09 + bend, start + axis * 0.2 + bend, start + axis * 0.27]
        m.tube(points, [0.018, 0.05, 0.048, 0.02], "3C6B2C", 10, "8FAE52")
        m.blob(start + axis * 0.3, (0.028, 0.028, 0.012), "E8C23A", 0.35, 1)
    for i in range(11):
        foot = around(i, 11, 0.12, 0.6)
        out = foot.normalized() * random.uniform(0.1, 0.18)
        top = foot * 1.4 + Vector((0, 0, random.uniform(0.1, 0.24)))
        m.tube([foot, top], [0.008, 0.006], "5B7F36", 4)
        side = out.orthogonal().normalized() * 0.07
        for spread in (-1, 0, 1):
            m.leaf(top, top + out * 0.6 + side * spread, 0.13, "568C3A" if i % 2 else "497A32", 0.04, 4)


def honey(m):
    """A clay crock brimming with honey, a comb leaning on it and a wooden dipper."""
    m.tube([(0, 0, 0), (0, 0, 0.05), (0, 0, 0.17), (0, 0, 0.27), (0, 0, 0.31)],
           [0.11, 0.165, 0.175, 0.11, 0.13], "A4573A", 14, "E8A21C")
    m.tube([(0, 0, 0.255), (0, 0, 0.275)], [0.118, 0.118], "7A4A28", 14)
    m.blob((0, 0, 0.314), (0.1, 0.1, 0.022), "F0AE22", 0.04, 2)
    m.tube([(0.02, 0, 0.32), (0.13, -0.03, 0.45), (0.2, -0.05, 0.52)], [0.012, 0.012, 0.014], "C99A62", 6)
    for k in range(4):
        at = Vector((0.03, 0.0, 0.33)).lerp(Vector((0.08, -0.015, 0.39)), k / 3)
        m.blob(at, (0.032, 0.032, 0.008), "8A5E36", 0.05, 1)
    for i in range(-3, 4):
        for j in range(5):
            x, z = i * 0.048 + (j % 2) * 0.024, 0.035 + j * 0.043
            if x * x + (z - 0.08) ** 2 > 0.018:
                continue
            m.tube([(-0.25 + x, -0.1, z), (-0.25 + x, -0.05, z + 0.01)], [0.027, 0.027],
                   "E0A52C", 6, "A86E14" if (i + j) % 3 else "F2C95A")
    for k in range(3):
        m.blob((0.11 + 0.012 * k, -0.12, 0.25 - 0.08 * k), (0.018, 0.018, 0.034), "F0B93A", 0.1, 2)


def dried_food(m):
    """A small trestle with dark strips of meat and split fish hung on it to dry."""
    for x in (-0.36, 0.36):
        for y in (-0.13, 0.13):
            m.tube([(x, y, 0), (x, 0, 0.62)], [0.022, 0.018], "6B5036", 6)
    m.tube([(-0.43, 0, 0.61), (0.43, 0, 0.61)], [0.022, 0.022], "8A6A48", 8, "C99A62")
    for i, x in enumerate([-0.27, -0.17, -0.07]):
        low = 0.28 + 0.04 * (i % 2)
        m.tube([(x, 0, 0.62), (x + 0.012, 0.012, 0.47), (x - 0.008, -0.006, low)],
               [0.018, 0.034, 0.012], "7A3B2A" if i % 2 else "8E4A32", 5)
    for i, x in enumerate([0.07, 0.21]):
        top = 0.57 - 0.02 * i
        m.tube([(x, 0, 0.63), (x, 0, top)], [0.006, 0.006], "D8C49A", 4)
        m.blob((x, 0, top - 0.12), (0.055, 0.022, 0.125), "C08A4E", 0.06, 2)
        m.blob((x, -0.02, top - 0.12), (0.012, 0.008, 0.1), "8A5E36", 0.05, 1)
        for side in (-1, 1):
            tail = Vector((x, 0, top - 0.235))
            m.leaf(tail, tail + Vector((side * 0.055, 0, -0.07)), 0.05, "9C6B3C", 0.0, 3)
    m.blob((0.06, -0.2, 0.045), (0.14, 0.11, 0.05), "BCA766", 0.12, 2)
    for k in range(3):
        m.blob((-0.02 + 0.08 * k, -0.2, 0.095), (0.05, 0.035, 0.025), "7A3B2A", 0.25, 1)


def main():
    for index, build in enumerate(
        [herbs, rush, reed, clay, river_stone, ash_wood, oak_wood, beeswax, heron_feather, offering,
         honey, dried_food, hemp]
    ):
        random.seed(57 + index)
        model = Model()
        build(model)
        model.export("gather_" + build.__name__)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        OUT = Path(sys.argv[1])
    main()
