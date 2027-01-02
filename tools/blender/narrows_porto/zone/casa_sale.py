"""Saline, parte 2: la casa del sale, l'aia lastricata, le fascine e lo scolatoio. I pezzi li mette insieme `saline.py`.

Chi la usa: il salinaro. La salamoia satura dell'ultima vasca bolle nella padella di ferro; sotto brucia il ginestrone della brughiera.
Il fumo passa sotto la padella e sale dal camino, il vapore esce dalle stecche in cima al tetto. Il sale bagnato scola nel cesto a cono
e finisce di asciugare sull'aia, al vento. Le misure della casa vengono da `ampliamento.py`, come i pezzi grigi che fermano Wren.
"""
import math

import numpy as np
from shapely.geometry import Polygon, box

import ampliamento as A
import molo as M
import vedetta
from casotto import spina  # noqa: F401  (carica anche i materiali della corderia)
from gru_ruota import borchia
from saline import GRIGIO, filare, pietra, rumore, trave

G, SU, SALE, orti, pv = M.G, M.SU, A.SALE, M.orti, M.pv
pv.LATI.update(salamoia=1.0)
X0, Z0, X1, Z1 = A.CASA
Y0, Y1 = -Z1, -Z0  # a sud e a nord, con la y di Blender
MEZZO = (Y0 + Y1) / 2
SP = A.MURO_CASA
PY0, PY1 = -A.PORTA_CASA[1], -A.PORTA_CASA[0]
PALTA = A.PORTA_CASA[2]
PENDE = (A.COLMO_CASA - A.GRONDA_CASA) / (MEZZO - Y0 + 0.4)
LUCERNA = (84.5, 88.1, 0.52)  # dove il tetto e' aperto al vapore: da x, a x, mezza larghezza
CANTONI = 0.72  # squadrati, prendono piu' luce del pietrame: con la tinta del muro sembravano di gesso
FULIGGINE = np.array([0.25, 0.235, 0.225])
FERRO = M.FERRO * 1.7
FX0, FZ0, FX1, FZ1, FALTO = A.FOCOLARE
RAMO = np.array([0.80, 0.62, 0.45])


def sotto_tetto(y):
    """Quota della faccia di sotto del tetto."""
    return SALE + A.COLMO_CASA - np.abs(np.asarray(y, float) - MEZZO) * PENDE


def granito(_caso):
    return "granito_molo"


def sporco(p):
    """Piu' scuro al piede, dove l'acqua amara ristagna, e sotto la gronda."""
    return (0.93 + 0.10 * rumore(p, 71, 1.7) - 0.10 * np.exp(-(p[:, 2] - SALE) / 0.25))[:, None] * np.array([1.05, 1.0, 0.92])


def nero(p):
    """Dentro la fuliggine si posa dall'alto, e piu' forte vicino al fuoco."""
    k = np.clip((p[:, 2] - SALE) / 3.2, 0, 1) * 0.45 + 0.35 * np.exp(-np.hypot(p[:, 0] - FX0, p[:, 1] - MEZZO) / 2.2)
    return (0.50 * (1 - np.clip(k, 0, 0.8)))[:, None] * np.array([1.02, 0.98, 0.93])


def sassi(tinta, grandi=1.0):
    """Come nasce il pietrame: da lontano pochi pezzi grandi, la trama la fa il materiale."""
    g = 2.5 if orti.LONTANO else grandi
    return dict(scelta=granito, tinta=tinta, pezzo=(0.32 * g, 0.72 * g), corso=(0.19 * g, 0.33 * g), passo=0.6, tondo=0.03)


def sotto(posa, cima):
    """Nessun sasso sopra la linea del tetto: quelli tagliati di sbieco ci lasciavano una punta, che bucava le ardesie."""
    def porta_(p):
        q = np.array(p, float)
        q[:, 2] = np.minimum(q[:, 2], cima(q[:, 0]))
        return posa(q)
    return porta_


def timpano(c, largo, alto, posa, *buchi, cima, **come):
    vedetta.muratura(c, largo, alto, sotto(posa, cima), *buchi, cima=cima, **come)


def annerito(c, fai, quanto=nero):
    """Costruisce con `fai` e ci posa sopra la fuliggine."""
    k = pv.Cantiere(int(c.caso.integers(1 << 30)))
    fai(k)
    for m, pezzi in k.parti.items():
        c.parti[m] += [(p, f, uv, np.asarray(col) * quanto(np.asarray(p)), liscio) for p, f, uv, col, liscio in pezzi]


