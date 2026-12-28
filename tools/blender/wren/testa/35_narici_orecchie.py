"""35_narici_orecchie.py: rifà il colore di narici e orecchie, dove la texture della base è fuori posto.

Uso: 35_narici_orecchie.py personaggio.blend T_colore.png f_normale.png uscita_colore.png uscita_normale.png

La pelle si ricostruisce dai texel buoni appena fuori dalla zona; il bruno delle cavità segue l'occlusione vera
della forma, quindi cade dove c'è la cavità e non dove l'aveva dipinta il generatore.
"""
import sys
from pathlib import Path

import bpy  # noqa: F401  (rende disponibile mathutils)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import scipy.sparse as sp
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
from zona_texel import Viso

RAGGI_LUCE = 160
# centro e raggi in metri, nel corpo; "piano" = assi in cui la zona è un'ellisse; "lato" = condizione sul punto
# "cavo" = luce a cui il bruno comincia e a cui è pieno; "fonte" = quali texel attorno valgono come pelle buona
ZONE = [
    {
        "nome": "narici", "piano": (0, 2), "centro": (0.0, 1.5475), "raggi": (0.0195, 0.0072), "sfuma": 0.22,
        "lato": lambda p: p[:, 1] < -0.075, "cavo": (0.90, 0.50), "bruno": (52, 25, 20), "sotto": 0.30,
        "fonte": lambda p, c: np.ones(len(p), bool),
    },
] + [
    {
        "nome": f"orecchio {s:+d}", "piano": (1, 2), "centro": (0.0015, 1.5715), "raggi": (0.0225, 0.0300), "sfuma": 0.14,
        "lato": lambda p, s=s: p[:, 0] * s > 0.058, "sporge": (0.0605, 0.0680), "cavo": (1.00, 0.12), "bruno": (92, 47, 38), "rosso": (0.98, 0.90, 0.90), "piega": 0.20,
        "fonte": lambda p, c: (p[:, 2] < 1.560) & (c.sum(1) > np.percentile(c.sum(1), 55)),
    }
    for s in (1, -1)
]

blend, f_colore, f_normale, esce_colore, esce_normale = sys.argv[1:6]
viso = Viso(blend)
co, tri = viso.co, viso.tri
colore = np.asarray(Image.open(f_colore).convert("RGB")).astype(np.float32)
normale = np.asarray(Image.open(f_normale).convert("RGB")).astype(np.float32)

facce = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
norm = np.zeros_like(co)
for k in range(3):
    np.add.at(norm, tri[:, k], facce)
norm /= np.linalg.norm(norm, axis=1, keepdims=True) + 1e-12
i = np.arange(RAGGI_LUCE) + 0.5
phi, th = np.arccos(1 - i / RAGGI_LUCE), np.pi * (1 + 5**0.5) * i
raggi = np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)
# creste e pieghe: distanza dalla forma lisciata lungo la normale, in mm (positiva sulle creste)
lati = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0)
A = sp.coo_matrix((np.ones(2 * len(lati)), (np.r_[lati[:, 0], lati[:, 1]], np.r_[lati[:, 1], lati[:, 0]])), (len(co),) * 2)
A = A.tocsr()
W = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
liscia = co.copy()
for _ in range(12):
    liscia += 0.6 * (W @ liscia - liscia)
cresta = ((co - liscia) * norm).sum(1) * 1000
bvh = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(map(int, t)) for t in tri])


def apertura(vertici):
    """Quota di luce che arriva a ogni vertice, guardando solo la forma entro 12 mm."""
    aperto = np.ones(len(co))
    for v in vertici:
        n = Vector(norm[v])
        giro = n.to_track_quat("Z", "Y")
        colpi = [d[2] for d in raggi if bvh.ray_cast(Vector(co[v]) + n * 2e-4, giro @ Vector(d), 0.012)[0]]
        aperto[v] = 1 - sum(colpi) / raggi[:, 2].sum()
    return aperto


