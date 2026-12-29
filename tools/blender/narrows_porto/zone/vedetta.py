"""La vedetta sul ciglio: capanna di pietra, gradini fino al tetto, corno d'allarme, sperone di roccia, spiazzo davanti alla porta.

    python3 vedetta.py CARTELLA_GLB CARTELLA_TRES

Scrive vedetta.glb (le costruzioni e la roccia), vedetta_terra.glb (il terreno) e vedetta_erba.tres. Le misure sono quelle dei pezzi
grigi di `revisione.py`, approvati il 29/12/2026, che restano a fermare Wren; i materiali vengono dalla tavola 2 e da `materiali_corderia.py`.

Come si usa: chi e' di guardia siede sulla panca e guarda il mare dalla finestra bassa; col mare grosso accosta gli scuri. Se vede
qualcosa sale i gradini e suona il corno, che sta al riparo del parapetto. L'acqua del tetto esce dal beccuccio, dalla parte del vuoto.
I muri sono di scisto preso li' attorno; cantoni, stipiti e gradini di arenaria, che si squadra bene ma si consuma.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import cengia  # noqa: E402
import corderia  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import rupe_strati as st  # noqa: E402
from corderia import CENERE, PECE, corda, costruisci, giri, griglia, lontano_da, rifai, spina, trave  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from orti import da_linea, sasso  # noqa: E402
from pezzi_interni import anta_a_doghe, brocca, parete_calce  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

RADICE = QUI.parents[3]
ARGENTO, BRUNO = corderia.ARGENTO, corderia.BRUNO
Q, SOFFITTO, TETTO, CIMA = 23.0, 25.5, 25.75, 26.75
X0, X1, Y0, Y1, SPESSO = -31.6, -27.2, 50.9, 54.9, 0.4
PORTA, ALTA = (-30.1, -28.8), 25.15
FINESTRA, DAVANZALE, ARCHITRAVE = (51.9, 53.7), 23.75, 24.6
SX0, SX1, PIEDE, GRADINI, PEDATA = -27.0, -25.8, 56.68, 16, 0.28  # la scala
SALITA = (TETTO - Q) / GRADINI
BRACIERE = np.array([-28.15, 53.95])
SOTTO = 0.18  # quanto i muri entrano nella terra


# ---------------------------------------------------------------- muratura

def scelta_muro(caso):
    """Scisto, con qualche pietra di campo coperta di licheni e qualche avanzo di arenaria."""
    k = caso.random()
    return "scisto" if k < 0.74 else "pietra_licheni" if k < 0.93 else "arenaria"


def muratura(c, largo, alto, posa, buchi=(), cima=None, scelta=scelta_muro, tinta=None, **come):
    """Una faccia di pietrame. Attorno ai `buchi` (x0, x1, z0, z1) e sotto la `cima(x)` le pietre sono tagliate a misura, non nascoste."""
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    k = dict(pezzo=(0.17, 0.58), corso=(0.09, 0.21), giunta=0.015, sporge=0.022, spesso=0.15, passo=0.17, tondo=0.022, storto=0.016, sporco=0.28)
    pv.muro(a, largo, alto, lambda p: p, **(k | come))
    for p, f, uv, col, liscio in a.parti["pietra"]:
        if np.ptp(p[:, 1]) < 1e-6:
            continue  # il fondo della malta: qui lo rifacciamo coi buchi (`liscio` non basta: da lontano anche i sassi sono casse a spigoli vivi)
        q, buona = p.copy(), True
        for b0, b1, g0, g1 in buchi:
            x0, x1, z0, z1 = q[:, 0].min(), q[:, 0].max(), q[:, 2].min(), q[:, 2].max()
            if x1 <= b0 or x0 >= b1 or z1 <= g0 or z0 >= g1:
                continue
            resta = {"sin": (b0 - x0) / (x1 - x0), "des": (x1 - b1) / (x1 - x0), "giu": (g0 - z0) / (z1 - z0), "su": (z1 - g1) / (z1 - z0)}
            lato = max(resta, key=resta.get)
            r = resta[lato]
            if r < 0.22:
                buona = False
                break
            if lato == "sin":
                q[:, 0] = x0 + (q[:, 0] - x0) * r
            elif lato == "des":
                q[:, 0] = x1 - (x1 - q[:, 0]) * r
            elif lato == "giu":
                q[:, 2] = z0 + (q[:, 2] - z0) * r
            else:
                q[:, 2] = z1 - (z1 - q[:, 2]) * r
        if not buona:
            continue
        if cima is not None:
            z0, z1 = q[:, 2].min(), q[:, 2].max()
            t = np.minimum(cima(q[:, 0]), z1)
            if t.max() - z0 < 0.05:
                continue
            q[:, 2] = z0 + (q[:, 2] - z0) * np.clip((t - z0) / (z1 - z0), 0.02, 1)
        m = scelta(a.caso)
        t = posa(q)
        c.parti[m].append((t, f, uv * pv.LATI["pietra"] / pv.LATI[m], col * (tinta(t) if tinta else 1), liscio))
    xs = np.unique(np.r_[np.linspace(0, largo, max(2, int(largo / 0.25))), [v for b in buchi for v in b[:2] if 0 < v < largo]])
    zs = np.unique(np.r_[0, alto, [v for b in buchi for v in b[2:] if 0 < v < alto]])
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    z = Z.ravel() if cima is None else np.minimum(Z.ravel(), cima(X.ravel()))
    n = len(zs)
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(xs) - 1) for j in range(n - 1)
         if not any(b0 < (xs[i] + xs[i + 1]) / 2 < b1 and g0 < (zs[j] + zs[j + 1]) / 2 < g1 for b0, b1, g0, g1 in buchi)]
    q = np.stack([X.ravel(), np.full(X.size, 0.035), z], 1)
    c.aggiungi("pietra", posa(q), np.array(f), q[np.array(f)][:, :, [0, 2]], np.array([0.13, 0.115, 0.10]), False)


def verso(lato, da, fuori, base):
    """Dalla faccia vista di fronte (x a destra, y dentro il muro) al mondo."""
    return {"sud": lambda p: np.stack([da + p[:, 0], fuori + p[:, 1], base + p[:, 2]], 1),
            "nord": lambda p: np.stack([da - p[:, 0], fuori - p[:, 1], base + p[:, 2]], 1),
            "est": lambda p: np.stack([fuori - p[:, 1], da + p[:, 0], base + p[:, 2]], 1),
            "ovest": lambda p: np.stack([fuori + p[:, 1], da - p[:, 0], base + p[:, 2]], 1)}[lato]


def conci(c, x, y, sx, sy, z0, z1, lungo=0.42, corto=0.23, fuori=0.034, materiale="arenaria", chiara=1.0):
    """Il cantone: pietre squadrate, una lunga di qua e una di la'. (x, y): lo spigolo, sx e sy: da che parte sta il muro."""
    for i, (a, b) in enumerate(zip(*(lambda t: (t[:-1], t[1:]))(pv.corsi(c, z1 - z0, 0.20, 0.33)))):
        l, k = lungo * c.a_caso(0.86, 1.12), corto * c.a_caso(0.92, 1.10)
        dx, dy = (l, k) if i % 2 else (k, l)
        f = fuori * c.a_caso(0.75, 1.1)
        m = materiale if c.caso.random() < 0.90 else "scisto"
        sasso(c, (x + sx * (dx / 2 - f), y + sy * (dy / 2 - f), z0 + a + 0.005), (dx, dy, b - a - 0.011), c.a_caso(-0.012, 0.012), 0, m, chiara * c.a_caso(0.86, 1.08), 0.13,
              0.35 * math.exp(-a / 0.4) * c.a_caso(0, 1))


