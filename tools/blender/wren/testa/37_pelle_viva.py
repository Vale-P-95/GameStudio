"""37_pelle_viva.py: rossore, macchie leggere, lentiggini fino al collo e pori, messi sul viso in 3D e non a occhio nella UV.

Uso: 37_pelle_viva.py personaggio.blend T_colore.png f_normale.png uscita_colore.png uscita_normale.png [cuoio.png]

cuoio.png è la maschera scritta da 24_capelli_rifiniti.py: sotto i capelli la pelle si scurisce, così la riga non sembra calva.
"""
import sys
from pathlib import Path

import bpy  # noqa: F401
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom

sys.path.insert(0, str(Path(__file__).parent))
from zona_texel import Viso

MEZZA = 1024  # le maschere larghe si calcolano piccole e si ingrandiscono
# (centro in metri nel corpo, raggio, quota): dove la tavola è arrossata
ROSSORE = [((0, -0.118, 1.556), 0.019, 0.50), ((0, -0.108, 1.572), 0.012, 0.35), ((0, -0.095, 1.497), 0.014, 0.25)] + [
    ((s * 0.036, -0.088, 1.558), 0.022, 0.50) for s in (1, -1)
]
TINTA_ROSSA = np.array([1.015, 0.875, 0.875])
# (centro, raggio, numero, raggio massimo in mm)
LENTIGGINI = [((0, -0.112, 1.562), 0.018, 95, 0.55), ((0, -0.090, 1.630), 0.034, 60, 0.5)] + [
    v for s in (1, -1) for v in (((s * 0.036, -0.085, 1.560), 0.030, 165, 0.6), ((s * 0.040, -0.040, 1.470), 0.045, 70, 0.55))
]

blend, f_colore, f_normale, esce_colore, esce_normale = sys.argv[1:6]
rng = np.random.default_rng(21)
viso = Viso(blend)
co, tri = viso.co, viso.tri
qui, p = viso.texel(np.arange(len(tri)), MEZZA)
pos = np.full((MEZZA, MEZZA, 3), np.nan)
ok = (qui >= 0).all(1) & (qui < MEZZA).all(1)
pos[qui[ok, 0], qui[ok, 1]] = p[ok]
vuoto = np.isnan(pos[..., 0])
vicino = distance_transform_edt(vuoto, return_distances=False, return_indices=True)
pos = pos[vicino[0], vicino[1]]

colore = np.asarray(Image.open(f_colore).convert("RGB")).astype(np.float32)
N = colore.shape[0]
su = lambda m: zoom(m, N / MEZZA, order=1).astype(np.float32)[..., None]
campana = lambda c, r: np.exp(-((pos - np.array(c)) ** 2).sum(-1) / (2 * (r * 0.62) ** 2))

# misura della UV: texel per millimetro, triangolo per triangolo
e = co[tri[:, 1:]] - co[tri[:, :1]]
u = viso.uv[viso.loop[:, 1:]] - viso.uv[viso.loop[:, :1]]
area = 0.5 * np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1) * 1e6
area_uv = 0.5 * np.abs(u[:, 0, 0] * u[:, 1, 1] - u[:, 0, 1] * u[:, 1, 0]) * N * N
tpm = np.sqrt(area_uv / np.maximum(area, 1e-9))
centro = co[tri].mean(1)
davanti = np.linalg.norm(centro - np.array([0, -0.1, 1.55]), axis=1) < 0.05
print("texel per mm sul viso", np.percentile(tpm[davanti], [5, 50, 95]).round(1))


def rumore(passo_mm, seme):
    """Rumore morbido nello spazio, continuo attraverso i tagli della UV."""
    g = np.random.default_rng(seme)
    k = g.normal(0, 1, (3, 24))
    k *= 2 * np.pi / (passo_mm / 1000) / np.linalg.norm(k, axis=0) * g.uniform(0.7, 1.4, 24)
    return np.sin(pos @ k + g.uniform(0, 6.28, 24)).sum(-1) / np.sqrt(12)


# pelle: esclusi labbra, capelli rasati, sopracciglia e cavità, che sono più scuri o più rossi
piccola = np.asarray(Image.fromarray(colore.astype(np.uint8)).resize((MEZZA, MEZZA), Image.BOX)).astype(np.float32)
pelle = gaussian_filter(np.clip((piccola.mean(-1) - 95) / 30, 0, 1), 2)

