"""PROTOTYPE - NOT FOR PRODUCTION
Compares the pictures of prova.gd with the 256 step truth and reads the debug view of the reads.
Usage: python3 misura.py still <view>...   |   python3 misura.py move <view> [mode]"""
import os
import sys

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "uscita", "pixel")


def load(name):
    return np.asarray(Image.open(f"{OUT}/{name}.png").convert("RGB")).astype(float)


def reads(name):
    """Reads per pixel (the debug view keeps reads / 64 in red, 1 in green, in sRGB)."""
    a = load(name) / 255
    r = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    n = np.round(r[..., 0] * 64)
    n[a[..., 1] < 0.9] = 0
    return n


def still(views):
    print("view        mode   mean err  % px >16/255  max   reads: marched px  whole screen  worst")
    for v in views:
        truth = load(f"{v}_truth")
        for mode in ("off", "on", "cones"):
            if not os.path.exists(f"{OUT}/{v}_{mode}.png"):
                continue
            d = np.abs(load(f"{v}_{mode}") - truth).max(-1)
            line = f"{v:11s} {mode:6s} {d.mean():8.2f} {100 * (d > 16).mean():10.2f}% {d.max():6.0f}"
            if os.path.exists(f"{OUT}/{v}_{mode}_reads.png"):
                n = reads(f"{v}_{mode}_reads")
                line += f"   {n[n > 0].mean():8.2f} {n.mean():12.2f} {n.max():9.0f}"
            print(line)


def move(view, mode="on"):
    """Swimming = change of the error between two neighbouring frames, where the truth is still the same."""
    last, step, flick, worst = None, [], [], []
    for i in range(40):
        e = load(f"move/{view}_{mode}_{i:02d}") - load(f"move/{view}_truth_{i:02d}")
        step.append(np.abs(e).mean())
        if last is not None:
            d = np.abs(e - last).max(-1)
            flick.append(d.mean())
            worst.append(100 * (d > 32).mean())
        last = e
    print(f"{view} {mode}: error {np.mean(step):.2f}/255, change of the error between frames {np.mean(flick):.2f}/255, "
          f"pixels jumping by more than 32: {np.mean(worst):.2f}% (worst frame {np.max(worst):.2f}%)")


if __name__ == "__main__":
    still(sys.argv[2:]) if sys.argv[1] == "still" else move(*sys.argv[2:])
