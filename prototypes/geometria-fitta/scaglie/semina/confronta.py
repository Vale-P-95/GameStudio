# PROTOTYPE - NOT FOR PRODUCTION
"""Numbers of the dolly. confronta.py folder host [chart.png]

For every frame: mean difference from the reference (every element, whole, finest mesh, drawn at twice the size), 0..255.
A pop is a step of that difference from one frame to the next, over the whole frame and in the worst block of 24 pixels.
"""
import glob
import sys

import numpy as np
from PIL import Image, ImageDraw

folder, host = sys.argv[1:3]
BLOCK = 24


def frames(how):
    return [np.asarray(Image.open(f).convert("RGB"), np.float32) for f in sorted(glob.glob(f"{folder}/{host}_dolly_{how}_*.png"))]


truth = frames("all")
lines = {}
for how in ("tech", "snap", "map"):
    shots = frames(how)
    off = [np.abs(a - b).mean(2) for a, b in zip(shots, truth)]
    h, w = (k // BLOCK * BLOCK for k in off[0].shape)
    blocks = np.array([o[:h, :w].reshape(h // BLOCK, BLOCK, w // BLOCK, BLOCK).mean((1, 3)) for o in off])
    whole = np.array([o.mean() for o in off])
    step = np.abs(np.diff(whole))
    worst = np.abs(np.diff(blocks, axis=0)).reshape(len(off) - 1, -1)
    # What the step is made of: how much the picture itself changes, technique against reference.
    own = np.array([np.abs(shots[i + 1] - shots[i]).mean() - np.abs(truth[i + 1] - truth[i]).mean() for i in range(len(shots) - 1)])
    lines[how] = whole
    print(f"{host} {how:5} mean {whole.mean():.2f} max {whole.max():.2f} | step mean {step.mean():.3f} max {step.max():.3f} at {step.argmax() + 1}"
          f" | block step p99 {np.percentile(worst, 99):.1f} max {worst.max():.1f} | extra motion max {own.max():.3f}")
if len(sys.argv) > 3:
    im = Image.new("RGB", (640, 260), "white")
    d = ImageDraw.Draw(im)
    top = max(v.max() for v in lines.values())
    for (how, v), c in zip(lines.items(), ((200, 40, 30), (230, 150, 20), (40, 80, 200))):
        d.line([(20 + i * 600 / (len(v) - 1), 240 - y / top * 220) for i, y in enumerate(v)], c, 2)
    im.save(sys.argv[3])
