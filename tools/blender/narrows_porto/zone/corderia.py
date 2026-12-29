"""La corderia dietro la veleria: lo strumento che torce le funi lungo il parapetto, lo spiazzo dei sacchi da colpire, la terra battuta.

    python3 corderia.py CARTELLA_GLB CARTELLA_TRES

Scrive corderia.glb (le costruzioni), corderia_terra.glb (il terreno) e corderia_erba.tres. Le misure sono quelle dei pezzi grigi di
`revisione.py`, approvati il 29/12/2026, che restano a fermare Wren; i materiali vengono dalla tavola 2 e da `materiali_corderia.py`.

Come lavora: chi sta alla ruota gira la manovella, la cinghia passa sul bordo della ruota e fa girare i tre ganci, ognuno torce un
capo. Dall'altra parte i tre capi finiscono sul gancio della slitta, che gira al contrario: il cono scanalato li tiene divisi e
dietro di lui si chiudono in una fune. Torcendosi la fune si accorcia e tira la slitta: per questo ha i pattini, le pietre e due solchi.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import Point
from shapely.ops import unary_union

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import gru_ruota as gr  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from orti import FRESCO, da_linea, maglia, sasso  # noqa: E402
from pezzi_interni import CORDA, assi_di, cavicchio, nodo, ritorta, trave_vera  # noqa: E402
from rupe_strati import frattale, sfuma  # noqa: E402

RADICE = QUI.parents[3]
ARGENTO = orti.ARGENTO * (0.74, 0.70, 0.64)  # all'ombra della rupe il legno resta piu' scuro che negli orti
Q = 17.0
pv.LATI.update(scisto=1.6, arenaria=1.7, legno_barca=0.8, tela_sacco=0.8, corno_bue=1.0)
pv.CURVA.update(legno_barca=1.2, tela_sacco=1.2)
SACCHI_X, SACCHI_Y = 18.0, (44.85, 46.15)
RUOTA, RAGGIO, PIANO = np.array([6.45, 47.55, Q + 0.58]), 0.50, 47.55  # la ruota gira in faccia alla corsia
FUSI = ((-0.30, 1.27), (0.0, 1.34), (0.30, 1.27))  # i tre ganci: di lato e in alto
CAVALLETTI, TACCA = (41.07, 43.07, 45.07), Q + 0.815
CONO = (41.98, 42.30)  # dalla punta alla testa
ORO, CENERE = CORDA * (1.04, 1.06, 1.12), CORDA * (0.72, 0.79, 0.95)  # canapa nuova, canapa vecchia
PECE = np.array([0.36, 0.29, 0.235])
BRUNO = np.array([0.66, 0.52, 0.40])


# ---------------------------------------------------------------- attrezzi

def trave(c, da, a, largo, alto, colore=ARGENTO, su=(0, 0, 1), materiale="quercia_argento", **k):
    """Una trave squadrata ad ascia, con gli spacchi; da lontano una scatola."""
    if orti.LONTANO:
        base, lungo = assi_di(da, a, su)
        pv.blocco(c, materiale, (lungo, largo, alto), lambda p: (p - (0, largo / 2, alto / 2)) @ base + np.asarray(da, float), colore=np.asarray(colore) * c.a_caso(0.86, 1.12), fibra=0)
    else:
        trave_vera(c, da, a, largo, alto, colore, su, materiale=materiale, **k)


def corda(c, punti, raggio, colore=ORO, trefoli=3, k=5):
    if orti.LONTANO:
        pv.filo(c, np.asarray(punti, float), raggio, colore=np.asarray(colore) * 0.92, k=4)
    else:
        ritorta(c, punti, raggio, colore, None, trefoli, k)


def giri(c, dove, asse, raggio, grosso, quanti, colore=ORO):
    if orti.LONTANO:
        base, _ = assi_di((0, 0, 0), asse)
        lungo = quanti * grosso * 1.9
        pv.tornito(c, [(raggio + grosso * 0.7, -lungo / 2), (raggio + grosso * 0.7, lungo / 2)], lambda p: p @ base[[1, 2, 0]] + np.asarray(dove, float), "corda", colore, 9)
    else:
        nodo(c, dove, asse, raggio + grosso * 0.4, grosso, quanti, colore)


def spina(c, dove, verso, raggio=0.013):
    if not orti.LONTANO:
        cavicchio(c, dove, verso, raggio, 0.012, ARGENTO * 0.72, "quercia_argento")


def griglia(c, materiale, p, uv, colore, chiusa=False):
    """Una superficie a righe e colonne: p (n, m, 3), uv in metri. `chiusa`: l'ultima riga torna sulla prima (uv ha una riga in piu')."""
    n, m = p.shape[:2]
    i, j = (k.ravel() for k in np.meshgrid(np.arange(n if chiusa else n - 1), np.arange(m - 1), indexing="ij"))
    q = (i + 1) % n
    f = np.stack([i * m + j, q * m + j, q * m + j + 1, i * m + j + 1], 1)
    u = np.stack([uv[i, j], uv[i + 1, j], uv[i + 1, j + 1], uv[i, j + 1]], 1)
    c.aggiungi(materiale, p.reshape(-1, 3), f, u, np.broadcast_to(colore, p.shape).reshape(-1, 3))


def curva(punti, n):
    """Una linea morbida per i punti dati."""
    p = np.asarray(punti, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], n)
    q = np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], 1)
    for _ in range(max(1, n // 14)):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


# ---------------------------------------------------------------- i sacchi

def palco(c):
    """Due montanti e una trave presi da una barca demolita: la vernice si scaglia ancora. I piedi stanno in zoccoli di pietra, fuori dal bagnato."""
    x = SACCHI_X
    for y, v in ((42.98, 1), (48.02, -1)):
        trave(c, (x, y, Q + 0.06), (x, y, Q + 2.71), 0.155, 0.155, (1.0, 1.0, 1.0) if v > 0 else (0.90, 0.95, 0.96), (0, 1, 0), "legno_barca", spacchi=3, storta=0.008)
        for k, (dx, dy, mat) in enumerate(((-0.19, 0.0, "scisto"), (0.19, 0.01, "arenaria"), (0.0, -0.18, "arenaria"), (0.0, 0.18, "scisto"))):
            m = (0.20, 0.36, 0.25) if dx else (0.24, 0.19, 0.22)
            sasso(c, (x + dx, y + dy, Q - 0.06), np.array(m) * c.a_caso(0.92, 1.08), c.a_caso(-0.08, 0.08), 0, mat, c.a_caso(0.85, 1.05), 0.22, 0.30)
        trave(c, (x, y + v * 0.70, Q + 2.74), (x, y + v * 0.05, Q + 2.02), 0.10, 0.09, ARGENTO * 0.80, (1, 0, 0), spacchi=1)  # la saetta
        for z, d in ((2.12, 0.0), (2.66, 0.62)):
            spina(c, (x - 0.052, y + v * (0.14 + d * 0.8), Q + z), (-1, 0, 0))
            spina(c, (x + 0.052, y + v * (0.14 + d * 0.8), Q + z), (1, 0, 0))
        for s in (-1, 1):  # due bandelle di ferro inchiodano la trave
            pv.blocco(c, "ferro", (0.006, 0.05, 0.30), (x + s * 0.082 - 0.003, y - 0.025, Q + 2.54), 0.002, 0.1, 0.0005, 0.001, FERRO * 0.95)
            for z in (2.58, 2.66, 2.80):
                if not orti.LONTANO:
                    borchia(c, (x + s * 0.086, y, Q + z), (s, 0, 0), 0.011)
    trave(c, (x, 42.70, Q + 2.785), (x, 48.30, Q + 2.785), 0.16, 0.155, (0.94, 0.98, 1.0), (0, 0, 1), "legno_barca", spacchi=3, storta=0.012)
    for y in SACCHI_Y:  # la fune fa tre giri sulla trave: il legno sotto e' lucido
        a = np.linspace(0, 6.283 * 3, 8 if orti.LONTANO else 90)
        r = (np.abs(np.cos(a)) ** 6 + np.abs(np.sin(a)) ** 6) ** (-1 / 6) * 0.104
        corda(c, np.stack([x + np.cos(a) * r, y + (a / a[-1] - 0.5) * 0.15, Q + 2.785 + np.sin(a) * r], 1), 0.021, CENERE)


COLLO, PENDE = 1.105, 0.845  # dal fondo del sacco al collo, dal collo alla trave
PROFILO = [(0.0, 0.0), (0.10, 0.004), (0.18, 0.028), (0.232, 0.080), (0.262, 0.17), (0.272, 0.32), (0.264, 0.50), (0.252, 0.68), (0.232, 0.82), (0.185, 0.94), (0.115, 1.02), (0.056, 1.07), (0.046, 1.105),
           (0.052, 1.135), (0.084, 1.185), (0.102, 1.215)]


def pelle_del_sacco(a, z, r, vecchio):
    """Quanto la tela sta in fuori in ogni punto, e il suo colore. a: angolo, z: altezza dal fondo, r: raggio del profilo."""
    s = 7 if vecchio else 3
    p = np.stack([np.cos(a) * r, np.sin(a) * r, z], -1).reshape(-1, 3)
    rumore = lambda k, scala: pv.onda(p, s * 10 + k, scala).reshape(a.shape)
    raccolto = sfuma(z, 0.70, 1.06)
    pieghe = np.cos(a * 15 + 1.3 * rumore(1, 0.5)) * 0.55 + np.cos(a * 23 + 2 + s) * 0.45
    d = 0.020 * raccolto * pieghe * np.clip(r / 0.16, 0.35, 1) + 0.008 * rumore(2, 0.33) + 0.0035 * rumore(3, 0.11)
    basso = np.exp(-((z - 0.07) / 0.07) ** 2)
    d += basso * 0.006 * np.cos(a * 11 + s)  # il peso della stoppa segna il fondo
    colpita = np.zeros_like(a)
    for lato, alto in ((0.0, 0.66), (math.pi, 0.60)):  # davanti e dietro, dove arrivano i pugni
        da = (a - lato + math.pi) % (2 * math.pi) - math.pi
        colpita = np.maximum(colpita, np.exp(-((z - alto) / 0.15) ** 2 - (da / 0.62) ** 2))
    d -= (0.042 if vecchio else 0.026) * colpita
    for h in (0.42, 0.47, 0.83):  # le grinze attorno all'ammaccatura
        d += 0.0055 * np.exp(-((z - h - 0.03 * np.sin(a * 2 + h * 9) - 0.012 * rumore(4, 0.25)) / 0.011) ** 2) * sfuma(np.abs(np.cos(a)), 0.2, 0.9)
    cucita = (a - 1.9 + math.pi) % (2 * math.pi) - math.pi
    d += 0.005 * np.exp(-((cucita * 0.26) / 0.007) ** 2)
    tono = 1 + 0.05 * rumore(5, 0.4) + 0.13 * colpita - 0.12 * raccolto * (pieghe < -0.3) - 0.30 * sfuma(0.10 - z, -0.10, 0.10) * (0.7 + 0.3 * rumore(6, 0.12))
    c = np.array([0.84, 0.88, 0.95] if vecchio else [0.98, 0.94, 0.86]) * tono[..., None]
    return d, c


def sacco(c, k):
    """Un sacco di tela da vela pieno di stoppa. Nasce attorno al collo, dove lo stringe la fune: li' si piega quando dondola.

    Il primo e' vecchio: sbiadito, ammaccato, con una toppa. Il secondo e' nuovo e ha gia' una scucitura da cui esce la stoppa.
    """
    vecchio, giu = k == 0, -COLLO  # il fondo, sotto il collo
    n, m = (14, 14) if orti.LONTANO else (120, 110)
    pr = curva(PROFILO, m)
    a = np.linspace(0, 2 * math.pi, n + 1)
    A, R = np.meshgrid(a, pr[:, 0], indexing="ij")
    Z = np.broadcast_to(pr[:, 1], A.shape)
    d, col = pelle_del_sacco(A, Z, R, vecchio)
    r = np.maximum(R + d * sfuma(R, 0.0, 0.08), 0)
    storto = 0.012 * np.sin(Z * 3 + k)
    p = np.stack([np.cos(A) * r + storto, np.sin(A) * r, Z + giu], -1)
    arco = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    uv = np.stack([A * 0.27, np.broadcast_to(arco, A.shape)], -1) + c.caso.random(2)
    griglia(c, "tela_sacco", p[:-1], uv, col[:-1], True)
    if not orti.LONTANO:
        dentro = p[:-1, -14:] * (0.94, 0.94, 1) - (0, 0, 0.004)  # il risvolto, sopra il collo
        griglia(c, "tela_sacco", dentro[:, ::-1], uv[:, -14:][:, ::-1], col[:-1, -14:][:, ::-1] * 0.45, True)

    def sulla_tela(ang, z, fuori=0.0):
        ang, z = np.asarray(ang, float), np.asarray(z, float)
        rr = np.interp(z, pr[6:, 1], pr[6:, 0])
        rr = rr + pelle_del_sacco(ang, z, rr, vecchio)[0] + fuori
        return np.stack([np.cos(ang) * rr + 0.012 * np.sin(z * 3 + k), np.sin(ang) * rr, z + giu], -1)

    giri(c, (0.012 * math.sin(3.3 + k), 0, giu + 1.105), (0, 0, 1), 0.050, 0.0085, 5, ORO if not vecchio else CENERE)
    if orti.LONTANO:
        return
    for z in np.arange(0.16, 0.92, 0.030):  # i punti della cucitura, in filo cerato
        s = np.linspace(-0.045, 0.045, 4)
        pv.filo(c, sulla_tela(1.9 + s, z + s * 0.16, 0.004), 0.0017, colore=CENERE * 1.1, k=4)
    if vecchio:  # la toppa, da un'altra vela
        a0, a1, z0, z1 = -0.60, 0.42, 0.30, 0.55
        A, Z = np.meshgrid(np.linspace(a0, a1, 26), np.linspace(z0, z1, 24), indexing="ij")
        Z = Z + 0.012 * np.sin(A * 7)
        orlo = np.minimum(np.minimum(A - a0, a1 - A) * 0.26, np.minimum(Z - Z.min(1, keepdims=True), Z.max(1, keepdims=True) - Z))
        griglia(c, "tela_sacco", sulla_tela(A, Z, 0.0055 * sfuma(orlo, -0.004, 0.008) - 0.001), np.stack([Z, A * 0.27], -1) + 0.3, np.array([0.66, 0.74, 0.80]) * (0.86 + 0.16 * sfuma(orlo, 0, 0.02))[..., None])
        for t in np.linspace(0.03, 0.97, 17):
            for z in (Z.min() + 0.016, Z.max() - 0.018):
                pv.filo(c, sulla_tela(a0 + t * (a1 - a0) + np.array([-0.02, 0.0, 0.02]), z + 0.012 * math.sin((a0 + t * (a1 - a0)) * 7) + np.array([-0.011, 0, 0.011]), 0.0085), 0.0017, colore=CENERE * 0.7, k=4)
        for t in np.linspace(0.06, 0.94, 9):
            for ang in (a0 + 0.03, a1 - 0.03):
                pv.filo(c, sulla_tela(ang + np.array([-0.04, 0.0, 0.04]), z0 + t * (z1 - z0) + np.array([-0.005, 0, 0.005]), 0.0085), 0.0017, colore=CENERE * 0.7, k=4)
    else:  # la stoppa che esce dalla scucitura
        for _ in range(46):
            z, ang = c.a_caso(0.27, 0.37), 1.9 + c.a_caso(-0.03, 0.03)
            da = sulla_tela(ang, z, -0.004)
            fuori = np.array([math.cos(ang), math.sin(ang), 0])
            t = np.linspace(0, 1, 6)[:, None]
            verso = fuori * c.a_caso(0.015, 0.045) + np.r_[c.caso.normal(0, 0.016, 2), 0]
            pv.filo(c, da + verso * t + np.array([0, 0, -1.0]) * t ** 2 * c.a_caso(0.02, 0.085) + 0.004 * np.sin(t * 9 + z * 90), 0.0013, colore=ORO * c.a_caso(0.95, 1.15), k=3)


def corda_del_sacco(c, k):
    """La fune dalla trave al collo del sacco, un pezzo a parte: nasce sotto la trave e gira li'. Il capo si perde nella bocca del sacco."""
    corda(c, [(0.012 * math.sin(3.3 + k), 0, -PENDE - 0.025), (0.004, 0, -PENDE + 0.395), (0, 0, -0.02)], 0.022, CENERE)
    giri(c, (0.004, 0, -PENDE + 0.225), (0, 0, 1), 0.024, 0.009, 4, CENERE)


