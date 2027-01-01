"""Cio' che sta in piedi sul ponte della nave nera: albero con la coffa, pennone e vela, corde, argano, boccaporto, cavigliere, ringhiere.

Lo usano relitto_nave.py e relitto_prua.py; N e' relitto_nave. Posti e ingombri sono quelli di relitto.py, le foto quelle elencate in
design/levels/narrows/relitto-secca.md. CimaCaduta e CimaAlzata sono i due aspetti del cancello: campo `modello` in relitto.costruisci.
Coordinate come in relitto_nave.py: u, w, z in unita' della nave (1,25 m); raggi e spessori in metri.
"""
import math

import numpy as np

import orti
import relitto as R
import relitto_poppa as V
from corderia import griglia, trave as trave_fine
from pezzi_interni import assi_di, cade
from pezzi_veri import onda

N = None
M = V.M
LEGNO, SOLE, FERRO, CORDA = "albero_nave", "legno_nave", "ferro_nave", "canapa_grossa"
CALDO, NERO = np.array([1.0, 0.93, 0.84]), V.NERO
CANAPA = np.array([0.80, 0.72, 0.60])
VERO = R.vero
BIANCO = np.ones(3)
ALBERO = (np.array([0.6, 0.0, 0.2]), np.array([3.2, 2.4, 15.5]))
PENNONE = (np.array([1.6, -4.2, 11.6]), np.array([4.0, 6.0, 13.4]))
BOZZELLO = np.array([2.15, 1.43, 9.4])
SU = np.array([0, 0, 1.0])


def nave(f, q):
    return np.array(f(*q))


def asta(capi, t):
    return np.array(R.p(*(capi[0] + (capi[1] - capi[0]) * t)))


def lontano(vicino, da_lontano):
    return da_lontano if orti.LONTANO else vicino


# ---------------------------------------------------------------- forme

def fusto(c, punti, raggi, materia=LEGNO, colore=CALDO, k=26, passo=0.20, crepe=5, capi=(True, True), rotto=False):
    """Un tronco lavorato a mano: quasi tondo, con gli spacchi lunghi del legno asciugato. `rotto`: l'ultimo capo finisce a schegge."""
    punti, raggi = np.asarray(punti, float), np.asarray(raggi, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(punti, axis=0), axis=1))]
    k, n = lontano(k, 7), max(2, int(s[-1] / lontano(passo, 2.5)) + 1)
    t = np.linspace(0, s[-1], n)
    q = np.stack([np.interp(t, s, punti[:, i]) for i in range(3)], 1)
    r = np.interp(t, s, raggi)
    base, _ = assi_di(punti[0], punti[-1])
    a = np.arange(k) * math.tau / k
    seme = int(c.caso.integers(1 << 30))
    T, A = np.meshgrid(t, a, indexing="ij")
    giro = np.stack([T, np.cos(A) * 0.3, np.sin(A) * 0.3], -1).reshape(-1, 3)
    forma = (1 + 0.035 * onda(giro, seme, 1.6) + 0.018 * onda(giro * (0.3, 1, 1), seme + 1, 0.22)).reshape(n, k)
    buio = np.ones((n, k))
    if not orti.LONTANO:
        for _ in range(crepe):
            j0, da, lunga = c.caso.integers(k), c.a_caso(0, s[-1] * 0.8), c.a_caso(0.8, 3.0)
            dove = np.round(j0 + np.cumsum(c.caso.normal(0, 0.12, n))).astype(int) % k
            quanto = np.clip(1 - np.abs((t - da - lunga / 2) / (lunga / 2)), 0, 1) ** 0.5
            forma[np.arange(n), dove] -= 0.13 * quanto
            buio[np.arange(n), dove] *= 1 - 0.72 * quanto
    spinta = np.zeros((n, k))
    if rotto:
        spinta[-1] = np.abs(onda(np.stack([np.cos(a), np.sin(a), a * 0], 1), seme + 5, 0.55)) * 0.75
        forma[-1] *= 0.72
    p = q[:, None] + (r[:, None] * forma)[..., None] * (np.cos(a)[:, None] * base[1] + np.sin(a)[:, None] * base[2]) + spinta[..., None] * base[0]
    volte = max(1, round(math.tau * r.mean()))
    uv = np.stack(np.meshgrid(np.arange(k + 1) / k * volte, t * 0.6), -1).transpose(1, 0, 2)
    tono = np.asarray(colore) * c.a_caso(0.80, 0.95)
    col = tono * (buio * (1 + 0.14 * onda(giro, seme + 2, 2.2)).reshape(n, k))[..., None]
    griglia(c, materia, p.transpose(1, 0, 2), uv + c.caso.random(2), col.transpose(1, 0, 2), True)
    for e, verso, vale in ((p[0], -1, capi[0]), (p[-1], 1, capi[1])):
        if vale:
            g = np.array([[0, j, j + 1] for j in range(1, k - 1)])[:, ::verso]
            piatto = np.stack([np.cos(a), np.sin(a)], 1) * r[0]
            c.aggiungi(materia, e, g, piatto[g], tono * 0.7, False)


def gomena(c, punti, r, colore=BIANCO, k=7, passo=0.12, capi=True):
    """Una corda grossa: i trefoli sono nell'immagine, che corre lungo la corda."""
    p = np.asarray(punti, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    k = lontano(k, 3)
    if orti.LONTANO and len(p) > 14:
        p, s = p[::3], s[::3]
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    # il giro si porta avanti da un punto all'altro: la corda non si attorciglia nelle curve
    u = np.cross(t[0], (0.31, 0.2, 0.93))
    us = []
    for x in t:
        u = u - (u @ x) * x
        u /= np.linalg.norm(u)
        us.append(u)
    u = np.array(us)
    v = np.cross(t, u)
    a = np.arange(k) * math.tau / k
    q = p[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None])
    volte = max(1, round(math.tau * r / 0.16))
    uv = np.stack(np.meshgrid(s, np.arange(k + 1) / k * volte * 0.16), -1)
    tono = np.asarray(colore) * c.a_caso(0.82, 1.0)
    griglia(c, CORDA, q.transpose(1, 0, 2), uv + c.caso.random(2), tono * np.ones((k, len(p), 1)), True)
    if capi:
        for e, verso in ((q[0], -1), (q[-1], 1)):
            g = np.array([[0, j, j + 1] for j in range(1, k - 1)])[:, ::verso]
            c.aggiungi(CORDA, e, g, e[g][..., :2], tono * 0.6, False)


