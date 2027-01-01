"""La veleria da fuori: assi di quercia ingrigite su uno zoccolo di pietra, sportelli, tetto di ardesia, pennone con la vela.

    python3 veleria.py assets/art/environments/narrows_porto/veleria.glb

A che cosa serve: qui si tagliano, si cuciono e si tingono le vele del porto. Gli sportelli verso il mare si alzano per
avere luce sul banco; le stecche di quercia, fitte, tengono fuori gabbiani e ladri (e dicono che da li' non si entra).
Il pennone sporge dalla testata per stendere la vela finita: lo regge un palo con la sua saetta, e uno strallo lo tiene
appeso al colmo. Dietro, cinque sportelli chiusi. Si entra dalla porta a levante.
Le misure vengono da `pianta.py`: muri, porta, sportelli e vela stanno dove stavano nel grigio.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent)]
import case_terrazza as ct  # noqa: E402
import corderia as co  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
import protezioni as pr  # noqa: E402
from corderia import ARGENTO, CENERE, ORO, trave  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from ponte import corda, vesti  # noqa: E402

# i materiali si cambiano qui: il resto dello script non li nomina
MURO, ASSI, OMBRA, TRAVI, TETTO, VELO, TELA = "granito", "assi_mare", "assi_mare_umide", "trave_al_sole", "ardesia_licheni", "tela_ocra", "tela"
TINTE = {MURO: 1.0, ASSI: (2.3, 2.05, 1.8), OMBRA: (2.3, 2.1, 1.9), TRAVI: 2.4, VELO: 1.0, "ardesia_lontana": 1.3}  # come in ponte.py
X0, X1, Y0, Y1, Q, _, _, _ = P.EDIFICI["Veleria"]
LARGA, FONDA, MEZZO = X1 - X0, Y1 - Y0, (Y0 + Y1) / 2
GRONDA, COLMO = np.array([Y0 - 0.45, Q + 3.43]), np.array([MEZZO, Q + 5.64])
PENDE = (COLMO[1] - GRONDA[1]) / (COLMO[0] - GRONDA[0])
SBALZO = 0.4
ZOCCOLO, SOGLIA, ARCHITRAVE = 0.62, 0.90, 2.40  # cima dello zoccolo, davanzale e testa degli sportelli, sopra il piano
SPORTELLI = [X0 + 0.7 + i * 2.6 for i in range(5)]
LUCE = 2.2
ALZATI = (24, 19, 27, None, 22)  # gradi sopra l'orizzonte; None: chiuso
PORTA = (38.4 - Y0, 39.6 - Y0, 2.2)
GRIGIO = ARGENTO * (0.80, 0.80, 0.82)
BUIO = np.array([0.055, 0.050, 0.045])

VELA_TINTA = np.array([0.92, 0.90, 0.88])  # l'ocra sta nella tela cerata: qui solo luce e ombra


def giri(c, dove, asse, raggio, grosso, quanti, colore=ORO):
    """Giri di cima sottile: un filo solo, la trama la fa il materiale. Le cime grosse restano a tre trefoli (`corderia.giri`)."""
    if orti.LONTANO or grosso > 0.014:
        co.giri(c, dove, asse, raggio, grosso, quanti, colore)
        return
    base, _ = co.assi_di((0, 0, 0), asse)
    a = np.linspace(0, 2 * math.pi * quanti, 11 * quanti)
    pv.filo(c, np.stack([(a / a[-1] - 0.5) * quanti * grosso * 2.0, np.cos(a) * (raggio + grosso * 0.6), np.sin(a) * (raggio + grosso * 0.6)], 1) @ base + np.asarray(dove, float), grosso, colore=np.asarray(colore) * 0.92, k=5)


def chiodi(c, posa, dove, colore=FERRO):
    """Teste di chiodo sulle assi: una piramide bassa a testa, tutte insieme. `dove`: (u, v) sulla faccia, z."""
    d = np.array(dove, float)
    sf = np.array([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1), (0, -0.7, 0)]) * 0.0065
    p = (d[:, None] + sf[None]).reshape(-1, 3)
    f = (np.arange(len(d))[:, None, None] * 5 + np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])).reshape(-1, 3)
    c.aggiungi("ferro", posa(p), f, p[f][:, :, [0, 2]], colore, False)


LATI = {
    "davanti": lambda p: np.stack([X0 + p[:, 0], Y0 + p[:, 1], Q + p[:, 2]], 1),
    "dietro": lambda p: np.stack([X1 - p[:, 0], Y1 - p[:, 1], Q + p[:, 2]], 1),
    "levante": lambda p: np.stack([X1 - p[:, 1], Y0 + p[:, 0], Q + p[:, 2]], 1),
    "ponente": lambda p: np.stack([X0 + p[:, 1], Y1 - p[:, 0], Q + p[:, 2]], 1),
}


def sotto_falda(u):
    """Quanto e' alto il muro di testata a `u` metri dallo spigolo, sopra il piano."""
    u = np.asarray(u, float)
    return GRONDA[1] - Q + (np.minimum(u, FONDA - u) + 0.45) * PENDE - 0.07


def punti(posa, *p):
    return posa(np.array(p, float))


def asse_lunga(c, posa, da, a, largo, alto, colore, su=(0, 0, 1), **k):
    trave(c, *punti(posa, da, a), largo, alto, colore, su, materiale=TRAVI, **k)


def piano(c, posa, angoli, colore, materiale=ASSI):
    """Un pannello dritto dietro le fessure, perche' non ci si veda attraverso."""
    q = np.array(angoli, float)
    c.aggiungi(materiale, posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], colore, False)


