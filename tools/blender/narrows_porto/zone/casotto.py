"""Il casotto in cima al montacarichi, con le ruote, le guide, il contrappeso, la pedana e la sbarra.

    python3 casotto.py CARTELLA_GLB

Scrive casotto.glb. Gli ingombri sono quelli grigi di `cantina()` in zone.py, che restano a fermare Wren; l'aspetto viene dalla tavola
della cantina sul mare, approvata il 28/12/2026.

Come lavora: la merce sale dalla barca al cortile della locanda. La pedana pende da quattro catene dritte agli angoli, agganciate a un
bilanciere di quercia sopra la testa di chi sale (1/1/2027: prima si univano al centro e attraversavano Wren); la catena che lo regge
passa sulla ruota della pedana e sul rinvio, e dall'altra parte tiene il contrappeso, che scende quando la pedana sale. Chi sta sopra tira
la fune sottile senza fine, che corre fra la pedana e il muro di ponente: fa girare la ruota del tiro, larga quasi due metri, sullo stesso
asse. L'asse grosso con la ruota grande sopra il vuoto viene dagli argani veri (Salisbury, XIV secolo; ruote da cava). Le guide tengono ferma la pedana. In cima la sbarra e' in
due meta': le alza il telaio della pedana quando arriva, e ricadono da sole quando riparte. La catena lunga e la fune del tiro le
disegna il gioco (`hoist_works.gd`), perche' crescono e calano; qui ci sono i pezzi, con l'origine dove si muovono, e una `Maglia` sola.

Ferro e misure (1/1/2027, chiesti da Valerio): catena dove passa il peso, canapa solo per la fune che si prende in mano. Catene sulle gru
di porto: Hamburg 1497, Wesel 1523, Neuss 1559; fasce di ferro sul legno: Trier 1406/07 (M. Matheus, Hafenkrane). Il conto del carico
sta in docs/tecniche/edifici.md.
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
SBARRA_X = 5.02  # il perno di ponente; quello di levante e' allo specchio
DITO = 0.30  # dal perno al dito di ferro del bilanciere che alza la sbarra: e' `BAR_ARM` in hoist_works.gd
GUIDA_X, GUIDA_Y = (4.928, 8.072), 62.18
REGOLO = 0.525  # dal mezzo, i due regoli che tengono dritto il contrappeso
CAVERNA = 8.6  # sotto questa quota dietro e a levante del pozzo c'e' la sala, non la roccia
SELLA_X = 5.12  # la trave che porta l'asse del rinvio, fra la ruota del tiro e la puleggia
LATI_Z, TRAVERSA_Z = 2.085, 2.21  # il bilanciere, dalla pedana: i due lati lungo y e la traversa che ci posa sopra
PENDE = 2.444  # dalla pedana al centro della prima maglia della catena: e' `knot` in hoist_works.gd
ASSE_RG, ASSE_RR = 0.17, 0.125  # i due assi di quercia
# le catene: il tondo di ferro e il passo. Quella che porta tutto, e le quattro degli angoli
PORTANTE, ANGOLI = (0.028, 0.095), (0.020, 0.068)
LUCIDO = FERRO * 2.0  # il ferro che sfrega resta chiaro: in cantina si deve leggere contro la roccia
# i pezzi della macchina portano la quercia pesante e il ferro battuto (superfici/README.md): nome nuovo, quanto schiarire le tinte
NUOVI = {"legno": ("quercia_carico", 1.15, 0.35), "ferro": ("ferro_carico", 8.0, 0.8)}  # e quanto resta del loro colore
MIELE = np.array([0.80, 0.63, 0.46])
CALDA = np.array([1.05, 0.98, 0.89])


def rivesti(fai):
    """Lo stesso pezzo con i materiali della macchina: le tinte erano pensate per il legno e il ferro chiari del porto."""
    def nuovo(c):
        fai(c)
        for vecchio, (nome, luce, resta) in NUOVI.items():
            lato = pv.LATI[vecchio] / pv.LATI[nome]
            for p, f, uv, t, liscio in c.parti[vecchio]:
                t = np.clip(t, 0, 1.3) ** pv.CURVA[vecchio] * luce
                grigio = (t @ (0.30, 0.59, 0.11))[:, None]
                c.parti[nome].append((p, f, uv * lato, np.clip(grigio + (t - grigio) * resta, 0, 1), liscio))
            c.parti[vecchio] = []
    return nuovo


def maglia(c, posa, tondo, passo, colore=LUCIDO, n=12, k=5):
    """Una maglia di catena saldata al fuoco, lunga lungo z, in piano su x. `passo`: la luce interna, cioe' quanto avanza la catena."""
    if orti.LONTANO:
        n, k = 6, 3
    r, dritto = 1.27 * tondo, (passo + tondo) / 2 - 1.27 * tondo
    a = 2 * math.pi * (np.arange(n) + 0.5) / n
    b = 2 * math.pi * np.arange(k) / k
    A, B = np.meshgrid(a, b, indexing="ij")
    giro = r + tondo / 2 * np.cos(B)
    p = np.stack([np.cos(A) * giro, tondo / 2 * np.sin(B), np.sin(A) * giro + np.sign(np.sin(A)) * dritto], -1).reshape(-1, 3)
    f = [[i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j] for i in range(n) for j in range(k)]
    uv = np.array([[(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)] for i in range(n) for j in range(k)], float) * (passo * 3 / n, tondo * 3 / k)
    c.aggiungi("ferro", posa(p), f, uv + c.caso.random(2), colore)


