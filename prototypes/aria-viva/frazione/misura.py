# PROTOTYPE - NOT FOR PRODUCTION
"""Measures the pictures in out/: error against `ref` in CIE L* (0-100), foreground blacks.
Run: python3 -I misura.py out"""

import pathlib
import sys

import numpy as np
from PIL import Image

out = pathlib.Path(sys.argv[1])


def lightness(path):
    c = np.asarray(Image.open(path).convert("RGB"), float) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    y = lin @ [0.2126, 0.7152, 0.0722]
    return np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y)


print("view   picture        mean  p99   max   (|L* - ref|)")
for view in ["bosco", "casa", "valle", "creste"]:
    ref = lightness(out / f"{view}_ref.png")
    for tag in ["s2_n12", "s4_n12", "s2_n12_msaa"]:
        path = out / f"{view}_{tag}.png"
        if path.exists():
            d = np.abs(lightness(path) - ref)
            print(f"{view:6} {tag:12} {d.mean():5.2f} {np.percentile(d, 99):5.2f} {d.max():5.1f}")
print("\nnear blacks (darkest pixels of the bottom third without air): mean L* rise")
for view in ["bosco", "casa", "valle", "creste"]:
    bare = lightness(out / f"{view}_senza.png")[240:]
    air = lightness(out / f"{view}_s2_n12.png")[240:]
    dark = bare <= np.percentile(bare, 5)
    print(f"{view:6} {bare[dark].mean():5.1f} -> {air[dark].mean():5.1f}  (+{(air - bare)[dark].mean():.1f})")
