# PROTOTYPE - NOT FOR PRODUCTION
"""python3 tests/test_light.py : exit code 0 when the formulas of flesh_light.gdshaderinc hold.

The constants are read from the shader itself, so a change there is a change here.
"""
import os
import re
import sys

import numpy as np

from diffusion_reference import D, exact

HERE = os.path.dirname(os.path.abspath(__file__))
SHADER = open(os.path.join(HERE, "../shaders/after/flesh_light.gdshaderinc")).read()
body = SHADER[SHADER.index("vec3 flesh_diffusion(") : SHADER.index("// The same with a spherical")]
C1 = float(re.search(r"\(1\.0 \+ ([\d.]+) \* a2\)", body).group(1))
C2, C3 = map(float, re.search(r"q / \(([\d.]+) \+ ([\d.]+) \* q\)", body).groups())
C4 = float(re.search(r"sqrt\(([\d.]+) \* q", body).group(1))
LENGTHS = np.array([float(x) for x in re.search(r"flesh_length = vec3\(([^)]*)\)", SHADER).group(1).split(",")])

bad = 0


def check(what, good, note=""):
    global bad
    bad += not good
    print("ok  " if good else "FAIL", what, note)


def fit(mu, a):
    q = 7 * a * a / (1 + C1 * a * a)
    return 0.5 * mu * (1 - q) + np.sqrt(C4 * q + (0.25 - q / (C2 + C3 * q)) * mu * mu)


def gaussian(mu, a):
    s = min((1 + C1 * a * a) / max(7 * a * a, 1e-5), 2000.0)
    one, two = np.exp(-s), np.exp(-2 * s)
    scale = 1 + 2 * two - 1 / s
    bias = (one - two) / s - two
    x = np.sqrt(max(1 - scale, 1e-8))
    x0, x1 = 0.36 * mu, x / 1.44
    y = np.where(np.abs(x0) <= x1, (x0 + x1) ** 2 / x, np.clip(mu, 0, 1))
    return scale * y + bias


mu = np.linspace(-1, 1, 401)
check("lengths are Jensen's skin", np.allclose(LENGTHS, D, atol=0.005), str(D.round(3)))
worst = {"fit": 0.0, "sg": 0.0, "wrap": 0.0}
for a in (0.005, 0.02, 0.05, 0.1, 0.2, 0.3, 0.42):
    e, f, g = exact(mu, a), fit(mu, a), gaussian(mu, a)
    w = np.maximum((mu + 0.35) / 1.35, 0)
    rms = [float(np.sqrt(np.mean((x - e) ** 2))) for x in (f, g, w)]
    for key, value in zip(worst, rms):
        worst[key] = max(worst[key], value)
    mean = np.trapezoid(f, mu) / 2
    check(f"d/R {a}: rms {rms[0]:.4f}", rms[0] < 0.0075, f"(gaussian {rms[1]:.4f}, wrap 0.35 {rms[2]:.4f})")
    check("  energy: mean is 1/4 within 1%, never above 1, never below 0", abs(mean - 0.25) < 0.0025 and f.max() <= 1 and f.min() > -1e-3, f"{mean:.4f} {f.max():.3f} {f.min():.4f}")
check("no bend gives back the clamped cosine", np.abs(fit(mu, 0.0) - np.maximum(mu, 0)).max() < 1e-9)


def through(depth):
    e = np.exp(-depth / (3 * LENGTHS))
    return 0.25 * (e**3 + 3 * e) * np.clip(4 - 4 * depth / (12 * LENGTHS[0]), 0, 1)


check("no depth lets everything through, never more", np.all(through(0) <= 1) and np.all(through(0) > 0.999))
check("end of the byte lets nothing through", np.all(through(12 * LENGTHS[0]) < 2e-4), str(through(12 * LENGTHS[0])))
deep = np.array([through(d) for d in np.linspace(0, 12, 60)])
check("always less with depth", np.all(np.diff(deep, axis=0) <= 0))
check("red over blue grows with depth: the red comes from the matter", through(4)[0] / through(4)[2] > 5 * through(1)[0] / through(1)[2])
for d in (1, 2, 4, 8):
    print(f"     {d} mm of flesh: {through(d).round(3)}")
print("     worst rms", {k: round(v, 4) for k, v in worst.items()})
sys.exit(1 if bad else 0)