def stipite(c, spigolo, da, z0, z1, lato, segno):
    """La spalla di un'apertura, passante da fuori a dentro. `segno`: da che parte sta il muro rispetto allo spigolo."""
    for i, (a, b) in enumerate(zip(*(lambda t: (t[:-1], t[1:]))(pv.corsi(c, z1 - z0, 0.22, 0.36)))):
        l = (0.36 if i % 2 else 0.23) * c.a_caso(0.9, 1.08)
        dentro, fuori = SPESSO - 0.004, 0.030 * c.a_caso(0.8, 1.1)
        mezzo, prof = spigolo + segno * l / 2, dentro + fuori
        centro = (dentro - fuori) / 2
        m = (l, prof, b - a - 0.010)
        dove, misure = ((mezzo, da + centro, z0 + a + 0.005), m) if lato == "sud" else ((da + centro, mezzo, z0 + a + 0.005), (prof, l, m[2]))
        sasso(c, dove, misure, 0, 0, "arenaria", c.a_caso(0.90, 1.08), 0.10, 0.25 * math.exp(-a / 0.3) if z0 < Q + 0.1 else 0)


def fumo(p):
    """La parete dentro: nera di fumo sopra il braciere, umida al piede, unta dove ci si appoggia."""
    d = np.hypot(p[:, 0] - BRACIERE[0], p[:, 1] - BRACIERE[1])
    alto = np.clip((p[:, 2] - Q - 0.45) / 2.0, 0, 1)
    nero = np.exp(-((d / (0.42 + 0.95 * alto)) ** 2)) * sfuma(p[:, 2], Q + 0.35, Q + 0.95)
    nero = np.clip(nero * (0.92 + 0.35 * pv.onda(p, 41, 0.6)) + 0.30 * sfuma(p[:, 2], Q + 2.05, Q + 2.5), 0, 0.86)
    piede = np.exp(-np.clip(p[:, 2] - Q, 0, 9) / 0.30) * (0.75 + 0.35 * pv.onda(p, 42, 0.5))
    unto = np.exp(-((p[:, 2] - Q - 0.92) / 0.22) ** 2) * sfuma(-p[:, 0], 30.7, 31.1) * 0.22
    c = 1 - nero[:, None] * (0.80, 0.83, 0.86) - np.clip(piede, 0, 1)[:, None] * (0.40, 0.38, 0.46) - unto[:, None] * (0.7, 0.9, 1.2)
    return np.clip(c, 0.06, 1.1)


def calce(c, lato):
    xa, xb, ya, yb = X0 + SPESSO, X1 - SPESSO, Y0 + SPESSO, Y1 - SPESSO
    buchi, lungo = [], xb - xa
    if lato == "sud":  # vista da dentro, a destra c'e' ponente
        posa, buchi = verso("nord", xb, ya, 0), [(xb - PORTA[1], xb - PORTA[0], Q - 0.1, ALTA)]
    elif lato == "nord":  # al piede, dove l'umido sale, la calce e' caduta e si vedono i sassi
        posa, buchi = verso("sud", xa, yb, 0), [(0.50, 0.72, Q - 0.1, Q + 0.14), (0.62, 1.20, Q - 0.1, Q + 0.27), (0.74, 1.02, Q - 0.1, Q + 0.46)]
        muratura(c, 1.5, 0.95, verso("sud", xa + 0.18, yb + 0.020, Q - 0.05), sporge=0.012, sporco=0.45)
    elif lato == "ovest":
        posa, lungo, buchi = verso("est", ya, xa, 0), yb - ya, [(FINESTRA[0] - ya, FINESTRA[1] - ya, DAVANZALE - 0.05, ARCHITRAVE)]
    else:
        posa, lungo = verso("ovest", yb, xb, 0), yb - ya
    parete_calce(c, 0, lungo, Q - 0.02, SOFFITTO, posa, buchi, passo=0.24 if orti.LONTANO else 0.07, tono=lambda p: fumo(posa(p)))


def muro_sud(c):
    muratura(c, X1 - X0, SOFFITTO - Q + SOTTO, verso("sud", X0, Y0, Q - SOTTO), [(PORTA[0] - X0, PORTA[1] - X0, -1, ALTA - Q + SOTTO + 0.20)], muschio=lambda z: 0.15 * math.exp(-z / 0.3))
    conci(c, X0, Y0, 1, 1, Q - SOTTO, SOFFITTO)
    stipite(c, PORTA[0], Y0, Q - 0.06, ALTA, "sud", -1)
    stipite(c, PORTA[1], Y0, Q - 0.06, ALTA, "sud", 1)
    # l'architrave e' il pezzo di una chiglia: si vedono ancora i fori dei perni
    trave(c, (PORTA[0] - 0.28, Y0 + 0.185, ALTA + 0.10), (PORTA[1] + 0.27, Y0 + 0.185, ALTA + 0.10), 0.42, 0.195, PECE * 1.7, materiale="legno", spacchi=3)
    for x in (-29.95, -29.40, -28.92):
        spina(c, (x, Y0 - 0.026, ALTA + 0.10), (0, -1, 0), 0.016)
    soglia = pv.tinta_pietra(c, 0.95)
    pv.blocco(c, "arenaria", (PORTA[1] - PORTA[0] + 0.10, 0.56, 0.14), lambda p: np.stack([PORTA[0] - 0.05 + p[:, 0], Y0 - 0.14 + p[:, 1],
              Q - 0.115 + p[:, 2] - 0.016 * np.exp(-((p[:, 0] - 0.70) / 0.30) ** 2) * (p[:, 2] > 0.1)], 1), 0.018, 0.08, 0.002, 0.006, soglia, dentro=0.2)
    calce(c, "sud")
    porta(c)


