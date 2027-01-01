"""L'interno della locanda: la sala alta fino al tetto al posto di quella grigia.

    python3 locanda_interno.py USCITA.glb [USCITA.blend]

Si entra sulle lastre, dove gli stivali sgocciolano, e la sala si legge tutta: il camino a levante con la tavola lunga
davanti, il banco a ponente sotto il soppalco dei letti, la scala sul fondo con la dispensa nel sottoscala. La corona di
lumi si cala con la corda legata al montante per accendere le candele. Remi, mantelli e panca alta sono di chi è di passaggio.
Tavole di riferimento: interni-1, 2 e 3. Fuori la locanda è ancora la sagoma grigia di `pianta.py`.
"""

import importlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import casa_pescatori as K  # noqa: E402
import pianta as P  # noqa: E402
import rimessa_barche as R  # noqa: E402
from pezzi_interni import (BLU, CALCE, CASTAGNO, CORDA, LINO, MIELE, OCRA, anta_a_doghe, brocca, cavicchio, ceppo, chiodo, filo_grosso, liscia,  # noqa: E402
                           nodo, parete_calce, pesa_normali, raddrizza, rigira, ritorta, sgabello, spalla, stoffa, tavola, trave_vera)
from pezzi_veri import LATI, Cantiere, anello, blocco, botte, ciotola, filo, lastricato, onda, piano_fitto, tinta_pietra, tornito  # noqa: E402
from rimessa_interno import nastro  # noqa: E402

X0, X1, Y0, Y1, Z, GRONDA, COLMO, _ = P.EDIFICI["Locanda"]
MURO = 0.5
A, B, C, D = X0 + MURO, X1 - MURO, Y0 + MURO, Y1 - MURO
META, SPORTO = (Y0 + Y1) / 2, 0.4
SALE_ = (COLMO - GRONDA) / (META - Y0 + SPORTO)  # quanto monta la falda ogni metro
SU = np.array([1, SALE_]) / math.hypot(1, SALE_)
CATENA = GRONDA - 0.05
CAPRIATE = (14.9, 17.4, 19.9, 22.4)
Q = P.SOPPALCO  # il piano dei letti: sotto la sua trave restano 3,20 m
BORDO = 14.9
PORTA = P.VANO_LOCANDA
BASSE, ALTE, OVEST = P.FINESTRE_LOCANDA["basse"], P.FINESTRE_LOCANDA["alte"], P.FINESTRE_LOCANDA["ovest"]
SCALA = (19.66, BORDO, 62.06, 63.34, 18)  # piede, cima, i due fianchi, alzate
FUOCO = np.array([23.95, META, Z + 0.42])
LUME = tuple(FUOCO + (0, 0, 0.32))
CORONA, RAGGIO = np.array([18.0, META, Z + 3.35]), 0.75
CANDELE = [CORONA + (RAGGIO * math.cos(a), RAGGIO * math.sin(a), 0.17) for a in np.arange(6) * math.pi / 3 + 0.3]
CANDELE += [np.array(q) for q in ((20.45, 59.62, Z + 0.95), (15.72, 56.42, Z + 0.95), (22.10, 62.62, Z + 0.93))]
VANI = [(*v, Y0 + 0.03) for v in (PORTA, *BASSE, *ALTE)] + [(*v, X0 + 0.03, "O") for v in OVEST]
DENTRO = ((A, C, Z), (B, D, COLMO))
SPORGE = 0.42
ZOCCOLO = 1.15
ROSA = np.array([0.97, 0.69, 0.57])
ASSI = np.array([1.06, 0.98, 0.92])
VERDE = np.array([0.52, 0.72, 0.56])
QUERCIA = CASTAGNO * (0.98, 0.97, 0.95)
FERRO = (0.19, 0.18, 0.17)
CERA = (1.0, 0.93, 0.76)
FONDI = (Z - 0.045, Z - 0.013)


def tetto_a(y):
    return GRONDA + (np.minimum(y, 2 * META - y) - Y0 + SPORTO) * SALE_


def in_falda(x, s, giu, dietro=False):
    """Un punto sotto la falda: `s` lungo la pendenza dal filo interno del muro, `giu` in squadra sotto le ardesie."""
    y = C + s * SU[0] + giu * SU[1]
    z = float(tetto_a(C)) + s * SU[1] - giu * SU[0]
    return np.array([x, 2 * META - y if dietro else y, z])


FALDA = (META - C) / SU[0]


def verso(lato):
    """Posa di una parete: x lungo il muro da sinistra a destra per chi la guarda da dentro, y dentro il muro, z."""
    return {"N": lambda p: np.stack([p[:, 0], D + p[:, 1], p[:, 2]], 1),
            "S": lambda p: np.stack([-p[:, 0], C - p[:, 1], p[:, 2]], 1),
            "E": lambda p: np.stack([B + p[:, 1], -p[:, 0], p[:, 2]], 1),
            "O": lambda p: np.stack([A - p[:, 1], p[:, 0], p[:, 2]], 1)}[lato]


def messo(*dove):
    return lambda p: p + np.array(dove, float)


# ---------------------------------------------------------------- struttura

