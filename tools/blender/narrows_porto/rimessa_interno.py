"""L'interno della rimessa delle barche: la stanza vera al posto di quella grigia, stesse misure e stessi oggetti.

    python3 rimessa_interno.py USCITA.glb [USCITA.blend]

Una navata aperta sul mare. Davanti all'arco est la barca in costruzione, sulle guide che portano allo scivolo; davanti
all'arco ovest il legno entra dritto e va sulla rastrelliera. In fondo la cassa del vapore ammorbidisce le assi a pochi
passi dalla barca, e l'argano sta sull'asse delle guide. Tavola di riferimento: interni-6. Facciata, fianchi e tetto
visti da fuori restano a `rimessa_barche.py`, di cui qui si riusano misure e capriate.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import rimessa_barche as R  # noqa: E402
from pezzi_interni import (CASTAGNO, CORDA, LINO, MIELE, assi_di, cavicchio, ceppo, filo_grosso, liscia, pesa_normali, raddrizza, ritorta, secchio, sgabello,  # noqa: E402
                           tavola, trave_vera)
from pezzi_veri import Cantiere, anello, arco, banco, blocco, botte, curva_arco, filo, onda, piano_fitto, tinta_pietra, tornito  # noqa: E402

Z, META = R.Z, R.META
A, B, C, D = R.X0 + R.PARETE, R.X1 - R.PARETE, R.Y0 + R.MURO, R.pianta.FONDO_RIMESSA  # il fondo è scavato nella rupe, sotto la falda
CX = 35.3  # l'asse della barca, delle guide e dello scivolo
PRUA, LUNGA, MEZZA, FONDO, CHIGLIA = 11.0, 4.4, 0.84, 0.80, Z + 0.56
ARRETRA = np.array([0, D - 17.5, 0])  # quanto il fondo sta più indietro di quando la stanza era profonda 6,9 m
FUOCO = np.array([30.14, 16.52, Z + 0.09]) + ARRETRA
LUME = tuple(FUOCO + (0, -0.05, 0.22))
VANI = [(x - R.LARGA / 2, x + R.LARGA / 2, Z, Z + R.ALTA, R.Y0 + 0.05) for x in R.CENTRI]
DENTRO = ((A, C, Z), (B, D, R.COLMO))
QUERCIA = CASTAGNO * (1.02, 1.03, 1.05)
FRESCO = MIELE * (1.02, 1.04, 1.02)
FERRO = (0.19, 0.18, 0.17)
SUOLO = R.QUOTA
FONDI = (SUOLO - 0.035, SUOLO - 0.013)


def legno_vecchio(c, da, a, largo, alto, colore=None, su=(0, 0, 1), passo=0.12, storta=0.008, tondo=0.014, senza=(), **_):
    """Le travi di `rimessa_barche`, ma squadrate ad ascia: qui sotto si passa, da fuori si vedono solo da lontano."""
    da, a = np.array(da, float), np.array(a, float)
    if abs(a[1] - (R.Y1 - 0.1)) < 1e-6 and abs(da[2] - R.Z_CATENA) < 1e-6:
        a[1] = D + 0.12  # la catena arriva fin sul muro di fondo
    grossa = max(largo, alto) > 0.12
    trave_vera(c, da, a, largo, alto, QUERCIA * 0.92, su=su, spacchi=2 if grossa else 0, ascia=0.005 if grossa else 0.002, tondo=0.012, passo=0.09, storta=storta)


# ---------------------------------------------------------------- forme che si piegano

def tubo(can, giri, colore, materiale="tavole", tappi=True, rovescia=False):
    """Pelle attorno a una fila di sezioni con lo stesso numero di punti: `giri` è (lungo, attorno, 3)."""
    giri = np.asarray(giri, float)
    n, k = giri.shape[:2]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(giri.mean(1), axis=0), axis=1))]
    lati = np.linalg.norm(np.diff(np.concatenate([giri, giri[:, :1]], 1), axis=1), axis=2).mean(0)
    g = np.r_[0, np.cumsum(lati)]
    I, J = (v.ravel() for v in np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij"))
    f = np.stack([I * k + J, I * k + (J + 1) % k, (I + 1) * k + (J + 1) % k, (I + 1) * k + J], 1)
    uv = np.stack([np.stack([g[J], s[I]], -1), np.stack([g[J + 1], s[I]], -1), np.stack([g[J + 1], s[I + 1]], -1), np.stack([g[J], s[I + 1]], -1)], 1)
    p = giri.reshape(-1, 3)
    c = np.asarray(colore) * can.a_caso(0.86, 1.10) * (1 + 0.09 * onda(p * (3, 1, 3), int(can.caso.integers(1 << 30)), 0.6))[:, None]
    verso = slice(None, None, -1) if rovescia else slice(None)
    can.aggiungi(materiale, p, f[:, verso], uv[:, verso] + can.caso.random(2), c)
    if tappi:
        for i, dritto in ((0, True), (n - 1, False)):
            q = np.concatenate([giri[i], giri[i].mean(0)[None]])
            t = np.array([[j, k, (j + 1) % k] for j in range(k)])
            t = t if dritto != rovescia else t[:, ::-1]
            can.aggiungi(materiale, q, t, (q @ np.array([[1, 0], [0.3, 0.2], [0, 1]]))[t], np.asarray(colore) * 0.78, False)


def nastro(can, punti, fianco, largo, alto, colore, materiale="tavole", smusso=0.005, tappi=True):
    """Legno piegato o segato in curva: sezione rettangolare smussata lungo `punti`, larga nel verso `fianco`."""
    p = np.asarray(punti, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    u = np.broadcast_to(np.asarray(fianco, float), p.shape).copy()
    u -= t * (u * t).sum(1, keepdims=True)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(t, u)
    w, h = (np.broadcast_to(np.asarray(q, float), len(p))[:, None, None] / 2 for q in (largo, alto))
    e = smusso
    sez = [(-1, -1, e, 0), (1, -1, -e, 0), (1, -1, 0, e), (1, 1, 0, -e), (1, 1, -e, 0), (-1, 1, e, 0), (-1, 1, 0, -e), (-1, -1, 0, e)]
    tubo(can, np.concatenate([p[:, None] + u[:, None] * (a * w + x) + v[:, None] * (b * h + y) for a, b, x, y in sez], 1), colore, materiale, tappi)


# ---------------------------------------------------------------- struttura

def pavimento(c):
    chiaro = lambda x, y: 0.94 - 0.14 * math.exp(-(y - R.Y0) / 0.7)
    verde = lambda x, y: 0.5 * math.exp(-(B - x) / 0.3) + 0.4 * math.exp(-(D - y) / 0.25)
    guide = [CX - 0.45, CX + 0.45]
    bordi = [R.X0 + 0.47, *(v for g in guide for v in (g - 0.085, g + 0.085)), R.X1 - 0.47]
    for a, b in zip(bordi[::2], bordi[1::2]):
        R.pavimento(c, a, b, R.Y0 - 0.01, D + 0.03, SUOLO, riga=(0.42, 0.72), pezzo=(0.5, 1.05), chiara=0.92, sporco=chiaro, muschio=verde, passo=0.14)
    a, b, z = A - 0.1, B + 0.1, SUOLO - 0.035
    piano_fitto(c, "pietra", a, b, R.Y0, D + 0.1, z, (0.20, 0.17, 0.14))
    for x in guide:  # travi unte: sporgono due dita, chi cammina non inciampa
        for y0, y1 in ((R.Y0 - 0.01, 12.8), (12.808, 17.15)):
            trave_vera(c, (x, y0, SUOLO - 0.045), (x, y1, SUOLO - 0.045), 0.158, 0.13, QUERCIA * 0.52, spacchi=1, ascia=0.002, tondo=0.016, passo=0.10, storta=0.001)
    # la grata dello scolo: l'acqua della cassa del vapore se ne va di qui
    gx, gy = 32.6, 16.05
    c.aggiungi("ferro", [(gx - 0.2, gy - 0.15, SUOLO + 0.002), (gx + 0.2, gy - 0.15, SUOLO + 0.002), (gx + 0.2, gy + 0.15, SUOLO + 0.002), (gx - 0.2, gy + 0.15, SUOLO + 0.002)],
               [[0, 1, 2, 3]], [[(0, 0), (.4, 0), (.4, .3), (0, .3)]], (0.03, 0.03, 0.03), False)
    for i in range(7):
        blocco(c, "ferro", (0.022, 0.30, 0.010), (gx - 0.192 + i * 0.060, gy - 0.15, SUOLO + 0.001), 0.003, 0.3, 0, 0, FERRO, senza=((2, 0),))
    for y in (gy - 0.165, gy + 0.145):
        blocco(c, "ferro", (0.42, 0.022, 0.011), (gx - 0.21, y, SUOLO + 0.001), 0.003, 0.3, 0, 0, FERRO, senza=((2, 0),))


def muri(c):
    alto = R.tetto_a(D + 0.12) - Z - 0.40
    modi = dict(sporge=0.030, storto=0.016, tondo=0.034, passo=0.17, giunta=0.014, sporco=0.22, muschio=lambda z: 0.22 * math.exp(-z / 0.35))
    fitto, grosso = dict(pezzo=(0.18, 0.50), corso=(0.13, 0.26), chiara=1.02), dict(pezzo=(0.30, 0.74), corso=(0.22, 0.36), chiara=0.98)
    R.muro_magro(c, B - A + 0.06, alto, lambda p: p + (A - 0.03, D, Z), **grosso, **modi)
    R.muro_magro(c, D - C + 0.06, alto, R.verso_est(A, C), **fitto, **modi)
    R.muro_magro(c, D - C + 0.06, alto, R.verso_ovest(B, D + 0.06), **fitto, **modi)
    # la facciata vista da dentro: pilastri, ghiere degli archi e il muro sopra
    filo_ = C + 0.03
    dentro = R.dietro(filo_)
    for i in range(R.LUCI + 1):
        x = i * (R.PILA + R.LARGA)
        R.muro_magro(c, R.PILA, R.IMPOSTA, lambda p, x=x: dentro(p + (x, 0, 0)), pezzo=(0.24, 0.62), corso=(0.20, 0.36), chiara=1.02, **modi)
    for x in R.CENTRI:
        arco(c, R.LARGA + 0.02, R.IMPOSTA, R.ALTA - R.IMPOSTA + 0.01, 0.09, lambda p, x=x: dentro(p + (R.X1 - x, 0, 0)), conci=17, alto=0.36, sporge=0.02, chiara=1.05)
    for x in R.CENTRI:  # la malta nel mezzo del muro: fra i conci di fuori e quelli di dentro non passa l'aria
        r, sotto = curva_arco(R.LARGA, R.ALTA - R.IMPOSTA)
        a = np.linspace(-1, 1, 49) * math.asin(R.LARGA / 2 / r)
        q = np.array([(x + math.sin(v) * k, y, Z + R.IMPOSTA - sotto + math.cos(v) * k) for y in (R.Y0 + 0.22, C - 0.16) for k in (r + 0.05, r + 0.62) for v in a])
        f = np.array([[i, i + 1, 49 + i + 1, 49 + i] for i in range(48)])
        f = np.concatenate([f, f[:, ::-1] + 98])
        c.aggiungi("pietra", q, f, q[f][:, :, [0, 2]], (0.36, 0.33, 0.29), False)
    R.muro_magro(c, R.X1 - R.X0, R.tetto_a(C) - Z - 0.42 - R.IMPOSTA, lambda p: dentro(p + (0, 0, R.IMPOSTA)), fondo=lambda x: R.curva(x, 0.36 * 1.03) + 1e-9, **fitto, **modi)


def tetto(c):
    """Tavolato, travetti e arcarecci: ricalcano quelli di fuori e li coprono di un dito."""
    vero, R.trave, parete, R.PARETE = R.trave, legno_vecchio, R.PARETE, R.Y1 - D  # il saettone di dietro parte dal muro nuovo
    for x in R.CAPRIATE:
        R.capriata(c, x, davanti=x == R.CAPRIATE[1])
    R.PARETE = parete
    for y in (C - 0.12, D + 0.12):
        z = R.tetto_a(y) - R.TRAVETTO[1] / R.SU[0] - 0.17
        legno_vecchio(c, (A - 0.05, y, z), (B + 0.05, y, z), 0.26, 0.31)
        for a, b in zip(*(lambda t: (t[:-1], t[1:]))(np.linspace(A - 0.05, B + 0.05, 6))):  # fra travetto e travetto: ferma il vento
            tavola(c, (b - a - 0.004, 0.026, 0.27), (a, y - 0.013, R.tetto_a(y) - 0.30), QUERCIA * 0.84, passo=0.4)
    for x in (A + 0.02, B - 0.02):  # timpani: ritti e tavole
        for y, giu in ((META, 0.42), *((q, 0.30) for s in R.ARCARECCI for q in (R.in_falda(0, s, 0.2)[1], R.in_falda(0, s, 0.2, True)[1]))):
            legno_vecchio(c, (x, y, R.GRONDA - 0.1), (x, y, R.tetto_a(y) - giu), 0.16, 0.16, su=(1, 0, 0))
        fuori = -0.055 if x < CX else 0.055
        y = C - 0.2
        while y < D + 0.2:
            w = c.a_caso(0.17, 0.27)
            z1 = R.tetto_a(y + w / 2) - 0.05
            z0 = R.GRONDA - 0.45
            tavola(c, (0.024, w - 0.006, z1 - z0), (x + fuori - 0.012, y, z0), QUERCIA * 0.86, passo=0.35, fibra=2)
            y += w
    for lato in (False, True):
        file = int(R.FALDA / 0.21)
        for i in (*range(file), *((-1, -2) if lato else ())):  # il muro di fondo sta oltre la gronda, sotto la rupe: il tavolato ci arriva sopra
            if i == -1:
                stato = c.caso.bit_generator.state
            s0, s1 = R.FALDA * i / file, R.FALDA * (i + 1) / file
            if not lato and R.in_falda(0, s1, 0)[1] < C - 0.35:
                continue
            x = A - 0.1 - c.a_caso(0, 1.0)
            while x < B + 0.1:
                x1 = x + c.a_caso(1.7, 3.0)
                a, b = max(x, A - 0.1), min(x1, B + 0.1)
                x = x1 + 0.004
                if b - a < 0.05:
                    continue
                n = max(2, int((b - a) / 0.3) + 1)
                u = np.linspace(a, b, n)
                q = np.array([R.in_falda(v, s, 0.030 + g, lato) for g, s in ((0.004, s0 + 0.002), (0.0, (s0 + s1) / 2), (0.004, s1 - 0.002)) for v in u])
                f = np.array([[r * n + j, r * n + j + 1, (r + 1) * n + j + 1, (r + 1) * n + j] for r in range(2) for j in range(n - 1)])
                uv = np.stack([np.repeat((0, 0.1, 0.2), n), np.tile(u, 3)], 1)[f] + c.caso.random(2)
                if not lato:
                    f, uv = f[:, ::-1], uv[:, ::-1]
                c.aggiungi("tavole", q, f, uv, MIELE * (0.94, 0.95, 0.95) * c.a_caso(0.74, 1.0), False)
        if lato:  # il resto della stanza esce uguale a prima
            c.caso.bit_generator.state = stato
        n = int((R.X1 - R.X0 + 2 * R.SPORTO) / 0.72)
        for i in range(n + 1):
            x = R.X0 - R.SPORTO + 0.08 + (R.X1 - R.X0 + 2 * R.SPORTO - 0.16) * i / n
            if A - 0.05 < x < B + 0.05:
                da = -0.30 if lato else max(0.05, (C - 0.3 - R.Y0 + R.SPORTO) / R.SU[0])
                trave_vera(c, R.in_falda(x, da, 0.066, lato), R.in_falda(x, R.FALDA - 0.02, 0.066, lato), 0.112, 0.112, QUERCIA * 0.98, spacchi=1, ascia=0.003, passo=0.11, storta=0.004, teste=False)
        for s in R.ARCARECCI:
            giu = R.TRAVETTO[1] + R.ARCARECCIO[1] / 2
            trave_vera(c, R.in_falda(A - 0.05, s, giu, lato), R.in_falda(B + 0.05, s, giu, lato), 0.182, 0.176, QUERCIA * 0.92, spacchi=3, ascia=0.005, storta=0.010, teste=False)
    z = R.COLMO - R.TRAVETTO[1] / R.SU[0] - 0.13
    trave_vera(c, (A - 0.05, META, z), (B + 0.05, META, z), 0.175, 0.25, QUERCIA * 0.92, spacchi=2, ascia=0.005, teste=False)
    R.trave = vero
    buio = (0.05, 0.042, 0.036)  # dietro le fessure di tetto e timpani non si deve vedere il cielo
    for lato, gronda in ((False, 0.02), (True, -0.40)):
        q = np.array([R.in_falda(v, s, 0.012, lato) for v, s in ((A - 0.3, gronda), (B + 0.3, gronda), (B + 0.3, R.FALDA), (A - 0.3, R.FALDA))])
        c.aggiungi("tavole", q, [[0, 1, 2, 3] if lato else [3, 2, 1, 0]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], buio, False)
    for x, f in ((A - 0.075, [0, 1, 2, 3, 4]), (B + 0.075, [4, 3, 2, 1, 0])):
        q = np.array([(x, y, z) for y, z in ((C - 0.2, R.GRONDA - 0.45), (D + 0.2, R.GRONDA - 0.45), (D + 0.2, R.tetto_a(D + 0.2) - 0.02), (META, R.COLMO - 0.02), (C - 0.2, R.tetto_a(C - 0.2) - 0.02))])
        c.aggiungi("tavole", q, [f], [[(0, 0), (1, 0), (1, 1), (0.5, 1), (0, 1)]], buio, False)


# ---------------------------------------------------------------- barca

def guscio(t, k, lato, dentro=0.0):
    """Un punto del fasciame: `t` da prua (mare) a poppa, `k` dalla chiglia (0) all'orlo (1), `dentro` metri verso l'interno."""
    t, k = np.broadcast_arrays(np.asarray(t, float), np.asarray(k, float))

    def p(t, k):
        e = np.abs(2 * t - 1)
        larga = 0.035 + (MEZZA - 0.035) * np.clip(1 - e ** 2.7, 0, 1) ** 0.80
        forma = 0.72 + 0.75 * e ** 2.2
        a = k * math.pi / 2
        su = 0.40 * e ** 2 * (0.25 + 0.75 * np.clip(k, 0, 1.2))
        return np.stack([CX + lato * larga * np.sin(np.clip(a, 1e-4, None)) ** forma, PRUA + LUNGA * t + 0.30 * np.sign(2 * t - 1) * e ** 4 * k, CHIGLIA + su + FONDO * (1 - np.cos(a))], -1)

    q = p(t, k)
    if np.any(dentro):
        h = 1e-3
        n = np.cross(p(np.clip(t + h, 0, 1), k) - p(np.clip(t - h, 0, 1), k), p(t, np.maximum(k, 0.02) + h) - p(t, np.maximum(k, 0.02) - h)) * lato
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
        q = q - n * np.asarray(dentro)[..., None]
    return q


def barca(c):
    """Fasciame a paro fino a metà fianco, poi si vedono le costole; l'orlo è già chiuso da prua a poppa."""
    t = np.linspace(0.0, 1.0, 45)
    corsi = np.linspace(0.05, 0.70, 7)
    for lato in (-1, 1):
        for a, b in [*zip(corsi[:-1], corsi[1:]), (0.905, 1.0)]:
            fuori = 0.010 if a > 0.8 else 0.0
            k = [a + 0.002, a + 0.006, (a + b) / 2, b - 0.006, b - 0.002]
            pelle = [guscio(t, q, lato, -fuori + (0.003 if i in (0, 4) else 0)) for i, q in enumerate(k)] + [guscio(t, q, lato, 0.024) for q in k[::-1]]
            tubo(c, np.stack(pelle, 1), FRESCO * c.a_caso(0.9, 1.06), rovescia=lato < 0)
        coste = np.linspace(0.07, 0.93, 14)
        for tt in coste:
            k = np.linspace(0.02, 1.07, 17)
            p = guscio(tt, k, lato, 0.024 + 0.028)
            nastro(c, p, (0, 1, 0), 0.050, 0.056, QUERCIA * (1.05, 1.06, 1.06))
            for q in (*((corsi[:-1] + corsi[1:]) / 2), 0.952):  # caviglie che fermano ogni corso alla costola
                a, b = guscio(tt, q, lato), guscio(tt, q, lato, -0.01)
                cavicchio(c, a + (b - a) * (1 if q > 0.8 else 0), b - a, 0.0075, 0.003, QUERCIA * 0.62)
        nastro(c, guscio(np.linspace(0.02, 0.98, 40), 0.93, lato, 0.024 + 0.056 + 0.014), (0, 0, 1), 0.075, 0.028, FRESCO * 0.96)  # il dormiente
        nastro(c, guscio(np.linspace(0.05, 0.95, 40), 0.60, lato, 0.024 + 0.056 + 0.011), (0, 0, 1), 0.055, 0.022, FRESCO * 0.94)
    # chiglia, controchiglia e dritti
    asse = guscio(np.linspace(0, 1, 30), 0.0, 1) * (0, 1, 1) + (CX, 0, 0)
    nastro(c, asse + (0, 0, -0.045), (1, 0, 0), 0.085, 0.135, QUERCIA * 0.98, smusso=0.008)
    nastro(c, asse[3:-3] + (0, 0, 0.075), (1, 0, 0), 0.10, 0.045, QUERCIA)
    for fine, verso in ((0.0, -1), (1.0, 1)):
        k = np.linspace(-0.10, 1.34, 16)
        q = guscio(fine, np.clip(k, 0, 1.05), 1) * (0, 1, 1) + (CX, 0, 0)
        su = np.clip(k - 1.05, 0, None)
        q = q + np.stack([0 * k, verso * (0.045 + 0.05 * su), np.minimum(k, 0) * 0.8 + su * 1.5], 1)
        nastro(c, q, (1, 0, 0), 0.10, 0.175 + 0.05 * np.clip(1 - k, 0, 1), QUERCIA * 1.02, smusso=0.010)
    for tt in (0.30, 0.66):  # i banchi, già provati al loro posto
        l, r = guscio(tt, 0.80, -1, 0.09), guscio(tt, 0.80, 1, 0.09)
        tavola(c, (r[0] - l[0], 0.21, 0.030), (l[0], l[1] - 0.105, l[2]), FRESCO * 0.98, passo=0.1, fibra=0)
    for tt in np.linspace(0.14, 0.86, 9):  # madieri: tengono insieme le due metà sul fondo
        k = np.linspace(-0.34, 0.34, 11)
        p = np.array([guscio(tt, abs(q), 1 if q >= 0 else -1, 0.062) for q in k]) + (0, 0.052, 0.02)
        nastro(c, p, (0, 1, 0), 0.050, 0.075, QUERCIA * 1.0)

    # taccate, cunei e puntelli
    for y in (11.75, 13.2, 14.65):
        trave_vera(c, (CX - 0.68, y, SUOLO + 0.115), (CX + 0.68, y, SUOLO + 0.115), 0.20, 0.20, QUERCIA * 0.92, spacchi=2, ascia=0.004, passo=0.07)
        base = float(np.interp(y, asse[:, 1], asse[:, 2])) - 0.112
        trave_vera(c, (CX - 0.25, y, (SUOLO + 0.217 + base) / 2), (CX + 0.25, y, (SUOLO + 0.217 + base) / 2), 0.17, base - SUOLO - 0.217, QUERCIA * 0.98, spacchi=1, ascia=0.003, passo=0.07)
        for lato in (-1, 1):
            tt = (y + 0.22 - PRUA) / LUNGA
            su = guscio(tt, 0.56, lato, -0.035)
            piede = np.array([CX + lato * 1.10, y + 0.22, SUOLO])
            trave_vera(c, piede, su + (0, 0, 0.06), 0.095, 0.075, QUERCIA * 1.04, su=(0, 1, 0), spacchi=1, ascia=0.003, passo=0.08)
            tavola(c, (0.26, 0.16, 0.030), (piede[0] - 0.13, piede[1] - 0.08, SUOLO), QUERCIA * 0.8, passo=0.1)
    riccioli(c, CX - 0.55, 13.3, 0.42, 1.15, 210)
    riccioli(c, CX + 0.72, 13.6, 0.25, 0.9, 90)