def porta(c):
    """Una porta sola, sempre aperta: assi di barca ancora dipinte, girata contro il muro."""
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    larga = PORTA[1] - PORTA[0] - 0.03
    if orti.LONTANO:
        pv.blocco(a, "vernice", (larga, 0.035, 2.10), (PORTA[1] + 0.02, Y0 - 0.075, Q + 0.025), 0.006, 0.4, 0.001, 0.002, (0.95, 0.97, 1.0), fibra=2)
    else:
        anta_a_doghe(a, larga, 2.10, lambda p: np.stack([PORTA[1] + 0.02 + p[:, 0], Y0 - 0.075 + p[:, 1], Q + 0.025 + p[:, 2]], 1), (0.98, 1.0, 1.0), traverse=(0.12, 0.47, 0.84), cinghie=True, anello_a=(larga - 0.12, 1.0))
    for m, v in a.parti.items():
        c.parti["legno_barca" if m == "vernice" else m] += [(p, f, uv * pv.LATI.get("vernice", 1.0) / pv.LATI["legno_barca"], np.asarray(col) * tono_asse(p), l) if m == "vernice" else (p, f, uv, col, l) for p, f, uv, col, l in v]


def tono_asse(p):
    """Il piede della porta marcisce: la' la vernice e' gia' andata."""
    return 1 - 0.42 * np.exp(-np.clip(p[:, 2] - Q, 0, 9) / 0.16)[:, None]


def muro_nord(c):
    muratura(c, X1 - X0, SOFFITTO - Q + SOTTO, verso("nord", X1, Y1, Q - SOTTO), muschio=lambda z: 0.15 + 0.55 * math.exp(-z / 0.8), sporco=0.35)
    conci(c, X0, Y1, 1, -1, Q - SOTTO, SOFFITTO, chiara=0.94)
    conci(c, X1, Y1, -1, -1, Q - SOTTO, SOFFITTO, chiara=0.94)
    calce(c, "nord")


def muro_ovest(c):
    g = (Y1 - FINESTRA[1], Y1 - FINESTRA[0], DAVANZALE - Q + SOTTO - 0.09, ARCHITRAVE - Q + SOTTO + 0.21)
    muratura(c, Y1 - Y0, SOFFITTO - Q + SOTTO, verso("ovest", Y1, X0, Q - SOTTO), [g], muschio=lambda z: 0.20 * math.exp(-z / 0.4))
    stipite(c, FINESTRA[0], X0, DAVANZALE - 0.01, ARCHITRAVE, "ovest", -1)
    stipite(c, FINESTRA[1], X0, DAVANZALE - 0.01, ARCHITRAVE, "ovest", 1)
    trave(c, (X0 + 0.185, FINESTRA[0] - 0.27, ARCHITRAVE + 0.10), (X0 + 0.185, FINESTRA[1] + 0.27, ARCHITRAVE + 0.10), 0.42, 0.20, PECE * 1.6, materiale="legno", spacchi=3)
    # il davanzale: due lastre, in pendenza verso fuori, lisciate dai gomiti
    for a, b in ((FINESTRA[0] - 0.09, 52.86), (52.87, FINESTRA[1] + 0.09)):
        def lastra(p, a=a):
            y = a + p[:, 1]
            liscio = 0.010 * np.exp(-((y - 52.45) / 0.30) ** 2) + 0.008 * np.exp(-((y - 53.25) / 0.22) ** 2)
            return np.stack([X0 - 0.085 + p[:, 0], y, DAVANZALE - 0.095 + p[:, 2] - (0.030 * (1 - p[:, 0] / 0.5) + liscio) * (p[:, 2] > 0.05)], 1)
        pv.blocco(c, "arenaria", (0.50, b - a, 0.095), lastra, 0.016, 0.08, 0.002, 0.005, pv.tinta_pietra(c, 1.0), dentro=0.2)
    calce(c, "ovest")
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    for y, specchio in ((FINESTRA[0] - 0.02, False), (FINESTRA[1] + 0.02, True)):  # gli scuri per il mare grosso
        posa = lambda p, y=y: np.stack([X0 - 0.070 + p[:, 1], y - p[:, 0], DAVANZALE + 0.01 + p[:, 2]], 1)
        if orti.LONTANO:
            pv.blocco(a, "vernice", (0.88, 0.035, 0.84), (lambda p, posa=posa, s=specchio: posa((p - (0.88, 0, 0)) if s else p)), 0.006, 0.4, 0.001, 0.002, (0.9, 0.95, 1.0), fibra=2)
        else:
            anta_a_doghe(a, 0.88, 0.84, posa, (0.92, 0.97, 1.0), traverse=(0.14, 0.78), cinghie=True, specchio=specchio)
    for m, v in a.parti.items():
        c.parti["legno_barca" if m == "vernice" else m] += [(p, f, uv * pv.LATI.get("vernice", 1.0) / pv.LATI["legno_barca"] if m == "vernice" else uv, col, l) for p, f, uv, col, l in v]


def muro_est(c):
    """Il lato della scala: si vede solo sopra i gradini."""
    muratura(c, Y1 - Y0, SOFFITTO - Q + SOTTO, verso("est", Y0, X1, Q - SOTTO), muschio=lambda z: 0.2)
    calce(c, "est")


# ---------------------------------------------------------------- tetto

