#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
Error of a fast air against the reference, light and transmittance apart.

  python3 confronta.py RIF_aria.bin METODO_aria.bin [--mappa errore.png] [--json esito.json] [--severo]

Both files: width x height x 4 floats at 32 bit, row by row from the top (light rgb, then T), with
`<name>.json` next to `<name>_aria.bin` holding `larghezza` and `altezza`; a `.npy` works too.
"""

import argparse
from pathlib import Path

import numpy as np

import comune

# Proposals to be confirmed: (mean, 95th percentile). Set so that the reference walked with only 16
# steps, which shows cut and torn shafts in `muro`, `bosco` and `casa`, is turned down there.
LIMITS = {"luce": (0.015, 0.05), "trasmittanza": (0.01, 0.03), "chiarezza": (0.3, 1.0)}


def near_edges(distance, reach=2):
    """Points within `reach` of a jump of more than 10% in distance."""
    far = np.minimum(distance, 400.0)
    jump = np.zeros(far.shape, bool)
    for axis in (0, 1):
        for by in (-1, 1):
            jump |= np.abs(comune.shifted(far, by, axis) / far - 1) > 0.1
    return comune.grow(jump, reach)


def compare(truth, method, distance=None, scene=None):
    """Numbers and error maps. Light errors are shares of the 95th percentile of the true light."""
    if truth.shape != method.shape:
        raise SystemExit(f"misure diverse: {truth.shape} e {method.shape}. Rifare il metodo alla stessa misura")
    broken = int((~np.isfinite(method)).any(axis=-1).sum())
    method = np.nan_to_num(method, nan=0.0, posinf=0.0, neginf=0.0)
    unit = max(np.percentile(truth[..., :3] @ comune.LUMA, 95), 1e-9)
    light = np.abs(method[..., :3] - truth[..., :3]).max(axis=-1) / unit
    signed = (method - truth)[..., :3] @ comune.LUMA / unit
    through = np.abs(method[..., 3] - truth[..., 3])
    maps = {"luce": light, "trasmittanza": through, "segno": signed}
    if scene is not None:
        seen = [comune.lightness((scene * a[..., 3:] + a[..., :3]) @ comune.LUMA) for a in (truth, method)]
        maps["chiarezza"] = np.abs(seen[1] - seen[0])
    told = {"punti_rotti": broken, "luce_di_riferimento": unit}
    edges = near_edges(distance) if distance is not None else None
    for name, one in maps.items():
        if name == "segno":
            told["luce_scarto_con_segno"] = float(one.mean())
            continue
        told[name] = {"medio": float(one.mean()), "p95": float(np.percentile(one, 95)), "massimo": float(one.max())}
        if edges is not None and edges.any() and not edges.all():
            told[name]["medio_ai_bordi"] = float(one[edges].mean())
            told[name]["medio_altrove"] = float(one[~edges].mean())
    told["passa"] = broken == 0 and all(
        told[k]["medio"] <= m and told[k]["p95"] <= p for k, (m, p) in LIMITS.items() if k in told
    )
    return told, maps


def beside(path, what, channels):
    other = Path(str(path).replace("_aria.", f"_{what}."))
    return comune.read_raw(other, channels) if other != Path(path) and other.exists() else None


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("riferimento")
    ask.add_argument("metodo")
    ask.add_argument("--mappa", help="PNG con le mappe dell'errore")
    ask.add_argument("--json")
    ask.add_argument("--severo", action="store_true", help="esce con errore se non passa")
    said = ask.parse_args()
    truth = comune.read_raw(said.riferimento, 4)
    method = comune.read_raw(said.metodo, 4)
    scene = beside(said.riferimento, "scena", 4)
    told, maps = compare(
        truth, method, beside(said.riferimento, "distanza", 1), None if scene is None else scene[..., :3]
    )
    print(f"{'':14}{'medio':>9}{'95%':>9}{'massimo':>9}{'ai bordi':>10}{'altrove':>9}")
    for name in ("luce", "trasmittanza", "chiarezza"):
        if name in told:
            one = told[name]
            sides = [one.get(k, float("nan")) for k in ("medio_ai_bordi", "medio_altrove")]
            print(f"{name:14}{one['medio']:9.4f}{one['p95']:9.4f}{one['massimo']:9.3f}{sides[0]:10.4f}{sides[1]:9.4f}")
    print(f"luce in piu' (+) o in meno (-): {told['luce_scarto_con_segno']:+.4f}; punti rotti: {told['punti_rotti']}")
    print("PASSA" if told["passa"] else "NON PASSA", "limiti (medio, 95%):", LIMITS)
    if said.mappa:
        unit = told["luce_di_riferimento"]
        panels = [
            ("luce del riferimento", comune.to_srgb(truth[..., :3] / unit * 0.6)),
            ("luce del metodo", comune.to_srgb(np.nan_to_num(method[..., :3]) / unit * 0.6)),
            ("errore della luce (bianco = 20%)", comune.heat(maps["luce"], 0.2)),
            ("errore della trasmittanza (bianco = 0,1)", comune.heat(maps["trasmittanza"], 0.1)),
            ("rosso = troppa luce, blu = poca (pieno = 20%)", comune.two_ways(maps["segno"], 0.2)),
        ]
        if "chiarezza" in maps:
            panels.append(("errore visto, in chiarezza L (bianco = 5)", comune.heat(maps["chiarezza"], 5)))
        comune.sheet(panels, said.mappa)
    comune.save_json(said.json, told)
    return 1 if said.severo and not told["passa"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
