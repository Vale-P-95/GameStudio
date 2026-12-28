"""Unisce le viste `fila` delle vasche in una sola immagine, tagliate lungo i muri che le dividono.

    python3 tools/godot/water_tanks/montage.py <cartella>/fila <uscita>

Ogni vasca e' un mondo a parte, con il suo cielo: qui si affiancano senza che una luce tocchi l'altra.
I numeri della telecamera sono quelli di water_tanks.gd (ROW_*).
"""

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

QUI = Path(__file__).resolve().parent
OCCHIO, MIRA, CAMPO = np.array([21.0, 11.0, -1.0]), np.array([-4.0, -3.0, -1.0]), 52.0
PASSO, VIA = 16.0, (1.6, 5.4)
MURO_SUD, FONDO, CIMA = 7.0, -25.0, 1.2


def dolce(t):
    return t * t * (3 - 2 * t)


def confine(vasca, lungo, largo, alto):
    """Colonna, riga per riga, del muro a sinistra della vasca numero `vasca`."""
    lato = np.array([0.0, 0.0, (vasca - lungo) * PASSO])
    avanti = (MIRA - OCCHIO) / np.linalg.norm(MIRA - OCCHIO)
    destra = np.cross(avanti, [0.0, 1.0, 0.0])
    destra /= np.linalg.norm(destra)
    su = np.cross(destra, avanti)
    f = alto / 2 / math.tan(math.radians(CAMPO / 2))
    punti = []
    for x in (18.0, FONDO):
        p = np.array([x, CIMA, MURO_SUD]) - OCCHIO - lato
        punti.append((largo / 2 + f * (p @ destra) / (p @ avanti), alto / 2 - f * (p @ su) / (p @ avanti)))
    (xa, ya), (xb, yb) = punti
    righe = np.arange(alto) + 0.5
    # sopra il muro di fondo il confine sale dritto, fra un cielo e l'altro
    return xb + (xa - xb) * np.maximum(righe - yb, 0) / (ya - yb)


def fila(cartella, nomi, n, quanti):
    lungo = VIA[0] + (VIA[1] - VIA[0]) * dolce(n / max(quanti - 1, 1))
    tutto = None
    for i, nome in enumerate(nomi):
        file = cartella / nome / f"{n:04d}.jpg"
        if not file.exists():
            continue
        foto = cv2.imread(str(file))
        alto, largo = foto.shape[:2]
        if tutto is None:
            tutto = np.zeros_like(foto)
        colonne = np.arange(largo)[None, :]
        da = confine(i, lungo, largo, alto)[:, None] if i else np.full((alto, 1), -1e9)
        a = confine(i + 1, lungo, largo, alto)[:, None] if i < len(nomi) - 1 else np.full((alto, 1), 1e9)
        dentro = (colonne >= da) & (colonne < a)
        tutto[dentro] = foto[dentro]
    return tutto


def main():
    cartella, uscita = Path(sys.argv[1]), Path(sys.argv[2])
    nomi = [v["nome"] for v in json.loads((QUI / "cieli.json").read_text())["vasche"]]
    quanti = max(int(f.stem) for f in cartella.glob("*/*.jpg")) + 1
    uscita.mkdir(parents=True, exist_ok=True)
    for n in range(quanti):
        cv2.imwrite(str(uscita / f"{n:04d}.jpg"), fila(cartella, nomi, n, quanti), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    main()
