"""Tileable close-up detail maps for Wren's clothes, built from CC0 photo scans (Poly Haven, ambientCG).

  python tools/art/material_maker/garment_surfaces.py <work_dir> [names]

The base colour stays the one of the model. For each name two 1024 maps are written:
  <name>_normali.png   OpenGL normals, broad slopes removed
  <name>_dettaglio.png R = neutral colour multiplier (value / 128), G = roughness, B = fine occlusion
U is the weft, V the warp. TILE_CM gives the real side of each tile. Needs numpy, Pillow.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interior_surfaces as mm  # noqa: E402
import photo_surfaces as ps  # noqa: E402

SIZE = 1024


def high_pass(c, sigma_cm, tile_cm):
    return c - ps.blurred(c, sigma_cm / tile_cm)


def detail(m, tile_cm, rough, sigma_cm=0.5, gain=1.0, normal_gain=1.0):
    """Pack the maps of a tileable cut into (normals, detail)."""
    lum = m["albedo"].mean(-1)
    mult = lum / np.maximum(ps.blurred(lum, sigma_cm / tile_cm), 0.02)
    mult = np.clip(1 + (mult - 1) * gain, 0.4, 1.6)
    mult /= mult.mean()
    n = m["normal"] * 2 - 1
    x = high_pass(n[..., 0], sigma_cm, tile_cm) * normal_gain
    y = high_pass(n[..., 1], sigma_cm, tile_cm) * normal_gain
    z = np.sqrt(np.clip(1 - x * x - y * y, 0.05, 1))
    normal = ps.renormal(np.stack([x, y, z], -1).astype(np.float32) * 0.5 + 0.5)
    r = m.get("rough", np.full(lum.shape, rough, np.float32))
    r = np.clip(rough + high_pass(r, sigma_cm, tile_cm), 0.05, 1)
    ao = np.clip(1 + np.minimum(high_pass(m["ao"], sigma_cm, tile_cm), 0), 0, 1)
    return normal, np.stack([np.clip(mult * 128 / 255, 0, 1), r, ao], -1)


def cut(maps, scan_cm, tile_cm, x, y):
    """Tileable square of tile_cm out of a scan scan_cm wide; x, y as fractions of the scan."""
    h, w = maps["albedo"].shape[:2]
    return ps.square(maps, int(x * w), int(y * h), int(round(w * tile_cm / scan_cm)), SIZE)


def cuoio_giacca(cache):
    s = ps.scan(cache, "fabric_leather_02")                    # 50 cm, worn tan hide; seam at x = 0.39
    return detail(cut(s, 50.0, 12.0, 0.45, 0.53), 12.0, 0.55, gain=0.55)


def lana_farsetto(cache):
    s = ps.scan(cache, "caban")                                # 27.4 cm, felted wool
    return detail(cut(s, 27.4, 8.0, 0.2, 0.2), 8.0, 0.88, sigma_cm=0.35, gain=1.5, normal_gain=1.3)


def cuoio_bracciale(cache):
    m = ps.ambient(cache, "Leather030")                        # grain
    crack = ps.ambient(cache, "Leather033A")                   # crazed surface
    side = int(m["albedo"].shape[0] * 0.8)
    m = ps.square(m, 0, 0, side, SIZE)
    lum = ps.square(crack, 0, 0, side, SIZE)["albedo"].mean(-1, keepdims=True)
    m["albedo"] = np.clip(m["albedo"] * (1 + (lum / lum.mean() - 1) * 0.45), 0, 1)
    return detail(m, 12.0, 0.48)


def cuoio_stivali(cache):
    s = ps.scan(cache, "fabric_leather_01")                    # 40 cm, soft hide; seam at x = 0.22
    return detail(cut(s, 40.0, 12.0, 0.5, 0.4), 12.0, 0.6)


def lino_camicia(cache):
    s = ps.scan(cache, "rough_linen")                          # 27 cm, plain weave with slubs
    return detail(cut(s, 27.0, 5.0, 0.3, 0.3), 5.0, 0.9, sigma_cm=0.3, gain=1.4, normal_gain=1.2)


def lana_calzoni(cache):
    s = ps.scan(cache, "denim_fabric_03")                      # 27 cm, twill weave
    return detail(cut(s, 27.1, 8.0, 0.3, 0.3), 8.0, 0.92, sigma_cm=0.35)


def made(name, rough):
    def recipe(cache):
        work = os.path.dirname(cache)
        load = lambda k, mode: np.asarray(
            Image.open(os.path.join(work, "wren_%s_%s.png" % (name, k))).convert(mode), np.float32) / 255.0
        orm = load("orm", "RGB")
        m = {"albedo": load("albedo", "RGB"), "normal": load("normal", "RGB"), "ao": orm[..., 0], "rough": orm[..., 1]}
        return detail(ps.each(m, lambda a: ps.resize(a, SIZE, SIZE)), 2.0, rough, normal_gain=0.75)
    return recipe


# Twisted cords have no usable scan: one Material Maker shader makes both (U along the cord, V around it).
TWIST = mm.COMMON + """
// x: ply profile 0..1, y: fibres of that ply
vec2 tw_(vec2 uv, float plies, float turns, float s) {
    float wob = (nz_f(uv, vec2(9.0, 3.0), 3, s) - 0.5) * 0.12;
    float p = fract(uv.x * turns + uv.y * plies + wob);
    float prof = pow(max(1.0 - pow(2.0 * p - 1.0, 2.0), 0.0), 0.5);
    vec2 f = vec2(uv.x * 3.0 - uv.y + wob * 0.1, uv.y);
    float fib = nz_f(f, vec2(12.0, 150.0), 3, s + 5.0);
    return vec2(prof, fib);
}
float twc_h(vec2 uv, float wear, float s) { vec2 t = tw_(uv, 2.0, 6.0, s);
    float fuzz = nz_f(uv, vec2(260.0), 2, s + 9.0);
    return t.x * 0.8 + (t.y - 0.5) * 0.1 + (fuzz - 0.5) * 0.06 * (0.3 + wear); }
