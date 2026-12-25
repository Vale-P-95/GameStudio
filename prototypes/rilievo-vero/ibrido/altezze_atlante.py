"""PROTOTYPE - NOT FOR PRODUCTION
Height map of a building atlas (4096 colour + 2048 relief, layout of the house and village kits).
Each strip is solved alone: least-squares integration of its normals (natural borders, or periodic
in u when `wrap`), minus the slow drift, plus the painted light where the normals miss the shape.
Writes <out>.png (2048, 8 bit), <out>.json (strips, px of the 4096 atlas) and, with --horizons,
<out>_or0.png / _or1.png (direction k = k*45 degrees, u right, v down; sqrt(tangent / 2)).
Usage: python3 altezze_atlante.py <kit folder> --out <file.png> [--horizons] [--sheet <file.jpg>]"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.fft import dct, idct
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "comune"))
from orizzonte import STEPS  # noqa: E402

# kind: metres per 4096-atlas pixel along u, v (medians on the GLBs, see README), relief in metres,
# drift = sigma (relief px) removed from the integral, paint = weight of the painted light
# (standard deviations), band = its sigmas, calm = sigma that quiets the steep one-pixel fibres.
KINDS = {
    "timber": dict(m=(0.00108, 0.00125), depth=0.022, drift=60, paint=0.9, band=(1.5, 24), calm=0.8),
    "board": dict(m=(0.00108, 0.00125), depth=0.010, drift=60, paint=1.0, band=(1.0, 14), calm=0.6),
    "stone": dict(m=(0.00176, 0.00195), depth=0.045, drift=0, paint=0.35, band=(2, 40), calm=0),
    "plaster": dict(m=(0.00196, 0.00196), depth=0.006, drift=40, paint=0.0, band=(1, 9), calm=0.5),
    "turf": dict(m=(0.00188, 0.00312), depth=0.06, drift=40, paint=3.0, band=(3, 26), calm=1.5),
    "thatch": dict(m=(0.00114, 0.00312), depth=0.08, drift=40, paint=3.2, band=(3.5, 45), calm=1.5),
    "log_end": dict(m=(0.00040, 0.00040), depth=0.003, drift=60, paint=0.4, band=(1, 9), calm=0),
    "terracotta": dict(m=(0.00188, 0.00144), depth=0.002, drift=20, paint=0.0, band=(1, 9), calm=0.5),
    "wicker": dict(m=(0.00144, 0.00205), depth=0.015, drift=16, paint=0.8, band=(1, 10), calm=0.6),
    "iron": dict(m=(0.00314, 0.00012), depth=0.002, drift=16, paint=0.0, band=(1, 9), calm=0.5),
    "flat": dict(m=(0.002, 0.002), depth=0.0),
}


def strips(house):
    """(name, kind, x, y, w, h, periodic in u): one entry per piece of texture the meshes read."""
    out = []
    for i in range(8):
        kind = "timber" if house or i < 4 else "board"
        out.append((f"wood_{i}", kind, i % 2 * 2048, i // 2 * 256, 2048, 256))
    out += [(f"stone_{k}", "stone", k % 8 * 512, 1024 + k // 8 * 512, 512, 512) for k in range(16)]
    out += [("plaster", "plaster", 0, 2048, 2048, 1024), ("turf", "turf", 2048, 2048, 2048, 1024),
            ("thatch", "thatch", 0, 3072, 2048, 1024), ("log_end_0", "log_end", 2048, 3072, 512, 512),
            ("log_end_1", "log_end", 2560, 3072, 512, 512), ("terracotta", "terracotta", 3072, 3072, 512, 512),
            ("wicker", "wicker", 3584, 3072, 512, 512), ("iron", "iron", 2048, 3584, 512, 512),
            ("dark", "flat", 2560, 3584, 512, 512), ("blades", "flat", 3072, 3584, 512, 512),
            ("glass", "flat", 3584, 3584, 512, 512)]
    return out


def seam(light):
    """Jump across the u border over the usual step: near 1 when the strip repeats in u."""
    return float(np.abs(light[:, 0] - light[:, -1]).mean() / (np.abs(np.diff(light, axis=1)).mean() + 1e-6))


def integrate(p, q, wrap):
    """Height whose slopes are p (right) and q (down), least squares."""
    h, w = p.shape
    gu = (p + np.roll(p, -1, 1)) / 2
    gv = (q[1:] + q[:-1]) / 2
    if not wrap:
        gu[:, -1] = 0
    div = gu - np.roll(gu, 1, 1)
    div[:-1] += gv
    div[1:] -= gv
    ev = 2 - 2 * np.cos(np.pi * np.arange(h) / h)
    f = dct(div, axis=0, norm="ortho")
    if wrap:
        f = np.fft.fft(f, axis=1)
        eu = 2 - 2 * np.cos(2 * np.pi * np.arange(w) / w)
    else:
        f = dct(f, axis=1, norm="ortho")
        eu = 2 - 2 * np.cos(np.pi * np.arange(w) / w)
    k = ev[:, None] + eu
    k[0, 0] = 1
    f = -f / k
    f[0, 0] = 0
    f = np.fft.ifft(f, axis=1).real if wrap else idct(f, axis=1, norm="ortho")
    return idct(f, axis=0, norm="ortho")


def slopes_of(height, wrap):
    padded = np.pad(height, ((0, 0), (1, 1)), mode="wrap" if wrap else "edge")
    p = (padded[:, 2:] - padded[:, :-2]) / 2
    return p, np.gradient(height, axis=0)


@njit(cache=True)
def sweep(h, a, b, step):
    """Tangent of the horizon towards (a, b) inside the array only: nothing past the border."""
    rows, cols = h.shape
    out = np.zeros_like(h)
    xs = np.empty(rows + cols, np.int64)
    hs = np.empty(rows + cols, np.float32)
    for y0 in range(rows):
        for x0 in range(cols):
            if 0 <= y0 + b < rows and 0 <= x0 + a < cols:
                continue  # only the last texel of each line starts a sweep, walked backwards
            y, x, i, top = y0, x0, 0, 0
            while 0 <= y < rows and 0 <= x < cols:
                v = h[y, x]
                while top >= 2 and (hs[top - 2] - v) * (xs[top - 1] - i) <= (hs[top - 1] - v) * (xs[top - 2] - i):
                    top -= 1
                # xs counts backwards, so distances are i - xs
                if top > 0:
                    out[y, x] = max(0.0, (hs[top - 1] - v) / (step * (i - xs[top - 1])))
                xs[top] = i
                hs[top] = v
                top += 1
                y -= b
                x -= a
                i += 1
    return out


def horizons(metres, mu, mv):
    metres = np.ascontiguousarray(metres.astype(np.float32))
    return np.stack([sweep(metres, a, b, float(np.hypot(a * mu, b * mv))) for a, b in STEPS])


def solve(kind, normal, light):
    """Height 0..1, its span in relief pixels as the normals tell it, and the angular errors."""
    spec = KINDS[kind]
    if spec["depth"] == 0:
        return np.full(light.shape, 1.0), 0.0, 0.0, False
    z = np.maximum(normal[..., 2], 0.2)
    p, q = -normal[..., 0] / z, normal[..., 1] / z  # relief is +Y: green up, height grows down
    wrap = kind not in ("stone", "log_end", "iron") and seam(light) < 1.6
    height = integrate(p - p.mean(), q - q.mean(), wrap)
    mode = ("nearest", "wrap" if wrap else "nearest")
    blur = lambda a, s: gaussian_filter(a, s, mode=mode)  # noqa: E731
    if spec["calm"]:
        height = 0.35 * height + 0.65 * blur(height, spec["calm"])
    if spec["drift"]:
        height = height - blur(height, spec["drift"])
    pure = height
    if spec["paint"]:
        fine, wide = spec["band"]
        shape = blur(light, fine) - blur(light, wide)
        shape = np.tanh(shape / (2.0 * shape.std())) * 2
        height = height + shape * spec["paint"] * height.std()
    # the meshes never read the outer 40 atlas px of a stone: its dark corners must not eat the range
    m = 20 if kind == "stone" else 0
    lo, hi = np.percentile(height[m : height.shape[0] - m, m : height.shape[1] - m], (0.3, 99.7))
    span = hi - lo
    unit = np.clip((height - lo) / span, 0, 1)
    hp, hq = slopes_of(pure, wrap)
    n = np.dstack((-hp, hq, np.ones_like(hp)))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    err = np.degrees(np.arccos(np.clip((n * normal).sum(-1), -1, 1))).mean()
    return unit, float(span), float(err), wrap


def angle(unit, depth, m, normal, wrap):
    """Mean angle between the relief at real depth and the painted normal; and slope correlation."""
    hp, hq = slopes_of(unit * depth, wrap)
    hp, hq = hp / (2 * m[0]), hq / (2 * m[1])
    n = np.dstack((-hp, hq, np.ones_like(hp)))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    a = np.concatenate((n[..., 0].ravel(), n[..., 1].ravel()))
    b = np.concatenate((normal[..., 0].ravel(), normal[..., 1].ravel()))
    err = np.degrees(np.arccos(np.clip((n * normal).sum(-1), -1, 1))).mean()
    return float(err), float(np.corrcoef(a, b)[0, 1])


def lit(unit, depth, m, colour=None):
    """Raking light from the upper left with cast shadows, drawn at true proportions."""
    hq, hp = np.gradient(unit * depth, 2 * m[1], 2 * m[0])
    alt, az = np.radians(24), np.radians(225)
    to = np.array((np.cos(az) * np.cos(alt), np.sin(az) * np.cos(alt), np.sin(alt)))
    n = np.dstack((-hp, -hq, np.ones_like(hp)))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    t = sweep(np.ascontiguousarray((unit * depth).astype(np.float32)), -1, -1, float(2 * np.hypot(*m)))
    sun = np.clip(n @ to, 0, 1) * np.clip((np.tan(alt) - t) * 8 + 0.5, 0, 1)
    shade = sun[..., None] * np.array((1.9, 1.75, 1.45)) + np.array((0.20, 0.24, 0.32)) * (0.6 + 0.4 * unit[..., None])
    base = 0.55 if colour is None else (colour / 255.0) ** 2.2
    return (np.clip(base * shade, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kit")
    ap.add_argument("--out", required=True)
    ap.add_argument("--horizons", action="store_true")
    ap.add_argument("--sheet")
    ap.add_argument("--only")
    args = ap.parse_args()
    albedo = Image.open(glob.glob(f"{args.kit}/*_albedo.png")[-1]).convert("RGB")
    relief = Image.open(glob.glob(f"{args.kit}/*_relief.png")[0]).convert("RGB")
    size = relief.width
    colour = np.asarray(albedo.resize((size, size), Image.Resampling.BOX), np.float64)
    normal = np.asarray(relief, np.float64) / 127.5 - 1
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
    light = colour @ (0.3, 0.59, 0.11)
    # the glowing cell painted between four stones is not relief
    g = np.s_[1500 * size // 4096 - 1 : 1572 * size // 4096 + 1, 2012 * size // 4096 - 1 : 2084 * size // 4096 + 1]
    normal[g], light[g] = (0, 0, 1), np.median(light[1460 * size // 4096 : 1500 * size // 4096, g[1]])
    house = "house" in os.path.basename(os.path.normpath(args.kit))
    f = 4096 // size
    out = np.full((size, size), 255, np.uint8)
    around = np.zeros((8, size, size), np.uint8)
    data, pictures = [], []
    for name, kind, x, y, w, h in strips(house):
        cut = np.s_[y // f : (y + h) // f, x // f : (x + w) // f]
        spec = KINDS[kind]
        unit, span, native, wrap = solve(kind, normal[cut], light[cut])
        level = np.round(unit * 255).astype(np.uint8)
        out[cut] = level
        err, corr = (0, 0) if kind == "flat" else angle(unit, spec["depth"], spec["m"], normal[cut], wrap)
        data.append(dict(name=name, kind=kind, rect_px=[x, y, w, h], repeat="u" if wrap else "none",
                         m_per_px=list(spec["m"]), depth_m=spec["depth"]))
        if args.horizons and kind != "flat":
            t = horizons(unit * spec["depth"], spec["m"][0] * f, spec["m"][1] * f)
            around[(slice(None),) + cut] = np.round(np.sqrt(np.clip(t / 2, 0, 1)) * 255)
        print(f"{name:10s} {'u' if wrap else '-'} normals say {span * f * spec['m'][0] * 100:5.1f} cm, "
              f"used {spec['depth'] * 100:4.1f} cm | error {native:4.1f} deg as painted, "
              f"{err:4.1f} at real depth, corr {corr:.2f}")
        if args.sheet and kind != "flat":
            pictures.append((name, kind, unit, spec, colour[cut]))
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    stem = os.path.splitext(args.out)[0]
    Image.fromarray(out).save(args.out, optimize=True)
    json.dump(dict(atlas_px=4096, height_px=size, strips=data), open(f"{stem}.json", "w"), indent=1)
    if args.horizons:
        for part in (0, 1):
            Image.fromarray(np.moveaxis(around[part * 4 : part * 4 + 4], 0, -1)).save(f"{stem}_or{part}.png")
    if args.sheet:
        sheet(pictures, args.sheet, args.only)


def sheet(pictures, path, only):
    """Height | clay | painted, one row per strip."""
    chosen = [p for p in pictures if (p[0] in only.split(",") if only else True)]
    cells = []
    for name, _, unit, spec, colour in chosen:
        w = min(unit.shape[1], 512)
        part = np.s_[:400, :w]
        grey = np.repeat((unit[part] * 255).astype(np.uint8)[..., None], 3, 2)
        row = [grey, lit(unit[part], spec["depth"], spec["m"]), lit(unit[part], spec["depth"], spec["m"], colour[part])]
        scale = spec["m"][1] / spec["m"][0] if spec["m"][1] / spec["m"][0] > 0.3 else 1
        ww = 420 if scale < 2 else 240
        hh = int(ww / w * unit[part].shape[0] * scale)
        strip = Image.new("RGB", (ww * 3 + 12, hh + 18), (24, 24, 24))
        for i, a in enumerate(row):
            strip.paste(Image.fromarray(a).resize((ww, hh), Image.Resampling.LANCZOS), (i * (ww + 6), 18))
        ImageDraw.Draw(strip).text((4, 3), f"{name}  {spec['depth'] * 100:.1f} cm", fill=(230, 230, 230))
        cells.append(strip)
    wide = max(c.width for c in cells)
    cols = 2 if len(cells) > 5 else 1
    lanes, heights = [[] for _ in range(cols)], [0] * cols
    for c in cells:
        i = int(np.argmin(heights))
        lanes[i].append(c)
        heights[i] += c.height
    page = Image.new("RGB", (wide * cols + 10 * (cols - 1), max(heights)), (24, 24, 24))
    for i, lane in enumerate(lanes):
        y = 0
        for c in lane:
            page.paste(c, (i * (wide + 10), y))
            y += c.height
    page.save(path, quality=88)
    print(path, page.size)


if __name__ == "__main__":
    main()
