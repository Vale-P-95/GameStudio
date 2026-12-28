"""Il primo angolo finito del porto: la loggia del pesce, il lastricato davanti e il bordo della banchina.

    python3 angolo_loggia.py USCITA.glb [--colmo 12.4]

Le misure vengono da `pianta.py`: se la pianta cambia, si rilancia e l'angolo si rifà.
Ogni oggetto ha un motivo: banchi per pulire il pesce lungo i muri, botti per salarlo in fondo, rete ad
asciugare appesa ai pioli, ceste vuote sotto la rete, due botti piene accanto alla porta, pronte per il carro.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pianta  # noqa: E402
from pezzi_veri import (BRUNO, GRIGIO, Cantiere, arco, assito, anello, banco, blocco, botte, cesta, ciotola, corsi, curva_arco, cuscino,  # noqa: E402
                        cesta_lontana, falda, falda_lontana, finestra, intonacata, lastricato, muro, pesce, rete, scatola, stacca, tinta_pietra, trave)

X0, X1, Y0, Y1, Z, GRONDA, COLMO, _ = pianta.EDIFICI["Loggia del pesce"]
if "--colmo" in sys.argv:  # per confrontare tetti più o meno ripidi senza toccare la pianta
    COLMO = float(sys.argv[sys.argv.index("--colmo") + 1])
SALE = pianta.SALE
LUCI, LARGA, ALTA = 4, 2.6, 2.7
IMPOSTA, CONCIO = 1.95, 0.40
MURO = 0.6
SPORTO = 0.4
LASTRE = (0.0, 26.5)  # il lastricato e il bordo, lungo la banchina
# il resto del piano davanti alla porta e alla rimessa: (x0, x1, y0, y1)
PIAZZALI = ((26.5, 29.0, 4.62, 10.0), (29.0, 40.0, 4.0, 10.0))
FINESTRE = ((1, (1.0, 0.93)), (3, (0.95, 1.0)))  # sopra quale arco, e quanto sono aperte le ante

PILA = (X1 - X0 - LUCI * LARGA) / (LUCI + 1)
CENTRI = [X0 + PILA + LARGA / 2 + i * (PILA + LARGA) for i in range(LUCI)]
TRAVE = ALTA + CONCIO  # dove finisce la pietra e comincia l'intonaco
PENDENZA = (COLMO - GRONDA) / ((Y1 - Y0) / 2 + SPORTO)


def davanti(p):
    return p + (X0, Y0, Z)


def dietro(y):
    """Un muro che guarda verso la montagna, visto da dentro: x corre al contrario."""
    return lambda p: np.stack([X1 - p[:, 0], y - p[:, 1], Z + p[:, 2]], 1)


def verso_est(x, y):
    """Un muro che guarda a est (+x): la sua x locale corre verso la montagna."""
    return lambda p: np.stack([x - p[:, 1], y + p[:, 0], Z + p[:, 2]], 1)


def verso_ovest(x, y):
    return lambda p: np.stack([x + p[:, 1], y - p[:, 0], Z + p[:, 2]], 1)


def umido(z):
    """Il muschio sta in basso, dove schizza l'acqua, e sotto la trave dove la pietra asciuga tardi."""
    return 0.55 * math.exp(-z / 0.45) + 0.12


def pilastri(c):
    for i in range(LUCI + 1):
        x = X0 + i * (PILA + LARGA)
        for a, b in zip(*[(t := corsi(c, IMPOSTA, 0.24, 0.40))[:-1], t[1:]]):
            piede = 0.03 if a == 0 else 0.0
            tagli = [0, PILA] if c.caso.random() < 0.45 else [0, PILA * c.a_caso(0.38, 0.62), PILA]
            buio = 1 - 0.30 * max(0, 1 - (a + b) / 1.2)
            for u, v in zip(tagli[:-1], tagli[1:]):
                f = c.a_caso(0.0, 0.022)
                blocco(c, "pietra", (v - u - 0.010 + (piede if len(tagli) == 2 else 0), MURO + f + piede * 2, b - a - 0.012),
                       (x + u + 0.005 - (piede / 2 if len(tagli) == 2 else 0), Y0 - f - piede, Z + a + 0.006), c.a_caso(0.022, 0.05), 0.14, 0.006, 0.017,
                       tinta_pietra(c, 1.0) * buio, dentro=0.35, muschio=umido(a) * c.a_caso(0, 1))
        for _ in range(5):  # muschio al piede, fuori dal passaggio
            cuscino(c, (x + c.a_caso(0.0, PILA), Y0 - c.a_caso(0.03, 0.09), Z + 0.008), c.a_caso(0.04, 0.10))
        blocco(c, "pietra", (PILA - 0.05, MURO - 0.05, IMPOSTA + 0.15), (x + 0.025, Y0 + 0.025, Z), 0.01, 1.0, 0, 0, (0.45, 0.42, 0.37))


