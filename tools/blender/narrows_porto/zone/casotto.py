"""Il casotto in cima al montacarichi, con le ruote, le guide, il contrappeso, la pedana e la sbarra.

    python3 casotto.py CARTELLA_GLB

Scrive casotto.glb. Gli ingombri sono quelli grigi di `cantina()` in zone.py, che restano a fermare Wren; l'aspetto viene dalla tavola
della cantina sul mare, approvata il 28/12/2026.

Come lavora: la merce sale dalla barca al cortile della locanda. La pedana pende da quattro funi dritte agli angoli, legate a un
bilanciere di quercia sopra la testa di chi sale (1/1/2027: prima si univano al centro e attraversavano Wren); la fune che lo regge
passa sulla ruota della pedana e sul rinvio, e dall'altra parte tiene il contrappeso, che scende quando la pedana sale. Chi sta sopra tira
la fune sottile senza fine, che corre fra la pedana e il muro di ponente: fa girare la ruota del tiro, larga quasi due metri, sullo stesso
asse. L'asse grosso con la ruota grande sopra il vuoto viene dagli argani veri (Salisbury, XIV secolo; ruote da cava). Le guide tengono ferma la pedana. In cima la sbarra e' in
due meta': le alza il telaio della pedana quando arriva, e ricadono da sole quando riparte. Le funi lunghe le disegna il gioco
(`hoist_works.gd`), perche' crescono e calano; qui ci sono i pezzi, con l'origine dove si muovono.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import vedetta  # noqa: E402
from corderia import BRUNO, CENERE, ORO, PECE, corda, costruisci, giri, spina, trave  # noqa: E402
from gru_ruota import FERRO, borchia, lungo_x  # noqa: E402
from orti import ARGENTO, sasso  # noqa: E402

Q, SALA = 23.0, 0.8
X0, X1, Y0, Y1, SPESSO = 4.5, 8.5, 59.4, 63.0, 0.4
ALTO = 4.0  # fin dove arrivano i muri, dal cortile: le ruote stanno alte, cosi' la fune si vede anche con la pedana in cima
COLMO_Y, COLMO, GRONDA = 61.15, Q + ALTO + 1.26, Q + ALTO + 0.26
MEZZO = 6.5
# le ruote: la grande lascia cadere la fune in mezzo alla pedana, il rinvio la porta sul contrappeso
GRANDE, RINVIO = 0.42, 0.25
ASSE_G, ASSE_R = (61.0 + GRANDE, Q + 3.90), (62.47 - RINVIO, Q + 3.90 + GRANDE - RINVIO)
# la ruota di chi tira, contro il muro di ponente: piu' e' grande rispetto all'altra, meno si fatica (0,42 / 0,95)
TIRO, TIRO_X = 0.95, 4.955
# la luce nel timpano di ponente, dietro la ruota del tiro: le razze si leggono contro il cielo (y, y, z, z)
LUCE = (60.35, 62.05, Q + 3.08, Q + 4.66)
PERNO = Q + 0.95  # la sbarra
LATI_Z, TRAVERSA_Z = 2.04, 2.14  # il bilanciere, dalla pedana: i due lati lungo y e la traversa che ci posa sopra
PENDE = 2.20  # dalla pedana al nodo della fune; `knot` in hoist_works.gd sta 7 cm piu' su
MIELE = np.array([0.80, 0.63, 0.46])
CALDA = np.array([1.05, 0.98, 0.89])


def pietre(caso):
    """La stessa pietra di campo della locanda, con qualche avanzo di cava."""
    k = caso.random()
    return "pietra" if k < 0.66 else "pietra_licheni" if k < 0.88 else "scisto"


def falda_z(y):
    y = np.asarray(y, float)
    return COLMO - np.abs(y - COLMO_Y) * (COLMO - GRONDA) / 2.15


def tempo(p):
    """Verde e scuro al piede, dove rimbalza la pioggia; piu' chiaro in alto."""
    z = p[:, 2] - Q
    piede = np.exp(-np.clip(z, 0, None) / 0.28)[:, None]
    return CALDA * (1 - piede * np.array([0.26, 0.20, 0.32]))


