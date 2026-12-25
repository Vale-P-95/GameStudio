"""PROTOTYPE - NOT FOR PRODUCTION
Turns library materials (../../materiali, from comune/prepara_materiali.py) into ground layers of
Hollow Plains, in ../../uscita/gioco-suolo/dati:
  <layer>_col.png  colour with the mean of today's painted layer, height in alpha, 2048
  <layer>_nr.png   normal +Y, roughness in alpha, 2048
  <layer>_h.png    height the right way up, 1024;  <layer>_or0/_or1.png  horizons, 1024
  layers.json      per layer: tile_m, depth_m, level (the height that sits on the smooth ground)
Usage: python3 gioco/suolo/prepara.py [layer...]"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import (  # noqa: E402
    center_of_mass, distance_transform_edt, gaussian_filter, label, percentile_filter)
from skimage.segmentation import watershed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE + "/../.."
sys.path.insert(0, ROOT + "/comune")
from orizzonte import clean, horizons  # noqa: E402

SRC = ROOT + "/materiali"
OLD = ROOT + "/../../assets/art/environments/terrain"
OUT = ROOT + "/uscita/gioco-suolo/dati"
SIZE = 2048
# layer of today: material, depth in metres (None = the one of the library), percentile put at zero,
# detile (rotation, shift) of Terrain3D
LAYERS = {
    "straw": (None, None, 50, 0.25),
    "straw_library": ("straw_grass", 0.045, 50, 0.25),
    "dirt": (None, None, 50, 0.25),
    "dirt_library": ("dirt_path", None, 50, 0.25),
    "gravel": (None, None, 50, 0.25),
    "gravel_library": ("gravel_scree", None, 50, 0.25),
    "furrows": ("ploughed_furrows", None, 50, 0.0),
    "hp_paving": (None, None, 60, 0.0),
    "hp_paving_library": ("mossy_flagstones", None, 60, 0.0),
}


def read(path, mode, size):
    return np.asarray(Image.open(path).convert(mode).resize((size, size), Image.BOX), np.float32) / 255.0


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def slopes(h):
    return np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)


def agreement(h, normal):
    """> 0 when the height rises where the normal map (+Y) says it does."""
    gx, gy = slopes(h)
    n = normal[..., :2] * 2.0 - 1.0
    return np.corrcoef(np.r_[-gx.ravel(), gy.ravel()], np.r_[n[..., 0].ravel(), n[..., 1].ravel()])[0, 1]


def noise(rng, cells, size):
    """Periodic value noise, 0..1."""
    grid = np.pad(rng.random((cells, cells)), 3, mode="wrap").astype(np.float32)
    side = size * (cells + 6) // cells
    big = np.asarray(Image.fromarray(grid).resize((side, side), Image.BICUBIC))
    cut = 3 * size // cells
    return np.clip(big[cut:cut + size, cut:cut + size], 0.0, 1.0)


def sculpt_earth(today, tile, n=1024):
    """Trodden earth with embedded stones, in metres. dirt_path has its two ruts across the whole
    tile, rows of equal dots and flat leaves, and the anti-repetition turns them across the roads:
    the shapes are made here instead. Cracks and flecks are those painted in today's texture.
    Returns the height, the share of stone (0..1) and a tone for every stone."""
    rng = np.random.default_rng(7)
    px = tile / n
    earth = 0.012 * noise(rng, 8, n) + 0.010 * noise(rng, 16, n) + 0.007 * noise(rng, 32, n)
    clods = noise(rng, 64, n) * noise(rng, 16, n)
    earth += 0.018 * np.clip(clods * 2.2 - 0.55, 0.0, 1.0) + 0.0025 * noise(rng, 128, n)
    light = np.asarray(Image.fromarray(today.mean(-1).astype(np.float32)).resize((n, n), Image.BOX))
    mark = light / gaussian_filter(light, 14, mode="wrap") - 1.0
    earth += 0.012 * gaussian_filter(np.clip(mark * 1.6, -1.0, 0.35), 1.5, mode="wrap")
    stone, tone = np.full((n, n), -1.0, np.float32), np.zeros((n, n), np.float32)
    # Many small, few big; the small ones gather round the big.
    radii = [0.115, 0.10, 0.09, 0.082, 0.075, 0.07, 0.066, 0.062, 0.058, 0.055, 0.052, 0.05]
    radii += list(0.024 + 0.022 * rng.random(90) ** 1.5) + list(0.009 + 0.014 * rng.random(330))
    places = []
    for i, r in enumerate(radii):
        for _ in range(60):
            if i > 11 and rng.random() < 0.6:
                x0, y0, r0 = places[rng.integers(0, min(len(places), 60))]
                turn, far = rng.random() * 2 * np.pi, r0 + r * 1.1 + abs(rng.normal(0, 0.07))
                x, y = (x0 + far * np.cos(turn)) % tile, (y0 + far * np.sin(turn)) % tile
            else:
                x, y = rng.random(2) * tile
            gaps = [np.hypot((x - a + tile / 2) % tile - tile / 2, (y - b + tile / 2) % tile - tile / 2) - r - c
                    for a, b, c in places]
            if not gaps or min(gaps) > (0.30 if i < 12 else 0.002):
                break
        else:
            continue
        places.append((x, y, r))
        reach = int(r * 1.7 / px) + 2
        cx, cy = int(x / px), int(y / px)
        jj, ii = np.mgrid[cy - reach:cy + reach + 1, cx - reach:cx + reach + 1]
        dx, dy = (ii * px - x) / r, (jj * px - y) / r
        turn = rng.random() * np.pi
        u, v = dx * np.cos(turn) + dy * np.sin(turn), dy * np.cos(turn) - dx * np.sin(turn)
        v = v * rng.uniform(1.05, 1.5)
        # A stone is what is left inside a few flat cuts: facets that catch the light.
        away = np.sqrt(u * u + v * v)
        cuts = rng.integers(5, 9)
        for k in range(cuts):
            side = (k + rng.uniform(-0.35, 0.35)) / cuts * 2 * np.pi
            away = np.maximum(away, (u * np.cos(side) + v * np.sin(side)) / rng.uniform(0.74, 0.98))
        top = np.clip(1.0 - away ** 2.6, 0.0, 1.0) ** 0.62
        lean = rng.uniform(-0.22, 0.22, 2)
        high = r * rng.uniform(0.5, 0.72) if r > 0.03 else r * rng.uniform(0.5, 0.8)
        body = np.where(away < 1.0, high * np.minimum(top, 0.86 + u * lean[0] + v * lean[1]), -1.0)
        jj, ii = jj % n, ii % n
        over = body > stone[jj, ii]
        stone[jj, ii] = np.where(over, body, stone[jj, ii])
        tone[jj, ii] = np.where(over, rng.random(), tone[jj, ii])
    base = gaussian_filter(earth, 6, mode="wrap")
    h = np.maximum(earth, base - 0.004 + stone)
    # Earth heaped against the big ones.
    near = gaussian_filter((stone > 0).astype(np.float32), 7, mode="wrap")
    h = np.where(stone > 0, h, h + 0.008 * near)
    mask = gaussian_filter((stone - 0.004 > earth - base).astype(np.float32), 0.7, mode="wrap")
    return gaussian_filter(h, 0.6, mode="wrap").astype(np.float32), mask, tone


def paint_earth(today, h, mask, tone):
    """Today's painted earth, calmer, with the stones of sculpt_earth."""
    grow = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((SIZE, SIZE), Image.BICUBIC))[..., None]
    mean = today.mean((0, 1))
    earth = mean * (today / mean) ** 0.8
    hollow = grow(h - gaussian_filter(h, 9, mode="wrap")) / 0.012
    earth = earth * np.clip(1.0 + 0.22 * hollow, 0.6, 1.3)
    foot = grow(gaussian_filter(mask, 5, mode="wrap"))
    earth = earth * (1.0 - 0.55 * np.clip(foot * 1.6, 0.0, 1.0))  # damp earth round a stone
    t = grow(tone)
    warm, cold = np.array([1.36, 1.10, 0.82]), np.array([0.98, 0.95, 0.92])
    rock = mean.mean() * (warm * t + cold * (1.0 - t)) * (0.85 + 0.35 * np.mod(t * 7.3, 1.0))
    brush = noise(np.random.default_rng(3), 64, SIZE)[..., None] * 0.6 + noise(np.random.default_rng(4), 256, SIZE)[..., None] * 0.4
    rock = rock * (0.72 + 0.56 * brush) * np.clip(1.0 + 0.10 * hollow, 0.7, 1.25)
    m = np.clip(grow(mask), 0.0, 1.0)
    return earth * (1.0 - m) + rock * m


