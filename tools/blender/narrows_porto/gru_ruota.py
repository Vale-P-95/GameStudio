"""La gru a ruota della banchina: si gira la manovella per alzare il carico, si spinge il timone per girare la gru.

    python3 gru_ruota.py USCITA.glb

Come si regge: basamento tondo di pietra, un perno di ferro murato al centro, quattro rulli di quercia sotto le soglie, su un anello di
ferro. Casa, ruota e braccio girano insieme. La ruota pesante sta dietro il braccio e fa da contrappeso.
Chi la muove: una persona in piedi sul basamento, a ovest, con le mani sulla manovella. Il pignone della manovella (24 denti)
morde da dentro i 96 pioli della ruota grande: quattro giri di braccia per uno della ruota, che porta la fune sul suo asse.
Con 28 cm di braccio e 19 di tamburo la forza cresce sei volte: una cesta da 60 kg pesa alle mani come dieci. La ruota di
arresto e il suo nottolino, fuori dal ritto, reggono il carico quando le mani lasciano. Nella ruota non si entra: è stretta,
fasciata di tavole, e il corrente e il ritto della manovella le stanno davanti.
Dove passa la fune: esce da sotto il tamburo, sale dritta fra i due ritti dell'albero e fra le due saette, passa sulla
puleggia appesa in punta e scende al gancio. Così, spingendo la manovella in avanti dall'alto, il carico sale.
Dove cade il carico: in riposo la punta sta 3 m fuori dalla banchina, dove con l'acqua alta accostano le barche e con
la bassa restano in secca sulla sabbia; girata di `GIRO` gradi è sopra il tavolato di posa, sulla banchina.

Misure in metri. Le parti che si muovono nascono attorno al loro perno: `harbour_crane.gd` le muove, e legge i
perni da `CRANE` qui sotto (`python3 gru_ruota.py --perni`).
"""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
import pezzi_veri as pv  # noqa: E402
import pianta  # noqa: E402
from pezzi_veri import BRUNO, GRIGIO, Cantiere, corsi, onda  # noqa: E402

CX, CY, RAGGIO, CIMA = pianta.GRU
SUOLO = pianta.BANCHINA
GIRO = 68.0

# la casa, attorno al centro del basamento; x verso est, y verso la montagna, z dalla cima del basamento
OVEST, EST, FONDO = -1.2, 0.75, 1.5
RITTO = 0.26
SOGLIA_GIU, SOGLIA_SU = 0.22, 0.46
ASSE = np.array([-0.53, 0.0, 2.5])  # mezzeria della ruota
RUOTA, LARGA = 2.2, 0.46
# la manovella: pioli sulla faccia ovest della ruota, e un pignone che li morde da dentro
PIOLI, DENTI, R_PIOLI = 96, 24, 2.03
R_PIGNONE = R_PIOLI * DENTI / PIOLI
MANI = 1.0  # altezza dell'albero della manovella sul basamento
X_PIGNONE = ASSE[0] - LARGA / 2 - 0.085
MANOVELLA = np.array([OVEST, -math.sqrt((R_PIOLI - R_PIGNONE) ** 2 - (ASSE[2] - MANI) ** 2), MANI])
BRACCIO, PRESA = 0.25, (-0.26, -0.62)  # quanto gira larga, e da dove a dove va l'impugnatura (x dal ritto)
ARRESTO, SCATTI, SCATTO = 0.165, 12, 0.030  # la ruota di arresto: raggio, denti, altezza di un dente
X_ARRESTO = -0.165
NOTTOLINO = np.array([OVEST + X_ARRESTO, MANOVELLA[1] + 0.205, MANI + 0.215])
FUNE, SPESSA = 0.35, 0.019  # il piano della fune, e quanto è grossa
TAMBURO = 0.17
CAPO = (0.655, 0.0)  # dove il primo giro lascia la coda: x dalla mezzeria della ruota, e angolo dall'alto verso il braccio (rad)
MEZZO_VARCO = 0.20  # dalla fune ai due ritti dell'albero: fra loro il cavo si sposta di lato mentre si avvolge
ALBERO = -1.92
GRONDA, COLMO, SPORTO, LUNGO = 4.98, 6.12, 0.42, 2.12
MEZZO = (OVEST + EST) / 2
PIEDE, PUNTA = np.array([FUNE, ALBERO - 0.05, 4.42]), np.array([FUNE, -6.95, 6.32])
PULEGGIA = np.array([FUNE, -6.5, 5.46])
GOLA = 0.15  # raggio della puleggia dove corre la fune
TIMONE = (np.array([FUNE, 1.40, 0.60]), np.array([FUNE, 3.62, -0.34]))
CESTA_R, CESTA_H, BRIGLIA = 0.50, 0.56, 0.70
GANCIO = 0.34  # dalla fine della fune all'anello della briglia

QUERCIA = BRUNO * 0.75 + GRIGIO * 0.56
FERRO = np.array([0.24, 0.215, 0.195])
CANAPA = np.array([0.50, 0.35, 0.21])  # anni di sale e di mani: bruna, non bionda
VIMINI = np.array([0.55, 0.36, 0.20])
CALDO = np.array([1.06, 0.96, 0.84])  # la pietra della tavola tira al miele

CRANE = dict(centre=[CX, CY, CIMA], axle=ASSE.tolist(), sheave=PULEGGIA.tolist(), crank=MANOVELLA.tolist(), gear=PIOLI / DENTI, arm=BRACCIO, grip=(sum(PRESA) / 2), teeth=SCATTI, pawl=NOTTOLINO.tolist(), drum=TAMBURO + SPESSA,
             groove=GOLA + SPESSA, tail=list(CAPO), load=GANCIO + BRIGLIA + CESTA_H, quay=SUOLO, turn=GIRO, pole=[TIMONE[0].tolist(), TIMONE[1].tolist()])


def legno(da, a, largo, alto, c, tinta=1.0, **k):
    pv.trave(c, da, a, largo, alto, QUERCIA * tinta * c.a_caso(0.93, 1.07), **{"tondo": 0.012, "passo": 0.45, "storta": 0.004, **k})


def borchia(c, dove, verso, raggio=0.022):
    """La testa ribattuta di un chiodo o di una spina di ferro, rivolta verso `verso`."""
    n = np.asarray(verso, float)
    u = np.cross(n, (0.31, 0.2, 0.93))
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    base = np.stack([u, v, n])
    pv.tornito(c, [(raggio, -0.004), (raggio * 0.95, raggio * 0.3), (raggio * 0.5, raggio * 0.62), (0.0, raggio * 0.7)],
               lambda p: p @ base + np.asarray(dove, float), "ferro", FERRO * c.a_caso(0.8, 1.15), 7)


def lungo_x(centro):
    """Porta un tornito in piedi (asse z) sull'asse della ruota (x)."""
    return lambda p: np.stack([p[:, 2], p[:, 1], -p[:, 0]], 1) + np.asarray(centro, float)


