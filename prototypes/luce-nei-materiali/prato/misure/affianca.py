# PROTOTYPE - NOT FOR PRODUCTION
"""Side by side pictures. Usage: affianca.py <folder of the shots> <folder of the results>"""
import sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
font = ImageFont.load_default(20)
ROWS = [
    ("back", "sole davanti, 12 gradi"), ("knee", "ad altezza ginocchio, sole davanti"),
    ("front", "sole alle spalle, 12 gradi"), ("side", "sole di lato, 25 gradi"),
    ("noon", "mezzogiorno, 62 gradi"), ("shade", "ombra di un muro"), ("night", "notte, luna davanti"),
]


def sheet(rows, name, box=(0, 100, 960, 540), scale=1.0):
    w, h = int((box[2] - box[0]) * scale), int((box[3] - box[1]) * scale)
    page = Image.new("RGB", (2 * w, h * len(rows)))
    pen = ImageDraw.Draw(page)
    for i, (view, title) in enumerate(rows):
        for j, (look, when) in enumerate((("today", "OGGI"), ("meadow_ground", "DOPO"))):
            shot = Image.open(f"{src}/{view}_{look}.png").convert("RGB").crop(box)
            page.paste(shot.resize((w, h), Image.LANCZOS), (j * w, i * h))
            text = f"{when} - {title}"
            pen.rectangle((j * w, i * h, j * w + pen.textlength(text, font) + 16, i * h + 28), fill="#f4ecd8")
            pen.text((j * w + 8, i * h + 2), text, fill="#2a2320", font=font)
    page.save(f"{out}/{name}.jpg", quality=88)


sheet(ROWS, "confronto")
sheet([("knee", "fili da vicino, sole davanti"), ("kneeside", "fili da vicino, sole di lato")], "da_vicino", (0, 290, 480, 540), 2.0)
