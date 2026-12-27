# PROTOTYPE - NOT FOR PRODUCTION
"""Numeric checks of the light maths. It runs the text of the shader includes themselves (turned
into numpy), so what is tested is what is drawn. Exit code 1 if anything fails.

    python3 -I tools/test_math.py
"""
import os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)) + "/.."
SPACE = dict(
    vec3=lambda *a: np.array(a if len(a) == 3 else a * 3, float) * 1.0,
    vec4=lambda *a: np.concatenate([np.atleast_1d(x) for x in a]).astype(float),
    max=np.maximum, min=np.minimum, exp=np.exp, sqrt=np.sqrt, abs=np.abs, pow=np.power,
    clamp=np.clip, dot=np.dot,
)


def load(path):
    """Loads the functions made only of declarations and a return."""
    text = re.sub(r"//.*", "", open(f"{HERE}/{path}").read())
    for name, value in re.findall(r"const float (\w+) = ([\d.]+);", text):
        SPACE[name] = float(value)
    for name, args, body in re.findall(r"^(?:float|vec3|vec4) (\w+)\(([^)]*)\) \{\n(.*?)^\}", text, re.S | re.M):
        if "packed" in args or "VIEW" in body or "?" in body or "if (" in body or "\tsheet_" in body:
            continue
        lines = [re.sub(r"\s+", " ", s).strip() for s in body.split(";")]
        lines = [re.sub(r"^(float|vec3|vec4) (?=\w+ =)", "", s) for s in lines if s]
        names = ", ".join(a.split()[-1] for a in args.split(","))
        code = f"def {name}({names}):\n" + "\n".join("\t" + s for s in lines)
        code = re.sub(r"\ball\b", "all_", code).replace("field.xyz", "field[:3]").replace("field.w", "field[3]")
        code = re.sub(r"room\.([rgb])", lambda m: f"room[{'rgb'.index(m[1])}]", code)
        exec(code, SPACE)


load("comune/light_path.gdshaderinc")
load("shaders/sheet_light.gdshaderinc")
load("shaders/wax.gdshaderinc")
G = SPACE
failed = []


def check(name, good, note=""):
    print(("ok    " if good else "FAIL  ") + name + (f"   {note}" if note else ""))
    if not good:
        failed.append(name)


rng = np.random.default_rng(5)
T, R = G["sheet_transmittance"], G["sheet_reflectance"]
paints = [rng.uniform(0.01, 0.95, 3) for _ in range(300)]

# 1. Layers: n times the thickness is the stack of n sheets, T1T2/(1-R1R2).
worst = 0.0
for p in paints:
    x1, x2 = rng.uniform(0.2, 3, 2)
    stack = T(p, x1) * T(p, x2) / (1 - R(p, x1) * R(p, x2))
    worst = max(worst, np.abs(stack - T(p, x1 + x2)).max())
check("two layers = T1T2/(1-R1R2)", worst < 1e-9, f"largest error {worst:.1e}")

# 2. Kubelka-Munk against its two equations integrated in 4000 thin slices.
worst = 0.0
for p in paints[:40]:
    x = rng.uniform(0.3, 3)
    k, n = (1 - p) ** 2 / (2 * p), 4000
    dt, dr = 1 - (k + 1) * x / n, x / n
    tt, rr = np.ones(3), np.zeros(3)
    for _ in range(n):
        inner = 1 / (1 - rr * dr)
        rr, tt = dr + dt * dt * rr * inner, tt * dt * inner
    worst = max(worst, np.abs(tt - T(p, x)).max())
check("sheet = thin slices added one by one", worst < 2e-3, f"largest error {worst:.1e}")

# 3. Two layers are darker and more saturated.
for name, p in (("red cloth", np.array([0.42, 0.08, 0.04])), ("cream", np.array([0.72, 0.65, 0.52]))):
    one, two = T(p, 1.5), T(p, 3.0)
    s1, s2 = 1 - one.min() / one.max(), 1 - two.min() / two.max()
    check(f"hem of {name}: darker and more saturated", two.max() < one.max() and s2 > s1,
          f"light {one.max():.3f} -> {two.max():.3f}, saturation {s1:.2f} -> {s2:.2f}")

# 4. Energy: threads (front and back) and holes, every angle, every paint, every thickness.
top = 0.0
for p in paints:
    for x in (0.1, 0.6, 1.5, 3, 8):
        through = T(p, x)
        kept = G["sheet_kept"](p, through)
        front = 1 / (1 + G["FRONT_WRAP"])  # the wrapped cosine seen face on; its mean is 1
        top = max(top, (kept + through).max(), (kept * front + through * G["sheet_slant"](1.0)).max())
        assert np.allclose(kept / kept[0], p / p[0])  # the limit keeps the hue
check("cloth never gives back more than it gets", top <= 1.0 + 1e-9, f"highest sum {top:.4f}, face on and over the hemisphere")
mu = (np.arange(4000) + 0.5) / 4000
check("slant keeps the energy over the hemisphere", abs((2 * mu * G["sheet_slant"](mu)).mean() - 1) < 1e-3)

# The straight beam through the holes, integrated over the sphere, gives 1.
c = -1 + 2 * (np.arange(400000) + 0.5) / 400000
k = G["BEAM_SHARPNESS"]
lobe = 0.5 * k * np.exp(k * (c - 1)) / np.pi
check("beam lobe holds the light of the holes", abs((lobe * 2 * np.pi).mean() * 2 - 1) < 2e-3)

