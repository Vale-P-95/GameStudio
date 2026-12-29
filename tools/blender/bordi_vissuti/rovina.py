"""Porto rovinato, prima e dopo: un magazzino sul molo e il muretto a filo d'acqua.

    python3 rovina.py FUORI [--pezzi cartella con pezzi_veri.py e le texture] [--campioni 64] [--lato 1]

`prima` è il generatore di oggi; `dopo` ha la stessa disposizione, più i danni di `DANNI`, ognuno col suo motivo.
I pezzi caduti sono quelli tolti dal loro posto, non copie. Serve `bpy` 5.3.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Vector

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("fuori")
ap.add_argument("--pezzi")
ap.add_argument("--campioni", type=int, default=64)
ap.add_argument("--lato", type=float, default=1.0, help="scala delle immagini")
ap.add_argument("--solo", choices=("prima", "dopo"))
arg = ap.parse_args()
PEZZI = Path(arg.pezzi) if arg.pezzi else RADICE / "tools/blender/narrows_porto"
TEXTURE = Path(arg.pezzi) if arg.pezzi else RADICE / "assets/art/environments/narrows_porto"
FUORI = Path(arg.fuori)
FUORI.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(QUI), str(PEZZI)]

import pezzi_veri as P

from crepe import distanza, spacca
from rompi import consuma_gradino, scheggia

# che cosa si rompe e perché: (x, y, z) del centro, raggi
TOLTE = [  # pietre uscite dal muro: finiscono a terra o in acqua
    ((6.05, -1.95, 0.80), (0.55, 0.30, 0.16), "cime e carichi delle barche sul muretto"),
    ((6.10, -1.95, 0.55), (0.30, 0.30, 0.14), "cime e carichi delle barche sul muretto"),
    ((3.75, 0.0, 0.50), (0.22, 0.20, 0.13), "sale e gelo alla base del muro"),
    ((0.30, 0.0, 0.28), (0.22, 0.20, 0.12), "sale e gelo alla base del muro"),
    ((5.35, -2.20, -0.07), (0.30, 0.30, 0.15), "urto di una chiglia sul ciglio"),
]
CREPE = [  # casa che ha ceduto dal lato del mare: dal davanzale in giù e dall'architrave in su
    [(3.42, 1.86), (3.55, 1.55), (3.50, 1.25), (3.72, 0.95), (3.68, 0.60), (3.86, 0.25), (3.84, 0.0)],
    [(2.48, 2.98), (2.36, 3.06), (2.38, 3.20)],
]
SCROSTI = [  # intonaco caduto: (x, z, raggio x, raggio z)
    (0.40, 1.80, 0.46, 0.34), (2.15, 1.55, 0.30, 0.19), (3.75, 2.55, 0.26, 0.55), (1.85, 3.14, 0.48, 0.16), (3.55, 1.62, 0.26, 0.28),
]
FONDO = -0.93  # il fondale al piede del muro di banchina
ARDESIE = [((3.55, -0.12, 3.35), 0.34), ((3.85, 0.20, 3.55), 0.22), ((0.9, 0.55, 3.75), 0.20)]  # vento di mare

BLOCCO = P.blocco
DOPO = False
ZONA = "liscio"
CADUTE = []


def in_vista(w, centro, raggi):
    return bool(np.all(np.abs((w - centro) / raggi) < 1))


def distanza_crepa(x, z):
    return distanza(CREPE, x, z)


def crepa(q):
    """Apre la crepa nei punti di una faccia rivolta a -y: ritorna i punti e quanto scurirli."""
    d, lato, largo, _ = distanza_crepa(q[:, 0], q[:, 2])
    davanti = q[:, 1] < 0.09
    dentro = np.where(davanti, np.clip(1 - d / (largo + 1e-9), 0, 1) * (largo > 0), 0)
    q = q.copy()
    q[:, 1] += dentro * 0.07
    q[:, 2] -= np.where(davanti & (lato < 0) & (d < 0.3), 0.012 * np.clip(1 - d / 0.3, 0, 1), 0)
    return q, 1 - 0.75 * np.clip(dentro * 1.5, 0, 1)


def vicino_crepa(punti):
    d = distanza_crepa(punti[:, 0], punti[:, 2])[0]
    return bool((d < 0.07).any() and (punti[:, 1] < 0.09).any())


def blocco(can, materiale, misure, posa, tondo=0.02, passo=0.16, *altri, **kw):
    porta = posa if callable(posa) else sposta(*posa)
    m = np.asarray(misure, float)
    w = porta(m[None] / 2)[0]
    if not DOPO or ZONA == "liscio":
        BLOCCO(can, materiale, misure, porta, tondo, passo, *altri, **kw)
        return
    seme = int(abs(w @ (7919.0, 104729.0, 1299709.0))) % (1 << 32)
    caso = np.random.default_rng(seme)
    if materiale == "ardesia":
        BLOCCO(can, materiale, misure, porta, tondo, passo, *altri, **kw)
        if any(np.linalg.norm(w - c) < r for c, r in ARDESIE):
            CADUTE.append((materiale, can.parti[materiale].pop()))
        return
    if materiale not in ("pietra", "lastra"):
        BLOCCO(can, materiale, misure, porta, tondo, passo, *altri, **kw)
        return
    forza = {"muretto": 1.0 if w[2] > 0.45 else 0.55, "spigolo": 1.0 if w[2] < 1.4 else 0.35, "ciglio": 1.0, "gradino": 0.7,
             "selciato": 0.35 if w[1] < -1.5 else 0.12, "casa": 0.45 if w[2] < 0.7 else 0.14}[ZONA]
    spigoli = {"selciato": [(0, (0, 1)), (0, (1, 1)), (1, (1, 0)), (1, (1, 1))], "gradino": [(0, (0, 1))],
               "ciglio": [(0, (0, 1)), (1, (1, 0)), (1, (1, 1)), (2, (0, 0))]}.get(ZONA, [(0, (0, 0)), (0, (0, 1)), (2, (0, 0)), (2, (1, 0))])
    davanti = {"spigolo": ((1, 0), (0, 0)), "selciato": ((2, 0), (1, 0))}.get(ZONA, ((1, 0), (2, 0)))
    punti = porta(np.stack(np.meshgrid(*[np.linspace(0, v, 9) for v in m], indexing="ij"), -1).reshape(-1, 3))
    cade = any(in_vista(w, np.array(c), np.array(r)) for c, r, _ in TOLTE)
    spaccata = ZONA in ("casa", "spigolo") and not cade and vicino_crepa(punti)
    rompe = caso.random() < min(1.0, forza * 1.5)
    if spaccata:
        passo = 0.028
    entrato = []

    def nuova(p, porta=porta):
        q = scheggia(p, m, np.random.default_rng(seme + 1), forza, spigoli, 0.095 if forza >= 0.9 else 0.065, davanti=davanti) if rompe else p
        ombra = 1 - 0.22 * np.clip(np.linalg.norm(q - p, axis=1) / 0.03, 0, 1)
        q = porta(q)
        entrato.append(ombra)
        return q

    aggiungi = can.aggiungi

    def scurisci(mat, punti, facce, uv, colore, liscio=True):
        aggiungi(mat, punti, facce, uv, np.asarray(colore) * entrato[-1][:, None], liscio)

    can.aggiungi = scurisci
    try:
        BLOCCO(can, materiale, misure, nuova, tondo, passo, *altri, **kw)
    finally:
        can.aggiungi = aggiungi
    if spaccata:
        can.parti[materiale][-1], fianchi = spacca(CREPE, can.parti[materiale][-1])
        if fianchi:
            can.parti[materiale].append(fianchi)
            can.parti[materiale][-2:] = can.parti[materiale][-2:][::-1]  # il pezzo resta l'ultimo
    if cade:
        CADUTE.append((materiale, can.parti[materiale].pop()))


P.blocco = blocco


def muro(can, largo, alto, posa, **kw):
    """Il muro di oggi; nel `dopo` la malta dietro le pietre tolte e nella crepa si ritira e si scurisce."""
    aggiungi = can.aggiungi

    def malta(mat, punti, facce, uv, colore, liscio=True):
        if not (DOPO and not liscio and mat == "pietra" and ZONA in ("casa", "muretto", "ciglio", "spigolo")):
            return aggiungi(mat, punti, facce, uv, colore, liscio)
        n = len(punti) // 2
        a, b, c, d = punti[0], punti[n - 1], punti[n], punti[2 * n - 1]  # basso sinistra e destra, alto
        campo = np.array([(a * (1 - i) + b * i) * (1 - j) + (c * (1 - i) + d * i) * j for i in np.linspace(0, 1, 120) for j in (0, 0.5, 1)])
        tocca = any((np.abs((campo - np.array(k)) / np.array(r))[:, [0, 2]] < 1).all(1).any() and abs(campo[:, 1].mean() - k[1]) < 0.3 for k, r, _ in TOLTE)
        if not tocca and not (ZONA in ("casa", "spigolo") and vicino_crepa(campo)):
            return aggiungi(mat, punti, facce, uv, colore, liscio)
        nu, nv = max(2, int(np.linalg.norm(b - a) / 0.035) + 1), 7
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        u, v = u.reshape(-1, 1), v.reshape(-1, 1)
        q = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
        ombra = np.ones(len(q))
        for centro, raggi, _ in TOLTE:
            dentro = (np.abs((q[:, 0] - centro[0]) / raggi[0]) < 1) & (np.abs((q[:, 2] - centro[2]) / raggi[2]) < 1) & (np.abs(q[:, 1] - centro[1]) < 0.3)
            q[dentro, 1] += 0.13
            ombra[dentro] = 0.35
        if ZONA in ("casa", "spigolo"):
            q, buio = crepa(q)
            ombra *= buio
        f = np.array([[i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1] for i in range(nu - 1) for j in range(nv - 1)])
        if ZONA == "muretto":  # il muretto è libero: dove manca la pietra si passa da parte a parte
            c = q[f].mean(1)
            resta = np.ones(len(f), bool)
            for centro, raggi, _ in TOLTE:
                resta &= ~((np.abs(c[:, 0] - centro[0]) < raggi[0]) & (np.abs(c[:, 2] - centro[2]) < raggi[2]) & (np.abs(c[:, 1] - centro[1] - 0.13) < 0.3))
            f = f[resta]
        aggiungi(mat, q, f, q[f][:, :, [0, 2]], np.asarray(colore)[0] * ombra[:, None], False)

    can.aggiungi = malta
    try:
        P.muro(can, largo, alto, posa, **kw)
    finally:
        can.aggiungi = aggiungi


def pelle(can, x0, x1, z0, z1, buchi):
    """Intonaco sopra le pietre. Nel `dopo` cade a chiazze irregolari e si spacca lungo la crepa."""
    passo = 0.045 if DOPO else 0.25  # intatto, come `intonacata` di oggi
    xs = np.linspace(x0, x1, int((x1 - x0) / passo) + 1)
    zs = np.linspace(z0, z1, int((z1 - z0) / passo) + 1)
    if not DOPO:  # con la griglia larga i bordi delle aperture vanno messi a mano
        xs = np.unique(np.r_[xs, [v for b in buchi for v in b[:2] if x0 < v < x1]])
        zs = np.unique(np.r_[zs, [v for b in buchi for v in b[2:] if z0 < v < z1]])
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    p = np.stack([X, np.full_like(X, -0.052), Z], -1).reshape(-1, 3)
    p[:, 1] += P.onda(p, 11, 1.3) * 0.008
    x, z = p[:, 0], p[:, 2]
    orlo = np.full(len(p), 9.0)
    if DOPO:
        rumore = 0.16 * P.onda(p, 5, 0.34) + 0.09 * P.onda(p, 6, 0.11)
        for cx, cz, rx, rz in SCROSTI:
            orlo = np.minimum(orlo, np.hypot((x - cx) / rx, (z - cz) / rz) - 1 + rumore)
        base = z - (z0 + 0.05 + 0.05 * P.onda(p, 8, 0.6) + 0.03 * P.onda(p, 9, 0.15))  # umidità che risale
        orlo = np.minimum(orlo, base * 4)
    colore = np.ones((len(p), 3)) * np.array([1.0, 0.93, 0.82])
    colore *= (1 + 0.05 * P.onda(p, 12, 0.9))[:, None]
    if DOPO:
        colore *= (1 - 0.30 * np.clip(1 - orlo / 0.35, 0, 1))[:, None]  # alone di umido attorno alle cadute
        cola = np.clip(P.onda(np.c_[x * 6, 0 * x, z * 0.5], 13, 1.0), 0, 1) * np.clip((z - 2.3) / 0.9, 0, 1)
        colore *= (1 - 0.28 * cola)[:, None]  # colature sotto la gronda
    nz = len(zs)
    # il bordo caduto segue la linea, non la griglia: i punti appena fuori scivolano sul contorno
    griglia = p.reshape(len(xs), nz, 3).copy()
    o = orlo.reshape(len(xs), nz)
    spostati = griglia.copy()
    for i, j in zip(*np.nonzero(o < 0)):
        vicini = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < len(xs) and 0 <= j + dj < nz and o[i + di, j + dj] >= 0]
        if vicini:
            spostati[i, j] = np.mean([griglia[v] + (griglia[i, j] - griglia[v]) * (o[v] / (o[v] - o[i, j])) for v in vicini], axis=0)
    p = spostati.reshape(-1, 3)
    facce = []
    for i in range(len(xs) - 1):
        for j in range(nz - 1):
            q = [i * nz + j, (i + 1) * nz + j, (i + 1) * nz + j + 1, i * nz + j + 1]
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(a < cx < b and c < cz < d for a, b, c, d in buchi) or (orlo[q] >= 0).sum() < 2:
                continue
            facce.append(q)
    facce = np.array(facce)
    can.aggiungi("intonaco", p, facce, p[facce][:, :, [0, 2]], colore)
    if DOPO:
        can.parti["intonaco"][-1], fianchi = spacca(CREPE, can.parti["intonaco"][-1])
        if fianchi:
            can.parti["intonaco"].append(fianchi)
    # lo spessore del bordo: senza, l'intonaco caduto sembra disegnato
    usate = {}
    for f in facce:
        for a, b in zip(f, np.roll(f, -1)):
            usate[(min(a, b), max(a, b))] = None if (min(a, b), max(a, b)) in usate else (a, b)
    bordo = [e for e in usate.values() if e is not None]
    if bordo:
        bordo = np.array(bordo)
        q = np.concatenate([p, p + (0, 0.035, 0)])
        f = np.c_[bordo[:, 0], bordo[:, 0] + len(p), bordo[:, 1] + len(p), bordo[:, 1]]
        c = np.concatenate([colore, colore * 0.6])
        can.aggiungi("intonaco", q, f, q[f][:, :, [0, 1]] + (0.3, 0.7), c, False)


def posa_cadute(can):
    """Appoggia a terra, o in acqua, i pezzi usciti dal loro posto."""
    pietre = [c for c in CADUTE if c[0] != "ardesia"]
    dove = [(4.55, -1.62, 0.0), (6.42, -2.66, FONDO), (6.15, -1.15, 0.0), (6.75, -1.45, 0.0), (5.95, -2.72, FONDO),
            (3.95, -0.45, 0.0), (3.55, -0.62, 0.0), (0.42, -0.50, 0.0), (5.30, -2.70, FONDO), (6.10, -2.70, FONDO + 0.2), (5.55, -1.0, 0.0)]
    dove += [(6.2 + 0.2 * i, -1.6, 0.0) for i in range(20)]
    lastre = [(3.4, -0.75, 0.0), (3.75, -0.95, 0.0), (1.2, -0.62, 0.0)]
    for lista, posti in ((pietre, dove), ([c for c in CADUTE if c[0] == "ardesia"], lastre)):
        for i, ((mat, (p, f, u, c, l)), posto) in enumerate(zip(lista, posti)):
            caso = np.random.default_rng(100 + i)
            in_acqua = posto[2] < -0.3
            storto = 0.3 if in_acqua else 0.03  # a terra un blocco sta sulla sua faccia, non in bilico
            giro = Euler((caso.uniform(-storto, storto), caso.uniform(-storto, storto), caso.uniform(-1.0, 1.0) if in_acqua else caso.uniform(-0.25, 0.25))).to_matrix()
            if mat == "ardesia":  # l'ardesia sta sul tetto inclinata: a terra si stende
                giro = Euler((-math.atan2(1.05, 1.6), 0, 0)).to_matrix()
                giro = Euler((0, 0, caso.uniform(-2, 2))).to_matrix() @ giro
            q = (p - p.mean(0)) @ np.array(giro).T
            q += np.array(posto) - (0, 0, q[:, 2].min() - 0.005)
            can.parti[mat].append((q, f, u, c, l))


def sposta(*origine):
    origine = np.array(origine)
    return lambda p: p + origine


def detriti(can):
    """Scaglie e ciottoli sotto ogni punto di rottura."""
    caso = np.random.default_rng(3)
    for cx, cy, n, r in ((6.1, -1.45, 26, 0.55), (3.75, -0.3, 18, 0.35), (0.35, -0.3, 9, 0.3), (3.55, -0.75, 8, 0.4)):
        for _ in range(n):
            a, d = caso.uniform(0, 6.3), r * caso.random() ** 0.7
            s = caso.uniform(0.025, 0.09) * (1 - 0.5 * d / r)
            BLOCCO(can, "pietra", (s, s * caso.uniform(0.6, 1.4), s * caso.uniform(0.35, 0.7)),
                   sposta(cx + d * math.cos(a), cy + d * math.sin(a) * 0.6, 0.0),
                   s * 0.2, 0.05, 0.004, 0.006, P.tinta_pietra(can, 0.9))
    for _ in range(14):  # nel vuoto del cordolo restano i pezzi rotti
        s = caso.uniform(0.06, 0.16)
        BLOCCO(can, "pietra", (s, s * caso.uniform(0.7, 1.3), s * 0.6), sposta(caso.uniform(5.0, 5.6), caso.uniform(-2.32, -2.08), -0.17),
               s * 0.2, 0.08, 0.005, 0.008, P.tinta_pietra(can, 0.75))


def scena():
    global ZONA
    can = P.Cantiere(7)
    CADUTE.clear()
    ZONA = "selciato"
    P.lastricato(can, -0.8, 8.2, -2.0, 0.1, 0.0)
    ZONA = "ciglio"
    x = -0.8
    while x < 8.19:
        w = min(can.a_caso(0.55, 0.95), 8.2 - x)
        P.blocco(can, "pietra", (w - 0.012, 0.42, 0.22), (x, -2.42, -0.18), 0.035, 0.14, 0.006, 0.012, P.tinta_pietra(can, 0.95), dentro=0.3)
        x += w
    muro(can, 9.0, 0.75, lambda p: p + (-0.8, -2.36, -0.93), sporco=0.2, muschio=(lambda z: 0.5) if DOPO else None)
    ZONA = "liscio"
    P.piano_fitto(can, "giunta", -0.8, 8.2, -2.36, -1.97, -0.17, (0.25, 0.22, 0.18), 1.0)  # il letto sotto il cordolo
    fianco = np.array([(-0.8, -1.97, -0.17), (8.2, -1.97, -0.17), (8.2, -1.97, -0.005), (-0.8, -1.97, -0.005)])
    can.aggiungi("giunta", fianco, [[0, 1, 2, 3]], fianco[None][:, :, [0, 2]], (0.3, 0.27, 0.22), False)
    # muretto a filo d'acqua, con la copertina
    ZONA = "muretto"
    muro(can, 2.9, 0.72, lambda p: p + (4.9, -2.08, 0.0), sporco=0.35, spesso=0.26, muschio=(lambda z: 0.3 if z < 0.2 else 0) if DOPO else None)
    x = 4.86
    while x < 7.8:
        w = min(can.a_caso(0.45, 0.7), 7.84 - x)
        P.blocco(can, "pietra", (w - 0.012, 0.36, 0.14), (x, -2.13, 0.72), 0.03, 0.14, 0.006, 0.012, P.tinta_pietra(can, 1.04), dentro=0.25)
        x += w
    # magazzino: pietre a tutta altezza attorno a porta e finestra, intonaco sopra
    ZONA = "casa"
    for x0, x1, z0, z1 in ((0.0, 0.8, 0, 3.2), (0.8, 1.8, 2.3, 3.2), (1.8, 2.5, 0, 3.2), (2.5, 3.4, 0, 1.86), (2.5, 3.4, 2.98, 3.2), (3.4, 3.96, 0, 3.2)):
        muro(can, x1 - x0, z1 - z0, lambda p, x0=x0, z0=z0: p + (x0, 0, z0), sporco=0.35 if z0 == 0 else 0.0)
    muro(can, 1.7, 3.2, lambda p: np.stack([4.2 - p[:, 1], p[:, 0] + 0.1, p[:, 2]], 1), sporco=0.3)
    ZONA = "spigolo"
    z, i = 0.0, 0
    while z < 3.18:
        h = min(can.a_caso(0.25, 0.34), 3.2 - z)
        a, b = (0.50, 0.28) if i % 2 == 0 else (0.28, 0.50)
        P.blocco(can, "pietra", (a, b, h - 0.012), (4.235 - a, -0.085, z), 0.028, 0.14, 0.005, 0.01, P.tinta_pietra(can, 1.05), dentro=0.3)
        z, i = z + h, i + 1
    ZONA = "liscio"
    pelle(can, -0.02, 3.72, 1.42, 3.2, ((0.72, 1.88, 0, 2.38), (2.42, 3.48, 1.80, 3.04)))
    # porta, soglia, architravi, finestra
    buio = np.array([(0.78, 0.13, 0.0), (1.82, 0.13, 0.0), (1.82, 0.13, 2.3), (0.78, 0.13, 2.3)])
    can.aggiungi("legno", buio, [[0, 1, 2, 3]], buio[None][:, :, [0, 2]], (0.05, 0.04, 0.03), False)
    P.assito(can, 1.0, 2.2, lambda p: p + (0.8, 0.07, 0.04), colore=P.VERDE * 0.85)
    for h in (0.45, 1.75):
        P.blocco(can, "ferro", (0.75, 0.02, 0.06), (0.82, 0.045, h), 0.004, 0.3, 0, 0, (0.16, 0.15, 0.14))
    P.trave(can, (0.62, -0.03, 2.33), (1.98, -0.03, 2.33), 0.14, 0.18, P.BRUNO * 0.8)
    for x in (0.78, 1.82):
        P.trave(can, (x, 0.0, 0.0), (x, 0.0, 2.26), 0.09, 0.14, P.BRUNO * 0.75, su=(0, -1, 0))
    ZONA = "gradino"

    def soglia(p):
        if DOPO:
            p = consuma_gradino(p, (1.3, 0.42, 0.14), 1.3, 0.65)
        return p + (0.65, -0.42, -0.02)

    P.blocco(can, "pietra", (1.3, 0.42, 0.14), soglia, 0.025, 0.08, 0.004, 0.008, P.tinta_pietra(can, 0.98))
    ZONA = "liscio"
    P.finestra(can, 0.9, 1.06, lambda p: p + (2.95, -0.04, 1.88), aperte=(1.0, 0.72 if DOPO else 1.0))
    # tetto: tavolato scuro sotto, ardesie sopra
    sotto = np.array([(-0.2, -0.26, 3.17), (4.4, -0.26, 3.17), (4.4, 1.5, 4.32), (-0.2, 1.5, 4.32)])
    can.aggiungi("legno", sotto, [[0, 1, 2, 3]], sotto[None][:, :, [0, 1]], (0.16, 0.11, 0.08), False)
    ZONA = "tetto"
    P.falda(can, -0.22, 4.42, (-0.3, 3.2), (1.5, 4.38))
    ZONA = "liscio"
    P.trave(can, (-0.2, -0.24, 3.14), (4.4, -0.24, 3.14), 0.09, 0.11, P.BRUNO * 0.7)
    P.botte(can, lambda p: p + (0.28, -0.55, 0.0))
    if DOPO:
        posa_cadute(can)
        detriti(can)
    return can.finisci("rovina")


def materiale(nome):
    m = bpy.data.materials[nome]
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    tinta = n.new("ShaderNodeAttribute")
    tinta.attribute_name = "Color"
    file = {t: TEXTURE / f"{nome}_{t}.webp" for t in ("colore", "normali", "orm")}

    def tex(tipo, colore=False):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(file[tipo]), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if colore else "Non-Color"
        return t

    if file["colore"].exists():
        per = n.new("ShaderNodeMixRGB")
        per.blend_type, per.inputs[0].default_value = "MULTIPLY", 1.0
        l.new(tex("colore", True).outputs[0], per.inputs[1])
        l.new(tinta.outputs["Color"], per.inputs[2])
        l.new(per.outputs[0], bsdf.inputs["Base Color"])
    else:
        l.new(tinta.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.7
    if file["orm"].exists():
        sep = n.new("ShaderNodeSeparateColor")
        l.new(tex("orm").outputs[0], sep.inputs[0])
        l.new(sep.outputs[1], bsdf.inputs["Roughness"])
    if file["normali"].exists():
        nm = n.new("ShaderNodeNormalMap")
        l.new(tex("normali").outputs[0], nm.inputs["Color"])
        l.new(nm.outputs[0], bsdf.inputs["Normal"])


def mondo_e_acqua():
    s = bpy.context.scene
    sole = bpy.data.lights.new("sole", "SUN")
    sole.energy, sole.color, sole.angle = 4.0, (1.0, 0.90, 0.76), math.radians(1.5)
    o = bpy.data.objects.new("sole", sole)
    o.rotation_euler = (math.radians(50), 0, math.radians(-38))
    s.collection.objects.link(o)
    cielo = bpy.data.worlds.new("cielo")
    cielo.use_nodes = True
    sf = cielo.node_tree.nodes["Background"]
    sf.inputs[0].default_value, sf.inputs[1].default_value = (0.42, 0.55, 0.75, 1), 0.85
    s.world = cielo
    bpy.ops.mesh.primitive_plane_add(size=60, location=(3.5, -32.3, -0.62))
    acqua = bpy.data.materials.new("acqua")
    acqua.use_nodes = True
    n, l = acqua.node_tree.nodes, acqua.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.25, 0.62, 0.62, 1), 0.06
    b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = 0.9, 1.33
    rumore, rilievo, dove = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeNewGeometry")
    rumore.inputs["Scale"].default_value = 2.2
    rilievo.inputs["Distance"].default_value = 0.07
    l.new(dove.outputs["Position"], rumore.inputs["Vector"])
    l.new(rumore.outputs["Fac"], rilievo.inputs["Height"])
    l.new(rilievo.outputs["Normal"], b.inputs["Normal"])
    bpy.context.object.data.materials.append(acqua)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(3.5, -32.3, FONDO))
    fondale = bpy.data.materials.new("fondale")
    fondale.use_nodes = True
    fondale.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.10, 0.09, 0.055, 1)
    bpy.context.object.data.materials.append(fondale)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising = arg.campioni, True
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.25
    s.render.image_settings.file_format = "PNG"
    return cam


VISTE = {"gioco": ((2.2, -8.4, 2.9), (3.7, -0.8, 1.35), 34, (1600, 1000)),
         "casa": ((1.7, -4.3, 2.0), (3.0, 0.0, 1.55), 45, (1000, 1100)),
         "muretto": ((4.3, -4.7, 1.75), (6.05, -1.9, 0.1), 45, (1100, 850))}

misure = {}
for nome_modo, DOPO in (("prima", False), ("dopo", True)):
    if arg.solo and arg.solo != nome_modo:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o = scena()
    o.data.calc_loop_triangles()
    misure[nome_modo] = {"triangoli": len(o.data.loop_triangles), "vertici": len(o.data.vertices),
                         "materiali": len(o.data.materials), "pezzi caduti": len(CADUTE)}
    for m in o.data.materials:
        materiale(m.name)
    cam = mondo_e_acqua()
    for vista, (da, a, focale, (lx, ly)) in VISTE.items():
        cam.location, cam.data.lens = da, focale
        cam.rotation_euler = (Vector(a) - Vector(da)).to_track_quat("-Z", "Y").to_euler()
        s = bpy.context.scene
        s.render.resolution_x, s.render.resolution_y = int(lx * arg.lato), int(ly * arg.lato)
        s.render.filepath = str(FUORI / f"{nome_modo}_{vista}.png")
        bpy.ops.render.render(write_still=True)
    print(nome_modo, misure[nome_modo], flush=True)
if not arg.solo:
    (FUORI / "misure.json").write_text(json.dumps(misure, indent=1))
