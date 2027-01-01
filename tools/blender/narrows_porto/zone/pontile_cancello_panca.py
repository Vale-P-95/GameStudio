"""Il pontile della spiaggia, il cancello dello scivolo e la panca con vista.

    python3 pontile_cancello_panca.py CARTELLA_GLB [pontile] [cancello] [panca]

Scrive pontile.glb, cancello.glb e panca.glb. Le misure sono quelle dei pezzi grigi di `zone.py`, che restano a fermare Wren; la
forma viene dalle due tavole approvate l'1/1/2027.

Il pontile: ogni coppia di pali porta una traversa incassata e chiusa da un perno di ferro, sulle traverse posano due travi lunghe,
sulle travi le assi chiodate. Il cancello: due ante disuguali, perche' la larga verso la cava passa davanti allo scivolo e la
stretta no. La stretta si apre sul piazzale, la larga lungo il parapetto: ognuna ha le bandelle dal lato verso cui gira. La sbarra
posa in quattro ganci aperti in alto: aperto il cancello, torna indietro nei due dell'anta larga.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from corderia import CENERE, corda, costruisci, curva, giri, trave  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from pezzi_interni import cavicchio  # noqa: E402
from rupe_strati import sfuma  # noqa: E402

pv.LATI.update(legno_barca=0.8, scisto=1.6)
LARICE, MIELE, CATRAME = np.array([0.93, 0.87, 0.80]), np.array([1.0, 0.70, 0.43]), np.array([0.50, 0.365, 0.265])
MARE = -0.3


def ritocca(c, fai, punti=None, colore=None, rovescia=False):
    """Fa i pezzi di `fai`, poi sposta i loro punti e ne cambia il colore secondo il posto. `rovescia`: lo spostamento e' uno specchio."""
    prima = {k: len(v) for k, v in c.parti.items()}
    fai()
    for materiale, pezzi in c.parti.items():
        for i in range(prima.get(materiale, 0), len(pezzi)):
            p, f, u, tinta, liscio = pezzi[i]
            if punti:
                p = punti(p)
            if colore:
                tinta = colore(p, np.broadcast_to(tinta, p.shape))
            if rovescia:
                f, u = np.asarray(f)[:, ::-1], np.asarray(u)[:, ::-1]
            pezzi[i] = (p, f, u, tinta, liscio)


def smussa(z, centro, mezzo):
    """La testa di un palo, consumata dalla pioggia: gli ultimi centimetri si stringono e si abbassano verso i bordi."""
    def punti(p):
        q = p.copy()
        k = sfuma(p[:, 2], z - 0.05, z)[:, None]
        q[:, :2] += (np.array(centro) - p[:, :2]) * k * 0.12
        fuori = np.abs(p[:, :2] - centro).max(1) / mezzo
        q[:, 2] -= k[:, 0] * 0.018 * fuori ** 2
        return q
    return punti


# ---------------------------------------------------------------- il pontile

X0, X1, Y0, Y1, PIANO, SPESSO = -9.4, -1.6, -7.0, -5.0, 0.25, 0.055
PALI_X, MEZZO = (-9.0, -5.5, -2.4), 0.12
TRAVI_Y = (Y0 + 0.28, Y1 - 0.28)
SOTTO = PIANO - SPESSO - 0.15  # dove le travi lunghe posano sulle traverse


def marea(p, colore):
    """Il legno che il mare bagna due volte al giorno: nero in basso, verde d'alghe, poi asciutto."""
    alto = p[:, 2] + 0.05 * pv.onda(p, 41, 0.25)
    verde, secco = sfuma(alto, MARE - 0.22, MARE + 0.02)[:, None], sfuma(alto, MARE + 0.10, MARE + 0.34)[:, None]
    bagnato = np.array([0.20, 0.19, 0.16]) * (1 - verde) + np.array([0.37, 0.42, 0.22]) * verde
    return bagnato * (1 - secco) + colore * secco


