"""Le due barche del porto: quella a vela puntellata sulla spiaggia sotto la gru, quella a remi pronta sullo scivolo.

    python3 barche.py USCITA.glb

A che cosa servono: la barca a vela porta il carico che la gru cala nella stiva o ne tira su, e per questo ha l'albero
a proravia della stiva (la gru gira verso est e non lo incontra), nessun banco sotto il gancio e il pennone con la vela
serrata brandeggiato verso il mare. Resta all'asciutto con la bassa marea: la reggono due taccate sotto la chiglia e
quattro cavalletti. La barca a remi sta su tre rulli posati di traverso alle guide dello scivolo, trattenuta da una
cima all'anello in banchina: si molla la cima e scende. Tavola di riferimento: 7; ingombri: il grigio del 29/12.

Ogni barca nasce dritta (x di fianco, y da prua a poppa, z in alto) e alla fine prende il suo posto.
"""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import gru_ruota as gr  # noqa: E402
import pezzi_interni as pi  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta  # noqa: E402
from gru_ruota import CANAPA, FERRO, QUERCIA  # noqa: E402
from pezzi_veri import Cantiere, filo, onda, tornito  # noqa: E402
from rimessa_interno import nastro as _nastro  # noqa: E402
from rimessa_interno import tubo as _tubo  # noqa: E402

TELA = np.array([0.90, 0.83, 0.70])
ROSSO = np.array([1.08, 0.91, 0.82])  # i corsi di pino, più caldi della quercia


def tubo(c, giri, colore, **k):
    _tubo(c, giri, colore, "legno", **k)


def nastro(c, punti, fianco, largo, alto, colore, **k):
    _nastro(c, punti, fianco, largo, alto, colore, "legno", **k)


class Scafo:
    """Fasciame a doppia prua: `t` da prua (0) a poppa (1), `k` dalla chiglia (0) all'orlo (1)."""

    def __init__(self, lunga, mezza, chiglia, fondo, slancio, insella, piena=0.62):
        self.lunga, self.mezza, self.chiglia, self.fondo = lunga, mezza, chiglia, fondo
        self.slancio, self.insella, self.piena = slancio, insella, piena

    def pelle(self, t, k, lato, dentro=0.0):
        t, k = np.broadcast_arrays(np.asarray(t, float), np.asarray(k, float))

        def p(t, k):
            e = np.abs(2 * t - 1)
            larga = 0.03 + (self.mezza - 0.03) * np.clip(1 - e ** 2.5, 0, 1) ** 0.85
            forma = self.piena + 0.85 * e ** 2.0
            a = k * math.pi / 2
            su = self.insella * e ** 2.2 * (0.22 + 0.78 * np.clip(k, 0, 1.2))
            y = self.lunga * (t - 0.5) + self.slancio * np.sign(2 * t - 1) * e ** 4 * k
            return np.stack([lato * larga * np.sin(np.clip(a, 1e-4, None)) ** forma, y, self.chiglia + su + self.fondo * (1 - np.cos(a))], -1)

        q = p(t, k)
        if np.any(dentro):
            h = 1e-3
            n = np.cross(p(np.clip(t + h, 0, 1), k) - p(np.clip(t - h, 0, 1), k), p(t, np.maximum(k, 0.02) + h) - p(t, np.maximum(k, 0.02) - h)) * lato
            n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
            q = q - n * np.asarray(dentro)[..., None]
        return q

    def mezza_a(self, y, z, dentro=0.0):
        """Quanto è larga dalla mezzeria alla faccia (interna di `dentro`) alla posizione y e all'altezza z."""
        k = np.linspace(0.02, 1.0, 60)
        t = np.linspace(0, 1, 201)
        g = self.pelle(t[:, None], k[None], 1, dentro)
        x = np.array([np.interp(z, r[:, 2], r[:, 0]) for r in g])
        yy = np.array([np.interp(z, r[:, 2], r[:, 1]) for r in g])
        return np.interp(y, yy, x)

    def t_a(self, y, k):
        t = np.linspace(0, 1, 201)
        return float(np.interp(y, self.pelle(t, k, 1)[:, 1], t))


# ---------------------------------------------------------------- lo scafo, uguale per tutte e due

def caviglia(c, dove, verso, raggio=0.009, sporge=0.003, colore=QUERCIA * 0.55, materiale="legno", n=7):
    """La testa di un chiodo o di una caviglia: un tappo a cupola, senza il gambo che nessuno vede."""
    base, _ = pi.assi_di((0, 0, 0), verso)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    giro = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
    q = np.concatenate([giro * raggio * 1.1 - (0.004, 0, 0), giro * raggio * 0.8 + (sporge, 0, 0), [(sporge * 1.4, 0, 0)]]) @ base + np.asarray(dove, float)
    f = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n, 2 * n] for i in range(n)]
    uv = (np.concatenate([giro, giro * 0.8, [(0, 0, 0)]])[:, 1:] * raggio)[np.array(f)]
    for e, t in ((f[:n], uv[:n]), ([x[:3] for x in f[n:]], uv[n:, :3])):
        c.aggiungi(materiale, q, e, t, np.asarray(colore) * c.a_caso(0.8, 1.15))