def catena(c, x, y, z0, z1, tondo, passo, verso):
    """Maglie girate un quarto l'una sull'altra; z0 e z1 sono i centri della prima e dell'ultima, tutte e due in piano lungo `verso`:
    cosi' la prima e l'ultima stanno di traverso agli occhi da cui pendono."""
    n = 2 * round((z1 - z0) / passo / 2)
    passo = (z1 - z0) / n
    for i in range(n + 1):
        z, t = z0 + (z1 - z0) * i / n, math.atan2(verso[1], verso[0]) + math.radians(90 * (i % 2)) + c.a_caso(-0.10, 0.10)
        maglia(c, lambda p, z=z, t=t: np.stack([x + p[:, 0] * math.cos(t) - p[:, 1] * math.sin(t), y + p[:, 0] * math.sin(t) + p[:, 1] * math.cos(t), z + p[:, 2]], 1),
               tondo, passo, LUCIDO * c.a_caso(0.82, 1.12))


def fascia(c, centro, misure, spesso=0.009, colore=None, chiodi=()):
    """Una staffa di ferro battuto che abbraccia una trave di `misure` (quella lungo la trave e' la larghezza della staffa).
    `chiodi`: versi delle facce con le due teste ribattute."""
    m = np.asarray(misure, float)
    asse = int(np.argmin(m))
    fuori = m + 2 * spesso * (np.arange(3) != asse)
    pv.blocco(c, "ferro", fuori, np.asarray(centro, float) - fuori / 2, 0.004, 0.25, 0.0008, 0.0015, (FERRO * 1.1 if colore is None else colore) * c.a_caso(0.88, 1.12))
    for v in chiodi:
        if orti.LONTANO:
            break
        v = np.asarray(v, float)
        k = int(np.argmax(np.abs(v)))
        largo = 3 - asse - k
        for s in (-1, 1):
            q = np.asarray(centro, float) + v * fuori[k] / 2
            q[largo] += s * m[largo] * 0.30
            borchia(c, q, v, 0.014)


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
    # a ponente il muro rientra di 5 cm e dietro di 3: le pietre sporgono, e li' accanto girano la ruota del tiro e il contrappeso
    vedetta.muratura(c, fondo - SPESSO + 0.03, alto, vedetta.verso("est", Y0, X0 + SPESSO - 0.05, Q - sotto), [(LUCE[0] - Y0, LUCE[1] - Y0, *luce)], cima=timpano(Y0, 1), **dentro)
    vedetta.muratura(c, fondo - SPESSO + 0.03, alto, vedetta.verso("ovest", Y1 - SPESSO + 0.03, X1 - SPESSO, Q - sotto), cima=timpano(Y1 - SPESSO + 0.03, -1), **dentro)
    vedetta.muratura(c, lungo - 2 * SPESSO + 0.05, ALTO + sotto, vedetta.verso("sud", X0 + SPESSO - 0.05, Y1 - SPESSO + 0.03, Q - sotto), **dentro)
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
    x0, fondo, t = X0 - 0.035, SPESSO - 0.030, 0.075
    col = BRUNO * 0.95
    for y in (a - 0.02, b + 0.02 - t):
        pv.blocco(c, "legno", (fondo, t, su - giu), (x0, y, giu), 0.008, 0.2, 0.002, 0.004, col * c.a_caso(0.9, 1.1), fibra=2, dentro=0.15)
    for z, h in ((giu - 0.05, 0.09), (su - 0.04, 0.12)):
        pv.blocco(c, "legno", (fondo + 0.015, b - a + 0.30, h), (x0 - 0.01, a - 0.15, z), 0.010, 0.2, 0.002, 0.004, col * c.a_caso(0.9, 1.1), fibra=1, dentro=0.15)
    y, z = ASSE_G
    pv.blocco(c, "legno", (0.28, 0.27, z - 0.13 - giu), (X0 + 0.09, y - 0.135, giu), 0.012, 0.2, 0.002, 0.004, col, fibra=2, dentro=0.15)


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
    for (y, z), r, largo, alto in ((ASSE_G, ASSE_RG, 0.44, 0.27), (ASSE_R, ASSE_RR, 0.34, 0.23)):
        for x in (X0 + SPESSO + 0.01, X1 - SPESSO - 0.01):
            s = 1 if x < MEZZO else -1
            if s > 0 and y == ASSE_R[0]:
                continue  # di qua passa la ruota del tiro: l'asse del rinvio si ferma prima, sulla sua sella
            esce = 0.110 if (s > 0 and y == ASSE_G[0]) else 0.035  # a ponente resta a filo: li' accanto gira la ruota del tiro
            pv.blocco(c, "legno", (0.19, largo, alto), (x - 0.095 - s * esce, y - largo / 2, z - r * 0.74 - alto), 0.014, 0.12, 0.002, 0.004, PECE * 1.5, fibra=1, dentro=0.15)
            if s > 0 and y == ASSE_G[0]:
                continue
            # il cappello di ferro che tiene l'asse nella sua sede, imbullonato alla mensola
            a = np.linspace(0, math.pi, 7 if orti.LONTANO else 15)
            g, x1 = r * 0.74 + 0.014, x - s * 0.075
            for d in (-0.018, 0.018):
                pv.filo(c, np.stack([0 * a + x1 + d, y + np.cos(a) * g, z + np.sin(a) * g], 1), 0.013, "ferro", FERRO * 1.2, 6)
            for d in (-1, 1):
                pv.blocco(c, "ferro", (0.070, 0.085, 0.018), (x1 - 0.035, y + d * (g + 0.030) - 0.0425, z - r * 0.74 - 0.002), 0.003, 0.2, 0.0005, 0.001, FERRO * 1.1)
                borchia(c, (x1, y + d * (g + 0.042), z - r * 0.74 + 0.016), (0, 0, 1), 0.015)


