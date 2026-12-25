#!/usr/bin/env python3
"""PROTOTYPE - NOT FOR PRODUCTION
Is it air, or a grey veil? Measures a finished picture on the boxes of its view and holds it
against the targets B1-B8 of docs/ricerche/aria-volume/04-resa-e-bersagli.md.

  python3 resa.py foto.png --vista bosco --nuda nuda.png [--riquadro vicino=476,110,512,300]
                  [--disegno riquadri.png] [--json esito.json] [--severo]

Boxes are x0,y0,x1,y1 on a 640x360 grid, whatever the size of the picture. An empty value
(`--riquadro medio=`) removes a box, and with it the targets that need it.
"""

import argparse

import numpy as np
from PIL import Image, ImageDraw

import comune

# `luogo` picks the targets. The planes of a view go from near to far; `stesso` = same material.
VIEWS = {
    "bosco": {
        "luogo": "bosco",
        "piani": ["vicino", "medio", "lontano", "fondo"],
        "stesso": True,
        "riquadri": {
            "vicino": (476, 110, 512, 300),
            "medio": (270, 180, 281, 290),
            "lontano": (377, 125, 392, 185),
            "fondo": (244, 190, 246, 206),
            "aria_sole": (355, 75, 385, 100),
            "aria_ombra": (405, 95, 445, 118),
            "raggio_alto": (374, 68, 384, 76),
            "accanto_alto": (415, 60, 440, 76),
        },
    },
    "valle": {
        # The nearest ground is 25 m away: no foreground here, so B1, B2, B4 and B5 are left out.
        "luogo": "aperto",
        "piani": ["medio", "lontano", "fondo"],
        "stesso": False,
        "riquadri": {
            "medio": (400, 246, 450, 268),
            "lontano": (390, 105, 470, 128),
            "fondo": (90, 65, 200, 95),
            "aria_sole": (170, 143, 215, 158),
            "aria_ombra": (250, 188, 300, 200),
        },
    },
    "casa": {
        "luogo": "interno",
        "piani": ["vicino"],
        "stesso": False,
        "riquadri": {
            "vicino": (100, 310, 300, 350),
            "raggio_alto": (460, 212, 500, 232),
            "accanto_alto": (410, 190, 435, 212),
            "raggio_piede": (465, 258, 490, 272),
            "accanto_piede": (405, 262, 430, 285),
        },
    },
    "creste": {
        "luogo": "aperto",
        "piani": ["vicino", "medio", "fondo"],
        "stesso": False,
        "riquadri": {
            "vicino": (330, 325, 440, 355),
            "medio": (314, 224, 328, 240),
            "fondo": (200, 142, 340, 170),
            "aria_sole": (562, 95, 590, 112),
            "aria_ombra": (450, 198, 470, 212),
        },
    },
    "muro": {
        "luogo": "aperto",
        "piani": ["vicino", "medio", "fondo"],
        "stesso": False,
        "riquadri": {
            "vicino": (230, 325, 330, 352),
            "medio": (385, 138, 432, 158),
            "fondo": (60, 60, 220, 100),
            "aria_sole": (545, 20, 585, 42),
            "aria_ombra": (560, 220, 620, 280),
            "raggio_alto": (621, 98, 628, 103),
            "accanto_alto": (595, 98, 606, 103),
            "raggio_piede": (520, 223, 527, 229),
            "accanto_piede": (544, 223, 558, 229),
        },
    },
}
# Per place: (low, high) wanted.
RISE = {"bosco": (30, 40), "aperto": (40, 55)}
CONTRAST = {"bosco": (0.7, 0.8), "aperto": (0.3, 0.5)}
BLACK = {"bosco": 10, "aperto": 20}
SHAFT = {"bosco": (3, 6), "aperto": (3, 6), "interno": (1.8, 2.5)}