def chiodo(c, dove, raggio=0.007):
    caviglia(c, dove, (0, 0, 1), raggio, 0.0025, FERRO, "ferro", 6)


def scafo(c, s, corsi, coste, spesso, vicino, dritto=0.10):
    """Fasciame a paro, orlo, costole, chiglia e dritti: quello che le due barche hanno in comune."""
    t = np.linspace(0, 1, 49 if vicino else 17)
    bordi = np.linspace(0.035, 0.90, corsi + 1)
    for lato in (-1, 1):
        for i, (a, b) in enumerate([*zip(bordi[:-1], bordi[1:]), (0.900, 1.0)]):
            cinta = i == corsi  # l'ultimo corso sporge: è quello che striscia contro la banchina
            fuori = 0.014 if cinta else 0.0
            tinta = QUERCIA * c.a_caso(0.86, 1.12) * (1, c.a_caso(0.97, 1.03), c.a_caso(0.93, 1.05))
            if c.a_caso(0, 1) < 0.30 and i > corsi * 0.4:
                tinta = tinta * ROSSO
            if vicino:
                k = [a, a + 0.006, (a + b) / 2, b - 0.006, b]
                giri = [s.pelle(t, q, lato, -fuori + (0.006 if j in (0, 4) else 0)) for j, q in enumerate(k)] + [s.pelle(t, q, lato, spesso) for q in (b + 0.004, (a + b) / 2, a - 0.004)]
            else:
                giri = [s.pelle(t, q, lato, d) for q, d in ((a, -fuori), ((a + b) / 2, -fuori), (b, -fuori), (b, spesso), (a, spesso))]
            tubo(c, np.stack(giri, 1), tinta, rovescia=lato < 0, tappi=vicino)
        for tt in coste if vicino else coste[::2]:
            k = np.linspace(0.05, 1.0, 13 if vicino else 5)
            nastro(c, s.pelle(tt, k, lato, spesso + 0.024), (0, 1, 0), 0.056, 0.050, QUERCIA * c.a_caso(0.84, 1.0), tappi=vicino)
            if vicino:
                for q in (*((bordi[:-1] + bordi[1:]) / 2)[1:], 0.952):  # le caviglie che fermano ogni corso alla costola
                    a, b = s.pelle(tt, q, lato, -0.014 if q > 0.93 else 0.0), s.pelle(tt, q, lato, -0.03)
                    caviglia(c, a, b - a)
        n = 41 if vicino else 13
        orlo = s.pelle(np.linspace(0.0, 1.0, n), 1.0, lato, spesso * 0.5 + 0.012) + (0, 0, 0.018)
        orlo[:, 0] = lato * np.maximum(orlo[:, 0] * lato, 0.03)
        nastro(c, orlo, (1, 0, 0), spesso + 0.085, 0.036, QUERCIA * 1.10, tappi=vicino)  # il capodibanda, da dritto a dritto
        nastro(c, s.pelle(np.linspace(0.05, 0.95, n), 0.70, lato, spesso + 0.062), (0, 0, 1), 0.075, 0.026, QUERCIA * 0.96, tappi=vicino)  # il dormiente, dove posano i banchi
    # chiglia e dritti in un corpo solo, che gira nel calcagno senza spigolo
    k = np.linspace(1.0, 0.02, 14)
    capi = [s.pelle(f, k, 1) * (0, 1, 1) + (0, v * 0.030, 0) for f, v in ((0.0, -1), (1.0, 1))]
    sotto = s.pelle(np.linspace(0.05, 0.95, 24), 0.0, 1) * (0, 1, 1) + (0, 0, -0.030)
    cime = [capo[0] + (capo[0] - capo[1]) / np.linalg.norm(capo[0] - capo[1]) * 0.17 for capo in capi]
    asse = np.concatenate([[cime[0]], capi[0], sotto, capi[1][::-1], [cime[1]]])
    for _ in range(2 if vicino else 0):  # smussa la curva
        asse = np.concatenate([asse[:1], np.stack([asse[:-1] * 0.75 + asse[1:] * 0.25, asse[:-1] * 0.25 + asse[1:] * 0.75], 1).reshape(-1, 3), asse[-1:]])
    if not vicino:
        asse = asse[[0, 1, 5, 9, 12, 15, 20, 27, 34, 38, 41, 45, 49, 52, 53]]
    su = np.clip((asse[:, 2] - s.chiglia - 0.10) / (s.fondo * 0.5), 0, 1)
    nastro(c, asse, (1, 0, 0), dritto * (0.95 + 0.10 * su), 0.085 + 0.055 * su, QUERCIA * 0.94, smusso=0.012)