def parete(c, posa, larga, cima, buchi=(), da=ZOCCOLO + 0.20, seme=0):
    """Assi verticali, larghe e strette, accostate come venivano dal tronco. `cima(u)`; `buchi`: (u0, u1, z0, z1)."""
    u, teste = 0.0, []
    while u < larga - 1e-6:
        w = c.a_caso(0.15, 0.30)
        if larga - u - w < 0.12:
            w = larga - u
        for a, b, z0, z1 in buchi:  # le assi si fermano sul bordo delle aperture
            for bordo in (a, b):
                if u + 0.05 < bordo < u + w:
                    w = bordo - u
        m = u + w / 2
        tratti, sotto = [], da + c.a_caso(-0.012, 0.012)
        for a, b, z0, z1 in sorted((q for q in buchi if q[0] < m < q[1]), key=lambda q: q[2]):
            if z0 > sotto + 0.03:
                tratti.append((sotto, z0))
            sotto = max(sotto, z1)
        tratti.append((sotto, None))
        caso = c.caso.random()
        tinta = orti.FRESCO * c.a_caso(0.62, 0.76) if caso > 0.965 else GRIGIO * c.a_caso(0.66, 1.16) * (1, c.a_caso(0.96, 1.01), c.a_caso(0.90, 1.02))
        esce, storta = c.a_caso(-0.006, 0.008), c.a_caso(-0.006, 0.006)
        for z0, z1 in tratti:
            alto = float(cima(m)) - z0 if z1 is None else z1 - z0
            if alto < 0.05:
                continue

            def porta(p, u=u, z0=z0, z1=z1, alto=alto):
                x = u + 0.003 + p[:, 0]
                z = z0 + p[:, 2] * ((cima(x) - z0) / alto if z1 is None else 1)
                return posa(np.stack([x + storta * (z - 1.5), p[:, 1] - esce, z], 1))

            n = len(c.parti[ASSI])
            pv.blocco(c, ASSI, (w - 0.006, 0.032, alto), porta, 0.005, 0.24, 0.0012, 0.003, tinta, fibra=2, dentro=0.30, senza=((1, 1),))
            q = c.parti[ASSI][n]  # bagnato in basso, lavato dalla pioggia in alto
            h = q[0][:, 2] - Q - da
            vela = 1 - 0.34 * np.exp(-h / 0.28) - 0.16 * np.exp(-np.maximum(3.3 - h, 0) / 0.3)
            verde = (0.5 * np.exp(-h / 0.22) * (0.4 + c.caso.random()))[:, None]
            c.parti[ASSI][n] = (*q[:3], q[3] * vela[:, None] * (1 - verde) + pv.MUSCHIO * 0.62 * verde, q[4])
            teste += [(x + storta * (z - 1.5), -esce - 0.001, z) for z in (da + 0.10, 2.0, 2.98) if z0 < z < z0 + alto - 0.05 for x in (u + w * 0.28, u + w * 0.74)]
        u += w
    if not orti.LONTANO:
        chiodi(c, posa, teste)


def zoccolo(c, posa, larga, buchi=()):
    """Il muro basso che tiene il legno fuori dal bagnato, con la sua copertina di lastre."""
    tratti, a = [], 0.0
    for u0, u1 in buchi:
        tratti.append((a, u0))
        a = u1
    tratti.append((a, larga))
    for a, b in tratti:
        for z0, z1 in ((-0.12, 0.17), (0.17, ZOCCOLO - 0.09)):
            u = a
            while u < b - 1e-6:
                w = c.a_caso(0.30, 0.72)
                if b - u - w < 0.2:
                    w = b - u
                alto, esce = z1 - z0, c.a_caso(0.025, 0.055)
                spezza = c.caso.random() < 0.25 and alto > 0.3
                for k, (s0, s1) in enumerate(((0, 0.5), (0.5, 1)) if spezza else ((0, 1),)):
                    pv.blocco(c, MURO, (w - 0.012, 0.24, alto * (s1 - s0) - 0.012), lambda p, u=u, s0=s0: posa(p + (u + 0.006, -esce, z0 + alto * s0 + 0.006)), 0.028 * c.a_caso(0.7, 1.5), 0.15, 0.005, 0.014,
                              pv.tinta_pietra(c, 0.98) * (0.84 if z0 < 0 else 1), dentro=0.36, muschio=c.a_caso(0, 0.4) * (1 if z0 < 0 else 0.5), senza=((1, 1),))
                u += w
        piano(c, posa, [(a, 0.03, -0.1), (b, 0.03, -0.1), (b, 0.03, ZOCCOLO), (a, 0.03, ZOCCOLO)], (0.42, 0.40, 0.36), MURO)
        u = a
        while u < b - 1e-6:
            w = c.a_caso(0.5, 1.0)
            if b - u - w < 0.3:
                w = b - u
            pv.blocco(c, MURO, (w - 0.008, 0.30, 0.085), lambda p, u=u: posa(p + (u + 0.004, -0.075, ZOCCOLO - 0.088)), 0.016, 0.16, 0.003, 0.009, pv.tinta_pietra(c, 1.04), dentro=0.25, muschio=c.a_caso(0, 0.3), senza=((1, 1),))
            u += w


def telaio(c, posa, larga, ritti, buchi=()):
    """La trave di piede sopra lo zoccolo e i ritti che si vedono fra le assi."""
    a = 0.0
    for u0, u1 in (*buchi, (larga, larga)):
        asse_lunga(c, posa, (a, 0.05, ZOCCOLO + 0.10), (u0, 0.05, ZOCCOLO + 0.10), 0.17, 0.20, GRIGIO * 0.74, spacchi=2)
        a = u1
    for u, alto in ritti:
        asse_lunga(c, posa, (u, 0.045, ZOCCOLO + 0.19), (u, 0.045, alto), 0.17, 0.17, GRIGIO * 0.78, (0, 1, 0) if posa in (LATI["davanti"], LATI["dietro"]) else (1, 0, 0), spacchi=2)


# ---------------------------------------------------------------- il fronte con gli sportelli

