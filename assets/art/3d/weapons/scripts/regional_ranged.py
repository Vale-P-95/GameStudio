"""Slings, bows, crossbows, quivers and arrows of the approved plates 67-76, in three finishes.

Built by build_regional_weapons.py; same axes as there. Slings come twice, hanging from the
hip and taut in the fist with the bones of sling_swing.gd. Bows follow tools/blender/shortbow.py:
upper limb on +Y, shooting toward +Z, shape key "Draw" for the full draw, string where
BowVisual expects it."""

import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector
from regional_kit import (
    TAU,
    Piece,
    chain,
    charm,
    collar,
    crystal,
    fur,
    grip,
    haft,
    jagged_collar,
    lacquered,
    line,
    loop,
    pick,
    pommel,
    rag,
    ribbon,
    weapon,
    x_lash,
)
from weapon_kit import (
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
    tassel,
    torus,
    whipping,
)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../tools/blender"))
import shortbow  # noqa: E402

SLING_JOINTS = (0.050, 0.180, 0.310, 0.440, 0.620)


# ================================================================ slings
def bowl_radius(f):
    """Half width of a pouch from the mouth (0) to the bottom (1)."""
    return float(np.interp(f, (0, 0.12, 0.35, 0.55, 0.72, 0.85, 0.94, 0.985, 1.0), (0.93, 0.98, 1.0, 0.95, 0.82, 0.62, 0.38, 0.18, 0.0)))


def pouch(p, kind, y, r=0.042, deep=0.098):
    """Pouch with its mouth at `y` facing -Y; the shot rests at y + deep * 0.55."""
    if kind == "reed":
        # Basket: stakes and weavers passing over and under each other.
        stakes = 16
        for k in range(stakes):
            a = TAU * k / stakes
            pts = []
            for i in range(26):
                f = math.sin(i / 25 * math.pi / 2)
                rr = r * bowl_radius(f * 0.985) + 0.0013 * math.sin(f * 9 * math.pi + (k % 2) * math.pi)
                pts.append((rr * math.cos(a), y + deep * f, rr * math.sin(a)))
            p.put("mossreed" if k % 3 == 0 else "reed", sweep(pts, 1.0, section=[(s * 0.0052, h * 0.0011) for s, h in ((-1, 0), (-0.8, 1), (0.8, 1), (1, 0), (0.8, -1), (-0.8, -1))]))
        for j in range(9):
            f = 0.07 + j * 0.096
            rr = r * bowl_radius(f)
            pts = [((rr + 0.0013 * math.cos(stakes / 2 * t + j * math.pi)) * math.cos(t), y + deep * f, (rr + 0.0013 * math.cos(stakes / 2 * t + j * math.pi)) * math.sin(t)) for t in np.linspace(0, TAU, 96, endpoint=False)]
            ups = [(math.cos(t), 0, math.sin(t)) for t in np.linspace(0, TAU, 96, endpoint=False)]
            p.put("reed" if j % 2 else "mossreed", sweep(pts, 1.0, closed=True, up=ups, section=[(s * 0.0046, h * 0.0011) for s, h in ((-1, 0), (-0.8, 1), (0.8, 1), (1, 0), (0.8, -1), (-0.8, -1))]))
        rim = [(r * 0.96 * math.cos(t), y, r * 0.96 * math.sin(t)) for t in np.linspace(0, TAU, 60, endpoint=False)]
        p.put("cord", rope(rim, 0.0042, closed=True))
        return
    skin = {"leather": "leather", "shell": pick(p.land, "hide", "navyhide", "hide"), "sack": pick(p.land, "mossrag", "navycloth", "navycloth")}[kind]
    folds = 0.10 if kind == "sack" else 0.022
    rows, uvs = [], []
    seg = 64
    prof = [(math.sin(f * math.pi / 2), 1) for f in np.linspace(0, 1, 30)]
    prof = [(math.sin(f * math.pi / 2), -1) for f in np.linspace(0.96, 0, 18)] + prof
    for f, side in prof:
        row, uv = [], []
        rr = max(0.0, r * bowl_radius(f) - (0.0024 if side < 0 else 0.0))
        for i in range(seg + 1):
            t = TAU * i / seg
            w = 1 + folds * (1 - f) ** 1.4 * math.cos(11 * t + 2.0 * f) + 0.020 * math.sin(3 * t + 4 * f)
            if i < seg:
                row.append((rr * w * math.cos(t), y + deep * f * (0.985 if side < 0 else 1), rr * w * math.sin(t)))
            uv.append((r * t, deep * f * 1.3))
        rows.append(row)
        uvs.append(uv)
    p.put(skin, grid(rows, uvs, ring=True))
    if kind == "sack":
        # Drawn neck: ruffled collar beyond the cord.
        rows, uvs = [], []
        for f in np.linspace(0, 1, 9):
            rr = r * (0.94 - 0.26 * math.sin(math.pi * min(1, f * 1.6) * 0.5) + 0.34 * f * f)
            row = [(rr * (1 + (0.08 + 0.10 * f) * math.cos(11 * t)) * math.cos(t), y - 0.030 * f, rr * (1 + (0.08 + 0.10 * f) * math.cos(11 * t)) * math.sin(t)) for t in np.linspace(0, TAU, seg, endpoint=False)]
            rows.append(row)
            uvs.append([(r * TAU * i / seg, 0.030 * f) for i in range(seg + 1)])
        both = grid(rows, uvs, ring=True)
        p.put(skin, both)
        p.put(skin, grid([[(x * 0.985, a, z * 0.985) for x, a, z in row] for row in rows[::-1]], uvs[::-1], ring=True))
        p.put("cord", rope([(r * 0.80 * math.cos(t), y - 0.010, r * 0.80 * math.sin(t)) for t in np.linspace(0, TAU, 50, endpoint=False)], 0.0032, closed=True))
        return
    # Sewn hem and a patch.
    for q, big in ((0.10, 0.0009), (0.94, 0.0011)):
        for k in range(30):
            t = TAU * (k + 0.2) / 30
            rr = r * bowl_radius(q if q < 0.5 else 0.16) + big
            yy = y + deep * (0.05 if q < 0.5 else 0.16)
            a, b = t, t + 0.12
            p.put("cord", sweep([(rr * math.cos(a), yy, rr * math.sin(a)), ((rr + 0.0012) * math.cos((a + b) / 2), yy + 0.001, (rr + 0.0012) * math.sin((a + b) / 2)), (rr * math.cos(b), yy + 0.002, rr * math.sin(b))], 0.0008, 5))
    if p.land == "vales":
        for t0, slot in ((0.9, "vermilion"), (1.9, "jadecloth"), (4.2, "navycloth")):
            patch, uv = [], []
            for i in range(7):
                f = 0.22 + 0.34 * i / 6
                patch.append([((r * bowl_radius(f) * 1.02 + 0.0012) * math.cos(t0 + 0.42 * (j / 6 - 0.5) * 2), y + deep * f, (r * bowl_radius(f) * 1.02 + 0.0012) * math.sin(t0 + 0.42 * (j / 6 - 0.5) * 2)) for j in range(7)])
                uv.append([(0.005 * j, 0.0055 * i) for j in range(7)])
            p.put(slot, grid(patch, uv))
            p.put(slot, grid(patch[::-1], uv[::-1]))
    if p.land == "floe":
        p.put("fur", fur(y + 0.004, r * 0.95, 0.024, 2, 30, 0.7, 5, 0.0045))
    if kind == "shell":
        for k, (t, f, size) in enumerate(((1.57, 0.42, 0.030), (0.35, 0.30, 0.017), (2.75, 0.30, 0.017), (4.6, 0.36, 0.022))):
            d = Vector((math.cos(t), -0.10 if f < 0.4 else 0.18, math.sin(t))).normalized()
            at = Vector((r * bowl_radius(f) * math.cos(t), y + deep * f, r * bowl_radius(f) * math.sin(t))) + d * 0.0005
            m = Matrix.Translation(at) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            p.put("shell", scallop(size), m)
    else:
        for s in (1, -1):
            p.put("iron" if p.land != "vales" else "collar", torus((s * r * 0.99, y + 0.006, 0), 0.0085, 0.0022, "Z", 22, 8))