def ruota(c, x, raggio, largo, mozzo, razze, colore):
    """Una puleggia piena di olmo foderata di ferro, attorno all'origine, lungo x. `raggio`: dove corre il centro della catena."""
    g, b, n = raggio - PORTANTE[0] * 1.85, raggio + 0.055, 14 if orti.LONTANO else 48
    gola, m = 0.054, largo / 2
    dentro = max(g - 0.075, mozzo + 0.02)
    gira = lungo_x((x, 0, 0))
    anima = largo * 0.28  # il disco fra mozzo e corona, piu' sottile
    for s in (-1, 1):
        lato = [(mozzo, s * anima), (dentro, s * anima), (dentro + 0.004, s * m), (b, s * m), (b + 0.004, s * (m - 0.012)), (g + 0.012, s * gola)]
        pv.tornito(c, lato if s < 0 else lato[::-1], gira, "legno", colore, n)
    pv.tornito(c, [(g + 0.016, -gola - 0.002), (g, -gola + 0.010), (g, gola - 0.010), (g + 0.016, gola + 0.002)], gira, "ferro", LUCIDO, n)  # la gola, lucida dove batte la catena
    pv.tornito(c, [(mozzo - 0.06, -m * 1.25), (mozzo, -m * 1.25), (mozzo + 0.010, 0), (mozzo, m * 1.25), (mozzo - 0.06, m * 1.25)], gira, "legno", colore * 0.85, 12 if orti.LONTANO else 32)
    for s in (-1, 1):
        # i due cerchi: uno sull'orlo, uno che stringe il mozzo
        for r0, r1, u in ((b - 0.040, b + 0.006, m), (mozzo - 0.02, mozzo + 0.010, m * 1.25 - 0.030)):
            giro = [(r0, 0.0), (r0, 0.007), (r1, 0.007), (r1, -0.022)]
            pv.tornito(c, [(r, x1 + u) for r, x1 in giro][::-1] if s > 0 else [(r, -x1 - u) for r, x1 in giro], gira, "ferro", FERRO * 1.1, n)
        for i in range(razze):  # le reggette dal mozzo all'orlo, chiodate
            a = 2 * math.pi * i / razze + 0.2
            f, w = np.array([0, math.sin(a), math.cos(a)]), np.array([0, math.cos(a), -math.sin(a)])

            def reggetta(p, s=s, f=f, w=w):
                return np.array([x, 0, 0]) + (s * (anima + p[:, 2]))[:, None] * (1, 0, 0) + (mozzo + p[:, 0])[:, None] * f + ((p[:, 1] - 0.0225) * -s)[:, None] * w
            if dentro - mozzo > 0.05:
                pv.blocco(c, "ferro", (dentro - mozzo, 0.045, 0.009), reggetta, 0.003, 0.1, 0.0005, 0.001, FERRO * 1.1)
            borchia(c, f * (b - 0.060) + (x + s * m, 0, 0), (s, 0, 0), 0.014)