def ruggine(p, colore):
    """La marea, e sotto ogni perno la colata di ruggine che si vede sui pontili veri."""
    c = marea(p, colore)
    for x in PALI_X:
        for y in (Y0, Y1):
            giu = SOTTO - 0.07 - p[:, 2]
            lato = np.abs(p[:, 1] - y - 0.012 * np.sin(p[:, 2] * 30))
            k = np.exp(-((lato / (0.042 + 0.06 * np.clip(giu, 0, 0.3))) ** 2)) * sfuma(giu, -0.05, 0.0) * (1 - sfuma(giu, 0.05, 0.34)) * (np.abs(p[:, 0] - x) < 0.24)
            c = c * (1 - 0.8 * k[:, None]) + np.array([0.46, 0.24, 0.13]) * 0.8 * k[:, None]
    return c


def passi(p, colore):
    """In mezzo il legno e' chiaro di passi; verso terra la sabbia resta fra le assi."""
    via = np.exp(-(((p[:, 1] + 6.0 + 0.10 * np.sin(p[:, 0] * 1.3)) / 0.42) ** 2)) * (0.75 + 0.25 * pv.onda(p, 7, 0.5))
    c = colore * (0.90 + 0.24 * via)[:, None]
    sabbia = np.clip(sfuma(p[:, 0], -3.6, -1.7) * 0.75 + 0.35 * pv.onda(p, 8, 0.35) - 0.25, 0, 0.7)[:, None] * (p[:, 2] > PIANO - 0.02)[:, None]
    return c * (1 - sabbia) + np.array([1.0, 0.90, 0.70]) * sabbia


def chiodo(c, x, y, z):
    """Testa quadrata battuta a mano, con l'alone di ruggine nel legno."""
    g = c.a_caso(0, 1.5)
    giro = np.array([(math.cos(g + k * math.pi / 2), math.sin(g + k * math.pi / 2), 0) for k in range(4)])
    def poligono(raggio, alto):
        return giro * raggio + (x, y, z + alto)
    macchia = poligono(0.019, 0.0016)
    c.aggiungi("quercia_argento", macchia, np.array([[0, 1, 2, 3]]), np.array([macchia[:, :2]]), np.array([0.42, 0.27, 0.18]))
    p = np.r_[poligono(0.0125, -0.002), poligono(0.0115, 0.0035), poligono(0.004, 0.0065)]
    f = np.array([[a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k] for a in (0, 4) for k in range(4)] + [[8, 9, 10, 11]])
    c.aggiungi("ferro", p, f, p[f][:, :, :2], FERRO * c.a_caso(0.9, 1.5), False)


def tacche_delle_assi(c):
    """Dove finisce ogni asse: accanto ai pali il taglio cade sempre sul filo del palo, cosi' l'asse si accorcia intera."""
    fermi = [X0] + [x + s * (MEZZO + 0.012) for x in PALI_X for s in (-1, 1)] + [X1]
    t = [X0]
    for a, b in zip(fermi[:-1], fermi[1:]):
        n = max(1, round((b - a) / 0.205))
        w = c.caso.uniform(0.78, 1.22, n)
        t += list(a + np.cumsum(w / w.sum()) * (b - a))
    return t


