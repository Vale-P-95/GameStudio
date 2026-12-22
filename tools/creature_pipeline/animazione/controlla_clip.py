"""Misura le clip senza renderizzarle e boccia i difetti della guida `design/art/guida-animazioni.md`.

Uso: python controlla_clip.py scheletro.npz clip_quadrupede config.toml
`scheletro.npz` si ottiene con `esporta_clip.py -- --npz scheletro.npz`.
"""

import importlib
import json
import os
import sys
import tomllib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motore  # noqa: E402
import motore_colli  # noqa: E402

FPS = 60
LIMITS = {
    "gradi_per_60esimo": 50.0,
    "scivolamento_m_s": 0.15,
    "ik_corta_m": 0.06,
    "sotto_terra_m": 0.02,
    "chiusura_m": 0.002,
    "corpo_in_terra_m": 0.05,
}


def main():
    colli = any(str(n).startswith("neck_1_") for n in np.load(sys.argv[1])["names"])
    kit, limits = (motore_colli, motore_colli.LIMITS) if colli else (motore, LIMITS)
    sk = (kit.ChainSkeleton if colli else kit.Skeleton).load(sys.argv[1])
    with open(sys.argv[3], "rb") as fh:
        cfg = tomllib.load(fh).get("clips", {})
    bad = 0
    for clip in importlib.import_module(sys.argv[2]).clips(sk, cfg):
        m = kit.measure(sk, clip, FPS)
        lims = dict(limits, salto_velocita=25.0) if colli and clip.contact else limits  # i colpi possono strappare di più
        fails = [k for k, lim in lims.items() if (m[k][0] if isinstance(m[k], list) else m[k]) > lim]
        bad += len(fails)
        print(json.dumps(m, ensure_ascii=False), "OK" if not fails else f"DA RIVEDERE {fails}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
