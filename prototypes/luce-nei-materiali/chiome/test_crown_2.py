# PROTOTYPE - NOT FOR PRODUCTION
"""Numeric checks of the second round. Exit code 0 when all hold.
The formulas are the ones of crown_leaves_2.gdshader and light_path_v2, written again here: a
headless run has no graphics card to ask.     Usage: python3 test_crown_2.py
"""
import re, struct, sys
import numpy as np
from PIL import Image
import bake_2 as b
import sky_fit

SHADER = open("crown_leaves_2.gdshader").read()
bad = 0


def expect(what, good, value):
    global bad
    print(f"{'ok  ' if good else 'FAIL'}  {what}: {value:.4f}")
    bad += not good


def smooth(a, z, x):
    t = np.clip((x - a) / (z - a), 0, 1)
    return t * t * (3 - 2 * t)


def ray_number(x, y, leaf, weight):
    v = (np.sin(x + 0.31 * y + 1.7 * np.sin(0.83 * y - 0.37 * x))
         + np.sin(1.09 * y - 0.53 * x + 1.3 * np.sin(0.71 * x + 0.45 * y + 2.0)) + weight * (leaf - 0.5))
    return 0.001 + 0.998 * smooth(-2.15, 2.15, v / np.sqrt(1 + weight * weight / 12))


def beam(share, number):
    soft = np.clip(2 * np.minimum(share, 1 - share), 1e-3, 0.2)
    return np.clip((share - number) / soft + 0.5, 0, 1)


def glow(near, far, albedo):
    k = np.sqrt(1 - 0.9 * albedo)
    e = np.exp(-near)
    return e, np.maximum(np.exp(-k * near) * 2.5 / (1 + 1.5 * k) - e, 0) * (0.344 - 0.258 * np.exp(-0.57 * far))


rng = np.random.default_rng(4)

# Shafts: they move the sun about, they never add any.
x, y, u = rng.uniform(0, 500, (3, 300000))
u = u / 500
for weight, name in ((1.4, "near"), (0.0, "far")):
    n = ray_number(x, y, u, weight)
    off = max(abs(beam(np.full(n.shape, s), n).mean() - s) for s in np.linspace(0, 1, 21))
    expect(f"shafts, {name}: mean light less the share", off < 0.035, off)
even = max(abs(beam(np.full(u.shape, s), u).mean() - s) for s in np.linspace(0, 1, 41))
expect("step of the sun: mean less the share, even numbers", even < 0.003, even)
n = ray_number(x, y, u, 1.4)
expect("open air: every leaf in the full sun", beam(np.ones(n.shape), n).min() == 1, beam(np.ones(n.shape), n).min())
expect("endless foliage: no leaf in the sun", beam(np.zeros(n.shape), n).max() == 0, beam(np.zeros(n.shape), n).max())

# Energy.
# Inside a cloud that scatters, the light on a leaf may well pass 1: it comes back again and again.
# What cannot pass 1 is what all the leaves of a crown soak up. Per unit of depth there are two of
# leaf area (G = 0.5), with two sides each: hence the 4.
worst = 0.0
for a in np.linspace(0, 1, 11):
    for deep in (0.5, 1, 2, 4, 8, 16):
        t = (np.arange(2000) + 0.5) * deep / 2000
        e, g = glow(t, deep - t, a)
        worst = max(worst, ((1 - a) * (e + 4 * g)).sum() * deep / 2000)
expect("sun soaked up by a whole crown, at most 1", worst <= 1.0 + 1e-6, worst)
e, g = glow(np.array([0.0, 20.0]), np.array([20.0, 0.0]), 0.6)
expect("nothing left at depth 20", (e + g)[1] < 1e-4, (e + g)[1])

# The relief: numbers of the leaves spread evenly over the paint, tilts that cancel out far away.
for who in ("oak", "alder"):
    m = np.asarray(Image.open(f"fields/leaf_relief_{who}.png")) / 255.0
    alpha = np.asarray(Image.open(f"tmp_assets/tree_{who}_leaves.png").convert("RGBA"))[::2, ::2, 3] > 115
    n = np.sort(m[..., 2][alpha])
    off = abs(n - np.linspace(0, 1, len(n))).max()
    expect(f"{who}: leaf numbers even over the paint", off < 0.05, off)
    tilt = (m[..., :2][alpha] * 2 - 1).mean(0)
    expect(f"{who}: mean tilt of the leaves", np.linalg.norm(tilt) < 0.08, np.linalg.norm(tilt))

