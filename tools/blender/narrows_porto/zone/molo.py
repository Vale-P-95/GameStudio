"""Il molo vecchio finito, gancio compreso: pietra, scala d'attracco, riparo, segnale, merci, breccia.

    SENZA_DANNI=1 python3 molo.py CARTELLA_GLB CARTELLA_TRES        (serve anche meshoptimizer; circa 30 secondi)

Scrive molo.glb e molo_scogliera.tres. Forma e quote vengono da `ampliamento.py`, i cui pezzi grigi restano a fermare Wren: qui c'e' solo quello
che si vede. Tavole approvate (D-132): assets/art/concept/environments/env_narrows_molo_*_01.jpg; il gancio e' di D-136.

A che cosa serve e che cosa lo regge: un muro di granito posato a secco su fondo scavato, con i massi al largo che rompono l'onda. I conci del
parapetto sono tenuti da chiavi di quercia a coda di rondine e da grappe di ferro; alla breccia si vede il cuore di sassi. La marea va da -1,47
a +0,67 (D-141): il muro lavorato scende sotto la bassa, piu' giu' i conci sono grandi e pochi.
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["SENZA_DANNI"] = "1"
import bpy
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent)]
import ampliamento as A  # noqa: E402
import facce_nascoste  # noqa: E402
import sfoltisci  # noqa: E402
import gru_ruota as gr  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from pezzi_interni import filo_grosso  # noqa: E402

pv.LATI.update(granito_molo=1.5, larice_molo=1.0, tela_sacco=1.0, alga_risacca=1.0)
CIMA = A.CIMA
SU = np.array([0, 0, 1.0])
BASSO = -1.75  # fin qui le pietre si vedono con la bassa viva
FERRO = np.array([0.30, 0.22, 0.17])
RADICE = A.ASSE[:3] + [A.ROTTO[0]]
BRACCIO = [A.ROTTO[1]] + A.ASSE[3:]
TESTA, RAGGIO = A.TESTA, 4.95
CALDO = np.array([1.08, 1.03, 0.95])


def G(x, z, y=0.0):
    """Dalle misure del gioco (est, sud, alto) a quelle di Blender."""
    return np.array([x, -z, y], float)


def lati(asse, a, b):
    """I due fili di una striscia lungo l'asse, punto per punto."""
    p = A.fascia(asse, a, b)
    return p[:len(asse)], p[len(asse):][::-1]


def senza_retro(p, f, uv, col, dentro):
    """Toglie le facce che guardano o stanno piu' dentro di un palmo nel muro: `dentro` dice quanto, per punto."""
    fondo = dentro(p)[f]
    vista = fondo.min(1) < 0.075
    usati, g = np.unique(f[vista], return_inverse=True)
    return p[usati], g.reshape(-1, f.shape[1]), uv[vista], col[usati]


def su_granito(c, fai, malta=0.34, fianchi=None):
    """Fa un pezzo con la pietra del porto e lo porta nel granito del molo: fra i conci, buio."""
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    fai(a)
    for m, v in a.parti.items():
        if m not in ("pietra", "lastra", "giunta"):
            c.parti[m] += v
            continue
        for p, f, uv, col, liscio in v:
            if fianchi is not None and liscio:
                p, f, uv, col = senza_retro(p, f, uv, col, fianchi)
            c.parti["granito_molo"].append((p, f, uv * pv.LATI[m] / 1.5, col * CALDO * (1 if liscio else malta), liscio))


def alleggerisci(c, fai, volte):
    """Fa un pezzo con la maglia piu' larga: dove le pietre o le assi sono tante e piccole, la forma non cambia."""
    vero = pv.blocco
    pv.blocco = lambda can, materiale, misure, posa, tondo=0.02, passo=0.16, *resto, **come: vero(can, materiale, misure, posa, tondo, passo * volte, *resto, **come)
    fai(c)
    pv.blocco = vero


def piano_verso(a, b, dentro):
    """Posa di una parete fra due punti (x, z): x lungo il muro, y dentro il muro, z in alto. `dentro`: un punto dalla parte del pieno."""
    a, b, q = G(*a), G(*b), G(*dentro)
    lungo = np.linalg.norm(b - a)
    x = (b - a) / lungo
    y = np.cross(SU, x)
    if (q - a) @ y < 0:
        a, x, y = b, -x, -y
    return lungo, lambda p: a + p[:, :1] * x + p[:, 1:2] * y + p[:, 2:3] * SU


def parete(c, a, b, dentro, z0, z1, **come):
    """Parete di conci lunghi; sotto la bassa marea sono grandi e pochi."""
    lungo, posa = piano_verso(a, b, dentro)
    if lungo < 0.15:
        return
    conci = {**dict(pezzo=(0.75, 1.55), corso=(0.40, 0.58), giunta=0.022, sporge=0.035, sporco=0, tondo=0.055, passo=0.55, storto=0.022, spesso=0.20), **come}
    o = posa(np.zeros((1, 3)))[0]
    y = posa(np.array([(0, 1.0, 0)]))[0] - o
    dentro_di = lambda p: (p - o) @ y
    if z0 < BASSO:
        su_granito(c, lambda k: pv.muro(k, lungo, BASSO - z0, lambda p: posa(p + (0, 0, z0)), **{**conci, "pezzo": (1.6, 2.6), "corso": (0.9, 1.2), "passo": 1.2}), fianchi=dentro_di)
    if z1 > BASSO:
        giu = max(z0, BASSO)
        su_granito(c, lambda k: pv.muro(k, lungo, z1 - giu, lambda p: posa(p + (0, 0, giu)), **conci), fianchi=dentro_di)


def parete_tonda(c, centro, raggio, a0, a1, z0, z1, **come):
    """La testa: un muro avvolto attorno al centro, da a0 ad a1 (radianti, da est verso sud)."""
    def posa(p, giu):
        a, r = a1 - p[:, 0] / raggio, raggio - p[:, 1]
        return np.stack([centro[0] + np.cos(a) * r, -(centro[1] + np.sin(a) * r), giu + p[:, 2]], 1)
    conci = {**dict(pezzo=(0.7, 1.3), corso=(0.40, 0.58), giunta=0.022, sporge=0.03, sporco=0, tondo=0.055, passo=0.36, storto=0.02, spesso=0.20), **come}
    for giu, su, modi in ((z0, min(BASSO, z1), {"pezzo": (1.1, 1.7), "corso": (0.9, 1.2), "passo": 0.7}), (max(z0, BASSO), z1, {})):
        if su > giu:
            su_granito(c, lambda k: pv.muro(k, (a1 - a0) * raggio, su - giu, lambda p: posa(p, giu), **{**conci, **modi}), fianchi=lambda p: raggio - np.hypot(p[:, 0] - centro[0], p[:, 1] + centro[1]))


# ---------------------------------------------------------------- le lastre, tagliate sul contorno vero

def lastra(c, forma, quota, spesso=0.16, tondo=0.03, tinta=None, passo=0.34):
    """Una lastra di contorno qualunque (x, z), con gli orli consumati e la faccia mai piana."""
    forma = forma.buffer(-0.013, join_style=2)
    if forma.is_empty or forma.geom_type != "Polygon" or forma.area < 0.03:
        return
    forma = forma.simplify(0.01)
    giro = np.array(forma.exterior.coords)[:-1]
    if orti.LONTANO:
        fitto = giro
    else:
        fitto = np.concatenate([p + (q - p) * np.linspace(0, 1, max(1, int(np.linalg.norm(q - p) / passo)), endpoint=False)[:, None] for p, q in zip(giro, np.roll(giro, -1, 0))])
    if Polygon(fitto).exterior.is_ccw:  # visto dall'alto, con z che scende, il giro si rovescia
        fitto = fitto[::-1]
    centro = np.array(forma.representative_point().coords[0]) if not forma.contains(Point(fitto.mean(0))) else fitto.mean(0)
    n, verso = len(fitto), fitto - centro
    lontani = np.linalg.norm(verso, axis=1, keepdims=True)
    anelli = [(fitto, -spesso), (fitto, -tondo)] + ([(centro + verso * (1 - tondo / lontani), 0.0), (centro + verso * 0.5, 0.0)] if not orti.LONTANO else [(fitto, 0.0)])
    giu, pende = c.a_caso(0.0, 0.010), c.caso.normal(0, 0.004, 2)
    punti = np.concatenate([G(0, 0, quota - giu) + np.c_[q[:, 0], -q[:, 1], np.full(n, h)] for q, h in anelli] + [[G(*centro, quota - giu)]])
    sopra = np.arange(len(punti)) >= 2 * n
    punti[:, 2] += np.where(sopra, (punti[:, :2] - G(*centro)[:2]) @ pende, 0)
    if not orti.LONTANO:
        punti[:, 2] -= np.where(sopra, 0.006 * (1 + pv.onda(punti, int(c.caso.integers(1 << 30)), 0.45)), 0)
    f4 = np.array([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(anelli) - 1) for j in range(n)])
    k = (len(anelli) - 1) * n
    f3 = np.array([[k + j, k + (j + 1) % n, len(punti) - 1] for j in range(n)])
    colore = (pv.tinta_pietra(c, 0.90, c.a_caso(0, 0.5)) * c.a_caso(0.78, 1.10) * CALDO if tinta is None else tinta)[None] * np.ones((len(punti), 1))
    colore[:2 * n] *= 0.55
    gira = c.a_caso(0, 2 * math.pi)
    piatto = (punti[:, :2] + np.where(np.arange(len(punti)) < n, 0.15, 0)[:, None]) @ np.array([(math.cos(gira), math.sin(gira)), (-math.sin(gira), math.cos(gira))]) + c.caso.random(2) * 1.5
    c.aggiungi("granito_molo", punti, f4, piatto[f4], colore)
    c.aggiungi("granito_molo", punti, f3, piatto[f3], colore)