def paiolato(c, s, z, y0, y1, assi, vicino, larga=0.0):
    """Le tavole del fondo: si fermano dove lo scafo si stringe."""
    y = np.linspace(y0, y1, 15 if vicino else 5)
    mezzo = np.minimum(np.array([s.mezza_a(v, z, 0.055) for v in y]), larga or 9)
    for i in range(assi):
        u0, u1 = (2 * i / assi - 1), (2 * (i + 1) / assi - 1)
        x = np.stack([mezzo * u0, mezzo * u1], 1)
        g = 0.005
        giri = [np.stack([x[:, 0] + g, y, 0 * y + z], 1), np.stack([x[:, 1] - g, y, 0 * y + z], 1),
                np.stack([x[:, 1] - g, y, 0 * y + z - 0.026], 1), np.stack([x[:, 0] + g, y, 0 * y + z - 0.026], 1)]
        tubo(c, np.stack(giri, 1), QUERCIA * c.a_caso(0.86, 1.10), tappi=vicino)
        if vicino:
            for v in np.arange(y0 + 0.25, y1 - 0.1, 0.62):
                m = float(np.interp(v, y, x.mean(1)))
                for d in (-0.03, 0.03):
                    chiodo(c, (m + d, v, z), raggio=0.007)


def banco(c, s, y, z, largo, vicino, colore=1.0, spesso=0.036):
    m = min(s.mezza_a(y - largo / 2, z, 0.045), s.mezza_a(y + largo / 2, z, 0.045))
    if vicino:
        pi.tavola(c, (2 * m, largo, spesso), (-m, y - largo / 2, z - spesso), QUERCIA * 1.12 * colore, "legno", passo=0.12, fibra=0, conca=0.003,
                  consumo=lambda p: 0.006 * np.exp(-(p[:, 0] / 0.35) ** 2))
        for lato in (-1, 1):  # il bracciolo che lega il banco al fianco
            piede = s.pelle(s.t_a(y, 0.95), 0.95, lato, 0.045)
            a = np.linspace(0, 1, 7)[:, None]
            braccio = min(0.26, m * 0.27)
            b = np.array([lato * (m - braccio), y, z + 0.022])
            curva = (1 - a) ** 2 * b + 2 * a * (1 - a) * np.array([lato * (m - 0.03), y, z + 0.03]) + a ** 2 * piede
            nastro(c, curva, (0, 1, 0), 0.05, 0.045, QUERCIA * 0.95)
            for d in (-0.05, 0.05):
                chiodo(c, (lato * (m - 0.12), y + d, z), raggio=0.009)
    else:
        gr.cassa(c, "legno", (2 * m, largo, spesso), (-m, y - largo / 2, z - spesso), colore=QUERCIA * 1.12 * colore, fibra=0)


def palo(c, da, a, r0, r1, colore, n=9, k=12, vicino=True):
    """Un'asta tonda che si assottiglia, appena storta."""
    da, a = np.asarray(da, float), np.asarray(a, float)
    u = np.linspace(0, 1, n if vicino else 3)
    p = da + (a - da) * u[:, None]
    if vicino:
        p[1:-1, :2] += onda(p[1:-1] * (1, 1, 1), int(c.caso.integers(1 << 30)), 3.0)[:, None] * 0.006
    pi.filo_grosso(c, p, r0 + (r1 - r0) * u, "legno", colore, k if vicino else 6, 0.004 if vicino else 0.0)


def corda(c, da, a, raggio=0.011, cala=0.0, vicino=True, n=14):
    da, a = np.asarray(da, float), np.asarray(a, float)
    u = np.linspace(0, 1, n if vicino else 5)[:, None]
    p = da + (a - da) * u - np.array([0, 0, 1]) * cala * 4 * u * (1 - u)
    filo(c, p, raggio, colore=CANAPA * c.a_caso(0.92, 1.1), k=6 if vicino else 3)


def giri(c, centro, asse, raggio, quanti=4, corda=0.010):
    """Spire strette attorno a un'asta."""
    base, _ = pi.assi_di((0, 0, 0), asse)
    a = np.linspace(0, 2 * math.pi * quanti, 10 * quanti + 1)
    h = (a / a[-1] - 0.5) * quanti * corda * 1.95
    filo(c, np.stack([h, np.cos(a) * raggio, np.sin(a) * raggio], 1) @ base + np.asarray(centro, float), corda, colore=CANAPA * c.a_caso(0.95, 1.12), k=5)


def matassa(c, centro, raggio, spire, corda=0.013):
    """Una cima adugliata sul paiolato."""
    a = np.linspace(0, 2 * math.pi * spire, 18 * spire)
    r = raggio * (0.45 + 0.55 * np.abs((a / a[-1] * 2) % 2 - 1))
    p = np.stack([np.cos(a) * r, np.sin(a) * r, corda + a / a[-1] * corda * 3.2 + 0.004 * np.sin(a * 2.3)], 1) + np.asarray(centro, float)
    filo(c, p, corda, colore=CANAPA * 1.05, k=6)