# ---------------------------------------------------------------- lo strumento

def capo(i, y):
    """Dove passa il capo `i` (-1, 0, 1) all'altezza `y` della corsia."""
    tappe = np.array([(42.10, 0.045, Q + 0.90), (CONO[1], 0.085, Q + 0.90), (CAVALLETTI[1], 0.30, TACCA + 0.012), (CAVALLETTI[2], 0.30, TACCA + 0.012), (47.24, 0.30, Q + FUSI[i + 1][1] - 0.012)])
    g = 2 * math.pi * (i / 3) + math.pi / 2
    x, z = np.interp(y, tappe[:, 0], tappe[:, 1]) * i, np.interp(y, tappe[:, 0], tappe[:, 2])
    if y < CAVALLETTI[1]:  # verso il cono i tre capi si stringono attorno all'asse
        k = float(sfuma(np.array(y), CAVALLETTI[1], CONO[1]))
        r = np.interp(y, tappe[:2, 0], tappe[:2, 1])
        x, z = x * (1 - k) + math.cos(g) * r * k, z * (1 - k) + (Q + 0.90 + math.sin(g) * r) * k
    pancia = 0.018 * math.sin(math.pi * np.clip((y % 2 - 1.07) % 2 / 2, 0, 1)) if CAVALLETTI[1] < y < 47.2 else 0
    return (RUOTA[0] + x, y, z - pancia)


