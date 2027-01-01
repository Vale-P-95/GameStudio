"""La torre della luce: il fuoco che si vede dal mare, e sul fianco la scala che dice quanto è alta la marea.

    python3 torre.py USCITA.glb

Come funziona: nel pozzo della torre l'acqua entra dal basso e porta su e giù un barile. La sua fune passa sul
tamburo sotto il piano del fuoco ed esce dalla feritoia sopra la tavola: la freccia di bronzo scende quando la marea
sale. Chi tiene acceso il fuoco entra dalla porta verde, sale la scala dentro e arriva al piano da una botola.
Chi cura il fuoco dall'esterno sale la scala di pietra che gira intorno al fusto (`scala_a_giro.py`), che porta alla galleria.
La pietra scura della scogliera, i cantonali chiari e la calce che li copriva sono raccontati lì, con tutti i segni del tempo.
Come si regge: ottagono di pietra che si stringe salendo, piantato sullo sperone della riva (`narrows_porto_verde/posa_porto.py`); gli spigoli sono pietre
intere piegate, una lunga e una corta. Quaranta mensole di pietra portano la galleria, più larga del fusto: due passi e mezzo fra il fuoco e la balaustra. Otto colonne agli
spigoli portano l'architrave, un masso per lato, e questo il tetto; un lamierino sotto il colmo ferma le scintille.
I gradini posano su un muro pieno che gira con loro fino al fondale (`base_scala.py`).
Danni (`TOLTE`, `ROTTI`): il vento di mare consuma gli spigoli a sud e a ovest, il sale stacca qualche pietra, il gelo ha
aperto l'angolo del parapetto del ripiano: le due pietre cadute sono ancora lì accanto. Le mensole e le colonne sono sane.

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
import scala_a_giro as sg  # noqa: E402
import base_scala as bs  # noqa: E402  (dopo scala_a_giro)
from gru_ruota import CANAPA, FERRO, QUERCIA, borchia  # noqa: E402
from pezzi_veri import Cantiere, corsi, tinta_pietra  # noqa: E402

X, Y, RAGGIO, _ = pianta.TORRE
COLLO, MENSOLE, GALLERIA = pianta.TORRE_COLLO, pianta.TORRE_MENSOLE, pianta.TORRE_GALLERIA
SUOLO = pianta.BANCHINA
PIEDE, SOGLIA, PIANO = 3.45, 5.6, pianta.TORRE_PIANO  # da dove si vede il muro, la soglia della porta, il piano del fuoco
TAN = math.tan(math.pi / 8)
COLONNA, GRONDA, COLMO = 3.44, pianta.TORRE_GRONDA + 0.02, pianta.TORRE_COLMO  # distanza delle colonne dall'asse, e le quote del tetto
BRONZO = np.array([0.50, 0.43, 0.27])
OCRA = np.array([0.74, 0.58, 0.30])
MALTA = np.array([0.50, 0.46, 0.41])
# lati: 0 guarda la scala (est), 2 il paese, 4 il largo a ovest, 6 il mare; il 7, fra il mare e la gru, ha il varco della balaustra e, sul muro della scala, la tavola di marea
PORTA, VARCO = 0, pianta.LATO_VARCO
# aperture: lato, mezza larghezza, da che quota, a che quota
APERTURE = [(PORTA, 0.52, SOGLIA, 7.72), (PORTA, 0.15, 14.62, 15.14), (6, 0.15, 14.62, 15.14), (2, 0.15, 12.30, 12.84),
            (2, 0.15, 9.40, 9.94), (5, 0.15, 12.30, 12.84), (5, 0.15, 9.40, 9.94), (4, 0.15, 14.62, 15.14), (3, 0.15, 7.0, 7.52)]
FASCIA = 14.0
MURO_ALTO = PIANO - 0.42  # dove il muro finisce sotto la cornice
FISSE = [PIEDE, SOGLIA, 7.0, 7.52, 7.72, 8.06, 9.40, 9.94, 10.24, 12.30, 12.84, 13.14, FASCIA - 0.08, FASCIA + 0.08, 14.62, 15.14, 15.44, MENSOLE, MURO_ALTO]
# pietre uscite dal muro: lato, x lungo il lato, quota
TOLTE = [(6, 0.92, 7.35), (6, 0.80, 7.05), (7, -0.80, 11.6), (5, 0.45, 6.5)]
# spigoli rovinati, fra il lato k e il successivo: quota di mezzo, mezza altezza, profondità
ROTTI = {5: [(6.3, 1.5, 0.17), (15.1, 0.8, 0.11)], 6: [(9.6, 1.7, 0.17), (13.2, 0.6, 0.09)], 7: [(11.2, 0.9, 0.11)], 4: [(8.2, 1.6, 0.15)], 0: [(8.9, 0.7, 0.08)]}
CADE = 0.150  # dove lo spigolo è rotto più di così la pietra non c'è più, e resta il pietrame
FERMO = 0.93  # dove sta la freccia: 0 marea alta (giù), 1 bassa (su): nel porto l'acqua è bassa


def lama(z):
    """Distanza della faccia dall'asse a quella quota: si stringe fino alle mensole, poi va dritta."""
    return np.maximum(RAGGIO - (np.asarray(z, float) - SOGLIA) * (RAGGIO - COLLO) / (MENSOLE - SOGLIA), COLLO)


def su_lato(k, x, y, z, ap=None):
    """Un punto sul lato k: x lungo il lato (0 in mezzo), y dentro il muro."""
    a = k * math.pi / 4
    r = (lama(z) if ap is None else ap) - y
    return np.stack([X + math.cos(a) * r - math.sin(a) * x, Y + math.sin(a) * r + math.cos(a) * x, np.broadcast_to(z, np.shape(x))], 1)


def su_spigolo(k, t, y, z, ap=None):
    """Lo spigolo fra il lato k e il successivo: t negativo sul primo, positivo sul secondo."""
    m = ((lama(z) if ap is None else ap) - y) * TAN
    return np.where((t < 0)[:, None], su_lato(k, m + t, y, z, ap), su_lato(k + 1, -m + t, y, z, ap))


def rete(z, k=None):
    """Quanto è fitta la rete di una pietra, per quanto le si arriva vicino: a portata di mano o lungo i pioli, sopra la testa, lassù."""
    return 1.0 if z < 7.5 else 2.2 if z < 9.0 else 3.4 if k == VARCO else 9.0


def rotto(k, z):
    """Quanto è mangiato lo spigolo k a quella quota, prima di sceglierlo pietra per pietra."""
    z = np.asarray(z, float)
    r = np.zeros_like(z)
    for zc, h, fondo in ROTTI.get(k, ()):
        r = np.maximum(r, fondo * np.sqrt(np.clip(1 - ((z - zc) / h) ** 2, 0, 1)))
    return r