def muri(c):
    """Tre muri e due timpani; davanti si resta aperti. I cantoni e le teste sono di arenaria squadrata."""
    lungo, fondo = X1 - X0, Y1 - Y0
    sotto = 0.05
    timpano = lambda da, segno: lambda x: falda_z(da + segno * np.asarray(x, float)) - Q + sotto - 0.10
    alto = COLMO - Q + sotto
    luce = (LUCE[2] - Q + sotto, LUCE[3] - Q + sotto)
    k = dict(scelta=pietre, tinta=tempo, pezzo=(0.20, 0.55), corso=(0.13, 0.27))
    vedetta.muratura(c, fondo, alto, vedetta.verso("ovest", Y1, X0, Q - sotto), [(Y1 - LUCE[1], Y1 - LUCE[0], *luce)], cima=timpano(Y1, -1), **k)
    vedetta.muratura(c, fondo, alto, vedetta.verso("est", Y0, X1, Q - sotto), cima=timpano(Y0, 1), **k)
    vedetta.muratura(c, lungo, ALTO + sotto, vedetta.verso("nord", X1, Y1, Q - sotto), **k)
    dentro = {**k, "chiara": 0.86}
    vedetta.muratura(c, fondo - SPESSO, alto, vedetta.verso("est", Y0, X0 + SPESSO, Q - sotto), [(LUCE[0] - Y0, LUCE[1] - Y0, *luce)], cima=timpano(Y0, 1), **dentro)
    vedetta.muratura(c, fondo - SPESSO, alto, vedetta.verso("ovest", Y1 - SPESSO, X1 - SPESSO, Q - sotto), cima=timpano(Y1 - SPESSO, -1), **dentro)
    vedetta.muratura(c, lungo - 2 * SPESSO, ALTO + sotto, vedetta.verso("sud", X0 + SPESSO, Y1 - SPESSO, Q - sotto), **dentro)
    for x, sx in ((X0, 1), (X1, -1)):
        vedetta.conci(c, x, Y1, sx, -1, Q - sotto, Q + ALTO, 0.44, 0.25, 0.030, "arenaria", 0.98)
        # le teste davanti: pietre passanti, larghe quanto il muro, dove si appoggia chi scarica
        for i, (a, b) in enumerate(zip(*(lambda t: (t[:-1], t[1:]))(pv.corsi(c, ALTO + sotto, 0.24, 0.40)))):
            l = (0.46 if i % 2 else 0.30) * c.a_caso(0.92, 1.08)
            sasso(c, (x + sx * SPESSO / 2, Y0 + l / 2 - 0.03, Q - sotto + a + 0.005), (SPESSO + 0.05, l, b - a - 0.011), c.a_caso(-0.012, 0.012), 0,
                  "arenaria" if c.caso.random() < 0.85 else "scisto", c.a_caso(0.90, 1.08), 0.12, 0.3 * math.exp(-a / 0.3))
    # la soglia: lastre lunghe, scavate in mezzo dai carichi trascinati
    t = X0 + SPESSO - 0.02
    for w in (0.98, 1.27, 0.99):
        def lastra(p, t=t, w=w):
            x = t + p[:, 0]
            giu = 0.012 * np.exp(-((x - MEZZO) / 0.7) ** 2) * (p[:, 2] > 0.17)
            return np.stack([x, 59.06 + p[:, 1], Q - 0.19 + p[:, 2] - giu], 1)
        pv.blocco(c, "arenaria", (w - 0.010, 0.345, 0.205), lastra, 0.018, 0.3 if orti.LONTANO else 0.09, 0.003, 0.006, pv.tinta_pietra(c, 0.92), dentro=0.2)
        t += w


