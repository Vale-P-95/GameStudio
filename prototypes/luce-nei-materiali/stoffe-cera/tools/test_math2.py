# PROTOTYPE - NOT FOR PRODUCTION
"""Numeric checks of round two, on the text of the shader includes themselves turned into numpy.
Exit code 1 if anything fails.    python3 -I tools/test_math2.py"""
import os, re, sys
import numpy as np

np.seterr(divide="ignore", over="ignore")
HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
G = dict(
    vec2=lambda *a: np.array(a, float), vec3=lambda *a: np.array(a if len(a) == 3 else [a[0]] * 3, float) if np.ndim(a[0]) == 0 else a[0],
    max=np.maximum, min=np.minimum, exp=np.exp, sqrt=np.sqrt, abs=np.abs, pow=np.power, log=np.log, clamp=np.clip, dot=np.dot,
    step=lambda e, x: (np.asarray(x) >= e) * 1.0, mix=lambda a, b, t: a + (b - a) * t,
    smoothstep=lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)),
)


def load(path):
    text = re.sub(r"//.*", "", open(f"{HERE}/{path}").read())
    for name, value in re.findall(r"const float (\w+) = ([\d.]+);", text):
        G[name] = float(value)
    for name, args, body in re.findall(r"^(?:float|vec2|vec3) (\w+)\(([^)]*)\) \{\n(.*?)^\}", text, re.S | re.M):
        if any(w in args + body for w in ("packed", "field", "lamp.", "matrix")):
            continue
        lines = [re.sub(r"^(float|vec2|vec3) (?=\w+ =)", "", re.sub(r"\s+", " ", s).strip()) for s in body.split(";") if s.strip()]
        code = f"def {name}({', '.join(a.split()[-1] for a in args.split(','))}):\n" + "\n".join("\t" + s for s in lines)
        exec(re.sub(r"\b(\w+)\.([rgb])\b", lambda m: f"{m[1]}[{'rgb'.index(m[2])}]", code), G)


for part in ("comune/light_path_v2.gdshaderinc", "shaders/giro2/sheet.gdshaderinc", "shaders/giro2/wax.gdshaderinc"):
    load(part)
failed = []


def check(name, good, note=""):
    print(("ok    " if good else "FAIL  ") + name + (f"   {note}" if note else ""))
    if not good:
        failed.append(name)


rng = np.random.default_rng(5)
cross, kept = G["sheet_cross"], G["sheet_kept"]
paints = [rng.uniform(0, 1, 3) for _ in range(400)] + [np.zeros(3), np.ones(3), np.array([1.0, 0, 0]), np.array([0.9, 0.9, 0.88])]

# 1. Energy and sign, whatever the paint, the thickness, the layers and the angle.
most, least, finite = 0.0, 1.0, True
for p in paints:
    for sx in (0.1, 0.8, 1.6, 6):
        for n in (0.2, 1, 3, 8):
            for loose in (0.0, 0.05, 0.2):
                t = cross(p, sx, n, loose)
                r = kept(p, t, 1.4)
                finite &= bool(np.isfinite(t).all() and np.isfinite(r).all())
                least = min(least, t.min(), r.min())
                most = max(most, (r + t * G["sheet_slant"](1.0)).max(), (r + t).max())
check("cloth: front + through <= 1 face on and on average", most <= 1 + 1e-9, f"highest {most:.4f}")
check("cloth: nothing negative, no NaN with paint 0 or 1", finite and least >= 0, f"lowest {least:.4f}")

# 2. The limit does not change the hue.
p = np.array([0.8, 0.2, 0.1])
free, held = cross(p, 0.2, 1.0, 0.0), cross(np.array([0.8, 0.2, 0.1]) * 1.18, 0.2, 1.0, 0.0)
kk = kept(p, cross(p, 0.8, 1.0, 0.05), 1.4)
check("cloth: the front keeps its hue", np.allclose(kk / kk[0], p / p[0]))
one, two = cross(np.array([0.42, 0.08, 0.04]), 1.6, 1, 0.0), cross(np.array([0.42, 0.08, 0.04]), 1.6, 2, 0.0)
check("hem: darker and more saturated", two[0] < one[0] and two[1] / two[0] < one[1] / one[0], f"red {one[0]:.3f} -> {two[0]:.3f}")

# 3. Small folds and the forward lobe share out light, they make none.
c = -1 + 2 * (np.arange(200000) + 0.5) / 200000
means = [2 * G["sheet_facing"](c, w).mean() * 2 for w in (0.0, 0.08, 0.2, 0.45, 0.6)]
check("small folds: same light over all directions", np.allclose(means, 1, atol=0.03), str(np.round(means, 3)))
lobe = 0.5 * G["FORWARD_SHARPNESS"] * np.exp(G["FORWARD_SHARPNESS"] * (c - 1))
# Radiance over light / pi: 2 pi * integral / pi must be one.
check("hot spot: the lobe is worth one", abs(lobe.mean() * 2 * 2 - 1) < 1e-3)

# 4. Lamp anywhere in a round lantern: the mean light on the paper is strength / radius^2, which
# is what the walls then send to each other; photons counted against T / (1 - closed R).
wide, low = 0.3, 0.09
u = -1 + 2 * (np.arange(200000) + 0.5) / 200000
far = np.sqrt(wide**2 + low**2 + 2 * wide * low * u)
falls = (wide + low * u) / far / far**2
check("lamp off centre: mean light on the paper", abs(falls.mean() * wide**2 - 1) < 1e-3, f"bottom over top x{falls[-1] / falls[0] if falls[-1] > falls[0] else falls[0] / falls[-1]:.1f}")
r_, t_, shut = 0.6, 0.3, 0.6
alive, out = np.ones(400000, bool), 0
while alive.any():
    dice = rng.random(alive.sum())
    out += (dice < t_).sum()
    back = (dice >= t_) & (dice < t_ + r_) & (rng.random(len(dice)) < shut)
    alive = back[back]