def arco_ruota(c, x, r0, r1, spesso, a0, a1, materiale="legno", colore=None, passo=0.22, **k):
    """Un quarto di cerchione, squadrato: x è la faccia verso ovest."""
    medio, lungo = (r0 + r1) / 2, (a1 - a0) * (r0 + r1) / 2

    def porta(p):
        a, r = a0 + p[:, 0] / medio, r0 + p[:, 2]
        return np.stack([x + p[:, 1], np.sin(a) * r, -np.cos(a) * r], 1)

    pv.blocco(c, materiale, (lungo, spesso, r1 - r0), porta, k.pop("tondo", 0.010), passo, 0.001, 0.003,
              QUERCIA * c.a_caso(0.9, 1.1) if colore is None else colore, fibra=0, **k)


# ---------------------------------------------------------------- basamento, fermo

def tinta_pietra(c, chiara=1.0):
    return pv.tinta_pietra(c, chiara) * CALDO


def prisma(c, sotto, sopra):
    """Il corpo di un'ombra: due contorni con gli stessi punti, in senso antiorario visti dall'alto, e i fianchi fra loro."""
    p, n = np.r_[np.asarray(sotto, float), np.asarray(sopra, float)], len(sotto)
    for f in ([[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], [[n, n + i, n + i + 1] for i in range(1, n - 1)], [[0, i + 1, i] for i in range(1, n - 1)]):
        c.aggiungi("ombra", p, f, np.zeros((len(f), len(f[0]), 2)), (1, 1, 1), False)


def cassone(c, x0, x1, y0, y1, z0, z1):
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    prisma(c, [(*a, z0) for a in q], [(*a, z1) for a in q])


def giro(raggio, z):
    """Un muro avvolto in tondo: x corre sulla circonferenza, da sud verso est."""
    def posa(p):
        a, r = p[:, 0] / raggio, raggio - p[:, 1]
        return np.stack([CX + np.sin(a) * r, CY - np.cos(a) * r, z + p[:, 2]], 1)
    return posa


def corona(c, r0, r1, quante, alto, muschio, sfasa=0.0):
    """Un anello di lastre a cuneo, con la cima a filo del piano."""
    a = np.linspace(0, 2 * math.pi, quante + 1) + sfasa
    a[1:-1] += c.caso.uniform(-0.10, 0.10, quante - 1) * (2 * math.pi / quante)
    for a0, a1 in zip(a[:-1], a[1:]):
        giu = c.a_caso(0.0, 0.006)

        def porta(p, a0=a0, a1=a1, giu=giu):
            r = r1 - 0.012 - p[:, 1]
            g = a0 + 0.006 / r + p[:, 0] / largo * (a1 - a0 - 0.012 / r)
            return np.stack([CX + np.sin(g) * r, CY - np.cos(g) * r, CIMA - alto - giu + p[:, 2]], 1)

        largo = (a1 - a0) * r1
        pv.blocco(c, "pietra", (largo, r1 - r0 - 0.012, alto), porta, 0.026, 0.24, 0.003, 0.006, tinta_pietra(c, 0.98), senza=((2, 0),),
                  dentro=0.32, muschio=muschio * c.a_caso(0, 1))


def basamento(c):
    copri = 0.19
    umido = lambda z: 1 - 0.30 * math.exp(-z / 0.22)
    pv.muro(c, 2 * math.pi * RAGGIO, CIMA - SUOLO - copri, giro(RAGGIO, SUOLO), pezzo=(0.34, 0.74), corso=(0.25, 0.36), passo=0.2, sporco=0.2,
            tono=umido, tondo=0.036, sporge=0.022, muschio=lambda z: 0.55 * math.exp(-z / 0.35) + 0.12)
    corona(c, RAGGIO - 0.52, RAGGIO + 0.035, 24, copri, 0.35)
    corona(c, 1.42, RAGGIO - 0.52, 15, 0.12, 0.22, 0.13)
    corona(c, 0.50, 1.42, 9, 0.12, 0.15, 0.31)
    a = np.linspace(0, 2 * math.pi, 41)[:-1]
    letto = np.stack([CX + np.cos(a) * (RAGGIO - 0.05), CY + np.sin(a) * (RAGGIO - 0.05), np.full(40, CIMA - 0.016)], 1)
    letto = np.r_[letto, [(CX, CY, CIMA - 0.016)]]
    f = np.array([[i, (i + 1) % 40, 40] for i in range(40)])
    c.aggiungi("pietra", letto, f, letto[f][:, :, :2], (0.34, 0.31, 0.26), False)
    centro = lambda p: p + (CX, CY, CIMA)
    # la pietra del perno, il perno murato col piombo, e l'anello di ferro dove corrono i rulli
    pv.tornito(c, [(0.49, -0.06), (0.48, 0.045), (0.44, 0.07), (0.16, 0.075)], centro, "pietra", (0.92, 0.88, 0.82), 20)
    pv.tornito(c, [(0.17, 0.074), (0.15, 0.085), (0.075, 0.086)], centro, "ferro", (0.42, 0.42, 0.43), 16)
    pv.tornito(c, [(0.072, 0.08), (0.070, 0.30), (0.0, 0.31)], centro, "ferro", FERRO * 1.2, 14)
    for i in range(12):  # la via dei rulli: dodici piastre battute, con un filo di vuoto fra l'una e l'altra
        da, arco = (i + c.a_caso(-0.06, 0.06)) * math.pi / 6, math.pi / 6 - 0.006

        def piastra(p, da=da, arco=arco, giu=c.a_caso(0, 0.004)):
            a, r = da + p[:, 0] / 1.7 * (arco / (math.pi / 6)), 1.60 + p[:, 1]
            return centro(np.stack([np.cos(a) * r, np.sin(a) * r, p[:, 2] - 0.008 - giu], 1))
        pv.blocco(c, "ferro", (1.7 * math.pi / 6, 0.20, 0.022), piastra, 0.005, 0.12, 0.0008, 0.002, FERRO * c.a_caso(1.0, 1.35))
        for a in (da + 0.045, da + math.pi / 6 - 0.050):
            for r in (1.635, 1.765):
                borchia(c, centro(np.array([math.cos(a) * r, math.sin(a) * r, 0.012])), (0, 0, 1), 0.013)

    # i gradini: ogni corso corre sotto quello sopra, fin dentro il basamento
    x, y, z, _, largo, n, alto, pedata = pianta.SCALE["Gradini della gru"]
    for k in range(n):
        x0, h = x + k * pedata, alto / n
        fine = CX - math.sqrt(RAGGIO**2 - (largo / 2) ** 2) + 0.10
        s, taglio = x0, c.a_caso(-0.14, 0.14)
        while s < fine - 0.02:
            e = s + c.a_caso(0.50, 0.85)
            e = fine if fine - e < 0.3 else e
            for y0, y1 in ((y - largo / 2, y + taglio), (y + taglio, y + largo / 2)):
                usa = lambda p, s=s, y0=y0, k=k: np.stack([s + p[:, 0] - 0.02 * (s == x0), y0 + 0.004 + p[:, 1], z + k * h + p[:, 2] + 0.010
                                                           - 0.010 * np.exp(-((y0 + p[:, 1] - y) / 0.35) ** 2) * (p[:, 2] > h * 0.5)], 1)
                pv.blocco(c, "pietra", (e - s - 0.008, y1 - y0 - 0.008, h - 0.004), usa, 0.022, 0.24, 0.002, 0.004, tinta_pietra(c, 0.96), dentro=0.32,
                          senza=((2, 0),), muschio=0.4 * c.a_caso(0, 1) * (1 - k / n))
            s, taglio = e, c.a_caso(-0.2, 0.2)


def ombra_basamento(c):
    a = np.linspace(0, 2 * math.pi, 33)[:-1]
    tondo = lambda z: np.stack([CX + np.cos(a) * (RAGGIO - 0.04), CY + np.sin(a) * (RAGGIO - 0.04), np.full(32, z)], 1)
    prisma(c, tondo(SUOLO - 0.3), tondo(CIMA - 0.03))
    x, y, z, _, largo, n, alto, pedata = pianta.SCALE["Gradini della gru"]
    for k in range(n):
        cassone(c, x + k * pedata + 0.03, x + n * pedata + 0.3, y - largo / 2 + 0.03, y + largo / 2 - 0.03, z + k * alto / n - 0.05, z + (k + 1) * alto / n - 0.03)


def posa_del_carico(c):
    """Dove la cesta tocca terra: tavole di quercia su tre travetti, consumate al centro, e due ceste vuote accanto."""
    a = math.radians(GIRO)
    x = CX + math.cos(a) * PULEGGIA[0] - math.sin(a) * PULEGGIA[1]
    y = CY + math.sin(a) * PULEGGIA[0] + math.cos(a) * PULEGGIA[1]
    for dx in (-0.55, 0.0, 0.55):
        pv.trave(c, (x + dx, y - 0.72, SUOLO + 0.035), (x + dx, y + 0.72, SUOLO + 0.035), 0.09, 0.06, QUERCIA * 0.7, passo=0.6)
    for i in range(8):
        v = y - 0.63 + i * 0.18
        pv.trave(c, (x - 0.74 + c.a_caso(-0.02, 0.02), v, SUOLO + 0.082), (x + 0.74 + c.a_caso(-0.02, 0.02), v, SUOLO + 0.082), 0.17, 0.034,
                 QUERCIA * c.a_caso(0.85, 1.05) * (1.12 if 1 < i < 6 else 0.95), passo=0.5, tondo=0.007)
        for dx in (-0.55, 0.0, 0.55):
            borchia(c, (x + dx, v + c.a_caso(-0.03, 0.03), SUOLO + 0.099), (0, 0, 1), 0.011)
    return x, y


# ---------------------------------------------------------------- la casa che gira

def tetto(c):
    lati = [(lambda p: np.stack([p[:, 1], -p[:, 0], p[:, 2]], 1), OVEST), (lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1), -EST)]
    for posa, bordo in lati:
        m = MEZZO if bordo == OVEST else -MEZZO
        pv.falda(c, -LUNGO, LUNGO, (bordo - SPORTO, GRONDA - SPORTO * 0.8 + 0.30), (m + 0.02, COLMO + 0.15), posa, pezzo=(0.22, 0.44), esposta=0.25)
        # le tavole sotto le ardesie, viste dal basamento
        g, k = np.array([bordo - SPORTO + 0.03, GRONDA - SPORTO * 0.8 + 0.27]), np.array([m, COLMO + 0.12])
        for i in range(7):
            a, b = g + (k - g) * i / 7, g + (k - g) * (i + 1) / 7
            q = np.array([(-LUNGO + 0.03, *a), (LUNGO - 0.03, *a), (LUNGO - 0.03, *b), (-LUNGO + 0.03, *b)])
            uv = np.array([[(0, 0), (0, 2 * LUNGO), (0.2, 2 * LUNGO), (0.2, 0)]]) + c.caso.random(2)
            tinta = QUERCIA * c.a_caso(0.42, 0.56)
            c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], uv[:, ::-1], tinta, False)
        su = (k - g) / np.linalg.norm(k - g)
        fuori = np.array([-su[1], su[0]])
        for y in np.linspace(-LUNGO + 0.10, LUNGO - 0.10, 7):  # i travetti, con la testa in vista sotto la gronda
            a, b = g - fuori * 0.06 + su * 0.05, k - fuori * 0.06 - su * 0.03
            legno(posa(np.array([(y, *a)]))[0], posa(np.array([(y, *b)]))[0], 0.085, 0.10, c, 0.86)
        # la tavola di gronda e quella di testa, che chiudono le ardesie al vento
        for y in (-LUNGO + 0.015, LUNGO - 0.015):
            legno(posa(np.array([(y, *(g - fuori * 0.03))]))[0], posa(np.array([(y, *(k - fuori * 0.03))]))[0], 0.03, 0.17, c, 0.95, passo=0.6)
    legno((MEZZO, -LUNGO + 0.04, COLMO - 0.02), (MEZZO, LUNGO - 0.04, COLMO - 0.02), 0.14, 0.18, c, 0.85)
    y = -LUNGO - 0.02
    while y < LUNGO:  # i coppi di colmo: ardesie a cavallo, sfalsate
        w = c.a_caso(0.30, 0.42)
        for s in (-1, 1):
            tinta = np.ones(3) * c.a_caso(0.75, 1.15)
            pv.blocco(c, "ardesia", (0.21, min(w, LUNGO + 0.02 - y) + 0.03, 0.022), lambda p, s=s, y=y: np.stack(
                [MEZZO + s * (p[:, 0] - 0.015), y + p[:, 1], COLMO + 0.225 - p[:, 0] * 0.80 + p[:, 2] + 0.012 * p[:, 1]], 1) if s > 0 else np.stack(
                [MEZZO - 0.195 + p[:, 0], y + p[:, 1], COLMO + 0.225 - (0.195 - p[:, 0]) * 0.80 + p[:, 2] + 0.012 * p[:, 1] + 0.01], 1),
                0.007, 0.2, 0.002, 0.003, tinta)
        y += w