def sopra_gli_archi(x):
    """L'altezza del dorso dei conci sopra l'imposta, per x lungo la facciata: da lì in su è muro."""
    r, sotto = curva_arco(LARGA, ALTA - IMPOSTA)
    r = r + CONCIO * 1.05
    x = np.asarray(x, float)[:, None] - (np.array(CENTRI) - X0)[None]
    return np.max(np.sqrt(np.maximum(r * r - x * x, 0)) - sotto, 1).clip(0)


def facciata(c):
    pilastri(c)
    for x in CENTRI:
        arco(c, LARGA, IMPOSTA, ALTA - IMPOSTA, MURO, lambda p, x=x: p + (x, Y0, Z), alto=CONCIO, muschio=0.22)
    alto = TRAVE - IMPOSTA
    muro(c, X1 - X0, alto, lambda p: davanti(p + (0, 0, IMPOSTA)), fondo=sopra_gli_archi, sporco=0, pezzo=(0.16, 0.44), corso=(0.15, 0.27),
         storto=0.018, muschio=lambda z: 0.30)
    # lato interno: stesso disegno, specchiato
    muro(c, X1 - X0, alto, lambda p: dietro(Y0 + MURO)(p + (0, 0, IMPOSTA)), fondo=sopra_gli_archi, sporco=0, pezzo=(0.3, 0.6),
         corso=(0.2, 0.3), passo=0.25, chiara=0.9)

    # la trave che porta il deposito del sale, in tre pezzi giuntati sopra i pilastri
    giunti = [X0 - 0.03, X0 + PILA * 1.5 + LARGA, X0 + PILA * 3.5 + LARGA * 3, X1 + 0.03]
    for a, b in zip(giunti[:-1], giunti[1:]):
        trave(c, (a, Y0 + 0.08, Z + TRAVE + 0.13), (b - 0.006, Y0 + 0.08, Z + TRAVE + 0.13), 0.30, 0.26, GRIGIO * 0.86, tondo=0.02, passo=0.3, storta=0.008)
    for i in range(LUCI + 1):  # teste delle travi maestre, che attraversano il muro
        x = min(max(X0 + PILA / 2 + i * (PILA + LARGA), X0 + 0.2), X1 - 0.2)
        trave(c, (x, Y0 - 0.17, Z + TRAVE - 0.10), (x, Y0 + 0.2, Z + TRAVE - 0.10), 0.20, 0.20, GRIGIO * 0.8, tondo=0.02)

    basso, cima = TRAVE + 0.26, GRONDA - Z + SPORTO * PENDENZA - 0.02
    buchi = [(CENTRI[i] - X0 - 0.475, CENTRI[i] - X0 + 0.475, 4.02, 4.87) for i, _ in FINESTRE]

    def tono(x, z):
        t = 1 - 0.22 * math.exp(-(z - basso) / 0.18) - 0.30 * math.exp(-(cima - z) / 0.22)
        for a, b, sotto, _ in buchi:  # colature sotto i davanzali
            if a - 0.1 < x < b + 0.1 and z < sotto:
                t -= 0.13 * math.exp(-(sotto - z) / 0.5)
        return t

    intonacata(c, 0, X1 - X0, basso, cima, lambda p: davanti(p + (0, 0.02, 0)), buchi, tono=tono)
    for (i, aperte), (_, _, sotto, sopra) in zip(FINESTRE, buchi):
        finestra(c, 0.95, sopra - sotto, lambda p, i=i, s=sotto: p + (CENTRI[i], Y0 + 0.02, Z + s), aperte)
    for x in (X0 + 0.10, X1 - 0.10):
        trave(c, (x, Y0 + 0.07, Z + basso), (x, Y0 + 0.07, Z + cima), 0.22, 0.22, GRIGIO * 0.8, su=(0, -1, 0), tondo=0.018)


