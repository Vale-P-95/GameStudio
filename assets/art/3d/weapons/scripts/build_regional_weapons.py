"""Build the whole weapons of the approved plates 49-75 and 80-81, each in the finish of three lands
(no AI, no credits).

Usage: python build_regional_weapons.py <out_dir> [name ...]   (Python with bpy)
Names are <land>_<weapon>; `pole`, `stillmere`... as a word builds every match.

One builder per weapon draws the working shape; regional_kit.py gives it the wood, the wraps,
the collars and the charms of the land. Models grow along +Y in Godot like hero/ (WeaponVisual
turns them); the grip is the origin and the measures follow the haft sockets of the modular
parts, so the animations of each family fit."""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402
from regional_kit import (  # noqa: E402
    EDGE_UP,
    GRIP_R,
    LANDS,
    TAU,
    WEAPONS,
    Leaf,
    Piece,
    chain,
    charm,
    collar,
    crystal,
    fur,
    grip,
    guard_block,
    haft,
    jagged_collar,
    joint,
    lacquered,
    langets,
    line,
    loop,
    loose_ends,
    pick,
    plate_lash,
    pommel,
    rag,
    short_haft,
    weapon,
    x_lash,
)
from weapon_kit import (  # noqa: E402
    Shape,
    aim,
    blade,
    box,
    helix,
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
    torus,
    turn,
    whipping,
    wrap,
)

import land_uniques  # noqa: E402
import regional_arms  # noqa: E402,F401  (registers its weapons)
import regional_export  # noqa: E402
import regional_holder  # noqa: E402
import regional_ranged as ranged  # noqa: E402
import regional_uniques as uniques  # noqa: E402


# ================================================================ polearms
def pole_haft(p, r, y0, y1, seed, pale=False, sway=0.0):
    haft(p, r, y0, y1, seed, pale, 6, wobble=0.0009)
    grip(p, -0.10, 0.12, r)
    if p.land == "stillmere":
        p.put("cord", whipping(0.50, 0.60, r, 0.0024))
        p.put("wrap", wrap(0.60, 0.70, r, 5, 0.0018, 1.2))
        rag(p, (0, 0.60, r(0.6) + 0.002), 0.085, 0.016, 3, (0, 0, 1), "rag")
        loose_ends(p, (0, 0.50, r(0.5) + 0.003), 0.07, "cord", 0.0018, 3)
    elif p.land == "vales":
        for y in (0.46, 0.70):
            p.put("collar", collar(y, 0.012, r, 0.0034, 4))
        lacquered(p, r, 0.475, 0.685, 2.5)
    else:
        p.put("leather", wrap(0.48, 0.70, r, 9, 0.0022, 1.2))
        p.put("fur", fur(0.475, r, 0.028, 2, 24, 0.5, seed))
        p.put("dark", x_lash(lambda y: r(y) + 0.002, 0.50, 0.69, 0.0014, 2, 1.5))
    pommel(p, y0, r(y0))
    if sway:
        # Crooked stave: straight where the hands and the head are.
        def move(x, y, z):
            free = max(0.0, min(1.0, (abs(y - 0.3) - 0.42) / 0.25)) * (0.0 if y > 0.95 else 1.0)
            return x + sway * free * math.sin(y * 9.0), y, z + sway * 0.6 * free * math.sin(y * 6.0 + 1.0)

        p.bend(move)


def spear_head(p, y, r, length, wide, barbs=False):
    """Socket and leaf-shaped point with a ridge."""
    cone = [(r - 0.003, y - 0.075), (r + 0.0052, y - 0.074), (r + 0.0062, y - 0.066), (r + 0.0044, y - 0.060), (r + 0.0034, y - 0.030), (r * 0.80, y + 0.020), (r * 0.62, y + 0.045), (0, y + 0.046)]
    p.put("iron", lathe(cone, 28))
    for s in (1, -1):
        p.put("collar", rivet((0, y - 0.045, s * (r + 0.0036)), (0, 0, s), 0.0042))
    w, l = wide / 2, length
    left = [(-w * 0.40, y + 0.030), (-w * 0.52, y + 0.052), (-w, y + l * 0.30), (-w * 0.72, y + l * 0.62), (0, y + l)]
    right = [(-x, q) for x, q in left]
    p.put("steel", blade(left, right, 0.0145, 0.36, None, 70, double=True, taper=0.35, nicks=5, seed=int(l * 1000)))
    if barbs:
        for s in (1, -1):
            hook = blade([(s * w * 0.5, y + 0.060), (s * w * 1.2, y + 0.045), (s * w * 1.9, y + 0.002)], [(s * w * 0.4, y + 0.030), (s * w * 0.9, y + 0.020), (s * w * 1.9, y + 0.002)], 0.0080, 0.34, None, 26, nicks=0)
            p.put("steel", hook)


