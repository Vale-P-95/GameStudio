"""Quanto sfarfallano gli alberi mentre la camera cammina: legge le immagini di tools/godot/harbour_tree_compare.tscn.

    python3 sfarfallio_alberi.py CARTELLA METRI specie,specie

Per ogni specie servono i modi `nativo` o `fsr` e il riferimento `rif` (il doppio dei punti per lato). Conta quanto lo scarto dal
riferimento cambia da un quadro al successivo, sui soli punti dell'albero: 0 = fermo, 255 = tutto si accende e si spegne.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def quadri(cartella, inizio):
    fuori = []
    for f in sorted(Path(cartella).glob(f"{inizio}_*.webp")):
        im = Image.open(f).convert("RGB")
        if im.width > 960:
            im = im.resize((960, 720), Image.BOX)
        fuori.append(np.asarray(im).astype(float) @ [0.3, 0.59, 0.11])
    return fuori


if __name__ == "__main__":
    cartella, metri, specie = sys.argv[1:4]
    for s in specie.split(","):
        rif = quadri(cartella, f"{s}_{metri}_rif")
        cielo = np.median(rif[0][:20])
        for modo in ("nativo", "fsr"):
            prova = quadri(cartella, f"{s}_{metri}_{modo}")
            if not prova:
                continue
            media, scatti = [], []
            for i in range(6, len(rif)):
                m = np.abs(rif[i] - cielo) > 8
                m |= np.roll(m, 1, 1) | np.roll(m, -1, 1)
                d = np.abs((prova[i] - rif[i]) - (prova[i - 1] - rif[i - 1]))[m]
                media.append(d.mean())
                scatti.append((d > 20).mean())
            print(f"{s} {metri} m {modo}: {np.mean(media):.1f} su 255, punti che scattano {100 * np.mean(scatti):.0f}%")