def assi(c):
    t = tacche_delle_assi(c)
    nuove = {5, 24, len(t) - 4}
    for i, (a, b) in enumerate(zip(t[:-1], t[1:])):
        al_palo = any(abs((a + b) / 2 - x) < MEZZO + 0.01 for x in PALI_X)
        y0, y1 = ((Y0 + MEZZO + 0.012, Y1 - MEZZO - 0.012) if al_palo else (Y0 - c.a_caso(0, 0.04), Y1 + c.a_caso(0, 0.04)))
        giu, storta, fuga = c.a_caso(0, 0.006), c.a_caso(-0.006, 0.006), c.a_caso(0.008, 0.015)
        nuova = i in nuove
        tono = MIELE * c.a_caso(0.92, 1.05) if nuova else LARICE * c.a_caso(0.70, 1.10) * (1, c.a_caso(0.96, 1.0), c.a_caso(0.90, 1.0))

        def posa(p, a=a, y0=y0, lungo=y1 - y0, giu=giu, storta=storta, larga=b - a):
            v = p[:, 1] / lungo - 0.5
            conca = 0.004 * (2 * p[:, 0] / larga - 1) ** 2  # l'asse asciugando si imbarca
            return np.stack([a + p[:, 0] + storta * v, y0 + p[:, 1], PIANO - giu - SPESSO + p[:, 2] + conca - 0.004], 1)

        materiale = "legno" if nuova or c.caso.random() < 0.45 else "quercia_argento"
        ritocca(c, lambda: pv.blocco(c, materiale, (b - a - fuga, y1 - y0, SPESSO), posa, 0.009, 0.6 if orti.LONTANO else 0.13, 0.0012, 0.003, tono, fibra=1, dentro=0.30), colore=passi)
        if not orti.LONTANO:
            for y in TRAVI_Y:
                for x in (a + 0.042, b - fuga - 0.042):
                    chiodo(c, x + c.a_caso(-0.008, 0.008), y + c.a_caso(-0.022, 0.022), PIANO - giu - 0.001)


def perno(c, dove, verso, largo=0.028):
    """Un perno passante: rondella, testa quadra a punta di diamante."""
    dove, v = np.asarray(dove, float), np.asarray(verso, float)
    u = np.array([-v[1], v[0], 0.0])
    base = np.stack([u, np.cross(v, u), v])
    for lato, alto, tondo in ((largo * 2.3, 0.006, 0.002), (largo * 1.35, 0.026, 0.008)):
        pv.blocco(c, "ferro", (lato, lato, alto), lambda p, lato=lato: (p - (lato / 2, lato / 2, 0.002)) @ base + dove, tondo, 0.1, 0.001, 0.002, FERRO * c.a_caso(1.0, 1.5))


def denti_di_cane(c, x, y):
    """I balani che incrostano il palo appena sopra l'acqua, e le alghe che pendono sotto di loro."""
    for asse, s in ((0, -1), (0, 1), (1, -1), (1, 1)):
        for _ in range(16):
            z, lato = MARE + c.caso.normal(0.07, 0.055), c.a_caso(-0.095, 0.095)
            r = c.a_caso(0.006, 0.014)
            n = np.eye(3)[asse] * s
            u = np.cross(n, (0, 0, 1.0))
            base = np.stack([u, np.cross(n, u), n])
            dove = np.array([x, y, z]) + n * (MEZZO - 0.005) + u * lato
            pv.tornito(c, [(r, 0.0), (r * 0.55, r * 1.1), (r * 0.25, r * 0.7)], lambda p: p @ base + dove, "pietra", np.array([0.98, 0.95, 0.86]) * c.a_caso(0.7, 1.05), 6)
        for _ in range(9):
            lato, lunga, larga = c.a_caso(-0.078, 0.078), c.a_caso(0.10, 0.24), c.a_caso(0.012, 0.024)
            n = np.eye(3)[asse] * s
            u = np.cross(n, (0, 0, 1.0))
            t = np.linspace(0, 1, 5)
            riga = np.array([x, y, MARE + c.a_caso(0.0, 0.12)]) + n * (MEZZO + 0.005 + 0.006 * np.sin(t * 5 + lato * 40))[:, None] + u * (lato + 0.012 * np.sin(t * 4 + lato * 90))[:, None] - np.array([0, 0, lunga]) * t[:, None]
            mezza = (larga * (1 - 0.55 * t) / 2)[:, None] * u
            p = np.r_[riga - mezza, riga + mezza]
            f = np.array([[k, k + 1, k + 6, k + 5] for k in range(4)])
            uv = np.stack([np.r_[t * 0, t * 0 + larga], np.r_[t, t] * lunga], 1)[f]
            tinta = np.array([0.34, 0.36, 0.13]) * c.a_caso(0.6, 1.1)
            c.aggiungi("legno", p, f, uv, tinta)  # `legno` si vede dai due lati


