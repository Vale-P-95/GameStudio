"""La locanda vista da fuori: muri, intonaco scrostato, travi, scuri, portale, tetto col frontone, camino, pergola, tavoli e botti.

    python3 locanda_fuori.py CARTELLA_GLB [PEZZO ...]

Scrive locanda_fuori.glb, ogni pezzo da vicino e da lontano (`Lontano_`). Con i nomi dei pezzi rifà solo quelli, per le prove.
Tavola: porto-narrows/tavola-4-veleria-locanda.png, metà destra; pergola e tavoli anche in tavola2-3-arco-ponte.png.
Le misure sono quelle del grigio (`pianta.py`): porta, finestre, gronda, colmo, pali, tavoli e botti non si spostano, perché
Wren ci cammina e dentro c'è la stanza vera (`locanda_interno.py`). Qui si fa il fuori, fino a 16 cm nel muro.
Dove la tavola non coincide vale il grigio: finestre, terrazza (qui è a livello del prato) e pergola sono le sue.

`VESTE` dice quale materiale porta ogni parte: per cambiarlo basta quella riga.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import gru_ruota as gr  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
from vedetta import muratura  # noqa: E402

VESTE = {"muro": ("pietra", "granito", "pietra_licheni"), "cantone": "arenaria", "camino": "pietra_licheni", "intonaco": "intonaco_locanda", "tetto": "ardesia_locanda",
         "trave": "trave_locanda", "scuro": "legno", "pergola": "trave_pergola", "tavolo": "trave_pergola", "botte": "legno", "foglia": "foglia_vite",
         "ceppo": "ceppo_vite", "lastra": "lastra"}
# le superfici nuove hanno già il loro colore: la tinta pensata per `legno` si riporta intorno al bianco
NUOVE = ("trave_locanda", "trave_pergola")
pv.LATI.update(foglia_vite=1.0, intonaco_locanda=2.0, trave_locanda=1.2, trave_pergola=1.2, ceppo_vite=0.5, ardesia_locanda=1.5, vetro_soffiato=1.0)  # varianti di colore, stesse immagini

X0, X1, Y0, Y1, Z, GRONDA, COLMO, _ = P.EDIFICI["Locanda"]
META, SPORTO = (Y0 + Y1) / 2, 0.4
SALE = (COLMO - GRONDA) / (META - Y0 + SPORTO)
SU = np.array([1, SALE]) / math.hypot(1, SALE)
FALDA = (META - Y0 + SPORTO) / SU[0]
PORTA, FINESTRE = P.VANO_LOCANDA, P.FINESTRE_LOCANDA
FASCIA = 2.66  # dove finisce la pietra e comincia la trave
PIETRA, CALCE = 0.03, 0.045  # quanto le facce escono dal filo del grigio
GRONDA_MURO = GRONDA + SPORTO * SALE - Z - 0.06  # altezza del muro sotto le ardesie
# il frontone sulla facciata, sopra la finestra alta di levante
FX, FM, FK, FC = 21.15, 2.45, 1.04, 31.72  # mezzeria, mezza larghezza del muro, pendenza, colmo
# il camino sul fianco di levante, dove dentro c'è il focolare
CY0, CY1, CX = 59.75, 61.35, X1 + 0.42
CIMA = 34.45
GRIGIO = np.array([0.66, 0.55, 0.45])
SCURO = GRIGIO * 0.74
CHIARO = np.array([0.84, 0.66, 0.50])
BOSCO = np.array([1.0, 0.95, 0.88])  # il legno della pergola, ancora caldo sotto la vite
VERDE = np.array([0.36, 0.47, 0.37])
SPENTA = np.array([0.90, 0.93, 1.03])  # toglie un po' di giallo all'arenaria: i cantoni stanno con il resto del muro
FERRO = np.array([0.17, 0.155, 0.15])


def tetto_a(y):
    return GRONDA + (np.minimum(y, 2 * META - y) - Y0 + SPORTO) * SALE


def faccia(lato, esce=0.0):
    """Da (x lungo il muro, y dentro il muro, z dal pavimento) al mondo, guardando il muro da fuori."""
    return {"sud": lambda p: p + (X0, Y0 - esce, Z),
            "nord": lambda p: np.stack([X1 - p[:, 0], Y1 + esce - p[:, 1], Z + p[:, 2]], 1),
            "est": lambda p: np.stack([X1 + esce - p[:, 1], Y0 + p[:, 0], Z + p[:, 2]], 1),
            "ovest": lambda p: np.stack([X0 - esce + p[:, 1], Y1 - p[:, 0], Z + p[:, 2]], 1)}[lato]


def punti(posa, *q):
    return posa(np.array(q, float))


def legno(c, da, a, largo, alto, colore=GRIGIO, su=(0, 0, 1), parte="trave", **k):
    """Una trave, con il legno della sua parte."""
    n = len(c.parti["legno"])
    pv.trave(c, da, a, largo, alto, colore, su, **k)
    sposta(c, n, "legno", VESTE[parte])


def sposta(c, da, vecchio, nuovo):
    """I pezzi fatti dopo il numero `da` cambiano materiale e tengono la loro scala."""
    if vecchio == nuovo:
        return
    k = pv.LATI[vecchio] / pv.LATI[nuovo]
    for p, f, u, t, l in c.parti[vecchio][da:]:
        c.parti[nuovo].append((p, f, u * k, t / GRIGIO if nuovo in NUOVE else t, l))
    del c.parti[vecchio][da:]


def buchi(lato):
    """Le aperture del muro nelle sue misure locali."""
    if lato == "sud":
        return [(a - X0, b - X0, z - Z, w - Z) for a, b, z, w in (PORTA, *FINESTRE["basse"], *FINESTRE["alte"])]
    if lato == "ovest":
        return [(Y1 - b, Y1 - a, z - Z, w - Z) for a, b, z, w in FINESTRE["ovest"]]
    return []


# ---------------------------------------------------------------- muri

def danno(lato, x, z):
    """Quanto l'intonaco è caduto: sopra 0 si vede la pietra. Cade dove l'acqua ristagna e dove il vento di mare picchia."""
    p = np.stack([x, np.zeros_like(x), z], 1) + {"sud": 0.0, "ovest": 40.0, "nord": 80.0, "est": 120.0}[lato]
    d = 0.62 * pv.onda(p, 21, 2.1) + 0.34 * pv.onda(p, 22, 0.7) + 0.13 * pv.onda(p, 23, 0.22) - 0.62
    d += 0.40 * np.exp(-np.clip(z - FASCIA, 0, 9) / 0.30)
    for a, b, giu, _su in buchi(lato):  # sotto i davanzali cola
        d += 0.30 * np.exp(-np.clip(giu - z, 0, 9) / 0.45) * (z < giu) * np.exp(-(np.clip(np.abs(x - (a + b) / 2) - (b - a) / 2, 0, 9) / 0.25) ** 2)
    return d


def scrostata(c, lato, x0, x1, z0, z1, cima=None, vuoti=()):
    """Intonaco che affonda dietro le pietre dove è caduto: il bordo della rottura è vero, non disegnato."""
    passo = 0.5 if orti.LONTANO else 0.085
    def tacche(a, b, extra):
        t = sorted({a, b, *[e for e in extra if a < e < b]})
        return np.concatenate([np.linspace(p, q, max(1, math.ceil((q - p) / passo)), endpoint=False) for p, q in zip(t, t[1:])] + [[b]])
    xs, zs = tacche(x0, x1, [v for b in vuoti for v in b[:2]] + ([(x0 + x1) / 2] if cima else [])), tacche(z0, z1, [v for b in vuoti for v in b[2:]])
    X, W = np.meshgrid(xs, zs, indexing="ij")
    if cima:
        W = z0 + (W - z0) * np.maximum(cima(xs)[:, None] - z0, 0.002) / (z1 - z0)
    x, z = X.ravel(), W.ravel()
    d = danno(lato, x, z)
    giu = np.clip(d / 0.07 + 0.5, 0, 1)
    giu = giu * giu * (3 - 2 * giu)
    p = np.stack([x, 0.012 * pv.onda(np.stack([x, x * 0, z], 1), 31, 1.4) + giu * 0.115, z], 1)
    n = len(zs)
    f = np.array([(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(xs) - 1) for j in range(n - 1)
                  if not any(a < (xs[i] + xs[i + 1]) / 2 < b and g < (zs[j] + zs[j + 1]) / 2 < s for a, b, g, s in vuoti)])
    alto = cima(x) if cima else np.full_like(x, z1)
    t = 1 - 0.16 * np.exp(-np.clip(z - FASCIA, 0, 9) / 0.35) - 0.30 * np.exp(-np.clip(alto - z, 0, 9) / 0.25)
    t += 0.09 * pv.onda(p, 32, 1.9) + 0.05 * pv.onda(p * (1, 1, 0.16), 33, 0.30)  # colature dall'alto in basso
    for a, b, g, _s in vuoti:
        t -= 0.20 * np.exp(-np.clip(g - z, 0, 9) / 0.6) * (z < g) * (x > a - 0.08) * (x < b + 0.08)
    orlo = np.exp(-((d + 0.05) / 0.05) ** 2)  # il taglio fresco della calce e' chiaro
    tinta = np.clip(t, 0.3, 1.1)[:, None] * (1.0, 0.965, 0.92) * (1 + 0.20 * orlo[:, None] * (0.6, 1.0, 1.1)) * (1 - 0.35 * giu[:, None])
    c.aggiungi(VESTE["intonaco"], faccia(lato, CALCE)(p), f, p[f][:, :, [0, 2]] + c.caso.random(2) * 4, tinta)


def umida(p):
    """Il piede del muro beve dal prato: scuro e un poco verde."""
    z = p[:, 2] - Z
    k = np.exp(-np.clip(z, 0, 9) / 0.32) * (0.75 + 0.35 * pv.onda(p, 42, 0.8))
    return np.clip(1 - k[:, None] * (0.42, 0.34, 0.48), 0.3, 1) * (1 + 0.07 * pv.onda(p, 43, 2.6))[:, None]


def pietre(c, lato, largo, alto, da=0.0, sotto=0.12, vuoti=(), cima=None, rotte=False, x0=0.0):
    """Pietrame a corsi. `rotte`: solo dove l'intonaco è caduto, il resto non lo vede nessuno."""
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    base = da - sotto
    scelte = VESTE["muro"]
    muratura(a, largo, alto + sotto, lambda p: p + (x0, 0, base), [(u - x0, v - x0, g - base, s - base) for u, v, g, s in vuoti],
             (lambda x: cima(x + x0) - base) if cima else None, scelta=lambda caso: scelte[int(caso.integers(len(scelte)))],
             pezzo=(0.26, 0.78), corso=(0.17, 0.37), giunta=0.016, sporge=0.030, passo=0.20, tondo=0.035, storto=0.020, sporco=0.0)
    posa = faccia(lato, PIETRA)
    for m, parti in a.parti.items():
        for p, f, u, t, l in parti:
            piatta = np.ptp(p[:, 1]) < 1e-6
            if rotte:
                mezzo = p[f].mean(1)
                visto = danno(lato, mezzo[:, 0], mezzo[:, 2]) > -0.16
                if not visto.any():
                    continue
                f, u = f[visto] if piatta else f, u[visto] if piatta else u
            q = posa(p)
            c.parti[m].append((q, f, u, (np.array([0.44, 0.40, 0.35]) if piatta else t) * umida(q), l))