def asse(c, raggio, fasce, ponente=None):
    """Il tronco squadrato a ottagono e poi tondo che porta la ruota. `fasce`: dove lo stringono i cerchi di ferro, dal centro.
    `ponente`: dove finisce da quella parte, se non arriva al muro."""
    m = (X1 - X0) / 2 - SPESSO + 0.10
    w = ponente or m
    pv.tornito(c, [(0.0, -w), (raggio * 0.72, -w), (raggio * 0.74, -w + 0.16), (raggio, -w + 0.19), (raggio * 1.03, 0), (raggio, m - 0.19), (raggio * 0.74, m - 0.16), (raggio * 0.72, m), (0.0, m)],
               lungo_x((0, 0, 0)), "legno", BRUNO * 0.92, 12 if orti.LONTANO else 28)
    for d in fasce:
        for s in (-1, 1):
            if s < 0 and d > w - 0.22:
                continue
            r = raggio * (1.03 - 0.03 * d / m)
            pv.tornito(c, [(r - 0.004, -0.030), (r + 0.008, -0.028), (r + 0.008, 0.028), (r - 0.004, 0.030)], lungo_x((s * d, 0, 0)), "ferro", FERRO * 1.1, 12 if orti.LONTANO else 28)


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
    pv.tornito(c, [(0.10, -largo * 0.5), (0.250, -largo * 0.5), (0.258, 0), (0.250, largo * 0.5), (0.10, largo * 0.5)], lungo_x((x, 0, 0)), "legno", colore * 0.9, 10 if orti.LONTANO else 32)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        f = np.array([0, math.sin(a), math.cos(a)])
        trave(c, f * 0.225 + (x, 0, 0), f * (g - 0.085) + (x, 0, 0), largo * 0.62, 0.095, colore * c.a_caso(0.85, 1.05), (1, 0, 0), "legno", spacchi=0 if orti.LONTANO else 1)


def ruota_grande(c):
    """L'asse con la ruota della pedana in mezzo e quella del tiro contro il muro."""
    asse(c, ASSE_RG, (0.24, 0.80, 1.42))
    ruota(c, 0.0, GRANDE, 0.20, 0.235, 8, MIELE * 0.82)
    ruota_del_tiro(c, TIRO_X - MEZZO, 0.096, MIELE * 0.90)  # le mani e la fune la tengono chiara: si deve leggere nell'ombra del tetto


def rinvio(c):
    asse(c, ASSE_RR, (0.22, 0.85, 1.42), MEZZO - SELLA_X + 0.07)
    ruota(c, 0.0, RINVIO, 0.19, 0.170, 6, BRUNO * 0.95)


def sella(c):
    """La trave che porta l'asse del rinvio da ponente. L'asse non puo' arrivare al muro, perche' li' gira la ruota del tiro: la trave
    posa sui due architravi, e l'asse le sta appeso sotto fra due ceppi, in una staffa passante."""
    y, z = ASSE_R
    r, sotto = ASSE_RR * 0.74, Q + 4.17
    trave(c, (SELLA_X, Y0 + 0.02, sotto + 0.09), (SELLA_X, Y1 - 0.08, sotto + 0.09), 0.15, 0.18, BRUNO * 1.0, materiale="legno", spacchi=3)
    for s in (-1, 1):  # i due ceppi: la catena tira l'asse in avanti, loro lo tengono
        pv.blocco(c, "legno", (0.14, 0.11, 0.22), (SELLA_X - 0.07, y + s * (r + 0.060) - 0.055, sotto + 0.01 - 0.22), 0.010, 0.2, 0.002, 0.004, PECE * 1.6, fibra=1, dentro=0.15)
        fascia(c, (SELLA_X, y + s * 0.26, sotto + 0.09), (0.15, 0.050, 0.18))
    a = np.linspace(math.pi, 2 * math.pi, 7 if orti.LONTANO else 15)
    g = r + 0.013
    for d in (-0.040, 0.040):
        staffa = np.stack([0 * a + SELLA_X + d, y + np.cos(a) * g, z + np.sin(a) * g], 1)
        su = sotto + 0.20
        pv.filo(c, np.r_[[(SELLA_X + d, y - g, su)], staffa, [(SELLA_X + d, y + g, su)]], 0.013, "ferro", FERRO * 1.2, 6)
    for s in (-1, 1):
        pv.blocco(c, "ferro", (0.130, 0.070, 0.012), (SELLA_X - 0.065, y + s * g - 0.035, sotto + 0.180), 0.003, 0.2, 0.0005, 0.001, FERRO * 1.1)
        for d in (-0.040, 0.040):
            borchia(c, (SELLA_X + d, y + s * g, sotto + 0.192), (0, 0, 1), 0.016)


