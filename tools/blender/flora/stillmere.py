"""Flora of Stillmere from plate 208: lantern willow, pollard willow, water crowfoot, marsh iris,
globe marigold, arrowhead, butterbur and bog myrtle. Atlas and three levels of detail each.

Usage: python tools/blender/flora/stillmere.py [name,name...]
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "trees")]
import atlas as paint  # noqa: E402
import lush_wetwood as lush  # noqa: E402
from atlas import rgb  # noqa: E402
from make_tree import UP, reach_for, side_axes, tube, unit  # noqa: E402
from parts import arc, export  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/trees"
SAGE, SILVER = rgb("#7E8F4E"), rgb("#B9C4AE")
MYRTLE = [rgb("#8E4A30"), rgb("#A8663A"), rgb("#6E4632"), rgb("#7A6A3C")]
BOG = [rgb("#84402E"), rgb("#5E3A34"), rgb("#5F6236"), rgb("#93512F"), rgb("#6A3230")]
RODS = [rgb("#7E9152"), rgb("#8FA060"), rgb("#AAB690")]

LAYOUT = {
    "whip_a": ((0, 0, 256, 1024), lush.matched(
        lambda p, r: lush.willow_whip(p, r, rgb("#6F8440"), SILVER), lambda p, r: paint.willow_whip(p, r, SAGE, SILVER))),
    "whip_b": ((256, 0, 256, 1024), lush.matched(
        lambda p, r: lush.willow_whip(p, r, rgb("#879650"), SILVER),
        lambda p, r: paint.willow_whip(p, r, rgb("#93A05A"), SILVER))),
    "butter": ((512, 0, 512, 512), lush.matched(
        lambda p, r: lush.round_leaf(p, r, rgb("#6C9046"), rgb("#B7C27A")),
        lambda p, r: paint.round_leaf(p, rgb("#6C9046"), rgb("#B7C27A"), r))),
    "butter_rust": ((1024, 0, 512, 512), lush.matched(
        lambda p, r: lush.round_leaf(p, r, rgb("#8C8244"), rgb("#B08A58")),
        lambda p, r: paint.round_leaf(p, rgb("#8C8244"), rgb("#B08A58"), r))),
    "iris_blade": ((1536, 0, 128, 1024), lambda p, r: paint.blade(
        p, (0.5, 0.0), math.pi / 2, 7.95, 0.108, rgb("#6E8A66"), veins=True, peak=0.34, width=2.4, steps=40)),
    "kidney": ((1664, 0, 384, 384), lush.matched(
        lambda p, r: lush.round_leaf(p, r, rgb("#5F8E3A"), rgb("#A9C066"), notch=0.66, lobes=15, wave=0.07),
        lambda p, r: paint.round_leaf(p, rgb("#5F8E3A"), rgb("#A9C066"), r, notch=0.62, lobes=23, wave=0.014))),
    "petal_gold": ((1664, 384, 192, 192), lambda p, r: paint.petal(
        p, rgb("#F4C224"), rgb("#D98A14"), notch=0.04, veins=3)),
    "iris_fall": ((1856, 384, 192, 320), lambda p, r: paint.petal(
        p, rgb("#6F66B4"), rgb("#E8E2F2"), blush=rgb("#E9C23C"), veins=5)),
    "iris_up": ((1664, 576, 192, 256), lambda p, r: paint.petal(p, rgb("#8578C4"), rgb("#4E4690"), veins=3)),
    "arrow": ((512, 512, 384, 512), lambda p, r: paint.arrow_leaf(p, rgb("#6E9148"))),
    "petal_white": ((896, 512, 128, 128), lambda p, r: paint.petal(p, rgb("#F5F2E2"), rgb("#C8CC9A"), veins=3)),
    "husk": ((896, 640, 256, 384), lambda p, r: paint.husk(p, rgb("#CE8E36"))),
    "crowfoot": ((0, 1024, 768, 768), lambda p, r: paint.crowfoot_mat(
        p, r, [rgb("#5E8A44"), rgb("#76994C"), rgb("#4C7A45")])),
    "white": ((768, 1024, 256, 256), lambda p, r: paint.flower_white(p)),
    "myrtle": ((1024, 1024, 512, 768), lush.matched(
        lambda p, r: lush.sprig(p, r, BOG, rgb("#5A3626"), 16, (0.40, 0.54), 0.23, 0.50, (0.45, 1.25), 0.64, glow=0.55),
        lambda p, r: paint.sprig(p, r, MYRTLE, rgb("#4A3426")))),
    "catkin": ((1536, 1024, 128, 384), lambda p, r: paint.catkin(p, r, rgb("#8A5A34"))),
    "stem_green": ((1664, 1024, 128, 512), lambda p, r: paint.stem(p, rgb("#7A8F48"), r)),
    "stem_red": ((1792, 1024, 128, 512), lambda p, r: paint.stem(p, rgb("#9A5A40"), r)),
    "rod": ((1920, 1024, 128, 512), lambda p, r: paint.stem(p, rgb("#9B9444"), r, notches=7)),
    "rod_leaves": ((768, 1280, 256, 512), lush.matched(
        lambda p, r: lush.sprig(p, r, RODS, rgb("#8B8840"), 15, (0.48, 0.66), 0.17, 0.42, (0.35, 0.85), 0.62, veins=0),
        lambda p, r: paint.sprig(p, r, RODS, rgb("#8B8840")))),
    # Pieces added in the free part of the atlas: the ones above keep their place.
    "myrtle_b": ((1152, 512, 384, 512), lush.matched(
        lambda p, r: lush.sprig(p, r, BOG[2:] + BOG[:1], rgb("#5A3626"), 13, (0.42, 0.56), 0.23, 0.50,
                                (0.55, 1.35), 0.56, glow=0.55), lambda p, r: paint.sprig(p, r, MYRTLE, rgb("#4A3426")))),
    "rod_leaves_b": ((1536, 1536, 256, 512), lush.matched(
        lambda p, r: lush.sprig(p, r, RODS[::-1], rgb("#8B8840"), 12, (0.50, 0.70), 0.16, 0.42, (0.45, 1.05), 0.60,
                                veins=0, droop=0.12), lambda p, r: paint.sprig(p, r, RODS, rgb("#8B8840")))),
}


def around(angle):
    return np.array([math.cos(angle), math.sin(angle), 0.0])


def limb(plant, points, radii, sides):
    tube(plant.bark, {"p": np.asarray(points), "r": np.asarray(radii)}, max(3, sides - plant.level * 3), 1 + plant.level,
         plant.height, None)


# --- lantern willow ------------------------------------------------------------------------

WHIP = 2.6  # metres of whip painted in one piece of the atlas


def hang_curtain(plant, seed, crown, anchors, limbs):
    """The leaves: tresses of a few whips that leave one place of a limb together and fall to one
    length, so the curtain has folds, gaps and a ragged foot; short whips arch over the limbs."""
    rng = np.random.default_rng(seed + 1000)
    level = plant.level
    heart = np.array([crown[0], crown[1], 4.7])

    def mass(p):
        d = (p - heart) * np.array([1.0, 1.0, 0.75])
        return unit(unit(d) + UP * 0.5)

    whips = []
    for index, anchor in enumerate(anchors):
        flat = (anchor - crown) * np.array([1, 1, 0])
        far = float(np.linalg.norm(flat))
        way = unit(flat + around(rng.uniform(0, math.tau)) * 0.7)
        fall = rng.uniform(1.3, 3.7)
        tone = rng.random()
        for k in range(4):
            out = unit(way + around(rng.uniform(0, math.tau)) * 0.55)
            start = anchor + around(rng.uniform(0, math.tau)) * rng.uniform(0.0, 0.22)
            drop = min(fall * rng.uniform(0.72, 1.08), start[2] - 1.2)
            whips.append((start, out, drop, rng.uniform(0.35, 0.75), min(0.24, 7.08 - start[2]), tone * 0.7 + rng.random() * 0.3,
                          (far + 0.5) / 3.0, (k * 0.25 + index * 0.618) % 1))
    # The crest: every limb is covered from its bend to its tip, on both sides in turn.
    for index, points in enumerate(limbs):
        first = 2 if index < len(limbs) - 1 else 1
        for k in range(17):
            t = first + (len(points) - 1 - first) * (k + rng.uniform(0, 1)) / 17
            i = min(len(points) - 2, int(t))
            at = points[i] + (points[i + 1] - points[i]) * (t - i)
            along = unit(points[i + 1] - points[i])
            cross = unit(np.cross(along, UP) * (1 if k % 2 else -1) + along * rng.uniform(-0.2, 0.9))
            out = unit(cross * np.array([1, 1, 0]))
            whips.append((at - out * 0.10, out, rng.uniform(0.8, 1.7), rng.uniform(0.35, 0.60),
                          min(rng.uniform(0.20, 0.40), 7.16 - at[2]), rng.random(), 0.95, (k * 0.31 + index * 0.17) % 1))
    # The roof between the limbs: a dome of short whips, so the crown has no notches.
    for k in range(52):
        r = 2.05 * math.sqrt((k + 0.5) / 52)
        out = around(k * 2.39996 + 0.4)
        whips.append((crown * np.array([1, 1, 0]) + out * r + UP * (6.72 - 0.27 * r * r), unit(out + around(rng.uniform(0, 6.3)) * 0.4),
                      rng.uniform(0.9, 1.7), rng.uniform(0.35, 0.6), 0.16, rng.random(), 1.0, (k * 0.3819) % 1 * 0.55))
    keep, wide, steps = ((1.0, 0.52, 7), (0.62, 0.73, 4), (0.31, 1.34, 2))[level]

    def point(whip, t):
        start, out, drop, reach, rise = whip[:5]
        return start + out * reach * math.sin(min(1.0, t * 1.5) * math.pi * 0.5) + UP * rise * 2.6 * t * max(0.0, 1 - t * 2.2) \
            - UP * drop * t ** 1.4

    for number, whip in enumerate(whips):
        start, out, drop, reach, rise, tone, open_, order = whip
        turn, spin = rng.uniform(-1.1, 1.1), rng.uniform(0.5, 1.3) * rng.choice([-1, 1])
        if order >= keep:
            continue
        ts = np.linspace(0, 1, steps + 1) ** (0.85 if level < 2 else 0.7)
        path = [point(whip, t) for t in ts]
        side = np.cross(UP, out) * math.cos(turn) + out * math.sin(turn)
        size = wide * (0.90 + 0.25 * tone)
        # The slice of the picture ends at the tip of the whip, so the leaves keep their size.
        lush.ribbon(plant, "whip_a" if number % 5 < 3 else "whip_b", path, [size * 0.85] + [size] * steps, side, tone, mass,
                    0.30 + 0.62 * open_ * (0.75 + 0.25 * tone), share=1.0, v=(min(1.0, (drop + 0.5) / WHIP), 0.0), twist=spin)
    for i in range(82):
        whip = whips[(i * 29) % (len(anchors) * 4)]
        t, tone = rng.uniform(0.35, 0.9), rng.random()
        if level == 2 and i % 3:
            continue
        at = point(whip, t) + whip[1] * 0.14
        size = 1.0 if level < 2 else 1.5
        if level == 0:
            plant.stalk("rod", [at + UP * 0.16, at], [0.008, 0.006], 3, tone, share=0.8)
        plant.husk(at, 0.30 * size * (0.8 + 0.4 * tone), 0.085 * size, (8, 5, 3)[level], tone, turn=tone * 6)


def willow(seed, lean):
    def build(plant, _):
        rng = np.random.default_rng(seed)
        level = plant.level
        away = around(rng.uniform(0, math.tau))
        fork = away * lean + UP * 3.1
        trunk, tr = reach_for(rng, np.array([0, 0, 0.25]), UP + away * 0.5, fork, 0.40, 0.24, 0.16, 9)
        tube(plant.bark, {"p": trunk, "r": tr, "trunk": True}, (16, 9, 6)[level], 1 + level, plant.height, None)
        # Knee roots: buttresses that run into the water and knees that stand up from it.
        for i in range(8):
            way = around(math.tau * (i + rng.uniform(-0.25, 0.25)) / 8)
            far = rng.uniform(0.7, 1.25)
            root = [UP * rng.uniform(0.55, 0.95) + way * 0.16, way * far * 0.45 + UP * 0.28,
                    way * far * 0.8 + UP * 0.06, way * far * 1.2 - UP * 0.35]
            limb(plant, root, [0.20, 0.15, 0.10, 0.05], 7)
        for i in range(9):
            if level == 2 and i % 2:
                continue
            way = around(rng.uniform(0, math.tau))
            foot = way * rng.uniform(0.8, 1.45)
            tall = rng.uniform(0.18, 0.55)
            limb(plant, [foot - UP * 0.2, foot + UP * tall * 0.45, foot + UP * tall * 0.85 + way * 0.02,
                         foot + UP * tall], [0.16, 0.11, 0.075, 0.025], 7)
        # Limbs that rise and bow outwards; the whips hang from them.
        anchors, limbs = [], []
        crown = away * lean * 1.3
        for i in range(7):
            angle = math.tau * i / 7 + rng.uniform(-0.3, 0.3)
            reach = rng.uniform(1.5, 2.6)
            top = crown + around(angle) * reach + UP * rng.uniform(5.2, 6.6)
            start = trunk[-1 - (i % 3)]
            points, radii = reach_for(rng, start, UP + around(angle) * 0.35, top, 0.15, 0.03, 0.14, 8)
            limb(plant, points, radii, 8)
            anchors += [points[k] for k in (4, 5, 6, 7, 8)]
            limbs.append(points)
            for k in (4, 6):
                side = unit(around(angle + rng.choice([-1.3, 1.3])) + UP * 0.5)
                end = points[k] + side * rng.uniform(0.6, 1.2)
                twig, wr = reach_for(rng, points[k], side, end, radii[k] * 0.6, 0.012, 0.18, 4)
                if level < 2:
                    limb(plant, twig, wr, 5)
                anchors += [twig[2], twig[4]]
        top, rr = reach_for(rng, fork, UP, crown + UP * 6.9, 0.17, 0.02, 0.12, 6)
        limb(plant, top, rr, 7)
        anchors += [top[3], top[4], top[5], top[6]]
        limbs.append(top)
        hang_curtain(plant, seed, crown, anchors, limbs)

    return build


# --- pollard willow ------------------------------------------------------------------------

def pollard(plant, _):
    rng = np.random.default_rng(31)
    level = plant.level
    trunk = np.array([(0, 0, -0.2), (0.02, 0, 0.25), (0.07, 0.02, 0.6), (0.03, 0.04, 0.95), (0.0, 0.02, 1.2)])
    tube(plant.bark, {"p": trunk, "r": np.array([0.36, 0.27, 0.23, 0.29, 0.36]), "trunk": True}, (16, 9, 6)[level],
         1 + level, plant.height, None)
    head = np.array([0.0, 0.02, 1.38])
    # The swollen head: a knotted ball, lumps over a squashed sphere.
    rings, sectors = ((10, 18), (6, 10), (4, 7))[level]
    knots = [(unit(rng.normal(0, 1, 3)), rng.uniform(0.10, 0.24)) for _ in range(26)]
    rows, normals, uvs = [], [], []
    for i in range(rings + 1):
        lat = -math.pi / 2 + math.pi * i / rings
        row, nrow, urow = [], [], []
        for j in range(sectors + 1):
            lon = math.tau * j / sectors
            d = np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])
            bump = sum(h * max(0.0, float(np.dot(d, k)) - 0.82) / 0.18 for k, h in knots)
            r = 0.40 * (1 + min(0.55, bump * 1.1))
            row.append(head + d * r * np.array([1.12, 1.12, 0.82]))
            nrow.append(d)
            urow.append((j / sectors * 3, i / rings * 1.2))
        rows.append(row)
        normals.append(nrow)
        uvs.append(urow)
    verts, norms, uv, cols, faces = [], [], [], [], []
    for i in range(rings + 1):
        for j in range(sectors + 1):
            verts.append(rows[i][j])
            norms.append(normals[i][j])
            uv.append(uvs[i][j])
            cols.append((0.02, 0.6 + 0.4 * i / rings, 1.0, 1.0))
    for i in range(rings):
        for j in range(sectors):
            q = i * (sectors + 1) + j
            faces.append((q, q + 1, q + sectors + 2, q + sectors + 1))
    plant.bark.add(verts, norms, uv, cols, faces)
    for i in range(6):
        way = around(math.tau * i / 6 + 0.4)
        limb(plant, [way * 0.18 + UP * 0.45, way * 0.42 + UP * 0.1, way * 0.66 - UP * 0.12], [0.16, 0.10, 0.04], 7)
    keep = (1.0, 0.6, 0.35)[level]
    tufts = []
    for i in range(46):
        angle = i * 2.39996
        spread = math.sqrt((i + 0.5) / 46)
        base = head + around(angle) * 0.36 * spread + UP * (0.30 - 0.10 * spread)
        lean = unit(UP + around(angle) * (0.06 + 0.30 * spread) + around(rng.uniform(0, 6.3)) * 0.05)
        length = rng.uniform(1.25, 2.1) * (1.05 - 0.2 * spread)
        tone, turn = rng.random(), rng.uniform(0, math.pi)
        if (i % 10) / 10 >= keep:
            continue
        steps = (5, 3, 2)[level]
        path = [base + lean * length * t + around(angle) * 0.10 * t * t for t in np.linspace(0, 1, steps + 1)]
        plant.stalk("rod", path, np.linspace(0.022, 0.009, steps + 1) * (1.0, 1.2, 1.8)[level], (5, 3, 3)[level], tone, share=0.7)
        tufts.append((base, lean, around(angle), length, turn, tone, spread))
    more = np.random.default_rng(1031)

    def mass(p):
        return unit((p - head - UP * 0.6) * np.array([1, 1, 0.55]) + UP * 0.25)

    # The leaves of a rod: a plume that ends it and shoots that leave it lower down, all bowed outwards.
    for index, (base, lean, way, length, turn, tone, spread) in enumerate(tufts):
        for card in range((4, 4, 4)[level]):
            low = 0.80 if card == 0 else more.uniform(0.40, 0.84)
            a, b = side_axes(lean)
            aim = around(turn * 2 + card * 2.4 + more.uniform(-0.5, 0.5))
            long = more.uniform(0.40, 0.56) if card else more.uniform(0.52, 0.66)
            foot = base + lean * length * low + way * 0.10 * low * low
            out = unit(way * (0.3 + 0.5 * spread) + aim * 0.8)
            tilt = 0.30 if card == 0 else more.uniform(0.55, 0.95)
            top = min(long * 1.12, 3.98 - foot[2])
            path = [foot + out * long * tilt * t ** 1.3 + UP * top * (0.98 * t - 0.42 * tilt * t * t)
                    for t in np.linspace(0, 1, (4, 2, 2)[level])]
            wide = long * 0.56 * (1.0, 1.42, 2.05)[level]
            lush.ribbon(plant, "rod_leaves" if (index + card) % 3 else "rod_leaves_b", path, [wide] * len(path),
                        np.cross(UP, out) + a * more.uniform(-0.5, 0.5), more.random(), mass,
                        0.35 + 0.55 * spread * (0.6 + 0.4 * low), share=0.9, twist=more.uniform(-0.7, 0.7))


# --- water crowfoot ------------------------------------------------------------------------

def crowfoot(plant, _):
    rng = np.random.default_rng(41)
    level = plant.level
    pads = [(np.zeros(3), 1.25)] + [(around(i * 2.39996) * (0.45 + 0.2 * (i % 3)), 0.55 + 0.12 * (i % 2)) for i in range(5)]
    for i, (at, size) in enumerate(pads):
        turn = rng.uniform(0, math.tau)
        if level == 2 and i > 3:
            break
        a, b = around(turn), around(turn + math.pi / 2)
        z = UP * (0.010 + 0.005 * i)
        rows = [[at + z + a * size * (u - 0.5) + b * size * (v - 0.5) for u in (0, 1)] for v in (0, 1)]
        plant.grid("crowfoot", rows, [[UP, UP], [UP, UP]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], rng.random(),
                   share=0.0, openness=0.9)
    for i in range((46, 20, 7)[level]):
        at = around(i * 2.39996) * 0.72 * math.sqrt((i + 0.5) / (46, 20, 7)[level])
        high = rng.uniform(0.045, 0.10)
        size = rng.uniform(0.07, 0.095) * (1.0, 1.25, 1.9)[level]
        tilt = unit(UP + around(rng.uniform(0, 6.3)) * 0.25)
        a, b = side_axes(tilt)
        centre = at + UP * high
        rows = [[centre + a * size * (u - 0.5) + b * size * (v - 0.5) for u in (0, 1)] for v in (0, 1)]
        plant.grid("white", rows, [[tilt, tilt], [tilt, tilt]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], rng.random(),
                   share=0.0, openness=1.0)
        if level == 0:
            plant.stalk("stem_green", [at, centre - tilt * 0.003], [0.004, 0.004], 3, 0.5, share=0.0)


# --- marsh iris ----------------------------------------------------------------------------

def iris(plant, _):
    rng = np.random.default_rng(51)
    level = plant.level
    count = (30, 14, 6)[level]
    steps = (7, 4, 2)[level]
    for i in range(30):
        angle = i * 2.39996
        base = around(angle) * 0.19 * math.sqrt((i + 0.5) / 30)
        length = rng.uniform(0.55, 1.02)
        lean, droop = rng.uniform(0.08, 0.34), rng.uniform(0.0, 0.5)
        tone = rng.random()
        if i >= count:
            continue
        way = around(angle + rng.uniform(-0.4, 0.4))
        path = [base + way * length * (lean * t + droop * 0.5 * t ** 3) + UP * length * (t - droop * 0.45 * t ** 3)
                for t in np.linspace(0, 1, steps + 1)]
        wide = 0.052 * (1.0, 1.5, 2.6)[level]
        plant.strip("iris_blade", path, [wide] * (steps + 1), np.cross(UP, way) + way * rng.uniform(-0.3, 0.3), tone,
                    share=0.7, fold=0.011 if level == 0 else 0.0, normal=unit(way + UP))
    for k, (angle, high, bud) in enumerate([(0.4, 1.12, False), (2.7, 0.98, False), (4.6, 0.90, False), (1.6, 0.84, True)]):
        way = around(angle)
        top = way * 0.13 + UP * high
        path = [way * 0.04 + (top - way * 0.04) * t + way * 0.03 * math.sin(math.pi * t) for t in np.linspace(0, 1, 4)]
        plant.stalk("stem_green", path, [0.011, 0.010, 0.009, 0.008], (5, 3, 3)[level], 0.5, share=0.7)
        turn = angle * 2.1
        if bud:
            for j in range(3):
                out = around(turn + j * 2.094)
                plant.petal("iris_up", top, out, UP, 0.11, 0.035, 2.6, -1.4, 0.3 + 0.2 * j, segments=(3, 2, 1)[level])
            continue
        for j in range(3):
            out = around(turn + j * 2.094)
            plant.petal("iris_fall", top, out, UP, 0.13, 0.095, 0.55, -1.35, 0.3 + 0.2 * j, segments=(4, 2, 1)[level])
            if level < 2:
                inner = around(turn + j * 2.094 + 1.047)
                plant.petal("iris_up", top + UP * 0.012, inner, UP, 0.11, 0.062, 1.7, -0.75, 0.6,
                            segments=(3, 2, 1)[level])


# --- globe marigold ------------------------------------------------------------------------

def marigold(plant, _):
    rng = np.random.default_rng(61)
    level = plant.level
    count = (34, 16, 7)[level]
    for i in range(34):
        angle = i * 2.39996
        spread = math.sqrt((i + 0.5) / 34)
        at = around(angle) * 0.34 * spread + UP * (0.25 * (1 - spread ** 2) + 0.05 + rng.uniform(-0.02, 0.03))
        size = rng.uniform(0.075, 0.115) * (1.0, 1.35, 1.9)[level]
        axis = unit(UP + around(angle) * spread * 0.85 + around(rng.uniform(0, 6.3)) * 0.12)
        tone = rng.random()
        if i >= count:
            continue
        plant.disc("kidney", at, axis, angle, size, size * 0.22, (2, 2, 1)[level], (12, 9, 6)[level], tone, wave=0.05)
        if level == 0 and i % 2 == 0:
            plant.stalk("stem_green", [around(angle) * 0.04, at * 0.6 + UP * 0.02, at], [0.008, 0.006, 0.005], 3, 0.5)
    flowers = [(0.0, 0.0, 0.56), (0.9, 0.17, 0.49), (3.1, 0.20, 0.47), (5.0, 0.24, 0.40), (2.0, 0.27, 0.36),
               (4.2, 0.12, 0.44), (1.4, 0.31, 0.29), (5.8, 0.30, 0.30)]
    for k, (angle, far, high) in enumerate(flowers):
        if level == 2 and k > 4:
            break
        top = around(angle) * far + UP * high
        plant.stalk("stem_green", [around(angle) * far * 0.4 + UP * 0.05, around(angle) * far * 0.8 + UP * high * 0.6, top],
                    [0.008, 0.007, 0.006], (4, 3, 3)[level], 0.5)
        size = (0.066 if k < 6 else 0.045) * (1.0, 1.05, 1.25)[level]
        # A globe: rings of petals that curve back over the heart.
        for ring, (n, rise, curl, scale) in enumerate([(7, 0.35, 0.95, 1.0), (6, 1.3, -0.1, 0.92), (4, 2.6, -1.5, 0.75)]):
            if level == 2 and ring == 1:
                continue
            for j in range(n if level == 0 else max(3, n - 2)):
                out = around(math.tau * j / (n if level == 0 else max(3, n - 2)) + ring * 0.5 + k)
                plant.petal("petal_gold", top + UP * ring * 0.006, out, UP, size * scale, size * 1.05, rise, curl,
                            0.4 + 0.1 * ring, segments=(2, 2, 1)[level], share=0.7)


# --- arrowhead -----------------------------------------------------------------------------

def arrowhead(plant, _):
    rng = np.random.default_rng(71)
    level = plant.level
    for i in range(11):
        angle = i * 2.39996
        way = around(angle)
        high = rng.uniform(0.38, 0.86)
        out = rng.uniform(0.08, 0.30)
        length = rng.uniform(0.26, 0.40)
        tone, spin = rng.random(), rng.uniform(-0.4, 0.4)
        if level == 2 and i % 2:
            continue
        foot = way * 0.05
        top = way * out + UP * high
        plant.stalk("stem_green", [foot, foot + (top - foot) * 0.5 - way * 0.02, top], [0.015, 0.011, 0.008],
                    (5, 3, 3)[level], tone)
        # The blade stands up and leans away from the heart of the clump.
        along = unit(UP * (0.9 - out) + way * (0.45 + out))
        side = unit(np.cross(UP, way) + way * spin)
        steps = (5, 3, 2)[level]
        path = [top + along * length * (t - 0.34) - UP * 0.07 * max(0.0, t - 0.4) ** 2 for t in np.linspace(0, 1, steps + 1)]
        plant.strip("arrow", path, [length * 0.75] * (steps + 1), side, tone, share=0.8,
                    fold=0.018 if level == 0 else 0.0, normal=unit(UP + way * 0.4))
    for k, (angle, high) in enumerate([(1.0, 1.05), (3.9, 0.82)]):
        way = around(angle)
        stem = [way * 0.02, way * 0.08 + UP * high * 0.55, way * 0.11 + UP * high]
        plant.stalk("stem_green", stem, [0.012, 0.009, 0.005], (5, 3, 3)[level], 0.5)
        for j in range(5):
            at = stem[2] - UP * 0.075 * j + around(angle + j * 2.1) * (0.02 + 0.012 * j)
            axis = unit(UP * 0.6 + around(angle + j * 2.1))
            a, b = side_axes(axis)
            for m in range(3):
                out = a * math.cos(m * 2.094 + j) + b * math.sin(m * 2.094 + j)
                plant.petal("petal_white", at, out, axis, 0.046 * (1.0, 1.1, 1.4)[level], 0.046, 0.3, -0.2,
                            0.5, segments=(2, 1, 1)[level])
            if level < 2:
                plant.petal("petal_gold", at, a, axis, 0.012, 0.016, 1.5, 0.0, 0.5, segments=1)


# --- butterbur -----------------------------------------------------------------------------

def butterbur(plant, _):
    rng = np.random.default_rng(81)
    level = plant.level
    more = np.random.default_rng(1081)
    # (where it stands in the spiral, share of the reach, height, radius): the great leaves over a skirt
    # of small ones that hides the stalks and touches the ground.
    leaves = []
    for i in range(10):
        far = 0.14 + 0.52 * math.sqrt((i + 0.3) / 10) * rng.uniform(0.85, 1.1) * 1.08
        high = 0.905 - 0.50 * far + rng.uniform(-0.05, 0.12)
        radius = rng.uniform(0.27, 0.46) if i < 8 else 0.2
        tones, lean = (rng.random(), rng.random()), rng.uniform(0.10, 0.60)
        rng.random()
        leaves.append((i * 2.39996, far * 1.06, high, radius * 0.93 * (1.0, 0.86, 0.96, 1.06, 0.80, 1.05, 0.84, 1.10, 1.2, 1.3)[i], lean + (0.05, 0.45, 0.15, 0.55, 0.30, 0.10, 0.50, 0.25, 0.4, 0.3)[i] + far * 0.30, tones))
    for i in range((10, 7, 4)[level]):
        far = more.uniform(0.40, 0.52)
        leaves.append((i * 2.39996 * (1 if level == 0 else 1.13) + 0.8, far, more.uniform(0.14, 0.34),
                       more.uniform(0.14, 0.23) * (1.0, 1.15, 1.3)[level],
                       more.uniform(0.5, 0.9), (more.random(), more.random())))
    for i, (angle, far, high, radius, lean, tones) in enumerate(leaves):
        way = around(angle)
        top = way * far + UP * high
        foot = way * 0.05 + around(angle * 1.7) * 0.045 + UP * 0.02
        thick = 1.0 if i < 10 else 0.6
        radius *= (1.0, 1.01, 1.12)[level]
        if level < 2 or i < 10:
            plant.stalk("stem_red", [foot - UP * 0.05, foot + (top - foot) * 0.45 + UP * (high * 0.10 + 0.05), top - UP * 0.01][::1 if level < 2 else 2],
                        [0.021 * thick, 0.016 * thick, 0.012 * thick][::1 if level < 2 else 2], ((6, 4, 3) if i < 10 else (4, 3, 3))[level], tones[0])
        axis = unit(UP + way * lean + around(angle + 1.5) * (tones[1] - 0.5) * 0.7)
        # The notch of the leaf points back to the heart of the clump.
        a, b = side_axes(axis)
        turn = math.atan2(float(np.dot(-way, b)), float(np.dot(-way, a))) + (tones[0] - 0.5) * 0.9
        rings, sectors = ((5, 24), (2, 12), (1, 10))[level] if i < 10 else ((3, 14), (2, 8), (1, 6))[level]
        lush.leaf_disc(plant, "butter_rust" if i in (1, 4, 12) else "butter", top, axis, turn, radius, rings, sectors, tones[1],
                       cup=0.10 + 0.08 * tones[0], share=0.55,
                       openness=0.32 + 0.4 * high + 0.25 * far + 0.12 * tones[1])


# --- bog myrtle ----------------------------------------------------------------------------

def myrtle(plant, _):
    rng = np.random.default_rng(91)
    level = plant.level
    sprays = []
    for i in range(14):
        angle = i * 2.39996
        spread = math.sqrt((i + 0.5) / 14)
        way = around(angle)
        top = way * 0.62 * spread + UP * (rng.uniform(0.80, 1.15) - 0.35 * spread)
        points, radii = reach_for(rng, way * 0.08, UP + way * 0.3, top, 0.028, 0.007, 0.2, 5)
        if level < 2 or i % 2 == 0:
            tube(plant.bark, {"p": points, "r": radii}, (6, 3, 3)[level], 1 + level, plant.height, None)
        for k in range(8):
            t = 1 + 4 * k / 8
            at = points[int(t)] + (points[min(5, int(t) + 1)] - points[int(t)]) * (t % 1)
            lean = unit(UP * rng.uniform(0.5, 1.2) + way * rng.uniform(0.0, 0.8) + around(rng.uniform(0, 6.3)) * 0.8)
            length = rng.uniform(0.24, 0.38)
            turn, tone = rng.uniform(0, math.pi), rng.random()
            if level == 1 and k % 2 == 0 or level == 2 and k % 4 != 3:
                continue
            sprays.append((at, lean, length, turn, tone, k / 8))
        sprays.append((points[-1] - way * 0.03, unit(way * 0.35 + UP), 0.30, i * 0.7, (i * 0.37) % 1, 1.0))
        sprays.append((points[3], unit(way * 0.8 + UP * 0.5), 0.32, i * 1.3, (i * 0.61) % 1, 0.7))
        # A low shoot hides the bare foot of the stem.
        if i % 2 or level == 0:
            low = around(angle + 0.5)
            sprays.append((low * 0.10 + UP * 0.03, unit(low + UP * (0.45 + 0.5 * (i % 3))), 0.30, 1.57, (i * 0.23) % 1, 0.1))
        if i % 2 == 0 and level < 2:
            tip = points[-1]
            a, b = side_axes(UP)
            path = [tip + UP * 0.22 * (0.35 + 0.65 * s) + way * 0.03 * s for s in (0.0, 0.5, 1.0)]
            for side in (a, b) if level == 0 else (a,):
                plant.strip("catkin", path, [0.028, 0.040, 0.022], side, 0.5, share=0.9, normal=way)
    more = np.random.default_rng(1091)

    def mass(p):
        return unit((p - UP * 0.35) * np.array([1, 1, 0.8]) + UP * 0.15)

    for index, (at, lean, length, turn, tone, high) in enumerate(sprays):
        length *= (0.88, 1.0, 1.10)[level]
        flat = unit(lean * np.array([1, 1, 0]) + around(turn) * 0.05)
        # The shoot bows: it leaves the stem outwards and turns up at the tip.
        lift = min(1.0, (1.20 - at[2]) / max(0.05, length * lean[2])) if lean[2] > 0 else 1.0
        path = [at + (lean * np.array([1, 1, max(0.2, lift)])) * length * s - UP * 0.10 * length * math.sin(math.pi * s)
                for s in np.linspace(0, 1, (3, 2, 2)[level])]
        wide = length * (0.74, 0.80, 0.86)[level]
        out = min(1.0, float(np.linalg.norm(path[-1][:2])) / 0.6)
        lush.ribbon(plant, "myrtle" if index % 3 else "myrtle_b", path, [wide * 0.9] + [wide] * (len(path) - 1),
                    np.cross(UP, flat) + UP * math.sin(turn) * 0.45, tone, mass, 0.25 + 0.35 * high + 0.4 * out, share=0.8,
                    twist=more.uniform(-0.6, 0.6), fold=0.03 if level == 0 else 0.0)


PLANTS = {
    "willow_lantern_a": (willow(11, 0.55), 7.4),
    "willow_lantern_b": (willow(29, 0.9), 7.4),
    "willow_pollard_a": (pollard, 3.6),
    "crowfoot_a": (crowfoot, 0.3),
    "iris_a": (iris, 1.2),
    "marigold_a": (marigold, 0.62),
    "arrowhead_a": (arrowhead, 1.1),
    "butterbur_a": (butterbur, 1.0),
    "myrtle_a": (myrtle, 1.35),
}


def main():
    wanted = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PLANTS)
    paint.build(LAYOUT).save(OUT / "textures/tree_stillmere_flora_leaves.png", optimize=True)
    for name in wanted:
        build, height = PLANTS[name]
        export(f"tree_{name}", OUT, LAYOUT, height, build)


if __name__ == "__main__":
    main()