def cantoni(c, x, y, sx, sy, alto):
    """Lo spigolo di pietre squadrate, una lunga di qua e una di là."""
    t = pv.corsi(c, alto + 0.12, 0.26, 0.42) - 0.12
    for i, (a, b) in enumerate(zip(t, t[1:])):
        l, k = c.a_caso(0.48, 0.66), c.a_caso(0.27, 0.34)
        dx, dy = (l, k) if i % 2 else (k, l)
        e = 0.062 + c.a_caso(0, 0.014)
        px, py = (x - e if sx > 0 else x + e - dx), (y - e if sy > 0 else y + e - dy)
        n = len(c.parti[VESTE["cantone"]])
        pv.blocco(c, VESTE["cantone"], (dx, dy, b - a - 0.014), (px, py, Z + a + 0.007), 0.035, 0.17, 0.005, 0.014, pv.tinta_pietra(c, 0.98) * SPENTA, dentro=0.3)
        p, f, u, q, l = c.parti[VESTE["cantone"]][n]
        c.parti[VESTE["cantone"]][n] = (p, f, u, q * umida(p), l)


def spalle(c, lato, a, b, z0, z1, fondo=0.17, davanzale=True):
    """Spalle, davanzale e architrave di pietra intorno a un'apertura del piano terra."""
    m = VESTE["cantone"]
    posa = faccia(lato, PIETRA)
    def pietra(x, e, w, h0, h, tinta=1.0):
        n = len(c.parti[m])
        pv.blocco(c, m, (w - 0.010, fondo + e, h - 0.012), lambda p: posa(p + (x + 0.005, -e, h0 + 0.006)), 0.025, 0.17, 0.004, 0.012, pv.tinta_pietra(c, tinta) * SPENTA, dentro=0.3, senza=((1, 1),))
        p, f, u, q, l = c.parti[m][n]
        c.parti[m][n] = (p, f, u, q * umida(p), l)
    for s in (-1, 1):
        t = pv.corsi(c, z1 - z0, 0.28, 0.46) + z0
        for i, (h0, h1) in enumerate(zip(t, t[1:])):
            w = c.a_caso(0.34, 0.42) if (i + (s > 0)) % 2 else c.a_caso(0.19, 0.25)
            pietra(a - w if s < 0 else b, 0.042, w, h0, h1 - h0)
    if davanzale:
        pietra(a - 0.20, 0.105, b - a + 0.40, z0 - 0.15, 0.15, 1.04)
        pietra(a - 0.26, 0.050, b - a + 0.52, z1, 0.27, 1.0)


def scuro(c, lato, x, larga, z0, alta, verso, gradi, esce, tinta=VERDE, veste="scuro", assi=3, traverse=(0.14, 0.80)):
    """Uno scuro di fuori, tre assi e due traverse, girato sui cardini in (x). `verso`: da che parte si apre."""
    a = math.radians(180 - gradi)
    co, se = math.cos(a), math.sin(a)
    posa = faccia(lato, esce)
    def g(p):  # x da 0 (cardine) a `larga`, y = 0 la faccia che si vede
        u = p[:, 0] if verso > 0 else p[:, 0] - larga
        v = p[:, 1] - 0.060
        s = 1 if verso > 0 else -1
        return posa(np.stack([x + u * co + v * se * s, -u * s * se + v * co, z0 + p[:, 2] - 0.006 * np.abs(u)], 1))
    n = len(c.parti["legno"])
    t = np.r_[0, np.cumsum(c.caso.uniform(0.85, 1.15, assi))]
    t = t / t[-1] * larga
    for u0, u1 in zip(t, t[1:]):
        corta = c.a_caso(0, 0.012)
        pv.blocco(c, "legno", (u1 - u0 - 0.005, 0.028, alta - corta), lambda p, u0=u0: g(p + (u0, 0.022, 0)), 0.005, 0.3, 0.001, 0.003, tinta * c.a_caso(0.80, 1.12), fibra=2)
    for h in traverse:
        pv.blocco(c, "legno", (larga - 0.05, 0.024, 0.095), lambda p, h=h: g(p + (0.025, 0.0, h * alta)), 0.006, 0.3, 0.001, 0.002, tinta * c.a_caso(0.74, 0.92), fibra=0)
        pv.blocco(c, "ferro", (larga * 0.72, 0.010, 0.036), lambda p, h=h: g(p + (0.0 if verso > 0 else larga * 0.28, -0.009, h * alta + 0.03)), 0.003, 0.4, 0, 0, FERRO)
        cardine = 0.0 if verso > 0 else larga
        pv.tornito(c, [(0.0, 0.0), (0.013, 0.0), (0.013, 0.085), (0.0, 0.085)], lambda p, h=h: g(p + (cardine, 0.03, h * alta + 0.005)), "ferro", FERRO, 8)
    sposta(c, n, "legno", VESTE[veste])


# quali scuri restano, e quanto sono aperti: dove due finestre sono vicine uno manca, il cardine no
SCURI = {("sud", 0): ((-1, 171),), ("sud", 1): ((-1, 170),), ("sud", 2): ((-1, 174), (1, 163)), ("sud", 3): ((-1, 166), (1, 173)),
         ("sud", 4): ((-1, 172), (1, 158)), ("ovest", 0): ((-1, 169), (1, 174)), ("ovest", 1): ((-1, 173), (1, 149))}


def imbotte(c, lato, a, b, z0, z1, da, fino, davanzale=True):
    """Le tavole che foderano il vano dietro le pietre: coprono le spalle chiare della stanza."""
    posa, n = faccia(lato, PIETRA), len(c.parti["legno"])
    f = 0.018  # entrano un dito dietro le pietre, così non resta un filo di luce
    pezzi = [((0.050, fino - da, z1 - z0 + 2 * f), (a - f, da, z0 - f), 2), ((0.050, fino - da, z1 - z0 + 2 * f), (b + f - 0.050, da, z0 - f), 2),
             ((b - a + 2 * f, fino - da, 0.050), (a - f, da, z1 + f - 0.050), 0)]
    for misure, dove, fibra in pezzi + ([((b - a + 2 * f, fino - da, 0.050), (a - f, da, z0 - f), 0)] if davanzale else []):
        pv.blocco(c, "legno", misure, lambda p, dove=dove: posa(p + dove), 0.003, 0.3, 0.001, 0.002, SCURO * c.a_caso(0.9, 1.05), fibra=fibra)
    sposta(c, n, "legno", VESTE["trave"])


