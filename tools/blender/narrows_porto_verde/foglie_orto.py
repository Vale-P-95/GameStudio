"""Il foglio degli ortaggi e delle alghe: cavolo, cavolo marino in fiore, porro, cipolla, fava, laminaria e fuco.

    python3 foglie_orto.py CARTELLA_USCITA

Stesso metodo di foglie_porto.py: disegnato guardando piante vere, senza usarne i pixel. Radice in alto, punta in basso.
"""
import shutil
import sys
import tempfile

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter

from foglie_porto import Foglio, griglia, lama, sfuma

PEZZI = {  # x0, y0, x1, y1. Le alghe stanno dove lo shader tiene lucido: x < 768, y fra 512 e 900
    "cavolo_a": (768, 0, 1280, 640), "cavolo_b": (1280, 0, 1792, 640), "marino_a": (768, 640, 1280, 1280), "marino_b": (1280, 640, 1792, 1280),
    "fiori": (0, 0, 512, 512), "fava": (1024, 1280, 1536, 2048), "fiore_fava": (512, 0, 768, 256), "baccello": (512, 256, 640, 512),
    "porro": (1792, 0, 1920, 1280), "gambo": (1920, 0, 1984, 1280), "cipolla": (1984, 0, 2048, 1280),
    "laminaria": (0, 512, 256, 900), "fuco": (256, 512, 704, 900), "cavolo_vecchio": (512, 1280, 1024, 1920), "secca": (0, 1024, 512, 1536),
}


def fogliona(F, box, seme, profilo, tinte, nervi, onde, bolle, passa, buchi=0):
    """Foglia larga: costa grossa, nervi che partono dalla costa e si biforcano, orlo mosso, lamina a bolle fra i nervi."""
    x, y = griglia(box)
    z = np.s_[box[1]:box[3], box[0]:box[2]]
    r = np.random.default_rng(seme)
    meta, alto = (box[2] - box[0]) / 2, box[3] - box[1]
    t = y / alto
    v = (x - meta) / (meta - 6) - 0.05 * np.sin(t * 3 + seme)
    w = PchipInterpolator(*profilo)(t)
    orlo = onde * (np.sin(t * 31 + seme + np.sign(v)) * 0.55 + np.sin(t * 67 + 2 * seme) * 0.3 + np.sin(t * 13 * np.sign(v)) * 0.6) * sfuma(t, 0.12, 0.3)
    w = w * (1 + orlo)
    fuori = np.maximum(np.abs(v) - w, t - 0.985 - 0.02 * np.sin(v * 9 + seme)) * meta
    for _ in range(buchi):  # morsi di lumaca
        cx, cy, R = r.uniform(-0.6, 0.6), r.uniform(0.35, 0.9), r.uniform(6, 17)
        fuori = np.maximum(fuori, R * (1 + 0.22 * np.sin(2 * np.arctan2(y - cy * alto, x - meta - cx * meta) + cx * 9)) - np.hypot(x - meta - cx * meta, y - cy * alto))
    storto = 0.05 * (F.medio[z] - 0.5)
    fase = (t - np.abs(v) * 0.62 + 0.08 * np.sign(v) + storto) * nervi
    lato = np.exp(-(((fase % 1) - 0.5) / (0.055 + 0.03 * (1 - np.abs(v)))) ** 2) * sfuma(np.abs(v), 0.0, 0.1) * (1 - 0.75 * np.abs(v))
    fini = np.exp(-((((t + np.abs(v) * 0.9 + storto * 2) * nervi * 3.1) % 1 - 0.5) / 0.10) ** 2) * 0.35
    costa = np.exp(-(v / (0.10 * (1 - 0.8 * t) + 0.008)) ** 2)
    vene = np.clip(np.maximum(costa, np.maximum(lato * 0.8, fini * 0.6)), 0, 1)
    piena, giovane, nervo, bordo = (np.array(k) for k in tinte)
    c = piena * (1 - t[..., None]) + giovane * t[..., None]
    c = c * (0.74 + 0.42 * F.medio[z] + 0.16 * F.fine[z])[..., None]
    c = c + (nervo - c) * vene[..., None] * 0.85
    c = c + (bordo - c) * (sfuma(np.abs(v) / np.maximum(w, 0.05), 0.86, 1.0) * 0.55)[..., None]
    h = bolle * (np.abs(np.sin(fase * np.pi)) ** 0.7) * (1 - np.abs(v) ** 3) + 4 * F.medio[z] - 7 * lato - 2 * fini + 10 * costa * (1 - t)
    F.metti(box, fuori, c, h, passa)