def muri(c):
    """Pietrame a corsi, due facce; sulla testata di levante la porta, con gli stipiti passanti e un architrave di quercia."""
    lungo, fondo, alto = X1 - X0, Y1 - Y0, A.COLMO_CASA
    k = sassi(sporco)
    d = sassi(nero, 1.5)
    cima = lambda da, s: lambda x: sotto_tetto(da + s * np.asarray(x, float)) - SALE
    lati = float(sotto_tetto(Y0)) - SALE + 0.02  # entra nel tavolato: dalla fessura si vedeva il cielo
    luce = [(PY0 - Y0 - 0.05, PY1 - Y0 + 0.05, 0, PALTA), (PY0 - Y0 - 0.32, PY1 - Y0 + 0.32, PALTA, PALTA + 0.27)]
    vedetta.muratura(c, lungo, lati, vedetta.verso("sud", X0, Y0, SALE), **k)
    vedetta.muratura(c, lungo, lati, vedetta.verso("nord", X1, Y1, SALE), **k)
    timpano(c, fondo, alto, vedetta.verso("est", Y0, X1, SALE), luce, cima=cima(Y0, 1), **k)
    timpano(c, fondo, alto, vedetta.verso("ovest", Y1, X0, SALE), cima=cima(Y1, -1), **k)
    if orti.LONTANO:  # da lontano dentro e' solo buio
        q = lambda y, z: (X1 - SP, y, SALE + z)
        c.aggiungi("granito_molo", [q(PY0 - 0.1, 0), q(PY1 + 0.1, 0), q(PY1 + 0.1, PALTA + 0.1), q(PY0 - 0.1, PALTA + 0.1)], [[0, 1, 2, 3]], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]), (0.05, 0.045, 0.04), False)
    else:
        dentro = float(sotto_tetto(Y0 + SP)) - SALE + 0.03
        vedetta.muratura(c, lungo - 2 * SP, dentro, vedetta.verso("nord", X1 - SP, Y0 + SP, SALE), **d)
        vedetta.muratura(c, lungo - 2 * SP, dentro, vedetta.verso("sud", X0 + SP, Y1 - SP, SALE), **d)
        timpano(c, fondo - 2 * SP, alto, vedetta.verso("est", Y0 + SP, X0 + SP, SALE), cima=cima(Y0 + SP, 1), **d)
        sposta = lambda b: (Y1 - SP - (Y0 + b[1]), Y1 - SP - (Y0 + b[0]), b[2], b[3])
        timpano(c, fondo - 2 * SP, alto, vedetta.verso("ovest", Y1 - SP, X1 - SP, SALE), [sposta(b) for b in luce], cima=cima(Y1 - SP, -1), **d)
        for x, sx in ((X0 + SP, 1), (X1 - SP, -1)):  # malta negli angoli, dove i fondi delle due pareti non si toccano
            for y, sy in ((Y0 + SP, 1), (Y1 - SP, -1)):
                p, q = (x - sx * 0.06, y + sy * 0.03), (x + sx * 0.03, y - sy * 0.06)
                v = np.array([(*p, SALE), (*q, SALE), (*q, SALE + dentro), (*p, SALE + dentro)])
                c.aggiungi("pietra", v, [[0, 1, 2, 3] if sx * sy < 0 else [3, 2, 1, 0]], np.array([[(0, 0), (0.1, 0), (0.1, 2), (0, 2)]]), np.array([0.10, 0.088, 0.077]), False)
    for x, sx in ((X0, 1), (X1, -1)):
        for y, sy in ((Y0, 1), (Y1, -1)):
            vedetta.conci(c, x, y, sx, sy, SALE - 0.07, SALE + lati, 0.52, 0.30, 0.03, "granito_molo", CANTONI)
    piede = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)]  # sotto il primo corso: la roccia non e' piana
    for (ax, ay), (bx, by) in zip(piede[:-1], piede[1:]):
        c.aggiungi("granito_molo", [(ax, ay, SALE - 0.15), (bx, by, SALE - 0.15), (bx, by, SALE + 0.03), (ax, ay, SALE + 0.03)], [[0, 1, 2, 3]], np.array([[(0, 0), (5, 0), (5, 0.18), (0, 0.18)]]), (0.30, 0.28, 0.25), False)
    for y, s in ((PY0, -1), (PY1, 1)):  # gli stipiti
        f = [(X1 - 0.03, y + s * 0.04, SALE), (X1 - SP + 0.03, y + s * 0.04, SALE), (X1 - SP + 0.03, y + s * 0.04, SALE + PALTA), (X1 - 0.03, y + s * 0.04, SALE + PALTA)]
        c.aggiungi("granito_molo", f, [[3, 2, 1, 0] if s > 0 else [0, 1, 2, 3]], np.array([[(0, 0), (0.5, 0), (0.5, 2.3), (0, 2.3)]]), (0.13, 0.115, 0.10), False)  # la malta dietro
        z = 0.0
        for i, h in enumerate((0.44, 0.38, 0.42, 0.36, 0.42, 0.33)):
            l = 0.42 if i % 2 else 0.30
            pietra(c, (X1 - SP - 0.02, -(y if s > 0 else y - l), SALE + z), (SP + 0.05, l, h - 0.012), 0, 0.03, 0.3, 0.80, senza=())
            z += h
    for x in (X1 - 0.13, X1 - SP + 0.14):  # due travi affiancate: una sola cosi' larga non si trovava
        trave(c, (x, PY0 - 0.30, SALE + PALTA + 0.137), (x, PY1 + 0.30, SALE + PALTA + 0.137), 0.272, 0.25, (0.60, 0.52, 0.43), tondo=0.02)
    pietra(c, (X1 - SP - 0.02, -PY0, SALE - 0.10), (SP + 0.20, PY1 - PY0, 0.165), 0, 0.04, 0.3)


def pavimento(c):
    """Dentro, lastre larghe sulla roccia spianata."""
    lastre(c, box(X0 + SP, Z0 + SP, X1 - SP, Z1 - SP), SALE + 0.045, (0.7, 1.15), (0.8, 1.6), 0.72)