def luce_del_tiro(c):
    """L'apertura dietro la ruota: un telaio di quercia profondo quanto il muro, e in mezzo il ritto che porta l'asse."""
    a, b, giu, su = LUCE
    x0, fondo, t = X0 - 0.035, SPESSO + 0.045, 0.075
    col = BRUNO * 0.95
    for y in (a - 0.02, b + 0.02 - t):
        pv.blocco(c, "legno", (fondo, t, su - giu), (x0, y, giu), 0.008, 0.2, 0.002, 0.004, col * c.a_caso(0.9, 1.1), fibra=2, dentro=0.15)
    for z, h in ((giu - 0.05, 0.09), (su - 0.04, 0.12)):
        pv.blocco(c, "legno", (fondo + 0.02, b - a + 0.30, h), (x0 - 0.01, a - 0.15, z), 0.010, 0.2, 0.002, 0.004, col * c.a_caso(0.9, 1.1), fibra=1, dentro=0.15)
    y, z = ASSE_G
    pv.blocco(c, "legno", (0.26, 0.19, z - 0.10 - giu), (X0 + 0.10, y - 0.095, giu), 0.012, 0.2, 0.002, 0.004, col, fibra=2, dentro=0.15)


def tetto(c):
    """Due falde di ardesia su cinque coppie di puntoni. L'acqua cola davanti alla soglia e dietro il muro, mai nel pozzo."""
    for y in (Y0 + 0.13, Y1 - 0.20):
        trave(c, (X0 - 0.24, y, Q + ALTO + 0.085), (X1 + 0.24, y, Q + ALTO + 0.085), 0.21, 0.19, BRUNO * 0.95, materiale="legno", spacchi=3)
    trave(c, (X0 - 0.26, COLMO_Y, COLMO - 0.155), (X1 + 0.26, COLMO_Y, COLMO - 0.155), 0.13, 0.17, BRUNO * 0.8, materiale="legno", spacchi=2)
    pende = (COLMO - GRONDA) / 2.15
    for x in np.linspace(X0 - 0.10, X1 + 0.10, 6):
        for s in (-1, 1):
            a = np.array([x, COLMO_Y + s * 0.03, COLMO - 0.095])
            b = np.array([x + c.a_caso(-0.015, 0.015), COLMO_Y + s * 2.20, COLMO - 0.095 - 2.17 * pende])
            trave(c, a, b, 0.085, 0.10, BRUNO * c.a_caso(0.78, 1.0), (0, s * pende, 1), "legno", spacchi=1)
    for s in (-1, 1):  # le tavole sotto le ardesie
        su = np.array([0, -s, pende]) / math.hypot(1, pende)
        fuori = np.array([0, s * pende, 1]) / math.hypot(1, pende)
        piede = np.array([0, COLMO_Y + s * 2.24, COLMO - 2.24 * pende - 0.030])
        lungo, t = 2.24 * math.hypot(1, pende), 0.0
        while t < lungo - 0.05:
            w = min(c.a_caso(0.15, 0.24), lungo - t)
            col = PECE * c.a_caso(1.2, 1.7)

            def asse(p, t=t):
                return piede + np.stack([X0 - 0.27 + p[:, 0], 0 * p[:, 0], 0 * p[:, 0]], 1) + (t + p[:, 1])[:, None] * su + (p[:, 2] - 0.012)[:, None] * fuori
            pv.blocco(c, "legno", (X1 - X0 + 0.54, w - 0.006, 0.024), asse, 0.004, 0.5, 0.001, 0.003, col, fibra=0)
            t += w
    # `falda` sale verso +y: quella dietro si gira
    pv.falda(c, X0 - 0.32, X1 + 0.32, (COLMO_Y - 2.26, falda_z(COLMO_Y - 2.26)), (COLMO_Y, COLMO))
    pv.falda(c, -X1 - 0.32, -X0 + 0.32, (-COLMO_Y - 2.26, falda_z(COLMO_Y + 2.26)), (-COLMO_Y, COLMO), lambda p: p * (-1, -1, 1))
    x = X0 - 0.33
    while x < X1 + 0.31:  # il colmo: coppi di ardesia piegati a due a due nella calce
        w = min(c.a_caso(0.30, 0.46), X1 + 0.33 - x)
        for s in (-1, 1):
            g = math.atan(pende) * s
            col = np.array([1, 1, 1.0]) * c.a_caso(0.7, 1.05)

            def coppo(p, x=x, s=s, g=g):
                y, z = p[:, 1] * s, p[:, 2] + 0.050
                return np.stack([(x + p[:, 0]) if s > 0 else (x + w - p[:, 0]), COLMO_Y + y * math.cos(g) + z * math.sin(g), COLMO + 0.012 - y * math.sin(g) + z * math.cos(g)], 1)
            pv.blocco(c, "ardesia", (w - 0.006, 0.20, 0.024), coppo, 0.006, 0.2, 0.002, 0.004, col, dentro=0.15)
        x += w
    # le sedi degli assi: due mensole di quercia incassate nei timpani, col grasso
    for y, z in (ASSE_G, ASSE_R):
        for x in (X0 + SPESSO + 0.01, X1 - SPESSO - 0.01):
            s = 1 if x < MEZZO else -1
            esce = 0.085 if (s > 0 and y == ASSE_G[0]) else 0.055  # a ponente resta a filo: li' accanto gira la ruota del tiro
            pv.blocco(c, "legno", (0.17, 0.34, 0.16), (x - 0.085 - s * esce, y - 0.17, z - 0.255), 0.012, 0.12, 0.002, 0.004, PECE * 1.5, fibra=1, dentro=0.15)