# Constants of the wide lights in the shader, and the fields in the files, against marched crowns.
k = [float(v) for v in (re.search(r"vec4\(([\d.]+) \* path.y", SHADER)[1], re.search(r"SIDE_K = ([\d.]+)", SHADER)[1],
                        re.search(r"SIDE_K = ([\d.]+)", SHADER)[1], re.search(r"-([\d.]+) \* path.y\);", SHADER)[1])]
m = re.search(r"core = vec4\(([\d.]+), SIDE_M, SIDE_M, ([\d.]+)\)", SHADER)
side = float(re.search(r"SIDE_M = ([\d.]+)", SHADER)[1])
core = [float(m[1]), side, side, float(m[2])]
for who in ("oak", "alder"):
    light, f = sky_fit.crown(who)
    for i, (name, (axis, lobe)) in enumerate(sky_fit.LOBES.items()):
        w = lobe(b.DIRS)
        err = sky_fit.model((k[i], core[i]), f, axis) - light @ (w / w.sum())
        expect(f"{who}: {name} through the crown, rms", np.sqrt((err ** 2).mean()) < 0.10, np.sqrt((err ** 2).mean()))
    # Read back from the file, between the corners of the cards, against the marched crown.
    crown = b.Crown(f"tree_{who}_a", who, 0.22)
    crown.calibrate(np.random.default_rng(5))
    crown.scale *= min(0.5 * b.SPECIES[who][0] * b.SPECIES[who][1] / crown.across(), 1.0)
    file, means = open(f"fields/tree_{who}_a.chord", "rb"), []
    for level in range(3):
        v, uv, tri = b.load(f"tmp_assets/tree_{who}_a_LOD{level}.glb")
        n = struct.unpack("<I", file.read(4))[0]
        expect(f"{who} level {level}: one field per vertex", n == len(v), n)
        field = b.unpack(np.frombuffer(file.read(n * 4), np.uint8).reshape(-1, 4).astype(float))
        reach = np.frombuffer(file.read(n), np.uint8) / 255 * b.REACH_RANGE
        means.append(b.mean_light(v, tri, field))
        if level:
            continue
        area = np.linalg.norm(np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]), axis=1)
        t = tri[rng.choice(len(tri), 1500, p=area / area.sum())]
        w = rng.dirichlet((1, 1, 1), 1500)
        leaf = crown.opaque(np.einsum("nk,nkx->nx", w, uv[t]))
        t, w = t[leaf], w[leaf]
        p, f = np.einsum("nk,nkx->nx", w, v[t]), np.einsum("nk,nkx->nx", w, field[t])
        sun = np.flatnonzero((b.DIRS[:, 1] > 0.19) & (b.DIRS[:, 1] < 0.89))
        got, truth = np.exp(-b.chord(f, b.DIRS[sun])), np.exp(-crown.march(p, b.DIRS[sun]))
        rms = np.sqrt(((got - truth) ** 2).mean())
        expect(f"{who}: sun on the painted leaves, rms", rms < 0.17, rms)
        expect(f"{who}: same, mean less the truth", abs((got - truth).mean()) < 0.04, (got - truth).mean())
        print(f"      share in the sun {truth.mean():.3f}; a single number for the whole crown would miss by {truth.std():.3f}")
        # Past the crown nothing of it is left: what the shadow map answers is only the others.
        pick = rng.choice(sun, len(v))
        way = b.DIRS[pick]
        out = b.chord(field, b.DIRS)[np.arange(n), pick] * reach + 0.8
        clear = crown.light(v + way * out[:, None], way, rng, 4).mean()
        expect(f"{who}: past the crown its own shadow is gone", clear > 0.94, clear)
    expect(f"{who}: near and far levels as bright", max(means) - min(means) < 0.01, max(means) - min(means))

print(f"FAILED {bad}" if bad else "ALL PASSED")
sys.exit(1 if bad else 0)
