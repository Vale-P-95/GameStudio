"""La rimessa delle barche finita: dove i maestri d'ascia di The Narrows costruiscono e riparano gli scafi.

    python3 rimessa_barche.py USCITA.glb

Le misure vengono da `pianta.py`: se la pianta cambia, si rilancia e la rimessa si rifà.
Sorella della loggia: stesse pietre, stessi archi, stesse ardesie. Diversa perché è un capannone: due archi da 4 m,
pietra fino in gronda, timpani d'assi grigie, niente solaio e le capriate a vista.
Ogni oggetto ha un motivo: a sinistra il legname, in fondo il banco con gli attrezzi, dietro il pilastro la panca
per sgrossare i remi, a destra i cavalletti che aspettano lo scafo e, nell'angolo di pietra, la pece da scaldare.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pianta  # noqa: E402
from pezzi_veri import (BRUNO, GRIGIO, LATI, Cantiere, anello, arco, banco, blocco, botte, ciotola, corsi, curva_arco, cuscino, falda_lontana, filo,  # noqa: E402
                        lastricato, muro, scatola, stacca, tinta_pietra, tornito, trave)

X0, X1, Y0, Y1, Z, GRONDA, COLMO, _ = pianta.EDIFICI["Rimessa delle barche"]
LUCI, LARGA, ALTA = 2, 4.0, 3.4  # come `fronte_ad_archi` in pianta.py
MURO, PARETE = 0.6, 0.5
SPORTO = 0.4
IMPOSTA, CONCIO = 2.5, 0.44
QUOTA = Z + 0.014  # il pavimento finito
FRESCO = np.array([0.86, 0.68, 0.47])  # legno appena piallato

PILA = (X1 - X0 - LUCI * LARGA) / (LUCI + 1)
CENTRI = [X0 + PILA + LARGA / 2 + i * (PILA + LARGA) for i in range(LUCI)]
META = (Y0 + Y1) / 2
PENDENZA = (COLMO - GRONDA) / ((Y1 - Y0) / 2 + SPORTO)
FALDA = math.hypot(COLMO - GRONDA, META - Y0 + SPORTO)
SU = np.array([META - Y0 + SPORTO, COLMO - GRONDA]) / FALDA
ALTO = GRONDA - Z  # dove finisce la pietra dei fianchi e cominciano le assi

# l'orditura, misurata in giù dal piano delle ardesie
TRAVETTO, ARCARECCIO, PUNTONE, CATENA = (0.10, 0.11), (0.17, 0.17), (0.18, 0.20), (0.22, 0.27)
ARCARECCI = (2.0, 3.65)  # quanto stanno su lungo la falda
Z_CATENA = GRONDA + 0.02
CAPRIATE = (CENTRI[0], (X0 + X1) / 2, CENTRI[1])
GUIDE, LARGA_GUIDA = (CENTRI[0] - 0.42, CENTRI[0] + 1.08), 0.17  # verso lo scivolo, fuori dalla rastrelliera

OGGETTO = {nome: q for nome, *q in pianta.OGGETTI}
AGGIUNTI = []  # (nome, x, y, z, raggio, alto): le collisioni che servono in più al gioco


def tetto_a(y):
    """Quota del piano delle ardesie sopra y."""
    return COLMO - abs(y - META) * PENDENZA


def in_falda(x, s, giu, dietro=False):
    """Punto a `s` metri dalla gronda lungo la falda, `giu` sotto le ardesie."""
    y = Y0 - SPORTO + SU[0] * s + SU[1] * giu
    return (x, Y0 + Y1 - y if dietro else y, GRONDA + SU[1] * s - SU[0] * giu)


def dietro(y):
    """Un muro che guarda verso la montagna: x corre al contrario."""
    return lambda p: np.stack([X1 - p[:, 0], y - p[:, 1], Z + p[:, 2]], 1)


def verso_est(x, y):
    return lambda p: np.stack([x - p[:, 1], y + p[:, 0], Z + p[:, 2]], 1)


def verso_ovest(x, y):
    return lambda p: np.stack([x + p[:, 1], y - p[:, 0], Z + p[:, 2]], 1)


def messo(x, y, z=0.0, gira=0.0):
    """Appoggia un oggetto sul pavimento, girato di `gira` gradi."""
    co, se = math.cos(math.radians(gira)), math.sin(math.radians(gira))
    return lambda p: np.stack([x + p[:, 0] * co - p[:, 1] * se, y + p[:, 0] * se + p[:, 1] * co, QUOTA + z + p[:, 2]], 1)


def punto(posa, *q):
    return posa(np.array([q], float))[0]


def umido(z):
    return 0.62 * math.exp(-z / 0.5) + 0.12


def travaso(bozza, c, posa, tieni):
    """Porta le pietre di una bozza nel cantiere vero, solo con le facce che `tieni(punti delle facce)` approva."""
    for p, f, uv, colore, liscio in bozza.parti["pietra"]:
        vede = tieni(p[f])
        if vede.any():
            usati, nuovi = np.unique(f[vede], return_inverse=True)
            c.aggiungi("pietra", posa(p[usati]), nuovi.reshape(f[vede].shape), uv[vede] * LATI["pietra"], colore[usati], liscio)


def muro_magro(c, largo, alto, posa, **modi):
    """Come `muro`, ma di ogni pietra resta solo la faccia con il suo giro smussato: il resto è nella malta."""
    bozza = Cantiere()
    bozza.caso = c.caso
    muro(bozza, largo, alto, lambda p: p, **{"tondo": 0.04, **modi})
    for parte in bozza.parti["pietra"]:
        if len(parte[0]) and np.ptp(parte[0][:, 1]) < 1e-6:
            parte[0][:, 1] = 0.030  # la malta viene avanti a chiudere i giunti
    travaso(bozza, c, posa, lambda q: q[:, :, 1].mean(1) - q[:, :, 1].min() < 0.045)


def pavimento(c, *dove, **modi):
    """Come `lastricato`, senza i fianchi delle lastre sotto la giunta."""
    bozza = Cantiere()
    bozza.caso = c.caso
    lastricato(bozza, *dove, **modi)
    travaso(bozza, c, lambda p: p, lambda q: (np.ptp(q[:, :, 2], axis=1) < 0.0085) & (q[:, :, 2].mean(1) > QUOTA - 0.03))


def tavola(c, da, a, largo, alto, colore):
    """Un'asse di sei facce sole, per le cataste: gli smussi non si vedrebbero."""
    da, a = np.asarray(da, float), np.asarray(a, float)
    x = (a - da) / (lungo := np.linalg.norm(a - da))
    y = np.cross((0, 0, 1), x)
    y /= np.linalg.norm(y)
    z = np.cross(x, y)
    p, f, uv, m = [], [], [], c.caso.random(2)
    for n, u, v, mu, mv, mn in ((z, x, y, lungo, largo, alto), (-z, x, -y, lungo, largo, alto), (y, x, -z, lungo, alto, largo),
                                (-y, x, z, lungo, alto, largo), (x, y, z, largo, alto, lungo), (-x, -y, z, largo, alto, lungo)):
        k, centro = len(p), (da + a) / 2 + n * mn / 2
        q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        p += [centro + u * i * mu / 2 + v * j * mv / 2 for i, j in q]
        f.append([k, k + 1, k + 2, k + 3])
        uv.append([m + (j * mv / 2, i * mu / 2) for i, j in q])
    testa = np.r_[np.ones(16), np.full(8, 0.78)][:, None]
    c.aggiungi("legno", p, f, uv, np.asarray(colore) * testa, False)


