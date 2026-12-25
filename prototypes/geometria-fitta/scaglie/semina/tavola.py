# PROTOTYPE - NOT FOR PRODUCTION
"""The sheet of the prototype. tavola.py folder out.jpg   (folder: pictures of task=look, motion and steps, host=tarantasio)
The game today on the left, grown scales on the right, same camera; below, six moments of the walk."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

folder, out = sys.argv[1:3]
WIDE, HIGH, BAR, SMALL, MOST = 800, 450, 24, (532, 299), 690_000
ELBOW = "tarantasio_moto_Walk_front_lower.L_%s.png"
PAIRS = [("tarantasio_%s_vicino.png", "Da vicino, 1,6 m"), ("tarantasio_%s_fianco.png", "Fianco, 4 m"), ("tarantasio_%s_dorso.png", "Dorso"),
         (ELBOW, "Gomito a metà passo"), ("tarantasio_%s_ombra.png", "Fianco in ombra, sole dietro")]
sheet = Image.new("RGB", (2 * WIDE, len(PAIRS) * (HIGH + BAR) + BAR + 2 * SMALL[1]), "white")
pen = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
take = lambda name, size: Image.open(f"{folder}/{name}").convert("RGB").resize(size, Image.LANCZOS)
y = 0
for name, title in PAIRS:
    for k, (how, when) in enumerate((("senza", "gioco oggi"), ("con", "scaglie cresciute"))):
        pen.text((k * WIDE + 6, y + 3), f"{title}: {when}", "black", font=font)
        sheet.paste(take(name % how, (WIDE, HIGH)), (k * WIDE, y + BAR))
    y += HIGH + BAR
pen.text((6, y + 3), "Sei momenti della camminata", "black", font=font)
for i in range(6):
    sheet.paste(take(f"tarantasio_passo_{i}.png", SMALL), (i % 3 * (SMALL[0] + 2), y + BAR + i // 3 * SMALL[1]))
for quality in range(88, 30, -3):
    sheet.save(out, quality=quality)
    if os.path.getsize(out) < MOST:
        print(quality, os.path.getsize(out), sheet.size)
        break
