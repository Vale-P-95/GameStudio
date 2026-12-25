# PROTOTYPE - NOT FOR PRODUCTION
"""Numbers from the pictures that measure.tscn leaves in /tmp/vt/out. Usage: python3 compare.py (also writes confronto.jpg)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = "/tmp/vt/out/"
PAIRS = [
    ("full_grad", "full"),
    ("full_probes", "full"),
    ("one", "full"),
    ("one_probes", "full_probes"),
    ("two_probes", "full_probes"),
    ("full4k_probes", "full_probes"),
]
VIEWS = ["general", "ground_grazing", "wall_grazing", "wall_near", "ball"]


def read(name):
    return np.asarray(Image.open(OUT + name + ".png").convert("RGB")).astype(int)


def psnr(difference):
    mean = (difference**2).mean() if difference.size else 0
    return 99.0 if mean == 0 else 10 * np.log10(65025 / mean)


def sheet(view, crop=(0, 100, 239, 370)):
    """confronto.jpg: plain 4K, virtual 16K, the same crop of both, virtual minus whole 16K."""
    plain, virtual, whole = (read(f"{view}_{tag}_probes") for tag in ["full4k", "one", "full"])
    seams = (read(f"{view}_one_edges") > 200).all(2)
    difference = np.clip(abs(virtual - whole) * 16, 0, 255)
    difference[seams] = np.maximum(difference[seams], [0, 40, 90])
    half = [Image.fromarray(p.astype("uint8")).crop(crop).resize((478, 540), Image.Resampling.NEAREST) for p in (plain, virtual)]
    pair = Image.new("RGB", (960, 540), "white")
    pair.paste(half[0], (0, 0))
    pair.paste(half[1], (482, 0))
    panels = [
        ("4K normale (42,7 MiB la coppia di mappe)", plain),
        ("16K virtuale (memoria fissa di 50,6 MiB per tutta la scena)", virtual),
        ("Ritaglio: 4K a sinistra, 16K virtuale a destra", pair),
        ("Errore: virtuale meno 16K intera, x16. In blu i bordi delle pagine", difference),
    ]
    board = Image.new("RGB", (1920, 1080 + 72), "white")
    font = ImageFont.load_default(20)
    for index, (title, picture) in enumerate(panels):
        x, y = index % 2 * 960, index // 2 * 576
        if not isinstance(picture, Image.Image):
            picture = Image.fromarray(picture.astype("uint8"))
        ImageDraw.Draw(board).text((x + 8, y + 5), title, fill="black", font=font)
        board.paste(picture, (x, y + 36))
    board.save("confronto.jpg", quality=88)


if __name__ == "__main__":
    for tag, base in PAIRS:
        print(f"{tag} against {base}")
        for view in VIEWS:
            difference = read(f"{view}_{tag}") - read(f"{view}_{base}")
            line = f"  {view:15s} PSNR {psnr(difference):.1f}  worst {abs(difference).max()}"
            line += f"  over 8: {(abs(difference).max(2) > 8).mean() * 100:.2f}%"
            if not tag.startswith("full"):
                edge = (read(f"{view}_one_edges") > 200).all(2)
                missing = read(f"{view}_one_missing")
                soft = ((missing[..., 0] == missing[..., 2]) & (missing[..., 0] > 20)).sum()
                line += f"  at edges {psnr(difference[edge]):.1f} ({edge.sum()} px, worst {abs(difference[edge]).max()})"
                line += f"  inside {psnr(difference[~edge]):.1f}  soft {soft} px"
            print(line)
    sheet("wall_grazing")
