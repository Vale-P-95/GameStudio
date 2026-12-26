#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
What a still picture hides: flicker, trails behind edges, steps and bands. In units of L (0..100).

  python3 moto.py CARTELLA [--nudi CARTELLA] [--fermi CARTELLA] [--rif CARTELLA]
                  [--mappa difetti.png] [--json esito.json] [--severo]

CARTELLA holds the frames as PNG, in order of name, all of the same size.
--nudi   same movement without air: tells the edges of things from defects of the air.
--fermi  same camera on every frame, but with the air left to settle first: the true trail.
         With the judge in its place the number also holds what the air misses when nothing moves
         (at 640x360 the shafts as thin as a point: 1.8 L in `muro`): it can never pass the limit.
         grana.py tells the two apart, and the grain from both.
--rif    same movement with the reference: its own steps (real edges of shadow) are not counted.
One frame is enough for the bands, three for the flicker, nine for the trails without --fermi.
"""

import argparse
from pathlib import Path

import numpy as np

import comune

# Proposals to be confirmed: what may stay without being seen.
LIMITS = {"sfarfallio_p95": 0.5, "scia_p95": 1.0, "gradini_percento": 0.5}
AFTER = 8  # frames in which a trail is given time to fade
JUMP = 5.0  # L: something has just uncovered the point
STEP = 0.8  # L: over what 8 bits a colour do on their own


def frames(folder):
    paths = sorted(p for p in Path(folder).glob("*.png"))
    if not paths:
        raise SystemExit(f"nessun PNG in {folder}")
    return np.stack([comune.picture_lightness(p) for p in paths])


def same(film, other, name):
    if other is not None and other.shape != film.shape:
        raise SystemExit(f"--{name}: {other.shape}, attesi {film.shape} (fotogrammi, altezza, larghezza)")


def flicker(film, bare=None):
    """Swing of each point around its own movement: a steady drift counts 0, +a -a +a counts a."""
    swing = np.abs(film[:-2] - 2 * film[1:-1] + film[2:]) / 4
    if bare is not None:
        moved = np.abs(bare[:-2] - 2 * bare[1:-1] + bare[2:]) / 4
        swing = np.where(moved > 0.5, 0.0, np.maximum(swing - moved, 0))
    return swing.mean(axis=0)


def trail_settled(film, settled, bare=None, reach=24):
    """(near the edges, elsewhere, map): distance from the settled picture of the same camera."""
    source = settled if bare is None else bare
    off = np.abs(film - settled)
    close = np.stack([comune.grow(edges(one), reach) for one in source])
    return off[close], off[~close], off.max(axis=0)


def trail_alone(film, bare=None):
    """What goes on changing where something has just passed: (values, map)."""
    if len(film) < AFTER + 2:
        return np.array([]), np.zeros(film.shape[1:])
    move = np.diff(film, axis=0)
    found, picture = [], np.zeros(film.shape[1:])
    for t in range(1, len(film) - AFTER):
        source = move if bare is None else np.diff(bare, axis=0)
        here = np.abs(source[t - 1]) > JUMP
        # Nothing else passes while we look.
        here &= (np.abs(source[t : t + AFTER]) < JUMP).all(axis=0)
        left = np.abs(film[t] - film[t + AFTER])
        if bare is not None:
            left = np.maximum(left - np.abs(bare[t] - bare[t + AFTER]), 0)
        found.append(left[here])
        picture = np.maximum(picture, np.where(here, left, 0))
    return np.concatenate(found), picture


def edges(picture, least=2.0):
    out = np.zeros(picture.shape, bool)
    for axis in (0, 1):
        out |= np.abs(picture - comune.shifted(picture, 1, axis)) > least
    return out


def steps(picture, bare=None):
    """(height of the step at each point, points that count). A slope or a gentle curve gives 0."""
    out = np.zeros(picture.shape)
    for axis in (0, 1):
        # Mean of 7 across, then of 3 along: tames fine grain and that of 8 bits.
        across = sum(comune.shifted(picture, k, 1 - axis) for k in range(-3, 4)) / 7
        mean = [sum(comune.shifted(across, -k, axis) for k in range(a, a + 3)) / 3 for a in (-5, -2, 1, 4)]
        # Between two treads: what the slopes on the two sides do not explain.
        jump = mean[2] - mean[1] - ((mean[1] - mean[0]) + (mean[3] - mean[2])) / 2
        out = np.maximum(out, np.abs(jump))
    if bare is None:
        real = comune.grow(edges(picture, 6.0), 6)
    else:
        real = comune.grow(edges(bare, 1.0), 6)
    return out, ~real


def judge(film, bare=None, settled=None, truth=None):
    """All the numbers and the maps of a sequence."""
    told, maps = {"fotogrammi": len(film)}, {}
    if len(film) >= 3:
        one = flicker(film, bare)
        maps["sfarfallio (bianco = 2 L)"] = comune.heat(one, 2)
        told["sfarfallio_medio"] = float(one.mean())
        told["sfarfallio_p95"] = float(np.percentile(one, 95))
    if settled is not None:
        close, away, picture = trail_settled(film, settled, bare)
        maps["scia (bianco = 5 L)"] = comune.heat(picture, 5)
        if close.size:
            told["scia_media"] = float(close.mean())
            told["scia_p95"] = float(np.percentile(close, 95))
        if away.size:
            told["ritardo_lontano_dai_bordi"] = float(away.mean())
    else:
        values, picture = trail_alone(film, bare)
        # A handful of points proves nothing: better no number than a false one.
        if values.size >= 50:
            maps["scia (bianco = 5 L)"] = comune.heat(picture, 5)
            told["scia_media"] = float(values.mean())
            told["scia_p95"] = float(np.percentile(values, 95))
    share, own = [], []
    for i in range(0, len(film), max(1, len(film) // 8)):
        height, good = steps(film[i], None if bare is None else bare[i])
        if truth is not None:
            real, _ = steps(truth[i], None if bare is None else bare[i])
            own.append(100 * float((real[good] > STEP).mean()) if good.any() else 0.0)
            # A true edge of shadow may sit a few points away.
            good &= ~comune.grow(real > STEP, 4)
        share.append(100 * float((height[good] > STEP).mean()) if good.any() else float("nan"))
        if i == 0:
            maps["gradini (bianco = 4 L)"] = comune.heat(np.where(good & (height > STEP), height, 0), 4)
    told["gradini_percento"] = float(np.nanmean(share)) if not np.isnan(share).all() else None
    if own:
        told["gradini_veri_nel_riferimento"] = float(np.mean(own))
    told["fuori_limite"] = [k for k, most in LIMITS.items() if told.get(k) is not None and told[k] > most]
    return told, maps


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("cartella")
    for name in ("nudi", "fermi", "rif"):
        ask.add_argument(f"--{name}")
    ask.add_argument("--mappa")
    ask.add_argument("--json")
    ask.add_argument("--severo", action="store_true", help="esce con errore se un limite e' superato")
    said = ask.parse_args()
    film = frames(said.cartella)
    more = {}
    for name in ("nudi", "fermi", "rif"):
        folder = getattr(said, name)
        more[name] = frames(folder) if folder else None
        same(film, more[name], name)
    told, maps = judge(film, more["nudi"], more["fermi"], more["rif"])
    for name, value in told.items():
        if isinstance(value, float):
            most = f"   (limite {LIMITS[name]})" if name in LIMITS else ""
            print(f"{name:32}{value:8.3f}{most}")
    for name in ("sfarfallio_p95", "scia_p95", "gradini_percento"):
        if told.get(name) is None:
            print(f"{name:32}  non misurabile con questi fotogrammi")
    print("fuori limite:", ", ".join(told["fuori_limite"]) or "niente")
    if said.mappa:
        first = np.repeat(film[0][..., None] / 100, 3, axis=2)
        comune.sheet([("primo fotogramma", first)] + list(maps.items()), said.mappa)
    comune.save_json(said.json, told)
    return 1 if said.severo and told["fuori_limite"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