def ardesie(c, posa, esposta=0.29, pezzo=(0.26, 0.52), fitta=(3, 2), sbalzo=0.05):
    """Come `falda`, con lastre di poche facce: la faccia di sopra ondulata e il taglio in basso, sbeccato."""
    a, b = X0 - SPORTO, X1 + SPORTO
    nx, ny = fitta
    for i in range(int(math.ceil((FALDA + sbalzo) / esposta))):
        s, x = -sbalzo + i * esposta, a - c.a_caso(0, 0.3)
        while x < b:
            w = c.a_caso(*pezzo)
            da, al = max(x, a + c.a_caso(-0.02, 0.02)), min(x + w, b + c.a_caso(-0.02, 0.02)) - 0.006
            x += w
            if al - da < 0.07:
                continue
            h, grosso = min(esposta * 1.9, FALDA - s + 0.02), c.a_caso(0.020, 0.036)
            U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1))
            n = (nx + 1) * (ny + 1)
            u, v = np.r_[U.ravel(), U[0]], np.r_[V.ravel(), V[0]]
            giu = np.r_[np.zeros(n), np.ones(nx + 1)]
            storto = c.caso.uniform(-0.009, 0.012, nx + 1)  # il taglio di sotto non è mai dritto
            su = s + c.a_caso(-0.012, 0.03) + v * h + np.r_[storto, np.zeros(n - nx - 1), storto] + (u - 0.5) * (al - da) * c.a_caso(-0.03, 0.03)
            alza = np.r_[c.caso.uniform(-0.003, 0.003, n), np.zeros(nx + 1)]
            q = 0.03 + 0.034 * (1 - v) + c.a_caso(0, 0.010) + grosso * (1 - giu) + alza * (1 - giu)
            p = np.stack([da + u * (al - da), Y0 - SPORTO + SU[0] * su - SU[1] * q, GRONDA + SU[1] * su + SU[0] * q], 1)
            f = [[k * (nx + 1) + j, k * (nx + 1) + j + 1, (k + 1) * (nx + 1) + j + 1, (k + 1) * (nx + 1) + j] for k in range(ny) for j in range(nx)]
            f += [[n + j, n + j + 1, j + 1, j] for j in range(nx)]
            f = np.array(f)
            tinta = np.ones(3) * c.a_caso(0.78, 1.3) * np.array([c.a_caso(0.94, 1.08), 1, c.a_caso(0.92, 1.06)])
            if c.caso.random() < 0.16:  # licheni
                tinta = tinta * (1.25, 1.04, 0.66)
            uv = np.stack([u * (al - da), v * h - giu * grosso], 1) + c.caso.random(2) * 2
            c.aggiungi("ardesia", posa(p), f, uv[f], tinta[None] * np.where(giu > 0, 0.7, 1.0)[:, None])


# ---------------------------------------------------------------- pietra

def pilastri(c):
    for i in range(LUCI + 1):
        x = X0 + i * (PILA + LARGA)
        tagli = corsi(c, IMPOSTA, 0.24, 0.42)
        for a, b in zip(tagli[:-1], tagli[1:]):
            piede = 0.03 if a == 0 else 0.0
            pezzi = [0, PILA] if c.caso.random() < 0.5 else [0, PILA * c.a_caso(0.38, 0.62), PILA]
            buio = 1 - 0.30 * max(0, 1 - (a + b) / 1.2)
            for u, v in zip(pezzi[:-1], pezzi[1:]):
                f, intero = c.a_caso(0.0, 0.022), len(pezzi) == 2
                blocco(c, "pietra", (v - u - 0.010 + (piede if intero else 0), MURO + f + piede + 0.015, b - a - 0.012),
                       (x + u + 0.005 - (piede / 2 if intero else 0), Y0 - f - piede, Z + a + 0.006), c.a_caso(0.022, 0.05), 0.24, 0.006, 0.017,
                       tinta_pietra(c, 1.0) * buio, dentro=0.35, muschio=umido(a) * c.a_caso(0, 1))
        for _ in range(5):
            cuscino(c, (x + c.a_caso(0.0, PILA), Y0 - c.a_caso(0.03, 0.09), Z + 0.008), c.a_caso(0.04, 0.10))
        blocco(c, "pietra", (PILA - 0.05, MURO - 0.05, IMPOSTA + 0.34), (x + 0.025, Y0 + 0.025, Z), 0.01, 1.0, 0, 0, (0.45, 0.42, 0.37))


def curva(x, di_piu):
    """Altezza dell'arco sopra l'imposta, `di_piu` fuori dall'intradosso, per x lungo la facciata."""
    r, sotto = curva_arco(LARGA, ALTA - IMPOSTA)
    x = np.asarray(x, float)[:, None] - (np.array(CENTRI) - X0)[None]
    h = np.sqrt(np.maximum((r + di_piu) ** 2 - x * x, 0)) - sotto
    return np.max(np.where(np.abs(x) < (r + di_piu) * LARGA / 2 / r, h, 0), 1).clip(0)


def imposte(c, posa, spesso):
    """La pietra a cuneo su cui parte ogni arco: riempie il vuoto fra il pilastro e il primo concio."""
    r, sotto = curva_arco(LARGA, ALTA - IMPOSTA)
    largo = CONCIO * 1.04 * LARGA / 2 / r
    for x in CENTRI:
        for s in (-1, 1):
            u0 = x - X0 + (LARGA / 2 if s > 0 else -LARGA / 2 - largo)

            def porta(p, u0=u0, s=s):
                t = p[:, 0] / largo if s > 0 else 1 - p[:, 0] / largo
                return posa(np.stack([u0 + p[:, 0], p[:, 1], p[:, 2] * np.maximum(t, 0.02)], 1))

            blocco(c, "pietra", (largo, spesso, largo * sotto / (LARGA / 2) - 0.012), porta, 0.03, 0.2, 0.004, 0.006, tinta_pietra(c, 0.95), dentro=0.3)


