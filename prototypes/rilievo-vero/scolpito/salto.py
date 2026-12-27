"""PROTOTYPE - NOT FOR PRODUCTION
Difference between two pictures: mean step, share of pixels that change, biggest patch that does.
Usage: python3 salto.py a.png b.png [out.png]"""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import label

a, b = (np.asarray(Image.open(f).convert("RGB")).astype(float) for f in sys.argv[1:3])
d = np.abs(a - b).max(-1)
spots, n = label(d > 24)
big = np.bincount(spots.ravel())[1:].max() if n else 0
print(f"{sys.argv[2].split('/')[-1]}: mean {d.mean():.2f}/255, over 8: {(d > 8).mean():.2%}, over 24: {(d > 24).mean():.2%}, biggest patch {big} px")
if len(sys.argv) > 3:
    Image.fromarray(np.clip(np.hstack([a, b, np.repeat(d[..., None] * 4, 3, 2)]), 0, 255).astype(np.uint8)).save(sys.argv[3])
