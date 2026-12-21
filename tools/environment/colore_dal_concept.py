#!/usr/bin/env python3
"""Porta la base color di un prop verso il colore del concept, misurato sul render e non sulla texture.

Confronta il colore medio della sagoma nel render (render_confronto.py) con quello del soggetto nel ritaglio del
concept (fondo carta tolto per distanza dal colore degli angoli), in Lab, e applica alla texture lo spostamento di
L*, a*, b* e una scala della croma, con forza --forza. Stampa ΔE00 della sagoma prima e la correzione applicata.
Le ombre dipinte del concept abbassano un poco la sua L*: --forza-l separata (default 0.5) per non scurire troppo.

Uso: python colore_dal_concept.py --concept tavola.jpg --box x0,y0,x1,y1 --render render.png --bc T_X_BC.png
     [--out T_X_BC.png] [--forza 0.8] [--forza-l 0.5] [--solo-misura]
"""
import argparse, numpy as np
from PIL import Image
def lab(rgb):
    c = rgb / 255.0; lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ M.T / np.array([0.95047, 1.0, 1.08883]); f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def rgb(L):
    fy = (L[..., 0] + 16) / 116; fx = fy + L[..., 1] / 500; fz = fy - L[..., 2] / 200
    f = np.stack([fx, fy, fz], -1); xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    Mi = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]])
    lin = np.clip(xyz @ Mi.T, 0, 1); c = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.clip(c * 255, 0, 255)
def de00(l1, l2):
    L1, a1, b1 = l1; L2, a2, b2 = l2; C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2); Cm = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7))); a1p, a2p = a1 * (1 + G), a2 * (1 + G)
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2); h1, h2 = np.degrees(np.arctan2(b1, a1p)) % 360, np.degrees(np.arctan2(b2, a2p)) % 360
    dL, dC = L2 - L1, C2p - C1p; dh = h2 - h1; dh = dh - 360 if dh > 180 else dh + 360 if dh < -180 else dh
    dH = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2)); Lm, Cpm = (L1 + L2) / 2, (C1p + C2p) / 2
    hm = (h1 + h2) / 2 + (180 if abs(h1 - h2) > 180 else 0)
    T = 1 - 0.17 * np.cos(np.radians(hm - 30)) + 0.24 * np.cos(np.radians(2 * hm)) + 0.32 * np.cos(np.radians(3 * hm + 6)) - 0.2 * np.cos(np.radians(4 * hm - 63))
    SL = 1 + 0.015 * (Lm - 50) ** 2 / np.sqrt(20 + (Lm - 50) ** 2); SC = 1 + 0.045 * Cpm; SH = 1 + 0.015 * Cpm * T
    RT = -2 * np.sqrt(Cpm ** 7 / (Cpm ** 7 + 25 ** 7)) * np.sin(np.radians(60 * np.exp(-((hm - 275) / 25) ** 2)))
    return float(np.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH)))
def soggetto(img, soglia=22):
    a = np.asarray(img.convert("RGB"), np.float64); h, w = a.shape[:2]
    corners = np.concatenate([a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3), a[-6:, :6].reshape(-1, 3), a[-6:, -6:].reshape(-1, 3)])
    bg = np.median(corners, 0); m = np.linalg.norm(a - bg, axis=-1) > soglia
    return a[m]
ap = argparse.ArgumentParser(); ap.add_argument("--concept", required=True); ap.add_argument("--box", required=True)
ap.add_argument("--render", required=True); ap.add_argument("--bc"); ap.add_argument("--out")
ap.add_argument("--forza", type=float, default=0.8); ap.add_argument("--forza-l", type=float, default=0.5); ap.add_argument("--solo-misura", action="store_true")
a = ap.parse_args()
im = Image.open(a.concept); W, H = im.size; x0, y0, x1, y1 = [float(v) for v in a.box.split(",")]
ref = lab(soggetto(im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))))); ren = lab(soggetto(Image.open(a.render)))
mr, mn = ref.mean(0), ren.mean(0); cr, cn = np.hypot(*ref[:, 1:].T).mean(), np.hypot(*ren[:, 1:].T).mean()
print(f"concept Lab {mr.round(1)} croma {cr:.1f} | render Lab {mn.round(1)} croma {cn:.1f} | dE00 sagoma {de00(mr, mn):.1f}")
if a.solo_misura or not a.bc: raise SystemExit
bc = Image.open(a.bc); mode = bc.mode; arr = np.asarray(bc.convert("RGB"), np.float64); L = lab(arr)
dL = (mr[0] - mn[0]) * a.forza_l; k = 1 + (cr / max(cn, 1e-3) - 1) * a.forza
hue_r, hue_n = np.arctan2(mr[2], mr[1]), np.arctan2(mn[2], mn[1]); dh = (hue_r - hue_n) * a.forza
ca, sa = np.cos(dh), np.sin(dh); A, B = L[..., 1] * k, L[..., 2] * k
L[..., 0] += dL; L[..., 1], L[..., 2] = A * ca - B * sa, A * sa + B * ca
Image.fromarray(rgb(L).astype(np.uint8)).save(a.out or a.bc)
print(f"applicato: dL* {dL:+.1f}, croma x{k:.2f}, tinta {np.degrees(dh):+.1f} gradi")