def ruota(c, x, raggio, largo, razze, colore):
    """Una ruota a gola, a doppia corona, attorno all'origine. Lungo x."""
    g, b = raggio - 0.008, raggio + 0.050
    pv.tornito(c, [(g - 0.075, -largo / 2), (b, -largo / 2), (b + 0.004, -largo / 2 + 0.012), (g + 0.004, -largo * 0.17), (g, 0), (g + 0.004, largo * 0.17), (b + 0.004, largo / 2 - 0.012), (b, largo / 2), (g - 0.075, largo / 2), (g - 0.075, -largo / 2)],
               lungo_x((x, 0, 0)), "legno", colore, 14 if orti.LONTANO else 44)
    pv.tornito(c, [(0.09, -largo * 0.62), (0.150, -largo * 0.62), (0.158, 0), (0.150, largo * 0.62), (0.09, largo * 0.62)], lungo_x((x, 0, 0)), "legno", colore * 0.9, 10 if orti.LONTANO else 24)
    for i in range(razze):
        a = 2 * math.pi * i / razze + 0.2
        f = np.array([0, math.sin(a), math.cos(a)])
        trave(c, f * 0.13 + (x, 0, 0), f * (g - 0.055) + (x, 0, 0), largo * 0.62, 0.062, colore * c.a_caso(0.85, 1.05), (1, 0, 0), "legno", spacchi=0)
    if orti.LONTANO:
        return
    for s in (-1, 1):
        pv.tornito(c, [(b - 0.030, 0), (b - 0.006, 0), (b - 0.006, 0.005), (b - 0.030, 0.005)] if s > 0 else [(b - 0.030, -0.005), (b - 0.006, -0.005), (b - 0.006, 0), (b - 0.030, 0)], lungo_x((x + s * largo / 2, 0, 0)), "ferro", FERRO, 44)
        for i in range(razze):
            a = 2 * math.pi * i / razze + 0.2
            borchia(c, (x + s * largo / 2, math.sin(a) * (g - 0.035), math.cos(a) * (g - 0.035)), (s, 0, 0), 0.013)