def usura(p):
    """Le assi sono scese dove si passa: porta, banco, scala, tavola lunga, camino."""
    giro = [np.array(t) for t in ([(18.0, 56.5), (17.9, 59.0), (19.6, 61.6), (19.9, 62.7)], [(18.0, 57.0), (15.6, 58.6), (15.5, 60.4)],
                                  [(18.0, 57.0), (19.6, 57.9), (22.5, 57.9), (22.6, 59.5)], [(13.25, 57.4), (13.25, 61.4), (15.6, 61.5), (19.0, 61.2)])]
    d = np.full(len(p), 9.0)
    for tratto in giro:
        for a, b in zip(tratto[:-1], tratto[1:]):
            t = np.clip(((p[:, :2] - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(p[:, :2] - a - t[:, None] * (b - a), axis=1))
    return 0.007 * (1 - liscia(0.1, 0.85, d))


def assito(c, x0, x1, y0, y1, z, larga=0.215, consumo=None, travetti=0.95, passo=0.2):
    """Assi lungo x inchiodate ai travetti, giunti sfalsati."""
    file = np.linspace(y0, y1, max(2, int(round((y1 - y0) / larga)) + 1))
    t = np.arange(x0 + 0.55, x1 - 0.2, travetti)
    for a, b in zip(file[:-1], file[1:]):
        quanti = max(1, int((x1 - x0) / 3.4))
        scelti = np.sort(c.caso.choice(t[1:-1], size=min(quanti, len(t) - 2), replace=False))
        tagli = [x0] + [v for i, v in enumerate(scelti) if i == 0 or v - scelti[i - 1] > 0.8] + [x1]
        for u, v in zip(tagli[:-1], tagli[1:]):
            tavola(c, (v - u - 0.004, b - a - 0.005, 0.04), (u + 0.002, a, z - 0.04 - c.a_caso(0, 0.002)), ASSI, "assi", passo=passo, conca=0.0022, consumo=consumo, senza=((2, 0),))
        for u in t:
            for y in (a + 0.045, b - 0.045):
                q = np.array([(u + c.a_caso(-0.008, 0.008), y + c.a_caso(-0.005, 0.005), z)])
                chiodo(c, q[0] - (0, 0, (consumo(q)[0] if consumo else 0) + 0.001))


def pavimento(c):
    ex0, ex1, ey = 17.0, 19.0, C + 1.3
    lastricato(c, ex0, ex1, C - 0.05, ey, Z, riga=(0.40, 0.55), pezzo=(0.5, 0.95), spesso=0.08, chiara=0.98, passo=0.12)
    for m in ("lastra", "giunta"):  # lastre e giunte del selciato di fuori: qui dentro la pietra è una sola
        c.parti["pietra"] += [(p, f, uv * (LATI[m] / LATI["pietra"]), t, l) for p, f, uv, t, l in c.parti[m]]
        c.parti[m] = []
    piano_fitto(c, "legno", A, B, C, D, Z - 0.045, (0.10, 0.075, 0.055))
    assito(c, A - 0.05, ex0 - 0.07, C - 0.05, ey, Z, consumo=usura)
    assito(c, ex1 + 0.07, B + 0.05, C - 0.05, ey, Z, consumo=usura)
    assito(c, A - 0.05, B + 0.05, ey + 0.13, D + 0.05, Z, consumo=usura)
    trave_vera(c, (A - 0.05, ey + 0.065, Z - 0.035), (B + 0.05, ey + 0.065, Z - 0.035), 0.125, 0.08, QUERCIA * 0.62, spacchi=1, ascia=0.002)
    for x in (ex0 - 0.035, ex1 + 0.035):
        trave_vera(c, (x, C - 0.05, Z - 0.03), (x, ey, Z - 0.03), 0.066, 0.07, QUERCIA, spacchi=0, ascia=0.002)
    # la botola della cantina, dietro il banco: di qui passano le botti
    x0, x1, y0, y1 = 12.70, 13.70, 61.45, 62.45
    for i in range(5):
        w = (x1 - x0) / 5
        tavola(c, (w - 0.005, y1 - y0, 0.022), (x0 + i * w, y0, Z), MIELE * 0.78, passo=0.2, fibra=1)
    for y in (y0 + 0.14, y1 - 0.14):
        blocco(c, "ferro", (x1 - x0 - 0.04, 0.045, 0.007), (x0 + 0.02, y - 0.022, Z + 0.021), 0.002, 0.2, 0, 0, FERRO)
    a = np.linspace(0, 2 * math.pi, 21)
    filo(c, np.stack([13.2 + 0.065 * np.cos(a), y0 + 0.30 + 0.065 * np.sin(a), 0 * a + Z + 0.030], 1), 0.008, "ferro", FERRO, 7)


def rosa(p):
    """L'intonaco ingiallisce verso il tetto e s'annerisce sopra il camino; in basso lo sfregano le schiene."""
    z = p[:, 2] - Z
    alto = liscia(3.0, 7.5, z) * 0.12
    basso = (1 - liscia(1.15, 1.75, z + 0.12 * onda(p, 11, 0.5))) * 0.13
    chiazze = 0.07 * onda(p, 12, 1.3) + 0.045 * onda(p, 13, 0.35)
    return (ROSA / CALCE) * (1 - alto - basso + chiazze)[:, None] * (1, 1 + 0.0, 1 - 0.03)


def pietre(c, lato, u0, u1, alto=ZOCCOLO, da=0.0):
    R.muro_magro(c, u1 - u0, alto - da, lambda p: verso(lato)(p + (u0, -0.015, Z + da)), pezzo=(0.20, 0.52), corso=(0.15, 0.27), chiara=1.0,
                 sporge=0.022, storto=0.012, tondo=0.030, passo=0.15, giunta=0.012, sporco=0.24, malta_fitta=True)


def angoli(c, alto=ZOCCOLO - 0.03):
    """La malta nell'angolo fra due pareti di pietra: ogni muro finiva al suo filo e fra i due restava una fessura da cui si vedeva fuori."""
    zs = np.linspace(-0.05, alto, 10)
    for x, y, sx, sy in ((A, C, 1, 1), (B, C, -1, 1), (B, D, -1, -1), (A, D, 1, -1)):
        giro = [(-0.020, 0.075), (-0.008, 0.030), (0.012, 0.012), (0.030, -0.008), (0.075, -0.020)]
        p = np.array([(x + sx * a, y + sy * b, Z + z) for z in zs for a, b in giro])
        n = len(giro)
        f = np.array([[i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k] for i in range(len(zs) - 1) for k in range(n - 1)])
        f = f[:, ::-1] if sx * sy > 0 else f
        uv = np.stack([np.tile(np.arange(n) * 0.03, len(zs)), np.repeat(zs, n)], 1)
        c.aggiungi("pietra", p, f, uv[f], np.array([0.50, 0.46, 0.41]) * 0.9, True)


def muri(c):
    specchia = lambda q: (-q[1], -q[0], q[2], q[3])
    basso, alto = Z + ZOCCOLO - 0.06, float(tetto_a(C)) + 0.05
    buchi = [specchia(q) for q in (PORTA, *BASSE, *ALTE)]
    parete_calce(c, -B, -A, basso, alto, verso("S"), buchi, tono=rosa, passo=0.11)
    parete_calce(c, A, B, basso, alto, verso("N"), tono=rosa, passo=0.13)
    parete_calce(c, -D, -C, basso, alto, verso("E"), tono=rosa, passo=0.13)
    parete_calce(c, C, D, basso, alto, verso("O"), OVEST, tono=rosa, passo=0.11)
    for lato, a, b in (("E", -D, -C), ("O", C, D)):  # i timpani si stringono sotto le falde
        def cima(p, lato=lato):
            q = p.copy()
            t = (p[:, 2] - alto) / (COLMO - alto)
            q[:, 2] = alto + t * np.maximum(tetto_a(np.abs(p[:, 0])) - alto, 0.004)
            return verso(lato)(q)
        parete_calce(c, a, b, alto, COLMO, cima, tono=rosa, passo=0.16, angoli=(False, False))
    # lo zoccolo di pietra: sotto le finestre si ferma al davanzale
    pietre(c, "N", A, B)
    pietre(c, "E", -D, -C)
    y0, y1, z0, _z = OVEST[0]
    pietre(c, "O", C, y0)
    pietre(c, "O", y0, y1, z0 - Z)
    pietre(c, "O", y1, D)
    x = A
    for x0, x1, z0, _z in sorted((PORTA, *BASSE)):
        pietre(c, "S", -x0, -x)
        if z0 > Z:
            pietre(c, "S", -x1, -x0, z0 - Z)
        x = x1
    pietre(c, "S", -B, -x)
    for (x0, x1, z0, z1), porta in [(PORTA, 1)] + [(q, 0) for q in BASSE + ALTE]:
        vano(c, "S", -x1, -x0, z0, z1, porta)
    for y0, y1, z0, z1 in OVEST:
        vano(c, "O", y0, y1, z0, z1, 0)
    K.blocchi_specchiati(c)
    angoli(c)


def vano(c, lato, u0, u1, z0, z1, porta):
    """Spalle di pietra, architrave di tre travi e soglia o davanzale."""
    v = verso(lato)
    punto = lambda u, y, z: v(np.array([(u, y, z)], float))[0]
    for u, s in ((u0, -1), (u1, 1)):
        spalla(c, lambda p, u=u: v(p + (u, 0, z0)), z1 - z0, SPORGE, lato=s)
    for i, y in enumerate((0.055, 0.19, 0.33)):
        y -= 0.018 if i == 0 else 0
        trave_vera(c, punto(u0 - 0.24, y, z1 + 0.075), punto(u1 + 0.24, y, z1 + 0.075), 0.13, 0.155, QUERCIA * 0.95, spacchi=2, ascia=0.003, storta=0.004)
    if porta:
        blocco(c, "pietra", (u1 - u0 + 0.10, SPORGE + 0.06, 0.12), lambda p: v(np.stack([p[:, 0] + u0 - 0.05, p[:, 1] - 0.01, Z - 0.115 + p[:, 2] - 0.02 * np.exp(-((p[:, 0] - 0.8) / 0.4) ** 2) * (p[:, 2] > 0.06)], 1)),
               0.02, 0.07, 0.002, 0.004, tinta_pietra(c, 0.92))
        return
    trave_vera(c, punto(u0 - 0.13, 0.02, z0 - 0.03), punto(u1 + 0.13, 0.02, z0 - 0.03), 0.20, 0.055, MIELE * 0.9, spacchi=1, ascia=0.0015, materiale="tavole")
    t = np.linspace(u0, u1, 4)
    for a, b in zip(t[:-1], t[1:]):
        blocco(c, "pietra", (b - a - 0.006, SPORGE - 0.10, 0.10), lambda p, a=a: v(np.stack([p[:, 0] + a, 0.11 + p[:, 1], z0 - 0.11 + p[:, 2] - p[:, 1] * 0.08], 1)), 0.015, 0.09, 0.003, 0.005, tinta_pietra(c, 1.05))


def infissi(c):
    """Il telaio della porta. Ante e scuri stanno fuori, sulla facciata (zone/locanda_fuori.py): una coppia sola per apertura."""
    x0, x1, z0, z1 = PORTA
    for x in (x0 + 0.035, x1 - 0.035):
        trave_vera(c, (x, C - 0.02, Z), (x, C - 0.02, z1), 0.085, 0.09, QUERCIA * 0.92, su=(1, 0, 0), spacchi=1, ascia=0.0015)
    trave_vera(c, (x0, C - 0.02, z1 - 0.04), (x1, C - 0.02, z1 - 0.04), 0.09, 0.085, QUERCIA * 0.92, spacchi=1, ascia=0.0015)


# ---------------------------------------------------------------- tetto

def tetto(c):
    file = int(round(FALDA / 0.22))
    for lato in (False, True):
        for i in range(file):
            s0, s1 = FALDA * i / file, FALDA * (i + 1) / file
            x = A - 0.05 - c.a_caso(0, 1.0)
            while x < B + 0.05:
                x1 = x + c.a_caso(1.7, 3.0)
                a, b = max(x, A - 0.05), min(x1, B + 0.05)
                x = x1 + 0.004
                if b - a < 0.05:
                    continue
                n = max(2, int((b - a) / 0.35) + 1)
                u = np.linspace(a, b, n)
                q = np.array([in_falda(v, s, 0.030 + g, lato) for g, s in ((0.004, s0 + 0.002), (0.0, (s0 + s1) / 2), (0.004, s1 - 0.002)) for v in u])
                f = np.array([[r * n + j, r * n + j + 1, (r + 1) * n + j + 1, (r + 1) * n + j] for r in range(2) for j in range(n - 1)])
                uv = np.stack([np.repeat((0, 0.1, 0.2), n), np.tile(u, 3)], 1)[f] + c.caso.random(2)
                if not lato:
                    f, uv = f[:, ::-1], uv[:, ::-1]
                c.aggiungi("tavole", q, f, uv, MIELE * (0.90, 0.88, 0.86) * c.a_caso(0.70, 0.96), False)
        for x in np.linspace(A + 0.10, B - 0.10, 19):
            trave_vera(c, in_falda(x, -0.05, 0.080, lato), in_falda(x, FALDA - 0.02, 0.080, lato), 0.105, 0.110, QUERCIA * 0.95, spacchi=1, ascia=0.003, passo=0.13, storta=0.004, teste=False)
        for s in (FALDA * 0.36, FALDA * 0.70):
            trave_vera(c, in_falda(A - 0.05, s, 0.225, lato), in_falda(B + 0.05, s, 0.225, lato), 0.18, 0.18, QUERCIA * 0.92, spacchi=3, ascia=0.005, passo=0.09, storta=0.010, teste=False)
    trave_vera(c, (A - 0.05, META, COLMO - 0.30), (B + 0.05, META, COLMO - 0.30), 0.18, 0.26, QUERCIA * 0.92, spacchi=2, ascia=0.005, passo=0.09, teste=False)
    for y, v in ((C, 1), (D, -1)):  # le banchine su cui posano travetti e catene
        trave_vera(c, (A - 0.05, y + v * 0.07, CATENA + 0.27), (B + 0.05, y + v * 0.07, CATENA + 0.27), 0.17, 0.22, QUERCIA * 0.92, spacchi=2, ascia=0.005, passo=0.09, teste=False)
    for x, v in ((A, 1), (B, -1)):  # la trave che lega il timpano
        trave_vera(c, (x + v * 0.07, C - 0.05, CATENA), (x + v * 0.07, D + 0.05, CATENA), 0.20, 0.24, QUERCIA * 0.92, spacchi=2, ascia=0.005, passo=0.09, teste=False)
    for x in CAPRIATE:
        capriata(c, x)
    for lato in (False, True):  # il buio sotto le ardesie: fra un'asse e l'altra non si deve vedere il cielo
        q = np.array([in_falda(v, s, 0.014, lato) for v, s in ((A - 0.3, -0.3), (B + 0.3, -0.3), (B + 0.3, FALDA), (A - 0.3, FALDA))])
        c.aggiungi("tavole", q, [[0, 1, 2, 3] if lato else [3, 2, 1, 0]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], (0.05, 0.042, 0.036), False)


def saetta(c, da, a, largo, alto, colore, dentro=(0.09, 0.09), **modi):
    """Un legno di sbieco fra due travi: le teste entrano nel legno che le riceve, come un tenone. Prima si fermavano al filo e la testa
    segata restava a mezz'aria. `dentro`: quanto entra di qua e di là (m)."""
    da, a = np.asarray(da, float), np.asarray(a, float)
    v = (a - da) / np.linalg.norm(a - da)
    trave_vera(c, da - v * dentro[0], a + v * dentro[1], largo, alto, colore, **modi)


def capriata(c, x):
    """Catena, puntoni, monaco e saette; ai muri i montanti con il saettone, su mensole di pietra dove c'è un vano."""
    t = lambda: QUERCIA * c.a_caso(0.86, 1.0)
    base = CATENA + 0.14
    trave_vera(c, (x, C - 0.05, CATENA), (x, D + 0.05, CATENA), 0.24, 0.28, t(), spacchi=3, ascia=0.006, tondo=0.018, passo=0.08, storta=0.012, teste=False)
    cima = float(tetto_a(META)) - 0.45
    trave_vera(c, (x, META, base - 0.02), (x, META, cima), 0.19, 0.20, t(), su=(1, 0, 0), spacchi=2, ascia=0.004, passo=0.08)
    for lato in (False, True):
        trave_vera(c, in_falda(x, 0.10, 0.42, lato), in_falda(x, FALDA - 0.30, 0.42, lato), 0.20, 0.21, t(), spacchi=2, ascia=0.005, passo=0.08, storta=0.010)
        saetta(c, (x, META + (0.08 if lato else -0.08), base + 0.16), in_falda(x, FALDA * 0.55, 0.50, lato), 0.15, 0.16, t(), spacchi=1, ascia=0.004, passo=0.08)
        y, v = (D, -1) if lato else (C, 1)
        sotto = CATENA - 0.14
        libero = lato or x != 17.4  # sopra la porta il montante non può scendere
        ritto = Z if libero else sotto - 1.25
        if x == BORDO and not lato:
            ritto = Z
        trave_vera(c, (x, y + v * 0.065, ritto), (x, y + v * 0.065, sotto + 0.02), 0.23, 0.17, t(), su=(0, 1, 0), spacchi=2, ascia=0.005, passo=0.08)
        # in cima alla scala la saetta stava ad altezza di testa e intralciava (Valerio, 1/1/2027): si fa su un banco a parte, così il caso
        # degli altri legni non cambia, e non si monta. Le altre stanno sopra i 2,4 m o fuori dai passaggi.
        banco = Cantiere() if x == BORDO and lato else c
        banco.caso = c.caso
        saetta(banco, (x, y + v * 0.12, sotto - 0.95), (x, y + v * 0.98, sotto + 0.05), 0.15, 0.17, t(), spacchi=1, ascia=0.004, passo=0.08)
        if not libero:
            blocco(c, "pietra", (0.32, 0.27, 0.20), (x - 0.16, min(y - v * 0.05, y + v * 0.22), ritto - 0.19), 0.03, 0.1, 0.004, 0.010, tinta_pietra(c, 0.95), dentro=0.3)
        cavicchio(banco, (x - 0.122, y + v * 0.75, CATENA), (-1, 0, 0), 0.018, 0.012, QUERCIA * 0.7)
        cavicchio(banco, (x + 0.122, y + v * 0.75, CATENA), (1, 0, 0), 0.018, 0.012, QUERCIA * 0.7)
    for s in (-1, 1):
        blocco(c, "ferro", (0.008, 0.055, 0.60), (x + s * 0.126 - 0.004, META - 0.0275, CATENA - 0.15), 0.002, 0.3, 0, 0, FERRO)
    blocco(c, "ferro", (0.262, 0.055, 0.010), (x - 0.131, META - 0.0275, CATENA - 0.158), 0.002, 0.3, 0, 0, FERRO)


# ---------------------------------------------------------------- soppalco e scala

def soppalco(c):
    assito(c, A - 0.03, BORDO + 0.10, C - 0.03, D + 0.03, Q, larga=0.24, travetti=0.9, passo=0.3)
    file = np.linspace(C - 0.03, D + 0.03, 34)
    for a, b in zip(file[:-1], file[1:]):  # il sotto delle assi: è il soffitto del banco
        c.aggiungi("tavole", [(A, a + 0.003, Q - 0.042), (BORDO, a + 0.003, Q - 0.042), (BORDO, b - 0.003, Q - 0.042), (A, b - 0.003, Q - 0.042)], [[3, 2, 1, 0]],
                   np.array([[(b, 0), (b, 3.4), (a, 3.4), (a, 0)]]) + c.caso.random(2), MIELE * (0.88, 0.85, 0.82) * c.a_caso(0.78, 1.0), False)
    for y in np.linspace(C + 0.35, D - 0.35, 8):
        trave_vera(c, (A - 0.04, y, Q - 0.145), (BORDO - 0.10, y, Q - 0.145), 0.15, 0.20, QUERCIA * c.a_caso(0.86, 1.0), spacchi=2, ascia=0.004, passo=0.08, teste=False)
    trave_vera(c, (BORDO, C - 0.04, Q - 0.17), (BORDO, D + 0.04, Q - 0.17), 0.24, 0.30, QUERCIA * 0.96, spacchi=3, ascia=0.006, tondo=0.018, passo=0.07, storta=0.010, teste=False)
    trave_vera(c, (BORDO, META, Z), (BORDO, META, Q - 0.31), 0.25, 0.25, QUERCIA * 0.98, su=(1, 0, 0), spacchi=3, ascia=0.006, tondo=0.022, passo=0.06)
    blocco(c, "pietra", (0.34, 0.34, 0.06), (BORDO - 0.17, META - 0.17, Z - 0.012), 0.015, 0.08, 0.002, 0.004, tinta_pietra(c, 0.9))
    for v in (-1, 1):  # saette: tengono dritto il pilastro
        saetta(c, (BORDO, META + v * 0.10, Q - 1.05), (BORDO, META + v * 0.78, Q - 0.30), 0.12, 0.13, QUERCIA * 0.95, spacchi=1, ascia=0.004)
        cavicchio(c, (BORDO + 0.128, META + v * 0.05, Q - 0.40), (1, 0, 0), 0.016, 0.012)
    # la balaustra
    y1 = SCALA[2] - 0.06
    for y in np.arange(C + 0.24, y1 - 0.2, 0.31):
        trave_vera(c, (BORDO, y, Q - 0.01), (BORDO, y, Q + 0.93), 0.082, 0.082, QUERCIA * c.a_caso(0.90, 1.05), su=(1, 0, 0), spacchi=0, ascia=0.003, passo=0.12, teste=False)
    trave_vera(c, (BORDO, C, Q + 0.97), (BORDO, y1, Q + 0.97), 0.13, 0.095, QUERCIA, spacchi=2, ascia=0.003, passo=0.08)
    trave_vera(c, (BORDO, y1, Q - 0.01), (BORDO, y1, Q + 1.10), 0.135, 0.135, QUERCIA, su=(1, 0, 0), spacchi=1, ascia=0.003)
    for i, y in enumerate((55.75, 57.65, 59.55)):
        letto(c, y, (0.34, 0.45, 0.58) if i != 1 else OCRA * 1.05)


def letto(c, y, coperta):
    """Una branda di tavole con il pagliericcio: testa al muro, il baule accanto; ai piedi resta un corridoio di 1,40 m."""
    x0, x1, w = A + 0.04, A + 1.97, 0.95
    for x in (x0 + 0.04, x1 - 0.04):
        for v in (0.04, w - 0.04):
            trave_vera(c, (x, y + v, Q), (x, y + v, Q + (0.78 if x < A + 1 else 0.46)), 0.07, 0.07, MIELE * 0.8, su=(1, 0, 0), spacchi=0, ascia=0.002, passo=0.12)
    for v in (0.02, w - 0.045):
        tavola(c, (x1 - x0 - 0.08, 0.026, 0.17), (x0 + 0.04, y + v, Q + 0.20), MIELE * 0.86, passo=0.3)
    for x, h in ((x0 + 0.01, 0.50), (x1 - 0.036, 0.20)):
        tavola(c, (0.026, w - 0.08, h), (x, y + 0.04, Q + 0.20), MIELE * 0.86, passo=0.3, fibra=1)
    def gonfio(cx, cy, hx, hy, z, alto, colore, n=30, m=20, seme=5, tinta=None):
        u, v = (q.ravel() for q in np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij"))
        g = (np.clip(1 - np.abs(u) ** 8, 0, 1) * np.clip(1 - np.abs(v) ** 6, 0, 1)) ** 0.45
        p = np.stack([cx + u * hx, cy + v * hy, 0 * u], 1)
        p[:, 2] = z + g * alto + (0.012 * onda(p, seme, 0.32) + 0.006 * onda(p, seme + 1, 0.11)) * g
        stoffa(c, p, n, m, (2 * hx, 2 * hy), colore, tinta)
    s = int(y * 10)
    gonfio((x0 + x1) / 2, y + w / 2, 0.89, 0.41, Q + 0.30, 0.17, LINO * 0.93, seme=s)
    gonfio(x0 + 0.30, y + w / 2, 0.19, 0.32, Q + 0.42, 0.13, LINO * 1.05, 18, 20, seme=s + 3)
    gonfio(x0 + 1.26, y + w / 2, 0.63, 0.475, Q + 0.315, 0.185, coperta, 40, 34, seme=s + 6,
           tinta=lambda g, col: col * np.where((np.abs(g[:, :1] - 0.12) < 0.03) | (np.abs(g[:, :1] - 0.20) < 0.012), 1.7, 1.0))
    x, y = A + 0.10, y + 0.98
    for h in (0.0, 0.17):
        for v in (0.17, 0.75):
            tavola(c, (0.40, 0.024, 0.165), (x, y + v, Q + 0.002 + h), QUERCIA * 0.9, passo=0.2)
        for u in (0.0, 0.378):
            tavola(c, (0.024, 0.604, 0.165), (x + u, y + 0.17, Q + 0.002 + h), QUERCIA * 0.9, passo=0.2, fibra=1)
    for i in range(2):
        tavola(c, (0.215, 0.66, 0.026), (x - 0.01 + i * 0.217, y + 0.142, Q + 0.337), QUERCIA, passo=0.2, fibra=1)


def scala(c):
    """Comoda, da locanda: pedate larghe, consumate al centro; il corrimano è lucido di mani."""
    piede, cima, y0, y1, n = SCALA
    ped, alz = (piede - cima) / (n - 1), (Q - Z) / n
    pende = np.array([-(piede - cima), 0, Q - Z - alz])
    pende /= np.linalg.norm(pende)
    for y in (y0 + 0.035, y1 - 0.035):  # i cosciali
        a = np.array([piede + 0.13, y, Z + 0.03])
        trave_vera(c, a, a + pende * ((piede + 0.13 - cima - 0.10) / -pende[0]), 0.075, 0.34, QUERCIA * 1.0, spacchi=2, ascia=0.004, passo=0.07, storta=0.005)
    for i in range(1, n):
        x, z = piede - (i - 1) * ped, Z + i * alz

        def porta(p, x=x, z=z):
            v = p[:, 1] / (y1 - y0 - 0.14) * 2 - 1
            scavo = 0.014 * np.exp(-(v / 0.42) ** 2) * (p[:, 0] / ped) * (p[:, 2] > 0.03)
            return np.stack([x - ped + p[:, 0], y0 + 0.07 + p[:, 1], z - 0.046 + p[:, 2] - scavo], 1)

        blocco(c, "tavole", (ped + 0.03, y1 - y0 - 0.14, 0.046), porta, 0.012, 0.08, 0.0008, 0.0015, MIELE * c.a_caso(0.80, 0.96), fibra=1)
        tavola(c, (0.022, y1 - y0 - 0.14, alz - 0.044), (x - 0.022, y0 + 0.07, z - alz), QUERCIA * 0.95, passo=0.3, fibra=1)
    alto = lambda x: Z + (piede - x) / ped * alz + alz
    for i in range(1, n - 1):
        x = piede - (i - 0.5) * ped
        trave_vera(c, (x, y0 + 0.035, alto(x) - 0.13), (x, y0 + 0.035, alto(x) + 0.88), 0.075, 0.075, QUERCIA * c.a_caso(0.9, 1.05), su=(1, 0, 0), spacchi=0, ascia=0.003, passo=0.12, teste=False)
    trave_vera(c, (piede + 0.06, y0 + 0.035, alto(piede + 0.06) + 0.90), (cima, y0 + 0.035, alto(cima) + 0.90), 0.095, 0.085, QUERCIA * 1.02, spacchi=1, ascia=0.002, tondo=0.022)
    trave_vera(c, (piede + 0.12, y0 + 0.035, Z), (piede + 0.12, y0 + 0.035, Z + 1.24), 0.15, 0.15, QUERCIA, su=(1, 0, 0), spacchi=2, ascia=0.004)
    tornito(c, [(0.095, 0), (0.098, 0.018), (0.080, 0.032), (0.062, 0.040), (0.070, 0.065), (0.058, 0.098), (0.0, 0.118)], messo(piede + 0.12, y0 + 0.035, Z + 1.235), "legno", QUERCIA * 1.1, 24)
    # la dispensa nel sottoscala: tavolato fino al cosciale, con lo sportello
    sotto = lambda x: min(2.02, alto(x) - alz - 0.30 - Z)
    x, y = cima + 0.13, y0 + 0.095
    p0, p1 = 15.30, 16.08
    while x < 18.45:
        w = c.a_caso(0.13, 0.19)
        if x < p0 < x + w + 0.06:
            w = p0 - x
        if p0 <= x < p1:
            x = p1
            continue
        h = sotto(x + w)
        tavola(c, (w - 0.004, 0.026, h), (x, y, Z), MIELE * (0.86, 0.82, 0.80), passo=0.25, fibra=2)
        x += w
    prima = {k: len(q) for k, q in c.parti.items()}
    anta_a_doghe(c, p1 - p0 - 0.012, 1.90, messo(p0 + 0.006, y + 0.004, Z + 0.03), colore=MIELE * (0.92, 0.88, 0.84), traverse=(0.10, 0.80), cinghie=True, anello_a=(0.66, 0.98))
    q = np.eye(3)
    if np.linalg.det(q) < 0:
        rigira(c, prima)
    tavola(c, (p1 - p0, 0.026, 0.085), (p0, y, Z + 1.935), MIELE * 0.8, passo=0.25)
    for i in range(7):
        w = (D - y) / 7
        tavola(c, (1.52, w - 0.004, 0.028), (cima + 0.10, y + i * w, Z + 2.02), MIELE * 0.8, passo=0.4)
        tavola(c, (0.026, w - 0.004, 2.0), (cima + 0.13, y + i * w, Z), MIELE * 0.8, passo=0.4, fibra=2)
    for i, xx in enumerate((15.35, 15.72, 16.05)):  # le scorte che non stanno dentro
        brocca(c, (xx, y + 0.30 + 0.1 * (i % 2), Z + 2.05), 0.34 + 0.04 * i, 0.13, 0.06, manici=2, gira=i * 0.8)


# ---------------------------------------------------------------- banco

def bancone(c):
    x0, x1, y0, y1 = 14.0, 14.62, 57.3, 60.6
    file = np.linspace(y0, y1, 23)
    for i, (a, b) in enumerate(zip(file[:-1], file[1:])):  # la fronte: doghe con il battitacco
        tavola(c, (0.030, b - a - 0.004, 0.96), (x1 - 0.03, a, Z + 0.04), MIELE * (0.88, 0.84, 0.80), passo=0.2, fibra=2)
    for y in (y0, y1 - 0.03):
        for i in range(4):
            w = (x1 - x0 - 0.03) / 4
            tavola(c, (w - 0.004, 0.030, 0.96), (x0 + i * w, y, Z + 0.04), MIELE * (0.88, 0.84, 0.80), passo=0.2, fibra=2)
    for y in (y0 + 0.04, 58.45, 59.65, y1 - 0.04):
        trave_vera(c, (x0 + 0.05, y, Z), (x0 + 0.05, y, Z + 1.0), 0.09, 0.075, QUERCIA * 0.9, su=(1, 0, 0), spacchi=1, ascia=0.002)
        trave_vera(c, (x1 + 0.012, y, Z), (x1 + 0.012, y, Z + 1.0), 0.030, 0.10, QUERCIA * 0.95, su=(0, 1, 0), spacchi=0, ascia=0.002)
    trave_vera(c, (x1 + 0.01, y0 - 0.01, Z + 0.06), (x1 + 0.01, y1 + 0.01, Z + 0.06), 0.045, 0.12, QUERCIA * 0.85, spacchi=1, ascia=0.002)
    trave_vera(c, (x1 + 0.004, y0 - 0.01, Z + 0.955), (x1 + 0.004, y1 + 0.01, Z + 0.955), 0.04, 0.09, QUERCIA * 0.9, spacchi=1, ascia=0.002)
    for w0 in (0.0, 0.395):  # due tavoloni di quercia: 1,08 di altezza; dietro restano 1,20 m fino alle spine delle botti
        tavola(c, (0.39, y1 - y0 + 0.26, 0.072), (x0 - 0.03 + w0, y0 - 0.13, Z + 1.008), MIELE * (0.98, 0.95, 0.90), passo=0.09, fibra=1, tondo=0.018, conca=0.002)
    tavola(c, (0.46, y1 - y0 - 0.12, 0.028), (x0 + 0.03, y0 + 0.06, Z + 0.52), MIELE * 0.8, passo=0.3, fibra=1)
    filo_grosso(c, np.stack([np.full(12, x1 + 0.115), np.linspace(y0 + 0.02, y1 - 0.02, 12), np.full(12, Z + 0.18)], 1), np.full(12, 0.019), "ferro", FERRO, 12)
    for y in np.linspace(y0 + 0.18, y1 - 0.18, 5):
        filo(c, [(x1 + 0.115, y, Z + 0.18), (x1 + 0.07, y, Z + 0.20), (x1 + 0.02, y, Z + 0.21)], 0.010, "ferro", FERRO, 7)
    z = Z + 1.082
    for x, y, h, r, col in ((14.22, 57.72, 0.30, 0.115, (0.72, 0.38, 0.23)), (14.30, 58.02, 0.25, 0.10, (0.66, 0.35, 0.22)), (14.26, 60.18, 0.29, 0.11, (0.76, 0.42, 0.26))):
        brocca(c, (x, y, z), h, r, 0.055, col, gira=c.a_caso(0, 6))
    for x, y in ((14.30, 58.50), (14.18, 58.62), (14.36, 58.70), (14.24, 58.80), (14.38, 58.88), (14.40, 59.98)):
        bicchiere(c, (x, y, z))
    # uno straccio lasciato sul banco e il tagliere del pane
    tavola(c, (0.24, 0.36, 0.024), (14.05, 59.10, z), MIELE * 1.05, passo=0.1, fibra=1, tondo=0.008)
    pane(c, (14.16, 59.27, z + 0.024), 0.10)


def bicchiere(c, dove, k=1.0):
    pr = np.array([(0, 0), (0.030, 0), (0.034, 0.006), (0.036, 0.05), (0.042, 0.088), (0.044, 0.096), (0.039, 0.096), (0.034, 0.05), (0.028, 0.012), (0, 0.012)]) * k * c.a_caso(0.92, 1.08)
    tornito(c, pr, messo(*dove), "coccio", np.array([0.70, 0.40, 0.25]) * c.a_caso(0.85, 1.12), 20)


def pane(c, dove, r):
    t = np.linspace(-math.pi / 2, math.pi / 2, 13)
    pr = np.stack([np.cos(t) * r, np.maximum(np.sin(t) * r * 0.65, -0.02) + 0.02], 1)
    tornito(c, pr, lambda p: p * (0.9, 1.35, 1) + np.array(dove), "coccio", (0.70, 0.46, 0.24), 26, np.stack([(0.62, 0.39, 0.19)] * 7 + [(0.74, 0.52, 0.28)] * 3 + [(0.80, 0.62, 0.40)] * 3))


def botti(c):
    """Quattro botti coricate sulle selle, la spina verso chi mesce; sopra, le brocche che vanno in sala."""
    r, lunga = 0.41, 0.98
    ys = (57.45, 58.40, 59.35, 60.30)
    for y in ys:
        o = np.array([A + 0.09, y, Z + 0.90])
        giro = c.a_caso(0, 6)
        co, se = math.cos(giro), math.sin(giro)
        posa = lambda p, o=o, co=co, se=se: np.stack([p[:, 2], p[:, 0] * co - p[:, 1] * se, p[:, 0] * se + p[:, 1] * co], 1) + o
        botte(c, posa, r, lunga, 20)
        x = o[0] + lunga - 0.045
        filo_grosso(c, [(x, y, Z + 0.62), (x + 0.10, y, Z + 0.615), (x + 0.17, y, Z + 0.61)], [0.024, 0.021, 0.017], "tavole", MIELE * 0.9, 12)
        filo_grosso(c, [(x + 0.115, y, Z + 0.60), (x + 0.115, y, Z + 0.68), (x + 0.115, y, Z + 0.70)], [0.011, 0.012, 0.012], "tavole", MIELE * 0.8, 10)
        filo_grosso(c, [(x + 0.115, y - 0.040, Z + 0.705), (x + 0.115, y, Z + 0.712), (x + 0.115, y + 0.040, Z + 0.705)], [0.009, 0.013, 0.009], "tavole", MIELE * 0.8, 9)
        for xx in (A + 0.24, A + 0.90):  # la sella scavata
            for v in (-1, 1):
                trave_vera(c, (xx, y + v * 0.12, Z + 0.49), (xx, y + v * 0.40, Z + 0.66), 0.10, 0.12, QUERCIA * 0.85, spacchi=0, ascia=0.003)
    for xx in (A + 0.24, A + 0.90):
        trave_vera(c, (xx, ys[0] - 0.48, Z + 0.42), (xx, ys[-1] + 0.48, Z + 0.42), 0.12, 0.13, QUERCIA * 0.9, spacchi=2, ascia=0.004)
        for y in np.linspace(ys[0] - 0.42, ys[-1] + 0.42, 5):
            trave_vera(c, (xx, y, Z), (xx, y, Z + 0.36), 0.11, 0.11, QUERCIA * 0.85, su=(1, 0, 0), spacchi=1, ascia=0.003)
    # sotto le spine la doccia che raccoglie le gocce
    tavola(c, (0.16, ys[-1] - ys[0] + 0.5, 0.02), (A + 1.10, ys[0] - 0.25, Z + 0.20), QUERCIA * 0.8, passo=0.3, fibra=1)
    for y in (ys[0] - 0.2, META, ys[-1] + 0.2):
        blocco(c, "tavole", (0.12, 0.03, 0.20), (A + 1.12, y, Z), 0.004, 0.2, 0, 0.001, QUERCIA * 0.75)
    for dx in (0.0, 0.155):
        tavola(c, (0.02, ys[-1] - ys[0] + 0.5, 0.055), (A + 1.09 + dx, ys[0] - 0.25, Z + 0.20), QUERCIA * 0.8, passo=0.3, fibra=1)
    for h in (1.62, 2.18):
        tavola(c, (0.30, 4.1, 0.036), (A + 0.012, 56.95, Z + h), QUERCIA, passo=0.12, fibra=1)
        for y in (57.15, 58.35, 59.65, 60.85):
            trave_vera(c, (A + 0.03, y, Z + h - 0.24), (A + 0.03, y, Z + h), 0.05, 0.05, QUERCIA * 0.9, su=(0, 1, 0), spacchi=0, ascia=0.002)
            trave_vera(c, (A + 0.03, y, Z + h - 0.21), (A + 0.26, y, Z + h - 0.015), 0.045, 0.05, QUERCIA * 0.9, spacchi=0, ascia=0.002)
    stoviglie = Cantiere(900)  # un caso suo: escono identiche a quelle che `stoviglie.py` mette nel modello finito
    importlib.import_module("stoviglie").mensole_locanda(stoviglie)
    for m, pezzi in stoviglie.parti.items():
        c.parti[m] += pezzi


# ---------------------------------------------------------------- camino

FX0, FX1, FY0, FY1 = 23.45, B, META - 1.55, META + 1.55  # bocca e spalle


def cappa_a(t):
    """Il filo della cappa a quota t (0 la trave, 1 il tetto): davanti, e i due fianchi."""
    k = t + 0.06 * np.sin(t * math.pi)
    return FX0 - 0.03 + 0.60 * k, FY0 - 0.08 + 0.86 * k, FY1 + 0.08 - 0.86 * k


def coperte(p):
    """Punti dei muri nascosti dietro la cappa e il camino: nessuno li vede e sono al buio."""
    t = np.clip((p[:, 2] - Z - 2.05) / (COLMO - 1.0 - Z - 2.05), 0, 1)
    x, y0, y1 = cappa_a(t)
    return (p[:, 2] > Z + 2.08) & (p[:, 0] > x + 0.05) & (p[:, 1] > y0 + 0.05) & (p[:, 1] < y1 - 0.05) | malta(p)


def malta(p):
    """La malta dello zoccolo, mezzo palmo dietro il filo delle pietre: i suoi punti cadono quasi tutti dietro un sasso e verrebbero neri, e con
    loro i giunti. Prende la luce delle pietre accanto, come il fondo delle lastre (`con_i_fondi` in cuoci_luce.py)."""
    muro = np.min([np.abs(p[:, 0] - (A - 0.015)), np.abs(p[:, 0] - (B + 0.015)), np.abs(p[:, 1] - (C - 0.015)), np.abs(p[:, 1] - (D + 0.015))], 0)
    return (muro < 0.0045) & (p[:, 2] < Z + ZOCCOLO + 0.02)


def focolare(c):
    # la pedana: due corsi e lastre consumate dove ci si siede
    px = 23.10
    for z, h in ((0.0, 0.13), (0.13, 0.11)):
        for a, b in zip(*(lambda t: (t[:-1], t[1:]))(np.r_[FY0 - 0.12, np.sort(c.caso.uniform(FY0 + 0.2, FY1 - 0.2, 5)), FY1 + 0.12])):
            if b - a > 0.06:
                blocco(c, "pietra", (0.30, b - a - 0.007, h - 0.006), (px, a, Z + z), 0.018, 0.08, 0.004, 0.008, tinta_pietra(c, 0.9), dentro=0.3)
        for y in (FY0 - 0.12, FY1 - 0.18):
            for a, b in ((px + 0.30, px + 0.86), (px + 0.86, B)):
                blocco(c, "pietra", (b - a - 0.007, 0.30, h - 0.006), (a, y, Z + z), 0.018, 0.08, 0.004, 0.008, tinta_pietra(c, 0.9), dentro=0.3)
    for i, (a, b) in enumerate(((0, 0.46), (0.46, 0.92), (0.92, B - px + 0.02))):
        t = np.linspace(FY0 - 0.14, FY1 + 0.14, 6 if i % 2 else 7)
        t[1:-1] += c.caso.uniform(-0.08, 0.08, len(t) - 2)
        for u, v in zip(t[:-1], t[1:]):
            blocco(c, "pietra", (b - a - 0.007, v - u - 0.007, 0.085), (px - (0.025 if i == 0 else 0) + a, u, Z + 0.235 - c.a_caso(0, 0.005)), 0.018, 0.08, 0.004, 0.007, tinta_pietra(c, 0.93), dentro=0.35)
    # le spalle di pietra
    for y in (FY0, FY1 - 0.44):
        z = 0.32
        for i, h in enumerate((0.27, 0.22, 0.30, 0.24, 0.27, 0.15)):
            taglio = 0.42 if i % 2 else 0.60
            for a, b in ((FX0, FX0 + taglio), (FX0 + taglio, B + 0.02)):
                blocco(c, "pietra", (b - a - 0.008, 0.44 + c.a_caso(-0.012, 0.012), h - 0.008), (a, y, Z + z), 0.026, 0.09, 0.005, 0.010, tinta_pietra(c, 0.98), dentro=0.3)
            z += h
        c.aggiungi("pietra", [(FX0 + 0.03, y + 0.03, Z + 0.32), (B, y + 0.03, Z + 0.32), (B, y + 0.03, Z + 1.78), (FX0 + 0.03, y + 0.03, Z + 1.78)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1.4), (0, 1.4)]], (0.4, 0.37, 0.33), False)
        c.aggiungi("pietra", [(FX0 + 0.03, y + 0.41, Z + 0.32), (B, y + 0.41, Z + 0.32), (B, y + 0.41, Z + 1.78), (FX0 + 0.03, y + 0.41, Z + 1.78)], [[3, 2, 1, 0]], [[(0, 1.4), (1, 1.4), (1, 0), (0, 0)]], (0.4, 0.37, 0.33), False)
        c.aggiungi("pietra", [(FX0 + 0.03, y + 0.02, Z + 0.32), (FX0 + 0.03, y + 0.42, Z + 0.32), (FX0 + 0.03, y + 0.42, Z + 1.78), (FX0 + 0.03, y + 0.02, Z + 1.78)], [[3, 2, 1, 0]], [[(0, 1.4), (.4, 1.4), (.4, 0), (0, 0)]], (0.4, 0.37, 0.33), False)
    # il fondo, pietre piatte messe di coltello
    z = 0.32
    while z < 2.2:
        h = c.a_caso(0.13, 0.17)
        y = FY0 + 0.42 - c.a_caso(0, 0.2)
        while y < FY1 - 0.42:
            w = c.a_caso(0.2, 0.38)
            blocco(c, "pietra", (0.09, w - 0.008, h - 0.007), (B - 0.10 - c.a_caso(0, 0.010), y, Z + z), 0.014, 0.09, 0.003, 0.005, tinta_pietra(c, 0.78), dentro=0.4, senza=((0, 1),))
            y += w
        z += h
    c.aggiungi("pietra", [(B - 0.035, FY0, Z + 0.3), (B - 0.035, FY1, Z + 0.3), (B - 0.035, FY1, Z + 2.3), (B - 0.035, FY0, Z + 2.3)], [[3, 2, 1, 0]], [[(0, 2), (3, 2), (3, 0), (0, 0)]], (0.10, 0.09, 0.08), False)
    # la trave della cappa: un tronco di quercia intero
    trave_vera(c, (FX0 + 0.02, FY0 - 0.12, Z + 1.92), (FX0 + 0.02, FY1 + 0.12, Z + 1.92), 0.30, 0.29, QUERCIA * 0.92, spacchi=4, ascia=0.007, tondo=0.024, passo=0.045, storta=0.012)
    for y in (FY0 + 0.02, FY1 - 0.02):
        trave_vera(c, (FX0 + 0.12, y, Z + 1.90), (B + 0.02, y, Z + 1.90), 0.17, 0.25, QUERCIA * 0.9, spacchi=2, ascia=0.005, passo=0.06)
        cavicchio(c, (FX0 - 0.132, y, Z + 1.93), (-1, 0, 0), 0.030, 0.022, QUERCIA * 0.75)
    # la cappa di calce, dalla trave al tetto; dentro è nera
    zb, zc = Z + 2.05, float(tetto_a(META)) - 1.0
    n, m = 30, 46
    for faccia in ("davanti", "sud", "nord", "dentro", "dentro sud", "dentro nord"):
        u, t = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"))
        x, y0, y1 = cappa_a(t)
        z = zb + (zc - zb) * t
        if faccia == "davanti":
            p = np.stack([x, y1 + (y0 - y1) * u, z], 1)
        elif faccia == "sud":
            p = np.stack([x + (B + 0.02 - x) * u, y0, z], 1)
        elif faccia == "nord":
            p = np.stack([B + 0.02 + (x - B - 0.02) * u, y1, z], 1)
        elif faccia == "dentro":
            p = np.stack([x + 0.10, y0 + 0.1 + (y1 - y0 - 0.2) * u, z], 1)
        elif faccia == "dentro sud":
            p = np.stack([B + (x + 0.1 - B) * u, y0 + 0.10, z], 1)
        else:
            p = np.stack([x + 0.1 + (B - x - 0.1) * u, y1 - 0.10, z], 1)
        normale = {"davanti": (-1, 0, 0), "dentro": (1, 0, 0), "sud": (0, -1, 0), "nord": (0, 1, 0), "dentro sud": (0, 1, 0), "dentro nord": (0, -1, 0)}[faccia]
        p = p + (onda(p, 71, 0.8) * 0.012 + onda(p, 72, 0.25) * 0.004)[:, None] * np.array(normale)
        f = np.array([[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)])
        a, b, d = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]
        if (np.cross(b - a, d - a) @ np.array(normale)).sum() < 0:
            f = f[:, ::-1]
        # metri veri anche dove la cappa si stringe
        uv = np.stack([p[:, 1 if faccia in ("davanti", "dentro") else 0], z], 1)[f] + c.caso.random(2)
        fuori = np.array([0.97, 0.67, 0.56]) * (1 - 0.10 * t + 0.06 * onda(p, 73, 0.9) + 0.03 * onda(p, 74, 0.3))[:, None]
        c.aggiungi("calce", p, f, uv, fuori if not faccia.startswith("dentro") else (0.13, 0.11, 0.09))
    # il fuoco: alari di ferro, ceppi grossi a traverso
    fx, fy, fz = FUOCO
    for v in (-1, 1):
        y = fy + v * 0.34
        filo_grosso(c, [(fx - 0.38, y, fz + 0.02), (fx - 0.36, y, fz + 0.055), (fx, y, fz + 0.06), (fx + 0.30, y, fz + 0.055), (fx + 0.31, y, fz - 0.09)], np.full(5, 0.014), "ferro", FERRO, 8)
        filo_grosso(c, [(fx - 0.36, y - 0.09, fz - 0.10), (fx - 0.36, y - 0.05, fz + 0.01), (fx - 0.36, y, fz + 0.045), (fx - 0.36, y + 0.05, fz + 0.01), (fx - 0.36, y + 0.09, fz - 0.10)], np.full(5, 0.013), "ferro", FERRO, 8)
        filo_grosso(c, [(fx - 0.36, y, fz + 0.04), (fx - 0.36, y, fz + 0.24)], [0.014, 0.011], "ferro", FERRO, 8)
        tornito(c, [(0, 0), (0.018, 0.004), (0.025, 0.022), (0.018, 0.040), (0, 0.045)], messo(fx - 0.36, y, fz + 0.235), "ferro", FERRO, 14)
    for x, z, a, b, r, g in ((0.10, 0.125, -0.52, 0.50, 0.072, 0.05), (-0.09, 0.12, -0.47, 0.49, 0.062, -0.06), (0.02, 0.225, -0.42, 0.40, 0.055, 0.14)):
        ceppo(c, (fx + x - g, fy + a, fz + z), (fx + x + g, fy + b, fz + z + 0.01), r, (0.18, 0.15, 0.13), (0.34, 0.27, 0.22), arso=True)
    # la spranga e il paiolo alla catena, scostato dalla fiamma viva
    filo_grosso(c, [(fx, FY0 + 0.40, Z + 1.62), (fx, FY1 - 0.40, Z + 1.62)], [0.016, 0.016], "ferro", FERRO, 10)
    kx, ky, kz = fx, fy + 0.46, Z + 0.86
    k = 1.32
    tornito(c, np.array([(0, 0), (0.035, 0.001), (0.068, 0.007), (0.098, 0.020), (0.123, 0.040), (0.140, 0.067), (0.149, 0.097), (0.149, 0.125), (0.143, 0.152), (0.134, 0.175), (0.128, 0.190), (0.133, 0.199), (0.140, 0.205), (0.142, 0.213), (0.132, 0.213), (0.120, 0.19), (0.132, 0.15), (0.13, 0.12), (0, 0.12)]) * k,
            messo(kx, ky, kz), "ferro", (0.20, 0.185, 0.175), 56)
    t = np.linspace(0, math.pi, 17)
    filo(c, np.stack([np.full(17, kx), ky + 0.19 * np.cos(t), kz + 0.24 + 0.22 * np.sin(t)], 1), 0.007, "ferro", (0.14, 0.13, 0.12), 7)
    z, i = kz + 0.475, 0
    while z < Z + 1.62:
        gira = (lambda p, z=z: p + (kx, ky, z)) if i % 2 else (lambda p, z=z: p[:, [1, 0, 2]] * (1, -1, 1) + (kx, ky, z))
        anello(c, np.zeros(3), 0.020, 0.0050, gira, "ferro", (0.15, 0.14, 0.13), 10, 5, 1.6)
        z, i = z + 0.052, i + 1