def corsie(c, largo, da=0.45, a=0.95, bordo=0.62):
    """Le file di lastre nel verso del molo; l'ultima, sul mare, e' il cordolo di pietre lunghe."""
    return np.r_[pv.corsi(c, largo - bordo, da, a), largo]


def lastrico(c, asse, s0, s1, dove, quota=CIMA):
    """Lastre a file lungo una striscia, tagliate su `dove`. Sotto, il fondo buio dei giunti."""
    sin, des = (np.array(q) for q in lati(asse, s0, s1))
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff((sin + des) / 2, axis=0), axis=1))]

    def punto(s, t):
        return tuple(np.array([np.interp(s, lungo, sin[:, k]) * (1 - t) + np.interp(s, lungo, des[:, k]) * t for k in (0, 1)]))
    for t0, t1 in zip(*(lambda q: (q[:-1], q[1:]))(corsie(c, s1 - s0) / (s1 - s0))):
        s, bordo = -c.a_caso(0, 0.6), t1 > 0.999
        while s < lungo[-1]:
            w = c.a_caso(1.0, 1.7) if bordo else c.a_caso(0.6, 1.25)
            a, b = max(s, 0), min(s + w, lungo[-1])
            pieghe = [q for q in lungo[1:-1] if a + 0.02 < q < b - 0.02]
            s += w
            if b - a < 0.05:
                continue
            storto = c.caso.uniform(-0.09, 0.09, 2) * (0.3 if bordo else 1)
            giro = [punto(a + (storto[0] if a > 0 else 0), t0)] + [punto(q, t0) for q in pieghe] + [punto(b, t0), punto(b, t1)] + [punto(q, t1) for q in pieghe[::-1]] + [punto(a, t1)]
            pezzo = Polygon(giro)
            if not bordo and w > 0.95 and c.caso.random() < 0.3:  # qualcuna si e' spaccata
                x, z = np.array(pezzo.centroid.coords[0]) + c.caso.uniform(-0.12, 0.12, 2)
                sul = np.array(punto(b, t0)) - punto(a, t0)
                g = math.atan2(sul[1], sul[0]) + c.a_caso(1.1, 2.0)
                e, d = np.array([math.cos(g), math.sin(g)]) * 4, np.array([-math.sin(g), math.cos(g)]) * 4
                taglio = Polygon([(x, z) - e, (x, z) + e, (x, z) + e + d, (x, z) - e + d])
                for q in (pezzo.intersection(taglio), pezzo.difference(taglio)):
                    lastra(c, q.intersection(dove).buffer(0.006), quota)
                continue
            lastra(c, pezzo.intersection(dove), quota + (0.012 if bordo else 0), tondo=0.05 if bordo else 0.03)
    fondo(c, dove, quota)


def fondo(c, dove, quota):
    for q in getattr(dove, "geoms", [dove]):
        giro = [(x, 0, z) for x, z in q.exterior.coords[:-1]]
        t = np.array(A.triangoli(list(range(len(giro))), giro))
        p = np.array([G(x, z, quota - 0.030) for x, _y, z in giro])
        n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])[:, 2]
        t[n < 0] = t[n < 0][:, ::-1]
        c.aggiungi("granito_molo", p, t, p[t][:, :, :2], np.array([0.42, 0.37, 0.29]), False)


def lastrico_tondo(c, centro, raggio, dove):
    r = [0, 0.75, 1.5, 2.25, 3.05, 3.85, raggio]
    for r0, r1 in zip(r[:-1], r[1:]):
        n = max(5, round(2 * math.pi * (r0 + r1) / 2 / (0.95 if r0 else 0.6)))
        a = np.linspace(0, 2 * math.pi, n + 1) + c.a_caso(0, 1)
        a[1:-1] += c.caso.uniform(-0.12, 0.12, n - 1) * 2 * math.pi / n
        for a0, a1 in zip(a[:-1], a[1:]):
            g = np.linspace(a0, a1, 4)
            fuori = [(centro[0] + r1 * math.cos(q), centro[1] + r1 * math.sin(q)) for q in g]
            dentro = [(centro[0] + r0 * math.cos(q), centro[1] + r0 * math.sin(q)) for q in g[::-1]] if r0 else [centro]
            pezzo = Polygon(fuori + dentro).intersection(dove)
            for q in getattr(pezzo, "geoms", [pezzo]):
                lastra(c, q, CIMA)
    fondo(c, dove, CIMA)


# ---------------------------------------------------------------- parapetto

def parapetto(c, asse, s0=-3.5, s1=-2.3, teste=(False, False)):
    """Due file di conci passanti, quella di sopra con il dorso tondo: pesano una tonnellata e mezza l'uno, l'onda non li muove."""
    sin, des = (np.array(q) for q in lati(asse, s0, s1))
    for i in range(len(asse) - 1):
        lungo, posa = piano_verso(des[i], des[i + 1], tuple(sin[i]))
        largo = s1 - s0
        cuore(c, lambda p: posa(p * (lungo, largo - 0.26, 1) + (0, 0.13, 0)))
        for fila, (z0, z1) in enumerate(((-0.14, 0.66), (0.66, 1.37))):
            s = -c.a_caso(0, 0.8) if fila else 0.0
            tagli = [0.0]
            while s < lungo:
                s += c.a_caso(1.15, 1.95)
                if s > 0.5 and lungo - s > 0.55:
                    tagli.append(s)
            tagli.append(lungo)
            for a, b in zip(tagli[:-1], tagli[1:]):
                sporge = c.a_caso(-0.02, 0.025)
                su_granito(c, lambda k: pv.blocco(k, "pietra", (b - a - 0.018, largo + 0.05, z1 - z0 - 0.014), lambda p: posa(p + (a + 0.009, sporge - 0.04, CIMA + z0)), 0.10 if fila else 0.055, 0.30, 0.008, 0.030,
                                                      pv.tinta_pietra(k, 1.0) * k.a_caso(0.9, 1.08), senza=() if fila else ((2, 0),), dentro=0.25))
                if fila and not orti.LONTANO and b < lungo - 0.1:
                    lega_conci(c, posa, b, largo, CIMA + z1)


def cuore(c, posa):
    """La calce fra i conci: un nocciolo scuro, perche' dai giunti non passi il cielo. Misure da 0 a 1 in pianta."""
    n = 9
    u = np.linspace(0, 1, n)
    giro = ((0.0, -0.10), (0.0, 1.27), (1.0, 1.27), (1.0, -0.10))
    p = posa(np.concatenate([np.c_[u, np.full(n, y), np.full(n, CIMA + z)] for y, z in giro]))
    f = np.array([[k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i] for k in range(3) for i in range(n - 1)])
    if np.cross(p[f[0, 1]] - p[f[0, 0]], p[f[0, 3]] - p[f[0, 0]]) @ (p[2 * n + 1] - p[1]) > 0:
        f = f[:, ::-1]
    uv = np.c_[np.linalg.norm(p[:, :2] - p[0, :2], axis=1), p[:, 2] + np.repeat([0, 0, 1.2, 1.2], n)]
    c.aggiungi("granito_molo", p, f, uv[f], np.array([0.36, 0.33, 0.29]), False)


def lega_conci(c, posa, s, largo, quota):
    """Fra due conci: una chiave di quercia a coda di rondine, oppure una grappa di ferro murata a piombo."""
    chi = c.caso.random()
    if chi < 0.34:
        y = largo / 2 + c.a_caso(-0.15, 0.15)
        giro = np.array([(-0.17, -0.075), (0, -0.032), (0.17, -0.075), (0.17, 0.075), (0, 0.032), (-0.17, 0.075)])
        p = posa(np.r_[np.c_[giro + (s, y), np.full(6, quota - 0.05)], np.c_[giro + (s, y), np.full(6, quota + 0.004)]])
        f = np.array([[6, 7, 10, 11], [7, 8, 9, 10]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)])
        c.aggiungi("larice_molo", p, f, np.r_[giro, giro][:, ::-1][f], np.array([0.60, 0.50, 0.40]) * c.a_caso(0.8, 1.1), False)
    elif chi < 0.60:
        y = c.a_caso(0.25, 0.45)
        a, b = posa(np.array([(s - 0.19, y, quota + 0.008), (s + 0.19, y, quota + 0.008)]))
        ferro(c, a, b, 0.045, 0.014)
        for q in (a, b):
            gr.borchia(c, q + (b - a) * (0.08 if q is a else -0.08) + (0, 0, 0.004), (0, 0, 1), 0.017)


def ferro(c, a, b, largo, alto, colore=FERRO):
    a, b = np.asarray(a, float), np.asarray(b, float)
    x = (b - a) / np.linalg.norm(b - a)
    y = np.cross(SU if abs(x[2]) < 0.9 else (1, 0, 0), x)
    y /= np.linalg.norm(y)
    base = np.stack([x, y, np.cross(x, y)])
    pv.blocco(c, "ferro_forgiato", (np.linalg.norm(b - a), largo, alto), lambda p: (p - (0, largo / 2, alto / 2)) @ base + a, 0.004, 0.25, 0.001, 0.002, colore * 2.2 * c.a_caso(0.85, 1.15), fibra=0)