def chiara_la_rottura(c, quanto):
    """La pietra appena rotta è più chiara di quella esposta; in fondo alla rottura resta lo sporco."""
    p, f, uv, tinta, liscio = c.parti["pietra"][-1]
    if len(quanto) == len(p):
        c.parti["pietra"][-1] = (p, f, uv, np.asarray(tinta) * (1 + np.clip(quanto * 6, 0, 0.16) - np.clip((quanto - 0.07) * 5, 0, 0.30))[:, None], liscio)


def pietra_dritta(c, k, a, b, z0, z1, tinta, muschio, fuori, ap=None, spesso=0.12, tondo=0.028):
    def porta(p):
        return su_lato(k, a + 0.006 + p[:, 0], p[:, 1] - fuori, z0 + 0.006 + p[:, 2], ap)
    pv.murato(c, "pietra", (b - a - 0.012, spesso, z1 - z0 - 0.012), porta, tondo, 0.27 * rete(z0, k), 0.005, 0.011, tinta, dentro=0.35, muschio=muschio, senza=((1, 1),), oltre=0.08)


def pietra_piegata(c, k, a, b, z0, z1, tinta, muschio, fuori, ap=None, spesso=0.12, tondo=0.030):
    male = float(rotto(k, np.linspace(z0, z1, 5)).max()) if ap is None else 0.0
    entrato = [np.zeros(0)]
    # la pietra si rompe a scaglie: ognuna è un piano, inclinato a modo suo
    male *= c.a_caso(0.65, 1.15)
    scaglie = [(male * c.a_caso(0.55, 1.0), c.a_caso(-0.45, 0.45), c.a_caso(-0.55, 0.55), c.a_caso(0.30, 0.60)) for _ in range(4)]

    lunga = a + b - 0.012

    def porta(p, pezzo=(0.0, 1.0)):
        # una riga di punti cade sempre sullo spigolo, o la pietra lo taglierebbe dietro la malta
        x = (pezzo[0] + (pezzo[1] - pezzo[0]) * p[:, 0] / lunga) * 2
        t, y, z = np.where(x < 1, (x - 1) * (a - 0.006), (x - 1) * (b - 0.006)), p[:, 1] - fuori, z0 + 0.006 + p[:, 2]
        if male > 0:
            zm = (z0 + z1) / 2
            fondo = np.max([d + inz * (z - zm) + inx * t - ripido * np.abs(t) for d, inz, inx, ripido in scaglie], axis=0)
            entrato[0] = np.clip(fondo, 0, 0.17) * np.clip(1 - p[:, 1] / spesso, 0, 1)
            y = y + entrato[0]
        return su_spigolo(k, t, y, z, ap)
    fitta = 0.055 if male > 0.02 else 0.13 * min(rete(z0, k), rete(z0, (k + 1) % 8))
    modi = dict(tondo=tondo, ruvido=0.005, grosso=0.012, colore=tinta, dentro=0.35, muschio=muschio)
    misure = (lunga, spesso, z1 - z0 - 0.012)
    if pv.blocco is gr.cassa:  # da lontano: due metà che si toccano sullo spigolo, con gli stessi numeri a caso
        stato = c.caso.bit_generator.state
        for pezzo, chiuso in (((0.0, 0.5), 1), ((0.5, 1.0), -1)):
            c.caso.bit_generator.state = stato
            pv.blocco(c, "pietra", misure, lambda p, pezzo=pezzo: porta(p, pezzo), senza=((1, 1), (0, chiuso)), **modi)
        return
    utile = lunga - 2 * min(tondo, 0.3 * min(misure))
    pv.murato(c, "pietra", misure, porta, oltre=9 if male > 0.02 else 0.08, passo=min(fitta, utile / 2 / max(1, round(utile / fitta / 2))), senza=((1, 1),), **modi)
    if male > 0.02:
        chiara_la_rottura(c, entrato[0])


def gira_la_vena(c):
    """Sposta la grana sulla faccia di lato di un cantonale, che altrimenti si specchia sullo spigolo."""
    p, f, uv, tinta, liscio = c.parti["pietra"][-1]
    q = np.asarray(p)[np.asarray(f)]
    n = np.abs(np.cross(q[:, 2] - q[:, 0], q[:, -1] - q[:, 1]))
    c.parti["pietra"][-1] = (p, f, np.asarray(uv) + (n[:, 0] > n[:, 1])[:, None, None] * np.array([0.83, 0.41]), tinta, liscio)


def pietrame(c, k, a, b, z0, z1):
    """Dove la pietra d'angolo è caduta: il riempimento del muro, scaglie piccole rientrate."""
    q = c.a_caso(0.4, 0.6) * (z1 - z0)
    for da, su in ((z0, z0 + q), (z0 + q, z1)):
        taglio = c.a_caso(-0.10, 0.10)
        for s, e in ((-min(a, 0.30), taglio), (taglio, min(b, 0.30))):
            def porta(p, s=s, da=da):
                t = s + 0.008 + p[:, 0]
                return su_spigolo(k, t, 0.055 + p[:, 1] + 0.10 * np.clip(1 - np.abs(t) / 0.28, 0, 1), da + 0.006 + p[:, 2])
            pv.blocco(c, "pietra", (e - s - 0.016, 0.14, su - da - 0.012), porta, 0.035, 0.07, 0.010, 0.020, sg.tono_scuro(c, 0.9), dentro=0.45, senza=((1, 1),))


def tempo(z):
    """Il sale e la pioggia: più scura in basso, dove il fumo e l'acqua colano dal piano, e sotto la fascia."""
    return 1.0 - 0.22 * math.exp(-(z - PIEDE) / 1.1) - 0.10 * math.exp(-(PIANO - z) / 0.5)