def sportello(c, i, gradi):
    """Cinque assi su due traverse, appeso in alto a due bandelle. Alzato lo tengono due puntelli piantati nei ritti."""
    u0, chiuso = SPORTELLI[i] - X0, gradi is None
    a = math.radians(-90 if chiuso else gradi)
    alto = ARCHITRAVE - SOGLIA + 0.04
    perno = np.array([u0, -0.055, ARCHITRAVE + 0.03])

    def posa(p):  # p: lungo, spessore (0 = faccia che guarda in su o fuori), distanza dal perno
        q = np.stack([p[:, 0], -p[:, 2] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 2] * math.sin(a) - p[:, 1] * math.cos(a)], 1)
        return LATI["davanti"](q + perno)

    v = 0.0
    while v < alto - 1e-6:  # le assi corrono per il lungo
        w = c.a_caso(0.22, 0.34)
        if alto - v - w < 0.15:
            w = alto - v
        pv.blocco(c, ASSI, (LUCE + 0.04 + c.a_caso(-0.02, 0.02), 0.030, w - 0.007), lambda p, v=v, s=c.a_caso(-0.004, 0.004): posa(p + (-0.02, s, v)), 0.005, 0.3, 0.001, 0.004,
                  GRIGIO * c.a_caso(0.62, 1.05), fibra=0, dentro=0.25)
        v += w
    for u in (0.26, LUCE - 0.26):
        trave(c, *posa(np.array([(u, 0.052, 0.05), (u, 0.052, alto - 0.05)])), 0.11, 0.045, GRIGIO * 0.72, posa(np.array([(0, 0, 0)]))[0] - posa(np.array([(0, 1, 0)]))[0], materiale=TRAVI, spacchi=0)
        pv.blocco(c, "ferro", (0.05, 0.010, 0.62), lambda p, u=u: posa(p + (u - 0.025, -0.010, -0.03)), 0.003, 0.2, 0.0005, 0.001, FERRO)
        if not orti.LONTANO:
            n = posa(np.array([(0, -1, 0)]))[0] - posa(np.array([(0, 0, 0)]))[0]
            for v in (0.10, 0.28, 0.48):
                borchia(c, posa(np.array([(u, -0.010, v)]))[0], n, 0.011)
    if chiuso:  # il catenaccio di legno
        asse_lunga(c, LATI["davanti"], (u0 + LUCE / 2 - 0.35, -0.12, SOGLIA + 0.25), (u0 + LUCE / 2 + 0.35, -0.12, SOGLIA + 0.25), 0.05, 0.08, GRIGIO * 0.7, spacchi=0)
        return
    for u, v in ((-0.02, 0.80), (LUCE + 0.02, 0.84)):  # i puntelli stanno sopra la testa di chi passa
        dentro = 0.10 if u < 1 else -0.10
        testa = posa(np.array([(u + dentro, 0.035, v)]))[0]
        piede = punti(LATI["davanti"], (u0 + u, -0.045, 1.98))[0]
        trave(c, piede, testa, 0.05, 0.05, GRIGIO * c.a_caso(0.7, 0.95), (1, 0, 0), materiale=TRAVI, spacchi=0)


def fronte(c):
    posa = LATI["davanti"]
    zoccolo(c, posa, LARGA)
    buchi = [(x - X0, x - X0 + LUCE, SOGLIA - 0.06, ARCHITRAVE + 0.06) for x in SPORTELLI]
    ritti = [(0.10, 3.45), *((x - X0 + LUCE + 0.20, 3.45) for x in SPORTELLI[:-1]), (LARGA - 0.10, 3.45)]
    telaio(c, posa, LARGA, ritti)
    parete(c, posa, LARGA, lambda u: 0 * np.asarray(u, float) + 3.56, buchi)
    for a, b in ((0, buchi[0][0]), *((buchi[k][1], buchi[k + 1][0]) for k in range(4)), (buchi[-1][1], LARGA)):
        piano(c, posa, [(a, 0.06, 0.6), (b, 0.06, 0.6), (b, 0.06, 3.6), (a, 0.06, 3.6)], BUIO)
    piano(c, posa, [(0, 0.06, ARCHITRAVE), (LARGA, 0.06, ARCHITRAVE), (LARGA, 0.06, 3.6), (0, 0.06, 3.6)], BUIO)
    for i, x in enumerate(SPORTELLI):
        u0 = x - X0
        asse_lunga(c, posa, (u0 - 0.10, 0.02, SOGLIA - 0.045), (u0 + LUCE + 0.10, 0.02, SOGLIA - 0.045), 0.24, 0.09, GRIGIO * 0.92, spacchi=1)  # il davanzale, lucido di gomiti
        asse_lunga(c, posa, (u0 - 0.12, 0.03, ARCHITRAVE + 0.09), (u0 + LUCE + 0.12, 0.03, ARCHITRAVE + 0.09), 0.17, 0.15, GRIGIO * 0.76, spacchi=1)
        for u in (u0 - 0.03, u0 + LUCE + 0.03):
            asse_lunga(c, posa, (u, 0.05, SOGLIA), (u, 0.05, ARCHITRAVE + 0.02), 0.09, 0.14, GRIGIO * 0.74, (0, 1, 0), spacchi=0)
        sportello(c, i, ALZATI[i])
        if ALZATI[i] is not None:
            for k in range(1, 7):
                u = u0 + LUCE * k / 7 + c.a_caso(-0.01, 0.01)
                orti.legno(c, punti(posa, (u, 0.055, SOGLIA - 0.02))[0], punti(posa, (u, 0.055, ARCHITRAVE + 0.03))[0], 0.019, GRIGIO * c.a_caso(0.7, 0.95), 0.003, 0.05)
    asse_lunga(c, posa, (-0.30, 0.06, 3.52), (LARGA + 0.30, 0.06, 3.52), 0.19, 0.18, GRIGIO * 0.70, spacchi=2)  # la banchina del tetto
    for x, n in ((SPORTELLI[0] + LUCE + 0.20, 5), (SPORTELLI[3] + LUCE + 0.20, 4)):  # cime appese ai ritti
        u = x - X0
        orti.legno(c, punti(posa, (u, -0.02, 2.06))[0], punti(posa, (u, -0.16, 2.10))[0], 0.016, GRIGIO * 0.8, 0.0, 0.1)
        for k in range(n):
            a = np.linspace(0, 2 * math.pi, 8 if orti.LONTANO else 30)
            r, lungo = 0.10 + 0.012 * c.a_caso(-1, 1), 0.26 + 0.02 * c.a_caso(-1, 1)
            corda(c, punti(posa, *np.stack([u + np.sin(a) * r, 0 * a - 0.065 - 0.022 * k, 2.07 - lungo + np.cos(a) * lungo], 1)), 0.0125, ORO * c.a_caso(0.68, 0.9))