def trave(c, a, b, largo, alto=None, colore=(0.86, 0.78, 0.68), materiale="trave_al_sole", **come):
    k = pv.Cantiere(int(c.caso.integers(1 << 30)))
    pv.trave(k, a, b, largo, alto or largo, np.array(colore), **come)
    for p, f, uv, col, liscio in k.parti["legno"]:
        c.parti[materiale].append((p, f, uv * pv.LATI["legno"] / pv.LATI[materiale], col, liscio))


# ---------------------------------------------------------------- la breccia

def sezione(c, asse, in_testa):
    """Dove il molo si e' aperto: fra le due facce di conci si vede il riempimento, sassi di spiaggia e calce mangiata."""
    sin, des = lati(asse, -3.5, 2.3)
    a, b = (sin[0], des[0]) if in_testa else (sin[-1], des[-1])
    oltre = asse[1] if in_testa else asse[-2]
    lungo, posa = piano_verso(a, b, oltre)
    fuori = posa(np.array([(0, 0, 0), (0, -1.0, 0)]))
    n = fuori[1] - fuori[0]
    parapetto_a_sinistra = np.linalg.norm(posa(np.zeros((1, 3)))[0][:2] - G(*a)[:2]) < 0.01
    q = np.array([(0, 0.06, A.FONDO), (lungo, 0.06, A.FONDO), (lungo, 0.06, CIMA - 0.1), (0, 0.06, CIMA - 0.1)])
    c.aggiungi("granito_molo", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], np.array([0.40, 0.33, 0.25]), False)
    z = -2.3
    while z < CIMA - 0.14:
        x, alto = c.a_caso(-0.1, 0.1), c.a_caso(0.20, 0.42)
        while x < lungo - 0.05:
            w = c.a_caso(0.26, 0.66)
            spigolo = x < 0.25 or x + w > lungo - 0.25  # ai lati restano le teste dei conci
            m = np.array([w, 0.55, min(alto * c.a_caso(0.85, 1.25), CIMA - 0.12 - z)])
            sporge = (0.02 if spigolo else c.a_caso(0.02, 0.24)) * (1.0 if z < 1.9 else 0.5)
            g = c.caso.normal(0, 0.02 if spigolo else 0.20, 3)
            R = np.array([(1, -g[2], g[1]), (g[2], 1, -g[0]), (-g[1], g[0], 1)])
            dove = np.array([min(x, lungo - w) + w / 2, 0.275 - sporge, z + m[2] / 2])
            su_granito(c, lambda k: pv.blocco(k, "pietra", m, lambda p: posa((p - m / 2) @ R.T + dove), 0.05 if spigolo else min(m[0], m[2]) * 0.30, 0.24, 0.010, 0.035,
                                              pv.tinta_pietra(k, 0.92) * (1 if spigolo else k.caso.choice([(1, 1, 1), (1.12, 0.92, 0.78), (0.82, 0.82, 0.84)])), senza=((1, 1),), dentro=0.1))
            x += w * 0.94
        z += alto * 0.93
    for _ in range(60):  # dove mancano le lastre affiora il riempimento, appena sotto il piano
        h = c.a_caso(0.14, 0.24)
        p = posa(np.array([(c.a_caso(0.1, lungo - 0.1), c.a_caso(0.0, 0.75), CIMA - h - c.a_caso(0.03, 0.08))]))[0]
        orti.sasso(c, p, (c.a_caso(0.16, 0.42), c.a_caso(0.15, 0.32), h), c.a_caso(0, 6), c.a_caso(-0.25, 0.25), "granito_molo", 0.9)
    return n, parapetto_a_sinistra


# ---------------------------------------------------------------- la scala d'attracco

def scala_attracco(c):
    """Gradini che scendono sotto la bassa: si sbarca con ogni marea."""
    (bx, bz), (ax, az), largo, y0, y1 = A.SCALA_ATTRACCO
    n = max(2, round((y1 - y0) / 0.17))
    a, b = G(bx, bz), G(ax, az)
    lungo = np.linalg.norm(b - a)
    x = (b - a) / lungo
    y = np.cross(SU, x)
    pedata, alzata = lungo / n, (y1 - y0) / n
    posa = lambda p: a + p[:, :1] * x + (p[:, 1:2] - largo / 2) * y + p[:, 2:3] * SU
    for i in range(n):
        z = y0 + i * alzata
        taglio = c.a_caso(0.45, 0.85) if c.caso.random() < 0.6 else largo
        for y_a, y_b in ((0, taglio), (taglio, largo)):
            if y_b - y_a < 0.05:
                continue
            consumo = lambda p, y_a=y_a: np.c_[p[:, 0], p[:, 1], p[:, 2] - 0.022 * np.exp(-((y_a + p[:, 1] - largo / 2) / 0.35) ** 2) * (p[:, 2] > alzata * 0.5)]
            su_granito(c, lambda k: pv.blocco(k, "pietra", (pedata + 0.09, y_b - y_a - 0.008, alzata + 0.02), lambda p: posa(consumo(p) + (i * pedata - 0.012, y_a, z - 0.01)), 0.028, 0.24, 0.004, 0.007,
                                              pv.tinta_pietra(k, 0.98), senza=((2, 0), (0, 1)), dentro=0.3))
    # il fianco verso il mare, sotto i gradini, e la testata bassa
    for lato in (0, largo):
        fianco = posa(np.array([(0, lato, 0), (lungo, lato, 0)]))
        if (fianco[0] - a)[1] < 0:  # il porto sta a nord: l'altro fianco e' contro il molo
            continue
        muro_sotto(c, fianco, a, lambda s: y0 + np.ceil(np.clip(s, 1e-3, lungo) / pedata) * alzata - alzata * 0.9)
    return x, y, posa, lungo


def muro_sotto(c, fianco, centro, linea):
    """Un muro che finisce sotto i gradini: i conci piu' alti si tagliano sulla linea."""
    p0, p1 = ((q[0], -q[1]) for q in fianco)
    lungo, posa = piano_verso(p0, p1, (centro[0], -centro[1]))
    origine = posa(np.zeros((1, 3)))[0]
    diretto = np.linalg.norm(origine[:2] - fianco[0][:2]) < 0.01
    k = pv.Cantiere(int(c.caso.integers(1 << 30)))
    parete(k, p0, p1, (centro[0], -centro[1]), A.FONDO, CIMA - 0.05, pezzo=(0.5, 1.0), corso=(0.32, 0.46), passo=0.30)
    asse = (fianco[1] - fianco[0]) / np.linalg.norm(fianco[1] - fianco[0])
    for p, f, uv, col, liscio in k.parti["granito_molo"]:
        s = (p - fianco[0]) @ asse
        alto = linea(s)
        giu = (p[:, 2] < alto - 0.01)[f].any(1)
        if giu.any():
            c.parti["granito_molo"].append((np.c_[p[:, :2], np.minimum(p[:, 2], alto)], f[giu], uv[giu], col, liscio))
    return diretto


# ---------------------------------------------------------------- il riparo del guardiano