def legna(c):
    """La scorta, a un braccio dal fuoco, fra due ritti."""
    x0, y0, y1 = 23.72, FY1 + 0.30, 62.98
    for y in (y0 - 0.05, y1 + 0.05):
        for x in (x0 + 0.05, B - 0.10):
            trave_vera(c, (x, y, Z), (x, y, Z + 0.86), 0.075, 0.075, QUERCIA * 0.85, su=(1, 0, 0), spacchi=1, ascia=0.003)
    for x in (x0 + 0.10, B - 0.18):
        trave_vera(c, (x, y0 - 0.05, Z + 0.03), (x, y1 + 0.05, Z + 0.03), 0.07, 0.06, QUERCIA * 0.8, spacchi=0, ascia=0.003)
    for h in range(5):
        y = y0 + (0.075 if h % 2 else 0.0) + 0.07
        while y < y1 - 0.05:
            r = c.a_caso(0.058, 0.076)
            ceppo(c, (x0 + c.a_caso(-0.03, 0.04), y, Z + 0.135 + h * 0.128), (B - 0.03, y + c.a_caso(-0.01, 0.01), Z + 0.135 + h * 0.128), r, spaccato=c.caso.random() < 0.35, fitto=0.4)
            y += 2 * r + 0.012


# ---------------------------------------------------------------- arredo

