"""tavola_scheletro_componi.py: compone la tavola dello scheletro dai file di tavola_scheletro.py.

Uso: tavola_scheletro_componi.py cartella uscita.jpg [note.txt]
"""

import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

dove, esce = sys.argv[1:3]
D = json.load(open(f"{dove}/scheletro.json"))
F = lambda k, b="": ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf", k)
SFONDO, CHIARO, GRIGIO = (24, 25, 28), (236, 236, 238), (160, 164, 172)
COLORI = {"principali": (104, 190, 255), "dita": (201, 150, 255), "aiuti": (255, 170, 70), "stoffa": (110, 220, 140)}


def gruppo(n):
    if n == "root":
        return None
    if any(k in n for k in ("jacket", "borsa", "pendente")):
        return "stoffa"
    if any(k in n for k in ("f_", "thumb")):
        return "dita"
    if ".tw" in n or any(k in n for k in ("elbow", "knee", "deltoid", "glute")):
        return "aiuti"
    return "principali"


def vista(nome, solo=None):
    im = Image.open(f"{dove}/{nome}.png").convert("RGBA")
    sf = Image.new("RGBA", im.size, (*SFONDO, 255))
    im = Image.blend(sf, Image.alpha_composite(sf, im), 0.62)
    A = 3
    st = Image.new("RGBA", (im.width * A, im.height * A), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    mano = nome.startswith("mano")
    voci = [(n, *v) for n, v in D[nome].items() if gruppo(n) and (solo is None or solo(n))]
    # prima stoffe e aiuti, poi le ossa principali; dentro ogni gruppo dal piu' lontano al piu' vicino
    ordine = {"stoffa": 0, "principali": 1, "dita": 1, "aiuti": 2}
    voci.sort(key=lambda v: (ordine[gruppo(v[0])], v[1][2] + v[2][2]))
    for n, h, t in voci:
        g = gruppo(n)
        c = COLORI[g]
        p, q = np.array(h[:2]) * A, np.array(t[:2]) * A
        L = np.linalg.norm(q - p)
        u = (q - p) / max(L, 1e-6)
        v = np.array([-u[1], u[0]])
        w = A * {"principali": 11, "dita": 9 if mano else 3, "aiuti": 4, "stoffa": 5}[g]
        w = min(w, L * 0.25)
        m = p + u * min(L * 0.18, 26 * A)
        d.polygon([tuple(x) for x in (p, m + v * w, q, m - v * w)], fill=(*c, 150 if g != "aiuti" else 210), outline=(*c, 255), width=A * 2)
        r = A * {"principali": 8, "dita": 9 if mano else 3, "aiuti": 4, "stoffa": 5}[g]
        d.ellipse([*(p - r), *(p + r)], fill=(255, 255, 255, 255), outline=(*c, 255), width=A * 2)
    st = st.resize(im.size, Image.LANCZOS)
    return Image.alpha_composite(im, st).convert("RGB")


lato_sx = lambda n: not n.endswith(".R") and ".SR" not in n and ".FR" not in n and "borsa" not in n
mano_sx = lambda n: n.endswith(".L") and any(k in n for k in ("hand", "f_", "thumb")) or n == "DEF-forearm.L"
M, T = 40, 150
W = M * 5 + 1120 + 760 + 1120 + 760
tav = Image.new("RGB", (W, T + 1800 + 60 + 640), SFONDO)
d = ImageDraw.Draw(tav)
d.text((M, 34), "Wren: scheletro ricavato dal modello", font=F(52, "-Bold"), fill=CHIARO)
x = M
for nome, titolo, solo in (("fronte", "Fronte", None), ("lato", "Lato sinistro", lato_sx), ("retro", "Retro", None)):
    v = vista(nome, solo)
    tav.paste(v, (x, T))
    d.text((x + 16, T + 10), titolo, font=F(34, "-Bold"), fill=CHIARO)
    if nome == "fronte":
        for et, osso, lato in (("spalla", "DEF-upper_arm.L", 1), ("gomito", "DEF-forearm.L", 1), ("polso", "DEF-hand.L", 1), ("anca", "DEF-thigh.L", 1), ("ginocchio", "DEF-shin.L", 1), ("caviglia", "DEF-foot.L", 1)):
            p = D["fronte"][osso][0]
            X, dy = {"spalla": (940, 40), "gomito": (960, 60), "polso": (1000, 80), "anca": (470, -90)}.get(et, (940, 0))
            Y = p[1] - dy
            if et == "anca":
                d.line([(x + p[0], T + p[1]), (x + X + 60, T + Y)], fill=GRIGIO, width=2)
                d.text((x + X, T + Y), et, font=F(26), fill=CHIARO)
                continue
            d.line([(x + p[0] + 10, T + p[1]), (x + X - 8, T + Y + 16)], fill=GRIGIO, width=2)
            d.text((x + X, T + Y), et, font=F(26), fill=CHIARO)
    x += v.width + M
for i, (nome, titolo) in enumerate((("mano_palmo", "Mano, palmo"), ("mano_lato", "Mano, dorso"))):
    v = vista(nome, mano_sx)
    y = T + i * 920
    tav.paste(v, (x, y))
    d.text((x + 16, y + 10), titolo, font=F(30, "-Bold"), fill=CHIARO)
y = T + 1800 + 40
xx = M
for g, t in (("principali", "Ossa principali (23)"), ("dita", "Dita (30)"), ("aiuti", "Ossa d'aiuto (32): torsione e pieghe"), ("stoffa", "Giacca, borsa e pendenti (13)")):
    n = sum(gruppo(k) == g for k in D["fronte"])
    t = t[: t.index("(") + 1] + str(n) + t[t.index(")") :]
    d.rectangle([xx, y + 6, xx + 30, y + 36], fill=COLORI[g])
    d.text((xx + 44, y), t, font=F(30), fill=CHIARO)
    xx += 44 + int(d.textlength(t, font=F(30))) + 60
y += 80
d.text((M, y), "Centimetri fra la giuntura e la superficie, vestiti compresi (braccio e gamba sinistri)", font=F(30, "-Bold"), fill=CHIARO)
y += 56
col = [M, 360, 560, 760, 960]
for c, t in zip(col, ("", "davanti", "dietro", "esterno", "interno")):
    d.text((c, y), t, font=F(27), fill=GRIGIO)
for g, v in D["centro"].items():
    y += 46
    d.text((col[0], y), g, font=F(27), fill=CHIARO)
    for c, k in zip(col[1:], ("davanti", "dietro", "esterno", "interno")):
        q = v[k]
        if g == "gomito" and k == "interno":
            q = None  # il raggio arriva al busto
        d.text((c, y), "busto" if q is None else f"{q:.1f}".replace(".", ","), font=F(27), fill=CHIARO)
xx, y = 1700, T + 1800 + 120
note = [r.rstrip("\n") for r in open(sys.argv[3])] if len(sys.argv) > 3 else []
if note:
    d.text((xx, y), note[0], font=F(30, "-Bold"), fill=CHIARO)
for r in note[1:]:
    y += 50
    d.text((xx, y + 6), r, font=F(27), fill=CHIARO)
tav.save(esce, quality=90)
print(tav.size)
