"""What is seen from the windows of the interiors: one painted landscape for every land.

The landscapes are cut from the approved concept paintings (assets/art/concept/environments), so what
is behind the glass is the land outside. They become the layers of one texture array, in this order:
plains, stillmere, cedar_deep, eight_vales, narrows, floe, scrivenhold (InteriorRoom.VIEWS).

Usage: python tools/art/interior_views.py assets/art/3d/environments/hollow_plains/interiors
"""

import sys
from pathlib import Path

from PIL import Image, ImageFilter

CONCEPTS = Path(__file__).resolve().parents[2] / "assets/art/concept/environments"
SIZE = (1024, 512)
# land: (painting, cut as left, top, right, bottom in parts of its size)
CUTS = (
    ("hollow-plains", (0.00, 0.06, 1.00, 0.80)),
    ("03-stillmere-ontani", (0.01, 0.02, 0.635, 0.66)),
    ("cedar-deep", (0.02, 0.08, 0.98, 0.96)),
    ("eight-vales", (0.00, 0.00, 1.00, 0.88)),
    ("narrows-estensione-2-veduta", (0.00, 0.02, 1.00, 0.90)),
    ("10-floe-costa", (0.01, 0.02, 0.645, 0.70)),
    ("scrivenhold-tetti-concept", (0.02, 0.05, 0.98, 0.76)),
)


def main() -> None:
    out = Path(sys.argv[1]) / "interior_views.png"
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * len(CUTS)))
    for layer, (name, cut) in enumerate(CUTS):
        painting = Image.open(CONCEPTS / f"{name}.jpg").convert("RGB")
        width, height = painting.size
        box = tuple(round(part * side) for part, side in zip(cut, (width, height, width, height)))
        view = painting.crop(box).resize(SIZE, Image.LANCZOS)
        # Old glass: fine ink lines would shimmer behind it.
        sheet.paste(view.filter(ImageFilter.GaussianBlur(0.8)), (0, layer * SIZE[1]))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
