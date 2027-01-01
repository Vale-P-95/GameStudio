"""Impagina le foto scattate in Godot: l'indice di tutte le superfici e la tavola con la foto vera accanto.

python3 tavola.py <cartella foto: NOME_vicino.png, NOME_lontano.png> <cartella foto vere: NOME.jpg> <indice.jpg> <tavola.jpg>
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FOTO, VERE = Path(sys.argv[1]), Path(sys.argv[2])
CARATTERE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def scritta(t, dove, testo, grande):
    t.text(dove, testo, fill=(235, 232, 225), font=ImageFont.truetype(CARATTERE, grande))


def riquadro(f, lato):
    i = Image.open(f).convert("RGB")
    m = min(i.size)
    x, y = (i.width - m) // 2, (i.height - m) // 2
    return i.crop((x, y, x + m, y + m)).resize((lato, lato), Image.LANCZOS)


def indice(esce):
    nomi = sorted(f.name[: -len("_vicino.png")] for f in FOTO.glob("*_vicino.png"))
    p, col = 260, 6
    s = Image.new("RGB", (col * (p + 8), -(-len(nomi) // col) * (p + 30)), (28, 27, 26))
    t = ImageDraw.Draw(s)
    for i, n in enumerate(nomi):
        x, y = i % col * (p + 8), i // col * (p + 30)
        scritta(t, (x + 4, y + 4), n, 15)
        s.paste(riquadro(FOTO / f"{n}_vicino.png", p), (x, y + 26))
    s.save(esce, quality=86)


def tavola(esce):
    nomi = sorted(f.stem for f in VERE.glob("*.jpg"))
    p, alto = 440, 34
    s = Image.new("RGB", (6 * p + 40, 60 + -(-len(nomi) // 2) * (p + alto)), (28, 27, 26))
    t = ImageDraw.Draw(s)
    for c in (0, 3 * p + 40):
        for k, d in enumerate(("Foto vera", "Godot, da 1,35 m", "Godot, da 6,5 m")):
            scritta(t, (c + k * p + 8, 14), d, 24)
    for i, n in enumerate(nomi):
        x, y = i % 2 * (3 * p + 40), 60 + i // 2 * (p + alto)
        scritta(t, (x + 8, y + 5), n, 19)
        for k, f in enumerate((VERE / f"{n}.jpg", FOTO / f"{n}_vicino.png", FOTO / f"{n}_lontano.png")):
            s.paste(riquadro(f, p - 4), (x + k * p, y + alto))
    s.save(esce, quality=90)


if __name__ == "__main__":
    indice(sys.argv[3])
    tavola(sys.argv[4])
