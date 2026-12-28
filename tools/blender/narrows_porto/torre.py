"""La torre della luce: il fuoco che si vede dal mare, e sul fianco la scala che dice quanto è alta la marea.

    python3 torre.py USCITA.glb

Come funziona: nel pozzo della torre l'acqua entra dal basso e porta su e giù un barile. La sua fune passa sul
tamburo sotto il piano del fuoco ed esce dalla feritoia sopra la tavola: la freccia di bronzo scende quando la marea
sale. Chi tiene acceso il fuoco entra dalla porta verde, sale la scala dentro e arriva al piano da una botola.
Come si regge: ottagono di pietra che si stringe salendo, piantato sullo sperone; gli spigoli sono pietre
intere piegate, una lunga e una corta. Otto colonne agli spigoli portano l'architrave, e questo il tetto.
La tettoia sta tre metri sopra il braciere, con un lamierino sotto il colmo contro le scintille.

Misure in metri, sulla pianta di `pianta.py`. La fiamma e la luce le mette Godot (`light_tower.gd`).
"""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta  # noqa: E402
from gru_ruota import CANAPA, FERRO, QUERCIA, borchia  # noqa: E402
from pezzi_veri import Cantiere, corsi, onda, tinta_pietra  # noqa: E402

X, Y, RAGGIO, ALTO = pianta.TORRE
SUOLO = pianta.BANCHINA
PIEDE, SOGLIA, PIANO = 3.45, 5.6, 14.0  # da dove si vede il muro, la soglia della porta, il piano del fuoco
TAN = math.tan(math.pi / 8)
COLONNA, GRONDA, COLMO = 1.93, 16.02, 17.35  # distanza delle colonne dall'asse, e le quote del tetto
BRONZO = np.array([0.50, 0.43, 0.27])
MALTA = np.array([0.50, 0.46, 0.41])
# lati: 0 guarda la scala (est), 2 il paese, 4 il largo a ovest, 6 il mare; il 7 sta fra il mare e la gru
PORTA, MAREA = 0, 7
# aperture: lato, mezza larghezza, da che quota, a che quota
APERTURE = [(PORTA, 0.52, SOGLIA, 7.72), (PORTA, 0.15, 12.50, 13.02), (MAREA, 0.15, 12.50, 13.02), (2, 0.15, 11.02, 11.56),
            (2, 0.15, 8.92, 9.46), (5, 0.15, 11.02, 11.56), (5, 0.15, 8.92, 9.46), (4, 0.15, 12.50, 13.02), (3, 0.15, 7.0, 7.52)]
FISSE = [PIEDE, SOGLIA, 7.0, 7.52, 7.72, 8.06, 8.92, 9.46, 9.76, 11.02, 11.56, 11.86, 12.02, 12.50, 13.02, 13.32, 13.72]
FERMO = 0.93  # dove sta la freccia: 0 marea alta (giù), 1 bassa (su): nel porto l'acqua è bassa


def lama(z):
    """Distanza della faccia dall'asse a quella quota."""
    return RAGGIO - (np.asarray(z, float) - SOGLIA) * 0.6 / (PIANO - SOGLIA)


def su_lato(k, x, y, z, ap=None):
    """Un punto sul lato k: x lungo il lato (0 in mezzo), y dentro il muro."""
    a = k * math.pi / 4
    r = (lama(z) if ap is None else ap) - y
    return np.stack([X + math.cos(a) * r - math.sin(a) * x, Y + math.sin(a) * r + math.cos(a) * x, np.broadcast_to(z, np.shape(x))], 1)


def su_spigolo(k, t, y, z, ap=None):
    """Lo spigolo fra il lato k e il successivo: t negativo sul primo, positivo sul secondo."""
    m = ((lama(z) if ap is None else ap) - y) * TAN
    return np.where((t < 0)[:, None], su_lato(k, m + t, y, z, ap), su_lato(k + 1, -m + t, y, z, ap))


def pietra_dritta(c, k, a, b, z0, z1, tinta, muschio, fuori, ap=None, spesso=0.12, tondo=0.028):
    def porta(p):
        return su_lato(k, a + 0.006 + p[:, 0], p[:, 1] - fuori, z0 + 0.006 + p[:, 2], ap)
    pv.blocco(c, "pietra", (b - a - 0.012, spesso, z1 - z0 - 0.012), porta, tondo, 0.27, 0.005, 0.011, tinta, dentro=0.35, muschio=muschio, senza=((1, 1),))


def pietra_piegata(c, k, a, b, z0, z1, tinta, muschio, fuori, ap=None, spesso=0.12, tondo=0.030):
    def porta(p):
        return su_spigolo(k, -a + 0.006 + p[:, 0], p[:, 1] - fuori, z0 + 0.006 + p[:, 2], ap)
    pv.blocco(c, "pietra", (a + b - 0.012, spesso, z1 - z0 - 0.012), porta, tondo, 0.13, 0.005, 0.012, tinta, dentro=0.35, muschio=muschio, senza=((1, 1),))