def cerchio(c, r0, r1, spesso, a0, a1, y, materiale="legno", colore=BRUNO, **k):
    medio = (r0 + r1) / 2

    def porta(p):
        a, r = a0 + p[:, 0] / medio, r0 + p[:, 2]
        return np.stack([RUOTA[0] + np.sin(a) * r, y - spesso / 2 + p[:, 1], RUOTA[2] - np.cos(a) * r], 1)

    pv.blocco(c, materiale, ((a1 - a0) * medio, spesso, r1 - r0), porta, 0.006, 0.05, 0.001, 0.002, np.asarray(colore) * c.a_caso(0.9, 1.1), fibra=0, **k)


def girato(centro):
    """Porta un tornito in piedi (asse z) lungo la corsia (y)."""
    return lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1) + np.asarray(centro, float)


def gancio(c, x, y, z, verso, colore=FERRO):
    """Un uncino di ferro battuto, aperto in alto, sull'asse della corsia. `verso`: +1 guarda la ruota, -1 la slitta."""
    a = np.linspace(-math.pi / 2, math.pi * 0.95, 14)
    r = 0.030
    p = np.stack([np.full(14, x), y + verso * (0.06 + np.cos(a) * r), z + np.sin(a) * r], 1)
    pv.filo(c, np.r_[[(x, y - verso * 0.02, z), (x, y + verso * 0.022, z), (x, y + verso * 0.040, z - r * 0.6)], p[1:]], 0.0085, "ferro", colore, 7)