def sostegni(c):
    for x in PALI_X:
        for y in (Y0, Y1):
            z = 0.9 + c.a_caso(-0.03, 0.02)
            ritocca(c, lambda: trave(c, (x, y, -3.0), (x, y, z), 0.24, 0.24, LARICE * 0.86, (0, 1, 0), c.caso.choice(["legno", "quercia_argento"]), spacchi=3, storta=0.004, tondo=0.035, passo=0.08),
                    smussa(z, (x, y), MEZZO), ruggine)
            if not orti.LONTANO and x < -3:
                denti_di_cane(c, x, y)
        t = x - MEZZO - 0.04  # la traversa entra nel palo di tre centimetri
        ritocca(c, lambda: trave(c, (t, Y0 - 0.27, SOTTO - 0.095), (t, Y1 + 0.27, SOTTO - 0.095), 0.14, 0.19, LARICE * 0.80, materiale="legno", spacchi=2, storta=0.003, tondo=0.016, passo=0.03), colore=ruggine)
        for y in (Y0, Y1):
            perno(c, (t - 0.07, y, SOTTO - 0.09), (-1, 0, 0))
            perno(c, (x + MEZZO, y, SOTTO - 0.09), (1, 0, 0), 0.024)
    for y in TRAVI_Y:
        ritocca(c, lambda: trave(c, (X0 + 0.03, y, SOTTO + 0.075), (X1 - 0.03, y, SOTTO + 0.075), 0.14, 0.152, LARICE * 0.78, materiale="quercia_argento", spacchi=2, storta=0.003), colore=marea)


def cima(c):
    """L'ormeggio della zattera: un occhio impiombato attorno al palo di testa, e il resto raccolto sulle assi."""
    x, y, r = PALI_X[0], Y0, MEZZO + 0.019
    def attorno(a):
        k = (np.abs(np.cos(a)) ** 7 + np.abs(np.sin(a)) ** 7) ** (-1 / 7) * r
        return np.stack([x + np.cos(a) * k, y + np.sin(a) * k], 1)
    a = np.linspace(math.radians(70), math.radians(70 + 330), 12 if orti.LONTANO else 60)
    for d in (0.0, 0.036):
        corda(c, np.c_[attorno(a), 0.50 + d + 0.035 * np.sin(a - 0.6)], 0.016, CENERE * 1.12)
    nodo_qui = np.array([x + 0.205, y + 0.165, 0.50])
    for d, k in ((0.0, a[0]), (0.036, a[-1])):
        da = np.r_[attorno(np.array([k]))[0], 0.50 + d + 0.035 * math.sin(k - 0.6)]
        corda(c, morbida([da, da * 0.4 + nodo_qui * 0.6 + (0, 0, 0.01), nodo_qui]), 0.016, CENERE * 1.12)
    giri(c, nodo_qui, (0.7, 0.5, -0.45), 0.018, 0.007, 7, CENERE * 0.9)
    centro = np.array([x + 0.55, y + 0.50])
    s = np.linspace(0, 2 * math.pi * 3.4, 26 if orti.LONTANO else 110)
    raggio = 0.215 - 0.011 * s / 2
    rotolo = np.c_[centro[0] + np.cos(s + 2.6) * raggio * 1.12, centro[1] + np.sin(s + 2.6) * raggio, PIANO + 0.020 + 0.006 * np.sin(s * 1.7) + 0.0035 * s * (s < 7)]
    scende = morbida([nodo_qui, nodo_qui + (0.05, 0.04, -0.13), np.r_[rotolo[0, :2] * 0.6 + nodo_qui[:2] * 0.4, PIANO + 0.03], rotolo[0]])
    corda(c, np.r_[scende[:-1], rotolo], 0.016, CENERE * 1.12)


def morbida(punti, n=16):
    """Una linea morbida per i punti dati, che tiene fermi i due capi."""
    return curva(np.array(punti, float), 6 if orti.LONTANO else n)


# ---------------------------------------------------------------- il cancello