def tetto(c):
    """Travi, tavole, lastroni di scisto in pendenza verso il beccuccio; una cornice sporge e porta il parapetto."""
    for x in (-30.85, -29.92, -28.98, -28.02):
        trave(c, (x, Y0 + 0.30, SOFFITTO - 0.115), (x + c.a_caso(-0.02, 0.02), Y1 - 0.30, SOFFITTO - 0.115), 0.150, 0.165, PECE * c.a_caso(1.35, 1.65), materiale="legno", spacchi=2)
    y = Y0 + SPESSO - 0.04
    while y < Y1 - SPESSO + 0.03:  # l'assito sotto le lastre
        w = c.a_caso(0.15, 0.25)
        pv.blocco(c, "legno", (X1 - X0 - 0.7, w - 0.007, 0.030), (X0 + 0.35, y, SOFFITTO - 0.032), 0.004, 0.4, 0.001, 0.003, PECE * c.a_caso(1.1, 1.6), fibra=0)
        y += w
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    umido = lambda x, y: 0.10 + 0.75 * math.exp(-(((x + 31.3) / 1.0) ** 2 + ((y - 54.7) / 0.9) ** 2)) + 0.25 * math.exp(-min(y - 51.0, 54.8 - y) / 0.2)
    pv.lastricato(a, -31.55, -27.0, 50.95, 54.85, TETTO, (0.48, 0.85), (0.55, 1.35), 0.09, 0.92, muschio=umido)
    pv.lastricato(a, -27.0, SX1 + 0.03, 50.66, 52.22, TETTO, (0.45, 0.80), (0.5, 0.9), 0.09, 0.95, muschio=lambda x, y: 0.2)
    for m, v in a.parti.items():  # i lastroni piu' grandi vengono dalla rupe: scisto, e qualcuno di arenaria cambiato dopo
        for p, f, uv, col, l in v:
            n = m if m != "lastra" else "scisto" if a.caso.random() < 0.8 else "arenaria"
            c.parti[n].append((p, f, uv * pv.LATI[m] / pv.LATI[n], col, l))
    cornice = [("x", -31.8, -27.2, 50.70, 1), ("x", -31.8, -27.2, 55.10, -1), ("y", 50.7, 55.1, -31.80, 1), ("y", 52.25, 55.1, -27.0, -1), ("x", -27.32, -25.55, 50.45, 1), ("y", 50.45, 52.2, -25.55, -1)]
    for asse, da, a_, filo, dentro in cornice:
        t = da
        while t < a_ - 0.01:
            w = c.a_caso(0.38, 0.86)
            w = a_ - t if a_ - t - w < 0.25 else w
            prof = 0.46 if filo != -27.0 else 0.26
            mezzo, k = t + w / 2, filo + dentro * prof / 2
            esce = c.a_caso(-0.012, 0.014)
            k -= dentro * esce
            m = "arenaria" if c.caso.random() < 0.62 else "scisto"
            sasso(c, (mezzo, k, SOFFITTO + 0.004) if asse == "x" else (k, mezzo, SOFFITTO + 0.004), (w - 0.010, prof, 0.155) if asse == "x" else (prof, w - 0.010, 0.155), 0, 0, m, c.a_caso(0.88, 1.06), 0.14, 0.2 if filo == 55.1 else 0.05)
            t += w
        if filo == -27.0:
            continue
        n = max(2, round((a_ - da - 0.5) / 0.78))
        for t in np.linspace(da + 0.32, a_ - 0.22, n):  # le mensole
            if filo == 50.70 and PORTA[0] - 0.3 < t < PORTA[1] + 0.3:
                continue  # sopra la porta c'e' gia' l'architrave
            w = c.a_caso(0.13, 0.17)

            def mensola(p, t=t, w=w):
                v = p[:, 1] / 0.40  # 0 fuori, 1 dentro
                z = SOFFITTO - 0.165 + p[:, 2] + 0.085 * np.clip(1 - v / 0.45, 0, 1) ** 2 * (1 - p[:, 2] / 0.165)
                k = filo + dentro * (0.02 + p[:, 1])
                return np.stack([t - w / 2 + p[:, 0], k, z], 1) if asse == "x" and dentro > 0 else np.stack([t + w / 2 - p[:, 0], k, z], 1) if asse == "x" else np.stack([k, t + w / 2 - p[:, 0], z], 1) if dentro > 0 else np.stack([k, t - w / 2 + p[:, 0], z], 1)

            pv.blocco(c, "arenaria", (w, 0.40, 0.165), mensola, 0.014, 0.08, 0.002, 0.006, pv.tinta_pietra(c, 0.95), dentro=0.2)
    # il beccuccio, verso il vuoto: una pietra scavata a canale
    for m, d in (((0.26, 0.62, 0.07), (-31.23, 54.95, TETTO - 0.11)), ((0.075, 0.60, 0.09), (-31.23, 54.95, TETTO - 0.045)), ((0.075, 0.60, 0.09), (-31.045, 54.95, TETTO - 0.045))):
        pv.blocco(c, "arenaria", m, d, 0.018, 0.08, 0.003, 0.008, np.array([0.72, 0.72, 0.62]) * c.a_caso(0.9, 1.05), dentro=0.2, muschio=0.45)
    pv.blocco(c, "legno", (0.11, 0.004, 0.09), (-31.155, 54.795, TETTO - 0.005), 0.001, 0.1, 0, 0, (0.03, 0.03, 0.03))


PARAPETTI = [(-31.8, -27.0, 54.8, 55.1), (-31.8, -31.5, 50.7, 54.8), (-31.5, -27.0, 50.7, 51.0), (-27.3, -27.0, 52.2, 54.8), (-27.32, -25.55, 50.45, 50.7), (-25.8, -25.55, 50.7, 52.2)]