def riparo(c):
    (ax, az), (bx, bz) = A.RIPARO
    sin, des = lati([(ax, az), (bx, bz)], -3.9, -1.3)
    lungo, posa = piano_verso(des[0], des[1], sin[0])  # la porta e' sul lato del passaggio
    fondo_ = 2.6
    alto, colmo = 2.12, 3.25
    p0, p1 = 1.15, 2.15
    conci = dict(pezzo=(0.28, 0.66), corso=(0.20, 0.34), giunta=0.016, sporge=0.03, sporco=0.15, tondo=0.035, passo=0.2, storto=0.016, spesso=0.20)
    dritto = lambda p: posa(p + (0, 0, CIMA))
    for s0, s1, z0, z1 in ((0, p0 - 0.17, 0, alto), (p1 + 0.17, lungo, 0, alto), (p0 - 0.17, p1 + 0.17, 1.98, alto)):
        su_granito(c, lambda k: pv.muro(k, s1 - s0, z1 - z0, lambda p: dritto(p + (s0, 0, z0)), **conci))
    su_granito(c, lambda k: pv.muro(k, lungo, alto, lambda p: dritto(np.c_[lungo - p[:, 0], fondo_ - p[:, 1], p[:, 2]]), **conci))
    for lato in (0, 1):  # i fianchi salgono a timpano
        def fianco(p):
            q = np.c_[p[:, 1], fondo_ - p[:, 0], p[:, 2]] if lato == 0 else np.c_[lungo - p[:, 1], p[:, 0], p[:, 2]]
            q[:, 2] = np.minimum(q[:, 2], colmo - 0.05 - np.abs(q[:, 1] - fondo_ / 2) * (colmo - alto) / (fondo_ / 2))
            return dritto(q)
        su_granito(c, lambda k: pv.muro(k, fondo_, colmo - 0.06, fianco, **conci))
    for s in (p0 - 0.17, p1):  # stipiti, architrave e soglia d'un pezzo
        for z0, z1 in ((0, 0.72), (0.72, 1.30), (1.30, 1.80)):
            su_granito(c, lambda k: pv.blocco(k, "pietra", (0.17, 0.30, z1 - z0 - 0.01), lambda p: dritto(p + (s, -0.05, z0)), 0.025, 0.16, 0.005, 0.01, pv.tinta_pietra(k, 1.06), dentro=0.2))
    su_granito(c, lambda k: pv.blocco(k, "pietra", (p1 - p0 + 0.62, 0.32, 0.25), lambda p: dritto(p + (p0 - 0.31, -0.07, 1.80)), 0.04, 0.2, 0.006, 0.012, pv.tinta_pietra(k, 1.08), dentro=0.2))
    # la porta di assi, con bandelle di ferro e chiavistello di legno
    w = (p1 - p0) / 6
    for i in range(6):
        trave(c, *dritto(np.array([(p0 + w * (i + 0.5), 0.10, 0.03), (p0 + w * (i + 0.5), 0.10, 1.79)])), w - 0.006, 0.04, (0.80, 0.72, 0.63), "larice_molo", su=posa(np.array([(0, 0, 0), (0, 1, 0)]))[1] - posa(np.zeros((1, 3)))[0], tondo=0.005, storta=0.002)
    for z in (0.35, 1.45):
        ferro(c, *dritto(np.array([(p0 + 0.01, 0.070, z), (p0 + 0.74, 0.070, z)])), 0.012, 0.05)
        for s in (0.10, 0.34, 0.58):
            gr.borchia(c, dritto(np.array([(p0 + s, 0.062, z)]))[0], posa(np.array([(0, -1, 0)]))[0] - posa(np.zeros((1, 3)))[0], 0.014)
    trave(c, *dritto(np.array([(p1 - 0.34, 0.045, 0.98), (p1 + 0.02, 0.045, 0.98)])), 0.045, 0.07, (0.8, 0.7, 0.58), "larice_molo")
    # tetto d'ardesia
    def tetto(k):
        for lato in (0, 1):
            gira = (lambda p: dritto(p)) if lato == 0 else (lambda p: dritto(np.c_[lungo - p[:, 0], fondo_ - p[:, 1], p[:, 2]]))
            pv.falda(k, -0.14, lungo + 0.14, (-0.24, alto - 0.19), (fondo_ / 2, colmo), gira, esposta=0.24, pezzo=(0.22, 0.42))
    k = pv.Cantiere(int(c.caso.integers(1 << 30)))
    tetto(k)
    for m, v in k.parti.items():
        c.parti[m] += v
    for lato in (0, 1):  # il tavolato sotto le ardesie, che chiude anche il timpano
        y0, z0, y1, z1 = -0.20, alto - 0.19 + 0.034, fondo_ / 2, colmo
        q = np.array([(x, y, z - giu) for giu in (0.015, 0.075) for x, y, z in ((-0.10, y0, z0), (lungo + 0.10, y0, z0), (lungo + 0.10, y1, z1), (-0.10, y1, z1))])
        if lato:
            q = np.c_[lungo - q[:, 0], fondo_ - q[:, 1], q[:, 2]]
        f = np.array([[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [3, 7, 4, 0], [1, 5, 6, 2]])
        uv = np.c_[q[:, 1] * 1.3 + q[:, 2] * 0.3, q[:, 0] + q[:, 2] * 0.5]
        c.aggiungi("larice_molo", dritto(q), f, uv[f], np.array([0.62, 0.55, 0.47]), False)
    for s in np.arange(-0.14, lungo + 0.1, 0.48):
        su_granito(c, lambda k: pv.blocco(k, "pietra", (min(0.47, lungo + 0.14 - s), 0.30, 0.13), lambda p: dritto(np.c_[p[:, 0] + s, p[:, 1] + fondo_ / 2 - 0.15, p[:, 2] + colmo - 0.01 - np.abs(p[:, 1] - 0.15) * 0.7]), 0.03, 0.14, 0.004, 0.008, pv.tinta_pietra(k, 1.0), dentro=0.15))


# ---------------------------------------------------------------- bitte, parabordi, segnale

def bitta(c, x, z):
    """Tonda e bassa, con i solchi che i cavi hanno scavato dal lato del mare."""
    r, h = 0.33, 0.62
    prof = [(r * 1.04, -0.02), (r * 1.05, 0.05), (r * 1.01, 0.16)]
    for q in (0.24, 0.31, 0.38):
        prof += [(r * 0.99, q - 0.032), (r * 0.915, q - 0.010), (r * 0.915, q + 0.010), (r * 0.99, q + 0.032)]
    prof += [(r * 0.99, 0.47), (r * 0.97, h - 0.08), (r * 0.90, h - 0.025), (r * 0.76, h), (r * 0.35, h + 0.012), (0.001, h + 0.014)]
    seme = int(c.caso.integers(1 << 30))

    def posa(p):
        d = p[:, :2] / np.maximum(np.linalg.norm(p[:, :2], axis=1, keepdims=True), 1e-6)
        g = pv.onda(p, seme, 0.5) * 0.014 + pv.onda(p, seme + 1, 0.15) * 0.005
        return np.c_[p[:, :2] + d * g[:, None] * (p[:, 2:3] < h - 0.01), p[:, 2]] + G(x, z, CIMA)
    su_granito(c, lambda k: pv.tornito(k, prof, posa, "pietra", pv.tinta_pietra(k, 1.02), 28))


def parabordo(c, x, z, dentro):
    """Un tronco squadrato contro cui la nave si appoggia: staffe di ferro lo legano alla faccia del molo."""
    a, b = G(x, z, -2.3), G(x, z, CIMA - 0.06 + c.a_caso(-0.05, 0.16))
    trave(c, a, b, 0.27, 0.27, (0.86, 0.78, 0.68), "larice_molo", tondo=0.035, storta=0.014, passo=0.3)
    n = G(*dentro) / np.linalg.norm(dentro)
    t = np.cross(SU, n)
    for h in (2.05, 0.95, -0.55):
        for s in (-1, 1):
            p = G(x, z, h) + t * s * 0.150
            ferro(c, p - n * 0.15, p + n * 0.20, 0.012, 0.06)
        ferro(c, G(x, z, h) - n * 0.150 - t * 0.156, G(x, z, h) - n * 0.150 + t * 0.156, 0.012, 0.06)


def segnale(c):
    """Il fuoco che si guarda entrando: palo di quercia in un dado di pietra, pioli per salire a portare la legna, cesto di ferro."""
    x, z = A.SEGNALE
    base = CIMA + 0.9
    for q0, q1, z0, z1 in ((x - 0.7, x - 0.02, z - 0.7, z + 0.7), (x - 0.02, x + 0.7, z - 0.7, z + 0.7)):  # due pezzi stretti attorno al piede del palo
        for h0, h1 in ((0, 0.44), (0.44, 0.9)):
            su_granito(c, lambda k: pv.blocco(k, "pietra", (q1 - q0 - 0.01, z1 - z0, h1 - h0 - 0.008), lambda p: p + G(q0 + 0.005, z1, CIMA + h0), 0.06, 0.22, 0.008, 0.02, pv.tinta_pietra(k, 1.04), senza=((2, 0),), dentro=0.2))
    trave(c, G(x, z, base - 0.1), G(x, z, CIMA + 4.62), 0.30, 0.30, (0.80, 0.70, 0.60), tondo=0.03, passo=0.3, storta=0.014)
    for h in (base + 0.06, CIMA + 4.5):
        for g in (0, 1):
            for s in (-1, 1):
                d = np.array([(1, 0, 0), (0, 1, 0)][g], float)
                e = np.array([d[1], d[0], 0])
                ferro(c, G(x, z, h) + d * s * 0.158 - e * 0.163, G(x, z, h) + d * s * 0.158 + e * 0.163, 0.012, 0.07)
    for i in range(6):
        h = CIMA + 1.3 + 0.5 * i
        trave(c, G(x - 0.33, z, h), G(x + 0.33, z, h), 0.055, 0.045, (0.9, 0.8, 0.66), storta=0.003)
    # il cesto si apre verso l'alto: l'aria entra da sotto e il carbone non cade
    h0, h1, n = CIMA + 4.60, CIMA + 5.28, 12
    gr_ferro = np.array([0.34, 0.26, 0.21]) * 2
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        giro = lambda r, h: G(x + math.cos(a) * r, z + math.sin(a) * r, h)
        ferro(c, giro(0.20, h0), giro(0.30, h0 + 0.03), 0.03, 0.012)
        ferro(c, giro(0.30, h0 + 0.03), giro(0.40, h1), 0.032, 0.012)
        ferro(c, giro(0.40, h1), giro(0.43, h1 + 0.10), 0.026, 0.012)
    for r, h in ((0.305, h0 + 0.05), (0.355, h0 + 0.36), (0.405, h1)):
        for p0, p1 in zip(*(lambda q: (q[:-1], q[1:]))([G(x + math.cos(t) * r, z + math.sin(t) * r, h) for t in np.linspace(0, 2 * math.pi, 17)])):
            ferro(c, p0, p1, 0.012, 0.045)
    pv.tornito(c, [(0.001, h0), (0.30, h0), (0.30, h0 + 0.02), (0.001, h0 + 0.02)], lambda p: p + G(x, z), "ferro_forgiato", gr_ferro, 12)
    for _ in range(0 if orti.LONTANO else 46):
        a, r, g = c.a_caso(0, 6.28), 0.25 * math.sqrt(c.a_caso(0, 1)), c.a_caso(0.07, 0.13)
        orti.sasso(c, G(x + r * math.cos(a), z + r * math.sin(a), h0 + 0.02 + c.a_caso(0, 0.16)), (g, g * 0.8, g * 0.8), c.a_caso(0, 6), c.a_caso(-0.6, 0.6), "ferro_forgiato", 0.20, 0.28)


# ---------------------------------------------------------------- merci e lavoro

def bancale(c, x0, x1, z0, z1):
    for x in np.linspace(x0 + 0.10, x1 - 0.10, 3):
        trave(c, G(x, z0, CIMA + 0.05), G(x, z1, CIMA + 0.05), 0.11, 0.10, (0.82, 0.74, 0.64), storta=0.004)
    n = max(3, int((z1 - z0) / 0.17))
    for z in np.linspace(z0 + 0.07, z1 - 0.07, n):
        trave(c, G(x0, z, CIMA + 0.115), G(x1, z, CIMA + 0.115), 0.13, 0.028, (0.90, 0.82, 0.72), storta=0.003, tondo=0.005)


def corda(c, punti, raggio=0.014, fitta=8):
    p = np.asarray(punti, float)
    if not orti.LONTANO and len(p) > 2:
        s = np.linspace(0, len(p) - 1, (len(p) - 1) * fitta + 1)
        p = np.stack([np.interp(s, np.arange(len(p)), p[:, k]) for k in range(3)], 1)
        for _ in range(3):
            p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    pv.filo(c, p, raggio, k=4 if orti.LONTANO else 7)


def ardesie(c, x0, z0, seme):
    """Lastre da tetto messe in piedi, che di piatto si rompono: legate al bancale, pronte per la nave."""
    x1, z1, h = x0 + 0.9, z0 + 0.9, 0.13
    bancale(c, x0, x1, z0, z1)
    x = x0 + 0.05
    while x < x1 - 0.06:
        g = c.a_caso(0.016, 0.034)
        alta, larga = c.a_caso(0.54, 0.62), c.a_caso(0.74, 0.82)
        giu = c.a_caso(-0.02, 0.02)
        pv.blocco(c, "ardesia", (g, larga, alta), lambda p: np.c_[p[:, 0] + 0.07 * p[:, 2], p[:, 1:]] + G(x, z0 + 0.45 + larga / 2 + giu, CIMA + h), 0.005, 0.22, 0.004, 0.005, np.array([1, 1, 1.0]) * c.a_caso(0.7, 1.25), senza=((2, 0),), dentro=0.15)
        x += g + 0.003
    for z in (z0 + 0.25, z0 + 0.66):
        corda(c, [G(x0 + 0.02, z, CIMA + 0.06), G(x0 + 0.03, z, CIMA + 0.5), G(x0 + 0.10, z, CIMA + 0.755), G(x0 + 0.5, z, CIMA + 0.765), G(x1 + 0.00, z, CIMA + 0.74), G(x1 + 0.03, z, CIMA + 0.4), G(x1 + 0.01, z, CIMA + 0.06)], 0.013)


def sacco(c, dove, gira, lungo=0.78, largo=0.46, alto=0.24):
    """Un sacco pieno coricato, schiacciato dove appoggia, con la bocca legata."""
    n, m = (8, 6) if orti.LONTANO else (22, 14)
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 2 * math.pi, m, endpoint=False), indexing="ij")
    pieno = np.power(np.clip(1 - np.abs(u) ** 3.2, 0, 1), 0.42)
    seme = int(c.caso.integers(1 << 30))
    y, z = np.sign(np.cos(v)) * np.abs(np.cos(v)) ** 0.75 * largo / 2 * (0.30 + 0.70 * pieno), np.sign(np.sin(v)) * np.abs(np.sin(v)) ** 0.8 * alto / 2 * (0.10 + 0.90 * pieno)
    p = np.stack([u * lungo / 2, y, np.maximum(z, -alto * 0.43) + alto * 0.43], -1).reshape(-1, 3)
    p += (pv.onda(p, seme, 0.35) * 0.014 + pv.onda(p, seme + 1, 0.09) * 0.004)[:, None] * np.array([0.3, 1, 0.8])
    g = np.array([(math.cos(gira), math.sin(gira), 0), (-math.sin(gira), math.cos(gira), 0), (0, 0, 1)])
    f = np.array([[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)])[:, ::-1]
    uv = np.array([[(j * 0.09, i * 0.04), ((j + 1) * 0.09, i * 0.04), ((j + 1) * 0.09, (i + 1) * 0.04), (j * 0.09, (i + 1) * 0.04)] for i in range(n - 1) for j in range(m)])[:, ::-1]
    c.aggiungi("tela_sacco", p @ g + np.asarray(dove, float), f, uv, np.array([0.86, 0.78, 0.66]) * c.a_caso(0.82, 1.1))