def casa(c):
    m = (SOGLIA_GIU + SOGLIA_SU) / 2
    alta = GRONDA - 0.12
    # soglie, traverse e rulli
    for x in (OVEST, EST):
        legno((x, -FONDO - 0.24, m), (x, FONDO + 0.24, m), 0.26, SOGLIA_SU - SOGLIA_GIU, c, 0.86)
    for y in (-FONDO, FONDO):
        legno((OVEST - 0.10, y, m + 0.01), (EST + 0.10, y, m + 0.01), 0.22, 0.20, c, 0.84)
    legno((OVEST, 0, 0.262), (EST, 0, 0.262), 0.26, 0.10, c, 0.8)  # la traversa bassa che prende il perno
    pv.tornito(c, [(0.13, 0.205), (0.13, 0.33), (0.075, 0.335)], lambda p: p, "ferro", FERRO, 14)
    # quattro rulli, dove le due soglie passano sopra l'anello di ferro
    for x, lato in ((OVEST, -1), (OVEST, 1), (EST, -1), (EST, 1)):
        a = math.atan2(lato * math.sqrt(1.70**2 - x**2), x)
        r, d = np.array([math.cos(a), math.sin(a), 0]) * 1.70, np.array([math.cos(a), math.sin(a), 0])
        n = np.cross((0, 0, 1), d)
        base = np.stack([n, np.array([0, 0, 1.0]), d])
        pv.tornito(c, [(0.0, -0.09), (0.098, -0.088), (0.100, 0.0), (0.098, 0.088), (0.0, 0.09)], lambda p, b=base, r=r: p @ b + r + (0, 0, 0.112), "legno", QUERCIA * 0.8, 14)
        for s in (-1, 1):  # le guance del rullo
            legno(r + d * s * 0.125 + (0, 0, 0.05), r + d * s * 0.125 + (0, 0, SOGLIA_GIU + 0.06), 0.13, 0.04, c, 0.75, su=n)
        legno(r - d * 0.16 + (0, 0, 0.26), r + d * 0.16 + (0, 0, 0.26), 0.16, 0.08, c, 0.75)

    # ritti, correnti, catene, saettoni
    for x in (OVEST, EST):
        for y in (-FONDO, FONDO):
            legno((x, y, SOGLIA_SU - 0.02), (x, y, alta), RITTO, RITTO, c, 1.0, su=(0, 1, 0))
            s = -1 if y < 0 else 1
            legno((x, y - s * 0.08, alta - 0.68), (x, y - s * 0.66, alta - 0.02), 0.10, 0.13, c, 0.92, su=(1, 0, 0))
            legno((x, y + s * 0.02, SOGLIA_SU + 0.02), (x, y + s * 0.02, SOGLIA_SU + 0.26), RITTO + 0.05, RITTO + 0.05, c, 0.9, su=(0, 1, 0), tondo=0.02)  # lo zoccolo
            fuori = -1 if x < 0 else 1
            for z in (SOGLIA_SU + 0.10, alta - 0.16, 2.44):
                borchia(c, (x + fuori * (RITTO / 2 + (0.026 if z < 1 else 0)), y, z), (fuori, 0, 0), 0.028)
        legno((x, -LUNGO + 0.12, alta + 0.09), (x, LUNGO - 0.12, alta + 0.09), 0.20, 0.20, c, 0.95)
    for y in (-FONDO, FONDO):
        legno((OVEST - 0.22, y, alta - 0.06), (EST + 0.22, y, alta - 0.06), 0.17, 0.19, c, 0.95)
        legno((MEZZO, y, alta), (MEZZO, y, COLMO - 0.06), 0.13, 0.13, c, 0.9, su=(0, 1, 0))
        for s in (-1, 1):
            legno((MEZZO + s * 0.05, y, alta + 0.45), (MEZZO + s * 0.62, y, alta + 0.06), 0.09, 0.10, c, 0.88, su=(0, 1, 0))

    # chi regge la ruota: a est un ritto corto col cuscinetto, a ovest un corrente alto
    z = ASSE[2]
    legno((EST, 0, SOGLIA_SU - 0.02), (EST, 0, z - 0.14), 0.26, 0.24, c, 1.02, su=(0, 1, 0))
    legno((OVEST, -FONDO, z - 0.02 - 0.13), (OVEST, FONDO, z - 0.02 - 0.13), 0.16, 0.20, c, 0.98)
    sostegno(c)
    legno((EST, -FONDO, 1.35), (EST, FONDO, 1.35), 0.11, 0.17, c, 0.92)
    for s in (-1, 1):
        legno((EST, s * 0.95, SOGLIA_SU), (EST, s * 0.14, 1.95), 0.11, 0.13, c, 0.9, su=(1, 0, 0))
    for x in (OVEST, EST):  # il cuscinetto: due guance di quercia e la staffa di ferro sopra l'asse
        for s in (-1, 1):
            legno((x, s * 0.20, z - 0.16), (x, s * 0.20, z + 0.16), 0.15, 0.25, c, 1.05, su=(0, 1, 0), tondo=0.02)
        legno((x, -0.30, z + 0.21), (x, 0.30, z + 0.21), 0.24, 0.13, c, 1.02, tondo=0.02)
        for s in (-1, 1):
            for lato in (-1, 1):
                borchia(c, (x + lato * 0.128, s * 0.20, z + 0.09), (lato, 0, 0), 0.026)
                borchia(c, (x + lato * 0.128, s * 0.20, z - 0.09), (lato, 0, 0), 0.026)

    # l'albero: due ritti gemelli, la fune passa in mezzo
    for s in (-1, 1):
        x = FUNE + s * MEZZO_VARCO
        legno((x, ALBERO, SOGLIA_GIU + 0.02), (x, ALBERO, GRONDA + 0.02), 0.17, 0.24, c, 1.04, su=(0, 1, 0))
        legno((x + s * 0.03, ALBERO - 0.02, 2.02), (FUNE + s * 0.115, PIEDE[1] + (PUNTA - PIEDE)[1] * 0.60, PIEDE[2] + (PUNTA - PIEDE)[2] * 0.60 - 0.04), 0.12, 0.21, c, 0.98, su=(1, 0, 0))
        for zz in (2.12, 3.1, 4.40):
            borchia(c, (x + s * (0.087 + (0.05 if zz < 2.5 else 0)), ALBERO, zz), (s, 0, 0), 0.030)
        legno((x, ALBERO + 0.10, 0.34), (x, -FONDO + 0.05, 0.34), 0.15, 0.18, c, 0.85)
    for zz in (0.74, 1.72):  # le biette che tengono la distanza
        legno((FUNE, ALBERO - 0.05, zz - 0.09), (FUNE, ALBERO - 0.05, zz + 0.09), 0.24, 0.12, c, 0.9, su=(0, 1, 0))
        pv.blocco(c, "ferro", (0.61, 0.275, 0.055), (FUNE - 0.305, ALBERO - 0.137, zz - 0.027), 0.006, 0.3, 0.0005, 0.001, FERRO)
    legno((FUNE - 0.36, ALBERO + 0.02, alta - 0.06), (FUNE - 0.36, -FONDO, alta - 0.06), 0.12, 0.15, c, 0.9)
    legno((FUNE + 0.36, ALBERO + 0.02, alta - 0.06), (FUNE + 0.36, -FONDO, alta - 0.06), 0.12, 0.15, c, 0.9)
    legno((FUNE - 0.48, ALBERO + 0.16, alta - 0.06), (FUNE + 0.48, ALBERO + 0.16, alta - 0.06), 0.12, 0.15, c, 0.92)

    # il braccio, con la testa consumata e i cerchi di ferro
    d = (PUNTA - PIEDE) / np.linalg.norm(PUNTA - PIEDE)
    n = np.array([0, -d[2], d[1]]) * -1
    legno(PIEDE + d * 0.02, PUNTA, 0.27, 0.36, c, 1.05, passo=0.28, tondo=0.022, storta=0.010)
    for t in (0.045, 0.60):
        k = PIEDE + (PUNTA - PIEDE) * t
        base = np.stack([(-1, 0, 0), d, n])
        pv.blocco(c, "ferro", (0.29, 0.06, 0.38), lambda p, k=k, b=base: (p - (0.145, 0.03, 0.19)) @ b + k, 0.006, 0.2, 0.0005, 0.001, FERRO)
        for s in (-1, 1):
            borchia(c, k + (s * 0.146, 0, 0), (s, 0, 0), 0.026)
    # in punta: le legature che portano la puleggia, e i due tiranti che tornano al tetto
    testa = PIEDE + d * ((PULEGGIA[1] - PIEDE[1]) / d[1])
    for j in range(4):
        fascia(c, testa + d * (0.045 * (j - 1.5)), d, n, 0.017)
    giu = testa - n * 0.18
    for s in (-1, 1):
        for j in (-1, 1):
            pv.filo(c, [giu + d * 0.05 * j + (s * 0.085, 0, 0.02), giu * 0.5 + PULEGGIA * 0.5 + (s * 0.078, 0.035 * j, 0.08), PULEGGIA + (s * 0.074, 0.018 * j, 0.17)], 0.015, colore=CANAPA, k=5)
    for j in range(3):
        fascia(c, testa - d * (0.55 + 0.042 * j), d, n, 0.017)
    for s in (-1, 1):
        a = testa - d * 0.62 + n * 0.19 + (s * 0.06, 0, 0)
        b = np.array([FUNE + s * MEZZO_VARCO, ALBERO + 0.02, GRONDA + 0.06])
        t = np.linspace(0, 1, 9)[:, None]
        pv.filo(c, a + (b - a) * t - (0, 0, 1) * (0.10 * 4 * t * (1 - t)), 0.016, colore=CANAPA * 0.95, k=5)
        pv.anello(c, np.zeros(3), 0.115, 0.016, lambda p, b=b: p[:, [0, 2, 1]] * (1.05, -1.35, 1) + b - (0, 0.02, 0.02), "corda", CANAPA, 14, 5)
        pv.anello(c, np.zeros(3), 0.115, 0.016, lambda p, b=b: p[:, [0, 2, 1]] * (1.05, -1.35, 1) + b - (0, 0.02, 0.055), "corda", CANAPA * 0.95, 14, 5)
    # le guance della puleggia: due tondi di quercia, col perno di ferro
    for s in (-1, 1):
        x = PULEGGIA[0] + s * 0.052
        pv.tornito(c, [(0.0, -0.018), (0.195, -0.017), (0.200, 0.0), (0.195, 0.017), (0.0, 0.018)], lungo_x((x, *PULEGGIA[1:])), "legno", QUERCIA * 1.05, 26)
        borchia(c, (x + s * 0.018, *PULEGGIA[1:]), (s, 0, 0), 0.036)
    pv.blocco(c, "legno", (0.075, 0.12, 0.07), PULEGGIA + (-0.0375, -0.06, 0.175 - 0.02), 0.01, 0.2, 0.001, 0.002, QUERCIA, fibra=1)

    # il timone: la stanga che si spinge da terra per girare tutto
    a, b = TIMONE
    legno(a - (b - a) * 0.10, b, 0.13, 0.15, c, 1.08, passo=0.3, storta=0.008, tondo=0.030)
    legno(b + (-0.42, -0.10, 0.045), b + (0.42, -0.10, 0.045), 0.075, 0.075, c, 1.2, tondo=0.030)
    for s in (-1, 1):
        legno((FUNE + s * 0.62, FONDO + 0.02, 0.50), (FUNE + s * 0.05, 2.50, 0.18), 0.08, 0.10, c, 0.9)
    borchia(c, b + (0, -0.10, 0.085), (0, 0, 1), 0.026)
    tetto(c)