def guide(c):
    """Due correnti di quercia alti quanto il pozzo, a pezzi giuntati, tenuti da zeppe nella roccia. In basso si scurisce e si copre di sale.
    Nella sala la roccia manca a levante e dietro: la guida ha un montante addosso e tre traverse la legano alla parete di ponente."""
    def tinta(z):
        secco = float(np.clip((z - 3) / 12, 0, 1))
        return np.array([0.52, 0.47, 0.42]) * (1 - secco) + BRUNO * secco

    for s, x in zip((-1, 1), GUIDA_X):
        z, i = SALA - 0.05, 0
        # a ponente la guida ha una tacca verso la roccia: li' dentro la fune del tiro gira in basso, fuori dalla corsa dei pattini
        tacca = [1.28, 1.86] if s < 0 else []
        while z < Q + 2.2:
            su = min(z + c.a_caso(3.3, 4.2), Q + 2.35)
            secco = tinta(z) * c.a_caso(0.9, 1.08)
            tagli = [z, *[k for k in tacca if z < k < su], su - 0.012]
            for k, (a, b) in enumerate(zip(tagli, tagli[1:])):
                magra = len(tagli) == 4 and k == 1
                trave(c, (x + (0.0225 if magra else 0), GUIDA_Y, a), (x + (0.0225 if magra else 0), GUIDA_Y, b), 0.24, 0.043 if magra else 0.088, secco, (1, 0, 0), "legno", spacchi=0 if magra else 2)
            if not orti.LONTANO and su < Q + 2.2:
                for d in (-0.16, 0.16):  # il giunto: una fascia di ferro sotto e una sopra
                    pv.blocco(c, "ferro", (0.100, 0.254, 0.060), (x - 0.050, 62.053, su + d - 0.030), 0.003, 0.2, 0.0005, 0.001, FERRO * c.a_caso(0.85, 1.15))
            z = su
            i += 1
        for z in np.arange(2.4, Q + 0.2, 1.72):  # le zeppe che la staccano dalla roccia
            z += c.a_caso(-0.15, 0.15)
            libera = s > 0 and z < CAVERNA + 0.1
            if libera:
                fascia(c, (x + 0.075, GUIDA_Y, z + 0.085), (0.238, 0.24, 0.050), 0.007)
            else:
                pv.blocco(c, "legno", (0.34, 0.16, 0.17), (x + s * 0.045 - (0.34 if s < 0 else 0), 62.10 + c.a_caso(-0.02, 0.02), z), 0.012, 0.2, 0.002, 0.004, PECE * c.a_caso(1.2, 1.6), fibra=0, dentro=0.1)
            if not orti.LONTANO:
                # la staffa che la lega alla zeppa
                if not libera:
                    pv.blocco(c, "ferro", (0.096, 0.252, 0.050), (x - 0.048, 62.054, z + 0.060), 0.003, 0.2, 0.0005, 0.001, FERRO * c.a_caso(0.95, 1.2))
                for d in (-0.07, 0.07):
                    borchia(c, (x - s * 0.048, 62.18 + d, z + 0.085), (-s, 0, 0), 0.010)
    dietro = 62.47
    trave(c, (GUIDA_X[1] + 0.119, GUIDA_Y, SALA - 0.05), (GUIDA_X[1] + 0.119, GUIDA_Y, CAVERNA + 0.25), 0.24, 0.150, tinta(2), (1, 0, 0), "legno", spacchi=3)
    for s in (-1, 1):  # i regoli del contrappeso
        x, z = MEZZO + s * REGOLO, SALA - 0.05
        while z < Q + 2.9:
            su = min(z + c.a_caso(3.6, 4.4), Q + 2.95)
            trave(c, (x, dietro, z), (x, dietro, su - 0.004), 0.050, 0.060, tinta(z) * c.a_caso(0.9, 1.08), (0, 1, 0), "legno", spacchi=1)
            z = su
        for z in np.arange(CAVERNA + 2.8, Q + 2.9, 1.9):  # murati nella parete dietro, sopra il vano della scaletta
            pv.blocco(c, "legno", (0.036, 0.36, 0.10), (x - 0.018, dietro + 0.020, z), 0.006, 0.2, 0.001, 0.003, PECE * c.a_caso(1.2, 1.6), fibra=1, dentro=0.1)
    for z in (3.15, 5.55, 7.95):  # le traverse, dove dietro c'e' il vuoto
        trave(c, (4.50, dietro + 0.165, z), (GUIDA_X[1] + 0.20, dietro + 0.165, z), 0.090, 0.15, tinta(z) * 0.95, materiale="legno", spacchi=2)
        pv.blocco(c, "legno", (0.14, 0.34, 0.13), (GUIDA_X[1] + 0.045, GUIDA_Y + 0.11, z - 0.065), 0.008, 0.2, 0.002, 0.004, tinta(z) * 0.9, fibra=1, dentro=0.1)
        for s in (-1, 1):
            pv.blocco(c, "legno", (0.060, 0.11, 0.12), (MEZZO + s * (REGOLO + 0.006) - 0.030, dietro + 0.022, z - 0.06), 0.005, 0.2, 0.001, 0.003, tinta(z) * 0.9, fibra=1, dentro=0.1)
            fascia(c, (MEZZO + s * (REGOLO + 0.12), dietro + 0.165, z), (0.05, 0.090, 0.15))