def sculpt_paving(today, tile, n=1024):
    """The true height of the slabs painted today (their file holds a luminance, not a height): joints
    found by colour, stones told apart with a watershed, then every stone gets a worn edge, a level
    and a lean of its own. Metres."""
    pad = 256
    a = np.asarray(Image.fromarray((to_srgb(today) * 255).astype(np.uint8)).resize((n, n), Image.BOX), np.float32) / 255.0
    s = gaussian_filter(a, (1.2, 1.2, 0), mode="wrap")
    value = s.max(-1)
    full = (value - s.min(-1)) / value
    moss = (s[..., 1] - s[..., 0] > -0.005) & (full > 0.22)
    wide = np.asarray(Image.fromarray(value).resize((n // 4, n // 4), Image.BOX))
    wide = np.asarray(Image.fromarray(percentile_filter(wide, 60, size=25, mode="wrap")).resize((n, n)))
    joint = np.pad((value < 0.83 * wide) | moss, pad, mode="wrap")
    lab, _ = label(~joint)
    stone = ~joint & (np.bincount(lab.ravel())[lab] > 1500)
    lab, _ = label(~stone)
    stone |= (np.bincount(lab.ravel())[lab] < 600) & (lab > 0)
    inside = gaussian_filter(distance_transform_edt(stone), 3)
    seeds, count = label(inside > 24)
    lab = watershed(-inside, seeds, watershed_line=True)
    stone &= lab > 0
    edge = distance_transform_edt(stone) * tile / n
    centre = np.array([(0, 0)] + center_of_mass(np.ones_like(lab), lab, range(1, count + 1)))
    # Smooth periodic functions of the centre: both halves of a stone on the border agree.
    cy, cx = [centre[:, k] * 2 * np.pi / n for k in (0, 1)]
    rise = np.sin(3 * cx + 1) * np.cos(5 * cy) + 0.6 * np.sin(7 * cy + 2 * cx)
    jj, ii = np.mgrid[:lab.shape[0], :lab.shape[1]]
    dx, dy = (ii - centre[lab, 1]) * tile / n, (jj - centre[lab, 0]) * tile / n
    lean = dx * (0.035 * np.sin(5 * cx + 3 * cy))[lab] + dy * (0.035 * np.cos(4 * cy - 2 * cx))[lab]
    round_edge = 0.013 * np.clip(1.0 - edge / 0.020, 0.0, 1.0) ** 1.6
    top = 0.030 + 0.004 * rise[lab] + np.clip(lean, -0.005, 0.005) - round_edge
    h = np.where(stone, top, 0.002)[pad:-pad, pad:-pad]
    light = value / gaussian_filter(value, 8, mode="wrap") - 1.0
    h = h + 0.010 * gaussian_filter(moss.astype(np.float32), 2.0, mode="wrap") * (h < 0.01)
    h = h + 0.004 * np.clip(light, -0.3, 0.3) + 0.002 * noise(np.random.default_rng(5), 32, n)
    tone = (1.0 + 0.07 * rise)[lab][pad:-pad, pad:-pad]
    return gaussian_filter(h, 0.7, mode="wrap").astype(np.float32), np.where(h > 0.014, tone, 1.0)


def normal_of(h, depth, tile, steeper):
    """Normal map (+Y) of a height, 2048."""
    big = np.asarray(Image.fromarray(np.pad(h, 8, mode="wrap").astype(np.float32)).resize(
        (SIZE + 32, SIZE + 32), Image.BICUBIC))
    gx, gy = slopes(big)
    k = steeper * depth * SIZE / tile / 2.0
    n = np.dstack([-gx * k, gy * k, np.ones_like(gx)])[16:-16, 16:-16]
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5


def main(names):
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/layers.json"
    table = json.load(open(path)) if os.path.exists(path) else {}
    for name in names or [n for n in LAYERS if "library" not in n]:
        material, depth, zero, detile = LAYERS[name]
        now = name.split("_library")[0]
        painted = to_linear(read(f"{OLD}/terrain_{now}_albedo.png", "RGB", SIZE))
        r = 0.0
        if material is None:  # sculpted here, over today's colours
            tile = {"dirt": 3.2, "straw": 4.5, "gravel": 5.0, "hp_paving": 2.2}[name]
            if name == "dirt":
                h, mask, tone = sculpt_earth(painted, tile)
                h = h * 0.7
                colour = paint_earth(painted, h, mask, tone)
            elif name == "straw":  # soft mounds under the blades of the game: light tufts stand higher
                light = np.asarray(Image.fromarray(painted.mean(-1)).resize((1024, 1024), Image.BOX))
                soft = gaussian_filter(light, 3, mode="wrap") - gaussian_filter(light, 60, mode="wrap")
                h = 0.030 * np.clip(0.5 + soft / (5.0 * soft.std()), 0.0, 1.0)
                h = (h + 0.012 * noise(np.random.default_rng(6), 16, 1024)).astype(np.float32)
                colour = painted
            elif name == "gravel":  # pale stones over dark gaps: here the paint does tell the height
                light = np.asarray(Image.fromarray(painted.mean(-1)).resize((1024, 1024), Image.BOX))
                soft = gaussian_filter(light, 1.8, mode="wrap") - gaussian_filter(light, 22, mode="wrap")
                k = np.clip(0.45 + soft / (3.2 * soft.std()), 0.0, 1.0)
                h = 0.032 * k * k * (3.0 - 2.0 * k) + 0.02 * noise(np.random.default_rng(8), 16, 1024)
                h = h.astype(np.float32)
                colour = painted
            else:
                h, tone = sculpt_paving(painted, tile)
                colour = painted * np.asarray(Image.fromarray(tone.astype(np.float32)).resize((SIZE, SIZE)))[..., None]
            low, high = float(h.min()), float(h.max())
            depth, h = high - low, (h - low) / (high - low)
            rough = np.full((SIZE, SIZE, 1), 0.9, np.float32)
            bent = np.dstack([normal_of(h, depth, tile, 1.25), rough])
        else:
            spec = json.load(open(f"{SRC}/{material}.json"))
            tile, depth = spec["tile_m"], depth or spec["depth_m"]
            colour = to_linear(read(f"{SRC}/{material}_col.png", "RGB", SIZE))
            bent = read(f"{SRC}/{material}_nr.png", "RGBA", SIZE)
            h = read(f"{SRC}/{material}_h.png", "L", 1024)
            r = agreement(h, np.asarray(Image.open(f"{SRC}/{material}_nr.png").resize((1024, 1024), Image.BOX), np.float32) / 255.0)
            h = clean(np.round((h if r > 0 else 1.0 - h) * 255))
            low, high = np.percentile(h, [0.05, 99.95])
            h = np.clip((h - low) / (high - low), 0.0, 1.0)
            depth *= float(high - low)
        today = painted.mean((0, 1))
        for _ in range(3):  # the clipping of the lightest spots moves the mean a little
            colour = np.clip(colour * today / colour.mean((0, 1)), 0.0, 1.0)
        big = np.asarray(Image.fromarray(h.astype(np.float32)).resize((SIZE, SIZE), Image.BICUBIC))
        save = lambda a, suffix, mode: Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8), mode).save(
            f"{OUT}/{name}_{suffix}.png", compress_level=1)
        save(np.dstack([to_srgb(colour), big]), "col", "RGBA")
        save(bent, "nr", "RGBA")
        save(h, "h", "L")
        t = horizons((h * depth).astype(np.float32), tile)
        u = np.moveaxis(np.sqrt(np.clip(t / 2.0, 0, 1)), 0, -1)
        save(u[..., :4], "or0", "RGBA")
        save(u[..., 4:], "or1", "RGBA")
        table[name] = {"material": material or "sculpted", "tile_m": tile, "depth_m": round(depth, 4),
                       "level": round(float(np.percentile(h, zero)), 4), "detile": detile}
        print(f"{name}: {table[name]}, agreement {r:+.2f}, below {depth * table[name]['level'] * 100:.1f} cm, "
              f"above {depth * (1 - table[name]['level']) * 100:.1f} cm", flush=True)
    json.dump(table, open(path, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