def tempo(z):
    """Il sale e la pioggia: più scura in basso, dove il fumo e l'acqua colano dal piano, e sotto la fascia."""
    return 1.0 - 0.22 * math.exp(-(z - PIEDE) / 1.1) - 0.10 * math.exp(-(PIANO - z) / 0.5)


def fusto(c):
    quote = [PIEDE]
    for da, a in zip(FISSE[:-1], FISSE[1:]):
        quote += (da + corsi(c, a - da, 0.25, 0.36)[1:]).tolist() if a - da > 0.42 else [a]
    for j, (z0, z1) in enumerate(zip(quote[:-1], quote[1:])):
        zm = (z0 + z1) / 2
        fascia = abs(zm - 11.94) < 0.05
        mezzo = lama(zm) * TAN
        muschio = 0.75 * math.exp(-(zm - PIEDE) / 1.2) + 0.05
        orli = np.zeros((8, 2))
        for k in range(8):  # le pietre d'angolo: una lunga e una corta, incrociate
            lunga = (j + k) % 2
            a, b = c.a_caso(0.36, 0.48) if lunga else c.a_caso(0.17, 0.24), c.a_caso(0.17, 0.24) if lunga else c.a_caso(0.36, 0.48)
            pietra_piegata(c, k, a, b, z0, z1, tinta_pietra(c, 1.06) * tempo(zm), muschio * c.a_caso(0, 1), 0.055 if fascia else c.a_caso(0.006, 0.026))
            orli[k, 1], orli[(k + 1) % 8, 0] = mezzo - a, -mezzo + b
        for k in range(8):
            tagli = [orli[k]]
            for lato, m, da, a in APERTURE:
                if lato == k and da - 0.01 < zm < a + 0.01:
                    tagli = [(orli[k, 0], -m - 0.0), (m + 0.0, orli[k, 1])]
                elif lato == k and a < zm < a + 0.40 and z0 < a + 0.05:  # l'architrave, un pezzo solo
                    g = m + (0.26 if m > 0.3 else 0.17)
                    pietra_dritta(c, k, -g, g, z0, z1, tinta_pietra(c, 1.10) * tempo(zm), 0, 0.034)
                    tagli = [(orli[k, 0], -g), (g, orli[k, 1])]
            for s, fine in tagli:
                while fine - s > 0.05:
                    e = s + c.a_caso(0.30, 0.66)
                    e = fine if fine - e < 0.24 else e
                    pietra_dritta(c, k, s, e, z0, z1, tinta_pietra(c) * tempo(zm), muschio * c.a_caso(0, 1), 0.05 if fascia else c.a_caso(-0.006, 0.018))
                    s = e
    # la malta dietro le pietre, con i vuoti delle aperture
    for k in range(8):
        tacche = sorted({PIEDE, PIANO - 0.28} | {z for lato, _, da, a in APERTURE if lato == k for z in (da, a)})
        for z0, z1 in zip(tacche[:-1], tacche[1:]):
            vuoto = [m for lato, m, da, a in APERTURE if lato == k and da - 0.01 < (z0 + z1) / 2 < a + 0.01]
            pezzi = [(-1, -vuoto[0]), (vuoto[0], 1)] if vuoto else [(-1, 1)]
            for a, b in pezzi:
                x = np.array([a * (lama(z0) - 0.035) * TAN if abs(a) == 1 else a, b * (lama(z0) - 0.035) * TAN if abs(b) == 1 else b,
                              b * (lama(z1) - 0.035) * TAN if abs(b) == 1 else b, a * (lama(z1) - 0.035) * TAN if abs(a) == 1 else a])
                z = np.array([z0, z0, z1, z1])
                c.aggiungi("pietra", su_lato(k, x, 0.035, z), [[0, 1, 2, 3]], np.stack([x, z], 1)[None], MALTA * 0.95, False)
    for lato, m, da, a in APERTURE:
        if lato != PORTA or m < 0.3:
            nicchia(c, lato, m, da, a)


def nicchia(c, k, m, z0, z1, fondo=0.42, scuro=0.10):
    """Le guance e il buio di una feritoia: una scatola aperta verso fuori."""
    q = np.array([(-m, 0.02, z0), (m, 0.02, z0), (m, 0.02, z1), (-m, 0.02, z1), (-m, fondo, z0), (m, fondo, z0), (m, fondo, z1), (-m, fondo, z1)])
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]
    p = su_lato(k, q[:, 0], q[:, 1], q[:, 2])
    luce = np.r_[np.full(4, 0.62), np.full(4, scuro)][:, None] * np.array([1, 0.95, 0.88])
    uv = np.array([q[i][:, [0, 1]] + q[i][:, [2, 2]] for i in f])
    c.aggiungi("pietra", p, f, uv, luce, False)


