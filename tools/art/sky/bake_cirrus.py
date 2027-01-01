"""Cirri veri per il cielo: l'opacità del ghiaccio letta da fotografie a giro completo, su un foglio che si ripete senza giunte.

    python3 tools/art/sky/bake_cirrus.py CARTELLA_HDR assets/art/sky/cirrus.png [--anteprima FILE]

CARTELLA_HDR: rocky_ridge_puresky_4k.hdr e scythian_tombs_puresky_4k.hdr di Poly Haven (CC0), nella misura 4k.
Il cielo si stende su un piano come nello shader (dir.xz / (dir.y + 0.25)): lì i fili di una stessa nuvola sono paralleli. Il ghiaccio
è bianco e l'aria è blu, quindi la sua opacità è quanto il rosso sale rispetto al blu sopra il cielo pulito attorno. Ogni ritaglio si gira
finché i fili corrono lungo il foglio, che nel gioco segue il vento.
"""
import argparse
from pathlib import Path

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter

LATO = 2048
PIANO = 3.4  # quanto piano del cielo copre il foglio: lo stesso numero di CIRRUS_SPAN nello shader
ORLO = 0.25  # lo stesso dello shader
# foto, centro del ritaglio sul piano, mezza misura (lungo i fili, di traverso), gradi dei fili, specchio, posto sul foglio (0-1), giro, forza
RITAGLI = (
    ("rocky_ridge", (0.80, 1.12), (1.15, 0.46), 27, False, (0.34, 0.20), 3, 1.0),
    ("rocky_ridge", (0.50, -0.12), (1.20, 0.50), 36, True, (0.24, 0.66), -4, 0.9),
    ("scythian_tombs", (-0.42, 0.25), (1.05, 0.36), 86, False, (0.80, 0.44), -3, 0.8),
    ("rocky_ridge", (-1.10, 0.85), (1.00, 0.42), 55, False, (0.74, 0.86), 5, 0.8),
    ("rocky_ridge", (-0.55, -1.10), (0.80, 0.34), 24, True, (0.84, 0.13), -6, 0.55),
)


def cielo(file):
    im = bpy.data.images.load(str(file))
    w, h = im.size
    a = np.empty(w * h * 4, "f4")
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1, :, :3]


def ghiaccio(foto):
    """Quanto ghiaccio copre ogni punto del cielo fotografato, da 0 a 1."""
    r, b = (np.maximum(foto[..., c], 1e-4) for c in (0, 2))
    bianco = gaussian_filter(r / b, 1.7, mode=("nearest", "wrap"))
    piccolo = bianco[::8, ::8]
    fondo = gaussian_filter(minimum_filter(piccolo, 41, mode=("nearest", "wrap")), 22, mode=("nearest", "wrap"))
    fondo = map_coordinates(fondo, np.mgrid[0:bianco.shape[0], 0:bianco.shape[1]] / 8.0, order=1, mode="nearest")
    return np.clip((bianco - fondo) / np.maximum(1.0 - fondo, 0.15), 0, 1)


def leggi(velo, x, z):
    """Il velo della foto nei punti (x, z) del piano."""
    y = np.linspace(0, 1, 4000)
    raggio = np.sqrt(1 - y * y) / (y + ORLO)
    su = np.interp(np.hypot(x, z), raggio[::-1], y[::-1])
    h, w = velo.shape
    return map_coordinates(velo, [(0.5 - np.arcsin(su) / np.pi) * h, (np.arctan2(x, -z) / (2 * np.pi) + 0.5) * w], order=1, mode="grid-wrap")


def rumore(g, grana):
    """Un rumore morbido, tirato lungo i fili, che si ripete col foglio."""
    q = gaussian_filter(g.standard_normal((LATO // 8, LATO // 8)), (grana / 24, grana / 5), mode="wrap")
    q = np.asarray(Image.fromarray((q / q.std()).astype("f4")).resize((LATO, LATO), Image.BICUBIC))
    return q


def main():
    a = argparse.ArgumentParser()
    a.add_argument("hdr", type=Path)
    a.add_argument("uscita", type=Path)
    a.add_argument("--anteprima", type=Path)
    a = a.parse_args()
    veli = {n: ghiaccio(cielo(a.hdr / f"{n}_puresky_4k.hdr")) for n in {r[0] for r in RITAGLI}}
    g = np.random.default_rng(5)
    u, v = np.meshgrid((np.arange(LATO) + 0.5) / LATO, (np.arange(LATO) + 0.5) / LATO)
    libero = np.ones((LATO, LATO))
    for foto, centro, mezza, gradi, specchio, posto, giro, forza in RITAGLI:
        du, dv = ((q - p + 0.5) % 1 - 0.5 for q, p in ((u, posto[0]), (v, posto[1])))
        du, dv = du * PIANO, dv * PIANO
        t = np.radians(giro)
        lungo, largo = du * np.cos(t) + dv * np.sin(t), -du * np.sin(t) + dv * np.cos(t)
        # si perde nell'aria a brandelli, non lungo un'ellisse
        lontano = np.hypot(lungo / mezza[0], largo / mezza[1]) + 0.16 * rumore(g, 110) + 0.06 * rumore(g, 30)
        resta = np.clip((1.15 - lontano) / 0.95, 0, 1)
        resta = resta * resta * (3 - 2 * resta)
        if specchio:
            largo = -largo
        f = np.radians(gradi)
        q = leggi(veli[foto], centro[0] + lungo * np.cos(f) - largo * np.sin(f), centro[1] + lungo * np.sin(f) + largo * np.cos(f))
        dentro = q[resta > 0.5]
        basso, alto = np.percentile(dentro, (20, 99.6))
        q = np.clip((q - basso) / (alto - basso), 0, 1) * resta * forza
        libero *= 1 - q
        print(foto, centro, "da", basso.round(3), "a", alto.round(3))
    foglio = 1 - libero
    Image.fromarray((np.clip(foglio, 0, 1) * 255 + 0.5).astype("u1")).save(a.uscita, optimize=True)
    if a.anteprima:
        blu = np.array([0.20, 0.42, 0.75])
        due = np.tile(foglio[::2, ::2], (1, 2))[..., None]
        Image.fromarray(((blu + (1 - blu) * due * 0.8) * 255).astype("u1")).save(a.anteprima)


if __name__ == "__main__":
    main()
