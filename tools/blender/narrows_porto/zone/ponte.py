"""Il ponte di corda fra la locanda e il promontorio: tavolato, funi, piloni, spalla di levante, ormeggi.

    python3 ponte.py assets/art/environments/narrows_porto/ponte.glb

A che cosa serve: e' la sola strada per il promontorio e la vedetta. Come regge: quattro funi portano il tavolato e si
avvolgono su una soglia di quercia per parte, murata a levante fra i piloni e legata ai piloni a ponente; i due corrimano
attraversano i piloni in un occhio di ferro e vanno a morire su una bitta piantata nella terra. Le pendine legano
corrimano e tavolato, le assi sono cucite alle funi con una cima sola che passa sopra e sotto.
Le misure vengono da `pianta.py`: la camminata e le protezioni restano quelle del grigio.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent)]
import corderia as co  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
from corderia import ARGENTO, CENERE, ORO, giri, trave  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from pezzi_interni import CORDA, ritorta  # noqa: E402

# i materiali si cambiano qui: il resto dello script non li nomina
PIETRA, LASTRE, ASSI, TRAVI, GOMENA = "blocchi_al_sole", "arenaria", "assi_calpestate", "assi_mare", "canapa_grossa"
# quanto la tinta dei pezzi pesa su ogni materiale: quelli nuovi hanno gia' il loro colore, le tinte erano scelte per i vecchi
TINTE = {PIETRA: 1.15, ASSI: 1.5, TRAVI: (1.7, 1.55, 1.4), GOMENA: 1.35}
X0, X1, Y0, Y1, Q = P.PONTE
MEZZO = (Y0 + Y1) / 2
TERRA = -11.94  # il prato del promontorio finisce qui: prima le assi sarebbero sotto terra
SPESSA, PORTA = 0.05, 0.030  # assi; raggio delle funi che portano
OCCHIO = Q + 1.46  # dove il corrimano entra nel pilone
LATO = {"Ponente": -1, "Levante": 1}


def sopra(x):
    """Il piano di calpestio: il grigio scende a gradini di mezzo metro, questa linea passa per il mezzo di ognuno."""
    return Q - 0.6 * (1 - ((np.asarray(x, float) - 0.25 - (X0 + X1) / 2) / ((X1 - X0) / 2)) ** 2)


def corrimano(x, lato):
    """Il corrimano: a un metro dalle assi in mezzo, piu' su verso i piloni; negli ultimi passi si apre verso l'occhio."""
    x = np.asarray(x, float)
    t = np.abs((x - (X0 + X1) / 2) / ((X1 - X0) / 2))
    apre = np.clip((t - 0.86) / 0.14, 0, 1) ** 2
    y = (Y0 if lato < 0 else Y1) + lato * 0.24 * apre
    return np.stack([x, y, sopra(x) + 1.03 + (OCCHIO - Q - 1.03 - 0.02) * t ** 5], -1)


def portante(x, y):
    x = np.asarray(x, float)
    return np.stack([x, np.full_like(x, y), sopra(x) - SPESSA - PORTA], -1)


PORTANTI = (Y0 + 0.09, MEZZO - 0.33, MEZZO + 0.33, Y1 - 0.09)


def corda(c, punti, raggio, colore=ORO, k=5):
    """Tre trefoli veri; da lontano un filo solo. Le funi grosse hanno la trama della gomena, che corre lungo U."""
    prima = len(c.parti["corda"])
    if orti.LONTANO:
        pv.filo(c, np.asarray(punti, float), raggio, colore=np.asarray(colore) * 0.92, k=4)
    else:
        ritorta(c, punti, raggio, colore, raggio * 1.55, 3, k)
    if raggio > 0.02:
        for p, f, uv, tinta, liscio in c.parti["corda"][prima:]:
            c.parti[GOMENA].append((p, f, uv[:, :, ::-1] * pv.LATI["corda"] / pv.LATI[GOMENA], tinta / CORDA, liscio))
        del c.parti["corda"][prima:]


def vesti(fai, tinte, cambia):
    """Il pezzo finito, con i materiali nuovi anche sulle parti fatte dagli attrezzi comuni. `cambia`: da quale materiale a quale."""
    def lavoro(c):
        fai(c)
        for da, a in cambia.items():
            c.parti[a] += [(p, f, uv * pv.LATI[da] / pv.LATI[a], t, liscio) for p, f, uv, t, liscio in c.parti[da]]
            c.parti[da] = []
        for m, quanto in tinte.items():
            c.parti[m] = [(p, f, uv, np.minimum(t * quanto, 1), liscio) for p, f, uv, t, liscio in c.parti[m]]
    return lavoro


# ---------------------------------------------------------------- il tavolato

def tagli(c):
    """Dove comincia e finisce ogni asse: larghezze diverse, un dito d'aria fra una e l'altra."""
    x, assi = TERRA + 0.03, []
    while x < X1 - 0.06:
        w = c.a_caso(0.145, 0.225)
        if X1 - x - w < 0.13:
            w = X1 - x
        assi.append((x, min(x + w, X1) - c.a_caso(0.010, 0.022)))
        x += w
    return assi


def tavolato(c):
    assi = tagli(pv.Cantiere(41))
    for k, (a, b) in enumerate(assi):
        m, sporge0, sporge1 = (a + b) / 2, c.a_caso(-0.035, 0.03), c.a_caso(-0.035, 0.03)
        pende = math.atan2(float(sopra(b) - sopra(a)), b - a)
        nuova = c.caso.random() < 0.07
        gira, svergola, lungo = c.a_caso(-0.008, 0.008), c.a_caso(-0.004, 0.004), Y1 - Y0 + sporge0 + sporge1
        z = float(sopra(m))
        fuori = c.caso.random(2) < 0.18  # una testa spaccata

        def porta(p, m=m, w=b - a):
            u, v = p[:, 0] - w / 2, p[:, 1]
            t = v / lungo * 2 - 1
            usura = 0.007 * np.exp(-((v + Y0 - sporge0 - MEZZO) / 0.38) ** 2)  # si passa nel mezzo
            zz = p[:, 2] - SPESSA - usura * (p[:, 2] > SPESSA * 0.5) + svergola * t * (u / w * 2)
            return np.stack([m + u * math.cos(pende) + t * gira, Y0 - sporge0 + v, z + zz + u * math.sin(pende)], 1)

        tinta = orti.FRESCO * c.a_caso(0.78, 0.9) if nuova else ARGENTO * c.a_caso(0.72, 1.16) * (1, c.a_caso(0.97, 1.02), c.a_caso(0.92, 1.03))
        pv.blocco(c, ASSI, (b - a, lungo, SPESSA), porta, 0.008, 0.12, 0.0015, 0.004, tinta, fibra=1, dentro=0.22,
                  muschio=0.0 if nuova else c.a_caso(0, 0.16))
        if orti.LONTANO:
            continue
        for lato, rotta in enumerate(fuori):  # lo spacco in testa: un cuneo scuro
            if rotta:
                y, l = (Y0 - sporge0, 1) if lato == 0 else (Y1 + sporge1, -1)
                x, lg = m + c.a_caso(-0.03, 0.03), c.a_caso(0.10, 0.24)
                q = np.array([(x - 0.004, y - l * 0.001, z + 0.0012), (x + 0.004, y - l * 0.001, z + 0.0012), (x + 0.001, y + l * lg, z + 0.0012), (x, y + l * lg, z + 0.0012)])
                c.aggiungi(ASSI, q, [[0, 1, 2, 3] if l > 0 else [3, 2, 1, 0]], np.zeros((1, 4, 2)), ARGENTO * 0.2, False)
    # traverse sotto: tengono larghe le funi, una ogni due metri e mezzo
    for x in np.arange(-9.9, X1 - 0.6, 2.2):
        z = float(sopra(x)) - SPESSA - 2 * PORTA - 0.042
        trave(c, (x, Y0 - 0.10, z), (x, Y1 + 0.10, z), 0.10, 0.08, ARGENTO * 0.78, spacchi=1)
    if orti.LONTANO:
        return
    for y in (PORTANTI[0], PORTANTI[-1]):  # la cucitura: una cima sola, sopra l'asse e giu' attorno alla fune
        punti = []
        for a, b in assi:
            za, zb = float(sopra(a)), float(sopra(b))
            s = 0.022 * (1 if len(punti) % 2 else -1)
            punti += [(a - 0.007, y - s, za - SPESSA - 2 * PORTA - 0.004), (a - 0.006, y - s * 0.6, za - 0.012), (a + 0.012, y - s * 0.4, za + 0.007), ((a + b) / 2, y, (za + zb) / 2 + 0.0075), (b - 0.012, y + s * 0.4, zb + 0.007), (b + 0.006, y + s * 0.6, zb - 0.012)]
        pv.filo(c, punti, 0.0085, colore=CENERE * 0.95, k=5)


# ---------------------------------------------------------------- le funi

def soglia(nome):
    """Il centro della trave a cui le funi del tavolato si avvolgono: (x, z)."""
    return (X1 + 0.12, Q - 0.125) if nome == "Levante" else (TERRA - 0.10, Q - 0.165)


def funi(c):
    passi = 40 if orti.LONTANO else 90
    for y in PORTANTI:
        (xa, za), (xb, zb) = soglia("Ponente"), soglia("Levante")
        x = np.linspace(TERRA + 0.16, X1 - 0.14, passi)
        p = np.r_[[(xa + 0.02, y, za - 0.135), (xa + 0.10, y, za - 0.125)], portante(x, y), [(xb - 0.10, y, zb - 0.120), (xb - 0.02, y, zb - 0.130)]]
        corda(c, p, PORTA, ORO * 0.86)
        for xs, zs, v in ((xa, za, -1), (xb, zb, 1)):  # tre giri sulla soglia squadrata
            n = 10 if orti.LONTANO else 80
            a = np.linspace(-math.pi / 2, -math.pi / 2 + v * 2 * math.pi * 2.75, n)
            r = (np.abs(np.cos(a)) ** 6 + np.abs(np.sin(a)) ** 6) ** (-1 / 6) * 0.136
            corda(c, np.stack([xs + np.cos(a) * r, y + np.linspace(0, 0.15, n) * (1 if y < MEZZO else -1), zs + np.sin(a) * r], 1), PORTA * 0.92, ORO * 0.82)
    for lato in (-1, 1):
        x = np.linspace(X0 - 0.02, X1 + 0.02, passi)
        corda(c, corrimano(x, lato), 0.034, ORO * 0.95)
        for xe, v in ((X0, 1), (X1, -1)):  # la gassa: il capo torna indietro ed e' fasciato
            for d in (0.28, 0.46):
                q = corrimano(xe + v * d, lato)
                t = corrimano(xe + v * (d + 0.02), lato) - q
                giri(c, q, t, 0.034, 0.010, 6, CENERE)
        y = PORTANTI[0] if lato < 0 else PORTANTI[-1]
        for k, x in enumerate(np.arange(TERRA + 0.33, X1 - 0.2, 0.44)):
            su, giu = corrimano(x + c.a_caso(-0.02, 0.02), lato), portante(x, y) - (0, 0, PORTA)
            giu[1] += lato * (PORTA + 0.012)
            fuori = np.array([x, (Y0 if lato < 0 else Y1) + lato * 0.045, float(sopra(x)) - 0.02])
            p = [su, su + (fuori - su) * 0.5 + (0, c.a_caso(-0.006, 0.006), 0), fuori, giu]
            pv.filo(c, p if orti.LONTANO else co.curva(p, 9), 0.012, colore=CENERE * c.a_caso(0.85, 1.12), k=3 if orti.LONTANO else 6)
            if not orti.LONTANO:
                co.orti.lega(c, su, (1, 0, 0), 0.042, 3, 0.010)
                co.orti.lega(c, portante(x, y), (1, 0, 0), 0.038, 2, 0.010)


# ---------------------------------------------------------------- pietra e legno alle due teste

def corsi_del_pilone(c, x, y, lato, fuori, base, cima):
    """Un pilone a corsi pieni, pietre sfalsate. Verso il passaggio e verso il vuoto e' a piombo, dalle altre parti si allarga in basso.

    `lato`: da che parte del passaggio sta (-1 o 1). `fuori`: da che parte e' la terra lungo x. (x, y): lo spigolo interno verso il vuoto.
    """
    z = base
    k = 0
    while z < cima - 0.05:
        h = min(c.a_caso(0.25, 0.37), cima - z)
        if cima - z - h < 0.16:
            h = cima - z
        t = np.clip((z + h / 2 - Q) / (cima - Q), 0, 1)
        largo, lungo = 1.02 - 0.28 * t, 1.00 - 0.26 * t  # x, y
        corona = z + h > cima - 0.01
        e = 0.035 if corona else 0.0
        taglio = c.a_caso(0.36, 0.64)
        pezzi = []
        for g in (0, 1):
            a = (0, taglio) if g == 0 else (taglio, 1)
            giunti = [0, c.a_caso(0.26, 0.38), c.a_caso(0.60, 0.72), 1] if c.caso.random() < 0.4 and not corona else [0, c.a_caso(0.34, 0.66), 1]
            for b in zip(giunti[:-1], giunti[1:]):
                pezzi.append((a, b) if k % 2 else (b, a))
        for (a0, a1), (b0, b1) in pezzi:
            esce = [c.a_caso(-0.004, 0.016) for _ in range(2)]
            m = ((a1 - a0) * largo - 0.012, (b1 - b0) * lungo - 0.012, h - 0.012)

            def porta(p, a0=a0, b0=b0, h=h, z=z):
                u, v = a0 * largo + 0.006 + p[:, 0], b0 * lungo + 0.006 + p[:, 1]
                u = u + (esce[0] + e) * np.sign(u - largo / 2) * (np.abs(u / largo - 0.5) * 2) ** 4
                v = v + (esce[1] + e) * np.sign(v - lungo / 2) * (np.abs(v / lungo - 0.5) * 2) ** 4
                v = v + 0.016  # verso il passaggio niente sporge oltre il grigio
                bomba = 0.05 * (1 - ((u / largo - 0.5) * 2) ** 2) * (1 - ((v / lungo - 0.5) * 2) ** 2) * (p[:, 2] / h) if corona else 0
                return np.stack([x + fuori * u, y + lato * v, z + 0.006 + p[:, 2] + bomba], 1)

            n = len(c.parti[PIETRA])
            pv.blocco(c, PIETRA, m, porta, 0.032 * c.a_caso(0.7, 1.5), 0.13, 0.005, 0.014, pv.tinta_pietra(c, 1.08) * (0.86 if z < Q + 0.2 else 1), dentro=0.38,
                      muschio=c.a_caso(0, 0.22) * (1 if z < Q + 0.4 or corona else 0.3))
            if fuori * lato < 0:  # specchiato: le facce si girano
                q = c.parti[PIETRA][n]
                c.parti[PIETRA][n] = (q[0], q[1][:, ::-1], q[2][:, ::-1], q[3], q[4])
        d = 0.045  # la malta, un dito dentro
        xs, ys = sorted((x + fuori * d, x + fuori * (largo - d))), sorted((y + lato * d, y + lato * (lungo - d)))
        malta(c, xs, ys, (z, z + h - (0.05 if corona else 0)))
        z += h
        k += 1


def malta(c, xs, ys, zs):
    p = np.array([(a, b, q) for q in zs for a, b in ((xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1]))])
    f = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    uv = np.stack([np.stack([p[q][:, 0] + p[q][:, 1], p[q][:, 2]], 1) for q in f])
    c.aggiungi(PIETRA, p, f, uv, np.array([0.46, 0.43, 0.385]), False)


def occhio(c, x, y, v):
    """La piastra di ferro, il perno che attraversa il pilone e l'anello che pende dalla sua testa. `v`: verso dove guarda."""
    pv.blocco(c, "ferro", (0.014, 0.20, 0.20), (x + v * 0.018 - 0.007, y - 0.10, OCCHIO - 0.10), 0.003, 0.1, 0.0008, 0.001, FERRO * 0.95)
    if not orti.LONTANO:
        for a in (-0.075, 0.075):
            for b in (-0.075, 0.075):
                borchia(c, (x + v * 0.025, y + a, OCCHIO + b), (v, 0, 0), 0.013)
    pv.anello(c, (0, 0, 0), 0.036, 0.013, lambda p: p + (x + v * 0.055, y, OCCHIO), colore=FERRO, n=12)
    a = 0.16  # l'anello grande sta nel primo, tirato dalla fune
    pv.anello(c, (0, 0, 0), 0.075, 0.014, lambda p: np.stack([x + v * (0.13 + p[:, 0] * math.cos(a)), y + p[:, 2], OCCHIO - 0.01 - p[:, 0] * math.sin(a) + p[:, 1]], 1), colore=FERRO * 1.1, n=18)


