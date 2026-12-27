"""Ground layers of Stillmere: ground_from_plate.py, plus the grounds its swatches cannot give.

The cracked mud of the plate is a net of big closed plates around a puddle, and sewing cuts them; the beaten earth
of the causeway is painted only in perspective. For these two a ready ground of the same kind is brought along and
takes its colours from the painting: {"from": name or path of a pair, "like": [box in plate pixels], "contrast": n}.

Usage: python3 tools/art/ground_plates/stillmere.py <plate.jpg> <out dir> [name ...]
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ground_from_plate as sewing  # noqa: E402

GROUND = HERE.parents[2] / "assets/art/environments/ground"


# Five layers of this side weigh a little less than the three of 2048 they replace; one size for all.
SIDE = 1536


def ready_pair(name):
    """A ground of the library or of another land ("land/layer"), at sewing.SIZE."""
    if "/" not in name:
        return tuple(sewing.bring_along(name, (1, 1, 1)))
    pair = []
    for kind in ("albedo_height", "normal_rough"):
        with Image.open(GROUND / f"{name}_{kind}.webp") as picture:
            pair.append(np.asarray(picture.convert("RGBA")))
    return tuple(pair)


def recolour(albedo, swatch, contrast):
    """Gives `albedo` the mean colour of the swatch, its own drawing and a part of its own hues."""
    rgb = albedo[..., :3].astype(np.float32)
    light = rgb @ sewing.LUMA
    goal = np.median(swatch.reshape(-1, 3), 0)
    spread = (swatch @ sewing.LUMA).std() / light.std() * contrast
    tone = 1 + (light - light.mean()) * spread / (goal @ sewing.LUMA)
    hue = rgb / np.maximum(light, 1)[..., None]
    hue = 1 + (hue / hue.mean((0, 1)) - 1) * 0.45
    painted = goal * np.clip(tone, 0.12, 2.0)[..., None] * hue
    return np.dstack([painted.clip(0, 255).round().astype(np.uint8), albedo[..., 3]])


def make(plate, name, recipe, out):
    albedo, normal = ready_pair(recipe["from"])
    if "like" in recipe:
        swatch = np.asarray(plate.crop(recipe["like"]), np.float32)
        albedo = recolour(albedo, swatch * np.float32(recipe.get("tint", [1, 1, 1])), float(recipe.get("contrast", 1.0)))
    if "rough" in recipe:
        normal = normal.copy()
        normal[..., 3] = round(255 * recipe["rough"])
    Image.fromarray(albedo).save(out / f"{name}_albedo_height.webp", quality=94, exact=True)
    Image.fromarray(normal).save(out / f"{name}_normal_rough.webp", quality=96, exact=True)


def main():
    recipes = json.loads((HERE / "stillmere.json").read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with Image.open(sys.argv[1]) as picture:
        plate = picture.convert("RGB")
    for name in sys.argv[3:] or recipes:
        if "from" in recipes[name]:
            make(plate, name, recipes[name], out)
        else:
            sewing.make(sys.argv[1], name, recipes[name], out)
        for path in out.glob(f"{name}_*.webp"):
            with Image.open(path) as picture:
                whole = picture.convert("RGBA")
            # Channel by channel: the alpha is height or roughness, not a veil over the colours.
            small = Image.merge("RGBA", [band.resize((SIDE, SIDE), Image.LANCZOS) for band in whole.split()])
            small.save(path, quality=95, exact=True)
    metres = {name: recipe["tile_m"] for name, recipe in recipes.items()}
    (out / "ground.json").write_text(json.dumps(metres, indent=2) + "\n")


if __name__ == "__main__":
    main()
