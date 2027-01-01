"""La carta nautica sul tavolo della nave nera: pergamena con costa, scandagli e rosa dei venti, senza scritte.

    python3 carta_nave.py        riscrive assets/art/environments/narrows_porto/superfici/carta_nave.webp
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

QUI = Path(__file__).resolve()
FILE = QUI.parents[4] / "assets/art/environments/narrows_porto/superfici/carta_nave.webp"
L, H, K = 1024, 592, 2  # si disegna al doppio e si riduce
INCHIOSTRO, ROSSO = (58, 40, 28), (126, 48, 34)


def nuvola(caso, celle):
    """Macchie morbide fra -1 e 1: piu' grandi quanto meno sono le celle."""
    q = caso.random((max(2, celle * H // L), celle)).astype(np.float32)
    q = np.asarray(Image.fromarray(q).resize((L, H), Image.BICUBIC))
    return (q - q.mean()) / (np.abs(q - q.mean()).max() + 1e-6)


def costa(caso, x0, x1, y0, ampia):
    t = np.linspace(0, 1, 420)
    y = sum(ampia / f ** 0.9 * np.sin(t * f * 6.0 + caso.uniform(0, 6.3)) for f in (1, 2.3, 5.1, 11, 23, 47))
    return [(float(a), float(b)) for a, b in zip((x0 + (x1 - x0) * t) * K, (y0 + y) * K)]


def disegna():
    caso = np.random.default_rng(17)
    carta = Image.new("L", (L * K, H * K), 0)
    rosso = Image.new("L", carta.size, 0)
    d, r = ImageDraw.Draw(carta), ImageDraw.Draw(rosso)
    for m, g in ((26, 3), (34, 1)):  # cornice doppia, divisa in gradi
        d.rectangle([m * K, m * K, (L - m) * K, (H - m) * K], outline=230, width=g)
    for i in range(0, 60):
        x = 34 + i * (L - 68) / 60
        if i % 2:
            for y in (26, H - 34):
                d.rectangle([x * K, y * K, (x + (L - 68) / 60) * K, (y + 8) * K], fill=215)
    cx, cy = 790 * K, 420 * K
    for i in range(32):  # le linee di rotta escono dalla rosa
        a = i * math.tau / 32
        d.line([cx, cy, cx + math.cos(a) * 2400, cy + math.sin(a) * 2400], fill=50 if i % 2 else 95, width=1)
    sopra, sotto = costa(caso, 34, 990, 175, 34), costa(caso, 34, 640, 455, 30)
    for riva, verso in ((sopra, -1), (sotto, 1)):
        d.line(riva, fill=245, width=6, joint="curve")
        for i in range(0, len(riva), 3):  # tratteggio verso terra
            x, y = riva[i]
            d.line([x, y, x + 3, y + verso * caso.uniform(10, 24)], fill=150, width=2)
        for i in range(8, len(riva) - 8, 26):  # monti a mezza costa
            x, y = riva[i][0] + caso.uniform(-10, 10), riva[i][1] + verso * caso.uniform(70, 120)
            if 90 < y < H * K - 90:
                d.line([x - 20, y + 14, x, y - 16, x + 22, y + 14], fill=190, width=3)
                d.line([x + 4, y - 8, x + 9, y + 10], fill=150, width=2)
    for x, y, q in ((420, 300, 24), (470, 322, 11), (560, 285, 15)):  # isole
        a = np.linspace(0, math.tau, 60)
        g = q * (1 + 0.16 * np.sin(a * 3 + x) + 0.08 * np.sin(a * 7))
        d.line([((x + math.cos(b) * k * 1.5) * K, (y + math.sin(b) * k) * K) for b, k in zip(a, g)], fill=240, width=4)
    for _ in range(90):  # scandagli: gruppi di punti, niente numeri da leggere
        x, y = caso.uniform(60, 960), caso.uniform(235, 400)
        for k in range(int(caso.integers(1, 4))):
            d.ellipse([(x + k * 5) * K - 2, y * K - 2, (x + k * 5) * K + 2, y * K + 2], fill=170)
    rotta = [(60, 372), (210, 345), (350, 358), (500, 352), (640, 300), (742, 262)]
    for a, b in zip(rotta, rotta[1:]):  # la rotta a trattini
        for k in np.arange(0, 1, 0.09):
            p, q = (tuple((a[i] + (b[i] - a[i]) * v) * K for i in (0, 1)) for v in (k, k + 0.05))
            r.line([*p, *q], fill=235, width=5)
    for i in range(16):  # la rosa dei venti
        a, lungo = i * math.tau / 16, (78, 34, 54, 34)[i % 4] * K
        p = [(cx + math.cos(a + s) * q, cy + math.sin(a + s) * q) for s, q in ((0, lungo), (0.2, 15 * K), (0, 0), (-0.2, 15 * K))]
        (r if i % 4 == 0 else d).polygon(p[:3], fill=235)
        d.line([p[0], p[3], p[2]], fill=215, width=2)
    for q in (60, 64):
        d.ellipse([cx - q * K, cy - q * K, cx + q * K, cy + q * K], outline=190, width=2)
    fondo = np.array([222, 200, 156], np.float32)[None, None] * (1 + 0.05 * nuvola(caso, 7) + 0.03 * nuvola(caso, 40) + 0.025 * nuvola(caso, 300))[..., None]
    fibre = np.asarray(Image.fromarray((caso.random((H, L)) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)).resize((L, H)), np.float32) / 255 - 0.5
    fondo *= (1 + 0.10 * fibre)[..., None]
    x, y = np.meshgrid(np.linspace(-1, 1, L), np.linspace(-1, 1, H))
    orlo = np.clip((np.maximum(np.abs(x), np.abs(y)) - 0.80 + 0.07 * nuvola(caso, 14)) / 0.2, 0, 1)  # annerita dalle mani
    fondo *= 1 - orlo[..., None] * np.array([0.30, 0.38, 0.48])
    alone = np.hypot((x - 0.50) * 1.73, y + 0.45)  # il giro lasciato da una tazza
    fondo *= 1 - (0.20 * np.exp(-((alone - 0.28) / 0.018) ** 2) + 0.05 * (alone < 0.28))[..., None]
    for v in (-0.34, 0.33):  # le pieghe
        fondo *= 1 - (0.20 * np.exp(-((x - v) / 0.0035) ** 2))[..., None]
    fondo *= 1 - (0.20 * np.exp(-((y - 0.02) / 0.006) ** 2))[..., None]
    sbiadito = 0.80 + 0.16 * nuvola(caso, 9)
    for strato, colore in ((carta, INCHIOSTRO), (rosso, ROSSO)):
        m = (np.asarray(strato.resize((L, H), Image.LANCZOS), np.float32) / 255 * sbiadito)[..., None]
        fondo = fondo * (1 - m) + np.array(colore, np.float32) * m
    return Image.fromarray(np.clip(fondo, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    disegna().save(FILE, quality=92, method=6)