def parapetti(c):
    """Gli stessi sassi dei muri, piu' piccoli; sopra, lastre che buttano l'acqua. Una copertina manca e l'hanno sostituita con un pezzo chiaro."""
    come = dict(pezzo=(0.20, 0.56), corso=(0.13, 0.24), passo=0.30, spesso=0.13, sporge=0.014, sporco=0.15, muschio=lambda z: 0.22 * math.exp(-z / 0.25))
    alto = CIMA - TETTO - 0.085
    for i, (x0, x1, y0, y1) in enumerate(PARAPETTI):
        lungo_x = x1 - x0 > y1 - y0
        if lungo_x:
            muratura(c, x1 - x0, alto + 0.09, verso("sud", x0, y0, TETTO - 0.09), **come)
            muratura(c, x1 - x0, alto + 0.09, verso("nord", x1, y1, TETTO - 0.09), **come)
        else:
            muratura(c, y1 - y0, alto + 0.09, verso("est", y0, x1, TETTO - 0.09), **come)
            muratura(c, y1 - y0, alto + 0.09, verso("ovest", y1, x0, TETTO - 0.09), **come)
        a, b = (x0, x1) if lungo_x else (y0, y1)
        largo, mezzo = (y1 - y0, (y0 + y1) / 2) if lungo_x else (x1 - x0, (x0 + x1) / 2)
        t = a
        while t < b - 0.01:
            w = c.a_caso(0.36, 0.82)
            w = b - t if b - t - w < 0.24 else w
            nuova = i == 2 and t < -28.6 < t + w
            m = (w - 0.012, largo + c.a_caso(0.035, 0.075), 0.082)
            sasso(c, (t + w / 2, mezzo, CIMA - 0.086) if lungo_x else (mezzo, t + w / 2, CIMA - 0.086), m if lungo_x else (m[1], m[0], m[2]), c.a_caso(-0.012, 0.012), c.a_caso(-0.012, 0.012),
                  "arenaria" if nuova or c.caso.random() < 0.15 else "scisto", 1.12 if nuova else c.a_caso(0.90, 1.05), 0.26, 0.25)
            t += w
    for x, y, sx, sy, q in ((-31.8, 50.7, 1, 1, 0), (-31.8, 55.1, 1, -1, 0), (-27.0, 55.1, -1, -1, 0), (-25.55, 50.45, -1, 1, 0)):
        conci(c, x, y, sx, sy, TETTO - 0.09, CIMA - 0.088, 0.36, 0.22, 0.022)
    for x0, x1 in ((-27.3, -27.0), (-25.8, -25.55)):  # le teste, dove si passa
        for a, b in zip(*(lambda t: (t[:-1], t[1:]))(pv.corsi(c, alto + 0.08, 0.17, 0.28))):
            l = c.a_caso(0.20, 0.34)
            sasso(c, ((x0 + x1) / 2, 52.2 + (l / 2 - 0.012) * (1 if x0 < -27 else -1), TETTO - 0.08 + a), (x1 - x0 + 0.035, l, b - a - 0.008), 0, 0, "arenaria", c.a_caso(0.9, 1.05), 0.13)


# ---------------------------------------------------------------- scala

def scala(c):
    """Sedici gradini d'un pezzo solo, consumati nel mezzo, contro il fianco della capanna."""
    def cima(px):
        y = Y0 - 0.2 + px
        return np.where(y < 52.2, SOFFITTO - Q + SOTTO, np.minimum((PIEDE - y) / PEDATA * SALITA - 0.17, SOFFITTO - Q) + SOTTO)

    muratura(c, PIEDE - (Y0 - 0.2), SOFFITTO - Q + SOTTO, verso("est", Y0 - 0.2, SX1, Q - SOTTO), cima=cima, muschio=lambda z: 0.10 + 0.5 * math.exp(-z / 0.35))
    muratura(c, SX1 - X1, SOFFITTO - Q + SOTTO, verso("sud", X1, Y0 - 0.2, Q - SOTTO), muschio=lambda z: 0.3 * math.exp(-z / 0.35))
    conci(c, SX1, Y0 - 0.2, -1, 1, Q - SOTTO, SOFFITTO)
    conci(c, X1, Y0 - 0.2, 1, 1, Q - SOTTO, SOFFITTO)
    for k in range(1, GRADINI + 1):
        y1 = PIEDE - (k - 1) * PEDATA
        larga, fonda, spessa = SX1 - X1 + 0.035, PEDATA + 0.05, 0.36
        rotto = k == 6  # l'angolo saltato di un gradino

        def gradino(p, k=k, y1=y1):
            x, y, z = X1 + 0.004 + p[:, 0], y1 + 0.012 - fonda + p[:, 1], Q + k * SALITA - spessa + p[:, 2]
            sopra = np.clip((p[:, 2] - spessa + 0.10) / 0.10, 0, 1)
            orlo = np.clip(1 - (fonda - p[:, 1]) / 0.20, 0, 1)
            z = z - sopra * np.exp(-((p[:, 0] - 0.80) / 0.30) ** 2) * (0.007 + 0.020 * orlo)
            if rotto:
                d = np.hypot(np.hypot(p[:, 0] - larga, p[:, 1] - fonda), p[:, 2] - spessa)
                x, z = x - 0.10 * np.exp(-(d / 0.09) ** 2), z - 0.08 * np.exp(-(d / 0.09) ** 2)
            return np.stack([x, y, z], 1)

        verde = 0.42 * math.exp(-k / 3.5) + 0.10
        pv.blocco(c, "arenaria" if k not in (4, 11) else "scisto", (larga, fonda, spessa), gradino, 0.016, 0.075, 0.002, 0.006, pv.tinta_pietra(c, c.a_caso(0.90, 1.05)), dentro=0.2, muschio=verde * c.a_caso(0, 1))
        if not orti.LONTANO and c.caso.random() < 0.7:  # il muschio nell'angolo contro il muro
            pv.cuscino(c, (X1 + 0.06, y1 - PEDATA + 0.05, Q + k * SALITA - 0.012), c.a_caso(0.04, 0.085), lungo_y=c.a_caso(1.0, 2.2))


# ---------------------------------------------------------------- arredo