def sale_sotto_tela(c):
    """Sacchi di sale sollevati da terra e coperti: l'umido li scioglie."""
    x0, x1, z0, z1 = A.SALE_SOTTO_TELA
    bancale(c, x0 + 0.1, x1 - 0.1, z0 + 0.05, z1 - 0.05)
    for fila in range(3):
        for i in range(3 - (fila == 2)):
            for j in range(2):
                sacco(c, G(x0 + 0.52 + 0.68 * i + 0.34 * (fila == 2) + c.a_caso(-0.03, 0.03), z0 + 0.34 + 0.52 * j + c.a_caso(-0.03, 0.03), CIMA + 0.135 + 0.205 * fila), c.a_caso(-0.1, 0.1) + (math.pi if c.caso.random() < 0.5 else 0), 0.72)
    alti = [G(x0 - 0.05, z0 - 0.02, CIMA + 0.98), G(x1 + 0.05, z0 - 0.02, CIMA + 0.98), G(x1 + 0.05, z1 + 0.05, CIMA + 1.22), G(x0 - 0.05, z1 + 0.05, CIMA + 1.22)]
    for q in alti:
        orti.legno(c, q * (1, 1, 0) + (0, 0, CIMA), q + (0, 0, 0.07), 0.034)
    n, m = (5, 5) if orti.LONTANO else (26, 18)
    s, t = np.meshgrid(np.linspace(-0.04, 1.04, n), np.linspace(-0.10, 1.04, m), indexing="ij")
    p = sum(w[..., None] * q for w, q in zip(((1 - s) * (1 - t), s * (1 - t), s * t, (1 - s) * t), alti))
    molle = np.sin(np.clip(s, 0, 1) * math.pi) * np.sin(np.clip(t, 0, 1) * math.pi)
    p[..., 2] += 0.03 - 0.17 * molle + 0.012 * np.sin(s * 23 + t * 9) * (1 - molle) - 0.9 * np.clip(-t, 0, 1)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    f = np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], 1)
    uv = np.stack([s * 2.5, t * 1.4], -1).reshape(-1, 2)
    c.aggiungi("tela_ocra", p.reshape(-1, 3), f[:, ::-1], uv[f[:, ::-1]], np.array([1.0, 0.94, 0.84]))
    c.aggiungi("tela_ocra", p.reshape(-1, 3) - (0, 0, 0.006), f, uv[f], np.array([0.55, 0.48, 0.40]))
    for q in alti[:2]:  # i tiranti davanti, a due sassi forati
        piede = q * (1, 1, 0) + (0, 0.34, CIMA)
        orti.sasso(c, piede - (0, 0, 0.01), (0.26, 0.24, 0.22), c.a_caso(0, 3), 0, "granito_molo", 1.0, 0.25)
        corda(c, [q + (0, 0, 0.04), (q + piede) / 2 + (0, 0, 0.10), piede + (0, 0, 0.2)], 0.011)
        orti.lega(c, q + (0, 0, 0.02), (0, 0, 1), 0.040, 4, 0.009)


def carriola(c, x, z, gira):
    """La carriola dei sacchi: una ruota sola, le stanghe fanno da leva."""
    g = np.array([(math.cos(gira), math.sin(gira), 0), (-math.sin(gira), math.cos(gira), 0), (0, 0, 1)])
    q = lambda *p: np.array(p, float) @ g + G(x, z, CIMA)
    for s in (-1, 1):
        trave(c, q(-0.62, s * 0.15, 0.24), q(0.95, s * 0.30, 0.50), 0.05, 0.06)
        trave(c, q(0.40, s * 0.25, 0.42), q(0.46, s * 0.30, 0.0), 0.05, 0.05)
        for k in range(2):
            trave(c, q(-0.28, s * 0.235, 0.41 + 0.13 * k), q(0.50, s * 0.305, 0.53 + 0.13 * k), 0.022, 0.125, tondo=0.005)
    for a, b in ((-0.28, 0.41), (0.50, 0.53)):
        for k in range(2):
            trave(c, q(a, -0.25, b + 0.13 * k), q(a, 0.25, b + 0.13 * k), 0.022, 0.125, tondo=0.005)
    for k in range(4):
        trave(c, q(-0.28, -0.18 + 0.12 * k, 0.345), q(0.50, -0.20 + 0.135 * k, 0.465), 0.11, 0.02, tondo=0.004)
    for a0 in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        trave(c, q(-0.60, 0, 0.25), q(-0.60 + 0.21 * math.cos(a0), 0, 0.25 + 0.21 * math.sin(a0)), 0.045, 0.045)
    giro = [q(-0.60 + 0.235 * math.cos(t), 0, 0.25 + 0.235 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 19)]
    for a, b in zip(giro[:-1], giro[1:]):
        trave(c, a, b, 0.055, 0.045, su=(0, 0, 1), tondo=0.006)
    trave(c, q(-0.60, -0.17, 0.25), q(-0.60, 0.17, 0.25), 0.04, 0.04)


