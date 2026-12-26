#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
Tells grain from blur and trail: the same walk seen several times, each time with another noise.
What changes from one time to the other is grain; what the mean still misses is not.

  python3 grana.py --nudi CARTELLA --vero CARTELLA [--fermi CARTELLA] [--mappa difetti.png] CARTELLA [CARTELLA ...]

The folders are the runs of the same air (moto.gd, seed=0, 1, 2...), all of the same frames. The
judge may have fewer frames (moto.gd, every=3): only those are compared. Units of L (0..100).
  grana        spread between the runs; `fine` = what is left of it after taking away blots of 9 points
  errore fisso the mean of the runs against the judge: blur and trail, no grain
  del moto     with --fermi (the same air left to settle, `ferme` of moto.gd): what the movement adds;
  da fermo     and what misses the judge even when nothing moves: no history can go below it
With one run only the grain is not measurable, and is told together with the rest.
"""

import argparse
from pathlib import Path

import numpy as np

import comune
import moto

EDGE = 24  # points around something that moves, as in moto.py


def box(picture, side):
    """Mean of a square, `side` odd."""
    r = side // 2
    for axis in (0, 1):
        room = [(r + 1, r) if a == axis else (0, 0) for a in (0, 1)]
        total = np.pad(picture, room, mode="edge").cumsum(axis)
        last = total.shape[axis]
        picture = (np.take(total, range(side, last), axis) - np.take(total, range(last - side), axis)) / side
    return picture


def judge(runs, truth, bare, settled=None):
    """Numbers of the grain and of the rest; `runs` is (runs, frames, height, width)."""
    close = np.stack([comune.grow(moto.edges(one), EDGE) for one in bare])
    mean = runs.mean(axis=0)
    fixed = np.abs(mean - truth)
    told = {
        "errore_tutto_p95": float(np.percentile(np.abs(runs - truth)[:, close], 95)),
        "errore_fisso_p95": float(np.percentile(fixed[close], 95)),
    }
    if settled is not None:
        told["del_moto_p95"] = float(np.percentile(np.abs(mean - settled)[close], 95))
        told["da_fermo_p95"] = float(np.percentile(np.abs(settled - truth)[close], 95))
    maps = {"errore fisso (bianco = 5 L)": comune.heat(fixed.max(axis=0), 5)}
    if len(runs) > 1:
        grain = runs - mean
        fine = np.stack([[one - box(one, 9) for one in run] for run in grain])
        room = len(runs) / (len(runs) - 1)
        spread = np.sqrt((grain**2).mean(axis=0) * room)
        told["grana_media"] = float(spread.mean())
        told["grana_p95"] = float(np.percentile(spread, 95))
        told["grana_fine_p95"] = float(np.percentile(np.sqrt((fine**2).mean(axis=0) * room), 95))
        maps["grana (bianco = 2 L)"] = comune.heat(spread.max(axis=0), 2)
    return told, maps


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("cartelle", nargs="+")
    ask.add_argument("--nudi", required=True)
    ask.add_argument("--vero", required=True)
    ask.add_argument("--fermi")
    ask.add_argument("--mappa")
    said = ask.parse_args()
    names = sorted(p.name for p in Path(said.vero).glob("*.png"))

    def film(folder):
        return np.stack([comune.picture_lightness(Path(folder) / name) for name in names])

    truth = film(said.vero)
    runs = np.stack([film(folder) for folder in said.cartelle])
    told, maps = judge(runs, truth, film(said.nudi), film(said.fermi) if said.fermi else None)
    for name, value in told.items():
        print(f"{name:24}{value:8.3f}")
    if said.mappa:
        first = np.repeat(truth[0][..., None] / 100, 3, axis=2)
        comune.sheet([("giudice, primo fotogramma", first)] + list(maps.items()), said.mappa)


if __name__ == "__main__":
    main()
