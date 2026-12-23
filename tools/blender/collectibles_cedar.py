"""Models of the Cedar Deep collectibles (D-057). Small things rest on a cedar
stump with bark ridges, rings and moss. Vertex colours only, no credits.

    python tools/blender/collectibles_cedar.py [out_dir]     (needs bpy)
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from collectibles import OUT, charcoal, ring, slab, writing  # noqa: E402
from gather_plants import Model, Vector, around  # noqa: E402


def moss(m, count, radius, low, high):
    for i in range(count):
        a = random.uniform(1.4, 4.4)
        at = (math.cos(a) * radius, math.sin(a) * radius, random.uniform(low, high))
        m.blob(at, (0.03, 0.03, 0.016), "5F7A34" if i % 3 else "83963F", 0.3, 1)


def stump(m, radius=0.2, height=0.18):
    """A sawn cedar stump with bark ridges, growth rings and roots; returns its top."""
    m.tube([(0, 0, 0), (0, 0, height * 0.4), (0, 0, height)], [radius * 1.18, radius, radius * 0.95],
           "6E4A32", 18, "B9855A")
    for k in range(26):
        a = math.tau * k / 26 + random.uniform(-0.06, 0.06)
        c, s = math.cos(a), math.sin(a)
        m.tube([(c * radius * 1.2, s * radius * 1.2, 0.0), (c * radius * 0.98, s * radius * 0.98, height * 0.45),
                (c * radius * 0.96, s * radius * 0.96, height * 0.99)], [0.011, 0.008, 0.006], "54362A", 4)
    for k in range(6):
        ring(m, (random.uniform(-0.008, 0.008), 0, height + 0.002), radius * (0.14 + 0.13 * k), 0.0028,
             "8A5C3A", sides=28)
    for k in range(5):
        foot = around(k, 5, radius * 1.7)
        m.tube([(foot.x * 0.6, foot.y * 0.6, 0.06), (foot.x, foot.y, 0.0)], [0.035, 0.008], "5C3D2C", 6)
    moss(m, 22, radius * 1.02, 0.02, height * 0.8)
    for i in range(12):
        foot = around(i, 12, radius * 1.45)
        m.leaf(foot, foot * 1.2 + Vector((0, 0, random.uniform(0.08, 0.16))), 0.026, "4F6E3A", 0.04, 4)
    return height + 0.004


def glove(m):
    top = stump(m) + 0.02
    m.blob((0, 0, top), (0.075, 0.055, 0.022), "7A4E2C", 0.04, 3)
    for x, y in ((0.085, 0.02), (0.09, -0.022)):
        m.tube([(0.05, y, top), (x, y, top + 0.002), (x + 0.028, y, top)], [0.019, 0.017, 0.012], "7A4E2C", 9)
    m.tube([(0.0, -0.04, top), (0.03, -0.085, top)], [0.018, 0.012], "6A4226", 8)
    m.tube([(-0.11, 0, top), (-0.065, 0, top)], [0.045, 0.047], "C9B084", 12)
    for k in range(9):
        y = -0.032 + 0.008 * k
        m.tube([(-0.02 + 0.004 * (k % 2), y, top + 0.022), (0.0, y, top + 0.022)], [0.0022] * 2, "E3D2A8", 3)


def axe(m):
    top = stump(m) + 0.018
    slab(m, 0.0, 0.0, top - 0.012, 0.12, 0.085, "7C5038", 0.3, 0.0, 3)
    m.tube([(0.052, -0.03, top), (0.075, 0.015, top), (0.062, 0.062, top)], [0.008] * 3, "B8B4AA", 6)
    m.tube([(-0.052, -0.02, top), (-0.085, -0.028, top)], [0.028, 0.024], "5E3A26", 8)
    m.tube([(-0.02, 0.0, top), (-0.09, 0.1, top - 0.006)], [0.018, 0.014], "A5825A", 8, "C9A878")
    for i in range(30):
        at = (random.uniform(-0.05, 0.06), random.uniform(-0.035, 0.045), top + 0.006)
        m.blob(at, (0.007, 0.007, 0.002), "9A5A2E" if i % 2 else "5A2F1E", 0.3, 1)


def bird(m):
    top = stump(m)
    m.blob((0, 0, top + 0.055), (0.072, 0.045, 0.045), "B9855A", 0.03, 3)
    m.blob((0.062, 0, top + 0.105), (0.034, 0.03, 0.03), "C49266", 0.02, 3)
    m.tube([(0.09, 0, top + 0.108), (0.122, 0, top + 0.1)], [0.011, 0.001], "6E4A32", 6)
    for side in (-1, 1):
        m.blob((0.078, side * 0.022, top + 0.114), (0.005, 0.004, 0.005), "241710", 0.0, 1)
        for k in range(3):
            m.leaf(Vector((0.03, side * 0.043, top + 0.07 - 0.012 * k)),
                   Vector((-0.075, side * 0.05, top + 0.055 - 0.014 * k)), 0.022, "9C6C46", 0.006, 4)
    m.leaf(Vector((-0.055, 0, top + 0.065)), Vector((-0.15, 0, top + 0.1)), 0.045, "9C6C46", 0.008, 4)
    m.tube([(0, 0, top), (0, 0, top + 0.02)], [0.03, 0.018], "8A5C3A", 9)


def tally(m):
    top = stump(m) + 0.018
    m.tube([(-0.16, -0.02, top), (0.0, 0.0, top), (0.16, 0.012, top)], [0.018, 0.019, 0.017], "C8A472", 8, "E3C592")
    for k in range(20):
        x = -0.135 + 0.0135 * k
        long = 0.013 if k % 5 else 0.018
        m.tube([(x, -long, top + 0.017), (x + 0.003, long, top + 0.017)], [0.0026] * 2, "4A3020", 3)
    m.tube([(0.145, 0.012, top), (0.19, 0.06, top - 0.012), (0.15, 0.1, top - 0.014), (0.13, 0.05, top - 0.012)],
           [0.004] * 4, "8E2F24", 5)


def hook(m):
    top = stump(m) + 0.016
    bend = [(-0.13, 0.0, top), (0.0, 0.0, top), (0.07, 0.01, top), (0.105, 0.05, top), (0.085, 0.09, top),
            (0.045, 0.08, top)]
    m.tube(bend, [0.015, 0.014, 0.013, 0.012, 0.009, 0.001], "45474C", 9, "8C9096")
    ring(m, (-0.155, 0.0, top), 0.026, 0.007, "45474C")
    for k in range(10):
        a = -0.1 + 0.017 * k
        ring(m, (a, 0, top), 0.0155, 0.0022, "6E4632", "x", 12)


def vial(m):
    top = stump(m)
    m.tube([(0, 0, top), (0, 0, top + 0.02), (0, 0, top + 0.1), (0, 0, top + 0.13), (0, 0, top + 0.165)],
           [0.038, 0.047, 0.044, 0.018, 0.018], "7FA9A6", 16, "CFE4DF")
    m.tube([(0, 0, top + 0.165), (0, 0, top + 0.192)], [0.021, 0.017], "9A6B42", 10)
    ring(m, (0, 0, top + 0.145), 0.021, 0.004, "8E2F24")
    for z in (0.045, 0.07):
        m.blob((0.0, -0.045, top + z), (0.007, 0.004, 0.012), "EAF4F0", 0.0, 2)


def cup(m):
    top = stump(m)
    m.tube([(0, 0, top), (0.004, 0, top + 0.05), (0.01, 0, top + 0.13)], [0.034, 0.045, 0.058], "D8C49A", 16, "5A4632")
    ring(m, (0.01, 0, top + 0.13), 0.058, 0.006, "8A6A44", sides=28)
    ring(m, (0.002, 0, top + 0.03), 0.043, 0.005, "5C3D2C")
    for k in range(10):
        a = math.tau * k / 10
        m.blob((0.004 + math.cos(a) * 0.047, math.sin(a) * 0.047, top + 0.075), (0.008, 0.008, 0.012), "5C3D2C", 0.1, 1)


def pouch(m):
    top = stump(m)
    m.blob((0, 0, top + 0.05), (0.075, 0.07, 0.055), "C9B58C", 0.07, 3)
    m.tube([(0, 0, top + 0.095), (0, 0, top + 0.125), (0.008, 0, top + 0.15)], [0.03, 0.022, 0.038], "BFAA80", 10)
    ring(m, (0, 0, top + 0.112), 0.028, 0.006, "A5332B")
    m.tube([(0.028, 0, top + 0.112), (0.075, -0.035, top + 0.07), (0.09, -0.07, top + 0.012)], [0.004] * 3, "A5332B", 5)
    for i in range(24):
        a, r = random.uniform(0, math.tau), random.uniform(0.09, 0.14)
        m.blob((math.cos(a) * r, math.sin(a) * r, top), (0.006, 0.006, 0.005), "F4F1E8", 0.4, 1)


def pipe(m):
    top = stump(m) + 0.02
    m.tube([(-0.14, 0, top), (-0.04, 0.004, top), (0.05, 0, top + 0.004), (0.075, 0, top + 0.018)],
           [0.007, 0.009, 0.012, 0.015], "B5643C", 9)
    m.tube([(0.078, 0, top + 0.012), (0.098, 0, top + 0.072)], [0.022, 0.028], "B5643C", 12, "2A1A12")
    ring(m, (0.097, 0, top + 0.07), 0.027, 0.0045, "8E4A2C")
    ring(m, (-0.142, 0, top), 0.009, 0.004, "4A3626", "x")


def pearl(m):
    top = stump(m)
    for k in range(9):
        a = math.tau * k / 9
        m.leaf(Vector((0, 0, top + 0.004)), Vector((math.cos(a) * 0.11, math.sin(a) * 0.11, top + 0.02)),
               0.035, "B23A30" if k % 2 else "C7803A", 0.012, 4)
    m.blob((0, 0, top + 0.052), (0.045, 0.045, 0.043), "E9E3D2", 0.0, 4)
    m.blob((-0.016, -0.022, top + 0.076), (0.01, 0.01, 0.007), "FFFFFF", 0.0, 2)


def cairn(m):
    z = 0.0
    for i in range(6):
        r = 0.22 - 0.028 * i
        h = 0.075 - 0.005 * i
        m.blob((random.uniform(-0.025, 0.025), random.uniform(-0.025, 0.025), z + h * 0.8), (r, r * 0.82, h),
               "8F8F86" if i % 2 else "7C7D74", 0.09, 3)
        z += h * 1.5
    moss(m, 26, 0.18, 0.02, 0.2)
    m.tube([(0.0, -0.02, z), (0.02, -0.02, z + 0.24)], [0.014, 0.01], "8A5C3A", 7)
    m.tube([(-0.05, -0.02, z + 0.17), (0.085, -0.02, z + 0.18)], [0.009, 0.009], "8A5C3A", 7)
    ring(m, (0.012, -0.02, z + 0.175), 0.017, 0.006, "A5332B", "y")


def seven(m):
    m.blob((0, 0.02, 0.45), (0.22, 0.09, 0.55), "6F726A", 0.04, 4)
    m.blob((0.0, 0.02, 0.04), (0.36, 0.22, 0.1), "5E6058", 0.1, 3)
    for k in range(7):
        z = 0.82 - 0.095 * k
        ring(m, (0, -0.078, z), 0.028, 0.0075, "D9A441", "y", 16)
        for i in range(k % 3 + 1):
            a = math.tau * (i / 3 + k / 7)
            m.tube([(0, -0.08, z), (math.cos(a) * 0.028, -0.08, z + math.sin(a) * 0.028)], [0.005] * 2, "D9A441", 4)
    moss(m, 34, 0.25, 0.02, 0.22)


def notice(m):
    """A ledger post: two squared timbers with a board of columns and a nailed sheet."""
    for x in (-0.19, 0.19):
        m.tube([(x, 0, 0), (x, 0, 1.12)], [0.04, 0.034], "5C3D2C", 8, "B9855A")
    slab_y = -0.03
    for k in range(4):
        z = 0.66 + 0.1 * k
        m.tube([(-0.22, 0, z), (0.22, 0, z)], [0.052, 0.052], "8A5C3A", 8, "B9855A")
    for col in (-0.11, 0.09):
        for row in range(9):
            for i in range(random.randint(2, 5)):
                x = col + 0.022 * i - 0.04
                m.tube([(x, slab_y - 0.028, 0.95 - 0.033 * row), (x + 0.006, slab_y - 0.028, 0.925 - 0.033 * row)],
                       [0.004] * 2, "F0E8D2", 3)
    m.tube([(0, slab_y - 0.03, 0.64), (0, slab_y - 0.03, 0.99)], [0.004] * 2, "F0E8D2", 3)
    m.tube([(-0.25, 0, 1.13), (0, 0, 1.22), (0.25, 0, 1.13)], [0.035] * 3, "4A3626", 7)
    moss(m, 14, 0.2, 0.0, 0.07)


def seat(m):
    charcoal(m)
    for k in range(3):
        m.tube([(0.25 + 0.04 * k, -0.2, 0.012), (0.34 + 0.04 * k, -0.09, 0.012)], [0.012, 0.012], "B9855A", 8, "E3C592")
    writing(m, 0.29, 0.1, 3, "4A3626", turn=0.3)


BUILDERS = {
    "glove": glove, "axe": axe, "bird": bird, "tally": tally, "hook": hook, "vial": vial, "cup": cup,
    "pouch": pouch, "pipe": pipe, "pearl": pearl, "cairn": cairn, "seven": seven, "notice": notice, "seat": seat,
}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    for index, (name, build) in enumerate(BUILDERS.items()):
        random.seed(211 + index)
        model = Model()
        build(model)
        model.export("coll_" + name, out)
