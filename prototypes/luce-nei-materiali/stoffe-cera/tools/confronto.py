# PROTOTYPE - NOT FOR PRODUCTION
"""Side by side sheet of the shots: today on the left, the new light on the right.
    python3 -I tools/confronto.py <folder of the pngs> <out.jpg> [cols] [ids...]
"""
import glob, os, sys
from PIL import Image, ImageDraw

folder, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
ids = sys.argv[4:]
names = sorted(p[:-10] for p in glob.glob(f"{folder}/*_prima.png"))
names = [n for n in names if not ids or os.path.basename(n)[:2] in ids]
wide = 1920 // (cols * 2)
tall = wide * 9 // 16
rows = -(-len(names) // cols)
sheet = Image.new("RGB", (wide * cols * 2, (tall + 18) * rows), "#1c1a22")
draw = ImageDraw.Draw(sheet)
for i, name in enumerate(names):
    x, y = (i % cols) * wide * 2, (i // cols) * (tall + 18)
    for k, look in enumerate(("prima", "dopo")):
        path = f"{name}_{look}.png"
        if os.path.exists(path):
            sheet.paste(Image.open(path).convert("RGB").resize((wide, tall), Image.LANCZOS), (x + k * wide, y + 18))
        draw.text((x + k * wide + 6, y + 3), f"{os.path.basename(name)} - {'OGGI' if k == 0 else 'NUOVO'}", fill="#efe6d2")
sheet.save(out, quality=88)
