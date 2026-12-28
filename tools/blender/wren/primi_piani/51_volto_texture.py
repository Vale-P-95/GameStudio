"""Rifinisce le texture del volto di Wren per i primi piani, dipingendo per anatomia.

uso: 51_volto_texture.py T_colore.png f_normale.png T_rugosita.png pos_testa.npy cartella

Meno lentiggini, barba a peli corti e radi, pori e grana nella normale, pieghe delle labbra, naso piu' lucido,
sopracciglia non piu' opache. Scrive T_colore_x.png, f_normale_x.png, T_rugosita_x.png.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

f_col, f_nor, f_rug, f_pos, dove = sys.argv[1:6]
G = nd.gaussian_filter
im = np.asarray(Image.open(f_col).convert("RGB")).astype(np.float32)
L = im.shape[0]
P = np.load(f_pos)
k = L // P.shape[0]
P = np.stack([nd.zoom(P[..., i], k, order=1) for i in range(3)], -1)
x, y, z = P[..., 0], P[..., 1], P[..., 2]
rng = np.random.default_rng(51)


def mezza(a, s):  # sfocature larghe a un quarto della misura
    b = a.reshape(L // 4, 4, L // 4, 4).mean((1, 3))
    return np.clip(nd.zoom(G(b, s / 4), 4, order=1), a.min(), a.max())


def dist(cx, cy, cz):
    return np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) * 1000


luma = im.mean(2)
c_occhio = np.minimum(dist(0.032, -0.085, 1.675), dist(-0.032, -0.085, 1.675))
pelle = (z > 1.5).astype(np.float32) * np.clip((mezza(luma, 24) - 92) / 25, 0, 1)
viso = pelle * np.clip((-y - 0.02) / 0.02, 0, 1)
bocca = (dist(0, -0.098, 1.618) < 34) & (y < -0.075)
labbra = np.clip((mezza(im[..., 0] - im[..., 1], 6) - 40) / 8, 0, 1) * bocca * (np.abs(z - 1.618) < 0.0125) * (luma > 60)
fuori_lab = 1 - np.clip(mezza(labbra, 6) * 2.0, 0, 1)
palpebra = np.clip((c_occhio - 13) / 5, 0, 1)

# 1. lentiggini e vecchi trattini: li copre il colore piu' chiaro li' intorno
chiuso = np.stack([G(nd.grey_closing(im[..., i], size=(17, 17)), 2.5) for i in range(3)], -1)
macchia = np.clip((chiuso.mean(2) - luma - 5) / 10, 0, 1)
zona_b = np.clip((1.646 - z) / 0.008, 0, 1) * viso * fuori_lab * (dist(0, -0.115, 1.645) > 17)
barba = np.clip(mezza(macchia * zona_b, 44) * 5.5, 0, 1) * zona_b
via = np.maximum(0.55 * palpebra, np.clip(barba * 3, 0, 1) * 0.95) * viso * fuori_lab
nuova = im + (chiuso - im) * (G(macchia, 1.2) * via)[..., None]

# 2. barba di due giorni: peli corti, piu' fitti su mento e baffi
nuova *= 1 - 0.13 * barba[..., None] * np.array([1.0, 0.92, 0.82])
S = 2
tela = Image.new("L", (L * S, L * S), 0)
d = ImageDraw.Draw(tela)
passo = 15
gy, gx = np.mgrid[0:L:passo, 0:L:passo]
py = np.clip(gy + rng.integers(0, passo, gy.shape), 0, L - 1).ravel()
px = np.clip(gx + rng.integers(0, passo, gx.shape), 0, L - 1).ravel()
centro = np.clip(1 - np.abs(x[py, px]) / 0.040, 0, 1) * 0.75 + 0.50
vivo = rng.random(len(py)) < barba[py, px] * centro
for v, u in zip(py[vivo], px[vivo]):
    a = rng.normal(0, 0.42) + 0.25 * np.sign(v - 2310) * min(abs(v - 2310) / 500, 1)
    lungo = rng.uniform(6, 16)
    piega = rng.normal(0, 0.25)
    q = [(u * S, v * S)]
    for _ in range(3):
        q.append((q[-1][0] + np.cos(a) * lungo / 3 * S, q[-1][1] + np.sin(a) * lungo / 3 * S))
        a += piega
    forza = int(rng.uniform(115, 215))
    d.line(q[:3], fill=forza, width=4)
    d.line(q[2:], fill=int(forza * 0.8), width=3)
peli = np.asarray(tela.resize((L, L), Image.BOX)).astype(np.float32) / 255
nuova = nuova * (1 - peli[..., None] * 0.86) + np.array([58, 44, 36]) * peli[..., None] * 0.86
print("OK peli barba", int(vivo.sum()))

# 3. pori, grana e pieghe delle labbra: altezza, poi normale
h = np.zeros((L, L), np.float32)
passo = 9
gy, gx = np.mgrid[0:L:passo, 0:L:passo]
py = np.clip(gy + rng.integers(0, passo, gy.shape), 0, L - 1).ravel()
px = np.clip(gx + rng.integers(0, passo, gx.shape), 0, L - 1).ravel()
h[py, px] = -rng.uniform(0.3, 1.0, len(py)) ** 1.5
pori = G(h, 1.5) * 14
naso = np.clip(1 - dist(0, -0.112, 1.655) / 32, 0, 1)
guance = np.clip(1 - np.minimum(dist(0.035, -0.09, 1.645), dist(-0.035, -0.09, 1.645)) / 30, 0, 1)
caso = rng.normal(0, 1, (L, L)).astype(np.float32)
grana = (G(caso, 1.6) * 5.6 - G(caso, 4.0) * 14.0) * 0.32
forza = viso * fuori_lab * (0.35 + 0.65 * palpebra) * (0.30 + 0.75 * naso + 0.40 * guance)
riga = rng.normal(0, 1, (L, L // 16)).astype(np.float32)
riga = np.stack([G(riga[:, i], 4.5) - G(riga[:, i], 13) for i in range(riga.shape[1])], 1)
riga = G(riga, (0.8, 3.0))
riga /= riga.std()
pieghe = nd.zoom(riga, (1, 16), order=1)
pieghe = -np.clip(pieghe, 0.1, 2.5)
ml = G(labbra, 3)
h = (pori * 0.42 + grana * 0.75) * forza + pieghe * ml * 1.5 + grana * ml * 0.6 - peli * 0.0
gyh, gxh = np.gradient(h)
n = np.asarray(Image.open(f_nor).convert("RGB")).astype(np.float32) / 127.5 - 1
n[..., 0] -= gxh * 0.36
n[..., 1] += gyh * 0.36
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).clip(0, 255).astype(np.uint8)).save(f"{dove}/f_normale_x.png", compress_level=3)
nuova *= 1 + (np.clip(pori, -1, 0) * forza * 0.10 + pieghe * ml * 0.055)[..., None]
nuova = nuova * (1 + 0.05 * ml[..., None] * np.array([1.0, -0.6, -0.4]))
Image.fromarray(nuova.clip(0, 255).astype(np.uint8)).save(f"{dove}/T_colore_x.png", compress_level=3)

# 4. ruvidita'
r = np.asarray(Image.open(f_rug).convert("L")).astype(np.float32) / 255
arcata = np.clip((z - 1.686) / 0.003, 0, 1) * np.clip((1.716 - z) / 0.004, 0, 1) * np.clip((0.066 - np.abs(x)) / 0.006, 0, 1) * (y < -0.05) * (r > 0.62)
arcata = np.clip(mezza(arcata.astype(np.float32), 10) * 1.6, 0, 1)
r = r * (1 - arcata) + 0.56 * arcata
r -= 0.13 * naso * viso + 0.07 * viso * np.clip((z - 1.70) / 0.02, 0, 1)
r = r * (1 - ml) + 0.40 * ml
r += viso * np.clip(-pori, 0, 1) * 0.10 + peli * 0.12
Image.fromarray((r.clip(0.05, 1) * 255).astype(np.uint8)).save(f"{dove}/T_rugosita_x.png", compress_level=3)
print("OK rugosita media viso", round(float(r[viso > 0.9].mean()), 3))
