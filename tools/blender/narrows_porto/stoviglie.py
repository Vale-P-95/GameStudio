"""Stoviglie diverse sulle mensole della casa dei pescatori e della locanda, al posto delle file di brocche quasi uguali.

    python3 stoviglie.py casa_pescatori
    python3 stoviglie.py locanda_interno

Ogni mensola si legge come quella di chi la usa: scodelle impilate e piatti ritti dove si mangia in famiglia; boccali, caraffe e fiaschi
dove si mesce; vasi chiusi per quello che si conserva; e dei vuoti, perché qualcosa è sempre in giro.
Toglie dal modello finito le brocche vecchie, mette le stoviglie nuove e fa lo stesso nella sagoma delle ombre. La luce resta quella già
cotta: per ogni punto nuovo si fa la media di quella intorno che guarda dalla stessa parte, e si prende il texel che le somiglia di più.
"""
import importlib
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
import innesta as inn  # noqa: E402
import togli_dalla_stanza as tds  # noqa: E402
from aggiungi_alla_stanza import CARTELLA, luce_di  # noqa: E402
from ombra_stanza import sagoma  # noqa: E402
from pezzi_interni import CORDA, LINO, MIELE, filo_grosso  # noqa: E402
from pezzi_veri import Cantiere, tornito  # noqa: E402

COTTO, BRUNO_, CREMA = np.array([0.64, 0.37, 0.24]), np.array([0.34, 0.20, 0.13]), np.array([0.80, 0.73, 0.60])
VERDE, GRIGIO, NERO = np.array([0.33, 0.36, 0.26]), np.array([0.47, 0.44, 0.39]), np.array([0.15, 0.12, 0.10])
LEGNO = MIELE * 0.62


# ---------------------------------------------------------------- forme