def dentro(c):
    """Quello che si vede fra le stecche: il banco, rotoli di tela, cime, ceste, una botte di corteccia per tingere."""
    posa, scuro = LATI["davanti"], 0.86
    fondo = 1.75
    piano(c, posa, [(0.1, fondo, 0.5), (LARGA - 0.1, fondo, 0.5), (LARGA - 0.1, fondo, 3.4), (0.1, fondo, 3.4)], GRIGIO * 0.46)
    for u in (0.1, LARGA - 0.1):
        q = np.array([(u, 0.07, 0.5), (u, fondo, 0.5), (u, fondo, 3.4), (u, 0.07, 3.4)], float)
        c.aggiungi(ASSI, posa(q), [[0, 1, 2, 3] if u > 1 else [3, 2, 1, 0]], q[None][:, :, [1, 2]], GRIGIO * 0.46, False)
    q = np.array([(0.1, 0.07, 3.3), (LARGA - 0.1, 0.07, 3.3), (LARGA - 0.1, fondo, 3.3), (0.1, fondo, 3.3)], float)
    c.aggiungi(ASSI, posa(q), [[3, 2, 1, 0]], q[None][:, :, [0, 1]], GRIGIO * 0.26, False)
    z = SOGLIA - 0.14
    for k in range(5):  # il banco corre per tutta la casa
        asse_lunga(c, posa, (0.12, 0.28 + k * 0.30, z - 0.03), (LARGA - 0.12, 0.28 + k * 0.30, z - 0.03), 0.292, 0.06, GRIGIO * 0.84 * c.a_caso(0.85, 1.1), spacchi=0, passo=0.5)
    for u in np.arange(0.8, LARGA, 2.6):
        asse_lunga(c, posa, (u - 0.1, fondo - 0.10, 0.6), (u - 0.1, fondo - 0.10, 3.3), 0.16, 0.16, GRIGIO * 0.6, spacchi=0)
    ocra, grezza = pr.TELA * (0.90, 0.72, 0.50), pr.TELA * scuro

    def rotolo(a, b, v, h, r, tinta, telo=TELA):
        """Una vela arrotolata a mano: molle fra un legaccio e l'altro, grinze dove la cima stringe, il lembo che pende davanti."""
        lega = [a + (b - a) * (q + c.a_caso(-0.03, 0.03)) for q in (0.13, 0.36, 0.62, 0.87)]
        n, k = (6, 8) if orti.LONTANO else (64, 36)
        fase = c.caso.uniform(0, 6.28, 4)

        def pelle(U, T, fuori=0.0):
            vicino = np.min([np.abs(U - q) for q in lega], axis=0)
            stretto = 1 - 0.15 * np.exp(-((vicino / 0.055) ** 2)) - 0.06 * np.exp(-vicino / 0.14)
            grinze = 0.085 * np.exp(-vicino / 0.13) * np.cos(T * 11 + fase[0] + 1.5 * np.sin(U * 9)) * np.clip(vicino / 0.03, 0.2, 1)
            molle = 0.055 * np.sin(T * 2 + U * 2.6 + fase[1]) + 0.030 * np.sin(T * 3 - U * 5.1 + fase[2]) + 0.014 * np.sin(T * 7 + U * 13 + fase[3])
            capo = 1 - 0.12 * np.exp(-np.minimum(U - a, b - U) / 0.10)
            R = r * stretto * capo * (1 + grinze + molle) + fuori
            z = np.maximum(np.sin(T) * R * 0.94, -r * 0.80)  # sotto si schiaccia sul banco
            return np.stack([U + 0.03 * np.sin(T * 2 + fase[1]) * (np.abs(2 * (U - a) / (b - a) - 1) > 0.97), v + np.cos(T) * R * 1.04, h + z], -1), stretto * (1 + grinze * 3)

        U, T = np.meshgrid(np.linspace(a, b, n), np.linspace(0, 2 * math.pi, k + 1), indexing="ij")
        p, luce = pelle(U, T)
        col = np.asarray(tinta) * np.clip(luce, 0.6, 1.1)[..., None]
        co.griglia(c, telo, posa(p.reshape(-1, 3)).reshape(p.shape)[:, ::-1], np.stack([U, T * r], -1)[:, ::-1], col[:, ::-1])
        m = 3 if orti.LONTANO else 12  # il lembo: gira da sopra verso chi guarda e pende
        U, K = np.meshgrid(np.linspace(a + 0.05, b - 0.07, n), np.linspace(0, 1, m), indexing="ij")
        p, luce = pelle(U, math.pi * (0.58 + 0.45 * np.minimum(K / 0.7, 1)), 0.010)
        giu = np.clip((K - 0.7) / 0.3, 0, 1)
        p[..., 2] -= giu * (0.085 + 0.035 * np.sin(U * 6.1 + fase[2]) + 0.015 * np.sin(U * 15))
        p[..., 1] -= giu * (0.012 + 0.022 * np.sin(U * 17 + fase[0]))
        col = np.asarray(tinta) * 1.06 * np.clip(luce, 0.6, 1.1)[..., None]
        uv = np.stack([U, K * r * 2.1], -1)
        co.griglia(c, telo, posa(p.reshape(-1, 3)).reshape(p.shape), uv, col)
        co.griglia(c, telo, posa((p + (0, 0.004, 0)).reshape(-1, 3)).reshape(p.shape)[:, ::-1], uv[:, ::-1], col[:, ::-1] * 0.6)
        for uu, s in ((a, -1), (b, 1)):  # in testa si vedono i giri della tela
            T = np.linspace(0, 2 * math.pi, k + 1)
            bordo = pelle(0 * T + uu, T)[0]
            disco = np.r_[[(uu - s * 0.03, v, h)], bordo]
            f = np.array([(0, j, j + 1) if s > 0 else (0, j + 1, j) for j in range(1, k + 1)])
            c.aggiungi(telo, posa(disco), f, disco[f][:, :, 1:], np.asarray(tinta) * 0.45, False)
            if not orti.LONTANO:
                t = np.linspace(0, 2 * math.pi * 4.5, 100)
                g = r * 0.86 * (0.10 + 0.88 * t / t[-1]) * (1 + 0.05 * np.sin(t * 2 + fase[1]))
                pv.filo(c, posa(np.stack([0 * t + uu + s * 0.003, v + np.cos(t) * g, h + np.maximum(np.sin(t) * g * 0.94, -r * 0.78)], 1)), 0.007, telo, np.asarray(tinta), 4)
        for k_, q in enumerate(lega):  # due giri storti e un capo che avanza
            T = np.linspace(-0.5, 4 * math.pi + 0.3, 10 if orti.LONTANO else 52)
            giro = pelle(q + 0.022 * np.sin(T * 0.5 + k_) + 0.004 * T, T, 0.008)[0]
            pv.filo(c, posa(giro), 0.009, colore=CENERE * 0.85, k=4)

    def matassa(u, v, h, r, strati):
        for s in range(strati):
            a = np.linspace(0, 2 * math.pi * 2, 14 if orti.LONTANO else 56)
            corda(c, posa(np.stack([u + np.cos(a) * (r - 0.018 * a / a[-1] * 2), v + np.sin(a) * (r - 0.018 * a / a[-1] * 2), 0 * a + h + 0.018 + s * 0.034], 1)), 0.018, ORO * c.a_caso(0.62, 0.85), 3)

    def messo(u, v, h):
        return lambda p: posa(p + (u, v, h))

    u = [x - X0 for x in SPORTELLI]
    pv.botte(c, messo(u[0] + 0.45, 0.62, z), 0.27, 0.72)
    matassa(u[0] + 1.10, 0.52, z, 0.20, 5)
    matassa(u[0] + 1.68, 0.60, z, 0.23, 3)
    rotolo(u[1] + 0.10, u[1] + 2.15, 0.62, z + 0.24, 0.25, ocra)
    rotolo(u[1] + 0.22, u[1] + 2.05, 1.14, z + 0.21, 0.21, grezza * 0.8)
    for du, dv, r in ((0.42, 0.50, 0.24), (1.72, 0.56, 0.27)):
        pv.cesta_lontana(c, messo(u[2] + du, dv, z), r, 0.36, colore=np.array([0.55, 0.46, 0.34]) * 0.8)
    matassa(u[2] + 1.08, 0.55, z, 0.19, 4)
    rotolo(u[4] + 0.20, u[4] + 2.0, 0.58, z + 0.22, 0.22, grezza)
    rotolo(u[4] + 0.30, u[4] + 1.9, 1.05, z + 0.20, 0.20, ocra * 0.8)