@weapon("pole")
def capped_spear(land):
    p = Piece(land, 11)
    r = line((-0.62, 0.0205), (0, 0.0225), (0.6, 0.0218), (1.16, 0.0195))
    pole_haft(p, r, -0.62, 1.135, 3, pale=True)
    joint(p, 1.08, r, 0.075)
    spear_head(p, 1.17, 0.0195, 0.215, 0.050)
    return p


def axe_head(p, y, reach, tall):
    """Halberd head in the XY plane: crescent on +X, beak on -X, point on +Y."""
    seed = LANDS.index(p.land)
    crescent = Leaf([(reach * 0.52, y + tall * 0.44), (0.026, y + 0.030), (0.020, y), (0.026, y - 0.032), (reach * 0.44, y - tall * 0.56)],
                    [(reach * 0.80, y + tall * 0.62), (reach * 1.12, y + tall * 0.30), (reach * 1.20, y - 0.012), (reach * 1.04, y - tall * 0.42), (reach * 0.72, y - tall * 0.78)],
                    0.0125, 0.24, None, 110, 9, 20 + seed, 1.0)
    p.put("steel", crescent.shape)
    beak = blade([(-0.012, y + 0.036), (-0.060, y + 0.050), (-0.115, y + 0.036), (-0.165, y - 0.020)],
                 [(-0.012, y - 0.026), (-0.056, y - 0.006), (-0.104, y - 0.004), (-0.165, y - 0.020)], 0.0125, 0.30, None, 60, nicks=3, seed=6)
    p.put("steel", beak)
    p.put("iron", box((0, y, 0), (0.058, 0.108, 0.030), 0.006, 3))
    point = blade([(-0.012, y + 0.045), (-0.025, y + 0.090), (-0.017, y + 0.150), (0, y + 0.245)], [(0.012, y + 0.045), (0.025, y + 0.090), (0.017, y + 0.150), (0, y + 0.245)],
                  0.0150, 0.36, None, 60, double=True, taper=0.35, nicks=4, seed=9)
    p.put("steel", point)
    for s in (1, -1):
        for x, q in ((-0.020, 0.042), (0.020, 0.042), (0.020, -0.042), (-0.020, -0.042)):
            p.put("collar", rivet((x, y + q, s * 0.0148), (0, 0, s), 0.0050))


@weapon("pole")
def halberd(land):
    p = Piece(land, 12)
    r = line((-0.62, 0.0225), (0, 0.0235), (0.6, 0.0232), (1.10, 0.0220))
    pole_haft(p, r, -0.62, 1.12, 5, sway=0.010 if land == "stillmere" else 0.0)
    langets(p, 0.90, 1.12, r, 0.0135, 0.0045)
    joint(p, 0.985, lambda y: r(y) + (0.0035 if land != "vales" else 0.004), 0.080, 1.15)
    axe_head(p, 1.165, 0.125, 0.150)
    p.put("cord" if land != "floe" else "dark", plate_lash((0, 1.165, 0), 0.056, 0.0165, 0.0030, 3, (52, -52), land == "vales"))
    return p.turned(EDGE_UP)