def pedana(c):
    """L'origine e' in mezzo, a filo di dove si cammina. Tre metri per tre di quercia, su un telaio cerchiato."""
    m = 1.5
    # telaio: due longheroni, quattro traversi
    for y in (-1.40, 1.09):
        trave(c, (-m, y, -0.195), (m, y, -0.195), 0.20, 0.24, MIELE * 0.72, materiale="legno", spacchi=3)
        for x in (-0.95, 0.0, 0.95):  # le staffe che si vedono da sotto, quando la pedana e' in alto
            fascia(c, (x, y, -0.195), (0.070, 0.20, 0.24), chiodi=((0, 0, -1),))
    for x in (-1.41, -0.5, 0.5, 1.41):
        trave(c, (x, -m + 0.02, -0.170), (x, 1.26, -0.170), 0.18, 0.19, MIELE * c.a_caso(0.62, 0.76), materiale="legno", spacchi=2)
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
                giu = (0.008 * np.exp(-((x / 0.75) ** 2 + ((v + 1.1) / 0.7) ** 2)) + 0.006 * np.exp(-(((x - 1.1) / 0.6) ** 2 + (v / 0.8) ** 2))) * (p[:, 2] > 0.05)
                return np.stack([x, v, -0.075 + p[:, 2] - giu], 1)
            pv.blocco(c, "legno", (x1 - x0, b - y - 0.007, 0.075), tavola, 0.006, 0.6 if orti.LONTANO else 0.15, 0.001, 0.003, colore, fibra=0, dentro=0.18)
            if not orti.LONTANO:
                for x in (-1.41, -0.5, 0.5, 1.41):
                    if x0 < x < x1:
                        for k in (0.28, 0.72):
                            borchia(c, (x + c.a_caso(-0.012, 0.012), y + (b - y) * k, -0.001 - 0.005), (0, 0, 1), 0.0120)
        y = b
    for a, b in (((-0.56, 1.255, 0.035), (0.56, 1.255, 0.035)), ):  # il fermapiede davanti alla tacca
        trave(c, a, b, 0.055, 0.075, MIELE * 0.7, materiale="legno", spacchi=1)
    # le reggette che tengono le tavole sui traversi, consumate dai passi, e il bordo ferrato dove si carica
    for x in (-0.5, 0.5):
        pv.blocco(c, "ferro", (0.060, 2.70, 0.008), (x - 0.030, -m + 0.02, -0.006), 0.003, 0.6, 0.0004, 0.001, LUCIDO)
        for k in range(0 if orti.LONTANO else 9):
            borchia(c, (x, -m + 0.14 + k * 0.31, 0.001), (0, 0, 1), 0.012)
    pv.blocco(c, "ferro", (2 * m, 0.055, 0.008), (-m, -m - 0.002, -0.006), 0.003, 0.6, 0.0004, 0.001, LUCIDO)
    pv.blocco(c, "ferro", (2 * m, 0.008, 0.090), (-m, -m - 0.008, -0.090), 0.002, 0.6, 0.0004, 0.001, FERRO * 1.1)
    for s in (-1, 1):  # i fianchi, fin dove comincia la guida
        pv.blocco(c, "ferro", (0.007, 2.45, 0.080), (s * m - (0.001 if s > 0 else 0.006), -m, -0.080), 0.002, 0.6, 0.0004, 0.001, FERRO * 1.1)
    # le squadre di ferro sugli angoli, l'anello passante, il gancio e la catena
    tondo, passo = ANGOLI
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = np.array([sx * 1.405, sy * 1.395, 0.0])
            for l in (0, 1):
                misure = (0.010, 0.38, 0.20) if l == 0 else (0.38, 0.010, 0.20)
                dove = (sx * m - (0.001 if sx > 0 else 0.009), q[1] - 0.19 - sy * 0.085, -0.285) if l == 0 else (q[0] - 0.19 - sx * 0.085, sy * m - (0.001 if sy > 0 else 0.009), -0.285)
                pv.blocco(c, "ferro", misure, dove, 0.002, 0.2, 0.0005, 0.001, FERRO * 1.1)
                for k in (-0.13, -0.02, 0.09):
                    v = (sx, 0, 0) if l == 0 else (0, sy, 0)
                    if l == 0 and abs(61.0 + q[1] - sy * 0.085 + k - GUIDA_Y) < 0.15:
                        continue  # qui accanto scorre la guida: il chiodo la gratterebbe
                    borchia(c, (sx * (m + 0.008), q[1] - sy * 0.085 + k, -0.19) if l == 0 else (q[0] - sx * 0.085 + k, sy * (m + 0.008), -0.19), v, 0.014)
            pv.blocco(c, "ferro", (0.150, 0.150, 0.012), (q[0] - 0.075 - sx * 0.005, q[1] - 0.075 - sy * 0.005, -0.004), 0.004, 0.2, 0.0005, 0.001, FERRO * 1.15)
            verso = np.array([-sx, -sy, 0.0]) / math.sqrt(2)
            t = np.linspace(-0.25, math.pi + 0.25, 6 if orti.LONTANO else 14)
            pv.filo(c, q + np.stack([verso[0] * 0.040 * np.cos(t), verso[1] * 0.040 * np.cos(t), 0.040 * np.sin(t) + 0.018], 1), 0.013, "ferro", LUCIDO, 7)
            # il gancio: prende l'anello da sotto, e in cima ha l'occhio della prima maglia
            lato = np.array([-verso[1], verso[0], 0.0])
            t = np.linspace(math.radians(150), math.radians(365), 7 if orti.LONTANO else 16)
            uncino = [lato * 0.030 * math.cos(k) + (0, 0, 0.0645 + 0.030 * math.sin(k)) for k in t][::-1]
            pv.filo(c, q + np.array(uncino[::-1] + [lato * 0.026 + (0, 0, 0.085), lato * 0.010 + (0, 0, 0.112), (0, 0, 0.130)]), 0.0105, "ferro", LUCIDO * 0.95, 7)
            pv.anello(c, np.zeros(3), 0.026, 0.0095, lambda p, q=q, lato=lato: q + p[:, :1] * lato + p[:, 1:2] * verso + (0, 0, 1) * (p[:, 2:] + 0.150), "ferro", LUCIDO, 12, 6)
            catena(c, q[0], q[1], 0.2015, LATI_Z - 0.095 - 0.0625, tondo, passo, verso)
            # la staffa attorno al bilanciere, con l'occhio da cui scende la catena
            fascia(c, (q[0], q[1], LATI_Z), (0.15, 0.070, 0.19), chiodi=((sx, 0, 0), (-sx, 0, 0)))
            pv.anello(c, np.zeros(3), 0.024, 0.0095, lambda p, q=q: q + p[:, :1] * lato + p[:, 1:2] * verso + (0, 0, 1) * (p[:, 2:] + LATI_Z - 0.095 - 0.014), "ferro", LUCIDO, 12, 6)
    # il bilanciere: due lati e una traversa a mezzo legno, stretti da piastre e staffe passanti
    for sx in (-1, 1):
        trave(c, (sx * 1.405, -1.47, LATI_Z), (sx * 1.405, 1.47, LATI_Z), 0.15, 0.19, BRUNO * 1.1, materiale="legno", spacchi=3)
        for y in (-0.15, 0.15):
            fascia(c, (sx * 1.405, y, LATI_Z), (0.15, 0.055, 0.19), chiodi=((-sx, 0, 0),))
        pv.blocco(c, "ferro", (0.170, 0.190, 0.012), (sx * 1.390 - 0.085, -0.095, TRAVERSA_Z + 0.118), 0.003, 0.2, 0.0005, 0.001, FERRO * 1.1)
        for u in (-0.05, 0.05):
            for v in (-0.06, 0.06):
                borchia(c, (sx * 1.390 + u, v, TRAVERSA_Z + 0.130), (0, 0, 1), 0.017)
        # sotto i lati la piastra gemella: i quattro perni passano da parte a parte e reggono il peso, la traversa non si sfila
        pv.blocco(c, "ferro", (0.150, 0.190, 0.012), (sx * 1.405 - 0.075, -0.095, LATI_Z - 0.107), 0.003, 0.2, 0.0005, 0.001, FERRO * 1.1)
        for u in (-0.05, 0.05):
            for v in (-0.06, 0.06):
                borchia(c, (sx * 1.390 + u, v, LATI_Z - 0.107), (0, 0, -1), 0.017)
        # il dito che alza la sbarra quando la pedana arriva in cima
        dito = 6.5 - SBARRA_X - DITO
        pv.filo(c, [(sx * 1.405, -1.40, LATI_Z), (sx * 1.405, -1.50, LATI_Z), (sx * (dito + 0.08), -1.530, LATI_Z), (sx * dito, -1.56, LATI_Z), (sx * dito, -1.63, LATI_Z)], 0.016, "ferro", LUCIDO, 8)
        fascia(c, (sx * 1.24, 0, TRAVERSA_Z), (0.060, 0.20, 0.24), chiodi=((0, -1, 0), (0, 1, 0)))
    trave(c, (-1.47, 0, TRAVERSA_Z), (1.47, 0, TRAVERSA_Z), 0.20, 0.24, BRUNO * 1.1, materiale="legno", spacchi=3)
    # in mezzo la staffa grossa e il suo arco: qui si attacca la catena che porta tutto
    fascia(c, (0, 0, TRAVERSA_Z), (0.110, 0.20, 0.24), 0.014, FERRO * 1.2, ((0, -1, 0), (0, 1, 0)))
    for s in (-1, 1):
        fascia(c, (s * 0.17, 0, TRAVERSA_Z), (0.050, 0.20, 0.24), 0.008)
    cima, t = TRAVERSA_Z + 0.134, np.linspace(0, math.pi, 7 if orti.LONTANO else 15)
    pv.filo(c, np.r_[[(0.042, 0, cima - 0.01)], np.stack([0.042 * np.cos(t), 0 * t, cima + 0.030 + 0.042 * np.sin(t)], 1), [(-0.042, 0, cima - 0.01)]], 0.020, "ferro", LUCIDO, 9)
    # i pattini sulle guide
    for s in (-1, 1):
        for d in (-0.142, 0.142):
            pv.blocco(c, "ferro", (0.1125, 0.018, 0.30), (s * 1.51875 - 0.05625, 1.18 + d - 0.009, -0.22), 0.004, 0.2, 0.0005, 0.001, FERRO * 1.2)