def ruota(c):
    """La ruota sta in un telaio di quercia bruna; i tre ganci passano in una tavola dipinta, che era il dritto di poppa di un gozzo."""
    x0, x1, sud, nord = 5.76, 7.14, PIANO - 0.13, PIANO + 0.13
    for x in (x0, x1):
        trave(c, (x, 46.98, Q + 0.05), (x, 48.06, Q + 0.05), 0.13, 0.12, PECE * 1.1, materiale="legno")
        trave(c, (x, PIANO, Q + 0.08), (x, PIANO, Q + 1.66), 0.115, 0.14, BRUNO, (0, 1, 0), "legno")
        for v in (-1, 1):
            trave(c, (x, PIANO + v * 0.44, Q + 0.10), (x, PIANO + v * 0.05, Q + 0.62), 0.07, 0.06, BRUNO * 0.9, (1, 0, 0), "legno", spacchi=1)
        for z in (0.58, 1.31):
            for v in (-1, 1):
                spina(c, (x, PIANO + v * 0.165, Q + z), (0, v, 0))
    for y in (sud, nord):  # le due traverse che portano l'asse
        trave(c, (x0 - 0.10, y, Q + 0.58), (x1 + 0.10, y, Q + 0.58), 0.065, 0.13, BRUNO * 1.05, materiale="legno")
    trave(c, (x0 - 0.13, PIANO, Q + 1.70), (x1 + 0.13, PIANO, Q + 1.70), 0.17, 0.09, BRUNO * 0.95, materiale="legno")
    trave(c, (x0 - 0.10, nord, Q + 1.31), (x1 + 0.10, nord, Q + 1.31), 0.04, 0.20, ARGENTO * 0.8)
    pv.blocco(c, "legno_barca", (1.58, 0.045, 0.27), lambda p: np.stack([x0 - 0.10 + p[:, 0], sud - 0.022 + p[:, 1], Q + 1.18 + p[:, 2] + 0.07 * np.sin(p[:, 0] / 1.58 * math.pi) * (p[:, 2] > 0.13)], 1), 0.008, 0.10, 0.001, 0.003, (1.05, 1.05, 1.05), fibra=0)
    # la ruota
    for i in range(6):
        a0 = i * math.pi / 3
        cerchio(c, RAGGIO - 0.075, RAGGIO, 0.075, a0 + 0.004, a0 + math.pi / 3 - 0.004, PIANO, colore=BRUNO * 1.08)
        for v in (-1, 1):  # le sponde tengono la cinghia
            cerchio(c, RAGGIO - 0.012, RAGGIO + 0.020, 0.016, a0 + 0.004, a0 + math.pi / 3 - 0.004, PIANO + v * 0.032, colore=BRUNO * 0.92)
        for d in (0.05, math.pi / 3 - 0.05):
            for v in (-1, 1):
                a = a0 + d
                spina(c, (RUOTA[0] + math.sin(a) * (RAGGIO - 0.04), PIANO + v * 0.038, RUOTA[2] - math.cos(a) * (RAGGIO - 0.04)), (0, v, 0), 0.008)
    for i in range(8):
        a = (i + 0.4) * math.pi / 4
        d = np.array([math.sin(a), 0, -math.cos(a)])
        trave(c, RUOTA + d * 0.06, RUOTA + d * (RAGGIO - 0.06), 0.050, 0.036, FRESCO * 0.95 if i == 5 else BRUNO, (0, 1, 0), "quercia_argento" if i == 5 else "legno", spacchi=1)  # un raggio cambiato da poco
    pv.tornito(c, [(0.0, -0.085), (0.055, -0.085), (0.062, -0.07), (0.078, -0.05), (0.082, 0.0), (0.078, 0.05), (0.062, 0.07), (0.055, 0.085), (0.0, 0.085)], girato(RUOTA), "legno", BRUNO * 0.85, 24)
    for v in (-1, 1):
        pv.tornito(c, [(0.064, -0.006), (0.069, -0.004), (0.069, 0.010), (0.064, 0.012)], girato(RUOTA + (0, v * 0.066, 0)), "ferro", FERRO, 20)
    pv.tornito(c, [(0.0, -0.24), (0.016, -0.235), (0.016, 0.34), (0.0, 0.345)], girato(RUOTA), "ferro", FERRO * 1.1, 10)
    # la manovella, dalla parte di chi lavora
    m = RUOTA + (0, 0.32, 0)
    g = np.array([0.78, 0, -0.62])
    pv.filo(c, [m, m + g * 0.10, m + g * 0.20, m + g * 0.27], 0.014, "ferro", FERRO, 8)
    pv.tornito(c, [(0.0, -0.01), (0.017, 0.0), (0.020, 0.03), (0.024, 0.09), (0.020, 0.15), (0.022, 0.165), (0.0, 0.172)], girato(m + g * 0.27), "legno", BRUNO * 1.45, 14)
    # i ganci, con la puleggia sul piano della ruota
    tondi = [Point(RUOTA[0], RUOTA[2]).buffer(RAGGIO + 0.004, 48)]
    for dx, dz in FUSI:
        x, z = RUOTA[0] + dx, Q + dz
        pv.tornito(c, [(0.0, -0.032), (0.050, -0.032), (0.050, -0.022), (0.036, -0.012), (0.034, 0.0), (0.036, 0.012), (0.050, 0.022), (0.050, 0.032), (0.0, 0.032)], girato((x, PIANO, z)), "legno", BRUNO * 1.2, 20)
        pv.tornito(c, [(0.0, -0.30), (0.0085, -0.30), (0.0085, 0.19), (0.0, 0.195)], girato((x, PIANO, z)), "ferro", FERRO * 1.1, 8)
        pv.tornito(c, [(0.010, -0.010), (0.024, -0.008), (0.024, 0.0), (0.010, 0.002)], girato((x, sud - 0.026, z)), "ferro", FERRO * 0.9, 12)
        gancio(c, x, PIANO - 0.29, z, -1)
        tondi.append(Point(x, z).buffer(0.036, 12))
    cinghia = np.array(unary_union(tondi).convex_hull.exterior.coords)
    pv.filo(c, np.stack([cinghia[:, 0], np.full(len(cinghia), PIANO), cinghia[:, 1]], 1), 0.0065, "corda", CENERE * 0.75, 6)


def cavalletto(c, k):
    """Quattro gambe divaricate e una barra con tre tacche, lucide dove scorrono i capi. A uno hanno rifatto una gamba."""
    y, x0, x1 = CAVALLETTI[k], 5.97, 6.93
    storto = c.a_caso(-0.02, 0.02)

    def barra(p):
        q = p + (x0 - 0.04, y - 0.045, Q + 0.765)
        for i in (-1, 0, 1):
            d = np.abs(q[:, 0] - (RUOTA[0] + i * 0.30)) / 0.055
            q[:, 2] -= np.where(p[:, 2] > 0.05, 0.048 * np.sqrt(np.clip(1 - d ** 2, 0, 1)), 0)
        q[:, 1] += storto * (p[:, 0] - 0.5)
        return q

    pv.blocco(c, "quercia_argento", (x1 - x0 + 0.08, 0.09, 0.10), barra, 0.010, 0.022, 0.001, 0.003, ARGENTO * (0.92, 0.9, 0.86)[k], fibra=0)
    p, f, uv, col, l = c.parti["quercia_argento"][-1]
    lucido = sum(np.exp(-((p[:, 0] - RUOTA[0] - i * 0.30) / 0.06) ** 2) for i in (-1, 0, 1)) * sfuma(p[:, 2], Q + 0.80, Q + 0.83)
    c.parti["quercia_argento"][-1] = (p, f, uv, col * (1 + lucido[:, None] * (0.22, 0.10, -0.06)), l)
    for x in (x0 + 0.07, x1 - 0.07):
        for v in (-1, 1):
            nuova = k == 1 and v > 0 and x > 6.5
            piede = (x + (0.05 if x > 6.5 else -0.05), y + v * 0.24, Q - 0.03)
            trave(c, piede, (x, y + v * 0.022, Q + 0.80), 0.058, 0.050, FRESCO * 0.98 if nuova else ARGENTO * (0.85, 0.95, 0.78)[k], (1, 0, 0), spacchi=1)
            spina(c, (x, y + v * 0.075, Q + 0.725), (0, v, 0.3), 0.010)
        trave(c, (x + (0.03 if x > 6.5 else -0.03), y - 0.20, Q + 0.30), (x + (0.03 if x > 6.5 else -0.03), y + 0.20, Q + 0.30), 0.030, 0.060, ARGENTO * 0.8, spacchi=0)
    if k == 2:  # allentato: l'hanno stretto con due giri di corda
        giri(c, (x0 + 0.06, y, Q + 0.70), (0, 0, 1), 0.075, 0.008, 3, CENERE)


