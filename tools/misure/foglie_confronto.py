#!/usr/bin/env python3
"""Quanto cambiano le foglie nelle foto e quanto brulicano in movimento.

    python3 tools/misure/foglie_confronto.py <cartella di harbour_leaves>

Foto: differenza da "prima" su 255 (media e quota di punti oltre SOGLIA); "prima2" e' il rumore.
Moto: su mille punti, quanti vanno avanti e indietro da un fotogramma all'altro oltre SOGLIA.
La nitidezza e' la differenza media fra un punto e quello accanto: se scende, la foglia e' piu' morbida.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from tremolio import SOGLIA, inversioni


def leggi(file):
    return np.asarray(Image.open(file).convert("RGB"), dtype=np.int16)


def nitidezza(foto):
    grigi = foto.mean(axis=2)
    return float(np.abs(np.diff(grigi, axis=0)).mean() + np.abs(np.diff(grigi, axis=1)).mean())


def main(radice):
    esito = {}
    for vista in sorted((Path(radice) / "foto").iterdir()):
        foto = {f.stem: leggi(f) for f in sorted(vista.glob("*.png"))}
        righe = esito.setdefault(vista.name, {})
        for modo, immagine in foto.items():
            scarto = np.abs(immagine - foto["prima"]).max(axis=2)
            righe[modo] = {
                "differenza": round(float(scarto.mean()), 3),
                "punti_oltre_per_cento": round(100.0 * float((scarto > SOGLIA).mean()), 3),
                "luce": round(float(immagine.mean()), 2),
                "nitidezza": round(nitidezza(immagine), 3),
            }
            moto = Path(radice) / "moto" / vista.name / modo
            if moto.is_dir():
                righe[modo]["brulichio_per_mille"] = round(inversioni(moto), 3)
        print(vista.name)
        for modo, valori in righe.items():
            print(f"  {modo:8}", "  ".join(f"{k} {v}" for k, v in valori.items()))
    (Path(radice) / "foglie_confronto.json").write_text(
        json.dumps(esito, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main(sys.argv[1])