def facciata(c):
    pilastri(c)
    for x in CENTRI:
        arco(c, LARGA, IMPOSTA, ALTA - IMPOSTA, MURO, lambda p, x=x: p + (x, Y0, Z), conci=13, alto=CONCIO, muschio=0.22)
    imposte(c, lambda p: p + (X0, Y0 - 0.012, Z + IMPOSTA), MURO + 0.02)
    sopra = lambda x: curva(x, CONCIO * 1.04)
    cima = tetto_a(Y0) - Z - 0.03
    muro_magro(c, X1 - X0, cima - IMPOSTA, lambda p: p + (X0, Y0, Z + IMPOSTA), fondo=sopra, sporco=0, pezzo=(0.18, 0.52), corso=(0.16, 0.30),
               passo=0.18, storto=0.018, muschio=lambda z: 0.28, tono=lambda z: 1 - 0.18 * math.exp(-(cima - IMPOSTA - z) / 0.2))
    muro_magro(c, X1 - X0, Z_CATENA + 0.02 - Z - IMPOSTA, lambda p: dietro(Y0 + MURO)(p + (0, 0, IMPOSTA)), fondo=sopra, sporco=0,
               pezzo=(0.3, 0.7), corso=(0.26, 0.42), passo=0.6, chiara=0.9)
    for x in CAPRIATE:  # le teste delle catene, che attraversano il muro
        trave(c, (x, Y0 - 0.17, Z_CATENA), (x, Y0 + 0.2, Z_CATENA), CATENA[0], CATENA[1], GRIGIO * 0.82, tondo=0.02)
    for s in (-1, 1):  # anelli di ferro sui pilastri d'angolo: si legano le cime per tirare gli scafi
        x = (X0 + X1) / 2 + s * ((X1 - X0) / 2 - PILA / 2)
        posa = lambda p, x=x: p + (x, Y0 - 0.045, Z + 1.15)
        anello(c, np.array([0, -0.03, -0.11]), 0.11, 0.014, posa, n=18, colore=(0.24, 0.19, 0.16))
        blocco(c, "ferro", (0.07, 0.11, 0.07), lambda p: posa(p + (-0.035, -0.045, -0.02)), 0.01, 0.3, 0, 0, (0.22, 0.17, 0.15))


def fianchi(c):
    """Pietra fino alla gronda, poi timpani d'assi grigie con i coprigiunti. Il retro è contro la rupe: non si fa."""
    fondo = Y1 - Y0
    cima = lambda y: tetto_a(Y0 + y) - Z - 0.02
    # a ovest c'è il muro della porta e un vicolo chiuso: si vede solo dall'alto
    for x, lato, posa, modi in ((X1, 1, verso_est(X1 - 0.005, Y0), dict(pezzo=(0.28, 0.80), corso=(0.22, 0.40), passo=0.3)),
                                (X0, -1, verso_ovest(X0 + 0.005, Y1), dict(pezzo=(0.5, 1.1), corso=(0.35, 0.5), passo=0.6))):
        giu = 0 if lato > 0 else 2.8  # sotto, a ovest, non arriva nessuno sguardo
        muro_magro(c, fondo, ALTO + 0.02 - giu, lambda p, posa=posa, giu=giu: posa(p + (0, 0, giu)), storto=0.018, muschio=lambda z, giu=giu: umido(z + giu),
                   sporco=0.35 if lato > 0 else 0, **modi)
        if giu:
            q = np.array([(0, 0.02, 0), (fondo, 0.02, 0), (fondo, 0.02, giu + 0.05), (0, 0.02, giu + 0.05)])
            c.aggiungi("pietra", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], (0.62, 0.59, 0.52), False)
        q = np.array([(x, Y0, Z + ALTO), (x - lato * PARETE, Y0, Z + ALTO), (x - lato * PARETE, Y1, Z + ALTO), (x, Y1, Z + ALTO)])
        c.aggiungi("pietra", q, [[0, 1, 2, 3][::-lato]], q[None][:, :, :2], (0.45, 0.42, 0.37), False)
        n = 28
        tacche = np.r_[0, np.cumsum(w := c.caso.uniform(0.8, 1.2, n))] / w.sum() * fondo
        for i, (a, b) in enumerate(zip(tacche[:-1], tacche[1:])):
            alto = cima((a + b) / 2) - ALTO
            corta = c.a_caso(-0.035, 0.02)  # le assi finiscono in basso a lunghezze diverse

            def porta(p, i=i, a=a, alto=alto, corta=corta):
                y = p[:, 0] + a
                t = p[:, 2] / alto
                return posa(np.stack([y, p[:, 1] - 0.045 - 0.005 * (i % 2), ALTO + corta * (1 - t) + t * (np.array([cima(v) for v in y]) - ALTO)], 1))

            grigia = GRIGIO * c.a_caso(0.78, 1.10) * (1, c.a_caso(0.98, 1.04), c.a_caso(1.0, 1.12))
            blocco(c, "legno", (b - a + 0.004, 0.035, alto), porta, 0.005, 2.0, 0.001, 0.003, grigia, fibra=2, senza=((2, 1),))
            if i and i % 2 == 0:
                h = cima(a) - ALTO - 0.03
                blocco(c, "legno", (0.06, 0.022, h), lambda p, a=a: posa(p + (a - 0.03, -0.066, ALTO)), 0.005, 2.0, 0.001, 0.002,
                       GRIGIO * c.a_caso(0.68, 0.9), fibra=2, senza=((1, 1), (2, 1)))
        a, b = punto(posa, -0.02, -0.055, ALTO + 0.03), punto(posa, fondo + 0.02, -0.055, ALTO + 0.03)
        trave(c, a, b, 0.13, 0.15, GRIGIO * 0.76, passo=0.5)
        # mensole di pietra che portano la soglia delle assi
        if lato > 0:
            for y in np.arange(0.5, fondo, 1.4):
                blocco(c, "pietra", (0.20, 0.20, 0.15), lambda p, y=y: posa(p + (y - 0.1, -0.12, ALTO - 0.20)), 0.03, 0.3, 0.004, 0.01, tinta_pietra(c, 0.95), dentro=0.3)


# ---------------------------------------------------------------- tetto e capriate