def pende(a, b, cala, n=18):
    """Una corda fra due punti che cala di `cala` metri a meta'."""
    t = np.linspace(0, 1, lontano(n, 6))[:, None]
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t - np.array([0, 0, 1.0]) * 4 * cala * t * (1 - t)


def avvolta(c, dove, asse, raggio, grossa, quanti, stretta=2.0, colore=BIANCO, passi=11):
    """Giri stretti di corda attorno a un legno tondo."""
    base, _ = assi_di((0, 0, 0), asse)
    if orti.LONTANO:
        largo = quanti * grossa
        N.TORNITO(c, [(raggio + grossa, -largo), (raggio + grossa * 1.5, 0), (raggio + grossa, largo)], lambda p: p @ base[[1, 2, 0]] + np.asarray(dove), CORDA, np.asarray(colore) * 0.85, 7)
        return
    a = np.linspace(0, math.tau * quanti, passi * quanti + 1)
    r = raggio + grossa * (0.9 + 0.25 * np.sin(a * 0.37 + c.a_caso(0, 6)))
    gomena(c, np.stack([(a / a[-1] - 0.5) * quanti * grossa * stretta, np.cos(a) * r, np.sin(a) * r], 1) @ base + np.asarray(dove), grossa, colore, 5)


def fascia(c, dove, asse, raggio, alta=0.11, chiodi=8):
    """Una fascia di ferro ribattuta attorno a un tronco."""
    base, _ = assi_di((0, 0, 0), asse)
    gira = base[[1, 2, 0]]
    d = 0.016
    N.TORNITO(c, [(raggio - 0.02, -alta / 2), (raggio + d, -alta / 2), (raggio + d, alta / 2), (raggio - 0.02, alta / 2)], lambda p: p @ gira + np.asarray(dove), FERRO, N.RUGGINE, lontano(26, 7))
    a = np.arange(chiodi) * math.tau / chiodi
    n = np.cos(a)[:, None] * base[1] + np.sin(a)[:, None] * base[2]
    N.teste(c, np.asarray(dove) + n * (raggio + d), n, 0.022)


def staffa(c, punti, larga, traverso, spessa=0.008, colore=None):
    """Una bandella di ferro piegata che segue i punti; `traverso`: da che parte e' larga."""
    p, w = np.asarray(punti, float), np.asarray(traverso, float)
    w = w / np.linalg.norm(w) * larga / 2
    t = np.gradient(p, axis=0)
    n = np.cross(t, w)
    n = n / np.linalg.norm(n, axis=1, keepdims=True) * spessa
    q = np.stack([p - w, p - w + n, p + w + n, p + w], 0)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    uv = np.stack(np.meshgrid(s, [0, spessa, larga, larga + spessa, 2 * larga]), -1)
    griglia(c, FERRO, q, uv + c.caso.random(2), (N.RUGGINE if colore is None else colore) * c.a_caso(0.75, 1.0) * np.ones((4, len(p), 1)), True)


def bozzello(c, dove, su, verso, lungo=0.34):
    """Guance di quercia, puleggia di bronzo verde, stroppo di corda."""
    base, _ = assi_di((0, 0, 0), su, verso)  # x lungo la corda, z il perno
    dove = np.asarray(dove, float)

    def posa(p):
        return p @ base + dove
    for lato in (-1, 1):
        prof = [(0.0, -0.022), (0.5, -0.022), (0.58, 0.0), (0.5, 0.022), (0.0, 0.022)]
        N.TORNITO(c, prof, lambda p, lato=lato: posa(np.stack([p[:, 0] * lungo, p[:, 1] * lungo * 0.62, p[:, 2] + lato * 0.050], 1)), SOLE, N.CALDO * 0.75, lontano(16, 6))
    N.TORNITO(c, [(0.0, -0.024), (0.115, -0.024), (0.090, 0.0), (0.115, 0.024), (0.0, 0.024)], lambda p: posa(p), "bronzo_verde", BIANCO, lontano(18, 6))
    if not orti.LONTANO:
        N.teste(c, [posa(np.array([[0, 0, s * 0.072]]))[0] for s in (-1, 1)], [base[2] * s for s in (-1, 1)], 0.03)
        a = np.linspace(0, math.tau, 25)
        gomena(c, posa(np.stack([np.cos(a) * lungo * 0.63, np.sin(a) * lungo * 0.40, a * 0], 1)), 0.016, k=5)


# ---------------------------------------------------------------- pezzi del ponte

def bitta(c, qui, g, alta, colore=NERO * 1.15, m=None):
    """Un ritto con la gola e la testa squadrata, dove si danno volta le cime. qui(x, y, h) in metri dal ponte."""
    m = m or M("nero")
    verso = qui(1, 0, 0) - qui(0, 0, 0)
    N.trave(c, qui(0, 0, -0.03), qui(0, 0, alta - 0.30), g, g, colore, verso, m, passo=0.4)
    N.trave(c, qui(0, 0, alta - 0.31), qui(0, 0, alta - 0.19), g * 0.70, g * 0.70, colore * 0.8, verso, m, passo=3)
    N.trave(c, qui(0, 0, alta - 0.20), qui(0, 0, alta - 0.05), g * 1.04, g * 1.04, N.GRIGIO, verso, M("sole"), passo=3)
    N.trave(c, qui(0, 0, alta - 0.06), qui(0, 0, alta), g * 0.78, g * 0.78, N.GRIGIO, verso, M("sole"), passo=3)