def fascia(c, dove, d, n, raggio):
    """Un giro di corda attorno al braccio."""
    q = [(-0.137, -0.182), (0.137, -0.182), (0.137, 0.182), (-0.137, 0.182)]
    p, r = [], 0.03
    for i, (x, z) in enumerate(q):
        sx, sz = np.sign(x), np.sign(z)
        p += [(x - sx * r, z + sz * raggio * 0.8), (x + sx * raggio * 0.8, z - sz * r)] if i % 2 else [(x + sx * raggio * 0.8, z - sz * r), (x - sx * r, z + sz * raggio * 0.8)]
    p = p[1:] + p[:2]
    storto = c.a_caso(-0.012, 0.012)
    pv.filo(c, [np.asarray(dove) + np.array([x, 0, 0]) + n * z + d * storto * math.copysign(1, x) for x, z in p], raggio, colore=CANAPA * c.a_caso(0.9, 1.08), k=5)


# ---------------------------------------------------------------- quello che gira nella casa

def ruota(c):
    """Attorno al suo asse: l'origine è la mezzeria della ruota."""
    m = LARGA / 2
    spicchi = 8
    for lato in (-1, 1):
        x = -m if lato < 0 else m - 0.095
        for i in range(spicchi):
            a0 = (i + (0.5 if lato > 0 else 0)) * 2 * math.pi / spicchi + math.pi / 8
            arco_ruota(c, x, RUOTA - 0.34, RUOTA, 0.095, a0 + 0.003, a0 + 2 * math.pi / spicchi - 0.003)
            fuori = m if lato > 0 else -m
            for da in (0.055, 2 * math.pi / spicchi / 2, 2 * math.pi / spicchi - 0.055):  # le spine dei giunti
                for r in (RUOTA - 0.26, RUOTA - 0.08) if da != 2 * math.pi / spicchi / 2 else (RUOTA - 0.17,):
                    borchia(c, (fuori, math.sin(a0 + da) * r, -math.cos(a0 + da) * r), (lato, 0, 0), 0.024)
    # la fascia che chiude la ruota tutt'attorno: tavole lisce, a filo dei cerchioni
    n = 36
    for i in range(n):
        a = (i + 0.5) * 2 * math.pi / n
        fuori = np.array([0, math.sin(a), -math.cos(a)])
        k = fuori * (RUOTA - 0.06)
        legno(k - (m - 0.09, 0, 0), k + (m - 0.09, 0, 0), 2 * RUOTA * math.tan(math.pi / n) - 0.016, 0.04, c, c.a_caso(0.92, 1.12), su=fuori, tondo=0.008)
    # i pioli: quercia dura infilata nel cerchione a ovest, uno ogni 13 cm, lucidi dove il pignone li tocca
    verso = math.atan2(MANOVELLA[1], ASSE[2] - MANOVELLA[2])  # dove il pignone li incontra
    for i in range(PIOLI):
        a = verso + i * 2 * math.pi / PIOLI
        f = np.array([0, math.sin(a), -math.cos(a)]) * R_PIOLI
        pv.tornito(c, [(0.029, 0.01), (0.029, -0.135), (0.021, -0.148), (0.0, -0.149)][::-1], lungo_x(f + (-m, 0, 0)), "legno", QUERCIA * c.a_caso(1.05, 1.35), 9)
    # le razze: otto per parte, sfalsate, così da nessun lato resta un varco
    for lato, quante in ((1, 8), (-1, 8)):
        x = lato * (m - 0.047)
        for i in range(quante):
            a = (i + (0.5 if lato < 0 else 0)) * 2 * math.pi / quante
            f = np.array([0, math.sin(a), -math.cos(a)])
            legno(f * 0.14 + (x, 0, 0), f * (RUOTA - 0.30) + (x, 0, 0), 0.22, 0.085 + 0.004 * (i % 2), c, c.a_caso(0.92, 1.08), su=(1, 0, 0))
            for r in (0.52, RUOTA - 0.42):
                borchia(c, f * r + (x + lato * 0.049, 0, 0), (lato, 0, 0), 0.030)
        # il mozzo: un disco di quercia cerchiato
        bordo = [(0.13, -0.05), (0.40, -0.05), (0.43, -0.03), (0.43, 0.03), (0.40, 0.05), (0.13, 0.05)]
        pv.tornito(c, bordo, lungo_x((lato * (m + 0.045), 0, 0)), "legno", QUERCIA * 0.98, 32)
        pv.tornito(c, [(0.432, -0.026), (0.439, -0.024), (0.439, 0.024), (0.432, 0.026)], lungo_x((lato * (m + 0.045), 0, 0)), "ferro", FERRO, 32)
        for i in range(8):
            a = i * math.pi / 4 + 0.39
            borchia(c, (lato * (m + 0.095), math.sin(a) * 0.32, -math.cos(a) * 0.32), (lato, 0, 0), 0.028)
    # l'asse, di un pezzo solo: a est è il tamburo della fune
    o, e = OVEST - ASSE[0], EST - ASSE[0]
    pv.tornito(c, [(0.0, o - 0.19), (0.085, o - 0.185), (0.088, o + 0.11), (0.128, o + 0.13), (0.132, 0.0), (0.140, m + 0.09), (TAMBURO, m + 0.10), (TAMBURO, e - 0.16), (0.128, e - 0.14),
                   (0.088, e - 0.13), (0.085, e + 0.185), (0.0, e + 0.19)], lungo_x((0, 0, 0)), "legno", QUERCIA * 0.92, 40)
    for x in (o - 0.13, o + 0.10, e - 0.12, e + 0.15):
        pv.tornito(c, [(0.089, -0.02), (0.096, -0.018), (0.096, 0.018), (0.089, 0.02)], lungo_x((x, 0, 0)), "ferro", FERRO, 20)
    # la fune la disegna il gioco (`crane_rope.gd`), perché le spire crescono e calano. Qui c'è chi ne tiene il capo: una
    # cambretta di ferro a cavallo della coda, e il foro dove la coda entra nel legno
    def sul_tamburo(x, a, r):
        return np.array([x, -math.sin(a) * r, math.cos(a) * r])
    x, a = CAPO[0] - 0.040, CAPO[1] + math.radians(50)
    t = np.linspace(0, math.pi, 9)
    pv.filo(c, [sul_tamburo(x + math.cos(k) * 0.029, a, TAMBURO + 0.014 + math.sin(k) * 0.031) if 0 < i < 8 else sul_tamburo(x + math.cos(k) * 0.029, a, TAMBURO - 0.01)
                for i, k in enumerate(t)], 0.0065, "ferro", FERRO * 1.3, 7)