def lastre(c, dove, quota, fila, pezzo, chiara=1.0, passo=0.5, fuga=(0.30, 0.28, 0.25), fredda=(1, 1, 1)):
    """File di lastroni tagliati a occhio, con qualcuno spaccato. Nelle fughe resta il sale."""
    x0, z0, x1, z1 = dove.bounds
    tagli = z0 + np.array(pv.corsi(c, z1 - z0, *fila))
    def riga(j, x):
        return tagli[j] + (0.06 * math.sin(x * 1.3 + j * 2.1) if 0 < j < len(tagli) - 1 else 0)
    for j in range(len(tagli) - 1):
        x = x0 - c.a_caso(0, pezzo[0])
        sghembo = 0.0
        while x < x1:
            w, poi = c.a_caso(*pezzo), c.a_caso(-0.10, 0.10)
            giro = Polygon([(x + sghembo, riga(j, x)), (x + w + poi, riga(j, x + w)), (x + w - poi, riga(j + 1, x + w)), (x - sghembo, riga(j + 1, x))])
            pezzi = [giro]
            if c.caso.random() < 0.16:  # spaccato dal gelo o da un carico
                m, g = np.array(giro.centroid.coords[0]), c.a_caso(0.9, 2.2)
                e, d = np.array([math.cos(g), math.sin(g)]) * 5, np.array([-math.sin(g), math.cos(g)]) * 5
                meta = Polygon([m - e, m + e, m + e + d, m - e + d])
                pezzi = [giro.intersection(meta).buffer(0.006), giro.difference(meta).buffer(0.006)]
            tinta = pv.tinta_pietra(c, 0.90) * c.a_caso(0.80, 1.06) * M.CALDO * chiara * np.array(fredda)
            for q in pezzi:
                q = q.intersection(dove)
                for g in getattr(q, "geoms", [q]):
                    M.lastra(c, g, quota, 0.09, 0.022, tinta, passo)
            x, sghembo = x + w, poi
    giro = list(dove.exterior.coords)[:-1]
    t = np.array(A.triangoli(list(range(len(giro))), [(x, 0, z) for x, z in giro]))
    p = np.array([G(x, z, quota - (0.008 if orti.LONTANO else 0.024)) for x, z in giro])
    su = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])[:, 2]
    t[su < 0] = t[su < 0][:, ::-1]
    c.aggiungi("granito_molo", p, t, p[t][:, :, :2], np.array(fuga), False)


def aia(c):
    """Dove il sale finisce di asciugare: un piano di lastroni, con l'orlo consumato che muore nella roccia."""
    x0, z0, x1, z1 = A.AIA
    giro = np.array(box(x0, z0, x1, z1).exterior.segmentize(1.1).coords)[:-1]
    m = np.array([(x0 + x1) / 2, (z0 + z1) / 2])
    dentro = (m - giro) / np.linalg.norm(m - giro, axis=1, keepdims=True)
    giro = giro + dentro * (0.16 + 0.15 * rumore(giro, 77, 1.5))[:, None]
    lastre(c, Polygon(giro), A.SALE + 0.05, (0.95, 1.55), (1.1, 2.3), 1.05, fuga=(1.30, 1.28, 1.22), fredda=(0.86, 0.88, 0.93))


def porta(c):
    """Due ante di tavole, aperte contro il muro: qui il carretto entra ogni giorno. Le bandelle girano su cardini murati."""
    larga = (PY1 - PY0) / 2
    for s, y in ((-1, PY0), (1, PY1)):
        fuori, t = X1 + 0.085, 0.0
        n = 5
        for i in range(n):
            w = larga / n
            m = y + s * (0.03 + w * (i + 0.5))
            giu = c.a_caso(0.03, 0.06)
            trave(c, (fuori, m, SALE + giu), (fuori, m, SALE + PALTA - 0.06), w - 0.008, 0.042, np.array(GRIGIO) * c.a_caso(0.82, 1.06), su=(1, 0, 0), tondo=0.006, storta=0.003)
        for z in (0.42, 1.86):
            trave(c, (fuori + 0.040, y + s * 0.06, SALE + z), (fuori + 0.040, y + s * (larga - 0.02), SALE + z), 0.036, 0.15, np.array(GRIGIO) * 0.9, tondo=0.008)
            M.ferro(c, np.array([fuori + 0.064, y - s * 0.02, SALE + z]), np.array([fuori + 0.064, y + s * (larga * 0.78), SALE + z]), 0.010, 0.055)
            M.ferro(c, np.array([X1 - 0.02, y - s * 0.02, SALE + z]), np.array([fuori + 0.075, y - s * 0.02, SALE + z]), 0.034, 0.034)
            if not orti.LONTANO:
                for q in (0.16, 0.42, 0.68):
                    borchia(c, (fuori + 0.071, y + s * larga * q, SALE + z), (1, 0, 0), 0.014)
        orti.sasso(c, G(fuori + 0.24, -(y + s * (larga - 0.12)), SALE - 0.03), (0.26, 0.30, 0.20), c.a_caso(0, 3), 0, "granito_molo", 1.0, 0.3)  # ferma l'anta col vento


