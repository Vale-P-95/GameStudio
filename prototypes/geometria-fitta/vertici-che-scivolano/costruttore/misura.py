"""Confronta le immagini di prova: misura.py <cartella> foto|scambi|carrellata|folla <oggetto>.

Errore = differenza media assoluta (0-255) sui soli pixel dell'oggetto (dove denso o prova differiscono dallo
sfondo non si sa: si usa il riquadro dei pixel non uguali fra le immagini, perciò si riporta anche la % oltre 8/255).
"""
import glob
import sys

import numpy as np
from PIL import Image

SOGLIA = 8  # livelli su 255 oltre cui un pixel conta come diverso
BLOCCO = 16  # lato dei blocchi per il picco locale


def leggi(p):
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.int16)


def blocchi(d):
    h, w = (n // BLOCCO * BLOCCO for n in d.shape[:2])
    return d[:h, :w].reshape(h // BLOCCO, BLOCCO, w // BLOCCO, BLOCCO, 3).mean(axis=(1, 3, 4)).max()


def riga(a, b):
    d = np.abs(a - b)
    return d.mean(), (d.max(axis=2) > SOGLIA).mean() * 100, blocchi(d)


cartella, prova, ogg = sys.argv[1:4]
if prova == "foto":
    for p in sorted(glob.glob(f"{cartella}/foto_{ogg}_*_denso.png")):
        denso = leggi(p)
        for m in ("scivola", "scatto"):
            print(p.split("_")[-2], m, "media %.3f  oltre soglia %.2f%%  blocco peggiore %.1f" % riga(leggi(p.replace("denso", m)), denso))
elif prova == "scambi":
    for p in sorted(glob.glob(f"{cartella}/scambio_{ogg}_*_prima.png")):
        a, b = leggi(p), leggi(p.replace("prima", "dopo"))
        d = np.abs(a - b)
        print(p.split("scambio_")[1][:-10], "media %.4f  oltre soglia %.3f%%  blocco peggiore %.2f" % riga(a, b), " massimo", d.max(), " pixel diversi", int((d.max(axis=2) > 0).sum()))
else:
    serie = {}
    for m in ("scivola", "scatto"):
        prec, err, salti, picchi = None, [], [], []
        for p in sorted(glob.glob(f"{cartella}/{'carr_' + ogg if prova == 'carrellata' else 'folla'}_*_denso.png")):
            e = leggi(p.replace("denso", m)) - leggi(p)
            err.append(np.abs(e).mean())
            if prec is not None:  # quanto cambia lo scarto dal denso fra un fotogramma e il seguente
                salti.append(np.abs(e - prec).mean())
                picchi.append(blocchi(np.abs(e - prec)))
            prec = e
        serie[m] = salti
        e, s, k = map(np.array, (err, salti, picchi))
        g = np.abs(np.diff(e))
        print(m, "errore medio %.3f max %.3f | salto dell'errore medio %.4f max %.4f (x%.1f la mediana)" % (e.mean(), e.max(), g.mean(), g.max(), g.max() / np.median(g)),
              "| scarto fra fotogrammi: mediana %.3f max %.3f (x%.2f) | blocco: mediana %.1f max %.1f" % (np.median(s), s.max(), s.max() / np.median(s), np.median(k), k.max()))
        if len(sys.argv) > 4:
            np.savetxt(f"{cartella}/{prova}_{ogg}_{m}.txt", np.column_stack([e[1:], s, k]), fmt="%.4f")