def ringhiera(c, f, a, b, alta, manca=0.10):
    """Corrimano su colonnine tornite, con un ritto grosso ogni metro e mezzo. f(u, altezza, di lato) in unita' della nave."""
    N.striscia(c, M("sole"), N.passi(a, b, 0.5), lambda u, v, d: f(u, alta - d, (v - 0.5) * 0.20), 0.085, N.GRIGIO, smusso=0.14, orlo=1.05)
    ritti = np.linspace(a + 0.1, b - 0.1, max(2, round((b - a) / 1.25) + 1))
    for u in ritti:
        N.trave(c, f(u, -0.04, 0), f(u, alta - 0.06, 0), 0.14, 0.14, N.GRIGIO, f(u + 0.1, 0, 0) - f(u, 0, 0), M("sole"), passo=3)
    if orti.LONTANO:
        for h in (0.33, 0.66):
            N.striscia(c, M("sole"), N.passi(a, b, 0.5), lambda u, v, d, h=h: f(u, alta * h + (v - 0.5) * 0.06, 0.02 - d), 0.05, N.GRIGIO)
        return
    for u0, u1 in zip(ritti, ritti[1:]):
        quante = round((u1 - u0) / 0.30)
        for i in range(1, quante):
            if c.caso.random() < manca:
                continue
            u = u0 + (u1 - u0) * i / quante
            t = np.array([0.0, 0.10, 0.14, 0.34, 0.62, 0.84, 0.90, 1.0])
            p, q = f(u, 0.0, 0), f(u, alta - 0.08, 0)
            V.tubo(c, p + (q - p) * t[:, None], [0.046, 0.046, 0.026, 0.050, 0.026, 0.024, 0.044, 0.044], M("sole"), N.GRIGIO * c.a_caso(0.8, 1.05), 6)


def matassa(c, sopra, lungo, fuori, di_lato, giri=3):
    """Una cima colta e appesa alla sua caviglia."""
    if orti.LONTANO:
        V.tubo(c, [sopra, sopra - SU * lungo], 0.06, M("fune"), CANAPA * 0.8, 4)
        return
    for i in range(giri):
        a = np.linspace(0, math.tau, 15)
        l, g = lungo * c.a_caso(0.82, 1.05), c.a_caso(0.07, 0.10)
        p = sopra + di_lato * (np.sin(a) * g * (1 + 0.5 * (1 - np.cos(a)) / 2) + (i - 1) * 0.03)[:, None] - SU * (l * (1 - np.cos(a)) / 2)[:, None] + fuori * (0.03 + i * 0.022)
        V.tubo(c, p, 0.014, M("fune"), CANAPA * c.a_caso(0.75, 1.0), 4)
    V.tubo(c, [sopra - SU * lungo * 0.22 - di_lato * 0.10 + fuori * 0.05, sopra - SU * lungo * 0.22 + di_lato * 0.10 + fuori * 0.05], 0.022, M("fune"), CANAPA * 0.8, 5)


def caviglie(c, a, b, quante, fuori, cime):
    """La tavola forata con le caviglie infilate, e le cime date volta. a, b: capi della tavola in metri."""
    d = (b - a) / np.linalg.norm(b - a)
    N.trave(c, a, b, 0.17, 0.085, N.GRIGIO, SU, M("sole"), passo=0.8)
    for i in range(quante):
        p = a + (b - a) * (i + 0.5) / quante
        if not orti.LONTANO:
            V.tubo(c, [p + SU * h for h in (0.21, 0.19, 0.10, 0.045, 0.04, -0.19)], [0.014, 0.027, 0.020, 0.030, 0.017, 0.012], M("sole"), CALDO * 0.9, 6)
        if i in cime:
            matassa(c, p + SU * 0.07 + fuori * 0.05, c.a_caso(0.42, 0.66), fuori, d)


def ponte_arredo(c):
    """Boccaporto con la mastra alta e la grata, cavigliere lungo le murate e dietro l'albero, duglie."""
    u0, u1, w0, w1 = R.CARICO
    h = VERO(0.30)
    def sul(u, w, z=0.0):
        return N.P(R.p, u, w, R.ponte(u, w) + z)
    for a, b in (((u0, w0), (u1, w0)), ((u0, w1), (u1, w1)), ((u0, w0), (u0, w1)), ((u1, w0), (u1, w1))):
        lungo = np.subtract(b, a) / np.linalg.norm(np.subtract(b, a)) * 0.07
        N.trave(c, sul(*(np.array(a) - lungo), h / 2 - 0.12), sul(*(np.array(b) + lungo), h / 2 - 0.12), 0.17, 0.36 + 0.24, N.GRIGIO, materiale=M("sole"), fine=True)
    # la grata: traverse e correnti a mezzo legno; un riquadro ha ceduto
    zz = h - 0.07
    nu, nw = (6, 5) if orti.LONTANO else (15, 13)
    for i in range(1, nu):
        u = u0 + (u1 - u0) * i / nu
        fine = w1 if not 9 <= i <= 12 else w1 - (w1 - w0) * 0.36 * c.a_caso(0.85, 1.1)
        N.trave(c, sul(u, w0, zz), sul(u, fine, zz), 0.06, 0.055, N.GRIGIO, materiale=M("sole"), passo=3)
    for i in range(1, nw):
        w = w0 + (w1 - w0) * i / nw
        rotto = w > w1 - (w1 - w0) * 0.36
        for a, b in ((u0, u0 + (u1 - u0) * 8.6 / 15), (u0 + (u1 - u0) * 12.6 / 15, u1)) if rotto else ((u0, u1),):
            N.trave(c, sul(a, w, zz + 0.018), sul(b, w, zz + 0.018), 0.05, 0.045, N.GRIGIO * 0.95, materiale=M("sole"), passo=3)
    for a, b in ((u0, w0), (u0, w1), (u1, w0), (u1, w1)):  # cantonali di ferro
        s = 1 if a == u0 else -1
        t = 1 if b == w0 else -1
        for x0, x1, y0, y1 in ((a - s * 0.075, a + s * 0.32, b - t * 0.073, b - t * 0.073), (a - s * 0.073, a - s * 0.073, b - t * 0.075, b + t * 0.32)):
            N.trave(c, sul(x0, y0, h * 0.55), sul(x1, y1, h * 0.55), 0.014, 0.075, N.RUGGINE, materiale=FERRO, passo=3)
    # cavigliera dell'albero
    u, a, b = R.CAVIGLIERA
    lungo = np.subtract(R.p(0, 1), R.p(0, 0)) / R.SCALA
    poppa = np.subtract(R.p(-1, 0), R.p(0, 0)) / R.SCALA
    for w in (a, b):
        bitta(c, lambda x, y, k, w=w: sul(u, w) - poppa * x + lungo * y + SU * k, 0.24, 1.15)
    caviglie(c, sul(u - 0.13, a + 0.02) + SU * 0.72, sul(u - 0.13, b - 0.02) + SU * 0.72, 7, poppa, (0, 1, 3, 5))
    # lungo le murate, dove scendono le manovre
    for lato in (-1, 1):
        def muro(u, k, dentro):
            z = R.ponte(u, lato * 3.5) + VERO(k)
            return N.P(R.p, u, lato * (float(N.largo(u, z)) - 0.1 - dentro), z)
        fuori = -lungo * lato
        for x, y, n, cime in ((-1.25, 0.95, 9, (0, 2, 3, 5, 8)),) if lato < 0 else ((-1.25, 0.95, 9, (1, 4, 6)), (2.9, 4.3, 5, (1, 2, 4))):
            caviglie(c, muro(x, 0.72, 0.13), muro(y, 0.72, 0.13), n, fuori, cime)
    for f, quota, u, w in ((R.p, R.ponte, 5.4, 2.55), (R.q, lambda u, w: R.ponte_di_prua(u), 2.9, -1.75)):  # duglie sul ponte
        x = N.P(f, u, w, quota(u, w))
        s = np.linspace(0, math.tau * (2 if orti.LONTANO else 6.5), 12 if orti.LONTANO else 100)
        r = 0.20 + 0.17 * np.abs(((s / math.tau * 0.5) % 1.0) * 2 - 1) + 0.01 * np.sin(s * 3.1)
        gomena(c, x + np.stack([np.cos(s) * r, np.sin(s) * r, 0.03 + s / s[-1] * 0.13 + 0.008 * np.sin(s * 2.3)], 1), 0.024, CANAPA, k=5)


