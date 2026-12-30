"""Arredo della cantina sul mare: la barca all'ormeggio, le bitte, le botti, il sale, le casse, il banco, lo scaffale, i remi, le lanterne.

    python3 cantina.py CARTELLA_GLB

Scrive cantina.glb. Gli ingombri sono quelli dei pezzi grigi scritti da `cantina()` in zone.py, che restano a fermare Wren.

A cosa serve ogni cosa: la merce arriva dal mare in barca, si lega alle bitte, si sale dai gradini della vasca, si conta sul banco
sotto la lanterna e va su col montacarichi. Quello che aspetta sta sollevato da terra, perche' il pavimento e' bagnato: le botti sulle
travi, il sale sull'assito, la roba della locanda sullo scaffale nell'angolo piu' lontano dall'acqua. I remi stanno accanto alla bocca,
dove si prendono uscendo. Fra la bocca, i gradini e il montacarichi il passo resta libero.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import barche  # noqa: E402
import orti  # noqa: E402
import pezzi_interni as pi  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from corderia import BRUNO, CENERE, ORO, PECE, corda, costruisci, giri, griglia, trave  # noqa: E402
from gru_ruota import FERRO  # noqa: E402
from lanterne import lanterna  # noqa: E402
from rupe_strati import sfuma  # noqa: E402

SALA, VOLTA = 0.8, 10.4
MARE = -0.3
BARCA = barche.Scafo(4.15, 0.84, -0.50, 0.60, 0.16, 0.20, 0.60)
BARCA_QUI = (5.85, 56.2)  # prua verso la bocca
BITTE = ((9.5, 54.9), (9.5, 57.7))
LUMI = ((5.6, 52.6, 3.4), (12.6, 58.6, 3.6), (8.7, 62.8, 3.4), (20.6, 61.5, 3.4))
UMIDO = np.array([0.80, 0.78, 0.76])


def di_casa(fai):
    """I vasi e il secchio degli interni hanno materiali delle stanze: qui prendono quelli che il porto carica gia'."""
    def fatto(c):
        fai(c)
        for loro, nostro in (("coccio", "calce"), ("tavole", "legno")):
            c.parti[nostro] += [(p, f, uv, np.asarray(col), l) for p, f, uv, col, l in c.parti.get(loro, [])]
            c.parti[loro] = []
    return fatto


def posato(x, y, z, gira=0.0):
    co, se = math.cos(gira), math.sin(gira)
    return lambda p: np.stack([x + p[:, 0] * co - p[:, 1] * se, y + p[:, 0] * se + p[:, 1] * co, z + p[:, 2]], 1)


def in_acqua(p):
    """Da poppa a prua verso la bocca (ponente), appena girata dalla corrente."""
    a = 0.045
    x, y = -p[:, 1], p[:, 0]
    return np.stack([BARCA_QUI[0] + x * math.cos(a) - y * math.sin(a), BARCA_QUI[1] + x * math.sin(a) + y * math.cos(a), p[:, 2]], 1)


def barca(c):
    vicino = not orti.LONTANO
    s = BARCA
    barche.scafo(c, s, 7, np.linspace(0.10, 0.90, 11), 0.022, vicino, 0.085)
    barche.paiolato(c, s, -0.17, -1.35, 1.35, 5, vicino, 0.42)
    for y in (-1.35, -0.45, 0.85):
        barche.banco(c, s, y, 0.0 if abs(y) < 1 else 0.05, 0.20, vicino)
    for lato, y0 in ((-1, -1.35), (1, -1.2)):
        barche.remo(c, np.array([lato * 0.24, y0, 0.055]), np.array([lato * 0.34, y0 + 2.45, 0.075]), vicino)
    if vicino:
        barche.matassa(c, (0.05, 1.12, -0.168), 0.15, 5, 0.011)
    # quello che ha appena portato: due sacchi di sale fra i banchi
    sacco(c, (0.0, 0.22, -0.165), 0.1, (0.62, 0.40, 0.20))
    sacco(c, (0.03, -0.90, -0.165), 1.45, (0.58, 0.40, 0.20))
    barche.posa(c, in_acqua)