def candela(c, dove, alta=0.14, piatto=True):
    x, y, z = dove
    if piatto:
        tornito(c, [(0, 0), (0.050, 0), (0.066, 0.012), (0.063, 0.014), (0.045, 0.006), (0, 0.006)], messo(x, y, z), "ferro", FERRO, 20)
    r = 0.021
    tornito(c, [(r * 1.25, 0.004), (r * 1.05, 0.02), (r, alta * 0.5), (r * 0.98, alta - 0.004), (r * 0.80, alta), (r * 0.35, alta - 0.006), (0, alta - 0.007)], messo(x, y, z), "calce", CERA, 14)
    for a in c.caso.uniform(0, 6.28, 3):  # colature
        g = np.array([math.cos(a), math.sin(a)]) * r
        l = c.a_caso(0.4, 0.8) * alta
        filo(c, [(x + g[0] * 0.96, y + g[1] * 0.96, z + alta - 0.003), (x + g[0] * 1.02, y + g[1] * 1.02, z + alta - l * 0.6), (x + g[0] * 1.04, y + g[1] * 1.04, z + alta - l)], 0.0042, "calce", CERA, 6)
    filo(c, [(x, y, z + alta - 0.008), (x + 0.001, y, z + alta + 0.010)], 0.0014, "ferro", (0.05, 0.04, 0.035), 5)


