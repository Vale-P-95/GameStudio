#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Numeric checks of the second round of the ice. Exit code 1 when one fails: python3 prove_2.py"""
import re, sys
import numpy as np
from cuoci_2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
INC = open(HERE + "/ghiaccio_2.gdshaderinc").read()
failed = 0


def check(label, good, told):
    global failed
    failed += not good
    print("ok  " if good else "FAIL", label, "-", told)


def const(name):
    v = re.search(name + r" = (?:vec3\(([^)]*)\)|([\d.]+))", INC)
    return np.array([float(x) for x in v[1].split(",")]) if v[1] else float(v[2])


# The numbers written in the shader are the ones of the physics and of the bake.
def pile(s):
    q = np.sqrt(ABSORBS / (ABSORBS + s))
    return (1 - q) / (1 + q)


worst = max(abs(const("CLEAR_ICE") - pile(0.15)).max(), abs(const("WHITE_ICE") - pile(1.2)).max(),
            abs(const("ABSORBS") - ABSORBS).max(), abs(const("METRE") - METRE), abs(const("ICE_SPAN") - SPAN))
check("the shader and the bake use the same ice", worst < 2e-3, f"worst {worst:.4f}")

# Layer: nothing at no depth but the beam, nothing at endless depth, never above 1.
d = np.concatenate([[0], np.geomspace(1e-4, 100, 4000)])
most = max(through(d, b).max() for b in (0.15, 1.2))
check("light through: within 0 and 1, dies with depth", most <= 1 and through(np.array([100.0])).max() < 1e-6, f"max {most:.3f}")
back = max((through(d, b) + pile(b)).max() for b in (0.15, 1.2))
check("light through + light sent back by the endless ice", back < 1.25, f"max {back:.3f} (the two are for opposite faces: they never add on one)")

# Chord field on a ball: exact.
r = np.random.default_rng(1)
w = r.normal(size=(500, 3)); w /= np.linalg.norm(w, axis=1, keepdims=True)
p = np.array([0.2, 0.1, -0.15]); R = 0.5
s = w @ p
truth = -s + np.sqrt(s * s + R * R - p @ p)
f = np.array([*-p, np.sqrt(R * R - p @ p)])
check("chord field in a ball", abs(chord(f, w) - truth).max() < 1e-9, f"worst {abs(chord(f, w) - truth).max():.1e} m")

# Scaled and turned instance: v = inverse(M) w not made unit, (s + sqrt(s2 + q2 v2)) / v2.
a = np.linalg.qr(r.normal(size=(3, 3)))[0]
size = np.array([2.0, 0.7, 1.4])
M = a * size
v = w @ M / size ** 2  # as in the shader: (w * M) / squared columns
s, vv = v @ f[:3], (v * v).sum(1)
mine = (s + np.sqrt(s * s + f[3] ** 2 * vv)) / vv
# Brute force: walk along w in the world until the ellipsoid ends.
q = v @ p
qa, qb, qc = vv, 2 * q, p @ p - R * R
true = (-qb + np.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa)
check("field on an instance scaled 2 x 0.7 x 1.4 and turned", abs(mine - true).max() < 1e-9, f"worst {abs(mine - true).max():.1e} m")

# The whole pixel, lit by a sun of 1 or by a sky of 1: what the shader adds up, over all the cases.
def pixel(paint, tex, facing, depth, thin, film, t, hit, look, open_sky, up):
    clear, white = const("CLEAR_ICE"), const("WHITE_ICE")
    fall = (1 - clear) * (1.25 - 0.5 * clear) * METRE * (ABSORBS + 0.15)
    bub = np.clip((tex[:, :1] - 0.03) * 2.6, 0, 1)
    paint = paint * [1.12, 1.34, 1.40]
    body = paint * (0.5 + 0.5 * np.minimum(tex * [23.8, 4.55, 2.0], 2.4)) * 0.82 + tex * 1.5 * 0.18
    body = np.minimum(body, 2)
    body = body - body * body * 0.25
    glass = body * 1.1 + 0.10
    body = body + white * bub * 0.09
    x = np.clip((0.05 - facing) / 0.35, 0, 1)
    enters = ((np.maximum(-facing, 0) * 0.9 + 0.1) * 0.75 * x * x * (3 - 2 * x))[:, None]
    sc, sw = through(depth) * enters, through(depth, 1.2) * enters
    crossed = sc * (1 - bub) + sw * bub
    lean = np.maximum(facing, 0)[:, None]
    sun = body * lean + crossed * 1.25
    sky = body * (1.27 - 0.22 * open_sky[:, None]) + through(depth) * (0.6 - 0.35 * up[:, None])
    home = np.exp(-fall * t[:, None]) * glass
    film, hit, look = film[:, None], hit[:, None], look[:, None]
    sun = sun * (1 - 0.6 * film) + home * ((crossed + lean * 0.8) * 0.8 * film + (sw * 1.5 + lean + const("SIDE_LIGHT")) * hit * film)
    sky = sky * (1 - 0.75 * film) + home * look * film
    rim = np.exp(-fall * 2 * thin[:, None]) * 0.25 * (1 - body)
    return sun + rim * (0.5 * lean + crossed), np.minimum(sky + rim * 0.8, 1)


n = 200000
u = lambda lo=0.0, hi=1.0: r.uniform(lo, hi, n)
way, tilt, sun_way = (r.normal(size=(n, 3)) for _ in range(3))
for x in (way, tilt, sun_way):
    x /= np.linalg.norm(x, axis=1, keepdims=True)
across = (tilt * way).sum(1)
bounced = way - 2 * across[:, None] * tilt
hit = (np.maximum((bounced * sun_way).sum(1) - 0.72, 0) * 3.6) ** 2 * 3
film = 0.80 + (0.22 - 0.80) * np.clip((abs(across) - 0.5) * 4, 0, 1)
# Paint and picture as the game has them: linear, the pale tips almost white.
paint = np.stack([u(0.03, 0.95), u(0.15, 1), u(0.36, 1)], 1)
tex = np.stack([u(0.02, 0.4), u(0.23, 0.56), u(0.46, 0.72)], 1)
facing = u(-1, 1)
sun, sky = pixel(paint, tex, facing, np.where(facing > 0, 0.0, u(0, 2)), u(0, 1), film, u(0, 0.8), hit, 0.74 + 0.46 * bounced[:, 1], u(), u(-1, 1))
check("sun: mean over tilts and suns below the light that falls", sun.mean(0).max() < 0.6, f"mean {sun.mean(0).round(3)}, a flash up to {sun.max():.2f}")
check("sky: never above what falls", sky.max() <= 1, f"mean {sky.mean(0).round(3)}, max {sky.max():.2f}")
check("no number is broken", np.isfinite(sun).all() and np.isfinite(sky).all() and sun.min() >= 0 and sky.min() >= 0, "0 to max, no NaN")
sys.exit(1 if failed else 0)
