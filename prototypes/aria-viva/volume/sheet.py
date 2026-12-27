# PROTOTYPE - NOT FOR PRODUCTION
"""Puts pictures side by side: python3 sheet.py out.png columns a.png b.png ..."""

import sys

from PIL import Image, ImageDraw


def main() -> None:
    out, columns, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    pictures = [Image.open(n).convert("RGB") for n in names]
    w, h = pictures[0].size
    rows = (len(pictures) + columns - 1) // columns
    sheet = Image.new("RGB", (w * columns, h * rows))
    for i, (picture, name) in enumerate(zip(pictures, names)):
        ImageDraw.Draw(picture).text((6, 4), name.split("/")[-1][:-4], fill=(255, 0, 255))
        sheet.paste(picture, (w * (i % columns), h * (i // columns)))
    sheet.save(out)


if __name__ == "__main__":
    main()