# ---------------------------------------------------------------- le altre tre pareti

def chiuso(c, posa, u0, u1, z0, z1):
    """Uno sportello chiuso, appoggiato sulle assi: due traverse, due bandelle, il suo architrave."""
    v, alto = 0.0, z1 - z0
    while v < alto - 1e-6:
        w = c.a_caso(0.18, 0.28)
        if alto - v - w < 0.12:
            w = alto - v
        pv.blocco(c, ASSI, (u1 - u0 + c.a_caso(-0.02, 0.02), 0.030, w - 0.006), lambda p, v=v: posa(p + (u0, -0.040, z0 + v)), 0.005, 0.3, 0.001, 0.003, GRIGIO * c.a_caso(0.72, 1.08), fibra=0, dentro=0.25, senza=((1, 1),))
        v += w
    for u in (u0 + 0.2, u1 - 0.2):
        asse_lunga(c, posa, (u, -0.058, z0 + 0.04), (u, -0.058, z1 - 0.04), 0.10, 0.036, GRIGIO * 0.70, punti(posa, (0, -1, 0))[0] - punti(posa, (0, 0, 0))[0], spacchi=0)
        pv.blocco(c, "ferro", (0.045, 0.012, 0.26), lambda p, u=u: posa(p + (u - 0.0225, -0.086, z1 - 0.18)), 0.003, 0.2, 0.0005, 0.001, FERRO)
    asse_lunga(c, posa, (u0 - 0.10, -0.045, z1 + 0.05), (u1 + 0.10, -0.045, z1 + 0.05), 0.11, 0.09, GRIGIO * 0.72, spacchi=1)
    asse_lunga(c, posa, (u0 - 0.08, -0.045, z0 - 0.04), (u1 + 0.08, -0.045, z0 - 0.04), 0.11, 0.07, GRIGIO * 0.80, spacchi=0)


def retro(c):
    posa = LATI["dietro"]
    zoccolo(c, posa, LARGA)
    telaio(c, posa, LARGA, [(0.10, 3.45), (LARGA - 0.10, 3.45)])
    parete(c, posa, LARGA, lambda u: 0 * np.asarray(u, float) + 3.56)
    piano(c, posa, [(0, 0.05, 0.6), (LARGA, 0.05, 0.6), (LARGA, 0.05, 3.6), (0, 0.05, 3.6)], BUIO)
    for i in range(5):
        m = 1.8 + i * 2.6
        chiuso(c, posa, m - 0.72, m + 0.72, 1.42, 2.22)
    asse_lunga(c, posa, (-0.30, 0.06, 3.52), (LARGA + 0.30, 0.06, 3.52), 0.19, 0.18, GRIGIO * 0.70, spacchi=2)


def timpano(c, posa):
    """Il buio dietro le assi di una testata, fino al colmo."""
    q = np.array([(0, 0.05, 0.6), (FONDA, 0.05, 0.6), (FONDA, 0.05, sotto_falda(FONDA)), (FONDA / 2, 0.05, sotto_falda(FONDA / 2)), (0, 0.05, sotto_falda(0))], float)
    f = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)])
    c.aggiungi(ASSI, posa(q), f, q[f][:, :, [0, 2]], BUIO, False)


def testate(c):
    posa = LATI["levante"]
    p0, p1, alta = PORTA
    zoccolo(c, posa, FONDA, [(p0 - 0.14, p1 + 0.14)])
    telaio(c, posa, FONDA, [(0.10, 3.5), (FONDA - 0.10, 3.5)], [(p0 - 0.14, p1 + 0.14)])
    sfiato = (2.86, 3.14, 4.05, 4.37)
    parete(c, posa, FONDA, sotto_falda, [(p0 - 0.14, p1 + 0.14, 0, alta + 0.16), sfiato])
    timpano(c, posa)
    for u in (p0 - 0.07, p1 + 0.07):
        asse_lunga(c, posa, (u, 0.03, 0.0), (u, 0.03, alta + 0.02), 0.17, 0.15, GRIGIO * 0.76, (1, 0, 0), spacchi=1)
    asse_lunga(c, posa, (p0 - 0.26, 0.02, alta + 0.10), (p1 + 0.26, 0.02, alta + 0.10), 0.20, 0.17, GRIGIO * 0.74, spacchi=2)
    piano(c, posa, [(p0, 0.115, 0), (p1, 0.115, 0), (p1, 0.115, alta), (p0, 0.115, alta)], BUIO)
    u = p0
    while u < p1 - 1e-6:  # la porta: assi larghe, chiodate su due traverse di dentro
        w = c.a_caso(0.17, 0.27)
        if p1 - u - w < 0.13:
            w = p1 - u
        pv.blocco(c, ASSI, (w - 0.006, 0.045, alta - 0.05), lambda p, u=u: posa(p + (u + 0.003, 0.045, 0.045)), 0.006, 0.25, 0.001, 0.003, GRIGIO * (1.05, 0.97, 0.86) * c.a_caso(0.72, 0.95), fibra=2, dentro=0.3)
        u += w
    for h in (0.36, 1.78):
        ct.bandella(c, posa, p0 + 0.02, p1 - 0.22, h, 0.045)
    pv.blocco(c, "ferro", (0.10, 0.012, 0.16), lambda p: posa(p + (p1 - 0.20, 0.034, 1.0)), 0.004, 0.1, 0.0005, 0.001, FERRO)
    pv.anello(c, np.array([p1 - 0.15, 0.020, 1.05]), 0.055, 0.009, posa, colore=FERRO * 1.15)
    pv.blocco(c, MURO, (p1 - p0 + 0.34, 0.62, 0.15), lambda p: posa(p + (p0 - 0.17, -0.46, -0.085)), 0.022, 0.12, 0.003, 0.010, pv.tinta_pietra(c, 1.0), dentro=0.2, muschio=0.1)
    a, b, z0, z1 = sfiato
    for q in (((a - 0.06, 0.0, z0 - 0.03), (b + 0.06, 0.0, z0 - 0.03)), ((a - 0.06, 0.0, z1 + 0.03), (b + 0.06, 0.0, z1 + 0.03))):
        asse_lunga(c, posa, *q, 0.10, 0.06, GRIGIO * 0.75, spacchi=0)
    asse_lunga(c, posa, ((a + b) / 2, 0.02, z0), ((a + b) / 2, 0.02, z1), 0.03, 0.03, GRIGIO * 0.7, (1, 0, 0), spacchi=0)

    posa = LATI["ponente"]
    zoccolo(c, posa, FONDA)
    telaio(c, posa, FONDA, [(0.10, 3.5), (FONDA - 0.10, 3.5)])
    parete(c, posa, FONDA, sotto_falda)
    timpano(c, posa)
    chiuso(c, posa, 2.5, 3.4, 3.76, 4.56)
    for lato in ("levante", "ponente"):  # la catena che lega i due muri lunghi
        asse_lunga(c, LATI[lato], (-0.16, 0.0, 3.52), (FONDA + 0.16, 0.0, 3.52), 0.13, 0.19, GRIGIO * 0.72, spacchi=2)