vec3 twc_c(vec2 uv, float wear, float s) { vec2 t = tw_(uv, 2.0, 6.0, s);
    float v = 0.34 + 0.2 * t.x + (t.y - 0.5) * 0.3 + (nz_f(uv, vec2(30.0), 3, s + 3.0) - 0.5) * 0.12;
    return vec3(v * 1.08, v * 0.93, v * 0.72); }
float twc_r(vec2 uv, float wear, float s) { return 0.75 - 0.1 * wear * tw_(uv, 2.0, 6.0, s).x; }
float twt_h(vec2 uv, float wear, float s) { vec2 t = tw_(uv, 3.0, 9.0, s);
    return t.x * 0.8 + (t.y - 0.5) * 0.05; }
vec3 twt_c(vec2 uv, float wear, float s) { vec2 t = tw_(uv, 3.0, 9.0, s);
    float v = 0.45 + 0.14 * t.x + (t.y - 0.5) * 0.16 + (nz_f(uv, vec2(24.0), 3, s + 3.0) - 0.5) * 0.14;
    return vec3(v * 1.06, v * 0.92, v * 0.7); }
float twt_r(vec2 uv, float wear, float s) { return 0.5 - 0.14 * wear * tw_(uv, 3.0, 9.0, s).x; }
"""
# glsl, prefix, relief (m), wear, seed, tile (m), export size, mask
MADE = {"wren_cordino": (TWIST, "twc", 0.0016, 0.5, 11, 0.02, 2048, None),
        "wren_filo": (TWIST, "twt", 0.0006, 0.5, 23, 0.02, 2048, None)}

RECIPES = {"cuoio_giacca": cuoio_giacca, "lana_farsetto": lana_farsetto, "cuoio_bracciale": cuoio_bracciale,
           "cuoio_stivali": cuoio_stivali, "lino_camicia": lino_camicia, "lana_calzoni": lana_calzoni,
           "cordino": made("cordino", 0.75), "filo_cerato": made("filo", 0.45)}
TILE_CM = {"cuoio_giacca": 12.0, "lana_farsetto": 8.0, "cuoio_bracciale": 12.0, "cuoio_stivali": 12.0,
           "lino_camicia": 5.0, "lana_calzoni": 8.0, "cordino": 2.0, "filo_cerato": 2.0}


def make_cords(work, godot, mm_dir):
    mm.SPECS.update(MADE)
    sys.argv = ["interior_surfaces", work, "--godot", godot, "--mm", mm_dir] + list(MADE)
    mm.main()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("names", nargs="*", default=list(RECIPES))
    ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    ap.add_argument("--mm", help="Material Maker folder: re-make the two cords with it first")
    a = ap.parse_args()
    if a.mm:
        make_cords(a.work, a.godot, a.mm)
    cache = os.path.join(a.work, "scans")
    os.makedirs(cache, exist_ok=True)
    u8 = lambda v: Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8))
    for name in a.names or RECIPES:
        normal, packed = RECIPES[name](cache)
        u8(normal).save(os.path.join(a.work, name + "_normali.png"))
        u8(packed).save(os.path.join(a.work, name + "_dettaglio.png"))
        print(name, "normal std", (normal.std((0, 1))[:2] * 255).round(1), "rough", packed[..., 1].mean().round(2), flush=True)


if __name__ == "__main__":
    main()