def fianchi(c):
    """I due timpani: pietra fino alla trave, poi intonaco fino al tetto."""
    fondo = Y1 - Y0
    alto = COLMO - Z - 0.05
    cima = lambda y: alto - abs(y - fondo / 2) * PENDENZA
    for lato, posa in ((1, verso_est(X1 - 0.005, Y0)), (-1, verso_ovest(X0 + 0.005, Y1))):
        muro(c, fondo, TRAVE, posa, pezzo=(0.2, 0.7), corso=(0.16, 0.36), passo=0.2, storto=0.018, muschio=umido)
        intonacata(c, 0, fondo, TRAVE, alto, posa, cima=cima, tono=lambda y, z: 1 - 0.32 * math.exp(-(cima(y) - z) / 0.22))
        a, b = posa(np.array([(0.0, 0.03, TRAVE + 0.1), (fondo, 0.03, TRAVE + 0.1)]))
        trave(c, a, b, 0.16, 0.2, GRIGIO * 0.82)
        for y, h in ((0.11, TRAVE), (fondo - 0.11, TRAVE), (fondo / 2, TRAVE + 0.2)):
            a, b = posa(np.array([(y, 0.04, h), (y, 0.04, cima(y))]))
            trave(c, a, b, 0.18, 0.16, GRIGIO * 0.8, su=(lato, 0, 0))
    # la porta del sale, in cima alle scale: assi, traverse e anello
    giu, sud = SALE - Z, 15.75
    porta = verso_est(X1 + 0.062, sud)
    assito(c, 1.2, 2.2, lambda p: porta(p + (0, 0, giu)), 0.05, colore=BRUNO, asse=(0.14, 0.2))
    for h in (0.3, 1.1, 1.9):
        blocco(c, "legno", (1.12, 0.035, 0.13), lambda p, h=h: porta(p + (0.04, -0.03, giu + h)), 0.008, 0.4, 0.001, 0.002, BRUNO * 0.85, fibra=0)
    anello(c, np.array([1.02, -0.05, giu + 1.0]), 0.055, 0.008, porta)


def tetto(c):
    meta = (Y0 + Y1) / 2
    gira = lambda p: np.stack([X0 + X1 - p[:, 0], Y0 + Y1 - p[:, 1], p[:, 2]], 1)
    a, b = X0 - SPORTO, X1 + SPORTO
    for posa in (lambda p: p, gira):
        falda(c, a, b, (Y0 - SPORTO, GRONDA + 0.03), (meta, COLMO + 0.03), posa)
        q = np.array([(a, Y0 - SPORTO, GRONDA), (b, Y0 - SPORTO, GRONDA), (b, meta, COLMO), (a, meta, COLMO)])
        can_uv = np.array([[(0, 0), (0, b - a), (4.3, b - a), (4.3, 0)]])
        c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], can_uv, GRIGIO * 0.55, False)
        n = int((b - a) / 0.62)
        for i in range(n + 1):  # teste dei travetti sotto la gronda
            x = a + 0.08 + (b - a - 0.16) * i / n
            da = posa(np.array([(x, Y0 - SPORTO + 0.06, GRONDA - 0.045)]))[0]
            al = posa(np.array([(x, Y0 + 0.15, GRONDA - 0.045 + (SPORTO + 0.09) * PENDENZA)]))[0]
            trave(c, da, al, 0.09, 0.11, GRIGIO * 0.75, passo=0.5)
        for x in (a + 0.02, b - 0.02):  # mantovane sui timpani
            da = posa(np.array([(x, Y0 - SPORTO - 0.02, GRONDA - 0.07)]))[0]
            al = posa(np.array([(x, meta, COLMO - 0.06)]))[0]
            trave(c, da, al, 0.045, 0.22, GRIGIO * 0.78, tondo=0.008)
    x = a
    while x < b - 0.05:  # pietre di colmo, che tengono ferme le ultime ardesie nel vento
        w = min(c.a_caso(0.34, 0.60), b - x)
        if b - x - w < 0.2:
            w = b - x
        capo = x == a or x + w >= b - 0.01
        largo, h = (0.44, 0.34) if capo else (c.a_caso(0.30, 0.36), c.a_caso(0.17, 0.23))
        blocco(c, "pietra", (w - 0.012, largo, h), (x + 0.006, meta - largo / 2, COLMO - 0.03), 0.04, 0.14, 0.006, 0.016, tinta_pietra(c, 0.98), dentro=0.3)
        x += w