def porta_verde(c):
    """Assi verdi su due traverse, bandelle di ferro, anello: rientra di una spanna fra le spalle di pietra."""
    m, alta, fondo = 0.52, 2.12, 0.27
    for s in (-1, 1):  # le spalle
        z = SOGLIA
        for h in (0.46, 0.62, 0.44, 0.60):
            usa = lambda p, s=s, z=z: su_lato(PORTA, s * (m + 0.004) + (p[:, 0] if s > 0 else p[:, 0] - 0.06), 0.02 + p[:, 1], z + 0.004 + p[:, 2])
            pv.blocco(c, "pietra", (0.06, fondo + 0.10, h - 0.008), usa, 0.016, 0.24, 0.003, 0.004, tinta_pietra(c, 0.98), dentro=0.3)
            z += h
    usa = lambda p: su_lato(PORTA, -m + p[:, 0], 0.03 + p[:, 1], SOGLIA + alta - 0.06 + p[:, 2])
    pv.blocco(c, "pietra", (2 * m, fondo + 0.10, 0.07), usa, 0.012, 0.3, 0.003, 0.004, (0.72, 0.68, 0.62), dentro=0.3)
    s, i = -m, 0
    while s < m - 0.01:
        e = min(s + c.a_caso(0.125, 0.175), m)
        e = m if m - e < 0.07 else e
        usa = lambda p, s=s: su_lato(PORTA, s + 0.003 + p[:, 0], fondo + p[:, 1], SOGLIA + 0.02 + p[:, 2])
        pv.blocco(c, "legno", (e - s - 0.006, 0.045, alta - 0.08), usa, 0.007, 0.35, 0.001, 0.003, pv.VERDE * c.a_caso(0.78, 1.02), fibra=2, dentro=0.35)
        s, i = e, i + 1
    for z in (SOGLIA + 0.38, SOGLIA + 1.62):
        usa = lambda p, z=z: su_lato(PORTA, -m + 0.02 + p[:, 0], fondo - 0.012 + p[:, 1], z + p[:, 2] * (1 - 0.35 * p[:, 0] / 0.86) + 0.010 * p[:, 0])
        pv.blocco(c, "ferro", (0.86, 0.014, 0.062), usa, 0.004, 0.2, 0.0005, 0.002, FERRO)
        for x in (-0.42, -0.22, 0.0, 0.22):
            borchia(c, su_lato(PORTA, np.array([x]), np.array([fondo - 0.013]), np.array([z + 0.03]))[0], (1, 0, 0), 0.016)
    dove = su_lato(PORTA, np.array([0.36]), np.array([fondo - 0.03]), np.array([SOGLIA + 1.02]))[0]
    pv.anello(c, np.zeros(3), 0.062, 0.009, lambda p: p[:, [2, 0, 1]] + dove - (0, 0, 0.055), "ferro", FERRO * 1.2, 16, 6)
    borchia(c, dove + (-0.015, 0, 0.01), (1, 0, 0), 0.026)


def scala(c):
    """Dodici gradini fra due muretti a gradoni, che seguono la salita."""
    x0, y, z, _, largo, n, alto, pedata = pianta.SCALE["Scala della torre"]
    h = alto / n
    for k in range(n):
        a, b = x0 - k * pedata, x0 - (k + 1) * pedata - 0.10
        if k == n - 1:
            b = X + RAGGIO - 0.34
        tagli = [y - largo / 2 - 0.05, y + c.a_caso(-0.45, 0.45), y + largo / 2 + 0.05]
        for y0, y1 in zip(tagli[:-1], tagli[1:]):
            usa = lambda p, b=b, y0=y0, k=k: np.stack([b + p[:, 0], y0 + 0.004 + p[:, 1], z + k * h + p[:, 2] + 0.002
                                                       - 0.012 * np.exp(-((y0 + p[:, 1] - y) / 0.34) ** 2) * (p[:, 2] > h * 0.5)], 1)
            pv.blocco(c, "pietra", (a - b + 0.015, y1 - y0 - 0.008, h - 0.002), usa, 0.020, 0.22, 0.002, 0.004, tinta_pietra(c, 0.97), dentro=0.32,
                      senza=((2, 0), (0, 0)), muschio=0.35 * c.a_caso(0, 1) * (1 - k / n))
    # i muretti: corsi piani, ognuno finisce due gradini più in là, con una lastra sopra ogni gradone
    for y0, y1 in ((y - 1.0, y - 0.8), (y + 0.8, y + 1.0)):
        for j in range(7):
            q0, q1 = SUOLO + j * 0.36 if j else SUOLO - 0.02, SUOLO + (j + 1) * 0.36
            da = x0 + 0.06 - max(0, j - 1) * 0.60
            fine = X + float(lama(max(q1, PIEDE))) + 0.02
            s = da
            while s - fine > 0.05:
                e = s - c.a_caso(0.32, 0.68)
                e = fine if e - fine < 0.24 else e
                sbalza = c.a_caso(0.0, 0.016)
                usa = lambda p, e=e, q0=q0, sb=sbalza, y0=y0: np.stack([e + 0.005 + p[:, 0], y0 - sb + p[:, 1] * (0.2 + 2 * sb) / 0.2, q0 + 0.005 + p[:, 2]], 1)
                pv.blocco(c, "pietra", (s - e - 0.010, 0.2, q1 - q0 - 0.010), usa, 0.028, 0.24, 0.004, 0.009,
                          tinta_pietra(c) * (1 - 0.25 * math.exp(-(q0 - SUOLO) / 0.4)), dentro=0.35, muschio=(0.5 * math.exp(-(q0 - SUOLO) / 0.6) + 0.1) * c.a_caso(0, 1))
                s = e
            # la copertina del tratto che resta scoperto
            coperto = da - 0.60 if 1 <= j < 6 else fine
            if j == 0:
                continue
            a = max(coperto, fine)
            usa = lambda p, a=a, q1=q1, y0=y0: np.stack([a - 0.03 + p[:, 0], y0 - 0.035 + p[:, 1], q1 - 0.004 + p[:, 2]], 1)
            if da - a > 0.1:
                pv.blocco(c, "pietra", (da - a + 0.06, 0.27, 0.075), usa, 0.022, 0.24, 0.004, 0.006, tinta_pietra(c, 1.05), dentro=0.2, muschio=0.35 * c.a_caso(0, 1))