def fusto(c):
    quote, buchi = [PIEDE], []
    for da, a in zip(FISSE[:-1], FISSE[1:]):
        quote += (da + corsi(c, a - da, 0.25, 0.36)[1:]).tolist() if a - da > 0.42 else [a]
    for j, (z0, z1) in enumerate(zip(quote[:-1], quote[1:])):
        zm = (z0 + z1) / 2
        fascia = abs(zm - FASCIA) < 0.05
        mezzo = lama(zm) * TAN
        muschio = 0.75 * math.exp(-(zm - PIEDE) / 1.2) + 0.05
        orli = np.zeros((8, 2))
        for k in range(8):  # le pietre d'angolo: una lunga e una corta, incrociate
            lunga = (j + k) % 2
            a, b = c.a_caso(0.36, 0.48) if lunga else c.a_caso(0.17, 0.24), c.a_caso(0.17, 0.24) if lunga else c.a_caso(0.36, 0.48)
            if not fascia and rotto(k, zm) > CADE:
                pietrame(c, k, a, b, z0, z1)
            else:
                pietra_piegata(c, k, a, b, z0, z1, sg.tono_chiaro(c, tempo(zm)), muschio * c.a_caso(0, 1), 0.055 if fascia else c.a_caso(0.006, 0.026))
            orli[k, 1], orli[(k + 1) % 8, 0] = mezzo - a, -mezzo + b
        for k in range(8):
            tagli = [orli[k]]
            for lato, m, da, a in APERTURE:
                if lato == k and da - 0.01 < zm < a + 0.01:
                    tagli = [(orli[k, 0], -m - 0.0), (m + 0.0, orli[k, 1])]
                elif lato == k and a < zm < a + 0.40 and z0 < a + 0.05:  # l'architrave, un pezzo solo
                    g = m + (0.26 if m > 0.3 else 0.17)
                    pietra_dritta(c, k, -g, g, z0, z1, sg.tono_chiaro(c, 1.04 * tempo(zm)), 0, 0.034)
                    tagli = [(orli[k, 0], -g), (g, orli[k, 1])]
            for s, fine in tagli:
                while fine - s > 0.05:
                    e = s + c.a_caso(0.30, 0.66)
                    e = fine if fine - e < 0.24 else e
                    if any(k == q and s < x <= e and z0 < z <= z1 for q, x, z in TOLTE):
                        buchi.append((k, s, e, z0, z1))
                        s = e
                        continue
                    pietra_dritta(c, k, s, e, z0, z1, (sg.tono_chiaro if fascia else sg.tono_scuro)(c, tempo(zm)), muschio * c.a_caso(0, 1), 0.05 if fascia else c.a_caso(-0.006, 0.018))
                    s = e
    # la malta dietro le pietre, con i vuoti delle aperture, delle pietre cadute e degli spigoli rotti
    vuoti = [(lato, -m, m, da, a) for lato, m, da, a in APERTURE] + buchi
    smusso = 0.36
    for k in range(8):
        corsi_rotti = [(z0, z1, rotto(k, (z0 + z1) / 2) > 0.03, rotto((k - 1) % 8, (z0 + z1) / 2) > 0.03) for z0, z1 in zip(quote[:-1], quote[1:])]
        for z0, z1, destra, sinistra in corsi_rotti:
            m0, m1 = ((lama(z) - 0.035) * TAN for z in (z0, z1))
            tagli = sorted((a, b) for lato, a, b, da, su in vuoti if lato == k and da - 0.01 < (z0 + z1) / 2 < su + 0.01)
            orli = [-1.0] + [v for t in tagli for v in t] + [1.0]
            for i in range(0, len(orli), 2):
                a, b = orli[i], orli[i + 1]
                a0, a1 = (-m0 + smusso * sinistra, -m1 + smusso * sinistra) if i == 0 else (a, a)
                b0, b1 = (m0 - smusso * destra, m1 - smusso * destra) if i == len(orli) - 2 else (b, b)
                x, z = np.array([a0, b0, b1, a1]), np.array([z0, z0, z1, z1])
                c.aggiungi("pietra", su_lato(k, x, 0.035, z), [[0, 1, 2, 3]], np.stack([x, z], 1)[None], MALTA * 0.95, False)
            if destra:  # in fondo allo spigolo rotto
                p = np.concatenate([su_lato(k, np.array([m0 - smusso]), 0.035, np.array([z0])), su_lato(k + 1, np.array([smusso - m0]), 0.035, np.array([z0])),
                                    su_lato(k + 1, np.array([smusso - m1]), 0.035, np.array([z1])), su_lato(k, np.array([m1 - smusso]), 0.035, np.array([z1]))])
                c.aggiungi("pietra", p, [[0, 1, 2, 3]], np.array([[(0, z0), (0.6, z0), (0.6, z1), (0, z1)]]), MALTA * 0.55, False)
        # fra un corso rotto e uno sano: il piano della malta, o dalla rottura si vedrebbe dentro la torre
        for (_, z, sotto_rotto, _), (_, _, sopra_rotto, _) in zip(corsi_rotti[:-1], corsi_rotti[1:]):
            if sotto_rotto == sopra_rotto:
                continue
            m0 = (lama(z) - 0.035) * TAN
            p = np.concatenate([su_lato(k, np.array([m0 - smusso, m0]), 0.035, np.full(2, z)), su_lato(k + 1, np.array([smusso - m0]), 0.035, np.array([z]))])
            c.aggiungi("pietra", p, [[2, 1, 0] if sotto_rotto else [0, 1, 2]], np.array([[(0, 0), (0.4, 0), (0.4, 0.4)]]), MALTA * 0.6, False)
    for k, a, b, z0, z1 in buchi:
        nicchia(c, k, (b - a) / 2, z0, z1, 0.13, 0.62, (a + b) / 2)
    for lato, m, da, a in APERTURE:
        if lato != PORTA or m < 0.3:
            nicchia(c, lato, m, da, a)


def nicchia(c, k, m, z0, z1, fondo=0.42, scuro=0.10, dove=0.0):
    """Le guance e il buio di una feritoia: una scatola aperta verso fuori."""
    q = np.array([(-m, 0.02, z0), (m, 0.02, z0), (m, 0.02, z1), (-m, 0.02, z1), (-m, fondo, z0), (m, fondo, z0), (m, fondo, z1), (-m, fondo, z1)])
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]
    p = su_lato(k, dove + q[:, 0], q[:, 1], q[:, 2])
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
                                                       - 0.026 * np.exp(-((y0 + p[:, 1] - y) / 0.34) ** 2) * (p[:, 2] > h * 0.5)], 1)
            pv.blocco(c, "pietra", (a - b + 0.015, y1 - y0 - 0.008, h - 0.002), usa, 0.024, 0.16, 0.002, 0.004, tinta_pietra(c, 0.97), dentro=0.32,
                      senza=((2, 0), (0, 0)), muschio=0.35 * c.a_caso(0, 1) * (1 - k / n))
    # i muretti: corsi piani, ognuno finisce due gradini più in là, con una lastra sopra ogni gradone
    for y0, y1 in ((y - 1.0, y - 0.8), (y + 0.8, y + 1.0)):
        for j in range(7):
            q0, q1 = SUOLO + j * 0.36 if j else SUOLO - 0.02, SUOLO + (j + 1) * 0.36
            da = x0 + 0.06 - max(0, j - 1) * 0.60
            fine = X + float(lama(max(q1, PIEDE))) + 0.02
            if y0 < y:  # dalla parte del mare si ferma contro il ripiano
                fine = pianta.RIPIANO[1]
            s = -0.14 if j == 5 and y0 > y else da  # l'ultimo corso arriva al muro della scala a giro
            while s - fine > 0.05:
                e = s - c.a_caso(0.32, 0.68)
                e = fine if e - fine < 0.24 else e
                if y0 > y and q0 > SOGLIA and (s + e) / 2 < -0.12:  # da qui parte la scala a giro
                    s = e
                    continue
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
    """Tre assi inchiodate al muro della scala con le tacche, la fune e la freccia di bronzo."""
    z0, z1, larga = 5.75, 13.30, 0.78
    k = bs.BOCCA[0]

    def su_lato(k, x, y, z):
        return globals()["su_lato"](k, x, y, z, pianta.GIRO.facciata(z))

    for i in range(3):
        a = -larga / 2 + i * larga / 3
        giu = c.a_caso(-0.03, 0.03)
        usa = lambda p, a=a, giu=giu: su_lato(k, a + 0.004 + p[:, 0], -0.075 + p[:, 1], z0 + giu + p[:, 2])
        pv.blocco(c, "legno", (larga / 3 - 0.008, 0.05, z1 - z0), usa, 0.008, 0.42, 0.001, 0.003, QUERCIA * c.a_caso(1.0, 1.2), fibra=2, dentro=0.3)
    for z in (z0 + 0.35, 8.2, 10.8, z1 - 0.35):  # i regoli che la tengono staccata dal muro, inchiodati
        for x in (-0.27, 0.0, 0.27):
            for q in (z,):
                borchia(c, su_lato(k, np.array([x]), np.array([-0.075]), np.array([q]))[0], (math.cos(k * math.pi / 4), math.sin(k * math.pi / 4), 0), 0.017)
    n = 24
    for i in range(n + 1):  # le tacche: lunga ogni tre, una spanna e mezzo l'una dall'altra
        z = z0 + 0.42 + i * (z1 - z0 - 0.84) / n
        lunga = 0.20 if i % 3 == 0 else 0.11
        usa = lambda p, z=z, l=lunga: su_lato(k, larga / 2 - 0.03 - l + p[:, 0], -0.079 + p[:, 1], z + p[:, 2])
        pv.blocco(c, "legno", (lunga, 0.008, 0.030), usa, 0.002, 0.3, 0.0, 0.0, (0.20, 0.15, 0.11), fibra=0, senza=((1, 1),))
    ferma = z0 + 0.62 + FERMO * (z1 - z0 - 1.5)
    zz = np.r_[14.42, 14.40, np.linspace(14.18, ferma + 0.12, 12)]
    dy = np.r_[0.55, 0.0, np.full(12, -0.115)]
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


