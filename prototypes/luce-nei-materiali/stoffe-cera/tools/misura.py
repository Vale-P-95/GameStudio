# PROTOTYPE - NOT FOR PRODUCTION
"""Mean linear luminance of the pixels that change, today and new: python3 -I tools/misura.py <folder>"""
import glob, sys
import numpy as np
from PIL import Image

for a in sorted(glob.glob(sys.argv[1] + "/*_prima.png")):
    pair = [np.asarray(Image.open(p).convert("RGB")) / 255.0 for p in (a, a.replace("_prima", "_dopo"))]
    moved = np.abs(pair[0] - pair[1]).max(2) > 0.006
    light = [((p**2.2) @ [0.2126, 0.7152, 0.0722])[moved].mean() if moved.any() else 0 for p in pair]
    print(f"{a.split('/')[-1][:-10]:26s} changed {moved.mean():5.1%}  today {light[0]:.4f}  new {light[1]:.4f}"
          + (f"  x{light[1] / light[0]:.2f}" if moved.any() else ""))