TERRA, ALTO = 3.5, 2.5
DENTRO = 40.05  # la faccia delle assi verso il piazzale
MONTANTI = (4.55, 9.85)  # al parapetto e al muro
LARGA = dict(capo=4.712, verso=1, larga=3.382, cardine=(0.020, 0.107), apri=-93, ganci=(1.79, 3.04))
STRETTA = dict(capo=9.688, verso=-1, larga=1.582, cardine=(0.023, -0.022), apri=100, ganci=(0.47, 1.33))
SBARRA, SBARRA_Z = 3.2, 1.15


def polvere(p, colore):
    """In basso il catrame e' andato: schizzi, zoccoli, polvere d'ardesia."""
    z = p[:, 2] - TERRA
    k = np.clip(1 - z / (0.34 + 0.16 * pv.onda(p * (1, 1, 0.3), 12, 0.10)), 0, 1)[:, None] ** 0.8 * 0.72
    sole = 1 + 0.16 * sfuma(z, 1.6, 2.5)[:, None]
    return colore * sole * (1 - k) + np.array([0.80, 0.78, 0.74]) * k


def nel_mondo(anta, aperta):
    """Locale dell'anta: x dal cardine, y dal piazzale verso la cava, z da terra."""
    cx, cy = anta["cardine"]
    perno_qui = np.array([DENTRO + cy, anta["capo"] + anta["verso"] * cx])
    g = math.radians(anta["apri"]) if aperta else 0.0
    gira = np.array([(math.cos(g), -math.sin(g)), (math.sin(g), math.cos(g))])

    def posa(p):
        q = np.stack([DENTRO + p[:, 1], anta["capo"] + anta["verso"] * p[:, 0]], 1)
        return np.c_[(q - perno_qui) @ gira.T + perno_qui, TERRA + p[:, 2]]
    return posa


def bandella(c, cardine, y, z, lunga, fuori):
    """Una bandella battuta: larga al cardine, stretta verso la punta a lancia. `fuori`: il verso in cui sta la sua faccia."""
    def posa(p):
        x = p[:, 0]
        mezza = np.interp(x / lunga, [0, 1 - 0.13 / lunga, 1 - 0.10 / lunga, 1 - 0.055 / lunga, 1], [0.040, 0.023, 0.020, 0.034, 0.003])
        # dal cardine, che sta piu' in dentro o piu' in fuori, la bandella scende sul legno
        piega = (cardine[1] - y - fuori * 0.004) * (1 - sfuma(x, 0.02, 0.09))
        return np.stack([cardine[0] + x, y + (p[:, 1] if fuori > 0 else p[:, 1] - 0.008) + piega, z + (p[:, 2] / 0.08 - 0.5) * 2 * mezza], 1)
    pv.blocco(c, "ferro", (lunga, 0.008, 0.08), posa, 0.002, 0.30 if orti.LONTANO else 0.028, 0.0006, 0.0015, FERRO * 1.3)
    su_z = lambda p: p + (*cardine, z)
    pv.tornito(c, [(0.0, -0.046), (0.023, -0.046), (0.024, 0.046), (0.0, 0.046)], su_z, "ferro", FERRO, 6 if orti.LONTANO else 12)
    if orti.LONTANO:
        return
    for x in np.linspace(0.13, lunga - 0.16, max(3, round(lunga / 0.33))):
        borchia(c, (x, y + fuori * 0.008, z), (0, fuori, 0), 0.016)


def gangheri(c, anta, quote):
    """I perni piantati nel montante: restano fermi quando l'anta gira."""
    cx, cy = anta["cardine"]
    x, y = DENTRO + cy, anta["capo"] + anta["verso"] * cx
    for z in quote:
        pv.tornito(c, [(0.0, -0.085), (0.012, -0.085), (0.012, 0.075), (0.007, 0.083), (0.0, 0.084)], lambda p: p + (x, y, TERRA + z), "ferro", FERRO * 1.1, 5 if orti.LONTANO else 9)
        pv.blocco(c, "ferro", (0.022, 0.07, 0.022), (x - 0.011, y - (0.058 if anta["verso"] > 0 else 0.012), TERRA + z - 0.074), 0.004, 0.1, 0.0005, 0.001, FERRO)