def in_fondo(fai):
    """Un pezzo pensato contro il muro di fondo, portato dove il muro sta ora."""
    def fatto(c):
        global D, FUOCO
        ora, D, FUOCO = (D, FUOCO), 17.5, FUOCO - ARRETRA
        prima = {k: len(v) for k, v in c.parti.items()}
        fai(c)
        D, FUOCO = ora
        for k, v in c.parti.items():
            for i in range(prima[k], len(v)):
                v[i] = (np.asarray(v[i][0]) + ARRETRA, *v[i][1:])
    return fatto


def riccioli(c, x, y, largo, lungo, quanti):
    """Trucioli di pialla: nastri sottili arricciati, più fitti dove si lavora."""
    for _ in range(quanti):
        px, py = x + float(c.caso.normal()) * largo, y + float(c.caso.normal()) * lungo
        if not (A + 1.2 < px < B - 0.2 and C < py < D - 0.8) or min(abs(px - CX - s * 0.45) for s in (-1, 1)) < 0.1:
            continue
        r, w, giro = c.a_caso(0.012, 0.030), c.a_caso(0.018, 0.038), c.a_caso(3.0, 8.5)
        t = np.linspace(0, giro, 11)
        rr = r * (1 - 0.45 * t / giro)
        passo = w * c.a_caso(0.0, 0.8)
        q = np.stack([np.r_[np.sin(t) * rr, np.sin(t) * rr + w * 0.2], np.r_[passo * t / giro, passo * t / giro + w], np.r_[r - np.cos(t) * rr, r - np.cos(t) * rr]], 1)
        n = len(t)
        f = [[k, k + 1, n + k + 1, n + k] for k in range(n - 1)]
        uv = [[(0, k * 0.02), (0, k * 0.02 + 0.02), (w, k * 0.02 + 0.02), (w, k * 0.02)] for k in range(n - 1)]
        tinta = MIELE * c.a_caso(1.0, 1.25)
        posa = R.messo(px, py, 0.001 + abs(float(c.caso.normal())) * 0.010, c.a_caso(0, 360))
        c.aggiungi("tavole", posa(q), f, uv, tinta)
        c.aggiungi("tavole", posa(q + (0, 0, 0.0006)), [g[::-1] for g in f], [u[::-1] for u in uv], tinta * 0.85)