# ---------------------------------------------------------------- la barca a vela

VELA = Scafo(5.75, 1.07, 0.43, 1.17, 0.46, 0.38)
VELA_QUI = np.array([*pianta.BARCA_VELA[:2], 0.0])
PAIOLO = pianta.PAIOLO
ALBERO_Y = -1.90
ALBERO_ALTO = 6.4
TAGLIO = (2.0, 35.0, 2.95)  # quota del pennone all'albero, gradi verso il mare, lunghezza
STIVA = (-1.15, 1.40)  # da y a y, senza banchi
TACCATE = (-1.45, 1.65)


def scafo_vela(c, vicino):
    s = VELA
    scafo(c, s, 10, np.linspace(0.08, 0.92, 15), 0.030, vicino, 0.12)
    paiolato(c, s, PAIOLO, -1.95, 1.95, 7, vicino)
    for tt in np.linspace(0.18, 0.82, 9):  # i madieri, che si vedono ai lati del paiolato
        for lato in (-1, 1) if vicino else ():
            nastro(c, s.pelle(tt, np.linspace(0.06, 0.40, 7), lato, 0.085), (0, 1, 0), 0.06, 0.07, QUERCIA * 0.82)
    banco(c, s, -2.42, 1.42, 0.22, vicino)
    banco(c, s, ALBERO_Y, 1.30, 0.34, vicino, 0.94, 0.055)  # il banco d'albero, più spesso
    banco(c, s, -1.27, 1.26, 0.22, vicino)
    for i in range(6):  # il pagliolo di poppa, dove sta chi governa
        banco(c, s, 1.55 + i * 0.203, 1.30, 0.197, False, c.a_caso(0.86, 1.08), 0.034) if not vicino else asse_di_poppa(c, s, 1.55 + i * 0.203)
    if vicino:
        for lato in (-1, 1):
            for y in (-2.0, 1.75):  # le bitte: due per bordo, dove si dà volta alle cime d'ormeggio
                p = s.pelle(s.t_a(y, 1.0), 1.0, lato, 0.06)
                pi.trave_vera(c, p + (0, 0, -0.28), p + (0, 0, 0.17), 0.075, 0.075, QUERCIA * 0.95, su=(0, 1, 0), spacchi=1, ascia=0.002, passo=0.09)
        matassa(c, (-0.12, -2.05, PAIOLO + 0.002), 0.20, 6)
        giri(c, (s.pelle(s.t_a(1.75, 1.0), 1.0, -1, 0.06) + (0, 0, 0.09)), (0, 0, 1), 0.052, 4, 0.011)
        matassa(c, (0.25, 2.15, 1.302), 0.17, 5)
        # la ferratura dei dritti: tre reggette per capo
        for fine in (0.0, 1.0):
            for q in (0.35, 0.66, 0.93):
                p = s.pelle(fine, q, 1) * (0, 1, 1)
                giu = s.pelle(fine, q + 0.03, 1) * (0, 1, 1) - p
                base, _ = pi.assi_di((0, 0, 0), giu, (1, 0, 0))
                pv.blocco(c, "ferro", (0.045, 0.152, 0.205), lambda v, b=base, p=p: (v - (0.022, 0.076, 0.1025)) @ np.stack([b[0], np.array([1.0, 0, 0]), np.cross(b[0], (1.0, 0, 0))]) + p, 0.004, 0.2, 0.001, 0.002, FERRO)
    puntelli(c, s, vicino)


def asse_di_poppa(c, s, y):
    m = s.mezza_a(y + 0.10, 1.30, 0.045)
    pi.tavola(c, (2 * m, 0.197, 0.034), (-m, y - 0.0985, 1.266), QUERCIA * c.a_caso(0.95, 1.12), "legno", passo=0.14, fibra=0, conca=0.002)
    for x in (-0.45 * m, 0.45 * m):
        for d in (-0.05, 0.05):
            chiodo(c, (x, y + d, 1.30), raggio=0.007)