def tetto(c):
    """Puntoni, tavolato annerito e ardesie. In mezzo il colmo e' aperto, con una lucerna di stecche: di li' esce il vapore."""
    l0, l1, mezza = LUCERNA
    su = lambda y, q=0.0: float(sotto_tetto(y)) + q
    for y in (Y0 + 0.28, Y1 - 0.28):
        trave(c, (X0 - 0.2, y, su(y, -0.13)), (X1 + 0.2, y, su(y, -0.13)), 0.20, 0.18, FULIGGINE, tondo=0.02)
    for a, b in ((X0 - 0.22, l0 + 0.1), (l1 - 0.1, X1 + 0.22)):
        trave(c, (a, MEZZO, su(MEZZO, -0.12)), (b, MEZZO, su(MEZZO, -0.12)), 0.14, 0.18, FULIGGINE, tondo=0.02)
    for x in np.linspace(X0 + 0.9, X1 - 0.9, 7):
        for s in (-1, 1):
            vuoto = mezza if l0 - 0.1 < x < l1 + 0.1 else 0.02
            a, b = MEZZO + s * vuoto, MEZZO + s * (MEZZO - Y0 + 0.34)
            trave(c, (x, a, su(a, -0.055)), (x, b, su(b, -0.055)), 0.10, 0.11, FULIGGINE * c.a_caso(0.85, 1.1), tondo=0.014)
    for y in (MEZZO - mezza, MEZZO + mezza):  # le correnti che reggono la lucerna, da puntone a puntone
        trave(c, (l0 - 0.15, y, su(y, -0.04)), (l1 + 0.15, y, su(y, -0.04)), 0.12, 0.16, FULIGGINE, tondo=0.014)
    fine = Y0 - 0.4
    tratti = ((X0 - 0.32, l0, 0.0), (l0, l1, mezza), (l1, X1 + 0.32, 0.0))
    for a, b, vuoto in tratti:
        for s in (-1, 1):  # il tavolato: da sotto si vedono le tavole nere, da sopra lo coprono le ardesie
            y0, y1 = MEZZO + s * vuoto, MEZZO + s * (MEZZO - fine)
            n = max(1, round(abs(y1 - y0) / 0.30)) if not orti.LONTANO else 1
            for i in range(n):
                p, q = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                v = np.array([(a, p, su(p)), (b, p, su(p)), (b, q, su(q)), (a, q, su(q))])
                v[:2, 1] += s * 0.008
                c.aggiungi("quercia_argento", v, [[3, 2, 1, 0] if s > 0 else [0, 1, 2, 3]], np.array([[(a, p), (b, p), (b, q), (a, q)]]), FULIGGINE * c.a_caso(0.7, 1.05), False)
            v = np.array([(a, y0, su(y0, 0.012)), (b, y0, su(y0, 0.012)), (b, y1, su(y1, 0.012)), (a, y1, su(y1, 0.012))])  # il dorso: fra un'ardesia e l'altra si vede legno, non il cielo
            for giro in ([0, 1, 2, 3], [3, 2, 1, 0]):
                c.aggiungi("quercia_argento", v, [giro], np.array([[(a, y0), (b, y0), (b, y1), (a, y1)]]), FULIGGINE * 0.5, False)
        ard = dict(esposta=0.33, pezzo=(0.34, 0.62))
        g, k = (fine, su(fine, 0.03)), (MEZZO - vuoto, su(MEZZO - vuoto, 0.03))
        sotto_gronda(c, a, b, g)
        ardesie(c, max(a, X0 - 0.30), min(b, X1 + 0.30), g, k, **ard)
    for a, b in ((X0 - 0.30, l0), (l1, X1 + 0.30)):
        colmo(c, a, b, su(MEZZO, 0.085))
    # bordi di testa: una tavola chiude il tetto sulle due facciate
    for x in (X0 - 0.27, X1 + 0.27):
        for s in (-1, 1):
            b = MEZZO + s * (MEZZO - fine - 0.02)
            trave(c, (x, MEZZO, su(MEZZO, -0.03)), (x, b, su(b, -0.03)), 0.035, 0.17, np.array(GRIGIO) * 0.85, tondo=0.006)
    lucerna(c, su)
    c.parti["ardesia"] = [(p, f, uv, np.asarray(col) * licheni(p), liscio) for p, f, uv, col, liscio in c.parti["ardesia"]]


def licheni(p):
    """Il licene giallo tiene le ardesie a chiazze, di piu' verso la gronda, dove resta l'umido; sotto il fumo del camino meno."""
    giu = np.clip((np.abs(p[:, 1] - MEZZO) - 0.5) / (MEZZO - Y0), 0, 1)
    k = np.clip((rumore(p, 83, 0.9) * 0.6 + rumore(p, 84, 0.28) * 0.45 + 0.30 * giu - 0.28) / 0.30, 0, 1)[:, None]
    return np.array([1.04, 1.0, 0.90]) * (1 - k) + np.array([1.75, 1.42, 0.62]) * k


def sotto_gronda(c, a, b, g):
    """La faccia di sotto della prima fila, che sporge oltre le tavole: e' cio' che vede chi sta contro il muro."""
    for s in (1, -1):
        y = lambda v: v if s > 0 else 2 * MEZZO - v
        v = np.array([(a, y(g[0] + 0.03), g[1] + 0.005 + 0.03 * PENDE), (b, y(g[0] + 0.03), g[1] + 0.005 + 0.03 * PENDE), (b, y(g[0] - 0.035), g[1] + 0.005 - 0.035 * PENDE), (a, y(g[0] - 0.035), g[1] + 0.005 - 0.035 * PENDE)])
        for giro in ([0, 1, 2, 3], [3, 2, 1, 0]):
            c.aggiungi("ardesia", v, [giro], np.array([[(a, 0), (b, 0), (b, 0.1), (a, 0.1)]]), (0.4, 0.4, 0.4), False)