def dente_di_sega(a):
    """Il raggio della ruota di arresto all'angolo `a`, misurato nel verso in cui gira alzando: sale piano, poi cade."""
    return ARRESTO - SCATTO * ((np.asarray(a, float) * SCATTI / (2 * math.pi)) % 1.0)


def sostegno(c):
    """Il ritto della manovella: ceppo, boccola di ferro, mensola del nottolino, e il corrente che chiude il fianco."""
    x, y, z = MANOVELLA
    legno((x, y, SOGLIA_SU - 0.02), (x, y, ASSE[2] - 0.25), 0.24, 0.22, c, 1.0, su=(0, 1, 0))
    for q in (z - 0.17, z + 0.17):
        pv.blocco(c, "ferro", (0.256, 0.236, 0.05), (x - 0.128, y - 0.118, q - 0.025), 0.005, 0.3, 0.0005, 0.001, FERRO)
    for s in (-1, 1):  # le due boccole, dentro e fuori
        pv.tornito(c, [(0.046, -0.02), (0.085, -0.018), (0.080, 0.018), (0.046, 0.02)], lungo_x((x + s * 0.125, y, z)), "ferro", FERRO * 1.1, 18)
    # la mensola del nottolino, spinata sul ritto
    n = NOTTOLINO
    legno((x - 0.01, y + 0.08, n[2]), (x - 0.01, n[1] + 0.05, n[2]), 0.10, 0.10, c, 0.95, su=(1, 0, 0))
    pv.filo(c, [(x - 0.03, n[1], n[2]), (n[0] - 0.03, n[1], n[2])], 0.014, "ferro", FERRO * 1.2, 8)
    borchia(c, (n[0] - 0.028, n[1], n[2]), (-1, 0, 0), 0.024)
    # due correnti chiudono il fianco: chi lavora non finisce coi vestiti nell'ingranaggio
    for q in (0.78, 1.52):
        for da, a in ((y + 0.11, FONDO - 0.12), (y - 0.11, -FONDO + 0.12)):
            legno((x, da, q), (x, a, q), 0.08, 0.13, c, 0.94)
        for lato in (-FONDO + 0.18, FONDO - 0.18):
            borchia(c, (x - 0.042, lato, q), (-1, 0, 0), 0.020)
    for da, a in ((0.80, 1.48), (1.48, 0.80)):  # e una croce sul lato lungo
        legno((x + (0.03 if da < a else -0.03), y + 0.16, da), (x + (0.03 if da < a else -0.03), FONDO - 0.16, a), 0.05, 0.10, c, 0.9, su=(1, 0, 0))


