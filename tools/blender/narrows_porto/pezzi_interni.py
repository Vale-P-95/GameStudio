"""Pezzi veri per le stanze del porto: travi lavorate ad ascia, calce stesa a mano, corde ritorte, stoffe cadute davvero.

Completa `pezzi_veri.py` (stesse regole: metri veri, colore nei vertici) con quello che dentro casa si guarda da vicino.
Il rilievo che cambia il profilo è modellato: sfaccettature dell'ascia, spacchi del legno, onde della spatola, gradini
consumati, pieghe. La grana fine resta ai materiali.
"""

import math

import bpy
import numpy as np
from scipy.spatial import cKDTree

import pezzi_veri as V
from pezzi_veri import BRUNO, anello, blocco, filo, onda, tornito

V.LATI.update({"vernice": 0.7, "panno": 0.5, "coccio": 1.0, "vimini": 0.12, "tavole": 0.7, "calce": 2.0, "corteccia": 0.32, "assi": 2.0, "testa": 1.0, "acqua": 1.0, "sale": 1.0})
V.CURVA.update({"vernice": 1.6, "panno": 2.2, "coccio": 2.2, "vimini": 1.45, "tavole": 1.6, "corteccia": 1.8, "assi": 1.6, "testa": 1.6})

MIELE = np.array([1.10, 0.88, 0.66])
CASTAGNO = np.array([0.90, 0.67, 0.47])
BLU = np.array([0.50, 0.73, 0.95])
CORDA = np.array([0.74, 0.60, 0.42])
OCRA = np.array([0.66, 0.55, 0.30])
LINO = np.array([0.93, 0.87, 0.77])
CALCE = np.array([1.0, 0.94, 0.84])