check("light between the walls = R/(1-R) series", abs(out / 400000 - t_ / (1 - shut * r_)) < 0.004, f"photons {out / 400000:.3f}, formula {t_ / (1 - shut * r_):.3f}")

# 5. Shadow of a round rod lying on the paper, against rays.
worst = 0.0
rod = 0.003
for slope in (0.0, 0.7, 1.5, 3.0):
    x = np.linspace(-0.03, 0.03, 60001)
    way = np.array([-slope, 1.0]) / np.hypot(slope, 1)  # back toward the lamp, rod centre at (0, rod)
    miss = np.abs((0 - x) * way[1] - rod * way[0]) > rod
    ours = np.array([G["sheet_rod"](v, rod, slope, 1e-6, 1.0)[0] for v in x[::50]])
    worst = max(worst, abs((1 - miss).mean() * 0.06 - (1 - ours).mean() * 0.06), abs((x[~miss].mean()) - (x[::50][ours < 0.5]).mean()))
check("rib: width and place of its shadow", worst < 1.5e-4, f"worst {worst * 1000:.2f} mm; half width {rod * 1000:.0f} mm under the lamp, {rod * np.hypot(1, 3) * 1000:.1f} mm far from it")

# 6. LIGHT_VERTEX and the other lamps: only a sheet lit by the sun from behind moves the point.
for reach in (0.06, 0.18):
    print(f"      lamp at 1 m, point moved {reach} m: light wrong by {max(1 / (1 - reach) - 1, 1 - 1 / (1 + reach)):.0%} at most; 0% without sun behind")

# 7. Wax against a photon walk in a column (4 mm between two hits, fractions of the light on the pool).
WAX, STEP, TALL = np.array([0.92, 0.80, 0.54]), 0.4, 15.0
KEPT = 1 - np.exp(-5.09406 * WAX + 2.61188 * WAX**2 - 4.31805 * WAX**3)


def walk(p, d, wide):
    n = len(p)
    out, hits, who, count = np.zeros((n, 3)), np.full(n, 10**6), np.arange(n), np.zeros(n, int)
    for _ in range(4000):
        s = -np.log(rng.random(len(p))) * STEP
        a, b = (d[:, :2] ** 2).sum(1), (p[:, :2] * d[:, :2]).sum(1)
        t = (-b + np.sqrt(np.maximum(b * b - a * ((p[:, :2] ** 2).sum(1) - wide * wide), 0))) / np.maximum(a, 1e-12)
        t = np.minimum(t, np.where(d[:, 2] > 0, -p[:, 2], TALL + p[:, 2]) / np.maximum(np.abs(d[:, 2]), 1e-9))
        gone = s >= t
        out[who[gone]], hits[who[gone]] = p[gone] + d[gone] * t[gone, None], count[gone]
        p, who, count = p[~gone] + d[~gone] * s[~gone, None], who[~gone], count[~gone] + 1
        if len(p) == 0:
            break
        z, f = 2 * rng.random(len(p)) - 1, 2 * np.pi * rng.random(len(p))
        q = np.sqrt(1 - z * z)
        d = np.stack([q * np.cos(f), q * np.sin(f), z], 1)
    return out, np.where(hits[:, None] < 10**6, KEPT ** hits[:, None], 0)


logs, weights = [], []
for wide in (2.0, 3.0, 4.0):
    n = 150000
    r, f, z, g = wide * np.sqrt(rng.random(n)), 2 * np.pi * rng.random(n), np.sqrt(rng.random(n)), 2 * np.pi * rng.random(n)
    q = np.sqrt(1 - z * z)
    out, w = walk(np.stack([r * np.cos(f), r * np.sin(f), 0 * r], 1), np.stack([q * np.cos(g), q * np.sin(g), -z], 1), wide)
    for a, b in ((0.2, 0.6), (0.6, 1.2), (1.2, 2), (2, 3), (3, 4.5)):
        m = (out[:, 2] < -a) & (out[:, 2] >= -b)
        real = w[m].sum(0) / n * wide / (2 * (b - a))
        ours = G["wax_from_pool"](WAX, STEP, wide, (a + b) / 2)
        logs.append(np.log(ours / np.maximum(real, 1e-6)))
        weights.append(np.sqrt(real))
        if wide == 3.0:
            print(f"      {(a + b) / 2:.2f} cm under the pool: photons {real.round(4)}  formula {ours.round(4)}")
off = np.exp(np.sqrt(np.average(np.array(logs) ** 2, weights=np.array(weights)))) - 1
check("wax lit by its flame, against photons", off < 0.25, f"typical error {off:.0%}")
turn = np.cos((np.arange(720) + 0.5) * np.pi / 720)
for wide in (1.0, 3.0):
    total = np.mean([G["wax_front"](WAX, STEP, wide, x) + G["body_transmittance"](WAX, np.full(3, STEP), G["wax_chord"](wide, -x, 0.0), wide) * max(-x, 0) for x in turn], 0) * np.pi
    check(f"wax column of {wide} cm gives back less than it gets", total.max() <= 1.0, f"share {total.round(2)}")
glow = np.array([G["wax_from_pool"](WAX, STEP, 3.0, y) for y in (np.arange(1500) + 0.5) / 100]).sum(0) * 0.01 * 2 / 3.0
check("wax: what leaves the side entered by the pool", glow.max() <= 1, f"share {glow.round(2)}")
print("FAILED: " + ", ".join(failed) if failed else "all good")
sys.exit(1 if failed else 0)