def manovella(c):
    """Pignone, albero, ruota di arresto, braccio e impugnatura: l'origine è sull'asse, nel ritto. A riposo il braccio è in alto."""
    o = X_PIGNONE - OVEST
    # l'albero di ferro, quadro dove porta il braccio
    pv.filo(c, [(o + 0.07, 0, 0), (-0.20, 0, 0)], 0.040, "ferro", FERRO * 1.15, 14)
    pv.tornito(c, [(0.0, -0.012), (0.036, -0.010), (0.040, 0.0)], lungo_x((-0.236, 0, 0)), "ferro", FERRO * 1.2, 12)
    # il pignone: due strati di quercia incrociati, cerchiati, coi denti incastrati
    r = R_PIGNONE - 0.055
    pv.tornito(c, [(0.04, -0.055), (r - 0.012, -0.055), (r, -0.045), (r, 0.045), (r - 0.012, 0.055), (0.04, 0.055)], lungo_x((o, 0, 0)), "legno", QUERCIA * 1.0, 48)
    for s in (-1, 1):
        pv.tornito(c, [(r - 0.075, -0.004), (r - 0.030, -0.004), (r - 0.030, 0.004), (r - 0.075, 0.004)], lungo_x((o + s * 0.057, 0, 0)), "ferro", FERRO, 48)
        pv.tornito(c, [(0.04, -0.02), (0.13, -0.018), (0.12, 0.018), (0.04, 0.02)], lungo_x((o + s * 0.065, 0, 0)), "ferro", FERRO * 1.05, 24)
        for i in range(8):
            a = i * math.pi / 4
            borchia(c, (o + s * 0.061, math.sin(a) * (r - 0.052), -math.cos(a) * (r - 0.052)), (s, 0, 0), 0.015)
    verso = math.atan2(MANOVELLA[1], ASSE[2] - MANOVELLA[2])
    for i in range(DENTI):  # un vuoto guarda il piolo che sta entrando
        a = verso + (i + 0.5) * 2 * math.pi / DENTI
        su, lato = np.array([0, math.sin(a), -math.cos(a)]), np.array([0, -math.cos(a), -math.sin(a)])

        def dente(p, su=su, lato=lato):
            stringe = 1 - 0.42 * np.clip(p[:, 2] / 0.115, 0, 1) ** 1.6
            return su * (r - 0.012 + p[:, 2])[:, None] + lato * ((p[:, 1] - 0.034) * stringe)[:, None] + np.array([1.0, 0, 0]) * (p[:, 0] - 0.05 + o)[:, None]
        pv.blocco(c, "legno", (0.10, 0.068, 0.115), dente, 0.012, 0.05, 0.0005, 0.001, QUERCIA * c.a_caso(1.1, 1.35), fibra=2)
    # la ruota di arresto, a denti di sega
    n = SCATTI * 8
    a = np.concatenate([np.linspace(0, 2 * math.pi / SCATTI * 0.999, 5) + k * 2 * math.pi / SCATTI for k in range(SCATTI)])
    q, m = dente_di_sega(a), len(a)
    # alzando, la cima va verso il braccio (-y): l'angolo cresce dall'alto verso -y
    orlo = np.stack([-np.sin(a) * q, np.cos(a) * q], 1)
    p = np.concatenate([np.c_[np.full(m, X_ARRESTO + s * 0.016), orlo] for s in (-1, 1)] + [np.array([[X_ARRESTO + s * 0.016, 0, 0]]) for s in (-1, 1)])
    v = np.arange(m)
    w = (v + 1) % m
    lati = np.stack([v, w, m + w, m + v], 1)
    c.aggiungi("ferro", p, lati, p[lati][:, :, :2], FERRO * 1.3, False)
    for s, cima in ((-1, 2 * m), (1, 2 * m + 1)):
        base = 0 if s < 0 else m
        f = np.stack([np.full(m, cima), base + (w if s < 0 else v), base + (v if s < 0 else w)], 1)
        c.aggiungi("ferro", p, f, p[f][:, :, 1:], FERRO * 1.1, False)
    # il braccio di ferro, piatto, e l'impugnatura di quercia per due mani
    x = -0.215
    pv.blocco(c, "ferro", (0.030, 0.062, BRACCIO + 0.075), lambda p: p + (x - 0.015, -0.031, -0.040), 0.007, 0.12, 0.0005, 0.001, FERRO * 1.15)
    pv.filo(c, [(x, 0, BRACCIO), (PRESA[1] - 0.012, 0, BRACCIO)], 0.012, "ferro", FERRO * 1.2, 8)
    lungo = PRESA[0] - PRESA[1]
    panciuta = [(0.0, 0.0), (0.019, 0.002), (0.0215, 0.02), (0.0195, lungo * 0.25), (0.021, lungo * 0.5), (0.0195, lungo * 0.75), (0.0215, lungo - 0.02), (0.019, lungo - 0.002), (0.0, lungo)]
    pv.tornito(c, panciuta, lungo_x((PRESA[1], 0, BRACCIO)), "legno", QUERCIA * 1.35, 18)
    borchia(c, (PRESA[1] - 0.012, 0, BRACCIO), (-1, 0, 0), 0.020)