def asse(c, raggio):
    m = (X1 - X0) / 2 - SPESSO + 0.10
    pv.tornito(c, [(0.0, -m), (raggio * 0.72, -m), (raggio * 0.74, -m + 0.16), (raggio, -m + 0.19), (raggio * 1.03, 0), (raggio, m - 0.19), (raggio * 0.74, m - 0.16), (raggio * 0.72, m), (0.0, m)],
               lungo_x((0, 0, 0)), "legno", BRUNO * 0.92, 12 if orti.LONTANO else 28)
    for s in (-1, 1):
        pv.tornito(c, [(raggio * 1.0, -0.022), (raggio * 1.07, -0.020), (raggio * 1.07, 0.020), (raggio * 1.0, 0.022)], lungo_x((s * (m - 0.24), 0, 0)), "ferro", FERRO, 12 if orti.LONTANO else 24)


def ruota_del_tiro(c, x, largo, colore):
    """La ruota di chi tira: due corone di gavelli a giunti sfalsati con la gola in mezzo, otto razze incastrate nel mozzo."""
    g, b = TIRO - 0.008, TIRO + 0.045
    for lato in (-1, 1):
        n = 8
        for i in range(n):
            a0 = 2 * math.pi * (i + (0.5 if lato > 0 else 0)) / n
            passi = 3 if orti.LONTANO else 12
            col = colore * c.a_caso(0.88, 1.10)

            def gavello(p, a0=a0, lato=lato):
                a = a0 + p[:, 0]
                r = g - 0.105 + p[:, 2]
                gola = np.clip((p[:, 2] - 0.090) / 0.066, 0, 1)  # verso l'orlo si scosta: e' li' che corre la fune
                u = lato * (p[:, 1] * (1 - 0.55 * gola) + (largo / 2) * 0.55 * gola)
                return np.stack([x + u, r * np.sin(a), r * np.cos(a)], 1)
            pv.blocco(c, "legno", (2 * math.pi / n - 0.006, largo / 2, b - g + 0.105), gavello, 0.003, 2 * math.pi / n / passi, 0.0006, 0.002, col, fibra=0)
            if not orti.LONTANO:
                for d in (0.06, 2 * math.pi / n - 0.06):
                    a = a0 + d
                    borchia(c, (x + lato * largo / 2, math.sin(a) * (g - 0.055), math.cos(a) * (g - 0.055)), (lato, 0, 0), 0.012)
    if not orti.LONTANO:  # i cerchi di ferro che stringono i gavelli, uno per faccia
        for lato in (-1, 1):
            pv.tornito(c, [(g - 0.100, -0.004), (g - 0.078, -0.004), (g - 0.078, 0.004), (g - 0.100, 0.004)], lungo_x((x + lato * largo / 2, 0, 0)), "ferro", FERRO, 64)
    pv.tornito(c, [(0.10, -largo * 0.5), (0.205, -largo * 0.5), (0.215, 0), (0.205, largo * 0.5), (0.10, largo * 0.5)], lungo_x((x, 0, 0)), "legno", colore * 0.9, 10 if orti.LONTANO else 32)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        f = np.array([0, math.sin(a), math.cos(a)])
        trave(c, f * 0.18 + (x, 0, 0), f * (g - 0.085) + (x, 0, 0), largo * 0.55, 0.078, colore * c.a_caso(0.85, 1.05), (1, 0, 0), "legno", spacchi=0 if orti.LONTANO else 1)


def ruota_grande(c):
    """L'asse con la ruota della pedana in mezzo e quella del tiro contro il muro."""
    asse(c, 0.125)
    ruota(c, 0.0, GRANDE, 0.16, 6, MIELE * 0.82)
    ruota_del_tiro(c, TIRO_X - MEZZO, 0.096, MIELE * 0.90)  # le mani e la fune la tengono chiara: si deve leggere nell'ombra del tetto


def rinvio(c):
    asse(c, 0.080)
    ruota(c, 0.0, RINVIO, 0.15, 4, BRUNO * 0.95)


