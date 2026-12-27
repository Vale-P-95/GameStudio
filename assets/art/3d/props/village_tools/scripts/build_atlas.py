"""Paints the shared atlas of the village tools from the painted surfaces of the repository.

    python3 build_atlas.py

Writes village_tools_color.png (4096), village_tools_normal.png (2048, +Y) and
village_tools_orm.png (1024: occlusion, roughness, metallic) with their .import files.
"""

import hashlib
from pathlib import Path

import cv2
import numpy as np
from lanes import END_DISCS, LANES, SIZE

OUT = Path(__file__).resolve().parents[1]
REPO = OUT.parents[4]
SURFACES = REPO / "assets/art/environments/materials/surfaces"
LUMA = np.array([0.299, 0.587, 0.114], np.float32)

rng = np.random.default_rng(7)
color = np.zeros((SIZE, SIZE, 3), np.float32)
normal = np.zeros((SIZE, SIZE, 3), np.float32)


def load(name, kind="albedo", ext="png"):
    image = cv2.imread(str(SURFACES / f"surface_{name}_{kind}.{ext}"), cv2.IMREAD_COLOR)
    return image[:, :, ::-1].astype(np.float32) / 255


def grade(image, saturation=1.0, gain=(1, 1, 1), contrast=1.0):
    grey = (image @ LUMA)[..., None]
    out = grey + (image - grey) * saturation
    middle = out.mean((0, 1), keepdims=True)
    return np.clip((middle + (out - middle) * contrast) * np.array(gain, np.float32), 0, 1)