def ardesie(c, a, b, g, k, **ard):
    """La stessa falda sui due lati del colmo. Da lontano un piano solo."""
    if orti.LONTANO:
        pv.falda_lontana(c, [(a, g[0], g[1] + 0.04), (b, g[0], g[1] + 0.04), (b, k[0], k[1] + 0.04), (a, k[0], k[1] + 0.04)])
        pv.falda_lontana(c, [(b, 2 * MEZZO - g[0], g[1] + 0.04), (a, 2 * MEZZO - g[0], g[1] + 0.04), (a, 2 * MEZZO - k[0], k[1] + 0.04), (b, 2 * MEZZO - k[0], k[1] + 0.04)])
        return
    pv.falda(c, a, b, g, k, **ard)
    pv.falda(c, -b, -a, (g[0] - 2 * MEZZO, g[1]), (k[0] - 2 * MEZZO, k[1]), lambda p: p * (-1, -1, 1), **ard)


def colmo(c, a, b, z):
    """Lastre di colmo piegate a due a due nella calce."""
    g = math.atan(PENDE)
    while a < b - 0.05:
        w = min(c.a_caso(0.42, 0.62), b - a)
        for s in (-1, 1):
            def porta_(p, a=a, w=w, s=s):
                y, h = p[:, 1] * s, p[:, 2]
                return np.stack([(a + p[:, 0]) if s > 0 else (a + w - p[:, 0]), MEZZO + y * math.cos(g) + h * math.sin(g) * s, z - abs(p[:, 1]) * math.sin(g) + h * math.cos(g)], 1)
            pv.blocco(c, "ardesia", (w - 0.006, 0.20, 0.026), porta_, 0.006, 0.3, 0.002, 0.004, np.ones(3) * c.a_caso(0.7, 1.05), dentro=0.15)
        a += w


def lucerna(c, su):
    l0, l1, mezza = LUCERNA
    piede, testa = su(MEZZO + mezza, 0.02), su(MEZZO, 0.52)
    grigio = np.array(GRIGIO)
    montanti = np.linspace(l0 + 0.06, l1 - 0.06, 5)
    for s in (-1, 1):
        y = MEZZO + s * mezza
        for x in montanti:
            trave(c, (x, y, piede), (x, y, testa), 0.085, 0.085, grigio * c.a_caso(0.85, 1), tondo=0.012)
        trave(c, (l0 - 0.1, y, testa + 0.03), (l1 + 0.1, y, testa + 0.03), 0.10, 0.09, grigio, tondo=0.012)
        n = 3 if orti.LONTANO else 6
        for i in range(n):  # stecche pendenti verso fuori: il vapore esce, la pioggia no
            z = piede + 0.13 + (testa - piede - 0.14) * i / (n - 1)
            e = np.array([0, s * 0.055, -0.045])
            for a, b in zip(montanti[:-1], montanti[1:]):
                d, m = np.array([b - a - 0.06, 0, 0]), np.array([(a + b) / 2, y, z])
                q = np.array([m - d / 2 - e, m + d / 2 - e, m + d / 2 + e, m - d / 2 + e])
                n_ = np.array([0, s * 0.045, 0.055]) * 0.13
                v = np.concatenate([q + n_, q - n_])
                f = [[0, 1, 2, 3], [7, 6, 5, 4], [3, 2, 6, 7]]
                f = f if s > 0 else [r[::-1] for r in f]
                uv = np.array([[(0, 0), (b - a, 0), (b - a, 0.14), (0, 0.14)]] * 3)
                c.aggiungi("quercia_argento", v, f, uv, grigio * c.a_caso(0.68, 1.0), False)
    alto = mezza + 0.22
    cima = testa + 0.06 + alto * PENDE
    for x in (l0 + 0.02, l1 - 0.02):  # le due testate di tavole
        s = 1 if x > 86 else -1
        for i in range(6):
            y = MEZZO - mezza + (i + 0.5) * 2 * mezza / 6
            h = cima - abs(y - MEZZO) * PENDE - 0.06
            trave(c, (x + s * 0.03, y, su(y, 0.02)), (x + s * 0.03, y, h), 2 * mezza / 6 - 0.006, 0.03, grigio * c.a_caso(0.75, 1), su=(1, 0, 0), tondo=0.005)
    a, b = l0 - 0.18, l1 + 0.18
    for s in (-1, 1):
        y = MEZZO + s * alto
        v = np.array([(a, MEZZO, cima - 0.02), (b, MEZZO, cima - 0.02), (b, y, cima - 0.02 - alto * PENDE), (a, y, cima - 0.02 - alto * PENDE)])
        c.aggiungi("quercia_argento", v, [[3, 2, 1, 0] if s > 0 else [0, 1, 2, 3]], np.array([[(a, 0), (b, 0), (b, 0.9), (a, 0.9)]]), FULIGGINE, False)
        c.aggiungi("quercia_argento", v + (0, 0, 0.012), [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], np.array([[(a, 0), (b, 0), (b, 0.9), (a, 0.9)]]), FULIGGINE * 0.5, False)
    ard = dict(esposta=0.30, pezzo=(0.34, 0.58), sbalzo=0.03)
    g, k = (MEZZO - alto, cima - alto * PENDE), (MEZZO, cima)
    sotto_gronda(c, a, b, g)
    ardesie(c, a + 0.02, b - 0.02, g, k, **ard)
    colmo(c, a, b, cima + 0.055)