def dentro(c):
    fondo, soffitto = Y1 - 0.5, SALE - 0.3 - Z
    lungo = fondo - Y0 - MURO
    for largo, posa in ((X1 - X0 - 0.84, lambda p: p + (X0 + 0.42, fondo, Z)), (lungo + 0.06, verso_est(X0 + 0.5, Y0 + MURO)),
                        (lungo + 0.06, verso_ovest(X1 - 0.5, fondo + 0.06))):
        # sasso raccolto, non squadrato: nessuno spende scalpello dove si appoggiano le botti
        muro(c, largo, soffitto, posa, pezzo=(0.16, 0.60), corso=(0.14, 0.36), sporge=0.045, storto=0.026, tondo=0.045, passo=0.24,
             giunta=0.02, chiara=0.97, muschio=lambda z: 0.35 * math.exp(-z / 0.4))
    for i in range(1, LUCI):  # travi maestre sopra i pilastri, poi travicelli
        x = X0 + PILA / 2 + i * (PILA + LARGA)
        trave(c, (x, Y0 + 0.3, Z + soffitto - 0.13), (x, fondo + 0.05, Z + soffitto - 0.13), 0.24, 0.26, GRIGIO * 0.75, tondo=0.02)
    for y in np.arange(Y0 + MURO + 0.35, fondo - 0.1, 0.62):
        trave(c, (X0 + 0.45, y, Z + soffitto - 0.045), (X1 - 0.45, y, Z + soffitto - 0.045), 0.10, 0.09, GRIGIO * 0.7, passo=1.2)
    x = X0 + 0.45
    while x < X1 - 0.46:  # il tavolato del deposito, visto da sotto
        w = min(c.a_caso(0.18, 0.28), X1 - 0.45 - x)
        blocco(c, "legno", (w - 0.006, fondo - Y0 - MURO + 0.1, 0.03), (x, Y0 + MURO - 0.05, Z + soffitto), 0.004, 3.0, 0, 0,
               GRIGIO * c.a_caso(0.62, 0.82), fibra=1, senza=((2, 1),))
        x += w


def terreno(c):
    a, b = LASTRE
    quota = Z + 0.016
    porte = lambda x, y: 1 - 0.18 * math.exp(-abs(y - Y0) / 0.35)
    def verde(x, y):  # cresce dove non si cammina: contro i pilastri e lungo il cordolo
        pila = min(abs(x - X0 - PILA / 2 - i * (PILA + LARGA)) for i in range(LUCI + 1))
        return 0.10 + 0.75 * math.exp(-(Y0 - y) / 0.5) * math.exp(-max(0, pila - 0.3) / 0.35) + 0.35 * math.exp(-(y - 0.6) / 0.5)

    lastricato(c, a, b, 0.62, Y0, quota, sporco=porte, muschio=verde, passo=0.4)
    for piazza in PIAZZALI:
        lastricato(c, *piazza, quota, sporco=porte, muschio=lambda x, y: 0.12, passo=0.4)
    lastricato(c, X0 + 0.45, X1 - 0.45, Y0, Y1 - 0.45, quota, riga=(0.5, 0.8), pezzo=(0.6, 1.2), chiara=0.86,
               sporco=lambda x, y: 0.95, passo=0.4)
    x = a
    while x < b - 0.05:  # il cordolo: pietre lunghe, consumate dalle cime
        w = min(c.a_caso(0.9, 1.5), b - x)
        if b - x - w < 0.5:
            w = b - x
        blocco(c, "pietra", (w - 0.014, 0.69, 0.36), (x + 0.007, -0.07, quota - 0.36 - c.a_caso(0, 0.006)), 0.05, 0.16, 0.005, 0.012,
               tinta_pietra(c, 0.98), dentro=0.3, muschio=0.35 * c.a_caso(0, 1))
        x += w

    def marea(z):
        """Asciutto in alto, scuro e verde dove il mare arriva."""
        h = z - 1.2 - 0.3  # metri sopra il mare
        t = min(max((h - 0.2) / 1.1, 0), 1)
        return np.array([0.36, 0.42, 0.32]) * (1 - t) + np.array([1.0, 1.0, 0.98]) * t

    muro(c, b - a, Z - 0.35 + 1.5, lambda p: p + (a, -0.045, -1.5), spesso=0.22, pezzo=(0.6, 1.3), corso=(0.36, 0.52), sporge=0.03, tondo=0.045,
         passo=0.32, sporco=0, tono=marea, chiara=0.95, storto=0.02, muschio=lambda z: 0.25)
    for x in (15.1, 20.3):  # anelli per legare le barche tirate a riva, a portata di mano dalla spiaggia
        posa = lambda p, x=x: p + (x, -0.12, 1.45)
        anello(c, np.array([0, -0.03, -0.12]), 0.12, 0.016, posa, n=20)
        blocco(c, "ferro", (0.07, 0.12, 0.07), lambda p: posa(p + (-0.035, -0.045, -0.02)), 0.01, 0.3, 0, 0, (0.2, 0.17, 0.15))


