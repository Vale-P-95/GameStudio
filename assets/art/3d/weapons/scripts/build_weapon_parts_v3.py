"""Build Wren's modular weapon parts and grafts, v3 (no AI, no credits).

Usage: python build_weapon_parts_v3.py <out_dir> [name ...]   (Python with bpy, or blender -b -P)

Source: the approved weapon sheet
assets/art/concept/characters/wren/fantasy/wren_armi_fantasy.jpg and the whole-weapon models of
`hero/`. Same file names and grip origins as v2; what changes:
- modelled shapes at close-range quality: forged blades with a ground bevel, fuller and nicks,
  laid ropes, lapped leather, rivets, chain links;
- the parts carry no textures: weapon_kit.py writes UVs in metres and wear masks, and the
  materials of src/resources/weapons/surfaces/ (link_weapon_materials.py) dress them all;
- blades of the short families lead with their edge: it points to Blender +Z (Godot up), like
  the whole-weapon models, instead of lying flat;
- BindingSocket is scaled to the haft, so the same binding is tight on a pole and on a dagger.
Metres; Blender +Y is the weapon's forward axis (Godot -Z after the Y-up export)."""

import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402,F401  (first: it brings bmesh and mathutils)
from mathutils import Matrix, Vector  # noqa: E402
from weapon_kit import (  # noqa: E402
    Shape,
    aim,
    blade,
    box,
    export_part,
    grid,
    helix,
    join,
    lathe,
    pebble,
    ring_band,
    rivet,
    rope,
    shaft,
    solid,
    spike,
    spline,
    sweep,
    tassel,
    torus,
    turn,
    whipping,
    wrap,
)

TAU = 2 * math.pi
# Radius of the haft that a binding is modelled around; sockets scale it.
BOUND = 0.022
# Turns a blade drawn with its edge on +X so that the edge leads on +Z.
EDGE_UP = turn("Y", -90)
PARTS = {}


def part(fn):
    """Register a builder that returns (layers, sockets or None)."""
    PARTS[fn.__name__] = fn
    return fn


def sockets(head_y, bind_y, bound_r, graft_r, bind_at=(0.0, 0.0)):
    """Sockets of a haft: head, binding (scaled to the haft) and three grafts below it."""
    s = bound_r / BOUND
    at = Matrix.Translation((bind_at[0], bind_y, bind_at[1]))
    out = {
        "HeadSocket": Matrix.Translation((0, head_y, 0)),
        "BindingSocket": at @ Matrix.Diagonal((s, 1.0, s, 1.0)),
    }
    for i in range(3):
        a = math.radians(90 + 120 * i)
        c, d = math.cos(a), math.sin(a)
        # Each graft stands on the haft: its own Z points outwards.
        spin = Matrix.Rotation(a - math.pi / 2, 4, "Y").inverted()
        out["GraftSocket%d" % (i + 1)] = (
            Matrix.Translation((bind_at[0] + graft_r * c, bind_y - 0.04, bind_at[1] + graft_r * d))
            @ spin
        )
    return out


def line(*pairs):
    """Radius along Y from (y, r) pairs."""
    ys, rs = zip(*pairs)
    return lambda y: float(np.interp(y, ys, rs))


def grip_wrap(r, y0, y1, turns, thick=0.0022, cover=1.14):
    """Leather winding closed at both ends by cord. Returns (leather, cord)."""
    leather = wrap(y0, y1, r, turns, thick, cover)
    over = lambda y: r(y) + thick * 0.9  # noqa: E731
    cord = join(
        whipping(y0 - 0.004, y0 + 0.007, over, 0.0012),
        whipping(y1 - 0.007, y1 + 0.004, over, 0.0012),
    )
    return leather, cord


def cross_cord(r, y0, y1, turns, cord=0.0013):
    """Two cords crossing over a grip."""
    out = Shape()
    for way in (1, -1):
        pts, ups = helix(y0, y1, lambda y: r(y) + cord * (0.9 if way > 0 else 1.5), turns * way, 26)
        out.add(sweep(pts, cord, 7, up=ups))
    return out


def on_ring(count, r, y, make, phase=0.0):
    """Place `make(k)` around the axis, its +Y pointing outwards."""
    out = Shape()
    for k in range(count):
        a = TAU * k / count + phase
        d = Vector((math.cos(a), 0, math.sin(a)))
        out.add(make(k).moved(aim(d, d * r + Vector((0, y, 0)))))
    return out


# ================================================================ pole
@part
def haft_ash_pole():
    r = line((-0.735, 0.0225), (-0.2, 0.0245), (0.4, 0.0240), (1.0, 0.0222), (1.56, 0.0205))
    knots = [(-0.42, 1.0, 0.0012), (0.36, 4.0, 0.0016), (0.97, 2.4, 0.0012), (1.18, 5.2, 0.0010)]
    wood = shaft(r, -0.735, 1.555, knots=knots, seed=11)
    low, low_cord = grip_wrap(r, -0.17, 0.23, 11)
    high, high_cord = grip_wrap(r, 0.58, 0.83, 8)
    iron = Shape()
    outline = [(-0.0065, 1.30), (0.0, 1.283), (0.0065, 1.30), (0.0085, 1.40), (0.0085, 1.553), (-0.0085, 1.553), (-0.0085, 1.40)]
    for s in (1, -1):
        plate = solid(outline, 0.0032, 0.0008)
        iron.add(plate, Matrix.Translation((0, 0, s * 0.0218)))
        for y in (1.315, 1.375, 1.455):
            iron.add(rivet((0, y, s * 0.0232), (0, 0, s), 0.0036))
    iron.add(ring_band(1.545, 0.010, r(1.545), 0.0034))
    brass = lathe(
        [(0, -0.752), (0.020, -0.752), (0.0255, -0.746), (0.0265, -0.735), (0.0245, -0.729),
         (0.0245, -0.700), (0.0268, -0.696), (0.0268, -0.688), (0.0235, -0.685), (0.0215, -0.685)],
        32,
    )
    brass.add(rivet((0, -0.715, 0.0240), (0, 0, 1), 0.0030)).add(rivet((0, -0.715, -0.0240), (0, 0, -1), 0.0030))
    layers = [("ash", wood), ("leather", join(low, high)), ("cord", join(low_cord, high_cord)),
              ("iron", iron), ("brass", brass)]
    return layers, sockets(1.55, 1.40, 0.0255, 0.027)


@part
def haft_oak_pole():
    r = line((-0.54, 0.0255), (0.0, 0.0275), (0.7, 0.0268), (1.26, 0.0245))
    wood = shaft(r, -0.535, 1.255, knots=[(-0.33, 2.0, 0.0010), (0.46, 5.0, 0.0012), (0.93, 0.8, 0.0012)],
                 facets=8, wobble=0.0004, seed=23)
    low, low_cord = grip_wrap(r, -0.16, 0.21, 9, 0.0024)
    high, high_cord = grip_wrap(r, 0.54, 0.77, 6.5, 0.0024)
    butt = [(0.0, -0.555), (0.0190, -0.555), (0.0275, -0.545), (0.0290, -0.532), (0.0278, -0.522),
            (0.0278, -0.490), (0.0300, -0.485), (0.0300, -0.474), (0.0262, -0.470), (0.0240, -0.470)]
    iron = lathe(butt, 32)
    iron.add(spike(0.070, 0.0135), Matrix.Translation((0, -0.552, 0)) @ Matrix.Rotation(math.pi, 4, "X"))
    iron.add(ring_band(1.045, 0.011, 0.0245, 0.0032, rivets=4))
    iron.add(ring_band(1.238, 0.014, 0.0238, 0.0034, rivets=4))
    layers = [("oak", wood), ("leather", join(low, high)), ("cord", join(low_cord, high_cord)), ("iron", iron)]
    return layers, sockets(1.25, 1.10, 0.0262, 0.028)