def camino(c):
    """Canna quadra appoggiata alla testata: tira il fumo da sotto la padella."""
    x0, z0, x1, z1, alto = A.CAMINO
    y0, y1 = -z1, -z0
    k = sassi(sporco)
    h = alto - 0.18
    vedetta.muratura(c, y1 - y0, h, vedetta.verso("ovest", y1, x0, SALE), **k)
    vedetta.muratura(c, x1 - x0, h, vedetta.verso("sud", x0, y0, SALE), **k)
    vedetta.muratura(c, x1 - x0, h, vedetta.verso("nord", x1, y1, SALE), **k)
    tetto_ = float(sotto_tetto(MEZZO)) - SALE
    vedetta.muratura(c, y1 - y0, h - tetto_ + 0.9, vedetta.verso("est", y0, x1, SALE + tetto_ - 0.9), **k)
    vedetta.muratura(c, y1 - y0, tetto_ - 0.9, vedetta.verso("est", y0, x1, SALE), **sassi(nero))
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            giro = lambda k, a, b: vedetta.conci(k, x, y, sx, sy, SALE + a, SALE + b, 0.44, 0.27, 0.025, "granito_molo", CANTONI)
            if sx > 0 or orti.LONTANO:
                giro(c, 0, h)
            else:  # questi stanno nella stanza fino al tetto
                fin_qui = float(sotto_tetto(y)) - SALE - 0.05
                annerito(c, lambda k: giro(k, 0, fin_qui))
                giro(c, fin_qui, h)
    s, f = 0.10, 0.34  # la cornice sporge, perche' la pioggia non coli sulla canna
    for a, b in (((x0 - s, z0 + f), (x1 + s, z0 + f)), ((x0 - s, z1 + s), (x1 + s, z1 + s))):
        for t in (0.0, 0.5):
            w = (b[0] - a[0]) / 2
            pietra(c, (a[0] + t * 2 * w, a[1], SALE + h - 0.02), (w - 0.01, f + s, 0.20), 0, 0.04, 0.3, 0.80, senza=())
    for x in (x0 - s, x1 - f):
        pietra(c, (x, z1 - f, SALE + h - 0.02), (f + s, z1 - z0 - 2 * f, 0.20), 0, 0.04, 0.3, 0.80, senza=())
    q = [G(x0 + 0.2, z1 - 0.2, SALE + h + 0.03), G(x1 - 0.2, z1 - 0.2, SALE + h + 0.03), G(x1 - 0.2, z0 + 0.2, SALE + h + 0.03), G(x0 + 0.2, z0 + 0.2, SALE + h + 0.03)]
    c.aggiungi("granito_molo", q, [[0, 1, 2, 3]], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]), (0.03, 0.028, 0.025), False)


PADELLA = (85.15, A.FUOCO_CASA[2], 1.12)  # x, z, raggio


def brucia(p):
    """La pietra del focolare: nera alla bocca e sull'orlo, dove la fiamma lecca; grigia di cenere sui fianchi."""
    bocca = np.exp(-np.hypot(p[:, 0] - FX1, (p[:, 1] + A.FUOCO_CASA[2]) * 0.8) / 0.45)
    alto = np.clip((p[:, 2] - SALE) / FALTO, 0, 1)
    return (0.66 * (1 - 0.72 * bocca) * (1 - 0.22 * alto) * (0.92 + 0.14 * rumore(p, 73, 0.5)))[:, None] * np.array([1.03, 0.98, 0.91])


def focolare(c):
    annerito(c, pietre_focolare, brucia)
    fuoco_e_padella(c)


def pietre_focolare(c):
    """Un ferro di cavallo di pietra, con la bocca verso la porta. La padella di lamiera ribattuta posa sull'orlo."""
    k, bocca = 0.42, 0.42
    zm = (FZ0 + FZ1) / 2
    h = FALTO / 2
    for g in range(2):
        y0, y1 = SALE + h * g, SALE + h * (g + 1)
        filare(c, (FX0, FZ1), (FX1, FZ1), k, y0, y1, (0.45, 0.85), senza=())
        filare(c, (FX1, FZ0), (FX0, FZ0), k, y0, y1, (0.45, 0.85), senza=())
        for a, b in ((FZ1 - k, zm + bocca), (zm - bocca, FZ0 + k)):
            filare(c, (FX1, a), (FX1, b), k, y0, y1, (0.3, 0.6), senza=())
    for g in (-1, 1):  # le lastre di sopra, a filo; quella sulla bocca fa da architrave
        for a, b in ((FX0, FX0 + 1.1), (FX0 + 1.1, FX0 + 2.3), (FX0 + 2.3, FX1 + 0.03)):
            z = sorted((zm, zm + g * (FZ1 - zm + 0.03)))
            M.lastra(c, box(a, z[0], b, z[1]), SALE + FALTO + 0.10, 0.10, 0.03, pv.tinta_pietra(c, 0.8) * (0.75, 0.68, 0.6), 0.4)