def grappolo(F, box):
    """Fiori del cavolo marino: tanti, bianchi, a quattro petali, con il cuore verde giallo."""
    x, y = griglia(box)
    r, m = np.random.default_rng(41), (box[2] - box[0]) / 2
    for i in range(95):
        k = i / 95
        a, d = r.uniform(0, 6.28), m * 0.83 * r.random() ** 0.55
        cx, cy, L = m + np.cos(a) * d, m + np.sin(a) * d, m * r.uniform(0.085, 0.125)
        x0, x1, y0, y1 = max(int(cx - L - 2), 0), int(cx + L + 2), max(int(cy - L - 2), 0), int(cy + L + 2)
        q = np.s_[y0:y1, x0:x1]
        dx, dy = x[q] - cx, y[q] - cy
        ang, rr = np.arctan2(dy, dx) + r.uniform(0, 6), np.hypot(dx, dy) / L
        fuori = (rr - (0.52 + 0.46 * np.abs(np.cos(2 * ang)) ** 0.6)) * L
        c = np.array([0.72, 0.73, 0.64]) * (0.55 + 0.5 * k) * (0.72 + 0.28 * np.clip(rr * 1.6, 0, 1))[..., None]
        c = c + (np.array([0.30, 0.34, 0.06]) - c) * (1 - sfuma(rr, 0.10, 0.30))[..., None]
        if i < 22:
            c = c * (0.24, 0.32, 0.16)  # i boccioli sotto
        F.metti((box[0] + x0, box[1] + y0, box[0] + x0 + fuori.shape[1], box[1] + y0 + fuori.shape[0]), fuori, c, 8 * k + 6 * (1 - rr ** 2), 0.5)


def ramo_di_fava(F, box):
    """Una foglia composta: tre coppie di foglioline tonde e grigioverdi sul loro gambo."""
    x, y = griglia(box)
    z = np.s_[box[1]:box[3], box[0]:box[2]]
    meta, alto = (box[2] - box[0]) / 2, box[3] - box[1]
    F.metti(box, np.maximum(np.abs(x - meta) - 5, y - alto * 0.86), np.broadcast_to([0.10, 0.17, 0.045], x.shape + (3,)), 0 * x + 6, 0.4)
    for k, (t, lato) in enumerate(((0.22, -1), (0.27, 1), (0.47, -1), (0.52, 1), (0.71, -1), (0.75, 1))):
        L, W, a = alto * 0.29, alto * 0.115, 0.95 - 0.5 * t
        dx, dy = (x - meta) * lato, y - t * alto
        u, v = (dx * np.sin(a) + dy * np.cos(a)) / L, (dx * np.cos(a) - dy * np.sin(a)) / W
        w = np.sin(np.clip(u, 0, 1) ** 0.8 * np.pi) ** 0.62
        fuori = np.where((u > 0) & (u < 1), (np.abs(v) - w) * W, 9)
        vene = np.exp(-((((u * 6 - np.abs(v) * 1.1) % 1) - 0.5) / 0.10) ** 2) * 0.5 + np.exp(-(v / 0.06) ** 2)
        c = np.array([0.105, 0.195, 0.070]) * (0.72 + 0.4 * F.medio[z] + 0.05 * k)[..., None] + np.array([0.05, 0.075, 0.03]) * np.clip(vene, 0, 1)[..., None]
        F.metti(box, fuori, c, 10 * (1 - v ** 2) - 5 * vene, 0.8)


def fuco(F, box):
    """Alga dei fondali: nastri che si biforcano, bruni, con le vescichette."""
    x, y = griglia(box)
    r, larga, alto = np.random.default_rng(51), box[2] - box[0], box[3] - box[1]

    def ramo(px, py, a, L, W, n):
        qx, qy = px + np.sin(a) * L, py + np.cos(a) * L
        t = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / L ** 2, 0, 1)
        d = np.hypot(x - px - t * (qx - px), y - py - t * (qy - py))
        c = np.array([0.085, 0.052, 0.018]) * (1.5 - 0.22 * n + 0.8 * np.clip(1 - d / W, 0, 1) ** 3)[..., None]
        F.metti(box, d - W * (0.8 + 0.25 * np.sin(t * 9 + a)), c, 6 * np.sqrt(np.clip(1 - (d / W) ** 2, 0, 1)), 0.7)
        if n < 4 and qy < alto - 30:
            for s in (-1, 1):
                ramo(qx, qy, np.clip(a + s * r.uniform(0.28, 0.55), -1.1, 1.1), L * r.uniform(0.72, 0.95), W * 0.9, n + 1)
        if r.random() < 0.6:
            b = np.hypot(x - (px + qx) / 2, y - (py + qy) / 2)
            F.metti(box, b - W * 0.95, np.broadcast_to([0.16, 0.10, 0.03], x.shape + (3,)), 14 * np.sqrt(np.clip(1 - (b / W) ** 2, 0, 1)), 0.5)

    ramo(larga / 2, 4, 0.0, alto * 0.27, 13, 0)


