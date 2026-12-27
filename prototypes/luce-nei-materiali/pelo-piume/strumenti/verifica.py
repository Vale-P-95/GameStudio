# PROTOTYPE - NOT FOR PRODUCTION
"""Numbers behind the coat. Exit code 1 if one fails.

    python3 fibre_montecarlo.py && python3 verifica.py
The formulas below repeat coat_light.gdshaderinc; the constants are read from it.
"""

import json
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent
SOURCE = (HERE / "shaders" / "coat_light.gdshaderinc").read_text()
LOSS = float(re.search(r"return ([0-9.]+) \* \(vec3\(1\.0\) - paint", SOURCE).group(1))
FACING = float(re.search(r"single = ([0-9.]+) \*", SOURCE).group(1))
failed = []


def check(name, good, value):
    print(("ok    " if good else "FAILS ") + name + "  " + value)
    if not good:
        failed.append(name)


def loss(r):
    return LOSS * (1 - r * r) / np.sqrt(r)


def through(r, n):
    e = np.exp(-loss(r) * n)
    return (1 - r * r) * e / (1 - r * r * e * e)


def back(r, n):
    e = np.exp(-loss(r) * n)
    return r * (1 - e * e) / (1 - r * r * e * e)


# 1. Against photons in a slab of real cylinders.
rows = json.loads((HERE / "misure" / "montecarlo.json").read_text())
new, old, bounce, slant = [], [], [], []
for row in rows:
    n = np.array(row["depths"], float)
    mc = np.array(row["straight"])
    new += list(through(row["endless"], n) - mc[:, 1])
    bounce += list(back(row["endless"], n) - mc[:, 0])
    old += list(row["forward"] ** n - mc[:, 1])
    slant += list(through(row["endless"], 2 * n) - np.array(row["slant_60"])[:, 1])
rms = lambda v: float(np.sqrt(np.mean(np.square(v))))
check("through the coat, straight, rms < 0.04", rms(new) < 0.04, f"{rms(new):.4f}")
check("through the coat at 60 degrees (n / cos), rms < 0.05", rms(slant) < 0.05, f"{rms(slant):.4f}")
check("given back by a finite coat, rms < 0.03", rms(bounce) < 0.03, f"{rms(bounce):.4f}")
check("better than the bare product a_f^n", rms(new) < 0.5 * rms(old), f"a_f^n rms {rms(old):.4f}")

# 2. Limits and energy.
r = np.linspace(0.006, 0.9, 200)[:, None]
n = np.linspace(0, 400, 2000)[None]
check("no hairs: all of it", np.allclose(through(r, 0.0), 1.0), "T(0) = 1")
check("endless coat: nothing", through(0.9, 2000.0) < 1e-3, f"T = {through(0.9, 2000.0):.1e}")
check("T + R never above 1", (through(r, n) + back(r, n)).max() <= 1 + 1e-9, f"{(through(r, n) + back(r, n)).max():.6f}")
e = lambda a, b: np.abs(a - b).max()
two = through(r, 3) ** 2 / (1 - back(r, 3) ** 2)
check("two sheets are one twice as thick", e(two, through(r, 6)) < 1e-9, f"{e(two, through(r, 6)):.1e}")
left = np.exp(-6 * loss(0.25)) / np.exp(-6 * loss(0.06))
check("depth warms: six hairs down a brown (0.25, 0.06) keeps more red than blue", left > 2.0, f"{left:.1f} times")

# 3. What leaves the lit side of the coat, all together, over every direction of the eye.
u = (np.arange(64) + 0.5) / 64
phi = (np.arange(96) + 0.5) / 96 * 2 * np.pi
eye = np.stack(np.meshgrid(u, phi, indexing="ij"), -1).reshape(-1, 2)
to_eye = np.stack([np.sqrt(1 - eye[:, 0] ** 2) * np.cos(eye[:, 1]), np.sqrt(1 - eye[:, 0] ** 2) * np.sin(eye[:, 1]), eye[:, 0]], 1)
worst = 0.0
for mu in (0.03, 0.1, 0.2, 0.35, 0.5, 0.7, 0.9, 1.0):
    light = np.array([np.sqrt(1 - mu * mu), 0, mu])
    seen = to_eye[:, 2]
    share = mu / (mu + seen + 0.1)
    for paint in (0.01, 0.05, 0.2, 0.5, 0.8, 0.9):
        for height in (1.0, 0.6, 0.0):
            deep = min(np.exp(-loss(paint) * (5 * (1 - height) / max(mu, 0.3) - 2.0)), 1.0 + 0.35 * mu)
            lit = paint * ((1 - paint) * FACING * share + paint * mu) * deep
            tips = (1 - paint) * through(paint, 2.0) * 1.8 * share * np.exp(4 * (-to_eye @ light - 1)) * height
            worst = max(worst, float(np.mean((lit + tips) * seen) * 2) / mu)
check("lit side gives back no more than it gets", worst <= 1.0, f"worst {worst:.3f}")
worst = 0.0
cos = np.linspace(-1, 1, 20001)
for n1 in (1.5, 4, 10, 25):
    sharp = 1 / (0.45 + 0.07 * n1)
    lobe = 2 * sharp / (1 - np.exp(-2 * sharp)) * np.exp(sharp * (cos - 1)) * 0.72
    # Thin sheet seen from its far side, the sun straight behind it.
    f = cos > 0
    worst = max(worst, float(np.trapezoid(lobe[f] * cos[f], cos[f]) * 2 * 0.5))
check("far side gives out less than what came through", worst <= 1.0, f"worst {worst:.3f}")
sys.exit(1 if failed else 0)
