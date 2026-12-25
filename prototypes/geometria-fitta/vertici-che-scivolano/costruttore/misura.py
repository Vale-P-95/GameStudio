# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
"""Confronta le immagini di prova: misura.py <cartella> foto|scambi|carrellata|folla <oggetto>.

Errore = differenza media assoluta (0-255) dal modello denso, sui soli pixel dell'oggetto e della sua ombra (quelli in
cui il denso differisce dalla stessa vista senza oggetto). "Blocco" = media sul riquadro di 16x16 pixel peggiore.
"""
import glob
import sys

import numpy as np
from PIL import Image

SOGLIA = 8  # livelli su 255 oltre cui un pixel conta come diverso
BLOCCO = 16


def leggi(p):
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.int16)


def blocchi(d):
    h, w = (n // BLOCCO * BLOCCO for n in d.shape[:2])
    return d[:h, :w].reshape(h // BLOCCO, BLOCCO, w // BLOCCO, BLOCCO, 3).mean(axis=(1, 3, 4)).max()


cartella, prova, ogg = sys.argv[1:4]
if prova == "foto":
    for p in sorted(glob.glob(f"{cartella}/foto_{ogg}_*_denso.png")):
        denso = leggi(p)
        maschera = (denso != leggi(p.replace("denso", "vuoto"))).any(axis=2)
        for m in ("scivola", "scatto", "godot"):
            d = np.abs(leggi(p.replace("denso", m)) - denso)
            print(p.split("_")[-2], f"{m:8s} pixel {maschera.sum():7d}  media {d[maschera].mean():6.3f}  oltre soglia {(d.max(axis=2) > SOGLIA)[maschera].mean() * 100:6.2f}%  blocco {blocchi(d):5.1f}")
elif prova == "scambi":
    for p in sorted(glob.glob(f"{cartella}/scambio_{ogg}_*_prima.png")):
        d = np.abs(leggi(p) - leggi(p.replace("prima", "dopo")))
        print(f"{p.split('scambio_')[1][:-10]:20s} pixel diversi {(d.max(axis=2) > 0).sum():7d}  oltre soglia {(d.max(axis=2) > SOGLIA).sum():6d}  massimo {d.max():3d}  blocco {blocchi(d):6.2f}")
else:
    nome = "folla" if prova == "folla" else "carr_" + ogg
    for m in ("scivola", "scatto") if prova == "folla" else ("scivola", "scatto", "godot"):
        prec, err, salti, picchi = None, [], [], []
        for p in sorted(glob.glob(f"{cartella}/{nome}_*_denso.png")):
            denso = leggi(p)
            e = leggi(p.replace("denso", m)) - denso
            try:
                area = (denso != leggi(p.replace("denso", "vuoto"))).any(axis=2).sum()
            except FileNotFoundError:
                area = e.shape[0] * e.shape[1]
            err.append(np.abs(e).sum() / 3 / area)
            if prec is not None:  # quanto cambia lo scarto dal denso fra un fotogramma e il seguente
                d = np.abs(e - prec)
                salti.append(d.sum() / 3 / area)
                picchi.append(blocchi(d))
            prec = e
        e, s, k = map(np.array, (err, salti, picchi))
        g = np.abs(np.diff(e))
        print(f"{m:8s} errore medio {e.mean():.3f} max {e.max():.3f} | salto dell'errore: mediana {np.median(g):.4f} max {g.max():.4f}"
              f" | cambio dello scarto: mediana {np.median(s):.3f} max {s.max():.3f} | blocco peggiore: mediana {np.median(k):.1f} max {k.max():.1f}")
        np.savetxt(f"{cartella}/{prova}_{ogg}_{m}.txt", np.column_stack([e[1:], s, k]), fmt="%.4f")