def vetrata(c, lato, a, b, z0, z1):
    """Telaio, due ante e quattro o sei vetri soffiati: ogni lastra sta un po' storta, così ognuna riflette un cielo suo."""
    imbotte(c, lato, a, b, z0, z1, 0.045, 0.47)
    posa, n = faccia(lato, PIETRA), len(c.parti["legno"])
    a, b, z0, z1 = a + 0.03, b - 0.03, z0 + 0.03, z1 - 0.03
    colonne = 3 if b - a > 1.25 else 2
    def legnetto(x, z, w, h, y=0.155, spesso=0.055, fibra=2):
        pv.blocco(c, "legno", (w, spesso, h), lambda p: posa(p + (x, y, z)), 0.006, 0.3, 0.001, 0.002, GRIGIO * c.a_caso(0.80, 0.98), fibra=fibra)
    legnetto(a, z0, 0.065, z1 - z0), legnetto(b - 0.065, z0, 0.065, z1 - z0)
    legnetto(a, z0, b - a, 0.075, 0.145, 0.07, 0), legnetto(a, z1 - 0.065, b - a, 0.065, 0.15, 0.06, 0)
    passo = (b - a) / colonne
    for i in range(1, colonne):
        legnetto(a + i * passo - 0.026, z0 + 0.06, 0.052, z1 - z0 - 0.11, 0.150)
    mezzo = z0 + (z1 - z0) * 0.52
    legnetto(a + 0.05, mezzo - 0.014, b - a - 0.10, 0.028, 0.162, 0.034, 0)
    for i in range(colonne):
        for g, h in ((z0 + 0.06, mezzo), (mezzo, z1 - 0.05)):
            u, v = a + i * passo + 0.01, a + (i + 1) * passo - 0.01
            t = c.caso.uniform(-0.006, 0.006, 4)
            q = posa(np.array([(u, 0.180 + t[0], g), (v, 0.180 + t[1], g), (v, 0.180 + t[2], h), (u, 0.180 + t[3], h)]))
            c.aggiungi("vetro_soffiato", q, [[0, 1, 2, 3]], np.array([[(0, 0), (v - u, 0), (v - u, h - g), (0, h - g)]]) + c.caso.random(2), (1, 1, 1), False)
    sposta(c, n, "legno", VESTE["trave"])


def finestre(c, lato):
    for i, (a, b, z0, z1) in enumerate(buchi(lato)[1:] if lato == "sud" else buchi(lato)):
        bassa = z0 < FASCIA
        esce = PIETRA + 0.045 if bassa else CALCE + 0.035
        if bassa:
            spalle(c, lato, a, b, z0, z1)
        else:  # nell'intonaco il telaio è di legno: ritti, architrave lungo e davanzale
            q = faccia(lato, CALCE)
            fuori = punti(q, (0, -1, 0))[0] - punti(q, (0, 0, 0))[0]
            for x in (a - 0.065, b + 0.065):
                legno(c, *punti(q, (x, 0.045, z0 - 0.06), (x, 0.045, z1 + 0.04)), 0.14, 0.17, SCURO, su=fuori, tondo=0.014)
            legno(c, *punti(q, (a - 0.34, 0.035, z1 + 0.085), (b + 0.34, 0.035, z1 + 0.085)), 0.19, 0.17, SCURO, tondo=0.018)
            legno(c, *punti(q, (a - 0.20, 0.0, z0 - 0.045), (b + 0.20, 0.0, z0 - 0.045)), 0.25, 0.09, GRIGIO * 0.9, tondo=0.016)
        vetrata(c, lato, a, b, z0, z1)
        for verso, gradi in SCURI.get((lato, i), ()):
            scuro(c, lato, a if verso < 0 else b, (b - a) / 2 + 0.01, z0 + 0.012, z1 - z0 - 0.02, verso, gradi, esce)


def brocca_scolpita(c, posa):
    """L'insegna: la brocca a due manici della tavola, grande quasi quanto l'asse e di legno più chiaro, che si legge dalla strada."""
    profilo = [(0.0, -0.265), (0.150, -0.265), (0.176, -0.245), (0.172, -0.205), (0.158, -0.10), (0.132, 0.03), (0.108, 0.115), (0.104, 0.150), (0.122, 0.165), (0.122, 0.190),
               (0.106, 0.200), (0.114, 0.245), (0.100, 0.258), (0.0, 0.262)]
    pv.tornito(c, profilo, lambda p: posa(np.stack([p[:, 0], p[:, 1] * 0.62, p[:, 2]], 1)), "legno", CHIARO * 1.12, 24)
    for z, r in ((-0.215, 0.180), (-0.02, 0.150), (0.09, 0.124)):  # i cerchi incisi
        a = np.linspace(math.pi, 2 * math.pi, 14)
        pv.filo(c, posa(np.stack([r * np.cos(a), r * 0.62 * np.sin(a), 0 * a + z], 1)), 0.007, "legno", CHIARO * 0.72, 5)
    for v, largo in ((1, 0.125), (-1, 0.085)):
        a = np.linspace(-1.45, 1.62, 16)
        q = np.stack([v * (0.118 + largo * np.cos(a)), np.full(16, -0.030), 0.045 + 0.150 * np.sin(a)], 1)
        pv.filo(c, posa(q), 0.021, "legno", CHIARO * 1.05, 8)
    pv.tornito(c, [(0.0, 0.0), (0.040, 0.0), (0.034, 0.030), (0.0, 0.042)], lambda p: posa(p + (0, -0.01, 0.258)), "legno", CHIARO, 12)


def portale(c):
    """Spalle di pietra, soglia consumata e la tavola curva con la brocca sopra la porta."""
    x0, x1, _z, cima = (PORTA[0] - X0, PORTA[1] - X0, 0, PORTA[3] - Z)
    spalle(c, "sud", x0, x1, -0.02, cima, 0.17, davanzale=False)
    posa = faccia("sud", PIETRA)
    m = (x0 + x1) / 2
    def soglia(p):
        q = p + (x0 - 0.16, -0.34, -0.12)
        q[:, 2] -= np.where(p[:, 2] > 0.06, 0.020 * np.exp(-((q[:, 0] - m) / 0.42) ** 2), 0)
        q[:, 2] -= 0.014 * np.clip((q[:, 1] - 0.15) / 0.1, 0, 1)
        q[:, 0] = np.where(q[:, 1] > 0.10, np.clip(q[:, 0], x0 + 0.01, x1 - 0.01), q[:, 0])  # fra le spalle è largo quanto il vano
        return posa(q)
    pv.blocco(c, VESTE["cantone"], (x1 - x0 + 0.32, 0.86, 0.150), soglia, 0.025, 0.12, 0.002, 0.006, pv.tinta_pietra(c, 0.92), dentro=0.2)
    mezza = 1.42
    arco = lambda x: 0.40 + 0.40 * (1 - (x / mezza) ** 2)
    def curva(da, a, y):
        def g(p):
            x = p[:, 0] - mezza
            return posa(np.stack([m + x, y + p[:, 1], cima + 0.005 + da(x) + p[:, 2] * (a(x) - da(x))], 1))
        return g
    n = len(c.parti["legno"])
    pv.blocco(c, "legno", (2 * mezza, 0.14, 1.0), curva(lambda x: 0 * x, arco, -0.125), 0.012, 0.12, 0.002, 0.004, GRIGIO * 0.74, fibra=0)
    for da, a, y in ((lambda x: arco(x) - 0.03, lambda x: arco(x) + 0.075, -0.20), (lambda x: 0 * x - 0.005, lambda x: 0 * x + 0.085, -0.165)):
        pv.blocco(c, "legno", (2 * mezza, 0.20, 1.0), curva(da, a, y), 0.010, 0.12, 0.001, 0.003, SCURO, fibra=0)
    for s in (-1, 1):  # le mensole che portano la tavola
        pv.blocco(c, VESTE["cantone"], (0.24, 0.30, 0.16), lambda p, s=s: posa(np.stack([m + s * (mezza - 0.16) - 0.12 + p[:, 0], -0.17 + p[:, 1] + 0.12 * np.clip(1 - p[:, 2] / 0.12, 0, 1) * (p[:, 1] < 0.1), cima - 0.165 + p[:, 2]], 1)),
                  0.03, 0.09, 0.003, 0.008, pv.tinta_pietra(c, 1.0), dentro=0.25)
        q = posa(np.array([(m + s * (mezza - 0.14), -0.145, cima + 0.16)]))[0]
        gr.borchia(c, q, (0, -1, 0), 0.020)
    sposta(c, n, "legno", VESTE["trave"])
    brocca_scolpita(c, lambda p: posa(p + (m, -0.125, cima + 0.40)))
    imbotte(c, "sud", x0, x1, 0.02, cima, 0.045, 0.45, davanzale=False)
    n = len(c.parti["legno"])
    for misure, dove, fibra in (((0.088, 0.13, cima), (x0, 0.44, 0.0), 2), ((0.088, 0.13, cima), (x1 - 0.088, 0.44, 0.0), 2), ((x1 - x0, 0.13, 0.092), (x0, 0.44, cima - 0.092), 0)):
        pv.blocco(c, "legno", misure, lambda p, dove=dove: posa(p + dove), 0.006, 0.3, 0.001, 0.002, GRIGIO * 0.85, fibra=fibra)  # il telaio su cui battono le ante di dentro
    sposta(c, n, "legno", VESTE["trave"])
    for verso, x, gradi in ((-1, x0, 173), (1, x1, 170)):  # le due ante della porta, spalancate sul muro
        scuro(c, "sud", x, (x1 - x0) / 2 - 0.01, 0.03, cima - 0.21, verso, gradi, PIETRA + 0.05, GRIGIO * 0.82, "trave", 4, (0.10, 0.48, 0.86))


