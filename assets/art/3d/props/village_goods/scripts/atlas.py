"""Atlas of the goods of the villagers: colour 4096, normal 2048 (OpenGL, green up).

python3 atlas.py REPO OUTPUT_FOLDER
Every cell is a crop of a painted surface already in the repo; only fish, pages, book cover and
bread are painted here. Cells named in TINTED are near white: the vertex colour gives the hue.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = 4096
# name: (x, y, side) in pixels of the colour map. goods.py reads this table.
CELLS = {
    "wood": (0, 0, 1024), "board": (1024, 0, 1024), "grey": (2048, 0, 1024),
    "bark": (3072, 0, 1024), "wicker": (0, 1024, 1024), "rope": (1024, 1024, 1024),
    "linen": (2048, 1024, 1024), "sack": (3072, 1024, 1024), "hide": (0, 2048, 1024),
    "fur": (1024, 2048, 1024), "stone": (2048, 2048, 1024), "clay": (3072, 2048, 1024),
    "ring_a": (0, 3072, 512), "ring_b": (512, 3072, 512), "fish": (1024, 3072, 512),
    "pages": (1536, 3072, 512), "coals": (2048, 3072, 512), "cheese": (2560, 3072, 512),
    "bread": (3072, 3072, 512), "ice": (3584, 3072, 512), "water": (0, 3584, 512),
    "straw": (512, 3584, 512), "iron": (1024, 3584, 512), "metal": (1536, 3584, 512),
    "plain": (2048, 3584, 512), "leather": (2560, 3584, 512), "cover": (3072, 3584, 512),
    "weave": (3584, 3584, 512),
}
# cell: (surface, crop as shares of the tile x, y, side, quarter turns)
SURFACES = {
    "wood": ("hp_wood_light", (0.0, 0.0, 0.62), 0), "board": ("hp_timber", (0.0, 0.0, 0.5), 0),
    "grey": ("wood_salt_argento", (0.0, 0.0, 0.5), 0), "bark": ("bark_alder", (0, 0, 0.45), 1),
    "wicker": ("hp_wicker", (0.0, 0.0, 0.42), 0), "rope": ("rope", (0.0, 0.0, 0.5), 0),
    "linen": ("hp_linen", (0.1, 0.1, 0.6), 0), "sack": ("rush_weave_secco", (0, 0, 1.0), 0),
    "hide": ("hide", (0.05, 0.32, 0.26), 0), "fur": ("fur", (0.0, 0.0, 0.8), 0),
    "clay": ("hp_terracotta", (0, 0, 0.6), 0),
    "coals": ("charcoal_brace", (0.1, 0.1, 0.5), 0), "cheese": ("gilded", (0.55, 0.3, 0.42), 0),
    "ice": ("ice_glacier", (0.1, 0.1, 0.45), 0), "water": ("ice_glacier", (0.3, 0.4, 0.5), 0),
    "straw": ("hp_thatch", (0.05, 0.05, 0.4), 0), "iron": ("iron_worn_nero", (0, 0, 0.5), 0),
    "metal": ("gilded", (0.0, 0.55, 0.42), 0), "plain": ("hp_plaster_bianco", (0, 0, 0.6), 0),
    "leather": ("leather", (0.1, 0.1, 0.4), 0), "weave": ("hp_rug", (0.0, 0.0, 0.42), 0),
}
# Near white, coloured by the vertices: cell: (mean, contrast)
TINTED = {"linen": (0.90, 1.3), "sack": (0.84, 1.25), "plain": (0.92, 1.2), "metal": (0.80, 1.0),
          "leather": (0.80, 1.1), "fur": (0.72, 1.0), "grey": (0.80, 1.2)}
# Closer to the browns of the village kit.
CALMER = {"wood": 0.62, "clay": 0.80, "wicker": 0.70, "cheese": 0.85}
WARM = np.array([1.0, 0.985, 0.95], np.float32)


def _noise(seed: int, side: int, coarse: float, stretch=(1.0, 1.0)) -> np.ndarray:
    """Soft repeating noise, deviation 1, grains about `coarse` pixels long."""
    rng = np.random.default_rng(seed)
    f = np.hypot(np.fft.fftfreq(side)[:, None] * stretch[0], np.fft.rfftfreq(side)[None] * stretch[1])
    wave = np.fft.rfft2(rng.standard_normal((side, side))) * np.exp(-((f * coarse) ** 2))
    made = np.fft.irfft2(wave, (side, side))
    return (made / made.std()).astype(np.float32)


def _normal(height: np.ndarray) -> np.ndarray:
    gy, gx = np.gradient(height)
    made = np.stack([-gx, gy, np.ones_like(height)], -1)
    return made / np.linalg.norm(made, axis=-1, keepdims=True)


def _find(folder: Path, name: str, kind: str) -> Path | None:
    for ending in ("png", "jpg", "webp"):
        path = folder / f"surface_{name}_{kind}.{ending}"
        if path.exists():
            return path
    return None


def _crop(path: Path, share, side: int, turns: int) -> np.ndarray:
    image = Image.open(path).convert("RGB")
    w = image.width
    box = [int(share[0] * w), int(share[1] * w)]
    box += [box[0] + int(share[2] * w), box[1] + int(share[2] * w)]
    cut = image.crop(box).resize((side, side), Image.LANCZOS)
    return np.rot90(np.asarray(cut).astype(np.float32) / 255, turns)


def surface_cell(folder: Path, name: str, side: int) -> tuple[np.ndarray, np.ndarray]:
    source, share, turns = SURFACES[name]
    colour = _crop(_find(folder, source, "albedo"), share, side, turns).copy()
    path = _find(folder, source, "normal")
    while path is None:  # a colour variant shares the relief of its parent
        source = source.rsplit("_", 1)[0]
        path = _find(folder, source, "normal")
    relief = _crop(path, share, side // 2, turns) * 2 - 1
    if turns == 1:
        relief = np.stack([-relief[..., 1], relief[..., 0], relief[..., 2]], -1)
    if name in TINTED:
        mean, contrast = TINTED[name]
        grey = colour @ np.array([0.3, 0.59, 0.11], np.float32)
        colour = np.clip(mean + (grey - grey.mean()) * contrast, 0.2, 1)[..., None] * WARM
    return colour, relief


def fish_cell(side: int) -> tuple[np.ndarray, np.ndarray]:
    """Two flanks, head on the left, back at the top; the last eighth is the skin of the fins."""
    big = side * 2
    y, x = np.mgrid[0:big, 0:big].astype(np.float32) / big
    colour = np.zeros((big, big, 3), np.float32)
    height = np.zeros((big, big), np.float32)
    tones = (((0.34, 0.42, 0.46), (0.76, 0.82, 0.82), (0.97, 0.95, 0.90)),
             ((0.36, 0.31, 0.20), (0.72, 0.62, 0.42), (0.97, 0.89, 0.72)))
    stains = _noise(5, big, 40)
    for k, (back, flank, belly) in enumerate(tones):
        here = (y >= k * 0.4375) & (y < (k + 1) * 0.4375)
        v = (y - k * 0.4375) / 0.4375
        low = np.clip((v - 0.22 + 0.03 * stains) / 0.22, 0, 1)[..., None]
        deep = np.clip((v - 0.55 + 0.03 * stains) / 0.25, 0, 1)[..., None]
        paint = (np.array(back) * (1 - low) + np.array(flank) * low) * (1 - deep)
        paint = paint + np.array(belly) * deep
        row = v * 15
        shift = (np.floor(row) % 2) * 0.5
        a, b = (x * 40 + shift) % 1 - 0.5, row % 1
        scale = np.clip((np.hypot(a * 1.1, b) - 0.62) * 5, 0, 1) * (x > 0.27) * (x < 0.93)
        paint = paint * (1 - 0.26 * scale * (1 - 0.6 * deep[..., 0]))[..., None]
        line = np.exp(-(((v - 0.42 - 0.05 * np.sin(x * 4)) / 0.012) ** 2)) * (x > 0.27)
        gill = np.exp(-(((np.hypot((x - 0.13) * 1.05, (v - 0.55) * 0.62) - 0.145) / 0.007) ** 2))
        gill = gill * (x > 0.15) * (v > 0.2)
        mouth = np.exp(-(((v - 0.60 - 0.5 * x) / 0.018) ** 2)) * (x < 0.075)
        paint = paint * (1 - 0.35 * line - 0.55 * gill - 0.7 * mouth)[..., None]
        blush = np.exp(-(((x - 0.235) / 0.03) ** 2) - ((v - 0.62) / 0.12) ** 2)[..., None]
        paint = paint * (1 - 0.35 * blush) + 0.35 * blush * np.array([0.80, 0.38, 0.30])
        eye = np.hypot((x - 0.085) / 0.4375, v - 0.40)
        ring = np.clip((0.085 - eye) * 90, 0, 1)[..., None]
        pupil = np.clip((0.052 - eye) * 90, 0, 1)[..., None]
        paint = paint * (1 - ring) + ring * np.array([0.93, 0.80, 0.42])
        paint = paint * (1 - pupil) + pupil * np.array([0.07, 0.06, 0.06])
        glint = np.clip((0.016 - np.hypot((x - 0.079) / 0.4375, v - 0.375)) * 120, 0, 1)[..., None]
        paint = paint * (1 - glint) + glint
        colour = np.where(here[..., None], paint, colour)
        height = np.where(here, -1.6 * scale - 3 * gill + 2 * ring[..., 0], height)
    rays = 0.5 + 0.5 * np.sin(y * 260 + 1.5 * _noise(9, big, 60))
    fins = np.array([0.66, 0.60, 0.50]) * (0.72 + 0.4 * rays)[..., None]
    colour = np.where((y >= 0.875)[..., None], fins, colour)
    colour *= (1 + 0.03 * _noise(6, big, 6))[..., None]
    small = np.asarray(Image.fromarray((np.clip(colour, 0, 1) * 255).astype(np.uint8))
                       .resize((side, side), Image.LANCZOS)).astype(np.float32) / 255
    h = height.reshape(side // 2, 4, side // 2, 4).mean((1, 3))
    return small, _normal(h * 0.35)


def pages_cell(side: int) -> tuple[np.ndarray, np.ndarray]:
    """Edges of sheets, one over the other."""
    rng = np.random.default_rng(3)
    rows = np.repeat(rng.uniform(0.78, 1.0, side // 6 + 1), 6)[:side]
    rows = rows * (1 - 0.22 * (np.arange(side) % 6 == 0))
    lines = rows[:, None] + 0.035 * _noise(4, side, 24, (0.1, 1.0)) + 0.03 * _noise(7, side, 70)
    colour = np.clip(lines, 0, 1)[..., None] * np.array([0.97, 0.90, 0.75], np.float32)
    return colour, _normal(lines.reshape(side // 2, 2, side // 2, 2).mean((1, 3)) * 1.6)


def bread_cell(side: int) -> tuple[np.ndarray, np.ndarray]:
    """Crust: golden, browner along u=0 and u=1 (the underside), floured, with three cuts."""
    y, x = np.mgrid[0:side, 0:side].astype(np.float32) / side
    soft, grain = _noise(11, side, 60), _noise(12, side, 7)
    baked = np.clip(np.abs(y - 0.5) * 1.7 + 0.10 * soft, 0, 1)[..., None]
    colour = np.array([0.86, 0.56, 0.24]) * (1 - baked) + np.array([0.55, 0.28, 0.11]) * baked
    flour = np.clip(0.9 * soft + 0.5 * grain - 0.7, 0, 1) * (np.abs(y - 0.5) < 0.3)
    height = 0.5 * grain + 1.2 * soft
    for k in range(3):
        slant = np.abs((x - 0.28 - k * 0.22) - (y - 0.5) * 0.5)
        cut = np.clip(1 - slant / 0.035, 0, 1) * np.clip((0.23 - np.abs(y - 0.5)) * 12, 0, 1)
        rim = np.exp(-(((slant - 0.042) / 0.010) ** 2)) * (np.abs(y - 0.5) < 0.23)
        colour = colour * (1 - 0.9 * cut[..., None]) + 0.9 * cut[..., None] * np.array([0.97, 0.80, 0.52])
        colour = colour * (1 - 0.35 * rim[..., None])
        flour, height = flour * (1 - cut), height - 9 * cut + 4 * rim
    colour = colour * (1 - 0.55 * flour[..., None]) + 0.55 * flour[..., None] * np.array([1, 0.95, 0.85])
    colour *= (1 + 0.05 * grain)[..., None]
    return np.clip(colour, 0, 1), _normal(height.reshape(side // 2, 2, side // 2, 2).mean((1, 3)) * 0.22)


def cover_cell(leather: np.ndarray, relief: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Binding: the leather with a tooled frame and a lozenge, no letters."""
    side = leather.shape[0]
    mask = Image.new("L", (side * 2, side * 2))
    pen = ImageDraw.Draw(mask)
    s = side * 2
    for inset, width in ((0.07, 10), (0.105, 4)):
        pen.rectangle([inset * s, inset * s, (1 - inset) * s, (1 - inset) * s], outline=255, width=width)
    for reach, width in ((0.20, 9), (0.14, 4)):
        c = s / 2
        pen.polygon([(c, c - reach * s), (c + reach * s, c), (c, c + reach * s), (c - reach * s, c)],
                    outline=255, width=width)
    pen.ellipse([0.46 * s, 0.46 * s, 0.54 * s, 0.54 * s], fill=255)
    line = np.asarray(mask.resize((side, side), Image.LANCZOS)).astype(np.float32) / 255
    soft = np.asarray(mask.filter(ImageFilter.GaussianBlur(5)).resize((side // 2, side // 2)))
    gold = np.array([1.0, 0.84, 0.45])
    worn = np.clip(0.9 + 0.25 * _noise(21, side, 30), 0.35, 1)
    colour = leather * (1 - (line * worn)[..., None]) + (line * worn)[..., None] * gold
    pressed = relief + _normal(-soft.astype(np.float32) / 255 * 2.2) * [1, 1, 0]
    return colour, pressed / np.linalg.norm(pressed, axis=-1, keepdims=True)


def build(repo: Path, out: Path) -> None:
    folder = repo / "assets/art/environments/materials/surfaces"
    kit = repo / "assets/art/3d/environments/hollow_plains/hp_village_kit"
    kit_colour = Image.open(kit / "hp_village_kit_albedo.png").convert("RGB")
    kit_relief = Image.open(kit / "hp_village_kit_relief.png").convert("RGB")
    colour = np.zeros((SIZE, SIZE, 3), np.float32)
    relief = np.zeros((SIZE // 2, SIZE // 2, 3), np.float32)
    done = {}
    for name, (x, y, side) in CELLS.items():
        if name.startswith("ring"):  # log ends of the village kit
            left = 2048 + 512 * (name == "ring_b")
            paint = np.asarray(kit_colour.crop((left, 3072, left + 512, 3584))) / 255.0
            bumps = kit_relief.crop((left // 2, 1536, left // 2 + 256, 1792))
            made = paint, np.asarray(bumps) / 127.5 - 1
        elif name == "stone":  # a dressed stone of the village kit, twice the size
            paint = kit_colour.crop((1024, 1536, 1536, 2048)).resize((side, side), Image.LANCZOS)
            bumps = kit_relief.crop((512, 768, 768, 1024)).resize((side // 2,) * 2, Image.BICUBIC)
            made = np.asarray(paint) / 255.0, np.asarray(bumps) / 127.5 - 1
        elif name == "fish":
            made = fish_cell(side)
        elif name == "pages":
            made = pages_cell(side)
        elif name == "bread":
            made = bread_cell(side)
        elif name == "cover":
            made = cover_cell(*done["leather"])
        else:
            made = surface_cell(folder, name, side)
        if name == "ice":  # an ice block from a pond: paler and cloudier than the glacier
            made = np.clip(made[0] * 0.42 + np.array([0.52, 0.56, 0.57]), 0, 1), made[1]
        if name == "water":  # still water in a tub: darker, quieter
            made = made[0] * [0.55, 0.62, 0.62] * 0.8 + [0.10, 0.14, 0.14], made[1] * [0.4, 0.4, 1]
        if name == "cheese":
            made = made[0] * 0.8 + np.array([0.2, 0.15, 0.06]), made[1]
        if name in CALMER:
            grey = (made[0] @ np.array([0.3, 0.59, 0.11]))[..., None]
            made = grey + (made[0] - grey) * CALMER[name], made[1]
        done[name] = made
        colour[y:y + side, x:x + side] = made[0]
        relief[y // 2:(y + side) // 2, x // 2:(x + side) // 2] = made[1]
    relief /= np.maximum(np.linalg.norm(relief, axis=-1, keepdims=True), 1e-4)
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(colour, 0, 1) * 255 + 0.5).astype(np.uint8)).save(
        out / "village_goods_color.png")
    Image.fromarray(np.clip(relief * 127.5 + 128, 0, 255).astype(np.uint8)).save(
        out / "village_goods_normal.png")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