BITTE = {"Ponente": (-15.25, 50.45, 53.6), "Levante": (2.72, 50.44, 53.72)}
SUOLO = {("Ponente", -1): 23.05, ("Ponente", 1): 23.30, ("Levante", -1): 23.02, ("Levante", 1): 23.01}


def piloni(c, nome):
    fuori = LATO[nome]
    x = X1 if fuori > 0 else X0
    for lato in (-1, 1):
        y = Y0 if lato < 0 else Y1
        corsi_del_pilone(c, x, y, lato, fuori, 22.72 if fuori > 0 else 22.45, Q + 2.4 + (0.06 if lato < 0 else -0.03))
        t = (OCCHIO - Q) / 2.4
        for v, xx in ((-fuori, x), (fuori, x + fuori * (1.02 - 0.28 * t))):
            occhio(c, xx, y + lato * 0.26, v)
    if fuori > 0:
        spalla(c)
        return
    for k, (z, h) in enumerate(((22.36, 0.34), (22.02, 0.33))):  # due corsi sotto la soglia, infilati nella rupe
        y = Y0 - 0.34 + 0.12 * k
        while y < Y1 + 0.2:
            w = c.a_caso(0.40, 0.72)
            pv.blocco(c, PIETRA, (0.95, w - 0.014, h - 0.012), (TERRA - 0.86 - 0.07 * k - c.a_caso(0, 0.04), y, z), 0.036, 0.17, 0.006, 0.02, pv.tinta_pietra(c, 0.95), dentro=0.35, muschio=c.a_caso(0, 0.3))
            y += w


