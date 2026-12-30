"""Pianta dall'alto del porto, ricavata dalla stessa geometria del gioco: guida per il disegno della
mappa e controllo che il disegno finito cada sui luoghi giusti.
    python3 tools/mappa_porto/pianta.py guida.png              la guida, senza scritte
    python3 tools/mappa_porto/pianta.py controllo.png DISEGNO  contorni e luoghi sopra il disegno
Inquadratura (RECT) in metri del gioco: x a est, z verso il basso della pagina, nord in alto.
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RECT = (-62.0, -72.0, 160.0, 90.0)  # x, z, larghezza, altezza: la stessa di harbour_chart.json
PX = 12
W, H = int(RECT[2] * PX), int(RECT[3] * PX)
COLORI = {"legno": (150, 105, 65), "roccia": (150, 142, 128), "muro": (205, 190, 165), "piano": (214, 200, 170),
          "tetto": (96, 112, 135), "aiuola": (110, 140, 70), "sabbia": (232, 210, 150), "vela": (240, 235, 220)}
MARE = (120, 165, 175)

def su(x, z):
    return ((x - RECT[0]) * PX, (z - RECT[1]) * PX)

def facce(p):
    if "scatola" in p:
        a, y0, c, b, y1, d = p["scatola"]
        return [([su(a, c), su(b, c), su(b, d), su(a, d)], y1)]
    v = np.array(p["vertici"]).reshape(-1, 3)
    f = np.array(p["facce"]).reshape(-1, 3)
    return [([su(*v[i][[0, 2]]) for i in t], v[t][:, 1].mean()) for t in f]

def pianta():
    d = json.load(open("src/levels/narrows_porto/data/zone_grigio.json"))
    pezzi = [(h, c, p["materiale"]) for p in d["pezzi"] if p.get("materiale") in COLORI for c, h in facce(p)]
    pezzi.sort(key=lambda t: t[0])
    im = Image.new("RGB", (W, H), MARE); al = Image.new("F", (W, H), -1.0)
    di, da = ImageDraw.Draw(im), ImageDraw.Draw(al)
    for h, c, m in pezzi:
        if h < -0.3:
            continue
        k = 0.72 + 0.28 * min(max(h, 0) / 26.0, 1) if m in ("roccia", "piano") else 1.0
        di.polygon(c, fill=tuple(int(x * k) for x in COLORI[m])); da.polygon(c, fill=float(h))
    a = np.array(al); ombra = np.zeros_like(a)
    for n in range(1, 26, 2):  # ombra portata, sole da nord-ovest
        s = np.roll(np.roll(a, n, 0), n, 1)
        ombra = np.maximum(ombra, (s - a > n / PX * 1.6) * 1.0)
    gx, gz = np.gradient(a)
    bordo = np.clip(np.hypot(gx, gz) / 2.0, 0, 1)
    b = np.array(im).astype(float) * (1 - 0.35 * ombra[..., None]) * (1 - 0.45 * bordo[..., None])
    return d, Image.fromarray(b.astype("uint8")), bordo

if __name__ == "__main__":
    d, im, bordo = pianta()
    if len(sys.argv) > 2:
        sotto = Image.open(sys.argv[2]).convert("RGB").resize((W, H))
        m = Image.fromarray((np.clip(bordo * 3, 0, 1) * 255).astype("uint8"))
        sotto.paste((230, 30, 30), mask=m); im = sotto
        dr = ImageDraw.Draw(im)
        for n, l in d["luoghi"].items():
            x, y = su(l["punto"][0], l["punto"][2])
            dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(20, 60, 220), outline="white"); dr.text((x + 9, y - 6), n, fill=(10, 20, 90))
    im.save(sys.argv[1])
