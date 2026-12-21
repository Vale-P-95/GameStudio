#!/usr/bin/env python3
"""Tiene il colore della base Hunyuan dove la proiezione dipinge un materiale diverso da quello della geometria.

Quando una ciocca, un nastro d'alghe o una frangia della mesh sta davanti a un punto in cui la vista dipinge altro
(il muso del cavallo, la pelle del viso, il fondo grigio), la proiezione stende su quella ciocca il colore sbagliato:
sembra un nastro trasparente. La base color cotta da Hunyuan, invece, sa di che materiale è ogni parte della mesh.
Questo script confronta texel per texel la proiezione con la base (entrambe sfocate di poco, per non reagire al
disegno fine) e, dove la differenza CIEDE2000 supera la soglia, torna alla base con un passaggio morbido.

Uso:
    python guard_projection.py --proj T_X_BC_proj.png --base T_X_BC_bake.png --out T_X_BC.png \
        [--soglia 22] [--morbido 8] [--blur 6] [--maschera guardia.png]

Con --fondo R,G,B c'e' un secondo controllo: tra le ciocche di capelli o i nastri d'alghe la vista lascia vedere il
fondo grigio, e la proiezione (spesso anche la base Hunyuan) lo stende sulle ciocche come striature grigie. I texel
vicini al colore del fondo (ΔE00 < --fondo-de) vengono riempiti con il colore dei texel vicini che non lo sono
(media normalizzata su --raggio px). Attenzione alle creature grigie come il fondo: guarda la maschera.

Stampa la quota di texel tornati alla base e riempiti. Osservazioni, non verdetti.
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter


def lab(rgb):
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def de2000(l1, l2):
    L1, a1, b1 = np.moveaxis(l1, -1, 0); L2, a2, b2 = np.moveaxis(l2, -1, 0)
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2); Cb = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p, h2p = np.degrees(np.arctan2(b1, a1p)) % 360, np.degrees(np.arctan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    dh = h2p - h1p; dh = np.where(dh > 180, dh - 360, np.where(dh < -180, dh + 360, dh)); dh = np.where(C1p * C2p == 0, 0, dh)
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    hs = h1p + h2p
    hbp = np.where(C1p * C2p == 0, hs, np.where(np.abs(h1p - h2p) <= 180, hs / 2, np.where(hs < 360, (hs + 360) / 2, (hs - 360) / 2)))
    T = 1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp)) + 0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.2 * np.cos(np.radians(4 * hbp - 63))
    SL = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2); SC = 1 + 0.045 * Cbp; SH = 1 + 0.015 * Cbp * T
    RT = -2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7)) * np.sin(np.radians(60 * np.exp(-(((hbp - 275) / 25) ** 2))))
    return np.sqrt((dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2 + RT * (dCp / SC) * (dHp / SH))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--proj", required=True); ap.add_argument("--base", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--soglia", type=float, default=22.0, help="ΔE00 tra proiezione e base oltre cui si torna alla base")
    ap.add_argument("--morbido", type=float, default=8.0, help="ampiezza del passaggio, in ΔE00")
    ap.add_argument("--blur", type=float, default=6.0, help="sfocatura (px) prima del confronto")
    ap.add_argument("--schiarite", type=float, default=None, metavar="dL",
                    help="modo ristretto: torna alla base solo dove la base e' scura (L* < --scuro: capelli, alghe, "
                         "zoccoli) e la proiezione e' piu' chiara di almeno dL e non piu' satura: riflessi dipinti e "
                         "fondo grigio finiti sulle ciocche sbagliate. Volto, pelle e vesti chiare restano proiettati")
    ap.add_argument("--scuro", type=float, default=40.0)
    ap.add_argument("--fondo", default=None, help="colore del fondo delle viste, es. 157,157,157")
    ap.add_argument("--fondo-de", type=float, default=7.0)
    ap.add_argument("--raggio", type=float, default=10.0)
    ap.add_argument("--maschera", default=None, help="scrive anche la maschera dei texel tornati alla base")
    a = ap.parse_args()
    P = Image.open(a.proj).convert("RGB"); Bimg = Image.open(a.base).convert("RGB").resize(P.size, Image.LANCZOS)
    pb = np.asarray(P.filter(ImageFilter.GaussianBlur(a.blur)), np.float64)
    bb = np.asarray(Bimg.filter(ImageFilter.GaussianBlur(a.blur)), np.float64)
    lb, lp = lab(bb), lab(pb)
    if a.schiarite is not None:
        cb, cp = np.hypot(lb[..., 1], lb[..., 2]), np.hypot(lp[..., 1], lp[..., 2])
        w = (np.clip((lp[..., 0] - lb[..., 0] - a.schiarite) / 6, 0, 1) * np.clip((a.scuro - lb[..., 0]) / 5, 0, 1)
             * np.clip((cb + 3 - cp) / 3, 0, 1))
    else:
        d = de2000(lb, lp)
        w = np.clip((d - a.soglia) / max(a.morbido, 1e-6), 0, 1)
    w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float64)[..., None] / 255
    out = np.asarray(P, np.float64) * (1 - w) + np.asarray(Bimg, np.float64) * w
    fill = np.zeros(out.shape[:2])
    if a.fondo:
        bg = np.array([float(x) for x in a.fondo.split(",")])
        d_bg = de2000(lab(out), np.broadcast_to(lab(bg[None, None, :]), out.shape))
        fill = np.clip((a.fondo_de + 2 - d_bg) / 4, 0, 1)
        fill = np.maximum(fill, np.asarray(Image.fromarray((fill * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), float) / 255)
        keep = 1 - fill
        r = max(1, int(a.raggio))

        def box(x, ax):                                  # media mobile di lato 2r+1 lungo un asse
            c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode="edge"), axis=ax)
            return (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)

        def blur(x):                                     # tre passate di box = quasi gaussiana
            for _ in range(3):
                x = box(box(x, 0), 1)
            return x
        den = blur(keep) + 1e-6
        near = np.stack([blur(out[..., c] * keep) / den for c in range(3)], -1)
        out = out * keep[..., None] + near * fill[..., None]
        print(f"texel color fondo riempiti dai vicini: {100 * (fill > 0.5).mean():.1f}%")
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(a.out)
    if a.maschera:
        Image.fromarray((np.maximum(w[..., 0], fill) * 255).astype(np.uint8)).save(a.maschera)
    print(f"texel tornati alla base: {100 * (w > 0.5).mean():.1f}% (soglia dE00 {a.soglia}, fondo UV compreso)")


if __name__ == "__main__":
    main()