@part
def haft_reed_bundle():
    rng = random.Random(4)
    reeds = Shape()
    for k in range(8):
        a = TAU / 7 * k
        d = 0.0145 if k < 7 else 0.0
        y0, y1 = -0.6 + rng.uniform(-0.02, 0.012), 1.3 - rng.uniform(0.0, 0.02)
        nodes = sorted(rng.uniform(y0 + 0.1, y1 - 0.1) for _ in range(6))
        prof = [(0.0055, y0 + 0.004), (0.0078, y0)]
        for y in nodes:
            prof += [(0.0078, y - 0.006), (0.0092, y - 0.0012), (0.0074, y), (0.0090, y + 0.0014), (0.0078, y + 0.006)]
        prof += [(0.0076, y1), (0.0055, y1 - 0.004)]
        reeds.add(lathe(prof, 12, 0.0), Matrix.Translation((d * math.cos(a), 0, d * math.sin(a))))
    hold = lambda y: 0.0222  # noqa: E731
    hemp = Shape()
    for y, turns in ((-0.36, 6), (0.33, 5), (0.76, 6), (1.13, 6)):
        pts, _ = helix(y, y + turns * 0.0068, 0.0248, turns, 20, rng.uniform(0, 6))
        hemp.add(rope(pts, 0.0034))
    grip, cord = grip_wrap(hold, -0.15, 0.20, 9, 0.0024)
    caps = join(ring_band(-0.545, 0.010, 0.0222, 0.0026), ring_band(1.282, 0.014, 0.0222, 0.0028))
    layers = [("reed", reeds), ("hemp", hemp), ("leather", grip), ("cord", cord), ("iron", caps)]
    return layers, sockets(1.3, 1.18, 0.0232, 0.026)


def pole_socket(length, r, pins=True):
    """Forged cone that takes the shaft: rolled lip, long body, pin through."""
    prof = [(r - 0.004, 0.004), (r - 0.001, 0.0), (r + 0.0035, 0.001), (r + 0.0045, 0.006),
            (r + 0.0020, 0.011), (r + 0.0008, length * 0.45), (r * 0.78, length * 0.86),
            (r * 0.84, length * 0.90), (r * 0.84, length * 0.96), (r * 0.66, length), (0.0, length)]
    out = lathe(prof, 32)
    if pins:
        for s in (1, -1):
            out.add(rivet((0, length * 0.28, s * (r + 0.0008)), (0, 0, s), 0.0048))
    return out


@part
def head_iron_cap():
    iron = pole_socket(0.115, 0.024)
    iron.add(lathe([(0.0, 0.108), (0.0135, 0.110), (0.0205, 0.118), (0.0215, 0.126), (0.0205, 0.134),
                    (0.0135, 0.142), (0.0, 0.143)], 32))
    iron.add(spike(0.175, 0.0135), Matrix.Translation((0, 0.137, 0)))
    return [("iron", iron)], None


@part
def head_billhook():
    iron = pole_socket(0.125, 0.024)
    iron.add(solid([(-0.018, 0.105), (0.020, 0.105), (0.028, 0.150), (-0.022, 0.150)], 0.013, 0.003))
    back = [(0.026, 0.12), (0.040, 0.22), (0.047, 0.34), (0.036, 0.46), (-0.004, 0.555), (-0.062, 0.588), (-0.116, 0.562)]
    inner = [(-0.024, 0.12), (-0.022, 0.22), (-0.018, 0.34), (-0.026, 0.43), (-0.050, 0.498), (-0.082, 0.532), (-0.116, 0.562)]
    big = blade(back, inner, 0.0115, 0.32, (0.10, 0.62, 0.0022), 110, seed=5)
    beak = blade([(0.034, 0.300), (0.066, 0.312), (0.098, 0.345)], [(0.034, 0.250), (0.074, 0.272), (0.098, 0.345)],
                 0.0100, 0.34, None, 34, nicks=1, seed=6)
    return [("iron", iron.add(big).add(beak))], None


@part
def head_pitchfork():
    iron = pole_socket(0.10, 0.022)
    yoke = spline([(-0.088, 0.128, 0), (-0.070, 0.107, 0), (-0.034, 0.103, 0), (0.0, 0.100, 0),
                   (0.034, 0.103, 0), (0.070, 0.107, 0), (0.088, 0.128, 0)], 40)
    flat = [(s * 0.0072, h * 0.0088) for s, h in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6))]
    iron.add(sweep(yoke, 1.0, section=flat))
    for x, base in ((-0.088, 0.122), (0.0, 0.100), (0.088, 0.122)):
        s = x / 0.088
        path = spline([(x, base, 0), (x * 1.06, base + 0.10, -0.006), (x * 1.13, base + 0.20, -0.004), (x * 1.2, 0.41, 0.012)], 26)
        square = [(p[0] * 0.92, p[1] * 0.80) for p in flat]
        tine = sweep(path, lambda f: 1.0 - 0.10 * f - 0.88 * max(0.0, f - 0.55) ** 1.3 / 0.45**1.3, section=square)
        tine.ground = [max(0.0, min(1.0, (v[1] - 0.345) * 40)) for v in tine.verts]
        iron.add(tine)
        if s:
            iron.add(ring_band(0, 0.006, 0.0082, 0.0022, 18), Matrix.Translation((x * 1.01, base + 0.018, 0)))
    iron.add(box((0, 0.112, 0), (0.034, 0.030, 0.021), 0.004))
    for x in (-0.010, 0.010):
        iron.add(rivet((x, 0.112, 0.0103), (0, 0, 1), 0.0036)).add(rivet((x, 0.112, -0.0103), (0, 0, -1), 0.0036))
    return [("iron", iron)], None


# ================================================================ blade
def crossguard(y, half, droop=0.006):
    """Forged guard with scrolled ends, drawn on X."""
    path = [(-half, y + droop, 0), (-half * 0.6, y + droop * 0.3, 0), (0, y, 0), (half * 0.6, y + droop * 0.3, 0), (half, y + droop, 0)]
    oval = [(math.sin(TAU * k / 14) * 0.0068, math.cos(TAU * k / 14) * 0.0088) for k in range(14)]
    out = sweep(spline(path, 36), lambda f: 1.0 - 0.30 * abs(2 * f - 1) ** 1.5, section=oval)
    for s in (-1, 1):
        scroll = []
        for k in range(26):
            a = k / 25 * TAU * 1.15
            rr = 0.0115 * (1 - 0.62 * k / 25)
            scroll.append((s * (half + rr * math.sin(a)), y + droop + 0.0115 - rr * math.cos(a), 0))
        out.add(sweep(scroll, lambda f: 0.0056 * (1 - 0.35 * f), 12))
    out.add(box((0, y, 0), (0.034, 0.024, 0.026), 0.004, 3))
    out.add(solid([(-0.012, y + 0.010), (0.012, y + 0.010), (0.006, y + 0.034), (0, y + 0.046), (-0.006, y + 0.034)], 0.0145, 0.003))
    for s in (1, -1):
        out.add(rivet((0, y, s * 0.0128), (0, 0, s), 0.0046))
    return out


@part
def head_reed_knife():
    spine = [(-0.020, 0.02), (-0.021, 0.16), (-0.019, 0.32), (-0.012, 0.47), (-0.004, 0.545), (0.004, 0.615)]
    edge = [(0.022, 0.02), (0.028, 0.16), (0.036, 0.32), (0.045, 0.46), (0.043, 0.535), (0.004, 0.615)]
    steel = blade(spine, edge, 0.0095, 0.36, (0.08, 0.66, 0.0020), 120, seed=8)
    return [("steel", steel.moved(EDGE_UP)), ("iron", crossguard(0.014, 0.068).moved(EDGE_UP))], None


@part
def head_sickle():
    back, inner = [], []
    for i in range(9):
        a = math.radians(-14 + i * 24)
        back.append((0.150 - 0.170 * math.cos(a), 0.085 + 0.170 * math.sin(a) + 0.012 * i / 8))
        k = i / 8
        inner.append((0.150 - (0.124 + 0.044 * k**2) * math.cos(a), 0.085 + (0.124 + 0.046 * k**2) * math.sin(a) + 0.012 * k))
    inner[-1] = back[-1]
    steel = blade(back, inner, 0.0085, 0.36, None, 120, taper=0.5, seed=9)
    iron = lathe([(0.0165, 0.002), (0.018, 0.0), (0.0215, 0.001), (0.0225, 0.008), (0.0205, 0.013),
                  (0.0185, 0.018), (0.0150, 0.050), (0.0165, 0.054), (0.0165, 0.061), (0.0100, 0.066), (0, 0.066)], 30)
    iron.add(box((-0.006, 0.066, 0), (0.026, 0.040, 0.0125), 0.003))
    for y in (0.058, 0.076):
        for s in (1, -1):
            iron.add(rivet((-0.006, y, s * 0.0062), (0, 0, s), 0.0036))
    return [("steel", steel.moved(EDGE_UP)), ("iron", iron.moved(EDGE_UP))], None