@weapon("pole")
def pitchfork(land):
    p = Piece(land, 13)
    r = line((-0.60, 0.0205), (0, 0.0222), (0.6, 0.0215), (1.06, 0.0195))
    pole_haft(p, r, -0.60, 1.06, 7)
    joint(p, 1.00, r, 0.075)
    cone = [(0.0165, 0.985), (0.0230, 0.986), (0.0240, 0.994), (0.0215, 1.000), (0.0160, 1.075), (0.0185, 1.084), (0.0150, 1.100), (0, 1.102)]
    p.put("iron", lathe(cone, 28))
    square = [(s * 0.0072, h * 0.0062) for s, h in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6))]
    for way in (-1, 0, 1):
        if way:
            path = [(0, 1.085, 0), (way * 0.040, 1.090, 0), (way * 0.068, 1.118, 0), (way * 0.074, 1.180, 0), (way * 0.076, 1.300, 0.004), (way * 0.082, 1.395, 0.010)]
        else:
            path = [(0, 1.085, 0), (0, 1.200, 0), (0, 1.330, 0.004), (0, 1.430, 0.010)]
        tine = sweep(spline(path, 40), lambda f: 1.0 - 0.10 * f - 0.88 * max(0.0, f - 0.72) ** 1.2 / 0.28**1.2, section=square)
        tine.ground = [max(0.0, min(1.0, (v[1] - 1.345) * 30)) for v in tine.verts]
        p.put("steel", tine)
        if land == "vales":
            for s in (1, -1):
                y = 1.365 if way else 1.400
                x = way * 0.080
                p.put("steel", blade([(x, y), (x + s * 0.008, y - 0.008), (x + s * 0.017, y - 0.034)], [(x, y - 0.026), (x + s * 0.006, y - 0.025), (x + s * 0.017, y - 0.034)], 0.006, 0.34, None, 12, nicks=0))
    return p


def reeds(p, y0, y1, r, count, role, seed, spill=0.05):
    """Bundle of reeds with ragged ends."""
    import random

    rng = random.Random(seed)
    for k in range(count):
        ring = 0 if k < count * 0.3 else 1
        a = TAU * k / (count * (0.3 if ring == 0 else 0.7)) + 0.3 * ring
        d = r * (0.36 if ring == 0 else 0.80) * rng.uniform(0.94, 1.06)
        thick = r * rng.uniform(0.20, 0.27)
        lo, hi = y0 - rng.uniform(0, spill), y1 + rng.uniform(-0.01, 0.012)
        flare = lambda y: 1.0 + 0.55 * max(0.0, (y0 + 0.05 - y) / (spill + 0.05))  # noqa: E731
        path = [((d * flare(y) * math.cos(a) + 0.0012 * math.sin(y * 30 + k)), y, d * flare(y) * math.sin(a)) for y in np.linspace(lo, hi, 22)]
        nodes = [rng.random() for _ in range(3)]
        p.put(role if rng.random() < 0.72 else ("mossreed" if role == "reed" else "reed"),
              sweep(path, lambda f: thick * (1 + 0.22 * max(0, 1 - min(abs(f - n) for n in nodes) * 60)), 7))


@weapon("pole")
def reed_spear(land):
    p = Piece(land, 14)
    r = lambda y: 0.0225  # noqa: E731
    reeds(p, -0.58, 1.08, 0.0225, 26, "reed" if land != "floe" else "seareed", 4)
    grip(p, -0.10, 0.12, r)
    for i, y in enumerate((-0.42, -0.26, 0.34, 0.50, 0.66, 0.84)):
        role = pick(land, "dark", "wrap" if i % 2 else "dark", "dark")
        p.put(role, whipping(y - 0.016, y + 0.016, r, 0.0022))
        if land == "vales":
            p.put("cord", whipping(y + 0.016, y + 0.024, r, 0.0020))
    if land == "vales":
        lacquered(p, lambda y: 0.0240, 0.955, 1.040, -1.5)
        charm(p, (0, -0.44, 0.0262), 0.055)
    else:
        rag(p, (0, 0.66, 0.026), 0.07, 0.013, 2)
    joint(p, 1.10, lambda y: 0.0228, 0.070)
    spear_head(p, 1.17, 0.0205, 0.220, 0.050 if land != "floe" else 0.060)
    if land == "floe":
        for s in (1, -1):
            p.put("ice", crystal(0.075, 0.0095, 6, 5, True), Matrix.Translation((0, 1.205, s * 0.0045)) @ Matrix.Diagonal((1, 1, 0.55, 1)))
    return p