def tavolone(c, x0, x1, y0, y1, alto, n=3, gambe=0.12):
    w = (y1 - y0) / n
    for i in range(n):
        tavola(c, (x1 - x0 + c.a_caso(-0.015, 0.015), w - 0.004, 0.058), (x0, y0 + i * w, Z + alto - 0.058), MIELE * (0.96, 0.92, 0.87), passo=0.09, conca=0.002, tondo=0.012)
    for x in (x0 + 0.24, x1 - 0.24):
        trave_vera(c, (x, y0 + 0.05, Z + alto - 0.105), (x, y1 - 0.05, Z + alto - 0.105), 0.09, 0.09, MIELE * 0.82, spacchi=1, ascia=0.003)
        for y, v in ((y0 + 0.12, -1), (y1 - 0.12, 1)):
            trave_vera(c, (x, y + v * 0.05, Z), (x, y, Z + alto - 0.14), gambe, gambe * 0.85, MIELE * 0.86, su=(1, 0, 0), spacchi=2, ascia=0.003, tondo=0.016)
        trave_vera(c, (x, y0 + 0.13, Z + 0.17), (x, y1 - 0.13, Z + 0.17), 0.055, 0.085, MIELE * 0.8, spacchi=0, ascia=0.003)
    ym = (y0 + y1) / 2
    trave_vera(c, (x0 + 0.18, ym, Z + 0.215), (x1 - 0.18, ym, Z + 0.215), 0.05, 0.10, MIELE * 0.8, spacchi=1, ascia=0.003)
    for x in (x0 + 0.30, x1 - 0.30):
        cavicchio(c, (x, ym, Z + 0.215), (0, -1, 0), 0.013, 0.04, MIELE * 0.7)


