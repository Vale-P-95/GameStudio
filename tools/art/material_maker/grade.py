"""Colour grading and wear variants for the Hollow Plains house materials, plus seamless cutting.

All offline, no image credits. Variants are albedo only: they share the base normal map.

Usage:
  python tools/art/material_maker/grade.py seam <painting.png> <out.png>
      make a painting tileable by cutting along its joints (no cross-fade ghosting)
  python tools/art/material_maker/grade.py base <surfaces_dir>
      pull the base timber and turf roof toward the colours of the village concept (run once
      on fresh Material Maker exports: it is not idempotent)
  python tools/art/material_maker/grade.py variants <surfaces_dir>
      write surface_<name>_<variant>_albedo.png
"""
import os
import sys

import numpy as np
from PIL import Image

LUMA = np.array([0.299, 0.587, 0.114], dtype=np.float32)


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32)


def save(arr, path):
    Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8)).save(path)


def toward(rgb, target, amount=1.0):
    """Moves the mean colour toward `target`, keeping the painted variation."""
    gain = np.array(target, dtype=np.float32) / rgb.reshape(-1, 3).mean(0)
    return rgb * (1.0 + (gain - 1.0) * amount)


def saturation(rgb, factor):
    grey = (rgb @ LUMA)[..., None]
    return grey + (rgb - grey) * factor


def noise(size, cells, seed):
    """Tileable 0..1 noise: white noise low-passed in the frequency domain."""
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(size) * size
    keep = np.exp(-(f[:, None] ** 2 + f[None, :] ** 2) / (2.0 * cells ** 2))
    out = np.zeros((size, size), dtype=np.float32)
    for octave, weight in ((1, 1.0), (4, 0.45), (16, 0.2)):
        keep_o = keep ** (1.0 / octave ** 2)
        n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((size, size))) * keep_o))
        out += weight * (n / n.std()).astype(np.float32)
    lo, hi = np.percentile(out, (1, 99))
    return np.clip((out - lo) / (hi - lo), 0, 1)


def patches(rgb, color, seed, cover=0.3, strength=0.75, cells=6, soft=0.08):
    """Painted patches (moss, soot, damp) that keep the light and dark of what is below."""
    n = noise(rgb.shape[0], cells, seed)
    edge = np.quantile(n, 1.0 - cover)
    mask = np.clip((n - edge) / soft + 0.5, 0, 1)[..., None] * strength
    shade = ((rgb @ LUMA) / (rgb @ LUMA).mean())[..., None]
    return rgb * (1 - mask) + np.array(color, dtype=np.float32) * shade * mask


def base(folder):
    path = os.path.join(folder, "surface_hp_timber_albedo.png")
    save(toward(load(path), (0x8A, 0x6A, 0x4A)), path)
    path = os.path.join(folder, "surface_hp_turfroof_albedo.png")
    rgb = toward(load(path), (0xA8, 0x8C, 0x46), 0.8)
    save(patches(rgb, (0xC9, 0xA2, 0x4E), seed=11, cover=0.35, strength=0.6), path)


def repaint(rgb, color):
    """Changes the colour of the paint only (the pixels bluer than red), keeping bare wood."""
    mask = np.clip((rgb[..., 2] - rgb[..., 0] + 5) / 30.0, 0, 1)[..., None]
    shade = ((rgb @ LUMA) / max((rgb @ LUMA)[mask[..., 0] > 0.5].mean(), 1.0))[..., None]
    return rgb * (1 - mask) + np.array(color, dtype=np.float32) * shade * mask


def repaint_pale(rgb, color):
    """Colours cream paint (much bluer, for its red, than bare wood), keeping the wood."""
    mask = np.clip((rgb[..., 2] / np.maximum(rgb[..., 0], 1.0) - 0.62) / 0.16, 0, 1)[..., None]
    shade = ((rgb @ LUMA) / max((rgb @ LUMA)[mask[..., 0] > 0.5].mean(), 1.0))[..., None]
    return rgb * (1 - mask) + np.array(color, dtype=np.float32) * shade * mask