def slitta(c):
    """Bassa e pesante, di legno incatramato: due pattini, tre pietre legate, un montante con il gancio che gira. I pattini sotto sono lucidi."""
    x, y0, y1 = RUOTA[0], 37.90, 39.22
    for s in (-1, 1):
        def pattino(p, s=s):
            t = np.clip(np.abs(p[:, 0] / (y1 - y0) - 0.5) * 2 - 0.72, 0, 1) / 0.28
            return np.stack([x + s * 0.55 - 0.05 + p[:, 1], y0 + p[:, 0], Q - 0.012 + p[:, 2] + 0.075 * t ** 2 * (1 - 0.5 * p[:, 2] / 0.13)], 1)
        pv.blocco(c, "legno", (y1 - y0, 0.10, 0.13), pattino, 0.014, 0.05, 0.001, 0.004, PECE * 1.15, fibra=0)
        p, f, uv, col, l = c.parti["legno"][-1]
        c.parti["legno"][-1] = (p, f, uv, col * (1 + 0.75 * sfuma(Q + 0.045 - p[:, 2], 0.0, 0.04)[:, None]), l)
    for y in (38.02, 38.42, 38.78, 39.08):
        trave(c, (x - 0.63, y, Q + 0.150), (x + 0.63, y, Q + 0.150), 0.10, 0.075, PECE * 1.25, materiale="legno")
        for s in (-1, 1):
            spina(c, (x + s * 0.55, y, Q + 0.188), (0, 0, 1), 0.014)
    for i, px in enumerate((-0.33, -0.11, 0.11, 0.33)):
        pv.blocco(c, "quercia_argento", (0.80, 0.20, 0.030), lambda p, px=px: np.stack([x + px - 0.10 + p[:, 1], 37.95 + p[:, 0], Q + 0.186 + p[:, 2]], 1), 0.004, 0.2, 0.001, 0.002, ARGENTO * (0.7, 0.8, 0.62, 0.75)[i], fibra=0)
    trave(c, (x, 39.06, Q + 0.16), (x, 39.06, Q + 1.05), 0.17, 0.14, PECE * 1.35, (0, 1, 0), "legno", spacchi=3)
    for s in (-1, 1):
        trave(c, (x + s * 0.50, 39.07, Q + 0.18), (x + s * 0.06, 39.07, Q + 0.72), 0.065, 0.075, PECE * 1.2, (0, 1, 0), "legno", spacchi=1)
    trave(c, (x, 38.74, Q + 0.19), (x, 39.00, Q + 0.66), 0.065, 0.075, PECE * 1.2, (1, 0, 0), "legno", spacchi=1)
    # il gancio passa da parte a parte e si gira con una stanga
    pv.tornito(c, [(0.0, -0.30), (0.013, -0.298), (0.013, 0.12), (0.0, 0.12)], girato((x, 39.10, Q + 0.90)), "ferro", FERRO * 1.1, 10)
    for y in (38.978, 39.142):
        pv.tornito(c, [(0.014, -0.006), (0.042, -0.005), (0.042, 0.005), (0.014, 0.006)], girato((x, y, Q + 0.90)), "ferro", FERRO * 0.9, 16)
    gancio(c, x, 39.20, Q + 0.90, 1)
    orti.legno(c, (x - 0.19, 38.84, Q + 0.80), (x + 0.21, 38.84, Q + 1.02), 0.017, FRESCO * 0.8, 0.003, 0.2)
    # le pietre: un disco di macina rotto e due lastre
    for m, dy, z, g, mat in (((0.72, 0.60, 0.13), 0, 0.212, 0.05, "scisto"), ((0.60, 0.52, 0.12), 0.02, 0.338, -0.12, "arenaria"), ((0.46, 0.44, 0.11), -0.02, 0.452, 0.22, "scisto")):
        sasso(c, (x + 0.02, 38.33 + dy, Q + z), m, g, 0, mat, 1.0, 0.24)
    for v in (-0.11, 0.13):  # la corda che le tiene, dal traverso di qua a quello di la'
        p = [(x - 0.60, 38.33 + v * 0.8, Q + 0.12), (x - 0.42, 38.33 + v, Q + 0.31), (x - 0.31, 38.33 + v, Q + 0.44), (x - 0.215, 38.33 + v, Q + 0.572), (x, 38.33 + v, Q + 0.583), (x + 0.245, 38.33 + v, Q + 0.572), (x + 0.345, 38.33 + v, Q + 0.44), (x + 0.44, 38.33 + v, Q + 0.31), (x + 0.60, 38.33 + v * 0.8, Q + 0.12)]
        corda(c, p, 0.012, CENERE)


def fune(c):
    """I tre capi, il cono scanalato, la fune che nasce dietro di lui."""
    asse = np.array([RUOTA[0], 0, Q + 0.90])
    for i in (-1, 0, 1):
        ys = np.r_[np.linspace(42.12, 43.0, 14), np.linspace(43.07, 47.20, 40)]
        corda(c, [capo(i, y) for y in ys], 0.0115, ORO * c.a_caso(0.94, 1.06), 2, 4)
        giri(c, np.array(capo(i, 47.19)) + (0, 0, 0.004), (0, 1, 0), 0.011, 0.006, 4, ORO)
    # la fune poggia nella tacca di mezzo del primo cavalletto, poi arriva al gancio
    p = curva([(asse[0], 42.02, Q + 0.90), (asse[0], 41.6, Q + 0.885), (asse[0], CAVALLETTI[0], TACCA + 0.035), (asse[0], 40.3, Q + 0.862), (asse[0], 39.33, Q + 0.898)], 40)
    corda(c, p, 0.031, ORO)
    giri(c, (asse[0], 39.40, Q + 0.897), (0, 1, 0), 0.030, 0.009, 6, CENERE)
    a = np.linspace(0.4, 5.9, 18)  # l'occhio, infilato nel gancio
    corda(c, np.stack([np.full(18, asse[0]) + 0.012 * np.cos(a), 39.32 - 0.052 * np.cos(a), Q + 0.90 + 0.034 * np.sin(a)], 1), 0.015, ORO)
    # il cono: legno di pero, tre scanalature, la testa verso la ruota
    n, m = (18, 6) if orti.LONTANO else (90, 34)
    t = np.linspace(0, 1, m)
    r = np.interp(t, [0, 0.12, 0.45, 0.72, 0.90, 0.97, 1.0], [0.036, 0.048, 0.088, 0.108, 0.102, 0.075, 0.0])
    A, T = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), t, indexing="ij")
    R = np.broadcast_to(r, A.shape)
    solco = np.zeros_like(A)
    for i in range(3):
        g = 2 * math.pi * (i / 3) + math.pi / 2
        d = np.abs((A - g + math.pi) % (2 * math.pi) - math.pi) * np.maximum(R, 0.03)
        solco = np.maximum(solco, np.sqrt(np.clip(1 - (d / 0.017) ** 2, 0, 1)))
    R = R - solco * np.minimum(0.020, R * 0.5)
    p = np.stack([asse[0] + np.cos(A) * R, CONO[0] + T * (CONO[1] - CONO[0]), asse[2] + np.sin(A) * R], -1)
    griglia(c, "legno", p[:-1, ::-1], np.stack([A * 0.1, T * 0.33], -1)[:, ::-1], (np.array([1.02, 0.80, 0.58]) * (1 - 0.30 * solco + 0.05 * np.sin(A * 5))[..., None])[:-1, ::-1], True)