def anta_di(c, anta, quote, da_fuori):
    """Un'anta nelle sue misure: assi, due traverse, la saetta che sale dal cardine, le bandelle e i ganci della sbarra."""
    larga, n = anta["larga"], round(anta["larga"] / 0.185)
    w = c.caso.uniform(0.82, 1.18, n)
    t = np.r_[0, np.cumsum(w / w.sum())] * larga
    for a, b in zip(t[:-1], t[1:]):
        alto, basso, fuori = ALTO + c.a_caso(-0.025, 0.02), 0.035 + c.a_caso(0, 0.018), c.a_caso(-0.002, 0.002)
        pv.blocco(c, "legno", (b - a - 0.003, 0.040, alto - basso), lambda p, a=a: p + (a + 0.0015, fuori, basso), 0.006, 0.5 if orti.LONTANO else 0.13, 0.001, 0.003,
                  CATRAME * c.a_caso(0.72, 1.12) * (1, c.a_caso(0.95, 1.02), c.a_caso(0.90, 1.02)), fibra=2, dentro=0.35)
    chiaro = CATRAME * 1.22
    passo = 0.6 if orti.LONTANO else 0.16
    for z in (0.36, 2.16):
        pv.blocco(c, "legno", (larga - 0.10, 0.045, 0.14), (0.055, 0.038, z - 0.07), 0.008, passo, 0.0012, 0.003, chiaro * c.a_caso(0.92, 1.05), fibra=0, dentro=0.2)
        if not orti.LONTANO:
            for a, b in zip(t[:-1], t[1:]):
                x = (a + b) / 2
                borchia(c, (x, -0.001, z + c.a_caso(-0.02, 0.02)), (0, -1, 0), 0.015)
                if da_fuori:
                    borchia(c, (x, 0.083, z + c.a_caso(-0.02, 0.02)), (0, 1, 0), 0.013)
    da, a = np.array([0.13, 0.40]), np.array([larga - 0.13, 2.12])
    d = (a - da) / np.linalg.norm(a - da)
    pv.blocco(c, "legno", (np.linalg.norm(a - da), 0.040, 0.13), lambda p: np.stack([da[0] + p[:, 0] * d[0] - (p[:, 2] - 0.065) * d[1], 0.038 + p[:, 1], da[1] + p[:, 0] * d[1] + (p[:, 2] - 0.065) * d[0]], 1),
              0.008, passo, 0.0012, 0.003, chiaro * 0.96, fibra=0, dentro=0.2)
    if not orti.LONTANO:
        for k in np.linspace(0.12, 0.88, max(3, round(larga * 1.6))):
            q = da + (a - da) * k
            borchia(c, (q[0], 0.078, q[1]), (0, 1, 0), 0.013)
    for z in quote:
        if da_fuori:
            bandella(c, anta["cardine"], 0.0, z, 0.92, -1)
        else:
            bandella(c, anta["cardine"], 0.083, z, 2.35, 1)
    for x in anta["ganci"]:  # aperti in alto: la sbarra si toglie alzandola
        for misure, dove in (((0.055, 0.009, 0.30), (0, 0.040, SBARRA_Z - 0.15)), ((0.055, 0.150, 0.010), (0, 0.040, SBARRA_Z - 0.068)), ((0.055, 0.010, 0.095), (0, 0.181, SBARRA_Z - 0.068))):
            pv.blocco(c, "ferro", misure, np.array(dove) + (x - 0.0275, 0, 0), 0.003, 0.1, 0.0008, 0.0015, FERRO * 1.25)
        if not orti.LONTANO:
            for z in (-0.115, 0.115):
                borchia(c, (x, 0.049, SBARRA_Z + z), (0, 1, 0), 0.012)