def tavola_di_marea(c):
    """Tre assi inchiodate al muro con le tacche, la fune e la freccia di bronzo."""
    z0, z1, larga = 5.75, 11.62, 0.78
    k = MAREA
    for i in range(3):
        a = -larga / 2 + i * larga / 3
        giu = c.a_caso(-0.03, 0.03)
        usa = lambda p, a=a, giu=giu: su_lato(k, a + 0.004 + p[:, 0], -0.075 + p[:, 1], z0 + giu + p[:, 2])
        pv.blocco(c, "legno", (larga / 3 - 0.008, 0.05, z1 - z0), usa, 0.008, 0.42, 0.001, 0.003, QUERCIA * c.a_caso(1.0, 1.2), fibra=2, dentro=0.3)
    for z in (z0 + 0.35, 8.55, z1 - 0.35):  # i regoli che la tengono staccata dal muro, inchiodati
        for x in (-0.27, 0.0, 0.27):
            for q in (z,):
                borchia(c, su_lato(k, np.array([x]), np.array([-0.075]), np.array([q]))[0], (math.cos(k * math.pi / 4), math.sin(k * math.pi / 4), 0), 0.017)
    n = 18
    for i in range(n + 1):  # le tacche: lunga ogni tre, una spanna e mezzo l'una dall'altra
        z = z0 + 0.42 + i * (z1 - z0 - 0.84) / n
        lunga = 0.20 if i % 3 == 0 else 0.11
        usa = lambda p, z=z, l=lunga: su_lato(k, larga / 2 - 0.03 - l + p[:, 0], -0.079 + p[:, 1], z + p[:, 2])
        pv.blocco(c, "legno", (lunga, 0.008, 0.030), usa, 0.002, 0.3, 0.0, 0.0, (0.20, 0.15, 0.11), fibra=0, senza=((1, 1),))
    ferma = z0 + 0.62 + FERMO * (z1 - z0 - 1.5)
    zz = np.linspace(12.60, ferma + 0.12, 14)
    dy = np.where(zz > 12.3, 0.10, -0.115)
    pv.filo(c, su_lato(k, np.full(14, -0.05), dy, zz), 0.023, colore=CANAPA, k=6)
    for i in range(4):
        d = su_lato(k, np.array([-0.05]), np.array([-0.115]), np.array([ferma + 0.17 - i * 0.032]))[0]
        pv.anello(c, np.zeros(3), 0.033, 0.017, lambda p, d=d: p[:, [0, 2, 1]] * (1, -1, 1) + d, "corda", CANAPA * 0.95, 9, 5)
    # la freccia: traversa, asta e punta
    usa = lambda p: su_lato(k, -0.26 + p[:, 0], -0.125 + p[:, 1], ferma + p[:, 2])
    pv.blocco(c, "ferro", (0.42, 0.018, 0.05), usa, 0.004, 0.2, 0.0005, 0.001, BRONZO)
    usa = lambda p: su_lato(k, -0.05 + (p[:, 0] - 0.017) * (1 + 0.0 * p[:, 2]), -0.132 + p[:, 1], ferma - 0.36 + p[:, 2])
    pv.blocco(c, "ferro", (0.034, 0.022, 0.42), usa, 0.005, 0.2, 0.0005, 0.001, BRONZO * 1.05)
    punta = np.array([(-0.105, 0, ferma - 0.34), (-0.05, -0.022, ferma - 0.36), (0.005, 0, ferma - 0.34), (-0.05, 0, ferma - 0.56), (-0.05, 0.02, ferma - 0.36)])
    p = su_lato(k, punta[:, 0], punta[:, 1] - 0.122, punta[:, 2])
    f = [[0, 3, 1, 1], [1, 3, 2, 2], [2, 3, 4, 4], [4, 3, 0, 0]]
    for a, b, d in ((0, 3, 1), (1, 3, 2), (0, 1, 4), (1, 2, 4)):
        q = p[[a, b, d]]
        m = (q[0] + q[2]) / 2
        q = np.stack([q[0], q[1], q[2], m])
        c.aggiungi("ferro", q, [[0, 1, 2, 3]], np.array([[(0, 0), (0.1, 0.2), (0.2, 0), (0.1, 0)]]), BRONZO * 1.1, False)