# ---------------------------------------------------------------- la tettoia

def alta(y):
    """Il sotto della falda: sale verso la rupe."""
    return Q + 2.5 + (y - 45.45) / 3.55 * 0.9


def tettoia(c):
    """Pali di legno portati dal mare, scandole di quercia, pertiche e sassi contro il vento. L'acqua cola davanti, lontano dalla ruota."""
    for x, y in ((5.58, 45.78), (8.08, 45.78), (5.60, 48.62), (8.06, 48.62)):
        cima = alta(y) - 0.10
        orti.legno(c, (x, y, Q - 0.10), (x + c.a_caso(-0.02, 0.02), y, cima), 0.082, ARGENTO * c.a_caso(0.86, 1.02), 0.012, 0.16)
        for j in range(6):
            a, s = j * 1.047 + c.a_caso(-0.2, 0.2), c.a_caso(0.14, 0.21)
            sasso(c, (x + math.cos(a) * 0.17, y + math.sin(a) * 0.17, Q - 0.05), (s * 1.2, s * 0.85, s * 0.72), a + 1.57, 0, ("scisto", "pietra_licheni")[int(c.caso.integers(2))], 0.95, 0.4, 0.3)
    for y in (45.78, 48.62):
        trave(c, (5.42, y, alta(y) - 0.055), (8.34, y, alta(y) - 0.055), 0.13, 0.11, ARGENTO * 0.82)
    for x, v in ((5.58, 1), (8.08, -1)):
        trave(c, (x + v * 0.52, 45.78, alta(45.78) - 0.11), (x + v * 0.05, 45.78, Q + 1.98), 0.075, 0.07, ARGENTO * 0.75, (0, 1, 0), spacchi=1)
        spina(c, (x + v * 0.10, 45.74, Q + 2.05), (0, -1, 0))
    su = np.array([0, 3.55, 0.9]) / math.hypot(3.55, 0.9)
    fuori = np.array([0, -su[2], su[1]])
    piede = np.array([0, 45.45, Q + 2.5])
    for x in (5.50, 6.21, 6.90, 7.58, 8.26):
        orti.legno(c, piede + (x, 0, 0) - su * 0.06 + fuori * 0.032, piede + (x + c.a_caso(-0.03, 0.03), 0, 0) + su * 3.70 + fuori * 0.032, 0.036, ARGENTO * c.a_caso(0.7, 0.9), 0.006, 0.1)
    for s in np.arange(0.05, 3.7, 0.34):  # i correnti sotto le scandole
        trave(c, piede + (5.40, 0, 0) + su * s + fuori * 0.077, piede + (8.36, 0, 0) + su * s + fuori * 0.077, 0.055, 0.020, ARGENTO * c.a_caso(0.6, 0.8), fuori, spacchi=0, passo=0.3)
    esposta, file = 0.205, 18
    for i in range(file):
        s, x = -0.10 + i * esposta, 5.34
        while x < 8.40:
            w = c.a_caso(0.085, 0.19)
            a, b = x, min(x + w, 8.42)
            x += w
            caso = c.caso.random()
            if b - a < 0.05 or (caso < 0.022 and 0 < i < file - 1):
                continue  # il vento se n'e' portata qualcuna
            lungo, corta, gira, alza = min(0.44, 3.72 - s), c.a_caso(-0.02, 0.03), c.a_caso(-0.03, 0.03), c.a_caso(0, 0.008)

            def porta(p, a=a, s=s, lungo=lungo, corta=corta, gira=gira, alza=alza, w=b - a):
                v = p[:, 1] / lungo
                t = s + corta + p[:, 1] + (p[:, 0] - w / 2) * gira
                n = 0.090 + p[:, 2] * (1 - 0.45 * v) + 0.030 * (1 - v) + alza + 0.010 * ((p[:, 0] / w - 0.5) * 2) ** 2 * (1 - v)  # imbarcate dal sole
                return piede + np.stack([a + p[:, 0], 0 * t, 0 * t], 1) + t[:, None] * su + n[:, None] * fuori

            tinta = FRESCO * c.a_caso(0.80, 0.95) if caso > 0.965 else ARGENTO * c.a_caso(0.60, 1.08) * (1, c.a_caso(0.97, 1.03), c.a_caso(0.92, 1.02))
            pv.blocco(c, "quercia_argento", (b - a - 0.006, lungo, 0.017), porta, 0.004, 0.15, 0.001, 0.002, tinta, senza=((2, 0), (1, 1)), fibra=1, dentro=0.12, muschio=0.50 * math.exp(-i / 4.0) * c.a_caso(0, 1))
    for s in (0.62, 2.35):
        orti.legno(c, piede + (5.30, 0, 0) + su * s + fuori * 0.165, piede + (8.46, 0, 0) + su * (s + 0.05) + fuori * 0.165, 0.030, ARGENTO * 0.85, 0.008, 0.3)
        for x in (5.72, 6.55, 7.28, 8.02):
            g = c.a_caso(0.17, 0.25)
            sasso(c, piede + (x + c.a_caso(-0.1, 0.1), 0, 0) + su * (s - 0.10) + fuori * 0.120, (g * 1.3, g, g * 0.62), c.a_caso(-0.5, 0.5), 0.25, ("scisto", "arenaria", "pietra_licheni")[int(c.caso.integers(3))], 1.0, 0.42, 0.2)


