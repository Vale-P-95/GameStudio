#!/usr/bin/env python3
"""Copie piccole delle texture, per ciò che si carica per intero solo da vicino (NearTextures).

    python3 tools/pipelines/copie_lontane.py CARTELLA/interni/*_colore.webp ...

Per ogni immagine più larga di LATO scrive `lontano/<nome>` accanto a lei: lo stesso livello di
dettaglio che la scheda video sceglierebbe da lontano (media dei pixel, normali riportate a
lunghezza uno), con le stesse impostazioni di importazione. Le immagini già piccole si saltano.
Si rilancia quando l'originale cambia.
"""

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LATO = 512


def rimpicciolita(immagine: Image.Image, normali: bool) -> Image.Image:
    """L'immagine ridotta a LATO pixel di larghezza, come un livello di mipmap."""
    volte = immagine.width // LATO
    punti = np.asarray(immagine, dtype=np.float32)
    alto, largo, canali = punti.shape
    media = punti.reshape(alto // volte, volte, largo // volte, volte, canali).mean(axis=(1, 3))
    if normali:
        verso = media[..., :3] / 127.5 - 1.0
        verso /= np.maximum(np.linalg.norm(verso, axis=-1, keepdims=True), 1e-6)
        media[..., :3] = (verso + 1.0) * 127.5
    return Image.fromarray(np.rint(media).clip(0, 255).astype(np.uint8), immagine.mode)


def importazione(testo: str) -> str:
    """Il .import dell'originale senza nome e destinazioni, che Godot riscrive per la copia."""
    parametri = testo[testo.index("[params]"):]
    tipo = re.search(r'^type=".*"$', testo, re.M).group()
    return f'[remap]\n\nimporter="texture"\n{tipo}\n\n[deps]\n\n\n{parametri}'


def main() -> None:
    for nome in sys.argv[1:]:
        origine = Path(nome)
        with Image.open(origine) as immagine:
            if immagine.width <= LATO or immagine.width % LATO or immagine.height % LATO:
                continue
            modo = "RGBA" if "A" in immagine.getbands() else "RGB"
            piccola = rimpicciolita(immagine.convert(modo), "_normali" in origine.stem)
        copia = origine.parent / "lontano" / origine.name
        copia.parent.mkdir(exist_ok=True)
        piccola.save(copia, lossless=True, method=6)
        Path(f"{copia}.import").write_text(importazione(Path(f"{origine}.import").read_text()))
        print(copia, f"{copia.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