def spalla(c):
    """Sotto i piloni di levante la rupe rientra: un piede di muro li porta, e va dentro la roccia per piu' di mezzo metro."""
    z, y0, y1, k = 22.74, Y0 - 1.06, Y1 + 1.06, 0
    while z > 19.5:
        h = c.a_caso(0.27, 0.40)
        rientra = 0.02 + 0.62 * np.clip((21.9 - z) / 2.4, 0, 1) ** 1.3
        stringe = 0.55 * np.clip((21.9 - z) / 2.4, 0, 1)
        y = y0 + stringe - c.a_caso(0, 0.3)
        while y < y1 - stringe:
            w = c.a_caso(0.38, 0.86)
            a, b = max(y, y0 + stringe), min(y + w, y1 - stringe)
            y += w
            if b - a < 0.14:
                continue
            pv.blocco(c, PIETRA, (1.15, b - a - 0.014, h - 0.014), (X1 - 0.02 + rientra - c.a_caso(-0.01, 0.03), a + 0.007, z - h + 0.007), 0.036, 0.17, 0.006, 0.018,
                      pv.tinta_pietra(c, 0.92), dentro=0.40, muschio=c.a_caso(0, 0.3), senza=((0, 1),))
        malta(c, (X1 + 0.05 + rientra, X1 + 1.1), (y0 + stringe + 0.05, y1 - stringe - 0.05), (z - h, z))
        z -= h
        k += 1
    # il corso sotto la soglia di quercia, fra i due piloni
    pv.blocco(c, PIETRA, (0.9, Y1 - Y0, 0.14), (X1 + 0.0, Y0, 22.74 - 0.13), 0.02, 0.2, 0.004, 0.01, pv.tinta_pietra(c, 0.9), dentro=0.3)