def anello_ottagono(c, ap0, ap1, z0, z1, pezzo, chiara=1.0, muschio=0.2, sotto=False, sopra=True):
    """Un giro di lastre a filo dell'ottagono, con gli spigoli interi: da ap0 (dentro) ad ap1 (fuori)."""
    togli = (() if sotto else ((2, 0),)) + (() if sopra else ((2, 1),))
    m = ap1 * TAN
    for k in range(8):
        g = pezzo * c.a_caso(0.42, 0.55)
        usa = lambda p, k=k, g=g: su_spigolo(k, -g + 0.004 + p[:, 0], p[:, 1], z0 + p[:, 2], ap1)
        pv.blocco(c, "pietra", (2 * g - 0.008, ap1 - ap0, z1 - z0), usa, 0.024, 0.16, 0.003, 0.006, tinta_pietra(c, chiara), dentro=0.3, muschio=muschio * c.a_caso(0, 1), senza=togli)
        fine = m - g
        s = -fine
        while fine - s > 0.05:
            e = s + pezzo * c.a_caso(0.8, 1.2)
            e = fine if fine - e < pezzo * 0.5 else e
            usa = lambda p, k=k, s=s: su_lato(k, s + 0.004 + p[:, 0], p[:, 1], z0 + p[:, 2], ap1)
            pv.blocco(c, "pietra", (e - s - 0.008, ap1 - ap0, z1 - z0), usa, 0.024, 0.24, 0.003, 0.006, tinta_pietra(c, chiara), dentro=0.3, muschio=muschio * c.a_caso(0, 1), senza=togli)
            s = e


