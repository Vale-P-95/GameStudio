"""Build the props of the approved plates 76-79: ammunition, field kit, materials and the
binder's workshop (no AI, no credits).

Usage: python build_binder_kit.py <out_dir> [name ...]   (Python with bpy)

Metres; Y is up in Godot and the origin lies on the ground under the middle of the object.
Same kit, masks and shared surfaces as the weapons."""

import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402
import regional_export  # noqa: E402
from regional_arms import hewn  # noqa: E402
from regional_kit import TAU, Piece, chain, collar, ribbon  # noqa: E402
from regional_ranged import arrow, vane  # noqa: E402
from weapon_kit import (  # noqa: E402
    Shape,
    aim,
    blade,
    box,
    grid,
    lathe,
    pebble,
    ring_band,
    rivet,
    rope,
    solid,
    spline,
    sweep,
    torus,
    whipping,
)

PROPS = {}
STAND = Matrix.Rotation(math.pi / 2, 4, "X")


def prop(fn):
    PROPS[fn.__name__] = fn
    return fn


def at(x=0.0, y=0.0, z=0.0, turn=0.0, axis="Y"):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, axis)


# ---------------------------------------------------------------- shapes
def plank(centre, size, seed=1, along="Y", chips=4, bevel=0.003):
    """Worn board; grain follows its longest side `along`."""
    turn = {"Y": Matrix.Identity(4), "X": Matrix.Rotation(-math.pi / 2, 4, "Z"), "Z": Matrix.Rotation(math.pi / 2, 4, "X")}[along]
    x, y, z = size
    local = {"Y": (x, y, z), "X": (y, x, z), "Z": (x, z, y)}[along]
    return hewn((0, 0, 0), local, chips, 0.05, seed, bevel).moved(Matrix.Translation(centre) @ turn)


def turned(profile, seg=48, steps=5, **more):
    """Lathe with a rounded profile: points become a smooth curve, repeated points stay sharp."""
    parts, run = [], [profile[0]]
    for a, b in zip(profile, profile[1:]):
        if a == b:
            parts.append(run)
            run = [b]
        else:
            run.append(b)
    parts.append(run)
    line = []
    for run in parts:
        if len(run) < 3:
            line += run
            continue
        line += [(max(0.0, q[0]), q[1]) for q in spline([(a, b, 0) for a, b in run], (len(run) - 1) * steps + 1)]
    return lathe(line, seg, **more)