def nottolino(c):
    """Il dente che cade fra gli scatti: l'origine è il suo perno, a riposo poggia in fondo a uno scatto."""
    cima = np.array([0, MANOVELLA[1], MANI]) - (0, NOTTOLINO[1], NOTTOLINO[2])
    cima = cima + np.array([0, 0.012, math.sqrt((ARRESTO - SCATTO) ** 2 - 0.012**2) + 0.008])
    lungo = np.linalg.norm(cima)
    d = cima / lungo
    n = np.cross(d, (1, 0, 0))
    base = np.stack([np.array([1.0, 0, 0]), n, d])

    def porta(p):
        stringe = 1 - 0.55 * np.clip(p[:, 2] / lungo, 0, 1)
        return np.stack([p[:, 0] - 0.014, (p[:, 1] - 0.019) * stringe, p[:, 2] - 0.030], 1) @ base
    pv.blocco(c, "ferro", (0.028, 0.038, lungo + 0.030), porta, 0.005, 0.05, 0.0005, 0.001, FERRO * 1.35)
    pv.tornito(c, [(0.016, -0.018), (0.030, -0.017), (0.030, 0.017), (0.016, 0.018)], lungo_x((0, 0, 0)), "ferro", FERRO * 1.25, 14)


def puleggia(c):
    pv.tornito(c, [(0.0, -0.026), (0.172, -0.026), (GOLA, -0.010), (GOLA, 0.010), (0.172, 0.026), (0.0, 0.026)], lungo_x((0, 0, 0)), "legno", QUERCIA * 0.9, 26)


def carico(c, cesta=pv.cesta, **come):
    """L'origine è la fine della fune: sotto, redancia, tre maglie, gancio, briglia e cesta."""
    for i in range(5):  # la legatura che chiude l'occhio della fune
        pv.anello(c, np.array([0, 0, 0]), 0.030, 0.011, lambda p, i=i: p[:, [0, 2, 1]] * (1, -1, 1) + (0, 0, 0.13 - i * 0.021), "corda", CANAPA * 0.95, 10, 5)
    pv.anello(c, np.array([0, 0, 0.0]), 0.040, 0.015, lambda p: p + (0, 0, 0.0), "corda", CANAPA, 14, 5, 1.25)
    for i in range(3):
        gira = (lambda p: p[:, [1, 0, 2]] * (1, -1, 1)) if i % 2 == 0 else (lambda p: p)
        pv.anello(c, np.zeros(3), 0.026, 0.0075, lambda p, i=i, g=gira: g(p) + (0, 0, -0.062 - i * 0.055), "ferro", FERRO * 1.2, 12, 5, 1.35)
    t = np.linspace(-0.2, 1.25 * math.pi, 12)
    uncino = np.stack([np.zeros(12), 0.055 * np.sin(t) - 0.0, -0.275 + 0.055 * np.cos(t)], 1)
    pv.filo(c, np.r_[[(0, 0, -0.20)], uncino[1:]], 0.0135, "ferro", FERRO * 1.2, 7)
    z = -GANCIO
    pv.anello(c, np.array([0, 0, z + 0.03]), 0.042, 0.010, lambda p: p, "ferro", FERRO * 1.25, 14, 6)
    orlo = z - BRIGLIA
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        d = np.array([math.cos(a), math.sin(a), 0])
        pv.filo(c, [(0, 0, z), d * CESTA_R * 0.45 + (0, 0, z - BRIGLIA * 0.44), d * (CESTA_R + 0.012) + (0, 0, orlo), d * (CESTA_R + 0.018) + (0, 0, orlo - 0.10)], 0.012, colore=CANAPA, k=5)
        for j in range(3):
            pv.anello(c, np.zeros(3), 0.019, 0.008, lambda p, d=d, j=j: p[:, [0, 2, 1]] * (1, -1, 1) + d * (CESTA_R - 0.012) + (0, 0, orlo + 0.10 + j * 0.016), "corda", CANAPA * 0.9, 8, 4)
    cesta(c, lambda p: p + (0, 0, orlo - CESTA_H), raggio=CESTA_R, alta=CESTA_H, colore=VIMINI, **come)


# ---------------------------------------------------------------- lontano e ombre