def tetto(c):
    gira = lambda p: np.stack([X0 + X1 - p[:, 0], Y0 + Y1 - p[:, 1], p[:, 2]], 1)
    a, b = X0 - SPORTO, X1 + SPORTO
    for lato, posa in enumerate((lambda p: p, gira)):
        ardesie(c, posa, **(dict(esposta=0.34, pezzo=(0.40, 0.72), fitta=(2, 1)) if lato else {}))
        file = int(FALDA / 0.21)  # il tavolato sotto le ardesie, visto da dentro
        for i in range(file):
            s0, s1 = FALDA * i / file, FALDA * (i + 1) / file
            x = a
            while x < b:
                x1 = min(x + c.a_caso(1.8, 3.6), b)
                q = np.array([in_falda(x, s0 + 0.003, 0.0), in_falda(x1, s0 + 0.003, 0.0), in_falda(x1, s1, 0.0), in_falda(x, s1, 0.0)])
                uv = np.array([[(0, x), (0, x1), (0.2, x1), (0.2, x)]]) + c.caso.random(2)
                c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], uv[:, ::-1], GRIGIO * c.a_caso(0.50, 0.74), False)
                x = x1
        q = np.array([in_falda(a, 0, -0.012), in_falda(b, 0, -0.012), in_falda(b, FALDA, -0.012), in_falda(a, FALDA, -0.012)])
        c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], np.zeros((1, 4, 2)), (0.06, 0.05, 0.04), False)
        # il listello di gronda, che alza la prima fila e chiude il vuoto sotto
        trave(c, punto(posa, *in_falda(a + 0.01, 0.03, -0.027)), punto(posa, *in_falda(b - 0.01, 0.03, -0.027)), 0.07, 0.056, GRIGIO * 0.6, passo=2.5, tondo=0.006, storta=0.002)
        n = int((b - a) / 0.72)
        for i in range(n + 1):
            x = a + 0.08 + (b - a - 0.16) * i / n
            trave(c, punto(posa, *in_falda(x, 0.05, 0.055)), punto(posa, *in_falda(x, FALDA - 0.02, 0.055)), *TRAVETTO, GRIGIO * 0.72,
                  passo=1.4, senza=((2, 1),))
        for s in ARCARECCI:  # escono dai timpani e portano le mantovane
            giu = TRAVETTO[1] + ARCARECCIO[1] / 2
            trave(c, punto(posa, *in_falda(a + 0.06, s, giu)), punto(posa, *in_falda(b - 0.06, s, giu)), *ARCARECCIO, GRIGIO * 0.74, passo=1.2)
        for x in (a + 0.02, b - 0.02):
            da, al = punto(posa, *in_falda(x, -0.03, 0.085)), punto(posa, *in_falda(x, FALDA + 0.06, 0.085))
            trave(c, da, al, 0.045, 0.24, GRIGIO * 0.80, tondo=0.008)
    z = COLMO - TRAVETTO[1] / SU[0] - 0.13
    trave(c, (a + 0.05, META, z), (b - 0.05, META, z), 0.16, 0.24, GRIGIO * 0.74, passo=1.2)
    x = a
    while x < b - 0.05:
        w = min(c.a_caso(0.34, 0.60), b - x)
        if b - x - w < 0.2:
            w = b - x
        largo, h = c.a_caso(0.32, 0.38), c.a_caso(0.18, 0.24)
        blocco(c, "pietra", (w - 0.012, largo, h), (x + 0.006, META - largo / 2, COLMO - 0.01), 0.05, 0.2, 0.006, 0.016, tinta_pietra(c, 0.98),
               dentro=0.3, senza=((2, 0),), muschio=0.3 * c.a_caso(0, 1))
        x += w


def capriata(c, x, davanti=True):
    """Catena, puntoni, monaco e saette: la saetta arriva sotto l'arcareccio alto."""
    legno = lambda: GRIGIO * (0.92, 0.86, 0.80) * c.a_caso(0.76, 0.92)
    giu = TRAVETTO[1] + ARCARECCIO[1] + PUNTONE[1] / 2
    trave(c, (x, Y0 + 0.2, Z_CATENA), (x, Y1 - 0.1, Z_CATENA), *CATENA, legno(), passo=0.7, storta=0.012, tondo=0.02)
    s0 = (Z_CATENA + CATENA[1] / 2 - 0.06 - GRONDA + SU[0] * giu) / SU[1]
    s1 = (META - Y0 + SPORTO - SU[1] * giu) / SU[0]
    z_cima = in_falda(x, s1, giu)[2]
    base = Z_CATENA + CATENA[1] / 2
    trave(c, (x, META, base - 0.02), (x, META, z_cima + 0.26), 0.17, 0.19, legno(), su=(1, 0, 0), passo=0.6)
    for lato in (False, True):
        trave(c, in_falda(x, s0, giu, lato), in_falda(x, s1 - 0.05, giu, lato), *PUNTONE, legno(), passo=0.6, storta=0.01)
        fine = in_falda(x, ARCARECCI[1], giu + PUNTONE[1] / 2 - 0.02, lato)
        trave(c, (x, META + (0.07 if lato else -0.07), base + 0.10), fine, 0.13, 0.14, legno(), passo=0.7)
        for s in ARCARECCI:  # il tacco che ferma l'arcareccio sul puntone
            trave(c, in_falda(x, s - 0.18, giu - PUNTONE[1] / 2 - 0.05, lato), in_falda(x, s - 0.075, giu - PUNTONE[1] / 2 - 0.05, lato), 0.12, 0.09, legno())
        if davanti or lato:  # il saettone che scarica la catena sul muro, con il suo ritto e la mensola di pietra
            y, v = (Y1 - PARETE, -1) if lato else (Y0 + MURO, 1)
            sotto = Z_CATENA - CATENA[1] / 2
            trave(c, (x, y + v * 0.09, sotto - 1.35), (x, y + v * 0.09, sotto + 0.02), 0.18, 0.16, legno(), su=(0, 1, 0), passo=0.5)
            trave(c, (x, y + v * 0.12, sotto - 1.02), (x, y + v * 1.02, sotto + 0.05), 0.14, 0.17, legno(), passo=0.5, storta=0.012)
            blocco(c, "pietra", (0.30, 0.26, 0.20), (x - 0.15, min(y - v * 0.03, y + v * 0.23), sotto - 1.54), 0.03, 0.3, 0.004, 0.012, tinta_pietra(c, 0.95), dentro=0.3)
    for s in (-1, 1):  # la staffa di ferro che appende la catena al monaco
        blocco(c, "ferro", (0.008, 0.055, 0.62), (x + s * 0.112 - 0.004, META - 0.0275, Z_CATENA - 0.13), 0.002, 0.5, 0, 0, (0.2, 0.17, 0.15))
    blocco(c, "ferro", (0.24, 0.055, 0.010), (x - 0.12, META - 0.0275, Z_CATENA - CATENA[1] / 2 - 0.014), 0.002, 0.5, 0, 0, (0.2, 0.17, 0.15))


