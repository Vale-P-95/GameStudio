#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
The sheet of the race, out/confronto/foglio.jpg: `python3 foglio.py`, after misura.py foto and vetri."""

import numpy as np
from PIL import Image

import misura
from misura import OUT, comune, confronta, raw, seen


def crop(name, box):
    with Image.open(OUT / f"{name}.png") as image:
        return np.asarray(image.convert("RGB").crop(box).resize((640, 360), Image.Resampling.NEAREST)) / 255


def main():
    panels = []
    for view in misura.VIEWS:
        truth, scene = raw(f"{view}_piena_rif_aria"), raw(f"{view}_piena_rif_scena")[..., :3]
        errors = []
        for method in ("celle", "formula"):
            _, maps = confronta.compare(truth, misura.air_of(view, "piena", method), None, scene)
            errors.append((f"errore di {method} in L (bianco = 5)", comune.heat(maps["chiarezza"], 5)))
        panels += [
            (f"{view}: {what}", comune.read_picture(OUT / f"{view}_piena_{name}.png"))
            for what, name in (("riferimento", "rif"), ("celle", "celle"), ("formula", "formula"))
        ] + errors
    truth = np.load(OUT / "vetri_vero.npy")
    got = {n: raw(f"valle_vetri_{n}_finale") for n in ("celle", "formula")}
    show = lambda a: comune.to_srgb(a[..., :3] * 1.2)
    panels += [("fiamma, vetro, acqua: vero", show(truth))]
    panels += [(n, show(a)) for n, a in got.items()]
    panels += [(f"errore di {n} in L (bianco = 10)", comune.heat(np.abs(seen(a) - seen(truth)), 10)) for n, a in got.items()]
    box = (190, 60, 350, 150)
    panels += [
        (f"MSAA 4x, foglie x4: {what}", crop(name, box))
        for what, name in (("senz'aria", "bosco_piena_nuda_msaa"), ("celle", "bosco_piena_celle_msaa"), ("formula, orlo azzurro", "bosco_piena_formula_msaa"))
    ]
    panels += [(f"in moto, casa foto 12: {n}", comune.read_picture(OUT / f"moto/casa_{n}/12.png")) for n in ("celle", "formula")]
    comune.sheet(panels, OUT / "foglio.jpg", 5)


if __name__ == "__main__":
    main()
