"""Mette vicini il cielo vero e il nostro, dalle immagini di harbour_sky.tscn.

    python3 tools/godot/harbour_sky/confronto.py CARTELLA luogo,luogo USCITA.jpg

Una riga per tempo e, per ogni luogo, vero a sinistra e nostro a destra. Stampa anche quanto sono
chiari e di che colore il cielo e il lastricato visti da `mare`, in valori lineari. Serve opencv.
"""

import sys
from pathlib import Path

import cv2
import numpy as np

TEMPI = ["Giorno", "Tramonto", "Coperto", "Pioggia", "Foschia"]
LATI = ["vero", "nostro"]
# Dove guardare nell'immagine di `mare`: alto, basso, sinistra, destra (quota dell'immagine).
ZONE = {"cielo": (0.02, 0.14, 0.02, 0.4), "lastricato": (0.75, 0.95, 0.1, 0.6)}
TARGA = 34  # punti, la fascia con il nome


def leggi(cartella, luogo, tempo, lato):
    dove = cartella / luogo / f"{tempo}_{lato}" / "0000.jpg"
    foto = cv2.imread(str(dove))
    if foto is None:
        sys.exit(f"Manca {dove}")
    return foto


def con_targa(foto, scritta):
    fascia = np.full((TARGA, foto.shape[1], 3), 28, np.uint8)
    cv2.putText(fascia, scritta, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (240, 240, 240), 1, cv2.LINE_AA)
    return np.vstack([fascia, foto])


def tinta(foto, zona):
    alto, largo = foto.shape[:2]
    a, b, s, d = ZONE[zona]
    pezzo = foto[int(a * alto) : int(b * alto), int(s * largo) : int(d * largo), ::-1] / 255.0
    return (pezzo**2.2).mean((0, 1))


def main():
    cartella, luoghi, uscita = Path(sys.argv[1]), sys.argv[2].split(","), sys.argv[3]
    righe = []
    for tempo in TEMPI:
        pezzi = []
        for luogo in luoghi:
            for lato in LATI:
                foto = leggi(cartella, luogo, tempo, lato)
                pezzi.append(con_targa(foto, f"{tempo}: {'cielo vero' if lato == 'vero' else 'il nostro oggi'}"))
        righe.append(np.hstack(pezzi))
    cv2.imwrite(uscita, np.vstack(righe), [cv2.IMWRITE_JPEG_QUALITY, 88])
    if "mare" not in luoghi:
        return
    print("| Tempo | Zona | Chiaro vero | Chiaro nostro | Blu/rosso vero | Blu/rosso nostro |")
    print("|---|---|---|---|---|---|")
    for tempo in TEMPI:
        for zona in ZONE:
            v, n = (tinta(leggi(cartella, "mare", tempo, lato), zona) for lato in LATI)
            peso = np.array([0.2126, 0.7152, 0.0722])
            print(f"| {tempo} | {zona} | {v @ peso:.2f} | {n @ peso:.2f} | {v[2] / v[0]:.2f} | {n[2] / n[0]:.2f} |")


if __name__ == "__main__":
    main()
