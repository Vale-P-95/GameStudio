#!/usr/bin/env python3
"""Rimappa la mappa di roughness di una base Hunyuan che esce quasi a 0 (tutto lucido come plastica).

Uso:
    python fix_roughness.py T_Kelpie_R.png --floor 0.5 [--out T_Kelpie_R.png] [--mask capelli.png --mask-floor 0.6]

Porta ogni valore v (0..1) a floor + v * (1 - floor): il nero diventa `floor`, il bianco resta bianco, le differenze
tra zone restano. Con --mask (bianco = zona) usa --mask-floor in quella zona, per esempio 0,6 su capelli e stoffa e 0,5
su alghe bagnate (kelpie e anguana, 21/12/2026). Stampa la roughness media prima e dopo: è un'osservazione, la scelta
del pavimento resta a chi guarda il render.
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roughness")
    ap.add_argument("--floor", type=float, default=0.5)
    ap.add_argument("--out", default=None, help="default: sovrascrive il file di ingresso")
    ap.add_argument("--mask", default=None)
    ap.add_argument("--mask-floor", type=float, default=None)
    a = ap.parse_args()

    img = Image.open(a.roughness)
    v = np.asarray(img.convert("L")).astype(np.float64) / 255.0
    floor = np.full_like(v, a.floor)
    if a.mask:
        if a.mask_floor is None:
            ap.error("--mask richiede --mask-floor")
        m = np.asarray(Image.open(a.mask).convert("L").resize(img.size)).astype(np.float64) / 255.0
        floor = floor * (1 - m) + a.mask_floor * m
    out = floor + v * (1 - floor)
    print(f"roughness media prima {v.mean():.3f}, dopo {out.mean():.3f}; minimo dopo {out.min():.3f}")
    if v.mean() > 0.4:
        print("Osservazione: la mappa non era quasi a 0 (media sopra 0,4); controlla che serva davvero.")
    Image.fromarray(np.round(out * 255).astype(np.uint8), "L").save(a.out or a.roughness)


if __name__ == "__main__":
    main()