# ---------------------------------------------------------------- il tetto

def cede(p):
    """Cent'anni di ardesia: il colmo si e' abbassato in mezzo, e le falde ondeggiano appena."""
    t = np.clip((p[:, 0] - X0 + SBALZO) / (LARGA + 2 * SBALZO), 0, 1)
    alto = np.clip((p[:, 2] - GRONDA[1]) / (COLMO[1] - GRONDA[1]), 0, 1)
    q = p.copy()
    q[:, 2] -= (0.085 * np.sin(math.pi * t) + 0.012 * np.sin(p[:, 0] * 1.9) * np.sin(math.pi * t)) * (0.25 + 0.75 * alto)
    return q


def tetto(c):
    a, b = X0 - SBALZO, X1 + SBALZO
    for giro in (0, 1):
        posa = cede if not giro else (lambda p: cede(np.stack([X0 + X1 - p[:, 0], 2 * MEZZO - p[:, 1], p[:, 2]], 1)))
        if orti.LONTANO:
            for k in range(6):
                u0, u1 = a + (b - a) * k / 6, a + (b - a) * (k + 1) / 6
                pv.falda_lontana(c, [(u0, GRONDA[0] - 0.05, GRONDA[1] + 0.05), (u1, GRONDA[0] - 0.05, GRONDA[1] + 0.05), (u1, COLMO[0], COLMO[1] + 0.07), (u0, COLMO[0], COLMO[1] + 0.07)], posa)
        else:
            ct.falda_leggera(c, a, b, GRONDA + (0, 0.02), COLMO + (0, 0.02), posa, alza=0.048)
        for k in range(12):  # il tavolato sotto le ardesie
            u0, u1 = a + (b - a) * k / 12, a + (b - a) * (k + 1) / 12
            q = np.array([(u0, *GRONDA), (u1, *GRONDA), (u1, *COLMO), (u0, *COLMO)], float)
            c.aggiungi(ASSI, posa(q), [[3, 2, 1, 0]], np.array([[(0, u0), (0, u1), (4.1, u1), (4.1, u0)]]), GRIGIO * 0.5, False)
        for i in range(23):
            x = a + 0.10 + (b - a - 0.20) * i / 22
            p = posa(np.array([(x, GRONDA[0] + 0.05, GRONDA[1] - 0.055 + 0.05 * PENDE), (x, GRONDA[0] + 0.72, GRONDA[1] - 0.055 + 0.72 * PENDE)]))
            trave(c, *p, 0.085, 0.10, GRIGIO * c.a_caso(0.58, 0.78), materiale=TRAVI, spacchi=0, passo=0.3)
        for x in (a + 0.015, b - 0.015):  # le mantovane
            p = posa(np.array([(x, GRONDA[0] - 0.05, GRONDA[1] - 0.06), (x, COLMO[0], COLMO[1] - 0.05)]))
            trave(c, *p, 0.040, 0.20, GRIGIO * 0.84, materiale=TRAVI, spacchi=1, passo=0.25)
        for v in (0.35, 0.70):  # le teste degli arcarecci
            for x in (a, b):
                s = 1 if x == a else -1
                y, z = GRONDA + (COLMO - GRONDA) * v
                trave(c, *posa(np.array([(x + s * 0.06, y, z - 0.10), (x + s * 0.55, y, z - 0.10)])), 0.13, 0.15, GRIGIO * 0.6, materiale=TRAVI, spacchi=0)
    for x, s in ((a, 1), (b, -1)):
        trave(c, *cede(np.array([(x + s * 0.03, MEZZO, COLMO[1] - 0.13), (x + s * 0.6, MEZZO, COLMO[1] - 0.13)])), 0.15, 0.20, GRIGIO * 0.62, materiale=TRAVI, spacchi=0)
    u = a
    while u < b - 0.05:  # le pietre di colmo
        w = min(c.a_caso(0.34, 0.60), b - u)
        if b - u - w < 0.2:
            w = b - u
        largo, h = c.a_caso(0.27, 0.34), c.a_caso(0.12, 0.17)

        def sella(p, u=u, largo=largo):
            v = p[:, 1] - largo / 2
            return cede(np.stack([u + 0.006 + p[:, 0], MEZZO + v, COLMO[1] + 0.015 + p[:, 2] - np.abs(v) * 0.42], 1))

        pv.blocco(c, MURO, (w - 0.012, largo, h), sella, 0.034, 0.10, 0.005, 0.014, pv.tinta_pietra(c, 0.92), dentro=0.3, muschio=0.35 * c.a_caso(0, 1), senza=((2, 0),))
        u += w


# ---------------------------------------------------------------- il pennone e la vela

PENNONE = np.array([(11.0, 37.0, 20.2), (2.75, 37.0, 20.82)])
VELA = (3.4, 8.2)
PALO = 9.69