def sacco(c, dove, gira, misure, storto=0.0):
    """Un sacco pieno di sale, coricato: si schiaccia dove poggia, tira le pieghe verso la bocca legata."""
    lungo, largo, alto = misure
    n, m = (10, 8) if orti.LONTANO else (44, 40)
    seme = int(c.caso.integers(1 << 20))
    t = np.linspace(0, 1, m)
    a = np.linspace(0, 2 * math.pi, n + 1)
    A, T = np.meshgrid(a, t, indexing="ij")
    pieno = np.clip(1 - np.abs(2 * T - 1) ** 3.4, 0, 1) ** 0.5
    collo = sfuma(T, 0.86, 0.95)
    pieno = np.maximum(pieno * (1 - collo) + 0.16 * collo, 0.02 * (T < 0.5))
    pieghe = 1 + 0.05 * np.sin(A * 9 + seme) * sfuma(np.abs(T - 0.45), 0.2, 0.45) + 0.07 * np.sin(A * 13) * collo
    co, se = np.cos(A), np.sin(A)
    y = np.sign(co) * np.abs(co) ** 0.8 * largo / 2 * pieno * pieghe
    z = np.sign(se) * np.abs(se) ** 0.85 * alto / 2 * pieno * pieghe
    z = np.maximum(z, -alto * 0.40) + alto * 0.40 - 0.02 * collo
    x = (T - 0.5) * lungo
    p = np.stack([x, y, z], -1)
    q = p.reshape(-1, 3)
    if not orti.LONTANO:
        fuori = np.stack([0 * x, co, np.maximum(se, 0)], -1).reshape(-1, 3)
        bozza = 0.011 * pv.onda(q, seme, 0.30) + 0.0045 * pv.onda(q, seme + 1, 0.09)
        q = q + fuori * bozza[:, None]
    q[:, 2] += storto * (q[:, 0] / lungo) ** 2
    tinta = np.array([0.80, 0.74, 0.64]) * c.a_caso(0.86, 1.10)
    sporco = 1 - 0.30 * (1 - sfuma(q[:, 2], 0.0, alto * 0.45)) + 0.06 * pv.onda(q, seme + 2, 0.35)
    uv = np.stack([A * (largo + alto) / 4, T * lungo], -1) + c.caso.random(2)
    posa = posato(*dove, gira)
    griglia(c, "tela_sacco", posa(q).reshape(p.shape)[:-1], uv, (tinta * sporco[:, None]).reshape(p.shape)[:-1], True)
    bocca = posa(np.array([[0.415 * lungo, 0, alto * 0.40]]))[0]
    giri(c, bocca, (math.cos(gira), math.sin(gira), 0), largo * 0.075, 0.006, 4, CENERE)


def approdo(c):
    """Due bitte di quercia incastrate nella roccia, consumate dove scorre la cima; una cima tiene la barca, l'altra aspetta."""
    for i, (x, y) in enumerate(BITTE):
        r = 0.14
        profilo = [(r * 1.02, -0.05), (r, 0.10), (r * 0.90, 0.24), (r * 0.86, 0.34), (r * 0.94, 0.44), (r * 1.06, 0.48), (r * 1.08, 0.56), (r * 0.94, 0.60), (0.0, 0.605)]
        tinte = np.array([PECE * 1.1, PECE * 1.3, BRUNO * 0.9, BRUNO * 1.08, BRUNO * 0.9, BRUNO * 0.85, BRUNO * 0.8, BRUNO * 0.75, BRUNO * 0.7])
        pv.tornito(c, profilo, posato(x, y, SALA), "legno", BRUNO, 28, tinte)
        pv.tornito(c, [(r * 1.085, 0.50), (r * 1.10, 0.505), (r * 1.10, 0.535), (r * 1.085, 0.54)], posato(x, y, SALA), "ferro", FERRO, 28)
        giri(c, (x, y, SALA + 0.31), (0, 0, 1), r * 0.88, 0.014, 4 if i == 0 else 3, ORO if i else CENERE)
    # dalla bitta di levante alla poppa: molle, perche' la barca sale e scende col mare
    capo = in_acqua(np.array([[0.0, -2.12, 0.20]]))[0]
    for x, y in (BITTE[0], BITTE[1]):
        da = np.array([x - 0.13, y + (0.05 if y < 56 else -0.05), SALA + 0.30])
        u = np.linspace(0, 1, 26)[:, None]
        p = da + (capo - da) * u
        p[:, 2] -= 0.16 * 4 * (u * (1 - u))[:, 0]
        p[:, 2] = np.where(p[:, 0] > 8.95, np.maximum(p[:, 2], SALA + 0.03), p[:, 2])
        for _ in range(3):
            p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        corda(c, p, 0.013, CENERE)