def puntelli(c, s, vicino):
    """Due taccate sotto la chiglia portano il peso, i cavalletti ai fianchi la tengono dritta."""
    trave = pi.trave_vera if vicino else lambda c, da, a, l, h, col, **k: gr_trave(c, da, a, l, h, col, k.get("su", (0, 0, 1)))
    for y in TACCATE:
        sotto = float(np.interp(y, *(s.pelle(np.linspace(0, 1, 50), 0, 1)[:, j] for j in (1, 2)))) - 0.073
        meta = sotto / 2
        trave(c, (-0.72, y, meta / 2), (0.72, y, meta / 2), 0.24, meta, QUERCIA * 0.72)
        trave(c, (-0.50, y, meta * 1.5), (0.50, y, meta * 1.5), 0.20, meta - 0.004, QUERCIA * 0.80)
        for lato in (-1, 1):
            q = 0.62
            tocco = s.pelle(s.t_a(y, q), q, lato, -0.045)
            cima = tocco + (lato * 0.02, 0, 0.10)
            fuori = lato * 0.30
            for d in (-0.30, 0.30):
                trave(c, (cima[0] + fuori, y + d, 0.05), cima + (0, d * 0.16, 0), 0.085, 0.075, QUERCIA * 0.92, su=(0, 1, 0))
            for h, l in ((0.055, 0.42), (0.50, 0.23)):  # la soglia e la traversa dell'A
                x = cima[0] + fuori * (1 - (h - 0.05) / (cima[2] - 0.05))
                trave(c, (x, y - l, h), (x, y + l, h), 0.08, 0.075, QUERCIA * 0.84)
            trave(c, cima + (-lato * 0.02, -0.17, -0.02), cima + (-lato * 0.02, 0.17, -0.02), 0.07, 0.10, QUERCIA * 1.0)  # il cuscino contro il fasciame
            trave(c, (lato * 0.40, y, meta + 0.05), (cima[0] + fuori * 0.9, y, 0.075), 0.06, 0.06, QUERCIA * 0.86)  # lega il piede alla taccata


def gr_trave(c, da, a, largo, alto, colore, su):
    vera = pv.blocco
    pv.blocco = gr.cassa
    pv.trave(c, da, a, largo, alto, colore, su)
    pv.blocco = vera


def attrezzatura(c, vicino):
    s = VELA
    piede, testa = np.array([0, ALBERO_Y, PAIOLO - 0.10]), np.array([0, ALBERO_Y + 0.06, ALBERO_ALTO])
    palo(c, piede, testa, 0.085, 0.050, QUERCIA * 1.05, 22, 16, vicino)
    asse = (testa - piede) / np.linalg.norm(testa - piede)
    su_albero = lambda z: piede + asse * (z - piede[2]) / asse[2]
    incappella = su_albero(ALBERO_ALTO - 0.42)
    if vicino:
        tornito(c, [(0.12, 0), (0.125, 0.06), (0.09, 0.10), (0.086, 0.10)], lambda p: p + su_albero(1.302), "legno", QUERCIA * 0.85, 16)  # la mastra
        giri(c, incappella, asse, 0.066, 8, 0.011)
        giri(c, su_albero(1.62), asse, 0.092, 6, 0.012)
        for a in np.linspace(0, 2 * math.pi, 4, endpoint=False):  # le caviglie dove si legano le drizze
            d = np.array([math.cos(a), math.sin(a), 0])
            palo(c, su_albero(1.50) + d * 0.05, su_albero(1.50) + d * 0.17 + (0, 0, 0.03), 0.012, 0.010, QUERCIA * 0.8, 3, 6)
    for lato in (-1, 1):  # tre sartie per bordo, arridate con le rizze
        for y in (ALBERO_Y - 0.62, ALBERO_Y - 0.05, ALBERO_Y + 0.60):
            orlo = s.pelle(s.t_a(y, 0.95), 0.95, lato, -0.030)
            su = incappella + (lato * 0.05, 0, c.a_caso(-0.05, 0.05))
            verso = (su - orlo) / np.linalg.norm(su - orlo)
            occhio = orlo + verso * 0.52
            corda(c, su, occhio, 0.0115, vicino=vicino)
            if vicino:
                for d in (-0.022, 0.0, 0.022):
                    corda(c, occhio + (0, d * 0.5, 0), orlo + (0, d, 0), 0.0065, n=5)
                giri(c, occhio + verso * 0.03, verso, 0.016, 5, 0.007)
                giri(c, orlo + verso * 0.11, verso, 0.020, 4, 0.007)
                pv.anello(c, orlo + (lato * 0.004, 0, -0.02), 0.030, 0.008, lambda p: p, "ferro", FERRO, 14, 6)
            else:
                corda(c, occhio, orlo, 0.010, vicino=False, n=2)
    pennone(c, su_albero, incappella, vicino)