def panca(c, x0, x1, y0, y1, alto=0.45):
    tavola(c, (x1 - x0, y1 - y0, 0.055), (x0, y0, Z + alto - 0.055), MIELE * (0.95, 0.91, 0.87), passo=0.08, conca=0.003, tondo=0.016)
    for x in (x0 + 0.20, x1 - 0.20):
        for y, v in ((y0 + 0.06, -1), (y1 - 0.06, 1)):
            trave_vera(c, (x, y + v * 0.045, Z), (x, y, Z + alto - 0.05), 0.085, 0.06, MIELE * 0.83, su=(1, 0, 0), spacchi=1, ascia=0.002)
        trave_vera(c, (x, y0 + 0.03, Z + 0.16), (x, y1 - 0.03, Z + 0.16), 0.045, 0.06, MIELE * 0.8, spacchi=0, ascia=0.002)
    trave_vera(c, (x0 + 0.15, (y0 + y1) / 2, Z + 0.20), (x1 - 0.15, (y0 + y1) / 2, Z + 0.20), 0.04, 0.065, MIELE * 0.8, spacchi=0, ascia=0.002)


def tavola_lunga(c):
    """Otto posti a un metro e mezzo dal camino: scalda le schiene e lascia passare chi serve."""
    x0, x1, y0, y1 = 19.5, 21.7, META - 0.46, META + 0.46
    tavolone(c, x0, x1, y0, y1, 0.78)
    panca(c, x0 + 0.08, x1 - 0.08, y0 - 0.58, y0 - 0.26)
    panca(c, x0 + 0.08, x1 - 0.08, y1 + 0.26, y1 + 0.58)
    z = Z + 0.782
    for x, y, r in ((19.95, 59.28, 0.115), (20.05, 59.78, 0.12), (21.05, 59.24, 0.115), (21.25, 59.76, 0.11)):
        ciotola(c, messo(x, y, z), r, 0.066, (0.62, 0.42, 0.27))
    brocca(c, (20.78, 59.52, z), 0.29, 0.112, 0.055, (0.72, 0.38, 0.23), 2, 0.6)
    candela(c, (20.45, 59.62, z), 0.15)
    for x, y in ((20.22, 59.30), (21.22, 59.48), (20.30, 59.88)):
        bicchiere(c, (x, y, z))
    pane(c, (20.55, 59.26, z), 0.095)