def cantiere_breccia(c):
    """La riparazione: due conci gia' uniti dalla chiave di quercia, la mazza e il palo di ferro. Il prossimo masso aspetta a galla."""
    sx, sz = A.LAVORO
    d = np.array(A.ASSE[3], float) - A.ROTTO[1]
    gira = -math.atan2(d[1], d[0])
    x, y = np.array([math.cos(gira), math.sin(gira), 0]), np.array([-math.sin(gira), math.cos(gira), 0])
    q = lambda p: np.asarray(p, float)[:, :1] * x + np.asarray(p, float)[:, 1:2] * y + np.asarray(p, float)[:, 2:3] * SU + G(sx, sz, CIMA)
    for s in (-0.62, 0.006):
        su_granito(c, lambda k: pv.blocco(k, "pietra", (0.61, 0.62, 0.50), lambda p: q(p + (s, -0.31, 0)), 0.035, 0.16, 0.006, 0.010, np.array([1.16, 1.12, 1.04]), senza=((2, 0),), dentro=0.1))
    lega_conci_fissa(c, q, 0.50)
    a, b = q([(-0.15, 0.62, 0.075), (0.42, 0.72, 0.075)])
    trave(c, a, b, 0.045, 0.04, (0.95, 0.82, 0.64))
    a, b = q([(-0.15, 0.50, 0.075), (-0.19, 0.76, 0.075)])
    trave(c, a, b, 0.15, 0.15, (0.72, 0.58, 0.44), tondo=0.02)
    ferro(c, *q([(-0.95, 0.52, 0.02), (0.05, 0.98, 0.02)]), 0.032, 0.032)


def lega_conci_fissa(c, q, h):
    giro = np.array([(-0.17, -0.075), (0, -0.032), (0.17, -0.075), (0.17, 0.075), (0, 0.032), (-0.17, 0.075)])
    p = q(np.r_[np.c_[giro, np.full(6, h - 0.05)], np.c_[giro, np.full(6, h + 0.008)]])
    f = np.array([[6, 7, 10, 11], [7, 8, 9, 10]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)])
    c.aggiungi("trave_al_sole", p, f, np.r_[giro, giro][:, ::-1][f], np.array([0.95, 0.76, 0.56]), False)


def galleggiante(c, seme):
    """Un masso portato a galla: quattro botti da 500 litri vuote, due travi, e una rete di corda sotto la pietra. Origine: sul pelo dell'acqua."""
    for dx in (-0.95, 0.95):
        for dy in (-0.62, 0.62):
            k = pv.Cantiere(int(c.caso.integers(1 << 30)))
            coricata = lambda p, dx=dx, dy=dy: np.stack([p[:, 2] - 0.475 + dx, p[:, 1] + dy, 0.02 - p[:, 0]], 1)
            pv.botte(k, coricata, 0.41, 0.95, 18)
            pv.tornito(k, [(0.001, 0.05), (0.35, 0.05)], coricata, "legno", pv.BRUNO * 0.8, 18)
            for m, v in k.parti.items():
                for p, f, uv, col, liscio in v:
                    bagno = np.clip((p[:, 2:3] + 0.05) / 0.16, 0, 1)
                    c.parti[m].append((p, f, uv, col * (0.42 + 0.58 * bagno), liscio))
    for y in (-0.62, 0.62):
        trave(c, (-1.65, y, 0.49), (1.65, y, 0.49), 0.15, 0.15, tondo=0.05, storta=0.012)
        for x in (-1.22, -0.68, 0.68, 1.22):
            if not orti.LONTANO:
                t = np.linspace(0, 4 * math.pi, 64)
                r = 0.44 + 0.03
                w = np.stack([x + (t / t[-1] - 0.5) * 0.07, y + np.sin(t) * r, 0.045 + np.cos(t) * r], 1)
                w[:, 2] = np.where(w[:, 2] > 0.36, np.maximum(w[:, 2], 0.58 - np.abs(w[:, 1] - y) * 0.45), w[:, 2])
                pv.filo(c, w, 0.016, k=6)
    for x in (-0.42, 0.42):  # le due travi portano il masso: la corda gli passa sotto
        corda(c, [(x, -0.62, 0.58), (x, -0.71, 0.47), (x * 0.9, -0.60, -0.2), (x * 0.8, -0.42, -1.05), (x * 0.7, 0, -1.32), (x * 0.8, 0.42, -1.05), (x * 0.9, 0.60, -0.2), (x, 0.71, 0.47), (x, 0.62, 0.58)], 0.022)
    k = pv.Cantiere(seme)
    m = np.array([1.0, 0.9, 0.86])
    pv.blocco(k, "pietra", m, lambda p: p - (m[0] / 2, m[1] / 2, 1.28), 0.40, 0.13, 0.012, 0.07, np.array([0.80, 0.80, 0.74]))
    for p, f, uv, col, liscio in k.parti["pietra"]:
        c.parti["granito_molo"].append((p, f, uv, col * 0.8, liscio))


def gomena(c):
    """Il cavo che trattiene il galleggiante: nasce lungo un metro su z, chi lo regge lo gira e lo allunga (old_mole.gd)."""
    t = np.linspace(0, 1, 15)
    pv.filo(c, np.stack([0 * t, -t, -0.14 * 4 * t * (1 - t)], 1), 0.020, k=7)


def anello_ormeggio(c, x, z, n):
    n = G(*n) / np.linalg.norm(n)
    p = G(x, z, 2.15)
    ferro(c, p - n * 0.05, p + n * 0.09, 0.05, 0.05)
    t = np.cross(SU, n)
    pv.anello(c, np.zeros(3), 0.12, 0.016, lambda q: q[:, :1] * t + q[:, 1:2] * n + q[:, 2:3] * SU + p + n * 0.08 - (0, 0, 0.11), "ferro_forgiato", FERRO * 2.2, 20, 6)


# ---------------------------------------------------------------- l'alga che si accende

def ciuffo(c, dove, fuori, lungo, seme):
    """Un cespo di fuco attaccato alla pietra: fronde larghe che ricadono. Colore: rosso tono, verde radice-punta, blu fase."""
    n = np.asarray(fuori, float) / np.linalg.norm(fuori)
    t = np.cross(SU, n)
    m = 3 if orti.LONTANO else 6
    for i in range(3 if orti.LONTANO else 7):
        w, h = c.a_caso(0.26, 0.40) * (1.5 if orti.LONTANO else 1), lungo * c.a_caso(0.7, 1.2)
        foglio, riga = int(c.caso.integers(4)), int(c.caso.integers(2))
        s = np.linspace(0, 1, m)
        apre, storto, base, su = c.a_caso(0.02, 0.13), c.a_caso(-0.4, 0.4), c.a_caso(-0.22, 0.22), c.a_caso(-0.10, 0.10)
        sporge = 0.012 + apre * np.sin(s * math.pi * 0.75)
        filo = np.asarray(dove, float) + t * base + SU * su + n * sporge[:, None] + t * (storto * 0.22 * s)[:, None] - SU * (s * h)[:, None]
        lato = t * math.cos(storto * 0.6) + n * math.sin(storto) * 0.35
        larga = w / 2 * np.interp(s, [0, 0.2, 1], [0.7, 1, 1])
        p = np.concatenate([filo - lato * larga[:, None], filo + lato * larga[:, None]])
        u0 = 0.004 + 0.153 * foglio
        uv = np.r_[np.c_[np.full(m, u0), 0.03 + riga * 0.5 + s * 0.45], np.c_[np.full(m, u0 + 0.150), 0.03 + riga * 0.5 + s * 0.45]]
        uv[:, 1] = 1 - uv[:, 1]
        f = np.array([[k, m + k, m + k + 1, k + 1] for k in range(m - 1)])
        tinta = np.c_[np.full(2 * m, c.a_caso(0.75, 1.0)), np.r_[s, s] * 0.75 + 0.25, np.full(2 * m, c.a_caso(0, 1))]
        c.aggiungi("alga_risacca", p, f, uv[f], tinta)