def pennone(c, su_albero, incappella, vicino):
    """Il pennone abbassato con la vela serrata, brandeggiato fuoribordo: sotto il gancio resta libero."""
    quota, gradi, lungo = TAGLIO
    g = math.radians(gradi)
    d = np.array([math.sin(g), math.cos(g), 0.16])
    d /= np.linalg.norm(d)
    da = su_albero(quota) + d * 0.09
    fine = da + d * lungo
    palo(c, da, fine, 0.048, 0.030, QUERCIA * 1.08, 12, 12, vicino)
    base, _ = pi.assi_di(da, fine)
    a0, a1 = 0.16, lungo - 0.34
    rizze = np.linspace(a0 + 0.10, a1 - 0.08, 7)
    n, m = (128, 36) if vicino else (15, 8)
    u = np.linspace(a0, a1, n)
    b = np.linspace(0, 2 * math.pi, m, endpoint=False)
    U, B = np.meshgrid(u, b, indexing="ij")
    stretta = np.min(np.abs(U[..., None] - rizze), -1)
    gonfia = 1 - np.exp(-(stretta / 0.055) ** 2)
    capo = np.clip((U - a0) / 0.10, 0, 1) ** 0.5 * np.clip((a1 - U) / 0.16, 0, 1) ** 0.5
    q = np.stack([U * 1.0, np.cos(B), np.sin(B)], -1).reshape(-1, 3)
    molle = onda(q * (1.0, 0.35, 0.35), 41, 0.55).reshape(U.shape)
    pieno = 0.72 + 0.28 * np.sin(math.pi * np.clip((U - a0) / (a1 - a0), 0, 1)) ** 0.7
    r = (0.074 + 0.034 * gonfia * (1 + 0.45 * molle)) * pieno * (0.18 + 0.82 * capo)
    pieghe = np.sin(5 * B + 1.6 * U + 2.2 * molle) * 0.5 + (1 - 2 * np.abs(np.sin(4.5 * B - 2.1 * U + 1.8 * molle))) * 0.5  # la tela arrotolata a mano fa pieghe lunghe
    r = r * (1 + (0.20 * pieghe * (0.5 + 0.5 * gonfia) if vicino else 0))
    giu = -0.045 - 0.030 * gonfia  # pende sotto il pennone
    p = np.stack([U, r * np.cos(B), r * np.sin(B) * 1.08 + giu], -1).reshape(-1, 3) @ base + da
    I, J = (v.ravel() for v in np.meshgrid(np.arange(n - 1), np.arange(m), indexing="ij"))
    f = np.stack([I * m + J, I * m + (J + 1) % m, (I + 1) * m + (J + 1) % m, (I + 1) * m + J], 1)
    w = 2 * math.pi * 0.11 / m
    uv = np.stack([np.stack([J * w, u[I]], -1), np.stack([(J + 1) * w, u[I]], -1), np.stack([(J + 1) * w, u[I + 1]], -1), np.stack([J * w, u[I + 1]], -1)], 1)
    ombra = (0.72 + 0.28 * np.clip(pieghe * 0.8 + 0.6, 0, 1)) * (0.86 + 0.14 * gonfia) * (1 + 0.06 * molle)
    ombra = ombra * (0.88 + 0.12 * np.sin(B))  # sotto è più sporca: lì gocciola
    c.aggiungi("tela", p, f, uv, TELA * ombra.reshape(-1, 1))
    for h in rizze if vicino else ():
        giri(c, da + d * h + base[2] * -0.05, d, 0.076, 3, 0.0085)
        corda(c, da + d * h + base[2] * -0.115, da + d * (h + 0.03) + base[2] * -0.115 + (0, 0, -c.a_caso(0.12, 0.26)), 0.006, n=5)
    # l'amantiglio lo tiene su, la trozza lo lega all'albero, un braccio lo ferma al bordo
    corda(c, incappella + (0.05, 0.02, 0), fine - d * 0.10, 0.0115, 0.05, vicino, 18)
    corda(c, incappella + (0.04, 0.05, -0.03), da + d * lungo * 0.52, 0.009, 0.03, vicino, 16)
    if vicino:
        giri(c, fine - d * 0.10, d, 0.040, 4, 0.010)
        giri(c, da + d * 0.03, d, 0.060, 5, 0.011)
        filo(c, [da + d * 0.02, su_albero(quota) + (-0.10, 0.02, 0.0), su_albero(quota) + (-0.02, -0.12, 0.02), da + d * 0.05 + (0.02, -0.04, 0.03)], 0.012, colore=CANAPA, k=6)
    orlo = VELA.pelle(VELA.t_a(1.05, 1.0), 1.0, 1, 0.02) + (0, 0, 0.03)
    corda(c, fine - d * 0.30, orlo, 0.0095, 0.02, vicino)
    if vicino:
        giri(c, orlo + (0, 0, -0.01), (0, 1, 0), 0.055, 3, 0.009)


# ---------------------------------------------------------------- la barca a remi

REMI = Scafo(3.35, 0.75, 0.235, 0.52, 0.27, 0.22, 0.60)
REMI_X, REMI_Y = pianta.BARCA_REMI[:2]  # sull'asse delle guide
GUIDA_SU = 0.029
RULLO = 0.075