# name: variant: function
VARIANTS = {
    # shared materials for the approved boards 49-207
    "paint_peeled": {
        "acqua": lambda a: repaint_pale(a, (0x3E, 0x8A, 0x84)),
        "rosso": lambda a: repaint_pale(a, (0xA8, 0x40, 0x2E)),
        "blu": lambda a: repaint_pale(a, (0x3C, 0x5A, 0x78)),
    },
    "canvas_patched": {
        "acqua": lambda a: toward(a, (0x4E, 0x94, 0x8C)),
        "corallo": lambda a: toward(a, (0xC8, 0x6E, 0x54)),
        "blu": lambda a: toward(a, (0x4A, 0x66, 0x8A)),
        "verde": lambda a: toward(a, (0x7E, 0x86, 0x52)),
        "ruggine": lambda a: toward(a, (0xB4, 0x70, 0x3C)),
    },
    "wood_salt": {
        "argento": lambda a: saturation(toward(a, (0x9C, 0x96, 0x8A)), 0.55),
        "scuro": lambda a: toward(a, (0x58, 0x3E, 0x2E)),
        "muschio": lambda a: patches(toward(a, (0x6E, 0x5C, 0x40)), (0x6E, 0x7A, 0x3A), seed=23),
    },
    "rope": {
        "catrame": lambda a: toward(a, (0x6A, 0x54, 0x3C)),
        "palude": lambda a: toward(a, (0x8E, 0x80, 0x50)),
    },
    "leather": {
        "scuro": lambda a: toward(a, (0x5C, 0x38, 0x26)),
        "blu": lambda a: toward(a, (0x34, 0x48, 0x68)),
        "verde": lambda a: toward(a, (0x55, 0x60, 0x3A)),
    },
    "iron_worn": {
        "ruggine": lambda a: patches(a, (0x8A, 0x4E, 0x2E), seed=29, cover=0.35),
        "nero": lambda a: saturation(toward(a, (0x3A, 0x3C, 0x42)), 0.7),
    },
    "bronze": {
        "verderame": lambda a: patches(a, (0x5E, 0x9A, 0x80), seed=31, cover=0.45),
        "scuro": lambda a: toward(a, (0x6E, 0x50, 0x2E)),
    },
    "rock_mountain": {
        "neve": lambda a: patches(a, (0xE8, 0xEE, 0xF6), seed=37, cover=0.35, strength=0.9),
        "calda": lambda a: toward(a, (0x9C, 0x86, 0x6E)),
    },
    "rock_sandstone": {
        "chiara": lambda a: saturation(toward(a, (0xD8, 0xC0, 0x94)), 0.75),
    },
    "stone_city": {
        "caldo": lambda a: toward(a, (0x94, 0x86, 0x76)),
        "muschio": lambda a: patches(a, (0x5A, 0x6A, 0x44), seed=41, cover=0.22),
    },
    "ice_glacier": {
        "neve": lambda a: patches(a, (0xF0, 0xF4, 0xF8), seed=43, cover=0.4, strength=0.9),
        "profondo": lambda a: toward(a, (0x2E, 0x6A, 0x9A)),
    },
    "bone": {
        "scuro": lambda a: toward(a, (0x9E, 0x88, 0x6A)),
    },
    "rush_weave": {
        "secco": lambda a: toward(a, (0xB8, 0x98, 0x5C)),
        "scuro": lambda a: toward(a, (0x66, 0x56, 0x38)),
    },
    # village palette: madder red, ochre, faded teal, cream
    "hp_painted": {
        "rosso": lambda a: repaint(a, (0x9C, 0x4A, 0x34)),
        "ocra": lambda a: repaint(a, (0xC9, 0x97, 0x3E)),
        "crema": lambda a: repaint(a, (0xD9, 0xCB, 0xA6)),
    },
    "hp_linen": {
        "rosso": lambda a: toward(a, (0xA8, 0x5C, 0x46)),
        "ocra": lambda a: toward(a, (0xC9, 0x9C, 0x52)),
        "azzurro": lambda a: toward(a, (0x6E, 0x8C, 0x92)),
    },
    "hp_castle": {
        "caldo": lambda a: toward(a, (0xB5, 0x9A, 0x74)),
        "muschio": lambda a: patches(a, (0x8A, 0x88, 0x44), seed=17, cover=0.2),
    },
    "hp_slate": {
        "bruno": lambda a: toward(a, (0x80, 0x6E, 0x60)),
        "muschio": lambda a: patches(a, (0x8A, 0x88, 0x44), seed=19, cover=0.2),
    },
    "hp_plaster": {
        "bianco": lambda a: saturation(toward(a, (0xDF, 0xD6, 0xC2)), 0.7),
        "ocra": lambda a: toward(a, (0xC8, 0x9A, 0x5E)),
        "fumo": lambda a: patches(a * 0.92, (0x6E, 0x60, 0x55), seed=3, cover=0.35, strength=0.6, cells=4, soft=0.4),
    },
    "hp_planks": {
        "argento": lambda a: saturation(toward(a, (0x9C, 0x94, 0x84)), 0.55),
        "scuro": lambda a: toward(a, (0x62, 0x48, 0x34)),
        "muschio": lambda a: patches(a, (0x7D, 0x80, 0x3C), seed=5, cover=0.25),
    },
    "hp_timber": {
        "affumicato": lambda a: saturation(toward(a, (0x54, 0x40, 0x32)), 0.8),
        "argento": lambda a: saturation(toward(a, (0x8E, 0x84, 0x74)), 0.55),
    },
    "hp_turfroof": {
        "secco": lambda a: toward(a, (0xC0, 0x9C, 0x58), 0.9),
        "verde": lambda a: toward(a, (0x8E, 0x8C, 0x3E), 0.8),
        "terra": lambda a: patches(a, (0x6A, 0x4A, 0x30), seed=7, cover=0.25),
    },
    "hp_fieldstone": {
        "grigio": lambda a: saturation(toward(a, (0x9C, 0x92, 0x86)), 0.55),
        "muschio": lambda a: patches(a, (0x8A, 0x88, 0x44), seed=9, cover=0.22),
        "sporco": lambda a: patches(a * 0.93, (0x6B, 0x52, 0x3A), seed=13, cover=0.35, strength=0.65, cells=4, soft=0.3),
    },
}