@weapon("pole")
def boathook(land):
    p = Piece(land, 15)
    r = line((-0.62, 0.0210), (0, 0.0225), (0.6, 0.0220), (1.12, 0.0200))
    pole_haft(p, r, -0.62, 1.13, 9)
    langets(p, 0.86, 1.10, r, 0.0125, 0.0042)
    joint(p, 0.93, lambda y: r(y) + 0.004, 0.070, 1.1, land != "floe")
    p.put("iron", box((0, 1.135, 0), (0.044, 0.070, 0.040), 0.006, 3))
    back, inner = [], []
    for i in range(9):
        k = i / 8
        a = math.radians(105 - 205 * k)
        back.append((0.020 + 0.080 + 0.098 * math.cos(a) * 1.0 - 0.055, 1.085 + 0.098 * math.sin(a)))
        inner.append((0.020 + 0.080 + (0.062 + 0.034 * k**2.2) * math.cos(a) - 0.055, 1.085 + (0.062 + 0.034 * k**2.2) * math.sin(a)))
    inner[-1] = back[-1]
    p.put("steel", blade(back, inner, 0.0125, 0.30, None, 90, taper=0.45, nicks=4, seed=31))
    if land == "vales":
        spear = blade([(-0.013, 1.150), (-0.024, 1.210), (-0.015, 1.290), (0, 1.380)], [(0.013, 1.150), (0.024, 1.210), (0.015, 1.290), (0, 1.380)], 0.0135, 0.36, None, 60, double=True, taper=0.35)
        p.put("steel", spear)
        p.put("cord", loop((0, 0.88, 0.028), 0.075, 0.030, 0.0030))
    else:
        p.put("iron", spike(0.060 if land == "stillmere" else 0.045, 0.0125), Matrix.Translation((0, 1.168, 0)))
    for s in (1, -1):
        p.put("collar", rivet((0, 1.135, s * 0.0200), (0, 0, s), 0.0060))
    p.put("cord" if land != "floe" else "dark", plate_lash((0, 1.135, 0), 0.040, 0.0215, 0.0024, 3, (48, -48)))
    return p.turned(EDGE_UP)


# ================================================================ one-handed blades
@weapon("blade")
def scale_cleaver(land):
    p = Piece(land, 21)
    short_haft(p, GRIP_R, -0.112, 0.125, 21)
    guard_block(p, 0.128, 0.034, 0.0190, 0.030)
    if land == "vales":
        p.put("collar", collar(0.104, 0.010, GRIP_R, 0.0036, 0))
    spine = [(-0.024, 0.135), (-0.034, 0.24), (-0.040, 0.38), (-0.030, 0.52), (0.004, 0.635), (0.066, 0.725)]
    edge = [(0.030, 0.135), (0.036, 0.20), (0.048, 0.32), (0.066, 0.46), (0.082, 0.60), (0.066, 0.725)]
    if land == "vales":
        spine = [(-0.026, 0.135), (-0.034, 0.24), (-0.030, 0.38), (-0.004, 0.52), (0.036, 0.635), (0.030, 0.760)]
        edge = [(0.030, 0.135), (0.034, 0.18), (0.044, 0.30), (0.066, 0.44), (0.094, 0.60), (0.030, 0.760)]
        spine, edge = [(x * 0.95 - 0.004, y) for x, y in spine], edge
    leaf = Leaf(spine, edge, 0.0150, 0.24, None, 150, 12, 40 + LANDS.index(land), 0.5)
    p.put("steel", leaf.shape)
    wave = lambda f: 0.022 * math.sin(f * 31) + 0.012 * math.sin(f * 67)  # noqa: E731
    high = lambda f: 0.70 + wave(f) - 0.10 * f - 0.35 * max(0, f - 0.62)  # noqa: E731
    if land == "vales":
        high = lambda f: 0.60 + wave(f) - 0.22 * f  # noqa: E731
        red = lambda f: 0.985 - 0.30 * max(0.0, f - 0.40) - 0.02 * abs(math.sin(f * 90))  # noqa: E731
        p.put("lacquer", leaf.skin(lambda f: high(f) + 0.02, lambda f: max(high(f) + 0.05, red(f)), 0.02, 0.56, 0.0004))
    a, b = leaf.scales(lambda f: 0.02, high, 0.035, 0.80, 0.0185 if land == "stillmere" else 0.0165, 3)
    p.put("scale_a", a)
    p.put("scale_b", b)
    # Scutes along the back.
    for k in range(9):
        f = 0.10 + 0.075 * k
        q = leaf.at(0.0, f)
        d = (leaf.at(0.0, f + 0.02) - q).normalized()
        fin = pebble((0, 0, 0), (0.0065, 0.017, 0.0060), k, 0.08, 2)
        p.put("scale_a", fin, aim(d + Vector((-0.25, 0, 0)), q))
    for s in (1, -1):
        plate = solid([(-0.022, 0.140), (0.024, 0.140), (0.026, 0.178), (0.010, 0.190), (-0.024, 0.184)], 0.0035, 0.0010)
        p.put("collar", plate, Matrix.Translation((0, 0, s * 0.0088)))
        for x, y in ((-0.014, 0.152), (0.016, 0.152), (0.014, 0.174), (-0.015, 0.176)):
            p.put("collar", rivet((x, y, s * 0.0104), (0, 0, s), 0.0042))
    if land == "floe":
        p.put("fur", fur(0.106, GRIP_R, 0.030, 2, 24, 0.6, 4))
        p.put("ice", crystal(0.034, 0.0100, 6, 8, True), aim((1, -0.3, 0), (0.028, 0.118, 0.010)))
    charm(p, (0, 0.108, 0.024), 0.052)
    return p.turned(EDGE_UP)


