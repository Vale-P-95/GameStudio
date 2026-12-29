"""Quello che si vede dove Wren non passa: vele e reti stese, graticci, parapetti, sbarre, una siepe di ginestrone.

    python3 protezioni.py USCITA.glb PIANTE.tres

In questo scenario sui tetti non si cammina. Le barriere (`argini` in zone_grigio.json) la fermano, e qui ognuna ha il suo
perche': davanti alla veleria si stendono le vele e le reti da rattoppare, sulla terrazza dei pescatori le reti ad asciugare
al vento di mare; i graticci di castagno sui muri della scala della porta tengono il vento e le ceste sul lato giusto;
sopra la tettoia dei cavatori il ginestrone tiene lontane le pecore dal ciglio. Si vestono con i materiali del porto.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
import riva  # noqa: E402
from barche import TELA  # noqa: E402
from gru_ruota import FERRO, QUERCIA, borchia  # noqa: E402
from pezzi_interni import CASTAGNO, CORDA, filo_grosso, nodo  # noqa: E402

RADICE = QUI.parents[3]
DATI = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
PORTO = json.loads((RADICE / "src/levels/narrows_porto/data/porto_grigio.json").read_text())
GRIGIO = CASTAGNO * (1.15, 1.35, 1.6)  # legno di mare, sbiancato da sale e sole
CATRAME = CORDA * (0.52, 0.42, 0.34)  # le reti si tingono con la corteccia: scure e bruno rosse
OCRA = TELA * (0.92, 0.72, 0.50)  # le vele da lavoro, conciate con l'ocra
pv.LATI["tela"], pv.CURVA["tela"] = 0.9, 1.6
LONTANO = False


def palo(c, da, a, grosso, colore=GRIGIO):
    t = np.linspace(0, 1, 4 if LONTANO else 9)
    p = np.asarray(da, float) + t[:, None] * (np.asarray(a, float) - np.asarray(da, float))
    p[1:-1] += c.caso.normal(0, 0.006, (len(t) - 2, 3))
    filo_grosso(c, p, grosso * (1.06 - 0.18 * t) * (1 + 0.05 * np.sin(t * 17 + c.a_caso(0, 6))), "legno", colore * c.a_caso(0.85, 1.1), 6 if LONTANO else 11, 0.004)


def lega(c, dove, asse, raggio, corda=0.009, giri=4):
    if not LONTANO:
        nodo(c, dove, asse, raggio, corda, giri)


def cima(c, a, b, cala, raggio=0.011, colore=CORDA):
    """Una cima tesa fra due punti, che cala al centro di `cala`."""
    t = np.linspace(0, 1, 7 if LONTANO else 25)[:, None]
    pv.filo(c, np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t - np.c_[0 * t, 0 * t, cala * 4 * t * (1 - t)], raggio, "corda", colore, 6)


def antenne(c, xs, y, z, alto):
    """Pali piantati nella copertina del parapetto, in una scarpa di ferro con due zanche nel muro."""
    for x in xs:
        palo(c, (x, y, z - 0.06), (x + c.a_caso(-0.05, 0.05), y + c.a_caso(-0.03, 0.03), z + alto + c.a_caso(0.06, 0.34)), c.a_caso(0.043, 0.054))
        pv.anello(c, (x, y, z + 0.075), 0.060, 0.010, lambda p: p, "ferro", FERRO, 16, 5, 2.4)
        for s in (-1, 1):
            pv.blocco(c, "ferro", (0.05, 0.010, 0.24), (x - 0.025, y + s * 0.232 - 0.005, z - 0.27), 0.002, 0.3, 0.0004, 0.001, FERRO)
            pv.blocco(c, "ferro", (0.05, 0.180, 0.010), (x - 0.025, y + (s * 0.145) - 0.090, z + 0.010), 0.002, 0.3, 0.0004, 0.001, FERRO)
            if not LONTANO:
                borchia(c, (x, y + s * 0.238, z - 0.19), (0, s, 0), 0.013)


def rete(c, x0, x1, y, su, giu, cala, seme, colore=CATRAME, maglia=0.085):
    """Una rete da pesca ad asciugare: tenuta su in pochi punti ricade a festoni, si raccoglie in pieghe e in basso si ammucchia sul muro.

    `cala`: di quanto scende fra un legaccio e l'altro. I punti dove e' legata non sono mai a distanze uguali.
    """
    larga = x1 - x0
    caso = np.random.default_rng(int(seme * 100) + 7)
    n = max(2, round(larga / 1.15))
    capi = np.r_[0, np.sort((np.arange(1, n) + caso.uniform(-0.28, 0.28, n - 1)) / n), 1]
    quote = np.r_[0, caso.uniform(0.0, 0.10, n - 1), 0]  # la cima sotto il peso cede un po'
    fasi = caso.uniform(0, 6.28, 6)

    def stende(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        k = np.clip(np.searchsorted(capi, u, "right") - 1, 0, n - 1)
        t = (u - capi[k]) / (capi[k + 1] - capi[k])
        catena = 4 * t * (1 - t)
        largo = (capi[k + 1] - capi[k]) * n
        alto = su - quote[k] * (1 - t) - quote[k + 1] * t - cala * largo * catena ** 0.85
        # vicino ai legacci la rete e' raccolta: le maglie si stringono e scendono dritte, a colonna
        stretta = t + 0.115 * np.sin(2 * np.pi * t) * np.exp(-1.6 * v)
        x = x0 + larga * (capi[k] + (capi[k + 1] - capi[k]) * stretta) + 0.05 * np.sin(v * 4 + fasi[0]) * v
        pieghe = np.sin(u * larga * 9.5 + fasi[1] + 1.3 * v) * 0.050 + np.sin(u * larga * 21 + fasi[2] - v) * 0.020
        fondo = giu + 0.07 + 0.10 * np.sin(u * larga * 1.7 + fasi[3]) + 0.05 * np.sin(u * larga * 4.6 + fasi[4])
        z = alto + (fondo - alto) * (v + 0.05 * np.sin(np.pi * v) * np.sin(u * larga * 3.1 + fasi[5]))
        return np.stack([x, y + 0.03 + pieghe * (0.35 + 0.9 * v) + 0.10 * np.sin(np.pi * v) * catena + 0.05 * v, np.maximum(z, giu + 0.02)], -1)

    m = maglia * (2.0 if LONTANO else 1)
    nu, nv = max(4, int(larga * 1.55 / m)), max(3, int((su - giu) / m))
    for verso in (1, -1):
        for i in range(-nv, nu + nv + 1):
            v = np.linspace(0, 1, nv + 1)
            u = (i + verso * v * nv) / nu
            si = (u >= -1e-6) & (u <= 1 + 1e-6)
            if si.sum() > 1:
                pv.filo(c, stende(np.clip(u[si], 0, 1), v[si]), 0.0056 if LONTANO else 0.0030, colore=colore * c.a_caso(0.70, 1.15), k=3)
    t = np.linspace(0, 1, 6 * n if LONTANO else 14 * n)
    for v, grosso in ((0.0, 0.012), (1.0, 0.009)):
        pv.filo(c, stende(t, 0 * t + v), grosso, colore=CORDA * 0.8, k=5)
    for u in (0.0, 1.0):
        pv.filo(c, stende(0 * t + u, t), 0.008, colore=CORDA * 0.8, k=4)
    for u in np.arange(0.16, larga - 0.1, 0.31) / larga:  # sugheri sulla lima alta
        q = stende(np.array([u]), np.array([0.0]))[0]
        pv.tornito(c, [(0, -0.05), (0.030, -0.040), (0.040, 0), (0.030, 0.040), (0, 0.05)], lambda p, q=q: p[:, [2, 0, 1]] + q, "legno", (0.80, 0.60, 0.42), 9)
    for u in capi[1:-1]:  # i legacci
        q = stende(np.array([u]), np.array([0.0]))[0]
        pv.filo(c, np.array([q, (q[0] + 0.01, y, su + 0.05)]), 0.007, colore=CORDA * 0.9, k=4)
        lega(c, (q[0] + 0.01, y, su + 0.035), (1, 0, 0), 0.020, 0.006, 3)
    if not LONTANO:
        for u in np.arange(0.12, larga, 0.42) / larga:  # piombi sulla bassa
            nodo(c, stende(np.array([u]), np.array([1.0]))[0], (1, 0, 0), 0.010, 0.006, 3, CORDA * 0.5)


def vela(c, x0, x1, y, su, giu, cala, seme, colore, toppe=()):
    """Una vela messa ad asciugare di traverso sulla cima: il lembo di dietro e' piu' corto. Ferzi cuciti, orlo, toppe."""
    larga = x1 - x0
    nu, nv = (18, 5) if LONTANO else (int(larga / 0.05), 22)

    def onde(a, w):
        """Pieghe che partono dai legacci e si allargano scendendo: strette in alto, molli in basso."""
        return np.sin(a * 6.3 + seme + w * 1.4 + np.sin(a * 1.9 + seme))

    def telo(u, v, lato):
        w = v * (1 if lato < 0 else 0.42)  # quanto si scende: i due lembi fanno le stesse pieghe e non si attraversano
        a, catena = u * larga, 4 * u * (1 - u)
        fuori = onde(a, w) * (0.028 + 0.055 * w) + np.sin(a * 15 + seme * 2 - w * 2.2) * (0.016 + 0.010 * w) - 0.07 * np.sin(np.pi * w ** 0.8) * catena
        stacco = lato * (0.016 + 0.02 * w) * np.clip(w / 0.02, 0, 1)
        z = su + 0.016 - cala * catena - w * (su - giu) * (1 + 0.05 * np.sin(u * 5 + seme))
        return np.stack([x0 + larga * (u * (1 - 0.03 * w) + 0.015 * w), y + stacco + fuori * np.clip(w * 2.5, 0, 1), z], -1)

    pezze = [(0, 1, 0, 1, lato, colore, nu, nv, 0) for lato in (-1, 1)]
    pezze += [(*t[:4], -1, TELA * t[4], 10, 8, 0.005) for t in toppe]
    for u0, u1, v0, v1, lato, tinge, nu, nv, sopra in pezze:
        U, V = np.meshgrid(np.linspace(u0, u1, nu + 1), np.linspace(v0, v1, nv + 1), indexing="ij")
        U, V = U.ravel(), V.ravel()
        p = telo(U, V, lato) + (0, lato * sopra, 0)
        I, J = (k.ravel() for k in np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"))
        f = np.stack([I * (nv + 1) + J, (I + 1) * (nv + 1) + J, (I + 1) * (nv + 1) + J + 1, I * (nv + 1) + J + 1], 1)
        if lato > 0:
            f = f[:, ::-1]
        uv = np.stack([U * larga, V * (su - giu)], -1)[f]
        ferzo = np.abs((U * larga / 0.62) % 1 - 0.5)  # le cuciture fra un ferzo e l'altro
        sporco = 1 - 0.20 * V ** 2 + 0.12 * pv.onda(p, seme + 3, 0.9) + 0.05 * pv.onda(p, seme + 4, 0.25) - 0.13 * (ferzo > 0.46)
        fondo = onde(U * larga, V * (1 if lato < 0 else 0.42))  # nel fondo delle pieghe arriva meno luce
        tinta = tinge * (sporco * (1 + 0.13 * lato * fondo * np.clip(V * 3, 0.3, 1)))[:, None]
        for verso in (1, -1):  # il telo si vede da tutte e due le parti
            q = p + (0, lato * verso * 0.0015, 0)
            c.aggiungi("tela", q, f if verso > 0 else f[:, ::-1], uv if verso > 0 else uv[:, ::-1], tinta * (1 if verso > 0 else 0.86))
        t = np.linspace(0, 1, 8 if LONTANO else 40)
        pv.filo(c, telo(t, 0 * t + 1, lato), 0.009, colore=CORDA * 0.9, k=5)
        for u in (0.0, 1.0):
            pv.filo(c, telo(0 * t + u, t, lato), 0.007, colore=CORDA * 0.9, k=4)
    for u in (0.02, 0.35, 0.68, 0.98):  # la tengono quattro legacci
        q = telo(np.array([u]), np.array([0.0]), -1)[0]
        lega(c, q - (0, 0, 0.014), (1, 0, 0), 0.022, 0.006, 3)


def davanti_alla_veleria(c):
    """Le vele del laboratorio: tre tele e tre reti fra sette pali, sul parapetto."""
    y, z = 33.2, P.VELERIA + 1.0
    xs = [5.35, 8.7, 12.7, 15.9, 19.9, 22.9, 26.4]
    antenne(c, xs, y, z, 2.05)
    for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
        cima(c, (a, y, z + 2.0), (b, y, z + 2.0), 0.10, 0.014)
        for x in (a, b):
            lega(c, (x, y, z + 2.0), (0, 0, 1), 0.052, 0.011, 4)
        if i % 2:
            vela(c, a + 0.35, b - (0.35 if i != 3 else 1.1), y, z + 1.93, z + (0.16 if i != 5 else 0.42), 0.09, i, (OCRA, TELA * 0.93, OCRA * 0.8)[i // 2],
                 ((0.18, 0.36, 0.45, 0.68, 0.98),) if i == 1 else ((0.62, 0.80, 0.30, 0.50, 0.72),) if i == 3 else ())
        else:
            rete(c, a + 0.07, b - 0.07, y, z + 1.95, z + 0.03, 0.30, i + 1.0)


def terrazza_delle_reti(c):
    """Le reti grandi ad asciugare sul parapetto della terrazza: il mare si vede attraverso le maglie."""
    y, z = 17.8, P.TERRAZZA + 1.0
    xs = [5.45, 9.1, 11.9, 15.6, 18.3, 21.4, 23.7]
    antenne(c, xs, y, z, 1.62)
    for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
        cima(c, (a, y, z + 1.58), (b, y, z + 1.58), 0.05, 0.013)
        for x in (a, b):
            lega(c, (x, y, z + 1.58), (0, 0, 1), 0.052, 0.011, 4)
        rete(c, a + 0.07, b - 0.07, y, z + 1.53, z + 0.03, (0.34, 0.24, 0.42, 0.26, 0.36, 0.30)[i], i * 1.7, CATRAME if i % 3 else CORDA * (0.70, 0.66, 0.60))


def testa_della_scala(c):
    """In cima alla scala della porta: due pali, tre cime e una rete corta, per non sporgersi sulla rimessa."""
    y, z = 22.8, P.TERRAZZA + 1.0
    antenne(c, (27.3, 29.75), y, z, 1.32)
    cima(c, (27.3, y, z + 1.28), (29.75, y, z + 1.28), 0.03, 0.014)
    for x in (27.3, 29.75):
        lega(c, (x, y, z + 1.28), (0, 0, 1), 0.052, 0.011, 4)
    rete(c, 27.37, 29.68, y, z + 1.23, z + 0.03, 0.26, 2.2, CORDA * (0.70, 0.66, 0.60))


# ---------------------------------------------------------------- graticci

def graticcio(c, x, y0, y1, z, alto):
    """Un pannello di castagno intrecciato davvero: paletti dritti e verghe che passano davanti e dietro."""
    largo = y1 - y0
    n = max(4, round(largo / 0.24)) + 1
    ys = np.linspace(y0 + 0.05, y1 - 0.05, n)
    for k, y in enumerate(ys):
        capo = k in (0, n - 1)
        palo(c, (x, y, z - 0.03), (x + c.a_caso(-0.012, 0.012), y + c.a_caso(-0.015, 0.015), z + alto + c.a_caso(0.05, 0.14)), 0.024 if capo else 0.016)
    passo = 0.075 if LONTANO else 0.030
    h, riga = z + 0.03, 0
    t = np.linspace(0, n - 1, n if LONTANO else (n - 1) * 3 + 1)
    while h < z + alto:
        grosso = passo * c.a_caso(0.42, 0.56)
        storta = c.a_caso(-0.012, 0.012)
        fianco = np.cos(np.pi * (t + riga)) * (0.020 + grosso * 0.7)
        yy = np.interp(t, np.arange(n), ys)
        yy = yy + (t == 0) * -c.a_caso(0.02, 0.07) + (t == n - 1) * c.a_caso(0.02, 0.07)
        zz = h + storta * np.sin(t * 0.9 + riga) + 0.008 * np.sin(t * 2.3 + riga * 1.7)
        filo_grosso(c, np.stack([x + fianco, yy, zz], 1), np.full(len(t), grosso) * np.linspace(1.1, 0.82, len(t))[:: 1 if riga % 2 else -1], "legno",
                    GRIGIO * (0.92, 0.88, 0.82) * c.a_caso(0.68, 1.12), 4 if LONTANO else 5)
        h += passo * c.a_caso(0.92, 1.12)
        riga += 1
    for y in (ys[0], ys[-1]):  # zanche di ferro nella copertina
        pv.blocco(c, "ferro", (0.16, 0.045, 0.008), (x - 0.08, y - 0.0225, z + 0.004), 0.002, 0.3, 0.0004, 0.001, FERRO)
        for s in (-1, 1):
            if not LONTANO:
                borchia(c, (x + s * 0.062, y, z + 0.013), (0, 0, 1), 0.010)


SOPRA = 0.13  # la copertina dei muri


def lato_loggia(c):
    for y0, y1, z in ((17.02, 19.0, 11.5), (19.04, 21.0, 11.5), (21.04, 22.98, 11.5), (10.95, 13.2, 7.7), (13.24, 15.5, 7.7)):
        graticcio(c, 23.76, y0, y1, z + SOPRA, 1.35 if z > 9 else 1.5)


def lato_rimessa(c):
    """Un pannello per ogni gradone del muro."""
    for y0, y1, cima in P.muro_scala_est():
        if y1 - y0 > 0.6 and y0 > 11:
            graticcio(c, 27.24, y0 + 0.02, y1 - 0.02, cima + SOPRA, 1.25)


# ---------------------------------------------------------------- parapetti e sbarre

def parapetti():
    """Quelli delle zone nuove: fermano Wren gia' nel grigio, ma il parapetto grigio non si disegna piu' da quando c'e' la riva."""
    vecchi = [p["scatola"] for p in PORTO["pezzi"] if p["nome"] == "parapetto"]
    for p in DATI["pezzi"]:
        if p["nome"] != "parapetto" or p.get("scatola") in vecchi or "scatola" not in p:
            continue
        x0, z0, a, x1, z1, b = p["scatola"]
        if 0 <= x0 < 10 and z0 < 11:  # questi sono della cengia
            continue
        yield x0, x1, -b, -a, z0, z1
    yield 26.6, 27.0, 33.4, 36.7, P.VELERIA, P.VELERIA + 1  # sopra la trincea della scala delle case


def parapetto_storto(c):
    """Quello sul ciglio della cava, di traverso: si costruisce dritto e si gira. La cima segue il grigio."""
    for p in DATI["pezzi"]:
        if p["nome"] != "parapetto" or "vertici" not in p:
            continue
        v = np.array(p["vertici"]).reshape(-1, 3)
        a, b = (v[i:i + 4:2, [0, 2]].mean(0) * (1, -1) for i in (0, 4))
        lungo = np.linalg.norm(b - a)
        u = (b - a) / lungo
        riva.parapetto(c, 0, lungo, -0.2, 0.2, v[:, 1].min(), v[:, 1].max())
        for m, pezzi in c.parti.items():
            c.parti[m] = [(np.c_[a + q[0][:, :1] * u + q[0][:, 1:2] * (-u[1], u[0]), q[0][:, 2]], *q[1:]) for q in pezzi]


def sbarre(c):
    """Oggi le porte dei pescatori sono chiuse: una trave di quercia in due staffe, la sera si mette da dentro."""
    for p in DATI["pezzi"]:
        if not p["nome"].startswith("sbarra della porta"):
            continue
        x0, z0, a, x1, z1, b = p["scatola"]
        y0, y1, z = -b, -a, (z0 + z1) / 2
        if x1 - x0 > y1 - y0:
            pv.trave(c, (x0, (y0 + y1) / 2 - 0.02, z), (x1, (y0 + y1) / 2 - 0.02, z + c.a_caso(-0.006, 0.006)), 0.065, 0.13, QUERCIA, passo=0.2)
            for x in (x0 + 0.17, x1 - 0.17):
                ferro = [(x - 0.022, y1 + 0.02 - 0.0, z - 0.10), (x - 0.022, y0 - 0.012, z - 0.085), (x - 0.022, y0 - 0.012, z - 0.085)]
                pv.blocco(c, "ferro", (0.044, y1 - y0 + 0.03, 0.010), (ferro[0][0], y0 - 0.012, z - 0.080), 0.002, 0.3, 0.0004, 0.001, FERRO)
                pv.blocco(c, "ferro", (0.044, 0.009, 0.13), (ferro[0][0], y0 - 0.014, z - 0.080), 0.002, 0.3, 0.0004, 0.001, FERRO)
                pv.blocco(c, "ferro", (0.044, 0.010, 0.26), (ferro[0][0], y1 - 0.008, z - 0.13), 0.002, 0.3, 0.0004, 0.001, FERRO)
                for h in (-0.10, 0.10):
                    borchia(c, (x, y1 - 0.010, z + h), (0, -1, 0), 0.012)
        else:
            x = (x0 + x1) / 2 + 0.02
            pv.trave(c, (x, y0, z), (x, y1, z), 0.065, 0.13, QUERCIA, passo=0.2)
            for y in (y0 + 0.17, y1 - 0.17):
                pv.blocco(c, "ferro", (x1 - x0 + 0.05, 0.044, 0.010), (x0 - 0.01, y - 0.022, z - 0.080), 0.002, 0.3, 0.0004, 0.001, FERRO)
                pv.blocco(c, "ferro", (0.009, 0.044, 0.13), (x1 + 0.022, y - 0.022, z - 0.080), 0.002, 0.3, 0.0004, 0.001, FERRO)


# ---------------------------------------------------------------- siepe

def siepe(dove):
    """Ginestrone fitto sul ciglio sopra la tettoia dei cavatori, posato sul prato finito."""
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments/narrows_riva/riva_porto.glb"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    bpy.context.view_layer.update()
    alberi = []
    for o in nuovi:
        if o.type == "MESH":
            me = o.data
            alberi.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
    caso, righe, che, posti = np.random.default_rng(23), [], [], []
    for _ in range(6000):
        if caso.random() < 0.5:
            x, y = caso.uniform(52.7, 53.75), caso.uniform(40.6, 47.0)
        else:
            x, y = caso.uniform(53.2, 59.4), caso.uniform(46.25, 47.2)
        colpi = [p.z for p, *_ in (t.ray_cast(Vector((x, y, 21.5)), Vector((0, 0, -1))) for t in alberi) if p]
        z = max(colpi, default=19.0)
        if not 18.4 < z < 20.2:
            z = 19.0  # qui il prato e' ancora grigio
        if any((q - Vector((x, y))).length < 0.62 for q in posti):
            continue
        posti.append(Vector((x, y)))
        che.append("ginestrone_" + "abc"[int(caso.integers(3))])
        m = Matrix.Rotation(caso.uniform(0, 6.28), 3, "Y") * caso.uniform(0.75, 1.15)
        righe.append("Transform3D(" + ", ".join(f"{m[r][k]:.4f}" for r in range(3) for k in range(3)) + f", {x:.3f}, {z - 0.05:.3f}, {-y:.3f})")
    for y0, y1, cima, x1 in ((18.0, 18.85, 8.89, 29.0), (18.85, 19.4, 8.89, 30.0), (19.4, 20.52, 9.58, 30.0), (20.52, 21.64, 10.27, 30.0), (21.64, 22.55, 10.51, 30.0)):
        for _ in range(9):  # erba ed erica fra le lastre del terrapieno
            che.append("erica_c" if caso.random() < 0.3 else "festuca_" + "abc"[int(caso.integers(3))])
            m = Matrix.Rotation(caso.uniform(0, 6.28), 3, "Y") * caso.uniform(0.7, 1.15)
            righe.append("Transform3D(" + ", ".join(f"{m[r][k]:.4f}" for r in range(3) for k in range(3))
                         + f", {caso.uniform(27.75, x1 - 0.15):.3f}, {cima - 0.02:.3f}, {-caso.uniform(y0 + 0.1, y1 - 0.05):.3f})")
    for o in nuovi:
        bpy.data.objects.remove(o)
    Path(dove).write_text('[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
                          '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\n'
                          'script = ExtResource("1_planting")\nkinds = PackedStringArray(' + ", ".join(f'"{a}"' for a in che) + ")\n"
                          "places = Array[Transform3D]([" + ", ".join(righe) + "])\n")
    print("piante", len(che))


def costruisci():
    global LONTANO
    bpy.ops.wm.read_factory_settings(use_empty=True)
    siepe(sys.argv[2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"StesaVeleria": davanti_alla_veleria, "RetiTerrazza": terrazza_delle_reti, "RetiTesta": testa_della_scala, "GraticciLoggia": lato_loggia, "GraticciRimessa": lato_rimessa, "Sbarre": sbarre, "ParapettoCava": parapetto_storto}
    lavori.update({f"ParapettoZona{i}": (lambda c, q=q: riva.parapetto(c, *q)) for i, q in enumerate(parapetti())})
    conti, far = {}, {}
    for prefisso in ("", "Lontano_"):
        LONTANO = bool(prefisso)
        if LONTANO:
            gr.alla_buona()
        for i, (nome, fai) in enumerate(lavori.items()):
            c = pv.Cantiere(900 + i)
            fai(c)
            o = c.finisci(prefisso + nome)
            conti[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
            if not prefisso:
                far[nome] = float(math.ceil(14 + max(o.dimensions) / 2))
    gr.alla_buona(vero=True)
    print(conti)
    print("far_from", json.dumps(far))


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