def tavoli_piccoli(c):
    # il tondo della finestra, per due: da qui si guarda chi arriva dal ponte
    x, y = 15.75, 56.55
    for i in range(4):
        a, b = -0.42 + i * 0.21, -0.42 + (i + 1) * 0.21
        def porta(p, a=a):
            u = np.clip(a + p[:, 0], -0.4195, 0.4195)
            corda = np.sqrt(0.42 ** 2 - u ** 2) + 0.004
            return np.stack([x + u, y + (p[:, 1] / 0.84 * 2 - 1) * corda, Z + 0.722 + p[:, 2]], 1)
        blocco(c, "tavole", (b - a - 0.004, 0.84, 0.048), porta, 0.008, 0.05, 0.0006, 0.0015, MIELE * c.a_caso(0.86, 1.0), fibra=1)
    tornito(c, [(0, 0.05), (0.060, 0.05), (0.062, 0.12), (0.048, 0.20), (0.056, 0.38), (0.050, 0.60), (0.085, 0.70), (0.085, 0.725), (0, 0.725)], messo(x, y, Z), "legno", QUERCIA * 1.05, 20)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.4
        trave_vera(c, (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), Z + 0.17), (x + 0.31 * math.cos(a), y + 0.31 * math.sin(a), Z + 0.03), 0.055, 0.07, QUERCIA, spacchi=0, ascia=0.002)
    z = Z + 0.772
    candela(c, (15.72, 56.42, z), 0.15)
    for dx, dy in ((-0.20, 0.06), (0.17, 0.12)):
        bicchiere(c, (x + dx, y + dy, z))
    sgabello(c, (15.12, 56.72, Z), 0.45, 0.175, gira=0.3)
    sgabello(c, (16.02, 57.18, Z), 0.45, 0.175, gira=1.1)
    # il tavolo d'angolo con la cassapanca a schienale
    tavolone(c, 21.55, 23.05, 62.25, 62.92, 0.76, n=2, gambe=0.09)
    x0, x1 = 21.35, 23.25
    tavola(c, (x1 - x0, 0.36, 0.045), (x0, D - 0.40, Z + 0.415), MIELE * 0.92, passo=0.09, conca=0.002, tondo=0.012)
    for i in range(3):
        tavola(c, (x1 - x0, 0.030, 0.185), (x0, D - 0.075 + 0.012 * (2 - i) * -0.5, Z + 0.52 + i * 0.19), MIELE * 0.86, passo=0.15)
    for xx in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
        trave_vera(c, (xx, D - 0.37, Z), (xx, D - 0.37, Z + 0.415), 0.07, 0.07, MIELE * 0.8, su=(1, 0, 0), spacchi=0, ascia=0.002)
        trave_vera(c, (xx, D - 0.055, Z), (xx, D - 0.055, Z + 1.13), 0.07, 0.05, MIELE * 0.8, su=(1, 0, 0), spacchi=1, ascia=0.002)
    tavola(c, (x1 - x0 + 0.04, 0.08, 0.035), (x0 - 0.02, D - 0.11, Z + 1.09), MIELE * 0.9, passo=0.15, tondo=0.010)
    z = Z + 0.762
    candela(c, (22.10, 62.62, z), 0.13)
    for x, y in ((21.85, 62.45), (22.45, 62.70), (22.62, 62.42)):
        bicchiere(c, (x, y, z))
    sgabello(c, (21.95, 61.88, Z), 0.44, 0.17, gira=0.7)
    sgabello(c, (22.72, 61.92, Z), 0.44, 0.17, gira=0.1)


