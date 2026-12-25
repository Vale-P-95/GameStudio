# PROTOTYPE - NOT FOR PRODUCTION
"""Builds confronto.jpg from the folders of misura.sh.  foglio.py <folder> <out.jpg>"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, BAR = 640, 360, 22
root, out = pathlib.Path(sys.argv[1]), sys.argv[2]
font = ImageFont.load_default(15)
sheet = Image.new("RGB", (W * 3, (H + BAR) * 3), (24, 24, 26))
draw = ImageDraw.Draw(sheet)


def rows(folder):
    return [json.loads(row) for row in (root / folder / "numbers.jsonl").read_text().splitlines()]


def triangles(row):
    return row["triangles"] if "triangles" in row else row["camera"]["triangles"]


def put(column, line, image, words):
    sheet.paste(image.resize((W, H), Image.LANCZOS), (column * W, line * (H + BAR) + BAR))
    draw.text((column * W + 6, line * (H + BAR) + 2), words, (235, 235, 235), font=font)


def pixels(folder, frame):
    return np.asarray(Image.open(root / folder / f"{frame:03d}.png").convert("RGB")).astype(np.float32)


for column, (folder, name) in enumerate([("far-dense", "maglia densa"), ("far-clusters", "grappoli"), ("far-engine", "LOD del motore")]):
    row = rows(folder)[4]
    count = f"{triangles(row):,}".replace(",", ".")
    put(column, 0, Image.open(root / folder / "004.png"), f"{name}, 1,5 m: {count} triangoli")
put(0, 1, Image.open(root / "colours" / "000.png"), "un colore per grappolo, 3 m")
put(1, 1, Image.open(root / "four-clusters" / "003.png"), "4 copie, un solo dato in memoria")
magenta = pixels("far-clusters-flat", 3).astype(np.uint8)
put(2, 1, Image.fromarray(magenta), "prova delle fessure su magenta, 3 m")

# Error of every frame of the walk against the dense mesh.
frames = len(rows("walk-dense"))
truth = [pixels("walk-dense", i) for i in range(frames)]
curves = {}
for folder in ("walk-engine", "walk-clusters"):
    curves[folder] = [np.abs(pixels(folder, i) - truth[i]).mean() for i in range(frames)]
chart = Image.new("RGB", (W * 2, H), (250, 250, 248))
pen = ImageDraw.Draw(chart)
top = 1.4
left, right, low, high = 60, W * 2 - 210, H - 40, 20
for value in (0.0, 0.5, 1.0):
    y = low - (low - high) * value / top
    pen.line((left, y, right, y), (215, 215, 212))
    pen.text((left - 34, y - 9), f"{value:.1f}".replace(".", ","), (90, 90, 90), font=font)
for folder, colour, name in (("walk-engine", (196, 84, 40), "LOD del motore"), ("walk-clusters", (32, 98, 168), "grappoli")):
    points = [(left + (right - left) * i / (frames - 1), low - (low - high) * v / top) for i, v in enumerate(curves[folder])]
    pen.line(points, colour, 3)
    pen.text((right + 10, points[-1][1] - 9), name, colour, font=font)
pen.text((left, low + 10), "6 m", (90, 90, 90), font=font)
pen.text((right - 24, low + 10), "3 m", (90, 90, 90), font=font)
sheet.paste(chart, (0, (H + BAR) * 2 + BAR))
draw.text((6, (H + BAR) * 2 + 2), "camera che si avvicina in 40 fotogrammi: errore medio (0-255) contro la maglia densa; il gradino e' lo scatto", (235, 235, 235), font=font)
worst = int(np.argmax([np.abs(pixels("walk-clusters", i) - np.asarray(Image.open(root / "walk-clusters" / f"{i:03d}_old.png").convert("RGB"))).mean() for i in range(frames)]))
gap = np.abs(pixels("walk-clusters", worst) - np.asarray(Image.open(root / "walk-clusters" / f"{worst:03d}_old.png").convert("RGB")))
put(2, 2, Image.fromarray(np.clip(gap * 8, 0, 255).astype(np.uint8)), "cambio di dettaglio peggiore dei 40, moltiplicato per 8")
sheet.save(out, quality=82)