def dentro(c):
    fondo = Y1 - PARETE
    lungo = fondo - Y0 - MURO
    alto = tetto_a(fondo + 0.12) - TRAVETTO[1] / SU[0] - 0.30 - Z
    q = np.array([(X1, Y1 - 0.03, Z), (X0, Y1 - 0.03, Z), (X0, Y1 - 0.03, tetto_a(Y1)), (X1, Y1 - 0.03, tetto_a(Y1))])  # il retro, contro la rupe
    c.aggiungi("pietra", q, [[0, 1, 2, 3]], q[None][:, :, [0, 2]], (0.45, 0.42, 0.37), False)
    modi = dict(pezzo=(0.34, 0.92), corso=(0.26, 0.48), sporge=0.035, storto=0.018, tondo=0.05, passo=0.36, giunta=0.018, chiara=0.95,
                muschio=lambda z: 0.32 * math.exp(-z / 0.4))
    for largo, posa in ((X1 - X0 - 2 * PARETE + 0.06, lambda p: p + (X0 + PARETE - 0.03, fondo, Z)), (lungo + 0.06, verso_est(X0 + PARETE, Y0 + MURO)),
                        (lungo + 0.06, verso_ovest(X1 - PARETE, fondo + 0.06))):
        muro_magro(c, largo, alto, posa, **modi)
    for y in (Y0 + MURO - 0.12, fondo + 0.12):  # i dormienti: le travi in cima ai muri che portano i travetti
        z = tetto_a(y) - TRAVETTO[1] / SU[0] - 0.17
        trave(c, (X0 + 0.02, y, z), (X1 - 0.02, y, z), 0.24, 0.30, GRIGIO * 0.72, passo=0.9, storta=0.01)
    for i, x in enumerate(CAPRIATE):  # davanti il saettone sta solo sul pilastro: sugli archi non ha dove appoggiare
        capriata(c, x, davanti=i == 1)
    for x in (X0 + 0.30, X1 - 0.30):  # i ritti dei timpani, che portano arcarecci e colmo
        for y, giu in ((META, 0.42), *((q, 0.30) for s in ARCARECCI for q in (in_falda(0, s, 0.2)[1], in_falda(0, s, 0.2, True)[1]))):
            trave(c, (x, y, GRONDA), (x, y, tetto_a(y) - giu), 0.15, 0.15, GRIGIO * 0.70, su=(1, 0, 0), passo=0.8)

    # il pavimento, diviso dalle guide di legno unto su cui scorrono le chiglie
    chiaro = lambda x, y: 1 - 0.16 * math.exp(-(y - Y0) / 0.5)
    verde = lambda x, y: 0.5 * math.exp(-(X1 - PARETE - x) / 0.3) + 0.4 * math.exp(-(fondo - y) / 0.25)
    bordi = [X0 + 0.47, *(v for g in GUIDE for v in (g - LARGA_GUIDA / 2, g + LARGA_GUIDA / 2)), X1 - 0.47]
    for a, b in zip(bordi[::2], bordi[1::2]):
        pavimento(c, a, b, Y0 - 0.01, fondo + 0.03, QUOTA, riga=(0.5, 0.85), pezzo=(0.6, 1.25), chiara=0.86, sporco=chiaro, muschio=verde)
    a, b, z = X0 + 0.4, X1 - 0.4, QUOTA - 0.035  # la terra battuta sotto le giunte
    q = np.array([(a, Y0, z), (b, Y0, z), (b, fondo + 0.1, z), (a, fondo + 0.1, z)])
    c.aggiungi("pietra", q, [[0, 1, 2, 3]], q[None][:, :, :2], (0.20, 0.17, 0.14), False)
    for x in GUIDE:
        y = Y0 - 0.01
        while y < fondo:
            y1 = min(y + c.a_caso(2.2, 3.0), fondo + 0.02)
            blocco(c, "legno", (LARGA_GUIDA - 0.012, y1 - y - 0.008, 0.12), (x - LARGA_GUIDA / 2 + 0.006, y, QUOTA - 0.124), 0.012, 0.5, 0.001, 0.002,
                   BRUNO * c.a_caso(0.46, 0.60), fibra=1, senza=((2, 0),))
            y = y1


# ---------------------------------------------------------------- oggetti di mestiere

def asse(c, posa, da, a, largo, alto, colore, su=(0, 0, 1)):
    """Una trave fra due punti locali di un oggetto."""
    trave(c, punto(posa, *da), punto(posa, *a), largo, alto, colore, su=su, passo=1.5, tondo=0.008, storta=0.003)


def rastrelliera(c):
    """Tavole a stagionare, divise per lunghezza: ritti, mensole e tre ripiani."""
    x0, x1, y0, y1, _, alta, _ = OGGETTO["Rastrelliera delle assi"]
    piani, ritti = (0.30, 0.90, 1.45), np.linspace(y0 + 0.15, y1 - 0.15, 4)
    for y in ritti:
        for x in (x0 + 0.06, x1 - 0.06):
            trave(c, (x, y, QUOTA), (x, y, Z + alta + (0.0 if x < x0 + 0.1 else -0.04)), 0.12, 0.12, BRUNO * 0.95, su=(1, 0, 0), passo=0.7)
        for z in piani:
            trave(c, (x0 + 0.02, y + 0.11, QUOTA + z), (x1 + 0.03, y + 0.11, QUOTA + z), 0.09, 0.10, BRUNO * 0.85, passo=0.5)
    for piano, (z, strati, largo, grosso) in enumerate(zip(piani, (3, 6, 5), (0.18, 0.165, 0.27), (0.13, 0.045, 0.055))):
        for strato in range(strati):
            x = x0 + 0.13
            while x + largo < x1 - 0.12:
                w = largo * c.a_caso(0.88, 1.08)
                corta = c.a_caso(0, 0.7) + 0.12 * strato
                tinta = FRESCO * c.a_caso(0.72, 1.0) if c.caso.random() < 0.7 else GRIGIO * c.a_caso(0.9, 1.1)
                zz = QUOTA + z + 0.052 + grosso * (strato + 0.5)
                tavola(c, (x + w / 2, y0 + c.a_caso(0.0, 0.14), zz), (x + w / 2 + c.a_caso(-0.01, 0.01), y1 - corta, zz), w - 0.008, grosso - 0.004, tinta)
                x += w + 0.006


def cavalletto(c, posa, largo, alto):
    """Cavalletto pesante per una chiglia: trave con la sella, quattro gambe aperte, due traverse."""
    tinta = lambda: BRUNO * c.a_caso(0.95, 1.2)
    m = largo / 2
    asse(c, posa, (-m, 0, alto - 0.08), (m, 0, alto - 0.08), 0.17, 0.16, tinta())
    for s in (-1, 1):
        for v in (-1, 1):
            asse(c, posa, (s * (m - 0.16), v * 0.05, alto - 0.10), (s * (m - 0.06), v * 0.27, 0.0), 0.10, 0.09, tinta(), su=(1, 0, 0))
        asse(c, posa, (s * (m - 0.09), -0.21, 0.16), (s * (m - 0.09), 0.21, 0.16), 0.06, 0.08, tinta())
        asse(c, posa, (s * 0.13, 0, alto + 0.06), (s * 0.34, 0, alto + 0.06), 0.14, 0.13, tinta())  # i cunei della chiglia


def remo(c, posa, lungo):
    """Remo appena sgrossato. Locale: z dal pomo alla pala."""
    tornito(c, [(0.0, 0), (0.030, 0.01), (0.030, 0.10), (0.022, 0.13), (0.027, 0.5), (0.027, lungo - 0.9), (0.02, lungo - 0.6)], posa, "legno", FRESCO * 0.85, 8)

    def pala(p):
        t = np.clip(p[:, 2] / 0.85, 0, 1)
        larga = 0.32 + 0.68 * np.minimum(1, t * 1.8)
        return posa(np.stack([(p[:, 0] - 0.075) * larga, p[:, 1] - 0.0125, lungo - 0.85 + p[:, 2]], 1))

    blocco(c, "legno", (0.15, 0.025, 0.85), pala, 0.008, 0.2, 0.001, 0.002, FRESCO * 0.85, fibra=2)