def fit(image, height, repeats):
    """Shrinks a crop that is as wide as its tile and repeats it over the whole lane."""
    small = cv2.resize(image, (SIZE // repeats, height), interpolation=cv2.INTER_AREA)
    return np.tile(small, (1, repeats, 1))


def put(lane, image, bumps):
    top, height = LANES[lane]["top"], LANES[lane]["height"]
    color[top : top + height] = image
    normal[top : top + height] = bumps


def relief(height, depth):
    """Normal map (+Y) of a height map that repeats along U."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * depth
    dy = np.gradient(height, axis=0) * depth
    return np.stack([-dx, dy, np.ones_like(height)], -1)


def boards(lane, name, top, bottom, repeats=2, **look):
    """One board between two seams, so that a handle never shows a joint."""
    height = LANES[lane]["height"]
    bumps = fit(load(name, "normal")[top:bottom], height, repeats) * 2 - 1
    put(lane, grade(fit(load(name)[top:bottom], height, repeats), **look), bumps)


def strands(lane, sources, width, count, lean=0.0):
    """Straws or hairs along U, painted one by one from dark to light."""
    top, height = LANES[lane]["top"], LANES[lane]["height"]
    palette = sources.reshape(-1, 3)
    palette = palette[np.argsort(palette @ LUMA)]
    image = np.ones((height, SIZE, 3), np.float32) * palette[len(palette) // 12]
    bump = np.zeros((height, SIZE), np.float32)
    for i in range(count):
        level = i / count
        pick = int(np.clip(rng.normal(0.18 + 0.72 * level, 0.12), 0, 0.999) * len(palette))
        tint = palette[pick]
        x, y = rng.uniform(0, SIZE), rng.uniform(-4, height + 4)
        length = rng.uniform(500, 1500)
        t = np.linspace(0, 1, 14)
        sway = np.cumsum(rng.normal(0, 1.1, 14)) + lean * t * length
        points = np.stack([x + t * length, y + sway], 1)
        thick = max(1, int(round(rng.normal(width, width * 0.25))))
        for shift in (0, -SIZE):
            line = np.round((points + [shift, 0]) * 8).astype(np.int32)[:, None]
            edge = tuple(float(c) for c in tint * 0.52)
            cv2.polylines(image, [line], False, edge, thick + 2, cv2.LINE_AA, 3)
            cv2.polylines(image, [line], False, tuple(map(float, tint)), thick, cv2.LINE_AA, 3)
            shine = np.round((points + [shift, -thick * 0.22]) * 8).astype(np.int32)[:, None]
            light = tuple(float(c) for c in np.clip(tint * 1.18, 0, 1))
            cv2.polylines(image, [shine], False, light, max(1, thick // 3), cv2.LINE_AA, 3)
            cv2.polylines(bump, [line], False, 0.3 * level, thick + 2, cv2.LINE_AA, 3)
            cv2.polylines(bump, [line], False, 0.3 + level * 0.7, thick, cv2.LINE_AA, 3)
    color[top : top + height] = image
    normal[top : top + height] = relief(cv2.GaussianBlur(bump, (0, 0), 1.2), 2.2)


def end_grain():
    """Sixteen discs of sawn wood; each one keeps the rings and loses the bark."""
    height = LANES["end_grain"]["height"]
    source, bumps = load("wood_cut"), load("wood_cut", "normal") * 2 - 1
    # Clean logs (centre x, y, radius without bark) of the first tile.
    logs = [
        (500, 216, 102),
        (278, 280, 98),
        (748, 314, 98),
        (460, 446, 86),
        (222, 560, 118),
        (664, 530, 86),
        (490, 700, 112),
        (636, 850, 128),
    ]
    image = np.zeros((height, SIZE, 3), np.float32)
    relief_ = np.zeros_like(image)
    side = SIZE // END_DISCS
    for i in range(END_DISCS):
        x, y, r = logs[i % len(logs)]
        cut = np.s_[y - r : y + r, x - r : x + r]
        disc = cv2.resize(source[cut], (side, height), interpolation=cv2.INTER_CUBIC)
        disc = grade(disc, 0.62, (0.86, 0.84, 0.80), 0.85)
        if i >= len(logs):
            disc = grade(disc, 0.9, (0.55, 0.47, 0.42))
        image[:, i * side : (i + 1) * side] = disc
        relief_[:, i * side : (i + 1) * side] = cv2.resize(bumps[cut], (side, height))
    put("end_grain", image, relief_)


def metals():
    source = load("iron_worn")
    bumps = load("iron_worn", "normal") * 2 - 1
    height = LANES["iron"]["height"]
    forged = grade(fit(source[: height * 2], height, 4), 0.42, (0.86, 0.80, 0.76), 1.15)
    put("iron", forged, fit(bumps[: height * 2], height, 4))
    height = LANES["steel"]["height"]
    # Whetstone marks run across the blade (V), over the faint hammer marks below.
    marks = rng.normal(0, 1, (height, SIZE)).astype(np.float32)
    marks = cv2.GaussianBlur(np.tile(marks, (1, 3)), (0, 0), sigmaX=1.0, sigmaY=26)
    marks = marks[:, SIZE : 2 * SIZE] / marks.std()
    under = fit(source[900 : 900 + height * 2], height, 4)
    broad = cv2.GaussianBlur(under, (0, 0), 5)
    steel = np.array([0.50, 0.495, 0.475], np.float32) + (broad - broad.mean()) * 0.42
    steel = steel + marks[..., None] * 0.030
    spots = np.clip((under[..., :1] - under[..., 2:]) * 3.0, 0, 1)
    steel = steel * (1 - spots * 0.45) + under * spots * 0.45
    put("steel", np.clip(steel, 0, 1), relief(marks * 0.09, 1.0))
    height = LANES["rust"]["height"]
    rusty = load("iron_worn_ruggine", ext="jpg")
    rusty = cv2.resize(rusty, (2048, 2048)) if rusty.shape[0] != 2048 else rusty
    rusty = fit(rusty[300 : 300 + height * 2], height, 4)
    blue = np.clip((rusty[..., 2:] - rusty[..., :1]) * 6, 0, 1)
    rusty = rusty * (1 - blue) + (rusty @ LUMA)[..., None] * [1.0, 0.92, 0.86] * blue
    put(
        "rust",
        grade(rusty.astype(np.float32), 0.75, (0.88, 0.84, 0.82)),
        fit(bumps[300 : 300 + height * 2], height, 4),
    )


def ropes():
    row, bumps = load("rope")[122:336], load("rope", "normal")[122:336] * 2 - 1
    for lane, look in (
        ("rope", {"saturation": 0.8, "gain": (0.95, 0.90, 0.84)}),
        ("cord", {"saturation": 0.55, "gain": (0.50, 0.44, 0.40), "contrast": 1.1}),
    ):
        image = fit(row, LANES[lane]["height"], 4)
        # The violet shade of the painting becomes a warm brown shade.
        violet = np.clip((image[..., 2:] - image[..., 1:2]) * 6, 0, 1)
        image = image * (1 - violet) + (image @ LUMA)[..., None] * [1.05, 0.80, 0.60] * violet
        put(lane, grade(image.astype(np.float32), **look), fit(bumps, LANES[lane]["height"], 4))


def horn_and_feather():
    height = LANES["horn"]["height"]
    # The bone is painted upright: a quarter turn lays its veins along U.
    bone = np.rot90(load("bone")).copy()[200:600]
    turned = np.rot90(load("bone", "normal") * 2 - 1).copy()[200:600]
    turned = np.stack([-turned[..., 1], turned[..., 0], turned[..., 2]], -1)
    look = {"saturation": 0.95, "gain": (0.80, 0.74, 0.64)}
    put("horn", grade(fit(bone, height, 2), **look), fit(turned, height, 2))

    lane = LANES["feather"]
    height = lane["height"]
    # V runs from the shaft (top) to the edge (bottom); the barbs lean towards the tip (+U).
    base = np.array([0.83, 0.79, 0.71], np.float32)
    y, x = np.mgrid[0:height, 0:SIZE].astype(np.float32)
    noise = rng.normal(0, 1, SIZE).astype(np.float32)
    fine = np.convolve(np.tile(noise, 3), np.ones(3) / 3, "same")[SIZE : 2 * SIZE]
    wide = np.convolve(np.tile(noise, 3), np.hanning(60), "same")[SIZE : 2 * SIZE]
    wide /= wide.std()
    along = (x - 0.95 * y) % SIZE
    fine, wide = (np.interp(along, np.arange(SIZE), v) for v in (fine, wide))
    image = base * (1 + 0.10 * fine + 0.05 * wide)[..., None]
    shade = 1 - 0.28 * np.exp(-y / 14) - 0.10 * (y / height) ** 2
    image = image * shade[..., None] * [1.0, 0.99, 0.97]
    bump = cv2.GaussianBlur(fine.astype(np.float32), (0, 0), 0.8)
    put("feather", np.clip(image, 0, 1), relief(bump, 0.35))


def write_import(name, is_normal):
    """Import settings as the other kits: VRAM compression, mipmaps; BC7 for quality."""
    path = f"res://{(OUT / name).relative_to(REPO).as_posix()}"
    code = hashlib.md5(path.encode()).hexdigest()
    made = f"res://.godot/imported/{name}-{code}.bptc.ctex"
    (OUT / f"{name}.import").write_text(f"""[remap]

importer="texture"
type="CompressedTexture2D"
path.bptc="{made}"
metadata={{
"imported_formats": ["s3tc_bptc"],
"vram_texture": true
}}

[deps]

source_file="{path}"
dest_files=["{made}"]

[params]

compress/mode=2
compress/high_quality=true
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map={1 if is_normal else 2}
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode={0 if is_normal else 1}
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=1
""")


def save(name, image, is_normal=False):
    data = (np.clip(image, 0, 1) * 255 + 0.5).astype(np.uint8)[:, :, ::-1]
    cv2.imwrite(str(OUT / name), data, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    write_import(name, is_normal)


def main():
    boards("ash_a", "hp_wood_light", 214, 612, saturation=0.72, gain=(0.88, 0.86, 0.84))
    boards("ash_b", "hp_wood_light", 822, 1222, saturation=0.62, gain=(0.74, 0.72, 0.70))
    boards("ash_grey", "wood_salt", 704, 1002, saturation=0.62, gain=(0.98, 0.98, 0.96))
    boards("dark_a", "hp_wood_dark", 310, 604, saturation=0.82, gain=(1.05, 1.05, 1.05))
    boards("dark_b", "hp_wood_dark", 1440, 1830, saturation=0.75, gain=(1.35, 1.35, 1.32))
    boards("leather", "leather", 40, 500, saturation=0.62, gain=(0.66, 0.66, 0.66))
    end_grain()
    metals()
    strands("straw", grade(load("hp_thatch")[::37, ::37], 0.70, (0.92, 0.90, 0.88)), 9, 900)
    strands("bristle", grade(load("hp_linen")[::37, ::37], 0.7, (0.80, 0.78, 0.74), 1.7), 5, 1300)
    boards("linen", "hp_linen", 0, 1024, saturation=0.75, gain=(0.95, 0.95, 0.95))
    ropes()
    horn_and_feather()

    flat = normal / np.linalg.norm(normal, axis=2, keepdims=True).clip(1e-6)
    half = cv2.resize(flat, (SIZE // 2, SIZE // 2), interpolation=cv2.INTER_AREA)
    half /= np.linalg.norm(half, axis=2, keepdims=True)
    save("village_tools_color.png", color)
    save("village_tools_normal.png", half * 0.5 + 0.5, True)

    packed = np.zeros_like(color)
    grey = color @ LUMA
    for lane in LANES.values():
        rows = np.s_[lane["top"] : lane["top"] + lane["height"]]
        light = grey[rows] - grey[rows].mean()
        # Hollows, painted darker, are rougher and a little occluded.
        packed[rows][..., 0] = np.clip(1 + light * 1.2, 0.6, 1)
        packed[rows][..., 1] = np.clip(lane["rough"] - light * 0.5, 0.25, 1)
        packed[rows][..., 2] = lane["metal"]
    save("village_tools_orm.png", cv2.resize(packed, (1024, 1024), interpolation=cv2.INTER_AREA))


main()