@weapon("blade")
def reed_knife(land):
    p = Piece(land, 22)
    short_haft(p, GRIP_R, -0.100, 0.085, 22)
    guard_block(p, 0.090, 0.028, 0.0165, 0.018)
    slim = pick(land, 1.0, 1.1, 0.85)
    spine = [(-0.015, 0.098), (-0.016, 0.20), (-0.015, 0.32), (-0.008, 0.43), (0.010, 0.520)]
    edge = [(0.017, 0.098), (0.022, 0.20), (0.027, 0.32), (0.028, 0.43), (0.010, 0.520)]
    if land == "floe":
        spine, edge = [(x + 0.030 * ((y - 0.1) / 0.42) ** 2, y * 1.15 - 0.014) for x, y in spine], [(x + 0.030 * ((y - 0.1) / 0.42) ** 2, y * 1.15 - 0.014) for x, y in edge]
    leaf = Leaf([(x * slim, y) for x, y in spine], [(x * slim, y) for x, y in edge], 0.0095, 0.36, (0.08, 0.66, 0.0018), 110, 7, 50)
    p.put("steel", leaf.shape)
    charm(p, (0, 0.066, 0.022), 0.045)
    return p.turned(EDGE_UP)


def crescent(p, y, big, thin=0.026, thick=0.0090, sweep_deg=190, seed=9, tang=0.05):
    """Sickle blade that leaves the haft at `y`, edge inside the curve on +X."""
    back, inner = [], []
    n = 11
    for i in range(n):
        k = i / (n - 1)
        a = math.radians(-12 + sweep_deg * k)
        wide = thin * (0.75 + 1.1 * math.sin(math.pi * min(1, k * 0.95 + 0.08)) ** 0.9)
        cx, cy = big * 0.94, y + tang + big * 0.28
        back.append((cx - big * math.cos(a), cy + big * math.sin(a)))
        inner.append((cx - (big - wide) * math.cos(a), cy + (big - wide) * math.sin(a)))
    inner[-1] = back[-1]
    back.insert(0, (-0.010, y))
    inner.insert(0, (0.012, y))
    leaf = Leaf(back, inner, thick, 0.36, None, 130, 8, seed, 0.5)
    p.put("steel", leaf.shape)
    return leaf