def liscia(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def assi_di(da, a, su=(0, 0, 1)):
    """Base ortonormale con la x da `da` verso `a` e la z più vicina possibile a `su`."""
    x = np.asarray(a, float) - np.asarray(da, float)
    lungo = np.linalg.norm(x)
    x /= lungo
    y = np.cross(su, x)
    if np.linalg.norm(y) < 1e-3:
        y = np.cross((1, 0, 0), x)
    y /= np.linalg.norm(y)
    return np.stack([x, y, np.cross(x, y)]), lungo


# ---------------------------------------------------------------- legno

def trave_vera(can, da, a, largo, alto, colore=CASTAGNO, su=(0, 0, 1), spacchi=2, ascia=0.004, tondo=0.012, passo=0.06,
               materiale="legno", storta=0.006, teste=True):
    """Trave squadrata ad ascia: ogni colpo è una faccetta, il legno asciugando si è spaccato lungo la vena."""
    da = np.asarray(da, float)
    base, lungo = assi_di(da, a, su)
    nu = max(3, int(lungo / passo) + 1)
    u = np.linspace(0, lungo, nu)
    r = min(tondo, largo * 0.25, alto * 0.25)
    dove = set(can.caso.choice(4, size=min(spacchi, 4), replace=False).tolist()) if spacchi else set()
    righe, giro = [], 0.0
    for lato, (n, t, H, W) in enumerate((((1, 0), (0, 1), alto / 2, largo / 2), ((0, 1), (-1, 0), largo / 2, alto / 2),
                                         ((-1, 0), (0, -1), alto / 2, largo / 2), ((0, -1), (1, 0), largo / 2, alto / 2))):
        n, t, m = np.array(n, float), np.array(t, float), H - r
        s = [(q, 0) for q in np.linspace(-m, m, max(2, int(2 * m / 0.07) + 1))]
        if lato in dove:
            c0 = can.a_caso(-0.45, 0.45) * m
            s = sorted([q for q in s if abs(q[0] - c0) > 0.012 or abs(q[0]) > m - 1e-6] + [(c0 - 0.0035, 1), (c0, 2), (c0 + 0.0035, 1)])
            i0, i1 = sorted(can.caso.uniform(0, lungo, 2))
            if i1 - i0 < lungo * 0.35:
                i0, i1 = max(0, i0 - lungo * 0.2), min(lungo, i1 + lungo * 0.25)
            aperto = liscia(i0, i0 + 0.25, u) * (1 - liscia(i1 - 0.25, i1, u)) * (0.7 + 0.3 * onda(np.c_[u, u * 0, u * 0], 5, 0.4))
            scarto = onda(np.c_[u, u * 0 + lato, u * 0], int(can.caso.integers(1 << 30)), 1.3) * min(0.012, m * 0.2)
        colpi = np.cumsum(np.r_[0, can.caso.uniform(0.09, 0.26, int(lungo / 0.09) + 2)])
        k = np.clip(np.searchsorted(colpi, u, side="right") - 1, 0, len(colpi) - 2)
        f = (u - colpi[k]) / (colpi[k + 1] - colpi[k])
        fondo = can.caso.uniform(0.3, 1.0, len(colpi))[k] * ascia
        pende = can.caso.uniform(-1, 1, len(colpi))[k] * ascia
        for q, tipo in s:
            conca = -fondo * (1 - (2 * f - 1) ** 2) + pende * q / m
            qq, tinta = np.full(nu, q), np.ones(nu)
            if tipo:
                qq = np.clip(q + scarto, -m, m)
                if tipo == 2:
                    conca = conca - np.clip(aperto, 0, 1) * min(0.028, W * 0.35)
                    tinta = 1 - 0.75 * np.clip(aperto, 0, 1)
            yz = n[None] * (W + conca)[:, None] + t[None] * qq[:, None]
            righe.append((yz, giro + H + q, tinta))
        giro += 2 * H
    R = len(righe)
    yz = np.stack([q[0] for q in righe], 1)
    storte = np.stack([onda(np.c_[u, u * 0 + i, u * 0], int(can.caso.integers(1 << 30)), 2.6) * storta for i in (0, 7)], -1)
    yz = yz + storte[:, None]
    p = np.concatenate([np.repeat(u[:, None], R, 1)[..., None], yz], -1).reshape(-1, 3)
    I, J = np.meshgrid(np.arange(nu - 1), np.arange(R), indexing="ij")
    I, J = I.ravel(), J.ravel()
    K = (J + 1) % R
    f = np.stack([I * R + J, I * R + K, (I + 1) * R + K, (I + 1) * R + J], 1)
    g = np.array([q[1] for q in righe] + [giro])
    J1 = J + 1
    uv = np.stack([np.stack([g[J], u[I]], -1), np.stack([np.where(J1 == R, giro, g[np.minimum(J1, R - 1)]), u[I]], -1),
                   np.stack([np.where(J1 == R, giro, g[np.minimum(J1, R - 1)]), u[I + 1]], -1), np.stack([g[J], u[I + 1]], -1)], 1)
    c = np.asarray(colore) * can.a_caso(0.86, 1.12) * np.stack([q[2] for q in righe], 1).reshape(-1, 1)
    c = c * (1 + 0.10 * onda(p * (0.6, 4, 4), int(can.caso.integers(1 << 30)), 0.7))[:, None]
    mondo = p @ base + da
    can.aggiungi(materiale, mondo, f, uv + can.caso.random(2), c)
    if teste:
        for i, verso in ((0, 1), (nu - 1, -1)):
            q = np.concatenate([p[i * R:(i + 1) * R], p[i * R:(i + 1) * R].mean(0)[None]])
            t = np.array([[j, R, (j + 1) % R] for j in range(R)])
            t = t if verso > 0 else t[:, ::-1]
            can.aggiungi(materiale, q @ base + da, t, q[t][:, :, 1:] * 0.6, np.asarray(colore) * 0.72, False)


def cavicchio(can, dove, verso, raggio=0.011, sporge=0.008, colore=BRUNO * 0.8, materiale="legno"):
    """Il piolo che chiude un incastro, tagliato appena fuori filo."""
    base, _ = assi_di((0, 0, 0), verso)
    gira = base[[1, 2, 0]]
    tornito(can, [(raggio * 1.05, -0.01), (raggio, sporge * 0.8), (raggio * 0.7, sporge), (0, sporge * 1.05)], lambda p: p @ gira + np.asarray(dove, float),
            materiale, np.asarray(colore) * can.a_caso(0.8, 1.15), 8)


def chiodo(can, dove, verso=(0, 0, 1), raggio=0.007):
    cavicchio(can, dove, verso, raggio, 0.0025, (0.20, 0.18, 0.165), "ferro")


def tavola(can, misure, posa, colore=MIELE, materiale="tavole", tondo=0.006, passo=0.22, fibra=0, conca=0.0, consumo=None, senza=()):
    """Tavola segata: imbarcata appena, spigoli mangiati. `consumo(mondo)`: quanto è scesa per i passi, in metri."""
    m = np.asarray(misure, float)
    largo = [i for i in range(3) if i != fibra and m[i] == max(m[j] for j in range(3) if j != fibra)][0]
    alto = 3 - fibra - largo

    def porta(p):
        t = 2 * p[:, largo] / m[largo] - 1
        q = p.copy()
        q[:, alto] += conca * t * t - conca * 0.6
        w = posa(q) if callable(posa) else q + np.asarray(posa, float)
        if consumo is not None:
            w[:, 2] -= consumo(w)
        return w

    blocco(can, materiale, m, porta, tondo, passo, 0.0008, 0.002, np.asarray(colore) * can.a_caso(0.82, 1.12) * (1, can.a_caso(0.97, 1.02), can.a_caso(0.93, 1.03)),
           fibra=fibra, dentro=0.25, senza=senza)
    if materiale == "assi":  # questa trama ha la vena lungo u
        p, f, u, c, l = can.parti["assi"][-1]
        can.parti["assi"][-1] = (p, f, u[..., ::-1], c, l)


def anta_a_doghe(can, larga, alta, posa, colore=BLU, spesso=0.032, traverse=(0.13, 0.86), cinghie=False, anello_a=None, specchio=False):
    """Porta o scuro di assi con le traverse inchiodate. Locale: x dal cardine, y spessore (0 = dentro, verso chi guarda da -y), z."""
    giro = (lambda p: posa(p * (-1, 1, 1))) if specchio else posa
    prima = {k: len(v) for k, v in can.parti.items()}
    n = max(2, round(larga / 0.135))
    w = can.caso.uniform(0.85, 1.15, n)
    tacche = np.r_[0, np.cumsum(w / w.sum())] * larga
    for a, b in zip(tacche[:-1], tacche[1:]):
        fuori, basso = can.a_caso(-0.0025, 0.0025), can.a_caso(0, 0.008)
        blocco(can, "vernice", (b - a - 0.004, spesso, alta - basso), lambda p, a=a, f=fuori, g=basso: giro(p + (a, f, g)), 0.006, 0.2, 0.0008, 0.002,
               np.asarray(colore) * can.a_caso(0.86, 1.10) * (can.a_caso(0.95, 1.06), 1, can.a_caso(0.96, 1.04)), fibra=2, dentro=0.35)
    for h in traverse:
        z = alta * h
        blocco(can, "vernice", (larga - 0.04, 0.03, 0.105 if alta > 1.8 else 0.075), lambda p, z=z: giro(p + (0.02, -0.03, z)), 0.008, 0.2, 0.0008, 0.002,
               np.asarray(colore) * can.a_caso(0.84, 0.98), fibra=0)
        for x in np.linspace(0.07, larga - 0.07, max(2, round(larga / 0.16))):
            base = giro(np.array([(x, -0.03, z + 0.05 if alta > 1.8 else z + 0.037), (x, -0.04, z + 0.05 if alta > 1.8 else z + 0.037)], float))
            cavicchio(can, base[0], base[1] - base[0], 0.011, 0.006, (0.17, 0.16, 0.15), "ferro")
        if cinghie:
            blocco(can, "ferro", (larga * 0.72, 0.006, 0.042), lambda p, z=z: giro(p + (-0.01, -0.036, z + 0.03)), 0.002, 0.2, 0.0006, 0.001, (0.17, 0.16, 0.15))
            q = giro(np.array([(-0.012, -0.03, z - 0.02), (-0.012, -0.03, z + 0.13)], float))
            filo(can, q, 0.014, "ferro", (0.18, 0.17, 0.16), 8)
    if anello_a:
        x, z = anello_a
        blocco(can, "ferro", (0.09, 0.006, 0.12), lambda p: giro(p + (x - 0.045, -0.005, z - 0.02)), 0.002, 0.05, 0.0006, 0.001, (0.18, 0.17, 0.16))
        filo(can, giro(np.array([(x + 0.03 * math.cos(t), -0.02 - 0.012 * math.sin(t), z + 0.05 + 0.012 * math.sin(t)) for t in np.linspace(0, math.pi, 5)])), 0.007, "ferro", (0.17, 0.16, 0.15), 6)
        filo(can, giro(np.array([(x + 0.062 * math.sin(t), -0.028 - 0.006 * math.cos(t), z - 0.012 + 0.062 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 21)])), 0.0085, "ferro", (0.16, 0.15, 0.145), 7)
    if specchio:
        rigira(can, prima)


def raddrizza(can):
    """Un pezzo chiuso con le facce verso l'interno nel gioco è nero: si vede il suo rovescio e la luce calcolata sta dentro al legno.

    È chiuso se le sue facce guardano da tutte le parti in egual misura: contare gli spigoli liberi non basta, perché una
    parete fitta ne ha meno del 2% e veniva girata verso il muro."""
    for parti in can.parti.values():
        for k, (p, f, u, col, l) in enumerate(parti):
            if len(f) < 6:
                continue
            t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
            soli, dove = np.unique(np.round(p, 5), axis=0, return_inverse=True)
            t = dove.ravel()[t]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            _, volte = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0, return_counts=True)
            q = soli - soli.mean(0)
            if not len(t):
                continue
            area = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])
            chiuso = (volte == 1).mean() < 0.02 and np.linalg.norm(area.sum(0)) < 0.02 * np.linalg.norm(area, axis=1).sum()
            if chiuso and (np.cross(q[t[:, 0]], q[t[:, 1]]) * q[t[:, 2]]).sum() < -1e-8:
                parti[k] = (p, f[:, ::-1], u[:, ::-1], col, l)