def appoggiato(x, y0, y1, alto, storto=0.0):
    """Un palo dritto diventa un palo appoggiato: piede in (x, y0), punta in (x + storto, y1, alto)."""
    z = np.array([storto, y1 - y0, alto])
    z = z / np.linalg.norm(z)
    lato = np.cross((0, 1, 0), z)
    lato /= np.linalg.norm(lato)
    base = np.stack([lato, np.cross(z, lato), z])
    return lambda p: p @ base + (x, y0, QUOTA)


def matassa(c, posa, raggio=0.13, giri=5, lunga=2.2):
    """Cima arrotolata appesa a un piolo. Locale: x, y dentro il muro, z dal piolo."""
    a = np.linspace(0, 2 * math.pi, 17)
    for i in range(giri):
        r, y = raggio * c.a_caso(0.86, 1.1), -0.05 - 0.022 * (i % 3) - 0.008 * i
        filo(c, posa(np.stack([np.sin(a) * r, y + 0.006 * np.sin(a * 2 + i), np.cos(a) * r * lunga - r * lunga + 0.012], 1)), 0.011,
             colore=np.array((0.72, 0.58, 0.38)) * c.a_caso(0.85, 1.1))
    filo(c, posa(np.array([(-0.05, -0.115, -0.10), (0.0, -0.13, -0.09), (0.05, -0.115, -0.10), (0.0, -0.03, -0.11), (-0.05, -0.115, -0.115)])), 0.012, colore=(0.66, 0.53, 0.34))


def piolo(c, posa, u, z):
    asse(c, posa, (u, 0.0, z), (u, -0.13, z + 0.025), 0.028, 0.028, BRUNO * 0.8)


FERRO = (0.27, 0.25, 0.24)


def attrezzi(c, posa, larga):
    """Il pannello degli attrezzi del maestro d'ascia: ognuno appeso al suo posto. Locale: z dal bordo di sotto."""
    for i in range(4):
        blocco(c, "legno", (larga, 0.028, 0.195), lambda p, i=i: posa(p + (0, -0.028, 0.2 * i)), 0.006, 0.7, 0.001, 0.002, BRUNO * c.a_caso(0.7, 0.9), fibra=0, senza=((1, 1),))
    manico = lambda: FRESCO * c.a_caso(0.62, 0.8)
    alto = 0.70
    for u in np.linspace(0.14, larga - 0.14, 7):
        asse(c, posa, (u, -0.02, alto), (u, -0.12, alto + 0.02), 0.022, 0.022, BRUNO * 0.75)
    u = np.linspace(0.14, larga - 0.14, 7)
    y = -0.075
    # mazzuolo e martello da calafato, a testa in su
    for k, (testa, alta) in ((0, ((0.20, 0.10, 0.11), 0.36)), (1, ((0.26, 0.07, 0.07), 0.34))):
        asse(c, posa, (u[k] + 0.03, y, alto - alta), (u[k] + 0.03, y, alto), 0.028, 0.024, manico(), su=(0, 1, 0))
        blocco(c, "legno", testa, lambda p, k=k, t=testa: posa(p + (u[k] + 0.03 - t[0] / 2, y - t[1] / 2, alto + 0.01)), 0.012, 0.3, 0.001, 0.003, BRUNO, fibra=0)
    # ascia da carpentiere e accetta: la lama scende dalla testa
    for k, lama in ((2, 0.17), (3, 0.13)):
        asse(c, posa, (u[k] + 0.03, y, alto - 0.50), (u[k] + 0.03, y, alto + 0.05), 0.030, 0.022, manico(), su=(0, 1, 0))

        def taglio(p, k=k, lama=lama):
            t = p[:, 0] / lama
            return posa(np.stack([u[k] + 0.01 + p[:, 0], y + (p[:, 1] - 0.012) * (1 - 0.85 * t), alto - 0.02 + (p[:, 2] - 0.035) * (1 + 1.3 * t)], 1))

        blocco(c, "ferro", (lama, 0.024, 0.07), taglio, 0.003, 0.06, 0, 0, np.array(FERRO) * 1.3)
    # sega: lama e impugnatura
    blocco(c, "ferro", (0.09, 0.004, 0.50), lambda p: posa(np.stack([u[4] - 0.045 + p[:, 0] * (0.45 + 1.1 * p[:, 2]), y + p[:, 1], alto - 0.62 + p[:, 2]], 1)),
           0.001, 0.2, 0, 0, np.array(FERRO) * 1.5)
    blocco(c, "legno", (0.13, 0.026, 0.12), lambda p: posa(p + (u[4] - 0.055, y - 0.011, alto - 0.12)), 0.010, 0.2, 0.001, 0.002, manico(), fibra=0)
    # trivella: asta, elica, traversa
    asse(c, posa, (u[5] - 0.13, y, alto + 0.03), (u[5] + 0.17, y, alto + 0.03), 0.032, 0.032, manico())
    filo(c, posa(np.array([(u[5] + 0.02, y, alto + 0.03), (u[5] + 0.02, y, alto - 0.3), (u[5] + 0.02, y, alto - 0.62)])), 0.008, "ferro", FERRO)
    a = np.linspace(0, 2 * math.pi * 5, 41)
    filo(c, posa(np.stack([u[5] + 0.02 + np.cos(a) * 0.017, y + np.sin(a) * 0.017, alto - 0.34 - a / a[-1] * 0.26], 1)), 0.006, "ferro", FERRO, k=4)
    matassa(c, lambda p: posa(p + (u[6], 0.02, alto)), 0.075, 4, 2.4)


def panca_da_sgrosso(c, posa):
    """Panca a cavalcioni con la morsa a pedale: ci si pialla un remo. Locale: x lungo la panca, verso la morsa."""
    tinta = lambda: BRUNO * c.a_caso(1.0, 1.25)
    asse(c, posa, (-0.72, 0, 0.47), (0.72, 0, 0.47), 0.27, 0.075, tinta())
    for u in (-0.58, 0.55):
        for s in (-1, 1):
            asse(c, posa, (u, s * 0.07, 0.45), (u * 1.1, s * 0.20, 0.0), 0.075, 0.07, tinta(), su=(1, 0, 0))
    asse(c, posa, (0.02, 0, 0.53), (0.66, 0, 0.74), 0.17, 0.045, tinta())  # il piano inclinato
    asse(c, posa, (0.62, 0, 0.50), (0.62, 0, 0.72), 0.14, 0.08, tinta(), su=(1, 0, 0))
    asse(c, posa, (0.20, 0, 0.12), (0.38, 0, 0.98), 0.07, 0.09, tinta(), su=(1, 0, 0))  # la leva della morsa
    asse(c, posa, (0.37, -0.12, 0.90), (0.37, 0.12, 0.90), 0.13, 0.12, tinta())
    asse(c, posa, (0.19, -0.17, 0.13), (0.19, 0.17, 0.13), 0.09, 0.04, tinta())  # il pedale
    asse(c, posa, (-0.20, 0.0, 0.575), (1.02, 0.0, 0.915), 0.055, 0.05, FRESCO * 1.1)  # il pezzo in lavoro
    for s in (-1, 1):  # il coltello a due manici, posato sulla panca
        asse(c, posa, (-0.46, s * 0.09, 0.525), (-0.36, s * 0.10, 0.525), 0.026, 0.026, FRESCO * 0.7)
    blocco(c, "ferro", (0.035, 0.18, 0.005), lambda p: posa(p + (-0.48, -0.09, 0.52)), 0.001, 0.2, 0, 0, (0.55, 0.55, 0.55))


