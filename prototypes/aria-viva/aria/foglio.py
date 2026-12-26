# PROTOTYPE - NOT FOR PRODUCTION
"""Sheet of the results: every view without air, with it, light quality; then puffs, 4 moments of
the walk and the MSAA picture. Run from anywhere: python3 aria/foglio.py"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "out" / "aria"
SIZE = (640, 360)
rows = [
    [(f"{v}_{t}.png", f"{v}: {name}") for t, name in (("senza", "senza"), ("q0", "aria piena"), ("q2", "aria leggera"))]
    for v in ("muro", "valle", "creste", "bosco", "casa")
]
rows.append(
    [("muro_sbuffi.png", "muro: con vapore, fumo e polvere"), ("bosco_msaa4.png", "bosco: MSAA 4x"), ("muro_vero.png", "muro: giudice, 512 passi")]
)
rows.append([(f"moto_muro_q0/{i:03}.png", f"in moto, fotogramma {i + 1} di 24") for i in (0, 11, 23)])
font = ImageFont.truetype("DejaVuSans.ttf", 15)
sheet = Image.new("RGB", (SIZE[0] * 3, SIZE[1] * len(rows)))
draw = ImageDraw.Draw(sheet)
for y, row in enumerate(rows):
    for x, (name, words) in enumerate(row):
        at = (x * SIZE[0], y * SIZE[1])
        sheet.paste(Image.open(OUT / name).convert("RGB"), at)
        draw.text((at[0] + 8, at[1] + 6), words, fill="white", font=font, stroke_width=2, stroke_fill="black")
sheet.save(OUT / "foglio.jpg", quality=90)
