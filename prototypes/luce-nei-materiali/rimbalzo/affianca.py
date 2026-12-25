# PROTOTYPE - NOT FOR PRODUCTION
"""Puts the pictures of demo.gd side by side. python3 affianca.py folder out.jpg light place..."""
import sys
from PIL import Image, ImageDraw, ImageFont
folder, out, pairs = sys.argv[1], sys.argv[2], sys.argv[3:]
NAMES = {"terra_rossa": "terra rossa", "erba": "erba", "muro_ocra": "muro ocra", "sotto_albero": "sotto l'albero", "porta": "porta",
         "side": "luce di lato", "low": "controluce", "noon": "mezzogiorno", "night": "notte"}
wide = 1920 // len(pairs)
high = round(wide * 1.32)
sheet = Image.new("RGB", (wide * len(pairs), high * 2))
font = ImageFont.load_default(22)
for i, pair in enumerate(pairs):
    light, place = pair.split("/")
    for row, when in enumerate(["prima", "dopo"]):
        picture = Image.open(f"{folder}/{light}_{place}_{when}.png").convert("RGB")
        cut = round(picture.height * wide / high)
        left = (picture.width - cut) // 2
        tile = picture.crop((left, 0, left + cut, picture.height)).resize((wide, high), Image.LANCZOS)
        ImageDraw.Draw(tile).text((8, 6), f"{when.upper()}  {NAMES[place]}, {NAMES[light]}", fill="white", stroke_width=2, stroke_fill="black", font=font)
        sheet.paste(tile, (i * wide, row * high))
sheet.save(out, quality=90)
