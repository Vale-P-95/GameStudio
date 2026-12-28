"""L'interno della loggia del pesce: la stanza vera al posto di quella grigia.

    python3 loggia_interno.py USCITA.glb [USCITA.blend]

Tutta pietra e acqua: tre archi trasversali reggono quattro volte basse, e sopra c'è il deposito del sale. La sorgente
esce al centro del fondo, riempie la vasca e corre in un canale fino alla caditoia sul mare. A ponente si pulisce il pesce,
a levante si pesa e si vende; sotto la botola le vasche dove si sala. Il fondo entra di 0,9 m sotto la terrazza delle reti.
Tavola di riferimento: interni-7. La facciata, i fianchi e il tetto restano ad `angolo_loggia.py`.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
import angolo_loggia as L  # noqa: E402
import rimessa_barche as R  # noqa: E402
from pezzi_interni import CASTAGNO, CORDA, LINO, MIELE, cavicchio, filo_grosso, liscia, nodo, pesa_normali, raddrizza, ritorta, tavola, trave_vera  # noqa: E402
from pezzi_veri import Cantiere, anello, arco, blocco, botte, cesta, curva_arco, filo, onda, pesce, tornito  # noqa: E402
from rimessa_interno import nastro, tubo  # noqa: E402

Z = L.Z
A, B, C, D = L.X0 + 0.5, L.X1 - 0.5, L.Y0 + L.MURO, L.pianta.FONDO_LOGGIA
SUOLO = R.QUOTA
IMPOSTA, CHIAVE, VOLTA, COLMO = 1.90, 2.85, 2.94, 3.14  # degli archi interni e delle volte, dal pavimento
MEZZO = 0.25  # metà della larghezza degli archi interni
PILE = [L.X0 + L.PILA / 2 + i * (L.PILA + L.LARGA) for i in range(1, L.LUCI)]
M = PILE[1]  # l'asse della sorgente e del canale
BOTOLA = L.pianta.BOTOLA_SALE
VASCA = 16.52  # il filo davanti della vasca della sorgente
VANI = [(x - L.LARGA / 2, x + L.LARGA / 2, Z, Z + L.ALTA, L.Y0 + 0.05) for x in L.CENTRI]
LANTERNA = np.array([20.3, 13.0, Z + 2.28])
LUME = tuple(LANTERNA)  # quella del fronte del porto (lanterne.py), appesa lì accanto: qui se ne calcola solo la luce rimbalzata
DENTRO = ((A, C, Z), (B, D, Z + COLMO))
FERRO = (0.19, 0.18, 0.17)
GRIGIA = np.array([0.93, 0.95, 0.96])
ACQUA = (0.30, 0.40, 0.40)
MODI = dict(sporge=0.026, storto=0.013, tondo=0.032, passo=0.15, giunta=0.012, sporco=0.30, muschio=lambda z: 0.42 * math.exp(-z / 0.30))
FONDI = (SUOLO - 0.013,)


def messo(*dove):
    return lambda p: p + np.array(dove, float)


def quadro(c, materiale, x0, x1, y0, y1, z, colore, liscio=False, n=1):
    """Un piano orizzontale che guarda in su, a scacchi di `n` lati se deve portare una tinta che cambia."""
    x, y = np.linspace(x0, x1, n + 1), np.linspace(y0, y1, n + 1)
    p = np.array([(u, v, z) for v in y for u in x])
    f = np.array([[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)])
    c.aggiungi(materiale, p, f, p[f][:, :, :2], colore, liscio)


# ---------------------------------------------------------------- la pietra che regge

def curva_volta(luce, freccia):
    """Arco ribassato percorso a passo costante: (lunghezza, funzione s -> scarto dalla mezzeria, quota, normale)."""
    r, sotto = curva_arco(luce, freccia)
    mezzo = math.asin(luce / 2 / r)

    def punto(s, fuori=0.0):
        a = s / r - mezzo
        return np.sin(a) * (r + fuori), np.cos(a) * (r + fuori) - sotto
    return 2 * mezzo * r, punto


def volta(c, xa, xb):
    """Botte bassa di conci fra due archi, con il vano della botola dove serve."""
    lungo, punto = curva_volta(xb - xa, COLMO - VOLTA)
    centro = (xa + xb) / 2
    s_di = lambda x: float(np.interp(x - centro, punto(np.linspace(0, lungo, 99))[0], np.linspace(0, lungo, 99)))
    fori = [(C - 0.04, D + 0.04, 0, lungo)]
    x0, x1, y0, y1 = BOTOLA
    if xa < x0 < xb:
        fori = [(C - 0.04, y0, 0, lungo), (y1, D + 0.04, 0, lungo), (y0, y1, 0, s_di(x0)), (y0, y1, s_di(x1), lungo)]
    for ya, yb, sa, sb in fori:  # la malta dietro i conci, in curva anche lei: da un giunto aperto non si vede il cielo
        s = np.linspace(sa, sb, 15)
        u, z = punto(s, 0.045)
        q = np.array([(centro + a, y, Z + VOLTA + b) for a, b in zip(u, z) for y in (ya, yb)])
        f = np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(14)])
        c.aggiungi("pietra", q, f, q[f][:, :, :2], (0.40, 0.37, 0.32))

        def posa(p, ya=ya, sa=sa):
            u, z = punto(p[:, 2] + sa, p[:, 1])
            return np.stack([centro + u, ya + p[:, 0], Z + VOLTA + z], 1)
        R.muro_magro(c, yb - ya, sb - sa, posa, pezzo=(0.34, 0.72), corso=(0.20, 0.31), chiara=0.97, **{**MODI, "sporco": 0, "muschio": None})


def coperte(p):
    """La malta delle volte sta dietro i conci: con la sua luce ogni giunto aperto sarebbe un buco nero."""
    fatte = np.zeros(len(p), bool)
    bordi = [A - 0.03, *(v for x in PILE for v in (x - MEZZO, x + MEZZO)), B + 0.03]
    for xa, xb in zip(bordi[::2], bordi[1::2]):
        lungo, punto = curva_volta(xb - xa, COLMO - VOLTA)
        qui = np.flatnonzero((p[:, 0] > xa - 0.05) & (p[:, 0] < xb + 0.05) & (p[:, 2] > Z + VOLTA - 0.05))
        u, z = punto(np.linspace(0, lungo, 800), 0.041)
        lontano, _ = cKDTree(np.c_[u, z]).query(np.c_[p[qui, 0] - (xa + xb) / 2, p[qui, 2] - Z - VOLTA])
        fatte[qui] |= lontano < 0.005
    return fatte


def archi(c):
    lungo, punto = curva_volta(D - C, CHIAVE - IMPOSTA)
    meta, conci = (C + D) / 2, 0.33
    for x in PILE:
        def sotto(p, x=x):
            u, z = punto(p[:, 2], p[:, 1])
            return np.stack([x + MEZZO - p[:, 0], meta + u, Z + IMPOSTA + z], 1)
        liscio = {**MODI, "sporco": 0, "muschio": None}
        R.muro_magro(c, 2 * MEZZO, lungo, sotto, pezzo=(0.5, 0.9), corso=(0.20, 0.27), chiara=1.03, **liscio)
        for lato in (1, -1):
            def ghiera(p, x=x, lato=lato):
                u, z = punto(p[:, 0], p[:, 2])
                return np.stack([x + lato * (MEZZO - p[:, 1]), meta + lato * u, Z + IMPOSTA + z], 1)
            R.muro_magro(c, lungo, conci, ghiera, fondo=lambda y: 0 * y + 1e-9, pezzo=(0.20, 0.27), corso=(conci, conci), chiara=1.05, **liscio)
            sopra = lambda y: np.interp(y - (D - C) / 2, *punto(np.linspace(0, lungo, 99), conci * 0.94)) + 1e-9
            posa = L.verso_est(x + MEZZO - 0.03, C) if lato > 0 else L.verso_ovest(x - MEZZO + 0.03, D)
            R.muro_magro(c, D - C, VOLTA - IMPOSTA + 0.06, lambda p, posa=posa: posa(p + (0, 0, IMPOSTA)), fondo=sopra, pezzo=(0.2, 0.44), corso=(0.16, 0.26), **liscio)
        for y0, y1 in ((C - 0.02, C + 0.28), (D - 0.28, D + 0.02)):  # lesene: portano l'arco fuori dal filo del muro
            z, tagli = 0.0, L.corsi(c, IMPOSTA - 0.13, 0.24, 0.36)
            for z0, z1 in zip(tagli[:-1], tagli[1:]):
                w = 0.012 * c.a_caso(-1, 1)
                blocco(c, "pietra", (2 * MEZZO + w, y1 - y0, z1 - z0 - 0.010), messo(x - MEZZO - w / 2, y0, Z + z0), 0.030, 0.13, 0.005, 0.014,
                       GRIGIA * c.a_caso(0.86, 1.06), dentro=0.35, muschio=0.4 * math.exp(-z0 / 0.4), senza=((2, 0), (1, 0 if y0 < meta else 1)))
            blocco(c, "pietra", (2 * MEZZO + 0.11, y1 - y0 + 0.05, 0.13), messo(x - MEZZO - 0.055, y0 - (0.05 if y0 > meta else 0), Z + IMPOSTA - 0.13), 0.022, 0.12, 0.004, 0.010,
                   GRIGIA * 1.05, dentro=0.2, senza=((1, 0 if y0 < meta else 1),))


def muri(c):
    fitto = dict(pezzo=(0.22, 0.56), corso=(0.16, 0.28), chiara=0.98)
    alto = COLMO + 0.02
    R.muro_magro(c, B - A + 0.06, alto, messo(A - 0.03, D, Z), pezzo=(0.30, 0.76), corso=(0.24, 0.36), chiara=0.98, **MODI)
    R.muro_magro(c, D - C + 0.06, alto, L.verso_est(A, C), **fitto, **MODI)
    R.muro_magro(c, D - C + 0.06, alto, L.verso_ovest(B, D + 0.06), **fitto, **MODI)
    filo_ = C + 0.03
    dentro = L.dietro(filo_)
    for i in range(L.LUCI + 1):
        R.muro_magro(c, L.PILA, L.IMPOSTA, lambda p, i=i: dentro(p + (i * (L.PILA + L.LARGA), 0, 0)), pezzo=(0.24, 0.62), corso=(0.20, 0.34), chiara=1.02, **MODI)
    for x in L.CENTRI:
        arco(c, L.LARGA + 0.02, L.IMPOSTA, L.ALTA - L.IMPOSTA + 0.01, 0.09, lambda p, x=x: dentro(p + (L.X1 - x, 0, 0)), conci=13, alto=0.34, sporge=0.02, chiara=1.05)
    R.muro_magro(c, L.X1 - L.X0, alto - L.IMPOSTA, lambda p: dentro(p + (0, 0, L.IMPOSTA)), fondo=lambda x: L.sopra_gli_archi(x) + 1e-9, **fitto, **{**MODI, "sporco": 0})


def volte(c):
    bordi = [A - 0.03, *(v for x in PILE for v in (x - MEZZO, x + MEZZO)), B + 0.03]
    for xa, xb in zip(bordi[::2], bordi[1::2]):
        volta(c, xa, xb)


def pavimento(c):
    bagnato = lambda x, y: 0.90 - 0.10 * math.exp(-abs(x - M) / 0.8)
    verde = lambda x, y: 0.55 * math.exp(-min(x - A, B - x, D - y) / 0.22) + 0.35 * math.exp(-max(abs(x - M) - 0.18, 0) / 0.12)
    for a, b in ((A - 0.03, M - 0.17), (M + 0.17, B + 0.03)):
        R.pavimento(c, a, b, L.Y0 - 0.01, D + 0.03, SUOLO, riga=(0.55, 0.92), pezzo=(0.62, 1.30), chiara=0.90, sporco=bagnato, muschio=verde, passo=0.13)
    quadro(c, "pietra", A - 0.1, B + 0.1, L.Y0, D + 0.1, SUOLO - 0.075, (0.22, 0.20, 0.17))
    # il canale: sponde, fondo d'acqua, e le lastre forate dove lo si attraversa
    for x, w in ((M - 0.172, 0.05), (M + 0.122, 0.05)):
        y = L.Y0
        while y < VASCA:
            l = min(c.a_caso(0.7, 1.2), VASCA - y)
            blocco(c, "pietra", (w, l - 0.008, 0.075), messo(x, y, SUOLO - 0.070), 0.008, 0.14, 0.002, 0.004, GRIGIA * c.a_caso(0.80, 0.98), senza=((2, 0),), muschio=0.3)
            y += l
    n = 60
    y = np.linspace(10.72, VASCA + 0.02, n)
    p = np.array([(M + s * 0.13, v, SUOLO - 0.022 + 0.0016 * math.sin(v * 19 + s) + 0.0012 * math.sin(v * 43 - 2 * s)) for v in y for s in (-1, 0, 1)])
    f = np.array([[j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3] for j in range(n - 1) for i in range(2)])
    c.aggiungi("acqua", p, f, p[f][:, :, :2], ACQUA)
    for i in range(6):
        y = 12.55 + i * 0.345
        for x0, x1 in ((-0.20, -0.055), (0.055, 0.20)):  # due guance e due testate lasciano la fessura vera
            blocco(c, "pietra", (x1 - x0, 0.335, 0.055), messo(M + x0, y, SUOLO - 0.046), 0.008, 0.1, 0.002, 0.004, GRIGIA * (0.98 + 0.04 * (i % 2)), senza=((2, 0),))
        for v in (0.0, 0.265):
            blocco(c, "pietra", (0.114, 0.07, 0.054), messo(M - 0.057, y + v, SUOLO - 0.046), 0.004, 0.1, 0.001, 0.003, GRIGIA * 0.97, senza=((2, 0),))
    for i in range(9):  # la caditoia, prima della soglia
        blocco(c, "ferro", (0.020, 0.40, 0.014), messo(M - 0.226 + i * 0.054, 10.72, SUOLO - 0.006), 0.003, 0.3, 0, 0, FERRO, senza=((2, 0),))
    for y in (10.70, 11.10):
        blocco(c, "ferro", (0.49, 0.024, 0.016), messo(M - 0.24, y, SUOLO - 0.006), 0.003, 0.3, 0, 0, FERRO, senza=((2, 0),))


# ---------------------------------------------------------------- acqua e sale

def cassone(c, x0, x1, y0, y1, alto, spesso=0.11, quanti=1, colore=0.86):
    """Vasca di lastroni ritti: davanti a tutta lunghezza, i fianchi si infilano dietro."""
    g = lambda: GRIGIA * colore * c.a_caso(0.93, 1.05)
    modi = dict(tondo=0.022, passo=0.10, ruvido=0.004, grosso=0.011, dentro=0.2, muschio=0.25)
    tagli = np.linspace(x0, x1, quanti + 1)
    for a, b in zip(tagli[:-1], tagli[1:]):
        blocco(c, "pietra", (b - a - 0.006, spesso, alto), messo(a, y0, Z), colore=g(), senza=((2, 0),), **modi)
    for x in (x0 + 0.004, x1 - spesso - 0.010):
        blocco(c, "pietra", (spesso, y1 - y0 - spesso - 0.006, alto - 0.004), messo(x, y0 + spesso + 0.004, Z), colore=g(), senza=((2, 0), (1, 1)), **modi)
    blocco(c, "pietra", (x1 - x0 - 2 * spesso, 0.05, alto - 0.01), messo(x0 + spesso, y1 - 0.05, Z), colore=g(), senza=((2, 0), (1, 1)), **modi)


def sorgente(c):
    x0, x1, alto = M - 1.0, M + 1.0, 0.74
    cassone(c, x0, x1, VASCA, D, alto, 0.12)
    n = 26
    xs, ys = np.linspace(x0 + 0.11, x1 - 0.11, n), np.linspace(VASCA + 0.11, D - 0.04, n)
    p = np.array([(x, y, Z + 0.685 + 0.0045 * math.sin(math.hypot(x - M, y - 17.0) * 46) * math.exp(-math.hypot(x - M, y - 17.0) * 2.3)) for y in ys for x in xs])
    f = np.array([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(n - 1) for i in range(n - 1)])
    c.aggiungi("acqua", p, f, p[f][:, :, :2], ACQUA)
    quadro(c, "pietra", x0 + 0.1, x1 - 0.1, VASCA + 0.1, D, Z + 0.30, (0.30, 0.33, 0.29))
    # la bocca: un blocco più vecchio del muro, con il doccione scavato
    blocco(c, "pietra", (0.46, 0.22, 0.42), messo(M - 0.23, D - 0.46, Z + 1.03), 0.035, 0.09, 0.006, 0.014, GRIGIA * 0.88, dentro=0.2, muschio=0.5, senza=((1, 1),))
    a = np.linspace(math.pi, 2 * math.pi, 9)
    sez = [(math.cos(k) * 0.070, math.sin(k) * 0.070) for k in a] + [(math.cos(k) * 0.045, math.sin(k) * 0.045) for k in a[::-1]]
    tubo(c, [[(M + u, D - 0.40 - 0.26 * t, Z + 1.27 - 0.05 * t + v) for u, v in sez] for t in np.linspace(0, 1, 5)], GRIGIA * 0.80, "pietra")
    # getto: parabola che si assottiglia, poi il troppo pieno che scavalca il bordo
    t = np.linspace(0, 1, 16)
    getto = np.stack([M + 0 * t, D - 0.655 - 0.13 * t, Z + 1.195 - 0.51 * t ** 2 - 0.0 * t], 1)
    filo_grosso(c, getto, 0.030 - 0.013 * t + 0.003 * np.sin(t * 21), "acqua", ACQUA, 9, tappi=False)
    velo = np.array([(0.14, 0.690), (0.05, 0.689), (0.0, 0.735), (-0.03, 0.728), (-0.05, 0.66), (-0.058, 0.50), (-0.062, 0.30), (-0.064, 0.12), (-0.066, -0.02)])
    nastro(c, [(M, VASCA + u, Z + v + 0.013) for u, v in velo], (1, 0, 0), np.linspace(0.16, 0.10, len(velo)), 0.012, ACQUA, "acqua", 0.003, tappi=False)


def mucchio(c, x0, x1, y0, y1, z, alto, seme):
    """Sale grosso: un cumulo rastrellato male, con le impronte della pala."""
    n = 34
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n))
    u, v = (X - x0) / (x1 - x0), (Y - y0) / (y1 - y0)
    q = np.stack([X, Y, 0 * X], -1).reshape(-1, 3)
    h = alto * (np.sin(np.pi * u) * np.sin(np.pi * v)) ** 0.6
    h += (0.022 * onda(q, seme, 0.22) + 0.010 * onda(q, seme + 1, 0.07) + 0.005 * onda(q, seme + 2, 0.022)).reshape(n, n)
    p = np.stack([X, Y, z + h], -1).reshape(-1, 3)
    f = np.array([[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(n - 1) for i in range(n - 1)])
    c.aggiungi("sale", p, f, p[f][:, :, :2], np.clip(0.80 + 0.12 * onda(q, seme + 5, 0.05), 0.6, 0.95)[:, None] * np.array([1.0, 1.01, 1.03]))


def salatura(c):
    for x0, x1, seme, alto in ((17.72, 19.36, 41, 0.035), (20.28, 21.52, 51, 0.10)):
        cassone(c, x0, x1, 16.62, D, 0.76, 0.11)
        mucchio(c, x0 + 0.10, x1 - 0.10, 16.72, D - 0.04, Z + 0.67, alto, seme)
    for i in range(7):  # merluzzi stesi sul sale, testa e coda alternate
        gira = math.pi / 2 + c.a_caso(-0.07, 0.07)
        x, l = 17.96 + i * 0.19, c.a_caso(0.42, 0.50)
        co, se = math.cos(gira), math.sin(gira)
        verso = 1 if i % 2 else -1
        posa = lambda p, x=x, co=co, se=se, l=l, verso=verso: np.stack([x + verso * (p[:, 0] - l / 2) * co - verso * p[:, 1] * se, 17.02 + verso * (p[:, 0] - l / 2) * se + verso * p[:, 1] * co, Z + 0.738 + p[:, 2]], 1)
        pesce(c, posa, l, scaglie=True)
    # la pala, piantata nel sale fino a metà
    piede, cima = np.array([20.95, 16.98, Z + 0.74]), np.array([21.28, 16.72, Z + 1.62])
    filo_grosso(c, [piede + (cima - piede) * t for t in np.linspace(0, 1, 8)], np.linspace(0.019, 0.016, 8), "legno", MIELE, 9, storto=0.003)
    d = (cima - piede) / np.linalg.norm(cima - piede)
    lato = np.cross(d, (0, 0, 1.0))
    lato /= np.linalg.norm(lato)
    fuori = np.cross(lato, d)
    tavola(c, (0.21, 0.018, 0.30), lambda p: piede - d * 0.22 + lato * (p[:, :1] - 0.105) + fuori * (p[:, 1:2] + 0.05 * (p[:, :1] / 0.105 - 1) ** 2 - 0.01) + d * p[:, 2:], MIELE * 0.9, tondo=0.006, passo=0.05, fibra=2)
    for x, y in ((22.02, 17.02), (22.64, 16.98)):  # si riempiono di pesce e sale, poi vanno al carro
        botte(c, messo(x, y, SUOLO), 0.30, 0.84, coperta=x < 22.3)
    mucchio(c, 22.64 - 0.18, 22.64 + 0.18, 16.98 - 0.18, 16.98 + 0.18, SUOLO + 0.74, 0.03, 61)


def botola(c):
    """Il telaio in cima alla volta, il paranco e quel che si vede del deposito: tavole, sacchi, la trave che porta."""
    x0, x1, y0, y1 = BOTOLA
    z0, z1 = Z + COLMO - 0.17, Z + L.SALE - Z + 0.10
    mz = (z0 + z1) / 2
    for y in (y0 - 0.02, y1 + 0.02):
        trave_vera(c, (x0 - 0.20, y, mz), (x1 + 0.20, y, mz), 0.15, z1 - z0, CASTAGNO, spacchi=2, tondo=0.012)
    for x in (x0 - 0.02, x1 + 0.02):
        trave_vera(c, (x, y0 + 0.05, mz + 0.006), (x, y1 - 0.05, mz + 0.006), 0.15, z1 - z0 - 0.03, CASTAGNO * 0.94, spacchi=2, tondo=0.012)
    for x in (x0 - 0.02, x1 + 0.02):
        for y, v in ((y0 - 0.098, -1), (y1 + 0.098, 1)):
            cavicchio(c, (x, y, mz), (0, v, 0), 0.016, 0.014)
    s, h = 0.75, L.SALE + 2.25  # la stanza di sopra, quanta se ne vede da sotto
    p = [(x0 - s, y0 - s), (x1 + s, y0 - s), (x1 + s, y1 + s), (x0 - s, y1 + s)]
    for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
        lungo = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / lungo, (by - ay) / lungo
        u = -0.03
        while u < lungo - 0.01:
            w = min(c.a_caso(0.18, 0.27), lungo - u)
            tavola(c, (w - 0.004, 0.022, h - L.SALE), lambda q, u=u, ax=ax, ay=ay, dx=dx, dy=dy: np.stack([ax + dx * (u + q[:, 0]) + dy * q[:, 1], ay + dy * (u + q[:, 0]) - dx * q[:, 1], L.SALE + q[:, 2]], 1),
                   MIELE * 0.72, passo=0.4, fibra=2)
            u += w
    quadro(c, "tavole", x0 - s, x1 + s, y0 - s, y1 + s, h, MIELE * 0.4)
    c.parti["tavole"][-1] = (*c.parti["tavole"][-1][:1], c.parti["tavole"][-1][1][:, ::-1], c.parti["tavole"][-1][2][:, ::-1], *c.parti["tavole"][-1][3:])
    for x, y, z, r in ((x1 + 0.40, y0 + 0.25, 0, .30), (x1 + 0.42, y0 + 0.85, 0, .29), (x1 + 0.38, y0 + 0.55, 0.36, .27), (x0 + 0.2, y1 + 0.40, 0, .29), (x0 + 0.85, y1 + 0.42, 0, .30)):
        sacco(c, (x, y, L.SALE + z), r)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    trave_vera(c, (x0 - s, my, L.SALE + 1.75), (x1 + s, my, L.SALE + 1.75), 0.15, 0.18, CASTAGNO * 0.85)
    basso = Z + 2.52  # la taglia: sotto ci si passa in piedi
    for dx in (-0.035, 0.035):
        ritorta(c, [(mx + dx, my, basso + 0.10 + t * (L.SALE + 1.62 - basso)) for t in np.linspace(0, 1, 30)], 0.013)
    taglia(c, (mx, my, basso))


def taglia(c, dove):
    """Bozzello a due guance con la puleggia in mezzo e il gancio sotto."""
    d = np.array(dove, float)
    a = np.linspace(0, 2 * math.pi, 22, endpoint=False)
    for y0, y1, r, col in ((-0.055, -0.030, 1.0, MIELE), (-0.024, 0.024, 0.80, MIELE * 0.7), (0.030, 0.055, 1.0, MIELE)):
        tubo(c, [[d + (math.cos(k) * 0.090 * r * q, y, math.sin(k) * 0.125 * r * q) for k in a] for y, q in ((y0, 0.90), (y0 + 0.007, 1.0), (y1 - 0.007, 1.0), (y1, 0.90))], col, "tavole", rovescia=True)
    for v in (-1, 1):
        cavicchio(c, d + (0, v * 0.055, 0), (0, v, 0), 0.016, 0.010, FERRO, "ferro")
    filo(c, [d + (0, 0.066 * math.cos(k), 0.10 + 0.065 * math.sin(k)) for k in np.linspace(0, math.pi, 9)], 0.008, "ferro", FERRO, 6)
    gambo = [(0, -0.12), (0, -0.17), (0, -0.20)] + [(0.043 - 0.043 * math.cos(k), -0.235 - 0.047 * math.sin(k)) for k in np.linspace(0.0, 3.9, 12)]
    filo_grosso(c, [d + (u, 0, v) for u, v in gambo], [0.010, 0.010, 0.011, *np.linspace(0.013, 0.005, 12)], "ferro", FERRO, 8)


def sacco(c, dove, r):
    """Sacco di sale pieno, seduto sul suo peso."""
    d, a = np.array(dove, float), np.linspace(0, 2 * math.pi, 26, endpoint=False)
    giri = []
    for z, q in ((0.0, 0.78), (0.03, 0.96), (0.12, 1.06), (0.24, 1.02), (0.36, 0.84), (0.44, 0.52), (0.48, 0.22), (0.53, 0.20), (0.57, 0.27)):
        k = 1 + 0.05 * np.sin(a * 5 + z * 9) * (1 + 3 * (z > 0.35))
        giri.append(np.stack([d[0] + np.cos(a) * r * q * k, d[1] + np.sin(a) * r * q * 0.86 * k, np.full(26, d[2] + z * r / 0.30)], 1))
    tubo(c, giri, LINO * 0.86, "panno")
    nodo(c, d + (0, 0, 0.505 * r / 0.30), (0, 0, 1), 0.21 * r, 0.007, 2)


# ---------------------------------------------------------------- il lavoro

def tonno(c, dove, k=1.0, gira=0.0):
    """Tonno appeso per la coda: dorso blu nero, fianco d'argento, pinnette gialle, falce della coda. `dove`: il gancio."""
    d, L_ = np.array(dove, float), 1.16 * k
    co, se = math.cos(gira), math.sin(gira)
    mondo = lambda q: d + np.stack([q[:, 0] * co - q[:, 1] * se, q[:, 0] * se + q[:, 1] * co, q[:, 2]], 1)
    t = np.unique(np.r_[np.linspace(0, 1, 46), np.linspace(0.73, 0.83, 30), 0.955, 0.975, 0.99, 0.996])
    mezzo = np.interp(t, [0, .04, .10, .20, .34, .50, .66, .78, .86, .92, .96, .985, 1], [.014, .020, .030, .056, .096, .124, .132, .126, .110, .084, .054, .028, .003]) * k
    fianco = mezzo * np.interp(t, [0, .06, .2, .5, 1], [1.25, .95, .72, .74, .72])
    a = np.linspace(0, 2 * math.pi, 30, endpoint=False)
    p = np.stack([np.outer(fianco, np.cos(a)), np.outer(mezzo, np.sin(a)), np.repeat(-0.10 * k - t[:, None] * L_, 30, 1)], -1)
    operc = np.exp(-((t[:, None] - 0.80 + 0.040 * np.cos(a) ** 2) / 0.0045) ** 2) * liscia(0.15, 0.45, np.abs(np.cos(a)))
    p[..., :2] *= (1 - 0.055 * operc)[..., None]
    su = np.sin(a)[None] * np.ones_like(t)[:, None]  # +1 dorso, -1 ventre
    macchia = onda(p.reshape(-1, 3) * (9, 9, 4), 17, 1.0).reshape(su.shape)
    dorso = liscia(0.02, 0.34, su + 0.16 * macchia)[..., None]
    pancia = liscia(-0.15, -0.8, su)[..., None]
    tinta = np.array([0.40, 0.44, 0.49]) * (1 - dorso) + np.array([0.035, 0.050, 0.085]) * dorso
    tinta = tinta * (1 - pancia) + np.array([0.70, 0.71, 0.70]) * pancia
    fini = onda(p.reshape(-1, 3), 23, 0.012).reshape(su.shape)  # scaglie minute, e le righe chiare di traverso sul ventre
    righe = np.sin(p[..., 2] / k * 95 + 1.5 * np.sin(p[..., 2] * 13)) * liscia(0.05, -0.3, su) * liscia(0.8, 0.6, t)[:, None]
    bocca = np.exp(-((su + 0.18) / 0.10) ** 2) * liscia(0.935, 0.955, t)[:, None]
    tinta *= (1 + 0.12 * macchia + 0.10 * fini + 0.10 * righe - 0.70 * operc - 0.75 * bocca)[..., None]
    n, m = su.shape
    f = np.array([[i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(n - 1) for j in range(m)])
    q = mondo(p.reshape(-1, 3))
    uv = np.stack([np.arctan2(p[..., 1], p[..., 0]) * 0.12, p[..., 2]], -1).reshape(-1, 2)
    c.aggiungi("pesce", q, f, uv[f], tinta.reshape(-1, 3))

    def pinna(prof, colore, spesso=0.004):
        """Lama nel piano del corpo (o fuori, se i punti hanno la x): due facce con lo spigolo."""
        w = np.array([(v[0] if len(v) == 3 else 0.0, v[-2], v[-1]) for v in prof], float) * k
        g = w.mean(0)
        for v in (1, -1):
            r = np.vstack([w, g + (v * spesso, 0, 0)])
            fc = np.array([[i, (i + 1) % len(w), len(w)] for i in range(len(w))])
            fc = np.vstack([fc, fc[:, ::-1]])
            c.aggiungi("pesce", mondo(r), fc, r[fc][:, :, 1:], colore, False)
    scuro, giallo = (0.045, 0.055, 0.075), (0.62, 0.50, 0.13)
    y_ = lambda s: float(np.interp(s, t, mezzo)) / k
    z_ = lambda s: -0.10 - s * 1.16
    pinna([(0.0, -0.095), (0.05, -0.075), (0.15, 0.0), (0.185, 0.055), (0.13, 0.012), (0.05, -0.045), (0, -0.055), (-0.05, -0.045), (-0.13, 0.012), (-0.185, 0.055), (-0.15, 0.0), (-0.05, -0.075)], scuro)
    for s in np.linspace(0.10, 0.36, 8):
        for lato in (1, -1):
            pinna([(lato * y_(s) * 0.96, z_(s) - 0.016), (lato * (y_(s) + 0.026), z_(s) + 0.022), (lato * y_(s) * 0.96, z_(s) + 0.010)], giallo, 0.002)
    pinna([(y_(.52) * .96, z_(.55)), (y_(.5) + .115, z_(.36)), (y_(.46) + 0.03, z_(.45)), (y_(.42) * .96, z_(.42))], giallo)
    pinna([(-y_(.50) * .96, z_(.52)), (-y_(.48) - .115, z_(.34)), (-y_(.44) - 0.03, z_(.43)), (-y_(.40) * .96, z_(.40))], giallo)
    pinna([(y_(.74) * .95, z_(.74)), (y_(.70) + .075, z_(.68)), (y_(.62) + .012, z_(.58)), (y_(.58) * .95, z_(.56))], scuro)
    for lato in (1, -1):
        x = lato * float(np.interp(.73, t, fianco)) / k
        lama = [(q, w * math.sin(math.pi * q ** 0.55) * 0.5 + 0.010 * q * q) for w, giro in ((0.052, 1), (-0.030, -1)) for q in np.linspace(0, 1, 9)[::giro]]
        pinna([(x * 0.97 + lato * 0.030 * math.sin(math.pi * min(q, 0.8)), h, z_(0.745) + 0.27 * q) for q, h in lama], scuro)
        x = lato * float(np.interp(.905, t, fianco))
        centro = mondo(np.array([(x * 0.93, 0.020 * k, z_(.905) * k)]))[0]
        verso = mondo(np.array([(lato * 1.0, 0.0, 0.0)]))[0] - d
        for r, s, col in ((0.0165, 0.004, (0.62, 0.60, 0.50)), (0.0095, 0.0062, (0.01, 0.01, 0.012))):
            cavicchio(c, centro, verso, r * k, s * k, col, "pesce")
    filo(c, [d + (0, 0, 0.0), d + (0, 0, 0.05)], 0.004, "ferro", FERRO, 5)
    nodo(c, d + (0, 0, -0.125 * k), (0, 0, 1), 0.020 * k, 0.006, 3)
    ritorta(c, [d + (0.018 * math.sin(v * math.pi), 0, -0.12 * k + v * (0.12 * k + 0.02)) for v in np.linspace(0, 1, 8)], 0.006)


def sbarra(c):
    y, z = D - 0.46, Z + 2.18
    for x in (13.72, 15.28):
        filo(c, [(x, D + 0.05, z), (x, y - 0.02, z)], 0.016, "ferro", FERRO, 8)
        filo(c, [(x, D + 0.05, z - 0.34), (x, D - 0.10, z - 0.27), (x, y + 0.05, z - 0.01)], 0.010, "ferro", FERRO, 7)
    filo(c, [(x, y, z + 0.024) for x in np.linspace(13.60, 15.40, 9)], 0.017, "ferro", FERRO, 10)
    for x, k, gira in ((13.86, 1.0, 1.32), (14.27, 0.90, 1.85), (14.70, 1.06, 1.18), (15.13, 0.94, 1.62)):
        a = np.linspace(-0.4, 3.6, 12)
        filo(c, [(x, y + 0.027 * math.cos(v), z + 0.024 + 0.030 * math.sin(v)) for v in a] + [(x, y - 0.026, z - 0.02), (x, y, z - 0.055)], 0.006, "ferro", FERRO, 6)
        tonno(c, (x, y, z - 0.10), k, gira)
    # la canaletta che porta via il gocciolio
    for v in (D - 0.62, D - 0.30):
        blocco(c, "pietra", (1.85, 0.05, 0.035), messo(13.55, v, SUOLO), 0.010, 0.12, 0.002, 0.005, GRIGIA * 0.85, senza=((2, 0),))


def banco_pietra(c, x0, x1, y0, y1, alto, pilastrini, labbro):
    """Piano di lastre su muretti. `labbro`: -1 se il bordo rialzato sta a ovest, 1 se sta a est."""
    tagli = np.r_[y0, np.sort(c.caso.uniform(-0.12, 0.12, len(pilastrini) - 2) + np.array(pilastrini[1:-1])), y1]
    for a, b in zip(tagli[:-1], tagli[1:]):
        blocco(c, "pietra", (x1 - x0, b - a - 0.005, 0.105), messo(x0, a, Z + alto - 0.105), 0.016, 0.10, 0.0025, 0.007, GRIGIA * c.a_caso(0.96, 1.06), dentro=0.2)
        x = x1 - 0.055 if labbro > 0 else x0 + 0.004
        blocco(c, "pietra", (0.052, b - a - 0.008, 0.030), messo(x, a, Z + alto - 0.004), 0.010, 0.10, 0.0015, 0.004, GRIGIA * 0.98, senza=((2, 0),))
    for y in pilastrini:
        for z0, z1 in zip((0, 0.36), (0.352, alto - 0.107)):
            blocco(c, "pietra", (x1 - x0 - 0.12, 0.26, z1 - z0), messo(x0 + 0.06, y - 0.13, Z + z0), 0.024, 0.11, 0.004, 0.010, GRIGIA * c.a_caso(0.82, 0.98), dentro=0.3, muschio=0.3, senza=((2, 0),))


def coltello(c, posa, lama=0.19):
    blocco(c, "legno", (0.115, 0.024, 0.020), posa, 0.006, 0.05, 0, 0, MIELE * 0.6, fibra=0)
    v = np.array([(0.112, 0.001, 0.010), (0.112 + lama * 0.75, 0.0, 0.010), (0.112 + lama, 0.020, 0.010), (0.112 + lama * 0.6, 0.034, 0.010), (0.112, 0.030, 0.010)])
    g = v.mean(0)
    q = np.vstack([v, g + (0, -0.004, 0.0016), g + (0, -0.004, -0.0016)])
    f = [[i, (i + 1) % 5, 5] for i in range(5)] + [[(i + 1) % 5, i, 6] for i in range(5)]
    c.aggiungi("ferro", posa(q), f, q[np.array(f)][:, :, :2], (0.52, 0.52, 0.53), False)


def pulitura(c):
    x0, x1, y0, y1 = A + 0.02, A + 0.87, 11.35, 16.05
    banco_pietra(c, x0, x1, y0, y1, 0.90, (11.52, 13.05, 14.55, 15.88), 1)
    su = lambda x, y, gira, z=0.902: (lambda p: np.stack([x + p[:, 0] * math.cos(gira) - p[:, 1] * math.sin(gira), y + p[:, 0] * math.sin(gira) + p[:, 1] * math.cos(gira), Z + z + p[:, 2]], 1))
    for y, n in ((11.80, 4), (12.62, 3), (15.05, 4)):
        for i in range(n):
            pesce(c, su(A + 0.14 + c.a_caso(-0.02, 0.02), y + i * 0.135, c.a_caso(-0.09, 0.09), 0.918), c.a_caso(0.44, 0.54), scaglie=True)
    # il tagliere dove si sfiletta, con un pesce aperto a metà lavoro
    tavola(c, (0.52, 0.34, 0.030), su(A + 0.22, 13.72, 0.03), MIELE * 1.05, tondo=0.007, passo=0.06, fibra=0)
    pesce(c, su(A + 0.24, 13.90, 0.05, 0.950), 0.48, scaglie=True)
    coltello(c, su(A + 0.52, 13.66, 1.9, 0.932))
    for i, (y, piena) in enumerate(((12.28, 1), (12.70, 0), (13.62, 1), (14.05, 1), (15.20, 0))):
        r = 0.21
        cesta(c, messo(A + 0.48, y, SUOLO), r, 0.33, 13, fine=2)
        if piena:
            for k in range(7):
                g = k * 0.9 + i
                pesce(c, lambda p, y=y, g=g, k=k: np.stack([A + 0.48 + (p[:, 0] - 0.13) * math.cos(g) - (p[:, 1] - 0.05 + 0.018 * k) * math.sin(g),
                                                            y + (p[:, 0] - 0.13) * math.sin(g) + (p[:, 1] - 0.05 + 0.018 * k) * math.cos(g), SUOLO + 0.265 + 0.011 * k + p[:, 2]], 1), 0.27)
    # la rastrelliera dei coltelli e dei ganci
    z = Z + 1.62
    tavola(c, (0.030, 2.70, 0.11), messo(A + 0.028, 12.35, z), MIELE * 0.62, tondo=0.008, passo=0.12, fibra=1)
    for y in (12.55, 13.7, 14.85):
        cavicchio(c, (A + 0.058, y, z + 0.055), (1, 0, 0), 0.012, 0.006, FERRO, "ferro")
    for i, l in enumerate((0.16, 0.19, 0.22, 0.25, 0.19)):
        y = 12.75 + i * 0.235
        coltello(c, lambda p, y=y: np.stack([A + 0.072 + p[:, 2] - 0.01, y + p[:, 1] - 0.012, z + 0.085 - p[:, 0]], 1), l)
        cavicchio(c, (A + 0.058, y, z + 0.065), (1, 0, 0), 0.006, 0.030, FERRO, "ferro")
    for i in range(4):
        y = 14.10 + i * 0.17
        a = np.linspace(0, 4.0, 10)
        filo(c, [(A + 0.06, y, z + 0.05), (A + 0.085, y, z + 0.045), (A + 0.09, y, z - 0.06)] + [(A + 0.09, y + 0.030 - 0.030 * math.cos(v), z - 0.075 - 0.032 * math.sin(v)) for v in a], 0.0055, "ferro", FERRO, 6)


def vendita(c):
    x0, x1, y0, y1 = B - 0.90, B - 0.02, 11.35, 14.95
    banco_pietra(c, x0, x1, y0, y1, 0.84, (11.52, 13.15, 14.78), -1)
    for i in range(3):  # cassette di assi con il pesce scelto, in fila
        y = 11.50 + i * 0.80
        for v in (0.0, 0.666):
            tavola(c, (0.66, 0.014, 0.09), messo(B - 0.76, y + v, Z + 0.842), MIELE, tondo=0.004, passo=0.12, fibra=0)
        for x in (B - 0.76, B - 0.114):
            tavola(c, (0.014, 0.652, 0.085), messo(x, y + 0.014, Z + 0.842), MIELE * 0.95, tondo=0.004, passo=0.12, fibra=1)
        tavola(c, (0.632, 0.652, 0.012), messo(B - 0.746, y + 0.014, Z + 0.842), MIELE * 0.8, tondo=0.003, passo=0.15, fibra=1)
        for k in range(5 if i else 4):
            pesce(c, lambda p, y=y, k=k: np.stack([B - 0.70 + p[:, 0], y + 0.12 + k * 0.118 + p[:, 1], Z + 0.878 + p[:, 2]], 1), 0.52 - 0.05 * i, scaglie=True)
    # la stadera: braccio dal muro, asta, piatto a tre catene, romano
    y, zc = 14.35, Z + 2.12
    x = B - 0.52
    filo(c, [(B + 0.04, y, zc + 0.10), (x - 0.05, y, zc + 0.10)], 0.015, "ferro", FERRO, 8)
    filo(c, [(B + 0.04, y, zc - 0.22), (B - 0.16, y, zc - 0.10), (x + 0.06, y, zc + 0.085)], 0.010, "ferro", FERRO, 7)
    filo(c, [(x, y, zc + 0.10), (x, y, zc - 0.06)], 0.007, "ferro", FERRO, 6)
    anello(c, np.array([0, 0, 0]), 0.022, 0.005, messo(x, y, zc - 0.075))
    trave_vera(c, (x, y - 0.24, zc - 0.115), (x, y + 0.74, zc - 0.085), 0.013, 0.022, FERRO, spacchi=0, ascia=0, tondo=0.003, materiale="ferro", storta=0)
    for i in range(18):
        blocco(c, "ferro", (0.016, 0.002, 0.007), messo(x - 0.008, y + 0.08 + i * 0.034, zc - 0.098 + i * 0.00104), 0.0004, 0.1, 0, 0, (0.30, 0.29, 0.27))
    cima, giu = np.array([x, y - 0.22, zc - 0.125]), zc - 0.74
    for k in range(3):
        a = k * 2.094 + 0.4
        fine = np.array([x + 0.185 * math.cos(a), y - 0.22 + 0.185 * math.sin(a), giu + 0.035])
        n = 26
        for j in range(n):  # maglie una dritta e una di taglio
            p0 = cima + (fine - cima) * ((j + 0.5) / n)
            v = (fine - cima) / np.linalg.norm(fine - cima)
            u = np.cross(v, (math.cos(a), math.sin(a), 0) if j % 2 else (-math.sin(a), math.cos(a), 0.0))
            u /= np.linalg.norm(u)
            g = np.linspace(0, 2 * math.pi, 9)
            filo(c, p0 + np.cos(g)[:, None] * v * 0.0155 + np.sin(g)[:, None] * u * 0.0065, 0.0017, "ferro", FERRO, 4)
    tornito(c, [(0.0, 0.0), (0.12, 0.004), (0.18, 0.022), (0.195, 0.040), (0.190, 0.041), (0.172, 0.027), (0.115, 0.010), (0.0, 0.007)], messo(x, y - 0.22, giu), "ferro", (0.48, 0.36, 0.22), 30)
    tornito(c, [(0, -0.20), (0.030, -0.195), (0.048, -0.165), (0.050, -0.12), (0.034, -0.085), (0.012, -0.07), (0.010, -0.05), (0, -0.05)], messo(x, y + 0.42, zc - 0.105), "ferro", FERRO, 18)
    anello(c, np.array([0, 0, -0.022]), 0.026, 0.0045, messo(x, y + 0.42, zc - 0.105))


def sporca(o):
    """Tutto è bagnato: nell'alfa l'acqua, nel colore l'umido, il sale ai piedi delle vasche e il nero delle volte."""
    m = o.data
    n = len(m.vertices)
    p, c, tinta = np.empty(n * 3), np.empty(n * 4), m.color_attributes["Color"]
    m.vertices.foreach_get("co", p)
    tinta.data.foreach_get("color", c)
    p, c = p.reshape(-1, 3), c.reshape(-1, 4)
    macchia = onda(p, 71, 0.7) * 0.5 + onda(p, 72, 0.22) * 0.3
    mat = np.zeros(n, int)
    for f in m.polygons:
        mat[list(f.vertices)] = f.material_index
    nomi = np.array([q.name.split(".")[0] for q in m.materials])[mat]
    pietra, z = nomi == "pietra", p[:, 2] - Z
    lastre = pietra & (z < 0.03)
    canale = np.exp(-np.abs(p[:, 0] - M) / 0.9)
    fonte = np.exp(-np.hypot(np.clip(np.abs(p[:, 0] - M) - 1, 0, None), np.clip(VASCA - p[:, 1], 0, None)) / 0.7)
    banchi = np.exp(-np.clip(np.minimum(p[:, 0] - A - 0.9, B - 0.9 - p[:, 0]), 0, None) / 0.5)
    umido = np.where(lastre, np.clip(0.34 + 0.55 * np.maximum(np.maximum(canale, fonte), 0.7 * banchi) + 0.55 * macchia, 0.05, 1), 0)
    umido = np.maximum(umido, np.where(pietra & ~lastre & (z < 1.0), np.clip(0.75 - z / 0.8 + 0.4 * macchia, 0, 0.8), 0))
    vasca = pietra & (np.abs(p[:, 0] - M) < 1.02) & (p[:, 1] > VASCA - 0.02) & (z < 1.3)
    umido = np.maximum(umido, np.where(vasca, np.clip(0.55 + 0.5 * macchia + 0.5 * np.exp(-np.abs(p[:, 0] - M) / 0.12), 0, 1), 0))
    piano = pietra & (z > 0.8) & (z < 0.95) & ((p[:, 0] < A + 0.9) | (p[:, 0] > B - 0.95))
    umido = np.maximum(umido, np.where(piano, np.clip(0.6 + 0.6 * macchia, 0.1, 1), 0))
    c[:, :3] *= (1 - 0.38 * umido)[:, None]
    verde = np.where(pietra & (z < 0.75) & (z > 0.02), np.clip(0.55 * np.exp(-z / 0.28) + 0.5 * macchia - 0.12, 0, 0.55), 0)[:, None]
    verde = np.maximum(verde, np.where(vasca, 0.35 * np.exp(-np.abs(p[:, 0] - M) / 0.25), 0)[:, None])
    c[:, :3] = c[:, :3] * (1 - verde) + c[:, :3] * np.array([0.62, 0.74, 0.42]) * verde
    sale = np.where(pietra & (p[:, 0] > 17.6) & (p[:, 0] < 21.6) & (p[:, 1] > 16.4) & (z < 0.8), np.clip(0.8 * np.exp(-((z - 0.10) / 0.10) ** 2) + 0.7 * np.exp(-((z - 0.76) / 0.05) ** 2) + 0.9 * macchia - 0.35, 0, 0.8), 0)[:, None]
    c[:, :3] = c[:, :3] * (1 - sale) + np.array([1.0, 1.0, 1.0]) * sale
    umido *= 1 - 0.8 * sale[:, 0]
    sangue = np.where(piano & (p[:, 0] < A + 0.9), np.clip(np.exp(-((p[:, 1] - 13.85) / 0.35) ** 2) * (0.35 + 0.6 * macchia), 0, 0.35), 0)[:, None]
    c[:, :3] = c[:, :3] * (1 - sangue) + np.array([0.30, 0.10, 0.07]) * sangue
    c[:, 3] = 1 - umido
    tinta.data.foreach_set("color", np.clip(c, 0, 1).ravel())


PARTI = {"Struttura": (muri, archi, pavimento), "Volte": (volte,), "Acqua": (sorgente, salatura), "Mestiere": (botola, sbarra, pulitura, vendita)}


def fuori():
    """Quello che sta fuori non si esporta, ma ferma il sole e rimanda la luce: muri, tetto, banchina, mare."""
    c = Cantiere(1)
    L.ombra(c)
    e, alto = 0.14, Z + COLMO + 0.4
    for q in ([(A - 0.5, D + e, Z - 0.3), (B + 0.5, D + e, Z - 0.3), (B + 0.5, D + e, alto), (A - 0.5, D + e, alto)],
              *([(x, L.Y1 - 0.6, Z - 0.3), (x, D + 0.3, Z - 0.3), (x, D + 0.3, alto), (x, L.Y1 - 0.6, alto)] for x in (A - e, B + e)),
              [(A - 0.5, L.Y1 - 0.6, Z + COLMO + 0.06), (B + 0.5, L.Y1 - 0.6, Z + COLMO + 0.06), (B + 0.5, D + 0.3, Z + COLMO + 0.06), (A - 0.5, D + 0.3, Z + COLMO + 0.06)]):
        c.aggiungi("ombra", np.array(q), [[0, 1, 2, 3]], np.zeros((1, 4, 2)), (1, 1, 1), False)
    z = Z - 0.03
    for p, colore in (([(-6, 4, z), (40, 4, z), (40, L.Y0 + 0.1, z), (-6, L.Y0 + 0.1, z)], (0.95, 0.92, 0.88)), ([(-45, -60, 0), (75, -60, 0), (75, 4, 0), (-45, 4, 0)], (0.10, 0.22, 0.24))):
        c.aggiungi("pietra", p, [[0, 1, 2, 3]], np.array([p])[:, :, :2], colore, False)
    return c.finisci("Fuori")


def costruisci(solo=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fatti = []
    for i, (nome, pezzi) in enumerate(PARTI.items()):
        if solo and nome not in solo:
            continue
        c = Cantiere(900 + i)
        for f in pezzi:
            f(c)
        raddrizza(c)
        o = c.finisci("Loggia" + nome)
        pesa_normali(o)
        sporca(o)
        fatti.append(o)
        print(f"{o.name}: {len(o.data.vertices)} punti, {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli", flush=True)
    return fatti


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    if len(sys.argv) > 2:
        bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