def ombra(c):
    """Muri, solaio e tetto pieni, un po' più piccoli del vero: al tramonto il sole non passa fra le pietre."""
    r = 0.07
    scatola(c, X0 + r, X1 - r, Y1 - 0.5 + r, Y1 - r, Z - 0.3, GRONDA)
    for a in (X0, X1 - 0.5):
        scatola(c, a + r, a + 0.5 - r, Y0 + MURO, Y1 - r, Z - 0.3, GRONDA)
    scatola(c, X0 + r, X1 - r, Y0 + 0.2, Y1 - r, Z + TRAVE + 0.06, SALE + 0.1)
    a, b = Y0 + r, Y0 + MURO - r  # pilastri e archi: fanno ombra alle lanterne, che non guardano le pietre vere
    raggio, sotto = curva_arco(LARGA, ALTA - IMPOSTA)
    for i in range(LUCI + 1):
        x = X0 + i * (PILA + LARGA)
        scatola(c, x + r, x + PILA - r, a, b, Z - 0.3, Z + TRAVE)
    for x in CENTRI:
        tacche = np.linspace(x - LARGA / 2 - r, x + LARGA / 2 + r, 9)
        for u0, u1 in zip(tacche[:-1], tacche[1:]):
            d = min(abs(u0 - x), abs(u1 - x))
            alto = IMPOSTA - sotto + math.sqrt(max(raggio * raggio - d * d, 0))
            scatola(c, u0, u1, a, b, Z + alto + 0.05, Z + TRAVE)
    a, b, meta = X0 - SPORTO, X1 + SPORTO, (Y0 + Y1) / 2
    p = [(x, y, z) for x in (a, b) for y, z in ((Y0 - SPORTO, GRONDA - 0.02), (Y1 + SPORTO, GRONDA - 0.02), (meta, COLMO - 0.02))]
    c.aggiungi("ombra", p, [[0, 3, 5, 2], [4, 1, 2, 5], [1, 4, 3, 0]], np.zeros((3, 4, 2)), (1, 1, 1), False)
    c.aggiungi("ombra", p, [[0, 2, 1], [3, 4, 5]], np.zeros((2, 3, 2)), (1, 1, 1), False)


OGGETTI = []  # (nome, x, y, z, raggio o misure, alto): le collisioni che servono in più al gioco