def contrappeso(c):
    """Tre pietre di cava strette una sull'altra in una gabbia di ferro: pesano quasi quanto la pedana vuota, e scendono nel vuoto
    dietro di lei. L'origine e' il piede dell'anello."""
    largo, spesso, alto, n = 0.94, 0.165, 2.60, 3
    for i in range(n):
        h = alto / n
        pv.blocco(c, "arenaria", (largo, spesso, h - 0.008), (-largo / 2, -spesso / 2, -0.12 - (i + 1) * h), 0.020, 0.3 if orti.LONTANO else 0.09, 0.004, 0.007, np.array([0.86, 0.83, 0.78]), dentro=0.2)
    for z in (-0.30, -0.987, -1.853, -2.60):
        fascia(c, (0, 0, z), (largo, spesso, 0.075), 0.012, FERRO * 1.1)
    for s in (-1, 1):
        pv.blocco(c, "ferro", (0.065, spesso + 0.030, alto + 0.02), (s * 0.30 - 0.0325, -spesso / 2 - 0.015, -0.13 - alto), 0.004, 0.3, 0.0005, 0.0015, FERRO)
        pv.filo(c, [(s * 0.30, 0, -0.12), (s * 0.29, 0, -0.09), (s * 0.16, 0, -0.015), (0, 0, 0.0)], 0.018, "ferro", FERRO * 1.2, 8)
        for z in (-0.30, -0.987, -1.853, -2.60):
            borchia(c, (s * 0.30, -spesso / 2 - 0.014, z), (0, -1, 0), 0.016)
    for s in (-1, 1):  # le ganasce che corrono sui regoli
        for z in (-0.30, -2.60):
            for d in (-1, 1):
                pv.blocco(c, "ferro", (0.085, 0.009, 0.15), (s * 0.5025 - 0.0425, d * 0.0420 - 0.0045, z - 0.075), 0.002, 0.2, 0.0005, 0.001, FERRO * 1.2)
    pv.anello(c, np.zeros(3), 0.045, 0.017, lambda p: p + (0, 0, 0.035), "ferro", LUCIDO, 18, 8)