def ripiano(c):
    """Il ripiano da cui si legge la marea: muratura piena dallo scoglio, lastre, parapetto. L'angolo verso il mare è rotto dal gelo."""
    x0, x1, y0, y1, q = pianta.RIPIANO
    cima, s = q + 0.90, 0.25
    faccia = {  # nome: dove comincia, da che parte corre, da che parte entra
        "mare": ((x0, y0), (1, 0), (0, 1)), "piazza": ((x1, y0), (0, 1), (-1, 0)), "largo": ((x0, y0 + 0.70), (0, -1), (1, 0)),
        "scala": ((x1, y1), (-1, 0), (0, -1))}
    varco = x1 - pianta.VARCO_RIPIANO

    def su(nome, p, a, z, spessore=0.0):
        (ox, oy), u, v = faccia[nome]
        t, w = a + p[:, 0], p[:, 1] - spessore
        return np.stack([ox + u[0] * t + v[0] * w, oy + u[1] * t + v[1] * w, z + p[:, 2]], 1)

    quote = np.r_[np.linspace(-0.05, SUOLO, 12), SUOLO + np.cumsum([0.34, 0.36, 0.33, 0.37, 0.35, 0.35]), q + np.cumsum([0.30, 0.31, 0.29])]
    cadute = []
    for j, (z0, z1) in enumerate(zip(quote[:-1], quote[1:])):
        sopra, h = z0 > q - 0.01, z1 - z0 - 0.012
        bagnato = 1 - 0.28 * math.exp(-max(z0, 0) / 0.9)
        verde = 0.8 * math.exp(-max(z0, 0) / 1.2) + 0.08
        lungo_mare = (x1 if z0 > SUOLO - 0.01 else 0.0) - x0
        # i cantonali: un pezzo solo, lungo da una parte e poi dall'altra
        capo = {}
        for spigolo in ("sud_est", "sud_ovest"):
            lunga = (j + (spigolo == "sud_est")) % 2
            a, b = (0.52, s) if lunga else (0.27, 0.46)
            if spigolo == "sud_est" and z0 < SUOLO - 0.01:
                capo[spigolo] = (0.0, 0.0)  # sotto il piano della banchina il muro continua dritto
                continue
            capo[spigolo] = (a, b)
            rovina = {"sud_est": 0.17 * math.exp(-((z0 - q - 0.2) / 0.75) ** 2), "sud_ovest": 0.07}[spigolo]
            seme = c.a_caso(0, 6)
            entrato = [np.zeros(0)]

            def porta(p, a=a, b=b, z0=z0, est=spigolo == "sud_est", rovina=rovina, seme=seme):
                fuori = p[:, 0] + p[:, 1]
                morso = np.clip(rovina * (1 + 0.5 * np.sin(p[:, 2] * 27 + seme) + 0.3 * np.sin(p[:, 2] * 63 + seme * 2)) - fuori, 0, None)
                entrato[0] = morso * 0.7
                u, v = p[:, 0] + morso / 2, p[:, 1] + morso / 2
                return np.stack([x1 - u if est else x0 + u, y0 + v, z0 + 0.006 + p[:, 2]], 1)
            tinta = tinta_pietra(c, 1.05) * bagnato
            if spigolo == "sud_est" and z0 > q + 0.25:  # le due cadute dal parapetto
                cadute.append((a, b, h, tinta))
                continue
            pv.blocco(c, "pietra", (a - 0.006, b - 0.006, h), porta, 0.030, 0.055 if rovina > 0.03 else 0.14, 0.005, 0.010, tinta, dentro=0.35, muschio=verde * c.a_caso(0, 1))
            if spigolo == "sud_est":  # specchiata: le facce guardano dentro
                p, f, uv, t, l = c.parti["pietra"][-1]
                c.parti["pietra"][-1] = (p, f[:, ::-1], uv[:, ::-1], t, l)
            chiara_la_rottura(c, entrato[0])
            gira_la_vena(c)
        tratti = [("mare", capo["sud_ovest"][0], lungo_mare - capo["sud_est"][0])]
        if z0 > SUOLO - 0.01:
            tratti.append(("piazza", capo["sud_est"][1], y1 - y0))
        tratti.append(("largo", 0.0, 0.70 - capo["sud_ovest"][1]))
        if z1 > 4.0:  # sopra i gradini della porta
            tratti.append(("scala", s, varco))
        for nome, a, fine in tratti:
            while fine - a > 0.05:
                e = a + c.a_caso(0.30, 0.66)
                e = fine if fine - e < 0.24 else e
                sb = c.a_caso(-0.004, 0.016)
                pv.blocco(c, "pietra", (e - a - 0.012, s, h), lambda p, nome=nome, a=a, z0=z0, sb=sb: su(nome, p, a + 0.006, z0 + 0.006, sb), 0.030, 0.20, 0.005, 0.010,
                          tinta_pietra(c) * bagnato, dentro=0.35, muschio=verde * c.a_caso(0, 1), senza=() if sopra else ((1, 1),))
                a = e
    # la malta dietro le facce, fino al piano
    for nome, a, b, z0, z1 in (("mare", 0.05, -x0 - 0.02, -0.05, SUOLO), ("mare", 0.05, x1 - x0 - 0.05, SUOLO, q - 0.02), ("piazza", 0.05, y1, SUOLO, q - 0.02), ("scala", 0.05, varco, SUOLO, q - 0.02), ("largo", 0.0, 0.66, -0.05, q - 0.02)):
        p = np.array([(a, 0.05, 0), (b, 0.05, 0), (b, 0.05, z1 - z0), (a, 0.05, z1 - z0)])
        c.aggiungi("pietra", su(nome, p, 0.0, z0), [[0, 1, 2, 3]], p[:, [0, 2]][None], MALTA * 0.9, False)
    # la copertina: si ferma dove l'angolo è caduto
    for nome, a, fine in (("mare", 0.0, x1 - x0 - 0.62), ("piazza", 0.55, y1 - y0), ("scala", s, varco), ("largo", 0.0, 0.70 - s)):
        while fine - a > 0.05:
            e = a + c.a_caso(0.6, 0.9)
            e = fine if fine - e < 0.4 else e
            pv.blocco(c, "pietra", (e - a - 0.008, s + 0.07, 0.10), lambda p, nome=nome, a=a: su(nome, p, a + 0.004, cima, 0.035), 0.022, 0.14, 0.004, 0.008, tinta_pietra(c, 1.08), dentro=0.25, muschio=0.4 * c.a_caso(0, 1))
            a = e
    # le lastre del ripiano
    for a0, a1, b0, b1, z in ((x0 + s, x1 - s, y0 + s, y1, q),):
        letto = np.array([(a0, b0 + 0.02, z - 0.05), (a1 - 0.02, b0 + 0.02, z - 0.05), (a1 - 0.02, b1, z - 0.05), (a0, b1, z - 0.05)])
        c.aggiungi("pietra", letto, [[0, 1, 2, 3]], letto[None, :, :2], MALTA * 0.7, False)
        a = a0
        while a1 - a > 0.05:
            e = a1 if a1 - a < 0.80 else a + c.a_caso(0.45, 0.60)
            b = b0 - (c.a_caso(0, 0.3) if z == q else 0)
            while b1 - b > 0.05:
                g = b + c.a_caso(0.55, 0.85)
                g = b1 if b1 - g < 0.35 else g
                u0, u1 = max(b, b0), g
                m = np.array([(a + e) / 2 - X, (u0 + u1) / 2 - Y])
                if u1 - u0 > 0.05 and max(abs(m).max(), abs(m).sum() / math.sqrt(2)) > RAGGIO - 0.45:
                    pv.blocco(c, "pietra", (e - a - 0.008, u1 - u0 - 0.008, 0.14), (a + 0.004, u0 + 0.004, z - 0.138 - c.a_caso(0, 0.008)), 0.018, 0.22, 0.003, 0.006,
                              tinta_pietra(c, 0.90), dentro=0.32, muschio=0.35 * c.a_caso(0, 1), senza=((2, 0),))
                b = g
            a = e
    # l'alzata verso la scala
    for a0, a1 in ((-1.70, -1.22), (-1.22, pianta.VARCO_RIPIANO)):
        pv.blocco(c, "pietra", (a1 - a0 - 0.01, 0.2, 0.74), (a0 + 0.005, y1 - 0.2, q - 0.145 - 0.74), 0.025, 0.2, 0.004, 0.008, tinta_pietra(c, 0.95), dentro=0.35, senza=((1, 0),))
    # le due pietre cadute: una sul ripiano, nell'angolo, una di sotto sulla banchina
    for (a, b, h, tinta), (px, py, pz), giro, piega in zip(cadute, ((-0.02, 0.52, q), (x1 + 0.24, 0.42, SUOLO)), (0.7, 1.35), (0.12, -0.08)):
        co, si = math.cos(giro), math.sin(giro)

        def porta(p, a=a, b=b):
            r = p - (a / 2, b / 2, 0)
            morso = np.clip(0.13 - p[:, 0] - p[:, 1], 0, None)[:, None] / 2
            r = r + morso * (1, 1, 0)
            z = r[:, 2] + piega * r[:, 0] + abs(piega) * a / 2 - 0.01
            return np.stack([px + r[:, 0] * co - r[:, 1] * si, py + r[:, 0] * si + r[:, 1] * co, pz + z], 1)
        pv.blocco(c, "pietra", (a, b, h), porta, 0.035, 0.06, 0.007, 0.014, tinta, dentro=0.2, muschio=0.2)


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


