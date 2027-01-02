#!/usr/bin/env python3
"""Il dettaglio più leggero dei modelli lontani si vede? Legge la cartella di harbour_far_detail.

    python3 tools/misure/scatti_dettaglio.py <cartella>

Ogni versione è confrontata con "prima". "prima2" è la stessa versione ripresa di nuovo: dice
quanto cambia da solo, per il modo in cui FSR 2 costruisce l'immagine. Scrive scatti.json.

- foto: punti su mille che cambiano di oltre SOGLIA livelli su 255, e il blocco che cambia di più;
- cammino: di quanto la differenza da "prima" cambia in un solo fotogramma nel blocco peggiore (un
  modello che salta da un livello all'altro), e punti su mille che vanno avanti e indietro.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from tremolio import inversioni

SOGLIA = 12
BLOCCO = 8
PRIMA = "prima"


def grigio(file):
    return np.asarray(Image.open(file).convert("L"), dtype=np.float32)


def blocchi(scarto):
    """Media di ogni quadrato di BLOCCO punti: un punto isolato non conta."""
    alto, largo = (lato // BLOCCO * BLOCCO for lato in scarto.shape)
    return scarto[:alto, :largo].reshape(alto // BLOCCO, BLOCCO, largo // BLOCCO, BLOCCO).mean((1, 3))


def foto(prima, dopo):
    scarto = np.abs(grigio(dopo) - grigio(prima))
    return {
        "punti_per_mille": round(1000.0 * float((scarto > SOGLIA).mean()), 3),
        "blocco_peggiore": round(float(blocchi(scarto).max()), 2),
    }


def cammino(prima, dopo):
    peggiore, precedente = 0.0, None
    for uno, altro in zip(sorted(prima.glob("*.png")), sorted(dopo.glob("*.png")), strict=True):
        scarto = grigio(altro) - grigio(uno)
        if precedente is not None:
            peggiore = max(peggiore, float(np.abs(blocchi(scarto - precedente)).max()))
        precedente = scarto
    return {"salto_peggiore": round(peggiore, 2), "avanti_e_indietro_per_mille": round(inversioni(dopo), 3)}


def main(radice):
    radice = Path(radice)
    righe = []
    for vista in sorted((radice / "foto").iterdir()):
        for file in sorted(vista.glob("*.png")):
            riga = {"vista": vista.name, "versione": file.stem, **foto(vista / f"{PRIMA}.png", file)}
            moto = radice / "cammino" / vista.name
            if any((moto / PRIMA).glob("*.png")):
                riga |= cammino(moto / PRIMA, moto / file.stem)
            righe.append(riga)
            print(" | ".join(str(valore) for valore in riga.values()))
    (radice / "scatti.json").write_text(json.dumps(righe, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
