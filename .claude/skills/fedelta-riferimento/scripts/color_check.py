#!/usr/bin/env python3
"""Confronta i colori di un render della creatura con il concept Higgsfield, zona per zona.

Uso:
    python color_check.py --ref concept.png --render render.png \
        --zone volto=0.42,0.08,0.58,0.22 --zone pelo=0.30,0.30,0.70,0.55 [--zone ...] \
        [--render-zone volto=...] [--out confronto.md]

Le zone sono rettangoli in frazioni dell'immagine (x0,y0,x1,y1, origine in alto a sinistra). Se il render ha
un'inquadratura diversa dal concept, dai le stesse zone anche con --render-zone. Senza zone, confronta il colore medio
della sagoma intera (pixel lontani dal colore degli angoli).

Per ogni zona stampa il colore medio dei due, la differenza CIEDE2000 (ΔE00), la differenza di luminosità (ΔL*) e
di saturazione (ΔC*), e il guadagno per canale che porterebbe il render sul concept. Sono osservazioni: la soglia di
accettazione sta nello standard (design/art/standard-qualita-creature-3d.md), non nello script.
"""
import argparse
import math
import sys

import numpy as np
from PIL import Image


def srgb_to_lab(rgb):
    c = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = m @ lin / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def ciede2000(l1, l2):
    L1, a1, b1 = l1
    L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0:
        dhp = 0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    else:
        dhp = h2p - h1p - 360 if h2p > h1p else h2p - h1p + 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbp = (h1p + h2p) / 2
    else:
        hbp = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hbp - 30)) + 0.24 * math.cos(math.radians(2 * hbp))
         + 0.32 * math.cos(math.radians(3 * hbp + 6)) - 0.20 * math.cos(math.radians(4 * hbp - 63)))
    dth = 30 * math.exp(-(((hbp - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / math.sqrt(20 + (Lbp - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * T
    Rt = -math.sin(math.radians(2 * dth)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))


def parse_zone(s):
    name, _, box = s.partition("=")
    vals = [float(v) for v in box.split(",")]
    if len(vals) != 4:
        raise argparse.ArgumentTypeError(f"zona non valida: {s}")
    return name, vals


def mean_color(arr, box=None):
    h, w, _ = arr.shape
    if box:
        x0, y0, x1, y1 = box
        sub = arr[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3)
        return sub.mean(axis=0) if len(sub) else None
    k = max(4, min(h, w) // 40)
    corners = np.concatenate([arr[:k, :k].reshape(-1, 3), arr[:k, -k:].reshape(-1, 3),
                              arr[-k:, :k].reshape(-1, 3), arr[-k:, -k:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    flat = arr.reshape(-1, 3).astype(np.float64)
    fg = flat[np.sqrt(((flat - bg) ** 2).sum(axis=1)) > 28]
    if len(fg) == 0:
        sys.exit("Nessun pixel di figura trovato: indica le zone.")
    return fg.mean(axis=0)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # console Windows (cp1252) non stampa Δ
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--render", required=True)
    ap.add_argument("--zone", action="append", type=parse_zone, default=[])
    ap.add_argument("--render-zone", action="append", type=parse_zone, default=[])
    ap.add_argument("--out", default=None, help="scrive anche la tabella in Markdown")
    a = ap.parse_args()

    ref = np.asarray(Image.open(a.ref).convert("RGB")).astype(np.float64)
    ren = np.asarray(Image.open(a.render).convert("RGB")).astype(np.float64)
    rz = dict(a.render_zone)
    zones = a.zone or [("sagoma", None)]
    rows = ["| Zona | Concept RGB | Render RGB | ΔE00 | ΔL* | ΔC* | Guadagno R,G,B |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, box in zones:
        c_ref = mean_color(ref, box)
        c_ren = mean_color(ren, rz.get(name, box))
        if c_ref is None or c_ren is None:
            rows.append(f"| {name} | NON VALUTATO: zona vuota in {'concept' if c_ref is None else 'render'} | | | | | |")
            continue
        l_ref, l_ren = srgb_to_lab(c_ref), srgb_to_lab(c_ren)
        de = ciede2000(l_ref, l_ren)
        dl = l_ren[0] - l_ref[0]
        dc = math.hypot(l_ren[1], l_ren[2]) - math.hypot(l_ref[1], l_ref[2])
        gain = [r / max(s, 1.0) for r, s in zip(c_ref, c_ren)]
        rows.append(f"| {name} | {', '.join(str(int(round(v))) for v in c_ref)} | "
                    f"{', '.join(str(int(round(v))) for v in c_ren)} | {de:.1f} | {dl:+.1f} | {dc:+.1f} | "
                    f"{', '.join(f'{g:.2f}' for g in gain)} |")
    table = "\n".join(rows)
    print(table)
    print("ΔL* negativo = render più scuro; ΔC* negativo = render meno saturo del concept.")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(f"Confronto colori: `{a.ref}` contro `{a.render}`\n\n{table}\n")


if __name__ == "__main__":
    main()