# ---------------------------------------------------------------- mestiere

def rastrelliera(c):
    """Le assi a stagionare, una mensola per misura; i listelli fra una fila e l'altra fanno girare l'aria."""
    ritti = (11.45, 12.75, 14.05, 15.35)
    piani = (0.36, 0.86, 1.36, 1.86)
    for y in ritti:
        trave_vera(c, (A + 0.075, y, SUOLO), (A + 0.075, y, Z + 2.42), 0.13, 0.13, QUERCIA * 0.90, su=(1, 0, 0), spacchi=2, ascia=0.004)
        for h in piani:
            trave_vera(c, (A + 0.03, y, Z + h), (A + 0.90, y, Z + h + 0.028), 0.085, 0.095, QUERCIA * 0.94, spacchi=1, ascia=0.003, passo=0.07)
    for h, larghe, strati in zip(piani, ((0.23, 0.23, 0.22), (0.17, 0.19, 0.17, 0.15), (0.30, 0.34), (0.16, 0.15, 0.17, 0.16)), (4, 4, 3, 3)):
        for k in range(strati):
            x, z = A + 0.16, Z + h + 0.078 + 0.052 * k
            corta = c.a_caso(0.0, 0.25)
            for i, w in enumerate(larghe):
                y0, y1 = 11.12 + c.a_caso(0, 0.16) + corta, 15.70 - c.a_caso(0, 0.35)
                tinta = MIELE * c.a_caso(0.86, 1.10)
                tavola(c, (w - 0.012, y1 - y0, 0.030), (x + c.a_caso(-0.004, 0.004), y0, z), tinta, passo=0.45, fibra=1, tondo=0.004)
                x += w
            if k < strati - 1:
                for y in ritti:
                    blocco(c, "tavole", (sum(larghe) - 0.02, 0.028, 0.021), (A + 0.17, y - 0.014 + c.a_caso(-0.03, 0.03), z + 0.0305), 0.003, 0.4, 0, 0, QUERCIA * 0.9, fibra=0)


