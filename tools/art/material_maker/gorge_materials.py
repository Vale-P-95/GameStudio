"""Cedar Deep gorge rock and thick moss, tileable, no paid generation.

Procedural recipes (numpy, every operation wraps, so the tiles repeat without seams), colours and
shapes taken from concepts 01-cedar-ponti and 02-cedar-boscaioli.
Packed like the terrain layers: <name>_albedo_height (RGB colour, A height) and
<name>_normal_rough (RGB OpenGL normal, A roughness), saved as WebP.

Usage: python tools/art/material_maker/gorge_materials.py <out_dir>
  gorge_rock  3 m tile: violet-grey slate in narrow vertical slabs
  cedar_moss  1.5 m tile: thick cushions and tufts
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SIZE = 1024
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "art", "environments", "materials")


def noise(sx, sy, seed):
    """Tileable noise in -1..1 with features about sx by sy pixels."""
    white = np.random.default_rng(seed).random((SIZE, SIZE)).astype(np.float32)
    out = ndi.gaussian_filter(white, (sy / 2, sx / 2), mode="wrap")
    out -= out.mean()
    return np.clip(out / (out.std() * 2.5), -1, 1)


def cells(nx, ny, seed, warp_x=0.0, warp_y=0.0, jitter=0.9):
    """Tileable Voronoi on an nx by ny grid of jittered points. Returns for each pixel the edge
    distance (0 on the border, in cell units), the cell id and the offset from the cell centre."""
    rng = np.random.default_rng(seed)
    pts = rng.random((ny, nx, 2)) * jitter + (1 - jitter) / 2
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) / SIZE
    u = (x + warp_x) * nx
    v = (y + warp_y) * ny
    iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
    f1 = np.full(u.shape, 1e9, np.float32)
    f2 = f1.copy()
    ident = np.zeros(u.shape, int)
    off = np.zeros(u.shape + (2,), np.float32)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-1, 0, 1):
            cu, cv = iu + dx, iv + dy
            p = pts[cv % ny, cu % nx]
            ox = u - cu - p[..., 0]
            oy = v - cv - p[..., 1]
            d = np.hypot(ox, oy)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            ident = np.where(near, (cv % ny) * nx + (cu % nx), ident)
            off = np.where(near[..., None], np.stack([ox, oy], -1), off)
            f1 = np.where(near, d, f1)
    return f2 - f1, ident, off


def per_cell(ident, seed, lo=-1.0, hi=1.0):
    return np.random.default_rng(seed).uniform(lo, hi, ident.max() + 1).astype(np.float32)[ident]


def ramp(t, stops):
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], np.float32) / 255
    at = [p for p, _ in stops]
    return np.stack([np.interp(t, at, cols[:, k]) for k in range(3)], -1).astype(np.float32)


def normal_of(height, strength):
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    n = np.stack([-gx * strength, gy * strength, np.ones_like(gx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def unit(a):
    lo, hi = np.percentile(a, (0.5, 99.5))
    return np.clip((a - lo) / (hi - lo), 0, 1)


def save(out, name, albedo, height, normal, rough):
    def img(rgb, a):
        return Image.fromarray((np.dstack([rgb, a]).clip(0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")

    img(albedo, height).save(f"{out}/{name}_albedo_height.webp", quality=92, alpha_quality=100, method=6, exact=True)
    img(normal * 0.5 + 0.5, rough).save(f"{out}/{name}_normal_rough.webp", quality=95, alpha_quality=100, method=6, exact=True)


def gorge_rock(out):
    wx = noise(60, 200, 1) * 0.022 + noise(14, 30, 2) * 0.006
    wy = noise(120, 60, 3) * 0.03
    # big slabs, then the thinner plates they split into
    big, bid, boff = cells(9, 2, 10, wx, wy)
    small, sid, soff = cells(23, 5, 11, wx * 1.2, wy)
    bevel_b = np.clip(big / 0.22, 0, 1) ** 0.6
    bevel_s = np.clip(small / 0.20, 0, 1) ** 0.7
    facet_b = boff[..., 0] * per_cell(bid, 20) * 0.55 + boff[..., 1] * per_cell(bid, 21, -0.1, 0.1)
    facet_s = soff[..., 0] * per_cell(sid, 22) * 0.5
    streak = noise(5, 90, 30) * 0.6 + noise(2, 25, 31) * 0.4
    pit = noise(5, 5, 32)
    height = (bevel_b * 0.45 + per_cell(bid, 23) * 0.14 + facet_b * 0.3
              + bevel_s * 0.2 + per_cell(sid, 24) * 0.07 + facet_s * 0.15
              + streak * 0.05 + pit * 0.012)
    height = unit(height)
    normal = normal_of(ndi.gaussian_filter(height, 0.8, mode="wrap"), 26)
    crack = np.maximum(1 - np.clip(big / 0.07, 0, 1), (1 - np.clip(small / 0.045, 0, 1)) * 0.7)
    # painted light from the upper left, as in the concept
    lit = normal @ np.array([-0.55, 0.45, 0.70], np.float32)
    tone = (0.42 + 0.34 * (lit - 0.55) + 0.11 * per_cell(sid, 40) + 0.09 * per_cell(bid, 41)
            + 0.08 * streak + 0.07 * noise(70, 110, 42) + 0.03 * pit)
    albedo = ramp(np.clip(tone, 0, 1), [(0, "#1c1a2a"), (0.25, "#343046"), (0.5, "#524d66"),
                                        (0.72, "#756e86"), (0.9, "#a29bab"), (1, "#c4bcc2")])
    warm = np.clip(noise(150, 150, 43) * 1.4, 0, 1)[..., None]
    albedo = albedo * (1 - 0.3 * warm) + albedo * np.array([1.18, 1.02, 0.86], np.float32) * 0.3 * warm
    albedo = albedo * (1 - 0.72 * crack[..., None]) + np.array([0.07, 0.06, 0.11], np.float32) * 0.72 * crack[..., None]
    edge = np.clip(1 - np.abs(small - 0.09) / 0.05, 0, 1) * np.clip(noise(20, 50, 44) + 0.2, 0, 1)
    albedo += (edge * np.clip(lit - 0.45, 0, 1))[..., None] * 0.35
    rough = 0.82 - 0.14 * np.clip(height - 0.6, 0, 1) + 0.12 * crack + 0.05 * noise(30, 30, 45)
    save(out, "gorge_rock", albedo, height, normal, rough)


def cedar_moss(out):
    rng = np.random.default_rng(110)
    # soft cushions of two sizes, without hard borders
    wx = noise(60, 60, 101) * 0.04
    wy = noise(60, 60, 103) * 0.04
    _, cid, coff = cells(5, 5, 111, wx, wy, jitter=1.0)
    _, mid, moff = cells(11, 11, 112, wx * 1.5, wy * 1.5, jitter=1.0)
    cushion = (np.clip(1 - np.hypot(coff[..., 0], coff[..., 1]) ** 2 / 0.75, 0, 1) * 0.65
               + np.clip(1 - np.hypot(moff[..., 0], moff[..., 1]) ** 2 / 0.7, 0, 1) * 0.35)
    cushion = ndi.gaussian_filter(cushion, 6, mode="wrap")
    # thousands of tiny star-shaped shoots piled on the cushions
    height = cushion * 0.55
    shade = np.zeros_like(height)
    for radius, count, lift in ((11, 9000, 0.12), (8, 16000, 0.11), (5, 14000, 0.09)):
        yy, xx = np.mgrid[-radius:radius + 1, -radius:radius + 1].astype(np.float32)
        dist, ang = np.hypot(xx, yy) / radius, np.arctan2(yy, xx)
        stars = [np.clip(1 - dist / (0.62 + 0.38 * np.cos((ang + k * 0.4) * 5) ** 2), 0, 1) ** 0.7
                 for k in range(4)]
        for _ in range(count):
            cx, cy = rng.integers(0, SIZE, 2)
            star = stars[rng.integers(4)]
            ix = np.ix_((np.arange(cy - radius, cy + radius + 1)) % SIZE,
                        (np.arange(cx - radius, cx + radius + 1)) % SIZE)
            top = cushion[cy, cx] * 0.55 + lift * (0.5 + rng.random()) * star + 0.05 * rng.random()
            old = height[ix]
            win = (star > 0.05) & (top > old)
            height[ix] = np.where(win, top, old)
            shade[ix] = np.where(win, rng.uniform(-1, 1), shade[ix])
    height = unit(height)
    normal = normal_of(ndi.gaussian_filter(height, 0.7, mode="wrap"), 11)
    lit = normal @ np.array([-0.55, 0.45, 0.70], np.float32)
    low = np.clip((ndi.gaussian_filter(height, 7, mode="wrap") - height) * 6, 0, 1)
    tone = 0.10 + 0.55 * height + 0.20 * (lit - 0.6) + 0.07 * shade + 0.12 * cushion - 0.20 * low
    albedo = ramp(np.clip(tone, 0, 1), [(0, "#0e1a12"), (0.22, "#1d3319"), (0.45, "#345122"),
                                        (0.66, "#566f27"), (0.83, "#82902f"), (1, "#bcb94f")])
    patch = np.clip(noise(170, 170, 132) * 1.5, -1, 1)[..., None]
    albedo = albedo * (1 + np.clip(patch, 0, 1) * np.array([0.16, 0.04, -0.14], np.float32)
                       + np.clip(-patch, 0, 1) * np.array([-0.18, -0.04, 0.10], np.float32))
    rough = 0.93 - 0.08 * np.clip(height - 0.7, 0, 1) + 0.04 * noise(20, 20, 133)
    save(out, "cedar_moss", albedo, height, normal, rough)


def detail(out, name, painting, repeat, strength, rough_mean, rough_spread, turn=0):
    """Fine grain to lay over the shared building atlas (triplanar, on top of its relief): a grey
    multiply map that keeps the vertex tints, and a normal plus roughness map, taken from a
    painting already in the repository."""
    src = Image.open(f"{ROOT}/painted/{painting}.png").convert("L").rotate(turn).resize((SIZE // repeat,) * 2, Image.LANCZOS)
    lum = np.tile(np.asarray(src, np.float32) / 255, (repeat, repeat))
    flat = lum - ndi.gaussian_filter(lum, 24, mode="wrap")
    flat = np.clip(flat / (flat.std() * 2.5), -1, 1)
    height = unit(ndi.gaussian_filter(flat, 1.0, mode="wrap"))
    normal = normal_of(height, strength)
    grey = np.clip(0.86 + 0.14 * flat, 0, 1)
    rough = rough_mean - rough_spread * (height - 0.5) * 2
    pack_detail(out, name, grey, normal, rough)


def pack_detail(out, name, grey, normal, rough):
    def img(rgb, a):
        return Image.fromarray((np.dstack([rgb, a]).clip(0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")

    img(np.dstack([grey] * 3), np.full_like(grey, 0.5)).save(f"{out}/{name}_detail_albedo.webp", quality=92, method=6, exact=True)
    img(normal * 0.5 + 0.5, rough).save(f"{out}/{name}_detail_normal_rough.webp", quality=92, alpha_quality=100, method=6, exact=True)


def wet_wood(out):
    """Vertical grain without plank joints (the models already have their planks), darker and
    glossier in the soaked streaks."""
    flat = np.clip(noise(4, 110, 201) * 0.6 + noise(2, 40, 202) * 0.35 + noise(14, 220, 203) * 0.35, -1, 1)
    height = unit(flat)
    soaked = np.clip(noise(90, 260, 204) * 1.6, 0, 1)
    grey = np.clip(0.88 + 0.12 * flat - 0.16 * soaked, 0, 1)
    rough = 0.62 - 0.3 * soaked - 0.08 * (height - 0.5) * 2
    pack_detail(out, "wet_wood", grey, normal_of(height, 7), rough)


def details(out):
    detail(out, "bark_grain", "surface_bark_cedar_muse", 1, 9, 0.88, 0.06, turn=90)  # lying logs
    wet_wood(out)
    detail(out, "reed", "surface_thatch_muse", 1, 9, 0.85, 0.08)


if __name__ == "__main__":
    gorge_rock(sys.argv[1])
    cedar_moss(sys.argv[1])
    details(sys.argv[1])