def barca_a_remi(c, vicino):
    s = REMI
    scafo(c, s, 7, np.linspace(0.09, 0.91, 12), 0.022, vicino, 0.085)
    paiolato(c, s, 0.335, -1.15, 1.15, 5, vicino, 0.42)
    for y in (-1.18, -0.42, 0.45, 1.20):
        banco(c, s, y, 0.60 if abs(y) < 1 else 0.66, 0.20, vicino)
    if vicino:
        for lato in (-1, 1):
            for y in (-0.10, 0.77):  # gli scalmi: due pioli per remo, a poppavia del banco
                for d in (-0.05, 0.05):
                    p = s.pelle(s.t_a(y + d, 1.0), 1.0, lato, 0.022)
                    palo(c, p + (0, 0, -0.03), p + (0, 0, 0.15), 0.013, 0.011, QUERCIA * 0.85, 3, 8)
        matassa(c, (0.05, -0.80, 0.337), 0.15, 5, 0.011)
    for lato, y0 in ((-1, -1.15), (1, -1.02)):  # i remi, posati sui banchi
        remo(c, np.array([lato * 0.20, y0, 0.655]), np.array([lato * 0.30, y0 + 2.45, 0.672]), vicino)
    # rulli di traverso alle guide, e zeppe perché non si corichi
    for y in (-1.05, 0.0, 1.10):
        z = GUIDA_SU + RULLO + 0.005
        palo(c, (-1.30 + c.a_caso(-0.05, 0.05), y, z), (1.30, y + c.a_caso(-0.03, 0.03), z), RULLO, RULLO * 0.95, QUERCIA * 0.80, 13, 14, vicino)
        for lato in (-1, 1) if y else ():
            sotto = s.pelle(s.t_a(y, 0.42), 0.42, lato, -0.004)
            alto = sotto[2] - z - RULLO + 0.03
            (pi.trave_vera if vicino else lambda c, da, a, l, h, col, **k: gr_trave(c, da, a, l, h, col, (0, 0, 1)))(
                c, (sotto[0] - lato * 0.10, y, z + RULLO + alto / 2 - 0.012), (sotto[0] + lato * 0.16, y, z + RULLO + alto / 2 - 0.012), 0.13, alto, QUERCIA * 0.9)


def remo(c, da, a, vicino):
    base, lungo = pi.assi_di(da, a)
    palo(c, da, da + base[0] * (lungo - 0.55), 0.021, 0.019, QUERCIA * 1.15, 9, 10, vicino)
    if vicino:
        pi.filo_grosso(c, [da - base[0] * 0.02, da + base[0] * 0.01, da + base[0] * 0.05, da + base[0] * 0.07], [0.020, 0.033, 0.031, 0.021], "legno", QUERCIA * 1.0, 10)
    u = np.linspace(0, 1, 13 if vicino else 4)
    centro = da + base[0] * (lungo - 0.62 + 0.66 * u)[:, None]
    largo = 0.040 + 0.105 * np.clip(u / 0.55, 0, 1) ** 1.4 * (3 - 2 * np.clip(u / 0.55, 0, 1)) / 1.0 * 0.95
    nastro(c, centro, base[1], np.minimum(largo, 0.145), 0.036 - 0.020 * u, QUERCIA * 1.12, smusso=0.006)


def cima_a_terra(c, vicino):
    """La cima che la trattiene, dall'alto del dritto all'anello murato in banchina. In coordinate del porto."""
    capo = sullo_scivolo(np.array([[0.0, 1.93, 0.79]]))[0]
    anello = np.array([REMI_X, 4.42, pianta.BANCHINA + 0.045])
    u = np.linspace(0, 1, 22 if vicino else 6)[:, None]
    p = capo + (anello - capo) * u
    p[:, 2] = np.maximum(p[:, 2] - 0.30 * (u[:, 0] * (1 - u[:, 0])) * 2, 0.028 + np.minimum(pianta.BANCHINA + 0.016, pianta.BANCHINA + (p[:, 1] - 4) * 0.25 + 0.03))
    filo(c, p, 0.014, colore=CANAPA, k=7 if vicino else 3)
    if vicino:
        giri(c, capo, (0, 0.35, 1), 0.085, 3, 0.014)
        pv.anello(c, anello + (0, 0.0, 0.015), 0.065, 0.012, lambda q: q, "ferro", FERRO, 18, 7)
        pv.blocco(c, "ferro", (0.13, 0.10, 0.02), (REMI_X - 0.065, 4.42, pianta.BANCHINA + 0.012), 0.005, 0.2, 0.001, 0.002, FERRO)
        giri(c, anello + (0, -0.09, 0.0), (0, 1, 0.1), 0.020, 4, 0.010)
        matassa(c, (REMI_X + 0.42, 4.62, pianta.BANCHINA + 0.018), 0.20, 6, 0.014)


# ---------------------------------------------------------------- al loro posto

def in_spiaggia(p):
    """Da prua a poppa verso est; il fianco x positivo guarda il mare."""
    return np.stack([p[:, 1], -p[:, 0], p[:, 2]], 1) + VELA_QUI