def canapa(c):
    """La canapa pettinata, appesa all'asciutto dietro la ruota, e una fune finita sul palo: e' qui che la vengono a prendere."""
    y, z = 48.52, Q + 2.10
    trave(c, (5.55, 48.60, z), (8.12, 48.60, z), 0.05, 0.075, ARGENTO * 0.75, spacchi=1)
    for x, grossa in ((5.98, 1.0), (6.62, 0.85), (7.42, 1.1)):
        trave(c, (x, 48.62, z + 0.01), (x, y - 0.09, z + 0.05), 0.024, 0.024, FRESCO * 0.7, spacchi=0)
        lungo = 0.94 * grossa
        n, m = (9, 8) if orti.LONTANO else (40, 34)
        A, T = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, 1, m), indexing="ij")
        r = np.interp(T, [0, 0.03, 0.10, 0.20, 0.34, 0.62, 0.86, 1.0], [0.016, 0.034, 0.038, 0.030, 0.052, 0.070, 0.056, 0.012]) * grossa  # una coda: stretta alla legatura, sfatta in fondo
        r = r * (1 + (0.10 + 0.12 * T) * np.cos(A * 6 + T * 2.2 + x) + 0.07 * np.cos(A * 14 - T * 3) + 0.05 * T * np.cos(A * 23 + 1))
        p = np.stack([x + np.cos(A) * r * 1.15 + 0.022 * np.sin(T * 5 + x) * T, y - 0.03 + np.sin(A) * r * 0.8, z + 0.075 - T * lungo * (1 + 0.05 * T * np.cos(A * 5))], -1)
        tinta = np.array([1.12, 0.86, 0.55]) * (0.86 + 0.20 * np.cos(A * 6 + T * 2.2 + x) * (0.4 + T))[..., None]
        griglia(c, "quercia_argento", p[:-1, ::-1], np.stack([A * 0.05 + x, T * lungo], -1)[:, ::-1], tinta[:-1, ::-1], True)
        giri(c, (x + 0.012 * math.sin(1.44), y - 0.03, z + 0.075 - 0.20 * lungo), (0, 0, 1), 0.031 * grossa, 0.006, 5, CENERE)
        if not orti.LONTANO:
            for _ in range(60):  # i fili che scappano
                a, t0 = c.a_caso(0, 6.28), c.a_caso(0.3, 0.75)
                rr = 0.066 * grossa
                da = np.array([x + math.cos(a) * rr * 1.25, y - 0.03 + math.sin(a) * rr * 0.75, z + 0.075 - t0 * lungo])
                t = np.linspace(0, 1, 6)[:, None]
                pv.filo(c, da + t * (math.cos(a) * 0.012, math.sin(a) * 0.012, -c.a_caso(0.16, 0.36)) + 0.006 * np.sin(t * c.a_caso(3, 8) + a), 0.0011, colore=ORO * c.a_caso(0.95, 1.2), k=3)
    x, yy, z = 8.08, 45.66, Q + 1.62  # la matassa di fune sul palo
    trave(c, (x, 45.80, z), (x, yy - 0.10, z + 0.05), 0.030, 0.030, FRESCO * 0.7, spacchi=0)
    for i in range(5):
        a = np.linspace(0, 2 * math.pi, 12 if orti.LONTANO else 34)
        gx, gz = 0.143 + (0.013, -0.014, 0.015, -0.012, 0.004)[i], c.a_caso(0.255, 0.285)
        corda(c, np.stack([x + np.sin(a) * gx, yy - 0.010 - i * 0.014 + 0.012 * np.cos(a), z + 0.035 - gz + np.cos(a) * gz], 1), 0.013, ORO * 0.93, 3, 4)
    for lato in (-1, 1):  # legata ai due fianchi, che non si sciolga
        giri(c, (x + lato * 0.145, yy - 0.037, z - 0.24), (0, 0, 1), 0.031, 0.007, 4, CENERE)


# ---------------------------------------------------------------- terreno

PIANO_BORDO = [(5.38, 33.38), (27.0, 33.38), (27.0, 49.2), (5.38, 49.2)]
VIE = [((28.0, 39.4), (25.6, 39.8), (25.3, 45.4), (12.0, 45.6), (8.9, 44.4), (8.9, 34.7), (25.2, 34.7), (25.6, 39.4)), ((14.0, 45.5), (22.5, 45.5)), ((6.45, 48.4), (7.9, 48.2), (8.0, 46.4), (8.7, 44.5))]


def lontano_da(p, scatole):
    m = np.full(len(p), 9.0)
    for x0, x1, y0, y1 in scatole:
        m = np.minimum(m, np.hypot(np.maximum(np.maximum(x0 - p[:, 0], p[:, 0] - x1), 0), np.maximum(np.maximum(y0 - p[:, 1], p[:, 1] - y1), 0)))
    return m


def battuta(p):
    """Quanto manca alla zona calpestata (m, negativo dentro): la via, lo spiazzo attorno ai sacchi, la corsia della fune."""
    via = np.minimum.reduce([da_linea(p, v) for v in VIE]) - 0.85
    sacchi = np.hypot((p[:, 0] - SACCHI_X) / 1.35, p[:, 1] - 45.5) - 2.1
    corsia = lontano_da(p, [(5.75, 7.4, 37.6, 48.3)]) - 0.25
    return np.minimum(np.minimum(via, sacchi), corsia) + 0.55 * frattale(p, 0.55, 173, 4)


def rilievo_terra(p):
    """Un palmo di gobbe al massimo: ai sacchi la terra e' scavata dai piedi, i pattini della slitta hanno fatto due solchi."""
    m = battuta(p)
    nudo = 1 - sfuma(m, -0.25, 0.9)
    z = 0.012 * frattale(p, 0.9, 177, 3) * nudo + np.clip(0.5 + 0.8 * frattale(p, 0.17, 175, 3), 0, 1.3) * 0.030 * (1 - nudo) + 0.008
    for y in SACCHI_Y:
        d = np.hypot(p[:, 0] - SACCHI_X, (p[:, 1] - y) / 0.75)
        z += -0.045 * np.exp(-(d / 0.75) ** 2) + 0.012 * np.exp(-((d - 1.25) / 0.35) ** 2)
    lungo = sfuma(p[:, 1], 36.9, 38.0) * (1 - sfuma(p[:, 1], 43.4, 45.6))  # la slitta torna indietro ogni volta
    for s in (-1, 1):
        d = np.abs(p[:, 0] - RUOTA[0] - s * 0.55) + 0.012 * np.sin(p[:, 1] * 2.3)
        z += lungo * (-0.026 * np.exp(-(d / 0.075) ** 4) + 0.012 * np.exp(-((d - 0.15) / 0.05) ** 2))
    return z, nudo, lungo


def rifai(vecchio, nome, righe, dentro, quota):
    """Rifa' un prato della riva: dentro la zona vale `quota(p)` (altezza, battuto, verde), al bordo si raccorda con quello di prima."""
    v = np.array([vecchio.matrix_world @ q.co for q in vecchio.data.vertices])
    f = [tuple(q.vertices) for q in vecchio.data.polygons]
    colori = vecchio.data.color_attributes["Color"]
    letti = np.empty(len(colori.data) * 4, np.float32)
    colori.data.foreach_get("color", letti)
    col = letti.reshape(-1, 4)
    if colori.domain == "CORNER":
        col = np.empty((len(v), 4))
        col[[a.vertex_index for a in vecchio.data.loops]] = letti.reshape(-1, 4)
    albero = BVHTree.FromPolygons([Vector(q) for q in v], f)
    X, Y = np.meshgrid(*righe, indexing="ij")
    p = np.stack([X, Y], -1).reshape(-1, 2)
    alti, tinte, buono = np.empty(len(p)), np.empty((len(p), 4)), np.zeros(len(p), bool)
    for i, (x, y) in enumerate(p):
        colpo = albero.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
        if colpo[0] is None:
            colpo = albero.find_nearest(Vector((x, y, v[:, 2].mean())))
        else:
            buono[i] = True
        alti[i] = colpo[0].z
        idx = list(f[colpo[2]])
        w = 1 / (np.linalg.norm(v[idx][:, :2] - (x, y), axis=1) + 1e-3)
        tinte[i] = (col[idx] * w[:, None]).sum(0) / w.sum()
    dove = dentro(p)
    k = sfuma(dove, -0.15, 0.55)
    z, nudo, verde = quota(p)
    z = alti * (1 - k) + z * k
    c = tinte * (1 - k[:, None]) + np.c_[nudo, verde, np.zeros(len(p)), np.ones(len(p))] * k[:, None]
    buono |= dove > -0.1
    n, m = X.shape
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    facce = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1)
    facce = facce[buono[facce].all(1)]
    maglia(nome, np.c_[p, z], facce, "prato", c)
    return BVHTree.FromPolygons([Vector(q) for q in np.c_[p, z]], facce.tolist())


