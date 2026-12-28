"""Dalle scansioni CC0 di Poly Haven alle superfici della riva: sabbia, ghiaia triturata, scoglio basso.
Uso: python -I suolo_scansioni.py SCANSIONI USCITA   (SCANSIONI contiene <nome>_Diffuse.jpg, _nor_gl.jpg, _AO.jpg a 4K)
Ogni superficie diventa due fogli 2K: colore, e normali (rosso e verde) con l'ombra delle cavita' nel blu."""
import sys
from pathlib import Path

from PIL import Image

LATO = 2048
SUPERFICI = {"sabbia": "damp_beach_sand", "ghiaia": "low_tide_rocks", "scoglio": "seaside_rock"}


def apri(percorso, modo):
    im = Image.open(percorso)
    im.draft(modo, (LATO, LATO))
    return im.convert(modo).resize((LATO, LATO), Image.Resampling.LANCZOS)


dove, uscita = Path(sys.argv[1]), Path(sys.argv[2])
for nome, scansione in SUPERFICI.items():
    apri(dove / f"{scansione}_Diffuse.jpg", "RGB").save(uscita / f"{nome}_colore.webp", quality=90)
    rosso, verde, _ = apri(dove / f"{scansione}_nor_gl.jpg", "RGB").split()
    ombra = apri(dove / f"{scansione}_AO.jpg", "L")
    Image.merge("RGB", (rosso, verde, ombra)).save(uscita / f"{nome}_normali.webp", quality=90)