def measure(picture, box):
    """Lightness, black, contrast, saturation, tint and linear light of one box (640x360 grid)."""
    height, width = picture.shape[:2]
    x0, x1 = (round(v * width / 640) for v in (box[0], box[2]))
    y0, y1 = (round(v * height / 360) for v in (box[1], box[3]))
    part = picture[max(y0, 0) : max(y1, y0 + 1), max(x0, 0) : max(x1, x0 + 1)].reshape(-1, 3)
    if part.size == 0:
        raise SystemExit(f"riquadro fuori dalla foto: {box}")
    linear = comune.to_linear(part)
    all_l = comune.lightness(linear @ comune.LUMA)
    mean = linear.mean(axis=0)
    tint = comune.lab(mean)
    top = part.max(axis=1)
    return {
        "L": float(all_l.mean()),
        "nero": float(np.percentile(all_l, 5)),
        "contrasto": float(np.percentile(all_l, 95) - np.percentile(all_l, 5)),
        "sat": float(np.mean((top - part.min(axis=1)) / np.maximum(top, 1e-6))),
        "croma": float(np.hypot(tint[1], tint[2])),
        "a": float(tint[1]),
        "b": float(tint[2]),
        "luce": float(mean @ comune.LUMA),
        "colore": "#%02X%02X%02X" % tuple(int(round(c * 255)) for c in comune.to_srgb(mean)),
    }


def verdict(value, wanted, rejected):
    if rejected:
        return "BOCCIATO"
    return "centrato" if wanted[0] <= value <= wanted[1] else "fuori misura"


def judge(boxes, bare, place, planes, same):
    """List of (target, what, value, wanted, verdict) from the measures of the boxes."""
    out = []

    def add(target, what, value, wanted, rejected):
        out.append((target, what, float(value), wanted, verdict(value, wanted, rejected)))

    near = boxes.get("vicino")
    planes = [p for p in planes if p in boxes]
    if near and bare:
        up = near["nero"] - bare["vicino"]["nero"]
        add("B1", "nero vicino, quanto sale con l'aria", up, (-99, 2), up > 4)
    # An absolute black makes sense only where the bare picture has one.
    if near and place in BLACK and (not bare or bare["vicino"]["nero"] <= BLACK[place]):
        add("B1", "nero vicino, valore", near["nero"], (0, BLACK[place]), near["nero"] > BLACK[place] + 4)
    if len(planes) > 1 and planes[0] == "vicino" and place in RISE:
        end = boxes[planes[-1]]
        up = end["nero"] - near["nero"]
        add("B2", "nero del fondo meno nero vicino", up, RISE[place], up < 20)
        # Plain untextured things have no contrast to lose: the ratio would mean nothing.
        if near["contrasto"] >= 5:
            ratio = end["contrasto"] / near["contrasto"]
            add("B4", "contrasto del fondo / vicino", ratio, CONTRAST[place], ratio < 0.2)
        ratio = end["sat"] / max(near["sat"], 1e-6)
        add("B5", "saturazione del fondo / vicino", ratio, (0.3, 0.6), end["croma"] < 3)
    if same:
        for a, b in zip(planes, planes[1:]):
            up = boxes[b]["L"] - boxes[a]["L"]
            add("B3", f"scalino {a} -> {b}", up, (8, 12), up < 4)
    if "aria_sole" in boxes and "aria_ombra" in boxes:
        sun, shade = boxes["aria_sole"], boxes["aria_ombra"]
        gap = sun["L"] - shade["L"]
        add("B6", "aria al sole meno aria in ombra", gap, (18, 28), gap < 10)
        # Under 5 in the plane of the hues two flat patches look like the same tint (our choice).
        apart = float(np.hypot(sun["a"] - shade["a"], sun["b"] - shade["b"]))
        add("B7", "distanza fra le due tinte", apart, (5, 99), apart < 5)
        add("B7", "croma dell'aria al sole", sun["croma"], (12, 27), False)
        blue = shade["b"] < 0
        add("B7", "croma dell'aria in ombra", shade["croma"], (2, 24 if blue else 6), False)
        add("B7", "ombra piu' fredda del sole (giallo-blu)", sun["b"] - shade["b"], (0, 99), shade["b"] >= sun["b"])
    ratios = {}
    for part, wanted in (("alto", SHAFT[place]), ("piede", (1.8, 2.5) if place == "interno" else (2, 2.5))):
        if f"raggio_{part}" in boxes and f"accanto_{part}" in boxes:
            ratio = boxes[f"raggio_{part}"]["luce"] / max(boxes[f"accanto_{part}"]["luce"], 1e-6)
            ratios[part] = ratio
            # Only the top is rejected for being weak: the foot of a shaft is meant to fade.
            add("B8", f"raggio / aria accanto, {part}", ratio, wanted, part == "alto" and ratio < 1.5)
    if len(ratios) == 2 and place != "interno":
        fall = ratios["alto"] / ratios["piede"]
        add("B8", "raggio: alto / piede (deve morire in basso)", fall, (1.1, 99), fall <= 1.0)
    return out


