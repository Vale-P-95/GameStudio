"""Quattro foglie di vite disegnate da script: foglia_vite_colore.webp (con ritaglio) e foglia_vite_normali.webp.

    python3 foglia_vite.py CARTELLA

Forma e nervature guardate su foto vere di Vitis vinifera (iNaturalist 297439996, 304277416 e 346776868, CC0), non ricalcate.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

LATO = 512
# lobi: angolo dalla punta, lunghezza; larghezza del lobo; quanto è profondo il taglio fra i lobi
FOGLIE = [dict(seni=0.50, largo=0.50, tinta=(0.33, 0.47, 0.11)), dict(seni=0.30, largo=0.60, tinta=(0.42, 0.53, 0.13)),
          dict(seni=0.64, largo=0.43, tinta=(0.27, 0.42, 0.11)), dict(seni=0.22, largo=0.66, tinta=(0.52, 0.55, 0.16))]


def foglia(k, seni, largo, tinta):
    caso = np.random.default_rng(600 + k)
    y, x = np.mgrid[0:LATO, 0:LATO] / LATO
    px, py = (x - 0.5) * 2, (0.70 - y) * 1.44  # il picciolo sta in basso, la punta in alto
    r, a = np.hypot(px, py), np.arctan2(px, py)
    lobi = [(0.0, 0.97), (0.95, 0.86), (-0.95, 0.84), (1.95, 0.58), (-1.95, 0.56)]
    lobi = [(c + caso.normal(0, 0.05), l * caso.uniform(0.95, 1.04)) for c, l in lobi]
    bordo = np.zeros_like(r)
    for c, l in lobi:
        d = (a - c + np.pi) % (2 * np.pi) - np.pi
        bordo = np.maximum(bordo, l * (1 - seni * np.clip(np.abs(d) / largo, 0, 1.25) ** 1.7))
    bordo = np.maximum(bordo, 0.40) * np.clip((np.pi - np.abs(a)) / 0.55, 0.12, 1) ** 0.6  # l'insenatura del picciolo
    dente = np.abs(((a * 7.2 + 0.25 * np.sin(a * 3 + k)) % 1) - 0.5) * 2
    bordo = bordo * (0.985 - 0.085 * dente ** 1.3)
    dentro = r < bordo
    vena = np.zeros_like(r)
    rilievo = np.zeros_like(r)
    for c, l in lobi:
        d = (a - c + np.pi) % (2 * np.pi) - np.pi
        su, lato = r * np.cos(d), r * np.sin(d)
        grosso = 0.017 * np.clip(1 - su / l, 0.15, 1)
        v = np.exp(-(lato / grosso) ** 2) * (su > 0) * (su < l)
        vena = np.maximum(vena, v)
        rilievo += 0.9 * v
        for lungo in np.arange(0.16, 0.9, 0.115):  # le vene minori, oblique dalla principale
            for s in (-1, 1):
                t = su - lungo * l - np.abs(lato) * 0.95
                w = np.exp(-(t / 0.0075) ** 2) * (lato * s > 0) * (np.abs(lato) < 0.34 * l) * (np.abs(d) < 0.62)
                vena = np.maximum(vena, 0.55 * w)
                rilievo += 0.35 * w
    rumore = gaussian_filter(caso.normal(0, 1, (LATO, LATO)), 9)
    rumore /= rumore.std()
    fine = gaussian_filter(caso.normal(0, 1, (LATO, LATO)), 2.2)
    fine /= fine.std()
    orlo = np.exp(-distance_transform_edt(dentro) / 9)
    c = np.array(tinta)[None, None] * (1 + 0.09 * rumore + 0.05 * fine)[..., None]
    c = c * (1 - vena[..., None] * 0.45) + np.array((0.62, 0.66, 0.30)) * vena[..., None] * 0.45
    c = c * (1 - orlo[..., None] * 0.35) + np.array((0.52, 0.43, 0.14)) * orlo[..., None] * 0.35
    macchie = gaussian_filter((caso.random((LATO, LATO)) > 0.99993).astype(float), 3.5)
    c = c * (1 - np.clip(macchie * 90, 0, 0.7)[..., None]) + np.array((0.36, 0.24, 0.11)) * np.clip(macchie * 90, 0, 0.7)[..., None]
    alto = gaussian_filter(-rilievo * 5.0 + 1.3 * rumore + 0.5 * fine, 1.1)
    gy, gx = np.gradient(alto)
    n = np.stack([-gx * 0.9, gy * 0.9, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # fuori dal ritaglio il colore continua, cosi' le mipmap non prendono un orlo nero
    _, (iy, ix) = distance_transform_edt(~dentro, return_indices=True)
    alfa = gaussian_filter(dentro.astype(float), 0.7)
    n_ = n * 0.5 + 0.5
    n_[..., 2] = 0.75 - 0.35 * vena  # nel blu lo shader legge quanta luce passa
    return np.concatenate([np.clip(c[iy, ix], 0, 1), alfa[..., None]], -1), n_[iy, ix]


if __name__ == "__main__":
    fatte = [foglia(k, **f) for k, f in enumerate(FOGLIE)]
    for i, (nome, q) in enumerate((("colore", 92), ("normali", 94))):
        m = np.concatenate([np.concatenate([fatte[0][i], fatte[1][i]], 1), np.concatenate([fatte[2][i], fatte[3][i]], 1)], 0)
        Image.fromarray((m * 255 + 0.5).astype(np.uint8)).save(Path(sys.argv[1]) / f"foglia_vite_{nome}.webp", quality=q, exact=True)