def alghe(c):
    """Dove la pietra finisce e batte l'onda: gli orli della breccia, il fianco e gli spigoli della scala. Di notte li disegnano."""
    def riga(a, b, fuori, quote, passo):
        a, b = np.array(a, float), np.array(b, float)
        lungo = np.linalg.norm(b - a)
        for q in quote:
            s = c.a_caso(0, passo)
            while s < lungo:
                x, z = a + (b - a) * s / lungo
                ciuffo(c, G(x, z, q + c.a_caso(-0.16, 0.16)), fuori, c.a_caso(0.34, 0.56), 0)
                s += passo * c.a_caso(0.6, 1.4) * (2 if orti.LONTANO else 1)
    for asse, testa in ((RADICE, False), (BRACCIO, True)):
        sin, des = lati(asse, -3.5, 2.3)
        a, b = (sin[0], des[0]) if testa else (sin[-1], des[-1])
        lungo, posa = piano_verso(a, b, asse[1] if testa else asse[-2])
        n = posa(np.array([(0, -1, 0), (0, 0, 0)]))
        fuori = n[0] - n[1]
        spinta = np.array([fuori[0], -fuori[1]]) * 0.16
        riga(np.array(a) + spinta, np.array(b) + spinta, fuori, (0.02, -0.30, -0.62, -0.94, -1.26), 0.26)
        # gira l'angolo sulla faccia interna
        p, q = np.array(des[0 if testa else -1]), np.array(des[1 if testa else -2])
        d = (q - p) / np.linalg.norm(q - p)
        m = np.array([-d[1], d[0]])
        m = m if m @ (p - np.array(sin[0 if testa else -1])) > 0 else -m
        riga(p + m * 0.03, p + d * 2.2 + m * 0.03, G(*m), (0.0, -0.34, -0.70, -1.05), 0.30)
    (bx, bz), (ax, az), largo, y0, y1 = A.SCALA_ATTRACCO
    d = np.array([ax - bx, az - bz]) / math.dist((ax, az), (bx, bz))
    m = np.array([-d[1], d[0]])
    m = m if m[1] < 0 else -m  # verso il porto, a nord
    n = round((y1 - y0) / 0.17)
    for i in range(n):  # sul fianco, uno per gradino: la punta pende sotto l'alzata
        h = y0 + (i + 1) * (y1 - y0) / n
        if h < 0.35:
            x, z = np.array([bx, bz]) + d * (i + 0.5) * math.dist((ax, az), (bx, bz)) / n + m * (largo / 2 + 0.03)
            ciuffo(c, G(x, z, h - 0.06), G(*m), 0.42, 0)
    riga(np.array([bx, bz]) - m * largo / 2 - d * 0.02, np.array([bx, bz]) + m * largo / 2 - d * 0.02, G(*-d), (-1.5,), 0.3)


# ---------------------------------------------------------------- insieme

def orlo_rotto(asse, in_testa, seme):
    """Quanto manca del lastrico sull'orlo del varco: morsi larghi una lastra."""
    caso = np.random.default_rng(seme)
    a, b = (np.array(q[0 if in_testa else -1]) for q in lati(asse, -2.5, 2.6))
    d = np.array(asse[1] if in_testa else asse[-2], float) - np.array(asse[0] if in_testa else asse[-1])
    d /= np.linalg.norm(d)
    s = np.linspace(0, 1, 11)
    fondo_ = np.array([caso.uniform(0.02, 0.60) * (0.25 if i in (0, 10) else 1) for i in range(11)])
    return Polygon([tuple(a - d * 0.3)] + [tuple(a + (b - a) * t + d * q) for t, q in zip(s, fondo_)] + [tuple(b - d * 0.3)])


def senza_nulle(c):
    """Toglie le facce schiacciate su una riga, che nascono dove un pezzo e' tagliato di netto."""
    def aree(p, f):
        q = p[f]
        d = q[:, 2] - q[:, 0]
        return np.linalg.norm(np.cross(q[:, 1] - q[:, 0], d), axis=1) + (np.linalg.norm(np.cross(d, q[:, 3] - q[:, 0]), axis=1) if f.shape[1] == 4 else 0)
    for m, v in c.parti.items():
        c.parti[m] = [(p, f[aree(p, f) > 1e-7], uv[aree(p, f) > 1e-7], col, liscio) for p, f, uv, col, liscio in v]


def forme():
    gancio = Polygon(A.fascia(A.GANCIO, -2.3, 1.9))
    braccio = Polygon(A.fascia(BRACCIO, -2.3, 2.3)).difference(gancio).difference(orlo_rotto(BRACCIO, True, 5))
    testa = Point(TESTA).buffer(RAGGIO, 24).difference(unary_union([gancio, braccio]))
    return gancio, braccio, testa


def muri(c, asse, interno=True, s1=2.3, esterno=True, salta=()):
    sin, des = lati(asse, -3.5, s1)
    for i in range(len(asse) - 1):
        if i in salta:
            continue
        if interno:
            parete(c, des[i], des[i + 1], asse[i], A.FONDO, CIMA - 0.13)
        if esterno:  # dietro i massi, il muro si vede solo sopra di loro
            parete(c, sin[i], sin[i + 1], asse[i], 0.2, CIMA, passo=0.8)


def gradini_di_terra(c):
    """Dalla spiaggia al piano: tre metri e mezzo di scala fra due spalle."""
    (x, za), (_x, zb), largo, y0, y1 = A.GRADINI
    n = max(2, round((y1 - y0) / 0.17))
    p = (zb - za) / n
    for i in range(n):
        tagli = np.r_[0, np.sort(c.caso.uniform(0.9, largo - 0.9, 2)), largo]
        for a, b in zip(tagli[:-1], tagli[1:]):
            if b - a > 0.05:
                su_granito(c, lambda k: pv.blocco(k, "pietra", (b - a - 0.01, p + 0.10, (y1 - y0) / n + 0.03), lambda q: np.c_[q[:, 0] + x - largo / 2 + a, q[:, 1] - (za + (i + 1) * p + 0.088), q[:, 2] + y0 + i * (y1 - y0) / n - 0.02], 0.03, 0.26, 0.004, 0.008, pv.tinta_pietra(k, 0.98), senza=((2, 0),), dentro=0.3))
    for s in (-1, 1):
        q = [(x + s * largo / 2, za), (x + s * largo / 2, zb)]
        k = pv.Cantiere(int(c.caso.integers(1 << 30)))
        parete(k, *q, (x, za), -1.7, y1, pezzo=(0.5, 0.95), corso=(0.3, 0.42), passo=0.34)
        for p_, f, uv, col, liscio in k.parti["granito_molo"]:
            alto = y0 + np.ceil(np.clip(-p_[:, 1] - za, 1e-3, zb - za) / p) * (y1 - y0) / n - 0.10
            giu = (p_[:, 2] < alto - 0.01)[f].any(1)
            if giu.any():
                c.parti["granito_molo"].append((np.c_[p_[:, :2], np.minimum(p_[:, 2], alto)], f[giu], uv[giu], col, liscio))


# pezzi lunghi divisi in due, di qua e di la' di questa z: ognuno passa alla versione lontana per conto suo
DIVISI = {"RadiceMuriA": 24.5, "RadicePiano": 36.0, "RadiceParapetto": 36.0}


def errore(nome, punti):
    """Di quanto puo' spostarsi la superficie togliendo un punto (m): i muri si guardano da oltre l'acqua, il resto ci si cammina accanto."""
    return np.full(len(punti), 0.012 if "Muri" in nome or nome in ("Breccia", "Testa") else 0.006, np.float32)


def parti_di(nome, c):
    """Il pezzo intero, o le sue due meta'."""
    if nome not in DIVISI:
        return [(nome, c)]
    fuori = []
    for suffisso, verso in (("", -1), ("2", 1)):
        k = pv.Cantiere(1)
        for m, v in c.parti.items():
            for p, f, uv, col, liscio in v:
                z = -p[:, 1] - DIVISI[nome]
                if min(z.max(), -z.min()) > 3.0:  # il fondo sotto le lastre sta a cavallo: si divide per facce
                    di_qua = z[f].mean(1) * verso >= 0
                    usati, giri = np.unique(f[di_qua], return_inverse=True)
                    p, f, uv, col = p[usati], giri.reshape(-1, f.shape[1]), uv[di_qua], np.broadcast_to(col, (len(p), 3))[usati]
                elif z.mean() * verso < 0:
                    continue
                k.parti[m].append((p, f, uv, col, liscio))
        fuori.append((nome + suffisso, k))
    return fuori


DUE_FACCE = ("alga_risacca", "tela_ocra")
A_GALLA = ("Galleggiante", "Gomena")