def travi(c, lato, largo, punta):
    """L'ossatura che si vede: la trave sopra la pietra, i ritti e nelle punte monaco, catena e saette curve."""
    q = faccia(lato, CALCE)
    L = lambda a, b, l, h, **k: legno(c, *punti(q, a, b), l, h, k.pop("colore", SCURO), **k)
    fuori = punti(q, (0, -1, 0))[0] - punti(q, (0, 0, 0))[0]
    L((-0.05, 0.05, FASCIA + 0.11), (largo + 0.05, 0.05, FASCIA + 0.11), 0.24, 0.23, tondo=0.022, passo=0.3, storta=0.010)
    for x in (0.10, largo - 0.10):
        L((x, 0.055, FASCIA + 0.2), (x, 0.055, GRONDA_MURO), 0.21, 0.21, su=fuori, tondo=0.02, storta=0.01)
    if lato in ("sud", "nord"):
        L((-0.05, 0.05, GRONDA_MURO - 0.10), (largo + 0.05, 0.05, GRONDA_MURO - 0.10), 0.20, 0.20, tondo=0.02, passo=0.3, storta=0.010)
    if lato == "sud":  # le teste delle travi del soppalco, solo dove dentro c'è il soppalco
        for x in np.arange(0.75, 3.9, 0.62):
            L((x, -0.16, FASCIA + 0.10), (x, 0.1, FASCIA + 0.10), 0.15, 0.16, colore=SCURO * 0.9, tondo=0.018)
    if punta:
        punta_a(c, q, largo / 2, largo / 2 - 0.05, GRONDA_MURO, COLMO - Z - 0.10, SALE)


def punta_a(c, q, m, mezza, base, colmo, pende):
    fuori = punti(q, (0, -1, 0))[0] - punti(q, (0, 0, 0))[0]
    L = lambda a, b, l, h, **k: legno(c, *punti(q, a, b), l, h, k.pop("colore", SCURO), **k)
    L((m - mezza, 0.05, base - 0.04), (m + mezza, 0.05, base - 0.04), 0.21, 0.22, tondo=0.02, passo=0.3, storta=0.010)
    L((m, 0.055, base + 0.05), (m, 0.055, colmo - 0.06), 0.18, 0.18, su=fuori, tondo=0.018)
    for s in (-1, 1):
        x = m + s * mezza * 0.46
        L((x, 0.06, base + 0.05), (x, 0.06, base + (mezza * 0.54) * pende - 0.10), 0.16, 0.16, su=fuori, tondo=0.016)
        t = np.linspace(0, 1, 5 if not orti.LONTANO else 3)  # la saetta curva, in tre pezzi che seguono la vena
        a, b = np.array([m + s * mezza * 0.40, base + 0.06]), np.array([m + s * 0.08, base + (colmo - base) * 0.66])
        arco = a + t[:, None] * (b - a) + np.sin(t * math.pi)[:, None] * np.array([s * 0.10, 0.10])
        for u, v in zip(arco, arco[1:]):
            d = (v - u) * 0.06
            L((u[0] - d[0], 0.035, u[1] - d[1]), (v[0] + d[0], 0.035, v[1] + d[1]), 0.13, 0.14, tondo=0.014)


def muro_sud(c):
    b = buchi("sud")
    pietre(c, "sud", X1 - X0, FASCIA, vuoti=b)
    alto = [v for v in b if v[2] > FASCIA]
    pietre(c, "sud", X1 - X0, GRONDA_MURO - FASCIA, FASCIA, 0, alto, rotte=True)
    scrostata(c, "sud", 0.0, X1 - X0, FASCIA, GRONDA_MURO, vuoti=alto)
    for x in (X0, X1):
        cantoni(c, x, Y0, 1 if x == X0 else -1, 1, FASCIA)
    travi(c, "sud", X1 - X0, False)


def muro_nord(c):
    pietre(c, "nord", X1 - X0, FASCIA)
    pietre(c, "nord", X1 - X0, GRONDA_MURO - FASCIA, FASCIA, 0, rotte=True)
    scrostata(c, "nord", 0.0, X1 - X0, FASCIA, GRONDA_MURO)
    for x in (X0, X1):
        cantoni(c, x, Y1, 1 if x == X0 else -1, -1, FASCIA)
    travi(c, "nord", X1 - X0, False)


def muro_a_punta(c, lato):
    largo, b = Y1 - Y0, buchi(lato)
    cima = lambda u: COLMO - Z - 0.10 - np.abs(u - largo / 2) * SALE
    pietre(c, lato, largo, FASCIA, vuoti=b)
    alto = [v for v in b if v[2] > FASCIA]
    pietre(c, lato, largo, COLMO - Z - FASCIA, FASCIA, 0, alto, cima, rotte=True)
    scrostata(c, lato, 0.0, largo, FASCIA, COLMO - Z - 0.10, cima, alto) if not alto else None
    if alto:  # la finestra sta fra la trave e la gronda: la punta si fa a parte
        scrostata(c, lato, 0.0, largo, FASCIA, GRONDA_MURO, vuoti=alto)
        scrostata(c, lato, 0.0, largo, GRONDA_MURO, COLMO - Z - 0.10, cima)
    travi(c, lato, largo, True)


def frontone(c):
    """La punta sulla facciata: muro, ossatura, le due falde e le tavole intagliate."""
    base, colmo = GRONDA_MURO - 0.02, FC - Z - 0.10
    cima = lambda u: colmo - np.abs(u - (FX - X0)) * FK
    a, b = FX - X0 - (colmo - base) / FK, FX - X0 + (colmo - base) / FK
    pietre(c, "sud", b - a, colmo - base, base, 0, (), cima, rotte=True, x0=a)
    scrostata(c, "sud", a, b, base, colmo, cima)
    punta_a(c, faccia("sud", CALCE), FX - X0, FM, base, colmo, FK)
    # le falde: u va dalla facciata verso il tetto grande, s dalla gronda al colmo
    avanti, mezza = Y0 - 0.46, FM + 0.42
    lungo = math.hypot(mezza, mezza * FK)
    for v in (-1, 1):
        su = np.array([-v, FK]) / math.hypot(1, FK)
        fuori = np.array([v * FK, 1]) / math.hypot(1, FK)
        g = np.array([FX + v * mezza, FC - mezza * FK])
        def posto(u, s, n, su=su, fuori=fuori, g=g):
            xz = g + s[:, None] * su + n[:, None] * fuori
            return np.stack([xz[:, 0], u, xz[:, 1]], 1)
        def fine(s):  # dove incontra il tetto grande
            return Y0 - SPORTO + (FC - mezza * FK + s * su[1] - GRONDA) / SALE + 0.16
        ardesie(c, lambda p, v=v, posto=posto: posto(avanti + (p[:, 0] if v > 0 else -p[:, 0]), p[:, 1], p[:, 2]), lungo,
                lambda s: [(0.0, fine(s) - avanti)] if v > 0 else [(-(fine(s) - avanti), 0.0)])
        sotto = posto(np.array([avanti, fine(0) - 0.16, fine(lungo) - 0.16, avanti]), np.array([0, 0, lungo, lungo]), np.full(4, -0.004))
        c.aggiungi(VESTE["trave"], sotto, [[0, 1, 2, 3] if v < 0 else [3, 2, 1, 0]], [[(0, 0), (0, 3), (3, 3), (3, 0)]], SCURO / GRIGIO * 0.6, False)
        n0 = posto(np.array([avanti + 0.02]), np.array([-0.12]), np.array([-0.10]))[0]
        n1 = posto(np.array([avanti + 0.02]), np.array([lungo + 0.62]), np.array([-0.10]))[0]
        tavola_intagliata(c, n0, n1, (0, -1, 0), v)
    colmo_di_lastre(c, (FX, avanti + 0.05, FC), (FX, Y0 - SPORTO + (FC - GRONDA) / SALE - 0.1, FC), FK)


# ---------------------------------------------------------------- tetto

def ardesie(c, posa, lungo, tratti, esposta=0.27, pezzo=(0.24, 0.56), spesso=0.040):
    """Lastre spesse e irregolari, file sfalsate. `tratti(s)`: dove la fila esiste, come [(u0, u1)]."""
    m = VESTE["tetto"]
    tutte = np.array([[r * 3 + i, r * 3 + i + 1, r * 3 + i + 4, r * 3 + i + 3] for r in range(2) for i in range(2)] + [[3, 0, 9, 6], [2, 5, 8, 10]])
    facce = np.array([[0, 2, 5, 3], [3, 5, 8, 6]]) if orti.LONTANO else tutte  # da lontano le stesse lastre, due facce l'una
    for i in range(int(math.ceil((lungo + 0.05) / esposta))):
        s = -0.05 + i * esposta
        for u0, u1 in tratti(s + esposta / 2):
            u = u0 - c.a_caso(0, 0.3)
            while u < u1:
                w = c.a_caso(*pezzo)
                a, b = max(u, u0 + c.a_caso(-0.02, 0.02)), min(u + w, u1 + c.a_caso(-0.02, 0.02))
                u += w
                if b - a < 0.07:
                    continue
                h, w = min(esposta * 1.9, lungo - s + 0.02), b - a - 0.008
                grosso = spesso * c.a_caso(0.7, 1.5)
                p = np.array([(x, y + (c.a_caso(-0.012, 0.016) if r < 2 else 0) * (x == w / 2), z) for r, (y, z) in enumerate(((0, 0), (0.006, grosso), (h, grosso))) for x in (0, w / 2, w)]
                             + [(0, h, 0), (w, h, 0)])
                q = p.copy()
                scesa = c.a_caso(0.04, 0.09) if c.caso.random() < 0.05 else 0.0  # qualche lastra è scivolata
                q[:, 1] += s - scesa + c.a_caso(-0.022, 0.045) + (p[:, 0] - w / 2) * c.a_caso(-0.06, 0.06)
                q[:, 2] += 0.040 * (1 - p[:, 1] / h) + c.a_caso(0, 0.012) + (p[:, 0] / w - 0.5) * c.a_caso(-0.009, 0.009)
                q[:, 0] += a
                tinta = (0.30 + 0.70 * c.caso.random() ** 1.3) * np.array([c.a_caso(0.92, 1.06), 1, c.a_caso(0.94, 1.14)])
                caso = c.caso.random() - 0.22 * float(np.clip(pv.onda(np.array([[a, s, 0.0]]), 61, 2.4)[0], 0, 1))  # a chiazze, non a caso
                if caso < 0.05 + 0.22 * math.exp(-max(s, 0) / 0.6):  # licheni gialli, di più in gronda dove l'acqua si ferma
                    tinta = np.maximum(tinta, 0.50) * (1.40, 1.12, 0.60)
                elif caso > 0.95:  # qualche lastra rossa di un'altra cava
                    tinta = tinta * (1.35, 0.95, 0.80)
                c.aggiungi(m, posa(q), facce, (p[facce][:, :, :2] + p[facce][:, :, 2:]) + c.caso.random(2) * 2, tinta, False)


