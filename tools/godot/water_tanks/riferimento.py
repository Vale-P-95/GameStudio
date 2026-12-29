"""Ritaglia l'acqua vera dalla foto che illumina ogni vasca: stessa luce, stessa esposizione, stessa resa.

    python3 tools/godot/water_tanks/riferimento.py <uscita>

Scarica la foto a 8K (circa 100 MB), ne tiene solo il ritaglio e la cancella.
"""

import json
import math
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

QUI = Path(__file__).resolve().parent
FONTE = "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/%s_8k.hdr"
LARGO, ALTO, CAMPO = 1600, 1200, 50.0
# gradi di spostamento a destra e in basso, dove la foto mostra meglio l'acqua
MIRA = {
    "Mezzogiorno": (0, -9),
    "Mattino": (0, -12),
    "Controluce": (0, -10),
    "Coperto": (0, -10),
    "Pioggia": (0, -14),
    "Tramonto": (0, -9),
    "Luna": (0, -4),
    "Lanterne": (0, -6),
}


def filmica(c):
    """La resa filmica di Godot (TONE_MAPPER_FILMIC, bianco a 1) e poi sRGB."""
    a, b, cc, d, e, f = 0.22 * 4, 0.3 * 2, 0.1, 0.2, 0.01, 0.3

    def curva(x):
        return (x * (a * x + cc * b) + d * e) / (x * (a * x + b) + d * f) - e / f

    c = np.clip(curva(np.maximum(c, 0)) / curva(1.0), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def ritaglio(foto, colonna, gradi_x, gradi_y):
    alto, largo = foto.shape[:2]
    f = ALTO / 2 / math.tan(math.radians(CAMPO / 2))
    x, y = np.meshgrid(np.arange(LARGO) + 0.5 - LARGO / 2, ALTO / 2 - np.arange(ALTO) - 0.5)
    v = np.stack([x, y, np.full_like(x, f)], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    s, c = math.sin(math.radians(gradi_y)), math.cos(math.radians(gradi_y))
    su, avanti = v[..., 1] * c + v[..., 2] * s, v[..., 2] * c - v[..., 1] * s
    u = (np.arctan2(v[..., 0], avanti) / (2 * math.pi) + colonna + gradi_x / 360) % 1 * largo
    w = np.arccos(np.clip(su, -1, 1)) / math.pi * alto
    return cv2.remap(foto, u.astype(np.float32), w.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def main():
    uscita = Path(sys.argv[1])
    uscita.mkdir(parents=True, exist_ok=True)
    scelte = sys.argv[2].split(",") if len(sys.argv) > 2 else list(MIRA)
    for v in json.loads((QUI / "cieli/vasche.json").read_text()):
        if v["nome"] not in scelte:
            continue
        file = uscita / f"{v['cielo']}_8k.hdr"
        chiedi = urllib.request.Request(FONTE % v["cielo"], headers={"User-Agent": "water-tanks/1.0"})
        file.write_bytes(urllib.request.urlopen(chiedi).read())
        foto = cv2.imread(str(file), cv2.IMREAD_UNCHANGED).astype(np.float32)
        file.unlink()
        pezzo = ritaglio(foto, v["guarda"], *MIRA[v["nome"]]) * v["guadagno"]
        nome = f"vera-{v['nome'].lower()}-{v['cielo']}.jpg"
        cv2.imwrite(str(uscita / nome), (filmica(pezzo) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(nome, flush=True)


if __name__ == "__main__":
    main()