def botti(c):
    """Cinque botti in piedi: due sulle travi, che respirano da sotto, tre da rimandare su. Vino e acquavite della locanda."""
    for y in (63.74, 64.26):
        trave(c, (9.95, y, SALA + 0.06), (12.55, y, SALA + 0.06), 0.16, 0.12, PECE * 1.5, materiale="legno", spacchi=1)
    for i, (x, y) in enumerate(((10.5, 64), (12, 64), (18.4, 63.6), (19.8, 57.2), (19.8, 58.6))):
        su = 0.12 if i < 2 else 0.0
        pv.botte(c, posato(x, y, SALA + su, c.a_caso(0, 6)), 0.5, 1.05 - su, 20)
        if not orti.LONTANO:  # il cocchiume, col suo straccio
            pv.tornito(c, [(0.034, 1.0 - su), (0.030, 1.035 - su), (0.0, 1.04 - su)], posato(x + 0.12, y - 0.10, SALA + su), "legno", BRUNO * 1.15, 14)


def sale(c):
    """Il sale per il pesce: sacchi incrociati su un assito, mai per terra."""
    x0, x1, y0, y1 = 15.0, 17.2, 52.3, 53.4
    for y in (y0 + 0.12, (y0 + y1) / 2, y1 - 0.12):
        trave(c, (x0, y, SALA + 0.05), (x1, y, SALA + 0.05), 0.09, 0.10, PECE * 1.4, materiale="legno", spacchi=1)
    for i in range(9):
        a = x0 + (x1 - x0) * i / 9
        pv.blocco(c, "legno", ((x1 - x0) / 9 - 0.03, y1 - y0, 0.028), (a + 0.015, y0, SALA + 0.10), 0.005, 0.3, 0.001, 0.003, BRUNO * c.a_caso(0.80, 1.12), fibra=1)
    z = SALA + 0.128
    for i, x in enumerate((15.29, 15.83, 16.37, 16.91)):
        sacco(c, (x, 52.84, z), math.pi / 2 + c.a_caso(-0.07, 0.07), (0.98, 0.54, 0.27))
    for i, (x, y) in enumerate(((15.62, 52.62), (15.60, 53.10), (16.66, 52.64))):
        sacco(c, (x, y, z + 0.235), c.a_caso(-0.09, 0.09) + (math.pi if i == 1 else 0), (0.98, 0.50, 0.26))
    sacco(c, (15.66, 52.86, z + 0.455), 0.16, (0.96, 0.52, 0.25))


def cassa(c, x, y, z, misure, gira, colore, corde=True):
    """Una cassa da carico: assi sui fianchi, due regoli per lato, coperchio inchiodato, maniglie di corda."""
    lx, ly, lz = misure
    posa = posato(x, y, z, gira)
    sp = 0.022
    for lato in (-1, 1):
        for i in range(4):
            h = lz / 4
            pv.blocco(c, "legno", (lx, sp, h - 0.005), lambda p, i=i, h=h, lato=lato: posa(p + (-lx / 2, lato * (ly / 2 - sp / 2) - sp / 2, i * h + 0.003)), 0.004, 0.3, 0.001, 0.002, colore * c.a_caso(0.84, 1.12), fibra=0)
            pv.blocco(c, "legno", (sp, ly - 2 * sp, h - 0.005), lambda p, i=i, h=h, lato=lato: posa(p + (lato * (lx / 2 - sp / 2) - sp / 2, -ly / 2 + sp, i * h + 0.003)), 0.004, 0.3, 0.001, 0.002, colore * c.a_caso(0.84, 1.12), fibra=1)
        for u in (-lx * 0.36, lx * 0.36):
            pv.blocco(c, "legno", (0.075, 0.020, lz - 0.01), lambda p, u=u, lato=lato: posa(p + (u - 0.0375, lato * (ly / 2 + 0.010) - 0.010, 0.005)), 0.004, 0.3, 0.001, 0.002, colore * 0.82, fibra=2)
            for q in ((0.12, 0.38, 0.62, 0.88) if not orti.LONTANO else ()):
                pi.chiodo(c, posa(np.array([[u, lato * (ly / 2 + 0.021), lz * q]]))[0], (-math.sin(gira) * lato, math.cos(gira) * lato, 0), 0.007)
        if corde:
            t = np.linspace(0, math.pi, 12)
            arco = np.stack([np.full(12, lato * (lx / 2 + 0.012)) + lato * 0.035 * np.sin(t), 0.11 * np.cos(t), lz * 0.72 - 0.085 * np.sin(t)], 1)
            corda(c, posa(arco), 0.009, CENERE)
    n = 4
    for i in range(n):
        w = (ly + 0.03) / n
        pv.blocco(c, "legno", (lx + 0.03, w - 0.004, 0.024), lambda p, i=i, w=w: posa(p + (-lx / 2 - 0.015, -ly / 2 - 0.015 + i * w, lz)), 0.004, 0.3, 0.001, 0.003, colore * c.a_caso(0.88, 1.14), fibra=0)