def trucioli(c, x, y, largo, lungo, quanti):
    """Riccioli di legno fresco, bassi e solo dove si lavora."""
    for _ in range(quanti):
        px, py = x + float(c.caso.normal()) * largo, y + float(c.caso.normal()) * lungo
        r, w, giro = c.a_caso(0.012, 0.026), c.a_caso(0.014, 0.028), c.a_caso(3.2, 6.6)
        t = np.linspace(0, giro, 7)
        rr = r * (1 - 0.35 * t / giro)
        q = np.stack([np.r_[np.sin(t) * rr, np.sin(t) * rr + w * 0.4], np.r_[0 * t, 0 * t + w], np.r_[r - np.cos(t) * rr, r - np.cos(t) * rr]], 1)
        n = len(t)
        f = [[k, k + 1, n + k + 1, n + k] for k in range(n - 1)]
        uv = [[(0, k * 0.02), (0, k * 0.02 + 0.02), (w, k * 0.02 + 0.02), (w, k * 0.02)] for k in range(n - 1)]
        tinta = FRESCO * c.a_caso(1.0, 1.35)
        posa = messo(px, py, 0.001, c.a_caso(0, 360))
        c.aggiungi("legno", posa(q), f, uv, tinta)
        c.aggiungi("legno", posa(q), [g[::-1] for g in f], [u[::-1] for u in uv], tinta * 0.8)


def fornello(c, posa):
    """Focolare basso di pietre con il calderone della pece per calafatare. Locale: centro in 0, bocca verso -y."""
    for corso in range(2):
        z = 0.155 * corso
        for a, b, g, h in ((-0.40, -0.17, -0.34, 0.36), (0.17, 0.40, -0.34, 0.36), (-0.17, 0.17, 0.12, 0.36)):
            tagli = np.linspace(g, h, 3 if g < 0 else 2) + (0.05 * (corso - 0.5) if g < 0 else 0)
            tagli[0], tagli[-1] = g, h
            for v0, v1 in zip(tagli[:-1], tagli[1:]):
                blocco(c, "pietra", (b - a - 0.008, v1 - v0 - 0.008, 0.15), lambda p, a=a, v0=v0, z=z: posa(p + (a, v0, z)), 0.03, 0.14, 0.005, 0.014,
                       tinta_pietra(c, 0.80), dentro=0.4)
    q = np.array([(-0.2, -0.33, 0.004), (0.2, -0.33, 0.004), (0.2, 0.14, 0.004), (-0.2, 0.14, 0.004)])
    c.aggiungi("pietra", posa(q), [[0, 1, 2, 3]], q[None][:, :, :2], (0.09, 0.08, 0.075), False)  # cenere
    for i in range(3):
        asse(c, posa, (-0.10 + 0.09 * i, -0.30, 0.04), (-0.06 + 0.06 * i, 0.08, 0.05), 0.05, 0.05, BRUNO * 0.4)
    for v in (-0.16, 0.10):
        blocco(c, "ferro", (0.56, 0.025, 0.018), lambda p, v=v: posa(p + (-0.28, v, 0.312)), 0.004, 0.4, 0, 0, FERRO)
    su = lambda p: posa(p + (0, -0.02, 0.33))
    tornito(c, [(0.0, 0.0), (0.12, 0.005), (0.195, 0.07), (0.215, 0.15), (0.185, 0.235), (0.20, 0.265), (0.185, 0.267), (0.170, 0.235), (0.180, 0.20)], su, "ferro", (0.19, 0.18, 0.18), 20)
    tornito(c, [(0.182, 0.205), (0.0, 0.207)], su, "ferro", (0.05, 0.045, 0.04), 20)
    filo(c, su(np.array([(0.05, 0.02, 0.20), (0.13, 0.05, 0.30), (0.24, 0.08, 0.44), (0.27, 0.09, 0.46)])), 0.009, "ferro", FERRO)


