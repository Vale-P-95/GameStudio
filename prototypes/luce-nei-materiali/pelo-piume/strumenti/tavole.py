# PROTOTYPE - NOT FOR PRODUCTION
"""The plates of shots/: today on the left of each pair, the prototype on the right."""

import pathlib

import numpy as np
from PIL import Image

SHOTS = pathlib.Path(__file__).resolve().parent.parent / "shots"


def pair(model, zoom, light, crop, width):
    both = []
    for look in ("today", "coat"):
        image = Image.open(SHOTS / f"_{model}_{zoom}_{light}_{look}.png").convert("RGB")
        w, h = image.size
        image = image.crop(tuple(int(c * s) for c, s in zip(crop, (w, h, w, h))))
        both.append(image)
    a, b = (np.asarray(i, float) / 255.0 for i in both)
    touched = np.abs(a - b).max(2) > 0.008
    if touched.sum() > 50:
        light_of = lambda x: (np.where(x < 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4) @ [0.2126, 0.7152, 0.0722])[touched].mean()
        print(f"{model:9} {light:6} brightness {light_of(b) / light_of(a):.2f} of today, on {touched.mean() * 100:.0f}% of the frame")
    else:
        print(f"{model:9} {light:6} identical to today")
    half = width // 2
    both = [i.resize((half, i.height * half // i.width), Image.LANCZOS) for i in both]
    out = Image.new("RGB", (width, both[0].height))
    out.paste(both[0], (0, 0))
    out.paste(both[1], (half, 0))
    return out


def plate(name, columns, lights, width=1920):
    rows = []
    for light in lights:
        cells = [pair(m, z, light, crop, width // len(columns)) for m, z, crop in columns]
        row = Image.new("RGB", (width, min(c.height for c in cells)))
        for i, cell in enumerate(cells):
            row.paste(cell, (i * width // len(columns), 0))
        rows.append(row)
    out = Image.new("RGB", (width, sum(r.height for r in rows)))
    y = 0
    for row in rows:
        out.paste(row, (0, y))
        y += row.height
    out.save(SHOTS / name, quality=88)


BASAJAUN = ("basajaun", "near", (0.18, 0.0, 0.8, 1.0))
BONNACON = ("bonnacon", "near", (0.19, 0.0, 0.81, 1.0))
FOX = ("volpe", "near", (0.28, 0.0, 0.82, 1.0))
WREN = ("wren", "near", (0.2, 0.0, 0.74, 1.0))
WING = ("ala", "full", (0.26, 0.15, 0.88, 0.85))
BIRD = ("tarabuso", "full", (0.18, 0.12, 0.93, 0.88))
plate("confronto.jpg", [BASAJAUN, BONNACON], ["back", "side", "noon"])
plate("buio.jpg", [BASAJAUN, BONNACON], ["shade", "night"])
plate("volpe_wren.jpg", [FOX, WREN], ["back", "side", "noon"])
plate("piume.jpg", [WING, BIRD], ["back", "side", "noon", "shade"])
plate("basajaun_intero.jpg", [("basajaun", "full", (0.2, 0.0, 0.8, 1.0))], ["back", "side", "noon"], 1100)