def sul_tetto(lato):
    """(u lungo il colmo, s dalla gronda in su, n fuori dalla falda) al mondo."""
    def g(p):
        y = Y0 - SPORTO + p[:, 1] * SU[0] - p[:, 2] * SU[1]
        z = GRONDA + p[:, 1] * SU[1] + p[:, 2] * SU[0]
        return np.stack([p[:, 0], y, z], 1) if lato == "sud" else np.stack([X0 + X1 - p[:, 0], 2 * META - y, z], 1)
    return g


def falda(c, lato):
    a, b, posa = X0 - 0.36, X1 + 0.36, sul_tetto(lato)
    def tratti(s):
        y, z = Y0 - SPORTO + s * SU[0], GRONDA + s * SU[1]
        liberi = [(a, b)]
        if lato == "sud":
            m = (FC - z) / FK - 0.22  # sotto il frontone non serve
            if m > 0:
                liberi = [(a, FX - m), (FX + m, b)]
        elif CY0 + 0.1 < 2 * META - y < CY1 - 0.1:  # il camino esce dalla falda a levante
            liberi = [(a + (X1 + 0.36 - (X1 - 0.86)) + 0.0, b)]
        return liberi
    ardesie(c, posa, FALDA, tratti)
    n = len(c.parti["legno"])
    for u0, u1, s0, s1 in ((a, b, -0.02, 0.62), (a, X0 + 0.1, 0.5, FALDA), (X1 - 0.1, b, 0.5, FALDA)):  # il tavolato sotto la sporgenza
        q = posa(np.array([(u0, s0, 0.0), (u1, s0, 0.0), (u1, s1, 0.0), (u0, s1, 0.0)]))
        uv = np.array([[(s0, u0), (s0, u1), (s1, u1), (s1, u0)]]) if u1 - u0 > 2 else np.array([[(u0, s0), (u1, s0), (u1, s1), (u0, s1)]])
        c.aggiungi("legno", q, [[3, 2, 1, 0]], uv[:, ::-1], SCURO * 0.72, False)
    for x in np.arange(a + 0.25, b, 0.74):  # le teste dei travicelli
        if lato == "sud" and abs(x - FX) < FM + 0.25:
            continue
        pv.trave(c, *posa(np.array([(x, 0.03, -0.062), (x, 0.66, -0.062)])), 0.095, 0.115, SCURO * 0.95, tondo=0.012, passo=0.3)
    pv.trave(c, *posa(np.array([(a, -0.015, -0.01), (b, -0.015, -0.01)])), 0.030, 0.10, GRIGIO * 0.85, passo=0.4) if lato == "nord" else [
        pv.trave(c, *posa(np.array([(u, -0.015, -0.01), (v, -0.015, -0.01)])), 0.030, 0.10, GRIGIO * 0.85, passo=0.4) for u, v in ((a, FX - FM - 0.35), (FX + FM + 0.35, b))]
    sposta(c, n, "legno", VESTE["trave"])


def colmo_di_lastre(c, da, a, pende):
    """Lastre a cavallo del colmo, una sopra l'altra contro il vento di mare."""
    da, a = np.array(da, float), np.array(a, float)
    lungo = np.linalg.norm(a - da)
    d = (a - da) / lungo
    lato = np.array([-d[1], d[0], 0])
    x = 0.0
    while x < lungo - 0.05:
        w = min(c.a_caso(0.36, 0.52), lungo - x)
        for s in (-1, 1):
            t, e = c.a_caso(0.78, 1.12), c.a_caso(0, 0.012)
            def g(p, s=s, x=x, e=e):
                giu = p[:, 1] / math.hypot(1, pende)
                q = p[:, 0] if s > 0 else w - p[:, 0]
                return da + (x + q)[:, None] * d + (s * giu)[:, None] * lato + np.stack([0 * x + 0 * giu, 0 * giu, 0.085 + e - giu * pende + p[:, 2] + 0.016 * q / w], 1)
            pv.blocco(c, VESTE["tetto"], (w + 0.05, 0.22, 0.030), g, 0.008, 0.2, 0.003, 0.004, np.array([t, t, t * 1.03]), dentro=0.15)
        x += w


# la testa che chiude le tavole del colmo: lunga 0,58, guarda in fuori. Un cavallo di mare, non una copia della tavola
TESTA = [(0.00, -0.115), (0.10, -0.125), (0.20, -0.105), (0.27, -0.125), (0.33, -0.190), (0.40, -0.265), (0.455, -0.275), (0.47, -0.235), (0.445, -0.205), (0.475, -0.190), (0.515, -0.205),
         (0.540, -0.165), (0.525, -0.105), (0.500, -0.040), (0.535, 0.045), (0.480, 0.030), (0.440, 0.075), (0.385, 0.070), (0.350, 0.110), (0.290, 0.100), (0.245, 0.130), (0.185, 0.112), (0.120, 0.128), (0.0, 0.115)]


def sagoma(c, poligono, spesso, posa, colore, tondo=0.014):
    """Un profilo tagliato in una tavola, con gli orli smussati. Locale: (s, n) il profilo, y da -spesso/2 a spesso/2."""
    q = np.array(poligono, float)
    if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0:
        q = q[::-1]
    e = np.roll(q, -1, 0) - q
    n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    nn = n + np.roll(n, 1, 0)
    nn /= np.maximum(np.linalg.norm(nn, axis=1)[:, None], 0.5)
    dentro, k = q - nn * tondo, len(q)
    anelli = [(dentro, -spesso / 2), (q, -spesso / 2 + tondo), (q, spesso / 2 - tondo), (dentro, spesso / 2)]
    p = np.concatenate([np.stack([a[:, 0], np.full(k, y), a[:, 1]], 1) for a, y in anelli])
    f = np.array([[r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i] for r in range(3) for i in range(k)])
    uv = np.stack([p[:, 2] + p[:, 1], p[:, 0]], 1)
    m = VESTE["trave"]
    c.aggiungi(m, posa(p), f, uv[f], colore, True)
    t = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in dentro]]))
    d = dentro[t]
    e1, e2 = d[:, 1] - d[:, 0], d[:, 2] - d[:, 0]
    gira = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0
    t[gira] = t[gira][:, ::-1]
    for base, tt in ((0, t), (3 * k, t[:, ::-1])):
        c.aggiungi(m, posa(p), tt + base, uv[tt + base], colore, False)


def tavola_intagliata(c, da, a, fuori, segno, taglio=None):
    """La tavola del frontone con la treccia in rilievo; oltre il colmo incrocia la sorella e finisce in una testa."""
    da, a, y = np.asarray(da, float), np.asarray(a, float), -np.asarray(fuori, float)
    lungo = np.linalg.norm(a - da)
    x = (a - da) / lungo
    z = np.cross(x, y)
    alza = 1.0 if z[2] > 0 else -1.0  # n positivo verso l'alto
    avanti = -0.030 if segno > 0 else 0.030  # le due si sovrappongono al colmo
    gira = lambda p: da + p[:, :1] * x + (p[:, 1:2] + avanti) * y + p[:, 2:] * z
    tratti = [(0.0, lungo - 0.02)] if taglio is None else [(0.0, taglio[0]), (taglio[1], lungo - 0.02)]
    for u, v in tratti:
        n = len(c.parti["legno"])
        pv.blocco(c, "legno", (v - u, 0.055, 0.25), lambda p: gira(p + (u, -0.0275, -0.125)), 0.010, 0.3, 0.001, 0.004, GRIGIO * c.a_caso(0.92, 1.05), fibra=0)
        if not orti.LONTANO:
            s = np.arange(u + 0.08, v - 0.06, 0.042)
            for fase in (0.0, math.pi):
                onda = np.sin(s * 2 * math.pi / 0.46 + fase)
                sopra = 0.007 * np.cos(s * 4 * math.pi / 0.46) * (1 if fase else -1)
                pv.filo(c, gira(np.stack([s, -0.029 - sopra, 0.062 * onda], 1)), 0.015, "legno", CHIARO * 0.95, 5)
            for h in (-0.103, 0.103):
                pv.filo(c, gira(np.array([(u + 0.03, -0.028, h), ((u + v) / 2, -0.028, h), (v - 0.03, -0.028, h)])), 0.010, "legno", CHIARO * 0.85, 5)
        sposta(c, n, "legno", VESTE["trave"])
    testa = [(s, n_ * alza) for s, n_ in TESTA]
    sagoma(c, testa, 0.085, lambda p: gira(p + (lungo - 0.05, 0, 0)), np.full(3, 1.02))
    if not orti.LONTANO:
        n = len(c.parti["legno"])
        for lato in (-1, 1):
            o = lambda p, lato=lato: gira(np.stack([p[:, 0] + lungo - 0.05, lato * 0.044 + p[:, 1], p[:, 2] * alza], 1))
            pv.anello(c, np.array([0.395, 0, -0.045]), 0.022, 0.007, o, "legno", CHIARO, 10, 5)
            pv.blocco(c, "legno", (0.026, 0.020, 0.026), lambda p, o=o: o(p + (0.382, -0.010, -0.058)), 0.009, 9, 0, 0, SCURO * 0.5)
            for r in (0.10, 0.17, 0.24):  # la criniera
                t = np.linspace(0, 1, 7)
                pv.filo(c, o(np.stack([r + 0.03 * np.sin(t * 3) + 0.05 * t, 0 * t, 0.105 - 0.13 * t], 1)), 0.009, "legno", CHIARO * 0.9, 5)
            t = np.linspace(0, 1, 8)
            pv.filo(c, o(np.stack([0.33 + 0.16 * t, 0 * t, -0.10 - 0.095 * t + 0.03 * np.sin(t * 3.1)], 1)), 0.007, "legno", SCURO * 0.7, 5)
        sposta(c, n, "legno", VESTE["trave"])