def mensole(c):
    """Cinque per lato e una piegata su ogni spigolo: pietre che sporgono a quarto di cerchio e portano la galleria."""
    alta, lunga = MURO_ALTO - MENSOLE - 0.06, GALLERIA - COLLO - 0.10

    def sporge(y, z):
        return 0.10 - y / 0.6 * (0.16 + (lunga - 0.06) * np.sin(np.clip(z / alta, 0, 1) * math.pi / 2) ** 1.4)

    for k in range(8):
        for x in np.linspace(-0.84, 0.84, 5):
            def porta(p, k=k, x=x):
                return su_lato(k, x - 0.10 + p[:, 0], sporge(0.6 - p[:, 1], p[:, 2]), MENSOLE + 0.06 + p[:, 2], COLLO)
            pv.blocco(c, "pietra", (0.20, 0.6, alta), porta, 0.022, 0.19, 0.003, 0.006, tinta_pietra(c, 1.04), dentro=0.3, senza=((1, 1),))

        def porta(p, k=k):
            return su_spigolo(k, p[:, 0] - 0.12, sporge(0.6 - p[:, 1], p[:, 2]), MENSOLE + 0.06 + p[:, 2], COLLO)
        pv.blocco(c, "pietra", (0.24, 0.6, alta), porta, 0.022, 0.19, 0.003, 0.006, tinta_pietra(c, 1.06), dentro=0.3, senza=((1, 1),))