def panca_alta(c):
    """Lo schienale alto ferma gli spifferi della porta: è il posto caldo, dorso al muro e fuoco a sinistra."""
    y0, y1 = 55.86, FY0 - 0.36
    x0, x1 = B - 0.62, B - 0.03
    for y in (y0, y1 - 0.045):  # fianchi sagomati
        for a, b, h in ((x0, x0 + 0.21, 1.02), (x0 + 0.21, x0 + 0.40, 1.20), (x0 + 0.40, x1, 1.72)):
            tavola(c, (b - a - 0.003, 0.045, h), (a, y, Z), QUERCIA * 1.05, passo=0.12, fibra=2, tondo=0.012)
        trave_vera(c, (x0 - 0.02, y + 0.022, Z + 1.035), (x0 + 0.23, y + 0.022, Z + 1.035), 0.075, 0.045, QUERCIA * 1.05, spacchi=0, ascia=0.002, tondo=0.016)
    n = 7
    w = (y1 - y0 - 0.09) / n
    for i in range(n):
        tavola(c, (0.026, w - 0.003, 1.55), (x1 - 0.055, y0 + 0.045 + i * w, Z + 0.14), QUERCIA * 1.05, passo=0.2, fibra=2)
    trave_vera(c, (x1 - 0.06, y0 - 0.03, Z + 1.74), (x1 - 0.06, y1 + 0.03, Z + 1.74), 0.11, 0.075, QUERCIA, spacchi=1, ascia=0.003, tondo=0.018)
    for i in range(3):  # la cassa sotto il sedile
        tavola(c, (0.028, y1 - y0 - 0.09, 0.118), (x0 + 0.03, y0 + 0.045, Z + 0.05 + i * 0.12), QUERCIA, passo=0.2, fibra=1)
    for i in range(2):
        tavola(c, (0.255, y1 - y0 - 0.09, 0.034), (x0 + 0.01 + i * 0.257, y0 + 0.045, Z + 0.415), QUERCIA * 1.05, passo=0.12, fibra=1)
    nu, nv = 24, 46
    u, v = (q.ravel() for q in np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij"))
    g = (np.clip(1 - np.abs(u) ** 5, 0, 1) * np.clip(1 - np.abs(v) ** 8, 0, 1)) ** 0.5
    p = np.stack([x0 + 0.28 + u * 0.235, (y0 + y1) / 2 + v * ((y1 - y0) / 2 - 0.07), 0 * u], 1)
    p[:, 2] = Z + 0.449 + g * (0.085 - 0.022 * np.exp(-((v + 0.35) / 0.3) ** 2 - (u / 0.7) ** 2)) + (0.005 * onda(p, 5, 0.15) + 0.002 * onda(p, 6, 0.06)) * g
    stoffa(c, p, nu, nv, (0.47, y1 - y0 - 0.14), OCRA * 1.02)


def mantelli(c):
    """Quelli della casa dei pescatori, girati sul muro della porta: sgocciolano sulla stessa vaschetta di pietra."""
    bozza = Cantiere(77)
    K.mantelle(bozza)
    tinte = (LINO / OCRA * 0.95, np.array([0.36, 0.47, 0.58]) / OCRA, OCRA / LINO * 1.1)
    for m, parti in bozza.parti.items():
        for p, f, u, col, l in parti:
            q = np.stack([23.86 - (p[:, 1] - 28.12) * 0.94, C + p[:, 0] - K.A, p[:, 2] - K.Z + Z], 1)
            if m == "panno":
                y = p[:, 1].mean()
                col = col * tinte[0 if y < 28.55 else 1 if y < 29.0 else 2]
            c.parti[m].append((q, f, u, col, l))


def remi(c):
    """I remi di chi dorme qui, in rastrelliera: ognuno riconosce il suo dal colore della pala."""
    x0, x1 = 20.28, 21.24
    for h in (1.02, 2.28):
        trave_vera(c, (x0, D - 0.055, Z + h), (x1, D - 0.055, Z + h), 0.13, 0.075, QUERCIA, spacchi=1, ascia=0.003)
    colori = ((0.90, 0.62, 0.24), (0.24, 0.47, 0.58), (0.68, 0.24, 0.16), (0.95, 0.88, 0.74), (0.32, 0.55, 0.36), (0.22, 0.42, 0.42))
    for i, col in enumerate(colori):
        x, y = x0 + 0.09 + i * 0.156, D - 0.165
        lungo = 3.05 + 0.05 * ((i * 5) % 3)
        s = np.linspace(0, lungo - 0.72, 14)
        filo_grosso(c, np.stack([x + 0 * s, y + 0.004 * np.sin(s * 2 + i), Z + 0.01 + s], 1), np.interp(s, [0, 0.09, 0.13, 0.5, lungo - 0.72], [0.022, 0.023, 0.017, 0.026, 0.020]), "tavole", MIELE * c.a_caso(0.86, 1.0), 10)
        t = np.linspace(0, 1, 12)
        w = 0.040 + 0.092 * liscia(0, 0.32, t) * (1 - 0.35 * liscia(0.86, 1, t))
        nastro(c, np.stack([x + 0 * t, y + 0 * t, Z + lungo - 0.74 + 0.74 * t], 1), (1.0, 0, 0), w, np.interp(t, [0, 0.3, 1], [0.034, 0.024, 0.014]), np.array(col), "vernice", smusso=0.006)
        for h in (1.02, 2.28):
            filo(c, [(x - 0.030, D - 0.11, Z + h + 0.01), (x - 0.026, y - 0.030, Z + h + 0.01), (x + 0.026, y - 0.030, Z + h + 0.01), (x + 0.030, D - 0.11, Z + h + 0.01)], 0.005, "corda", CORDA, 6)


def corona(c):
    """Si cala per accendere le candele: la corda corre su due carrucole e si lega al montante, dove si arriva da terra."""
    x, y, z = CORONA
    for i in range(4):  # quattro quarti di cerchio di rovere, legati di ferro
        a = np.linspace(0, math.pi / 2, 10) + i * math.pi / 2 + 0.55
        nastro(c, np.stack([x + RAGGIO * np.cos(a), y + RAGGIO * np.sin(a), 0 * a + z], 1), (0, 0, 1.0), 0.070, 0.085, QUERCIA * 0.95, "legno", smusso=0.007)
        g = i * math.pi / 2 + 0.55
        giro = lambda p, g=g: p @ np.array([[math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], [0, 0, 1]]) + (x, y, z)
        for h in (-0.0385, 0.0335):
            blocco(c, "ferro", (0.098, 0.16, 0.005), lambda p, h=h: giro(p + (RAGGIO - 0.049, -0.08, h)), 0.001, 0.05, 0, 0, FERRO)
        for q in (-0.0475, 0.0435):
            blocco(c, "ferro", (0.004, 0.16, 0.074), lambda p, q=q: giro(p + (RAGGIO + q, -0.08, -0.037)), 0.001, 0.05, 0, 0, FERRO)
    for q in CANDELE[:6]:
        tornito(c, [(0, 0), (0.050, 0), (0.064, 0.014), (0.060, 0.016), (0.044, 0.007), (0, 0.007)], messo(q[0], q[1], z + 0.036), "ferro", FERRO, 20)
        candela(c, (q[0], q[1], z + 0.042), 0.125, piatto=False)
    alto = np.array([x, y, z + 1.05])
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.82
        q = np.array([x + RAGGIO * math.cos(a), y + RAGGIO * math.sin(a), z + 0.03])
        ritorta(c, [q, (q + alto) / 2 + (0, 0, -0.012), alto], 0.0085)
        nodo(c, q - (0, 0, 0.03), (-math.sin(a), math.cos(a), 0), 0.052, 0.0085, 3)
    anello(c, np.zeros(3), 0.034, 0.008, lambda p: p + alto + (0, 0, 0.02), "ferro", FERRO, 20, 7)
    zt = CATENA + 0.14 + 0.09
    trave_vera(c, (17.28, y, zt), (20.02, y, zt), 0.17, 0.18, QUERCIA * 0.95, spacchi=2, ascia=0.005)
    def carrucola(q):
        tornito(c, [(0, -0.016), (0.052, -0.016), (0.056, -0.013), (0.045, 0), (0.056, 0.013), (0.052, 0.016), (0, 0.016)], lambda p: p[:, [0, 2, 1]] * (1, -1, 1) + q, "legno", QUERCIA, 24)
        for v in (-1, 1):
            blocco(c, "ferro", (0.03, 0.005, 0.18), (q[0] - 0.015, q[1] + v * 0.024 - 0.0025, q[2] - 0.02), 0.001, 0.2, 0, 0, FERRO)
        cavicchio(c, q - (0, 0.03, 0), (0, -1, 0), 0.010, 0.006, FERRO, "ferro")
    zp = zt - 0.17
    carrucola(np.array([x + 0.047, y, zp]))
    ritorta(c, [alto + (0, 0, 0.05), (x, y, (alto[2] + zp) / 2), (x, y, zp)], 0.0105)
    px, py = 19.70, D - 0.24  # scende accanto al montante di fondo
    carrucola(np.array([px, y, zp]))
    ritorta(c, [(x + 0.047, y, zp + 0.047), ((x + px) / 2, y, zp + 0.030), (px, y, zp + 0.047)], 0.0105)
    ritorta(c, [(px + 0.03, y, zp + 0.045), (px + 0.03, (y + py) / 2, zp + 0.02), (px + 0.03, py, zp + 0.045)], 0.0105)
    filo_grosso(c, [(px + 0.03, D, zp + 0.035), (px + 0.03, py - 0.03, zp + 0.035)], [0.018, 0.018], "tavole", QUERCIA, 10)
    zg = Z + 1.42
    ritorta(c, [(px + 0.03, py, zp + 0.04), (px + 0.035, py + 0.01, (zp + zg) / 2), (px + 0.10, D - 0.185, zg + 0.10)], 0.0105)
    gx = 19.9  # la galloccia sul montante, con la corda avvolta a otto
    filo_grosso(c, [(gx, D - 0.20, zg - 0.13), (gx, D - 0.215, zg), (gx, D - 0.20, zg + 0.13)], [0.012, 0.020, 0.012], "tavole", MIELE * 0.9, 10)
    blocco(c, "tavole", (0.05, 0.07, 0.07), (gx - 0.025, D - 0.21, zg - 0.035), 0.008, 0.05, 0, 0.001, MIELE * 0.85)
    t = np.linspace(0, 2 * math.pi * 5, 120)
    ritorta(c, np.stack([gx + 0.045 * np.sin(t), D - 0.222 - 0.0035 * t / math.pi - 0.010 * np.cos(2 * t), zg + 0.095 * np.sin(t / 1.0) * np.cos(t * 0.5 + 0.3)], 1), 0.0095)
    t = np.linspace(0, 2 * math.pi * 4, 90)
    ritorta(c, np.stack([gx + 0.075 * np.sin(t), D - 0.235 - 0.02 * t / 25, zg - 0.30 + 0.20 * np.cos(t)], 1), 0.0095)


# ---------------------------------------------------------------- tinte finali

def sporca(o):
    """Fuliggine sopra il fuoco, assi chiare dove si passa, bagnato alla porta e unto al banco; nell'alfa il bagnato."""
    m = o.data
    n = len(m.vertices)
    p, c, tinta = np.empty(n * 3), np.empty(n * 4), m.color_attributes["Color"]
    m.vertices.foreach_get("co", p)
    tinta.data.foreach_get("color", c)
    p, c = p.reshape(-1, 3), c.reshape(-1, 4)
    macchia = onda(p, 91, 0.6) * 0.5 + onda(p, 92, 0.2) * 0.3
    mat = np.zeros(n, int)
    for f in m.polygons:
        mat[list(f.vertices)] = f.material_index
    nomi = np.array([q.name.split(".")[0] for q in m.materials])[mat]
    d, z = p - FUOCO, p[:, 2] - Z
    bocca = (p[:, 0] > FX0 + 0.06) & (p[:, 1] > FY0 + 0.30) & (p[:, 1] < FY1 - 0.30) & (z > 0.30) & (z < 2.3)
    sale = np.exp(-(d[:, 1] / (0.62 + 0.20 * np.clip(d[:, 2], 0, 2))) ** 2)
    nero = np.where(bocca & (nomi == "pietra"), np.clip(0.22 + 0.72 * sale * liscia(-0.35, 0.25, d[:, 0]) + 0.30 * macchia, 0, 0.97), 0)
    nero *= 1 - 0.40 * np.exp(-(np.hypot(d[:, 1], d[:, 2] - 0.2) / 0.22) ** 2)
    orlo = (p[:, 0] < FX0 + 0.35) & (np.abs(d[:, 1]) < 1.6) & (z > 1.7) & (z < 3.4) & np.isin(nomi, ("calce", "legno"))
    nero = np.maximum(nero, np.where(orlo, np.exp(-(d[:, 1] / 0.62) ** 2) * liscia(0, 1, 1 - (z - 1.8) / 1.4) * np.clip(0.42 + 0.35 * macchia, 0, 1), 0))
    for q in CANDELE[:6]:  # il fumo delle candele sulla catena sopra
        nero = np.maximum(nero, 0)
    nero = np.clip(nero, 0, 0.97)[:, None]
    c[:, :3] = c[:, :3] * (1 - nero) + np.array([0.013, 0.010, 0.0085]) * nero
    arde = np.where(np.isin(nomi, ("corteccia", "tavole", "testa", "legno")) & bocca & (z < 0.85), np.clip(1.25 - np.abs(d[:, 1]) / 0.42 + macchia * 0.4, 0, 1), 0)[:, None]
    c[:, :3] = c[:, :3] * (1 - 0.985 * arde) + np.array([0.006, 0.005, 0.0045]) * arde
    cenere = np.where((nomi == "pietra") & (z > 0.29) & (z < 0.34), np.exp(-(np.hypot(d[:, 0] / 0.42, d[:, 1] / 0.62)) ** 4), 0)[:, None] * 0.75
    c[:, :3] = c[:, :3] * (1 - cenere) + np.array([0.42, 0.39, 0.36]) * cenere
    lastre = (nomi == "pietra") & (z < 0.03)
    umido = np.where(lastre, np.clip(1.1 * np.exp(-(((p[:, 0] - 18) / 1.2) ** 2 + ((p[:, 1] - C) / 1.2) ** 2)) + macchia * 0.55 - 0.2, 0, 1), 0)
    vasca = (nomi == "pietra") & (p[:, 0] > 22.4) & (p[:, 0] < 23.95) & (p[:, 1] < C + 0.40) & (z < 0.10)
    umido = np.maximum(umido, np.where(vasca, 0.85, 0))
    c[:, :3] *= (1 - 0.42 * umido)[:, None]
    assi = (nomi == "assi") & (z < 0.004)
    passi = usura(p) / 0.007
    c[:, :3] *= np.where(assi, 0.80 + 0.26 * passi + 0.10 * macchia, 1)[:, None]
    vino = np.where(assi, np.exp(-(((p[:, 0] - 13.0) / 0.5) ** 2)) * liscia(57.0, 57.5, p[:, 1]) * liscia(61.0, 60.5, p[:, 1]) * np.clip(0.35 + macchia, 0, 0.6), 0)
    c[:, :3] *= (1 - 0.5 * vino)[:, None]
    umido = np.maximum(umido, np.where(assi, np.maximum(0.28 * passi, 0.5 * vino), 0))
    piani = np.isin(nomi, ("tavole",)) & (((z > 1.05) & (z < 1.09) & (p[:, 0] < 14.9)) | ((z > 0.74) & (z < 0.79) & (p[:, 0] > 15.2)))
    umido = np.maximum(umido, np.where(piani, np.clip(0.20 + 0.45 * macchia, 0, 0.45), 0))
    c[:, :3] *= np.where(piani, 1 + 0.10 * macchia, 1)[:, None]
    c[:, 3] = 1 - umido
    tinta.data.foreach_set("color", np.clip(c, 0, 1).ravel())


PARTI = {"Struttura": (pavimento, muri, infissi), "Tetto": (tetto,), "Soppalco": (soppalco, scala), "Camino": (focolare, legna),
         "Banco": (bancone, botti), "Arredo": (tavola_lunga, tavoli_piccoli, panca_alta, mantelli, remi, corona)}


def fuori():
    """Quello che sta fuori non si esporta, ma ferma il sole e rimanda la luce: muri, tetto, terrazza, mare."""
    c = Cantiere(1)
    def piastra(asse, filo_, buchi, a, b, z0, z1):
        tu = sorted({a, b, *[v for q in buchi for v in q[:2]]})
        tz = sorted({z0, z1, *[v for q in buchi for v in q[2:4]]})
        for u0, u1 in zip(tu[:-1], tu[1:]):
            for w0, w1 in zip(tz[:-1], tz[1:]):
                if any(q[0] < (u0 + u1) / 2 < q[1] and q[2] < (w0 + w1) / 2 < q[3] for q in buchi):
                    continue
                q = [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
                c.aggiungi("ombra", [(u, filo_, w) if asse == "y" else (filo_, u, w) for u, w in q], [[0, 1, 2, 3]], np.zeros((1, 4, 2)), (0.85, 0.80, 0.74), False)
    for f in (Y0 + 0.04, C - 0.075):
        piastra("y", f, [(*q[:2], max(q[2], Z - 0.02), q[3]) for q in (PORTA, *BASSE, *ALTE)], X0, X1, Z - 0.3, GRONDA + 0.8)
    for f in (X0 + 0.04, A - 0.075):
        piastra("x", f, OVEST, Y0, Y1, Z - 0.3, GRONDA + 0.3)
    piastra("y", D + 0.10, [], X0, X1, Z - 0.3, GRONDA + 0.8)
    piastra("x", B + 0.10, [], Y0, Y1, Z - 0.3, GRONDA + 0.3)
    for x in (A - 0.10, B + 0.10):
        c.aggiungi("ombra", [(x, Y0, GRONDA + 0.2), (x, Y1, GRONDA + 0.2), (x, META, COLMO), (x, META, COLMO)], [[0, 1, 2, 3]], np.zeros((1, 4, 2)), (0.8, 0.8, 0.8), False)
    for lato in (False, True):
        q = [in_falda(X0 - 0.4, -1.1, 0.0, lato), in_falda(X1 + 0.4, -1.1, 0.0, lato), in_falda(X1 + 0.4, FALDA, 0.0, lato), in_falda(X0 - 0.4, FALDA, 0.0, lato)]
        c.aggiungi("ombra", q, [[0, 1, 2, 3]], np.zeros((1, 4, 2)), (0.5, 0.5, 0.5), False)
    z = Z - 0.03
    for p, colore in (([(1, 49.4, z), (30, 49.4, z), (30, Y0 + 0.1, z), (1, Y0 + 0.1, z)], (0.95, 0.92, 0.88)), ([(1, Y0 + 0.1, z), (X0 + 0.05, Y0 + 0.1, z), (X0 + 0.05, 66, z), (1, 66, z)], (0.95, 0.92, 0.88)),
                      ([(-60, -80, 0), (110, -80, 0), (110, 4, 0), (-60, 4, 0)], (0.10, 0.22, 0.24))):
        c.aggiungi("pietra", p, [[0, 1, 2, 3]], np.array([p])[:, :, :2], colore, False)
    return c.finisci("Fuori")


def costruisci(solo=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fatti = []
    for i, (nome, pezzi) in enumerate(PARTI.items()):
        if solo and nome not in solo:
            continue
        c = Cantiere(1100 + i)
        for f in pezzi:
            f(c)
        raddrizza(c)
        o = c.finisci("Locanda" + nome)
        pesa_normali(o)
        sporca(o)
        fatti.append(o)
        print(f"{o.name}: {len(o.data.vertices)} punti, {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli", flush=True)
    return fatti


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    if len(sys.argv) > 2:
        bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