def tetto_sud(c):
    falda(c, "sud")
    colmo_di_lastre(c, (X0 - 0.36, META, COLMO), (X1 + 0.36, META, COLMO), SALE)


def tetto_nord(c):
    falda(c, "nord")


def tavole_dei_fianchi(c):
    """Le tavole intagliate delle due punte; a levante quella di monte si ferma contro il camino."""
    for x, fuori in ((X0 - 0.385, (-1, 0, 0)), (X1 + 0.385, (1, 0, 0))):
        for v in (-1, 1):
            g = lambda s, n: np.array([x, META - v * (META - Y0 + SPORTO - s * SU[0] + n * SU[1]), GRONDA + s * SU[1] + n * SU[0]])
            taglio = None
            if fuori[0] > 0 and v < 0:
                in_s = lambda y: (2 * META - y - Y0 + SPORTO) / SU[0] + 0.12
                taglio = (in_s(CY1) - 0.02, in_s(CY0) + 0.02)
            tavola_intagliata(c, g(-0.12, -0.10), g(FALDA + 0.60, -0.10), fuori, v * fuori[0], taglio)


def camino(c):
    """Contro il muro di levante, sopra il focolare: largo sotto, due spalle, la canna e il cappello aperto ai lati."""
    m = VESTE["camino"]
    def torre(x0, x1, y0, y1, z0, z1, fuori=0.0, sul_tetto=False):
        t = pv.corsi(c, z1 - z0, 0.20, 0.34) + z0
        for i, (a, b) in enumerate(zip(t, t[1:])):  # ogni corso gira gli spigoli dalla parte opposta di quello sotto
            k = 0.27
            giro = [(x0, x1, y0, y0 + k), (x0, x1, y1 - k, y1), (x0, x0 + k, y0 + k, y1 - k), (x1 - k, x1, y0 + k, y1 - k)] if i % 2 else \
                   [(x0 + k, x1 - k, y0, y0 + k), (x0 + k, x1 - k, y1 - k, y1), (x0, x0 + k, y0, y1), (x1 - k, x1, y0, y1)]
            for u0, u1, v0, v1 in giro:
                largo = max(u1 - u0, v1 - v0)
                n = max(1, round(largo / c.a_caso(0.36, 0.60)))
                tagli = np.linspace(0, 1, n + 1)
                tagli[1:-1] += c.caso.uniform(-0.12, 0.12, n - 1) / n
                for p, q in zip(tagli, tagli[1:]):
                    lx, ly = (u0 + (u1 - u0) * p, v0) if u1 - u0 >= v1 - v0 else (u0, v0 + (v1 - v0) * p)
                    mx, my = ((u1 - u0) * (q - p), v1 - v0) if u1 - u0 >= v1 - v0 else (u1 - u0, (v1 - v0) * (q - p))
                    e = c.a_caso(-0.010, 0.022) + fuori
                    fumo = 1 - 0.45 * np.clip((b - CIMA + 1.0) / 1.0, 0, 1)
                    pv.blocco(c, m, (mx - 0.014 + 2 * e, my - 0.014 + 2 * e, b - a - 0.014), (lx + 0.007 - e, ly + 0.007 - e, a + 0.007), 0.034, 0.20, 0.005, 0.016,
                              pv.tinta_pietra(c, 1.0) * fumo, dentro=0.33, muschio=0.12 * c.a_caso(0, 1))
        q = np.array([(x0 + .05, y0 + .05), (x1 - .05, y0 + .05), (x1 - .05, y1 - .05), (x0 + .05, y1 - .05)])
        giu = np.maximum(z0, tetto_a(q[:, 1]) + 0.01) if sul_tetto else np.full(4, z0)  # sotto il tetto c'e' la sala
        p = np.concatenate([np.c_[q, giu], np.c_[q, np.full(4, z1 - 0.02)]])
        f = np.array([[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]])
        c.aggiungi(m, p, f, np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (5, 1, 1)), (0.20, 0.18, 0.16), False)  # il nucleo: nelle giunte non si vede il cielo
    dentro = X1 - 0.10
    torre(dentro, CX, CY0 - 0.50, CY1 + 0.40, Z - 0.12, Z + 3.30)
    for i in range(3):  # le spalle salgono a gradoni
        torre(dentro, CX - 0.01 * i, CY0 - 0.50 + 0.16 * (i + 1), CY1 + 0.40 - 0.13 * (i + 1), Z + 3.30 + 0.26 * i, Z + 3.56 + 0.26 * i)
    torre(dentro, CX, CY0, CY1, Z + 4.08, GRONDA + 0.6)
    torre(X1 - 0.88, CX, CY0, CY1, GRONDA + 0.6, CIMA - 0.62, sul_tetto=True)
    pv.blocco(c, m, (CX - X1 + 0.05, CY1 - CY0 - 0.1, COLMO - GRONDA - 0.5), (X1 - 0.10, CY0 + 0.05, GRONDA + 0.6), 0.01, 0.5, 0, 0, (0.20, 0.18, 0.16))  # il nucleo della canna fuori dal muro
    torre(X1 - 0.88, CX, CY0, CY1, CIMA - 0.62, CIMA - 0.36, 0.06)
    x0, x1, y0, y1 = X1 - 0.88, CX, CY0, CY1
    c.aggiungi(m, [(x0, y0, CIMA - .35), (x1, y0, CIMA - .35), (x1, y1, CIMA - .35), (x0, y1, CIMA - .35)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], (0.05, 0.045, 0.04), False)
    for x in (x0 + 0.02, x1 - 0.27):
        for y in (y0 + 0.02, (y0 + y1) / 2 - 0.125, y1 - 0.27):
            pv.blocco(c, m, (0.25, 0.25, 0.27), (x, y, CIMA - 0.365), 0.03, 0.16, 0.004, 0.012, pv.tinta_pietra(c, 0.8), dentro=0.3)
    for y, l in ((y0 - 0.08, 0.90), (y0 + 0.825, y1 - y0 - 0.745)):
        pv.blocco(c, m, (x1 - x0 + 0.16, l, 0.13), (x0 - 0.08, y, CIMA - 0.105), 0.035, 0.18, 0.005, 0.014, pv.tinta_pietra(c, 0.9), dentro=0.2, muschio=0.2)


# ---------------------------------------------------------------- pergola

PALI = [(x, y) for x in (2.4, 6.0, 9.6) for y in (49.8, 51.2)]
SOPRA = 25.60  # sotto i legni Wren passa a testa alta