# 5. Limits.
check("no thickness lets everything through", np.allclose(T(paints[0], 1e-6), 1, atol=1e-4))
check("endless thickness lets nothing through", T(np.full(3, 0.9), 200.0).max() < 1e-6)
check("holes: face on, edge on", abs(G["sheet_gaps"](0.04, 1, 1.0) - 0.04) < 1e-12 and G["sheet_gaps"](0.04, 1, 0.0) < 1e-20)

# 6. Wax against a photon walk in a cylinder (isotropic, no refraction, 4 mm between two hits).
WAX = np.array([0.92, 0.80, 0.54])
KEPT = 1 - np.exp(-5.09406 * WAX + 2.61188 * WAX**2 - 4.31805 * WAX**3)
STEP, TALL = 0.4, 15.0


def walk(p, d, wide):
    n = len(p)
    out, hits, who, count = np.zeros((n, 3)), np.full(n, 10**6), np.arange(n), np.zeros(n, int)
    for _ in range(4000):
        s = -np.log(rng.random(len(p))) * STEP
        a = (d[:, :2] ** 2).sum(1)
        b = (p[:, :2] * d[:, :2]).sum(1)
        t = (-b + np.sqrt(np.maximum(b * b - a * ((p[:, :2] ** 2).sum(1) - wide * wide), 0))) / np.maximum(a, 1e-12)
        t = np.minimum(t, np.where(d[:, 2] > 0, -p[:, 2], TALL + p[:, 2]) / np.maximum(np.abs(d[:, 2]), 1e-9))
        gone = s >= t
        out[who[gone]] = p[gone] + d[gone] * t[gone, None]
        hits[who[gone]] = count[gone]
        p, who, count = p[~gone] + d[~gone] * s[~gone, None], who[~gone], count[~gone] + 1
        if len(p) == 0:
            break
        z, f = 2 * rng.random(len(p)) - 1, 2 * np.pi * rng.random(len(p))
        q = np.sqrt(1 - z * z)
        d = np.stack([q * np.cos(f), q * np.sin(f), z], 1)
    return out, np.where(hits[:, None] < 10**6, KEPT ** hits[:, None], 0)


logs, weights = [], []
for wide, over in ((3.0, 1.5), (3.2, 2.0), (2.0, 1.5), (4.0, 2.5)):
    n = 150000
    low = over / np.hypot(over, wide)
    z, f = low + (1 - low) * rng.random(n), 2 * np.pi * rng.random(n)
    q = np.sqrt(1 - z * z)
    d = np.stack([q * np.cos(f), q * np.sin(f), -z], 1)
    p = np.array([0, 0, over]) + d * (over / z)[:, None]
    p[:, 2] = 0
    out, w = walk(p, d, wide)
    w = w * 2 * np.pi * (1 - low) / n
    pool = G["wax_pool_light"](wide, over, 2.0)
    for a, b in ((0.1, 0.4), (0.4, 0.8), (0.8, 1.3), (1.3, 2), (2, 3), (3, 4), (4, 5)):
        m = (out[:, 2] < -a) & (out[:, 2] >= -b)
        real = w[m].sum(0) / (2 * np.pi * wide * (b - a))
        ours = G["wax_from_flame"](WAX, STEP, pool, (a + b) / 2)
        logs.append(np.log(ours / real))
        weights.append(np.sqrt(real))
        if wide == 3.2:
            print(f"      {(a + b) / 2:.2f} cm under the pool: photons {real.round(4)}  formula {ours.round(4)}")
off = np.exp(np.sqrt(np.average(np.array(logs) ** 2, weights=np.array(weights)))) - 1
check("wax lit by its flame, against photons", off < 0.45, f"typical error {off:.0%}")

n, wide = 400000, 3.0
y = wide * (2 * rng.random(n) - 1)
out, w = walk(np.stack([np.sqrt(wide**2 - y * y), y, np.full(n, -TALL / 2)], 1), np.tile([-1.0, 0, 0], (n, 1)), wide)
turn = np.degrees(np.arctan2(np.abs(out[:, 1]), out[:, 0]))
errors = []
for a in range(0, 180, 10):
    m = (turn >= a) & (turn < a + 10) & (np.abs(out[:, 2] + TALL / 2) < TALL * 0.499)
    real = w[m].sum(0) * 2 * wide / n / (2 * wide * np.radians(10))
    c = np.cos(np.radians(a + 5))
    ours = G["wax_front"](WAX, c) + G["wax_through"](WAX, STEP, G["wax_chord"](wide, -c, 0.0)) * max(-c, 0)
    errors.append(ours - real)
rms = np.sqrt(np.mean(np.square(errors)))
check("wax in the sun, against photons", rms < 0.03, f"rms error {rms:.3f} of the light that falls")
total = np.mean([G["wax_front"](WAX, c) + G["wax_through"](WAX, STEP, G["wax_chord"](wide, -c, 0.0)) * max(-c, 0)
                 for c in np.cos((np.arange(720) + 0.5) * np.pi / 720)], 0) * np.pi / 2 * 1.0
check("a wax cylinder gives back less than it gets", total.max() <= 1.0, f"share of the light {total.round(2)}")
check("wax: flame light dies far below", G["wax_from_flame"](WAX, STEP, 1.0, 60.0).max() < 1e-6)
print("FAILED: " + ", ".join(failed) if failed else "all good")
sys.exit(1 if failed else 0)