def casse(c):
    """Casse gia' chiuse, da mandare su: due regoli sotto le tengono dal bagnato."""
    for y in (63.75, 64.35):
        trave(c, (13.15, y, SALA + 0.04), (15.05, y, SALA + 0.04), 0.09, 0.08, PECE * 1.4, materiale="legno", spacchi=1)
    cassa(c, 13.62, 64.05, SALA + 0.08, (0.86, 0.72, 0.56), 0.03, BRUNO)
    cassa(c, 14.58, 64.07, SALA + 0.08, (0.84, 0.70, 0.52), -0.05, BRUNO * (0.86, 0.88, 0.90))
    cassa(c, 13.70, 64.02, SALA + 0.665, (0.70, 0.54, 0.40), 0.20, BRUNO * (1.10, 1.02, 0.92))


def lavoro(c):
    """Il banco dove si conta la merce appena sbarcata: una cesta di pesce, una vuota, una ciotola di sale, il secchio."""
    x0, y0, lungo, largo, alto = 12.9, 58.75, 1.7, 0.75, 0.88
    pv.banco(c, posato(x0, y0, SALA), lungo, largo, alto)
    piena = posato(x0 + 0.42, y0 + 0.37, SALA + alto, 0.5)
    fai = pv.cesta_lontana if orti.LONTANO else pv.cesta
    fai(c, piena, 0.27, 0.30)
    for i in range(3 if orti.LONTANO else 9):
        a, r = i * 2.4, 0.03 + 0.012 * i
        giro = posato(x0 + 0.42 + r * math.cos(a), y0 + 0.37 + r * math.sin(a), SALA + alto + 0.19 + 0.012 * i, a + 1.3)
        pv.pesce(c, lambda p, giro=giro: giro(p - (0.19, 0, 0)), 0.38, not orti.LONTANO)
    pv.ciotola(c, posato(x0 + 1.02, y0 + 0.24, SALA + alto), 0.12, 0.07)
    for i, r in enumerate((0.28, 0.27)):  # le vuote, una nell'altra, sotto il banco
        fai(c, posato(x0 + 0.86, y0 + 0.38, SALA + 0.30 + 0.09 * i, i * 0.7), r, 0.36)
    if not orti.LONTANO:
        pi.secchio(c, (x0 + 1.38, y0 + 0.42, SALA + alto), 0.13, 0.24)


def scaffale(c):
    """La roba della locanda che teme il bagnato: tre ripiani contro la parete piu' lontana dall'acqua."""
    x0, x1, y0, y1 = 22.25, 22.85, 56.75, 59.35
    for y in (y0 + 0.05, (y0 + y1) / 2, y1 - 0.05):
        for x in (x0 + 0.05, x1 - 0.05):
            trave(c, (x, y, SALA), (x, y, SALA + 2.0), 0.09, 0.09, PECE * 1.6, (0, 1, 0), "legno", spacchi=1)
    quote = (0.32, 0.96, 1.60)
    for q in quote:
        for y in (y0 + 0.05, (y0 + y1) / 2, y1 - 0.05):
            trave(c, (x0, y, SALA + q - 0.04), (x1, y, SALA + q - 0.04), 0.06, 0.07, PECE * 1.5, materiale="legno", spacchi=1)
        for i in range(3):
            w = (x1 - x0) / 3
            pv.blocco(c, "legno", (w - 0.008, y1 - y0, 0.03), (x0 + i * w + 0.004, y0, SALA + q), 0.005, 0.35, 0.001, 0.003, BRUNO * c.a_caso(0.82, 1.1), fibra=1)
    x = (x0 + x1) / 2
    terra = ((0.70, 0.40, 0.27), (0.62, 0.36, 0.24), (0.76, 0.52, 0.36), (0.50, 0.42, 0.34))
    for i, (y, q, h) in enumerate(((57.02, 1.63, 0.34), (57.34, 1.63, 0.30), (57.68, 1.63, 0.36), (58.35, 1.63, 0.30), (58.66, 1.63, 0.34),
                                   (58.28, 0.99, 0.40), (58.66, 0.99, 0.42), (59.03, 0.99, 0.38))):
        pi.brocca(c, (x + c.a_caso(-0.05, 0.05), y, SALA + q), h, h * 0.36, h * 0.17, terra[i % 4], 2 if h > 0.35 else 1, c.a_caso(0, 6), 10 if orti.LONTANO else 28)
    for y in (57.10, 57.62):
        pv.botte(c, posato(x, y, SALA + 0.99, y), 0.20, 0.44, 12)
    cassa(c, x, 57.35, SALA + 0.35, (0.46, 0.84, 0.36), 0.0, BRUNO * 0.95, False)
    sacco(c, (x, 58.62, SALA + 0.35), math.pi / 2 + 0.05, (0.92, 0.50, 0.25))


