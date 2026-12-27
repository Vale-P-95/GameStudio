# PROTOTYPE - NOT FOR PRODUCTION
"""Does the meadow flicker? Usage: flicker.py <folder> <view> <look> [<look> ...]
step: mean change between two frames; jitter: |a - 2b + c|, change that goes back at once, which is
what the eye calls flicker (mean and worst 1%); relative = jitter against the contrast of the
picture; wave: how much the brightness of broad areas (40 px) swings over the film."""
import glob, sys
import numpy as np
from PIL import Image

folder, view = sys.argv[1:3]
for look in sys.argv[3:]:
    frames = []
    for name in sorted(glob.glob(f"{folder}/{view}_{look}_[0-9][0-9].png")):
        a = np.asarray(Image.open(name).convert("RGB"), float)[230:] / 255
        frames.append(a @ [0.2126, 0.7152, 0.0722])
    f = np.array(frames)
    jitter = np.abs(f[:-2] - 2 * f[1:-1] + f[2:])
    n, h, w = f.shape
    broad = f[:, : h // 40 * 40, : w // 40 * 40].reshape(n, h // 40, 40, w // 40, 40).mean((2, 4))
    print(
        f"{view} {look}: {n} frames, step {np.abs(np.diff(f, axis=0)).mean():.4f}, "
        f"jitter {jitter.mean():.4f}, worst 1% {np.quantile(jitter, 0.99):.4f}, "
        f"relative {jitter.mean() / f.std():.3f}, wave {broad.std(0).mean():.4f}"
        f" ({broad.std(0).mean() / f.mean():.2%})"
    )