def soft_box(centre, size, n=5.0, sag=0.0, seed=1, rows=26, seg=44):
    """Stuffed bag: a box with full corners, a little slack towards the bottom."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, TAU) for _ in range(4)]
    w, h, d = (s / 2 for s in size)
    pts, uvs = [], []
    for j in range(rows):
        t = math.sin((j / (rows - 1) - 0.5) * math.pi)
        k = max(0.0, 1 - abs(t) ** n) ** (1 / n)
        k *= 1 + sag * (0.35 - t) * 0.5
        row, uv = [], []
        for i in range(seg + 1):
            a = TAU * i / seg
            c, s = math.cos(a), math.sin(a)
            e = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
            ripple = 1 + 0.012 * math.sin(3 * a + 5 * t + ph[0]) + 0.008 * math.sin(7 * t + ph[1] + 2 * a)
            if i < seg:
                row.append((centre[0] + w * c * e * k * ripple, centre[1] + h * t, centre[2] + d * s * e * k * ripple))
            uv.append((a / TAU * 4 * (w + d), h * (t + 1)))
        pts.append(row)
        uvs.append(uv)
    return grid(pts, uvs, ring=True)


def rolled(r, turns, thick, length, seed=1, tail=0.0):
    """Cloth rolled around Y, its spiral showing at both ends."""
    rng = random.Random(seed)
    n = int(turns * 26)
    line = []
    for k in range(n + 1):
        f = k / n
        a = TAU * turns * f
        rr = 0.25 * thick + (r - 0.25 * thick) * f + 0.02 * r * math.sin(3 * a + seed)
        line.append((a, rr))
    out_side = [Vector((rr * math.cos(a), 0, rr * math.sin(a))) for a, rr in line]
    if tail:
        a = line[-1][0]
        way = Vector((-math.sin(a), 0, math.cos(a)))
        out_side += [out_side[-1] + way * tail * k / 5 + Vector((math.cos(a), 0, math.sin(a))) * 0.02 * tail * k for k in range(1, 6)]
    norm = []
    for i, p in enumerate(out_side):
        t = out_side[min(i + 1, len(out_side) - 1)] - out_side[max(i - 1, 0)]
        norm.append(Vector((t.z, 0, -t.x)).normalized())
    inner = [p - q * thick * 0.72 for p, q in zip(out_side, norm)]
    ring = out_side + inner[::-1]
    run = [0.0]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        run.append(run[-1] + (b - a).length)
    rows, uvs = [], []
    for y in np.linspace(-length / 2, length / 2, 14):
        slack = 1 + 0.018 * math.sin(y * 60 + seed)
        rows.append([p * slack + Vector((0, y + 0.004 * math.sin(i * 0.11 + seed) * abs(y) / length * 2, 0)) for i, p in enumerate(ring)])
        uvs.append([(u, y) for u in run])
    out = grid(rows, uvs, ring=True)
    m = len(out_side)
    for row, flip in ((rows[0], True), (rows[-1], False)):
        strip = [[row[i], row[2 * m - 1 - i]] for i in range(m)]
        suv = [[(run[i], 0), (run[i], thick)] for i in range(m)]
        out.add(grid(strip[::-1] if flip else strip, suv[::-1] if flip else suv))
    rng.random()
    return out


def weave(w, h, nu, nv, thick=0.0016):
    """Flat mat of over-and-under strips on XZ; returns (across, along)."""
    out = (Shape(), Shape())
    a, b = w / nu * 0.46, h / nv * 0.46
    flat = lambda q: [(s * q, k * thick * 0.5) for s, k in ((-1, 0), (-0.85, 1), (0.85, 1), (1, 0), (0.85, -1), (-0.85, -1))]  # noqa: E731
    for i in range(nu):
        x = -w / 2 + w * (i + 0.5) / nu
        pts = [(x, thick * math.sin((f * nv + i) * math.pi), -h / 2 + h * f) for f in np.linspace(0, 1, nv * 4 + 1)]
        out[0].add(sweep(pts, 1.0, section=flat(a), up=[(0, 1, 0)] * len(pts)))
    for j in range(nv):
        z = -h / 2 + h * (j + 0.5) / nv
        pts = [(-w / 2 + w * f, -thick * math.sin((f * nu + j) * math.pi), z) for f in np.linspace(0, 1, nu * 4 + 1)]
        out[1].add(sweep(pts, 1.0, section=flat(b), up=[(0, 1, 0)] * len(pts)))
    return out


BELT = ((-1, 0), (-0.86, 0.9), (-0.4, 1.15), (0.4, 1.15), (0.86, 0.9), (1, 0), (0.86, -0.3), (-0.86, -0.3))


def belt(p, path, up, width=0.022, thick=0.0028, slot="saddle", closed=False):
    pts = path if closed else spline(path, max(24, len(path) * 9))
    ups = [up(q) for q in pts] if callable(up) else [up] * len(pts)
    p.put(slot, sweep(pts, 1.0, closed=closed, section=[(s * width / 2, h * thick) for s, h in BELT], up=ups))


def buckle(p, matrix, w=0.030, h=0.028, slot="copper"):
    ring = [(w / 2 * c, h / 2 * s, 0) for c, s in ((1, 0.6), (0.7, 1), (-0.7, 1), (-1, 0.6), (-1, -0.6), (-0.7, -1), (0.7, -1), (1, -0.6), (1, 0.6))]
    p.put(slot, sweep(spline(ring, 38)[:-1], 0.0028, 9, closed=True), matrix)
    p.put(slot, sweep([(0, -h / 2, 0.001), (0, 0, 0.0036), (0, h / 2 + 0.001, 0.0028)], 0.0020, 7), matrix)


def lashing(p, centre, half, slot="ochrecord", cord=0.0036, turns=4, axis="X"):
    """Turns of cord around a square bundle: `half` = half sizes across it."""
    for k in range(turns):
        off = (k - (turns - 1) / 2) * cord * 2.05
        pts = []
        for w in np.linspace(0, TAU, 40, endpoint=False):
            c, s = (math.copysign(abs(q) ** 0.5, q) for q in (math.cos(w), math.sin(w)))
            a, b = c * (half[0] + cord), s * (half[1] + cord)
            pts.append({"X": (off, a, b), "Z": (b, a, off), "Y": (a, off, b)}[axis])
        p.put(slot, sweep(pts, cord, 7, closed=True), Matrix.Translation(centre))


def tie_ends(p, spot, slot="ochrecord", cord=0.0034, length=0.05, seed=1):
    rng = random.Random(seed)
    spot = Vector(spot)
    p.put(slot, pebble(spot, (cord * 2.6, cord * 2.0, cord * 2.6), seed, 0.1, 2))
    for _ in range(2):
        d = Vector((rng.uniform(-1, 1), 0.1, rng.uniform(-1, 1))).normalized()
        p.put(slot, sweep(spline([spot, spot + d * length * 0.5 + Vector((0, cord, 0)), spot + d * length - Vector((0, length * 0.25, 0))], 9), cord * 0.9, 6))


def sack(p, spot, r, slot, seed=1, cord="hemp"):
    """Drawstring bag standing at `spot`."""
    q = Vector(spot)
    prof = [(0, 0), (0.62, 0.02), (0.92, 0.16), (1.0, 0.45), (0.93, 0.85), (0.70, 1.22), (0.42, 1.48), (0.30, 1.58), (0.36, 1.70), (0.52, 1.92)]
    seg = 110
    ys = [b for _, b in prof]
    rows, uvs = [], []
    smooth = spline([(a, b, 0) for a, b in prof], 46)
    run = 0.0
    for k, (rr, y, _) in enumerate(smooth):
        run += math.dist(smooth[k - 1][:2], (rr, y)) if k else 0.0
        rr = max(0.0, rr)
        fold = 0.02 + 0.11 * min(1.0, max(0.0, (y - 0.95) / 0.65))
        rows.append([q + Vector((r * rr * (1 + fold * math.cos(9 * t + seed) + 0.02 * math.sin(2 * t + 3 * y)) * math.cos(t), r * y, r * rr * (1 + fold * math.cos(9 * t + seed) + 0.02 * math.sin(2 * t + 3 * y)) * math.sin(t))) for t in np.linspace(0, TAU, seg, endpoint=False)])
        uvs.append([(r * TAU * i / seg, r * run) for i in range(seg + 1)])
    p.put(slot, grid(rows, uvs, ring=True))
    p.put(slot, grid([[v.lerp(q + Vector((0, v.y - q.y, 0)), 0.03) for v in row] for row in rows[:33:-1]], uvs[:33:-1], ring=True))
    for k in range(2):
        ring = [q + Vector((r * 0.345 * math.cos(t), r * (1.555 + 0.07 * k), r * 0.345 * math.sin(t))) for t in np.linspace(0, TAU, 40, endpoint=False)]
        p.put(cord, rope(ring, r * 0.045, closed=True))
    for s in (1, -1):
        p.put(cord, rope(spline([q + Vector((s * r * 0.30, r * 1.58, r * 0.2)), q + Vector((s * r * 0.75, r * 1.50, r * 0.55)), q + Vector((s * r * 0.80, r * 0.95, r * 0.75))], 18), r * 0.035))
        p.put("copper", pebble(q + Vector((s * r * 0.80, r * 0.92, r * 0.75)), (r * 0.075, r * 0.09, r * 0.075), 3, 0.05, 2))


def bottle(p, spot, r, h, neck, slot="glass", sleeve="saddle"):
    """Corked bottle in a stitched leather sleeve."""
    m = Matrix.Translation(spot)
    body = h * 0.62
    foot = (r * 0.80, 0)
    prof = [(0, 0), foot, foot, (r * 0.96, r * 0.09), (r, r * 0.25), (r, body * 0.45), (r, body * 0.66), (r * 0.90, body * 0.86), (r * 0.55 + neck * 0.45, body * 1.00), (neck * 1.12, body * 1.13), (neck, body * 1.25), (neck, h * 0.87)]
    lip = (neck, h * 0.875)
    prof += [lip, lip, (neck * 1.38, h * 0.895), (neck * 1.42, h * 0.925), (neck * 1.34, h * 0.95), (neck * 0.9, h * 0.955)]
    p.put(slot, turned(prof, 56), m)
    p.put("liquid", turned([(0, 0.003), (r * 0.78, 0.003), (r * 0.78, 0.003), (r * 0.93, r * 0.16), (r * 0.955, body * 0.45), (r * 0.955, body * 0.70), (r * 0.955, body * 0.70), (0, body * 0.70)], 48), m)
    for k in range(9):
        a = k * 2.4
        d = Vector((math.cos(a), 0, math.sin(a)))
        leaf = [d * r * 0.72 + Vector((0, body * (0.52 + 0.05 * (k % 4)), 0)), d * r * 0.62 + Vector((0, body * (0.72 + 0.03 * (k % 3)), 0)), d * r * 0.25 + Vector((0, body * 0.86, 0))]
        p.put("mossreed", ribbon(leaf, r * 0.13, k, 0.25, 0.0006, d), m)
    p.put("bark", lathe([(0, h * 0.93), (neck * 0.86, h * 0.935), (neck * 0.98, h * 1.04), (neck * 0.86, h * 1.06), (0, h * 1.062)], 24, 0.0008), m)
    p.put(sleeve, ring_band(body * 0.36, body * 0.24, r * 0.995, r * 0.05, 40), m)
    p.put("copper", whipping(body * 1.26, body * 1.26 + h * 0.05, neck, h * 0.006), m)
    for k in range(9):
        y = body * (0.16 + 0.05 * k)
        p.put("cord", sweep([(0.004 - 0.008 * (k % 2), y, r * 1.055), (0, y + body * 0.02, r * 1.075), (-0.004 + 0.008 * (k % 2), y + body * 0.045, r * 1.055)], 0.0009, 5), m)
    belt_ring = [(r * 1.046 * math.cos(t), body * 0.36, r * 1.046 * math.sin(t)) for t in np.linspace(0, TAU, 44, endpoint=False)]
    belt(p, [Vector(spot) + Vector(q) for q in belt_ring], lambda q: (q[0] - spot[0], 0, q[2] - spot[2]), body * 0.15, 0.0020, sleeve, True)


# ---------------------------------------------------------------- plate 76: ammunition
def chest_box(p, w, h, d):
    """The box of a chest: planks, posts, iron corners, rope handles and the hinge straps."""
    for side in (1, -1):
        for k in range(3):
            y = 0.045 + 0.076 * k
            p.put("redwood", plank((0, y, side * d / 2), (w - 0.05, 0.073, 0.022), 10 + k + side, "X"))
            p.put("redwood", plank((side * w / 2, y, 0), (0.022, 0.073, d - 0.04), 20 + k + side, "Z"))
        for z in (1, -1):
            x = side * (w / 2 - 0.004)
            p.put("greenwood", plank((x, h / 2 + 0.002, z * (d / 2 - 0.002)), (0.052, h + 0.028, 0.052), 30 + side * 2 + z))
            for y in (0.024, h - 0.010):
                p.put("castiron", box((x, y, z * (d / 2 - 0.002)), (0.060, 0.034, 0.060), 0.004, 2))
                p.put("castiron", rivet((x, y, z * (d / 2 + 0.028)), (0, 0, z), 0.007))
                p.put("castiron", rivet((side * (w / 2 + 0.026), y, z * (d / 2 - 0.002)), (side, 0, 0), 0.007))
    p.put("greenwood", box((0, 0.012, 0), (w - 0.03, 0.020, d - 0.03), 0.003, 2))
    p.put("mossrag", box((0, h - 0.040, 0), (w - 0.04, 0.070, d - 0.04), 0.022, 4))
    for x in (-0.20, 0.20):
        p.put("castiron", box((x, h + 0.016, -d / 2 - 0.010), (0.045, 0.060, 0.012), 0.003, 2))
        p.put("hemp", rope([(x + 0.030 * math.sin(t), 0.12 + 0.128 * math.cos(t), d / 2 + 0.012 + 0.010 * abs(math.sin(t))) for t in np.linspace(0, TAU, 40, endpoint=False)], 0.0085, closed=True))
        p.put("oak", lathe([(0, -0.032), (0.011, -0.030), (0.013, 0), (0.011, 0.030), (0, 0.032)], 16), at(x, 0.205, d / 2 + 0.034, 78, "Z"))
    p.put("castiron", box((0, 0.170, d / 2 + 0.016), (0.062, 0.120, 0.008), 0.003, 2))
    p.put("redwood", solid([(0, -0.020), (0.016, 0), (0, 0.020), (-0.016, 0)], 0.006, 0.001), Matrix.Translation((0, 0.160, d / 2 + 0.021)))
    for s in (1, -1):
        p.put("hemp", rope(spline([(s * (w / 2 + 0.016), 0.170, 0.075), (s * (w / 2 + 0.070), 0.115, 0.045), (s * (w / 2 + 0.070), 0.115, -0.045), (s * (w / 2 + 0.016), 0.170, -0.075)], 30), 0.0085))
        for z in (0.075, -0.075):
            p.put("hemp", pebble((s * (w / 2 + 0.020), 0.170, z), (0.016, 0.017, 0.017), 5, 0.1, 3))


def chest_lid(w, d):
    """The shingled lid with its hasp, hinged at the origin and closed along +Z."""
    lid = Piece("stillmere", 2)
    rng = random.Random(4)
    lid.put("greenwood", box((0, 0, 0.172), (w + 0.03, 0.022, 0.350), 0.004, 2))
    for row in range(4):
        for k in range(round(w / 0.09)):
            x = -w / 2 + 0.045 + k * 0.090 + 0.022 * (row % 2)
            shingle = plank((x, 0.018 + 0.004 * (row % 2), 0.045 + row * 0.085), (0.084, 0.012, 0.100), row * 9 + k, "Z", 5, 0.002)
            lid.put("redwood" if rng.random() < 0.6 else "greenwood", shingle)
    for x in (-w / 2, w / 2):
        lid.put("castiron", box((x, 0.010, 0.172), (0.030, 0.045, 0.362), 0.004, 2))
        for z in (0.03, 0.17, 0.31):
            lid.put("castiron", rivet((x, 0.0325, z), (0, 1, 0), 0.007))
    lid.put("castiron", box((0, 0.012, 0.215), (0.066, 0.046, 0.290), 0.004, 2))
    lid.put("castiron", box((0, -0.045, 0.360), (0.066, 0.130, 0.009), 0.003, 2))
    lid.put("redwood", solid([(0, -0.020), (0.016, 0), (0, 0.020), (-0.016, 0)], 0.006, 0.001), Matrix.Translation((0, -0.060, 0.366)))
    return lid


@prop
def ammo_chest():
    p = Piece("stillmere", 1)
    w, h, d = 0.72, 0.24, 0.34
    chest_box(p, w, h, d)
    # Arrows standing in the padding.
    for i in range(9):
        q = Piece("vales", i)
        arrow(q, short=0.40, seed=i)
        p.take(q, Matrix.Translation((-0.28 + 0.07 * i, h + 0.225, 0.05 * math.sin(i * 2.1))) @ Matrix.Rotation(math.pi + 0.10 * math.sin(i), 4, "Z"))
    # The lid leans open on its back hinge.
    p.take(chest_lid(w, d), Matrix.Translation((0, h + 0.045, -d / 2 - 0.004)) @ Matrix.Rotation(math.radians(-38), 4, "X"))
    return p


# The long chest found in the world: box and lid apart, so that the lid can open in the game.
LONG_CHEST = (1.26, 0.24, 0.34)


@prop
def weapon_chest():
    p = Piece("stillmere", 3)
    chest_box(p, *LONG_CHEST)
    return p


@prop
def weapon_chest_lid():
    return chest_lid(LONG_CHEST[0], LONG_CHEST[2])


@prop
def arrow_bundle():
    p = Piece("vales", 3)
    for i in range(7):
        a = TAU * i / 6
        r = 0.0 if i == 6 else 0.019
        q = Piece("vales", i)
        arrow(q, "broad" if i % 3 else "blunt", seed=i + 1)
        p.take(q, Matrix.Translation((r * math.cos(a), 0.016 * math.sin(i), r * math.sin(a))) @ Matrix.Rotation(0.02 * math.sin(i * 2), 4, "X"))
    for y in (0.26, 0.50):
        p.put("hemp", whipping(y - 0.012, y + 0.012, 0.0250, 0.0026))
    tie_ends(p, (0.0, 0.262, 0.030), "hemp", 0.0026, 0.06)
    return p.turned(Matrix.Translation((-0.35, 0.030, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"))


@prop
def shot_pile():
    p = Piece("stillmere", 4)
    k = 0
    for layer, n in enumerate((3, 2, 1)):
        for i in range(n):
            for j in range(n):
                x, z = (i - (n - 1) / 2) * 0.054, (j - (n - 1) / 2) * 0.054
                p.put("stone" if k % 4 else "clay", pebble((x + 0.003 * math.sin(k), 0.024 + layer * 0.038, z), (0.028, 0.025, 0.027), k + 3, 0.16, 3))
                k += 1
    return p


@prop
def dye_balls():
    """Clay shells of coloured dust; two are broken open."""
    p = Piece("stillmere", 5)
    r = 0.030
    for (x, z), slot in zip(((-0.070, -0.02), (0.0, -0.052), (0.070, -0.02)), ("pitch", "reddust", "golddust")):
        p.put(slot, lathe([(r * math.sin(t), r - r * math.cos(t)) for t in np.linspace(0, math.pi, 18)], 36, 0.0), Matrix.Translation((x, 0, z)))
        p.put("bark", torus((x, r, z), r * 1.002, 0.0009, "Y", 40, 6))
    for x, slot in ((-0.034, "reddust"), (0.040, "golddust")):
        rows, uvs = [], []
        prof = [(r * math.sin(t), r - r * math.cos(t)) for t in np.linspace(0, 1.95, 13)]
        prof += [((r - 0.004) * math.sin(t), r - (r - 0.004) * math.cos(t)) for t in np.linspace(1.95, 0, 13)]
        for a, y in prof:
            rows.append([(x + a * math.cos(t), y + (0.0035 * math.sin(5 * t) + 0.0025 * math.sin(11 * t)) * (y / r) ** 3 * 0.6, 0.042 + a * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)])
            uvs.append([(r * TAU * i / 40, a + y) for i in range(41)])
        p.put("clay", grid(rows, uvs, ring=True))
        p.put(slot, pebble((x, 0.018, 0.042), (0.0245, 0.014, 0.0245), 6, 0.12, 4))
        for k in range(14):
            a = k * 2.4
            p.put(slot, pebble((x + (0.030 + 0.0016 * k) * math.cos(a), 0.0014, 0.042 + (0.030 + 0.0016 * k) * math.sin(a)), (0.0042, 0.0020, 0.0036), k, 0.3, 1))
    return p


# ---------------------------------------------------------------- plate 77: field kit
@prop
def field_pack():
    p = Piece("vales", 11)
    p.put("saddle", soft_box((0, 0.235, 0), (0.390, 0.460, 0.210), 6, 0.10, 2, 34, 60))
    # Flap over the front, its edge stitched.
    rows, uvs = [], []
    for j in range(20):
        f = j / 19
        a = min(1.0, f / 0.45)
        y = 0.462 - 0.012 * a - 0.190 * max(0.0, (f - 0.40) / 0.60)
        z = -0.080 + 0.190 * math.sin(min(1.0, f / 0.45) * math.pi / 2) + 0.004 * math.sin(f * 9)
        half = 0.196 - 0.010 * f
        rows.append([(half * v, y + 0.010 * (1 - v * v) - (0.020 * f**3) * (1 - abs(v)) * -1, z - 0.012 * abs(v) ** 6) for v in np.linspace(-1, 1, 25)])
        uvs.append([(half * v, f * 0.36) for v in np.linspace(-1, 1, 25)])
    p.put("saddle", grid(rows, uvs))
    p.put("saddle", grid([[(x, y - 0.004, z - 0.004) for x, y, z in row] for row in rows[::-1]], uvs[::-1]))
    # Pockets.
    for x, y, z, w, h, d, seed in ((0.062, 0.228, 0.128, 0.225, 0.165, 0.085, 4), (0.052, 0.070, 0.128, 0.250, 0.125, 0.090, 5), (0.208, 0.180, 0.0, 0.066, 0.230, 0.140, 6)):
        p.put("saddle", soft_box((x, y, z), (w, h, d), 6, 0.05, seed))
        if d < 0.1:
            lid = [(-w / 2 - 0.004, 0), (w / 2 + 0.004, 0), (w / 2 + 0.002, -h * 0.48), (w / 2 - 0.02, -h * 0.56), (-w / 2 + 0.02, -h * 0.56), (-w / 2 - 0.002, -h * 0.48)]
            p.put("saddle", solid(lid[::-1], 0.0055, 0.0015), Matrix.Translation((x, y + h * 0.46, z + d / 2 + 0.002)))
            belt(p, [(x, y + h * 0.46, z + d / 2 + 0.006), (x, y, z + d / 2 + 0.008), (x, y - h * 0.32, z + d / 2 + 0.005)], (0, 0, 1), 0.024)
            buckle(p, Matrix.Translation((x, y - h * 0.06, z + d / 2 + 0.012)))
    # Bedroll across the top, held by two belts.
    p.put("canvas", rolled(0.072, 4.2, 0.013, 0.430, 3, 0.03), Matrix.Translation((0, 0.535, 0.010)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    for x in (-0.105, 0.105):
        ring = [Vector((x, 0.535 + 0.076 * math.cos(t), 0.010 + 0.076 * math.sin(t))) for t in np.linspace(0, TAU, 40, endpoint=False)]
        belt(p, ring, lambda q: (0, q[1] - 0.535, q[2] - 0.010), 0.026, 0.0030, "saddle", True)
        belt(p, [(x, 0.478, 0.082), (x, 0.420, 0.118), (x, 0.330, 0.122), (x, 0.285, 0.116)], (0, 0, 1), 0.026)
        buckle(p, Matrix.Translation((x, 0.380, 0.127)), 0.036, 0.032)
    handle = [(-0.050, 0.600, 0.010), (-0.040, 0.640, 0.010), (0, 0.654, 0.010), (0.040, 0.640, 0.010), (0.050, 0.600, 0.010)]
    belt(p, handle, lambda q: (q[0] * 6, 1, 0), 0.026, 0.0045)
    # Shoulder straps behind.
    for x in (-0.095, 0.095):
        belt(p, [(x * 0.6, 0.440, -0.100), (x, 0.400, -0.150), (x * 1.3, 0.240, -0.165), (x * 1.5, 0.080, -0.112)], (0, 0, -1), 0.044, 0.0060)
    # Hung on the left: bottle, bandages, pouch.
    q = Piece("vales", 12)
    bottle(q, (0, 0, 0), 0.040, 0.150, 0.014)
    p.take(q, at(-0.205, 0.150, 0.078, 6, "Z") @ Matrix.Scale(1.45, 4))
    p.put("linen", rolled(0.026, 3.5, 0.007, 0.105, 5), at(-0.112, 0.230, 0.136, 5, "Z") @ Matrix.Scale(1.25, 4))
    p.put("linen", rolled(0.032, 3.5, 0.008, 0.120, 6), at(-0.145, 0.046, 0.150, 80, "Z") @ Matrix.Scale(1.3, 4))
    p.put("hemp", whipping(-0.014, 0.014, 0.034, 0.0022), at(-0.145, 0.046, 0.150, 80, "Z") @ Matrix.Scale(1.3, 4))
    q = Piece("vales", 13)
    sack(q, (0, 0, 0), 0.046, "plumcloth", 3)
    p.take(q, at(-0.066, 0.122, 0.172))
    p.put("copper", torus((-0.066, 0.214, 0.168), 0.013, 0.0026, "Z", 24, 8))
    p.put("copper", chain([(-0.176, 0.400, 0.060), (-0.205, 0.365, 0.070), (-0.205, 0.330, 0.064)], 0.0085, 0.0024))
    # Coil of line on the right.
    for k in range(5):
        ring = [(0.246 + 0.005 * k, 0.330 + 0.075 * math.cos(t), 0.020 + 0.050 * math.sin(t) + 0.004 * k) for t in np.linspace(0, TAU, 44, endpoint=False)]
        p.put("hemp", rope(ring, 0.0056, closed=True))
    p.put("hemp", whipping(-0.016, 0.016, 0.020, 0.0028), Matrix.Translation((0.256, 0.400, 0.028)))
    # Patch.
    p.put("canvas", box((-0.050, 0.352, 0.1190), (0.062, 0.058, 0.0030), 0.001, 2))
    for k in range(5):
        for s in (1, -1):
            u = -0.024 + 0.012 * k
            p.put("cord", sweep([(-0.050 + u, 0.352 + s * 0.024, 0.1205), (-0.050 + u, 0.352 + s * 0.030, 0.1235), (-0.050 + u, 0.352 + s * 0.036, 0.1195)], 0.0012, 5))
            p.put("cord", sweep([(-0.050 + s * 0.026, 0.352 + u, 0.1205), (-0.050 + s * 0.032, 0.352 + u, 0.1235), (-0.050 + s * 0.038, 0.352 + u, 0.1195)], 0.0012, 5))
    return p


@prop
def bandages():
    p = Piece("stillmere", 14)
    p.put("linen", rolled(0.036, 5.2, 0.0068, 0.080, 2, 0.05), at(-0.050, 0.040, -0.010))
    p.put("linen", rolled(0.024, 4.2, 0.0055, 0.070, 3, 0.04), at(0.042, 0.025, 0.035, 90, "Z") @ Matrix.Rotation(0.4, 4, "X"))
    m = at(0.040, 0.030, -0.040, 90, "Z")
    p.put("linen", rolled(0.028, 3.4, 0.008, 0.105, 4), m)
    p.put("hemp", whipping(-0.012, 0.012, 0.0295, 0.0021), m)
    tie_ends(p, (0.040, 0.063, -0.040), "hemp", 0.0021, 0.035, 5)
    return p


@prop
def flask_round():
    p = Piece("vales", 15)
    bottle(p, (0, 0, 0), 0.046, 0.150, 0.015)
    return p


@prop
def flask_squat():
    p = Piece("vales", 16)
    bottle(p, (0, 0, 0), 0.050, 0.110, 0.017)
    return p


@prop
def flask_tall():
    p = Piece("vales", 17)
    bottle(p, (0, 0, 0), 0.029, 0.165, 0.011)
    leaf = solid([(0, 0), (0.007, -0.012), (0.005, -0.028), (0, -0.036), (-0.005, -0.028), (-0.007, -0.012)][::-1], 0.0012, 0.0003)
    p.put("mossrag", leaf, at(0.013, 0.120, 0.012, 14, "Z"))
    return p


@prop
def drawstring_bags():
    p = Piece("stillmere", 18)
    sack(p, (-0.050, 0, 0), 0.052, "plumcloth", 1)
    sack(p, (0.062, 0, -0.012), 0.038, "plumcloth", 4)
    return p


@prop
def cord_snare():
    p = Piece("stillmere", 19)
    pts = []
    for k in range(90):
        t = TAU * k / 30
        w = 0.070 - 0.006 * k / 30
        pts.append((w * math.cos(t), 0.006 + 0.006 * k / 30, w * math.sin(t)))
    pts += [(0.045, 0.014, 0.075), (0.060, 0.010, 0.120)]
    p.put("hemp", rope(pts, 0.0048))
    p.put("oak", lathe([(0, -0.034), (0.010, -0.033), (0.0115, 0.0), (0.010, 0.033), (0, 0.034)], 18), at(0.062, 0.012, 0.126, 90, "Z"))
    p.put("copper", whipping(-0.010, 0.010, 0.0108, 0.0016), at(0.062, 0.012, 0.126, 90, "Z"))
    for t in (0.6, 3.6):
        m = Matrix.Translation((0.066 * math.cos(t), 0.013, 0.066 * math.sin(t))) @ Matrix.Rotation(-t, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X")
        p.put("copper", whipping(-0.010, 0.010, 0.0115, 0.0016), m)
    p.put("copper", torus((-0.076, 0.005, 0.060), 0.016, 0.0030, "Y", 28, 8))
    return p


@prop
def herb_bundle():
    p = Piece("stillmere", 20)
    rng = random.Random(8)
    for k in range(34):
        a, r = rng.uniform(0, TAU), 0.016 * math.sqrt(rng.random())
        lean = Vector((math.cos(a) * r * 1.8, 0, math.sin(a) * r * 1.8))
        y0, y1 = -0.090 - rng.uniform(0, 0.02), 0.070 + rng.uniform(0, 0.05)
        root = Vector((math.cos(a) * r, 0, math.sin(a) * r))
        path = [root * 1.5 + Vector((0, y0, 0)), root + Vector((0, 0, 0)), root + lean * 2.0 + Vector((0, y1, 0))]
        p.put("reed" if k % 3 else "mossreed", sweep(spline(path, 10), lambda f: 0.0017 * (1.1 - 0.5 * f), 5))
        if k % 2 == 0:
            tip = path[-1]
            for j in range(5):
                d = Vector((rng.uniform(-1, 1), rng.uniform(-0.2, 1), rng.uniform(-1, 1))).normalized()
                p.put("reed", ribbon([tip - Vector((0, 0.008 * j, 0)), tip - Vector((0, 0.008 * j, 0)) + d * 0.014, tip - Vector((0, 0.008 * j, 0)) + d * 0.026], 0.0065, k * 9 + j, 0.2, 0.0006, (d.z, 0.2, -d.x), 8))
    p.put("hemp", whipping(-0.014, 0.010, 0.0175, 0.0021))
    tie_ends(p, (0, 0.0, 0.021), "hemp", 0.0021, 0.04, 3)
    return p.turned(Matrix.Translation((0, 0.022, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))


@prop
def herb_net():
    p = Piece("stillmere", 21)
    r = 0.050
    p.put("reed", pebble((0, r * 1.05, 0), (r * 0.94, r * 1.05, r * 0.94), 4, 0.10, 4))
    rng = random.Random(2)
    for k in range(120):
        d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
        q = Vector((d.x * r * 0.93, r * 1.05 + d.y * r, d.z * r * 0.93))
        side = d.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
        p.put("reed" if k % 3 else "mossreed", sweep([q - side * 0.014, q + d * 0.005, q + side * 0.014 + d * 0.002], 0.0012, 4))
    for k in range(7):
        for way in (1, -1):
            pts = []
            for f in np.linspace(0.02, 1, 22):
                t = math.pi * (1 - f)
                a = TAU * k / 7 + way * f * 1.5
                pts.append((r * 1.06 * math.sin(t) * math.cos(a), r * 1.05 - r * 1.10 * math.cos(math.pi - t) * 1.0, r * 1.06 * math.sin(t) * math.sin(a)))
            p.put("hemp", sweep(pts, 0.0017, 6))
    p.put("hemp", whipping(r * 2.12, r * 2.36, 0.011, 0.0021))
    for k in range(16):
        a = k * 2.4
        d = Vector((math.cos(a) * 0.5, 1, math.sin(a) * 0.5))
        p.put("reed", sweep([(0, r * 2.2, 0), Vector((0, r * 2.4, 0)) + d * 0.012, Vector((0, r * 2.4, 0)) + d * (0.026 + 0.008 * (k % 3))], 0.0014, 5))
    return p


def flap(w, h, d, drop, thick=0.0050):
    """One hide from the back edge over the top and down the front, corners rounded."""
    path = [(-d / 2 + 0.002, h * 0.90), (-d / 2 + 0.004, h * 0.985), (0, h * 1.004), (d / 2 - 0.006, h * 0.992), (d / 2 + 0.0035, h * 0.93)]
    path += [(d / 2 + 0.006, h - 0.6 * drop), (d / 2 + 0.005, h - drop)]
    line = spline([(0, y, z) for z, y in path], 46)
    out = Shape()
    layers = []
    for lift in (thick, 0.0):
        rows, uvs, run = [], [], 0.0
        for k, q in enumerate(line):
            t = (Vector(line[min(k + 1, 45)]) - Vector(line[max(k - 1, 0)])).normalized()
            n = Vector((0, t.z, -t.y))
            run += (Vector(q) - Vector(line[k - 1])).length if k else 0.0
            left = drop - (h - q[1]) if q[2] > d / 2 - 0.001 else 1.0
            half = w / 2 - max(0.0, 0.022 - math.sqrt(max(0.0, 0.022**2 - max(0.0, 0.022 - left) ** 2)))
            rows.append([Vector((half * u, q[1], q[2])) + n * (lift - 0.0022 * abs(u) ** 8) for u in np.linspace(-1, 1, 21)])
            uvs.append([(half * u, run) for u in np.linspace(-1, 1, 21)])
        layers.append((rows, uvs))
    (top, uv), (low, _) = layers
    out.add(grid(top, uv))
    out.add(grid(low[::-1], uv[::-1]))
    for a, b, turn in ((top[-1], low[-1], False), (top[0], low[0], True), ([q[0] for q in top], [q[0] for q in low], False), ([q[-1] for q in top], [q[-1] for q in low], True)):
        strip = [a, b]
        suv = [[(0.006 * k, 0) for k in range(len(a))], [(0.006 * k, thick) for k in range(len(a))]]
        out.add(grid(strip[::-1] if turn else strip, suv[::-1] if turn else suv))
    return out


def satchel(w, h, d, seed, straps):
    p = Piece("vales", seed)
    p.put("saddle", soft_box((0, h / 2, 0), (w, h, d), 7, 0.06, seed))
    p.put("saddle", flap(w + 0.008, h, d, h * 0.62))
    for k in range(int(w / 0.009)):
        x = -w / 2 + 0.010 + k * 0.009
        p.put("cord", sweep([(x, h * 0.345, d / 2 + 0.0045), (x + 0.003, h * 0.345, d / 2 + 0.0058), (x + 0.006, h * 0.345, d / 2 + 0.0045)], 0.0007, 5))
    for x in straps:
        belt(p, [(x, h * 1.0, d / 2 - 0.004), (x, h * 0.90, d / 2 + 0.0065), (x, h * 0.45, d / 2 + 0.0075), (x, h * 0.18, d / 2 + 0.004)], (0, 0, 1), 0.017, 0.0024)
        buckle(p, Matrix.Translation((x, h * 0.42, d / 2 + 0.0115)), 0.024, 0.022)
    loop_ = [(-w / 2, h * 0.82, 0), (-w / 2 - 0.028, h * 0.62, 0.02), (-w / 2 - 0.036, h * 0.25, 0.034), (-w / 2 - 0.020, 0.004, 0.045), (0, 0.004, d / 2 + 0.040), (w / 2 + 0.024, 0.006, 0.035), (w / 2 + 0.030, h * 0.35, 0.02), (w / 2, h * 0.82, 0)]
    belt(p, loop_, lambda q: (q[0] * min(1.0, max(0.0, (q[1] - 0.005) / 0.05)) + 0.0001, 1.2 * w * max(0.0, 1 - q[1] / 0.05) + 0.004, 0), 0.017, 0.0026)
    return p


@prop
def belt_pouch():
    return satchel(0.110, 0.095, 0.050, 22, (0.0,))


@prop
def satchel_bag():
    p = satchel(0.190, 0.140, 0.075, 23, (-0.052, 0.052))
    belt(p, [(-0.035, 0.138, 0), (-0.028, 0.164, 0), (0, 0.172, 0), (0.028, 0.164, 0), (0.035, 0.138, 0)], lambda q: (q[0] * 5, 1, 0), 0.018, 0.0040)
    return p


@prop
def bedroll():
    p = Piece("vales", 24)
    m = Matrix.Translation((0, 0.076, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    p.put("canvas", rolled(0.074, 4.6, 0.0125, 0.420, 4, 0.02), m)
    for x in (-0.110, 0.110):
        ring = [Vector((x, 0.076 + 0.0785 * math.cos(t), 0.0785 * math.sin(t))) for t in np.linspace(0, TAU, 40, endpoint=False)]
        belt(p, ring, lambda q: (0, q[1] - 0.076, q[2]), 0.024, 0.0030, "saddle", True)
        buckle(p, Matrix.Translation((x, 0.100, 0.0800)) @ Matrix.Rotation(-0.3, 4, "X"), 0.034, 0.030)
    belt(p, [(-0.110, 0.156, 0.0), (-0.050, 0.176, 0), (0.050, 0.176, 0), (0.110, 0.156, 0)], (0, 1, 0), 0.024)
    return p


# ---------------------------------------------------------------- plate 78: materials
def timber(r, length, bark, seed):
    """Round of wood lying along X: end grain in rings, bark if it kept any."""
    p = Piece("stillmere", seed)
    rng = random.Random(seed)
    ph = [rng.uniform(0, TAU) for _ in range(5)]
    seg = 132 if bark else 56

    def edge(a, y):
        deep = 0.075 * (abs(math.sin(10.5 * a + 1.2 * math.sin(y * 40 + ph[0]))) ** 0.5) if bark else 0.0
        return r * (1 + 0.03 * math.sin(2 * a + ph[1]) + 0.02 * math.sin(3 * a + ph[2] + y * 6) - deep)

    rows, uvs = [], []
    for y in np.linspace(-length / 2, length / 2, 44):
        rows.append([(edge(a, y) * math.cos(a), y, edge(a, y) * math.sin(a)) for a in np.linspace(0, TAU, seg, endpoint=False)])
        uvs.append([(r * TAU * i / seg, y) for i in range(seg + 1)])
    p.put("bark" if bark else "limewood", grid(rows, uvs, ring=True))
    for s in (1, -1):
        cap, cuv = [], []
        for k, f in enumerate(np.linspace(1, 0.0, 18)):
            y = s * (length / 2 + 0.0012 * math.sin(k * 2.2) - 0.0012 * (k == 0))
            ring = [(edge(a, s * length / 2) * f * (0.93 if bark and k else 1) * math.cos(a), y, edge(a, s * length / 2) * f * (0.93 if bark and k else 1) * math.sin(a)) for a in np.linspace(0, TAU, seg, endpoint=False)]
            cap.append(ring)
            cuv.append([(f * r, TAU * r * 0.4 * i / seg) for i in range(seg + 1)])
        p.put("ash" if bark else "limewood", grid(cap if s > 0 else cap[::-1], cuv if s > 0 else cuv[::-1], ring=True))
        for k in range(5 if bark else 2):
            a = ph[k % 5]
            d = Vector((math.cos(a), 0, math.sin(a)))
            e = Vector((-d.z, 0, d.x)) * 0.0022
            tip, wide = d * r * (0.25 + 0.1 * (k % 3)), d * r * 0.90
            y = Vector((0, s * (length / 2 + 0.0016), 0))
            p.put("pitch", grid([[tip + y, tip + y], [wide + e + y, wide - e + y]][:: s], [[(0, 0), (0, 0)], [(0, 0.03), (0.004, 0.03)]]))
    return p.turned(Matrix.Translation((0, r * 0.97, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))


@prop
def pale_billet():
    return timber(0.040, 0.340, False, 31)


@prop
def bark_log():
    return timber(0.072, 0.360, True, 32)


def sheaf(seed, count, tall, top):
    """Stems tied near the foot and fanning out; `top(p, tip, way, k)` finishes each one."""
    p = Piece("stillmere", seed)
    rng = random.Random(seed)
    for k in range(count):
        a, r = k * 2.4, 0.026 * math.sqrt((k + 0.5) / count)
        root = Vector((math.cos(a), 0, math.sin(a))) * r
        h = tall * rng.uniform(0.80, 1.05)
        path = [root * 1.7, root + Vector((0, 0.115, 0)), root * 3.2 + Vector((0, h * 0.60, 0)), root * 5.6 + Vector((rng.uniform(-0.012, 0.012), h, 0))]
        dense = spline(path, 22)
        p.put("greenreed" if seed == 33 else "reed", sweep(dense, lambda f: 0.0034 * (1.05 - 0.55 * f), 7))
        way = (Vector(dense[-1]) - Vector(dense[-3])).normalized()
        top(p, Vector(dense[-1]), way, k, rng)
        if k % 3 == 0:
            s = dense[8]
            d = Vector((math.cos(a + 0.6), 0, math.sin(a + 0.6)))
            p.put("greenreed" if seed == 33 else "reed", ribbon([s, Vector(s) + d * 0.05 + Vector((0, 0.11, 0)), Vector(s) + d * 0.13 + Vector((0, 0.13, 0)), Vector(s) + d * 0.20 + Vector((0, 0.07, 0))], 0.010, k, 0.1, 0.0008, (-d.x * 0.6, 1, -d.z * 0.6)))
    p.put("ochrecord", whipping(0.100, 0.128, 0.0275, 0.0030))
    tie_ends(p, (0, 0.114, 0.034), "ochrecord", 0.0030, 0.05, 4)
    return p


@prop
def green_reeds():
    def plume(p, tip, way, k, rng):
        for j in range(12):
            d = (way + Vector((rng.uniform(-0.6, 0.6), 0, rng.uniform(-0.6, 0.6)))).normalized()
            q = tip - way * 0.006 * j
            p.put("reed", sweep([q, q + d * 0.012, q + d * 0.024 - Vector((0, 0.004, 0))], lambda f: 0.0018 * (1.1 - f), 4))

    return sheaf(33, 30, 0.52, plume)


@prop
def cattails():
    def head(p, tip, way, k, rng):
        m = aim(way, tip - way * 0.075)
        p.put("bark", lathe([(0, 0), (0.0070, 0.003), (0.0088, 0.012), (0.0088, 0.050), (0.0068, 0.060), (0, 0.063)], 14), m) if k % 2 == 0 else None
        p.put("reed", sweep([tip, tip + way * 0.016], lambda f: 0.0016 * (1.05 - f), 5))

    return sheaf(34, 26, 0.50, head)


def folded_hide(slot, seed):
    """A hide folded over twice, its free corner thrown back; stitched hem and one eyelet."""
    p = Piece("stillmere", seed)
    d, w, thick = 0.105, 0.150, 0.0040
    path = [(d, 0.0045), (0.3 * d, 0.0050), (-0.8 * d, 0.0060), (-1.02 * d, 0.0150), (-0.82 * d, 0.0250), (0.2 * d, 0.0215)]
    path += [(0.86 * d, 0.0240), (1.02 * d, 0.0330), (0.84 * d, 0.0420), (0.2 * d, 0.0390), (-0.52 * d, 0.0400)]
    line = spline([(0, y, z) for z, y in path], 110)
    run, m = [0.0], 41
    for a, b in zip(line, line[1:]):
        run.append(run[-1] + math.dist(a, b))

    def spot(k, u, lift):
        q = Vector(line[k])
        t = (Vector(line[min(k + 1, 109)]) - Vector(line[max(k - 1, 0)])).normalized()
        n = Vector((0, t.z, -t.y))
        f = k / 109
        wide = w * (1 - 0.16 * f + 0.05 * math.sin(5 * f + seed) + 0.030 * math.sin(9 * f + 2 * u))
        wave = 0.0050 * math.sin(3.2 * u + seed) * (0.2 + f) + 0.0026 * math.sin(7 * u + 5 * f)
        droop = -0.55 * q.y * max(0.0, abs(u) - 0.72) / 0.28 * (0.4 + 0.6 * f)
        curl = 0.030 * max(0.0, u + 3.2 * (f - 0.72) - 0.75) ** 2 * 1.4
        out = Vector((wide * u, q.y + wave + droop + curl, q.z + 0.006 * math.sin(4 * u + seed) * f)) + n * lift
        out.y = max(0.0008, out.y)
        return out

    us = np.linspace(-1, 1, m)
    top = [[spot(k, u, -thick / 2) for u in us] for k in range(110)]
    low = [[spot(k, u, thick / 2) for u in us] for k in range(110)]
    uv = [[(w * u, run[k]) for u in us] for k in range(110)]
    p.put(slot, grid(top, uv))
    p.put(slot, grid(low[::-1], uv[::-1]))
    for a, b, turn in ((top[-1], low[-1], False), (top[0], low[0], True), ([q[0] for q in top], [q[0] for q in low], False), ([q[-1] for q in top], [q[-1] for q in low], True)):
        suv = [[(0.004 * k, 0) for k in range(len(a))], [(0.004 * k, thick) for k in range(len(a))]]
        strip = [a, b]
        p.put(slot, grid(strip[::-1] if turn else strip, suv[::-1] if turn else suv))
    for j in range(3, m - 3):
        a, b = spot(100, us[j] * 0.97, 0.0), spot(100, (us[j] + 0.028) * 0.97, 0.0)
        up = Vector((0, thick * 0.55, 0))
        p.put("ochrecord", sweep([a + up, (a + b) / 2 + up + Vector((0, 0.0012, 0)), b + up], 0.0010, 5))
    p.put("castiron", torus(tuple(spot(96, -0.80, 0.0) + Vector((0, thick * 0.6, 0))), 0.0060, 0.0018, "Y", 24, 8))
    return p


@prop
def hide_green():
    return folded_hide("hide", 35)


@prop
def hide_brown():
    return folded_hide("leather", 36)


@prop
def iron_ingot():
    p = Piece("stillmere", 37)
    p.put("castiron", box((0, 0, 0), (0.130, 0.040, 0.060), 0.0045, 3, taper=0.80), Matrix.Translation((0, 0.020, 0)))
    p.put("castiron", box((0, 0.0405, 0), (0.060, 0.0024, 0.020), 0.0010, 2))
    return p


@prop
def thread_spool():
    p = Piece("stillmere", 38)
    p.put("ash", lathe([(0, 0), (0.023, 0), (0.024, 0.003), (0.023, 0.008), (0.012, 0.012), (0.0115, 0.050), (0.023, 0.054), (0.024, 0.059), (0.023, 0.062), (0.006, 0.062), (0.005, 0.040), (0, 0.040)], 36, 0.0008))
    for r in (0.0140, 0.0156, 0.0172, 0.0188):
        p.put("goldthread", whipping(0.0125, 0.0495, r, 0.0009))
    p.put("goldthread", sweep(spline([(0.0195, 0.022, 0), (0.026, 0.008, 0.012), (0.040, 0.0014, 0.030), (0.020, 0.0014, 0.045), (-0.030, 0.0014, 0.036)], 30), 0.0012, 6))
    return p


@prop
def heron_feather():
    p = Piece("floe", 39)
    rng = random.Random(3)
    spine = lambda f: Vector((-0.150 + 0.300 * f, 0.004 + 0.020 * math.sin(f * 2.6), 0.018 * math.sin(f * 2.2)))  # noqa: E731
    p.put("oldbone", sweep([spine(f) for f in np.linspace(0, 0.985, 40)], lambda f: 0.0023 * (1.08 - f), 8))
    for s in (1, -1):
        n = 150
        for k in range(n):
            f = 0.16 + 0.83 * k / n
            wide = (0.043 if s > 0 else 0.028) * math.sin(min(1.0, (f - 0.10) * 2.6) * math.pi / 2) * (1 - max(0.0, f - 0.72) / 0.29) ** 0.6
            if rng.random() < 0.05:
                continue
            q, d = spine(f), (spine(min(1, f + 0.01)) - spine(f - 0.01)).normalized()
            side = Vector((0, 0, s))
            way = side * 0.80 + d * 0.62
            path = [q, q + way * wide * 0.5 + Vector((0, 0.0030, 0)), q + way * wide + d * wide * 0.25 + Vector((0, 0.0006, 0))]
            p.put("heronfeather" if f < 0.78 + 0.03 * math.sin(k) else "darkfeather", ribbon(path, 0.0046, k, 0.10, 0.0005, (0, 1, 0), 5))
    for k in range(16):
        a = k * 2.4
        q = spine(0.10 + 0.004 * k)
        d = Vector((0.5, 0.35 * math.sin(a), math.cos(a)))
        p.put("feather", sweep(spline([q, q + d * 0.010, q + d * 0.020 + Vector((0.004, 0.002, 0))], 6), lambda f: 0.0007 * (1.1 - f), 4))
    return p


@prop
def raw_clay():
    p = Piece("stillmere", 40)
    rng = random.Random(5)
    for k in range(22):
        a = k * 2.4
        if k < 15:
            level = 0 if k < 8 else 1 if k < 13 else 2
            r = (0.046, 0.027, 0.006)[level]
            s = rng.uniform(0.044, 0.062)
            q = (r * math.cos(a), s * 0.42 + 0.028 * level, r * 0.85 * math.sin(a))
        else:
            r, s = rng.uniform(0.078, 0.110), rng.uniform(0.008, 0.017)
            q = (r * math.cos(a), s * 0.42, r * 0.8 * math.sin(a))
        p.put("rawclay", hewn(q, (s * 1.15, s, s * 1.05), 14, 0.16, 20 + k, s * 0.07))
    return p


@prop
def river_stones():
    p = Piece("stillmere", 41)
    for k, (x, y, z, a, b, c) in enumerate(((-0.045, 0.026, -0.010, 0.046, 0.028, 0.040), (0.050, 0.022, 0.010, 0.040, 0.024, 0.034), (0.002, 0.020, 0.050, 0.038, 0.021, 0.030), (0.002, 0.066, 0.000, 0.040, 0.024, 0.034), (0.075, 0.008, 0.062, 0.012, 0.008, 0.010), (-0.080, 0.007, 0.050, 0.010, 0.007, 0.009))):
        p.put("stone" if k % 2 else "slate", pebble((x, y, z), (a, b, c), k + 9, 0.07, 4))
    return p


@prop
def cord_hank():
    p = Piece("stillmere", 42)
    for k in range(4):
        ring = [((0.040 - 0.0035 * (k % 2)) * math.cos(t), 0.005 + 0.0068 * (k // 2) + 0.0015 * math.sin(3 * t + k), (0.040 - 0.0035 * (k % 2)) * math.sin(t)) for t in np.linspace(0, TAU, 44, endpoint=False)]
        p.put("ochrecord", rope(ring, 0.0044, closed=True))
    p.put("ochrecord", rope(spline([(0.052, 0.004, 0.030), (0.040, 0.018, 0.008), (0.028, 0.010, -0.004), (0.046, 0.006, -0.014), (0.085, 0.004, -0.006)], 24), 0.0044))
    p.put("ochrecord", rope(spline([(0.040, 0.020, 0.004), (0.050, 0.012, 0.020), (0.075, 0.004, 0.032), (0.098, 0.004, 0.022)], 18), 0.0044))
    return p


@prop
def tied_planks():
    p = Piece("stillmere", 43)
    rng = random.Random(4)
    for k in range(9):
        p.put("tarwood" if k % 3 else "bark", plank((0.004 * math.sin(k * 3), 0.010 + 0.019 * (k // 3), -0.050 + 0.050 * (k % 3) + 0.004 * math.cos(k)), (0.260 + 0.030 * rng.random(), 0.017, 0.047), 60 + k, "X", 6, 0.002))
    for x in (-0.070, 0.070):
        lashing(p, (x, 0.029, 0), (0.030, 0.078), "ochrecord", 0.0028, 3)
        tie_ends(p, (x, 0.064, 0.02), "ochrecord", 0.0026, 0.04, 3)
    return p


@prop
def plank_raft():
    p = Piece("stillmere", 44)
    rng = random.Random(7)
    for k in range(9):
        p.put("tarwood", plank((0.012 * math.sin(k * 2.3), 0.050, -0.320 + 0.080 * k), (0.92 + 0.10 * rng.random(), 0.036, 0.074), 80 + k, "X", 8, 0.004))
    for x in (-0.33, 0.33):
        p.put("tarwood", plank((x, 0.017, 0), (0.070, 0.034, 0.74), 95 + int(x * 9), "Z", 8, 0.004))
        for k in range(8):
            z = -0.280 + 0.080 * k
            for way in (1, -1):
                pts = []
                for w in np.linspace(0, TAU, 30, endpoint=False):
                    c, s = (math.copysign(abs(q) ** 0.5, q) for q in (math.cos(w), math.sin(w)))
                    pts.append((x + way * c * 0.040, 0.042 + s * 0.031, z + c * 0.030))
                p.put("ochrecord", sweep(pts, 0.0036, 6, closed=True))
        tie_ends(p, (x, 0.076, 0.33), "ochrecord", 0.0036, 0.09, 5)
    a, b = weave(0.300, 0.420, 11, 15, 0.0026)
    p.put("mossreed", a, at(-0.10, 0.074, 0.06))
    p.put("reed", b, at(-0.10, 0.074, 0.06))
    p.take(timber(0.036, 0.330, False, 45), at(-0.08, 0.076, -0.05, 18))
    p.take(green_reeds(), at(-0.27, 0.105, 0.135, 100) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Scale(0.75, 4))
    p.take(folded_hide("leather", 36), at(0.17, 0.070, 0.02, -24))
    p.take(iron_ingot(), at(0.20, 0.110, -0.02, 30) @ Matrix.Scale(0.8, 4))
    p.take(thread_spool(), at(0.10, 0.108, 0.05) @ Matrix.Scale(0.8, 4))
    return p


# ---------------------------------------------------------------- plate 79: the workshop
def small_blade(p, m, length, wide, grip_slot, curve=0.0, guard="bronze"):
    """Sword or knife for a rack, tip on +Y from its guard."""
    q = Piece("vales", 1)
    left = [(-wide / 2, 0.0), (-wide * 0.48 - curve * 0.2, length * 0.45), (-wide * 0.30 + curve * 0.4, length * 0.82), (curve, length)]
    right = [(wide / 2, 0.0), (wide * 0.48 - curve * 0.2, length * 0.45), (wide * 0.42 + curve * 0.4, length * 0.82), (curve, length)]
    q.put("slatesteel", blade(left, right, wide * 0.20, 0.34, None, 40, double=not curve, taper=0.5, nicks=2))
    q.put(guard, box((0, -0.006, 0), (wide * 2.6, 0.013, wide * 0.55), 0.003, 2))
    q.put(grip_slot, whipping(-0.105, -0.012, 0.0125, 0.0030))
    q.put("oak", lathe([(0, -0.110), (0.0120, -0.109), (0.0120, -0.010), (0, -0.009)], 16))
    q.put(guard, pebble((0, -0.120, 0), (0.017, 0.016, 0.015), 3, 0.04, 3))
    p.take(q, m)


def flanged(p, y, r):
    """Mace head: a core with seven steel ribs and a point."""
    p.put("castiron", turned([(0, y - r * 1.15), (r * 0.42, y - r * 1.1), (r * 0.52, y), (r * 0.42, y + r * 1.0), (r * 0.18, y + r * 1.35), (0, y + r * 1.7)], 28))
    rib = [(r * 0.30, y - r * 0.95), (r * 0.78, y - r * 0.55), (r * 1.0, y + r * 0.10), (r * 0.74, y + r * 0.62), (r * 0.30, y + r * 0.98)]
    for k in range(7):
        p.put("castiron", solid(rib, r * 0.17, r * 0.05), Matrix.Rotation(TAU * k / 7, 4, "Y"))


def small_pole(p, m, length, head):
    """Spear, axe or mace for a rack, foot at the origin."""
    q = Piece("vales", 2)
    q.put("oak", lathe([(0, 0), (0.0125, 0.002), (0.0135, length * 0.5), (0.0120, length), (0, length + 0.001)], 16))
    q.put("bronze", ring_band(length - 0.030, 0.012, 0.0125, 0.0030, 22))
    q.put("bronze", ring_band(0.020, 0.014, 0.0130, 0.0030, 22))
    y = length
    if head == "spear":
        side = [(0.010, y - 0.010), (0.013, y + 0.030), (0.026, y + 0.065), (0.016, y + 0.130), (0, y + 0.190)]
        q.put("slatesteel", blade([(-a, b) for a, b in side], side, 0.0130, 0.36, None, 40, double=True, taper=0.4, nicks=1))
    elif head == "axe":
        for s in (1, -1):
            q.put("slatesteel", blade([(s * 0.006, y - 0.020), (s * 0.020, y + 0.012), (s * 0.006, y + 0.045)], [(s * 0.075, y - 0.050), (s * 0.096, y + 0.012), (s * 0.075, y + 0.075)], 0.0120, 0.26, None, 40, taper=1.0, nicks=2, seed=4 + s))
        q.put("slatesteel", box((0, y + 0.012, 0), (0.034, 0.066, 0.032), 0.005, 2))
    else:
        flanged(q, y + 0.034, 0.040)
        q.put("bronze", ring_band(y - 0.008, 0.008, 0.0150, 0.0040, 22))
    p.take(q, m)


def bracket(p, centre, size, along="Y"):
    p.put("castiron", box(centre, size, 0.004, 2))
    x, y, z = size
    for a in (-0.32, 0.32):
        for b in (-0.32, 0.32):
            p.put("castiron", rivet((centre[0] + a * x, centre[1] + b * y, centre[2] + z / 2), (0, 0, 1), 0.0070))


def book(p, m, w, h, d, slot):
    q = Piece("vales", 3)
    q.put(slot, box((0, d, 0), (w, 0.005, h), 0.0015, 2))
    q.put(slot, box((0, 0.0025, 0), (w, 0.005, h), 0.0015, 2))
    q.put(slot, box((-w / 2, d / 2, 0), (0.007, d + 0.004, h), 0.0030, 3))
    q.put("parchment", box((0.003, d / 2, 0), (w - 0.012, d - 0.005, h - 0.012), 0.001, 1))
    for s in (1, -1):
        q.put("bronze", box((w / 2 - 0.012, d + 0.001, s * (h / 2 - 0.012)), (0.026, 0.007, 0.026), 0.002, 2))
    p.take(q, m)


def candle(p, spot, tall=0.060):
    m = Matrix.Translation(spot)
    p.put("bronze", lathe([(0, 0), (0.036, 0), (0.038, 0.004), (0.020, 0.010), (0.016, 0.020), (0.022, 0.026), (0.015, 0.027), (0, 0.027)], 30, 0.0008), m)
    p.put("wax", lathe([(0, 0.022), (0.0135, 0.022), (0.0130, 0.022 + tall), (0.0090, 0.024 + tall), (0, 0.022 + tall)], 20, 0.001, wobble=0.0008), m)
    p.put("flame", lathe([(0, 0.028 + tall), (0.0052, 0.036 + tall), (0.0058, 0.043 + tall), (0.0030, 0.056 + tall), (0, 0.068 + tall)], 14), m)


@prop
def binder_workbench():
    p = Piece("vales", 51)
    w, h, d = 1.70, 0.86, 0.72
    for k in range(5):
        p.put("oak", plank((0, h - 0.030, -d / 2 + 0.072 + 0.144 * k), (w, 0.060, 0.141), 100 + k, "X", 5, 0.005))
    for x in (-w / 2 + 0.10, w / 2 - 0.10):
        for z in (-d / 2 + 0.09, d / 2 - 0.09):
            p.put("oak", plank((x, (h - 0.06) / 2, z), (0.120, h - 0.06, 0.120), 110 + int(x * 7 + z * 9), "Y", 5, 0.007))
            p.put("oak", box((x, 0.030, z), (0.150, 0.060, 0.150), 0.008, 2))
            p.put("castiron", box((x, h - 0.095, z), (0.130, 0.060, 0.130), 0.004, 2))
        p.put("oak", plank((x, 0.20, 0), (0.070, 0.090, d - 0.24), 120 + int(x * 5), "Z"))
    for s in (1, -1):
        for z in (-d / 2 + 0.02, d / 2 - 0.02):
            p.put("castiron", box((s * (w / 2 - 0.050), h - 0.030, z), (0.115, 0.074, 0.052), 0.005, 2))
            for a in (-0.030, 0.030):
                p.put("castiron", rivet((s * (w / 2 - 0.050) + a, h - 0.030, z + math.copysign(0.027, z)), (0, 0, z), 0.0085))
    for k in range(4):
        p.put("oak", plank((0, 0.258, -0.225 + 0.150 * k), (w - 0.22, 0.026, 0.146), 130 + k, "X"))
    for z in (-d / 2 + 0.10, d / 2 - 0.10):
        p.put("oak", plank((0, h - 0.120, z), (w - 0.30, 0.110, 0.036), 140 + int(z * 9), "X"))
    # Drawer.
    p.put("oak", box((0.30, h - 0.185, d / 2 - 0.085), (0.440, 0.120, 0.034), 0.005, 2))
    p.put("bronze", torus((0.30, h - 0.200, d / 2 - 0.056), 0.022, 0.0040, "Z", 26, 8))
    p.put("oak", box((0.30, 0.480, 0.0), (0.480, 0.020, d - 0.16), 0.003, 2))
    for x in (0.055, 0.545):
        p.put("oak", plank((x, 0.530, 0), (0.026, 0.530, d - 0.16), 144 + int(x * 9), "Y"))
    for x in (0.12, 0.30, 0.48):
        p.put("bronze", rivet((x, h - 0.145, d / 2 - 0.066), (0, 0, 1), 0.0060))
    p.put("oak", box((-0.62, h + 0.030, 0.10), (0.190, 0.060, 0.240), 0.005, 2))
    p.put("pitch", box((-0.62, h + 0.0615, 0.10), (0.160, 0.0030, 0.210), 0.001, 1))
    for k in range(4):
        p.put("bronze" if k % 2 else "castiron", lathe([(0, -0.085), (0.0075, -0.084), (0.0085, 0.02), (0.0045, 0.030), (0.0045, 0.082), (0, 0.084)], 14), at(-0.665 + 0.030 * k, h + 0.070, 0.10, 90, "X"))
    # Vice at the left front corner.
    p.put("oak", plank((-w / 2 + 0.10, h - 0.130, d / 2 + 0.085), (0.200, 0.260, 0.070), 150, "Y", 4, 0.007))
    screw = [((0.017 if k % 2 else 0.013), k * 0.0062) for k in range(38)]
    p.put("castiron", lathe([(0, 0)] + screw + [(0, 0.236)], 22, 0.0), Matrix.Translation((-w / 2 + 0.10, h - 0.150, d / 2 + 0.010)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    p.put("castiron", lathe([(0, 0), (0.030, 0.0), (0.032, 0.010), (0.030, 0.034), (0, 0.035)], 24), Matrix.Translation((-w / 2 + 0.10, h - 0.150, d / 2 + 0.215)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    p.put("castiron", lathe([(0, -0.13), (0.013, -0.128), (0.014, -0.112), (0.0085, -0.106), (0.0085, 0.106), (0.014, 0.112), (0.013, 0.128), (0, 0.13)], 18), at(-w / 2 + 0.10, h - 0.150, d / 2 + 0.232, 38, "Z"))
    # Back frame with weapons.
    for x in (-0.72, 0.12):
        p.put("oak", plank((x, h + 0.300, -d / 2 + 0.055), (0.085, 0.600, 0.085), 160 + int(x * 9)))
        p.put("stone", hewn((x, h + 0.560, -d / 2 + 0.055), (0.130, 0.090, 0.130), 5, 0.07, 170 + int(x * 9), 0.007))
        bracket(p, (x, h + 0.040, -d / 2 + 0.100), (0.105, 0.080, 0.012))
    p.put("oak", plank((-0.30, h + 0.470, -d / 2 + 0.055), (0.80, 0.085, 0.060), 175, "X"))
    for x, slot, curve in ((-0.56, "navycloth", 0.0), (-0.36, "redsilk", 0.045)):
        small_blade(p, Matrix.Translation((x, h + 0.520, -d / 2 + 0.110)) @ Matrix.Rotation(math.pi, 4, "Z"), 0.430, 0.042, slot, curve, "gold")
        for s in (1, -1):
            p.put("castiron", sweep([(x + s * 0.020, h + 0.490, -d / 2 + 0.085), (x + s * 0.020, h + 0.488, -d / 2 + 0.125), (x + s * 0.020, h + 0.505, -d / 2 + 0.135)], 0.0045, 8))
    small_pole(p, Matrix.Translation((-0.12, h + 0.004, -d / 2 + 0.120)), 0.640, "spear")
    small_pole(p, Matrix.Translation((-0.01, h + 0.004, -d / 2 + 0.120)), 0.480, "mace")
    # On the top: open book, papers with a seal, books, candle, tools, cloth.
    for s in (1, -1):
        rows, uvs = [], []
        for f in np.linspace(0, 1, 14):
            y = h + 0.008 + 0.020 * math.sin(math.pi * min(1.0, f * 1.05)) * (1 - 0.55 * f)
            rows.append([(-0.24 + s * 0.150 * f, y, 0.08 + q) for q in (-0.105, 0.0, 0.105)])
            uvs.append([(q, 0.15 * f) for q in (-0.105, 0.0, 0.105)])
        p.put("parchment", grid(rows if s < 0 else rows[::-1], uvs if s < 0 else uvs[::-1]))
        for k in range(11):
            q = [(-0.24 + s * f * 0.150, h + 0.0092 + 0.020 * math.sin(math.pi * min(1.0, f * 1.05)) * (1 - 0.55 * f), 0.08 - 0.080 + 0.015 * k) for f in np.linspace(0.16, 0.86 - 0.12 * (k % 3), 9)]
            p.put("tarred", sweep(q, 1.0, section=[(-0.0012, 0), (0, 0.0004), (0.0012, 0)], up=[(0, 1, 0)] * 9))
    p.put("navyhide", box((-0.24, h + 0.004, 0.08), (0.320, 0.007, 0.226), 0.002, 2))
    for k, (x, z, t) in enumerate(((0.08, 0.10, 18), (0.16, 0.04, -12), (0.04, -0.03, 34))):
        rows = [[(u * 0.075, 0.0016 + 0.0022 * k + 0.0030 * abs(u) ** 3 * (1 + math.sin(v * 3 + k)), v * 0.100) for u in np.linspace(-1, 1, 11)] for v in np.linspace(-1, 1, 13)]
        uvs = [[(u * 0.075, v * 0.1) for u in np.linspace(-1, 1, 11)] for v in np.linspace(-1, 1, 13)]
        p.put("parchment", grid(rows[::-1], uvs[::-1]), at(x, h, z, t))
        p.put("parchment", grid(rows, uvs), at(x, h - 0.0004, z, t))
    p.put("vermilion", lathe([(0, 0), (0.019, 0), (0.021, 0.003), (0.016, 0.006), (0.013, 0.0045), (0, 0.0045)], 24, 0.0006, wobble=0.0008), at(0.13, h + 0.005, 0.09))
    book(p, at(0.33, h, -0.16, 8), 0.190, 0.250, 0.046, "navyhide")
    book(p, at(0.335, h + 0.052, -0.16, -6), 0.175, 0.235, 0.038, "oxblood")
    book(p, at(0.33, h + 0.096, -0.165, 14), 0.165, 0.220, 0.034, "navyhide")
    candle(p, (0.56, h, -0.18), 0.095)
    for k in range(5):
        m = at(0.42 + 0.050 * k, h + 0.010, 0.09, 90 + 6 * math.sin(k * 2), "X")
        p.put("oak", lathe([(0, -0.055), (0.0085, -0.054), (0.0098, -0.02), (0.0080, 0.0), (0, 0.001)], 14), m)
        p.put("castiron", box((0, 0.034, 0), (0.0110 - 0.002 * (k % 3), 0.070, 0.0055), 0.0014, 2), m)
    for x, z in ((0.70, -0.06), (0.72, 0.06)):
        p.put("bronze", lathe([(0, 0), (0.026, 0), (0.030, 0.010), (0.026, 0.040), (0.030, 0.046), (0.024, 0.047), (0.022, 0.012), (0, 0.010)], 26, 0.0008), at(x, h, z))
    runner = ribbon([(0.0, h + 0.004, 0.20), (0.0, h + 0.004, d / 2 - 0.02), (0.0, h - 0.010, d / 2 + 0.012), (0.004, h - 0.10, d / 2 + 0.016), (0.0, h - 0.20, d / 2 + 0.018)], 0.180, 3, 0.04, 0.004, (0, 0.8, 0.6))
    p.put("navycloth", runner, at(-0.02, 0, 0))
    # On the shelf below.
    book(p, at(-0.36, 0.272, 0.02, 80), 0.180, 0.240, 0.040, "oxblood")
    book(p, at(-0.36, 0.318, 0.02, 92), 0.170, 0.230, 0.034, "navyhide")
    for k in range(3):
        p.put("parchment", rolled(0.024, 3.2, 0.004, 0.300, k + 2), at(-0.02 + 0.03 * k, 0.298 + 0.034 * (k == 1), 0.02 + 0.045 * (k - 1), 90, "X"))
    p.put("oak", box((0.28, 0.330, 0.0), (0.230, 0.115, 0.170), 0.006, 2))
    for x in (0.20, 0.36):
        p.put("bronze", box((x, 0.330, 0.0), (0.018, 0.121, 0.176), 0.002, 2))
    p.put("redsilk", rolled(0.042, 4, 0.009, 0.360, 7), at(0.55, 0.315, 0, 90, "X"))
    return p


@prop
def weapon_wall_rack():
    p = Piece("vales", 52)
    w, h = 1.10, 0.78
    for x in (-w / 2, w / 2):
        p.put("oak", plank((x, h / 2, 0), (0.090, h, 0.080), 200 + int(x * 9)))
        for y in (0.030, h - 0.030):
            p.put("stone", hewn((x, y, 0.004), (0.140, 0.100, 0.110), 5, 0.07, 205 + int(x * 9 + y * 3), 0.007))
            bracket(p, (x * 0.86, y, 0.046), (0.110, 0.070, 0.012))
    for k in range(5):
        p.put("stone", plank((0, 0.115 + 0.137 * k, -0.012), (w - 0.09, 0.133, 0.030), 210 + k, "X"))
    for y in (0.560, 0.200):
        p.put("oak", plank((0, y, 0.030), (w - 0.09, 0.060, 0.040), 220 + int(y * 9), "X"))
    small_pole(p, Matrix.Translation((-0.42, -0.06, 0.080)), 0.780, "spear")
    small_blade(p, Matrix.Translation((-0.27, 0.600, 0.075)) @ Matrix.Rotation(math.pi, 4, "Z"), 0.480, 0.042, "navycloth", 0, "gold")
    small_blade(p, Matrix.Translation((-0.13, 0.600, 0.075)) @ Matrix.Rotation(math.pi, 4, "Z"), 0.460, 0.038, "redsilk", 0, "gold")
    small_pole(p, Matrix.Translation((0.10, 0.02, 0.080)), 0.700, "axe")
    small_pole(p, Matrix.Translation((0.29, 0.02, 0.080)), 0.660, "mace")
    for x, slot in ((0.00, "navycloth"), (0.20, "navycloth")):
        small_blade(p, Matrix.Translation((x, 0.250, 0.082)) @ Matrix.Rotation(math.pi, 4, "Z"), 0.170, 0.030, slot, 0, "gold")
    for x in (-0.42, -0.27, -0.13, 0.10, 0.29):
        for s in (1, -1):
            p.put("castiron", sweep(spline([(x + s * 0.022, 0.560, 0.048), (x + s * 0.022, 0.556, 0.092), (x + s * 0.019, 0.572, 0.106)], 10), 0.0046, 8))
    p.put("castiron", chain([(0.20, 0.080, 0.082), (0.27, 0.020, 0.082), (0.38, 0.030, 0.082), (0.44, 0.100, 0.070)], 0.0100, 0.0030))
    # Lantern on the right post.
    lan = Matrix.Translation((w / 2 + 0.085, 0.330, 0.050))
    p.put("castiron", lathe([(0, 0), (0.042, 0), (0.044, 0.010), (0.038, 0.014), (0, 0.014)], 6, 0.001), lan)
    p.put("castiron", lathe([(0, 0.128), (0.044, 0.120), (0.046, 0.128), (0.020, 0.158), (0.008, 0.166), (0, 0.167)], 6, 0.001), lan)
    p.put("flame", lathe([(0, 0.022), (0.022, 0.026), (0.026, 0.060), (0.018, 0.100), (0, 0.112)], 18), lan)
    for k in range(6):
        a = TAU * k / 6
        p.put("castiron", box((0.039 * math.cos(a), 0.068, 0.039 * math.sin(a)), (0.0065, 0.112, 0.0065), 0.001, 1), lan)
    p.put("castiron", sweep(spline([(w / 2 + 0.040, 0.540, 0.050), (w / 2 + 0.070, 0.560, 0.050), (w / 2 + 0.088, 0.530, 0.050), (w / 2 + 0.085, 0.494, 0.050)], 16), 0.0055, 8))
    return p


@prop
def tool_hanger():
    p = Piece("vales", 53)
    w, top = 0.80, 0.62
    p.put("oak", plank((0, top, 0.020), (w, 0.080, 0.055), 230, "X", 5, 0.006))
    for x in (-w / 2 + 0.045, w / 2 - 0.045):
        bracket(p, (x, top, 0.050), (0.090, 0.110, 0.012))
    kinds = ("mace", "red", "fork", "rod", "blue")
    for k, kind in enumerate(kinds):
        x = -0.25 + 0.125 * k
        p.put("castiron", sweep(spline([(x, top - 0.020, 0.050), (x, top - 0.050, 0.075), (x, top - 0.085, 0.072), (x, top - 0.080, 0.052)], 14), 0.0050, 8))
        p.put("hemp", torus((x, top - 0.098, 0.066), 0.016, 0.0034, "X", 22, 7, 1.5))
        m = Matrix.Translation((x, top - 0.125, 0.066)) @ Matrix.Rotation(math.pi, 4, "Z")
        long = 0.36 + 0.03 * (k % 2)
        p.put("oak", lathe([(0, 0), (0.0120, 0.002), (0.0130, long * 0.5), (0.0120, long), (0, long + 0.001)], 16), m)
        p.put("bronze", ring_band(0.018, 0.013, 0.0125, 0.0032, 22), m)
        p.put("bronze", ring_band(long - 0.050, 0.010, 0.0125, 0.0032, 22), m)
        if kind in ("red", "blue"):
            p.put("redsilk" if kind == "red" else "navycloth", whipping(0.050, long - 0.080, 0.0128, 0.0032), m)
        if kind == "fork":
            for s in (1, -1):
                p.put("slatesteel", sweep(spline([(0, long - 0.010, 0), (s * 0.026, long + 0.014, 0), (s * 0.028, long + 0.060, 0), (s * 0.024, long + 0.120, 0)], 20), lambda f: 0.0062 * (1.05 - 0.9 * f**2), 8), m)
        elif kind == "mace":
            knob = Piece("vales", 4)
            flanged(knob, long + 0.026, 0.030)
            p.take(knob, m)
        else:
            p.put("castiron", lathe([(0, long - 0.012), (0.017, long - 0.010), (0.019, long + 0.012), (0.012, long + 0.030), (0, long + 0.034)], 20, 0.001, facets=8), m)
    return p


@prop
def grindstone():
    p = Piece("vales", 54)
    r, y = 0.300, 0.520
    side = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    prof = [(0, -0.050), (0.060, -0.052), (r - 0.012, -0.052), (r, -0.040), (r + 0.002, 0), (r, 0.040), (r - 0.012, 0.052), (0.060, 0.052), (0, 0.050)]
    p.put("stone", lathe(prof, 80, 0.004, wobble=0.0022), side)
    p.put("castiron", lathe([(0, -0.185), (0.020, -0.184), (0.022, -0.066), (0.052, -0.064), (0.054, 0.064), (0.022, 0.066), (0.020, 0.214), (0, 0.215)], 28, 0.001, facets=0), side)
    for s in (1, -1):
        for x in (-0.260, 0.260):
            leg = Matrix.Translation((x * 0.80, 0.225, s * 0.150)) @ Matrix.Rotation(math.radians(14 if x > 0 else -14), 4, "Z")
            p.put("oak", plank((0, 0, 0), (0.075, 0.500, 0.070), 240 + int(x * 9) + s, "Y", 4, 0.006), leg)
        p.put("oak", plank((0, 0.460, s * 0.150), (0.480, 0.080, 0.090), 245 + s, "X", 4, 0.006))
        p.put("oak", plank((0, 0.040, s * 0.150), (0.760, 0.075, 0.095), 248 + s, "X", 4, 0.006))
        p.put("bronze", ring_band(0, 0.030, 0.026, 0.008, 26), Matrix.Translation((0, y, s * 0.150)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        bracket(p, (0.0, 0.460, s * 0.150 + 0.046), (0.110, 0.066, 0.010))
    for x in (-0.300, 0.300):
        p.put("oak", plank((x, 0.105, 0), (0.070, 0.060, 0.300), 250 + int(x * 9), "Z"))
    # Water trough, crank, pots.
    p.put("oak", box((0, 0.140, 0), (0.480, 0.110, 0.180), 0.010, 2))
    p.put("water", box((0, 0.190, 0), (0.440, 0.014, 0.146), 0.002, 1))
    p.put("castiron", sweep(spline([(0, y, 0.200), (0.004, y - 0.002, 0.222), (0.030, y - 0.018, 0.232), (0.080, y - 0.048, 0.232), (0.103, y - 0.062, 0.240), (0.105, y - 0.063, 0.300)], 40), 0.0100, 12))
    p.put("ash", lathe([(0, 0), (0.017, 0.002), (0.020, 0.040), (0.016, 0.085), (0, 0.087)], 18), aim((0, 0, 1), (0.105, y - 0.063, 0.262)))
    for x in (0.200, -0.205):
        p.put("bronze", lathe([(0, 0), (0.030, 0), (0.036, 0.018), (0.030, 0.050), (0.037, 0.058), (0.030, 0.059), (0.027, 0.012), (0, 0.010)], 26, 0.0008), at(x, 0.500, 0.150))
    return p


@prop
def glue_stove():
    p = Piece("vales", 55)
    top = 0.330
    for k in range(4):
        p.put("oak", plank((0, top - 0.020, -0.195 + 0.130 * k), (0.520, 0.040, 0.127), 260 + k, "X", 4, 0.005))
    for x in (-0.200, 0.200):
        for z in (-0.200, 0.200):
            p.put("oak", plank((x, (top - 0.04) / 2, z), (0.080, top - 0.04, 0.080), 265 + int(x * 9 + z * 5), "Y", 4, 0.006))
        p.put("oak", plank((x, 0.105, 0), (0.050, 0.060, 0.330), 270 + int(x * 9), "Z"))
    # Brazier.
    m = Matrix.Translation((0, top, 0))
    p.put("castiron", lathe([(0, 0.004), (0.120, 0.004), (0.150, 0.030), (0.158, 0.075), (0.166, 0.082), (0.158, 0.090), (0.146, 0.085), (0.138, 0.036), (0, 0.030)], 44, 0.0016), m)
    rng = random.Random(3)
    for k in range(34):
        a, rr = k * 2.4, 0.118 * math.sqrt((k + 0.5) / 34)
        p.put("ember" if k % 3 else "pitch", hewn((rr * math.cos(a), 0.052 + 0.012 * rng.random(), rr * math.sin(a)), (0.040, 0.030, 0.034), 6, 0.2, k, 0.002), m)
    for k in range(3):
        a = TAU * k / 3 + 0.4
        p.put("castiron", box((0.140 * math.cos(a), 0.110, 0.140 * math.sin(a)), (0.018, 0.075, 0.018), 0.003, 2), m)
    # Pot with glue and a spoon.
    pot = [(0, 0.120), (0.070, 0.122), (0.122, 0.150), (0.145, 0.205), (0.132, 0.262), (0.112, 0.285), (0.118, 0.296), (0.128, 0.300), (0.126, 0.308), (0.108, 0.306), (0.102, 0.290), (0.108, 0.275)]
    p.put("castiron", lathe(pot, 48, 0.0014), m)
    p.put("glue", lathe([(0, 0.276), (0.050, 0.278), (0.100, 0.275), (0.112, 0.270)][::-1], 40, 0.0, wobble=0.0015), m)
    for s in (1, -1):
        p.put("castiron", torus((s * 0.150, 0.245, 0), 0.024, 0.0055, "X", 26, 8), m)
    p.put("ash", sweep(spline([(0.020, 0.262, 0.010), (0.060, 0.360, 0.030), (0.110, 0.470, 0.052)], 18), lambda f: 0.0085 + 0.0020 * f, 10), m)
    for x, z, tall in ((-0.205, 0.160, 0.085), (0.205, 0.165, 0.070)):
        q = at(x, top, z)
        p.put("clay", lathe([(0, 0), (0.036, 0), (0.046, 0.024), (0.044, tall - 0.014), (0.036, tall - 0.004), (0.041, tall), (0.034, tall + 0.001), (0.032, 0.012), (0, 0.010)], 30, 0.001), q)
        for k in range(3):
            d = Vector((0.45 * math.cos(k * 2.1), 1, 0.45 * math.sin(k * 2.1))).normalized()
            b = aim(d, (0.010 * math.cos(k * 2.1), tall * 0.4, 0.010 * math.sin(k * 2.1)))
            p.put("ash", lathe([(0, 0), (0.0048, 0.002), (0.0060, 0.090), (0, 0.092)], 12), q @ b)
            p.put("bronze", ring_band(0.092, 0.008, 0.0072, 0.0020, 16), q @ b)
            p.put("bark", lathe([(0, 0.098), (0.0090, 0.099), (0.0125, 0.118), (0.0050, 0.136), (0, 0.138)], 14), q @ b)
    return p


@prop
def weapon_floor_stand():
    p = Piece("vales", 56)
    w = 0.90
    p.put("oak", plank((0, 0.115, 0), (w, 0.090, 0.110), 280, "X", 5, 0.008))
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        p.put("castiron", box((x, 0.115, 0), (0.060, 0.100, 0.120), 0.005, 2))
        foot = [(-0.170, 0), (0.170, 0), (0.160, 0.030), (0.060, 0.070), (-0.060, 0.070), (-0.160, 0.030)]
        p.put("oak", solid(foot, 0.075, 0.006), Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
        for s in (1, -1):
            p.put("castiron", rivet((x, 0.115, s * 0.060), (0, 0, s), 0.0090))
    for x, kind, lean in ((-0.31, "spear", 8), (-0.17, "spear", -5), (0.0, "axe", -3), (0.16, "axe", 9), (0.31, "spear", 14)):
        p.put("bronze", lathe([(0.0145, 0), (0.026, 0), (0.027, 0.008), (0.0145, 0.010)], 24), at(x, 0.158, 0))
        small_pole(p, Matrix.Translation((x, 0.060, 0)) @ Matrix.Rotation(math.radians(-lean), 4, "Z"), 0.340 + 0.05 * (x < -0.2), kind)
    return p


def main(args):
    os.makedirs(args[0], exist_ok=True)
    for name, make in PROPS.items():
        if args[1:] and name not in args[1:]:
            continue
        path = os.path.join(args[0], "prop_%s.glb" % name)
        tris = regional_export.write(path, [("Prop", make().turned(STAND))])
        print("PROP", name, tris, "%.2f MB" % (os.path.getsize(path) / 1e6), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