def arredo(c):
    """La panca sotto la finestra, il braciere nell'angolo piu' lontano dalla porta, il pavimento. Sotto la panca la cesta del carbone."""
    pv.lastricato(c, X0 + SPESSO - 0.03, X1 - SPESSO + 0.03, Y0 + SPESSO - 0.03, Y1 - SPESSO + 0.03, Q + 0.012, (0.40, 0.70), (0.45, 1.05), 0.08, 0.86,
                  sporco=lambda x, y: 1 - 0.35 * math.exp(-((x - BRACIERE[0]) ** 2 + (y - BRACIERE[1]) ** 2) / 0.35))
    for y in (51.86, 53.74):
        sasso(c, (-30.99, y, Q), (0.36, 0.24, 0.395), 0, 0, "scisto", 0.95, 0.10)
    trave(c, (-30.99, 51.70, Q + 0.422), (-30.99, 53.90, Q + 0.422), 0.40, 0.055, BRUNO * 1.15, materiale="legno", spacchi=2)
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    brocca(a, (-31.04, 53.66, Q + 0.45), 0.21, 0.075, 0.040, (0.62, 0.40, 0.28))
    for m, v in a.parti.items():
        c.parti["calce" if m == "coccio" else m] += v
    pv.cesta(c, lambda p: p + (-30.99, 52.55, Q + 0.014), 0.165, 0.27, 9, (0.60, 0.50, 0.36), False)
    for _ in range(4 if orti.LONTANO else 16):
        a, r, s = c.a_caso(0, 6.28), c.a_caso(0, 0.10), c.a_caso(0.05, 0.085)
        carbone(c, (-30.99 + math.cos(a) * r, 52.55 + math.sin(a) * r, Q + 0.22 + c.a_caso(0, 0.03)), s)
    x, y = BRACIERE
    sasso(c, (x, y, Q), (0.49, 0.48, 0.25), 0.03, 0, "scisto", 0.80, 0.09)
    sasso(c, (x + 0.01, y, Q + 0.245), (0.40, 0.42, 0.17), -0.06, 0, "arenaria", 0.62, 0.10)
    spicchi = 16 if orti.LONTANO else 40
    pv.tornito(c, [(0.0, 0.0), (0.13, 0.004), (0.205, 0.05), (0.232, 0.115), (0.248, 0.150), (0.250, 0.156), (0.240, 0.156), (0.222, 0.118), (0.19, 0.075), (0.0, 0.06)], lambda p: p + (x, y, Q + 0.41), "ferro", FERRO * 0.9, spicchi)
    for v in (-1, 1):  # le due maniglie, per portarlo fuori a svuotarlo
        a = np.linspace(-0.9, 0.9, 9)
        pv.filo(c, np.stack([x + v * (0.225 + 0.040 * np.cos(a * 1.6)), y + np.sin(a) * 0.09, np.full(9, Q + 0.545)], 1), 0.008, "ferro", FERRO, 6)
    for i in range(8 if orti.LONTANO else 34):
        a, r = i * 2.4, 0.034 * math.sqrt(i)
        carbone(c, (x + math.cos(a) * r, y + math.sin(a) * r, Q + 0.482 + 0.030 * (1 - r / 0.2)), c.a_caso(0.040, 0.075), i % 4 == 0)


def carbone(c, dove, s, cenere=False):
    sasso(c, dove, (s * 1.35, s, s * 0.8), c.a_caso(0, 6.28), c.a_caso(-0.4, 0.4), "pietra", 1.0, 0.25)
    m = "pietra"
    p, f, uv, col, l = c.parti[m][-1]
    c.parti[m][-1] = (p, f, uv, np.zeros_like(p) + ((0.62, 0.60, 0.58) if cenere else (0.075, 0.064, 0.058)), l)


# ---------------------------------------------------------------- il corno