# ---------------------------------------------------------------- albero e pennone

def raggio_albero(t):
    return 0.31 + (0.21 - 0.31) * t


def t_albero(z):
    return (z - 0.2) / 15.3


def albero(c):
    d = asta(ALBERO, 1) - asta(ALBERO, 0)
    fusto(c, [asta(ALBERO, t) for t in (0, 1)], (0.31, 0.21), k=26, passo=0.34, crepe=10, capi=(False, True), rotto=True)
    for z in (1.6, 3.2, 5.0, 6.9, 8.6, 12.6, 14.6) if not orti.LONTANO else (5.0, 8.6):
        t = t_albero(z)
        fascia(c, asta(ALBERO, t), d, raggio_albero(t) * 1.03, 0.14)
    if orti.LONTANO:
        return
    # la mastra sul ponte: biette battute tutt'intorno
    for z in np.linspace(4.0, 4.4, 41):
        q = ALBERO[0] + (ALBERO[1] - ALBERO[0]) * t_albero(z)
        if z > R.ponte(q[0], q[1]):
            break
    centro, r = asta(ALBERO, t_albero(z)), raggio_albero(t_albero(z))
    for i in range(16):
        a = (i + c.a_caso(-0.1, 0.1)) * math.tau / 16
        n = np.array([math.cos(a), math.sin(a), 0])
        q = centro + n * (r + 0.05) * (1.02, 1.05, 1)
        N.trave(c, q - (0, 0, 0.06), q + n * 0.03 + (0, 0, c.a_caso(0.03, 0.07)), 0.14, 0.085, CALDO * c.a_caso(0.7, 1.0), n, SOLE, passo=3)
    # giri di corda che stringono il fusto, lo stroppo del bozzello e l'incappellaggio delle sartie sotto la coffa
    for z, quanti, g in ((5.9, 5, 0.020), (7.75, 5, 0.020), (9.55, 3, 0.030), (10.35, 5, 0.034), (13.35, 4, 0.026), (14.1, 3, 0.022)):
        t = t_albero(z)
        avvolta(c, asta(ALBERO, t), d, raggio_albero(t), g, quanti, colore=CANAPA * (0.55 if z == 10.35 else 1.0))


COFFA = 10.95  # quota della coffa: le sartie finiscono appena sotto


def coffa(c):
    """La gabbia della vedetta: tavolato tondo su braccioli, doghe svasate, due cerchi. Da una parte le doghe sono cadute."""
    d = d_norm(asta(ALBERO, 1) - asta(ALBERO, 0))
    o = asta(ALBERO, t_albero(COFFA))
    u = d_norm(np.cross(d, (0.3, 1, 0)))
    w = np.cross(d, u)
    def g(a, r, h):
        a, r, h = np.broadcast_arrays(*(np.asarray(x, float) for x in (a, r, h)))
        return o + (r * np.cos(a))[..., None] * u + (r * np.sin(a))[..., None] * w + h[..., None] * d
    base = np.stack([u, w, d])
    N.TORNITO(c, [(0.38, 0.045), (1.00, 0.045), (1.03, 0.0), (1.00, -0.045), (0.38, -0.045)], lambda p: p @ base + o, M("sole"), N.GRIGIO, lontano(28, 9))
    N.TORNITO(c, [(0.30, 0.10), (0.44, 0.10), (0.46, 0.0), (0.44, -0.16), (0.30, -0.16)], lambda p: p @ base + o, M("nero"), NERO * 1.2, lontano(16, 6))
    for i in range(8):
        a = i * math.tau / 8 + 0.2
        N.trave(c, g(a, 0.30, -0.80), g(a, 0.93, -0.06), 0.11, 0.13, NERO * 1.2, d, M("nero"), passo=3)
    persa = (1.1, 2.2)
    doghe = 10 if orti.LONTANO else 30
    for i in range(doghe):
        a0, a1 = (i + 0.06) * math.tau / doghe, (i + 0.94) * math.tau / doghe
        alta = 1.0
        if persa[0] < a0 < persa[1]:
            if c.caso.random() < 0.55:
                continue
            alta = c.a_caso(0.25, 0.7)
        def doga(h, v, k, a0=a0, a1=a1):
            return g(a0 + (a1 - a0) * v, 0.96 + 0.24 * (h / 1.0) ** 1.3 + 0.02 - k, h - 0.05)
        N.striscia(c, M("nero") if i % 5 else M("sole"), np.linspace(0, alta, 3), doga, 0.04, NERO * 1.2, smusso=0.08, orlo=1.2)
    for h, k in ((0.34, 0.06), (0.96, 0.10)):
        N.striscia(c, M("sole"), np.linspace(persa[1] - 0.05, persa[0] + math.tau + 0.05, lontano(30, 10)), lambda a, v, e, h=h, k=k: g(a, 0.96 + 0.24 * h ** 1.3 + 0.065 - e, h - 0.05 + (v - 0.5) * k), 0.055, N.GRIGIO, smusso=0.15)


