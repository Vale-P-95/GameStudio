"""Mauls, flails, hooks and twin blades of the approved plates 55-66, in the finish of each land.

Built by build_regional_weapons.py; same axes as there (+Y forward, grip at the origin). Haft
measures follow the five families agreed with combat: mauls and flails -0.11/+0.35 with the
second hand at 0.17 and 0.22, hooks -0.11/+0.30, twins -0.11/+0.12."""

import math
import random

import bpy  # noqa: F401  (first: it brings bmesh and mathutils)
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from regional_kit import (
    EDGE_UP,
    GRIP_R,
    TAU,
    Leaf,
    Piece,
    chain,
    charm,
    collar,
    crystal,
    fur,
    gnarl,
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
from weapon_kit import (
    Shape,
    aim,
    blade,
    box,
    from_bmesh,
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
    whipping,
    wrap,
)


def hewn(centre, size, chips=6, depth=0.10, seed=1, bevel=0.003, bow=0.0):
    """Block with broken corners and edges."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector([c * s * rng.uniform(0.97, 1.03) for c, s in zip(v.co, size)])
    half = Vector(size) / 2
    for _ in range(chips):
        n = Vector([rng.choice((-1, 1)) * rng.uniform(0.25, 1.0) for _ in range(3)])
        if rng.random() < 0.45:
            n[rng.randrange(3)] = 0.0
        n.normalize()
        reach = sum(abs(a) * b for a, b in zip(n, half))
        at = n * reach * (1 - depth * rng.uniform(0.5, 1.4))
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=n, clear_outer=True)
        edges = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            bmesh.ops.contextual_create(bm, geom=edges)
    return from_bmesh(bm, bevel, 2, Matrix.Translation(centre))


def heavy_haft(p, r, y1, seed, second=True):
    """Two-handed haft: wrapped at the lower hand, bare or lacquered between, wrapped above."""
    haft(p, r, -0.112, y1, seed, knots=2, wobble=0.0007)
    grip(p, -0.068, 0.052, r)
    if second:
        grip(p, 0.125, 0.215, r)
        if p.land == "vales":
            p.put("collar", collar(0.062, 0.006, r, 0.0028, 0))
            lacquered(p, r, 0.070, 0.118)
        elif p.land == "stillmere":
            p.put("cord", whipping(0.108, 0.124, r, 0.0018))
        else:
            p.put("bone", jagged_collar(0.076, 0.100, r, 0.004, 0.005, seed))
    pommel(p, -0.112, r(-0.11), True)


HEAVY_R = line((-0.11, 0.0195), (0.0, 0.0192), (0.20, 0.0195), (0.40, 0.0215))


# ================================================================ mauls
@weapon("maul")
def beam_mallet(land):
    p = Piece(land, 31)
    y = 0.405
    heavy_haft(p, HEAVY_R, y + 0.02, 31)
    joint(p, 0.305, HEAVY_R, 0.070, 1.15)
    if land == "stillmere":
        p.put("wood", hewn((0, y, 0), (0.270, 0.158, 0.160), 7, 0.07, 5, 0.006))
        for s in (1, -1):
            p.put("iron", box((s * 0.116, y, 0), (0.050, 0.163, 0.165), 0.005, 3))
            for a, b in ((0.052, 0.052), (0.052, -0.052), (-0.052, 0.052), (-0.052, -0.052)):
                p.put("iron", rivet((s * 0.116, y + a, math.copysign(0.0825, b)), (0, 0, b), 0.0075))
            for a in (-0.05, 0.05):
                p.put("iron", rivet((s * 0.141, y + a, a * s), (s, 0, 0), 0.0075))
        p.put("cord", plate_lash((0, y, 0), 0.104, 0.0815, 0.0052, 4, (48, -48)))
    elif land == "vales":
        p.put("navycloth", box((0, y, 0), (0.176, 0.150, 0.152), 0.006, 3))
        for s in (1, -1):
            p.put("lacquer", hewn((s * 0.118, y, 0), (0.078, 0.166, 0.168), 6, 0.06, 8 + s, 0.007))
            # Laced seam between the painted cap and the hide.
            for face in (1, -1):
                for k in range(8):
                    q = y - 0.060 + k * 0.017
                    p.put("cord", sweep(spline([(s * 0.070, q, face * 0.0765), (s * 0.079, q + 0.006, face * 0.0860), (s * 0.089, q + 0.011, face * 0.0845)], 6), 0.0020, 6))
        for face in (1, -1):
            six = [(0.030 * math.cos(TAU * k / 6), 0.030 * math.sin(TAU * k / 6)) for k in range(6)]
            p.put("collar", solid(six, 0.010, 0.002), Matrix.Translation((0, y + 0.010, face * 0.077)))
            p.put("jade", pebble((0, y + 0.010, face * 0.0815), (0.012, 0.012, 0.006), 4, 0.05, 3))
        p.put("cord", plate_lash((0, y, 0), 0.090, 0.0770, 0.0060, 1, (52, -52), True))
        for x in (-0.045, 0.045):
            p.put("collar", box((x, y, 0), (0.014, 0.156, 0.158), 0.002, 2))
    else:
        for k in range(4):
            for s in (1, -1):
                q = y - 0.062 + k * 0.041
                p.put("pale", hewn((s * 0.062 + (0.010 if k % 2 else -0.006), q, 0), (0.146 + 0.012 * (k % 3), 0.040, 0.160 - 0.010 * (k % 2)), 6, 0.10, 20 + k * 2 + s, 0.0035))
        p.put("dark", plate_lash((0, y, 0), 0.108, 0.0840, 0.0062, 3, (46, -46)))
        for x in (-0.040, 0.040):
            p.put("collar", box((x, y, 0), (0.018, 0.172, 0.170), 0.003, 2))
        p.put("fur_b", fur(0.290, HEAVY_R, 0.050, 3, 28, 0.6, 7, 0.0075))
        p.put("ice", crystal(0.060, 0.014, 6, 9, True), aim((0.3, 1, 0.4), (0.055, y + 0.065, 0.062)))
    return p.turned(EDGE_UP)


@weapon("maul")
def binders_mallet(land):
    p = Piece(land, 32)
    y = 0.390
    heavy_haft(p, HEAVY_R, y + 0.01, 32)
    joint(p, 0.310, HEAVY_R, 0.065, 1.1, land != "vales")
    if land == "vales":
        # Banded cask head seen on its side.
        head = [(0, -0.105), (0.050, -0.105), (0.058, -0.100), (0.066, 0.0), (0.058, 0.100), (0.050, 0.105), (0, 0.105)]
        p.put("pale", lathe(head, 36, 0.002, facets=12, wobble=0.0006), Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
        for x, r in ((-0.086, 0.0600), (0.086, 0.0600)):
            p.put("lacquer", ring_band(x, 0.016, r, 0.0036, 36), Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
        p.put("cord", plate_lash((0, y, 0), 0.066, 0.0640, 0.0045, 3, (50, -50), True))
        charm(p, (0, 0.285, 0.028), 0.060)
    else:
        p.put("pale", hewn((0, y, 0), (0.205, 0.128, 0.130), 7, 0.07, 12, 0.006))
        p.put("cord" if land == "stillmere" else "dark", plate_lash((0, y, 0), 0.084, 0.0665, 0.0046, 4, (48, -48)))
        if land == "floe":
            for s in (1, -1):
                p.put("collar", box((s * 0.088, y, 0), (0.020, 0.133, 0.135), 0.003, 2))
    return p.turned(EDGE_UP)


@weapon("maul")
def pestle(land):
    p = Piece(land, 33)
    heavy_haft(p, HEAVY_R, 0.27, 33)
    body = [(0.020, 0.238), (0.027, 0.245), (0.034, 0.290), (0.041, 0.360), (0.045, 0.430), (0.044, 0.470), (0.038, 0.492), (0.022, 0.503), (0, 0.505)]
    p.put(pick(land, "pale", "pale", "bone"), lathe(body, 40, 0.002, wobble=0.0008))
    r = line(*[(b, a) for a, b in body[1:7]])
    joint(p, 0.262, lambda y: max(0.0215, HEAVY_R(y)), 0.060, 1.05)
    if land == "vales":
        lacquered(p, r, 0.440, 0.468)
        p.put("collar", collar(0.432, 0.010, r, 0.0034, 6))
        p.put("collar", collar(0.300, 0.009, r, 0.0032, 5))
    elif land == "floe":
        p.put("iron", ring_band(0.462, 0.017, r, 0.0036, 40, rivets=5))
        p.put("iron", ring_band(0.300, 0.010, r, 0.0032, 40, rivets=4))
    else:
        p.put("dark", whipping(0.290, 0.314, r, 0.0024))
        p.put("iron", ring_band(0.470, 0.012, r, 0.0034, 40, rivets=4))
    return p.turned(EDGE_UP)


@weapon("maul")
def root_club(land):
    p = Piece(land, 34)
    heavy_haft(p, HEAVY_R, 0.36, 34)
    rng = random.Random(6)
    skin = "bark" if land != "floe" else "wood"
    p.put(skin, gnarl((0, 0.425, 0), (0.076, 0.110, 0.074), 20, 6, 0.42))
    for k in range(9):
        a, h = k * 2.4, 0.30 * (k / 8) - 0.05
        d = Vector((math.cos(a), h * 3, math.sin(a))).normalized()
        at = Vector((d.x * 0.056, 0.425 + d.y * 0.085, d.z * 0.056))
        bend = Vector((rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(-1, 1))) * 0.018
        path = [at, at + d * 0.028, at + d * 0.046 + bend, at + d * 0.058 + bend * 2.6]
        p.put(skin, sweep(spline(path, 14), lambda f: 0.0100 * (1.03 - f) ** 0.75, 9))
    for y, r in ((0.352, 0.0600), (0.440, 0.0800)):
        band = p.slot["iron"] if land != "vales" else "bronze"
        tilt = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(0.16 * (1 if y < 0.4 else -1), 4, "X") @ Matrix.Translation((0, -y, 0))
        p.put(band, ring_band(y, 0.0125, r, 0.0045, 40, rivets=6), tilt)
    joint(p, 0.310, HEAVY_R, 0.065, 1.1)
    if land == "floe":
        for k, d in enumerate(((0.5, 0.6, 0.6), (-0.7, 0.3, 0.5), (0.2, 0.9, -0.4))):
            v = Vector(d).normalized()
            p.put("ice", crystal(0.045, 0.011, 6, k + 2, True), aim(v, Vector((0, 0.420, 0)) + Vector((v.x * 0.066, v.y * 0.105, v.z * 0.066))))
    elif land == "vales":
        rag(p, (0, 0.300, 0.026), 0.060, 0.013, 2, role="silk")
    return p.turned(EDGE_UP)


@weapon("maul")
def stone_hammer(land):
    p = Piece(land, 35)
    y = 0.385
    heavy_haft(p, HEAVY_R, y + 0.045, 35)
    stone = pick(land, "slate", "slate", "icestone")
    if land == "floe":
        p.put(stone, hewn((0, y, 0), (0.200, 0.118, 0.122), 18, 0.17, 33, 0.003))
        p.put("ice", crystal(0.085, 0.022, 6, 3, True), aim((1, 0.35, 0.2), (0.045, y + 0.015, 0.046)))
        p.put("ice", crystal(0.055, 0.015, 6, 4, True), aim((-0.8, 0.5, -0.2), (-0.050, y + 0.040, 0.030)))
    else:
        p.put(stone, hewn((0, y, 0), (0.205, 0.120, 0.124), 16, 0.16, 33 if land == "stillmere" else 36, 0.0035))
    if land == "vales":
        for x in (-0.036, 0.036):
            p.put("collar", box((x, y, 0), (0.019, 0.128, 0.131), 0.003, 2))
            for f in (1, -1):
                p.put("collar", rivet((x, y + 0.035, f * 0.0655), (0, 0, f), 0.0055))
                p.put("collar", rivet((x, y - 0.035, f * 0.0655), (0, 0, f), 0.0055))
        p.put("collar", box((0, y, 0), (0.060, 0.050, 0.133), 0.003, 2))
    else:
        p.put("cord" if land == "stillmere" else "dark", plate_lash((0, y, 0), 0.080, 0.0640, 0.0050, 4, (50, -50)))
        p.put("cord" if land == "stillmere" else "dark", plate_lash((0, y, 0), 0.064, 0.0650, 0.0044, 3, (90,)))
    joint(p, 0.315, HEAVY_R, 0.070, 1.15)
    return p.turned(EDGE_UP)


@weapon("maul")
def barrel_mallet(land):
    p = Piece(land, 36)
    y = 0.400
    heavy_haft(p, HEAVY_R, 0.36, 36)
    joint(p, 0.312, HEAVY_R, 0.066, 1.1)
    if land == "floe":
        # Planked crate head with iron corners.
        for k in range(3):
            p.put("wood", hewn((0, y - 0.044 + k * 0.044, 0), (0.196, 0.043, 0.124), 3, 0.05, 50 + k, 0.003))
        for s in (1, -1):
            p.put("rustcap", box((s * 0.092, y, 0), (0.022, 0.140, 0.132), 0.003, 2))
            for a in (-0.052, 0.052):
                for b in (-0.045, 0.045):
                    p.put("collar", rivet((s * 0.103, y + a, b), (s, 0, 0), 0.0050))
        return p.turned(EDGE_UP)
    side = Matrix.Translation((0, y, 0)) @ (Matrix.Identity(4) if land == "stillmere" else Matrix.Rotation(math.pi / 2, 4, "Z"))
    body = [(0, -0.092), (0.053, -0.092), (0.060, -0.088), (0.070, -0.02), (0.070, 0.02), (0.060, 0.088), (0.053, 0.092), (0, 0.092)]
    p.put("wood", lathe(body, 48, 0.0022, facets=14, wobble=0.0008), side)
    for q in (-0.066, 0.066):
        p.put("collar" if land == "vales" else "iron", ring_band(q, 0.013, 0.0640, 0.0040, 44, rivets=8), side)
    for k in range(10):
        a = TAU * k / 10
        stave = box((0.0705 * math.cos(a), 0, 0.0705 * math.sin(a)), (0.0035, 0.104, 0.0035), 0.001, 1)
        p.put("dark" if land == "stillmere" else "collar", stave, side) if k % 5 == 0 else None
    p.put("cord", whipping(-0.012, 0.012, 0.0700, 0.0030), side)
    return p.turned(EDGE_UP)


# ================================================================ flails
def flail_haft(p, seed, eye=True):
    """Haft of a flail with the ring its chain hangs from."""
    r = line((-0.11, 0.0190), (0.0, 0.0190), (0.35, 0.0180))
    heavy_haft(p, r, 0.345, seed)
    if p.land == "vales":
        lacquered(p, r, 0.225, 0.300, 1.5)
        p.put("collar", collar(0.312, 0.012, r, 0.0036, 6))
        p.put("collar", collar(0.340, 0.009, r, 0.0036, 0))
    elif p.land == "stillmere":
        p.put("wrap", wrap(0.285, 0.330, r, 3, 0.0018, 1.2))
        p.put("cord", x_lash(lambda y: r(y) + 0.0016, 0.290, 0.326, 0.0016, 3))
        rag(p, (0, 0.292, 0.021), 0.060, 0.013, 2)
        p.put("iron", ring_band(0.341, 0.008, r, 0.0032, 28, rivets=2))
    else:
        p.put("bone", jagged_collar(0.315, 0.350, r, 0.0055, 0.007, seed))
        p.put("dark", x_lash(r, 0.272, 0.306, 0.0017, 3))
        p.put("fur", fur(0.268, r, 0.026, 2, 24, 0.55, seed))
    if eye:
        p.put("iron", lathe([(0, 0.342), (0.0120, 0.342), (0.0125, 0.350), (0.0070, 0.354), (0, 0.354)], 20))
        p.put("iron", torus((0, 0.362, 0), 0.0100, 0.0032, "Z", 24, 8))
    return r


SWING_FROM = 0.365


@weapon("flail")
def threshing_bar(land):
    p = Piece(land, 41)
    flail_haft(p, 41)
    p.put("iron", chain([(0, 0.368, 0), (0.002, 0.40, 0.001), (0, 0.432, 0)], 0.0088, 0.0028))
    y0, y1 = 0.440, 0.790
    if land == "floe":
        rng = random.Random(4)
        bar = shaft(line((y0, 0.024), (0.60, 0.030), (0.74, 0.029), (y1, 0.004)), y0, y1, 8, 0.02, 0.0030, (), 6, 4)
        p.put("icestone", bar)
        for k in range(7):
            a, q = rng.uniform(0, 6), 0.50 + k * 0.038
            d = Vector((math.cos(a), 0.5, math.sin(a)))
            p.put("ice", crystal(0.026, 0.0075, 6, k, True), aim(d, (0.024 * math.cos(a), q, 0.024 * math.sin(a))))
    else:
        p.put("iron", box((0, (y0 + y1) / 2, 0), (0.044, y1 - y0, 0.044), 0.006, 3, taper=1.18))
        for q in (0.500, 0.735):
            p.put("collar", box((0, q, 0), (0.050 + (q - 0.5) * 0.028, 0.020, 0.050 + (q - 0.5) * 0.028), 0.003, 2))
            for s in (1, -1):
                p.put("collar", rivet((0, q, s * (0.0262 + (q - 0.5) * 0.014)), (0, 0, s), 0.0055))
        if land == "stillmere":
            for s in (1, -1):
                p.put("wood", box((0, 0.618, s * 0.0215), (0.030, 0.190, 0.006), 0.002, 2))
    p.put("cord" if land != "floe" else "dark", plate_lash((0, 0.470, 0), 0.034, 0.026, 0.0024, 3, (45, -45)))
    p.put("iron", torus((0, 0.437, 0), 0.0100, 0.0034, "Z", 24, 8))
    return p


@weapon("flail")
def spiked_ball(land):
    p = Piece(land, 42)
    flail_haft(p, 42)
    p.put("iron", chain([(0, 0.368, 0), (0.004, 0.43, 0.002), (-0.003, 0.49, 0), (0, 0.548, 0)], 0.0088, 0.0028))
    y, r = 0.610, 0.052
    p.put(pick(land, "iron", "iron", "icestone"), pebble((0, y, 0), (r, r, r), 7, 0.09, 4) if land != "vales" else hewn((0, y, 0), (r * 1.9, r * 1.9, r * 1.9), 26, 0.22, 9, 0.002))
    golden = math.pi * (3 - math.sqrt(5))
    for k in range(14):
        h = 1 - 2 * (k + 0.5) / 14
        s = math.sqrt(1 - h * h)
        d = Vector((s * math.cos(golden * k), -h, s * math.sin(golden * k)))
        if d.y < -0.80:
            continue
        at = Vector((0, y, 0)) + d * r * 0.86
        p.put("collar", lathe([(0.0135, 0.003), (0.0145, 0.009), (0.0090, 0.012), (0, 0.012)], 16), aim(d, at))
        p.put("steel", spike(0.046 if land == "vales" else 0.036, 0.0092, 4 if land != "stillmere" else 6), aim(d, at + d * 0.006))
    if land == "floe":
        p.put("bone", plate_lash((0, y, 0), r * 0.98, r * 0.98, 0.0052, 1, (45, -45)))
    else:
        for axis in ("Y", "Z"):
            p.put("collar", torus((0, y, 0), r * 1.0, 0.0050, axis, 44, 8))
    p.put("iron", torus((0, y - r - 0.006, 0), 0.0100, 0.0034, "Z", 24, 8))
    return p


@weapon("flail")
def netted_stone(land):
    p = Piece(land, 43)
    flail_haft(p, 43, False)
    lay = "rope" if land != "vales" else "cord"
    p.put(lay, rope(spline([(0, 0.335, 0.004), (0.004, 0.40, 0.003), (-0.005, 0.47, 0), (0, 0.540, 0)], 30), 0.0072))
    y = 0.610
    size = (0.052, 0.062, 0.050)
    p.put(pick(land, "stone", "slate", "icestone"), pebble((0, y, 0), size, 12, 0.16, 4))
    # Net: meridians and two girdles, knotted where they cross.
    for k in range(4):
        a = math.pi * k / 4
        ring = [(size[0] * 1.06 * math.cos(a) * math.sin(t), y - size[1] * 1.05 * math.cos(t), size[2] * 1.06 * math.sin(a) * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)]
        p.put(lay, rope(ring, 0.0036, closed=True))
    for h in (-0.45, 0.10, 0.60):
        w = math.sqrt(1 - h * h)
        ring = [(size[0] * 1.08 * w * math.cos(t), y + h * size[1] + 0.003 * math.sin(4 * t), size[2] * 1.08 * w * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)]
        p.put(lay, rope(ring, 0.0036, closed=True))
        for k in range(8):
            t = math.pi * k / 4
            p.put(lay, pebble((size[0] * 1.10 * w * math.cos(t), y + h * size[1], size[2] * 1.10 * w * math.sin(t)), (0.0064, 0.0064, 0.0064), k, 0.12, 2))
    p.put("dark", whipping(0.528, 0.556, 0.0100, 0.0022))
    charm(p, (0, 0.545, 0.012), 0.045)
    return p


@weapon("flail")
def bell_flail(land):
    p = Piece(land, 44)
    flail_haft(p, 44)
    p.put("rustcap", chain([(0, 0.368, 0), (0.004, 0.42, 0.002), (0, 0.478, 0)], 0.0086, 0.0027))
    y = 0.500
    out = [(0.000, 0.000), (0.020, 0.001), (0.031, 0.008), (0.037, 0.022), (0.040, 0.050), (0.046, 0.082), (0.057, 0.108), (0.066, 0.120), (0.067, 0.127), (0.062, 0.131)]
    inn = [(0.056, 0.124), (0.045, 0.104), (0.037, 0.075), (0.033, 0.040), (0.026, 0.014), (0, 0.010)]
    metal = pick(land, "marshbronze", "bronze", "copper")
    p.put(metal, lathe([(r, y + h) for r, h in out + inn], 48, 0.0008))
    for h, r in ((0.030, 0.0385), (0.070, 0.0436), (0.096, 0.0520)):
        p.put(metal, torus((0, y + h, 0), r + 0.0008, 0.0022, "Y", 48, 8))
    if land == "vales":
        wall = line(*[(h, r) for r, h in out[2:8]])
        lacquered(p, lambda q: wall(q - y) + 0.0003, y + 0.036, y + 0.064)
        for k in range(8):
            a = TAU * k / 8
            d = Vector((math.cos(a), -0.35, math.sin(a)))
            p.put("jade", pebble(Vector((0.0485 * math.cos(a), y + 0.084, 0.0485 * math.sin(a))), (0.0050, 0.0050, 0.0050), k, 0.05, 2))
            del d
    else:
        for k in range(3):
            a = 0.7 + TAU * k / 3
            d = Vector((math.cos(a), 0, math.sin(a)))
            patch = box((0, 0, 0), (0.022, 0.026, 0.0024), 0.0008, 2)
            m = Matrix.Translation(d * 0.0420 + Vector((0, y + 0.052, 0))) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y") @ Matrix.Rotation(0.18, 4, "X")
            p.put("iron", patch, m)
    p.put("iron", torus((0, y - 0.010, 0), 0.0115, 0.0036, "Z", 24, 8))
    p.put("iron", sweep([(0, y + 0.010, 0), (0.004, y + 0.060, 0), (0.007, y + 0.112, 0)], 0.0034, 8))
    p.put("iron", pebble((0.008, y + 0.122, 0), (0.0125, 0.0140, 0.0125), 3, 0.06, 3))
    charm(p, (0, 0.300, 0.024), 0.055)
    return p


@weapon("flail")
def triple_sticks(land):
    p = Piece(land, 45)
    flail_haft(p, 45, land != "stillmere")
    for k in range(3):
        a = TAU * k / 3 + 0.5
        d = Vector((math.cos(a), 0, math.sin(a)))
        lean = d * 0.050
        start, end = Vector((0, 0.350, 0)) + d * 0.004, Vector((0, 0.450 + 0.018 * k, 0)) + lean
        path = [start, start.lerp(end, 0.5) + d * 0.006, end]
        if land == "stillmere":
            p.put("rope", rope(spline(path, 20), 0.0050))
        else:
            p.put("iron", chain(path, 0.0072, 0.0023))
        m = aim(Vector((0, 1, 0)) + d * 0.16, end)
        q = Piece(land, k)
        r = line((0, 0.0150), (0.02, 0.0165), (0.12, 0.0205), (0.15, 0.0200))
        haft(q, r, 0.0, 0.150, 60 + k, knots=0, wobble=0.0016)
        if land == "vales":
            lacquered(q, r, 0.028, 0.112)
            for y in (0.018, 0.122):
                q.put("collar", collar(y, 0.010, r, 0.0034, 4))
        else:
            q.put("iron", ring_band(0.018, 0.009, r, 0.0030, 28, rivets=2))
            q.put("iron", ring_band(0.126, 0.011, r, 0.0032, 28, rivets=3))
            q.put("cord" if land == "stillmere" else "dark", whipping(0.034, 0.058, r, 0.0020))
        q.put("iron", torus((0, -0.006, 0), 0.0085, 0.0028, "Z", 20, 8))
        p.take(q, m)
    return p


# ================================================================ hooks and harpoons
HOOK_R = line((-0.11, 0.0190), (0.0, 0.0190), (0.30, 0.0185))


def coil(p, at, big, turns, thick, role="rope", tail=0.05, seed=2):
    """Rope wound in a flat hank tied to the haft at `at`, hanging along -Y."""
    at = Vector(at)
    pts = []
    n = int(turns * 26)
    for k in range(n + 1):
        t = TAU * k / 26
        w = k / n
        wob = 1 + 0.05 * math.sin(t * 2.7 + seed)
        pts.append(at + Vector(((w - 0.5) * thick * 2.4 * turns * 0.55, -big * 1.45 * wob * (1 + math.cos(t + math.pi)) / 1.0 * 0.5 * 2, big * 0.62 * wob * math.sin(t) + thick * 1.2)))
    p.put(role, rope(pts, thick))
    p.put("dark", torus(at + Vector((0, -0.010, thick)), thick * 2.8, thick * 0.55, "Y", 20, 7))
    p.put("dark", torus(at + Vector((0, -0.016, thick)), thick * 2.8, thick * 0.55, "Y", 20, 7))


def barbed_head(p, y, length, wide, ice=False):
    """Harpoon point: a leaf with two swept barbs."""
    w, l = wide / 2, length
    left = [(-0.010, y), (-0.012, y + l * 0.30), (-w * 0.55, y + l * 0.42), (-w * 0.45, y + l * 0.70), (0, y + l)]
    p.put("steel", blade(left, [(-a, b) for a, b in left], 0.0135, 0.36, None, 80, double=True, taper=0.35, nicks=5, seed=3))
    for s in (1, -1):
        for k, (q, grow) in enumerate(((0.40, 1.0), (0.16, 0.8))):
            out = [(s * 0.004, y + l * (q + 0.16)), (s * w * 0.75 * grow, y + l * (q + 0.02)), (s * w * 1.25 * grow, y + l * (q - 0.20))]
            inn = [(s * 0.004, y + l * q), (s * w * 0.55 * grow, y + l * (q - 0.03)), (s * w * 1.25 * grow, y + l * (q - 0.20))]
            p.put("steel", blade(out, inn, 0.0085, 0.32, None, 34, nicks=1, seed=k + 4))
    if ice:
        for s in (1, -1):
            p.put("ice", crystal(l * 0.34, 0.0085, 6, 5, True), Matrix.Translation((0, y + l * 0.52, s * 0.0045)) @ Matrix.Diagonal((1, 1, 0.6, 1)))


@weapon("hook")
def harpoon(land):
    p = Piece(land, 51)
    r = line((-0.24, 0.0195), (0, 0.0195), (0.34, 0.0185), (0.44, 0.0165))
    haft(p, r, -0.240, 0.385, 51, knots=3)
    grip(p, -0.070, 0.056, r)
    pommel(p, -0.240, 0.0195)
    if land == "vales":
        lacquered(p, r, 0.105, 0.300, -2)
        for y in (0.095, 0.310):
            p.put("collar", collar(y, 0.010, r, 0.0034, 4))
        lacquered(p, r, -0.205, -0.085)
    elif land == "floe":
        p.put("fur_b", fur(0.170, r, 0.036, 3, 28, 0.55, 3, 0.005))
        p.put("leather", wrap(0.185, 0.270, r, 4, 0.0022, 1.2))
    else:
        langets(p, 0.200, 0.400, r, 0.0115, 0.0040)
    cone = [(0.0150, 0.352), (0.0248, 0.353), (0.0254, 0.362), (0.0232, 0.368), (0.0215, 0.392), (0.0140, 0.430), (0.0120, 0.448), (0, 0.449)]
    p.put("iron", lathe(cone, 28))
    joint(p, 0.345, r, 0.060, 1.05, False)
    barbed_head(p, 0.430, 0.215, 0.072, land == "floe")
    coil(p, (0, 0.292, 0.018), 0.052, 5, 0.0042)
    return p.turned(EDGE_UP)


def claw(p, y, reach, tall, thick=0.0115, point=True, role="steel", angle=0.0, wide=0.024, barb=True):
    """One curved prong that leaves the axis at `y`, sweeps out and back towards the hand."""
    back, inn = [], []
    n = 10
    for i in range(n):
        k = i / (n - 1)
        a = math.radians(-90 + 185 * k)
        w = wide * (1.0 - 0.80 * k**1.6)
        cx, cy = reach * 0.52, y - tall * 0.42
        ex, ey = reach * 0.50, tall * 0.62
        back.append((cx + ex * math.sin(a), cy + ey * math.cos(a)))
        inn.append((cx + (ex - w) * math.sin(a), cy + (ey - w) * math.cos(a)))
    back[0], inn[0] = (0.002, y + 0.012), (0.002, y - 0.020)
    inn[-1] = back[-1]
    made = Shape().add(blade(back, inn, thick, 0.30, None, 64, taper=0.6, nicks=2, seed=int(angle * 10) + 3))
    if barb:
        x, q = back[-1]
        made.add(blade([(x - 0.002, q + 0.030), (x - 0.012, q + 0.032), (x - 0.020, q + 0.016)], [(x - 0.004, q + 0.016), (x - 0.010, q + 0.018), (x - 0.020, q + 0.016)], 0.006, 0.34, None, 14, nicks=0))
    p.put(role, made, Matrix.Rotation(angle, 4, "Y"))


@weapon("hook")
def reel_grapnel(land):
    p = Piece(land, 52)
    haft(p, HOOK_R, -0.112, 0.345, 52, knots=1)
    grip(p, -0.066, 0.052, HOOK_R)
    pommel(p, -0.112, 0.0190, True)
    # Reel around the haft, wound with line.
    for y in (0.118, 0.222):
        disc = [(0.017, y - 0.005), (0.048, y - 0.005), (0.050, y), (0.048, y + 0.005), (0.017, y + 0.005)]
        p.put("wood", lathe(disc, 36, 0.0012, facets=0, wobble=0.0008))
        p.put("collar", ring_band(y, 0.0052, 0.0485, 0.0024, 40, rivets=6))
    for layer, (rad, a, b) in enumerate(((0.0240, 0.126, 0.214), (0.0315, 0.128, 0.212), (0.0385, 0.140, 0.200))):
        pts, _ = helix(a, b, rad, (b - a) / 0.0088, 22, layer)
        p.put("rope", rope(pts, 0.0044))
    p.put("rope", rope(spline([(0.040, 0.196, 0.004), (0.046, 0.235, 0.012), (0.030, 0.285, 0.024), (0.012, 0.318, 0.022)], 24), 0.0044))
    p.put("iron", sweep(spline([(0.0, 0.225, -0.016), (0.0, 0.236, -0.052), (0, 0.205, -0.060)], 12), 0.0045, 8))
    p.put("wood", lathe([(0, 0.165), (0.0095, 0.166), (0.0115, 0.185), (0.0095, 0.206), (0, 0.207)], 16), Matrix.Translation((0, 0, -0.060)))
    p.put("iron", lathe([(0.0140, 0.285), (0.0215, 0.286), (0.0220, 0.296), (0.0170, 0.345), (0.0200, 0.360), (0.0190, 0.378), (0.0100, 0.392), (0, 0.393)], 28))
    for k in range(4):
        claw(p, 0.372, 0.105, 0.100, 0.0110, angle=math.pi / 2 * k + 0.4, wide=0.021, barb=False)
    p.put("cord" if land != "floe" else "dark", whipping(0.300, 0.326, line((0.29, 0.0225), (0.345, 0.0175)), 0.0020))
    if land == "floe":
        p.put("ice", crystal(0.050, 0.0125, 6, 3), Matrix.Translation((0, 0.384, 0)))
        p.put("fur", fur(0.082, HOOK_R, 0.022, 2, 24, 0.55, 4))
    else:
        charm(p, (0, 0.082, 0.022), 0.045)
    return p.turned(EDGE_UP)


def big_hook(p, y, reach, thin, thick, seed, role="steel"):
    """Gaff: a full curve opening towards +X and back to the hand."""
    back, inn = [], []
    n = 12
    for i in range(n):
        k = i / (n - 1)
        a = math.radians(178 - 205 * k)
        w = thin * (0.75 + 0.55 * math.sin(math.pi * min(1, k + 0.12)))
        cx, cy = reach, y + reach * 0.62
        back.append((cx + reach * math.cos(a), cy + reach * math.sin(a)))
        inn.append((cx + (reach - w) * math.cos(a), cy + (reach - w) * math.sin(a)))
    inn[-1] = back[-1]
    back.insert(0, (-0.010, y - 0.012))
    inn.insert(0, (0.012, y - 0.012))
    leaf = Leaf(back, inn, thick, 0.32, None, 110, 5, seed, 0.6)
    p.put(role, leaf.shape)


@weapon("hook")
def chain_hook(land):
    p = Piece(land, 53)
    haft(p, HOOK_R, -0.112, 0.225, 53, knots=0)
    grip(p, -0.066, 0.052, HOOK_R)
    pommel(p, -0.112, 0.0190, True, False)
    if land == "vales":
        lacquered(p, HOOK_R, 0.062, 0.168)
    joint(p, 0.215, HOOK_R, 0.055, 1.05, False)
    p.put("iron", lathe([(0.0150, 0.200), (0.0220, 0.201), (0.0228, 0.210), (0.0200, 0.216), (0.0155, 0.262), (0.0165, 0.268), (0, 0.270)], 28))
    big_hook(p, 0.262, 0.068, 0.026, 0.0130, 71)
    p.put("steel", blade([(-0.010, 0.262), (-0.040, 0.292), (-0.075, 0.300)], [(-0.010, 0.240), (-0.036, 0.262), (-0.075, 0.300)], 0.0110, 0.32, None, 30, nicks=1, seed=5))
    # Chain from the butt, looped along the haft.
    loop_ = [(0, -0.118, 0.004), (0.026, -0.150, 0.010), (0.052, -0.120, 0.012), (0.056, -0.040, 0.010), (0.052, 0.050, 0.008), (0.040, 0.130, 0.006), (0.020, 0.176, 0.010)]
    p.put("iron", chain(loop_, 0.0078, 0.0025))
    p.put("iron", torus((0.016, 0.180, 0.014), 0.0120, 0.0034, "Z", 24, 8))
    if land == "floe":
        p.put("ice", crystal(0.040, 0.0105, 6, 4, True), aim((0.2, 1, 0.3), (0, 0.206, 0.0230)))
    return p.turned(EDGE_UP)


@weapon("hook")
def bone_hook(land):
    p = Piece(land, 54)
    bone = "bone"
    # One curved horn: handle and hook in a single sweep.
    path = [(0.004, -0.112, 0), (0, -0.05, 0), (0, 0.05, 0), (-0.006, 0.150, 0), (0.000, 0.225, 0), (0.040, 0.285, 0), (0.098, 0.285, 0), (0.128, 0.235, 0), (0.116, 0.178, 0)]
    girth = lambda f: float(np.interp(f, (0, 0.05, 0.12, 0.25, 0.45, 0.62, 0.80, 0.93, 1.0), (0.0215, 0.0225, 0.0180, 0.0182, 0.0190, 0.0185, 0.0130, 0.0065, 0.0008)))  # noqa: E731
    p.put(bone, sweep(spline(path, 70), girth, 22))
    for s in (1, -1):
        p.put(bone, pebble((0.004 + s * 0.0125, -0.116, 0), (0.0150, 0.0175, 0.0180), 30 + s, 0.08, 3))
    r = line((-0.09, 0.0184), (0.0, 0.0183), (0.15, 0.0192))
    grip(p, -0.062, 0.050, r)
    if land == "vales":
        # Three-strand plait of cord hanging from the butt.
        for k in range(3):
            pts = [(0.004 + 0.0055 * math.sin(t + k * TAU / 3), -0.128 - t * 0.0060, 0.0042 * math.sin(2 * (t + k * TAU / 3))) for t in np.linspace(0, 14, 60)]
            p.put("cord", sweep(pts, 0.0040, 7))
        p.put("wrap", whipping(-0.224, -0.206, 0.0080, 0.0018), Matrix.Translation((0.004, 0, 0)))
        p.put("silk", tassel_at((0.004, -0.222, 0), 0.050))
    else:
        p.put("rope", rope(spline([(0.004, -0.120, 0.012), (0.030, -0.165, 0.014), (0.062, -0.120, 0.012), (0.060, -0.020, 0.012), (0.036, 0.060, 0.016), (0.012, 0.092, 0.020)], 50), 0.0046))
    p.put("cord" if land != "floe" else "dark", x_lash(lambda y: 0.0192, 0.082, 0.128, 0.0018, 3))
    if land == "floe":
        p.put("ice", crystal(0.034, 0.0090, 6, 6, True), aim((0.1, 1, 0.3), (-0.002, 0.105, 0.0225)))
        p.put("collar", torus((0.098, 0.285, 0), 0.0112, 0.0030, "X", 24, 8))
    charm(p, (0, 0.082, 0.022), 0.045)
    return p.turned(EDGE_UP)


def tassel_at(at, length):
    from weapon_kit import tassel

    return tassel(at, length, length * 0.15, 24, 5)


@weapon("hook")
def anchor(land):
    p = Piece(land, 55)
    haft(p, HOOK_R, -0.112, 0.270, 55, knots=0)
    grip(p, -0.066, 0.052, HOOK_R)
    pommel(p, -0.112, 0.0190, True, land != "stillmere")
    joint(p, 0.235, HOOK_R, 0.060, 1.05)
    p.put("iron", box((0, 0.262, 0), (0.046, 0.066, 0.042), 0.006, 3))
    n = 13
    for s in (1, -1):
        back, inn = [], []
        for i in range(n):
            k = i / (n - 1)
            a = math.radians(90 - 118 * k)
            w = 0.030 * (1 - 0.45 * k)
            back.append((s * 0.125 * math.cos(a), 0.170 + 0.135 * math.sin(a)))
            inn.append((s * (0.125 - w) * math.cos(a), 0.170 + (0.135 - w) * math.sin(a)))
        tip = (s * 0.118, 0.085)
        back.append(tip)
        inn.append(tip)
        p.put("steel", blade(back, inn, 0.0145, 0.26, None, 90, taper=0.6, nicks=3, seed=7 + s))
        # Fluke: an arrowhead closed over the tip of the arm.
        head = [(s * 0.119, 0.062), (s * 0.150, 0.118), (s * 0.128, 0.108), (s * 0.122, 0.150), (s * 0.108, 0.150), (s * 0.106, 0.106), (s * 0.084, 0.114)]
        p.put("steel", solid(head if s > 0 else head[::-1], 0.0155, 0.0030, 2))
        p.put("collar", rivet((0, 0.262, s * 0.0205), (0, 0, s), 0.0065))
    p.put("steel", spike(0.060, 0.0130), Matrix.Translation((0, 0.300, 0)))
    p.put("cord" if land != "floe" else "dark", plate_lash((0, 0.262, 0), 0.040, 0.0225, 0.0026, 3, (47, -47)))
    if land == "floe":
        for s in (1, -1):
            p.put("ice", crystal(0.060, 0.013, 6, 7 + s, True), aim((s * 0.8, 0.5, 0.0), (s * 0.055, 0.285, 0.006)))
    return p.turned(EDGE_UP)


# ================================================================ twins
@weapon("twin")
def twin_sickle(land):
    p = Piece(land, 61)
    short_haft(p, GRIP_R, -0.112, 0.088, 61)
    # Riveted cheek plates, then the crescent.
    for s in (1, -1):
        cheek = [(-0.018, 0.070), (0.018, 0.070), (0.022, 0.120), (0.034, 0.142), (0.020, 0.156), (-0.014, 0.140)]
        p.put("collar", solid(cheek, 0.0042, 0.001), Matrix.Translation((0, 0, s * 0.0140)))
        for x, y in ((-0.008, 0.082), (0.010, 0.100), (0.010, 0.134)):
            p.put("collar", rivet((x, y, s * 0.0160), (0, 0, s), 0.0044))
    p.put("iron", box((0.002, 0.105, 0), (0.034, 0.072, 0.026), 0.004, 2))
    back, inn = [], []
    n, big = 12, 0.108
    for i in range(n):
        k = i / (n - 1)
        a = math.radians(176 - 172 * k)
        w = 0.040 * (0.62 + 0.62 * math.sin(math.pi * min(1, k * 0.9 + 0.12)))
        back.append((0.098 + big * math.cos(a), 0.196 + big * 1.0 * math.sin(a)))
        inn.append((0.098 + (big - w) * math.cos(a), 0.196 + (big - w) * math.sin(a)))
    inn[-1] = back[-1]
    back.insert(0, (-0.014, 0.120))
    inn.insert(0, (0.024, 0.120))
    leaf = Leaf(back, inn, 0.0105, 0.30, None, 130, 9, 80, 0.5)
    p.put("steel", leaf.shape)
    if land == "floe":
        p.put("ice", crystal(0.036, 0.0100, 6, 5, True), aim((0.2, 1, 0.2), (0.004, 0.090, 0.0190)))
    joint(p, 0.078, GRIP_R, 0.030, 0.8, False)
    return p.turned(EDGE_UP)


def tool_haft(p, seed, y1=0.095, hang=True):
    short_haft(p, GRIP_R, -0.112, y1, seed, hang=hang)
    joint(p, y1 - 0.006, GRIP_R, 0.034, 0.85, False)
    p.put("iron", lathe([(0.0140, y1 - 0.014), (0.0205, y1 - 0.013), (0.0210, y1 - 0.004), (0.0165, y1 + 0.004), (0.0110, y1 + 0.018), (0, y1 + 0.019)], 28))


@weapon("twin")
def awl(land):
    p = Piece(land, 62)
    tool_haft(p, 62)
    r = line((0.100, 0.0085), (0.125, 0.0090), (0.150, 0.0062), (0.320, 0.0026), (0.345, 0.0004))
    p.put("steel", lathe([(r(y), y) for y in np.linspace(0.100, 0.345, 16)] + [(0, 0.347)], 24, 0.0, facets=4))
    p.put("collar", torus((0, 0.128, 0), 0.0088, 0.0026, "Y", 24, 8))
    return p


@weapon("twin")
def binding_knife(land):
    p = Piece(land, 63)
    tool_haft(p, 63)
    guard_block(p, 0.106, 0.024, 0.0140, 0.012)
    leaf = Leaf([(-0.014, 0.108), (-0.017, 0.17), (-0.016, 0.24), (-0.006, 0.30), (0.014, 0.345)],
                [(0.016, 0.108), (0.023, 0.17), (0.029, 0.24), (0.028, 0.30), (0.014, 0.345)], 0.0092, 0.36, None, 100, 7, 64)
    p.put("steel", leaf.shape)
    return p.turned(EDGE_UP)


@weapon("twin")
def needle(land):
    p = Piece(land, 64)
    tool_haft(p, 64)
    # Long sail needle with an open eye near the socket.
    for s in (1, -1):
        p.put("steel", sweep(spline([(0, 0.108, 0), (s * 0.0095, 0.126, 0), (s * 0.0095, 0.142, 0), (0, 0.162, 0)], 16), 0.0036, 8))
    r = line((0.156, 0.0052), (0.200, 0.0048), (0.330, 0.0026), (0.355, 0.0004))
    p.put("steel", lathe([(r(y), y) for y in np.linspace(0.156, 0.355, 14)] + [(0, 0.357)], 24, 0.0, facets=3))
    p.put("cord", loop((0, 0.140, 0.002), 0.110, 0.020, 0.0012, sag=0.020, laid=False))
    return p


@weapon("twin")
def cutter(land):
    p = Piece(land, 65)
    # Two crossed levers with short jaws, held closed.
    for s in (1, -1):
        side = Matrix.Translation((0, 0, s * 0.0052))
        path = [(s * 0.020, -0.110, 0), (s * 0.021, -0.040, 0), (s * 0.017, 0.045, 0), (s * 0.008, 0.100, 0), (-s * 0.006, 0.135, 0)]
        arm = [(a * 0.0105, b * 0.0078) for a, b in ((-1, -0.5), (-0.6, -1), (0.6, -1), (1, -0.5), (1, 0.5), (0.6, 1), (-0.6, 1), (-1, 0.5))]
        p.put("iron", sweep(spline(path, 40), 1.0, section=arm), side)
        r = 0.0128
        q = Piece(land, 5)
        haft(q, lambda y, r=r: r, -0.108, 0.030, 65 + s, knots=0, wobble=0.0004)
        q.put(pick(land, "cord", "lacquer", "dark"), whipping(-0.060, -0.010, r, 0.0019) if land != "vales" else ring_band(-0.035, 0.026, r, 0.0022, 28))
        q.put("collar", ring_band(0.020, 0.008, r, 0.0024, 28))
        q.bend(lambda x, y, z, s=s: (x + s * (0.021 - 0.0004 * abs(y) * 10), y, z))
        p.take(q, side)
        jaw = [(-s * 0.001, 0.120), (-s * 0.026, 0.135), (-s * 0.034, 0.165), (-s * 0.026, 0.200), (-s * 0.002, 0.226)]
        bite = [(-s * 0.0005, 0.140), (-s * 0.0045, 0.160), (-s * 0.0070, 0.178), (-s * 0.0050, 0.200), (-s * 0.0005, 0.224)]
        p.put("steel", blade(jaw, bite, 0.0150, 0.42, None, 40, taper=0.8, nicks=0), side)
    p.put("collar", lathe([(0, -0.016), (0.0135, -0.016), (0.0150, -0.012), (0.0150, 0.012), (0.0135, 0.016), (0, 0.016)], 28), Matrix.Translation((0, 0.118, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    p.put("dark", loop((0.020, -0.108, 0.006), 0.055, 0.018, 0.0016, sag=0.003))
    if land == "floe":
        p.put("ice", crystal(0.022, 0.0070, 6, 5), Matrix.Translation((0, 0.118, 0.014)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    return p.turned(EDGE_UP)


@weapon("twin")
def chisel(land):
    p = Piece(land, 66)
    tool_haft(p, 66)
    r = line((0.104, 0.0105), (0.150, 0.0082), (0.185, 0.0090))
    p.put("steel", shaft(r, 0.104, 0.190, 16, 0.012, 0.0002, (), 8, 3))
    # Flat bit, ground on one face: a double plate that thins to the edge.
    bit = blade([(-0.008, 0.180), (-0.016, 0.215), (-0.021, 0.300), (-0.022, 0.330)], [(0.008, 0.180), (0.016, 0.215), (0.021, 0.300), (0.022, 0.330)], 0.0105, 0.12, None, 60, double=True, taper=0.30, nicks=0)
    bit.ground = [max(g, min(1.0, max(0.0, (v[1] - 0.300) * 80))) for g, v in zip(bit.ground, bit.verts)]
    bit.verts = [(x, y, z * (1 - 0.92 * min(1.0, max(0.0, (y - 0.296) / 0.034)))) for x, y, z in bit.verts]
    p.put("steel", bit)
    return p


@weapon("twin")
def pruning_hook(land):
    p = Piece(land, 67)
    tool_haft(p, 67)
    back, inn = [], []
    for i in range(10):
        k = i / 9
        a = math.radians(180 - 168 * k)
        w = 0.022 * (0.8 + 0.5 * math.sin(math.pi * min(1, k + 0.1)))
        back.append((0.050 + 0.058 * math.cos(a), 0.215 + 0.090 * math.sin(a)))
        inn.append((0.050 + (0.058 - w) * math.cos(a), 0.215 + (0.090 - w) * math.sin(a)))
    inn[-1] = back[-1]
    back.insert(0, (-0.009, 0.108))
    inn.insert(0, (0.010, 0.108))
    p.put("steel", Leaf(back, inn, 0.0100, 0.34, None, 90, 5, 68).shape)
    if land == "vales":
        p.put("steel", blade([(-0.006, 0.235), (-0.028, 0.262), (-0.044, 0.250)], [(-0.006, 0.210), (-0.026, 0.236), (-0.044, 0.250)], 0.009, 0.34, None, 20, nicks=0))
    return p.turned(EDGE_UP)


@weapon("twin")
def corded_knife(land):
    p = Piece(land, 68)
    tool_haft(p, 69, hang=False)
    leaf = Leaf([(-0.013, 0.108), (-0.016, 0.16), (-0.014, 0.22), (0.002, 0.285)], [(0.015, 0.108), (0.020, 0.16), (0.021, 0.22), (0.002, 0.285)], 0.0090, 0.38, (0.08, 0.55, 0.0016), 80, 5, 70)
    p.put("steel", leaf.shape)
    # The cord that ties the pair, gathered in a hank at the butt.
    pts = []
    for k in range(80):
        t = TAU * k / 20
        pts.append((0.010 * math.sin(t * 0.5 + 0.4), -0.150 - 0.034 * math.cos(t), 0.020 * math.sin(t) + 0.002 * k / 20))
    p.put("cord", rope([(0, -0.112, 0.006)] + pts, 0.0024))
    p.put("dark", whipping(-0.158, -0.146, 0.0125, 0.0018))
    loose_ends(p, (0, -0.176, 0.006), 0.045)
    if land == "floe":
        p.put("ice", crystal(0.030, 0.0080, 6, 5, True), aim((0, -1, 0.1), (0, -0.196, 0.006)))
    return p.turned(EDGE_UP)