def gira(dove, angolo=0.0, storto=0.0, seme=0.0):
    """Posa un pezzo tornito: girato, appena fuori piombo e non perfettamente tondo, come viene dal tornio."""
    co, se = math.cos(angolo), math.sin(angolo)

    def posa(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        k = 1 + 0.014 * np.sin(2 * a + seme)
        x, y, z = p[:, 0] * k + storto * p[:, 2], p[:, 1] * k, p[:, 2]
        return np.stack([x * co - y * se, x * se + y * co, z], 1) + np.asarray(dove, float)

    return posa


def vaso(c, posa, profilo, colore, smalto=None, fino=0.5, sopra=True, spicchi=26):
    """Parete tornita da una linea (raggio, z) addolcita. `smalto`: colore di una parte, sopra o sotto `fino` (quota sull'altezza)."""
    pr = np.asarray(profilo, float)
    t = np.linspace(0, len(pr) - 1, (len(pr) - 1) * 3 + 1)
    i = np.clip(t.astype(int), 0, len(pr) - 2)
    u = (t - i)[:, None]
    a, b = pr[np.clip(i - 1, 0, None)], pr[np.clip(i + 2, None, len(pr) - 1)]
    p, q = pr[i], pr[i + 1]
    pr = 0.5 * (2 * p + (q - a) * u + (2 * a - 5 * p + 4 * q - b) * u**2 + (3 * p - 3 * q + b - a) * u**3)
    pr[:, 0] = np.maximum(pr[:, 0], 0)
    alto = pr[:, 1].max()
    s = c.a_caso(0, 6)
    col = np.asarray(colore) * c.a_caso(0.88, 1.08)
    tinte = col * (1 + 0.05 * np.sin(np.arange(len(pr)) * 1.7 + s))[:, None]
    if smalto is not None:
        k = np.clip((pr[:, 1:] / alto - fino) / 0.022 + 0.5 + 0.35 * math.sin(s * 3), 0, 1)
        tinte = tinte + (np.asarray(smalto) * c.a_caso(0.9, 1.08) - tinte) * (k if sopra else 1 - k)
    dentro = np.arange(len(pr)) > np.argmax(pr[:, 1])
    tinte[dentro] *= np.clip(1 - (alto - pr[dentro, 1:]) / max(alto, 0.06) * 0.7, 0.35, 1)
    tornito(c, pr, posa, "coccio", col, spicchi, tinte)


def manico(c, posa, punti, grosso, colore, materiale="coccio"):
    p = np.asarray(punti, float)
    t = np.linspace(0, len(p) - 1, 11)
    k = np.stack([np.interp(t, range(len(p)), p[:, i]) for i in (0, 1)], 1)
    k[1:-1] = (k[:-2] + 2 * k[1:-1] + k[2:]) / 4
    filo_grosso(c, posa(np.stack([k[:, 0], np.zeros(11), k[:, 1]], 1)), grosso * np.interp(np.linspace(0, 1, 11), [0, 0.3, 0.8, 1], [1.25, 0.95, 0.9, 1.3]), materiale, colore, 8)


def scodelle(c, dove, quante, raggio, colori, legno=False):
    x, y, z = dove
    for i in range(quante):
        r = raggio * (1 - 0.018 * i) * c.a_caso(0.97, 1.02)
        h = raggio * 0.56
        pr = [(0, 0), (r * 0.42, 0), (r * 0.46, h * 0.07), (r * 0.80, h * 0.45), (r, h * 0.94), (r * 0.99, h), (r * 0.94, h * 0.97), (r * 0.72, h * 0.46), (r * 0.36, h * 0.16), (0, h * 0.14)]
        posa = gira((x + c.a_caso(-0.004, 0.004), y + c.a_caso(-0.005, 0.005), z + i * h * 0.36), c.a_caso(0, 6), c.a_caso(-0.02, 0.02), i)
        if legno:
            tornito(c, pr, posa, "legno", LEGNO * c.a_caso(0.85, 1.12), 26)
        else:
            vaso(c, posa, pr, colori[i % len(colori)], CREMA if i % 3 == 1 else None, 0.72)


def piatto(c, dove, raggio, colore, muro, smalto=None, pende=0.26, legno=False):
    """Ritto contro la parete, che sta dalla parte di `muro` (+1 o -1 lungo x)."""
    r = raggio
    pr = [(0, 0), (r * 0.60, 0), (r * 0.64, 0.006), (r * 0.97, 0.022), (r, 0.027), (r * 0.985, 0.031), (r * 0.66, 0.016), (r * 0.58, 0.010), (0, 0.010)]
    co, se = math.cos(pende), math.sin(pende)
    d, tondo, giro = np.asarray(dove, float), gira((0, 0, 0), seme=c.a_caso(0, 6)), c.a_caso(0, 6)

    def posa(p):
        q = tondo(p)
        v, w = q[:, 0] * math.cos(giro) - q[:, 1] * math.sin(giro), q[:, 0] * math.sin(giro) + q[:, 1] * math.cos(giro)
        # il piano del piatto diventa (y, z), la sua faccia guarda la stanza
        su, fuori = v + r, q[:, 2]
        return np.stack([muro * (su * se - fuori * co), w * -muro, su * co + fuori * se], 1) + d

    if legno:
        tornito(c, pr, posa, "legno", LEGNO * c.a_caso(0.9, 1.1), 30)
    else:
        vaso(c, posa, pr, colore, smalto, 0.45, True, 32)


def boccale(c, dove, alto, raggio, colore, smalto=None, angolo=0.0, capovolto=False):
    r, h = raggio, alto
    pr = [(0, 0), (r * 0.94, 0), (r, h * 0.05), (r * 0.93, h * 0.16), (r * 0.88, h * 0.5), (r * 0.93, h * 0.86), (r * 0.98, h * 0.98), (r * 0.94, h), (r * 0.87, h * 0.96), (r * 0.80, h * 0.5), (r * 0.8, h * 0.08), (0, h * 0.06)]
    dritto = gira((0, 0, 0), angolo, 0, c.a_caso(0, 6))
    d = np.asarray(dove, float)
    posa = (lambda p: dritto(p) * (1, -1, -1) + d + (0, 0, h)) if capovolto else (lambda p: dritto(p) + d)
    vaso(c, posa, pr, colore, smalto, 0.38)
    manico(c, posa, [(r * 0.86, h * 0.84), (r * 1.35, h * 0.86), (r * 1.62, h * 0.66), (r * 1.50, h * 0.36), (r * 0.90, h * 0.20)], r * 0.13, np.asarray(smalto if smalto is not None else colore) * 0.95)


def caraffa(c, dove, alto, pancia, bocca, colore, smalto=None, angolo=0.0, manici=1):
    """Da acqua o da vino: pancia bassa, collo largo, il labbro tirato a beccuccio dalla parte opposta al manico."""
    r, h, k = pancia, alto, bocca
    pr = [(0, 0), (r * 0.64, 0), (r * 0.72, h * 0.04), (r * 0.98, h * 0.26), (r, h * 0.40), (r * 0.86, h * 0.58), (k * 0.96, h * 0.76), (k * 0.92, h * 0.86), (k * 1.10, h * 0.97), (k * 1.14, h), (k * 1.04, h * 0.99), (k * 0.84, h * 0.86), (r * 0.7, h * 0.5), (0, h * 0.45)]
    tonda = gira(dove, angolo, c.a_caso(-0.01, 0.01), c.a_caso(0, 6))

    def posa(p):
        su = np.clip(p[:, 2] / h - 0.88, 0, 1) / 0.12 * (manici == 1)
        becco = su * np.exp(-(np.arctan2(p[:, 1], -p[:, 0]) / 0.42) ** 2) * (np.hypot(p[:, 0], p[:, 1]) > k * 0.5)
        return tonda(p + np.stack([-becco * k * 0.42, 0 * su, becco * h * 0.012], 1))

    vaso(c, posa, pr, colore, smalto, 0.36)
    for s in (1, -1)[:manici]:
        manico(c, posa, [(s * k * 0.98, h * 0.93), (s * r * 1.02, h * 0.95), (s * r * 1.24, h * 0.78), (s * r * 1.10, h * 0.58), (s * r * 0.92, h * 0.50)], r * 0.10, np.asarray(smalto if smalto is not None else colore) * 0.95)


def orciolo(c, dove, alto, pancia, colore, smalto=None, angolo=0.0, tappo=True):
    """Collo stretto e un solo anello: olio o aceto, chiuso con un tappo di legno e uno straccio."""
    r, h, k = pancia, alto, pancia * 0.26
    pr = [(0, 0), (r * 0.62, 0), (r * 0.70, h * 0.04), (r * 0.98, h * 0.26), (r, h * 0.38), (r * 0.82, h * 0.58), (r * 0.40, h * 0.74), (k, h * 0.82), (k, h * 0.92), (k * 1.5, h * 0.97), (k * 1.45, h), (k * 0.8, h * 0.985), (k * 0.7, h * 0.9), (0, h * 0.9)]
    posa = gira(dove, angolo, c.a_caso(-0.015, 0.015), c.a_caso(0, 6))
    vaso(c, posa, pr, colore, smalto, 0.45)
    manico(c, posa, [(k * 1.0, h * 0.90), (r * 0.62, h * 0.93), (r * 0.86, h * 0.80), (r * 0.72, h * 0.63)], r * 0.11, colore)
    if tappo:
        tornito(c, [(k * 0.78, h * 0.95), (k * 0.86, h * 1.04), (k * 0.7, h * 1.065), (0, h * 1.065)], posa, "legno", LEGNO * 1.1, 14)


def olla(c, dove, alto, raggio, colore, chiusa="legno", smalto=None, prese=True, angolo=0.0):
    """Vaso largo da dispensa. `chiusa`: coperchio di legno, di coccio, di tela legata, o niente."""
    r, h = raggio, alto
    b = r * 0.80
    pr = [(0, 0), (r * 0.66, 0), (r * 0.72, h * 0.04), (r * 0.95, h * 0.30), (r, h * 0.55), (r * 0.94, h * 0.80), (b, h * 0.92), (b * 1.08, h * 0.97), (b * 1.06, h), (b * 0.92, h * 0.99), (b * 0.90, h * 0.9), (r * 0.8, h * 0.5), (0, h * 0.45)]
    posa = gira(dove, angolo, c.a_caso(-0.01, 0.01), c.a_caso(0, 6))
    vaso(c, posa, pr, colore, smalto, 0.42)
    if prese:
        for s in (1, -1):
            manico(c, posa, [(s * r * 0.93, h * 0.80), (s * r * 1.20, h * 0.80), (s * r * 1.22, h * 0.66), (s * r * 0.97, h * 0.62)], r * 0.085, np.asarray(colore) * 0.95)
    if chiusa == "legno":
        tornito(c, [(0, h), (b * 1.12, h), (b * 1.14, h + 0.006), (b * 1.12, h + 0.018), (b * 0.25, h + 0.020), (b * 0.20, h + 0.030), (b * 0.27, h + 0.044), (b * 0.18, h + 0.052), (0, h + 0.053)], posa, "legno", LEGNO, 26)
    elif chiusa == "coccio":
        vaso(c, posa, [(0, h * 0.99), (b * 1.10, h * 0.99), (b * 1.12, h + 0.008), (b * 0.7, h + 0.026), (b * 0.24, h + 0.034), (b * 0.18, h + 0.044), (b * 0.26, h + 0.056), (b * 0.12, h + 0.064), (0, h + 0.064)], np.asarray(colore) * 0.95)
    elif chiusa == "tela":
        n, s = 40, c.a_caso(0, 6)
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        giri, punti, facce, uv = ((0.0, 0.012, 0), (b * 0.6, 0.010, 0), (b * 1.0, 0.004, 0), (b * 1.13, -0.010, 0.02), (b * 1.06, -h * 0.085, 0.05), (b * 1.22, -h * 0.17, 0.16), (b * 1.30, -h * 0.25, 0.22)), [], [], []
        for q, dz, crespo in giri:
            onda_ = 1 + crespo * 0.5 * np.sin(a * 9 + s) * (0.6 + 0.4 * np.sin(a * 2 + 2 * s))
            punti.append(np.stack([np.cos(a) * q * onda_, np.sin(a) * q * onda_, h + dz + crespo * 0.05 * np.sin(a * 3 + s)], 1))
        for i in range(len(giri) - 1):
            for j in range(n):
                k = (j + 1) % n
                facce.append([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j][::-1])
                uv.append([(punti[e // n][e % n][0], punti[e // n][e % n][1] + e // n * 0.02) for e in facce[-1]])
        tutti = len(punti) * n
        facce += [[e + tutti for e in f[::-1]] for f in facce]  # si vede anche di sotto l'orlo
        uv += [u[::-1] for u in uv]
        c.aggiungi("panno", posa(np.concatenate(punti * 2)), facce, np.array(uv), LINO * c.a_caso(0.62, 0.78))
        t = np.linspace(0, 2 * math.pi, 26)
        for g in (0.0, 0.006):
            filo_grosso(c, posa(np.stack([np.cos(t) * b * 1.10, np.sin(t) * b * 1.10, np.full(26, h * 0.915 + g)], 1)), np.full(26, 0.0034), "corda", CORDA * 0.9, 6)


def mestoli(c, dove, alto=0.15, raggio=0.062):
    """Cucchiai e spatole dentro un vaso aperto."""
    olla(c, dove, alto, raggio, GRIGIO, None, None, False)
    d = np.asarray(dove, float)
    for i in range(5):
        a = i * 1.26 + c.a_caso(-0.3, 0.3)
        via = np.array([math.cos(a), math.sin(a), 0])
        piede, su = d - via * raggio * 0.35 + (0, 0, 0.03), d + via * raggio * c.a_caso(0.75, 1.05) + (0, 0, alto * c.a_caso(1.55, 1.95))
        asse = su - piede
        largo = np.cross(asse / np.linalg.norm(asse), via)
        t = np.linspace(0, 1, 8)
        filo_grosso(c, piede + asse * t[:, None], np.full(8, 0.0052), "legno", LEGNO * c.a_caso(0.8, 1.2), 7)
        # la paletta: un tondo schiacciato in cima
        e, g = np.linspace(-math.pi / 2, math.pi / 2, 7), np.linspace(0, 2 * math.pi, 10, endpoint=False)
        versi = (asse / np.linalg.norm(asse), largo / np.linalg.norm(largo))
        fuori = np.cross(*versi)
        p = np.array([su + versi[0] * (0.030 * math.sin(u) + 0.022) + versi[1] * 0.021 * math.cos(u) * math.cos(v) + fuori * 0.0055 * math.cos(u) * math.sin(v) for u in e for v in g])
        f = [[k * 10 + j, k * 10 + (j + 1) % 10, (k + 1) * 10 + (j + 1) % 10, (k + 1) * 10 + j] for k in range(6) for j in range(10)]
        c.aggiungi("legno", p, f, np.array([[(p[q][1], p[q][2]) for q in h] for h in f]), LEGNO * c.a_caso(0.85, 1.15))


def fiasco(c, dove, alto=0.30, pancia=0.095):
    """Di vetro scuro o di coccio, rivestito di corda fino alla spalla perché non si rompa in barca."""
    h, r = alto, pancia
    posa = gira(dove, c.a_caso(0, 6), c.a_caso(-0.015, 0.015), c.a_caso(0, 6))
    k = r * 0.25
    vaso(c, posa, [(r * 0.86, h * 0.50), (r * 0.62, h * 0.62), (k * 1.2, h * 0.72), (k, h * 0.80), (k * 0.95, h * 0.93), (k * 1.35, h * 0.96), (k * 1.3, h * 0.99), (k * 0.7, h * 0.985), (0, h * 0.95)], VERDE * 0.55)
    tornito(c, [(k * 0.72, h * 0.96), (k * 0.80, h * 1.03), (0, h * 1.035)], posa, "legno", LEGNO * 1.2, 12)
    giri = 17
    t = np.linspace(0, giri * 2 * math.pi, giri * 20)
    q = t / t[-1]
    largo = np.interp(q, [0, 0.06, 0.35, 0.65, 0.88, 1], np.array([0.72, 0.84, 1.0, 1.0, 0.88, 0.72]) * r)
    filo_grosso(c, posa(np.stack([np.cos(t) * largo, np.sin(t) * largo, 0.008 + q * h * 0.58], 1)), np.full(len(t), h * 0.58 / giri * 0.60), "corda", CORDA * c.a_caso(0.75, 0.95), 5)
    manico(c, posa, [(k * 1.1, h * 0.84), (r * 0.95, h * 0.84), (r * 1.18, h * 0.66), (r * 0.98, h * 0.46)], 0.006, CORDA * 0.85, "corda")


def catino(c, dove, raggio, colore, smalto, muro):
    """Un catino grande, messo di taglio contro il muro perché piatto non ci sta."""
    r = raggio
    pr = [(0, 0), (r * 0.58, 0), (r * 0.64, r * 0.06), (r * 0.94, r * 0.38), (r * 1.02, r * 0.42), (r * 1.0, r * 0.46), (r * 0.90, r * 0.42), (r * 0.58, r * 0.10), (0, r * 0.07)]
    pende, d, tondo = 0.16, np.asarray(dove, float), gira((0, 0, 0), seme=c.a_caso(0, 6))
    co, se = math.cos(pende), math.sin(pende)

    def posa(p):
        q = tondo(p)
        su, fuori = q[:, 0] + r * 1.02, q[:, 2]
        return np.stack([muro * (su * se - fuori * co), q[:, 1] * -muro, su * co + fuori * se], 1) + d

    vaso(c, posa, pr, colore, smalto, 0.5, True, 34)


# ---------------------------------------------------------------- mensole

def mensole_casa(c):
    """Una famiglia di pescatori: sotto quello che si prende ogni giorno, sopra quello che si tiene da conto."""
    m = importlib.import_module("casa_pescatori")
    x, y0, muro = m.B - 0.115, 28.73, m.B - 0.012  # il filo di mezzo della mensola e dove comincia
    sotto, sopra = m.Z + 1.335, m.Z + 1.735
    scodelle(c, (x, y0 + 0.13, sotto), 5, 0.088, (COTTO, COTTO * 0.85, BRUNO_ * 1.4))
    scodelle(c, (x + 0.01, y0 + 0.325, sotto), 3, 0.072, (), legno=True)
    boccale(c, (x - 0.02, y0 + 0.50, sotto), 0.115, 0.044, GRIGIO, BRUNO_, 2.2)
    boccale(c, (x + 0.03, y0 + 0.625, sotto), 0.108, 0.042, COTTO, CREMA, 2.9)
    mestoli(c, (x, y0 + 1.03, sotto))
    orciolo(c, (x + 0.01, y0 + 1.20, sotto), 0.235, 0.066, BRUNO_, None, 2.4)
    piatto(c, (muro - 0.072, y0 + 0.17, sopra), 0.130, CREMA, 1, COTTO)
    piatto(c, (muro - 0.098, y0 + 0.33, sopra), 0.108, COTTO, 1, VERDE)
    olla(c, (x, y0 + 0.60, sopra), 0.185, 0.084, COTTO * 0.9, "tela", None, False)
    olla(c, (x + 0.01, y0 + 0.775, sopra), 0.125, 0.060, GRIGIO, "legno", None, False)
    caraffa(c, (x, y0 + 1.14, sopra), 0.255, 0.086, 0.050, COTTO, CREMA * 0.95, 2.3)


def mensole_locanda(c):
    """Sotto si mesce: boccali, caraffe, scodelle, taglieri. Sopra la scorta: fiaschi, vasi chiusi, il catino grande."""
    m = importlib.import_module("locanda_interno")
    x, y0, muro = m.A + 0.16, 56.95, m.A + 0.012
    sotto, sopra = m.Z + 1.656, m.Z + 2.216
    for i, (dx, y) in enumerate(((0.03, 0.14), (-0.06, 0.20), (0.05, 0.28), (-0.05, 0.35), (0.04, 0.43), (-0.055, 0.50))):
        boccale(c, (x + dx, y0 + y, sotto), c.a_caso(0.125, 0.140), 0.043, (GRIGIO, COTTO, GRIGIO)[i % 3], (BRUNO_, None, VERDE)[i % 3], c.a_caso(-0.9, 0.9), i in (2, 3, 5))
    scodelle(c, (x, y0 + 0.76, sotto), 7, 0.105, (COTTO, BRUNO_ * 1.3, COTTO * 0.9))
    scodelle(c, (x + 0.01, y0 + 0.99, sotto), 4, 0.088, (GRIGIO, COTTO * 0.8))
    caraffa(c, (x, y0 + 1.42, sotto), 0.30, 0.108, 0.064, GRIGIO * 1.05, BRUNO_, 0.7)
    caraffa(c, (x + 0.02, y0 + 1.67, sotto), 0.235, 0.080, 0.052, COTTO, None, -0.5)
    piatto(c, (muro + 0.095, y0 + 2.05, sotto), 0.168, COTTO, -1, CREMA)
    piatto(c, (muro + 0.130, y0 + 2.25, sotto), 0.140, BRUNO_ * 1.2, -1)
    piatto(c, (muro + 0.092, y0 + 2.49, sotto), 0.150, COTTO, -1, legno=True)
    mestoli(c, (x, y0 + 2.86, sotto), 0.175, 0.072)
    scodelle(c, (x, y0 + 3.10, sotto), 6, 0.098, (), legno=True)
    boccale(c, (x + 0.02, y0 + 3.58, sotto), 0.17, 0.056, GRIGIO * 0.9, None, 0.6)
    boccale(c, (x - 0.03, y0 + 3.74, sotto), 0.135, 0.044, COTTO, BRUNO_, -0.5)
    orciolo(c, (x, y0 + 3.92, sotto), 0.26, 0.074, CREMA * 0.9, VERDE, 0.4)

    olla(c, (x, y0 + 0.20, sopra), 0.33, 0.132, COTTO * 0.85, "legno", None, True, 1.4)
    olla(c, (x + 0.01, y0 + 0.47, sopra), 0.25, 0.106, GRIGIO, "tela", None, False)
    olla(c, (x - 0.01, y0 + 0.68, sopra), 0.19, 0.082, COTTO, "tela", CREMA, False)
    for i, y in enumerate((1.02, 1.22, 1.43)):
        fiasco(c, (x + (0.02, -0.03, 0.03)[i], y0 + y, sopra), (0.33, 0.30, 0.34)[i], (0.098, 0.088, 0.100)[i])
    catino(c, (muro + 0.13, y0 + 2.05, sopra), 0.195, COTTO, CREMA * 0.95, -1)
    orciolo(c, (x + 0.03, y0 + 2.40, sopra), 0.34, 0.100, BRUNO_, None, 0.9)
    olla(c, (x, y0 + 2.78, sopra), 0.21, 0.122, NERO * 1.5, "coccio", None, True, 1.2)
    caraffa(c, (x, y0 + 3.25, sopra), 0.36, 0.122, 0.070, COTTO, CREMA, 1.45, 2)
    olla(c, (x, y0 + 3.55, sopra), 0.155, 0.074, GRIGIO * 1.1, "legno", VERDE, False)
    olla(c, (x + 0.02, y0 + 3.73, sopra), 0.125, 0.062, COTTO, "tela", None, False)


STANZE = {  # oggetto, mensole, scatole delle brocche vecchie (misure di Blender, da X0 X1 Y0 Y1 Z0 Z1)
    "casa_pescatori": ("CasaArredo", mensole_casa, ((20.35, 20.70, 28.60, 30.35, 11.825, 12.21), (20.35, 20.70, 28.60, 30.35, 12.225, 12.60))),
    "locanda_interno": ("LocandaBanco", mensole_locanda, None),
}


# ---------------------------------------------------------------- nel modello finito

def corpi(p, f):
    _, unico = np.unique(np.round(p, 5), axis=0, return_inverse=True)
    unico = unico.reshape(-1)
    h = unico[f]
    a, b = np.r_[h[:, 0], h[:, 1]], np.r_[h[:, 1], h[:, 2]]
    n, di = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (unico.max() + 1,) * 2), directed=False)
    return n, di[unico]


def togli(file, oggetto, scelta):
    """Toglie i corpi per cui `scelta(materiale, basso, alto)` è vera; rende i loro ingombri (assi di Godot)."""
    g, corpo = tds.leggi(file)
    fogli = [tds.dati(g, corpo, i) for i in range(len(g["accessors"]))]
    via = []
    for nodo in g["nodes"]:
        if "mesh" not in nodo or not nodo["name"].startswith(oggetto):
            continue
        for pezzo in g["meshes"][nodo["mesh"]]["primitives"]:
            p, f = fogli[pezzo["attributes"]["POSITION"]], fogli[pezzo["indices"]].reshape(-1, 3).astype(int)
            n, di = corpi(p, f)
            basso, alto = np.full((n, 3), np.inf), np.full((n, 3), -np.inf)
            np.minimum.at(basso, di, p)
            np.maximum.at(alto, di, p)
            male = np.array([scelta(g["materials"][pezzo["material"]]["name"], a, b) for a, b in zip(basso, alto)])
            if not male.any():
                continue
            via += list(zip(basso[male], alto[male]))
            resta = np.flatnonzero(~male[di])
            nuovo = np.full(len(p), -1)
            nuovo[resta] = np.arange(len(resta))
            buone = ~male[di][f].any(1)
            print(nodo["name"], g["materials"][pezzo["material"]]["name"], "tolti", int(male.sum()), "corpi,", int((~buone).sum()), "triangoli")
            for i in pezzo["attributes"].values():
                fogli[i] = fogli[i][resta]
            fogli[pezzo["indices"]] = nuovo[f[buone]].astype(fogli[pezzo["indices"]].dtype).reshape(-1, 1)
    assert via, "non c'è niente da togliere: si parte dal modello con le brocche vecchie"
    tds.scrivi(file, g, fogli)
    return via


def texel_simile(foglio, dove, versi, uv, p, n, largo=0.13, strati=8):
    """Il texel della luce per ogni punto. Il più vicino e basta cadeva a volte dentro una brocca vecchia, e il piatto si macchiava."""
    im = bpy.data.images.load(str(foglio))
    w, h = im.size
    punti = np.empty(w * h * 4, "f4")
    im.pixels.foreach_get(punti)
    punti = punti.reshape(h, w, 4)[::-1, :, :3].reshape(strati, h // strati, w, 3)
    bpy.data.images.remove(im)
    x, y = (np.clip((uv * (w, h // strati)).astype(int), 0, (w - 1, h // strati - 1))).T
    luce = np.log(punti[:, y, x].transpose(1, 0, 2).reshape(len(uv), -1) + 1e-3)
    cielo = luce[:, :6].mean(1)
    buoni = cielo > np.median(cielo) - 1.6  # via le facce nascoste, che sono nere
    luce, dove, versi = luce[buoni], dove[buoni], versi[buoni]
    unici, torna = np.unique(np.c_[p, n].round(4), axis=0, return_inverse=True)
    albero, scelti = cKDTree(luce), []
    for q in np.array_split(unici, max(1, len(unici) // 500)):
        d = ((q[:, None, :3] - dove) ** 2).sum(-1)
        peso = np.exp(-d / (2 * largo * largo)) * np.clip(q[:, 3:] @ versi.T, 0, 1) ** 2 + 1e-9
        scelti.append(albero.query(peso @ luce / peso.sum(1, keepdims=True), workers=-1)[1])
    print("punti", len(unici), "texel fra cui scegliere", len(luce))
    return np.flatnonzero(buoni)[np.concatenate(scelti)][torna.ravel()]


def esporta(file, normali=True):
    bpy.ops.export_scene.gltf(filepath=file, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_tangents=False, export_normals=normali, export_materials="EXPORT")


def main(stanza):
    modulo = importlib.import_module(stanza)
    oggetto, mensole, scatole = STANZE[stanza]
    if scatole is None:
        scatole = [(modulo.A - 0.05, modulo.A + 0.40, 56.90, 61.10, modulo.Z + h, modulo.Z + h + 0.52) for h in (1.645, 2.205)]
    file, ombra = CARTELLA / f"{stanza}.glb", CARTELLA / f"{stanza}_ombra.glb"
    dove, versi, uv = luce_di(file)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Cantiere(900)
    mensole(c)
    modulo.raddrizza(c)
    o = c.finisci(oggetto)
    modulo.pesa_normali(o)
    modulo.sporca(o)
    me = o.data
    p, n = np.array([me.vertices[q.vertex_index].co[:] for q in me.loops]), np.array([q.vector[:] for q in me.corner_normals])
    s = np.array(scatole)
    print("ingombro", p.min(0).round(2), p.max(0).round(2), "triangoli", sum(len(q.vertices) - 2 for q in me.polygons))
    vicino = ((dove > s[:, ::2].min(0) - 0.5) & (dove < s[:, 1::2].max(0) + 0.5)).all(1)
    dove, versi, uv = dove[vicino], versi[vicino], uv[vicino]
    chi = texel_simile(CARTELLA / f"{stanza}_luce.hdr", dove, versi, uv, p, n)
    me.uv_layers.new(name="Luce").data.foreach_set("uv", np.stack([uv[chi, 0], 1 - uv[chi, 1]], 1).astype("f4").ravel())
    me.uv_layers.active_index = 0
    dentro = lambda a, b: any(q[0] < a[0] and b[0] < q[1] and q[2] < -b[2] and -a[2] < q[3] and q[4] < a[1] and b[1] < q[5] for q in scatole)
    with tempfile.TemporaryDirectory() as via:
        esporta(f"{via}/a.glb")
        tolti = togli(file, oggetto, lambda m, a, b: m == "coccio" and dentro(a, b))
        print(inn.innesta(file, f"{via}/a.glb", [oggetto], aggiungi=True))
        togli(ombra, "Ombra", lambda m, a, b: any((a > x - 0.015).all() and (b < y + 0.015).all() for x, y in tolti))
        pezzi = sagoma(o)
        nome = inn.leggi(ombra)[0]["materials"][0]["name"]
        bpy.data.objects.remove(o)
        with bpy.context.temp_override(active_object=pezzi[0], selected_editable_objects=pezzi):
            bpy.ops.object.join()
        pezzi[0].name = "Ombra"
        for strati in (pezzi[0].data.uv_layers, pezzi[0].data.color_attributes):
            for strato in list(strati):
                strati.remove(strato)
        pezzi[0].data.materials.clear()
        pezzi[0].data.materials.append(bpy.data.materials.new(nome))
        esporta(f"{via}/b.glb", False)
        print(inn.innesta(ombra, f"{via}/b.glb", ["Ombra"], aggiungi=True))


if __name__ == "__main__":
    main(sys.argv[1])
