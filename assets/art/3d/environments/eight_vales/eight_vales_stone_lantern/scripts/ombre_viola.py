"""Le ombre dipinte in blu-viola della tavola, cotte da Hunyuan sotto i massi, tornano al grigio-blu scuro della pietra.

Nella base color i texel con tinta viola (a* > --a, b* < --b in Lab) prendono la tinta media dei texel di pietra
non viola, mantenendo la loro luminosita'; il passaggio e' sfumato sul bordo. Correzione uniforme, nessun pennello.
Uso: python ombre_viola.py --bc T_X_BC.png [--a 8] [--b -8]
"""
import argparse, numpy as np
from PIL import Image, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument("--bc", required=True); ap.add_argument("--a", type=float, default=8); ap.add_argument("--b", type=float, default=-8)
a = ap.parse_args()
im = Image.open(a.bc).convert("RGB"); rgb = np.asarray(im).astype(np.float32) / 255
def to_lab(c):
    l = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = l @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def to_rgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1); xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.9505, 1.0, 1.089])
    Mi = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    l = np.clip(xyz @ Mi.T, 0, 1); return np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055)
lab = to_lab(rgb)
viola = (lab[..., 1] > a.a) & (lab[..., 2] < a.b)
pietra = (~viola) & (lab[..., 2] < 0) & (np.hypot(lab[..., 1], lab[..., 2]) < 25)
ta, tb = np.median(lab[..., 1][pietra]), np.median(lab[..., 2][pietra])
m = np.asarray(Image.fromarray((viola * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
new = lab.copy(); new[..., 1] = ta; new[..., 2] = tb
out = lab * (1 - m) + new * m
Image.fromarray((to_rgb(out) * 255).round().astype(np.uint8)).save(a.bc)
print("RESULT", {"viola_pct": round(float(viola.mean() * 100), 2), "tinta_pietra": [round(float(ta), 1), round(float(tb), 1)]})