def oggetti(c):
    # i due banchi del pesce della pianta, lungo i muri: in mezzo si cammina
    for x, y0, lungo in ((21.9, 11.2, 3.4), (10.3, 11.2, 4.6)):
        posa = lambda p, x=x, y0=y0: np.stack([x + 0.8 - p[:, 1], y0 + p[:, 0], Z + 0.012 + p[:, 2]], 1)
        banco(c, posa, lungo)
        su = lambda u, v, gira=0.0: (lambda p: posa(np.stack([p[:, 0] * math.cos(gira) - p[:, 1] * math.sin(gira) + u,
                                                               p[:, 0] * math.sin(gira) + p[:, 1] * math.cos(gira) + v, p[:, 2] + 0.9], 1)))
        ciotola(c, su(0.35, 0.52), 0.17, 0.10, pieno=(1.25, 1.27, 1.30))
        ciotola(c, su(0.72, 0.25), 0.12, 0.07)
        ciotola(c, su(0.72, 0.25), 0.115, 0.115)
        for i in range(5):
            pesce(c, su(1.25 + i * 0.17, 0.16 + c.a_caso(-0.02, 0.02), math.radians(90 + c.a_caso(-8, 8))), c.a_caso(0.38, 0.47))
        ciotola(c, su(2.45, 0.45), 0.20, 0.11, pieno=(1.25, 1.27, 1.30))
        # coltello da pulire, lasciato sul piano
        blocco(c, "legno", (0.11, 0.022, 0.018), lambda p: su(2.12, 0.58, 0.4)(p), 0.005, 0.2, 0, 0, BRUNO * 0.8, fibra=0)
        blocco(c, "ferro", (0.17, 0.026, 0.004), lambda p: su(2.12, 0.58, 0.4)(p + (0.11, -0.002, 0.006)), 0.001, 0.2, 0, 0, (0.55, 0.55, 0.55))
    for i in range(5):  # botti del sale, contro il fondo
        x = 14.0 + 0.34 + i * 0.68
        botte(c, lambda p, x=x: p + (x, 16.05, Z + 0.012), 0.315, 1.0 * c.a_caso(0.95, 1.0), coperta=True)
    rete(c, lambda p: p + (19.35, Y1 - 0.5 - 0.07, Z + 2.45))
    for x, y, r, h in ((18.6, 16.0, 0.27, 0.40), (19.4, 16.05, 0.24, 0.34), (20.15, 15.98, 0.29, 0.44)):
        OGGETTI.append(("Cesta sotto la rete", x, y, Z, r, h))
    for x, y in ((22.88, 9.58), (23.22, 9.02)):  # botti pronte per il carro, fuori dal passaggio della porta
        if x + 0.3 < 23.52:
            botte(c, lambda p, x=x, y=y: p + (x, y, Z + 0.012), 0.30, 0.95)
            OGGETTI.append(("Botte pronta", x, y, Z, 0.30, 0.95))
    OGGETTI.append(("Cesta pronta", 22.62, 8.98, Z, 0.27, 0.48))


def ceste(c, fai=cesta, **vicina):
    """Le ceste vuote sotto la rete, in una maglia loro: da lontano ne prende il posto una più semplice."""
    for x, y, r, h in ((18.6, 16.0, 0.27, 0.40), (19.4, 16.05, 0.24, 0.34), (20.15, 15.98, 0.29, 0.44)):
        fai(c, lambda p, x=x, y=y: p + (x, y, Z + 0.012), r, h)


def cesta_pronta(c, fai=cesta, **vicina):
    fai(c, lambda p: p + (22.62, 8.98, Z + 0.012), 0.27, 0.48, **vicina)


def tetto_lontano(c):
    meta, su = (Y0 + Y1) / 2, 0.03 + 0.035  # a metà dello spessore delle ardesie
    a, b, g = X0 - SPORTO, X1 + SPORTO, Y0 - SPORTO - 0.04
    q = [(a, g, GRONDA + su - 0.02), (b, g, GRONDA + su - 0.02), (b, meta, COLMO + su), (a, meta, COLMO + su)]
    for posa in (lambda p: p, lambda p: np.stack([X0 + X1 - p[:, 0], Y0 + Y1 - p[:, 1], p[:, 2]], 1)):
        falda_lontana(c, q, posa)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, (nome, fai) in enumerate((("LoggiaFacciata", facciata), ("LoggiaFianchi", fianchi), ("LoggiaTetto", tetto), ("LoggiaDentro", dentro),
                                     ("Banchina", terreno), ("Oggetti", oggetti), ("Ombra", ombra),
                                     ("Ceste", ceste), ("Lontano_Ceste", lambda c: ceste(c, cesta_lontana)),
                                     ("CestaPronta", lambda c: cesta_pronta(c, fine=2)), ("Lontano_CestaPronta", lambda c: cesta_pronta(c, cesta_lontana, fine=2)),
                                     ("Lontano_LoggiaArdesie", tetto_lontano))):
        c = Cantiere(100 + i)
        fai(c)
        pezzi = [(nome, c)] + ([("LoggiaArdesie", stacca(c, "ardesia"))] if fai is tetto else [])
        for nome, c in pezzi:
            o = c.finisci(nome)
            print(f"{nome}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli")


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    for o in OGGETTI:
        print("oggetto", o)