def guide(c):
    """Due correnti di quercia alti quanto il pozzo, a pezzi giuntati, tenuti da zeppe nella roccia. In basso si scurisce e si copre di sale."""
    for s, x in ((-1, 4.945), (1, 8.055)):
        z, i = SALA - 0.05, 0
        while z < Q + 2.2:
            su = min(z + c.a_caso(3.3, 4.2), Q + 2.35)
            secco = float(np.clip((z - 3) / 12, 0, 1))
            col = np.array([0.52, 0.47, 0.42]) * (1 - secco) + BRUNO * secco
            trave(c, (x, 62.18, z), (x + c.a_caso(-0.004, 0.004), 62.18, su - 0.012), 0.20, 0.088, col * c.a_caso(0.9, 1.08), (1, 0, 0), "legno", spacchi=2)
            if not orti.LONTANO and su < Q + 2.2:
                for d in (-0.16, 0.16):  # il giunto: una fascia di ferro sotto e una sopra
                    pv.blocco(c, "ferro", (0.100, 0.214, 0.035), (x - 0.050, 62.073, su + d - 0.017), 0.003, 0.2, 0.0005, 0.001, FERRO * c.a_caso(0.85, 1.15))
            z = su
            i += 1
        for z in np.arange(2.4, Q + 0.2, 1.72):  # le zeppe che la staccano dalla roccia
            z += c.a_caso(-0.15, 0.15)
            pv.blocco(c, "legno", (0.34, 0.11, 0.12), (x + s * 0.045 - (0.34 if s < 0 else 0), 62.125 + c.a_caso(-0.02, 0.02), z), 0.012, 0.2, 0.002, 0.004, PECE * c.a_caso(1.2, 1.6), fibra=0, dentro=0.1)
            if not orti.LONTANO:
                spina(c, (x - s * 0.045, 62.18, z + 0.06), (-s, 0, 0), 0.016)