def oggetti(c):
    rastrelliera(c)

    # i cavalletti che aspettano lo scafo: la barca in costruzione ci si posa sopra (la chiglia a 0,56 m)
    x0, x1, y0, y1, *_ = OGGETTO["Barca in costruzione"]
    centro = (x0 + x1) / 2
    for y in (y0 + 1.15, y1 - 1.25):
        cavalletto(c, messo(centro, y), 1.7, 0.56)

    # in fondo: tavole lunghe appoggiate, banco e attrezzi
    fondo = Y1 - PARETE
    muro_ = fondo - 0.07
    for i, (dx, alto, storto) in enumerate(((0.0, 3.5, 0.10), (0.17, 3.9, 0.02), (0.33, 3.3, -0.05), (0.52, 3.7, 0.04))):
        posa = appoggiato(31.02 + dx, 16.72 + 0.03 * (i % 2), muro_ - 0.02, alto, storto)
        if i % 2:
            tornito(c, [(0.0, 0.0), (0.050, 0.004), (0.046, alto * 0.5), (0.034, alto), (0.0, alto + 0.004)], posa, "legno", FRESCO * c.a_caso(0.65, 0.85), 8)
        else:
            blocco(c, "legno", (0.15, 0.035, alto), lambda p, posa=posa: posa(p - (0.075, 0, 0)), 0.006, 0.8, 0.001, 0.004, FRESCO * c.a_caso(0.7, 0.9), fibra=2)
    for i in range(2):
        remo(c, appoggiato(34.72 + 0.17 * i, 16.95, muro_, 2.7 + 0.1 * i, 0.03), 2.8 + 0.1 * i)
    AGGIUNTI.append(("Tavole appoggiate", 31.28, 17.0, Z, 0.36, 1.6))
    AGGIUNTI.append(("Remi appoggiati", 34.80, 17.15, Z, 0.22, 1.6))

    x, lungo = 32.05, 2.3
    piano = messo(x, fondo - 0.06 - 0.6)
    banco(c, piano, lungo, 0.6, 0.86)
    ciotola(c, lambda p: piano(p + (0.40, 0.34, 0.86)), 0.13, 0.08, pieno=(0.75, 0.62, 0.42))
    blocco(c, "legno", (0.24, 0.07, 0.075), lambda p: piano(p + (0.95, 0.22, 0.86)), 0.012, 0.2, 0.001, 0.002, BRUNO * 1.1, fibra=0)  # pialla
    blocco(c, "legno", (0.03, 0.026, 0.10), lambda p: piano(p + (1.00, 0.242, 0.92)), 0.008, 0.2, 0, 0, BRUNO * 0.8, fibra=2)
    blocco(c, "ferro", (0.012, 0.045, 0.10), lambda p: piano(np.stack([p[:, 0] + 1.10 + p[:, 2] * 0.5, p[:, 1] + 0.232, p[:, 2] + 0.90], 1)), 0.001, 0.2, 0, 0, FERRO)
    for i in range(3):
        asse(c, piano, (1.50, 0.16 + 0.09 * i, 0.885), (2.08, 0.20 + 0.075 * i, 0.885), 0.05, 0.045, FRESCO * c.a_caso(0.8, 1.0))
    attrezzi(c, lambda p: p + (x + 0.15, fondo - 0.045, QUOTA + 1.22), 2.0)
    for i, u in enumerate((0.5, 1.15, 1.8)):
        AGGIUNTI.append(("Banco del maestro d'ascia", round(x + u, 2), round(fondo - 0.36, 2), Z, 0.36, 0.86))

    # la panca per sgrossare i remi, dietro il pilastro di mezzo: riceve luce dai due archi e non ingombra
    x, y = (X0 + X1) / 2, Y0 + MURO + 1.45
    panca_da_sgrosso(c, messo(x, y, 0, -90))
    AGGIUNTI.append(("Panca da sgrosso", x, round(y - 0.42, 2), Z, 0.27, 0.9))
    AGGIUNTI.append(("Panca da sgrosso", x, round(y + 0.42, 2), Z, 0.27, 0.9))
    trucioli(c, x, y, 0.26, 0.55, 60)
    trucioli(c, centro - 0.3, (y0 + y1) / 2, 0.55, 0.95, 55)

    # il barile dell'acqua per bagnare le tavole da piegare, davanti alla rastrelliera
    bx, by = X0 + PARETE + 0.42, Y0 + MURO + 0.42
    botte(c, messo(bx, by), 0.31, 0.92, coperta=False)
    tornito(c, [(0.268, 0.76), (0.0, 0.76)], messo(bx, by), "ferro", (0.13, 0.17, 0.17), 20)
    tornito(c, [(0.236, 0.915), (0.257, 0.75)], messo(bx, by), "legno", BRUNO * 0.4, 20)  # l'interno delle doghe
    AGGIUNTI.append(("Barile dell'acqua", bx, by, Z, 0.31, 0.92))

    # la pece, nell'angolo di pietra lontano dal legname
    fx, fy = X1 - PARETE - 0.52, fondo - 0.48
    fornello(c, messo(fx, fy))
    AGGIUNTI.append(("Focolare della pece", fx, fy, Z, 0.45, 0.6))

    # le cime per tirare gli scafi, appese al muro di destra vicino all'arco
    posa = verso_ovest(X1 - PARETE - 0.05, Y0 + MURO + 0.35)
    parete = lambda p: np.stack([posa(p)[:, 0], Y0 + MURO + 0.35 + p[:, 0], posa(p)[:, 2]], 1)
    asse(c, parete, (0, -0.03, 1.80), (1.9, -0.03, 1.80), 0.05, 0.13, BRUNO * 0.8)
    for u in (0.25, 0.80, 1.35, 1.75):
        piolo(c, lambda p: parete(p + (0, -0.04, 0)), u, 1.80)
    for u, r in ((0.25, 0.15), (0.80, 0.17), (1.35, 0.14)):
        matassa(c, lambda p, u=u: parete(p + (u, -0.05, 1.82)), r, 6)


# ---------------------------------------------------------------- ombra

def ombra(c):
    """Muri e falde pieni, un po' più piccoli del vero: getta l'ombra al posto delle pietre."""
    r = 0.07
    fondo = pianta.FONDO_RIMESSA + r  # il muro di fondo è nella rupe: la stanza è più profonda della facciata
    scatola(c, X0 + r, X1 - r, fondo, fondo + 0.3, Z - 0.3, GRONDA + 0.3)
    for a in (X0, X1 - PARETE):
        scatola(c, a + r, a + PARETE - r, Y0 + MURO, fondo, Z - 0.3, GRONDA)
    a, b = Y0 + r, Y0 + MURO - r
    for i in range(LUCI + 1):
        x = X0 + i * (PILA + LARGA)
        scatola(c, x + r, x + PILA - r, a, b, Z - 0.3, GRONDA + 0.2)
    passi = 10
    for x in CENTRI:  # sopra gli archi, a gradini che seguono la curva
        for i in range(passi):
            u0, u1 = x - LARGA / 2 - r + (LARGA + 2 * r) * i / passi, x - LARGA / 2 - r + (LARGA + 2 * r) * (i + 1) / passi
            alto = curva(np.array([u0, (u0 + u1) / 2, u1]) - X0, 0).max()
            scatola(c, u0, u1, a, b, Z + IMPOSTA + alto + 0.05, GRONDA + 0.2)
    a, b = X0 - SPORTO, X1 + SPORTO
    p = [(x, y, z - 0.02) for x in (a, b) for y, z in ((Y0 - SPORTO, GRONDA), (Y1 + SPORTO, GRONDA), (META, COLMO))]
    c.aggiungi("ombra", p, [[0, 3, 5, 2], [4, 1, 2, 5]], np.zeros((2, 4, 2)), (1, 1, 1), False)
    p = [(x, y, z) for x in (X0 + 0.02, X1 - 0.02) for y, z in ((Y0, GRONDA - 0.05), (Y1, GRONDA - 0.05), (Y1, tetto_a(Y1) - 0.04), (META, COLMO - 0.04), (Y0, tetto_a(Y0) - 0.04))]
    for base in (0, 5):
        g = [[base, base + 1, base + 2, base + 4]]
        c.aggiungi("ombra", p, g if base else [v[::-1] for v in g], np.zeros((1, 4, 2)), (1, 1, 1), False)
        t = [[base + 4, base + 2, base + 3]]
        c.aggiungi("ombra", p, t if base else [v[::-1] for v in t], np.zeros((1, 3, 2)), (1, 1, 1), False)


def tetto_lontano(c):
    a, b = X0 - SPORTO, X1 + SPORTO
    q = [in_falda(a, -0.04, -0.055), in_falda(b, -0.04, -0.055), in_falda(b, FALDA, -0.065), in_falda(a, FALDA, -0.065)]
    for posa in (lambda p: p, lambda p: np.stack([X0 + X1 - p[:, 0], Y0 + Y1 - p[:, 1], p[:, 2]], 1)):
        falda_lontana(c, q, posa)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    somma = 0
    for i, (nome, fai) in enumerate((("RimessaFacciata", facciata), ("RimessaFianchi", fianchi), ("RimessaTetto", tetto),
                                     ("Ombra_Rimessa", ombra), ("Lontano_RimessaArdesie", tetto_lontano))):
        c = Cantiere(300 + i)
        fai(c)
        pezzi = [(nome, c)] + ([("RimessaArdesie", stacca(c, "ardesia"))] if fai is tetto else [])
        for nome, c in pezzi:
            o = c.finisci(nome)
            n = sum(len(p.vertices) - 2 for p in o.data.polygons)
            somma += n
            print(f"{nome}: {n} triangoli")
    print("in tutto:", somma)


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    for o in AGGIUNTI:
        print("oggetto", o)
