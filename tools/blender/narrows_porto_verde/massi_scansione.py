"""Massi e scoglio veri, scansionati (Poly Haven, CC0) portati al colore della pietra del porto.

    python3 -I massi_scansione.py CARTELLA_SCANSIONI CARTELLA_USCITA [PIETRA ...]

Via l'arancio africano: resta la luce e l'ombra della scansione, su un grigio caldo come quello della banchina.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

DA, A = Path(sys.argv[1]), Path(sys.argv[2])
PIETRE = {"masso_a": ("namaqualand_boulder_04", 2048), "masso_b": ("namaqualand_boulder_05", 2048), "masso_c": ("namaqualand_boulder_06", 2048),
          "masso_d": ("namaqualand_boulder_03", 2048), "masso_e": ("namaqualand_boulder_02", 2048), "masso_f": ("boulder_01", 2048),
          "affiora": ("coast_rocks_05", 2048)}


def apri(nome, che, lato):
    f = max((f for f in (DA / nome / "textures").iterdir() if che in f.name), key=lambda f: f.stat().st_size)  # la piu' grande che c'e'
    return np.asarray(Image.open(f).convert("RGB").resize((lato, lato), Image.LANCZOS), np.float32) / 255


for m, (nome, lato) in PIETRE.items():
    if sys.argv[3:] and m not in sys.argv[3:]:
        continue
    c = apri(nome, "_diff_", lato) ** 2.2
    l = c @ np.array([0.45, 0.45, 0.10], np.float32)  # poco blu: l'arancio non diventa una macchia scura
    largo = gaussian_filter(l, 90 * lato / 2048)
    l = l / largo * (largo / largo.mean()) ** 0.25  # le chiazze grandi si attenuano, la grana resta
    l = l / (1 + np.clip(l - 1.0, 0, None) * 0.9)  # niente bianchi di guano
    l = np.clip(l * 0.190, 0, 1)
    caldo = np.clip((c[..., 0] - c[..., 2]) / (c.sum(-1) + 1e-3) * 2.2, 0, 1)[..., None]
    tinta = np.array([1.0, 0.955, 0.875]) * (1 - caldo * 0.35) + np.array([1.12, 0.94, 0.72]) * caldo * 0.35
    fuori = np.clip(l[..., None] * tinta, 0, 1) ** (1 / 2.2)
    n = apri(nome, "_nor_gl_", lato)
    arm = apri(nome, "_arm_", lato) if any("_arm_" in f.name for f in (DA / nome / "textures").iterdir()) else None
    ruvido = arm[..., 1] if arm is not None else apri(nome, "_rough_", lato)[..., 0]
    ao = arm[..., 0] if arm is not None else np.ones_like(ruvido)
    ao = np.maximum(ao, 0.65)  # sotto la pietra la scansione e' nera: girata, pareva un buco
    ao = np.minimum(ao, np.clip(0.55 + 0.45 * l / (gaussian_filter(l, 12) + 1e-3), 0, 1))
    for che, dati, q in (("colore", fuori, 92), ("normali", np.dstack([n[..., :2], ao]), 95)):
        Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8)).save(A / f"{m}_{che}.webp", quality=q, method=4)
    print(m, nome, round(float(ruvido.mean()), 2))
