"""Dye Wren's cloth for the bound-coat variants (design section 6: water, fever, cold).
Usage: python3 wren_outfit_variants.py <T_Wren_BC.png> <out_dir>

The body texture is one atlas, so the cloth is found by colour: undyed linen and
wool are light and barely saturated (value > 0.45, saturation < 0.30). Skin (pinker:
hue under ~24 degrees), leather, hair and metal fall outside that range and stay as they are.
Each variant keeps the linen's shading (its value) and gives it a new hue and saturation."""
import sys, os
import numpy as np
from PIL import Image

VARIANTS = {
    # oilcloth: waxed ochre-olive, a little darker
    'water': {'hue': 50 / 360, 'sat': 0.45, 'val': 0.70},
    # dyed with fever bark: rust brown
    'fever': {'hue': 14 / 360, 'sat': 0.62, 'val': 0.62},
    # felted wool: cold blue-grey
    'cold': {'hue': 214 / 360, 'sat': 0.28, 'val': 0.72},
}

def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    d = np.maximum(mx - mn, 1e-6)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return h, s, mx

def hsv_to_rgb(h, s, v):
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    out = np.zeros(v.shape + (3,), np.float32)
    for k, (r, g, b) in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
        m = i == k
        out[m] = np.stack([r[m], g[m], b[m]], -1) if np.ndim(r) else (r, g, b)
    return out

def main(src, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    a = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255.0
    hue, s, v = rgb_to_hsv(a)
    # soft mask: full inside the linen range, fading over a small margin
    m = np.clip((0.30 - s) / 0.08, 0, 1) * np.clip((v - 0.45) / 0.10, 0, 1)
    # skin is pinker (hue under ~24 deg) than linen: keep it unless it is nearly grey
    warm_linen = np.clip((hue * 360 - 20) / 6, 0, 1) * np.clip((70 - hue * 360) / 10, 0, 1)
    m *= np.maximum(warm_linen, np.clip((0.08 - s) / 0.04, 0, 1))
    print('cloth share', float((m > 0.5).mean()))
    for name, c in VARIANTS.items():
        h = np.full(v.shape, c['hue'], np.float32)
        dyed = hsv_to_rgb(h, np.full(v.shape, c['sat'], np.float32), v * c['val'])
        res = a * (1 - m[..., None]) + dyed * m[..., None]
        path = os.path.join(out_dir, f'T_Wren_BC_{name}.png')
        Image.fromarray((np.clip(res, 0, 1) * 255).astype(np.uint8)).save(path)
        print('wrote', path)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