def sul_pennone(x):
    t = (np.asarray(x, float) - PENNONE[0, 0]) / (PENNONE[1, 0] - PENNONE[0, 0])
    return PENNONE[0, 2] + (PENNONE[1, 2] - PENNONE[0, 2]) * t


def orlo(x):
    """Il bordo basso: sfiora la terra, e prima del parapetto sale e gli passa sopra."""
    x = np.asarray(x, float)
    s = np.clip((6.15 - x) / 0.75, 0, 1)
    return Q + 0.17 + 1.10 * s * s * (3 - 2 * s) + 0.05 * np.sin(x * 2.1)


def pennone_e_vela(c):
    y = PENNONE[0, 1]
    orti.legno(c, PENNONE[0], PENNONE[1], 0.125, GRIGIO * 0.92, 0.006, 0.30)
    trave(c, (PALO, y, Q - 0.1), (PALO, y, float(sul_pennone(PALO)) - 0.10), 0.21, 0.21, GRIGIO * 0.82, (0, 1, 0), materiale=TRAVI, spacchi=3)
    trave(c, (PALO - 0.08, y, Q + 2.0), (8.42, y, float(sul_pennone(8.42)) - 0.13), 0.12, 0.13, GRIGIO * 0.76, (0, 1, 0), materiale=TRAVI, spacchi=1)
    for z in (2.02, 2.20):
        co.spina(c, (PALO - 0.14, y - 0.085, Q + z), (0, -1, 0))
    for j in range(7):  # il palo sta fra sassi pestati
        a, s = j * 0.9 + c.a_caso(-0.2, 0.2), c.a_caso(0.15, 0.22)
        if math.cos(a) < 0.75:
            orti.sasso(c, (PALO + math.cos(a) * 0.20, y + math.sin(a) * 0.22, Q - 0.04), (s * 1.2, s * 0.9, s * 0.7), a + 1.57, 0, MURO, 0.95, 0.4, 0.3)
    verso = PENNONE[1] - PENNONE[0]
    for x, n in ((PALO - 0.06, 6), (8.46, 4)):  # legato al palo e alla saetta
        giri(c, (x, y, float(sul_pennone(x)) - 0.015), verso, 0.135, 0.016, n, ORO * 0.85)
    for x in (PALO - 0.09, PALO + 0.09):
        for s in (-1, 1):
            corda(c, [(x, y + s * 0.125, float(sul_pennone(x))), (x, y + s * 0.128, float(sul_pennone(x)) - 0.30), (x, y + s * 0.10, float(sul_pennone(x)) - 0.34)], 0.014, ORO * 0.8)
    # lo strallo: dal terzo di fuori del pennone al colmo, teso
    da, al = np.array([4.9, y, float(sul_pennone(4.9)) + 0.13]), np.array([X0 - 0.10, MEZZO - 0.02, COLMO[1] - 0.24])
    s = np.linspace(0, 1, 5 if orti.LONTANO else 24)[:, None]
    corda(c, da + (al - da) * s - np.array([0, 0, 0.05]) * 4 * s * (1 - s), 0.017, CENERE)
    giri(c, (4.9, y, float(sul_pennone(4.9))), verso, 0.125, 0.016, 4, CENERE)
    pv.anello(c, (0, 0, 0), 0.045, 0.010, lambda p: p + al, colore=FERRO, n=12)
    vela(c, y)


OCCHI = (0.008, 0.19, 0.41, 0.60, 0.81, 0.992)  # dove la vela e' appesa al pennone


def pieghe(u, v):
    """Quanto la tela sporge verso il mare (m): le pieghe partono da dove e' tirata, gli occhi in alto e le due bugne in basso."""
    x, z = u * 4.8, v * 3.0
    d = 0
    for k, o in enumerate(OCCHI):  # sotto ogni occhio una cresta che si apre scendendo
        largo = 0.045 + 0.16 * v
        d = d + (0.095 + 0.03 * math.sin(k * 2.3)) * np.exp(-(((x - o * 4.8) - 0.25 * math.sin(k * 1.9) * v) / largo) ** 2) * np.exp(-v / 0.5) * np.clip(v / 0.04, 0, 1)
    for a, b, quante, alta, fase in ((0, 0, 11, 0.145, 0.4), (1, 1, 9, 0.135, 1.7), (0, 1, 8, 0.105, 2.6), (1, 0, 9, 0.100, 0.9)):  # a raggiera dagli angoli
        dx, dz = np.abs(x - a * 4.8), np.abs(z - b * 3.0)
        lungo, giro = np.hypot(dx, dz), np.arctan2(dz, dx + 1e-6)
        passo = giro * quante + fase + 0.6 * np.sin(giro * 3.1 + fase) + 0.25 * np.sin(lungo * 2.1)
        cresta = 1.5 * np.exp(-((np.sin(passo / 2) / 0.50) ** 2)) - 0.60  # creste tonde e strette, valli larghe
        d = d + alta * cresta * np.clip(lungo / 1.1, 0, 1) * np.exp(-(np.maximum(lungo - 1.1, 0) / 1.25) ** 2)
    orlo_molle = 0.080 * np.sin(x * 7.4 + 0.8 * np.sin(x * 2.3)) + 0.025 * np.sin(x * 13.1 + 1)
    d = d + orlo_molle * np.clip((v - 0.62) / 0.38, 0, 1) ** 1.5 * np.sin(math.pi * u) ** 0.4
    return 0.14 * np.tanh(d / 0.14)  # mai lontano dalla collisione