@part
def head_serpent_blade():
    spine, edge = [], []
    for i in range(12):
        f = i / 11
        y = 0.02 + 0.615 * f
        sway = 0.010 * math.sin(f * TAU * 1.6) - 0.030 * f**2.2
        wide = 0.0225 * (1 - 0.35 * f)
        spine.append((sway - wide, y))
        edge.append((sway + wide * 1.15, y))
    tip = (-0.048, 0.652)
    steel = blade(spine[:-1] + [(-0.052, 0.612), tip], edge[:-1] + [(-0.022, 0.608), tip], 0.0095, 0.34,
                  (0.07, 0.70, 0.0020), 130, seed=10)
    fins = Shape()
    for i in range(3, 10):
        x, y = spine[i]
        fins.add(blade([(x + 0.004, y - 0.022), (x - 0.007, y - 0.004), (x - 0.013, y + 0.012)],
                       [(x + 0.004, y + 0.012), (x - 0.004, y + 0.012), (x - 0.013, y + 0.012)], 0.0062, 0.3, None, 12, nicks=0))
    return [("serpent", steel.add(fins).moved(EDGE_UP)), ("iron", crossguard(0.014, 0.076).moved(EDGE_UP))], None


@part
def haft_short_oak():
    r = line((-0.112, 0.0165), (-0.05, 0.0178), (0.0, 0.0186), (0.07, 0.0172), (0.12, 0.0170), (0.24, 0.0182))
    wood = shaft(r, -0.110, 0.238, step=0.012, wobble=0.0004, knots=[(0.17, 1.2, 0.0012)], seed=31)
    leather, cord = grip_wrap(r, -0.098, 0.100, 8, 0.0020)
    cord.add(cross_cord(lambda y: r(y) + 0.0022, -0.088, 0.090, 2.5))
    iron = lathe([(0, -0.0085), (0.0235, -0.0085), (0.0295, -0.0065), (0.0320, -0.002), (0.0320, 0.002),
                  (0.0295, 0.0065), (0.0235, 0.0085), (0.0220, 0.0070), (0.0, 0.0070)], 44)
    disc = Matrix.Translation((0, -0.138, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    iron = iron.moved(disc)
    iron.add(lathe([(0.012, -0.116), (0.0175, -0.114), (0.0205, -0.108), (0.0200, -0.100), (0.0165, -0.098)], 28))
    iron.add(ring_band(0.224, 0.014, 0.0176, 0.0030, rivets=2))
    brass = Shape()
    for s in (1, -1):
        for side in (1, -1):
            leaf = solid([(0.0, -0.1465), (side * 0.0125, -0.1445), (side * 0.0125, -0.1300), (0.0, -0.1320)][:: side], 0.0022, 0.0006)
            brass.add(leaf, Matrix.Translation((0, 0, s * 0.0085)) @ turn("Y", side * s * 9))
            for k in range(3):
                y = -0.1345 - 0.003 * k
                brass.add(box((side * 0.0065, y, s * 0.0102), (0.0085, 0.0008, 0.0008), 0.0))
        brass.add(torus((0, -0.138, s * 0.0084), 0.0215, 0.0012, "Z", 40, 8))
    brass.add(rivet((0, -0.1705, 0), (0, -1, 0), 0.0050))
    layers = [("oak", wood), ("oxblood", leather), ("cord", cord), ("iron", iron), ("brass", brass)]
    return layers, sockets(0.24, 0.0, 0.0212, 0.0215)


@part
def haft_bone_grip():
    prof = [(0, -0.1290), (0.0085, -0.1285), (0.0175, -0.1230), (0.0212, -0.1130), (0.0205, -0.1010),
            (0.0168, -0.0890), (0.0160, -0.0700), (0.0176, -0.0350), (0.0184, 0.0), (0.0172, 0.0500),
            (0.0160, 0.0900), (0.0166, 0.1160), (0.0, 0.1160)]
    bone = lathe(prof, 32, 0.003, 0.90, wobble=0.0004)
    for s in (1, -1):
        lump = pebble((s * 0.0105, -0.1175, 0), (0.0120, 0.0130, 0.0150), 40 + s, 0.05, 3)
        bone.add(lump)
    r = line((-0.09, 0.0166), (0.0, 0.0184), (0.09, 0.0160))
    cord = join(*[whipping(y - 0.008, y + 0.008, r, 0.0011) for y in (-0.066, 0.078)])
    cord.add(cross_cord(r, -0.058, 0.070, 3))
    brass = lathe([(0.0145, 0.104), (0.0180, 0.104), (0.0195, 0.106), (0.0185, 0.109), (0.0225, 0.1115), (0.0268, 0.1135),
                   (0.0275, 0.1165), (0.0268, 0.1195), (0.0200, 0.1215), (0.0, 0.1215)], 36)
    brass.add(torus((0, -0.1345, 0), 0.0050, 0.0013, "Z", 22, 8))
    silk = tassel((0, -0.1385, 0), 0.050, 0.0080)
    return [("bone", bone), ("cord", cord), ("silk", silk), ("brass", brass)], sockets(0.12, 0.0, 0.0188, 0.019)


# ================================================================ twin
def small_guard():
    path = [(-0.029, 0.010, 0), (-0.016, 0.0065, 0), (0, 0.006, 0), (0.016, 0.0065, 0), (0.029, 0.010, 0)]
    oval = [(math.sin(TAU * k / 12) * 0.0068, math.cos(TAU * k / 12) * 0.0046) for k in range(12)]
    out = sweep(spline(path, 24), 1.0, section=oval)
    for s in (-1, 1):
        out.add(pebble((s * 0.031, 0.0105, 0), (0.0064, 0.0064, 0.0068), 3, 0.0, 3))
    out.add(lathe([(0, -0.001), (0.0150, 0.0), (0.0170, 0.004), (0.0150, 0.0115), (0.0105, 0.0145), (0.0100, 0.019), (0, 0.0195)], 28))
    return out


@part
def head_binder_awl():
    prof = [(0.0, 0.010), (0.0078, 0.012), (0.0074, 0.045), (0.0060, 0.110), (0.0040, 0.175), (0.0018, 0.222), (0.0, 0.237)]
    steel = lathe(prof, 16, 0.0, facets=4)
    steel.ground = [max(0.0, min(1.0, (v[1] - 0.12) * 14)) for v in steel.verts]
    return [("steel", steel.moved(EDGE_UP)), ("brass", small_guard().moved(EDGE_UP))], None


@part
def head_needle_cutter():
    spine = [(-0.011, 0.014), (-0.0145, 0.060), (-0.0155, 0.120), (-0.010, 0.185), (0.002, 0.242)]
    edge = [(0.012, 0.014), (0.0185, 0.060), (0.0225, 0.120), (0.0185, 0.185), (0.002, 0.242)]
    steel = blade(spine, edge, 0.0070, 0.42, (0.10, 0.60, 0.0013), 80, nicks=3, seed=14)
    # The thread catch: a small hook filed out of the back.
    steel.add(blade([(-0.010, 0.050), (-0.020, 0.060), (-0.026, 0.080)], [(-0.012, 0.072), (-0.018, 0.071), (-0.026, 0.080)],
                    0.0050, 0.4, None, 16, nicks=0))
    return [("steel", steel.moved(EDGE_UP)), ("brass", small_guard().moved(EDGE_UP))], None


# ================================================================ maul
@part
def head_binder_mallet():
    oak = Shape()
    # Three staves with a hair of play between them, as in a split beam.
    for y, h in ((0.0405, 0.035), (0.0765, 0.035), (0.1125, 0.035)):
        oak.add(box((0, y, 0), (0.200, h, 0.108), 0.0022, 2))
    oak.uvs = [[(v, u) for u, v in uv] for uv in oak.uvs]
    oak.add(box((0, 0.136, 0), (0.034, 0.018, 0.026), 0.003))
    iron = Shape()
    for s in (-1, 1):
        cap = box((s * 0.092, 0.0765, 0), (0.044, 0.124, 0.122), 0.007, 3)
        iron.add(cap)
        iron.add(box((s * 0.113, 0.0765, 0), (0.010, 0.104, 0.102), 0.004, 3))
        for side in (1, -1):
            for y in (0.046, 0.107):
                iron.add(spike(0.0065, 0.0075).moved(aim((0, 0, side), (s * 0.092, y, side * 0.0600))))
        for z in (-0.030, 0.030):
            iron.add(spike(0.0065, 0.0075).moved(aim((0, 1, 0), (s * 0.092, 0.1375, z))))
    iron.add(lathe([(0.0225, 0.0), (0.0330, 0.0), (0.0350, 0.004), (0.0330, 0.010), (0.0310, 0.020), (0.0380, 0.0245), (0.0, 0.0245)], 32))
    gold = Shape()
    for side in (1, -1):
        mark = [(-0.030, 0.066, 0), (-0.012, 0.094, 0), (0.0, 0.080, 0), (0.014, 0.068, 0), (0.034, 0.092, 0)]
        pts = [(x, y, side * 0.0541) for x, y, _ in spline(mark, 30)]
        gold.add(sweep(pts, lambda f: 0.0014 * math.sin(math.pi * min(max(f, 0.06), 0.94)) ** 0.5, 6))
    return [("oak", oak), ("iron", iron), ("gold", gold)], None


@part
def head_paper_pestle():
    r = line((0.0, 0.030), (0.06, 0.040), (0.16, 0.054), (0.245, 0.0605), (0.27, 0.058))
    wood = Shape()
    count = 10
    for k in range(count):
        a0, a1 = TAU * (k + 0.035) / count, TAU * (k + 0.965) / count
        rows, uvs = [], []
        for y in np.linspace(0.004, 0.268, 18):
            row = []
            for t in np.linspace(0, 1, 7):
                a = a0 + (a1 - a0) * t
                lift = 0.0016 * math.sin(math.pi * t) ** 0.4
                row.append(((r(y) + lift) * math.cos(a), y, (r(y) + lift) * math.sin(a)))
            rows.append([(p[0] * 0.90, p[1], p[2] * 0.90) for p in (row[0],)] + row + [(row[-1][0] * 0.90, row[-1][1], row[-1][2] * 0.90)])
            uvs.append([(k * 0.13 + 0.006 * i, y) for i in range(10)])
        wood.add(grid(rows, uvs, ring=True))
    wood.add(lathe([(0, 0.262), (0.052, 0.264), (0.0555, 0.268), (0.050, 0.277), (0.030, 0.283), (0, 0.285)], 32))
    iron = lathe([(0, -0.001), (0.0290, -0.001), (0.0335, 0.003), (0.0345, 0.012), (0.0325, 0.018), (0.028, 0.018)], 32)
    for y, half in ((0.062, 0.009), (0.150, 0.009), (0.243, 0.013)):
        iron.add(ring_band(y, half, r(y) - 0.0002, 0.0042, 40, rivets=10 if y > 0.2 else 5))
    iron.add(on_ring(5, 0.0585, 0.197, lambda k: rivet((0, 0, 0), (0, 1, 0), 0.0088, 0.75), 0.3))
    for k in range(5):
        a = TAU * k / 5
        iron.add(rivet((0.032 * math.cos(a), 0.279, 0.032 * math.sin(a)), (0.2 * math.cos(a), 1, 0.2 * math.sin(a)), 0.0085, 0.7))
    return [("redwood", wood), ("iron", iron)], None


# ================================================================ flail
def eye(y, r=0.0105, thick=0.0034):
    return torus((0, y, 0), r, thick, "Z", 26, 10)


@part
def head_threshing_bar():
    r = line((0.03, 0.0275), (0.10, 0.0305), (0.30, 0.0335), (0.342, 0.0320))
    wood = shaft(r, 0.028, 0.342, step=0.012, seg=28, wobble=0.0009, knots=[(0.15, 2.0, 0.0018), (0.24, 5.0, 0.0015)], seed=51)
    iron = eye(0.010)
    iron.add(lathe([(0, 0.018), (0.010, 0.019), (0.0270, 0.024), (0.0320, 0.031), (0.0325, 0.066), (0.0350, 0.069),
                    (0.0350, 0.077), (0.0300, 0.080), (0.0280, 0.080)], 36))
    iron.add(ring_band(0.196, 0.008, r(0.196), 0.0032, 34))
    iron.add(ring_band(0.330, 0.010, r(0.330) - 0.0006, 0.0034, 34, rivets=4))
    for y, phase in ((0.115, 0.0), (0.156, 0.52), (0.236, 0.0), (0.284, 0.52)):
        iron.add(on_ring(6, r(y) - 0.0015, y, lambda k: join(spike(0.0175, 0.0076), lathe([(0.0, 0.0022), (0.0088, 0.0020), (0.0100, 0.0), (0.0090, -0.002)][::-1], 16, 0.0006)), phase))
    return [("oak", wood), ("iron", iron)], None


@part
def head_chain_weight():
    iron = eye(0.008)
    ball = [(0.047 * math.sin(math.pi * k / 24), 0.070 - 0.047 * math.cos(math.pi * k / 24)) for k in range(25)]
    ball[0], ball[-1] = (0.0, 0.023), (0.0, 0.117)
    iron.add(lathe(ball, 40, 0.0, wobble=0.0005))
    iron.add(lathe([(0.0, 0.017), (0.0115, 0.017), (0.0150, 0.020), (0.0165, 0.026), (0.0145, 0.029)], 28))
    iron.add(ring_band(0.070, 0.0075, 0.0468, 0.0026, 44))
    points = [(0, 1, 0)]
    for k in range(6):
        points.append((math.cos(TAU * k / 6), 0.0, math.sin(TAU * k / 6)))
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        points.append((0.72 * math.cos(a), 0.70, 0.72 * math.sin(a)))
        points.append((0.72 * math.cos(a), -0.62, 0.72 * math.sin(a)))
    for p in points:
        d = Vector(p).normalized()
        iron.add(join(lathe([(0.0125, -0.003), (0.0125, 0.0015), (0.0095, 0.0040), (0, 0.0040)], 18, 0.0008), spike(0.034, 0.0094)).moved(aim(d, Vector((0, 0.070, 0)) + d * 0.0462)))
    return [("iron", iron)], None


def link(at, side, big=0.0098, thick=0.0031, stretch=1.62):
    return torus((0, 0, 0), big, thick, "Z", 24, 9, stretch).moved(Matrix.Translation(at) @ Matrix.Rotation(side, 4, "Y"))


@part
def haft_iron_chain():
    r = line((-0.11, 0.0205), (0.0, 0.0188), (0.14, 0.0172), (0.30, 0.0180), (0.35, 0.0192))
    wood = shaft(r, -0.112, 0.345, step=0.014, knots=[(0.17, 3.6, 0.0014)], wobble=0.0005, seed=61)
    leather, cord = grip_wrap(r, -0.092, 0.092, 8, 0.0021)
    iron = lathe([(0, -0.1210), (0.0150, -0.1205), (0.0225, -0.1160), (0.0238, -0.1080), (0.0222, -0.0990), (0.0195, -0.0980)], 30)
    iron.add(ring_band(0.205, 0.009, r(0.205), 0.0028, 28, rivets=2))
    iron.add(lathe([(0.0190, 0.296), (0.0212, 0.296), (0.0225, 0.300), (0.0210, 0.305), (0.0212, 0.340), (0.0228, 0.344),
                    (0.0215, 0.351), (0.0120, 0.356), (0.0, 0.357)], 30))
    for s in (1, -1):
        iron.add(rivet((s * 0.0212, 0.322, 0), (s, 0, 0), 0.0045))
    iron.add(eye(0.364, 0.0092, 0.0034))
    n = 9
    for k in range(n):
        y = 0.388 + k * (0.600 - 0.388) / (n - 1) - 0.004
        iron.add(link((0.0012 * math.sin(k * 2.0), y, 0), math.pi / 2 * ((k + 1) % 2) + 0.18 * math.sin(k * 1.7)))
    return [("oak", wood), ("leather", leather), ("cord", cord), ("iron", iron)], sockets(0.60, 0.25, 0.0192, 0.0195)


@part
def haft_hemp_rope():
    r = line((-0.11, 0.0205), (0.0, 0.0188), (0.12, 0.0172), (0.30, 0.0176))
    wood = shaft(r, -0.112, 0.300, step=0.014, knots=[(0.15, 1.0, 0.0014)], wobble=0.0005, seed=71)
    pts, _ = helix(-0.090, 0.090, lambda y: r(y) + 0.0024, 26, 16)
    hemp = rope(pts, 0.0033)
    # A coil hanging from the haft, tied by a few turns.
    coil = []
    rng = random.Random(9)
    for i in range(6 * 34 + 1):
        a = TAU * i / 34
        lap = i / 34
        coil.append((0.024 + (0.050 + 0.0012 * lap) * math.cos(a), 0.158 + 0.0066 * (lap % 3) - 0.003, -0.030 + (0.050 + 0.0016 * math.sin(lap * 5)) * math.sin(a)))
    hemp.add(rope(coil, 0.0043, pitch=0.034))
    tie, _ = helix(0.150, 0.178, lambda y: r(y) + 0.0032, 4, 18)
    hemp.add(rope(tie, 0.0034))
    end = spline([(0.074, 0.166, -0.030), (0.086, 0.130, -0.026), (0.080, 0.092, -0.012), (0.084, 0.064, -0.006)], 14)
    hemp.add(rope(end, 0.0043, pitch=0.034))
    for k in range(9):
        a = rng.uniform(0, TAU)
        hemp.add(sweep([(0.084, 0.066, -0.006), (0.084 + 0.004 * math.cos(a), 0.050, -0.006 + 0.004 * math.sin(a)),
                        (0.084 + 0.008 * math.cos(a), 0.038, -0.006 + 0.008 * math.sin(a))], lambda f: 0.0011 * (1 - 0.6 * f), 5))
    iron = join(ring_band(-0.104, 0.008, 0.0205, 0.0026), ring_band(0.288, 0.012, 0.0176, 0.0030, rivets=2))
    return [("ash", wood), ("hemp", hemp), ("iron", iron)], sockets(0.30, 0.245, 0.0190, 0.0195)


# ================================================================ hook
@part
def head_harpoon():
    iron = lathe([(0.0150, 0.002), (0.0165, 0.0), (0.0205, 0.001), (0.0212, 0.007), (0.0188, 0.012), (0.0175, 0.040),
                  (0.0120, 0.062), (0.0135, 0.066), (0.0135, 0.073), (0.0092, 0.077), (0.0078, 0.120), (0.0072, 0.175), (0.0, 0.176)], 28)
    for s in (1, -1):
        iron.add(rivet((0, 0.026, s * 0.0182), (0, 0, s), 0.0040))
    head = blade([(-0.0085, 0.160), (-0.0200, 0.190), (-0.0150, 0.235), (0.0, 0.292)],
                 [(0.0085, 0.160), (0.0200, 0.190), (0.0150, 0.235), (0.0, 0.292)], 0.0125, 0.34, None, 50, double=True, taper=0.35, nicks=0)
    iron.add(head)
    for s in (1, -1):
        barb = blade([(s * 0.0060, 0.214), (s * 0.0230, 0.186), (s * 0.0360, 0.150)], [(s * 0.0060, 0.182), (s * 0.0190, 0.172), (s * 0.0360, 0.150)],
                     0.0085, 0.34, None, 26, double=True, taper=0.3, nicks=0)
        iron.add(barb)
    hook = spline([(0.004, 0.084, 0), (0.024, 0.082, 0), (0.046, 0.094, 0), (0.054, 0.118, 0), (0.044, 0.138, 0), (0.030, 0.140, 0)], 30)
    iron.add(sweep(hook, lambda f: 0.0052 * (1 - 0.72 * max(0, f - 0.55) / 0.45), 12))
    cord, _ = helix(0.078, 0.100, 0.0112, 4, 18)
    hemp = rope(cord, 0.0028).add(torus((0, 0.018, 0), 0.0225, 0.0030, "Y"))
    return [("iron", iron), ("hemp", hemp)], None


@part
def head_grapnel():
    iron = lathe([(0, 0.0), (0.0125, 0.001), (0.0150, 0.005), (0.0150, 0.013), (0.0112, 0.018), (0.0102, 0.080), (0.0125, 0.084),
                  (0.0125, 0.090), (0.0102, 0.094), (0.0105, 0.140), (0.0175, 0.146), (0.0190, 0.155), (0.0170, 0.164), (0.0085, 0.171), (0.0, 0.172)], 28)
    iron.add(eye(-0.010, 0.0120, 0.0036))
    square = [(-0.0058, -0.0040), (-0.0040, -0.0056), (0.0040, -0.0056), (0.0058, -0.0040), (0.0058, 0.0040), (0.0040, 0.0056), (-0.0040, 0.0056), (-0.0058, 0.0040)]
    for k in range(4):
        a = math.radians(90 * k + 45)
        c, s = math.cos(a), math.sin(a)
        path = [(r0 * c, y, r0 * s) for r0, y in ((0.010, 0.150), (0.024, 0.178), (0.046, 0.194), (0.066, 0.182), (0.074, 0.152), (0.069, 0.116))]
        claw = sweep(spline(path, 34), lambda f: 1.0 - 0.94 * max(0.0, f - 0.50) ** 1.4 / 0.5**1.4, section=square)
        n = len(square)
        claw.ground = [max(0.0, min(1.0, (i // n - 27) / 4)) for i in range(len(claw.verts))]
        iron.add(claw)
    cord, _ = helix(0.024, 0.074, 0.0122, 9, 18)
    return [("iron", iron), ("hemp", rope(cord, 0.0028))], None


# ================================================================ sling
@part
def haft_leather_strap():
    rows, uvs = [], []
    steps, across = 26, 15
    for side in (0.0, -0.0026):
        for j in range(steps + 1) if side == 0.0 else range(steps, -1, -1):
            f = j / steps
            y = -0.120 + 0.100 * f
            half = 0.006 + 0.033 * math.sin(math.pi * f) ** 0.85
            row, uv = [], []
            for i in range(across):
                t = 2 * i / (across - 1) - 1
                cup = 0.016 * (math.sin(math.pi * f) ** 1.2) * (t * t - 1)
                row.append((half * t, y, cup + side + 0.004))
                uv.append((half * t, y + (0.2 if side else 0.0)))
            rows.append(row)
            uvs.append(uv)
    leather = grid(rows, uvs)
    # Close the rim between the two faces.
    top, n = steps + 1, across
    for i in (0, n - 1):
        for j in range(steps):
            a, b = j * n + i, (j + 1) * n + i
            c, d = (2 * top - 2 - j) * n + i, (2 * top - 1 - j) * n + i
            leather.faces.append([a, b, c, d])
            leather.uvs.append([(0, 0), (0, 0.004), (0.003, 0.004), (0.003, 0)])
    cord = Shape()
    for inset in (0.82,):
        for s in (-1, 1):
            for k in range(13):
                f0, f1 = 0.10 + k * 0.0625, 0.10 + k * 0.0625 + 0.040
                seam = []
                for f in (f0, (f0 + f1) / 2, f1):
                    half = (0.006 + 0.033 * math.sin(math.pi * f) ** 0.85) * inset
                    cup = 0.016 * (math.sin(math.pi * f) ** 1.2) * (inset**2 - 1)
                    seam.append((s * half, -0.120 + 0.100 * f, cup + 0.0045))
                cord.add(sweep(seam, 0.0009, 6))
    for side in (1, -1):
        path = [(side * 0.004, -0.022 if side > 0 else -0.118, 0.004)]
        if side > 0:
            path += [(0.030, 0.006, 0.006), (0.062, 0.040, 0.0), (0.050, 0.078, -0.006), (0.004, 0.084, 0.0), (-0.004, 0.074, 0.004)]
        else:
            path += [(-0.048, -0.104, 0.008), (-0.074, -0.052, 0.004), (-0.070, 0.020, -0.004), (-0.040, 0.064, -0.002), (0.004, 0.074, 0.006)]
        cord.add(rope(spline(path, 60), 0.0030, pitch=0.018))
    cord.add(torus((0, 0.079, 0.001), 0.0135, 0.0030, "Z"))
    tie, _ = helix(0.058, 0.072, 0.0068, 4, 16)
    cord.add(rope(tie, 0.0022).moved(Matrix.Translation((0.0, 0.0, 0.003))))
    return [("leather", leather), ("cord", cord)], sockets(-0.07, 0.030, 0.0072, 0.020, (0.0, 0.003))


@part
def head_river_stone():
    stones = join(pebble((0, 0, 0.004), (0.0245, 0.0175, 0.0165), 1), pebble((0.033, 0.004, 0.012), (0.0185, 0.0150, 0.0130), 2),
                  pebble((-0.026, -0.002, 0.018), (0.0140, 0.0150, 0.0120), 5))
    return [("stone", stones)], None


@part
def head_clay_shot():
    clay = Shape()
    for i, (x, z) in enumerate(((0, 0), (0.0305, 0.009), (-0.021, 0.024), (0.009, 0.032))):
        clay.add(pebble((x, 0, z), (0.0150, 0.0148, 0.0150), 20 + i, 0.03))
        spiral = []
        for k in range(40):
            a = k / 39 * TAU * 2.3
            rr = 0.0085 * (1 - 0.82 * k / 39)
            spiral.append((x + rr * math.cos(a), rr * math.sin(a), z + math.sqrt(max(0.0, 0.0152**2 - rr**2))))
        clay.add(sweep(spiral, 0.0011, 7))
    return [("clay", clay)], None


@part
def haft_forked_stick():
    r = line((-0.115, 0.0150), (-0.05, 0.0162), (0.0, 0.0160), (0.05, 0.0150))
    wood = shaft(r, -0.114, 0.062, step=0.010, wobble=0.0006, knots=[(0.035, 1.6, 0.0022)], seed=81)
    cord = Shape()
    for s in (-1, 1):
        path = spline([(0.0, 0.030, 0), (s * 0.018, 0.066, 0.001), (s * 0.042, 0.105, 0.002), (s * 0.054, 0.150, 0.0), (s * 0.0545, 0.170, 0.0)], 26)
        wood.add(sweep(path, lambda f: 0.0135 - 0.0022 * f + 0.0012 * math.sin(f * 17) * 0.4, 18))
        wood.add(pebble((s * 0.0545, 0.170, 0), (0.0112, 0.0070, 0.0112), 7, 0.04, 3))
        band, _ = helix(0.146, 0.158, 0.0124, 5, 18)
        cord.add(rope(band, 0.0018).moved(Matrix.Translation((s * 0.054, 0, 0))))
        pull = spline([(s * 0.0545, 0.152, -0.012), (s * 0.040, 0.150, -0.030), (s * 0.016, 0.146, -0.042)], 14)
        cord.add(rope(pull, 0.0021, pitch=0.013))
    leather, ends = grip_wrap(r, -0.098, 0.020, 6, 0.0021)
    cord.add(ends)
    pouch = pebble((0, 0.146, -0.046), (0.0195, 0.0125, 0.0045), 8, 0.03, 4)
    return [("ash", wood), ("leather", join(leather, pouch)), ("cord", cord)], sockets(0.16, 0.040, 0.0170, 0.0165)


# ================================================================ crossbow
def bolt(barbed):
    wood = lathe([(0.0, -0.298), (0.0036, -0.298), (0.0050, -0.294), (0.0050, 0.004), (0.0, 0.004)], 14, 0.0004)
    iron = lathe([(0.0, -0.012), (0.0056, -0.012), (0.0066, -0.009), (0.0060, 0.004), (0.0050, 0.012), (0.0, 0.0125)], 16, 0.0004)
    iron.add(spike(0.046, 0.0082), Matrix.Translation((0, 0.006, 0)))
    if barbed:
        for s in (1, -1):
            iron.add(blade([(s * 0.0030, 0.030), (s * 0.0110, 0.006), (s * 0.0205, -0.020)], [(s * 0.0030, 0.006), (s * 0.0085, -0.004), (s * 0.0205, -0.020)],
                           0.0042, 0.34, None, 18, double=True, nicks=0))
    feather = Shape()
    for k in range(3):
        a = TAU * k / 3
        feather.add(vane(0.068, 0.0125, 0.0042).moved(turn("Y", math.degrees(-a)) @ Matrix.Translation((0, -0.286, 0))))
    sinew = join(whipping(-0.292, -0.284, 0.0050, 0.0006), whipping(-0.222, -0.212, 0.0050, 0.0006), whipping(-0.026, -0.012, 0.0050, 0.0006))
    return [("ash", wood), ("iron", iron), ("feather", feather), ("sinew", sinew)], None


def vane(length, height, root, thick=0.0007, splits=(0.38, 0.71)):
    """Half feather standing on a shaft: barbs swept back, with a couple of splits."""
    out = Shape()
    for side in (thick / 2, -thick / 2):
        rows, uvs = [], []
        for j in range(25):
            f = j / 24
            h = height * min(1.0, (f / 0.16) ** 0.6) * (1 - f) ** 0.42 * 1.12
            for s in splits:
                h *= 1 - 0.32 * max(0.0, 1 - abs(f - s) / 0.03)
            y = f * length
            rows.append([(root + h * t, y - h * t * 0.45, side * (1 - 0.7 * t) + 0.0007 * math.sin(f * 30) * t) for t in (0, 0.25, 0.5, 0.75, 1.0)])
            uvs.append([(y * 1.0, h * t) for t in (0, 0.25, 0.5, 0.75, 1.0)])
        out.add(grid(rows if side > 0 else rows[::-1], uvs if side > 0 else uvs[::-1]))
    return out


@part
def head_hunting_bolt():
    return bolt(False)


@part
def head_barbed_bolt():
    return bolt(True)


def stock(wood_name, length, span, carved):
    """Crossbow tiller drawn from the side (Y forward, Z up), with bow, stirrup and trigger."""
    side = [(-0.142, -0.070), (-0.146, -0.030), (-0.120, -0.014), (-0.080, -0.006), (-0.040, 0.012), (0.0, 0.020), (0.05, 0.021),
            (length * 0.95, 0.021), (length * 0.95, -0.008), (0.24, -0.013), (0.10, -0.015), (0.045, -0.019), (0.0, -0.022), (-0.045, -0.038), (-0.095, -0.062)]
    wood = solid(side, 0.036, 0.0045, 3, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    # The outline is drawn with Y across the tiller: turn the grain along it.
    wood.uvs = [[(v, u) for u, v in uv] for uv in wood.uvs]
    groove = Shape()
    for s in (-1, 1):
        groove.add(box((s * 0.0062, length * 0.60, 0.0222), (0.0042, length * 0.62, 0.0036), 0.0010))
    wood.add(groove)
    if carved:
        for s in (-1, 1):
            for phase in (0.0, math.pi):
                pts = []
                for i in range(90):
                    f = i / 89
                    pts.append((s * 0.0182, -0.125 + 0.105 * f, -0.040 + 0.040 * f + 0.0085 * math.sin(f * TAU * 3.5 + phase)))
                wood.add(sweep(pts, 0.0014, 7))
    y0 = length * 0.86
    horn = Shape()
    flat = [(math.sin(TAU * k / 14) * 0.0068, math.cos(TAU * k / 14) * 0.0115) for k in range(14)]
    limb = [(x, y0 + 0.012 - 0.062 * abs(x / span) ** 2.0 + 0.012 * max(0, abs(x / span) - 0.8) * 5, 0.004) for x in np.linspace(-span, span, 61)]
    horn.add(sweep(limb, lambda f: 1.0 - 0.45 * abs(2 * f - 1), section=flat))
    iron = Shape()
    tip_y = limb[0][1]
    for s in (-1, 1):
        nock = lathe([(0.0, -0.012), (0.0070, -0.012), (0.0088, -0.008), (0.0076, 0.004), (0.0050, 0.012), (0.0066, 0.015), (0.0, 0.020)], 18, 0.0006)
        iron.add(nock.moved(aim((s, -0.16, 0), (s * (span - 0.004), tip_y, 0.004))))
    stirrup = [(-0.016, length * 0.93, 0.004), (-0.034, length * 0.955, 0.004), (-0.036, length * 0.99, 0.004), (-0.026, length + 0.038, 0.004),
               (0.026, length + 0.038, 0.004), (0.036, length * 0.99, 0.004), (0.034, length * 0.955, 0.004), (0.016, length * 0.93, 0.004)]
    iron.add(sweep(spline(stirrup, 60), 0.0046, 12))
    iron.add(box((0, length * 0.945, 0.0065), (0.041, 0.018, 0.034), 0.002))
    for s in (-1, 1):
        iron.add(solid([(-0.010, -0.007), (0.026, -0.009), (0.040, 0.0), (0.026, 0.009), (-0.010, 0.007)], 0.0026, 0.0007,
                       matrix=Matrix.Translation((s * 0.0186, 0.10, 0.004)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))))
        for y in (0.100, 0.126):
            iron.add(rivet((s * 0.0198, y, 0.004), (s, 0, 0), 0.0036))
    trigger = spline([(0, 0.060, -0.018), (0, 0.054, -0.036), (0, 0.036, -0.050), (0, 0.022, -0.052)], 18)
    iron.add(sweep(trigger, lambda f: 0.0036 * (1 - 0.3 * f), 10))
    guard = spline([(0, 0.098, -0.014), (0, 0.092, -0.046), (0, 0.060, -0.064), (0, 0.010, -0.062), (0, -0.020, -0.036), (0, -0.016, -0.026)], 34)
    iron.add(sweep(guard, 0.0030, 10))
    nut_y = length * 0.30
    iron.add(lathe([(0, -0.0085), (0.0118, -0.0085), (0.0125, -0.007), (0.0125, 0.007), (0.0118, 0.0085), (0, 0.0085)], 24).moved(
        Matrix.Translation((0, nut_y, 0.0190)) @ Matrix.Rotation(math.pi / 2, 4, "Z")))
    lash = Shape()
    for s in (1, -1):
        pts = []
        for i in range(5 * 22 + 1):
            a = TAU * i / 22
            pts.append((s * (0.006 + 0.0032 * i / 22) + 0.021 * math.cos(a) * 0.25, y0 + 0.010 + 0.0165 * math.sin(a), 0.004 + 0.0205 * math.cos(a)))
        lash.add(rope(pts, 0.0024))
    string = [(-span + 0.004, tip_y - 0.004, 0.006), (-0.013, nut_y + 0.018, 0.0275), (0, nut_y + 0.013, 0.0280), (0.013, nut_y + 0.018, 0.0275), (span - 0.004, tip_y - 0.004, 0.006)]
    dense = []
    for a, b in zip(string, string[1:]):
        for t in np.linspace(0, 1, 30, endpoint=False):
            dense.append(tuple(np.array(a) * (1 - t) + np.array(b) * t))
    dense.append(string[-1])
    sinew = rope(dense, 0.0019, pitch=0.016)
    for s in (-1, 1):
        sinew.add(whipping(-0.010, 0.010, 0.0084, 0.0011).moved(aim((s, -0.16, 0), (s * (span - 0.022), tip_y + 0.004, 0.004))))
    layers = [(wood_name, wood), ("horn", horn), ("iron", iron), ("hemp", lash), ("sinew", sinew)]
    return layers, sockets(length * 0.55, length * 0.70, 0.0265, 0.022, (0.0, 0.004))


@part
def haft_hunting_stock():
    return stock("oak", 0.62, 0.30, False)


@part
def haft_light_stock():
    return stock("linden", 0.52, 0.24, True)


# ================================================================ bindings (around BOUND)
@part
def binding_waxed_cord():
    cord = whipping(0.004, 0.092, BOUND, 0.0019)
    cord.add(whipping(0.036, 0.058, BOUND + 0.0034, 0.0017))
    return [("waxed", cord)], None


@part
def binding_leather_wrap():
    leather = wrap(-0.002, 0.092, BOUND, 5, 0.0026, 1.2)
    thong = Shape()
    pts, ups = helix(0.006, 0.084, BOUND + 0.0042, 2.5, 26)
    back, back_ups = helix(0.006, 0.084, BOUND + 0.0050, -2.5, 26)
    thong.add(sweep(pts, 1.0, section=[(s, h) for s, h in ((-0.002, 0), (-0.0018, 0.0012), (0.0018, 0.0012), (0.002, 0))], up=ups))
    thong.add(sweep(back, 1.0, section=[(s, h) for s, h in ((-0.002, 0), (-0.0018, 0.0012), (0.0018, 0.0012), (0.002, 0))], up=back_ups))
    knot = pebble((0, 0.084, BOUND + 0.0062), (0.0052, 0.0042, 0.0034), 4, 0.06, 3)
    for s in (1, -1):
        knot.add(sweep(spline([(0, 0.084, BOUND + 0.006), (s * 0.008, 0.074, BOUND + 0.007), (s * 0.011, 0.056, BOUND + 0.0048)], 10),
                       lambda f: 0.0015 * (1 - 0.3 * f), 7))
    return [("leather", leather), ("oxblood", thong.add(knot))], None


@part
def binding_glue_rope():
    pts, _ = helix(0.007, 0.075, BOUND + 0.0026, 10, 18)
    hemp = rope(pts, 0.0034)
    rng = random.Random(6)
    prof = [(BOUND - 0.001, 0.004), (BOUND + 0.0012, 0.0045)]
    prof += [(BOUND + 0.0031 + rng.uniform(-0.0003, 0.0005), y) for y in np.linspace(0.008, 0.074, 22)]
    prof += [(BOUND + 0.0012, 0.0775), (BOUND - 0.001, 0.0780)]
    glue = lathe(prof, 30, 0.0, wobble=0.00035)
    for a, y, l in ((0.6, 0.004, 0.016), (2.7, 0.006, 0.010), (4.6, 0.003, 0.022)):
        d = Vector((math.cos(a), 0, math.sin(a))) * (BOUND + 0.0012)
        drip = lathe([(0, -l), (0.0020, -l + 0.001), (0.0027, -l + 0.004), (0.0018, -l * 0.4), (0.0026, 0.004), (0, 0.006)], 12, 0.0)
        glue.add(drip, Matrix.Translation(d + Vector((0, y, 0))))
    return [("hemp", hemp), ("glue", glue)], None


@part
def binding_iron_bands():
    iron = Shape()
    for y in (0.012, 0.050, 0.088):
        iron.add(ring_band(y, 0.0085, BOUND, 0.0032, 34, rivets=3))
    for s in (1, -1):
        iron.add(solid([(-0.0055, 0.008), (0.0055, 0.008), (0.0055, 0.092), (-0.0055, 0.092)], 0.0026, 0.0007, matrix=Matrix.Translation((s * 0.0, 0, s * (BOUND + 0.0003)))))
    return [("iron", iron)], None


@part
def binding_tarred_hemp():
    pts, _ = helix(0.004, 0.094, BOUND + 0.0030, 12, 18)
    tar = rope(pts, 0.0040)
    over, _ = helix(0.034, 0.066, BOUND + 0.0092, 4, 18)
    return [("tarred", tar.add(rope(over, 0.0036)))], None


@part
def binding_sinew_twist():
    sinew = Shape()
    for way, lift, start in ((1, 0.0010, 0.0), (-1, 0.0021, 0.7), (1, 0.0030, 2.1)):
        pts, ups = helix(0.006, 0.086, BOUND + lift, way * 6, 24, start)
        sinew.add(sweep(pts, 0.0013, 7, up=ups))
    sinew.add(whipping(-0.001, 0.010, BOUND, 0.0013)).add(whipping(0.082, 0.093, BOUND, 0.0013))
    return [("sinew", sinew)], None


# ================================================================ grafts (Z points out of the haft)
TIE = 0.020


def tied(r=TIE, y=0.0, cord=0.0011, turns=4):
    """Cord that ties a graft: a circle of radius TIE through the socket, around the haft.
    Its layer is named Tie, and WeaponVisual scales it to the haft it lands on."""
    pts, ups = helix(y - turns * cord, y + turns * cord, r + cord, turns, 24)
    return sweep(pts, cord, 6, up=ups).moved(Matrix.Translation((0, 0, -r)))


OUT_Z = Matrix.Rotation(math.pi / 2, 4, "X")


def horn_shape(length, r, bend, ribs=0, seed=1, squash=0.9):
    """Curved horn, spine or tooth growing along +Z and leaning to +Y."""
    pts = spline([(0, 0, -0.004), (0, bend * 0.10, length * 0.33), (0, bend * 0.45, length * 0.68), (0, bend, length)], 40)
    ring = [(math.sin(TAU * k / 18) * r * squash, math.cos(TAU * k / 18) * r) for k in range(18)]
    return sweep(pts, lambda f: max(0.02, (1 - f) ** 0.72) * (1 + (0.05 * math.sin(f * ribs * TAU) * (1 - f) if ribs else 0)), section=ring)


@part
def graft_hodag_spine():
    spine = horn_shape(0.074, 0.0088, 0.012, 5)
    gum = pebble((0, 0, 0.001), (0.0125, 0.0135, 0.0052), 3, 0.10, 3)
    return [("spine", spine), ("hide", gum), ("cord", tied(), "Tie")], None


@part
def graft_kappa_gift():
    cup = lathe([(0, 0.003), (0.0095, 0.003), (0.0105, 0.0015), (0.0112, 0.005), (0.0160, 0.013), (0.0182, 0.022), (0.0186, 0.0245),
                 (0.0174, 0.0245), (0.0166, 0.021), (0.0140, 0.013), (0.0, 0.0085)], 40, 0.0007).moved(OUT_Z)
    water = lathe([(0, 0.0195), (0.0160, 0.0195), (0.0168, 0.0205), (0.010, 0.0201), (0, 0.0200)], 32, 0.0).moved(OUT_Z)
    cord = torus((0, 0, 0.0095), 0.0132, 0.0011, "Z", 34, 7)
    return [("celadon", cup), ("water", water), ("cord", cord), ("cord", tied(), "Tie")], None


@part
def graft_tarantasio_scale():
    faces = Shape()
    for side in (1, -1):
        rows, uvs = [], []
        for j in range(17):
            f = j / 16
            half = 0.0205 * math.sin(math.pi * min(1.0, 0.03 + 0.97 * f) ** 0.62) ** 0.7 if f < 1 else 0.0004
            row, uv = [], []
            for i in range(13):
                t = 2 * i / 12 - 1
                keel = 0.0052 * (1 - abs(t) ** 1.2) * math.sin(math.pi * (0.1 + 0.85 * f))
                ridge = 0.0005 * math.sin(f * 44)
                z = 0.0030 + 0.010 * f * f + keel + (0.0007 + ridge if side > 0 else -0.0014)
                row.append((half * t, -0.006 + 0.050 * f, z))
                uv.append((half * t, 0.05 * f))
            rows.append(row)
            uvs.append(uv)
        faces.add(grid(rows if side > 0 else rows[::-1], uvs if side > 0 else uvs[::-1]))
    return [("scale", faces), ("cord", tied(y=0.004), "Tie")], None


@part
def graft_lead_weight():
    lead = lathe([(0, -0.0175), (0.0085, -0.0175), (0.0112, -0.0150), (0.0112, -0.0060), (0.0096, -0.0045), (0.0096, 0.0045),
                  (0.0112, 0.0060), (0.0112, 0.0150), (0.0085, 0.0175), (0, 0.0175)], 8 * 4, 0.0010, facets=8, wobble=0.0004)
    lead = lead.moved(Matrix.Translation((0, 0, 0.0095)))
    return [("lead", lead), ("cord", tied(), "Tie"), ("cord", torus((0, -0.0012, 0.0095), 0.0104, 0.0012, "Y", 26, 7).add(torus((0, 0.0012, 0.0095), 0.0104, 0.0012, "Y", 26, 7)))], None


@part
def graft_heron_feather():
    def feather(length, lean, seed):
        out = Shape()
        for s in (1, -1):
            v = vane(length * 0.86, 0.0095, 0.0007, 0.0006, (0.30, 0.55, 0.78) if s > 0 else (0.42, 0.66))
            out.add(v, Matrix.Diagonal((s, 1, 1, 1)))
        out = out.moved(Matrix.Translation((0, length * 0.14, 0)))
        quill = sweep([(0, 0, 0), (0, length * 0.5, 0), (0, length * 0.96, 0)], lambda f: 0.0012 * (1 - 0.8 * f), 8)
        bend = Matrix.Translation((0, -0.002, 0.003)) @ Matrix.Rotation(math.radians(lean), 4, "Z") @ Matrix.Rotation(math.radians(14), 4, "X")
        return out.moved(bend), quill.moved(bend)

    a, qa = feather(0.105, 8, 1)
    b, qb = feather(0.082, -16, 2)
    return [("feather", a), ("greyfeather", b), ("bone", join(qa, qb)), ("cord", tied(y=0.004), "Tie")], None


@part
def graft_beeswax():
    wax = pebble((0, 0, 0.003), (0.0145, 0.0185, 0.0075), 11, 0.10)
    for x, y, l in ((-0.008, -0.012, 0.012), (0.006, -0.014, 0.018), (0.0, -0.012, 0.009)):
        wax.add(pebble((x, y - l * 0.4, 0.0028), (0.0030, l * 0.6, 0.0030), 5, 0.04, 3))
    comb = Shape()
    for x, y in ((-0.0062, 0.004), (0.0, 0.0076), (0.0062, 0.004), (0.0, 0.0004), (-0.0062, -0.0032), (0.0062, -0.0032)):
        comb.add(torus((x, y, 0.0100), 0.0030, 0.0008, "Z", 6, 6))
    return [("wax", wax.add(comb)), ("cord", tied(), "Tie")], None


@part
def graft_pitch():
    tar = pebble((0, 0, 0.002), (0.0155, 0.0170, 0.0070), 13, 0.16)
    for x, y, l in ((-0.007, -0.010, 0.016), (0.008, -0.009, 0.010), (0.001, -0.013, 0.022)):
        tar.add(pebble((x, y - l * 0.4, 0.0022), (0.0030, l * 0.62, 0.0029), 6, 0.05, 3))
    return [("pitch", tar)], None


@part
def graft_pike_tooth():
    teeth = Shape()
    for x, l, lean in ((0.0, 0.034, 0), (-0.0085, 0.024, -14), (0.0085, 0.022, 12)):
        teeth.add(horn_shape(l, 0.0046, 0.007, 0, squash=0.75), Matrix.Translation((x, 0, 0.001)) @ Matrix.Rotation(math.radians(lean), 4, "Y"))
    jaw = pebble((0, 0, 0.0005), (0.0160, 0.0070, 0.0048), 9, 0.10, 3)
    return [("tooth", teeth.add(jaw)), ("cord", tied(), "Tie")], None


@part
def graft_cedar_resin():
    resin = pebble((0, 0, 0.0075), (0.0095, 0.0115, 0.0095), 17, 0.09)
    resin.add(pebble((0.0075, -0.008, 0.0035), (0.0048, 0.0060, 0.0045), 18, 0.06, 3))
    bark = solid([(-0.014, -0.018), (-0.004, -0.021), (0.010, -0.017), (0.014, -0.004), (0.011, 0.012), (0.003, 0.019), (-0.010, 0.016), (-0.015, 0.002)], 0.0042, 0.0012)
    return [("resin", resin), ("bark", bark), ("cord", tied(y=0.012).add(tied(y=-0.014)), "Tie")], None


@part
def graft_copper_wire():
    pts, ups = helix(-0.024, 0.024, TIE + 0.0012, 11, 26)
    wire = sweep(pts, 0.0013, 8, up=ups)
    for s in (1, -1):
        curl = []
        for k in range(30):
            a = k / 29 * TAU * 1.6
            rr = 0.0068 * (1 - 0.72 * k / 29)
            curl.append((rr * math.cos(a) * s, s * 0.013 + rr * math.sin(a), TIE + 0.0032))
        wire.add(sweep(curl, 0.0012, 8))
    return [("copper", wire.moved(Matrix.Translation((0, 0, -TIE))), "Tie")], None


@part
def graft_ox_horn():
    horn = horn_shape(0.064, 0.0112, 0.026, 7)
    brass = lathe([(0.0102, 0.003), (0.0128, 0.003), (0.0134, 0.0055), (0.0128, 0.0090), (0.0098, 0.0095)], 26, 0.0006).moved(OUT_Z)
    return [("horn", horn), ("brass", brass), ("cord", tied(), "Tie")], None


def trace(kind):
    """Warden trace: a slip of slate cut to each land's sign, held by a brass clasp."""
    outline = [(-0.0110, -0.004), (0.0100, -0.006), (0.0155, 0.010), (0.0120, 0.030), (0.0015, 0.0400), (-0.0125, 0.032), (-0.0150, 0.012)]
    slate = solid(outline, 0.0050, 0.0012, 2, Matrix.Translation((0, 0, 0.0055)))
    signs = {
        "cedar": [[(0, 0.004), (0, 0.032)], [(-0.007, 0.014), (0, 0.021)], [(0.007, 0.014), (0, 0.021)], [(-0.005, 0.022), (0, 0.028)], [(0.005, 0.022), (0, 0.028)]],
        "plains": [[(-0.009, 0.012), (-0.003, 0.016), (0.003, 0.011), (0.009, 0.015)], [(-0.008, 0.020), (-0.002, 0.024), (0.003, 0.019), (0.009, 0.023)], [(0, 0.005), (0, 0.008)]],
        "vales": [[(-0.010, 0.010), (-0.004, 0.027), (0.0, 0.017), (0.004, 0.029), (0.010, 0.010)]],
        "narrows": [[(-0.005, 0.004), (-0.002, 0.018), (-0.005, 0.032)], [(0.005, 0.004), (0.002, 0.018), (0.005, 0.032)]],
        "floe": [[(0.0, 0.006), (0.0, 0.030)], [(-0.009, 0.012), (0.009, 0.024)], [(0.009, 0.012), (-0.009, 0.024)]],
    }
    ink = Shape()
    for stroke in signs[kind]:
        pts = [(x, y, 0.0081) for x, y in stroke]
        path = spline(pts, 18) if len(pts) > 2 else [tuple(np.array(pts[0]) * (1 - t) + np.array(pts[1]) * t) for t in np.linspace(0, 1, 12)]
        ink.add(sweep(path, lambda f: 0.0011 * (0.55 + 0.45 * math.sin(math.pi * f)), 7))
    brass = box((0, 0.0, 0.0055), (0.0250, 0.0060, 0.0082), 0.0012)
    brass.add(rivet((0, 0.0, 0.0094), (0, 0, 1), 0.0020))
    return [("slate", slate), ("trace_" + kind, ink), ("brass", brass), ("cord", tied(y=0.0, turns=5), "Tie")], None


for _land in ("cedar", "plains", "vales", "narrows", "floe"):
    PARTS["graft_%s_trace" % _land] = lambda land=_land: trace(land)


def main():
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    out, names = args[0], args[1:] or sorted(PARTS)
    os.makedirs(out, exist_ok=True)
    for name in names:
        layers, places = PARTS[name]()
        tris = export_part(os.path.join(out, "wpn_%s.glb" % name), layers, places)
        print("PART", name, tris, "+".join(layer[0] for layer in layers), flush=True)


if __name__ == "__main__":
    main()
