# PROTOTYPE - NOT FOR PRODUCTION
"""Does the light stay the same from one level to the next? Reads the finest (8x) pages that test.tscn leaves in
/tmp/oltre4k, builds the coarser levels as page_synth.gd does (mean slope, mean colour) and lights both with
Godot's formulas (GGX, Smith, Burley). Before = same roughness; after = widened by the lost slopes.
Run: python3 -I -B light.py [factor of the variance, default 1]"""
import sys

import numpy as np
from PIL import Image

DIR = "/tmp/oltre4k/"
PAGES = [(2, 2), (5, 3), (9, 11)]
K = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
# (sun height, sun azimuth, eye height, eye azimuth): mirror, 30 degrees off, grazing sun, crossed
SETUPS = {"specchio": [(45, 0, 45, 180), (45, 90, 45, 270)], "30 gradi fuori": [(45, 0, 75, 180), (45, 90, 75, 270)],
          "sole a 17": [(17, 0, 60, 180), (17, 90, 60, 270)]}


def direction(height, azimuth):
    h, a = np.radians(height), np.radians(azimuth)
    return np.array([np.cos(h) * np.cos(a), np.cos(h) * np.sin(a), np.sin(h)])


def shrink(a, s):
    n = a.shape[0] // s
    return a.reshape(n, s, n, s, -1).mean((1, 3))


def light(slope, alpha2, f0, to_sun, to_eye):
    """Mean highlight and mean diffuse (white surface)."""
    n = np.dstack([slope, np.ones(slope.shape[:2])])
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    half = to_sun + to_eye
    half /= np.linalg.norm(half)
    nl, nv, nh = np.clip(n @ to_sun, 0, 1), np.clip(n @ to_eye, 1e-4, 1), np.clip(n @ half, 0, 1)
    d = alpha2 / (np.pi * (nh * nh * (alpha2 - 1) + 1) ** 2)
    a = np.sqrt(alpha2)
    vis = 0.5 / np.maximum((1 - a) * 2 * nl * nv + a * (nl + nv), 1e-6)  # Godot: mix(2 NL NV, NL + NV, alpha)
    lh = to_sun @ half
    f90 = 2 * lh * lh * np.sqrt(a) - 0.5
    burley = (1 + f90 * (1 - nl) ** 5) * (1 + f90 * (1 - nv) ** 5) / np.pi
    return (nl * d * vis * f0).mean(), (nl * burley).mean()


def main():
    worst = {r: np.zeros(3) for r in (0.3, 0.6, 0.9)}
    print(f"scarto medio della luce, livello grossolano contro 8x; varianza x {K:g}")
    for mat in ("stone", "bark", "cloth"):
        for s in (2, 4, 8):
            for rough in (0.3, 0.6, 0.9):
                line = f"{mat:6s} da 8x a {8 // s}x  ruvidita {rough}:"
                for name, setups in SETUPS.items():
                    fine, before, after = np.zeros(2), np.zeros(2), np.zeros(2)
                    for x, y in PAGES:
                        n = np.asarray(Image.open(f"{DIR}page_{mat}_{x}_{y}_1.png")).astype(float)[..., :2] / 127.5 - 1
                        slope = n / np.sqrt(np.maximum(1 - (n ** 2).sum(-1, keepdims=True), 0.0025))
                        mean = shrink(slope, s)
                        lost = shrink((slope ** 2).sum(-1), s)[..., 0] - (mean ** 2).sum(-1)
                        a2 = rough ** 4
                        for e in setups:
                            sun, eye = direction(*e[:2]), direction(*e[2:])
                            fine += light(slope, np.full(slope.shape[:2], a2), 0.04, sun, eye)
                            before += light(mean, np.full(lost.shape, a2), 0.04, sun, eye)
                            after += light(mean, np.minimum(a2 + K * lost, 1), 0.04, sun, eye)
                    worst[rough] = np.maximum(worst[rough], [abs(before / fine - 1)[0], abs(after / fine - 1)[0], abs(after / fine - 1)[1]])
                    b, a = 100 * (before / fine - 1), 100 * (after / fine - 1)
                    line += f"  {name}: riflesso {b[0]:+.0f} -> {a[0]:+.0f}%, diffusa {b[1]:+.0f} -> {a[1]:+.0f}%"
                print(line)
    for rough, w in worst.items():
        print(f"ruvidita {rough}: scarto peggiore del riflesso {w[0]:.0%} -> {w[1]:.0%}, della diffusa {w[2]:.0%}")


if __name__ == "__main__":
    main()