def fuoco_e_padella(c):
    k, bocca = 0.42, 0.42
    zm = (FZ0 + FZ1) / 2
    nero_ = (0.05, 0.042, 0.036)
    a, b, u, v = FX1 - 1.5, FX1 - k + 0.02, zm - bocca - 0.3, zm + bocca + 0.3
    q = lambda *p: [G(*r) for r in p]
    for f in (q((a, v, SALE), (a, u, SALE), (a, u, SALE + FALTO), (a, v, SALE + FALTO)),  # il fondo della camera e i suoi fianchi, neri
              q((a, v, SALE + FALTO - 0.01), (a, u, SALE + FALTO - 0.01), (b + 0.4, u, SALE + FALTO - 0.01), (b + 0.4, v, SALE + FALTO - 0.01)),
              q((b, v, SALE), (a, v, SALE), (a, v, SALE + FALTO), (b, v, SALE + FALTO)), q((a, u, SALE), (b, u, SALE), (b, u, SALE + FALTO), (a, u, SALE + FALTO))):
        c.aggiungi("granito_molo", f, [[0, 1, 2, 3]], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]), nero_, False)
    x, z, r = PADELLA
    sotto = np.array(G(x, z, SALE + FALTO + 0.10))
    fette = 12 if orti.LONTANO else 44
    pv.tornito(c, [(0.001, 0.0), (r * 0.91, 0.0), (r * 0.985, 0.30), (r + 0.022, 0.315), (r + 0.022, 0.34), (r - 0.010, 0.34), (r * 0.965, 0.30), (r * 0.895, 0.015)], lambda p: p + sotto, "ferro_forgiato", FERRO, fette)
    pv.tornito(c, [(r * 0.93, 0.185), (r * 0.955, 0.285), (r * 0.935, 0.262), (r * 0.87, 0.228)], lambda p: p + sotto, "sale_grosso", np.array([0.92, 0.90, 0.87]), fette, fibra=False)  # la corona di sale sul bordo
    pv.tornito(c, [(r * 0.945, 0.232), (0.001, 0.232)], lambda p: p + sotto, "salamoia", np.array([0.95, 0.20, 0.0]), fette, fibra=False)
    if not orti.LONTANO:
        for i in range(30):
            g = 2 * math.pi * i / 30
            for e, alto in ((0.930, 0.07), (0.978, 0.26)):
                borchia(c, sotto + (math.cos(g) * (r * e + 0.004), math.sin(g) * (r * e + 0.004), alto), (math.cos(g), math.sin(g), -0.2), 0.013)
    for i in range(6 if orti.LONTANO else 13):  # la brace e i rami che stanno bruciando
        g = c.a_caso(-0.5, 0.5)
        p = G(A.FUOCO_CASA[0] + c.a_caso(-0.25, 0.12), z + c.a_caso(-0.2, 0.2), SALE + 0.03 + 0.012 * i)
        d = np.array([math.cos(g), math.sin(g), 0.04]) * c.a_caso(0.26, 0.42)
        ramo(c, np.array([p - d, p + d]), c.a_caso(0.012, 0.024), RAMO * 0.35, 5)


def scolatoio(c):
    """Il cesto a cono pieno di sale bagnato: l'acqua amara gocciola nel mastello, che non si butta."""
    x, z = A.SCOLATOIO
    o = np.array(G(x, z, SALE + 0.045))
    for sx in (-1, 1):
        for sy in (-1, 1):
            trave(c, o + (sx * 0.47, sy * 0.40, 0), o + (sx * 0.41, sy * 0.24, 1.30), 0.06, 0.06, GRIGIO, tondo=0.012)
        trave(c, o + (sx * 0.415, -0.36, 1.12), o + (sx * 0.415, 0.36, 1.12), 0.05, 0.06, GRIGIO, tondo=0.01)
    for sy in (-1, 1):  # due bastoni sotto l'orlo reggono il cesto
        orti.legno(c, o + (-0.50, sy * 0.235, 1.175), o + (0.50, sy * 0.235, 1.175), 0.022, orti.ARGENTO, 0.003, 0)
    vimini = np.array([0.66, 0.54, 0.38])
    raggio = lambda h: 0.045 + 0.265 * ((h - 0.52) / 0.74) ** 0.8
    if orti.LONTANO:
        pv.tornito(c, [(0.03, 0.52), (raggio(0.9), 0.9), (raggio(1.26), 1.26)], lambda p: p + o, "corda", vimini, 24)
    else:
        for i in range(18):
            g, h = 2 * math.pi * i / 18, np.linspace(0.52, 1.28, 5)
            pv.filo(c, np.stack([np.cos(g) * raggio(h), np.sin(g) * raggio(h), h], 1) + o, 0.008, "corda", vimini * 0.9, 4)
        for i, h in enumerate(np.linspace(0.54, 1.25, 20)):
            g = np.linspace(0, 2 * math.pi, 19)
            r = raggio(h) + 0.007 * np.where((np.arange(19) + i) % 2, 1, -1)
            r[-1] = r[0]
            pv.filo(c, np.stack([np.cos(g) * r, np.sin(g) * r, 0 * g + h], 1) + o, 0.015, "corda", vimini * c.a_caso(0.85, 1.1), 4)
        pv.tornito(c, [(0.02, 0.55), (raggio(0.9) - 0.022, 0.9), (raggio(1.24) - 0.022, 1.24)], lambda p: p + o, "sale_grosso", np.array([0.80, 0.78, 0.74]), 14, fibra=False)
    pv.tornito(c, [(raggio(1.24) - 0.01, 1.22), (0.20, 1.34), (0.09, 1.43), (0.001, 1.46)], lambda p: p * (1, 1, 1) + o + 0.012 * rumore(p, 91, 0.12)[:, None] * (1, 1, 0.5), "sale_grosso", np.array([0.95, 0.94, 0.92]), 24, fibra=False)
    mastello(c, o, 0.31, 0.38)


