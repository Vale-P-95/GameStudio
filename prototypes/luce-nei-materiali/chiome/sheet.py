# PROTOTYPE - NOT FOR PRODUCTION
"""Puts shots side by side. Usage: sheet.py <out.jpg> <folder> <columns> <cell width> <shot[@x0,y0,x1,y1]=label>..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, folder, cols, wide = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
cells = []
font = ImageFont.load_default(size=15)
for item in sys.argv[5:]:
    shot, label = item.split("=")
    name, _, box = shot.partition("@")
    im = Image.open(f"{folder}/{name}.png").convert("RGB")
    if box:
        im = im.crop(tuple(int(v) for v in box.split(",")))
    im = im.resize((wide, round(wide * im.height / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, d.textlength(label, font=font) + 14, 24), fill="#F4EBD8")
    d.text((7, 3), label, fill="#222222", font=font)
    cells.append(im)
rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
sheet = Image.new("RGB", (wide * cols, sum(r[0].height for r in rows)))
y = 0
for r in rows:
    for i, im in enumerate(r):
        sheet.paste(im, (i * wide, y))
    y += r[0].height
sheet.save(out, quality=88)
