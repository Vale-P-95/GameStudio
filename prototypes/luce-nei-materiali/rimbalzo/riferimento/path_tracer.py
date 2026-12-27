# PROTOTYPE - NOT FOR PRODUCTION
"""Brute-force light for the scene of the prototype: random paths, no shortcuts.

Writes riferimento/reference.json: for each probe the light received by surfaces that look in 14
directions, against a sun of strength 1, WITHOUT the light that comes straight from the sun and
without the sky. Usage: python3 path_tracer.py [paths per probe]
"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
SCENE = json.loads((HERE.parent / "scena.json").read_text())
PATHS = int(sys.argv[1]) if len(sys.argv) > 1 else 32768
BOUNCES = 8
RNG = np.random.default_rng(7)

LOW = np.array([[b["middle"][0] - b["half"][0], b["bottom"], b["middle"][1] - b["half"][1]] for b in SCENE["boxes"]])
HIGH = np.array([[b["middle"][0] + b["half"][0], b["top"], b["middle"][1] + b["half"][1]] for b in SCENE["boxes"]])
PAINT = np.array([b["paint"] for b in SCENE["boxes"]])
CROWN = SCENE["crowns"][0]
C0, CR = np.array(CROWN["middle"]), np.array(CROWN["radii"])
DENSE, LEAF = CROWN["density"], np.array(CROWN["leaf"])
E, A = np.radians(SCENE["sun"]["elevation"]), np.radians(SCENE["sun"]["azimuth"])
SUN = np.array([np.cos(E) * np.sin(A), np.sin(E), np.cos(E) * np.cos(A)])


def ground_paint(p):
    out = np.tile(np.array(SCENE["ground"]), (len(p), 1))
    for patch in SCENE["patches"]:
        x0, z0, x1, z1 = patch["rect"]
        out[(p[:, 0] >= x0) & (p[:, 0] < x1) & (p[:, 2] >= z0) & (p[:, 2] < z1)] = patch["paint"]
    return out


def boxes(p, d):
    """Distance to the nearest box, which one and the axis of the face."""
    best, which, axis = np.full(len(p), np.inf), np.full(len(p), -1), np.zeros(len(p), int)
    inv = 1.0 / np.where(np.abs(d) < 1e-9, 1e-9, d)
    for i in range(len(LOW)):
        a, b = (LOW[i] - p) * inv, (HIGH[i] - p) * inv
        near = np.minimum(a, b)
        t0, t1 = near.max(1), np.maximum(a, b).min(1)
        hit = (t0 < t1) & (t0 > 1e-4) & (t0 < best)
        best[hit], which[hit], axis[hit] = t0[hit], i, near.argmax(1)[hit]
    return best, which, axis


def crown(p, d):
    """Where a ray enters and leaves the crown."""
    q, v = (p - C0) / CR, d / CR
    a, b, c = (v * v).sum(1), (q * v).sum(1), (q * q).sum(1) - 1.0
    under = b * b - a * c
    root = np.sqrt(np.maximum(under, 0.0))
    t0, t1 = np.maximum((-b - root) / a, 0.0), (-b + root) / a
    miss = (under <= 0) | (t1 <= 0)
    t0[miss] = t1[miss] = 0.0
    return t0, t1


def sun_seen(p):
    d = np.broadcast_to(SUN, p.shape)
    t0, t1 = crown(p, d)
    return np.where(np.isinf(boxes(p, d)[0]), np.exp(-DENSE * (t1 - t0)), 0.0)


def sphere(n):
    z, a = RNG.uniform(-1, 1, n), RNG.uniform(0, 2 * np.pi, n)
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), z, r * np.sin(a)], 1)


def look(p, d):
    """Light that comes back along each ray (all bounces, and the first alone)."""
    total, first = np.zeros((len(p), 3)), None
    alive, left = np.arange(len(p)), np.ones((len(p), 3))
    for bounce in range(BOUNCES):
        far, which, axis = boxes(p, d)
        down = np.where(d[:, 1] < -1e-9, -p[:, 1] / np.minimum(d[:, 1], -1e-9), np.inf)
        on_ground = (down > 1e-4) & (down < far)
        far = np.where(on_ground, down, far)
        t0, t1 = crown(p, d)
        meet = t0 + RNG.exponential(1.0 / DENSE, len(p))
        in_leaves = (t1 > t0) & (meet < t1) & (meet < far)
        t = np.where(in_leaves, meet, far)
        keep = np.isfinite(t)
        p, d, left, alive = p[keep], d[keep], left[keep], alive[keep]
        t, which, axis, on_ground, in_leaves = t[keep], which[keep], axis[keep], on_ground[keep], in_leaves[keep]
        if len(p) == 0:
            break
        p = p + d * t[:, None]
        n = np.zeros_like(p)
        n[np.arange(len(p)), axis] = -np.sign(d[np.arange(len(p)), axis])
        n[on_ground] = [0, 1, 0]
        paint = np.where(on_ground[:, None], ground_paint(p), PAINT[np.maximum(which, 0)])
        paint = np.where(in_leaves[:, None], LEAF, paint)
        left = left * paint
        p = p + n * (~in_leaves)[:, None] * 1e-3
        facing = np.where(in_leaves, 0.25, np.maximum(n @ SUN, 0.0)) / np.pi
        np.add.at(total, alive, left * (facing * sun_seen(p))[:, None])
        if bounce == 0:
            first = total.copy()
        ball = sphere(len(p))
        d = np.where(in_leaves[:, None], ball, n + ball * 0.9999)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
    return total, first if first is not None else total


NORMALS = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]
NORMALS += [[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
NORMALS = np.array(NORMALS, float)
NORMALS /= np.linalg.norm(NORMALS, axis=1, keepdims=True)

out = {"normals": NORMALS.tolist(), "paths": PATHS, "probes": []}
for place in SCENE["probes"]:
    rays = sphere(PATHS)
    light, once = look(np.tile(np.array(place, float), (PATHS, 1)), rays)
    scale = 4 * np.pi / PATHS
    got = np.maximum(NORMALS @ rays.T, 0.0) @ light * scale
    got_once = np.maximum(NORMALS @ rays.T, 0.0) @ once * scale
    # The best that four numbers for each colour can do, had we the exact light.
    linear = (light.sum(0) * scale / 4)[None] + NORMALS @ (rays.T @ light * scale) / 2
    out["probes"].append(
        {"at": place, "light": got.round(5).tolist(), "one_bounce": got_once.round(5).tolist(),
         "linear": np.maximum(linear, 0).round(5).tolist()})
(HERE / "reference.json").write_text(json.dumps(out))
truth = np.array([q["light"] for q in out["probes"]])
line = np.array([q["linear"] for q in out["probes"]])
print("probes", len(truth), "mean light", truth.mean((0, 1)).round(4))
print("second bounce and after: %.1f%% of the light" % (100 * (1 - np.sum([q["one_bounce"] for q in out["probes"]]) / truth.sum())))
print("error of four numbers alone: %.4f rms (%.1f%% of the mean)" % (np.sqrt(((line - truth) ** 2).mean()), 100 * np.sqrt(((line - truth) ** 2).mean()) / truth.mean()))
