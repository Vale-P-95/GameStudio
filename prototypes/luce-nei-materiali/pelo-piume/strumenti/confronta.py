# PROTOTYPE - NOT FOR PRODUCTION
"""Puts the shots side by side: one row a light, one column a look. Prints the mean brightness.
    python3 confronta.py OUT MODEL ZOOM lights looks [x0 y0 x1 y1]"""
import pathlib, sys
import numpy as np
from PIL import Image
S = pathlib.Path(__file__).resolve().parent.parent / "shots"
out, model, zoom, lights, looks = sys.argv[1:6]
crop = tuple(float(v) for v in sys.argv[6:10]) or (0, 0, 1, 1)
rows = []
for light in lights.split(","):
    row, tone = [], {}
    for look in looks.split(","):
        i = Image.open(S / f"_{model}_{zoom}_{light}_{look}.png").convert("RGB")
        w, h = i.size
        i = i.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        row.append(np.asarray(i))
    a = [r.astype(float).mean(2) for r in row]
    touched = np.abs(a[0] - a[-1]) > 2
    if touched.any():
        lin = [float((((r / 255.0) ** 2.2) @ [0.2126, 0.7152, 0.0722])[touched].mean()) for r in row]
        print(light, "mean linear brightness where the looks differ", [round(v, 4) for v in lin], "last/first", round(lin[-1] / lin[0], 3))
    rows.append(np.concatenate(row, 1))
o = Image.fromarray(np.concatenate(rows, 0))
if o.width > 1920:
    o = o.resize((1920, o.height * 1920 // o.width), Image.LANCZOS)
o.save(S / out, quality=90)