def pedana(c):
    """L'origine e' in mezzo, a filo di dove si cammina. Tre metri per tre di quercia, su un telaio cerchiato."""
    m = 1.5
    # telaio: due longheroni, quattro traversi
    for y in (-1.40, 1.09):
        trave(c, (-m, y, -0.150), (m, y, -0.150), 0.17, 0.19, MIELE * 0.72, materiale="legno", spacchi=3)
    for x in (-1.41, -0.5, 0.5, 1.41):
        trave(c, (x, -m + 0.02, -0.165), (x, 1.26, -0.165), 0.16, 0.16, MIELE * c.a_caso(0.62, 0.76), materiale="legno", spacchi=2)
    # tavole da un capo all'altro, consumate dove si sale e si gira; dietro resta la tacca per il contrappeso
    y = -m
    while y < m - 0.02:
        w = c.a_caso(0.17, 0.27)
        b = m if m - y - w < 0.12 else y + w
        tratti = [(-m, m)] if y < 1.24 else [(-m, -0.56), (0.56, m)]
        if b > 1.27 and y < 1.24:
            b = 1.27
        for x0, x1 in tratti:
            colore = MIELE * c.a_caso(0.80, 1.10) if c.caso.random() < 0.85 else ARGENTO * 0.70

            def tavola(p, y=y, x0=x0):
                x, v = x0 + p[:, 0], y + p[:, 1]
                giu = (0.008 * np.exp(-((x / 0.75) ** 2 + ((v + 1.1) / 0.7) ** 2)) + 0.006 * np.exp(-(((x - 1.1) / 0.6) ** 2 + (v / 0.8) ** 2))) * (p[:, 2] > 0.03)
                return np.stack([x, v, -0.052 + p[:, 2] - giu], 1)
            pv.blocco(c, "legno", (x1 - x0, b - y - 0.007, 0.052), tavola, 0.006, 0.6 if orti.LONTANO else 0.15, 0.001, 0.003, colore, fibra=0, dentro=0.18)
            if not orti.LONTANO:
                for x in (-1.41, -0.5, 0.5, 1.41):
                    if x0 < x < x1:
                        for k in (0.28, 0.72):
                            borchia(c, (x + c.a_caso(-0.012, 0.012), y + (b - y) * k, -0.001 - 0.005), (0, 0, 1), 0.0095)
        y = b
    for a, b in (((-0.56, 1.255, 0.035), (0.56, 1.255, 0.035)), ):  # il fermapiede davanti alla tacca
        trave(c, a, b, 0.055, 0.075, MIELE * 0.7, materiale="legno", spacchi=1)
    # le squadre di ferro sugli angoli e gli anelli delle funi
    alto = PENDE
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = np.array([sx * 1.405, sy * 1.395, 0.0])
            for d, l in (((sx, 0), 0), ((0, sy), 1)):
                misure = (0.008, 0.34, 0.15) if l == 0 else (0.34, 0.008, 0.15)
                dove = (sx * m - (0.001 if sx > 0 else 0.007), q[1] - 0.17 - sy * 0.055, -0.21) if l == 0 else (q[0] - 0.17 - sx * 0.055, sy * m - (0.001 if sy > 0 else 0.007), -0.21)
                pv.blocco(c, "ferro", misure, dove, 0.002, 0.2, 0.0005, 0.001, FERRO * 1.05)
            verso = np.array([-sx, -sy, 0.0]) / math.sqrt(2)
            t = np.linspace(-0.35, math.pi + 0.35, 6 if orti.LONTANO else 14)
            pv.filo(c, q + np.stack([verso[0] * 0.062 * np.cos(t), verso[1] * 0.062 * np.cos(t), 0.062 * np.sin(t) + 0.004], 1), 0.013, "ferro", FERRO * 1.25, 7)
            piede, cima = q + (0, 0, 0.066), q + (0, 0, LATI_Z + 0.075)
            u = np.linspace(0, 1, 5 if orti.LONTANO else 40)[:, None]
            corda(c, piede + (cima - piede) * u, 0.019, ORO * c.a_caso(0.78, 0.95))
            giri(c, piede + (0, 0, 0.13), (0, 0, 1), 0.024, 0.008, 6, CENERE)
            giri(c, (q[0], q[1], LATI_Z), (0, 1, 0), 0.066, 0.014, 3, ORO * 0.85)  # la legatura attorno al legno
    for sx in (-1, 1):
        trave(c, (sx * 1.405, -1.47, LATI_Z), (sx * 1.405, 1.47, LATI_Z), 0.085, 0.10, BRUNO * 1.1, materiale="legno", spacchi=2)
        giri(c, (sx * 1.405, 0, TRAVERSA_Z - 0.02), (1, 0, 0), 0.084, 0.014, 3, CENERE)
        for y in (-1.455, 1.455):
            pv.blocco(c, "ferro", (0.093, 0.022, 0.108), (sx * 1.405 - 0.0465, y - 0.011, LATI_Z - 0.054), 0.003, 0.2, 0.0005, 0.001, FERRO)
    trave(c, (-1.47, 0, TRAVERSA_Z), (1.47, 0, TRAVERSA_Z), 0.105, 0.12, BRUNO * 1.1, materiale="legno", spacchi=2)
    giri(c, (0, 0, TRAVERSA_Z), (1, 0, 0), 0.082, 0.018, 5, ORO * 0.85)
    giri(c, (0, 0, alto + 0.06), (0, 0, 1), 0.030, 0.010, 4, CENERE)
    # i pattini sulle guide
    for s in (-1, 1):
        for d in (-0.135, 0.135):
            pv.blocco(c, "ferro", (0.075, 0.018, 0.30), (s * 1.545 - 0.0375, 1.18 + d - 0.009, -0.22), 0.004, 0.2, 0.0005, 0.001, FERRO * 1.2)