def pali(c):
    """I due montanti della sbarra, in piedi sulla soglia davanti a lei: dietro passa il bilanciere della pedana."""
    for s, x in ((1, SBARRA_X), (-1, 2 * MEZZO - SBARRA_X)):
        trave(c, (x, 59.27, Q - 0.02), (x, 59.27, PERNO + 0.18), 0.15, 0.17, BRUNO, (1, 0, 0), "legno", spacchi=2)
        for z in (0.16, 0.78):  # le grappe che lo legano alla testa del muro
            pv.blocco(c, "ferro", (0.30, 0.166, 0.05), (x - s * 0.065 - 0.15, 59.187, Q + z), 0.002, 0.2, 0.0005, 0.001, FERRO)
        # il piolo su cui la sbarra si posa quando ricade
        pv.filo(c, [(x + s * 0.070, 59.31, PERNO - 0.071), (x + s * 0.070, 59.44, PERNO - 0.071)], 0.012, "ferro", FERRO * 1.2, 8)


def sbarra(c, s):
    """Mezza sbarra. L'origine e' il perno; `s`: da che parte si allunga."""
    trave(c, (-s * 0.060, 0, 0), (s * 1.465, 0, 0), 0.075, 0.115, BRUNO * 1.05, materiale="legno", spacchi=2)
    pv.tornito(c, [(0.0, -0.055), (0.020, -0.055), (0.020, 0.20), (0.0, 0.20)], lambda p: p[:, [0, 2, 1]] * (1, -1, 1), "ferro", FERRO, 12)
    pv.blocco(c, "ferro", (0.16, 0.085, 0.125), (s * 1.390 - 0.08, -0.0425, -0.0625), 0.003, 0.2, 0.0005, 0.001, FERRO)
    giri(c, (s * 1.265, 0, 0), (1, 0, 0), 0.066, 0.010, 4, CENERE)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"Muri": lambda c: (muri(c), luce_del_tiro(c)), "Tetto": tetto, "RuotaGrande": ruota_grande, "Rinvio": rinvio, "Guide": lambda c: (guide(c), sella(c)), "Pedana": pedana, "Contrappeso": contrappeso, "Maglia": lambda c: maglia(c, lambda p: p, *PORTANTE), "Pali": pali,
              "SbarraOvest": lambda c: sbarra(c, 1), "SbarraEst": lambda c: sbarra(c, -1)}
    for nome in ("RuotaGrande", "Rinvio", "Guide", "Pedana", "Contrappeso", "Maglia"):
        lavori[nome] = rivesti(lavori[nome])
    perni = {"RuotaGrande": (MEZZO, *ASSE_G), "Rinvio": (MEZZO, *ASSE_R), "Pedana": (6.5, 61.0, Q + 0.02), "Contrappeso": (MEZZO, 62.47, 4.0),
             "SbarraOvest": (SBARRA_X, 59.40, PERNO), "SbarraEst": (2 * MEZZO - SBARRA_X, 59.40, PERNO)}
    costruisci(lavori, 5200, perni)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "casotto.glb"), **orti.FILE)