@weapon("blade")
def sickle(land):
    p = Piece(land, 23)
    short_haft(p, GRIP_R, -0.112, 0.090, 23)
    if land == "vales":
        # A curved vale knife with a jade inlay instead of a full crescent.
        guard_block(p, 0.095, 0.027, 0.0165, 0.020)
        spine = [(-0.017, 0.100), (-0.024, 0.20), (-0.014, 0.31), (0.020, 0.41), (0.075, 0.470)]
        edge = [(0.017, 0.100), (0.014, 0.20), (0.028, 0.30), (0.052, 0.385), (0.075, 0.470)]
        leaf = Leaf(spine, edge, 0.0095, 0.34, None, 110, 6, 52)
        p.put("steel", leaf.shape)
        p.put("jade", leaf.skin(lambda f: 0.20 + 0.03 * math.sin(f * 20), lambda f: 0.44 + 0.03 * math.sin(f * 26), 0.10, 0.74, 0.0004, 70, 5))
    else:
        p.put("iron", lathe([(0.0165, 0.070), (0.0212, 0.071), (0.0222, 0.078), (0.0200, 0.084), (0.0150, 0.122), (0.0165, 0.126), (0.0100, 0.134), (0, 0.134)], 28))
        crescent(p, 0.105, 0.125 if land == "stillmere" else 0.118, 0.024 if land == "stillmere" else 0.018, seed=61)
        for s in (1, -1):
            p.put("collar", rivet((0, 0.112, s * 0.0160), (0, 0, s), 0.0040))
    if land == "floe":
        p.put("fur", fur(0.066, GRIP_R, 0.024, 2, 22, 0.6, 5))
        for a in (0.4, 1.7, 3.0, 4.3, 5.6):
            d = Vector((math.cos(a), 0, math.sin(a)))
            p.put("ice", pebble(d * 0.0215 + Vector((0, 0.074, 0)), (0.0048, 0.0062, 0.0048), int(a * 9), 0.2, 2))
    charm(p, (0, 0.060, 0.022), 0.045)
    return p.turned(EDGE_UP)


@weapon("blade")
def bone_knife(land):
    p = Piece(land, 24)
    prof = [(0, -0.112), (0.0150, -0.110), (0.0195, -0.100), (0.0190, -0.088), (0.0160, -0.070), (0.0172, -0.030), (0.0180, 0.0), (0.0168, 0.050), (0.0172, 0.090), (0, 0.092)]
    p.put("bone", lathe(prof, 32, 0.003, 0.88, wobble=0.0006))
    for s in (1, -1):
        p.put("bone", pebble((s * 0.0120, -0.108, 0), (0.0125, 0.0150, 0.0150), 40 + s, 0.07, 3))
    r = line((-0.09, 0.0166), (0, 0.0180), (0.09, 0.0170))
    p.put("dark", whipping(-0.040, -0.018, r, 0.0018))
    p.put("cord" if land != "floe" else "dark", x_lash(r, 0.020, 0.066, 0.0016, 3))
    guard_block(p, 0.092, 0.030, 0.0160, 0.018)
    spine = [(-0.016, 0.100), (-0.018, 0.17), (-0.018, 0.25), (-0.008, 0.33), (0.016, 0.400)]
    edge = [(0.018, 0.100), (0.024, 0.17), (0.030, 0.25), (0.031, 0.32), (0.016, 0.400)]
    p.put("steel", Leaf(spine, edge, 0.0105, 0.38, (0.10, 0.60, 0.0020), 100, 6, 54 + LANDS.index(land)).shape)
    p.put("dark", loop((0, -0.112, 0.013), 0.045, 0.016, 0.0015, sag=0.003))
    charm(p, (0, -0.120, 0.016), 0.045)
    return p.turned(EDGE_UP)


@weapon("blade")
def cleaver(land):
    p = Piece(land, 25)
    short_haft(p, GRIP_R, -0.112, 0.095, 25)
    guard_block(p, 0.102, 0.026, 0.0185, 0.026)
    if land == "stillmere":
        spine = [(-0.022, 0.110), (-0.028, 0.20), (-0.030, 0.30), (-0.030, 0.345)]
        edge = [(0.024, 0.110), (0.082, 0.122), (0.094, 0.24), (0.094, 0.345)]
        spine[-1], edge[-1] = (-0.030, 0.352), (0.090, 0.330)
        leaf = blade(spine, edge, 0.0105, 0.22, None, 70, taper=0.9, nicks=8, seed=57)
        # Square end: close the last ring with a plate-thin cap.
        p.put("steel", leaf)
    else:
        spine = [(-0.022, 0.110), (-0.024, 0.24), (-0.028, 0.36), (-0.044, 0.44), (-0.074, 0.475)]
        edge = [(0.024, 0.110), (0.032, 0.20), (0.044, 0.32), (0.056, 0.42), (0.062, 0.480)]
        leaf = Leaf(spine, edge, 0.0115, 0.26, None, 100, 11, 58 + LANDS.index(land), 0.8)
        p.put("steel", leaf.shape)
        if land == "vales":
            p.put("lacquer", leaf.skin(lambda f: 0.015, lambda f: 0.10 + 0.06 * math.sin(f * 40) * math.sin(f * 13), 0.25, 0.93, 0.0004, 90, 5))
        else:
            for f in (0.42, 0.70):
                q = leaf.at(0.80, f)
                p.put("collar", box((q.x, q.y, 0), (0.026, 0.0050, 0.0150), 0.0015, 2))
            p.put("fur", fur(0.080, GRIP_R, 0.024, 2, 22, 0.6, 6))
    charm(p, (0, 0.070, 0.022), 0.045)
    return p.turned(EDGE_UP)