def balaustra(c):
    """Tre corsi e una copertina fra le colonne; dove arriva la scala a giro un varco."""
    largo, esterno = 0.20, GALLERIA
    for k in range(8):
        m = esterno * TAN - 0.13
        tratti = [(-m, -pianta.VARCO), (pianta.VARCO, m)] if k == VARCO else [(-m, m)]
        for a, b in tratti:
            # l'anima di malta: senza, fra un corso e l'altro si vedeva il cielo
            anima = lambda p, k=k, a=a: su_lato(k, a + 0.03 + p[:, 0], 0.035 + p[:, 1], PIANO + p[:, 2], esterno)
            gr.cassa(c, "pietra", (b - a - 0.06, largo - 0.07, 0.90), anima, 0.01, 0.4, 0.0, 0.0, MALTA * 0.75)
            z = PIANO - 0.004
            for j, h in enumerate((0.31, 0.29, 0.28)):
                s = a
                while b - s > 0.05:
                    e = s + c.a_caso(0.34, 0.62)
                    e = b if b - e < 0.24 else e
                    sb = c.a_caso(-0.004, 0.010)
                    usa = lambda p, k=k, s=s, z=z, sb=sb: su_lato(k, s + 0.005 + p[:, 0], p[:, 1] * (largo + 2 * sb) / largo - sb, z + 0.004 + p[:, 2], esterno)
                    pv.blocco(c, "pietra", (e - s - 0.010, largo, h - 0.008), usa, 0.024, 0.20, 0.004, 0.008, tinta_pietra(c, 1.0), dentro=0.32, muschio=0.15 * c.a_caso(0, 1), senza=((2, 0),))
                    s = e
                z += h
            s = a
            while b - s > 0.05:
                e = s + c.a_caso(0.62, 0.95)
                e = b if b - e < 0.40 else e
                scheggia = c.a_caso(0.05, 0.12) if k in (4, 5, 6) else c.a_caso(0.0, 0.05)

                def usa(p, k=k, s=s, z=z, scheggia=scheggia, w=e - s):
                    alto = np.clip((p[:, 2] - 0.04) / 0.07, 0, 1)
                    giu = scheggia * np.clip(1 - p[:, 0] / (scheggia * 2.4 + 0.01), 0, 1) * (0.7 + 0.3 * np.sin(p[:, 1] * 43 + s * 9)) * alto
                    return su_lato(k, s + 0.004 + p[:, 0], p[:, 1] - 0.03, z + 0.002 + p[:, 2] - giu, esterno)
                if not (k == 5 and s < 0.1 < e):  # una copertina manca, dal lato del vento
                    pv.blocco(c, "pietra", (e - s - 0.008, largo + 0.06, 0.115), usa, 0.022, 0.09 if scheggia > 0.05 else 0.2, 0.004, 0.007, tinta_pietra(c, 1.08), dentro=0.25, muschio=0.35 * c.a_caso(0, 1), senza=((2, 0),))
                s = e


def lanterna(c):
    """La galleria e il piano del fuoco: mensole, cornice, lastre, balaustra, otto colonne, architrave, braciere."""
    mensole(c)
    anello_ottagono(c, COLLO - 0.30, GALLERIA - 0.06, MURO_ALTO, PIANO - 0.20, 0.72, 1.05, sotto=True, sopra=False)
    anello_ottagono(c, GALLERIA - 0.54, GALLERIA + 0.02, PIANO - 0.20, PIANO, 0.72, 1.08, 0.35, sotto=True)
    balaustra(c)
    # lastre del piano, che pendono appena verso fuori, e la botola di chi sale da dentro
    dentro = GALLERIA - 0.56
    for i in range(12):
        a = -3.01 + i * 0.503
        for b in np.arange(-3.15, 2.6, 0.70):
            m = np.array([a + 0.25, b + 0.35])
            if abs(m).max() > dentro or abs(m).sum() > dentro * 1.40 or (-1.8 < m[0] < -0.55 and abs(m[1]) < 0.45):
                continue
            pv.blocco(c, "pietra", (0.495, 0.692, 0.10), (X + a, Y + b, PIANO - 0.105 - c.a_caso(0, 0.006)), 0.016, 0.3, 0.002, 0.004, tinta_pietra(c, 0.82), dentro=0.3, senza=((2, 0),))
    t = np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8
    letto = np.r_[np.stack([X + np.cos(t) * 3.3, Y + np.sin(t) * 3.3, np.full(8, PIANO - 0.03)], 1), [(X, Y, PIANO - 0.03)]]
    f = np.array([[i, (i + 1) % 8, (i + 2) % 8, 8] for i in range(0, 8, 2)])
    c.aggiungi("pietra", letto, f, letto[f][:, :, :2], MALTA * 0.7, False)
    for i in range(5):
        gr.legno((X - 1.76, Y - 0.36 + i * 0.18, PIANO + 0.002), (X - 0.76, Y - 0.36 + i * 0.18, PIANO + 0.002), 0.172, 0.045, c, 0.9)
    for dx in (-1.55, -0.92):
        gr.legno((X + dx, Y - 0.42, PIANO + 0.036), (X + dx, Y + 0.42, PIANO + 0.036), 0.08, 0.03, c, 0.8)
    pv.anello(c, np.zeros(3), 0.06, 0.009, lambda p: p + (X - 1.24, Y, PIANO + 0.036), "ferro", FERRO, 14, 5)
    # le colonne: zoccolo, fusto smussato, capitello
    for k in range(8):
        a = (k + 0.5) * math.pi / 4
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])

        def in_piedi(p, larga, z, sbanda=0.0):
            u, v = p[:, 0] - larga / 2, p[:, 1] - larga / 2
            q = d * COLONNA + u[:, None] * n + v[:, None] * -d
            return np.stack([X + q[:, 0], Y + q[:, 1], z + p[:, 2]], 1)

        quote = [(0.46, 0.0, 0.20), (0.35, 0.20, 0.80), (0.35, 0.80, 1.42), (0.35, 1.42, 1.94), (0.35, 1.94, 2.38), (0.45, 2.38, 2.60)]
        for larga, z0, z1 in quote:
            pv.blocco(c, "pietra", (larga, larga, z1 - z0 - 0.006), lambda p, l=larga, z0=z0, f=in_piedi: f(p, l, PIANO + z0), 0.040 if larga < 0.4 else 0.024, 0.2, 0.004, 0.007,
                      tinta_pietra(c, 1.04), dentro=0.25)
    for k in range(8):  # l'architrave: un masso per lato, da colonna a colonna, tagliato a quartabuono
        ap, fondo = GALLERIA, 0.40
        lungo = 2 * ap * TAN

        def porta(p, k=k):
            stretto = (ap - p[:, 1]) / ap
            return su_lato(k, (p[:, 0] - lungo / 2 + 0.004) * stretto, p[:, 1], PIANO + 2.60 + p[:, 2], ap)
        pv.blocco(c, "pietra", (lungo - 0.008, fondo, GRONDA - 0.10 - PIANO - 2.60), porta, 0.030, 0.22, 0.005, 0.010, tinta_pietra(c, 1.02), dentro=0.25, muschio=0.1 * c.a_caso(0, 1))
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


# ardesie portate via dal vento: falda, fila dalla gronda, dove lungo la fila
# il foro del fumo in cima: mezza larghezza dell'apertura, orlo del cappello che la ripara, quanto sta alzato e quanto è alto
FORO, CAPPELLO, ALZATO, PUNTA = 0.72, 1.02, 0.42, 0.40
VOLATE = [(5, 3, 0.35), (5, 4, 0.30), (6, 6, -0.55), (7, 2, 1.0), (4, 5, 0.1)]