def disegna():
    F = Foglio()
    tondo = ([0, 0.05, 0.16, 0.40, 0.68, 0.88, 1.0], [0.13, 0.17, 0.44, 0.84, 0.92, 0.66, 0.12])
    spatola = ([0, 0.10, 0.24, 0.50, 0.75, 0.92, 1.0], [0.11, 0.13, 0.42, 0.80, 0.86, 0.60, 0.12])
    verde = ([0.075, 0.150, 0.080], [0.130, 0.235, 0.095], [0.42, 0.50, 0.33], [0.17, 0.25, 0.13])
    fogliona(F, PEZZI["cavolo_a"], 3, tondo, verde, 7, 0.05, 16, 0.55)
    fogliona(F, PEZZI["cavolo_b"], 8, tondo, ([0.085, 0.155, 0.105], [0.145, 0.225, 0.125], [0.40, 0.46, 0.34], [0.20, 0.17, 0.17]), 6, 0.07, 18, 0.55, 5)
    fogliona(F, PEZZI["cavolo_vecchio"], 5, tondo, ([0.22, 0.21, 0.055], [0.30, 0.25, 0.07], [0.48, 0.43, 0.22], [0.27, 0.15, 0.05]), 7, 0.09, 12, 0.6, 9)
    marino = ([0.115, 0.185, 0.150], [0.165, 0.245, 0.195], [0.44, 0.50, 0.42], [0.20, 0.17, 0.21])
    fogliona(F, PEZZI["marino_a"], 11, spatola, marino, 5, 0.17, 12, 0.35)
    fogliona(F, PEZZI["marino_b"], 14, spatola, marino, 5, 0.21, 14, 0.35, 3)
    grappolo(F, PEZZI["fiori"])
    ramo_di_fava(F, PEZZI["fava"])
    x, y = griglia(PEZZI["fiore_fava"])
    d = np.hypot((x - 128) / 1.0, (y - 128) / 1.25)
    F.metti(PEZZI["fiore_fava"], d - 92 + 12 * np.sin(3 * np.arctan2(y - 128, x - 128)), np.array([0.70, 0.68, 0.60]) * (1 - 0.88 * np.exp(-((d - 30) / 20) ** 2))[..., None], 8 - d / 14, 0.5)
    lama(F, PEZZI["baccello"], ([0, 0.08, 0.3, 0.8, 1], [0.15, 0.5, 0.85, 0.8, 0.1]), ((0.12, 0.23, 0.05), (0.16, 0.27, 0.07), (0.09, 0.08, 0.03)), -4, 0.4)
    lama(F, PEZZI["porro"], ([0, 0.1, 0.5, 0.85, 1], [0.70, 0.86, 0.90, 0.55, 0.05]), ((0.16, 0.25, 0.13), (0.075, 0.150, 0.110), (0.30, 0.25, 0.10)), 8, 0.45, 0.35)
    lama(F, PEZZI["gambo"], ([0, 1], [0.95, 0.95]), ((0.62, 0.60, 0.46), (0.22, 0.33, 0.14), (0.16, 0.25, 0.12)), -3, 0.3, 0.3)
    lama(F, PEZZI["cipolla"], ([0, 0.2, 0.7, 1], [0.6, 0.85, 0.6, 0.04]), ((0.20, 0.30, 0.10), (0.095, 0.195, 0.070), (0.34, 0.25, 0.09)), -5, 0.5, 0.2)
    lama(F, PEZZI["laminaria"], ([0, 0.08, 0.3, 0.75, 1], [0.12, 0.4, 0.8, 0.86, 0.2]), ((0.070, 0.036, 0.013), (0.125, 0.068, 0.022), (0.06, 0.035, 0.015)), 6, 0.8, 0.5)
    fogliona(F, PEZZI["secca"], 17, spatola, ([0.20, 0.12, 0.055], [0.30, 0.20, 0.09], [0.38, 0.28, 0.15], [0.12, 0.07, 0.03]), 6, 0.2, 14, 0.5, 6)
    fuco(F, PEZZI["fuco"])
    return F


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        disegna().salva(t)
        for coda in ("colore", "normali"):
            shutil.move(f"{t}/foglie_porto_{coda}.webp", f"{sys.argv[1]}/foglie_orto_{coda}.webp")
