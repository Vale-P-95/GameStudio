"""Builds the models of the collectibles (D-057): small objects, inscriptions and
the sketching seat, vertex colours only, origin on the ground. Small things rest
on a flat stone or a stump so they read without markers. No credits.

    python tools/blender/collectibles.py [out_dir]     (needs bpy)
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gather_plants import Model, Vector, around  # noqa: E402  (imports bpy first)

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("assets/art/3d/props/collectibles")


def stone(m, radius=0.24, height=0.16, colour="87877E"):
    """A flat weathered stone with moss on one side; returns its top."""
    m.blob((0, 0, height * 0.45), (radius, radius * 0.82, height * 0.55), colour, 0.07, 3)
    for i in range(18):
        a = random.uniform(1.6, 3.8)
        at = (math.cos(a) * radius * 0.8, math.sin(a) * radius * 0.68, height * random.uniform(0.3, 0.8))
        m.blob(at, (0.035, 0.035, 0.018), "5F7A34" if i % 3 else "83963F", 0.3, 1)
    for i in range(14):
        foot = around(i, 14, radius * 1.15)
        m.leaf(foot, foot * 1.25 + Vector((0, 0, random.uniform(0.07, 0.14))), 0.02, "6A8A45", 0.03, 3)
    return height * 0.98


def ring(m, centre, radius, thick, colour, axis="z", sides=20, sweep=math.tau):
    cx, cy, cz = centre
    points = []
    for i in range(sides + 1):
        a = sweep * i / sides
        u, v = math.cos(a) * radius, math.sin(a) * radius
        points.append({"z": (cx + u, cy + v, cz), "y": (cx + u, cy, cz + v), "x": (cx, cy + u, cz + v)}[axis])
    m.tube(points, [thick] * len(points), colour, 6)


def slab(m, x0, y0, z, width, depth, colour, turn=0.0, curl=0.0, steps=6):
    """A sheet or board lying at height z; curl lifts its two ends."""
    c, s = math.cos(turn), math.sin(turn)

    def at(u, v, lift):
        return (x0 + u * c - v * s, y0 + u * s + v * c, z + lift)

    for i in range(steps):
        u0, u1 = width * (i / steps - 0.5), width * ((i + 1) / steps - 0.5)
        h0 = curl * (2 * i / steps - 1) ** 2
        h1 = curl * (2 * (i + 1) / steps - 1) ** 2
        verts = [at(u0, -depth / 2, h0), at(u1, -depth / 2, h1), at(u1, depth / 2, h1), at(u0, depth / 2, h0)]
        verts += [(p[0], p[1], p[2] + 0.006) for p in verts]
        faces = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]]
        m.add(verts, faces, colour, 0.04)


def writing(m, z, width, lines, colour="3B2A1C", x0=0.0, y0=0.0, turn=0.0):
    """Rows of short strokes that read as handwriting."""
    c, s = math.cos(turn), math.sin(turn)
    for row in range(lines):
        v = 0.022 * (lines / 2 - row)
        u = -width / 2
        while u < width / 2:
            step = random.uniform(0.012, 0.028)
            a = (x0 + u * c - v * s, y0 + u * s + v * c, z)
            b = (x0 + (u + step) * c - v * s, y0 + (u + step) * s + v * c, z)
            m.tube([a, b], [0.0028, 0.0022], colour, 3)
            u += step + random.uniform(0.006, 0.012)


def whistle(m):
    top = stone(m) + 0.022
    m.tube([(-0.11, -0.02, top), (0.0, 0.0, top), (0.11, 0.02, top)], [0.019, 0.02, 0.019], "7FA04A", 10, "D9C98A")
    for x in (-0.055, 0.06):
        ring(m, (x, x * 0.18, top), 0.021, 0.004, "5C7A33", "x")
    for x in (-0.02, 0.012, 0.042):
        m.blob((x, x * 0.18, top + 0.019), (0.006, 0.006, 0.003), "2A1E10", 0.1, 1)
    ring(m, (-0.115, -0.022, top), 0.028, 0.0045, "A0522D", "z", 14)


def token(m):
    top = stone(m) + 0.012
    m.tube([(0, 0, top - 0.008), (0, 0, top + 0.006)], [0.07, 0.07], "8D9299", 20, "A9AEB4")
    ring(m, (0, 0, top + 0.008), 0.066, 0.005, "6F747B")
    coil = []
    for i in range(40):
        a, r = i * 0.36, 0.008 + 0.0012 * i
        coil.append((math.cos(a) * r, math.sin(a) * r, top + 0.011))
    m.tube(coil, [0.003 + 0.00012 * i for i in range(40)], "4F555C", 6)
    m.blob(coil[-1], (0.011, 0.008, 0.006), "4F555C", 0.05, 2)
    ring(m, (0, 0.082, top), 0.012, 0.0035, "6F747B")


def ticket(m):
    top = stone(m) + 0.004
    slab(m, 0, 0, top, 0.17, 0.085, "D9C28E", 0.25, 0.012)
    writing(m, top + 0.009, 0.11, 3, "7A2E1F", turn=0.25)
    ring(m, (0.045, -0.004, top + 0.01), 0.022, 0.003, "8E2F24")
    m.blob((-0.11, 0.06, top), (0.022, 0.022, 0.012), "8A8A82", 0.15, 2)


def letter(m):
    top = stone(m) + 0.006
    slab(m, 0, 0, top, 0.18, 0.12, "E7DCBC", -0.2, 0.006)
    writing(m, top + 0.009, 0.12, 4, turn=-0.2)
    for turn in (-0.2, -0.2 + math.pi / 2):
        c, s = math.cos(turn), math.sin(turn)
        half = 0.095 if turn < 0.5 else 0.065
        m.tube([(-c * half, -s * half, top + 0.013), (0, 0, top + 0.015), (c * half, s * half, top + 0.013)],
               [0.006] * 3, "B33A34", 5)
    for side in (-1, 1):
        ring(m, (side * 0.022, side * 0.004, top + 0.024), 0.02, 0.005, "C4453C")


def press(m):
    top = stone(m, 0.28, 0.18)
    m.tube([(0, 0, top), (0, 0, top + 0.09)], [0.11, 0.105], "8A5E36", 16, "B98A52")
    for z in (0.015, 0.075):
        ring(m, (0, 0, top + z), 0.112, 0.008, "4A3626")
    m.tube([(0, 0, top + 0.09), (0, 0, top + 0.115)], [0.085, 0.085], "C49A62", 16, "D4AE74")
    writing(m, top + 0.118, 0.11, 3, "5A3A20")
    m.tube([(-0.03, 0, top + 0.115), (-0.03, 0, top + 0.15), (0.03, 0, top + 0.15), (0.03, 0, top + 0.115)],
           [0.011] * 4, "6B4426", 6)


def float_(m):
    top = stone(m) + 0.05
    m.tube([(-0.11, 0, top), (-0.06, 0, top), (0, 0, top), (0.06, 0, top), (0.11, 0, top)],
           [0.022, 0.048, 0.056, 0.048, 0.022], "B98A55", 14, "8A5E36")
    for i in range(7):
        x = -0.06 + 0.019 * i
        m.tube([(x, -0.018, top + 0.052), (x + 0.004, 0.018, top + 0.052)], [0.0035] * 2, "3B2A1C", 4)
    m.tube([(0.11, 0, top), (0.17, 0.05, top - 0.03), (0.2, 0.13, top - 0.045)], [0.007] * 3, "A89468", 5)


def ferrule(m):
    top = stone(m) + 0.03
    m.tube([(-0.11, 0, top), (-0.04, 0, top), (0.05, 0, top), (0.13, 0, top)],
           [0.034, 0.032, 0.024, 0.003], "5B5E62", 12, "33353A")
    for x in (-0.095, -0.06):
        ring(m, (x, 0, top), 0.036, 0.006, "8A5A3A", "x")
    m.tube([(-0.17, 0, top), (-0.11, 0, top)], [0.024, 0.027], "BFA98A", 9, "E9D6AE")


def chalk(m):
    top = stone(m, 0.3, 0.14, "4E4A45") + 0.02
    m.tube([(-0.05, -0.06, top), (0.03, -0.03, top)], [0.017, 0.015], "F1EDE2", 8, "FBF8F0")
    for k in range(3):
        x = -0.1 + 0.075 * k
        for i in range(k + 1):
            m.tube([(x + 0.014 * i, 0.03, top - 0.012), (x + 0.014 * i + 0.006, 0.11, top - 0.014)],
                   [0.004] * 2, "E8E4D8", 4)


def bell(m):
    top = stone(m)
    m.tube([(0, 0, top), (0, 0, top + 0.05), (0, 0, top + 0.12), (0, 0, top + 0.15)],
           [0.082, 0.07, 0.056, 0.03], "9C7A36", 8, "6E5424")
    ring(m, (0, 0, top + 0.012), 0.084, 0.008, "7A5E28", sides=8)
    ring(m, (0, 0, top + 0.165), 0.024, 0.007, "6E5424", "y")
    m.tube([(-0.2, -0.05, 0.03), (-0.14, -0.02, top + 0.02), (-0.02, 0, top + 0.185),
            (0.13, 0.03, top + 0.02), (0.22, 0.08, 0.02)], [0.012] * 5, "6B3F22", 5)


def claw(m):
    top = stone(m) + 0.035
    m.tube([(-0.1, -0.03, top), (-0.02, 0, top + 0.02), (0.06, 0.005, top + 0.015), (0.11, -0.03, top - 0.02)],
           [0.04, 0.033, 0.02, 0.002], "C39A64", 9, "8A5E36")
    for k in range(4):
        ring(m, (-0.085 + 0.012 * k, -0.025 + 0.005 * k, top + 0.004 * k), 0.043, 0.004, "55585E", "x")
    m.tube([(-0.11, -0.04, top), (-0.19, -0.01, top - 0.02), (-0.2, 0.09, top - 0.03)], [0.005] * 3, "55585E", 5)


def post(m):
    """A carved wooden post with a plaque, for notices and old warnings."""
    m.tube([(0, 0, 0), (0.01, 0, 0.6), (0, 0, 1.15)], [0.09, 0.08, 0.075], "6B5036", 10, "A67F52")
    m.tube([(0, 0, 1.15), (0, 0, 1.24)], [0.095, 0.02], "4A3626", 10)
    for k in range(7):
        a = math.tau * k / 7
        m.tube([(math.cos(a) * 0.088, math.sin(a) * 0.088, 0.02), (math.cos(a) * 0.076, math.sin(a) * 0.076, 1.12)],
               [0.009, 0.007], "49341F", 4)
    m.blob((0, -0.085, 0.86), (0.17, 0.035, 0.2), "B08C5C", 0.03, 3)
    for row in range(6):
        x = -0.11
        while x < 0.11:
            step = random.uniform(0.018, 0.04)
            m.tube([(x, -0.122, 0.96 - 0.038 * row), (x + step, -0.122, 0.96 - 0.038 * row)], [0.005] * 2, "33220F", 4)
            x += step + 0.016
    for i in range(16):
        foot = around(i, 16, 0.2)
        m.leaf(foot, foot * 1.3 + Vector((0, 0, random.uniform(0.12, 0.26))), 0.03, "6A8A45", 0.05, 3)


def slab_stone(m):
    """A standing inscribed stone, leaning a little."""
    m.blob((0, 0.02, 0.36), (0.27, 0.085, 0.44), "8F8F86", 0.045, 3)
    m.blob((0.02, 0.01, 0.05), (0.36, 0.2, 0.11), "73736A", 0.1, 3)
    for row in range(7):
        x = -0.17
        while x < 0.15:
            step = random.uniform(0.022, 0.05)
            z = 0.6 - 0.058 * row
            m.tube([(x, -0.072, z), (x + step, -0.072, z + random.uniform(-0.006, 0.006))], [0.007] * 2, "34342E", 4)
            x += step + 0.02
    for i in range(30):
        at = (random.uniform(-0.3, 0.3), random.uniform(-0.12, 0.08), random.uniform(0.04, 0.2))
        m.blob(at, (0.04, 0.035, 0.02), "5F7A34" if i % 3 else "83963F", 0.3, 1)


def charcoal(m):
    """A sitting stone with a drawing board, paper and charcoal: a place to sketch."""
    top = stone(m, 0.32, 0.26, "9A958A") + 0.006
    slab(m, 0, 0, top, 0.3, 0.21, "7A5230", 0.3, 0.0, 1)
    slab(m, 0.005, 0, top + 0.008, 0.25, 0.17, "F0E8D2", 0.3, 0.004)
    m.tube([(-0.09, -0.02, top + 0.022), (-0.02, 0.03, top + 0.022), (0.04, 0.0, top + 0.022), (0.1, 0.05, top + 0.022)],
           [0.003] * 4, "2B2620", 4)
    m.tube([(0.02, -0.07, top + 0.028), (0.11, -0.03, top + 0.028)], [0.009, 0.008], "1F1C19", 7)


def recipe(m):
    top = stone(m) + 0.008
    slab(m, 0, 0, top, 0.19, 0.14, "D8C497", 0.15, 0.022, 8)
    for side in (-1, 1):
        m.tube([(side * 0.095, -0.058, top + 0.03), (side * 0.095, 0.085, top + 0.03)], [0.013] * 2, "B99C68", 9)
    writing(m, top + 0.01, 0.1, 4, turn=0.15)
    for k in range(3):
        root = Vector((-0.14, -0.08 + 0.025 * k, top))
        m.leaf(root, root + Vector((0.1, -0.05, 0.02)), 0.035, "5E8C4A", 0.02, 4)


def page(m):
    top = stone(m) + 0.006
    slab(m, 0, 0, top, 0.16, 0.2, "E9DFC2", 1.9, 0.016, 8)
    writing(m, top + 0.01, 0.11, 6, turn=0.33)
    for i in range(9):
        m.tube([(-0.075 + i * 0.004, -0.09 + i * 0.022, top + 0.02), (-0.09 + (i % 2) * 0.014, -0.08 + i * 0.022, top + 0.02)],
               [0.004, 0.001], "CDBE96", 3)
    m.blob((0.1, 0.07, top + 0.004), (0.028, 0.028, 0.012), "17131F", 0.2, 2)


BUILDERS = {
    "whistle": whistle, "token": token, "ticket": ticket, "letter": letter, "press": press,
    "float": float_, "ferrule": ferrule, "chalk": chalk, "bell": bell, "claw": claw,
    "post": post, "slab": slab_stone, "charcoal": charcoal, "recipe": recipe, "page": page,
}

if __name__ == "__main__":
    for index, (name, build) in enumerate(BUILDERS.items()):
        random.seed(91 + index)
        model = Model()
        build(model)
        model.export("coll_" + name, OUT)
