# PROTOTYPE - NOT FOR PRODUCTION
"""python3 tests/confronto.py <folder of the shots> : puts before and after side by side."""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = {
    "confronto": [("wren", "side", 130), ("wren", "nose", 130), ("wren", "noon", 130), ("camazotz", "ears", 130), ("camazotz", "wing", 130), ("wren", "shade", 130)],
    "confronto_altri": [("wren", "brim", 130), ("wren", "night", 130), ("camazotz", "side", 130), ("camazotz", "noon", 130), ("camazotz", "shade", 130), ("forms", "behind", 130)],
}
for name, rows in SHEETS.items():
    sheet = Image.new("RGB", (1920, 370 * 6 // 2))
    for k, (subject, shot, left) in enumerate(rows):
        for side, look in enumerate(("before", "after")):
            path = os.path.join(sys.argv[1], f"{subject}_{shot}_{look}.png")
            image = Image.open(path).convert("RGB").crop((left, 0, left + 700, 540)).resize((480, 370), Image.LANCZOS)
            ImageDraw.Draw(image).text((6, 4), f"{subject} {shot} - {'OGGI' if side == 0 else 'NUOVO'}", fill="white")
            sheet.paste(image, ((k % 2) * 960 + side * 480, (k // 2) * 370))
    sheet.save(os.path.join(HERE, f"../shots/{name}.jpg"), quality=90)