# ================================================================ main
FLAIL_JOINTS = (0.368, 0.430, 0.490, 0.550, 0.800)
STAND = Matrix.Rotation(math.pi / 2, 4, "X")
RANGED = {
    "sling": list(ranged.SLINGS),
    "shortbow": list(ranged.BOWS),
    "quiver": list(ranged.QUIVERS),
    "crossbow": list(ranged.CROSSBOWS),
    "holder": regional_holder.KINDS,
    "arrow": ["arrow_broad", "arrow_blunt", "bolt"],
}
KINDS = {kind: family for kind, (family, _) in WEAPONS.items()}
KINDS.update({kind: family for family, kinds in RANGED.items() for kind in kinds})
KINDS["line_caster"] = "crossbow"


def build(name, out):
    """Write wpn_<name>.glb; a sling also writes wpn_<name>_hand.glb."""
    land, kind = name.split("_", 1)
    family = KINDS[kind]
    path = os.path.join(out, "wpn_%s.glb" % name)
    if family == "sling":
        shape, staff = ranged.sling_kind(kind, land), kind == "staff_sling"
        tris = regional_export.write(path, [("SlingBody", ranged.hung_sling(land, shape, staff).turned(STAND))])
        body, stone, joints = ranged.held_sling(land, shape, staff)
        held = path.replace(".glb", "_hand.glb")
        tris += regional_export.write(held, [("SlingBody", body.turned(STAND)), ("Stone", stone.turned(STAND))], None, joints, ("Stone",))
    elif family == "shortbow":
        limbs = ranged.bow_limbs(*ranged.BOWS[kind])
        rest, full = ranged.bow(land, kind, limbs, 0.0), ranged.bow(land, kind, limbs, 1.0)
        tris = regional_export.write(path, [("Shortbow", rest)], {"Shortbow": full})
    elif family == "crossbow":
        draw = (lambda k: land_uniques.line_caster(land, k)) if kind == "line_caster" else (lambda k: ranged.crossbow(land, kind, k))
        rest, full = (draw(k).turned(STAND) for k in (0.0, 1.0))
        tris = regional_export.write(path, [("Crossbow", rest)], {"Crossbow": full})
    elif family == "quiver":
        tris = regional_export.write(path, ranged.quiver(land, kind))
    elif family == "holder":
        tris = regional_export.write(path, [("Frog", regional_holder.frog(land).turned(STAND))])
    elif family == "arrow":
        piece = Piece(land, 97)
        (land_uniques.line_bolt if land == "narrows" else ranged.bolt)(piece) if kind == "bolt" else ranged.arrow(piece, kind.split("_")[1])
        tris = regional_export.write(path, [("Arrow", piece)])
    else:
        if kind == "parted_dividers":
            other = land_uniques.dividers(land, "screw").turned(STAND)
            regional_export.write(path.replace(".glb", "_off.glb"), [("Weapon", other)])
        piece = WEAPONS[kind][1](land).turned(STAND)
        tris = regional_export.write(path, [("Weapon", piece)], None, FLAIL_JOINTS if family == "flail" else None)
    print("WEAPON", name, family, tris, "%.2f MB" % (os.path.getsize(path) / 1e6), flush=True)


def names(words):
    """Every <land>_<weapon> that one of `words` picks; all of them without words."""
    out = []
    for land in LANDS + tuple(land_uniques.CARRIES):
        for kind, family in KINDS.items():
            if land in LANDS and {**uniques.ONLY, **land_uniques.ONLY}.get(kind, land) != land:
                continue
            if land not in LANDS and kind not in land_uniques.CARRIES[land]:
                continue
            name = "%s_%s" % (land, kind)
            if not words or {name, land, kind, family} & set(words):
                out.append(name)
    return out


def main(args):
    os.makedirs(args[0], exist_ok=True)
    for name in names(args[1:]):
        build(name, args[0])


if __name__ == "__main__":
    main(sys.argv[1:])