def draw_boxes(path, boxes, out):
    with Image.open(path) as image:
        big = image.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(big)
    for name, box in boxes.items():
        draw.rectangle([v * 2 for v in box], outline=(255, 60, 60), width=2)
        comune.text(draw, (box[0] * 2 + 3, box[1] * 2 + 2), name)
    big.save(out)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("foto")
    ask.add_argument("--vista", choices=sorted(VIEWS), required=True)
    ask.add_argument("--nuda", help="la stessa vista senz'aria (serve a B1)")
    ask.add_argument("--riquadro", action="append", default=[], metavar="NOME=x0,y0,x1,y1")
    ask.add_argument("--disegno", help="PNG con i riquadri sopra la foto")
    ask.add_argument("--json")
    ask.add_argument("--severo", action="store_true", help="esce con errore se c'e' un bocciato")
    said = ask.parse_args()
    view = VIEWS[said.vista]
    boxes = dict(view["riquadri"])
    known = set().union(*(v["riquadri"] for v in VIEWS.values()))
    for one in said.riquadro:
        name, _, numbers = one.partition("=")
        if name not in known:
            ask.error(f"riquadro sconosciuto: {name}. Nomi: {', '.join(sorted(known))}")
        boxes.pop(name, None)
        if numbers:
            box = tuple(float(v) for v in numbers.split(","))
            if len(box) != 4 or box[0] >= box[2] or box[1] >= box[3]:
                ask.error(f"riquadro non valido: {one}")
            boxes[name] = box
    picture = comune.read_picture(said.foto)
    found = {name: measure(picture, box) for name, box in boxes.items()}
    bare = None
    if said.nuda:
        other = comune.read_picture(said.nuda)
        bare = {name: measure(other, box) for name, box in boxes.items()}
    print(f"{'riquadro':15}{'L':>6}{'nero':>6}{'contr':>7}{'sat':>6}{'croma':>7}  colore    senz'aria: L, nero")
    for name, one in found.items():
        was = f"{bare[name]['L']:12.1f}{bare[name]['nero']:6.1f}" if bare else ""
        print(
            f"{name:15}{one['L']:6.1f}{one['nero']:6.1f}{one['contrasto']:7.1f}{one['sat']:6.2f}"
            f"{one['croma']:7.1f}  {one['colore']}{was}"
        )
    results = judge(found, bare, view["luogo"], view["piani"], view["stesso"])
    print()
    for target, what, value, wanted, word in results:
        low, high = ("" if abs(v) == 99 else f"{v:g}" for v in wanted)
        print(f"{target}  {word:13}{what:45}{value:7.2f}   voluto {low}..{high}")
    if said.disegno:
        draw_boxes(said.foto, boxes, said.disegno)
    missing = [f"B{i}" for i in range(1, 9) if f"B{i}" not in {r[0] for r in results}]
    if missing:
        print("non misurabili in questa vista:", ", ".join(missing))
    rejected = [r for r in results if r[4] == "BOCCIATO"]
    print(f"\nbocciati {len(rejected)}, centrati {sum(r[4] == 'centrato' for r in results)}, su {len(results)}")
    keys = ("bersaglio", "misura", "valore", "voluto", "esito")
    comune.save_json(said.json, {"riquadri": found, "esiti": [dict(zip(keys, r)) for r in results]})
    return 1 if said.severo and rejected else 0


if __name__ == "__main__":
    raise SystemExit(main())
