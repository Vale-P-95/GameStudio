"""PROTOTYPE - NOT FOR PRODUCTION
Puts the pictures of `lastra.tscn -- sheet` side by side: before | after | real geometry.
Usage: python3 luce/tavola.py <out.jpg> <material...>"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "uscita", "luce")
W, H = 800, 560
LABELS = {"prima": "PRIMA: solo normal map", "dopo": "DOPO: + ombra e occlusione del rilievo", "vero": "RIFERIMENTO: geometria fitta + shadow map"}
font = ImageFont.load_default(26)
names = sys.argv[2:]
sheet = Image.new("RGB", (W * 3 + 20, (H + 10) * len(names) + 40), "#181818")
draw = ImageDraw.Draw(sheet)
for x, (kind, label) in enumerate(LABELS.items()):
    draw.text((x * (W + 10) + 10, 5), label, "#eeeeee", font=font)
    for y, name in enumerate(names):
        image = Image.open(f"{OUT}/lastra_{name}_{kind}.png").convert("RGB")
        w, h = image.size
        cut = h * W // H
        image = image.crop(((w - cut) // 2, 0, (w + cut) // 2, h)).resize((W, H), Image.LANCZOS)
        sheet.paste(image, (x * (W + 10), 40 + y * (H + 10)))
sheet.save(f"{OUT}/{sys.argv[1]}", quality=92)