def pesa_normali(o):
    """Normali pesate sull'area: le facce larghe restano piane e solo lo spigolo prende la luce in curva."""
    m = o.modifiers.new("piane", "WEIGHTED_NORMAL")
    m.keep_sharp, m.weight, m.mode = True, 80, "FACE_AREA"
    maglia = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = maglia


def rigira(can, prima):
    """Rimette dritte le facce aggiunte dopo `prima` da una posa specchiata."""
    for k, parti in can.parti.items():
        for i in range(prima[k], len(parti)):
            p, f, u, c, l = parti[i]
            parti[i] = (p, f[:, ::-1], u[:, ::-1], c, l)


def sgabello(can, dove, alto=0.42, raggio=0.17, gambe=4, gira=0.0, colore=MIELE):
    """Sgabello da pescatore: seduta tonda scavata, gambe storte passanti con il cuneo, traversini."""
    d = np.asarray(dove, float)
    co, se = math.cos(gira), math.sin(gira)
    M = np.array([[co, se, 0], [-se, co, 0], [0, 0, 1]])
    P = lambda p: np.asarray(p, float) @ M + d
    seme = int(can.caso.integers(1 << 30))
    c = np.asarray(colore) * can.a_caso(0.85, 1.05)
    t = raggio

    def seduta(p):
        q = p.copy()
        a = np.arctan2(p[:, 1], p[:, 0])
        q[:, :2] *= (1 + 0.03 * np.sin(a * 2 + seme) + 0.012 * np.sin(a * 5))[:, None]
        q[:, 2] += onda(p, seme, 0.25) * 0.002
        return P(q)

    tornito(can, [(0, alto - 0.045), (t * 0.90, alto - 0.045), (t * 0.99, alto - 0.032), (t, alto - 0.014), (t * 0.95, alto - 0.002), (t * 0.6, alto - 0.007), (t * 0.3, alto - 0.010), (0, alto - 0.011)],
            seduta, "tavole", c, 28)
    piedi = []
    for i in range(gambe):
        a = 2 * math.pi * (i + 0.5) / gambe
        su, giu = np.array([math.cos(a) * t * 0.55, math.sin(a) * t * 0.55, alto - 0.03]), np.array([math.cos(a) * t * 1.05, math.sin(a) * t * 1.05, 0.0])
        piedi.append((su, giu))
        s = np.linspace(0, 1, 7)[:, None]
        asta = su + (giu - su) * s
        asta[1:-1, :2] += can.caso.normal(0, 0.002, (5, 2))
        filo_grosso(can, P(asta), np.interp(s[:, 0], [0, 0.4, 1], [0.017, 0.021, 0.016]), "tavole", c * can.a_caso(0.78, 0.95), 9)
        cavicchio(can, P(np.array([su + (0, 0, 0.018)]))[0], (0, 0, 1), 0.017, 0.004, c * 0.7, "tavole")
    for i, h in zip(range(gambe), (0.62, 0.70, 0.62, 0.70)):
        q = [piedi[j % gambe][0] + (piedi[j % gambe][1] - piedi[j % gambe][0]) * h for j in (i, i + 1)]
        filo_grosso(can, P(np.linspace(*q, 4)), np.full(4, 0.010), "tavole", c * 0.8, 7)