def contrappeso(c):
    """Una pietra di cava lunga e stretta, cerchiata, che scende nel vuoto dietro la pedana. L'origine e' il suo anello."""
    largo, spesso, alto = 0.94, 0.165, 1.75
    for z0, z1 in ((-0.12 - alto, -0.12 - alto * 0.52), (-0.12 - alto * 0.515, -0.12)):
        pv.blocco(c, "arenaria", (largo, spesso, z1 - z0), (-largo / 2, -spesso / 2, z0), 0.020, 0.3 if orti.LONTANO else 0.09, 0.004, 0.007, np.array([0.86, 0.83, 0.78]), dentro=0.2)
    for z in (-0.40, -1.02, -1.62):
        pv.blocco(c, "ferro", (largo + 0.022, spesso + 0.022, 0.055), (-largo / 2 - 0.011, -spesso / 2 - 0.011, z), 0.004, 0.3, 0.0005, 0.0015, FERRO)
    for s in (-1, 1):
        pv.blocco(c, "ferro", (0.050, spesso + 0.030, alto * 0.94), (s * 0.30 - 0.025, -spesso / 2 - 0.015, -0.12 - alto * 0.94), 0.004, 0.3, 0.0005, 0.0015, FERRO * 0.92)
        pv.filo(c, [(s * 0.30, 0, -0.13), (s * 0.20, 0, -0.03), (0, 0, 0.0)], 0.013, "ferro", FERRO * 1.2, 7)
    pv.anello(c, np.zeros(3), 0.036, 0.012, lambda p: p + (0, 0, 0.035), "ferro", FERRO * 1.2, 16, 6)
    giri(c, (0, 0, 0.16), (0, 0, 1), 0.026, 0.009, 6, CENERE)


def pali(c):
    """I due montanti della sbarra, inchiodati alle teste dei muri."""
    for s, x in ((1, 4.985), (-1, 8.015)):
        trave(c, (x, 59.50, Q - 0.02), (x, 59.50, PERNO + 0.18), 0.15, 0.13, BRUNO, (0, 1, 0), "legno", spacchi=2)
        for z in (0.16, 0.78):
            pv.blocco(c, "ferro", (0.012, 0.16, 0.05), (x + s * 0.075 - 0.006, 59.42, Q + z), 0.002, 0.2, 0.0005, 0.001, FERRO)


def sbarra(c, s):
    """Mezza sbarra. L'origine e' il perno; `s`: da che parte si allunga."""
    trave(c, (-s * 0.13, 0, 0), (s * 1.505, 0, 0), 0.075, 0.115, BRUNO * 1.05, materiale="legno", spacchi=2)
    pv.tornito(c, [(0.0, -0.075), (0.020, -0.075), (0.020, 0.075), (0.0, 0.075)], lambda p: p[:, [0, 2, 1]] * (1, -1, 1), "ferro", FERRO, 12)
    pv.blocco(c, "ferro", (0.16, 0.085, 0.125), (s * 1.415 - 0.08, -0.0425, -0.0625), 0.003, 0.2, 0.0005, 0.001, FERRO)
    giri(c, (s * 0.42, 0, 0), (1, 0, 0), 0.066, 0.010, 4, CENERE)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"Muri": lambda c: (muri(c), luce_del_tiro(c)), "Tetto": tetto, "RuotaGrande": ruota_grande, "Rinvio": rinvio, "Guide": guide, "Pedana": pedana, "Contrappeso": contrappeso, "Pali": pali,
              "SbarraOvest": lambda c: sbarra(c, 1), "SbarraEst": lambda c: sbarra(c, -1)}
    perni = {"RuotaGrande": (MEZZO, *ASSE_G), "Rinvio": (MEZZO, *ASSE_R), "Pedana": (6.5, 61.0, Q + 0.02), "Contrappeso": (MEZZO, 62.47, 4.0),
             "SbarraOvest": (4.985, 59.40, PERNO), "SbarraEst": (8.015, 59.40, PERNO)}
    costruisci(lavori, 5200, perni)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "casotto.glb"), **orti.FILE)
