"""ORM and fine grain for the shared building atlas (hp_house_kit layout, see
tools/blender/hollow_plains_house_atlas.py).

ORM: red = occlusion (joints, cracks, cavities), green = roughness (per material, with wear on
raised edges and dull crevices), blue = metallic (iron only). Derived from the atlas itself, so it
lines up with every model that already uses it, with no UV or mesh change.

Also writes a small tileable grain (albedo and normal) for the triplanar detail layer of
StandardMaterial3D, so surfaces keep texture when seen from close up.

Also writes hp_house_kit_relief.png, a cleaner normal atlas (see relief()).

Usage: python tools/art/material_maker/atlas_orm.py <kit_albedo.png> <out_dir>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SIZE = 2048
DETAIL_WEIGHT = 0.3
# Regions of the 4096 atlas as (x0, y0, x1, y1): base roughness, roughness spread, cavity depth,
# edge polish (roughness lost on raised edges), metallic.
REGIONS = {
    "wood":       ((0, 0, 4096, 1024), 0.70, 0.14, 0.55, 0.22, 0.0),
    "stone":      ((0, 1024, 4096, 2048), 0.86, 0.10, 0.65, 0.14, 0.0),
    "plaster":    ((0, 2048, 2048, 3072), 0.92, 0.05, 0.35, 0.04, 0.0),
    "turf":       ((2048, 2048, 4096, 3072), 0.95, 0.04, 0.60, 0.00, 0.0),
    "thatch":     ((0, 3072, 2048, 4096), 0.90, 0.08, 0.70, 0.08, 0.0),
    "log_ends":   ((2048, 3072, 3072, 3584), 0.82, 0.08, 0.45, 0.10, 0.0),
    "terracotta": ((3072, 3072, 3584, 3584), 0.66, 0.16, 0.35, 0.15, 0.0),
    "wicker":     ((3584, 3072, 4096, 3584), 0.72, 0.12, 0.70, 0.18, 0.0),
    "iron":       ((2048, 3584, 2560, 4096), 0.48, 0.20, 0.35, 0.25, 0.85),
    "dark":       ((2560, 3584, 3072, 4096), 0.90, 0.02, 0.00, 0.00, 0.0),
    "blades":     ((3072, 3584, 3584, 4096), 0.85, 0.05, 0.20, 0.00, 0.0),
    "glass":      ((3584, 3584, 4096, 4096), 0.18, 0.08, 0.00, 0.00, 0.0),
}


def noise(shape, cell, seed):
    rng = np.random.default_rng(seed)
    grid = rng.random((shape[0] // cell + 4, shape[1] // cell + 4)).astype(np.float32)
    return np.clip(ndi.zoom(grid, cell, order=3)[: shape[0], : shape[1]], 0, 1)


def unit(a):
    lo, hi = np.percentile(a[::3, ::3], (2, 98))
    return np.clip((a - lo) / max(hi - lo, 1e-5), 0, 1)


def orm(albedo, normal):
    size = (SIZE, SIZE)
    lum = np.asarray(albedo.convert("L").resize(size, Image.LANCZOS), np.float32) / 255
    nrm = np.asarray(normal.convert("RGB").resize(size, Image.LANCZOS), np.float32) / 127.5 - 1
    out = np.zeros((SIZE, SIZE, 3), np.float32)
    for seed, (box, rough, spread, depth, polish, metal) in enumerate(REGIONS.values()):
        x0, y0, x1, y1 = (v * SIZE // 4096 for v in box)
        lum_r, nrm_r = lum[y0:y1, x0:x1], nrm[y0:y1, x0:x1]
        # curvature of the relief: positive on raised edges, negative in creases (OpenGL normals)
        curve = np.gradient(ndi.gaussian_filter(nrm_r[..., 0], 1.5), axis=1)
        curve -= np.gradient(ndi.gaussian_filter(nrm_r[..., 1], 1.5), axis=0)
        edge = unit(np.clip(curve, 0, None))
        dark = sum(np.clip(ndi.gaussian_filter(lum_r, s) - lum_r, 0, None) for s in (4, 14)) / 2
        cavity = np.maximum(unit(dark), unit(np.clip(-curve, 0, None)) * 0.8)
        patches = noise(lum_r.shape, 96, seed) * 0.65 + noise(lum_r.shape, 12, seed + 50) * 0.35
        r = rough + spread * (patches - 0.5) * 2 + 0.12 * cavity - polish * edge
        out[y0:y1, x0:x1, 0] = 1 - depth * cavity ** 1.3
        out[y0:y1, x0:x1, 1] = np.clip(r, 0.08, 1)
        out[y0:y1, x0:x1, 2] = metal
    return Image.fromarray((out * 255).astype(np.uint8))


# Relief strength per region. The first normal atlas took its height straight from the painting's
# brightness, so brush strokes and colour patches became lumps; here only joints, cracks and grain
# make relief.
RELIEF = {"wood": 2.6, "stone": 2.4, "plaster": 0.7, "turf": 2.2, "thatch": 2.8, "log_ends": 1.6,
          "terracotta": 0.8, "wicker": 2.6, "iron": 1.0, "dark": 0.0, "blades": 0.8, "glass": 0.0}


def relief(albedo):
    """Clean normal map (OpenGL) of the atlas, one region at a time."""
    lum = np.asarray(albedo.convert("L").resize((SIZE, SIZE), Image.LANCZOS), np.float32) / 255
    out = np.zeros((SIZE, SIZE, 3), np.float32)
    out[..., 2] = 1
    for name, (box, *_) in REGIONS.items():
        x0, y0, x1, y1 = (v * SIZE // 4096 for v in box)
        part = lum[y0:y1, x0:x1]
        # thin dark lines (joints, cracks, gaps) sink; broad colour changes are ignored
        base = ndi.gaussian_filter(part, 6)
        groove = np.clip(base - ndi.gaussian_filter(part, 0.8) - 0.015, 0, None)
        fine = ndi.gaussian_filter(part, 0.8) - ndi.gaussian_filter(part, 2.5)
        height = -ndi.gaussian_filter(groove, 0.8) + 0.25 * fine
        gy, gx = np.gradient(height)
        n = np.stack([-gx, gy, np.ones_like(gx) / max(RELIEF[name] * 6, 1e-3)], -1)
        out[y0:y1, x0:x1] = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return Image.fromarray(((out * 0.5 + 0.5) * 255).astype(np.uint8))


def grain(size=512):
    """Tileable fine grain: near-white albedo speckle and the matching normal map."""
    rng = np.random.default_rng(7)
    height = sum(ndi.gaussian_filter(rng.random((size, size)), s, mode="wrap") * w
                 for s, w in ((0.8, 0.5), (2.5, 1.6), (9, 5.0)))
    height = (height - height.mean()) / height.std()
    albedo = np.clip(0.93 + 0.045 * height, 0, 1)
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.32
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.32
    n = np.stack([-dx, dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # alpha is the weight of the detail layer: Godot mixes the detail normal in place of the base
    # normal by this amount, so it stays low and the relief of the atlas survives
    tint = np.dstack([albedo, albedo, albedo, np.full_like(albedo, DETAIL_WEIGHT)])
    return (Image.fromarray((tint * 255).astype(np.uint8), "RGBA"),
            Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)))


def main():
    albedo, out = sys.argv[1:3]
    clean = relief(Image.open(albedo))
    clean.save(f"{out}/hp_house_kit_relief.png")
    orm(Image.open(albedo), clean).save(f"{out}/hp_house_kit_orm.png")
    tint, bumps = grain()
    tint.save(f"{out}/hp_grain_albedo.png")
    bumps.save(f"{out}/hp_grain_normal.png")


if __name__ == "__main__":
    main()
