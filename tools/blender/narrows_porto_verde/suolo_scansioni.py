"""Dalle scansioni CC0 di Poly Haven alle superfici della riva: sabbia, ghiaia triturata, scoglio basso, zolla secca, terra battuta, rupe di fondo.
Uso: python -I suolo_scansioni.py SCANSIONI USCITA   (SCANSIONI contiene <nome>_Diffuse.jpg, _nor_gl.jpg, _AO.jpg a 4K)
Ogni superficie diventa due fogli 2K: colore, e normali (rosso e verde) con l'ombra delle cavita' nel blu."""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageStat

LATO = 2048
SUPERFICI = {"sabbia": "damp_beach_sand", "ghiaia": "low_tide_rocks", "scoglio": "seaside_rock", "prato": "withered_grass", "sentiero": "rocky_trail", "fondo": "cliff_side"}
TONI = {"fondo": (0.30, (146, 135, 119))}  # quanta tinta resta e il grigio medio della rupe scansionata, sRGB


def apri(percorso, modo):
    im = Image.open(percorso)
    im.draft(modo, (LATO, LATO))
    return im.convert(modo).resize((LATO, LATO), Image.Resampling.LANCZOS)


dove, uscita = Path(sys.argv[1]), Path(sys.argv[2])
for nome, scansione in SUPERFICI.items():
    if not (dove / f"{scansione}_Diffuse.jpg").exists():
        continue  # si rifanno solo quelle di cui c'e' la scansione
    colore = apri(dove / f"{scansione}_Diffuse.jpg", "RGB")
    if nome in TONI:
        tinta, medio = TONI[nome]
        # via le fasce scure larghe un metro: da lontano diventano scie orizzontali. Restano crepe e grana
        largo = colore.convert("L").resize((256, 256)).filter(ImageFilter.GaussianBlur(14)).resize(colore.size, Image.Resampling.BICUBIC)
        colore = ImageChops.add(colore, Image.merge("RGB", [largo.point([max(0, int((150 - i) * 0.8)) for i in range(256)])] * 3))
        colore = ImageEnhance.Color(colore).enhance(tinta)
        colore = Image.merge("RGB", [c.point([min(int(i * m / a), 255) for i in range(256)]) for c, m, a in zip(colore.split(), medio, ImageStat.Stat(colore).mean)])
    colore.save(uscita / f"{nome}_colore.webp", quality=90)
    rosso, verde, _ = apri(dove / f"{scansione}_nor_gl.jpg", "RGB").split()
    ombra = apri(dove / f"{scansione}_AO.jpg", "L")
    Image.merge("RGB", (rosso, verde, ombra)).save(uscita / f"{nome}_normali.webp", quality=90)