def scallop(size):
    """Fan shell standing on XY, ribs from the hinge, domed on +Z."""
    rows, uvs = [], []
    for i in range(13):
        u = i / 12
        row, uv = [], []
        for j in range(37):
            v = j / 36 * 2 - 1
            a = v * 1.05
            reach = size * u * (1.0 + 0.035 * math.cos(v * 9 * math.pi)) * (1 - 0.10 * abs(v))
            dome = 0.36 * size * math.sin(math.pi * min(1.0, 0.12 + u * 0.80)) * (1 - 0.55 * v * v)
            rib = 0.030 * size * u * math.cos(v * 9 * math.pi)
            row.append((reach * math.sin(a), size * 0.5 - reach * math.cos(a), dome + rib if u < 1 else 0.0))
            uv.append((v * size, u * size))
        rows.append(row)
        uvs.append(uv)
    ears = solid([(-size * 0.26, size * 0.44), (size * 0.26, size * 0.44), (size * 0.20, size * 0.62), (-size * 0.20, size * 0.62)], size * 0.10, size * 0.02)
    return grid(rows, uvs).add(grid(rows[::-1], uvs[::-1])).add(ears)


def braid(points, r, count=None):
    """Three-strand plait."""
    pts = [Vector(q) for q in points]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    n = count or max(24, int(total / (r * 0.85)))
    path = [Vector(q) for q in spline(points, n)]
    out = Shape()
    for k in range(3):
        strand = []
        side = None
        for i, q in enumerate(path):
            t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            if side is None:
                side = Vector((1, 0, 0)) if abs(t.x) < 0.8 else Vector((0, 0, 1))
            side = (side - t * side.dot(t)).normalized()
            up = side.cross(t)
            w = i * r * 0.85 / (r * 6.2) * TAU + k * TAU / 3
            strand.append(q + side * math.sin(w) * r * 0.62 + up * math.sin(2 * w) * r * 0.36)
        out.add(sweep(strand, r * 0.60, 7))
    return out


def sling_cords(p, kind, paths, r=0.0050):
    role = {"stillmere": "hemp", "vales": "palerope", "floe": "hidecord"}[p.land]
    for k, path in enumerate(paths):
        if kind == "leather":
            out = [(s * 0.0065, h * 0.0014) for s, h in ((-1, 0), (-0.85, 1), (0.85, 1), (1, 0), (0.85, -1), (-0.85, -1))]
            p.put("leather", sweep(spline(path, 60), 1.0, section=out))
            for q in spline(path, 9)[1:-1]:
                p.put("collar", pebble(q, (0.0036, 0.0036, 0.0030), 3, 0.02, 2))
        elif p.land == "vales" and k == 1:
            p.put("navycloth", braid(path, r))
        else:
            p.put(role, braid(path, r))


def held_sling(land, kind, staff=False):
    """Taut sling: fist at the origin, pouch ahead on +Y, shot in its own node."""
    p, stone = Piece(land, 70), Piece(land, 71)
    y, r, deep = 0.500, 0.042, 0.084
    if staff:
        y = 0.760
        r0 = line((-0.24, 0.0190), (0.0, 0.0192), (0.42, 0.0185))
        forked_staff(p, r0)
        ends = [Vector((s * 0.088, 0.592, 0)) for s in (1, -1)]
        paths = [[e, e.lerp(Vector((s * r * 0.92, y, 0)), 0.5) + Vector((s * 0.004, 0, 0.004)), (s * r * 0.96, y + 0.004, 0)] for e, s in zip(ends, (1, -1))]
    else:
        r0 = line((-0.06, 0.0150), (0.0, 0.0165), (0.055, 0.0150))
        p.put("dark", lathe([(0, -0.058), (0.0135, -0.057), (0.0150, 0.0), (0.0135, 0.052), (0, 0.053)], 20))
        grip(p, -0.056, 0.050, r0, 0.9)
        p.put("dark" if land != "vales" else "cord", loop((0, -0.054, 0), 0.066, 0.030, 0.0030))
        paths = [[(s * 0.007, 0.046, 0), (s * 0.012, 0.18, 0.002 * s), (s * 0.022, 0.36, 0), (s * r * 0.96, y + 0.004, 0)] for s in (1, -1)]
    sling_cords(p, kind, paths)
    pouch(p, kind, y, r, deep)
    for s in (1, -1):
        p.put("dark", whipping(-0.010, 0.008, 0.0062, 0.0017), aim(Vector((s * 0.12, 1, 0)), (s * (r * 0.93 - 0.002), y - 0.012, 0)))
    if land == "floe":
        charm(p, (r * 0.92, y - 0.020, 0.006), 0.048)
    elif land == "vales":
        p.put("jadesilk", tassel((-r, y - 0.010, 0.006), 0.045, 0.0062, 20))
    stone.put({"stillmere": "stone", "vales": "slate", "floe": "icestone"}[land], pebble((0, y + deep * 0.48, 0), (0.028, 0.032, 0.027), 5, 0.10, 4))
    joints = (0.600, 0.650, 0.700, 0.750, 0.880) if staff else SLING_JOINTS
    return p, stone, joints