def mastello(c, o, r, h):
    pv.tornito(c, [(0.001, 0.0), (r * 0.88, 0.0), (r, h), (r - 0.026, h), (r * 0.84, 0.05), (0.001, 0.05)], lambda p: p + o, "larice_molo", np.array([0.72, 0.62, 0.50]), 10 if orti.LONTANO else 22)
    pv.tornito(c, [(0.001, h * 0.55), (r * 0.91, h * 0.55)], lambda p: p + o, "salamoia", np.array([1.0, 0.18, 0.0]), 16, fibra=False)
    for q in (0.09, h - 0.08):
        w = r * (0.88 + 0.12 * q / h)
        pv.tornito(c, [(w, q - 0.02), (w + 0.007, q - 0.018), (w + 0.009, q + 0.018), (w, q + 0.02)], lambda p: p + o, "ferro_forgiato", FERRO, 10 if orti.LONTANO else 22)


def ramo(c, punti, raggio, colore, k):
    """Un ramo tagliato, con le due teste chiuse: senza, da vicino ci si guardava dentro."""
    p = np.asarray(punti, float)
    pv.filo(c, p, raggio, "quercia_argento", colore, k)
    if orti.LONTANO:
        return
    q, _f, uv, col, liscio = c.parti["quercia_argento"][-1]
    n, m = len(q), np.stack([np.cos(np.arange(k) * 2 * math.pi / k), np.sin(np.arange(k) * 2 * math.pi / k)], 1) * raggio
    f = [[0, i + 1, i] for i in range(1, k - 1)] + [[k, k + i, k + i + 1] for i in range(1, k - 1)]
    c.aggiungi("quercia_argento", np.concatenate([q[:k], q[n - k:]]), f, np.concatenate([m, m])[np.array(f)], np.asarray(colore) * 1.25, False)


def fascina(c, centro, lunga, raggio, gira=0.0):
    """Rami di ginestrone stretti da due ritorte, con le cime spinose tutte da una parte."""
    asse = np.array([math.cos(gira), math.sin(gira), 0.0])
    lato = np.array([-asse[1], asse[0], 0.0])
    o = np.asarray(centro, float)
    metti = lambda t, a, r: o + t * asse + r * np.cos(a) * lato + r * np.sin(a) * SU
    lontano = orti.LONTANO
    cuore = np.array([metti(t, 0, 0) for t in (-lunga * 0.42, lunga * 0.38)])
    ramo(c, cuore, raggio * 0.86, RAMO * (0.8 if lontano else 0.32), 7)
    if lontano:
        return
    for i in range(25):
        a = i * 2.39996 + c.a_caso(-0.1, 0.1)
        r = raggio * (c.a_caso(0.86, 1.0) if i < 20 else c.a_caso(0.25, 0.7))
        da, al = -lunga / 2 + c.a_caso(-0.05, 0.12), lunga / 2 - c.a_caso(0.05, 0.35)
        t = np.array([da, -lunga * 0.2, lunga * 0.16, al])
        larghi = r * np.array([1.08, 0.94, 0.94, 1.12])
        giro = a + np.array([0, 0.12, 0.2, 0.3]) * c.a_caso(-1, 1)
        ramo(c, np.array([metti(u, g, q) for u, g, q in zip(t, giro, larghi)]), c.a_caso(0.013, 0.027), RAMO * c.a_caso(0.7, 1.25), 4)
    for i in range(26):  # le cime: rametti fini e secchi
        a, r = c.a_caso(0, 2 * math.pi), raggio * c.a_caso(0.3, 1.0)
        t = lunga / 2 - c.a_caso(0.1, 0.35)
        p = metti(t, a, r)
        q = metti(t + c.a_caso(0.14, 0.34), a + c.a_caso(-0.5, 0.5), r * c.a_caso(1.0, 1.35))
        pv.filo(c, np.array([p, q]), 0.006, "quercia_argento", np.array([0.55, 0.47, 0.27]) * c.a_caso(0.7, 1.15), 3)
    for t in (-lunga * 0.2, lunga * 0.16):
        for e in (-0.012, 0.012):
            g = np.linspace(0, 2 * math.pi, 15)
            pv.filo(c, np.array([metti(t + e, u, raggio * 0.97 + 0.016) for u in g]), 0.012, k=4)


def fascine(c):
    """Tre cataste contro la rupe, dove non piove: tre fascine a terra, due sopra, una in cima."""
    for i, (x0, z0, x1, z1) in enumerate(A.FASCINE):
        r = (z1 - z0) / 6.05
        for fila in range(3):
            for j in range(3 - fila):
                y = -z1 + r * (1.02 + 2.02 * j + 1.01 * fila)
                fascina(c, ((x0 + x1) / 2 + c.a_caso(-0.05, 0.05), y, SALE + r * (0.98 + 1.74 * fila)), (x1 - x0) * 0.93, r, c.a_caso(-0.03, 0.03) + math.pi * ((i + fila) % 2))


LAVORI = {"CasaMuri": muri, "CasaTetto": tetto, "CasaCamino": camino, "CasaPorta": porta, "CasaPavimento": pavimento, "Focolare": focolare, "Scolatoio": scolatoio, "Aia": aia, "Fascine": fascine}
MURI = ("CasaMuri", "CasaCamino")  # questi portano la fascia di sale che sale dal piede
STANZA = ("CasaMuri", "CasaTetto", "CasaCamino", "CasaPorta", "CasaPavimento", "Focolare", "Scolatoio")  # si guardano anche da dentro
FESSURA = 0.60  # quanto vuoto davanti basta perche' una faccia si veda (m)
DENTRO = ("CasaPavimento", "Focolare", "Scolatoio")  # da lontano non si vedono: nessuna versione leggera