def focolare(c):
    """Il fuoco basso che tiene calda la caldaia: il vapore passa dal tubo di ferro alla cassa accanto."""
    x0, x1, y0, h = 29.5, 30.80, 16.18, 0.56
    bocca = (29.80, 30.48, 0.40)
    z = 0.0
    for alta in (0.15, 0.13, 0.13):  # le due spalle di pietra
        for a, b in ((x0, bocca[0]), (bocca[1], x1)):
            tagli = np.linspace(y0, D, 4) + np.r_[0, c.caso.uniform(-0.07, 0.07, 2), 0]
            for v0, v1 in zip(tagli[:-1], tagli[1:]):
                blocco(c, "pietra", (b - a - 0.008, v1 - v0 - 0.008, alta - 0.008), (a, v0, Z + z), 0.020, 0.09, 0.004, 0.008, tinta_pietra(c, 0.95), dentro=0.35)
        z += alta
    for u0, u1 in ((x0 - 0.03, 30.10), (30.10, x1 + 0.03)):  # il piano, che fa da architrave
        for v0, v1 in ((y0 - 0.04, 16.62), (16.62, D)):
            blocco(c, "pietra", (u1 - u0 - 0.008, v1 - v0 - 0.008, h - 0.41), (u0, v0, Z + 0.41), 0.022, 0.09, 0.004, 0.007, tinta_pietra(c, 0.98), dentro=0.35)
    q = np.array([(bocca[0], y0 + 0.03, Z + 0.03), (bocca[1], y0 + 0.03, Z + 0.03), (bocca[1], 17.0, Z + 0.03), (bocca[0], 17.0, Z + 0.03)])
    n = 9
    U, W = (v.ravel() for v in np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij"))
    p = q[0] + (q[1] - q[0]) * U[:, None] + (q[3] - q[0]) * W[:, None]
    p[:, 2] += 0.03 * np.exp(-((U - 0.5) / 0.3) ** 2 - ((W - 0.45) / 0.35) ** 2)
    griglia = np.array([[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(n - 1) for j in range(n - 1)])
    c.aggiungi("pietra", p, griglia, p[griglia][:, :, :2], (0.42, 0.39, 0.36))
    p = np.stack([bocca[0] + (bocca[1] - bocca[0]) * U, np.full(n * n, 17.0), Z + 0.03 + 0.40 * W], 1)  # il fondo nero della bocca
    c.aggiungi("pietra", p, griglia, p[griglia][:, :, [0, 2]], (0.12, 0.105, 0.095))
    for i, (a, l) in enumerate(((0.4, 0.24), (1.7, 0.20), (2.8, 0.25), (4.0, 0.22), (5.4, 0.24))):
        d = np.array([math.cos(a), math.sin(a) * 0.8, 0])
        ceppo(c, FUOCO + d * l + (0, 0, 0.012), FUOCO + d * 0.015 + (0, 0, 0.055 + 0.014 * (i % 3)), c.a_caso(0.026, 0.036), (0.16, 0.135, 0.12), (0.30, 0.24, 0.2), arso=True)
    # la caldaia col coperchio e il tubo che va alla cassa
    kx, ky, kz = 30.14, 16.84, Z + h
    for g in (0.5, 2.6, 4.7):
        blocco(c, "ferro", (0.035, 0.035, 0.05), (kx + 0.17 * math.cos(g) - 0.017, ky + 0.17 * math.sin(g) - 0.017, kz - 0.002), 0.005, 0.1, 0, 0, FERRO)
    tornito(c, [(0, 0.04), (0.10, 0.043), (0.18, 0.060), (0.235, 0.105), (0.262, 0.17), (0.262, 0.235), (0.240, 0.295), (0.205, 0.335), (0.198, 0.350), (0.212, 0.360), (0.212, 0.374),
                (0.190, 0.378), (0.150, 0.398), (0.09, 0.415), (0.035, 0.420), (0.030, 0.445), (0.036, 0.458), (0.0, 0.468)], lambda p: p + (kx, ky, kz), "ferro", FERRO, 56)
    t = np.linspace(0, math.pi, 21)
    filo(c, np.stack([kx + 0.235 * np.cos(t), ky + 0.05 * np.sin(t), kz + 0.33 + 0.27 * np.sin(t)], 1), 0.009, "ferro", FERRO, 7)
    gomito = [(kx + 0.20, ky, kz + 0.29), (kx + 0.34, ky, kz + 0.36), (kx + 0.46, ky + 0.03, kz + 0.49), (kx + 0.62, ky + 0.06, kz + 0.58), (31.02, 16.96, Z + 1.16)]
    filo_grosso(c, gomito, np.full(5, 0.036), "ferro", FERRO, 14)
    for q in (gomito[0], gomito[-1]):
        filo_grosso(c, [np.array(q) - (0.02, 0, 0), np.array(q) + (0.02, 0, 0)], np.full(2, 0.05), "ferro", FERRO, 14)
    # la cappa: lastre inclinate fino alla canna, che esce dal tetto
    zb, zc = Z + 2.02, Z + 3.72
    trave_vera(c, (A - 0.02, 16.06, zb - 0.02), (31.0, 16.06, zb - 0.02), 0.13, 0.16, QUERCIA * 0.88, spacchi=2, ascia=0.005)
    trave_vera(c, (30.94, 16.02, zb - 0.02), (30.94, D + 0.02, zb - 0.02), 0.12, 0.155, QUERCIA * 0.88, spacchi=1, ascia=0.005)
    n, m = 18, 22
    U, T = (v.ravel() for v in np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"))
    griglia = np.array([[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)])
    k = T + 0.04 * np.sin(T * math.pi)
    sx, sy, zz = 30.96 - 0.72 * k, 16.03 + 0.84 * k, zb + (zc - zb) * T
    corso = np.floor(T * 7)
    tinte = (0.90 + 0.10 * np.sin(corso * 2.7) - 0.16 * (np.abs(T * 7 - corso) < 0.06))[:, None]
    for p, dritto, colore in ((np.stack([A - 0.02 + (sx - A + 0.02) * U, sy, zz], 1), True, 1.0), (np.stack([sx, D + 0.02 + (sy - D - 0.02) * U, zz], 1), False, 1.0),
                              (np.stack([A + (sx - 0.09 - A) * U, sy + 0.09, zz], 1), False, 0.16), (np.stack([sx - 0.09, D + (sy + 0.09 - D) * U, zz], 1), True, 0.16)):
        p = p + (onda(p, 71, 0.5) * 0.012 + onda(p, 72, 0.18) * 0.005)[:, None] * ((0, 1, 0) if len(np.unique(p[:, 1].round(3))) < 60 else (1, 0, 0))
        g = griglia if dritto else griglia[:, ::-1]
        c.aggiungi("pietra", p, g, np.stack([U * 1.4, T * 1.9], 1)[g] + c.caso.random(2), np.array([0.96, 0.94, 0.91]) * colore * tinte)
    for a, b, v0, v1 in ((A - 0.02, 30.24, 16.87, D),):  # la canna, a corsi di pietra
        for i, z0 in enumerate(np.arange(zc, R.tetto_a(17.9) - 0.1, 0.27)):
            taglio = a + (b - a) * (0.42 if i % 2 else 0.60)
            for u0, u1 in ((a, taglio), (taglio, b)):
                blocco(c, "pietra", (u1 - u0 - 0.008, v1 - v0, 0.262), (u0, v0 + c.a_caso(0, 0.008), z0), 0.022, 0.11, 0.004, 0.008, tinta_pietra(c, 0.98), dentro=0.35)
    secchio(c, (31.22, 16.22, SUOLO), 0.21, 0.40)


def legna(c):
    """La scorta del fuoco, fra la rastrelliera e il focolare: due file di ceppi corti su due correnti."""
    for x in (A + 0.12, A + 0.36):
        trave_vera(c, (x, 16.25, SUOLO + 0.025), (x, 16.59, SUOLO + 0.025), 0.05, 0.05, QUERCIA * 0.7, spacchi=0, ascia=0.002)
    for h, y, r in ((0.112, 16.315, 0.060), (0.110, 16.435, 0.058), (0.108, 16.550, 0.055), (0.216, 16.375, 0.057), (0.214, 16.495, 0.060)):
        ceppo(c, (A + 0.47 + c.a_caso(-0.02, 0.03), y, SUOLO + h), (A + 0.05, y + c.a_caso(-0.008, 0.008), SUOLO + h), r, spaccato=c.caso.random() < 0.4)


def cassa_vapore(c):
    """La cassa dove le assi prendono il vapore: quattro tavole spesse, cerchiate, su cavalletti a gambe aperte."""
    x0, x1, y, z = 31.02, 33.95, 16.96, Z + 1.16
    for (dy, dz), (l, h) in {(0, -0.205): (0.47, 0.055), (0, 0.205): (0.47, 0.055), (-0.21, 0): (0.055, 0.36), (0.21, 0): (0.055, 0.36)}.items():
        trave_vera(c, (x0, y + dy, z + dz), (x1, y + dy, z + dz), l, h, QUERCIA * 0.95, spacchi=1, ascia=0.002, tondo=0.006, passo=0.09, storta=0.002)
    for x in (x0 + 0.035, x1 - 0.06):  # le testate: quella verso la barca è lo sportello
        tavola(c, (0.034, 0.36, 0.35), (x, y - 0.18, z - 0.175), QUERCIA * 0.80, passo=0.08, fibra=1)
    trave_vera(c, (x1 - 0.02, y - 0.10, z), (x1 - 0.02, y + 0.10, z), 0.05, 0.05, QUERCIA * 0.7, spacchi=0, ascia=0.002)
    for x in (x0 + 0.33, (x0 + x1) / 2, x1 - 0.33):  # cerchi di ferro
        for dy, dz, l, h in ((0, 0.238, 0.50, 0.009), (0, -0.238, 0.50, 0.009), (-0.241, 0, 0.009, 0.48), (0.241, 0, 0.009, 0.48)):
            blocco(c, "ferro", (0.055, l, h), (x - 0.0275, y + dy - l / 2, z + dz - h / 2), 0.002, 0.12, 0.0006, 0.0015, FERRO)
        for dz in (-0.12, 0.12):
            cavicchio(c, (x, y - 0.246, z + dz), (0, -1, 0), 0.012, 0.007, FERRO, "ferro")
    for x in (x0 + 0.45, (x0 + x1) / 2 + 0.05, x1 - 0.45):
        trave_vera(c, (x, y - 0.32, z - 0.30), (x, y + 0.32, z - 0.30), 0.11, 0.11, QUERCIA * 0.90, spacchi=1, ascia=0.003)
        for v in (-1, 1):
            trave_vera(c, (x, y + v * 0.20, z - 0.27), (x, y + v * 0.40, SUOLO), 0.095, 0.085, QUERCIA * 0.92, su=(1, 0, 0), spacchi=1, ascia=0.003)
        trave_vera(c, (x, y - 0.30, Z + 0.32), (x, y + 0.30, Z + 0.32), 0.05, 0.06, QUERCIA * 0.85, spacchi=0, ascia=0.002)


def argano(c):
    """Sull'asse delle guide: due uomini alle aspe tirano a secco una barca."""
    y, z = 16.98, Z + 0.86
    for s in (-1, 1):
        x = CX + s * 0.64
        trave_vera(c, (x, y, SUOLO), (x, y, Z + 1.22), 0.17, 0.20, QUERCIA * 0.94, su=(0, 1, 0), spacchi=2, ascia=0.004)
        trave_vera(c, (x, y - 0.62, SUOLO + 0.075), (x, D + 0.02, SUOLO + 0.075), 0.16, 0.15, QUERCIA * 0.86, spacchi=1, ascia=0.004)
        trave_vera(c, (x, y - 0.55, SUOLO + 0.13), (x, y - 0.07, Z + 0.80), 0.11, 0.10, QUERCIA * 0.92, spacchi=1, ascia=0.003)
        for dz in (0.30, 1.10):
            cavicchio(c, (x, y - 0.105, Z + dz), (0, -1, 0), 0.016, 0.014, QUERCIA * 0.6)
    trave_vera(c, (CX - 0.62, y + 0.02, Z + 1.13), (CX + 0.62, y + 0.02, Z + 1.13), 0.10, 0.12, QUERCIA * 0.9, spacchi=1, ascia=0.003)
    u = np.linspace(-0.98, 0.98, 27)
    r = np.where(np.abs(u) < 0.52, 0.125, 0.085)
    filo_grosso(c, np.stack([CX + u, 0 * u + y, 0 * u + z], 1), r, "legno", QUERCIA * 0.95, 20)
    giri = 13
    a = np.linspace(0, 2 * math.pi * giri, giri * 20)
    ritorta(c, np.stack([CX - 0.42 + 0.62 * a / a[-1], y + 0.147 * np.cos(a), z + 0.147 * np.sin(a)], 1), 0.022, CORDA * 1.02, passo=0.045, k=5)
    fine = np.array([CX + 0.20, y + 0.147, z])
    giu = np.array([fine + (0, 0.0, 0), (CX + 0.20, y - 0.02, z - 0.15), (CX + 0.16, y - 0.40, SUOLO + 0.10), (CX + 0.05, y - 0.72, SUOLO + 0.025), (CX - 0.10, y - 0.95, SUOLO + 0.025)])
    ritorta(c, giu[1:], 0.021, CORDA, passo=0.045)
    for s in (-1, 1):
        for i in range(2):
            g = 0.55 + i * math.pi / 2 + (0.3 if s > 0 else 0)
            d = np.array([0, math.cos(g), math.sin(g)])
            x = CX + s * (0.80 + 0.075 * i)
            t = np.linspace(-0.50, 0.50, 9)
            filo_grosso(c, np.array([x, y, z]) + d * t[:, None], 0.021 + 0.008 * np.abs(t) * 2, "tavole", QUERCIA * 1.08, 10)


def sesti(c):
    """Le sagome delle costole, appese alle catene: una per ogni barca fatta qui, stanno in alto perché servono di rado."""
    sotto = R.Z_CATENA - R.CATENA[1] / 2
    for x, y, r, giu in ((31.67, 12.55, 0.98, 0.30), (31.67, 15.15, 0.80, 0.26), (34.0, 12.75, 0.88, 0.28), (34.0, 15.25, 1.02, 0.34)):
        a = np.linspace(math.pi * 0.97, math.pi * 2.03, 25)
        q = np.stack([np.full(25, x), y + r * np.cos(a), sotto - giu + 0.80 * r * np.sin(a) * (1 - 0.06 * np.cos(2 * a))], 1)
        nastro(c, q, (1, 0, 0), 0.045, 0.125 + 0.035 * np.sin(np.linspace(0, math.pi, 25)), MIELE * (0.98, 0.96, 0.92))
        for i in range(2, 24, 3):  # i chiodi che uniscono i pezzi
            cavicchio(c, q[i] - (0.023, 0, 0), (-1, 0, 0), 0.010, 0.004, FERRO, "ferro")
            cavicchio(c, q[i] + (0.023, 0, 0), (1, 0, 0), 0.010, 0.004, FERRO, "ferro")
        for i in (1, 23):
            su = np.array([x, q[i, 1], R.Z_CATENA])
            giro = np.linspace(0, 2 * math.pi, 15)  # il cappio attorno alla catena, poi giù al sesto
            ritorta(c, su + np.stack([0.135 * np.cos(giro), 0.012 * np.sin(giro * 0.5) + 0 * giro, 0.165 * np.sin(giro)], 1), 0.010, CORDA)
            ritorta(c, [su + (0.0, 0.012, -0.165), (x, q[i, 1], (su[2] - 0.165 + q[i, 2]) / 2), q[i] + (0, 0, 0.055)], 0.010, CORDA)
            ritorta(c, q[i] + np.stack([0.034 * np.cos(giro), 0 * giro, 0.078 * np.sin(giro)], 1), 0.010, CORDA)


def banco_est(c):
    """Il lato degli attrezzi: banco, pannello e il mezzo modello da cui si prendono le misure."""
    vero, R.trave = R.trave, legno_vecchio
    fila = lambda p: np.stack([B - 0.02 + p[:, 1], 15.25 - p[:, 0], SUOLO + p[:, 2]], 1)  # x lungo il muro, y dentro il muro
    banco(c, lambda p: fila(p - (0, 0.62, 0)), 3.0, 0.6, 0.86)
    blocco(c, "legno", (0.10, 0.30, 0.10), lambda p: fila(p + (0.45, -0.52, 0.86)), 0.012, 0.2, 0.001, 0.002, QUERCIA * 1.1, fibra=1)
    blocco(c, "legno", (0.26, 0.075, 0.075), lambda p: fila(p + (1.10, -0.40, 0.86)), 0.012, 0.1, 0.001, 0.002, QUERCIA * 1.15, fibra=0)  # pialla
    blocco(c, "legno", (0.03, 0.028, 0.10), lambda p: fila(p + (1.14, -0.376, 0.92)), 0.008, 0.2, 0, 0, QUERCIA * 0.8, fibra=2)
    for i in range(3):
        a, b = fila(np.array([(1.9, -0.45 + 0.09 * i, 0.885), (2.75, -0.40 + 0.075 * i, 0.885)], float))
        trave_vera(c, a, b, 0.05, 0.045, MIELE * c.a_caso(0.95, 1.1), spacchi=0, ascia=0.001, passo=0.1)
    R.attrezzi(c, lambda p: fila(p + (0.55, 0, 1.18)), 1.9)
    # il mezzo modello, inchiodato alla sua tavola
    q0 = lambda p: fila(p + (0.70, 0, 2.12))
    tavola(c, (1.6, 0.03, 0.42), lambda p: q0(p + (0, -0.03, 0)), QUERCIA * 0.85, passo=0.2, fibra=0)
    t, k = (v.ravel() for v in np.meshgrid(np.linspace(0, 1, 26), np.linspace(0.02, 1.0, 9), indexing="ij"))
    g = guscio(t, k, 1)
    p = np.stack([0.12 + (g[:, 1] - PRUA + 0.3) * 0.27, -0.03 - (g[:, 0] - CX) * 0.27, 0.06 + (g[:, 2] - CHIGLIA) * 0.27], 1)
    f = np.array([[i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1] for i in range(25) for j in range(8)])
    c.aggiungi("tavole", q0(p), f, np.stack([k * 0.3, t * 1.2], 1)[f], MIELE * 0.98)
    c.aggiungi("tavole", q0(p), f[:, ::-1], np.stack([k * 0.3, t * 1.2], 1)[f][:, ::-1], MIELE * 0.8)
    sgabello(c, (38.02, 14.55, SUOLO), 0.50, 0.17, gira=0.4)
    # pece e stoppa, lontane dal fuoco del vapore
    tornito(c, [(0, 0.0), (0.16, 0.004), (0.215, 0.05), (0.235, 0.13), (0.215, 0.27), (0.200, 0.32), (0.218, 0.345), (0.205, 0.350), (0.188, 0.31), (0.205, 0.22), (0.0, 0.215)],
            lambda p: p + (37.98, 16.85, SUOLO), "ferro", FERRO, 36, tinte=[FERRO] * 9 + [(0.03, 0.027, 0.025)] * 2)
    botte(c, R.messo(38.10, 17.80), 0.31, 0.92)
    trave_vera(c, (B - 0.03, 16.45, Z + 1.75), (B - 0.03, 18.08, Z + 1.75), 0.05, 0.12, QUERCIA * 0.85, spacchi=1, ascia=0.003)
    parete = lambda p: np.stack([B - 0.055 + p[:, 1], 18.08 - p[:, 0], Z + p[:, 2]], 1)
    for u, r in ((0.30, 0.13), (0.78, 0.15), (1.28, 0.12)):
        R.piolo(c, parete, u, 1.75)
        R.matassa(c, lambda p, u=u: parete(p + (u, 0.0, 1.77)), r, 6)
    R.trave = vero


def remi(c):
    """I remi finiti, vicino all'uscita, pronti per chi li ritira."""
    for i in range(4):
        x = A + 0.14 + 0.155 * i
        lungo = 2.75 + 0.06 * (i % 3)
        piede, cima = np.array([x, C + 0.42, SUOLO]), np.array([x - 0.02 + 0.03 * i, C + 0.075, SUOLO + lungo])
        base, _ = assi_di(piede, cima, (0, -1, 0))
        gira = np.stack([base[1], -base[2], base[0]]) if np.linalg.det(np.stack([base[1], -base[2], base[0]])) > 0 else np.stack([-base[1], -base[2], base[0]])
        posa = lambda p, gira=gira, piede=piede: p @ gira + piede
        s = np.linspace(0, lungo - 0.78, 14)
        r = np.interp(s, [0, 0.09, 0.13, 0.5, lungo - 0.78], [0.023, 0.024, 0.017, 0.026, 0.019])
        filo_grosso(c, posa(np.stack([0 * s, 0 * s, s], 1)), r, "tavole", MIELE * c.a_caso(0.9, 1.0), 10)
        t = np.linspace(0, 1, 9)
        w = 0.040 + 0.105 * liscia(0, 0.35, t) * (1 - 0.25 * liscia(0.85, 1, t))
        nastro(c, posa(np.stack([0 * t, 0 * t, lungo - 0.80 + 0.80 * t], 1)), posa(np.array([(1.0, 0, 0)]))[0] - piede, w, np.interp(t, [0, 0.3, 1], [0.034, 0.024, 0.014]), MIELE * 0.95, smusso=0.006)


def sporca(o):
    """Fuliggine sopra il fuoco, umido verso il mare e ai piedi dei muri, guide unte; nell'alfa il bagnato."""
    m = o.data
    n = len(m.vertices)
    p, c, tinta = np.empty(n * 3), np.empty(n * 4), m.color_attributes["Color"]
    m.vertices.foreach_get("co", p)
    tinta.data.foreach_get("color", c)
    p, c = p.reshape(-1, 3), c.reshape(-1, 4)
    macchia = onda(p, 91, 0.6) * 0.5 + onda(p, 92, 0.2) * 0.3
    mat = np.zeros(n, int)
    for f in m.polygons:
        mat[list(f.vertices)] = f.material_index
    nomi = np.array([q.name.split(".")[0] for q in m.materials])[mat]
    d = p - FUOCO
    y = p[:, 1] - ARRETRA[1]
    bocca = (p[:, 0] > 29.6) & (p[:, 0] < 30.6) & (y > 16.10) & (y < 17.05) & (p[:, 2] < Z + 0.47)
    nero = np.where(bocca & (nomi == "pietra") & (p[:, 2] > Z + 0.09), np.clip(0.35 + 0.6 * np.exp(-(d[:, 0] / 0.3) ** 2) + 0.3 * macchia, 0, 0.95), 0)
    sale = (nomi == "pietra") & (p[:, 0] < 31.1) & (y > 16.5) & (p[:, 2] > Z + 0.57) & (p[:, 2] < Z + 3.2)
    nero = np.maximum(nero, np.where(sale, np.exp(-((p[:, 0] - 30.14) / 0.45) ** 2) * np.clip(0.62 + 0.3 * macchia, 0, 0.9), 0))
    orlo = (p[:, 0] < 31.1) & (y > 15.9) & (y < 16.4) & (p[:, 2] > Z + 1.85) & (p[:, 2] < Z + 2.5)
    nero = np.maximum(nero, np.where(orlo, np.exp(-((p[:, 0] - 30.14) / 0.4) ** 2) * 0.35 * liscia(0, 1, 1 - (p[:, 2] - Z - 1.9) / 0.6), 0))[:, None]
    c[:, :3] = c[:, :3] * (1 - nero) + np.array([0.013, 0.010, 0.0085]) * nero
    arde = np.where(np.isin(nomi, ("corteccia", "tavole", "testa")) & bocca, np.clip(1.25 - np.hypot(d[:, 0], d[:, 1]) / 0.26 + macchia * 0.35, 0, 1), 0)[:, None]
    c[:, :3] = c[:, :3] * (1 - 0.985 * arde) + np.array([0.006, 0.005, 0.0045]) * arde
    lastre = (nomi == "pietra") & (p[:, 2] < Z + 0.03)
    umido = np.where(lastre, np.clip(1.25 * np.exp(-((p[:, 1] - R.Y0) / 1.15) ** 2) + macchia * 0.6 - 0.18, 0, 1), 0)
    pozza = np.exp(-(((p[:, 0] - 32.5) / 0.8) ** 2 + ((p[:, 1] - 16.45) / 0.6) ** 2))  # dove gocciola la cassa del vapore
    umido = np.maximum(umido, np.where(lastre, np.clip(pozza * 0.9 + macchia * 0.4 - 0.2, 0, 1), 0))
    umido = np.maximum(umido, np.where((nomi == "pietra") & ~lastre & (p[:, 2] < Z + 0.5), 0.35 * (1 - (p[:, 2] - Z) / 0.5), 0))
    unto = (nomi == "legno") & (p[:, 2] < SUOLO + 0.03) & (np.abs(np.abs(p[:, 0] - CX) - 0.45) < 0.09)
    umido = np.maximum(umido, np.where(unto, 0.55, 0))
    c[:, :3] *= (1 - 0.40 * umido)[:, None]
    c[:, 3] = 1 - umido
    tinta.data.foreach_set("color", np.clip(c, 0, 1).ravel())


PARTI = {"Struttura": (pavimento, muri), "Tetto": (tetto,), "Barca": (barca,), "Mestiere": (rastrelliera, in_fondo(focolare), legna, in_fondo(cassa_vapore), in_fondo(argano), sesti, banco_est, remi)}


def fuori():
    """Quello che sta fuori non si esporta, ma ferma il sole e rimanda la luce: muri, tetto, banchina, mare."""
    c = Cantiere(1)
    R.ombra(c)
    q = np.array([(A - 0.3, D + 0.12, Z - 0.3), (B + 0.3, D + 0.12, Z - 0.3), (B + 0.3, D + 0.12, R.GRONDA + 0.3), (A - 0.3, D + 0.12, R.GRONDA + 0.3)])
    c.aggiungi("ombra", q, [[0, 1, 2, 3]], np.zeros((1, 4, 2)), (1, 1, 1), False)
    for x in (A - 0.12, B + 0.12):
        q = np.array([(x, 17.4, Z - 0.3), (x, D + 0.3, Z - 0.3), (x, D + 0.3, R.GRONDA + 0.3), (x, 17.4, R.GRONDA + 0.3)])
        c.aggiungi("ombra", q, [[0, 1, 2, 3]], np.zeros((1, 4, 2)), (1, 1, 1), False)
    z = Z - 0.03
    for p, colore in (([(14, 4, z), (54, 4, z), (54, R.Y0 + 0.1, z), (14, R.Y0 + 0.1, z)], (0.95, 0.92, 0.88)), ([(-20, -60, 0), (90, -60, 0), (90, 4, 0), (-20, 4, 0)], (0.10, 0.22, 0.24))):
        c.aggiungi("pietra", p, [[0, 1, 2, 3]], np.array([p])[:, :, :2], colore, False)
    return c.finisci("Fuori")


def costruisci(solo=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fatti = []
    for i, (nome, pezzi) in enumerate(PARTI.items()):
        if solo and nome not in solo:
            continue
        c = Cantiere(700 + i)
        for f in pezzi:
            f(c)
        raddrizza(c)
        o = c.finisci("Rimessa" + nome)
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