def ante(c, aperte):
    for anta, quote, da_fuori in ((LARGA, (0.36, 2.16), False), (STRETTA, (0.36, 1.26, 2.16), True)):
        posa = nel_mondo(anta, aperte)
        rovescia = anta["verso"] > 0

        def tutto():
            anta_di(c, anta, quote, da_fuori)
            if anta is LARGA:
                inizio = 0.165 if aperte else 6.20 - LARGA["capo"]
                pv.blocco(c, "legno", (SBARRA, 0.074, 0.112), lambda p: np.stack([inizio + p[:, 0], 0.103 + p[:, 1], SBARRA_Z - 0.057 + p[:, 2] - 0.006 * np.sin(p[:, 0])], 1), 0.016, 0.6 if orti.LONTANO else 0.10,
                          0.0015, 0.004, np.array([0.80, 0.62, 0.44]), fibra=0, dentro=0.15)
        ritocca(c, tutto, posa, lambda p, t: polvere(p, t), rovescia)


def montanti(c):
    for y in MONTANTI:
        z = TERRA + 2.75 + c.a_caso(-0.03, 0.03)
        ritocca(c, lambda: trave(c, (40.12, y, TERRA - 0.05), (40.12, y, z), 0.26, 0.30, CATRAME * 1.05, (0, 1, 0), "legno", spacchi=4, storta=0.003, tondo=0.022), smussa(z, (40.12, y), 0.15), polvere)
        y0, y1 = (y - 0.155, y + 0.148) if y < 7 else (y - 0.148, y + 0.149)
        for x0, x1, h in ((39.88, 40.12, 0.25), (40.12, 40.36, 0.22)):  # due pietre incavate stringono il piede
            pv.blocco(c, "pietra_licheni", (x1 - x0 - 0.004, y1 - y0, h + 0.05), (x0 + 0.002, y0, TERRA - 0.05), 0.030, 0.3 if orti.LONTANO else 0.07, 0.006, 0.010, pv.tinta_pietra(c, 0.95), dentro=0.15, muschio=0.18)
    gangheri(c, LARGA, (0.36, 2.16))
    gangheri(c, STRETTA, (0.36, 1.26, 2.16))


# ---------------------------------------------------------------- la panca

PX0, PX1, PY0, PY1, TERRAZZA = 20.0, 22.4, 18.2, 18.7, 10.5


VERNICE = np.array([1.55, 1.32, 1.05])


def vernice(c, punti, cima_z):
    """Quel che resta del verde mare di quando era una barca: scaglie sottili sul fianco, mangiate dall'alto e a chiazze."""
    n, m = 190, 8
    X, Z = np.meshgrid(np.linspace(PX0 + 0.20, PX1 - 0.20, n), np.linspace(cima_z - 0.082, cima_z - 0.022, m), indexing="ij")
    p = np.stack([X.ravel(), np.full(X.size, PY1 - 0.0025), Z.ravel()], 1)
    p[:, (0, 2)] += c.caso.uniform(-0.0038, 0.0038, (len(p), 2))
    tondo = np.clip(0.032 - (p[:, 2] - cima_z + 0.095), 0, 0.031)
    p[:, 1] -= 0.032 - np.sqrt(0.032 ** 2 - tondo ** 2)  # segue lo spigolo consumato
    i, j = (k.ravel() for k in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    f = np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], 1)
    q = p[f].mean(1)
    alto = (q[:, 2] - cima_z + 0.082) / 0.060
    resta = 0.55 - alto * 0.75 + 0.55 * pv.onda(q * (1, 0, 2), 5, 0.30) + 0.35 * pv.onda(q * (1, 0, 2), 6, 0.07) > 0
    f = f[resta]
    c.aggiungi("legno_barca", punti(p), f, p[f][:, :, (2, 0)], VERNICE)