def forked_staff(p, r):
    haft(p, r, -0.240, 0.430, 72, knots=4, wobble=0.0010)
    grip(p, -0.062, 0.052, r)
    wood = p.slot["wood"]
    p.put(wood, pebble((0, 0.432, 0), (0.027, 0.036, 0.022), 4, 0.10, 4))
    for s in (1, -1):
        path = [(0, 0.415, 0), (s * 0.026, 0.462, 0), (s * 0.066, 0.505, 0.003), (s * 0.082, 0.560, 0), (s * 0.096, 0.628, -0.004)]
        p.put(wood, sweep(spline(path, 34), lambda f: 0.0172 - 0.0070 * f + 0.0010 * math.sin(f * 23), 14))
        p.put("cord", whipping(-0.012, 0.012, 0.0118, 0.0018), aim((s * 0.15, 1, 0), (s * 0.0875, 0.590, 0)))
    p.put("cord" if p.land != "floe" else "dark", x_lash(lambda y: 0.0250, 0.392, 0.446, 0.0020, 3, 1.0))
    if p.land == "vales":
        lacquered(p, r, 0.080, 0.300, 3)
        for y in (0.072, 0.310, 0.372):
            p.put("collar", collar(y, 0.010, r, 0.0034, 4))
    elif p.land == "floe":
        p.put("fur", fur(0.372, r, 0.034, 3, 26, 0.6, 4))
        p.put("ice", crystal(0.060, 0.0120, 6, 5, True), aim((0.5, 1, 0.2), (0.097, 0.630, 0)))
        p.put("ice", crystal(0.038, 0.0090, 6, 8, True), aim((-0.7, 0.8, 0.2), (-0.088, 0.560, 0.010)))
    else:
        p.put("iron", box((0, 0.425, 0.0215), (0.026, 0.046, 0.0030), 0.001, 2))
        for a, b in ((0.008, 0.016), (-0.008, -0.016)):
            p.put("iron", rivet((a, 0.425 + b, 0.0230), (0, 0, 1), 0.0040))
        rag(p, (0, 0.372, 0.020), 0.070, 0.013, 2)
    pommel(p, -0.240, r(-0.24))