def tondo(c, punti_, raggio, colore=BOSCO, materiale="pergola", k=12, mosso=0.05):
    """Un tronchetto scortecciato. `raggio`: uno, o uno per punto."""
    p = np.asarray(punti_, float)
    r = np.broadcast_to(raggio, (len(p),)) * (1 + mosso * np.sin(np.arange(len(p)) * 1.7 + c.a_caso(0, 6)))
    k = 6 if orti.LONTANO else k
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t, (0.31, 0.95, 0.05))
    u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(t, u)
    b = np.linspace(0, 2 * math.pi, k, endpoint=False)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    nodi = 1 + mosso * 0.8 * np.sin(b[None] * 3 + s[:, None] * 2.3)
    q = (p[:, None] + (r[:, None] * nodi)[..., None] * (np.cos(b)[None, :, None] * u[:, None] + np.sin(b)[None, :, None] * v[:, None])).reshape(-1, 3)
    giro = 2 * math.pi * float(r.mean())
    f = np.array([[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(len(p) - 1) for j in range(k)])
    uv = np.array([[(j / k * giro, s[i]), ((j + 1) / k * giro, s[i]), ((j + 1) / k * giro, s[i + 1]), (j / k * giro, s[i + 1])] for i in range(len(p) - 1) for j in range(k)])
    m, tinta = VESTE[materiale], np.asarray(colore) * c.a_caso(0.80, 1.06)
    c.aggiungi(m, q, f, uv + c.caso.random(2), tinta)
    for i, gira in ((0, 1), (len(p) - 1, -1)):  # le teste segate
        testa = np.r_[p[i:i + 1], q[i * k:(i + 1) * k]]
        g = np.array([[0, 1 + (j + 1) % k, 1 + j][::gira] for j in range(k)])
        c.aggiungi(m, testa, g, np.stack([testa[:, 0] + testa[:, 1], testa[:, 2] + testa[:, 1]], 1)[g] * 0.4, tinta * 0.9, False)


def asta(c, da, a, raggio, n=9, storto=0.012, **k):
    t = np.linspace(0, 1, 3 if orti.LONTANO else n)
    p = np.asarray(da, float) + t[:, None] * (np.asarray(a, float) - np.asarray(da, float))
    p[1:-1] += c.caso.normal(0, storto, (len(t) - 2, 3))
    tondo(c, p, raggio, **k)


def pergola(c):
    """Sei pali, due correnti, traverse e pertiche: legno di bosco, legato con la corda."""
    for x, y in PALI:
        sasso = pv.tinta_pietra(c, 0.95)
        pv.blocco(c, VESTE["cantone"], (0.34, 0.34, 0.14), (x - 0.17, y - 0.17, Z - 0.06), 0.04, 0.12, 0.005, 0.012, sasso, dentro=0.25)
        asta(c, (x, y, Z + 0.07), (x, y, SOPRA + 0.02), 0.088, 11, 0.006, mosso=0.06)
        for v in (-1, 1):  # le saette lungo il corrente, sopra la testa di chi passa
            if 2.2 < x + v * 0.62 < 9.8:
                asta(c, (x + v * 0.06, y, SOPRA - 0.62), (x + v * 0.60, y, SOPRA + 0.03), 0.045, 6, 0.006)
        orti.lega(c, (x, y, SOPRA - 0.01), (0, 0, 1), 0.094, 4, 0.009)
    for y in (49.8, 51.2):
        asta(c, (1.72, y, SOPRA + 0.085), (10.35, y, SOPRA + 0.085), 0.075, 19, 0.012, mosso=0.07)
    for x in np.linspace(1.95, 10.1, 10):
        x += c.a_caso(-0.07, 0.07)
        asta(c, (x, 49.22 + c.a_caso(-0.08, 0.08), SOPRA + 0.20), (x + c.a_caso(-0.05, 0.05), 51.86 + c.a_caso(-0.08, 0.08), SOPRA + 0.20), c.a_caso(0.040, 0.055), 9, 0.010)
    for y in (49.35, 49.95, 50.5, 51.05, 51.7):
        for a, b in ((1.7, 6.3), (5.8, 10.3)):
            asta(c, (a, y + c.a_caso(-0.05, 0.05), SOPRA + 0.268), (b, y + c.a_caso(-0.05, 0.05), SOPRA + 0.268), 0.026, 9, 0.012)


def tralci(seme=77):
    """Da dove a dove va la vite: i ceppi salgono a tre pali, i tralci si allargano sopra, qualcuno pende fuori."""
    caso = np.random.default_rng(seme)
    ceppi, rami = [], []
    for x, y in ((2.4, 51.2), (6.0, 49.8), (9.6, 51.2)):
        t = np.linspace(0, 1, 26)
        a = t * 7.0 + caso.uniform(0, 6)
        r = 0.118 + 0.05 * (1 - t)
        p = np.stack([x + np.cos(a) * r, y + np.sin(a) * r, Z - 0.05 + t * (SOPRA + 0.33 - Z)], 1)
        ceppi.append((p, 0.050 * (1 - 0.45 * t)))
        for k in range(5):
            d = np.array([caso.uniform(-1, 1), (50.5 - y) * caso.uniform(0.2, 1.2)])
            d /= np.linalg.norm(d)
            q, v = p[-1].copy(), np.r_[d, 0.0]
            linea = [q.copy()]
            for _ in range(int(caso.uniform(11, 19))):
                v[:2] += caso.normal(0, 0.28, 2)
                v[:2] /= np.linalg.norm(v[:2])
                q = q + v * 0.24
                q[2] = SOPRA + 0.33 + 0.05 * math.sin(len(linea) * 0.9 + k)
                if not (1.55 < q[0] < 10.5 and 49.1 < q[1] < 52.0):
                    break
                linea.append(q.copy())
            if len(linea) > 3:
                rami.append(np.array(linea))
    pendenti = []
    for _ in range(26):  # fuori dal filo dei pali e mai sulla strada del ponte sotto i due metri e dieci
        lato = caso.integers(3)
        x, y = ((caso.uniform(1.8, 10.2), 49.25), (1.70, caso.uniform(49.3, 51.0)), (10.3, caso.uniform(49.3, 51.7)))[lato]
        n = int(caso.uniform(3, 8))
        pendenti.append(np.array([(x + 0.03 * math.sin(i), y + 0.03 * math.cos(i * 1.3), SOPRA + 0.28 - 0.11 * i) for i in range(n)]))
    return ceppi, rami, pendenti, caso


def foglia(c, dove, dir_, su, grande, quale, tinta, mossa, eta):
    """Una foglia piegata lungo la nervatura. `dir_`: dal picciolo alla punta; `su`: la pagina di sopra."""
    x = np.asarray(dir_, float) / np.linalg.norm(dir_)
    y = np.cross(su, x)
    y /= np.linalg.norm(y)
    n = np.cross(x, y)
    righe = (0.0, 1.0) if orti.LONTANO else (0.0, 0.5, 1.0)
    colonne = (-0.5, 0.0, 0.5)
    g = np.array([(r, k) for r in righe for k in colonne])
    piega, cade = c.a_caso(0.10, 0.32), c.a_caso(0.05, 0.32)
    p = np.asarray(dove) + grande * (g[:, :1] * x + g[:, 1:] * y + (np.abs(g[:, 1:]) * piega - g[:, :1] ** 2 * cade) * n)
    f = np.array([[i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1] for i in range(len(righe) - 1) for j in range(2)])
    q = np.stack([quale % 2 * 0.5 + 0.25 + g[:, 1] * 0.49, 1 - (quale // 2 * 0.5 + 0.495 - g[:, 0] * 0.49)], 1)
    c.aggiungi(VESTE["foglia"], p, f, q[f], np.stack([np.full(len(g), tinta), 0.25 * mossa + 0.75 * mossa * g[:, 0], np.full(len(g), eta)], 1))


def vite(c):
    ceppi, rami, pendenti, caso = tralci()
    for p, r in ceppi:  # due fusti attorcigliati: la corteccia della vite è a strisce
        tondo(c, p, r, np.array([1.0, 0.94, 0.88]), "ceppo", 9, 0.16)
        q = p[2:-2] + np.stack([0.045 * np.cos(np.arange(len(p) - 4) * 0.9), 0.045 * np.sin(np.arange(len(p) - 4) * 0.9), 0 * p[2:-2, 2]], 1)
        tondo(c, q, r[2:-2] * 0.55, np.array([0.94, 0.90, 0.86]), "ceppo", 7, 0.16)
    for p in rami:
        tondo(c, p, np.linspace(0.021, 0.007, len(p)), np.array([1.1, 1.0, 0.86]), "ceppo", 6, 0.05)
    for p in pendenti:
        tondo(c, p, np.linspace(0.008, 0.004, len(p)), np.array([0.95, 1.15, 0.65]), "ceppo", 5, 0.05)
    quante, grande = (1300, 1.55) if orti.LONTANO else (4300, 1.0)
    punti_ = np.concatenate(rami)
    fatte = 0
    while fatte < quante:
        if caso.random() < 0.55:  # lungo i tralci
            q = punti_[caso.integers(len(punti_))] + caso.normal(0, (0.20, 0.20, 0.0))
        else:
            q = np.array([caso.uniform(1.6, 10.45), caso.uniform(49.1, 52.0), SOPRA + 0.33])
        if not (1.5 < q[0] < 10.6 and 49.0 < q[1] < 52.1) or pv.onda(q[None], 91, 1.5)[0] + 0.35 * pv.onda(q[None], 92, 0.5)[0] < -0.52:
            continue  # i buchi da cui entra il sole sui tavoli
        bordo = min(q[0] - 1.5, 10.6 - q[0], q[1] - 49.0, 52.1 - q[1])
        gobba = 0.5 + 0.5 * pv.onda(q[None], 93, 1.9)[0]  # la vite fa dei cuscini, non una stuoia
        q[2] += caso.uniform(-0.08, 0.24 + 0.30 * gobba) * (0.45 + 0.55 * min(bordo / 0.5, 1)) - 0.20 * max(0.0, 1 - bordo / 0.25)
        a = caso.uniform(0, 2 * math.pi)
        d = np.array([math.cos(a), math.sin(a), caso.uniform(-0.75, 0.15)])
        su = np.array([caso.normal(0, 0.38), caso.normal(0, 0.38) - 0.15, 1.0])
        eta = float(np.clip(caso.normal(0.34, 0.15), 0, 1)) if caso.random() < 0.84 else caso.uniform(0.6, 1.0)
        foglia(c, q, d, su, caso.uniform(0.11, 0.21) * grande, int(caso.integers(4)), caso.uniform(0.24, 0.43), 0.8, eta)
        fatte += 1
    for p in pendenti:
        for q in p[1:]:
            for _ in range(1 if orti.LONTANO else 2):
                a = caso.uniform(0, 2 * math.pi)
                d = np.array([math.cos(a), math.sin(a), -1.1])
                foglia(c, q, d, (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.8), caso.uniform(0.09, 0.16) * grande ** 0.5, int(caso.integers(4)), caso.uniform(0.28, 0.44), 1.0, caso.uniform(0.15, 0.5))


# ---------------------------------------------------------------- tavoli, panche e botti

def asse_piana(c, x0, x1, y0, y1, z0, z1, colore, **k):
    n = len(c.parti["legno"])
    pv.blocco(c, "legno", (x1 - x0, y1 - y0, z1 - z0), (x0, y0, z0), 0.012, k.pop("passo", 0.14), 0.002, 0.005, colore, fibra=0, dentro=0.12)
    sposta(c, n, "legno", VESTE["tavolo"])


def tavolo(c, x0, seme):
    """Un tavolo da osteria di assi grosse su due cavalletti, e le sue due panche. Le misure sono quelle del grigio."""
    x1, y0, y1 = x0 + 2.0, 50.2, 51.0
    t = y0 + np.r_[0, np.cumsum(c.caso.uniform(0.8, 1.2, 4))] / 1.0
    t = y0 + (t - y0) / (t[-1] - y0) * (y1 - y0)
    vecchio = CHIARO * 0.92
    for a, b in zip(t, t[1:]):
        u, v = x0 + c.a_caso(0, 0.03), x1 - c.a_caso(0, 0.03)
        asse_piana(c, u, v, a + 0.003, b - 0.003, Z + 0.735 - c.a_caso(0, 0.004), Z + 0.80 - c.a_caso(0, 0.003), vecchio * c.a_caso(0.80, 1.08), passo=0.12)
    L = lambda a, b, l, h, su=(0, 0, 1): legno(c, a, b, l, h, CHIARO * 0.72, su, "tavolo", tondo=0.012, passo=0.2)
    for x in (x0 + 0.30, x1 - 0.30):
        L((x, y0 + 0.05, Z + 0.69), (x, y1 - 0.05, Z + 0.69), 0.10, 0.09)
        L((x, y0 + 0.08, Z + 0.05), (x, y1 - 0.08, Z + 0.05), 0.10, 0.10)
        for v in (-1, 1):
            L((x, 50.6 + v * 0.27, Z + 0.06), (x, 50.6 + v * 0.17, Z + 0.68), 0.085, 0.10, (1, 0, 0))
    L((x0 + 0.16, 50.6, Z + 0.30), (x1 - 0.16, 50.6, Z + 0.30), 0.05, 0.11)
    for p0, p1 in ((49.90, 50.15), (51.07, 51.33)):  # fra i pali e il tavolo: fuori resta la strada del ponte
        asse_piana(c, x0 + 0.08, x1 - 0.08, p0, p1, Z + 0.395, Z + 0.45, vecchio * c.a_caso(0.82, 1.02), passo=0.12)
        m = (p0 + p1) / 2
        for x in (x0 + 0.34, x1 - 0.34):
            for v in (-1, 1):
                L((x - 0.02, m + v * 0.105, Z + 0.01), (x, m + v * 0.05, Z + 0.40), 0.055, 0.06, (1, 0, 0))
        L((x0 + 0.34, m, Z + 0.17), (x1 - 0.34, m, Z + 0.17), 0.035, 0.06)
    apparecchia(c, x0, seme)


def apparecchia(c, x0, seme):
    """Poche cose, diverse sui due tavoli: chi c'era si è appena alzato."""
    def coccio(x, y, k, colore, prof):
        pv.tornito(c, [(r * k, z * k) for r, z in prof], lambda p: p + (x0 + x, y, Z + 0.797), "legno" if colore is LEGNO else "arenaria", colore, 18)
    LEGNO = CHIARO * 0.8
    brocca = [(0.0, 0.0), (0.052, 0.0), (0.082, 0.05), (0.088, 0.10), (0.070, 0.155), (0.042, 0.19), (0.040, 0.215), (0.050, 0.24), (0.042, 0.238), (0.034, 0.21), (0.0, 0.16)]
    boccale = [(0.0, 0.0), (0.040, 0.0), (0.043, 0.01), (0.039, 0.05), (0.042, 0.105), (0.036, 0.105), (0.034, 0.03), (0.0, 0.025)]
    ciotola = [(0.0, 0.0), (0.035, 0.0), (0.040, 0.012), (0.085, 0.05), (0.092, 0.062), (0.084, 0.060), (0.045, 0.02), (0.0, 0.015)]
    if seme:
        coccio(0.62, 50.52, 1.0, np.array([0.62, 0.40, 0.28]), brocca)
        coccio(0.86, 50.36, 1.0, LEGNO, boccale)
        coccio(1.18, 50.78, 1.0, LEGNO, boccale)
        coccio(1.46, 50.44, 1.0, LEGNO, ciotola)
    else:
        coccio(1.30, 50.66, 1.12, np.array([0.50, 0.46, 0.38]), brocca)
        coccio(0.52, 50.80, 1.15, np.array([0.58, 0.42, 0.30]), ciotola)
        coccio(1.02, 50.40, 1.0, LEGNO, boccale)


def botti(c):
    """Due botti in piedi dove le ha il grigio, una coperta e una aperta con l'acqua piovana; non sono gemelle."""
    n = len(c.parti["legno"])
    for x, r, h, doghe, coperta in ((11.77, 0.355, 1.0, 19, True), (12.62, 0.33, 0.93, 17, False)):
        pv.botte(c, lambda p, x=x: p + (x, 54.53, Z + 0.015), r, h, doghe, coperta)
    a = np.linspace(0, 2 * math.pi, 20, endpoint=False)
    q = np.stack([12.62 + 0.29 * np.cos(a), 54.53 + 0.29 * np.sin(a), np.full(20, Z + 0.76)], 1)
    c.aggiungi("ferro", np.r_[[(12.62, 54.53, Z + 0.76)], q], [[0, 1 + i, 1 + (i + 1) % 20] for i in range(20)], np.zeros((20, 3, 2)), (0.05, 0.06, 0.06), False)
    sposta(c, n, "legno", VESTE["botte"])


def lastre(c):
    """Il lastricato sotto la pergola: l'erba gli cresce in mezzo."""
    verde = lambda x, y: 0.22 + 0.25 * (abs(y - 50.6) > 0.85)
    pv.lastricato(c, 1.55, 10.5, 49.42, 51.72, Z + 0.034, chiara=0.98, muschio=verde, riga=(0.38, 0.62), pezzo=(0.42, 0.95))


LAVORI = {"MuroSud": muro_sud, "MuroOvest": lambda c: muro_a_punta(c, "ovest"), "MuroNord": muro_nord, "MuroEst": lambda c: muro_a_punta(c, "est"),
          "Portale": portale, "FinestreSud": lambda c: finestre(c, "sud"), "FinestreOvest": lambda c: finestre(c, "ovest"), "Frontone": frontone,
          "TettoSud": tetto_sud, "TettoNord": tetto_nord, "TavoleFianchi": tavole_dei_fianchi, "Camino": camino, "Pergola": pergola, "Vite": vite,
          "Tavolo0": lambda c: tavolo(c, 3.2, 0), "Tavolo1": lambda c: tavolo(c, 6.4, 1), "BottiFuori": botti, "Lastre": lastre}


def fuori_dalla_stanza(c):
    """Travi del frontone e pietre della canna entravano nella sala, sotto le assi del tetto e nella punta di levante. I punti che ci cadono
    dentro tornano nello spessore del tetto o del muro; le facce tutte dentro si tolgono. Da fuori non cambia niente."""
    a, b, y0, y1, filo = X0 + 0.47, X1 - 0.40, Y0 + 0.5, Y1 - 0.5, 0.008  # la stanza di locanda_interno.py: `filo` e' sopra le sue assi
    tolte = 0
    for parti in c.parti.values():
        for k, (p, f, uv, col, liscio) in enumerate(parti):
            dietro = p[:, 1] > META
            y = np.where(dietro, 2 * META - p[:, 1], p[:, 1])
            giu = (y - y0) * SU[1] - (p[:, 2] - tetto_a(y0)) * SU[0] - filo
            dentro = (giu > 0) & (p[:, 0] > a) & (p[:, 0] < b) & (p[:, 1] > y0) & (p[:, 1] < y1) & (p[:, 2] > Z)
            if not dentro.any():
                continue
            via = dentro[f].all(1)
            tolte += int(via.sum())
            p = p.copy()
            su = dentro & (giu <= 0).any()  # un pezzo che buca il tetto si accorcia; uno tutto sotto si stringe contro il muro
            di_qua = dentro & ~su
            p[su, 2] += giu[su] * SU[0]
            p[su, 1] -= giu[su] * SU[1] * np.where(dietro[su], -1, 1)
            p[di_qua, 0] = b
            parti[k] = (p, f[~via], uv[~via], col, liscio)
    return tolte


def costruisci(solo=()):
    conti, far = {}, {}
    for prefisso in ("", "Lontano_"):
        orti.LONTANO = bool(prefisso)
        if prefisso:
            gr.alla_buona()
        for i, (nome, fai) in enumerate(LAVORI.items()):
            if solo and nome not in solo:
                continue
            c = pv.Cantiere(4100 + i)
            fai(c)
            if nome in ("Frontone", "Camino") and (tolte := fuori_dalla_stanza(c)):  # le ante aperte del portale in sala ci devono entrare
                print(prefisso + nome, "facce tolte dalla stanza:", tolte)
            o = c.finisci(prefisso + nome)
            conti[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
            if not prefisso:
                far[nome] = float(math.ceil(14 + max(o.dimensions) / 2))
    gr.alla_buona(vero=True)
    orti.LONTANO = False
    print(conti, "vicino", sum(v for k, v in conti.items() if not k.startswith("L")) + conti.get("Lastre", 0), "lontano", sum(v for k, v in conti.items() if k.startswith("Lontano")))
    print("far_from", json.dumps(far))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci(sys.argv[2:])
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "locanda_fuori.glb"), **orti.FILE)