def pennone(c):
    a, b = asta(PENNONE, 0), asta(PENNONE, 1)
    meta = a + (b - a) * 0.45
    fusto(c, [a, meta, b], (0.085, 0.145, 0.075), k=18, passo=0.3, crepe=7)
    d = b - a
    for t in (0.06, 0.30, 0.74, 0.93):
        fascia(c, a + d * t, d, 0.10 + 0.045 * math.sin(math.pi * t) ** 0.7, 0.07, 5)
    if orti.LONTANO:
        return
    # la trozza: corda incrociata che lo stringe all'albero
    dm = asta(ALBERO, 1) - asta(ALBERO, 0)
    base = np.stack([d / np.linalg.norm(d), dm / np.linalg.norm(dm)])
    n = np.cross(base[0], base[1])
    n /= np.linalg.norm(n)
    w = np.linalg.solve(np.stack([base[0], -base[1], n], 1), asta(ALBERO, 0) - a)  # i punti piu' vicini delle due linee
    su_p, su_a = a + base[0] * w[0], asta(ALBERO, 0) + base[1] * w[1]
    n = su_p - su_a
    lontani = np.linalg.norm(n)
    n /= lontani
    for lato in (-1, 1):
        s = np.linspace(0, math.tau * 4, 110)
        x, y = np.cos(s), np.sin(s)
        # un giro attorno ai due tronchi insieme, di sbieco
        largo, fondo = 0.20, (lontani + 0.15 + 0.29) / 2 + 0.03
        centro = su_a + n * ((lontani + 0.15 - 0.29) / 2)
        traverso = base[0] * lato * 0.72 + base[1] * 0.72
        traverso -= n * (traverso @ n)
        traverso /= np.linalg.norm(traverso)
        asse = np.cross(traverso, n)
        largo = 0.33
        q = np.sign(y) * np.abs(y) ** 0.7
        gomena(c, centro + np.outer(x, n) * fondo + np.outer(q, traverso) * largo + np.outer((s / s[-1] - 0.5) * 0.22, asse), 0.022, k=5)
    # resti delle legature della vela
    for t in np.r_[np.linspace(0.02, 0.15, 5), np.linspace(0.22, 0.38, 3), np.linspace(0.79, 0.975, 6)]:
        avvolta(c, a + d * t, d, 0.10 + 0.045 * math.sin(math.pi * t) ** 0.7, 0.011, 3, passi=9)


# ---------------------------------------------------------------- la vela

LEMBI = ((0.015, 0.155, 3.15, 5), (0.785, 0.98, 2.45, 7))
_cadute = {}