def hung_sling(land, kind, staff=False):
    """The same sling at rest: from the belt loop at the origin, cords gathered, pouch below."""
    p = Piece(land, 73)
    if staff:
        forked_staff(p, line((-0.24, 0.0190), (0.0, 0.0192), (0.42, 0.0185)))
        q = Piece(land, 74)
        pouch(q, kind, 0.0, 0.042, 0.080)
        p.take(q, Matrix.Translation((0, 0.300, 0.060)) @ Matrix.Rotation(math.pi, 4, "Z"))
        for s in (1, -1):
            sling_cords(p, kind, [[(s * 0.0875, 0.590, 0), (s * 0.076, 0.440, 0.045), (s * 0.039, 0.300, 0.060)]] * (1 if s > 0 else 1))
        return p
    strap = [(s * 0.012, h * 0.0016) for s, h in ((-1, 0), (-0.85, 1), (0.85, 1), (1, 0), (0.85, -1), (-0.85, -1))]
    p.put("leather", sweep(spline([(0, 0.0, -0.004), (0, 0.022, 0.012), (0, 0.004, 0.034), (0, -0.044, 0.030), (0, -0.052, 0.012), (0, -0.030, 0.0), (0, 0.0, -0.004)], 46), 1.0, section=strap, ends=False))
    hank = []
    turns = 3 if kind != "leather" else 2
    for k in range(turns * 28 + 1):
        t, w = TAU * k / 28, k / (turns * 28)
        hank.append((math.sin(t) * (0.034 + 0.004 * math.sin(2.1 * t)), -0.120 + 0.092 * math.cos(t) * (1 - 0.06 * w), 0.014 + 0.024 * w))
    hank += [(0.010, -0.200, 0.036), (0.034, -0.222, 0.030)]
    sling_cords(p, kind, [hank])
    p.put("dark", whipping(-0.070, -0.040, 0.0300, 0.0032), Matrix.Translation((0, 0, 0.024)) @ Matrix.Diagonal((1, 1, 0.80, 1)))
    q = Piece(land, 74)
    pouch(q, kind, 0.0, 0.042, 0.080)
    p.take(q, Matrix.Translation((0, -0.222, 0.030)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Diagonal((1, 1, 0.82, 1)))
    charm(p, (-0.020, -0.200, 0.045), 0.050)
    return p


SLINGS = {"staff_sling": pick, "strap_sling": pick, "reed_sling": pick, "shell_sling": pick, "sack_sling": pick}


def sling_kind(name, land):
    if name == "staff_sling":
        return {"stillmere": "reed", "vales": "leather", "floe": "leather"}[land]
    return {"strap_sling": "leather", "reed_sling": "reed", "shell_sling": "shell", "sack_sling": "sack"}[name]


# ================================================================ bows
BASE_LIMB = list(shortbow.LIMB)
BRACE = -0.157
BOWS = {
    # profile (stretch along Y, reflex of the tips), look
    "longbow": (1.14, 0.75),
    "recurve_bow": (1.0, 1.0),
    "wrapped_bow": (1.02, 0.55),
    "horn_bow": (0.94, 1.25),
    "dark_bow": (1.06, 0.95),
}


def bow_limbs(stretch, reflex):
    """Limbs whose string rests where BowVisual draws the arrow."""
    tip = BASE_LIMB[-3][1]
    deep = 1.0
    for _ in range(8):
        shape = []
        for y, z in BASE_LIMB:
            curl = max(0.0, (y - 0.52) / 0.135)
            shape.append((y * stretch, z * deep + (reflex - 1.0) * 0.030 * curl))
        shortbow.LIMB = shape
        limbs = shortbow.Limbs()
        deep *= 1 + (BRACE - limbs.brace) / tip
    shortbow.LIMB = BASE_LIMB
    return limbs


def sleeve(limbs, t0, t1, grow, rows, sides=28, scale=1.0, across=False):
    """Skin around the limb from t0 to t1; `grow(f)` lifts it off the wood."""
    pts, uvs, run = [], [], 0.0
    for i in range(rows):
        f = i / (rows - 1)
        ring = limbs.ring(t0 + (t1 - t0) * f, sides, grow(f), scale)
        if pts:
            run += (ring[0] - pts[-1][0]).length
        pts.append(ring)
        arc = [0.0]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            arc.append(arc[-1] + (b - a).length)
        uvs.append([(run, a) if across else (a, run) for a in arc])
    return grid(pts, uvs, ring=True) if t1 > t0 else grid(pts[::-1], uvs[::-1], ring=True)


def cording(limbs, at, half, cord, lift=0.0, sides=22):
    """Turns of cord around the limb, centred at `at`."""
    turns = max(2, round(2 * half * limbs.length / (cord * 1.9)))
    n = turns * 5 + 1
    grow = lambda f: lift + cord * 1.9 * abs(math.sin(f * turns * math.pi)) ** 0.6 if 0 < f < 1 else lift - 0.002  # noqa: E731
    return sleeve(limbs, at - half, at + half, grow, n, sides, across=True)


def facing(limbs, t0, t1, back, rows, lift=0.0010, spread=0.36, sides=36):
    """Strip of another material on the back or the belly of one limb."""
    out, uvs, run = [], [], 0.0
    span = int(sides * spread)
    first = sides // 2 - span // 2 if back else -(span // 2)
    for i in range(rows):
        f = i / (rows - 1)
        ring = limbs.ring(t0 + (t1 - t0) * f, sides, 0.0)
        high = limbs.ring(t0 + (t1 - t0) * f, sides, lift * min(1.0, 8 * f, 8 * (1 - f)))
        row = [(high if 0 < k < span else ring)[(first + k) % sides] for k in range(span + 1)]
        if out:
            run += (Vector(row[0]) - Vector(out[-1][0])).length
        out.append(row)
        uvs.append([((Vector(q) - Vector(row[0])).length, run) for q in row])
    return grid(out, uvs) if t1 > t0 else grid(out[::-1], uvs[::-1])


def on_limb(limbs, t, lift=0.0, back=1):
    """Frame at `t`: Y along the limb towards its tip, Z out of the back."""
    centre, out = limbs.frame(t)
    along = limbs.frame(t + (0.01 if t > 0 else -0.01))[0] - centre
    y, z = along.normalized(), (out * back).normalized()
    x = y.cross(z).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    return Matrix.Translation(centre + z * (limbs.section(t)[1] + lift)) @ m


def bow(land, kind, limbs, draw):
    limbs.pose(draw)
    p = Piece(land, 80)
    dark = kind == "dark_bow"
    body = {
        "longbow": pick(land, "wood", "lacquer", "wood"), "recurve_bow": pick(land, "pale", "ash", "wood"),
        "wrapped_bow": "wood", "horn_bow": pick(land, "bone", "wood", "bone"), "dark_bow": pick(land, "blackwood", "blackwood", "blackwood"),
    }[kind]
    p.put(body, sleeve(limbs, -0.90, 0.90, lambda f: 0.0, 111, 28))
    face = {"longbow": pick(land, "horn", "blackwood", "bone"), "recurve_bow": pick(land, "vermilion", "horn", "bark"), "wrapped_bow": None,
            "horn_bow": pick(land, "horn", "bone", "horn"), "dark_bow": pick(land, "horn", "vermilion", "bone")}[kind]
    if face:
        for s in (1, -1):
            for back in (True, False):
                if back or kind in ("longbow", "horn_bow"):
                    p.put(face if back else pick(land, "bone", "bronze", "horn"), facing(limbs, s * 0.17, s * (0.84 if back else 0.55), back, 44))
    # Handle.
    hand = pick(land, "barkcord", "navycloth", "leather")
    p.put(hand, cording(limbs, 0.0, 0.115, 0.0036 if land != "floe" else 0.0052, 0.0014, 32))
    trim = pick(land, "ochrecord", "cord", "hidecord")
    for s in (1, -1):
        if land == "vales":
            p.put("bronze", sleeve(limbs, s * 0.118, s * 0.150, lambda f: 0.0010 + 0.0030 * (1 if 0.02 < f < 0.98 else -1) + 0.0014 * (f < 0.22 or f > 0.78), 24))
            for k in range(3):
                m = on_limb(limbs, s * 0.134, 0.0030) @ Matrix.Translation(((k - 1) * 0.0100, 0, 0))
                p.put("bronze", rivet((0, 0, 0), (0, 0, 1), 0.0034), m)
        elif land == "stillmere":
            p.put(trim, cording(limbs, s * 0.133, 0.016, 0.0026, 0.0008))
        else:
            p.put("bone" if not dark else "floeiron", sleeve(limbs, s * 0.118, s * 0.152, lambda f: 0.0040 * math.sin(math.pi * min(max(f, 0.0), 1.0)) ** 0.35 - 0.0012, 14))
        # Bindings further out, then the horn tips with the string notch.
        for at, half in ((0.40, 0.012), (0.60, 0.014), (0.86, 0.018)):
            if kind == "wrapped_bow" and at < 0.8:
                continue
            p.put(trim if at < 0.8 else hand, cording(limbs, s * at, half, 0.0020, 0.0002))
        if kind == "wrapped_bow":
            p.put(pick(land, "reedcloth", "jadecloth", "reedcloth"), cording(limbs, s * 0.50, 0.325, 0.0062, 0.0004, 24))
        tip = pick(land, "horn", "bronze", "bone") if not dark else "horn"
        swell = lambda f: 1.12 + 0.50 * math.sin(min(f * 1.15, 1) * math.pi) ** 1.5  # noqa: E731
        rows, uvs = [], []
        for i in range(31):
            f = i / 30
            t = 0.86 + 0.14 * f
            notch = math.exp(-(((t - shortbow.NOCK_AT) / 0.008) ** 2))
            close = math.sqrt(max(1 - max((f - 0.72) / 0.28, 0) ** 2, 0.004))
            rows.append(limbs.ring(s * t, 24, 0.0, (swell(f) - notch * 0.4) * close, 2.2))
            uvs.append([(k * 0.003, f * 0.14 * limbs.length) for k in range(25)])
        for end in (0, -1):
            mid = sum(rows[end], Vector()) / 24
            rows.insert(0 if end == 0 else len(rows), [mid] * 24)
            uvs.insert(0 if end == 0 else len(uvs), uvs[end])
        p.put(tip, grid(rows if s > 0 else rows[::-1], uvs if s > 0 else uvs[::-1], ring=True))
        if land == "floe" and kind in ("horn_bow", "longbow", "dark_bow"):
            for t, size in ((0.26, 0.034), (0.48, 0.026)):
                p.put("ice", crystal(size, size * 0.24, 6, int(t * 50), True), on_limb(limbs, s * t, -0.002) @ Matrix.Rotation(0.35, 4, "X"))
    if land == "floe":
        p.put("greyfur", fur(0.0, 0.0215, 0.026, 2, 26, 0.6, 9), Matrix.Translation((0, 0.098, 0.004)))
    charm(p, (0.0, -0.100, 0.022), 0.060)
    # String: two straight halves, the serving, a loop on each tip.
    top, low = limbs.string_seat(1), limbs.string_seat(-1)
    pull = Vector((0, 0, limbs.brace + (-shortbow.DRAW - limbs.brace) * draw))
    path = [low.lerp(pull, i / 24) for i in range(24)] + [pull.lerp(top, i / 24) for i in range(25)]
    p.put("sinew", sweep(path, 0.0017, 8, up=[(1, 0, 0)] * len(path)))
    serve = [pull + (low - pull).normalized() * (0.05 - i * 0.005) for i in range(10)]
    serve += [pull + (top - pull).normalized() * (i * 0.005) for i in range(11)]
    p.put("tarred", sweep(serve, 0.0027, 10, up=[(1, 0, 0)] * len(serve)))
    for s in (1, -1):
        centre, back = limbs.frame(shortbow.NOCK_AT * s)
        wide, thick = limbs.section(shortbow.NOCK_AT * s)
        ring = [centre + Vector((math.sin(TAU * k / 20) * wide * 1.32, 0, 0)) - back * math.cos(TAU * k / 20) * thick * 1.32 for k in range(20)]
        ups = [q - centre for q in ring]
        p.put("sinew", sweep(ring, 0.0019, 8, closed=True, up=ups))
    return p


# ================================================================ arrows and quivers
FLETCH = {"stillmere": ("feather", "mossrag"), "vales": ("redfeather", "feather"), "floe": ("greyfeather", "feather")}


def vane(y0, y1, tall, seed):
    """One feather standing on the shaft along +X, with nicks between the barbs."""
    rng = random.Random(seed)
    rows, uvs = [], []
    n = 26
    for i in range(n):
        f = i / (n - 1)
        rise = tall * math.sin(min(f * 2.6 + 0.12, 1) * math.pi / 2) * (1 - f) ** 0.42
        rise *= 1 - (0.28 if rng.random() < 0.12 else 0.05 * rng.random())
        y = y0 + (y1 - y0) * f
        rows.append([(0.0040 + rise * k / 4, y - 0.55 * rise * k / 4, 0) for k in range(5)])
        uvs.append([(k * 0.004, y) for k in range(5)])
    out = Shape()
    for z in (0.0004, -0.0004):
        side = [[(x, y, z * (1 - k / 5)) for k, (x, y, _) in enumerate(row)] for row in rows]
        out.add(grid(side if z < 0 else side[::-1], uvs if z < 0 else uvs[::-1]))
    return out


def arrow(p, head="broad", short=0.0, seed=1):
    """Arrow along +Y with the nock at the origin, like tools/blender/shortbow.py."""
    land = p.land
    p.put("ash" if land != "floe" else "driftwood", lathe([(0, 0.010), (0.0042, 0.0105), (0.0042, 0.655 - short), (0, 0.656 - short)], 12, 0.0004))
    p.put("horn", lathe([(0, 0.008), (0.0046, 0.0085), (0.0060, 0.016), (0.0050, 0.030), (0, 0.031)], 12))
    for s in (1, -1):
        p.put("horn", sweep([(0, 0.012, s * 0.0036), (0, 0.004, s * 0.0042), (0, -0.005, s * 0.0038)], lambda f: 0.0026 - 0.001 * f, 8))
    tie = pick(land, "ochrecord", "redsilk", "hidecord")
    p.put(tie, whipping(0.033, 0.050, 0.0042, 0.0009))
    p.put(tie, whipping(0.170, 0.192, 0.0042, 0.0009))
    for k in range(3):
        p.put(FLETCH[land][0 if k else 1] if land != "stillmere" else FLETCH[land][0], vane(0.050, 0.172, 0.021, seed * 7 + k), Matrix.Rotation(TAU * k / 3 + math.pi / 2, 4, "Y"))
    if short:
        return
    if head == "broad":
        p.put("iron", lathe([(0.0040, 0.630), (0.0066, 0.631), (0.0068, 0.636), (0.0052, 0.668), (0, 0.670)], 14))
        for left, right in (([(-0.0045, 0.664), (-0.0165, 0.648), (-0.0125, 0.684), (0, 0.744)], [(0.0045, 0.664), (0.0165, 0.648), (0.0125, 0.684), (0, 0.744)]),):
            p.put("steel", blade(left, right, 0.0072, 0.40, None, 40, double=True, taper=0.4, nicks=1, seed=seed))
        p.put(tie, whipping(0.612, 0.630, 0.0042, 0.0010))
    elif head == "blunt":
        p.put("leather", pebble((0, 0.676, 0), (0.0205, 0.0270, 0.0205), 3, 0.07, 4))
        p.put("cord", whipping(0.640, 0.656, 0.0060, 0.0014))
        for k in range(4):
            ring = [(0.0212 * math.cos(TAU * k / 8) * math.sin(t), 0.676 - 0.0278 * math.cos(t), 0.0212 * math.sin(TAU * k / 8) * math.sin(t)) for t in np.linspace(0, TAU, 30, endpoint=False)]
            p.put("cord", sweep(ring, 0.0010, 6, closed=True))


QUIVERS = ("quiver_a", "quiver_b", "quiver_c", "quiver_d")


def quiver(land, kind):
    """Quiver along +Y (foot at the origin, rim at 0.46) and its eight arrows, one node each."""
    p = Piece(land, 90)
    k = QUIVERS.index(kind)
    skin = {
        "stillmere": ("tarwood", "hide", "reedcloth", "mossrag"),
        "vales": ("jadecloth", "vermilion", "jadescale", "navycloth"),
        "floe": ("hide", "driftwood", "navycloth", "oldbone"),
    }[land][k]
    flat = 0.80
    r = lambda y: 0.037 + 0.022 * y / 0.46 + 0.0025 * math.sin(math.pi * y / 0.46)  # noqa: E731
    oval = Matrix.Diagonal((1, 1, flat, 1))
    prof = [(0, 0.0), (r(0) * 0.92, 0.0), (r(0), 0.008)] + [(r(y), y) for y in np.linspace(0.02, 0.455, 26)] + [(r(0.46) + 0.0010, 0.460), (r(0.46) - 0.0040, 0.461)]
    prof += [(r(y) - 0.0055, y) for y in np.linspace(0.44, 0.30, 5)] + [(0, 0.30)]
    if skin == "jadescale":
        p.put("navycloth", lathe(prof, 48, 0.001, squash=flat))
        for j in range(17):
            y = 0.060 + j * 0.0215
            for i in range(20):
                a = TAU * (i + 0.5 * (j % 2)) / 20
                d = Vector((math.cos(a), 0, math.sin(a)))
                rows, uvs = [], []
                for u in (0.0, 0.3, 0.6, 0.85, 1.0):
                    w = 0.0098 * (1.0 if u < 0.5 else math.sqrt(max(0.0, 1 - ((u - 0.5) / 0.5) ** 2)))
                    rows.append([(v * w, 0.014 - 0.034 * u, 0.0006 + 0.0032 * u * (1 - v * v) + 0.0014 * u) for v in (-1, -0.5, 0, 0.5, 1)])
                    uvs.append([(v * w, 0.034 * u) for v in (-1, -0.5, 0, 0.5, 1)])
                m = Matrix.Translation(Vector((d.x * r(y), y, d.z * r(y) * flat))) @ Matrix.Rotation(math.pi / 2 - math.atan2(d.z * r(y), d.x * r(y) * flat), 4, "Y")
                p.put("jadescale" if (i * 7 + j * 3) % 9 else "navyscale", grid(rows, uvs), m)
    else:
        p.put(skin, lathe(prof, 48, 0.001, squash=flat, facets=12 if skin in ("tarwood", "driftwood", "oldbone") else 0, wobble=0.0012))
    band = pick(land, "leather", "bronze", "leather")
    for y, half in ((0.022, 0.018), (0.436, 0.022)):
        if land == "floe" and y > 0.3:
            p.put("greyfur" if k != 2 else "navyfur", fur(0.440, r(0.44), 0.036, 3, 40, 0.6, k + 2, 0.0055), oval)
        else:
            p.put(band, ring_band(y, half, r(y), 0.0032, 48, rivets=8), oval)
    for y in (0.140, 0.315):
        p.put("leather", ring_band(y, 0.0110, r(y), 0.0026, 48), oval)
        p.put("dark", whipping(y - 0.022, y - 0.013, r, 0.0016), oval)
        buckle = [(0.0135 * c, 0.0175 * s, 0) for c, s in ((1, 0.7), (0.7, 1), (-0.7, 1), (-1, 0.7), (-1, -0.7), (-0.7, -1), (0.7, -1), (1, -0.7))]
        p.put(pick(land, "iron", "bronze", "floeiron"), sweep(spline(buckle + buckle[:1], 34)[:-1], 0.0024, 8, closed=True), Matrix.Translation((0, y, r(y) * flat + 0.0046)))
    strap = [(s * 0.0110, h * 0.0016) for s, h in ((-1, 0), (-0.85, 1), (0.85, 1), (1, 0), (0.85, -1), (-0.85, -1))]
    carry = [(r(0.14), 0.140, 0), (r(0.14) + 0.030, 0.170, 0), (r(0.2) + 0.052, 0.235, 0), (r(0.3) + 0.030, 0.295, 0), (r(0.315), 0.315, 0)]
    p.put("leather", sweep(spline(carry, 40), 1.0, section=strap))
    if land == "stillmere":
        patch, uv = [], []
        for i in range(10):
            y = 0.180 + 0.110 * i / 9
            patch.append([((r(y) + 0.0022) * math.cos(1.57 + 0.55 * (j / 8 - 0.5) * 2), y + 0.006 * math.sin(j), (r(y) + 0.0022) * flat * math.sin(1.57 + 0.55 * (j / 8 - 0.5) * 2)) for j in range(9)])
            uv.append([(0.007 * j, 0.012 * i) for j in range(9)])
        p.put("mossrag" if k != 3 else "leather", grid(patch, uv))
        p.put("mossrag" if k != 3 else "leather", grid(patch[::-1], uv[::-1]))
        for row in (patch[0], patch[-1]):
            for a, b in zip(row, row[1:]):
                a, b = Vector(a), Vector(b)
                p.put("ochrecord", sweep([a + Vector((0, 0.004, 0)), a.lerp(b, 0.5) * 1.004, b - Vector((0, 0.004, 0))], 0.0011, 5))
        p.put("ochrecord", x_lash(r, 0.360, 0.402, 0.0020, 3), oval)
    elif land == "vales":
        p.put("jadesilk" if k != 0 else "redsilk", tassel((0.020, 0.404, r(0.4) * flat + 0.004), 0.070, 0.0085, 26))
        p.put("bronze", ring_band(0.225, 0.007, r(0.225), 0.0030, 48), oval)
    else:
        charm(p, (0.016, 0.300, r(0.3) * flat + 0.006), 0.070)
        if k == 3:
            for a in (0.8, 1.6, 2.4):
                p.put("ice", crystal(0.048, 0.0100, 6, int(a * 9), True), Matrix.Translation((r(0.23) * math.cos(a), 0.205, r(0.23) * flat * math.sin(a))))
    nodes = [("Quiver", p)]
    for i in range(8):
        a = TAU * (i / 8 + 0.03)
        ring = 0.62 if i % 2 else 0.5
        x, z = math.sin(a) * 0.052 * ring, -math.cos(a) * 0.041 * ring
        lean = Matrix.Rotation(-x * 2.6, 4, "Z") @ Matrix.Rotation(z * 2.6, 4, "X")
        where = Matrix.Translation((x * 1.5, 0.655 + 0.02 * math.sin(i * 2.4), z * 1.5)) @ lean @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(i * 0.9, 4, "Y")
        one = Piece(land, 91 + i)
        arrow(one, short=0.36, seed=i + 1)
        nodes.append(("QuiverArrow%d" % (i + 1), one.turned(where)))
    return nodes


# ================================================================ crossbows
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # outline (y, z) cut across X
NUT = 0.130


def flank(outline, thick, bevel, segments=2):
    """Plate drawn from the side of the crossbow, grain along the stock."""
    out = solid(outline, thick, bevel, segments)
    out.uvs = [[(v, u) for u, v in face] for face in out.uvs]
    return out


CROSSBOWS = {
    "hunting_crossbow": dict(butt=-0.215, wide=0.300, wood=("wood", "wood", "wood"), limb="horn"),
    "light_crossbow": dict(butt=-0.150, wide=0.235, wood=("wood", "wood", "pale"), limb="steel"),
    "linden_crossbow": dict(butt=-0.205, wide=0.255, wood=("linden", "ash", "linden"), limb="wood"),
    "crank_crossbow": dict(butt=-0.215, wide=0.265, wood=("wood", "wood", "wood"), limb="steel"),
    "carved_crossbow": dict(butt=-0.215, wide=0.265, wood=("wood", "blackwood", "wood"), limb="horn"),
    "lever_crossbow": dict(butt=-0.205, wide=0.280, wood=("wood", "redwood", "wood"), limb="wood"),
}


def crossbow(land, kind, draw):
    spec = CROSSBOWS[kind]
    p = Piece(land, 95)
    wood = spec["wood"][("stillmere", "vales", "floe").index(land)]
    b = spec["butt"]
    outline = [(b, 0.036), (b - 0.004, -0.010), (b + 0.006, -0.062), (b + 0.040, -0.058), (-0.090, -0.026), (-0.040, -0.017), (0.020, -0.017), (0.052, -0.022), (0.075, -0.012), (0.120, -0.006), (0.300, -0.002), (0.440, 0.006), (0.500, 0.018), (0.505, 0.044), (0.070, 0.046), (0.036, 0.034), (0.0, 0.019), (-0.050, 0.018), (-0.110, 0.028)]
    p.put(wood, flank(outline[::-1], 0.037, 0.0075, 3), SIDE)
    red = land == "vales"
    if red and kind in ("hunting_crossbow", "lever_crossbow", "carved_crossbow"):
        slot = "vermilion" if kind != "carved_crossbow" else "jadecloth"
        for panel in ([(b + 0.010, 0.026), (b + 0.012, -0.046), (b + 0.040, -0.046), (-0.105, -0.018), (-0.112, 0.016)], [(0.180, 0.030), (0.180, 0.006), (0.290, 0.008), (0.400, 0.014), (0.410, 0.030)]):
            p.put(slot, flank(panel, 0.0405, 0.0018, 2), SIDE)
    if kind == "carved_crossbow" or (land == "floe" and kind == "hunting_crossbow"):
        # Bone plates let into both flanks.
        for panel in ([(b + 0.004, 0.030), (b + 0.004, -0.050), (b + 0.028, -0.040), (b + 0.034, -0.008), (b + 0.060, 0.010), (b + 0.056, 0.028)], [(0.085, 0.034), (0.100, 0.004), (0.150, 0.010), (0.200, 0.004), (0.240, 0.018), (0.300, 0.012), (0.330, 0.034)]):
            p.put("bone", flank(panel[::-1], 0.0415, 0.0016, 2), SIDE)
        for y, z in ((b + 0.018, 0.018), (b + 0.016, -0.034), (0.110, 0.022), (0.220, 0.024), (0.305, 0.024)):
            for s in (1, -1):
                p.put("collar", rivet((s * 0.0208, y, z), (s, 0, 0), 0.0034))
    metal = "collar"
    # Butt plate, wrist wrap (the right hand), fore wrap (the left hand).
    p.put(metal, solid([(b - 0.0085, 0.038), (b - 0.0125, -0.012), (b - 0.002, -0.066), (b + 0.010, -0.064), (b + 0.002, -0.012), (b + 0.006, 0.040)], 0.0405, 0.0020, 2), SIDE)
    wrist = Matrix.Translation((0, 0, 0.0005))
    hand = Piece(land, 96)
    grip(hand, -0.052, 0.030, 0.0188, 0.8)
    p.take(hand, wrist)
    fore = Matrix.Translation((0, 0, 0.0220)) @ Matrix.Diagonal((0.0208 / 0.024, 1, 1.02, 1))
    p.put(pick(land, "wrap", "wrap", "leather"), whipping(0.200, 0.262, 0.0240, 0.0024), fore)
    for y in (0.194, 0.268):
        p.put("cord" if land != "floe" else "dark", whipping(y - 0.005, y + 0.005, 0.0245, 0.0020), fore)
    if land == "stillmere":
        rag(p, (0.014, b + 0.085, 0.024), 0.055, 0.013, 2)
        p.put("cord", whipping(b + 0.066, b + 0.094, 0.0285, 0.0022), Matrix.Translation((0, 0, -0.008)) @ Matrix.Diagonal((0.72, 1, 1.35, 1)))
    elif land == "floe":
        p.put("fur", fur(b + 0.085, 0.0290, 0.030, 3, 30, 0.6, 7), Matrix.Translation((0, 0, -0.008)) @ Matrix.Diagonal((0.72, 1, 1.30, 1)))
    # Rail with the bolt groove.
    for s in (1, -1):
        p.put(metal if kind != "linden_crossbow" else "pale", box((s * 0.0062, 0.315, 0.0480), (0.0058, 0.370, 0.0060), 0.0012, 2))
    # Lock: cheeks, nut, trigger and guard.
    for s in (1, -1):
        cheek = [(0.080, 0.060), (0.080, 0.018), (0.170, 0.018), (0.176, 0.034), (0.158, 0.062), (0.110, 0.070)]
        p.put("iron", solid(cheek[::-1], 0.0034, 0.0008, 2), Matrix.Translation((s * 0.0196, 0, 0)) @ SIDE)
        for y, z in ((0.090, 0.028), (0.160, 0.028), (0.112, 0.058)):
            p.put(metal, rivet((s * 0.0212, y, z), (s, 0, 0), 0.0042))
    nut = [(0, -0.0150), (0.0130, -0.0150), (0.0140, -0.0135), (0.0140, 0.0135), (0.0130, 0.0150), (0, 0.0150)]
    p.put("bone" if land != "vales" else "bronze", lathe(nut, 26, 0.0006), Matrix.Translation((0, NUT - 0.006, 0.050)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    p.put("iron", sweep(spline([(0, 0.078, 0.004), (0, 0.064, -0.018), (0, 0.050, -0.034), (0, 0.030, -0.040)], 18), lambda f: 0.0040 - 0.0012 * f, 8))
    p.put("iron", sweep(spline([(0, 0.110, -0.004), (0, 0.108, -0.034), (0, 0.074, -0.052), (0, 0.034, -0.046), (0, 0.020, -0.016)], 34), 1.0, section=[(s * 0.0052, h * 0.0016) for s, h in ((-1, 0), (-0.8, 1), (0.8, 1), (1, 0), (0.8, -1), (-0.8, -1))]))
    p.put("iron", box((0, 0.098, 0.074), (0.016, 0.018, 0.010), 0.002, 2))
    # Prod: two limbs in one sweep, bent back by the draw.
    wide = spec["wide"]
    y0, z0 = 0.462, 0.034

    def prod(u):
        a = abs(u)
        flex = 0.055 * draw
        x = wide * (a - 0.10 * draw * a * a)
        y = y0 - (0.090 + flex) * a**1.9 + 0.022 * max(0.0, (a - 0.80) / 0.20) ** 1.5
        return Vector((math.copysign(x, u), y, z0 + 0.012 * a * a))

    us = np.linspace(-1, 1, 81)
    horn = {"horn": pick(land, "horn", "horn", "ice"), "steel": "steel", "wood": pick(land, "wood", "vermilion", "wood")}[spec["limb"]]
    rows, uvs = [], []
    for i, u in enumerate(us):
        t = (prod(min(1, u + 0.01)) - prod(max(-1, u - 0.01))).normalized()
        n = Vector((0, 0, 1))
        s = t.cross(n).normalized()
        a = abs(u)
        deep, tall = 0.0125 - 0.0055 * a, 0.0175 - 0.0075 * a
        c = prod(u)
        rows.append([c + s * deep * math.copysign(abs(math.cos(w)) ** 0.7, math.cos(w)) + n * tall * math.copysign(abs(math.sin(w)) ** 0.7, math.sin(w)) for w in np.linspace(0, TAU, 20, endpoint=False)])
        uvs.append([(k * 0.0045, (u + 1) * wide) for k in range(21)])
    for end in (0, -1):
        rows.insert(0 if end == 0 else len(rows), [prod(us[end])] * 20)
        uvs.insert(0 if end == 0 else len(uvs), uvs[end])
    p.put(horn, grid(rows, uvs, ring=True))

    def around(u, half, lift, slot, cord=0.0):
        t = (prod(u + 0.01) - prod(u - 0.01)).normalized()
        a = abs(u)
        m = Matrix.Translation(prod(u)) @ aim_flat(t) @ Matrix.Diagonal(((0.0125 - 0.0055 * a) / 0.0175, 1, (0.0175 - 0.0075 * a) / 0.0175, 1))
        shape = whipping(-half, half, 0.0178 + lift, cord) if cord else ring_band(0, half, 0.0178 + lift, 0.0040, 30)
        p.put(slot, shape, m)

    for s in (1, -1):
        around(s * 0.20, 0.014, 0.0, pick(land, "cord", "collar", "collar"), 0.0022 if land == "stillmere" else 0.0)
        around(s * 0.32, 0.012, 0.0, pick(land, "dark", "cord", "dark"), 0.0020)
        around(s * 0.93, 0.011, 0.0, pick(land, "dark", "jadecloth", "dark"), 0.0018)
        tip = prod(s * 0.985)
        p.put(pick(land, "horn", "bronze", "bone"), pebble(tip, (0.0125, 0.0120, 0.0135), 3, 0.05, 3))
        if land == "floe" and horn != "ice":
            p.put("ice", crystal(0.040, 0.0085, 6, 4, True), Matrix.Translation(prod(s * 0.55) + Vector((0, 0.008, 0.008))) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    # Bindings that hold the prod to the stock.
    lash = "cord" if land != "floe" else "dark"
    for s in (1, -1):
        for k in range(4):
            off = (k - 1.5) * 0.0052
            pts = []
            for w in np.linspace(0, TAU, 40, endpoint=False):
                c, q = math.cos(w), math.sin(w)
                pts.append((s * (0.0215 * math.copysign(abs(c) ** 0.45, c)), 0.462 + 0.031 * math.copysign(abs(c) ** 0.6, c) + off, 0.0305 + (0.0215 + 0.0040 * (s > 0)) * math.copysign(abs(q) ** 0.45, q)))
            p.put(lash, sweep(pts, 0.0026, 7, closed=True))
    # Stirrup.
    stirrup = [(0.020, 0.492, 0.030), (0.036, 0.530, 0.030), (0.044, 0.578, 0.030), (0.030, 0.602, 0.030), (0, 0.606, 0.030), (-0.030, 0.602, 0.030), (-0.044, 0.578, 0.030), (-0.036, 0.530, 0.030), (-0.020, 0.492, 0.030)]
    p.put("iron", sweep(spline(stirrup, 60), 0.0050, 10))
    p.put(metal, solid([(0.484, 0.050), (0.484, 0.012), (0.508, 0.014), (0.512, 0.048)][::-1], 0.0440, 0.0020, 2), SIDE)
    # String, from the tips to the rest point or to the nut.
    ends = [prod(-0.955), prod(0.955)]
    rest = (ends[0] + ends[1]) / 2
    mid = Vector((0, rest.y + (NUT - rest.y) * draw, 0.0530))
    path = [ends[0].lerp(mid, i / 16) for i in range(16)] + [mid.lerp(ends[1], i / 16) for i in range(17)]
    p.put("sinew", sweep(path, 0.0023, 8, up=[(0, 0, 1)] * len(path)))
    serve = [q for q in path if abs(q.x) < 0.06]
    if len(serve) < 5:
        serve = path[14:19]
    p.put("tarred", sweep(path[13:20], 0.0032, 9, up=[(0, 0, 1)] * 7))
    if kind == "crank_crossbow":
        drum = [(0, -0.030), (0.0190, -0.030), (0.0200, -0.026), (0.0125, -0.022), (0.0125, 0.022), (0.0200, 0.026), (0.0190, 0.030), (0, 0.030)]
        at = Matrix.Translation((0, -0.135, 0.052)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
        p.put("iron", lathe(drum, 28, 0.0008), at)
        p.put("rope", whipping(-0.020, 0.020, 0.0130, 0.0024), at)
        for s in (1, -1):
            p.put("iron", sweep([(s * 0.028, -0.135, 0.052), (s * 0.044, -0.135, 0.052), (s * 0.046, -0.120, 0.082), (s * 0.048, -0.112, 0.096), (s * 0.052, -0.112, 0.098)], 0.0044, 8))
            p.put("wood", lathe([(0, 0), (0.0080, 0.001), (0.0098, 0.018), (0.0080, 0.036), (0, 0.037)], 16), aim((s, 0, 0), (s * 0.050, -0.112, 0.098)))
            p.put("collar", box((s * 0.0205, -0.135, 0.032), (0.0040, 0.030, 0.052), 0.001, 2))
    elif kind == "lever_crossbow":
        lever = [(0.030, 0.150, 0.030), (0.034, 0.080, 0.052), (0.034, -0.020, 0.060), (0.033, -0.100, 0.056)]
        p.put("iron", sweep(spline(lever, 30), 1.0, section=[(s * 0.0075, h * 0.0030) for s, h in ((-1, 0), (-0.8, 1), (0.8, 1), (1, 0), (0.8, -1), (-0.8, -1))]))
        p.put("collar", lathe([(0, 0), (0.0180, 0.0), (0.0190, 0.003), (0.0170, 0.012), (0, 0.013)], 28), aim((1, 0, 0), (0.0205, 0.150, 0.030)))
        p.put("wood", lathe([(0, 0), (0.0090, 0.002), (0.0108, 0.030), (0.0090, 0.058), (0, 0.060)], 16), aim((0, -1, 0), (0.033, -0.092, 0.056)))
    if kind in ("hunting_crossbow", "lever_crossbow") and land != "stillmere":
        sling = [(-0.022, 0.400, 0.002), (-0.040, 0.300, -0.050), (-0.040, 0.100, -0.105), (-0.034, -0.060, -0.100), (-0.020, b + 0.040, -0.052)]
        p.put("leather", sweep(spline(sling, 60), 1.0, section=[(s * 0.0100, h * 0.0014) for s, h in ((-1, 0), (-0.85, 1), (0.85, 1), (1, 0), (0.85, -1), (-0.85, -1))]))
    charm(p, (0.018, 0.176, 0.010), 0.050, (1, 0, 0))
    return p


def aim_flat(t):
    """Turn +Y onto `t`, keeping +Z up."""
    y = Vector(t).normalized()
    z = Vector((0, 0, 1))
    x = y.cross(z).normalized()
    return Matrix((x, y, x.cross(y))).transposed().to_4x4()


def bolt(p, head="barbed"):
    """Crossbow bolt along +Y, nock at the origin."""
    p.put("ash" if p.land != "floe" else "driftwood", lathe([(0, 0), (0.0050, 0.0005), (0.0050, 0.300), (0, 0.301)], 12, 0.0004))
    for k in range(3):
        p.put(FLETCH[p.land][0], vane(0.016, 0.100, 0.016, k + 3), Matrix.Rotation(TAU * k / 3 + math.pi / 2, 4, "Y"))
    p.put(pick(p.land, "ochrecord", "redsilk", "hidecord"), whipping(0.100, 0.116, 0.0050, 0.0010))
    p.put("iron", lathe([(0.0048, 0.284), (0.0076, 0.285), (0.0078, 0.290), (0.0058, 0.318), (0, 0.320)], 14))
    p.put("steel", blade([(-0.005, 0.314), (-0.018, 0.296), (-0.012, 0.332), (0, 0.376)], [(0.005, 0.314), (0.018, 0.296), (0.012, 0.332), (0, 0.376)], 0.0085, 0.40, None, 36, double=True, taper=0.4, nicks=0))