def tetto(c):
    """Otto falde d'ardesia sulla loro orditura; gli spigoli coperti da canali di bronzo battuto. In cima il foro da cui esce il fumo
    del fuoco, sotto un cappello di bronzo su otto pilastrini che lo ripara dalla pioggia, e la palla."""
    ap0, z0, z1 = 3.75, GRONDA - 0.02, COLMO
    lungo = math.hypot(ap0, z1 - z0)
    su = np.array([-ap0, z1 - z0]) / lungo
    fuori = np.array([su[1], -su[0]])
    esposta = 0.225
    fine = lungo * (1 - FORO / ap0)  # le falde si fermano all'orlo del foro
    for k in range(8):
        for i in range(int(math.ceil(lungo / esposta))):
            s = -0.05 + i * esposta
            mezzo0 = (ap0 - max(s, 0) * ap0 / lungo) * TAN
            if s > fine - 0.10:
                break
            h = min(esposta * 1.9, fine - s + 0.02)
            x = -mezzo0 - c.a_caso(0, 0.2)
            while x < mezzo0:
                w = c.a_caso(0.20, 0.36)
                a, b = max(x, -mezzo0), min(x + w, mezzo0)
                x += w
                if b - a < 0.05:
                    continue
                if any(k == q and i == j and a < v < b for q, j, v in VOLATE):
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
                gr.cassa(c, "ardesia", (b - a - 0.006, h, 0.022 * c.a_caso(0.8, 1.3)), porta, 0.007, 0.24, 0.003, 0.003, tinta, senza=((2, 0), (1, 1)), dentro=0.15)
        # il tavolato sotto, che si vede da chi sta al fuoco e dalla banchina
        for i in range(6):
            s0, s1 = fine * i / 6, fine * (i + 1) / 6
            r = np.array([ap0 + su[0] * s for s in (s0, s0, s1, s1)])
            z = np.array([z0 + su[1] * s for s in (s0, s0, s1, s1)]) - 0.004
            x = np.array([-1, 1, 1, -1]) * r * TAN
            uv = np.stack([np.array([s0, s0, s1, s1]), x], 1)[None]
            c.aggiungi("legno", su_lato(k, x, np.zeros(4), z, r)[::-1], [[0, 1, 2, 3]], uv[:, ::-1] + c.caso.random(2), QUERCIA * c.a_caso(0.45, 0.6) * (1 - 0.62 * ((i + 0.5) / 6) ** 2), False)  # fuliggine verso il foro
        # il puntone sotto lo spigolo, dalla gronda al colmo, e il canale di bronzo sopra
        a = (k + 0.5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0]) / math.cos(math.pi / 8)
        basso, cima = np.array([X, Y, z0]) + d * ap0, np.array([X, Y, z1])
        v = (cima - basso) / np.linalg.norm(cima - basso)
        orlo = basso + (cima - basso) * (1 - FORO / ap0)
        gr.legno(basso + v * 0.03 - (0, 0, 0.075), orlo - (0, 0, 0.075), 0.09, 0.12, c, 0.85)
        punti = [basso - v * 0.05 + (orlo + v * 0.05 - basso) * t + (0, 0, 0.062) for t in np.linspace(0, 1, 9)]
        pv.filo(c, punti, 0.036, "ferro", np.array([0.36, 0.38, 0.30]) * c.a_caso(0.85, 1.1), 7)
        # la tavola di gronda
        r = ap0 - 0.02
        p0, p1 = su_lato(k, np.array([-r * TAN, r * TAN]), np.zeros(2), np.full(2, z0 - 0.045), r)
        gr.legno(p0, p1, 0.035, 0.11, c, 0.9, passo=0.7)
    centro = lambda p: p + (X, Y, 0)
    # il telaio del foro, annerito dal fumo, e la scossalina che tiene fuori l'acqua delle falde
    zf = z0 + (z1 - z0) * (1 - FORO / ap0)
    for k in range(8):
        m = FORO * TAN
        p0, p1 = su_lato(k, np.array([-m, m]), np.zeros(2), np.full(2, zf - 0.02), FORO)
        gr.legno(p0, p1, 0.075, 0.17, c, 0.34, passo=0.4)
        a = (k + 0.5) * math.pi / 4
        d = np.array([math.cos(a), math.sin(a), 0]) / math.cos(math.pi / 8)
        piede = np.array([X, Y, zf + 0.02]) + d * (FORO + 0.01)
        gr.legno(piede, piede + (0, 0, ALZATO + 0.06), 0.075, 0.075, c, 0.42, passo=0.3)
        angolo = np.array([X, Y, 0]) + d * (FORO + 0.07)
        pv.filo(c, [angolo + (0, 0, zf + 0.075), su_lato(k + 1, np.zeros(1), np.zeros(1), np.full(1, zf + 0.075), FORO + 0.07)[0],
                    np.array([X, Y, zf + 0.075]) + np.array([math.cos(a + math.pi / 4), math.sin(a + math.pi / 4), 0]) / math.cos(math.pi / 8) * (FORO + 0.07)], 0.028, "ferro", BRONZO * 0.8, 6)
    # il cappello: lamiera di bronzo battuta a cono, nera sotto
    zc = zf + ALZATO
    pv.tornito(c, [(CAPPELLO - 0.02, zc - 0.035), (CAPPELLO, zc - 0.03), (CAPPELLO, zc), (0.62, zc + PUNTA * 0.34), (0.30, zc + PUNTA * 0.68), (0.10, zc + PUNTA * 0.93), (0.0, zc + PUNTA)], centro, "ferro", BRONZO * (0.78, 0.84, 0.86), 24)
    pv.tornito(c, [(0.0, zc + PUNTA - 0.05), (0.60, zc + PUNTA * 0.30), (CAPPELLO - 0.02, zc - 0.035)], centro, "ferro", FERRO * 0.35, 24)
    z1 = zc + PUNTA
    pv.tornito(c, [(0.24, z1 - 0.06), (0.20, z1 + 0.052), (0.085, z1 + 0.114), (0.07, z1 + 0.210), (0.11, z1 + 0.236), (0.07, z1 + 0.263), (0.12, z1 + 0.298), (0.175, z1 + 0.376),
                   (0.185, z1 + 0.438), (0.15, z1 + 0.525), (0.07, z1 + 0.586), (0.03, z1 + 0.647), (0.0, z1 + 0.700)], centro, "ferro", BRONZO, 24)


MEZZO = 9.40  # da qui in su il fusto è un pezzo a parte: dalla banchina basta la sua versione lontana


def parte_del_fusto(c, alta):
    """Le pietre sopra o sotto MEZZO, con gli stessi numeri a caso: ogni pietra sta in un pezzo solo."""
    fusto(c)
    c.parti["pietra"] = [q for q in c.parti["pietra"] if (np.mean(np.asarray(q[0])[:, 2]) > MEZZO) == alta]


def muro_alto(c):
    parte_del_fusto(c, True)
    sg.intonaco(c, MEZZO, MENSOLE + 0.04, 0.16 if pv.blocco is gr.cassa else 0.055)
    bs.togli(c)


def muro_basso(c):
    parte_del_fusto(c, False)
    sg.intonaco(c, sg.CALCE_DA, MEZZO + 0.02, 0.16 if pv.blocco is gr.cassa else 0.055)
    bs.togli(c)
    porta_verde(c)
    tavola_di_marea(c)