def sullo_scivolo(p):
    """Prua verso il mare, sulla pendenza dello scivolo."""
    x0, x1, y0, y1, z = pianta.SCIVOLO
    a = math.atan2(z, y1 - y0)
    y, h = p[:, 1] * math.cos(a) - p[:, 2] * math.sin(a), p[:, 1] * math.sin(a) + p[:, 2] * math.cos(a)
    return np.stack([p[:, 0] + REMI_X, y + REMI_Y, h + (REMI_Y - y0) / (y1 - y0) * z], 1)


def posa(c, dove, da=None):
    for m, parti in c.parti.items():
        for i in range(da[m] if da else 0, len(parti)):
            p, f, uv, col, liscio = parti[i]
            parti[i] = (dove(p), f, uv, col, liscio)


def segni(o, seme, bagna):
    """Sole e sale ingrigiscono le facce in alto, l'alga resta sotto la linea dell'alta marea."""
    gr.intemperie(o, seme)
    maglia = o.data
    n = len(maglia.vertices)
    p, normali, c = np.empty(n * 3), np.empty(n * 3), np.empty(n * 4)
    maglia.vertices.foreach_get("co", p), maglia.vertices.foreach_get("normal", normali)
    tinta = maglia.color_attributes["Color"].data
    tinta.foreach_get("color", c)
    p, normali, c = p.reshape(-1, 3), normali.reshape(-1, 3), c.reshape(-1, 4)
    legno = np.zeros(n, bool)
    for f in maglia.polygons:
        if maglia.materials[f.material_index].name == "legno":
            legno[list(f.vertices)] = True
    fuori = bagna(p, normali)
    sale = np.clip(0.34 + 0.22 * onda(p, seme + 5, 0.9), 0.1, 0.6)[:, None]  # anni di sale: la quercia non resta bionda
    c[legno, :3] = (c[:, :3] * (1 - sale) + c[:, :3].mean(1, keepdims=True) * (1.04, 1.0, 0.94) * sale)[legno] * 0.80  # al sole il legno bagnato di mare resta scuro, come nella tavola
    chiazze = onda(p * (1, 1, 2.2), seme + 7, 0.8) * 0.5 + onda(p, seme + 8, 0.21) * 0.3
    verde = np.clip(fuori * 1.15 + chiazze * 0.55 - 0.22, 0, 0.85) * (fuori > 0.02)
    grigia = c[:, :3].mean(1, keepdims=True)
    alga = grigia * np.array([0.94, 1.00, 0.55]) * 0.88
    colature = np.clip(onda(p * (1, 1, 0.12), seme + 9, 0.16) - 0.35, 0, 1) * np.clip(1 - np.abs(normali[:, 2]), 0, 1) * 0.30
    c[legno, :3] = (c[:, :3] * (1 - verde[:, None]) + alga * verde[:, None])[legno] * (1 - colature[legno, None])
    tinta.foreach_set("color", np.clip(c, 0, 1).ravel())


def alga_vela(p, normali):
    """Solo fuori dallo scafo, sotto la linea dell'acqua."""
    q = np.stack([-(p[:, 1] - VELA_QUI[1]), p[:, 0] - VELA_QUI[0]], 1)
    fuori = np.clip(normali[:, 1] * -np.sign(q[:, 0]) * 1.4 - normali[:, 2] * 0.8 + 0.1, 0, 1)
    return fuori * np.clip((1.12 - p[:, 2]) / 0.55, 0, 1)


def alga_remi(p, normali):
    x0, x1, y0, y1, z = pianta.SCIVOLO
    h = p[:, 2] - (p[:, 1] - y0) / (y1 - y0) * z
    fuori = np.clip(normali[:, 0] * np.sign(p[:, 0] - REMI_X) * 1.4 - normali[:, 2] * 0.8 + 0.1, 0, 1)
    return fuori * np.clip((0.46 - h) / 0.30, 0, 1) * 0.8


def remi_al_posto(c, vicino):
    barca_a_remi(c, vicino)
    posa(c, sullo_scivolo)
    cima_a_terra(c, vicino)


def vela_al_posto(c, vicino):
    scafo_vela(c, vicino)
    posa(c, in_spiaggia)


def albero_al_posto(c, vicino):
    attrezzatura(c, vicino)
    posa(c, in_spiaggia)


PARTI = (("BarcaVela", vela_al_posto, alga_vela), ("BarcaVelaAlbero", albero_al_posto, None), ("BarcaRemi", remi_al_posto, alga_remi))


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pv.LATI["tela"], pv.CURVA["tela"] = 0.9, 1.6
    conti = {}
    for i, (nome, fai, alga) in enumerate(PARTI):
        for vicino in (True, False):
            c = Cantiere(1300 + i)
            fai(c, vicino)
            pi.raddrizza(c)
            o = c.finisci(("" if vicino else "Lontano_") + nome)
            segni(o, 77 + i, alga or (lambda p, n: np.zeros(len(p))))
            conti[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(json.dumps(conti))


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