def vela(c, y):
    """Otto ferzi cuciti (le cuciture stanno nella tela, una ogni 60 cm), pesanti, tinti con la corteccia di quercia. Il vento la gonfia verso il mare."""
    larga = VELA[1] - VELA[0]
    nu, nv = (20, 10) if orti.LONTANO else (120, 72)

    def telo(u, v):
        x = VELA[0] + larga * u
        tra = np.interp(u, OCCHI, np.arange(len(OCCHI))) % 1  # fra un occhio e l'altro il bordo cede
        su = sul_pennone(x) - 0.20 - 0.11 * np.sin(math.pi * tra) ** 0.8 - 0.10 * np.sin(math.pi * u)
        giu = orlo(x) + 0.055 * np.sin(x * 3.3 + 0.7) * np.sin(math.pi * u) + 0.025 * np.sin(x * 8.9) * np.sin(math.pi * u)
        vento = 0.16 * np.sin(math.pi * u) ** 0.75 * np.sin(math.pi * 0.66 * np.clip(v, 0, 1)) ** 0.9
        rientra = 0.12 * np.sin(math.pi * v) * (1 - 2 * u) * np.abs(1 - 2 * u)  # i fianchi si incavano
        return np.stack([x + rientra, y - vento - pieghe(u, v), su + (giu - su) * v], -1)

    def tinta(u, v, p):
        k = 1 + 0.05 * pv.onda(p, 5, 0.9)
        return VELA_TINTA * (k - 0.22 * np.exp(-(1 - v) / 0.06) - 0.10 * np.exp(-v / 0.05))[:, None]

    def pezza(u0, u1, v0, v1, n, m, stacca, colore=None):
        U, V = np.meshgrid(np.linspace(u0, u1, n + 1), np.linspace(v0, v1, m + 1), indexing="ij")
        U, V = U.ravel(), V.ravel()
        p = telo(U, V)
        I, J = (k.ravel() for k in np.meshgrid(np.arange(n), np.arange(m), indexing="ij"))
        f = np.stack([I * (m + 1) + J, I * (m + 1) + J + 1, (I + 1) * (m + 1) + J + 1, (I + 1) * (m + 1) + J], 1)
        uv = np.stack([U * larga, V * 3.2], -1)[f]
        col = tinta(U, V, p) if colore is None else np.asarray(colore) * (1 + 0.1 * pv.onda(p, 8, 0.3))[:, None]
        for verso in (1, -1):
            q = p - (0, verso * (0.002 + stacca), 0)
            fondo = 1 - 0.45 * np.clip(-verso * (pieghe(U, V) - 0.01) / 0.10, 0, 1)[:, None]  # nelle valli arriva meno luce
            c.aggiungi(VELO if colore is None else TELA, q, f if verso > 0 else f[:, ::-1], uv if verso > 0 else uv[:, ::-1], col * fondo)

    pezza(0, 1, 0, 1, nu, nv, 0)
    for u0, u1, v0, v1, k in ((0.56, 0.68, 0.52, 0.68, 0.80), (0.45, 0.53, 0.20, 0.29, 0.95), (0.84, 0.93, 0.74, 0.84, 0.70)):
        pezza(u0, u1, v0, v1, 3 if orti.LONTANO else 14, 3 if orti.LONTANO else 12, 0.005, pr.TELA * k * (0.86, 0.66, 0.44))
    for u0, v0, u1, v1 in ((0, 0, 1, 0), (0, 1, 1, 1), (0, 0, 0, 1), (1, 0, 1, 1)):  # la ralinga
        t = np.linspace(0, 1, 11 if orti.LONTANO else 90)
        corda(c, telo(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t), 0.012, ORO * 0.72)
    for k, u in enumerate(OCCHI):  # appesa al pennone per sei occhi di ferro; i due di capo sono legati stretti
        q = telo(np.array([u]), np.array([0.0]))[0]
        x = float(q[0])
        capo = k in (0, len(OCCHI) - 1)
        giri(c, (x, y, float(sul_pennone(x))), PENNONE[1] - PENNONE[0], 0.122, 0.012 if capo else 0.010, 4 if capo else 2, CENERE)
        for dy in (-0.05, 0.05):
            pv.filo(c, [(x, y + dy, float(sul_pennone(x)) - 0.115), q + (0, dy * 0.2, -0.02), q - (0, 0, 0.045)], 0.009, colore=CENERE, k=4)
        pv.anello(c, (0, 0, 0), 0.026, 0.007, lambda p, q=q: p + q - (0, 0, 0.045), colore=FERRO, n=10)
    if not orti.LONTANO:
        for v in (0.30, 0.34 + 0.26):  # i matafioni: due file di cimette per ridurla
            for k in range(11):
                u = (k + 0.5) / 11
                q = telo(np.array([u]), np.array([v]))[0]
                for s in (-1, 1):
                    n = c.a_caso(0.16, 0.24)
                    pv.filo(c, [q, q + (0.004, s * 0.022, -0.02), q + (c.a_caso(-0.02, 0.02), s * 0.030, -n)], 0.0055, colore=ORO * 0.8, k=4)
    # le bugne: a terra una pietra con l'anello, al parapetto un giro di cima sulla copertina
    basso = telo(np.array([1.0]), np.array([1.0]))[0]
    sasso = np.array([8.42, y, Q])
    pv.blocco(c, MURO, (0.34, 0.30, 0.20), sasso - (0.14, 0.15, 0.05), 0.05, 0.1, 0.006, 0.02, pv.tinta_pietra(c, 0.95), dentro=0.2, muschio=0.2)
    pv.anello(c, (0, 0, 0), 0.040, 0.009, lambda p: p + sasso + (0, 0, 0.18), colore=FERRO, n=12)
    corda(c, [basso, (basso + sasso + (0, 0, 0.2)) / 2, sasso + (0, 0, 0.20)], 0.011, CENERE)
    via = telo(np.array([0.40]), np.array([1.0]))[0]
    corda(c, [via, (5.28, y - 0.10, Q + 1.03), (4.97, y - 0.12, Q + 0.99), (4.94, y - 0.12, Q + 0.80)], 0.011, CENERE)
    for s in range(6):  # fra la vela e il parapetto sta la cima di riserva, adugliata
        a = np.linspace(0, 4 * math.pi, 14 if orti.LONTANO else 56)
        r = 0.27 - 0.022 * a / math.pi / 2 - 0.006 * s
        corda(c, np.stack([5.78 + np.cos(a) * r, y + np.sin(a) * r, 0 * a + Q + 0.075 + s * 0.046], 1), 0.024, ORO * c.a_caso(0.68, 0.86))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"VeleriaFronte": fronte, "VeleriaDentro": dentro, "VeleriaRetro": retro, "VeleriaTestate": testate, "VeleriaTetto": tetto, "VeleriaVela": pennone_e_vela}
    vecchi = {"quercia_argento": TRAVI, "ardesia": TETTO}
    co.costruisci({nome: vesti(fai, TINTE, vecchi | ({ASSI: OMBRA} if nome == "VeleriaRetro" else {})) for nome, fai in lavori.items()}, 2500)
    for o in bpy.data.objects:  # la stoffa non ha spigoli: dove la piega e' ripida lo spigolo vivo la farebbe a denti
        stoffa = [i for i, m in enumerate(o.data.materials) if m.name in (VELO, TELA)]
        vivi = o.data.attributes.get("sharp_edge")
        if stoffa and vivi:
            for f in o.data.polygons:
                if f.material_index in stoffa and f.use_smooth:
                    for k in f.loop_indices:
                        vivi.data[o.data.loops[k].edge_index].value = False
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], **orti.FILE)