def terreno():
    bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments/narrows_riva/riva_porto.glb"))
    bpy.context.view_layer.update()
    vecchio = bpy.data.objects["prato_veleria"]
    fitto = lambda a, b, passo: np.linspace(a, b, int((b - a) / passo) + 1)
    righe = [np.unique(np.r_[fitto(5.1, 7.6, 0.05), fitto(7.6, 15.8, 0.17), fitto(15.8, 20.2, 0.11), fitto(20.2, 27.0, 0.17)]),
             np.unique(np.r_[fitto(33.2, 36.6, 0.17), fitto(36.6, 48.4, 0.12), fitto(48.4, 49.2, 0.17)])]

    def quota(p):
        z, nudo, lungo = rilievo_terra(p)
        muri = np.minimum(np.abs(p[:, 1] - 49.0), lontano_da(p, [(10, 24, 36, 42)]))
        z = z + 0.05 * np.exp(-((muri / 0.22) ** 2))
        umido = np.exp(-lontano_da(p, [(5.4, 8.4, 45.2, 45.5)]) / 0.25)  # la gocciola della tettoia
        verde = np.clip(0.34 + 0.55 * frattale(p, 0.21, 179, 3) + 0.35 * np.exp(-muri / 0.5) + 0.4 * umido, 0, 1)
        return Q + z, np.clip(nudo - 0.5 * umido * (np.abs(p[:, 0] - 6.45) > 1.1), 0, 1), verde

    x0, y0 = PIANO_BORDO[0]
    x1, y1 = PIANO_BORDO[2]
    dentro = lambda p: np.minimum(np.minimum(p[:, 0] - x0, x1 + 1 - p[:, 0]), np.minimum(p[:, 1] - y0 + 0.6, y1 + 1 - p[:, 1])) + 0.5
    suolo = rifai(vecchio, "prato_corderia", righe, dentro, quota)
    for o in list(bpy.data.objects):
        if o.name != "prato_corderia":
            bpy.data.objects.remove(o)
    return suolo


def semina(suolo, cartella):
    """Erba solo dove non si passa: ai piedi di rupe, veleria e parapetto, e qualche ciuffo fra le chiazze."""
    caso, erba = np.random.default_rng(177), orti.Posa()
    p = np.c_[caso.uniform(5.5, 26.8, 9000), caso.uniform(33.5, 48.9, 9000)]
    muri = np.minimum.reduce([49.0 - p[:, 1], p[:, 0] - 5.4, p[:, 1] - 33.4, lontano_da(p, [(9.9, 24.1, 35.9, 42.1)])])
    libero, chiazza = battuta(p), frattale(p, 0.5, 195, 3)
    ingombro = lontano_da(p, [(9.9, 24.1, 35.9, 42.1), (5.6, 7.3, 37.7, 48.2), (17.7, 18.3, 42.7, 48.3)])
    for (x, y), v, m, q, g in zip(p, muri, libero, chiazza, ingombro):
        if v < 0.06 or g < 0.08 or m < 0.15:
            continue
        if caso.random() < 0.34 * math.exp(-v / 0.25) + 0.13 * (m > 0.5) * (q > -0.1):
            quota = suolo.ray_cast(Vector((x, y, 30)), Vector((0, 0, -1)))[0]
            if quota is not None:
                erba.metti("festuca_" + "abc"[int(caso.integers(3))], x, y, quota.z - 0.02, caso.uniform(0, 6.28), caso.uniform(0.5, 0.95))
    for che, x, y, k in (("erica_a", 25.9, 48.3, 0.9), ("erica_c", 26.3, 47.6, 0.8), ("erica_b", 12.4, 48.5, 0.8), ("ginestrone_c", 9.6, 48.4, 0.75), ("erica_a", 9.0, 48.6, 0.8)):
        quota = suolo.ray_cast(Vector((x, y, 30)), Vector((0, 0, -1)))[0] or Vector((x, y, Q))
        erba.metti(che, x, y, quota.z - 0.02, caso.uniform(0, 6.28), k)
    erba.salva(cartella / "corderia_erba.tres")


# ---------------------------------------------------------------- insieme

def costruisci(lavori, seme, perni=None):
    """Ogni pezzo da vicino e da lontano. `perni`: dove sta l'origine di quelli che si muovono."""
    conti, far = {}, {}
    for prefisso in ("", "Lontano_"):
        orti.LONTANO = bool(prefisso)
        if prefisso:
            gr.alla_buona()
        for i, (nome, fai) in enumerate(lavori.items()):
            c = pv.Cantiere(seme + i)
            fai(c)
            o = c.finisci(prefisso + nome)
            o.location = (perni or {}).get(nome, (0, 0, 0))
            conti[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
            if not prefisso:
                far[nome] = float(math.ceil(14 + max(o.dimensions) / 2))
    gr.alla_buona(vero=True)
    orti.LONTANO = False
    print(conti, "vicino", sum(v for k, v in conti.items() if not k.startswith("L")))
    print("far_from", json.dumps(far))


if __name__ == "__main__":
    modelli, pose = Path(sys.argv[1]), Path(sys.argv[2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"Palco": palco, "Sacco0": lambda c: sacco(c, 0), "Sacco1": lambda c: sacco(c, 1), "Ruota": ruota, "Slitta": slitta, "Fune": fune, "Tettoia": tettoia, "Canapa": canapa}
    lavori |= {f"Cavalletto{k}": (lambda c, k=k: cavalletto(c, k)) for k in range(3)}
    lavori |= {f"CordaSacco{k}": (lambda c, k=k: corda_del_sacco(c, k)) for k in range(2)}
    trave_sotto = Q + 2.70
    perni = {f"Sacco{k}": (SACCHI_X, y, trave_sotto - PENDE) for k, y in enumerate(SACCHI_Y)}
    perni |= {f"CordaSacco{k}": (SACCHI_X, y, trave_sotto) for k, y in enumerate(SACCHI_Y)}
    costruisci(lavori, 1700, perni)
    bpy.ops.export_scene.gltf(filepath=str(modelli / "corderia.glb"), **orti.FILE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    suolo = terreno()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "corderia_terra.glb"), **orti.FILE)
    semina(suolo, pose)