def triangoli(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def costruisci():
    gancio, braccio, testa = forme()

    def tratto_radice(da, a):
        def fai(c):
            sin, des = lati(RADICE, -3.5, 2.3)
            for i in range(da, a):
                parete(c, des[i], des[i + 1], RADICE[i], A.FONDO, CIMA - 0.13)
                parete(c, sin[i], sin[i + 1], RADICE[i], 0.2, CIMA, passo=0.8)
        return fai

    def piano_radice(c):
        lastrico(c, RADICE, -2.3, 2.3, Polygon(A.fascia(RADICE, -2.3, 2.3)).difference(orlo_rotto(RADICE, False, 9)))

    def para_radice(c):
        parapetto(c, RADICE)
        k = A.BLOCCO
        sin, des = A.fascia(k, -2.3, 2.3)[:2], A.fascia(k, -2.3, 2.3)[2:][::-1]
        lungo, posa = piano_verso(sin[0], des[0], k[1])
        for a, b in ((0.0, 2.35), (2.35, 4.6)):  # il concio caduto dal parapetto, spaccato in due
            su_granito(c, lambda q: pv.blocco(q, "pietra", (b - a - 0.03, 0.80, 0.90), lambda p: posa(p + (a, 0, CIMA - 0.01)), 0.11, 0.18, 0.012, 0.035, pv.tinta_pietra(q, 1.0), senza=((2, 0),), dentro=0.1))

    def breccia(c):
        sezione(c, RADICE, False)
        sezione(c, BRACCIO, True)
        cantiere_breccia(c)
        for (x, z), n in A.ANELLI:
            anello_ormeggio(c, x, z, n)

    def para_braccio(c):
        asse = BRACCIO[:2] + [(8.0, 60.87)]
        parapetto(c, asse)

    def testata(c):
        lastrico_tondo(c, TESTA, RAGGIO, testa)
        a0, a1 = A.PARAPETTO_TESTA
        parete_tonda(c, TESTA, 4.95, -1.49, -0.35, A.FONDO, CIMA - 0.13)  # lo spigolo interno, fra braccio e gancio
        parete_tonda(c, TESTA, 4.95, a0 - 0.5, a1 + 0.35, A.FONDO, CIMA - 0.13)
        for z0, z1, tondo in ((-0.14, 0.66, 0.05), (0.66, 1.37, 0.10)):
            n = 11 + (z0 > 0)
            g = np.linspace(a0, a1, n + 1)
            for p, q in zip(g[:-1], g[1:]):
                def posa(v, p=p, q=q):
                    r = 4.93 - v[:, 1]
                    a = q - 0.009 / r - v[:, 0] / ((q - p) * 4.35) * (q - p - 0.018 / r)
                    return np.stack([TESTA[0] + np.cos(a) * r, -(TESTA[1] + np.sin(a) * r), CIMA + z0 + v[:, 2]], 1)
                su_granito(c, lambda k: pv.blocco(k, "pietra", ((q - p) * 4.35, 1.12, z1 - z0 - 0.014), posa, tondo, 0.28, 0.008, 0.026, pv.tinta_pietra(k, 1.0), senza=() if z0 > 0 else ((2, 0),), dentro=0.25))
        giro = lambda p: (lambda a, r: np.stack([TESTA[0] + np.cos(a) * r, -(TESTA[1] + np.sin(a) * r), p[:, 2]], 1))(a1 - p[:, 0] * (a1 - a0), 4.80 - p[:, 1] * 0.86)
        cuore(c, giro)

    def gancio_muri(c):
        sin, des = lati(A.GANCIO, -3.5, 1.9)
        parete(c, des[0], des[1], A.GANCIO[0], A.FONDO, CIMA - 0.13)
        parete(c, sin[0], sin[1], A.GANCIO[0], 0.2, CIMA, passo=0.8)
        parete(c, sin[1], des[1], A.GANCIO[0], A.FONDO, CIMA - 0.13)

    def gancio_sopra(c):
        lastrico(c, A.GANCIO, -2.3, 1.9, gancio)
        parapetto(c, A.GANCIO)
        for x, z in A.BITTE_GANCIO:
            bitta(c, x, z)

    def attracco(c):
        scala_attracco(c)
        for x, z in A.BITTE:
            bitta(c, x, z)
        for x, z in A.PARABORDI:
            parabordo(c, x, z, (0.13, 1.0))

    def merci(c):
        for i, (x, z) in enumerate(A.ARDESIE):
            ardesie(c, x, z, i)
        sale_sotto_tela(c)
        carriola(c, *A.CARRIOLA)

    lavori = {"RadiceMuriA": tratto_radice(0, 1), "RadiceMuriB": tratto_radice(1, 2), "RadiceMuriC": tratto_radice(2, 3), "Gradini": gradini_di_terra, "RadicePiano": piano_radice, "RadiceParapetto": para_radice, "Breccia": lambda c: alleggerisci(c, breccia, 1.5), "Riparo": lambda c: alleggerisci(c, riparo, 1.6),
              "BraccioMuri": lambda c: muri(c, BRACCIO), "BraccioPiano": lambda c: lastrico(c, BRACCIO, -2.3, 2.3, braccio), "BraccioParapetto": para_braccio,
              "Testa": lambda c: alleggerisci(c, testata, 1.2), "GancioMuri": gancio_muri, "Gancio": gancio_sopra, "Segnale": lambda c: alleggerisci(c, segnale, 1.5), "Attracco": attracco, "Merci": lambda c: alleggerisci(c, merci, 1.7), "Alghe": alghe,
              "Galleggiante0": lambda c: alleggerisci(c, lambda k: galleggiante(k, 31), 2.5), "Galleggiante1": lambda c: alleggerisci(c, lambda k: galleggiante(k, 32), 2.5), "Gomena": gomena}
    conti, far, vicini = {}, {}, {}
    for prefisso in ("", "Lontano_"):
        orti.LONTANO = bool(prefisso)
        if prefisso:
            gr.alla_buona()
            pv.blocco = orti.cassa_da_ritoccare
        for i, (nome, fai) in enumerate(lavori.items()):
            c = pv.Cantiere(7100 + i)
            fai(c)
            senza_nulle(c)
            if prefisso:  # le facce delle casse restano piane
                c.parti = {m: [(*q[:4], q[4] and len(q[0]) > 20) for q in v] for m, v in c.parti.items()}
            for titolo, parte in parti_di(nome, c):
                o = parte.finisci(prefisso + titolo)
                if nome == "Alghe":  # i colori dell'alga sono numeri per lo shader, non tinte
                    o.data.materials[0].name = "alga_risacca"
                conti[o.name] = triangoli(o)
                if not prefisso:
                    vicini[titolo] = o
                    far[titolo] = float(math.ceil(14 + max(o.dimensions) / 2))
        if not prefisso:
            # cio' che galleggia si muove: si guarda da solo, e non copre il molo
            for gruppo in [[o for n, o in vicini.items() if not n.startswith(A_GALLA)]] + [[o] for n, o in vicini.items() if n.startswith(A_GALLA)]:
                facce_nascoste.togli(gruppo, DUE_FACCE)
            prima = dict(conti)
            conti.update({n: triangoli(o) for n, o in vicini.items()})
            print("facce nascoste tolte:", sum(prima.values()), "->", sum(conti.values()), "triangoli")
    gr.alla_buona(vero=True)
    orti.LONTANO = False
    print("vicino", sum(v for k, v in conti.items() if not k.startswith("L")), "lontano", sum(v for k, v in conti.items() if k.startswith("L")))
    print(conti)
    print("far_from", json.dumps(far))


def scogliera(cartella):
    """I massi al largo, in tre file: le rocce finite della riva, ferme per peso e incastro."""
    caso, erba = np.random.default_rng(71), orti.Posa()
    chi = {"masso_a": (1.56, 1.18, 1.97), "masso_d": (1.20, 1.53, 1.48), "masso_f": (0.64, 0.91, 1.0), "masso_b": (1.02, 0.58, 0.76), "masso_c": (0.54, 0.52, 0.96)}
    nomi, posti, ultimo = [], [], None
    for asse in (RADICE, BRACCIO, A.GANCIO):
        for t, alto, basso in ((-4.25, 0.75, -1.9), (-5.35, 0.10, -2.5), (-6.3, -0.9, -3.4)):
            filo = np.array(lati(asse, t, t + 1)[0])
            lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(filo, axis=0), axis=1))]
            s = caso.uniform(0.2, 0.8)
            while s < lungo[-1]:
                nome = caso.choice([n for n in chi if n != ultimo])
                ultimo = nome
                lx, lz, h = chi[nome]
                k = caso.uniform(1.25, 1.6) / max(lx, lz)
                x, z = (np.interp(s, lungo, filo[:, q]) for q in (0, 1))
                cima = alto + caso.uniform(-0.35, 0.15)
                posti.append((x + caso.uniform(-0.2, 0.2), cima - h * k, z + caso.uniform(-0.2, 0.2), caso.uniform(0, 6.28), k))
                nomi.append(nome)
                s += caso.uniform(1.5, 2.1)
    # il varco: massi del molo caduto, sott'acqua nel mezzo e a pelo verso il largo
    a, b = (np.array(q) for q in A.ROTTO)
    for t, cima in ((-3.0, 0.38), (-2.0, -1.2), (-0.7, -1.9), (0.7, -2.1), (1.8, -2.3)):
        x, z = (np.array(A.fascia([tuple(a), tuple(b)], t, t + 1)[0]) + A.fascia([tuple(a), tuple(b)], t, t + 1)[1]) / 2
        nomi.append(("masso_a", "masso_f", "masso_d", "masso_c", "masso_b")[len(nomi) % 5])
        lx, lz, h = chi[nomi[-1]]
        k = 0.95 / max(lx, lz)
        posti.append((x, cima - h * k, z, caso.uniform(0, 6.28), k))
    righe = []
    for x, y, z, g, k in posti:
        co, si = math.cos(g) * k, math.sin(g) * k
        righe.append("Transform3D(%s)" % ", ".join("%.4f" % v for v in (co, 0, si, 0, k, 0, -si, 0, co, x, y, z)))
    testo = '[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\nscript = ExtResource("1_planting")\n'
    testo += "kinds = PackedStringArray(%s)\nplaces = Array[Transform3D]([%s])\n" % (", ".join('"%s"' % n for n in nomi), ", ".join(righe))
    (Path(cartella) / "molo_scogliera.tres").write_text(testo)
    print("massi", len(nomi))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci()
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "molo.glb"), **orti.FILE)
    conti = sfoltisci.sfoltisci(str(Path(sys.argv[1]) / "molo.glb"), errore, lambda nome, materiale: nome.startswith("Lontano_") or materiale in (*DUE_FACCE, "ardesia"))  # le ardesie sono spesse un dito
    conti = {n: q for n, q in conti.items() if not n.startswith("Lontano_")}
    print("sfoltiti:", sum(q[0] for q in conti.values()), "->", sum(q[1] for q in conti.values()), {n: q[1] for n, q in conti.items()})
    scogliera(sys.argv[2])