def correggi(z):
    a, b = z["piano"]
    lontano = lambda p: np.hypot((p[:, a] - z["centro"][0]) / z["raggi"][0], (p[:, b] - z["centro"][1]) / z["raggi"][1])
    centro = co[tri].mean(1)
    facce_zona = np.nonzero((lontano(centro) < 1.7) & z["lato"](centro))[0]
    # per vertice: luce che arriva e quanto la superficie guarda in basso
    dati = np.stack([apertura(np.unique(tri[facce_zona])), np.clip(-norm[:, 2], 0, 1), cresta], 1)
    qui, p, dati = viso.texel(facce_zona, colore.shape[0], dati)
    luce, basso, piega = dati[:, 0], dati[:, 1:2], dati[:, 2:3]
    r = lontano(p)
    m = np.clip((1 - r) / z["sfuma"], 0, 1)
    m = (m * m * (3 - 2 * m))[:, None]
    if "sporge" in z:  # dal cranio al padiglione il passaggio è graduale, altrimenti resta un bordo a denti
        x = np.clip((np.abs(p[:, 0]) - z["sporge"][0]) / (z["sporge"][1] - z["sporge"][0]), 0, 1)
        davanti = np.clip((0.011 - p[:, 1]) / 0.005, 0, 1)  # la conca è profonda ma sta davanti: lì si corregge tutto
        m *= np.maximum(x * x * (3 - 2 * x), davanti)[:, None]
    adesso = colore[qui[:, 0], qui[:, 1]]

    # pelle: media dei texel buoni attorno, più vicini più pesanti
    buoni = np.nonzero((r > 1.0) & (r < 1.6) & (luce > 0.75))[0]
    buoni = buoni[z["fonte"](p[buoni], adesso[buoni])]
    buoni = buoni[:: max(1, len(buoni) // 1500)]
    albero, tinte = cKDTree(p[buoni]), adesso[buoni]
    pelle = np.empty_like(adesso)
    for inizio in range(0, len(p), 40000):  # a pezzi: tutto insieme non sta in memoria
        d, j = albero.query(p[inizio : inizio + 40000], k=min(100, len(buoni)))
        w = 1 / (d + 1.2e-3) ** 3
        pelle[inizio : inizio + 40000] = (tinte[j] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
    # sotto il naso la tavola è più scura e più calda
    pelle *= 1 - z.get("sotto", 0) * basso * np.array([0.8, 1.0, 1.05])
    pelle *= np.array(z.get("rosso", (1, 1, 1)))
    # creste più chiare e pieghe più scure, con macchie larghe e leggere: la pelle vera non è uniforme
    macchie = np.sin(p @ np.random.default_rng(3).normal(0, 420, (3, 6)) + np.arange(6)).mean(1, keepdims=True)
    pelle *= 1 + z.get("piega", 0) * np.tanh(piega / 0.35) * np.array([0.8, 1.0, 1.0]) + 0.05 * macchie
    grana = np.random.default_rng(7).normal(0, 2.2, (len(p), 1))
    buio = np.clip((z["cavo"][0] - luce) / (z["cavo"][0] - z["cavo"][1]), 0, 1)
    buio = (buio * buio * (3 - 2 * buio))[:, None]
    nuovo = (pelle + grana) * (1 - buio) + np.array(z["bruno"], np.float32) * buio
    print(z["nome"], "texel", len(p), "buoni", len(buoni), "pelle", pelle.mean(0).round(), "cavità", round(float(buio.mean()), 3))
    for img, valore in ((colore, nuovo), (normale, np.array([128, 128, 255.0]))):
        img[qui[:, 0], qui[:, 1]] = img[qui[:, 0], qui[:, 1]] * (1 - m) + valore * m


for z in ZONE:
    correggi(z)
for img, uscita in ((colore, esce_colore), (normale, esce_normale)):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(uscita, compress_level=1)