def lanterna(c):
    """Il piano del fuoco: cornice, lastre, otto colonne, architrave, braciere."""
    ap = float(lama(PIANO))
    anello_ottagono(c, ap - 0.4, ap + 0.075, PIANO - 0.29, PIANO - 0.15, 0.62, 1.05, sotto=True, sopra=False)
    anello_ottagono(c, ap - 0.52, ap + 0.15, PIANO - 0.15, PIANO, 0.72, 1.08, 0.35, sotto=True)
    # lastre del piano, che pendono appena verso fuori, e la botola di chi sale
    for i in range(7):
        a = -1.76 + i * 0.503
        for b in np.arange(-1.76, 1.7, 0.70):
            m = np.array([a + 0.25, b + 0.35])
            if abs(m).max() > 1.76 or abs(m).sum() > 2.42 or (m[0] < -0.55 and abs(m[1]) < 0.45):
                continue
            pv.blocco(c, "pietra", (0.495, 0.692, 0.10), (X + a, Y + b, PIANO - 0.105 - c.a_caso(0, 0.006)), 0.016, 0.3, 0.002, 0.004, tinta_pietra(c, 0.82), dentro=0.3, senza=((2, 0),))
    t = np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8
    letto = np.r_[np.stack([X + np.cos(t) * 2.2, Y + np.sin(t) * 2.2, np.full(8, PIANO - 0.03)], 1), [(X, Y, PIANO - 0.03)]]
    f = np.array([[i, (i + 1) % 8, 8, 8] for i in range(8)])
    f = np.array([[i, (i + 1) % 8, (i + 2) % 8, 8] for i in range(0, 8, 2)])
    c.aggiungi("pietra", letto, f, letto[f][:, :, :2], MALTA * 0.7, False)
    for i in range(5):
        gr.legno((X - 1.70, Y - 0.36 + i * 0.18, PIANO + 0.002), (X - 0.76, Y - 0.36 + i * 0.18, PIANO + 0.002), 0.172, 0.045, c, 0.9)
    for dx in (-1.55, -0.92):
        gr.legno((X + dx, Y - 0.42, PIANO + 0.036), (X + dx, Y + 0.42, PIANO + 0.036), 0.08, 0.03, c, 0.8)
    pv.anello(c, np.zeros(3), 0.06, 0.009, lambda p: p + (X - 1.24, Y, PIANO + 0.036), "ferro", FERRO, 14, 5)
    # le colonne: zoccolo, fusto smussato, capitello
    for k in range(8):
        a = (k + 0.5) * math.pi / 4
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

        def in_piedi(p, larga, z, sbanda=0.0):
            u, v = p[:, 0] - larga / 2, p[:, 1] - larga / 2
            q = (d * (COLONNA + 0.15)) + u[:, None] * n + v[:, None] * -d
            return np.stack([X + q[:, 0], Y + q[:, 1], z + p[:, 2]], 1)

        quote = [(0.40, 0.0, 0.17), (0.29, 0.17, 0.62), (0.29, 0.62, 1.10), (0.29, 1.10, 1.52), (0.38, 1.52, 1.68)]
        for larga, z0, z1 in quote:
            pv.blocco(c, "pietra", (larga, larga, z1 - z0 - 0.006), lambda p, l=larga, z0=z0, f=in_piedi: f(p, l, PIANO + z0), 0.035 if larga < 0.3 else 0.022, 0.2, 0.004, 0.007,
                      tinta_pietra(c, 1.04), dentro=0.25)
    anello_ottagono(c, 1.70, 2.12, PIANO + 1.68, GRONDA - 0.10, 1.75, 1.02, 0.1, sotto=True)
    # il braciere: un pilastrino, tre piedi di ferro, la gabbia e la brace
    for z0, z1, l in ((0.0, 0.14, 0.86), (0.14, 0.34, 0.68)):
        pv.blocco(c, "pietra", (l, l, z1 - z0), (X - l / 2, Y - l / 2, PIANO + z0), 0.03, 0.2, 0.004, 0.008, tinta_pietra(c, 0.62), dentro=0.3)
    centro = lambda p: p + (X, Y, PIANO)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.4
        e = np.array([math.cos(a), math.sin(a), 0])
        pv.filo(c, [np.array([X, Y, PIANO + 0.34]) + e * 0.30, np.array([X, Y, PIANO + 0.52]) + e * 0.20, np.array([X, Y, PIANO + 0.72]) + e * 0.30], 0.020, "ferro", FERRO, 6)
    pv.tornito(c, [(0.0, 0.58), (0.25, 0.60), (0.375, 0.70), (0.36, 0.70), (0.24, 0.62), (0.0, 0.60)], centro, "ferro", FERRO * 0.8, 24)
    for r, z in ((0.40, 0.80), (0.46, 0.94), (0.50, 1.06)):
        pv.anello(c, np.zeros(3), r, 0.013, lambda p, z=z: p + (X, Y, PIANO + z), "ferro", FERRO * 0.95, 28, 5)
    for i in range(16):
        a = i * math.pi / 8
        e = np.array([math.cos(a), math.sin(a), 0])
        pv.filo(c, [np.array([X, Y, PIANO + 0.68]) + e * 0.35, np.array([X, Y, PIANO + 0.90]) + e * 0.445, np.array([X, Y, PIANO + 1.10]) + e * 0.52], 0.011, "ferro", FERRO, 5)
    for i in range(16):  # i ceppi, carbone fuori: la brace la accende Godot
        a, r = c.a_caso(0, 6.28), c.a_caso(0.0, 0.20)
        g, q = c.a_caso(0, 6.28), np.array([X + math.cos(a) * r, Y + math.sin(a) * r, PIANO + 0.74 + i * 0.016])
        v = np.array([math.cos(g), math.sin(g), c.a_caso(-0.3, 0.3)]) * c.a_caso(0.14, 0.24)
        gr.legno(q - v, q + v, 0.075, 0.07, c, 0.20, passo=0.2, tondo=0.018)


