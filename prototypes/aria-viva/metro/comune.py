"""PROTOTYPE - NOT FOR PRODUCTION
Shared by the judges: reading pictures and raw data, light and colour, labelled drawings."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LUMA = np.array([0.2126, 0.7152, 0.0722])
_TO_XYZ = np.array(
    [[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]]
)


def read_picture(path):
    """sRGB picture as floats 0..1, (height, width, 3)."""
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.float64) / 255.0


def to_linear(srgb):
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def to_srgb(linear):
    linear = np.clip(linear, 0.0, 1.0)
    return np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)


def lightness(luminance):
    """CIE L*, 0..100, from linear luminance."""
    y = np.clip(luminance, 0.0, None)
    return np.where(y > 216 / 24389, 116 * np.cbrt(y) - 16, y * 24389 / 27)


def lab(linear):
    """CIE Lab (D65) from linear RGB."""
    xyz = linear @ _TO_XYZ.T / _TO_XYZ.sum(axis=1)
    f = np.where(xyz > 216 / 24389, np.cbrt(np.clip(xyz, 0, None)), (xyz * 24389 / 27 + 16) / 116)
    return np.stack(
        [116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1
    )


def picture_lightness(path):
    return lightness(to_linear(read_picture(path)) @ LUMA)


def read_raw(path, channels):
    """32-bit floats written by riferimento/ (`.bin` next to its `.json`) or a `.npy`."""
    path = Path(path)
    if path.suffix == ".npy":
        data = np.load(path, allow_pickle=False).astype(np.float64)
        return data if channels > 1 else data.reshape(data.shape[:2])
    stem = path.name.rsplit("_", 1)[0]
    told = path.with_name(stem + ".json")
    if not told.exists():
        raise SystemExit(f"manca {told}: serve per sapere larghezza e altezza")
    size = json.loads(told.read_text())
    shape = (size["altezza"], size["larghezza"]) + ((channels,) if channels > 1 else ())
    data = np.fromfile(path, "<f4").astype(np.float64)
    if data.size != np.prod(shape):
        raise SystemExit(f"{path}: {data.size} numeri, attesi {np.prod(shape)} ({shape})")
    return data.reshape(shape)


def grow(mask, r):
    """The mask, `r` points wider on every side."""
    out = mask.copy()
    for axis in (0, 1):
        line = out.copy()
        for k in range(1, r + 1):
            for sign in (-k, k):
                line |= shifted(out, sign, axis)
        out = line
    return out


def shifted(a, by, axis):
    """np.roll without wrapping: what comes in from outside repeats the border."""
    index = np.clip(np.arange(a.shape[axis]) - by, 0, a.shape[axis] - 1)
    return np.take(a, index, axis=axis)


def heat(value, top):
    """0 black, half `top` orange, `top` and over near white."""
    x = np.clip(value / top, 0, 1)[..., None]
    stops = np.array([[0, 0, 0], [0.45, 0.05, 0.35], [0.95, 0.45, 0.1], [1, 1, 0.8]])
    at = x * 3
    i = np.clip(at.astype(int), 0, 2)[..., 0]
    return stops[i] + (stops[i + 1] - stops[i]) * (at - i[..., None])


def two_ways(value, top):
    """Red where too bright, blue where too dark, black where right."""
    x = np.clip(value / top, -1, 1)
    return np.stack([np.clip(x, 0, 1), np.abs(x) * 0.35, np.clip(-x, 0, 1)], axis=-1)


def text(draw, at, words):
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    draw.text(at, words, fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))


def sheet(panels, path, columns=2):
    """Writes [(title, picture 0..1)] side by side, each one with its title."""
    height, width = panels[0][1].shape[:2]
    rows = -(-len(panels) // columns)
    whole = Image.new("RGB", (width * columns, height * rows))
    draw = ImageDraw.Draw(whole)
    for i, (title, picture) in enumerate(panels):
        at = (i % columns * width, i // columns * height)
        whole.paste(Image.fromarray((np.clip(picture, 0, 1) * 255).astype(np.uint8)), at)
        text(draw, (at[0] + 6, at[1] + 4), title)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    whole.save(path)


def save_json(path, told):
    if path:
        Path(path).write_text(json.dumps(told, indent=2, ensure_ascii=False) + "\n")
