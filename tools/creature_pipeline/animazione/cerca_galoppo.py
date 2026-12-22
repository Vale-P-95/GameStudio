"""Cerca le fasi e le ampiezze del corpo nel galoppo perché i piedi in appoggio tocchino terra senza stirare le zampe.

Uso: python cerca_galoppo.py scheletro.npz config.toml [giri]   -> stampa la riga `run_body` da mettere nel toml
"""
import os
import sys
import tomllib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clip_quadrupede as cq  # noqa: E402
from motore import LEGS, Skeleton  # noqa: E402

# (minimo, massimo): i minimi tengono viva la falcata, altrimenti la ricerca preferirebbe un corpo rigido
RANGE = {"z": (.022, .05), "z_ph": (-3.2, 3.2), "z0": (-.03, .02), "pitch": (3.5, 8), "pitch_ph": (-3.2, 3.2),
         "pitch0": (-3, 3), "spine": (8, 15), "spine_ph": (-1.3, .5), "spine0": (-2, 6)}


def cost(sk, cfg, q, clip_of):
    clip = clip_of(cq.Rig(sk, dict(cfg, run_body=q)), dict(cfg, run_body=q))
    total = 0.0
    for t in np.linspace(0, clip.length, 24, endpoint=False):
        D, X, info = sk.solve(clip.pose(t))
        total += sum((3.0 if info[leg]["stance"] else 1.0) * info[leg]["over"] ** 2 for leg in LEGS)
        total += 4.0 * max(0.0, 0.10 - sk.lowest(D, X)[0]) ** 2
    amp = sum((q[k] - RANGE[k][0]) / (RANGE[k][1] - RANGE[k][0]) for k in ("z", "pitch", "spine"))
    return total * 100 - 0.05 * amp


def main():
    sk = Skeleton.load(sys.argv[1])
    with open(sys.argv[2], "rb") as fh:
        cfg = tomllib.load(fh).get("clips", {})
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    rng = np.random.default_rng(3)
    best, val = dict(cq.RUN_BODY, **cfg.get("run_body", {})), None
    val = cost(sk, cfg, best, cq.run)
    for i in range(rounds):
        wide = i < rounds * 0.4
        q = {k: (rng.uniform(*r) if wide else float(np.clip(rng.normal(best[k], (r[1] - r[0]) * .12 * (1.2 - i / rounds)), *r)))
             for k, r in RANGE.items()}
        c = cost(sk, cfg, q, cq.run)
        if c < val:
            best, val = q, c
    print(f"# costo {val:.4f}\nrun_body = {{ " + ", ".join(f"{k} = {v:.3f}" for k, v in best.items()) + " }")


if __name__ == "__main__":
    main()
