# PROTOTYPE - NOT FOR PRODUCTION
"""Enlarged cut-outs in motion, before | now | judge, in out/aria/moto_foglio.jpg. The folders are those
of moto.gd: `<...>_prima_s0` was taken with the version before, `<...>_dopo_s0` with this one."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "out" / "aria"
WIDE = 640
# (way, frame, box x y w h, words)
ROWS = [
    ("_x4", 15, (320, 0, 320, 180), "ritaglio di QHD, corsa: x2"),
    ("_x4", 15, (240, 40, 160, 90), "ritaglio di QHD, corsa: x4"),
    ("", 18, (480, 60, 160, 90), "640x360, camminata: x4"),
    ("_gira", 12, (360, 60, 160, 90), "640x360, camera che gira: x4"),
    ("_taglio", 8, (400, 150, 160, 90), "640x360, primo fotogramma dopo un taglio: x4"),
    ("_fermo", 21, (480, 60, 160, 90), "640x360, camera ferma e nebbia che scorre: x4"),
]
font = ImageFont.truetype("DejaVuSans.ttf", 15)
sheet = Image.new("RGB", (WIDE * 3, 360 * len(ROWS)))
draw = ImageDraw.Draw(sheet)
for y, (way, frame, (left, top, wide, tall), words) in enumerate(ROWS):
    names = (f"q0{way}_prima_s0", f"q0{way}_dopo_s0", f"vero{way}")
    for x, (name, who) in enumerate(zip(names, ("prima", "adesso", "giudice"))):
        picture = Image.open(OUT / f"moto_muro_{name}" / f"{frame:03}.png").convert("RGB")
        piece = picture.crop((left, top, left + wide, top + tall)).resize((WIDE, 360), Image.NEAREST)
        at = (x * WIDE, y * 360)
        sheet.paste(piece, at)
        draw.text((at[0] + 8, at[1] + 6), f"{who} - {words}", fill="white", font=font, stroke_width=2, stroke_fill="black")
sheet.save(OUT / "moto_foglio.jpg", quality=92)