def corno(c):
    """Un corno di bue lungo un braccio, legato a due cinghie: la bocca larga guarda il porto, il bocchino e' ad altezza di labbra."""
    x, y = -29.70, 51.15
    trave(c, (x, y, TETTO + 0.0), (x, y, 27.20), 0.105, 0.105, ARGENTO * 0.92, (0, 1, 0), spacchi=2)
    trave(c, (-30.17, y, 27.15), (-29.23, y, 27.15), 0.090, 0.095, ARGENTO * 0.86, spacchi=2)
    for v in (-1, 1):  # i puntoni, e due staffe che lo tengono al parapetto
        trave(c, (x + v * 0.33, y, 27.11), (x + v * 0.045, y, 26.80), 0.050, 0.050, ARGENTO * 0.78, (0, 1, 0), spacchi=1)
        spina(c, (x + v * 0.31, y - 0.045, 27.15), (0, -1, 0))
    for z in (26.0, 26.52):
        pv.blocco(c, "ferro", (0.150, 0.007, 0.045), (x - 0.075, y + 0.053, z), 0.002, 0.05, 0.0005, 0.001, FERRO)
        for v in (-1, 1):
            pv.blocco(c, "ferro", (0.007, 0.215, 0.045), (x + v * 0.072 - 0.0035, y - 0.158, z), 0.002, 0.05, 0.0005, 0.001, FERRO)
        if not orti.LONTANO:
            borchia(c, (x, y + 0.061, z + 0.022), (0, 1, 0), 0.011)
    n, m = (12, 12) if orti.LONTANO else (56, 90)
    t = np.linspace(0, 1, m)
    # dal bocchino (levante) alla bocca: sta dalla parte di chi suona e si incurva in su
    asse = np.stack([-29.27 - 0.86 * t + 0.05 * t ** 3, y + 0.128 - 0.045 * t ** 2.6, 26.915 + 0.060 * np.sin(t * math.pi * 0.9) * -1 + 0.15 * t ** 3], 1)
    tang = np.gradient(asse, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    lato = np.cross(tang, (0, 0, 1.0))
    lato /= np.linalg.norm(lato, axis=1, keepdims=True)
    su = np.cross(lato, tang)
    r = 0.0125 + 0.052 * t ** 1.25 + 0.006 * np.exp(-((1 - t) / 0.03) ** 2)
    a = np.linspace(0, 2 * math.pi, n + 1)
    giro = np.stack([np.cos(a), np.sin(a)], 1)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(asse, axis=0), axis=1))]
    creste = 1 + (0.022 * np.sin(lungo * 210 + 2 * np.sin(lungo * 19)) * sfuma(t, 0.42, 0.80))[None, :, None]  # gli anelli della crescita, verso la base
    p = asse[None] + (giro[:, None, :1] * lato[None] + giro[:, None, 1:] * su[None] * 0.90) * r[None, :, None] * creste
    uv = np.stack(np.broadcast_arrays(a[:, None] * 0.05, lungo[None]), -1)
    scuro = sfuma(0.42 - t, -0.12, 0.30)
    tinta = np.stack([1.0 - 0.72 * scuro, 0.97 - 0.74 * scuro, 0.90 - 0.72 * scuro], -1)[None] * (1 + 0.10 * np.sin(a * 3 + 1))[:, None, None]
    griglia(c, "corno_bue", p[:-1], uv, tinta[:-1], True)
    k = max(3, m // 3)  # l'interno della bocca, scuro in fondo
    dentro = asse[None, -k:] + (giro[:, None, :1] * lato[None, -k:] + giro[:, None, 1:] * su[None, -k:] * 0.90) * (r[-k:] - 0.0045)[None, :, None]
    ombra = np.linspace(0.05, 0.62, k)[None, :, None] * np.ones((n + 1, 1, 3))
    griglia(c, "corno_bue", dentro[:-1, ::-1], uv[:, -k:][:, ::-1], ombra[:-1, ::-1], True)
    griglia(c, "corno_bue", np.stack([p[:-1, -1], dentro[:-1, -1]], 1), uv[:, :2], np.full((n, 2, 3), 0.8), True)

    def cerchio(s, grosso, colore, materiale="ferro", fuori=0.002):
        i = int(s * (m - 1))
        q = asse[i] + (giro[:, :1] * lato[i] + giro[:, 1:] * su[i] * 0.90) * (r[i] * 1.02 + fuori)
        pv.filo(c, q, grosso, materiale, colore, 5)

    for s in (0.955, 0.975):  # cerchiato di ottone, perche' non si apra
        cerchio(s, 0.0042, np.array([0.80, 0.58, 0.26]))
    cerchio(0.045, 0.0040, np.array([0.80, 0.58, 0.26]))
    for s in (0.24, 0.72):  # le cinghie di cuoio attorno alla traversa
        i = int(s * (m - 1))
        h, base = 27.205 - asse[i, 2] + r[i], asse[i, 2] - r[i] * 0.92 - 0.004
        g = np.linspace(0, 2 * math.pi, 14 if orti.LONTANO else 40)
        larga = np.interp((1 - np.cos(g)) / 2, [0, 0.45, 1], [r[i] + 0.004, max(r[i], 0.040) * 0.9, 0.052])
        for w in (-0.008, 0.0, 0.008):
            pv.filo(c, np.stack([np.full(len(g), asse[i, 0] + w), y + (asse[i, 1] - y) * (1 + np.cos(g)) / 2 + np.sin(g) * larga, base + h * (1 - np.cos(g)) / 2], 1), 0.0052, "legno", np.array([0.40, 0.25, 0.16]), 4)
    giri(c, (x, y, 26.70), (0, 0, 1), 0.070, 0.006, 3, CENERE)  # la cordicella che lo ferma col vento
    i = int(0.60 * (m - 1))
    corda(c, [(x + 0.02, y + 0.075, 26.70), (x - 0.05, y + 0.10, 26.67), (x - 0.14, y + 0.12, 26.72), (asse[i, 0], asse[i, 1], asse[i, 2] - r[i])], 0.005, CENERE)


# ---------------------------------------------------------------- lo sperone

def sperone():
    """La roccia che porta il ciglio: stessi strati della rupe, nello stesso posto del mondo, da vicino e da lontano."""
    bm = bmesh.new()
    for x0, x1, y0, y1, z0, z1 in ((-33.02, -27.5, 50.2, 57.17, 18.0, 23.0), (-33.9, -28.0, 50.4, 57.5, 13.6, 19.2), (-34.9, -28.5, 50.6, 58.0, 12.4, 16.2), (-33.9, -29.0, 51.2, 57.4, 9.0, 13.0), (-32.9, -29.5, 52.0, 56.6, 5.5, 9.5)):
        cengia.cubo(bm, x0, x1, y0, y1, z0, z1)
    me = cengia.pelle(bm, 0.12)
    st.togli(me, lambda q: q[:, 0] > -28.2)
    p, n = st.leggi(me)
    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    lato = sfuma(1 - np.abs(n[:, 1]), 0.35, 0.8)
    piatta = n * (1, 0, 1)
    piatta /= np.maximum(np.linalg.norm(piatta, axis=1), 0.2)[:, None]
    giu = sfuma(22.95 - p[:, 1], 0, 1.3)  # sotto il parapetto resta al filo, in basso si spezza
    spinta = np.clip(0.6 * fuori + 0.5 * forma, -0.06 - 0.6 * giu, 0.16 + 0.75 * giu)
    q = p + piatta * (spinta * lato)[:, None]
    sotto = n[:, 1] < -0.5
    q[:, 1] += np.where(sotto, 0.35 * rumore(p, 0.5, 23) + 0.15 * rumore(p, 1.7, 24), 0)
    piano = sfuma(n[:, 1], 0.4, 0.8)
    ciglio = np.minimum.reduce([p[:, 0] + 33.0, 57.15 + p[:, 2]])  # sotto il parapetto la roccia arriva al filo, dietro lascia posto alla terra
    q[:, 1] -= piano * np.where(p[:, 1] > 22.5, 0.09 * sfuma(ciglio, 0.05, 0.4), 0)
    gobbe = 0.55 * rumore(p, 0.45, 5) + 0.28 * rumore(p, 1.3, 6) + 0.10 * rumore(p, 3.1, 7)
    q[:, 1] += piano * np.where(p[:, 1] < 22.5, gobbe - 0.45 * sfuma(-31.8 - p[:, 0], 0, 2.5), 0)  # i ripiani: rotti, e in discesa verso il mare
    me.vertices.foreach_set("co", cengia.blender(q).ravel())
    for prefisso, quanti in (("", 46000), ("Lontano_", 5200)):
        m = st.riduci(me, quanti)
        p, n = st.leggi(m)
        cengia.colora(m, p, cengia.crepe(p, n))
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
        m.set_sharp_from_angle(angle=math.radians(38))
        if not m.uv_layers:
            m.uv_layers.new(name="UVMap")
        m.materials.clear()
        m.materials.append(bpy.data.materials.get("rupe") or bpy.data.materials.new("rupe"))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(prefisso + "Sperone", m))


# ---------------------------------------------------------------- terreno

VIE = [((-23.4, 48.9), (-26.5, 49.1), (-29.4, 49.5), (-36.2, 48.6)), ((-29.45, 49.6), (-29.45, 51.0)), ((-24.7, 49.0), (-24.6, 55.8), (-26.3, 57.3)), ((-26.4, 57.4), (-26.4, 56.6)), ((-31.0, 49.8), (-32.1, 50.8), (-32.15, 55.6))]
CASA = [(X0, X1, Y0, Y1), (X1, SX1, Y0 - 0.2, PIEDE)]


def battuta(p):
    via = np.minimum.reduce([da_linea(p, v) for v in VIE]) - np.where(p[:, 0] < -31.3, 0.42, 0.62)
    return via + 0.42 * frattale(p, 0.6, 273, 4)