def tetto(c):
    """Otto falde d'ardesia sulla loro orditura; gli spigoli coperti da canali di bronzo battuto, e in cima la palla."""
    ap0, z0, z1 = 2.52, GRONDA - 0.02, COLMO
    lungo = math.hypot(ap0, z1 - z0)
    su = np.array([-ap0, z1 - z0]) / lungo
    fuori = np.array([su[1], -su[0]])
    esposta = 0.225
    for k in range(8):
        for i in range(int(math.ceil(lungo / esposta))):
            s = -0.05 + i * esposta
            mezzo0 = (ap0 - max(s, 0) * ap0 / lungo) * TAN
            if mezzo0 < 0.07:
                break
            h = min(esposta * 1.9, lungo - s + 0.02)
            x = -mezzo0 - c.a_caso(0, 0.2)
            while x < mezzo0:
                w = c.a_caso(0.20, 0.36)
                a, b = max(x, -mezzo0), min(x + w, mezzo0)
                x += w
                if b - a < 0.05:
                    continue
                corto, alza, gira = c.a_caso(-0.012, 0.025), c.a_caso(0.0, 0.008), c.a_caso(-0.025, 0.025)

                def porta(p, k=k, a=a, s=s, h=h, corto=corto, alza=alza, gira=gira):
                    v = s + corto + p[:, 1] + (p[:, 0] - 0.12) * gira
                    q = p[:, 2] + 0.032 * (1 - p[:, 1] / h) + alza
                    r, z = ap0 + su[0] * v + fuori[0] * q, z0 + su[1] * v + fuori[1] * q
                    m = np.maximum(ap0 + su[0] * v, 0.0) * TAN
                    return su_lato(k, np.clip(a + p[:, 0], -m, m), np.zeros(len(p)), z, r)

                tinta = np.ones(3) * c.a_caso(0.70, 1.18) * np.array([c.a_caso(0.95, 1.08), 1, c.a_caso(0.92, 1.05)])
                if c.caso.random() < 0.14:
                    tinta = tinta * (1.14, 1.03, 0.78)
                pv.blocco(c, "ardesia", (b - a - 0.006, h, 0.022 * c.a_caso(0.8, 1.3)), porta, 0.007, 0.24, 0.003, 0.003, tinta, senza=((2, 0), (1, 1)), dentro=0.15)
        # il tavolato sotto, che si vede da chi sta al fuoco e dalla banchina
        for i in range(6):
            s0, s1 = lungo * i / 6 * 0.99, lungo * (i + 1) / 6 * 0.99
            r = np.array([ap0 + su[0] * s for s in (s0, s0, s1, s1)])
            z = np.array([z0 + su[1] * s for s in (s0, s0, s1, s1)]) - 0.004
            x = np.array([-1, 1, 1, -1]) * r * TAN
            uv = np.stack([np.array([s0, s0, s1, s1]), x], 1)[None]
            c.aggiungi("legno", su_lato(k, x, np.zeros(4), z, r)[::-1], [[0, 1, 2, 3]], uv[:, ::-1] + c.caso.random(2), QUERCIA * c.a_caso(0.45, 0.6), False)
        # il puntone sotto lo spigolo, dalla gronda al colmo, e il canale di bronzo sopra
        a = (k + 0.5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0]) / math.cos(math.pi / 8)
        basso, cima = np.array([X, Y, z0]) + d * ap0, np.array([X, Y, z1])
        v = (cima - basso) / np.linalg.norm(cima - basso)
        gr.legno(basso + v * 0.03 - (0, 0, 0.075), cima - v * 0.10 - (0, 0, 0.075), 0.09, 0.12, c, 0.85)
        punti = [basso - v * 0.05 + v * t + (0, 0, 0.062) for t in np.linspace(0, np.linalg.norm(cima - basso) - 0.05, 9)]
        pv.filo(c, punti, 0.036, "ferro", np.array([0.36, 0.38, 0.30]) * c.a_caso(0.85, 1.1), 7)
        # la tavola di gronda
        r = ap0 - 0.02
        p0, p1 = su_lato(k, np.array([-r * TAN, r * TAN]), np.zeros(2), np.full(2, z0 - 0.045), r)
        gr.legno(p0, p1, 0.035, 0.11, c, 0.9, passo=0.7)
    centro = lambda p: p + (X, Y, 0)
    pv.tornito(c, [(0.0, z1 - 0.50), (0.62, z1 - 0.44), (0.62, z1 - 0.43), (0.0, z1 - 0.47)], centro, "ferro", FERRO * 0.7, 24)  # il lamierino contro le scintille
    pv.tornito(c, [(0.24, z1 - 0.06), (0.20, z1 + 0.06), (0.085, z1 + 0.13), (0.07, z1 + 0.24), (0.11, z1 + 0.27), (0.07, z1 + 0.30), (0.12, z1 + 0.34), (0.175, z1 + 0.43),
                   (0.185, z1 + 0.50), (0.15, z1 + 0.60), (0.07, z1 + 0.67), (0.03, z1 + 0.74), (0.0, z1 + 0.80)], centro, "ferro", BRONZO, 24)