def filo_grosso(can, punti, raggi, materiale="corda", colore=CORDA, k=8, storto=0.0, tappi=True):
    """Come `filo`, ma con un raggio per punto e le teste chiuse: gambe, rami, ceppi, sacchi legati."""
    p, r = np.asarray(punti, float), np.asarray(raggi, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    rif = np.where(np.abs(t[:, 2:3]) > 0.9, (1.0, 0, 0), (0, 0, 1.0))
    u = np.cross(t, rif)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(t, u)
    b = np.linspace(0, 2 * math.pi, k, endpoint=False)
    giro = np.cos(b)[None, :, None] * u[:, None] + np.sin(b)[None, :, None] * v[:, None]
    q = (p[:, None] + r[:, None, None] * giro).reshape(-1, 3)
    if storto:
        q = q + giro.reshape(-1, 3) * (onda(q, int(can.caso.integers(1 << 30)), 0.09) * storto)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f, uv = [], []
    g = 2 * math.pi * r.max()
    for i in range(len(p) - 1):
        for j in range(k):
            f.append([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j])
            uv.append([(j / k * g, s[i]), ((j + 1) / k * g, s[i]), ((j + 1) / k * g, s[i + 1]), (j / k * g, s[i + 1])])
    can.aggiungi(materiale, q, f, np.array(uv) + can.caso.random(2), colore)
    if tappi:
        for i, verso in ((0, 1), (len(p) - 1, -1)):
            a = np.concatenate([q[i * k:(i + 1) * k], q[i * k:(i + 1) * k].mean(0)[None] - verso * t[i] * r[i] * 0.08])
            e = np.array([[j, (j + 1) % k, k] for j in range(k)])[:, ::-verso]
            piatto = np.stack([np.r_[np.cos(b), 0], np.r_[np.sin(b), 0]], 1) * r[i]
            can.aggiungi(materiale, a, e, piatto[e], np.asarray(colore) * np.r_[np.full(k, 0.85), 1.1][:, None] if np.ndim(colore) == 1 else (0.6, 0.5, 0.4), False)


def ceppo(can, da, a, raggio, colore=(0.50, 0.42, 0.35), taglio=(0.86, 0.68, 0.48), spaccato=False, fitto=1, arso=False):
    """Ceppo da ardere. La corteccia è a placche vere, più lunghe che larghe, alte qualche millimetro sui solchi;
    le teste segate hanno le crepe del legno che si asciuga; `spaccato`: aperto dal cuneo, con le fibre a schegge."""
    da, a = np.asarray(da, float), np.asarray(a, float)
    base, lungo = assi_di(da, a)
    giro = 2 * math.pi * raggio
    k, m = max(20, int(giro / 0.0072 * fitto)), max(6, int(lungo / 0.011 * fitto))
    b, s = np.linspace(0, 2 * math.pi, k, endpoint=False), np.linspace(0, lungo, m)
    S, B = np.meshgrid(s, b, indexing="ij")
    f0, seme = can.a_caso(0, 6), int(can.caso.integers(1 << 30))
    # placche: celle allungate lungo il ceppo, dal bordo della cella nasce il solco
    largo, alta = 0.025, 0.070
    quante = max(8, int(giro * lungo / (largo * alta)))
    semi = np.c_[can.caso.uniform(0, lungo, quante) / alta, can.caso.uniform(0, giro, quante) / largo]
    semi = np.concatenate([semi + (0, d * giro / largo) for d in (-1, 0, 1)])
    storto = np.stack([S.ravel(), np.cos(B).ravel() * raggio, np.sin(B).ravel() * raggio], 1)
    dove = np.c_[S.ravel() / alta, (B.ravel() * raggio + 0.006 * onda(storto, seme, 0.05)) / largo]
    vicine, quale = cKDTree(semi).query(dove, 2)
    placca = liscia(0.03, 0.26, vicine[:, 1] - vicine[:, 0]).reshape(m, k)
    scaglia = np.sin(quale[:, 0] % quante * 12.9898).reshape(m, k)  # ogni placca sta più o meno alta
    r = raggio * (1 + 0.06 * np.sin(B * 2 + f0) + 0.03 * np.sin(B * 3 - f0)) * (1 + 0.03 * np.sin(S * 14 + f0))
    fondo = min(0.0055, raggio * 0.11)
    fine = onda(storto * (0.5, 1, 1), seme + 1, 0.012).reshape(m, k)
    r = r + fondo * (placca * (0.85 + 0.35 * scaglia) - 0.75) + 0.0007 * fine * placca
    if spaccato or arso:
        r = np.where((S < 0.012) | (S > lungo - 0.012), r - fondo * 0.4, r)
    y, z = np.cos(B) * r, np.sin(B) * r
    piatto = np.zeros((m, k), bool)
    if spaccato:
        quota = raggio * (0.12 + 0.05 * np.sin(S * 11 + f0)) + 0.0022 * onda(np.c_[S.ravel() * 0.12, y.ravel(), S.ravel() * 0], seme + 2, 0.010).reshape(m, k)
        piatto = z > quota
        z = np.minimum(z, quota)
    p = np.stack([S, y, z], -1).reshape(-1, 3)
    f = np.array([[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(m - 1) for j in range(k)])
    tondo = max(1, round(giro / 0.32)) * 0.32  # un numero intero di ripetizioni: niente giunta
    uv = np.array([[(j / k * tondo, s[i]), ((j + 1) / k * tondo, s[i]), ((j + 1) / k * tondo, s[i + 1]), (j / k * tondo, s[i + 1])] for i in range(m - 1) for j in range(k)])
    alto = placca.reshape(-1, 1)
    c = np.asarray(colore, float) * (1 + 0.12 * scaglia.reshape(-1, 1) + 0.10 * fine.reshape(-1, 1)) * can.a_caso(0.85, 1.12)
    c = c * alto + np.asarray(colore, float) * (0.42, 0.31, 0.23) * (1 - alto)  # nel solco è bruna e in ombra
    gira = lambda q: q @ base + da
    aperte = piatto.ravel()[f].all(1)
    sposta = can.caso.random(2)
    can.aggiungi("corteccia", gira(p), f[~aperte], uv[~aperte] + sposta, c)
    if aperte.any():
        fibra = 1 + 0.16 * onda(np.c_[p[:, 0] * 0.1, p[:, 1], p[:, 0] * 0], seme + 3, 0.012)[:, None]
        can.aggiungi("tavole", gira(p), f[aperte], np.stack([p[f[aperte]][:, :, 1], p[f[aperte]][:, :, 0]], -1) + sposta, np.asarray(taglio) * fibra * can.a_caso(0.85, 1.05))
    crepe = [(can.a_caso(0, 2 * math.pi), can.a_caso(0.45, 1.0)) for _ in range(5)]
    for i, verso in ((0, 1), (m - 1, -1)):  # testa segata: cuscino leggero e crepe a raggi che si chiudono verso il cuore
        bordo = p[i * k:(i + 1) * k]
        mezzo = bordo.mean(0)
        quote = (1.0, 0.955, 0.80, 0.62, 0.42, 0.22)
        giri, tinte = [], []
        for t in quote:
            q = mezzo + (bordo - mezzo) * t
            spacco = sum(np.where(np.abs((b - g + math.pi) % (2 * math.pi) - math.pi) < math.pi / k * 1.05, np.clip((t - 1 + l) * 3, 0, 1), 0) for g, l in crepe).clip(0, 1) * (t < 0.99)
            q[:, 0] += verso * (0.0045 * spacco - 0.0015 * (t < 0.99))
            giri.append(q)
            tinte.append((0.42 if t == 1.0 else 1.0) * (1 - 0.80 * spacco))
        q = np.concatenate([*giri, mezzo[None]])
        tinte = np.r_[np.concatenate(tinte), 0.9][:, None] * np.asarray(taglio) * can.a_caso(0.85, 1.08)
        n = len(quote)
        g = np.array([[h * k + j, (h + 1) * k + j, (h + 1) * k + (j + 1) % k, h * k + (j + 1) % k] for h in range(n - 1) for j in range(k)])
        e = np.array([[(n - 1) * k + j, n * k, (n - 1) * k + (j + 1) % k] for j in range(k)])
        disco = 0.5 + 0.47 * q[:, 1:] / np.abs(bordo[:, 1:]).max()  # la tavola degli anelli è un disco solo
        for h in (g, e):
            h = h if verso > 0 else h[:, ::-1]
            can.aggiungi("testa", gira(q), h, disco[h], tinte, False)


# ---------------------------------------------------------------- calce

def parete_calce(can, x0, x1, z0, z1, posa, buchi=(), angoli=(True, True), passo=0.07, tono=None, onde=0.011, materiale="calce", scopre=0.075):
    """Calce stesa a mano. Locale: x lungo il muro, y dentro il muro, z. Le onde larghe della spatola sono vere.

    Attorno ai `buchi` lo strato si assottiglia e scende sotto le pietre della spalla: il bordo rotto nasce
    dall'incontro fra le due superfici, non da un disegno. Negli angoli le pareti si raccordano in curva.
    """
    def tacche(a, b, rotti):
        t = sorted({a, b, *[e for r in rotti for e in (r - 0.16, r, r + 0.16) if a < e < b]})
        pezzi = []
        for p, q in zip(t, t[1:]):
            fitto = passo * 0.45 if any(abs((p + q) / 2 - r) < 0.17 for r in rotti) else passo
            pezzi.append(np.linspace(p, q, max(1, int(math.ceil((q - p) / fitto))), endpoint=False))
        return np.concatenate(pezzi + [[b]])

    extra = [x0 + 0.02, x0 + 0.045, x1 - 0.02, x1 - 0.045]
    xs = np.unique(np.r_[tacche(x0, x1, [v for b in buchi for v in b[:2]]), extra])
    zs = tacche(z0, z1, [v for b in buchi for v in b[2:]])
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    p = np.stack([X, np.zeros_like(X), Z], -1).reshape(-1, 3)
    s = int(can.caso.integers(1 << 30))
    q = p + (x0 * 3.1, 0, 0)
    y = onda(q, s, 1.5) * onde + onda(q * (1, 1, 1.6), s + 1, 0.42) * onde * 0.32 + onda(q * (0.7, 1, 1.4), s + 2, 0.17) * onde * 0.10
    for si, bordo, verso in ((angoli[0], x0, 1), (angoli[1], x1, -1)):
        if si:
            e = np.clip((p[:, 0] - bordo) * verso, 0, 0.07)
            y -= 0.07 - np.sqrt(np.maximum(0.07 ** 2 - (0.07 - e) ** 2, 0))
    rotto = onda(q, s + 3, 0.30) * 0.6 + onda(q, s + 4, 0.09) * 0.4
    for a, b, g, h in buchi:
        dx, dz = np.maximum(np.maximum(a - p[:, 0], p[:, 0] - b), 0), np.maximum(np.maximum(g - p[:, 2], p[:, 2] - h), 0)
        e = np.hypot(dx, dz)
        y = y + 0.034 * (1 - liscia(0.0, 0.07, e - np.clip(rotto + 0.35, 0, 2) * scopre)) * (e < 0.3)
    p[:, 1] = y
    n = len(zs)
    f = np.array([[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(len(xs) - 1) for j in range(n - 1)
                  if not any(a < (xs[i] + xs[i + 1]) / 2 < b and g < (zs[j] + zs[j + 1]) / 2 < h for a, b, g, h in buchi)])
    mondo = posa(p)
    c = CALCE * (1 + 0.05 * onda(q, s + 5, 0.9) + 0.03 * onda(q, s + 6, 0.25))[:, None]
    if tono:
        c = c * tono(p)
    # l'altezza è quella vera: nei timpani `posa` schiaccia la parete sotto la falda e la calce verrebbe stirata
    can.aggiungi(materiale, mondo, f, np.stack([p[:, 0], mondo[:, 2]], 1)[f] + can.caso.random(2) * 4, c)


def spalla(can, posa, alta, fondo=0.46, sporge=0.0, lato=1, chiara=1.12):
    """Pietre d'angolo di un'apertura, una lunga e una corta. Locale: x = 0 il filo del vano, il muro sta verso `lato`; y dentro il muro."""
    for i, (a, b) in enumerate(zip(*(lambda t: (t[:-1], t[1:]))(V.corsi(can, alta, 0.17, 0.27)))):
        w = can.a_caso(0.30, 0.38) if i % 2 else can.a_caso(0.17, 0.23)
        fuori = can.a_caso(-0.002, 0.005) + sporge
        blocco(can, "pietra", (w, fondo, b - a - 0.008), lambda p, a=a, w=w, f=fuori: posa(p * (1, 1, 1) + ((-0.006 if lato > 0 else -w + 0.006), 0.006 - f, a + 0.004)),
               0.022, 0.09, 0.0035, 0.006, V.tinta_pietra(can, chiara), dentro=0.25)


# ---------------------------------------------------------------- corda

def ritorta(can, punti, raggio=0.012, colore=CORDA, passo=None, trefoli=3, k=5):
    """Corda di tre trefoli avvolti davvero."""
    p = np.asarray(punti, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    giro = raggio * 7.0
    n = max(4, int(s[-1] / (passo or giro / 7)) + 1)
    t = np.linspace(0, s[-1], n)
    q = np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)
    d = np.gradient(q, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    u = np.cross(d, (0.31, 0.93, 0.17))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(d, u)
    for i in range(trefoli):
        a = 2 * math.pi * (t / giro + i / trefoli)
        filo(can, q + raggio * 0.50 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v), raggio * 0.56, "corda", np.asarray(colore) * can.a_caso(0.86, 1.08), k)


def nodo(can, centro, asse, raggio=0.024, corda=0.011, giri=3, colore=CORDA):
    """Giri di corda stretti attorno a un'asta o a un'altra corda."""
    base, _ = assi_di((0, 0, 0), asse)
    a = np.linspace(0, 2 * math.pi * giri, 14 * giri)
    h = (a / a[-1] - 0.5) * giri * corda * 1.9
    ritorta(can, np.stack([h, np.cos(a) * raggio, np.sin(a) * raggio], 1) @ base + np.asarray(centro, float), corda, colore)


def rete_appesa(can, stende, larga, alta, maglia=0.055, filato=0.0028, colore=CORDA * 0.95):
    """Rete a rombi. `stende(u, v)` porta u (0..1 lungo il palo) e v (0..1 verso il basso) nel mondo."""
    nu, nv = int(larga * 1.25 / maglia), int(alta / maglia)
    for verso in (1, -1):
        for i in range(-nv, nu + nv + 1):
            v = np.linspace(0, 1, nv + 1)
            u = (i + verso * v * nv) / nu
            si = (u >= -1e-6) & (u <= 1 + 1e-6)
            if si.sum() > 1:
                filo(can, stende(u[si], v[si]), filato, colore=np.asarray(colore) * can.a_caso(0.78, 1.1), k=3)
    I, J = np.meshgrid(np.arange(nu + 1), np.arange(nv + 1))
    q = stende(I.ravel() / nu, J.ravel() / nv)
    sf = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float) * filato * 1.9
    tri = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
    p = (q[:, None] + sf[None]).reshape(-1, 3)
    f = (tri[None] + np.arange(len(q))[:, None, None] * 6).reshape(-1, 3)
    can.aggiungi("corda", p, f, p[f][:, :, :2], np.asarray(colore) * 0.85)


# ---------------------------------------------------------------- terracotta

def brocca(can, dove, alta=0.24, pancia=0.085, collo=0.045, colore=(0.74, 0.42, 0.27), manici=1, gira=0.0, spicchi=28, smalto=None):
    """Vaso tornito a mano: righe del tornio, bocca con il labbro, manico attaccato con il pollice. `smalto`: colore della parte bassa o alta."""
    d = np.asarray(dove, float)
    seme = can.a_caso(0, 6)
    h = np.array([0, 0.0, 0.05, 0.16, 0.30, 0.45, 0.58, 0.70, 0.80, 0.88, 0.96, 1.0, 1.0, 0.95, 0.86, 0.80])
    r = np.array([0, 0.58, 0.66, 0.84, 0.97, 1.0, 0.95, 0.80, 0.62, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]) * pancia
    r[9:] = np.array([1.0, 1.10, 1.28, 1.10, 0.92, 0.86, 0.3]) * collo
    H = np.interp(np.linspace(0, 8, 23), np.arange(9), h[:9])
    R = np.interp(np.linspace(0, 8, 23), np.arange(9), r[:9]) * (1 + 0.006 * np.sin(np.arange(23) * 2.4 + seme))
    H = H ** (1 + 0.22 * math.sin(seme * 5))  # chi ha la pancia alta e chi bassa: nessun vaso è uguale all'altro
    pr = np.stack([np.r_[R, r[9:]], np.r_[H, h[9:]] * alta], 1)
    co, se = math.cos(gira), math.sin(gira)

    def posa(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        q = p * np.stack([1 + 0.012 * np.sin(2 * a + seme)] * 2 + [np.ones(len(p))], 1)
        return np.stack([q[:, 0] * co - q[:, 1] * se, q[:, 0] * se + q[:, 1] * co, q[:, 2]], 1) + d

    c = np.asarray(colore) * can.a_caso(0.85, 1.1)
    tinte = np.repeat(c[None], len(pr), 0) * (1 + 0.05 * np.sin(np.arange(len(pr)) * 1.7 + seme))[:, None]
    if smalto is not None:
        tinte = tinte + (np.asarray(smalto) - tinte) * (1 - liscia(alta * 0.10, alta * 0.46, pr[:, 1:]))
    tinte[-2:] *= 0.4
    tornito(can, pr, posa, "coccio", c, spicchi, tinte)
    for m in range(manici):
        s = 1 if m == 0 else -1
        t = np.linspace(0, 1, 9)
        x = np.interp(t, [0, 0.25, 0.6, 1], [collo * 1.05, pancia * 1.12, pancia * 1.25, pancia * 0.97])
        z = np.interp(t, [0, 0.25, 0.6, 1], [0.90, 0.92, 0.76, 0.56]) * alta
        filo_grosso(can, posa(np.stack([x * s, np.zeros(9), z], 1)), np.interp(t, [0, 0.5, 1], [0.011, 0.008, 0.012]) * alta / 0.24, "coccio", c * 0.95, 7)


def secchio(can, dove, raggio=0.15, alto=0.27):
    """Secchio a doghe con due cerchi e il manico di corda."""
    d = np.asarray(dove, float)
    n = 13
    r = lambda z: raggio * (0.84 + 0.16 * z / alto)
    for i in range(n):
        a0 = 2 * math.pi * i / n
        su = 0.05 if i in (0, n // 2) else 0.0

        def porta(p, a0=a0):
            q = r(p[:, 2]) - 0.018 + p[:, 1]
            a = a0 - p[:, 0] / raggio
            return np.stack([np.cos(a) * q, np.sin(a) * q, p[:, 2]], 1) + d

        blocco(can, "tavole", (2 * math.pi / n * raggio - 0.002, 0.018, alto + su), porta, 0.004, 0.07, 0.0006, 0.001, CASTAGNO * can.a_caso(0.95, 1.25), fibra=2)
    for z in (0.05, 0.20):
        tornito(can, [(r(z) + 0.0005, z - 0.013), (r(z) + 0.004, z - 0.012), (r(z + 0.02) + 0.004, z + 0.012), (r(z + 0.02) + 0.0005, z + 0.013)], lambda p: p + d, "ferro", (0.22, 0.20, 0.18), 26)
    tornito(can, [(0, 0.03), (r(0.03) - 0.016, 0.03)], lambda p: p + d, "tavole", CASTAGNO * 0.6, 20)
    t = np.linspace(0, math.pi, 17)
    ritorta(can, np.stack([np.cos(t) * raggio * 0.98, 0.05 * np.sin(t), alto + 0.02 + 0.16 * np.sin(t)], 1) + d, 0.009)


# ---------------------------------------------------------------- stoffa

def scatola_urto(x0, x1, y0, y1, z0, z1):
    p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return p, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def cade(punti, facce, fermi=(), urti=(), fotogrammi=90, peso=0.35, rigida=0.6, attrito=12.0, se_stessa=True, molle=8, stringe=0.0):
    """Lascia cadere una stoffa con la simulazione di Blender e restituisce dove si ferma. `urti`: maglie (punti, facce)."""
    s = bpy.context.scene
    s.frame_set(1)
    m = bpy.data.meshes.new("stoffa")
    m.from_pydata(np.asarray(punti).tolist(), [], [list(f) for f in facce])
    o = bpy.data.objects.new("stoffa", m)
    s.collection.objects.link(o)
    aiuti = [o]
    if len(fermi):
        g = o.vertex_groups.new(name="fermi")
        g.add([int(i) for i in fermi], 1.0, "REPLACE")
    c = o.modifiers.new("stoffa", "CLOTH")
    e = c.settings
    e.quality, e.mass, e.air_damping = molle, peso, 2.0
    e.tension_stiffness = e.compression_stiffness = 18
    e.shear_stiffness, e.bending_stiffness = 6, rigida
    e.shrink_min = stringe
    if len(fermi):
        e.vertex_group_mass = "fermi"
    k = c.collision_settings
    k.distance_min, k.use_self_collision, k.self_distance_min, k.collision_quality = 0.006, se_stessa, 0.005, 3
    c.point_cache.frame_end = fotogrammi
    for p, f in urti:
        um = bpy.data.meshes.new("urto")
        um.from_pydata([tuple(q) for q in p], [], [list(q) for q in f])
        u = bpy.data.objects.new("urto", um)
        s.collection.objects.link(u)
        u.modifiers.new("urto", "COLLISION")
        u.collision.thickness_outer, u.collision.cloth_friction = 0.006, attrito
        aiuti.append(u)
    for i in range(1, fotogrammi + 1):
        s.frame_set(i)
    fine = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    q = np.empty(len(m.vertices) * 3)
    fine.data.vertices.foreach_get("co", q)
    s.frame_set(1)
    for a in aiuti:
        bpy.data.objects.remove(a)
    return q.reshape(-1, 3)


def stoffa(can, punti, nu, nv, misure, colore, tinta=None, materiale="panno", orlo=True, rovescia=False):
    """Mette nel cantiere una stoffa a griglia (nu × nv punti), con l'orlo cucito un po' più scuro.
    Il dritto è quello da cui u gira verso v in senso antiorario; `rovescia` lo mette dall'altra parte."""
    p = np.asarray(punti, float)
    I, J = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    I, J = I.ravel(), J.ravel()
    f = np.stack([I * nv + J, (I + 1) * nv + J, (I + 1) * nv + J + 1, I * nv + J + 1], 1)
    g = np.stack([np.repeat(np.linspace(0, misure[0], nu), nv), np.tile(np.linspace(0, misure[1], nv), nu)], 1)
    c = np.ones((len(p), 1)) * np.asarray(colore, float)
    if orlo:
        i, j = np.repeat(np.arange(nu), nv), np.tile(np.arange(nv), nu)
        bordo = (j == nv - 2) | (j == 1) | (i == 1) | (i == nu - 2)
        c = c * np.where(bordo, 0.80, 1.0)[:, None]
    if tinta is not None:
        c = tinta(g, c)
    f = f[:, ::-1] if rovescia else f
    can.aggiungi(materiale, p, f, g[f], c)