# la tavola è più olivastra della base
colore *= 1 + su(pelle) * (np.array([0.955, 0.965, 0.93]) - 1)
rosso = np.zeros((MEZZA, MEZZA))
for c, r, q in ROSSORE:
    rosso = np.maximum(rosso, q * campana(c, r))
rosso *= pelle * np.clip(0.85 + 0.30 * rumore(7, 1), 0.3, 1.3)
colore *= 1 + su(rosso) * (TINTA_ROSSA - 1)
tono = pelle * (0.034 * rumore(11, 2) + 0.026 * rumore(3.5, 3))
colore *= 1 + su(tono) * np.array([0.7, 1.0, 1.1])

# lentiggini: punti sulla superficie, disegnati con la misura vera in mm
strato = Image.new("L", (N * 2, N * 2), 0)
penna = ImageDraw.Draw(strato)
tot = 0
for c, r, quante, massimo in LENTIGGINI:
    d = np.linalg.norm(centro - np.array(c), axis=1)
    peso = area * np.exp(-(d**2) / (2 * (r * 0.62) ** 2)) * (d < r * 1.8)
    for t in rng.choice(len(tri), quante, p=peso / peso.sum()):
        b = rng.dirichlet((1, 1, 1))
        x, y = (b @ viso.uv[viso.loop[t]]) * [1, -1] + [0, 1]
        iy, ix = int(y * MEZZA) % MEZZA, int(x * MEZZA) % MEZZA
        if pelle[iy, ix] < 0.6:
            continue
        raggio = min(rng.lognormal(-1.12, 0.50), massimo) * tpm[t] * 2
        k = int(rng.uniform(95, 235))
        lobi = rng.integers(1, 4)  # bordo irregolare: una o più macchie accostate
        for _ in range(lobi):
            dx, dy = rng.normal(0, raggio * 0.45, 2) if lobi > 1 else (0, 0)
            a, h = raggio * rng.uniform(0.6, 1.0), raggio * rng.uniform(0.7, 1.35)
            X, Y = x * N * 2 + dx, y * N * 2 + dy
            penna.ellipse((X - a, Y - h, X + a, Y + h), fill=k)
        tot += 1
macchia = gaussian_filter(np.asarray(strato.resize((N, N), Image.BOX)).astype(np.float32) / 255, 1.6)[..., None]
colore *= 1 - macchia * np.array([0.40, 0.60, 0.68], np.float32)
print("lentiggini", tot)

# pori: pozzetti fitti di 0,2-0,3 mm, più marcati su naso e guance
densi = np.clip(sum(campana(c, r * 1.7) for c, r, _, _ in LENTIGGINI[:1] + LENTIGGINI[2:3] + LENTIGGINI[4:5]), 0, 1)
forza = su(pelle * (0.35 + 0.65 * densi))[..., 0]
g = np.random.default_rng(5).random((N, N)).astype(np.float32)
mediana = float(np.median(tpm[davanti]))
grana = gaussian_filter(g, 0.13 * mediana) - gaussian_filter(g, 0.34 * mediana)
grana /= grana.std()
quota = -np.maximum(grana - 0.6, 0) + 0.12 * grana
quota *= forza
colore *= 1 + 0.045 * np.clip(quota, -2, 1)[..., None]
if len(sys.argv) > 6:
    cuoio = Image.open(sys.argv[6]).convert("L").resize(colore.shape[1::-1], Image.BILINEAR)
    colore *= 1 + (np.asarray(cuoio, np.float32)[..., None] / 255) * (np.array([0.36, 0.31, 0.30], np.float32) - 1)
Image.fromarray(np.clip(colore, 0, 255).astype(np.uint8)).save(esce_colore, compress_level=1)

normale = np.asarray(Image.open(f_normale).convert("RGB")).astype(np.float32) / 127.5 - 1
dy, dx = np.gradient(quota)
normale[..., 0] -= dx * 0.55
normale[..., 1] += dy * 0.55
normale /= np.linalg.norm(normale, axis=2, keepdims=True)
Image.fromarray(np.clip((normale + 1) * 127.5, 0, 255).round().astype(np.uint8)).save(esce_normale, compress_level=1)