def lastre(c):
    """Davanti alla porta il fango d'inverno arrivava alla caviglia: ci hanno affondato qualche lastra."""
    for x, y, a, b, g in ((-29.42, 50.36, 1.02, 0.60, 0.04), (-30.35, 50.28, 0.70, 0.62, -0.10), (-28.62, 50.22, 0.62, 0.70, 0.12), (-29.75, 49.66, 0.84, 0.62, 0.18), (-28.88, 49.52, 0.74, 0.58, -0.15), (-30.62, 49.58, 0.62, 0.55, 0.3), (-26.42, 57.02, 1.05, 0.55, 0.03)):
        sasso(c, (x, y, Q - 0.075), (a, b, 0.105), g, 0, "scisto" if c.caso.random() < 0.7 else "arenaria", c.a_caso(0.85, 1.0), 0.20, 0.12)


def terreno():
    bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments/narrows_riva/riva_porto.glb"))
    bpy.context.view_layer.update()
    vecchio = bpy.data.objects["prato_promontorio"]
    riga = lambda *tappe: np.unique(np.concatenate([np.linspace(a, b, max(2, int(round((b - a) / s)) + 1)) for a, b, s in tappe]).round(4))
    righe = [riga((-36.0, -33.0, 0.15), (-33.0, -24.0, 0.13), (-24.0, -11.5, 0.24)), riga((44.7, 47.5, 0.2), (47.5, 50.6, 0.12), (50.6, 56.9, 0.13), (56.9, 62.4, 0.2))]

    def dentro(p):
        x, y = p[:, 0], p[:, 1]
        e, aperto = 1e-3, 0.6 * sfuma(-x, 28.4, 29.3)
        ciglio = np.where((x >= -33 - e) & (y >= 47.5 - e) & (y <= 56.9 + e), np.minimum.reduce([x + 33.6, -23.6 - x, y - 47.5 + aperto, 57.5 - y]), -9.0)
        testa = np.where((x <= -28) & (y >= 47.5 - e) & (y <= 50.6 + e), np.minimum.reduce([x + 36.6, y - 46.9, 51.2 - y]), -9.0)
        piede = np.where(x >= -27.2, np.minimum.reduce([x + 27.8, -23.6 - x, 58.6 - y, y - 47.5]), -9.0)
        return np.maximum.reduce([ciglio, testa, piede])

    def quota(p):
        m = battuta(p)
        nudo = 1 - sfuma(m, -0.2, 0.7)
        orlo = np.minimum.reduce([p[:, 0] + 36, np.where(p[:, 0] < -33, 50.6 - p[:, 1], 9), np.where(p[:, 0] < -29.3, p[:, 1] - 47.5, 9)])
        z = 0.012 + 0.010 * frattale(p, 0.9, 277, 3) * nudo + np.clip(0.5 + 0.8 * frattale(p, 0.17, 275, 3), 0, 1.3) * 0.032 * (1 - nudo)
        muri = lontano_da(p, CASA)
        z += 0.045 * np.exp(-((muri / 0.20) ** 2)) * (1 - np.exp(-((p[:, 0] + 29.45) / 0.9) ** 4 * (p[:, 1] < 51.5)) * 0)
        z = np.where((p[:, 1] < 51.2) & (np.abs(p[:, 0] + 29.45) < 0.95), 0.008, z)
        z = 0.004 + (z - 0.004) * sfuma(orlo, 0.0, 0.35)
        interno = np.minimum.reduce([p[:, 0] - X0, SX1 - p[:, 0], p[:, 1] - Y0 + 0.1, np.where(p[:, 0] > X1, PIEDE, Y1) - p[:, 1]])
        z = np.where(interno > 0.13, -0.10, z)
        verde = np.clip(0.40 + 0.5 * frattale(p, 0.23, 279, 3) + 0.35 * np.exp(-muri / 0.5), 0, 1)
        return Q + z, nudo, verde

    suolo = rifai(vecchio, "prato_vedetta", righe, dentro, quota)
    for o in list(bpy.data.objects):
        if o.name != "prato_vedetta":
            bpy.data.objects.remove(o)
    return suolo


def semina(suolo, cartella):
    """Festuca ai piedi dei muri e del parapetto, erica dove non si passa mai."""
    caso, erba = np.random.default_rng(277), orti.Posa()
    p = np.c_[caso.uniform(-32.6, -23.8, 5200), caso.uniform(47.6, 58.4, 5200)]
    casa = lontano_da(p, CASA)
    bordo = np.minimum.reduce([casa, p[:, 0] + 32.7, np.where(p[:, 0] < -27, 56.9 - p[:, 1], 9), np.where(p[:, 0] < -29.5, p[:, 1] - 47.5, 9)])
    libero, chiazza = battuta(p), frattale(p, 0.5, 295, 3)
    for (x, y), v, m, q, g in zip(p, bordo, libero, chiazza, casa):
        if v < 0.07 or m < 0.12 or g < 0.09 or (y > 56.7 and x < -27.0) or (y < 51 and -30.9 < x < -27.4):
            continue
        if caso.random() < 0.34 * math.exp(-v / 0.25) + 0.12 * (m > 0.4) * (q > -0.1):
            quota = suolo.ray_cast(Vector((x, y, 40)), Vector((0, 0, -1)))[0]
            if quota is not None:
                erba.metti("festuca_" + "abc"[int(caso.integers(3))], x, y, quota.z - 0.02, caso.uniform(0, 6.28), caso.uniform(0.45, 0.9))
    for che, x, y, k in (("erica_a", -29.3, 56.2, 0.8), ("erica_b", -30.4, 56.45, 0.7), ("erica_c", -28.0, 56.4, 0.75), ("erica_a", -27.0, 50.1, 0.6)):
        quota = suolo.ray_cast(Vector((x, y, 40)), Vector((0, 0, -1)))[0] or Vector((x, y, Q))
        erba.metti(che, x, y, quota.z - 0.02, caso.uniform(0, 6.28), k)
    erba.salva(cartella / "vedetta_erba.tres")


if __name__ == "__main__":
    modelli, pose = Path(sys.argv[1]), Path(sys.argv[2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"MuroSud": muro_sud, "MuroNord": muro_nord, "MuroOvest": muro_ovest, "MuroEst": muro_est, "Tetto": tetto, "Parapetti": parapetti, "Scala": scala, "Arredo": arredo, "Corno": corno, "Lastre": lastre}
    costruisci(lavori, 2300)
    sperone()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "vedetta.glb"), **orti.FILE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    suolo = terreno()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "vedetta_terra.glb"), **orti.FILE)
    semina(suolo, pose)