def panca(c):
    """Una tavola di fasciame su due sassi: il mare l'ha curvata, chi si siede l'ha lucidata, davanti resta la vernice."""
    mx, my, cima_z = (PX0 + PX1) / 2, (PY0 + PY1) / 2, TERRAZZA + 0.495

    def punti(p):
        q = p.copy()
        u = (p[:, 0] - mx) / (PX1 - mx)
        capo = np.clip((np.abs(u) - 0.90) / 0.10, 0, 1)
        q[:, 1] = my + (p[:, 1] - my) * (1 - 0.24 * capo ** 3) + 0.010 * np.sin(u * 2.3 + 0.6)
        q[:, 2] -= 0.030 * (1 - u * u) - 0.004 * np.sin(u * 7)
        orlo = np.clip((np.abs(u) - 0.975) / 0.025, 0, 1) ** 2
        q[:, 2] -= (p[:, 2] - cima_z + 0.0475) * 0.38 * orlo
        seduta = sum(np.exp(-(((p[:, 0] - x) / 0.24) ** 2)) for x in (mx - 0.52, mx + 0.50)) * np.exp(-(((p[:, 1] - my) / 0.22) ** 2))
        q[:, 2] -= np.where(p[:, 2] > cima_z - 0.03, 0.006 * seduta, 0)
        return q

    def colore(p, t):
        u = np.abs(p[:, 0] - mx) / 1.2
        lucido = (1.06 - 0.16 * u ** 2 + 0.07 * pv.onda(p, 3, 0.4))[:, None]
        return t * lucido

    ritocca(c, lambda: trave(c, (PX0, my, cima_z - 0.0475), (PX1, my, cima_z - 0.0475), 0.49, 0.095, np.array([0.98, 0.76, 0.53]), materiale="legno", spacchi=1, storta=0.0, tondo=0.032, ascia=0.0012, passo=0.03), punti, colore)
    if orti.LONTANO:
        pv.blocco(c, "legno_barca", (2.2, 0.01, 0.055), lambda p: punti(p + (PX0 + 0.1, PY1 - 0.007, cima_z - 0.088)), 0.002, 0.3, 0, 0, VERNICE)
    else:
        vernice(c, punti, cima_z)
    for x, y in ((PX0 + 0.33, my - 0.12), (PX0 + 0.37, my + 0.13), (PX1 - 0.36, my - 0.13), (PX1 - 0.31, my + 0.12)):
        u = (x - mx) / 1.2
        if not orti.LONTANO:
            cavicchio(c, (x, y, cima_z - 0.030 * (1 - u * u) - 0.001), (0, 0, 1), 0.021, 0.004, np.array([0.80, 0.58, 0.38]))
    for x, lungo, mat in ((PX0 + 0.38, 0.36, "pietra_licheni"), (PX1 - 0.38, 0.42, "pietra_licheni")):
        u = (x - mx) / 1.2
        h = cima_z - 0.095 - 0.030 * (1 - u * u) - TERRAZZA + 0.012
        pv.blocco(c, mat, (lungo, 0.40, h + 0.04), lambda p: np.stack([x + (p[:, 0] - lungo / 2) * (1.10 - 0.20 * p[:, 2] / h), my + (p[:, 1] - 0.20) * (1.10 - 0.16 * p[:, 2] / h), TERRAZZA - 0.04 + p[:, 2]], 1),
                  0.045, 0.3 if orti.LONTANO else 0.055, 0.007, 0.010, pv.tinta_pietra(c, 0.95), dentro=0.12, muschio=0.22)


if __name__ == "__main__":
    modelli = Path(sys.argv[1])
    for nome, lavori, seme in [v for v in (
        ("pontile", {"Assi": assi, "Sostegni": sostegni, "Cima": cima}, 3100),
        ("cancello", {"Montanti": montanti, "AnteChiuse": lambda c: ante(c, False), "AnteAperte": lambda c: ante(c, True)}, 3200),
        ("panca", {"Panca": panca}, 3300),
    ) if v[0] in (sys.argv[2:] or v[0])]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        costruisci(lavori, seme)
        bpy.ops.export_scene.gltf(filepath=str(modelli / f"{nome}.glb"), **orti.FILE)