def cassa(can, materiale, misure, posa, tondo=0.02, passo=0.16, ruvido=0.006, grosso=0.012, colore=(1, 1, 1),
          senza=(), fibra=None, liscio=True, dentro=0.0, muschio=0.0):
    """Lo stesso pezzo di `blocco` con sei facce sole: stessi numeri a caso, quindi stesse tinte e stessi posti."""
    m = np.asarray(misure, float)
    can.caso.integers(1 << 30)
    if fibra is None:
        can.caso.random(), can.caso.choice((-1, 1), 2)
    sposta = can.caso.random(2) * pv.LATI[materiale]
    lunga = int(np.argmax(m))
    n = [1, 1, 1]
    if m[lunga] > 0.6 and callable(posa) and posa.__code__.co_name != "<lambda>":
        n[lunga] = 3  # i pezzi curvi restano curvi
    griglia, facce, lato = pv._rete(tuple(n))
    p = griglia / np.array(n) * m
    tieni = np.ones(len(facce), bool)
    for asse, verso in senza:
        tieni &= ~((lato[:, 0] == asse) & (lato[:, 1] == verso))
    facce, lato = facce[tieni], lato[tieni]
    uv = np.zeros((len(facce), 4, 2))
    for asse in range(3):
        chi = lato[:, 0] == asse
        a, b = [i for i in range(3) if i != asse]
        if fibra is not None and asse != fibra:
            a, b = 3 - asse - fibra, fibra
        uv[chi, :, 0], uv[chi, :, 1] = p[facce[chi]][:, :, a], p[facce[chi]][:, :, b]
    c = np.asarray(colore, float) * (1 - dentro * 0.35)
    can.aggiungi(materiale, posa(p) if callable(posa) else p + np.asarray(posa, float), facce, uv + sposta, c, False)


VERI = {n: getattr(pv, n) for n in ("blocco", "tornito", "filo", "anello", "falda")}


def alla_buona(vero=False):
    """Da qui in poi i pezzi nascono semplici, per le versioni lontane e per le ombre; con `vero` tornano quelli di prima."""
    if vero:
        for n, f in VERI.items():
            setattr(pv, n, f)
        return
    pv.blocco = cassa
    pv.tornito = lambda can, profilo, posa, materiale="legno", colore=BRUNO, spicchi=24, tinte=None, fibra=True: VERI["tornito"](
        can, profilo, posa, materiale, colore, max(6, spicchi // 3), tinte, fibra) if spicchi > 8 else can.caso.random(2)
    pv.filo = lambda can, punti, raggio, materiale="corda", colore=(0.62, 0.50, 0.33), k=5: VERI["filo"](can, punti[:: max(1, len(punti) // 24)], raggio, materiale, colore, 3)
    pv.anello = lambda can, centro, raggio, filo, posa, materiale="ferro", colore=(0.2, 0.19, 0.18), n=16, k=6, schiaccia=1.0: VERI["anello"](
        can, centro, raggio, filo, posa, materiale, colore, max(6, n // 2), 3, schiaccia)


def falda_piatta(can, x0, x1, gronda, colmo, posa=lambda p: p, **_):
    """Il tetto lontano: un piano con le ardesie cotte in texture, all'altezza delle ardesie vere."""
    g, k = np.asarray(gronda, float), np.asarray(colmo, float)
    su = (k - g) / np.linalg.norm(k - g)
    fuori = np.array([-su[1], su[0]]) * 0.05
    a, b = g - su * 0.05 + fuori, k + fuori
    pv.falda_lontana(can, [(x0, *a), (x1, *a), (x1, *b), (x0, *b)], posa)


def intemperie(o, seme):
    """Il legno si fa grigio dove prende sole e pioggia, scuro dove l'acqua si ferma. Lavora sui colori dei vertici."""
    maglia = o.data
    n = len(maglia.vertices)
    p, normali = np.empty(n * 3), np.empty(n * 3)
    maglia.vertices.foreach_get("co", p), maglia.vertices.foreach_get("normal", normali)
    p, normali = p.reshape(-1, 3), normali.reshape(-1, 3)
    di_legno = np.zeros(n, bool)
    quale = {i: m.name for i, m in enumerate(maglia.materials)}
    for f in maglia.polygons:
        if quale[f.material_index] == "legno":
            di_legno[list(f.vertices)] = True
    tinta = maglia.color_attributes["Color"].data
    c = np.empty(n * 4)
    tinta.foreach_get("color", c)
    c = c.reshape(-1, 4)
    macchia = onda(p, seme, 1.1) * 0.5 + onda(p, seme + 1, 0.3) * 0.25
    sole = np.clip(normali[:, 2] * 0.5 + 0.35 + macchia * 0.5, 0, 1) * 0.5
    grigio = c[:, :3].mean(1, keepdims=True) * np.array([1.12, 1.06, 0.98])
    nuovo = c[:, :3] * (1 - sole[:, None]) + grigio * sole[:, None]
    nuovo *= (1 + 0.13 * macchia - 0.20 * np.clip(-normali[:, 2], 0, 1))[:, None]
    c[di_legno, :3] = np.clip(nuovo[di_legno], 0, 1)
    tinta.foreach_set("color", c.ravel())


PARTI = (("GruBase", basamento), ("GruCasa", casa), ("GruRuota", ruota), ("GruPuleggia", puleggia), ("GruCarico", carico), ("GruManovella", manovella), ("GruNottolino", nottolino))


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    conti = {}

    def finisci(nome, c, seme=None):
        o = c.finisci(nome)
        if nome.endswith(("GruBase", "GruCeste")):  # nate in pianta: anche loro attorno al perno della casa
            o.data.transform(Matrix.Translation((-CX, -CY, -CIMA)))
        if seme is not None:
            intemperie(o, seme)
        conti[nome] = sum(len(p.vertices) - 2 for p in o.data.polygons)

    for i, (nome, fai) in enumerate(PARTI):
        c = Cantiere(700 + i)
        fai(c)
        if nome == "GruBase":
            x, y = posa_del_carico(c)
        if nome == "GruCasa":
            finisci("GruArdesie", pv.stacca(c, "ardesia"))
        finisci(nome, c, 40 + i)
    # ceste vuote che aspettano, accanto al tavolato
    for nome, fai in (("GruCeste", pv.cesta), ("Lontano_GruCeste", pv.cesta_lontana)):
        c = Cantiere(720)
        for dx, dy, r, h, tinta in ((1.32, -0.10, 0.36, 0.46, 0.85), (1.46, 0.72, 0.31, 0.44, 1.08)):
            fai(c, lambda p, dx=dx, dy=dy: p + (x + dx, y + dy, SUOLO + 0.014), raggio=r, alta=h, colore=VIMINI * tinta)
        finisci(nome, c)

    alla_buona()
    pv.falda = falda_piatta
    for i, (nome, fai) in enumerate(PARTI):
        c = Cantiere(700 + i)
        fai(c, pv.cesta_lontana) if fai is carico else fai(c)
        if nome == "GruBase":
            posa_del_carico(c)
        if nome == "GruCasa":
            lastre = pv.stacca(c, "ardesia_lontana")
            lastre.parti["ardesia"] = pv.stacca(c, "ardesia").parti["ardesia"]
            finisci("Lontano_GruArdesie", lastre)
        finisci("Lontano_" + nome, c, 40 + i)
    alla_buona(vero=True)
    c = Cantiere(0)
    ombra_basamento(c)
    finisci("Ombra_GruBase", c)
    print(json.dumps(conti), "vicino", sum(v for k, v in conti.items() if not k.startswith("Lontano")), "lontano", sum(v for k, v in conti.items() if k.startswith("Lontano")))
    print("posa del carico", round(x, 3), round(y, 3))


if __name__ == "__main__":
    if sys.argv[1] == "--perni":
        print(json.dumps(CRANE, indent=1))
        sys.exit()
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