def variants(folder, names=()):
    for name, recipes in VARIANTS.items():
        if names and name not in names:
            continue
        rgb = load(os.path.join(folder, "surface_%s_albedo.png" % name))
        for variant, fn in recipes.items():
            path = os.path.join(folder, "surface_%s_%s_albedo" % (name, variant))
            if name.startswith("hp_"):
                save(fn(rgb), path + ".png")
            else:
                pixels = np.clip(fn(rgb) + 0.5, 0, 255).astype(np.uint8)
                Image.fromarray(pixels).save(path + ".jpg", quality=95, subsampling=0)
            print(name, variant)


def _path(cost):
    """Cheapest top-to-bottom path through a cost strip, periodic so its two ends meet."""
    h, w = cost.shape
    tall = np.vstack([cost[-h // 4:], cost, cost[:h // 4]])
    total = tall.copy()
    for y in range(1, len(tall)):
        prev = total[y - 1]
        best = np.minimum(prev, np.minimum(np.r_[np.inf, prev[:-1]], np.r_[prev[1:], np.inf]))
        total[y] += best
    path = np.empty(len(tall), dtype=int)
    path[-1] = total[-1].argmin()
    for y in range(len(tall) - 2, -1, -1):
        lo = max(path[y + 1] - 1, 0)
        path[y] = lo + total[y, lo:path[y + 1] + 2].argmin()
    return path[h // 4:h // 4 + h]


def _seam_x(img, band):
    """Tileable along x: the edges come from a half-shifted copy, joined along cheap paths."""
    h, w, _ = img.shape
    other = np.roll(img, w // 2, axis=1)
    diff = ((img - other) ** 2).sum(2)
    x = np.arange(w)[None, :]
    left = _path(diff[:, :band])
    right = _path(diff[:, w - band:]) + w - band
    mask = ((x >= left[:, None]) & (x <= right[:, None])).astype(np.float32)
    # two-pixel feather so the cut is not a hard stair
    mask = (np.roll(mask, 1, 1) + mask + np.roll(mask, -1, 1)) / 3.0
    return img * mask[..., None] + other * (1 - mask[..., None])


def seam(img, band=None):
    band = band or img.shape[1] // 5
    out = _seam_x(img, band)
    return _seam_x(out.transpose(1, 0, 2), band).transpose(1, 0, 2)


if __name__ == "__main__":
    command = sys.argv[1]
    if command == "seam":
        save(seam(load(sys.argv[2])), sys.argv[3])
    elif command == "base":
        base(sys.argv[2])
    elif command == "variants":
        variants(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