def teste(c):
    """Soglie, lastre dove si sale, e le quattro bitte dove muoiono i corrimano."""
    for nome, v in LATO.items():
        x, z = soglia(nome)
        larga = 0.10 if nome == "Ponente" else -0.03
        trave(c, (x, Y0 - larga, z), (x, Y1 + larga, z), 0.235, 0.235, ARGENTO * 0.80, spacchi=3, storta=0.004)
        bx, *ys = BITTE[nome]
        for lato, by in zip((-1, 1), ys):
            suolo = SUOLO[nome, lato]
            inclina = v * 0.07  # piantata contro il tiro
            piede, cima = np.array([bx - inclina * 0.5, by, suolo - 0.35]), np.array([bx + inclina, by, suolo + 0.92])
            orti.legno(c, piede, cima, 0.105, ARGENTO * 0.84, 0.004, 0.06)
            asse, q = (cima - piede) / np.linalg.norm(cima - piede), suolo + 0.62
            centro = piede + asse * (q - piede[2])
            giri(c, centro, asse, 0.108, 0.030, 4, ORO * 0.9)
            for j in range(7):  # sassi pestati attorno al piede
                a, s = j * 0.9 + c.a_caso(-0.2, 0.2), c.a_caso(0.13, 0.20)
                orti.sasso(c, (bx + math.cos(a) * 0.19, by + math.sin(a) * 0.19, suolo - 0.05), (s * 1.2, s * 0.9, s * 0.65), a + 1.57, 0, PIETRA, 0.95, 0.4, 0.35)
            t = (OCCHIO - Q) / 2.4
            da = np.array([(X1 if v > 0 else X0) + v * (1.02 - 0.28 * t + 0.20), (Y0 if lato < 0 else Y1) + lato * 0.26, OCCHIO - 0.02])
            al = centro + (-v * 0.03, lato * -0.135, 0.05)
            s = np.linspace(0, 1, 6 if orti.LONTANO else 24)[:, None]
            corda(c, da + (al - da) * s - np.array([0, 0, 0.05]) * 4 * s * (1 - s), 0.034, ORO * 0.92)  # tesa: cala di un dito
            d = (al - da) / np.linalg.norm(al - da)
            giri(c, da + d * 0.16 - (0, 0, 0.02), d, 0.034, 0.010, 7, CENERE)
            coda = np.array([(0.115 * math.cos(a), 0.115 * math.sin(a), -0.10 - 0.02 * i) for i, a in enumerate(np.linspace(0.6, 2.0, 4))])
            corda(c, np.r_[centro + coda, [centro + (-0.10, 0.10, -0.42), (bx - 0.14, by + 0.16, suolo + 0.03), (bx - 0.02, by + 0.34, suolo + 0.035)]], 0.028, ORO * 0.84)
    x, z = soglia("Ponente")
    for lato in (-1, 1):  # a ponente la soglia e' legata al piede dei piloni
        y = (Y0 if lato < 0 else Y1) + lato * 0.05
        giri(c, (x, y, z), (0, 1, 0), 0.150, 0.022, 3, ORO * 0.84)
        corda(c, [(x - 0.13, y, z + 0.10), (x - 0.55, y + lato * 0.03, Q + 0.085), (X0 + 0.02, y + lato * 0.07, Q + 0.15)], 0.022, ORO * 0.84)
        pv.anello(c, (0, 0, 0), 0.045, 0.011, lambda p, y=y: p + (X0 + 0.03, y + lato * 0.07, Q + 0.15), colore=FERRO, n=12)
    lastre(c, X1 + 0.245, X1 + 1.25)


def lastre(c, x0, x1):
    """Poche lastre dove si mette il piede: consumate in mezzo, l'erba se le riprende ai lati."""
    y = Y0 + 0.02
    while y < Y1 - 0.05:
        w = c.a_caso(0.42, 0.68)
        if Y1 - y - w < 0.3:
            w = Y1 - 0.02 - y
        x = x0
        while x < x1 - 0.1:
            l = c.a_caso(0.38, 0.62)
            pv.blocco(c, LASTRE, (min(l, x1 + 0.1 - x) - 0.014, w - 0.014, 0.12), (x, y, Q - 0.085), 0.018, 0.14, 0.003, 0.012, pv.tinta_pietra(c, 0.9), dentro=0.3, muschio=c.a_caso(0, 0.35))
            x += l
        y += w


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"PonteTavolato": tavolato, "PonteFuni": funi, "PiloniPonente": lambda c: piloni(c, "Ponente"), "PiloniLevante": lambda c: piloni(c, "Levante"), "PonteTeste": teste}
    co.costruisci({nome: vesti(fai, TINTE, {"quercia_argento": TRAVI}) for nome, fai in lavori.items()}, 2300)
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], **orti.FILE)