def sperone(c, giri=232, file=84):
    """La roccia su cui sta: scaglie inclinate, spaccate, più larghe in basso; nera e verde dove arriva il mare."""
    z = np.linspace(-1.55, 6.25, file)
    a = np.linspace(0, 2 * math.pi, giri + 1)[:-1]
    aa, zz = np.meshgrid(a, z)
    aa, zz = aa.ravel(), zz.ravel()
    base = RAGGIO + 1.6 - 1.3 * np.clip((zz + 1.5) / 7.1, 0, 1)
    caso = np.random.default_rng(5)
    r = base.copy()
    crepa = np.zeros(len(r))
    for quanti, forza, giro, seme in ((64, 0.34, 1.05, 1), (520, 0.10, 0.36, 2), (2600, 0.030, 0.15, 3)):
        # ogni masso è una faccia piana appena bombata: si vede sempre la più sporgente, e fra due resta lo spacco
        ca, cz = caso.uniform(0, 2 * math.pi, quanti), caso.uniform(-1.9, 6.7, quanti)
        fuori, piega = caso.uniform(-1, 1, quanti), caso.normal(0, 0.85, (quanti, 2))
        storto = onda(np.stack([np.cos(aa) * 4, np.sin(aa) * 4, zz], 1), seme + 20, 1.6) * 0.12
        u = ((aa[:, None] - ca + math.pi) % (2 * math.pi) - math.pi) * 3.9 + storto[:, None]
        v = zz[:, None] - cz
        s, t = (u * 0.80 + v * 0.60) / giro * 1.7, (-u * 0.60 + v * 0.80) / giro * 0.75  # gli strati salgono di sbieco
        alte = fuori * 0.55 + piega[:, 0] * s + piega[:, 1] * t - 0.42 * (s * s + t * t)
        due = np.sort(alte, 1)[:, -2:]
        r += forza * (np.clip(due[:, 1], -1.6, 1.6) - 0.25)
        spacco = np.exp(-(due[:, 1] - due[:, 0]) / 0.16)
        r -= forza * 0.30 * spacco
        crepa = np.maximum(crepa, spacco * (0.95 if quanti < 100 else 0.6 if quanti < 1000 else 0.35))
    p3 = np.stack([np.cos(aa) * r, np.sin(aa) * r, zz], 1)
    r += onda(p3, 31, 0.5) * 0.012
    cima = np.clip((zz - 5.1 - onda(p3, 33, 3.0) * 0.5) / 0.5, 0, 1)  # in alto rientra e lascia vedere il muro
    r = np.where(zz < 4.5, np.maximum(r, lama(zz) / math.cos(math.pi / 8) + 0.04), r)
    r = r * (1 - cima) + (RAGGIO - 0.35) * cima
    # davanti alla scala la roccia sta sotto i gradini
    davanti = np.exp(-(np.minimum(aa, 2 * math.pi - aa) / 0.30) ** 4)
    r = r * (1 - davanti) + np.minimum(r, np.where(zz > SUOLO - 0.1, RAGGIO - 0.3, r)) * davanti
    for _ in range(2 if giri > 150 else 0):  # gli spacchi seguono la roccia, non i quadretti della maglia
        q = r.reshape(file, giri)
        q = (np.roll(q, 1, 1) + 2 * q + np.roll(q, -1, 1)) / 4
        r = (np.r_[q[:1], q[:-1]] + 2 * q + np.r_[q[1:], q[-1:]]).ravel() / 4
    p = np.stack([X + np.cos(aa) * r, Y + np.sin(aa) * r, zz], 1)
    f = np.array([[j * giri + i, j * giri + (i + 1) % giri, (j + 1) * giri + (i + 1) % giri, (j + 1) * giri + i] for j in range(file - 1) for i in range(giri)])
    uv = np.stack([aa * 3.9, zz * 1.05], 1)[f]
    uv[:, :, 0] = np.where((f % giri == 0) & (np.arange(4)[None] % 3 != 0), 2 * math.pi * 3.9, uv[:, :, 0])
    tinta = np.array([0.62, 0.58, 0.53]) * (1 + 0.16 * onda(p, 41, 1.7))[:, None] * (1 - 0.62 * crepa)[:, None]
    ocra = np.clip(onda(p, 42, 0.9) - 0.25, 0, 1)[:, None] * np.clip((zz - 1.6) / 1.5, 0, 1)[:, None] * 0.55
    tinta = tinta * (1 - ocra) + np.array([0.60, 0.50, 0.26]) * ocra
    verde = np.clip(onda(p, 43, 1.1) * 0.7 + 0.35 + crepa * 0.4, 0, 0.8)[:, None] * np.clip((zz - 2.2) / 1.2, 0, 1)[:, None]
    tinta = tinta * (1 - verde) + np.array([0.34, 0.37, 0.17]) * verde
    marea = np.clip((1.9 + onda(p, 44, 1.4) * 0.35 - zz) / 0.6, 0, 1)[:, None]
    tinta = tinta * (1 - marea) + np.array([0.20, 0.215, 0.165]) * (1 - 0.4 * crepa)[:, None] * marea
    c.aggiungi("pietra", p, f, uv, tinta)


def muro_tutto(c):
    fusto(c)
    porta_verde(c)
    tavola_di_marea(c)


def tutto(prefisso, conti):
    for i, (nome, fai) in enumerate((("TorreMuro", muro_tutto), ("TorreScala", scala), ("TorreFuoco", lanterna), ("TorreTetto", tetto))):
        c = Cantiere(900 + i)
        fai(c)
        o = c.finisci(prefisso + nome)
        conti[prefisso + nome] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    c = Cantiere(920)
    sperone(c) if not prefisso else sperone(c, 96, 32)
    o = c.finisci(prefisso + "TorreRoccia", 32)
    conti[prefisso + "TorreRoccia"] = sum(len(p.vertices) - 2 for p in o.data.polygons)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    conti = {}
    tutto("", conti)
    gr.alla_buona()
    tutto("Lontano_", conti)
    gr.alla_buona(vero=True)
    print(json.dumps(conti), "vicino", sum(v for k, v in conti.items() if not k.startswith("Lontano")), "lontano", sum(v for k, v in conti.items() if k.startswith("Lontano")))


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