# quanto scuriscono smussi e giunte, che la pietra a spigoli vivi non ha: misurato nel gioco sullo stesso pezzo di muro
OMBRA_DELLE_GIUNTE = np.array([0.80, 0.80, 0.75])
medie = {}


def tinta_media(c, materiale="pietra"):
    """Il colore della pietra, pesato sulla superficie."""
    somma, area = np.zeros(3), 1e-9
    for p, f, _, tinta, _ in c.parti[materiale]:
        q, t = np.asarray(p)[np.asarray(f)], np.asarray(tinta)[np.asarray(f)].mean(1)
        a = np.linalg.norm(np.cross(q[:, 2] - q[:, 0], q[:, -1] - q[:, 1]), axis=1)
        somma, area = somma + (t * a[:, None]).sum(0), area + a.sum()
    return somma / area


def tutto(prefisso, conti):
    for i, nome, fai in ((0, "TorreMuro", muro_basso), (0, "TorreMuroAlto", muro_alto), (1, "TorreScala", scala), (2, "TorreFuoco", lanterna), (3, "TorreTetto", tetto), (4, "TorreRipiano", ripiano), (7, "TorreGiro", sg.scala),
                         (8, "TorreBase", bs.verso_il_paese), (9, "TorreBaseMare", bs.verso_il_largo)):
        c = Cantiere(900 + i)
        fai(c)
        if nome in ("TorreFuoco", "TorreRipiano"):
            bs.togli(c)
        if not nome.startswith("TorreBase"):  # la base ha il suo, con la marea
            sg.intemperie(c, nome in ("TorreFuoco", "TorreTetto"))
        for m in bs.PIETRE:
            if not c.parti[m]:
                continue
            if not prefisso:
                medie[nome, m] = tinta_media(c, m)
            elif medie[nome, m].any():  # senza giunte scure la pietra lontana verrebbe più chiara: il cambio si vedrebbe
                giusta = OMBRA_DELLE_GIUNTE * medie[nome, m] / tinta_media(c, m)
                c.parti[m] = [(p, f, uv, t * giusta, liscio) for p, f, uv, t, liscio in c.parti[m]]
        o = c.finisci(prefisso + nome)
        conti[prefisso + nome] = sum(len(p.vertices) - 2 for p in o.data.polygons)


def ombre(conti):
    """Corpi pieni un dito dentro le pietre: la stessa ombra dei blocchi, con cento triangoli."""
    t = np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8
    otto = lambda ap, z: np.stack([X + np.cos(t) * ap / math.cos(math.pi / 8), Y + np.sin(t) * ap / math.cos(math.pi / 8), np.full(8, z)], 1)
    muro, alto, fuoco, sopra, base, passi, sotto = Cantiere(0), Cantiere(0), Cantiere(0), Cantiere(0), Cantiere(0), Cantiere(0), Cantiere(0)
    gr.prisma(muro, otto(float(lama(PIEDE)) - 0.04, PIEDE - 1), otto(float(lama(MEZZO)) - 0.04, MEZZO))
    gr.prisma(alto, otto(float(lama(MEZZO)) - 0.04, MEZZO), otto(COLLO - 0.04, MENSOLE))
    gr.prisma(alto, otto(COLLO - 0.04, MENSOLE), otto(COLLO - 0.04, MURO_ALTO))
    gr.prisma(fuoco, otto(COLLO, MENSOLE + 0.10), otto(GALLERIA - 0.12, MURO_ALTO))
    gr.prisma(fuoco, otto(GALLERIA - 0.04, PIANO - 0.38), otto(GALLERIA - 0.04, PIANO - 0.03))
    for k in range(8):
        d = np.array([math.cos(t[k]), math.sin(t[k])])
        n = np.array([-d[1], d[0]])
        giro = [np.array([X, Y]) + d * (COLONNA + a) + n * b for a, b in ((-0.15, -0.15), (0.15, -0.15), (0.15, 0.15), (-0.15, 0.15))]
        gr.prisma(fuoco, [(*q, PIANO - 0.05) for q in giro], [(*q, PIANO + 2.62) for q in giro])
        m = GALLERIA * TAN - 0.05
        for a, b in ((-m, -pianta.VARCO), (pianta.VARCO, m)) if k == VARCO else ((-m, m),):
            giro = su_lato(k, np.array([a, a, b, b]), np.array([0.17, 0.03, 0.03, 0.17]), np.full(4, PIANO), GALLERIA)[:, :2]
            gr.prisma(fuoco, [(*q, PIANO - 0.05) for q in giro], [(*q, PIANO + 0.96) for q in giro])
        giro = su_lato(k, np.array([-m, -m, m, m]), np.array([0.36, 0.04, 0.04, 0.36]), np.full(4, PIANO), GALLERIA)[:, :2]
        gr.prisma(fuoco, [(*q, PIANO + 2.63) for q in giro], [(*q, GRONDA - 0.12) for q in giro])
    zf = GRONDA - 0.02 + (COLMO - GRONDA + 0.02) * (1 - FORO / 3.75)
    gr.prisma(sopra, otto(3.73, GRONDA - 0.05), otto(FORO, zf - 0.03))
    gr.prisma(sopra, otto(CAPPELLO - 0.02, zf + ALZATO), otto(0.05, zf + ALZATO + PUNTA - 0.03))
    x0, x1, y0, y1, q = pianta.RIPIANO
    for a, b, d, e, z in ((x0, x1, y0, y1, q), (x0, x1 - 0.55, y0, 0.25, q + 0.95), (x1 - 0.25, x1, 0.5, y1, q + 0.95), (pianta.VARCO_RIPIANO, x1 - 0.2, y1 - 0.25, y1, q + 0.95)):
        a, b, d, e = a + 0.04, b - 0.04, d + 0.04, e - 0.04
        giro = [(a, d), (b, d), (b, e), (a, e)]
        gr.prisma(base, [(*v, 0.0 if z == q else q - 0.1) for v in giro], [(*v, z - 0.05) for v in giro])
    sg.ombra(passi)
    bs.ombra(sotto)
    for c, nome in ((muro, "Ombra_TorreMuro"), (alto, "Ombra_TorreMuroAlto"), (fuoco, "Ombra_TorreFuoco"), (sopra, "Ombra_TorreTetto"), (base, "Ombra_TorreRipiano"), (passi, "Ombra_TorreGiro"), (sotto, "Ombra_TorreBase")):
        o = c.finisci(nome)
        conti[nome] = sum(len(p.vertices) - 2 for p in o.data.polygons)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    conti = {}
    tutto("", conti)
    gr.alla_buona()
    tutto("Lontano_", conti)
    gr.alla_buona(vero=True)
    ombre(conti)
    print({k: v.round(3).tolist() for k, v in medie.items()})
    print(json.dumps(conti), "vicino", sum(v for k, v in conti.items() if not k.startswith("Lontano")), "lontano", sum(v for k, v in conti.items() if k.startswith("Lontano")))


if __name__ == "__main__":
    import torre  # la stessa copia che usa scala_a_giro

    torre.costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
