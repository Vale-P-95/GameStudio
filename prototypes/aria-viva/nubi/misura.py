#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Lightness, chroma and saturation of the distance planes against docs/ricerche/aria-volume/04.

Usage: python3 nubi/misura.py [view...]   (after resa.gd). Exits 1 if a plane test is failed.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent.parent / "out" / "nubi"
BANDS = {"vicino": (1, 0, 0), "medio": (0, 1, 0), "cresta1": (0, 0, 1),
         "cresta2": (1, 1, 0), "cresta3": (0, 1, 1), "cielo": (1, 1, 1)}


def lab(rgb):
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ m.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def load(name):
    return np.asarray(Image.open(OUT / name).convert("RGB"), np.float64) / 255.0


def stats(pixels):
    values = lab(pixels)
    light = values[:, 0]
    top, low = pixels.max(1), pixels.min(1)
    return {
        "L": light.mean(), "nero": np.percentile(light, 5),
        "contr": np.percentile(light, 95) - np.percentile(light, 5),
        "croma": np.hypot(values[:, 1], values[:, 2]).mean(),
        "sat": ((top - low) / np.maximum(top, 1e-3)).mean(),
        "hex": "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in pixels.mean(0)),
        "b": values[:, 2].mean(),
    }


def main():
    views = sys.argv[1:] or ["creste", "valle"]
    failed = []
    for view in views:
        code = load(f"{view}_bande.png")
        masks = {n: (np.abs(code - np.array(c)).max(2) < 0.3) for n, c in BANDS.items()}
        for hour in ["basso", "alto"]:
            table = {}
            for variant in ["nuda", "sereno", "nubi", "coperto"]:
                picture = load(f"{view}_{hour}_{variant}.png")
                table[variant] = {n: stats(picture[m]) for n, m in masks.items() if m.sum() > 150}
            for variant in ["nuda", "sereno", "nubi"]:
                print(f"\n== {view}, sole {hour}, {variant}")
                print("  piano      L  nero contr croma   sat  b*    tinta")
                for name, s in table[variant].items():
                    print("  %-8s %4.0f  %4.0f  %4.0f  %4.0f  %4.2f %4.0f  %s" % (
                        name, s["L"], s["nero"], s["contr"], s["croma"], s["sat"], s["b"], s["hex"]))
            clear, bare = table["sereno"], table["nuda"]
            planes = [n for n in clear if n != "cielo"]
            near, last = planes[0], planes[-1]
            b1 = clear[near]["nero"] - bare[near]["nero"]
            b2 = clear[last]["nero"] - clear[near]["nero"]
            steps = [clear[b]["L"] - clear[a]["L"] for a, b in zip(planes[1:], planes[2:])]
            b4 = clear[last]["contr"] / max(clear[near]["contr"], 1e-3)
            b5 = clear[last]["sat"] / max(clear[near]["sat"], 1e-3)
            b6 = [clear[n]["L"] - table["coperto"][n]["L"] for n in planes[2:]]
            sky_gap = clear["cielo"]["L"] - clear[last]["L"]
            print(f"\n  B1 nero vicino +{b1:.1f} (entro +2, bocciato > +4)")
            print(f"  B2 nero ultimo - vicino {b2:+.0f} (+40..+55 aperto, bocciato < +20)")
            print("  B3 scalini medio>c1, c1>c2, c2>c3: " + " ".join(f"{s:+.1f}" for s in steps)
                  + " (+8..+12, bocciato < 4)")
            print(f"  B4 contrasto fondo/vicino {b4:.2f} (solo nota: le creste di prova sono a tinta piatta)")
            print(f"  B5 saturazione fondo/vicino {b5:.2f} (0,3..0,6)")
            print("  B6 piani lontani, sole meno ombra di nuvola: " + " ".join(f"{v:+.0f}" for v in b6)
                  + " (+18..+28, bocciato < 10)")
            print(f"  cielo - ultima cresta {sky_gap:+.0f}; croma ultima cresta in sole/ombra "
                  f"{clear[last]['croma']:.0f}/{table['coperto'][last]['croma']:.0f}; b* "
                  f"{clear[last]['b']:+.0f}/{table['coperto'][last]['b']:+.0f} (ombra < 0 = blu)")
            tag = f"{view} {hour}"
            if b1 > 4:
                failed.append(tag + " B1")
            # B2 needs something dark in the near band: a sunlit meadow says nothing.
            if b2 < 20 and clear[near]["nero"] <= 20:
                failed.append(tag + " B2")
            # Only crest against crest: the same material, as the target asks.
            if view == "creste" and min(steps[1:], default=99) < 4:
                failed.append(tag + " B3")
            if max(b6, default=0) < 10:
                failed.append(tag + " B6")
    print("\nBOCCIATI: " + (", ".join(failed) if failed else "nessuno"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
