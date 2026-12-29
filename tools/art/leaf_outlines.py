#!/usr/bin/env python3
"""Il contorno stretto di ogni pezzo del foglio delle foglie del porto, per ritagliare le carte.

    python3 tools/art/leaf_outlines.py assets/art/environments/narrows_riva/foglie_porto_colore.webp \\
        src/levels/narrows_porto/riva/leaf_outlines.json

Ogni contorno ha pochi vertici (4, 5, 6 o 8), sta dentro il riquadro del pezzo e contiene tutto quello che
lo shader disegna, anche nelle copie ridotte che si usano da lontano: l'immagine resta la stessa e si
pagano meno punti vuoti. Va rifatto se cambia il foglio. I riquadri sono quelli di foglie_porto.py.
"""

import json
import sys

import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull

PEZZI = {
    "spiga": (48, 1024, 256, 2048),
    "ginestrone_a": (256, 1024, 640, 1664),
    "ginestrone_b": (640, 1024, 1024, 1664),
    "erica_a": (1024, 1024, 1280, 1792),
    "erica_b": (1280, 1024, 1536, 1792),
    "aghi_a": (1536, 1024, 2048, 1536),
    "aghi_b": (1536, 1536, 2048, 2048),
    "aghi_lontani": (664, 1672, 984, 2040),
}
VERTICI = (4, 5, 6, 8)
COPIE = 6  # livelli di mipmap guardati
MARGINE = 3  # texel


def si_disegna(alfa, infittisce, soglia):
    """I punti che passano il ritaglio in almeno una delle copie ridotte."""
    alto, largo = alfa.shape
    passa = np.zeros(alfa.shape, bool)
    for livello in range(COPIE):
        lato = 2**livello
        if min(alto, largo) // lato < 4:
            break
        ridotta = alfa[: alto // lato * lato, : largo // lato * lato]
        ridotta = ridotta.reshape(alto // lato, lato, largo // lato, lato).mean((1, 3))
        intera = np.asarray(Image.fromarray(ridotta).resize((largo, alto), Image.Resampling.BILINEAR))
        passa |= intera * (1 + (livello + 1) * infittisce) > soglia
    return passa


def area(punti):
    x, y = punti.T
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def incontro(a, b, c, d):
    """Dove il lato a-b, prolungato oltre b, incontra c-d prolungato prima di c."""
    lati = np.array([b - a, c - d]).T
    if abs(np.linalg.det(lati)) < 1e-9:
        return None
    s, t = np.linalg.solve(lati, c - a)
    return a + (b - a) * s if s > 1 and t < 0 else None


def riduci(contorno, quanti, largo, alto):
    """Toglie un lato per volta, quello che allarga meno, senza uscire dal riquadro."""
    p = [np.array(q, float) for q in contorno]
    while len(p) > quanti:
        meglio, n = None, len(p)
        for i in range(n):
            x = incontro(p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n])
            if x is None or not (0 <= x[0] <= largo and 0 <= x[1] <= alto):
                continue
            cresce = area(np.array([p[i], x, p[(i + 1) % n]]))
            if meglio is None or cresce < meglio[0]:
                meglio = (cresce, i, x)
        if meglio is None:
            break
        _, i, x = meglio
        p[i] = x
        p.pop((i + 1) % n)
    return np.array(p)


def contorno(alfa, aghi):
    # I pini hanno i bordi sfumati: si disegnano anche i punti mezzo trasparenti.
    ys, xs = np.nonzero(si_disegna(alfa, 0.0 if aghi else 0.04, 0.25 if aghi else 0.5))
    alto, largo = alfa.shape
    giro = [
        np.c_[np.clip(xs + dx, 0, largo), np.clip(ys + dy, 0, alto)] for dx in (1 - MARGINE, MARGINE) for dy in (1 - MARGINE, MARGINE)
    ]
    punti = np.concatenate(giro)
    return punti[ConvexHull(punti).vertices]


def main(foglio, uscita):
    alfa = np.asarray(Image.open(foglio).convert("RGBA"), np.float32)[..., 3] / 255
    fatti = {}
    for nome, (x0, y0, x1, y1) in PEZZI.items():
        intero = contorno(alfa[y0:y1, x0:x1], nome.startswith("aghi"))
        fatti[nome] = {"riquadro": [x0, y0, x1, y1]}
        for quanti in VERTICI:
            stretto = riduci(intero, quanti, x1 - x0, y1 - y0)
            fatti[nome][str(quanti)] = [[round(float(x + x0), 1), round(float(y + y0), 1)] for x, y in stretto]
            print(f"{nome:14s} {len(stretto)} vertici: {100 * area(stretto) / ((x1 - x0) * (y1 - y0)):.0f}% del riquadro")
    with open(uscita, "w", encoding="utf-8") as scrive:
        scrive.write(json.dumps(fatti, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