def caduta(quale):
    """La tela strappata, lasciata cadere dalle legature: una volta sola, la usano da vicino e da lontano."""
    if quale in _cadute:
        return _cadute[quale]
    t0, t1, giu, seme = LEMBI[quale]
    caso = np.random.default_rng(seme)
    a, b = asta(PENNONE, t0), asta(PENNONE, t1)
    largo = np.linalg.norm(b - a)
    asse = (b - a) / largo
    fuori = np.cross(asse, (0, 0, 1.0))
    fuori /= np.linalg.norm(fuori)
    passo, ricca = 0.062, 1.45  # un metro di pennone tiene un metro e mezzo di tela: da li' nascono le pieghe
    nu, nv = int(largo * ricca / passo) + 1, int(giu / passo) + 1
    s = np.linspace(0, 1, nu)
    fermi = np.unique(np.linspace(0, nu - 1, max(4, round(largo / 0.33)) + 1).round().astype(int))
    # fra una legatura e l'altra la tela fa un'onda lunga quanto serve
    f = np.interp(s * (nu - 1), fermi, np.arange(len(fermi)))
    fine = np.linspace(0, len(fermi) - 1, 2000)
    alta = 0.5 * largo / (len(fermi) - 1) * 0.92
    linea = np.stack([fine / fine[-1] * largo, alta * np.sin(fine * math.pi) * np.cos(np.floor(fine) * math.pi * 0)], 1)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(linea, axis=0), axis=1))]
    f = np.interp(s * lungo[-1], lungo, np.arange(2000))
    x, y = np.interp(f, np.arange(2000), linea[:, 0]), np.interp(f, np.arange(2000), linea[:, 1])
    fermi = np.unique([int(np.abs(x - q).argmin()) for q in np.linspace(0, largo, max(4, round(largo / 0.33)) + 1)])
    v = np.arange(nv) * passo
    p = a + x[:, None, None] * asse + (y[:, None] * (1 + 0.15 * np.sin(v * 2.1)))[..., None] * fuori - (v[None, :, None] + 0.13) * np.array([0, 0, 1.0])
    # lo strappo: lingue lunghe ai lati, corte in mezzo, e qualche buco
    lingue = (0.50 + 0.32 * np.cos(s * math.tau * (1.0 if quale == 0 else 2.0)) + 0.10 * np.sin(s * 23 + seme) + 0.07 * np.sin(s * 51) + caso.uniform(-0.05, 0.05, nu)) * giu
    c_u, c_v = (s[:-1] + s[1:]) / 2, v[:-1] + passo / 2
    U, V = np.meshgrid(c_u * largo * ricca, c_v, indexing="ij")
    resta = V < np.minimum(lingue[:-1], lingue[1:])[:, None]
    for _ in range(4):
        o, q = caso.uniform(0.2, largo * ricca - 0.2), caso.uniform(0.5, giu * 0.6)
        resta &= ((U - o) / caso.uniform(0.06, 0.13)) ** 2 + ((V - q) / caso.uniform(0.10, 0.30)) ** 2 > 1
    i, j = np.nonzero(resta)
    facce = np.stack([i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1], 1)
    # si tiene solo cio' che e' ancora attaccato al pennone
    capo = np.arange(nu * nv)
    for _ in range(nu + nv):
        m = capo[facce].min(1)
        np.minimum.at(capo, facce.ravel(), np.repeat(m, 4))
    facce = facce[capo[facce[:, 0]] == 0] if (capo[facce[:, 0]] == 0).any() else facce
    usati, nuove = np.unique(facce, return_inverse=True)
    nuove = nuove.reshape(-1, 4)
    punti = p.reshape(-1, 3)[usati]
    uv = np.stack([np.repeat(s * largo * ricca, nv), np.tile(v, nu)], 1)[usati]
    alti = np.flatnonzero((usati % nv == 0) & np.isin(usati // nv, fermi))
    tenuti = punti[alti]
    fuori_giu = cade(punti + fuori * (0.04 * np.sin(uv[:, 1:] * 3 + uv[:, :1])), nuove, alti, fotogrammi=45, peso=0.5, rigida=0.9, se_stessa=False, molle=6)
    _cadute[quale] = fuori_giu, nuove, uv, tenuti, d_norm(asse)
    return _cadute[quale]


def d_norm(v):
    return v / np.linalg.norm(v)


def vela(quale):
    def fai(c):
        p, f, uv, tenuti, asse = caduta(quale)
        if orti.LONTANO:  # una maglia su quattro: i vertici si fondono a due a due nei due versi
            riga, colonna = (np.unique(uv[:, k].round(4), return_inverse=True)[1] for k in (0, 1))
            _, primo, quale_nodo = np.unique(np.stack([riga // 2, colonna // 2], 1), axis=0, return_index=True, return_inverse=True)
            g = primo[quale_nodo.ravel()][f]
            f = g[[len(set(q)) == 4 for q in g]]
        seme = 40 + quale
        q = np.c_[uv, uv[:, :1] * 0]
        bordo = np.bincount(f.ravel(), minlength=len(p)) < 4
        tinta = np.array([1.0, 0.97, 0.90]) * (0.78 + 0.16 * onda(q, seme, 0.9) - 0.12 * np.clip(uv[:, 1] / 3, 0, 1))[:, None]
        tinta = np.where(bordo[:, None], tinta * 0.72, tinta)
        # le facce: dritto e rovescio, a un capello l'uno dall'altro
        n = np.zeros((len(p), 3))
        g = np.cross(p[f[:, 2]] - p[f[:, 0]], p[f[:, 3]] - p[f[:, 1]])
        for k in range(4):
            np.add.at(n, f[:, k], g)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        c.aggiungi("vela_ocra", p + n * 0.003, f, uv[f], tinta)
        c.aggiungi("vela_ocra", p - n * 0.003, f[:, ::-1], uv[f[:, ::-1]], tinta * 0.86)
        if orti.LONTANO:
            return
        for t in tenuti:  # il laccio dall'occhiello al pennone
            gomena(c, [t + (0, 0, 0.17), t + (0.01, 0, 0.08), t - (0, 0, 0.03)], 0.008, k=4)
        orlo = np.flatnonzero(bordo & (uv[:, 1] > 0.4))
        for i in c.caso.choice(orlo, min(70, len(orlo)), replace=False):  # fili che pendono dallo strappo
            lungo = c.a_caso(0.05, 0.22)
            giu = np.array([c.a_caso(-0.03, 0.03), c.a_caso(-0.03, 0.03), -lungo])
            d = asse * 0.006
            t = np.stack([p[i] - d, p[i] + d, p[i] + giu])
            for ff in ([0, 1, 2], [2, 1, 0]):
                c.aggiungi("vela_ocra", t, np.array([ff]), np.array([[[0, 0], [0.02, 0], [0.01, lungo]]]), np.array([0.95, 0.85, 0.68]), False)
    return fai


# ---------------------------------------------------------------- le corde

ATTACCO_GIU, ATTACCO_SU = np.array([-1.72, -0.32, R.ponte(-1.72, -0.3) + 1.55]), np.array([-1.66, -0.32, R.ponte(-1.7, -0.3) + 3.75])
ASSE_ARGANO = 0.86  # altezza del fuso dell'argano, in metri dal ponte
FUSO = 0.34


def corde(c):
    """La fune dall'argano al bozzello dell'albero, le manovre che restano, le grisele sulle sartie tese."""
    arg = N.P(R.q, 1.6, 0.2, R.ponte_di_prua(1.6)) + SU * (ASSE_ARGANO + FUSO + 0.05)
    boz = nave(R.p, BOZZELLO)
    gomena(c, pende(arg, boz, 0.22, 40), 0.038, CANAPA * 1.1, k=7)
    alto = asta(ALBERO, t_albero(9.55))
    giu = d_norm(alto - boz)
    bozzello(c, boz, giu, np.cross(boz - arg, SU), 0.40)
    gomena(c, pende(boz + giu * 0.20, alto, 0.0, 5), 0.026, CANAPA, k=6)
    for z, u, lato, cala in ((13.35, 3.6, 1, 0.5), (14.1, -1.1, 1, 0.9), (13.35, -0.9, -1, 0.55)):
        q = R.ponte(u, lato * 3.5) + VERO(0.80)
        sotto = N.P(R.p, u, lato * (float(N.largo(u, q)) - 0.23), q)
        gomena(c, pende(asta(ALBERO, t_albero(z)), sotto, cala, 24), 0.019, CANAPA * 0.9, k=5)
    a = asta(PENNONE, 0.60)
    gomena(c, a + np.array([[0, 0, -0.1], [0.03, 0, -1.2], [-0.02, 0.05, -2.6], [0.10, 0.08, -3.4]]), 0.014, CANAPA, k=5)
    # grisele: i gradini di corda fra le sartie di ponente; in basso li hanno strappati, da li' non si sale
    f = V.sul_fianco(-1)
    cima = np.array(R.p(2.35, 1.6, 10.6))
    linee = []
    for u in V.SARTIE[:4]:
        q = f(u, -0.14, 0.50)
        linee.append((q + d_norm(cima - q) * 0.85, cima))
    def a_quota(k, z):
        p, q = linee[k]
        t = (z - p[2]) / (q[2] - p[2])
        return p + (q - p) * t - SU * 0.12 * math.sin(t * math.pi)
    basso, alto = linee[0][0][2] + 0.3, cima[2] - 0.9
    for i, z in enumerate(np.arange(basso, alto, 0.42 if not orti.LONTANO else 0.84)):
        for k in range(3):
            if c.caso.random() < (0.75 if z < basso + 1.9 else 0.10):
                continue
            p, q = a_quota(k, z + c.a_caso(-0.03, 0.03)), a_quota(k + 1, z + c.a_caso(-0.03, 0.03))
            V.tubo(c, [p, (p + q) / 2 - SU * 0.035, q], 0.012, M("fune"), CANAPA * 0.45, 4)


# ---------------------------------------------------------------- la cima caduta davanti alla porta

def cima(c, attacco, alzata):
    """La testa dell'albero di gabbia: un tronco con il suo pennoncino, tenuto dalla fune dell'argano."""
    a0 = nave(R.p, attacco)
    n = np.subtract(R.p(1, 0), R.p(0, 0)) / R.SCALA
    m = np.subtract(R.p(0, 1), R.p(0, 0)) / R.SCALA
    su = np.array([0, 0, 1.0])
    if alzata:  # appesa: il capo grosso pesa e sta piu' giu'
        d, e = d_norm(m * 1.0 + su * 0.20 + n * 0.02), d_norm(m * -0.45 + su * 0.25 + n * 0.55)
        prima, dopo = 1.9, 2.3
    else:  # il capo grosso in coperta, l'altro contro la parete
        d, e = d_norm(m * 1.0 + su * 0.55 - n * 0.06), d_norm(m * 0.9 - su * 0.62 + n * 0.10)
        prima, dopo = 2.05, 2.45
    r0, r1 = 0.25, 0.17
    giu, cap = a0 - d * prima, a0 + d * dopo
    fusto(c, [giu, cap], (r0, r1), k=22, passo=0.16, crepe=7, rotto=True)
    # il pennoncino, legato davanti
    q = a0 + n * 0.33 + d * 0.15
    fusto(c, [q - e * 1.75, q, q + e * 1.9], (0.07, 0.105, 0.06), k=12, passo=0.25, crepe=3)
    for t in (-prima + 0.25, 1.25):
        fascia(c, a0 + d * t, d, np.interp(t, (-prima, dopo), (r0, r1)) * 1.03, 0.10, 6)
    avvolta(c, a0, d, 0.225, 0.034, 5)
    avvolta(c, a0 + d * 0.42, d, 0.215, 0.020, 4)
    if not orti.LONTANO:
        orti.stretta(c, q - n * 0.16, d_norm(np.cross(d + e, n)), [(a0 + d * 0.15, d, 0.215), (q, e, 0.105)], 4, 0.016)
    boz = nave(R.p, BOZZELLO)
    gomena(c, pende(boz, a0 + su * 0.24, 0.10 if alzata else 0.25, 24), 0.038, k=7)
    if orti.LONTANO:
        return
    bozzello(c, a0 + d * 0.95 - su * (0.45 if alzata else 0.36) + n * 0.12, su, n, 0.28)
    gomena(c, [a0 + d * 0.95, a0 + d * 0.95 - su * 0.24 + n * 0.10], 0.018, k=5)
    # sartie strappate che ne pendono
    for t, lungo, lato in ((-1.2, 1.3, 1), (0.7, 1.9, 1), (1.7, 1.5, -1), (-0.5, 1.0, -1)):
        p0 = a0 + d * t + n * 0.20 * lato
        fondo = min(lungo, max(0.25, p0[2] - N.P(R.p, -1.7, 0, R.ponte(-1.7, 0))[2] - 0.02))
        s = np.linspace(0, 1, 12)[:, None]
        gomena(c, p0 - su * fondo * s + n * 0.12 * lato * np.sin(s * 3.0) + d * 0.10 * np.sin(s * 5), 0.017, k=5)
        avvolta(c, a0 + d * t, d, 0.21, 0.016, 3)


# ---------------------------------------------------------------- l'argano

def argano(c):
    """Fuso orizzontale a otto facce fra due ritti grossi: tira dritto la fune dell'albero, per questo non e' a campana."""
    z = float(R.ponte_di_prua(1.6))
    n = d_norm(np.subtract(R.q(1, 0, 0.17), R.q(0, 0, 0)))  # lungo il ponte, che sale
    m = d_norm(np.subtract(R.q(0, 1), R.q(0, 0)))
    su = np.cross(n, m)
    terra = N.P(R.q, 1.6, 0.0, z)

    def qui(x, y, h):  # metri: lungo il ponte, di traverso, in alto
        return terra + n * x + m * y + SU * h
    alto = ASSE_ARGANO
    for s in (-1, 1):
        y = s * 1.50
        trave_fine(c, qui(0, y, -0.02), qui(0, y, 1.22), 0.46, 0.38, NERO * 1.15, n, M("nero"), **({} if orti.LONTANO else dict(passo=0.16)))
        N.trave(c, qui(0, y, 1.21), qui(0, y, 1.29), 0.34, 0.27, NERO, n, M("nero"), passo=3)
        N.trave(c, qui(0, y, 1.28), qui(0, y, 1.47), 0.48, 0.40, N.GRIGIO, n, SOLE, passo=3)
        # il bracciolo verso prua: la fune tira a poppa, lui spinge
        g = np.linspace(0, 1, lontano(9, 4))
        linea = np.stack([qui(0.20 + 0.95 * t ** 1.5, y, 1.02 - 0.96 * t ** 0.62) for t in g])
        N.striscia(c, M("nero"), g, lambda t, v, k, linea=linea, g=g: np.stack([np.interp(t, g, linea[:, j]) for j in range(3)], 1) + m * ((v - 0.5) * 0.26)[:, None] - (n * 0.6 + SU * 0.8) * (k * 0.24)[:, None], 1.0, NERO * 1.15, smusso=0.12, orlo=1.3)
        N.trave(c, qui(-0.62, y, 0.08), qui(1.30, y, 0.08), 0.42, 0.17, N.GRIGIO * 0.95, materiale=SOLE, passo=0.6)
        for h in (0.28, 1.12):  # le fasce di ferro del ritto
            g4 = [qui(x, y + w, h) for x, w in ((-0.235, -0.195), (0.235, -0.195), (0.235, 0.195), (-0.235, 0.195), (-0.235, -0.195))]
            for a, b in zip(g4, g4[1:]):
                N.trave(c, a, b, 0.018, 0.085, N.RUGGINE, materiale=FERRO, passo=3)
            N.teste(c, [qui(x, y + w, h) for x, w in ((-0.245, -0.1), (-0.245, 0.1), (0.245, -0.1), (0.245, 0.1), (0, -0.205), (0, 0.205))], [-n, -n, n, n, -m, m], 0.024)
        # la ralla del perno, con quattro chiodi
        r = np.stack([n, su, m * s])
        N.TORNITO(c, [(0.0, 0.055), (0.06, 0.055), (0.075, 0.03), (0.155, 0.03), (0.165, 0.0)], lambda p, r=r, s=s: p @ r + qui(0, s * 1.69, alto), FERRO, N.RUGGINE, lontano(16, 6))
        # la guancia di ferro del ritto verso il fuso
        N.TORNITO(c, [(0.0, 0.03), (0.28, 0.03), (0.30, 0.0)], lambda p, r=r, s=s: p @ np.stack([r[0], r[1], -r[2]]) + qui(0, s * 1.31, alto), FERRO, N.RUGGINE * 0.8, lontano(18, 8))
    for x in (-0.50, 1.15):  # due traverse legano i ritti al ponte
        N.trave(c, qui(x, -1.66, 0.10), qui(x, 1.66, 0.10), 0.20, 0.18, N.GRIGIO * 0.9, materiale=SOLE, passo=0.8)
    # il fuso: otto facce, ognuna una doga
    ang = lambda a: np.cos(a)[..., None] * n + np.sin(a)[..., None] * su  # noqa: E731
    R8 = FUSO / math.cos(math.pi / 8)
    fori = []
    for i in range(8):
        a0, a1 = i * math.tau / 8, (i + 1) * math.tau / 8
        p0, p1 = ang(np.array(a0)), ang(np.array(a1))
        def doga(y, v, k, p0=p0, p1=p1):
            r = (R8 - k) * np.interp(np.abs(y - 0.18), (0.30, 0.42), (0.90, 1.0))
            return terra + SU * alto + m * y[:, None] + (p0 + (p1 - p0) * v[:, None]) * r[:, None]
        N.striscia(c, SOLE, np.array([-1.29, -0.80, -0.24, -0.12, 0.48, 0.60, 1.0, 1.29]), doga, 0.07, N.GRIGIO * (0.95, 0.92, 0.88), smusso=0.05)
        centro = (a0 + a1) / 2
        for y in ((-0.95, 0.90) if i % 2 == 0 else (-0.70,)):
            fori.append((y, centro))
    anello = np.stack([n, su, m])
    for y in (-1.20, -0.50, 0.70, 1.20):
        N.TORNITO(c, [(R8 - 0.01, -0.045), (R8 + 0.014, -0.045), (R8 + 0.014, 0.045), (R8 - 0.01, 0.045)], lambda p, y=y: p @ anello + qui(0, y, alto), FERRO, N.RUGGINE, 8)
    for y in (-0.33, 0.56):  # le guance che tengono la fune al suo posto
        N.TORNITO(c, [(0.30, -0.04), (0.44, -0.04), (0.455, 0.0), (0.44, 0.04), (0.30, 0.04)], lambda p, y=y: p @ anello + qui(0, y, alto), SOLE, N.GRIGIO * 0.9, lontano(24, 8))
    avvolta(c, qui(0, 0.13, alto), m, FUSO * 0.99, 0.040, lontano(9, 9), 2.05, CANAPA)
    # le aspe: due infilate, una posata sul ponte
    for k, (y, a) in enumerate(fori):
        d = ang(np.array(a))
        if not orti.LONTANO:
            N.trave(c, qui(0, y, alto) + d * (FUSO - 0.05), qui(0, y, alto) + d * (FUSO + 0.004), 0.115, 0.115, NERO * 0.05, m, M("nero"), passo=3)
        if (y, round(math.degrees(a))) in ((-0.95, 112), (0.90, 112)):
            fusto(c, [qui(0, y, alto) + d * 0.2, qui(0, y, alto) + d * 1.55], (0.052, 0.034), LEGNO, CALDO, 10, 0.3, 1)
    fusto(c, [qui(-1.05, -1.0, 0.05), qui(-0.98, 0.55, 0.05)], (0.052, 0.034), LEGNO, CALDO, 10, 0.3, 1)
    if orti.LONTANO:
        return
    # la ruota d'arresto e il suo dente
    denti, y0 = 16, 1.06
    a = np.concatenate([np.array([0, 0.9999]) * math.tau / denti + k * math.tau / denti for k in range(denti)])
    r = np.tile([0.375, 0.445], denti)
    giro = np.outer(np.cos(a) * r, n) + np.outer(np.sin(a) * r, su)
    k = len(a)
    p = np.concatenate([qui(0, y0 - 0.035, alto) + giro, qui(0, y0 + 0.035, alto) + giro, [qui(0, y0 - 0.035, alto), qui(0, y0 + 0.035, alto)]])
    v, w = np.arange(k), (np.arange(k) + 1) % k
    centro = qui(0, y0, alto)
    for f in (np.stack([v, k + v, k + w], 1), np.stack([v, k + w, w], 1), np.stack([np.full(k, 2 * k), v, w], 1), np.stack([np.full(k, 2 * k + 1), k + w, k + v], 1)):
        x = p[f]
        fuori = (np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]) * (x.mean(1) - centro)).sum(1) < 0
        f = np.where(fuori[:, None], f[:, ::-1], f)
        c.aggiungi(FERRO, p, f, np.stack([p[f] @ n, p[f] @ su + p[f] @ m], -1), N.RUGGINE, False)
    N.trave(c, qui(0.62, y0, alto + 0.20), qui(0.16, y0, alto + 0.44), 0.06, 0.055, N.RUGGINE, materiale=FERRO, passo=3)
    bitta(c, lambda x, y, h: qui(0.66 + x, y0 + y, h), 0.17, alto + 0.42)


LAVORI = {"PonteArredo": ponte_arredo, "Albero": albero, "Coffa": coffa, "Pennone": pennone, "VelaPonente": vela(0), "VelaLevante": vela(1), "Corde": corde,
          "CimaCaduta": lambda c: cima(c, ATTACCO_GIU, False), "CimaAlzata": lambda c: cima(c, ATTACCO_SU, True), "Argano": argano}
