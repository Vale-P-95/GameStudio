#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""One sheet per view: rows low and high sun, columns bare, haze, haze with clouds."""
import pathlib
import sys

from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).resolve().parent.parent / "out" / "nubi"
for view in sys.argv[1:] or ["creste", "valle"]:
    sheet = Image.new("RGB", (1920, 720))
    for row, hour in enumerate(["basso", "alto"]):
        for col, variant in enumerate(["nuda", "sereno", "nubi"]):
            sheet.paste(Image.open(OUT / f"{view}_{hour}_{variant}.png"), (col * 640, row * 360))
            ImageDraw.Draw(sheet).text((col * 640 + 6, row * 360 + 4), f"{hour} {variant}", fill="white")
    sheet.save(OUT / f"foglio_{view}.png")