def remi(c):
    """Rastrelliera accanto alla bocca: remi di rispetto, il mezzo marinaio, una cima asciutta sul suo piolo."""
    y0, y1, alto = 52.25, 52.60, 1.55
    for x in (11.0, 13.4):
        trave(c, (x, y0, SALA - 0.02), (x, y0, SALA + alto + 0.15), 0.12, 0.12, PECE * 1.6, (0, 1, 0), "legno", spacchi=2)
        trave(c, (x, y0 - 0.02, SALA + 0.05), (x, y1 + 0.03, SALA + 0.05), 0.11, 0.10, PECE * 1.5, materiale="legno", spacchi=1)
        trave(c, (x, y1 - 0.04, SALA + 0.10), (x, y0 + 0.05, SALA + 0.62), 0.07, 0.07, PECE * 1.5, (1, 0, 0), "legno", spacchi=1)
    trave(c, (10.9, y0 + 0.10, SALA + alto), (13.5, y0 + 0.10, SALA + alto), 0.09, 0.11, BRUNO * 0.9, materiale="legno", spacchi=2)
    trave(c, (10.9, y1 - 0.02, SALA + 0.13), (13.5, y1 - 0.02, SALA + 0.13), 0.08, 0.06, BRUNO * 0.8, materiale="legno", spacchi=1)
    for x in (11.18, 11.52, 11.86, 12.20, 12.54, 13.20):  # i pioli fra cui si appoggiano
        barche.palo(c, np.array([x, y0 + 0.12, SALA + alto]), np.array([x, y0 + 0.31, SALA + alto + 0.05]), 0.016, 0.013, BRUNO * 0.8, 3, 8, not orti.LONTANO)
    for x in (11.35, 11.69, 12.03):
        barche.remo(c, np.array([x, y1 - 0.11, SALA + 0.10]), np.array([x + c.a_caso(-0.03, 0.03), y0 + 0.19, SALA + 2.62]), not orti.LONTANO)
    giu, su = np.array([12.37, y1 - 0.11, SALA + 0.10]), np.array([12.40, y0 + 0.19, SALA + 2.45])
    barche.palo(c, giu, su, 0.019, 0.017, BRUNO, 9, 10, not orti.LONTANO)
    u = np.linspace(0, 1.35 * math.pi, 10)
    uncino = np.stack([su[0] + 0.045 - 0.045 * np.cos(u), np.full(10, su[1]), su[2] + 0.06 + 0.055 * np.sin(u)], 1)
    pv.filo(c, np.r_[[su - (0, 0, 0.10)], [su], uncino], 0.009, "ferro", FERRO, 6)
    a = np.linspace(0, 2 * math.pi * 5, 90)
    r = 0.19 + 0.012 * np.sin(a * 0.7)
    corda(c, np.stack([13.20 + r * 0.62 * np.sin(a), y0 + 0.215 + 0.0085 * a / math.pi + 0 * a, SALA + alto - 0.24 + r * 1.35 * np.cos(a)], 1), 0.012, ORO)


def lumi(c):
    """Le quattro lanterne che portano dalla bocca al montacarichi: calate dalla volta con una fune, per riempirle da terra."""
    for i, (x, y, z) in enumerate(LUMI):
        prima = len(c.parti["corno"])
        lanterna(c, x, y, z + 0.36, 0.3 + i)
        c.parti["corno_acceso"] += c.parti["corno"][prima:]
        c.parti["corno"] = c.parti["corno"][:prima]
        volta = 9.0 if i == 0 else VOLTA
        u = np.linspace(0, 1, 40)[:, None]
        pv.filo(c, np.array([x, y, z + 0.38]) + (0, 0, volta - z - 0.38) * u, 0.011, colore=CENERE, k=7)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pv.LATI.update(corno_acceso=1.0)
    costruisci({"BarcaCantina": barca, "Approdo": approdo, "Botti": botti, "Sale": sale, "Casse": casse, "Banco": di_casa(lavoro), "Scaffale": di_casa(scaffale), "Remi": remi, "Lumi": lumi}, 4100)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "cantina.glb"), **orti.FILE)
