"""Le tre case della terrazza, finite fuori: muri, porte, finestre, bovindo, comignolo e tetti.

    python3 case_terrazza.py USCITA.glb

Le misure vengono da `pianta.py`: se la pianta cambia, si rilancia e le case si rifanno. Sono sorelle (stessa
pietra, stesso intonaco, stesse ardesie) ma ognuna ha il suo mestiere, scritto nella sua SCHEDA qui sotto:
Casa 1, alta e stretta, magazzino di pietra sotto e bovindo di legno sopra; Casa 2, quella che si visita, quasi
tutta intonaco, con il comignolo sul focolare; Casa 3, bassa, di pietra, con una tettoia sulla porta.

Ogni parete si disegna nelle sue misure locali: x lungo il muro, y dentro il muro (0 = faccia), z dal pavimento.
Dentro Casa 2 c'è la stanza vera (casa_pescatori.py): qui si fa solo il fuori, fino a 16 cm nel muro.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pianta  # noqa: E402
import danni  # noqa: E402
from pezzi_veri import (BRUNO, GRIGIO, VERDE, Cantiere, anello, arco, assito, blocco, corsi, cuscino, filo, finestra,  # noqa: E402
                        intonacata, muro, scatola, tinta_pietra, trave)

LARGA, ALTA = 1.2, 2.2  # la porta, come nella pianta
CANNA = (19.725, 31.26)  # dove il comignolo di Casa 2 esce dal tetto
MURO = 0.5  # spessore dei muri intorno alla stanza
SPORTO = 0.4  # gronda della pianta: dà la pendenza del tetto
PIETRA, CALCE = 0.045, 0.03  # quanto le facce finite escono dal grigio: la malta, 35 mm più dentro, lo copre ancora
FERRO = np.array([0.17, 0.155, 0.15])
SCALPORE = 0.02  # quanto spalle e architrave entrano nel vano aperto, per coprire il grigio

# finestre: (parete, mezzeria, larghezza, davanzale, altezza, tipo, ante aperte). Tipi: persiane, grata, luce
# sporti: gronda verso ovest, est, davanti, dietro; più corti dove due tetti si sfiorano sul vicolo di 60 cm
SCHEDE = {
    "Casa 1": dict(zoccolo=3.25, cantonali=3.25, porta="arco", sporti=(0.4, 0.2, 0.4, 0.3), libera="ovest", dietro=6.2,
                   bovindo=dict(centro=2.5, largo=2.6, fuori=0.75, basso=3.62, alto=6.0, colmo=6.6),
                   finestre=[("davanti", 0.92, 0.46, 1.25, 0.62, "grata", None), ("davanti", 2.5, 0.8, 7.1, 0.9, "persiane", (0.96, 1.0)),
                             ("ovest", 2.9, 0.85, 4.35, 0.95, "persiane", (1.0, 0.42)), ("ovest", 3.3, 0.42, 1.7, 0.6, "grata", None)],
                   corda=4.12),
    "Casa 2": dict(zoccolo=0.95, cantonali=3.05, porta="aperta", sporti=(0.3, 0.4, 0.4, 0.4), trave=3.12, comignolo=1.75,
                   finestre=[("davanti", 1.70, 1.60, 0.85, 1.35, "vera", None), ("davanti", 5.60, 1.40, 1.0, 1.20, "vera", None),
                             ("davanti", 1.95, 0.85, 4.15, 0.95, "persiane", (0.95, 1.0)), ("davanti", 5.45, 0.85, 4.15, 0.95, "persiane", (1.0, 0.9))]),
    # la finestra bassa a levante sta scostata dallo spigolo, con l'anta di destra socchiusa: oltre c'è il cantonale
    "Casa 3": dict(zoccolo=2.95, cantonali=2.95, porta="verde", sporti=(0.3, 0.19, 0.4, 0.4), tettoia=dict(largo=1.95, fuori=0.8, basso=2.68, alto=3.1),
                   est_da=3.9,
                   finestre=[("davanti", 0.92, 0.5, 1.2, 0.66, "grata", None), ("davanti", 3.8, 0.62, 1.15, 0.85, "persiane", (0.42, 0.55)),
                             ("davanti", 0.95, 0.55, 3.42, 0.62, "persiane", (1.0, 0.97))]),
}


class Casa:
    """Una casa della pianta con le sue quattro pareti e il suo tetto."""

    def __init__(self, nome):
        self.nome = nome
        self.x0, self.x1, self.y0, self.y1, self.z, self.gronda, self.colmo, self.asse = pianta.EDIFICI[nome]
        self.scheda = SCHEDE[nome]
        self.largo, self.fondo = self.x1 - self.x0, self.y1 - self.y0
        self.visitata = nome in pianta.INTERNI
        ovest, est, davanti, dietro = self.scheda["sporti"]
        if self.asse == "x":  # u corre lungo il colmo, v attraverso
            self.lungo, self.traverso, self.capi, self.gronde = self.largo, self.fondo, (ovest, est), (davanti, dietro)
        else:
            self.lungo, self.traverso, self.capi, self.gronde = self.fondo, self.largo, (davanti, dietro), (est, ovest)
        self.pendenza = (self.colmo - self.gronda) / (self.traverso / 2 + SPORTO)
        self.alto_gronda = self.gronda - self.z + SPORTO * self.pendenza - 0.02  # dove il muro tocca il tetto
        self.alto_colmo = self.colmo - self.z - 0.05

    def parete(self, quale, esce=0.0):
        x0, x1, y0, y1, z = self.x0, self.x1, self.y0, self.y1, self.z
        return {
            "davanti": lambda p: p + (x0, y0 - esce, z),
            "dietro": lambda p: np.stack([x1 - p[:, 0], y1 + esce - p[:, 1], z + p[:, 2]], 1),
            "est": lambda p: np.stack([x1 + esce - p[:, 1], y0 + p[:, 0], z + p[:, 2]], 1),
            "ovest": lambda p: np.stack([x0 - esce + p[:, 1], y1 - p[:, 0], z + p[:, 2]], 1),
        }[quale]

    def misura(self, quale):
        return self.largo if quale in ("davanti", "dietro") else self.fondo

    def a_punta(self, quale):
        return (quale in ("davanti", "dietro")) == (self.asse == "y")

    def tetto(self, p):
        """Da (u, v, z) al mondo."""
        if self.asse == "x":
            return p + (self.x0, self.y0, 0)
        return np.stack([self.x1 - p[:, 1], self.y0 + p[:, 0], p[:, 2]], 1)

    def quota(self, v):
        """Altezza assoluta della falda a distanza v dalla faccia del muro di gronda (negativa = fuori)."""
        return self.colmo - (self.traverso / 2 - v) * self.pendenza

    def finestre(self, quale):
        return [f[1:] for f in self.scheda["finestre"] if f[0] == quale]


def umido(z):
    return 0.42 * math.exp(-z / 0.4) + 0.07


def sporco(z):
    return 1 - 0.32 * max(0.0, 1 - z / 0.7)


# ---------------------------------------------------------------- pezzi che servono solo qui

def muro_bucato(c, largo, alto, posa, buchi=(), corso=(0.20, 0.36), **altro):
    """Come `muro`, ma con porte e finestre: i corsi si fermano sui bordi dei buchi (a, b, sotto, sopra)."""
    quote = sorted({0.0, alto, *[min(max(q, 0), alto) for b in buchi for q in b[2:]]})
    for giu, su in zip(quote, quote[1:]):
        t = corsi(c, su - giu, *corso) + giu
        for z0, z1 in zip(t, t[1:]):
            x, liberi = 0.0, []
            for a, b, sotto, sopra in sorted(buchi):
                if sotto < (z0 + z1) / 2 < sopra:
                    liberi.append((x, a))
                    x = b
            for a, b in liberi + [(x, largo)]:
                if b - a > 0.06:
                    h, dentro = z1 - z0, []

                    def porta(p, a=a, z0=z0, dentro=dentro):
                        if not danni.SONDA:  # il posto che la pietra avrà fra le parti, e i punti che la malta nasconde
                            dentro.append((len(c.parti["pietra"]), (p[:, 1] > 0.05) & (not danni.INTERA)))
                        return posa(p + (a, 0, z0))

                    muro(c, b - a, h, porta, corso=(h, h + 1e-6), sporco=0,
                         tono=lambda z, z0=z0: sporco(z0 + z), muschio=lambda z, z0=z0: umido(z0 + z), **altro)
                    for i, sepolti in dentro:  # quello che sta dietro la malta non lo vede nessuno
                        p, f, u, t_, l = c.parti["pietra"][i]
                        vivi = ~sepolti[f].all(1)
                        c.parti["pietra"][i] = (p, f[vivi], u[vivi], t_, l)
                        c.facce -= int((~vivi).sum())


def falda_leggera(c, u0, u1, gronda, colmo, posa, esposta=0.29, pezzo=(0.26, 0.52), spesso=0.026, alza=0.034):
    """Le ardesie della loggia con un ottavo dei triangoli: si vedono da lontano o dall'alto. Colonne e file come `falda`.

    `alza`: quanto il bordo basso sta sollevato; con 0.048 nessuna ardesia finisce a filo di quella sotto.
    """
    g, k = np.asarray(gronda, float), np.asarray(colmo, float)
    lungo = np.linalg.norm(k - g)
    su = (k - g) / lungo
    fuori = np.array([-su[1], su[0]])
    facce = [[r * 3 + i, r * 3 + i + 1, r * 3 + i + 4, r * 3 + i + 3] for r in range(2) for i in range(2)]
    fianchi = [[3, 0, 9, 6], [2, 5, 8, 10]]
    for i in range(int(math.ceil((lungo + 0.05) / esposta))):
        s = -0.05 + i * esposta
        u = u0 - c.a_caso(0, 0.3)
        while u < u1:
            w = c.a_caso(*pezzo)
            a, b = max(u, u0 + c.a_caso(-0.02, 0.02)), min(u + w, u1 + c.a_caso(-0.02, 0.02))
            u += w
            if b - a < 0.07:
                continue
            h, w = min(esposta * 1.9, lungo - s + 0.02), b - a - 0.007
            grosso = spesso * c.a_caso(0.75, 1.4)
            p = np.array([(x, y + (c.a_caso(-0.010, 0.014) if r < 2 else 0) * (x == w / 2), z) for r, (y, z) in
                          enumerate(((0, 0), (0.005, grosso), (h, grosso))) for x in (0, w / 2, w)]
                         + [(0, h, 0), (w, h, 0)])
            q = p.copy()
            q[:, 1] += s + c.a_caso(-0.014, 0.034) + (p[:, 0] - w / 2) * c.a_caso(-0.035, 0.035)
            q[:, 2] += alza * (1 - p[:, 1] / h) + c.a_caso(0, 0.010) + (p[:, 0] / w - 0.5) * c.a_caso(-0.007, 0.007)
            yz = g + q[:, 1:2] * su + q[:, 2:] * fuori
            tinta = c.a_caso(0.62, 1.2) * np.array([c.a_caso(0.94, 1.08), 1, c.a_caso(0.92, 1.06)])
            if c.caso.random() < 0.10 + 0.28 * math.exp(-max(s, 0) / 0.5):  # licheni gialli, di più in gronda dove l'acqua si ferma
                tinta = tinta * (1.32, 1.12, 0.62)
            tutte = np.array(facce + fianchi)
            uv = p[tutte][:, :, :2] + p[tutte][:, :, 2:]
            c.aggiungi("ardesia", posa(np.stack([a + p[:, 0], yz[:, 0], yz[:, 1]], 1)), tutte, uv + c.caso.random(2) * 2, tinta, False)


def bandella(c, posa, x0, x1, z, y=0.0):
    """Cerniera di ferro lunga, con la punta e i chiodi. y: la faccia delle assi."""
    verso, lungo = (1 if x1 > x0 else -1), abs(x1 - x0)

    def porta(p):
        t = p[:, 0] / lungo
        x = p[:, 0] if verso > 0 else lungo - p[:, 0]
        largo = 1 - 0.45 * (t if verso > 0 else 1 - t)
        return posa(np.stack([min(x0, x1) + p[:, 0], y - 0.010 + p[:, 1], z + (p[:, 2] - 0.026) * largo], 1)) if len(x) else p

    blocco(c, "ferro", (lungo, 0.014, 0.052), porta, 0.004, 0.3, 0, 0, FERRO, senza=((1, 1),))
    for t in (0.12, 0.36, 0.62, 0.88):
        x = x0 + (x1 - x0) * t
        blocco(c, "ferro", (0.022, 0.012, 0.022), lambda p, x=x: posa(p + (x - 0.011, y - 0.020, z - 0.011)), 0.006, 9, 0, 0, FERRO * 1.2, senza=((1, 1),))


def telaio(c, posa, larga, alta, y=0.0, grosso=0.08, colore=GRIGIO, buio=0.10):
    """Quattro legni e il buio dietro. Locale: x dalla mezzeria, z dal davanzale."""
    m = larga / 2
    P = lambda *q: posa(np.array([q], float))[0]
    fuori = P(0, -1, 0) - P(0, 0, 0)
    q = np.array([(-m, y + buio, 0), (m, y + buio, 0), (m, y + buio, alta), (-m, y + buio, alta)], float)
    c.aggiungi("stanza_finta", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], (0.035, 0.03, 0.028), False)
    for s in (-1, 1):
        trave(c, P(s * (m - grosso / 2), y + 0.03, 0), P(s * (m - grosso / 2), y + 0.03, alta), grosso, grosso * 1.2, colore, su=fuori, passo=0.6)
    for h in (grosso / 2, alta - grosso / 2):
        trave(c, P(-m, y + 0.025, h), P(m, y + 0.025, h), grosso * 1.2, grosso, colore, passo=0.6)


def grata(c, posa, larga, alta, fondo):
    """Finestrella di pietra con le sbarre: magazzini e stanze da non lasciare aperte. `fondo`: quanto è incassata."""
    telaio(c, posa, larga, alta, fondo * 0.45, 0.07, GRIGIO * 0.85, buio=fondo * 0.55)
    m = larga / 2 - 0.05
    for x in np.linspace(-m, m, 5)[1:-1]:
        filo(c, posa(np.array([(x, 0.02, 0.03), (x, 0.02, alta - 0.03)])), 0.010, "ferro", FERRO)
    for h in np.linspace(0, alta, 5)[1:-1]:
        filo(c, posa(np.array([(-m - 0.03, 0.005, h), (m + 0.03, 0.005, h)])), 0.009, "ferro", FERRO)
    cornice(c, posa, larga, alta, fondo)


def cornice(c, posa, larga, alta, fondo=0.2, spalle=True):
    """Davanzale, architrave e spalle di pietra intorno a un buco."""
    m = larga / 2
    pezzi = [(-m - 0.17, 0.09, larga + 0.34, -0.15, 0.15), (-m - 0.20, 0.045, larga + 0.40, alta, 0.25)]
    if spalle:
        taglio = alta * c.a_caso(0.4, 0.6)
        for s in (-1, 1):
            for (h0, h1), w in zip(((0, taglio), (taglio, alta)), c.caso.permutation([0.15, 0.24])):
                pezzi.append((-m - w if s < 0 else m, 0.035, w, h0, h1 - h0))
    for x, esce, w, h0, h in pezzi:
        blocco(c, "pietra", (w - 0.008, fondo + esce, h - 0.010), lambda p, x=x, e=esce, h0=h0: posa(p + (x + 0.004, -e, h0 + 0.005)),
               0.022, 0.2, 0.004, 0.010, tinta_pietra(c, 1.0), dentro=0.3, muschio=0.16 * c.a_caso(0, 1), senza=((1, 1),))


def schiacciata(posa):
    """Per i muri che restano pieni dietro: la finestra intera in pochi centimetri, tutta davanti alla faccia."""
    return lambda p: posa(np.stack([p[:, 0], np.where(p[:, 1] > 0, p[:, 1] * 0.12, p[:, 1]), p[:, 2]], 1))


def malta(c, posa, punti):
    """Un rettangolo di malta dietro le pietre: nelle giunte non deve vedersi il grigio."""
    q = np.array(punti, float)
    lungo, alto = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1])
    uv = [[(0, 0), (lungo, 0), (lungo, alto), (0, alto)]]
    c.aggiungi("pietra", posa(q), [[0, 1, 2, 3]], uv, (0.42, 0.39, 0.34), False)


def cantonali(c, casa, alto):
    """Le pietre grosse degli spigoli, una lunga e una corta: tengono insieme i due muri."""
    e = 0.012
    for quale, a, b in (("davanti", -e, 0.4), ("davanti", casa.largo - 0.4, casa.largo + e), ("ovest", casa.fondo - 0.4, casa.fondo + e), ("est", -e, 0.4)):
        malta(c, casa.parete(quale, e), [(a, 0, 0), (b, 0, 0), (b, 0, alto), (a, 0, alto)])
    for lato, corto_ in ((0, False), (1, True)):
        lungo = bool(lato)
        t = corsi(c, alto, 0.27, 0.42)
        for z0, z1 in zip(t, t[1:]):
            w, d = (c.a_caso(0.46, 0.60), 0.32) if lungo else (c.a_caso(0.27, 0.34), 0.55)
            lungo = not lungo
            esce = PIETRA + 0.022 + c.a_caso(0, 0.014)
            x = casa.x0 - esce if lato == 0 else casa.x1 + esce - w
            blocco(c, "pietra", (w, d, z1 - z0 - 0.012), (x, casa.y0 - esce, casa.z + z0 + 0.006), 0.035, 0.2, 0.005, 0.014,
                   tinta_pietra(c, 1.03) * sporco((z0 + z1) / 2), dentro=0.35, muschio=umido(z0) * c.a_caso(0, 1),
                   senza=((1, 1), (0, 1 - lato)))


# ---------------------------------------------------------------- pareti

def buco(finestra_):
    centro, larga, sotto, alta, tipo, _ = finestra_
    m = larga / 2 + (0.0 if tipo in ("grata", "vera") else 0.03)
    return centro - m, centro + m, sotto, sotto + alta


def parete(c, casa, quale, zoccolo, da=0.0, passo=0.26, passo_calce=0.3):
    """Pietra fino a `zoccolo`, poi intonaco fino al tetto, con i buchi delle finestre e della porta."""
    s = casa.scheda
    largo, punta = casa.misura(quale), casa.a_punta(quale)
    buchi = [buco(f) for f in casa.finestre(quale)]
    if quale == "davanti":
        buchi.append(((largo - LARGA) / 2, (largo + LARGA) / 2, 0.0, ALTA))
    if zoccolo:
        muro_bucato(c, largo, zoccolo, casa.parete(quale, PIETRA), [b for b in buchi if b[2] < zoccolo], passo=passo,
                    pezzo=(0.20, 0.62), storto=0.018, spesso=0.2, tondo=0.035)
    basso, cima = max(zoccolo, da), casa.alto_gronda
    posa = casa.parete(quale, CALCE)

    def tono(x, z):
        tetto = casa.alto_colmo - abs(x - largo / 2) * casa.pendenza if punta else cima
        t = 1 - 0.20 * math.exp(-(z - basso) / 0.2) - 0.30 * math.exp(-max(tetto - z, 0) / 0.24)
        for a, b, sotto, _ in buchi:
            if a - 0.1 < x < b + 0.1 and z < sotto:
                t -= 0.13 * math.exp(-(sotto - z) / 0.5)
        return t

    intonacata(c, -CALCE, largo + CALCE, basso, cima, posa, [b for b in buchi if b[3] > basso], tono=tono, passo=passo_calce)
    if punta:
        intonacata(c, -CALCE, largo + CALCE, cima, casa.alto_colmo, posa, cima=lambda x: casa.alto_colmo - abs(x - largo / 2) * casa.pendenza + 1e-4,
                   tono=tono, passo=passo_calce)


def aperture(c, casa):
    for quale, centro, larga, sotto, alta, tipo, ante in casa.scheda["finestre"]:
        di_pietra = sotto < casa.scheda["zoccolo"]
        base = casa.parete(quale, PIETRA if di_pietra else CALCE)
        posa = lambda p, base=base, centro=centro, sotto=sotto: base(p + (centro, 0, sotto))
        if tipo == "vera":  # vuota fin dentro la stanza: spalle, architrave e scuri li mette casa_pescatori.py
            cornice(c, posa, larga, alta, 0.16)
            continue
        if tipo == "grata":
            grata(c, posa, larga, alta, 0.18)
            continue
        finestra(c, larga - 0.06, alta, schiacciata(posa) if casa.visitata else posa, ante)
        if di_pietra:  # sotto e sopra il legno, la pietra che porta il muro
            for x, h0, w, h in ((-larga / 2 - 0.22, alta + 0.10, larga + 0.44, 0.24), (-larga / 2 - 0.16, -0.20, larga + 0.32, 0.13)):
                blocco(c, "pietra", (w, 0.2, h), lambda p, x=x, h0=h0: posa(p + (x, -0.035, h0)), 0.025, 0.2, 0.004, 0.012,
                       tinta_pietra(c, 1.0), dentro=0.3, senza=((1, 1),))


# ---------------------------------------------------------------- porte

def spalle(c, posa, alto, fondo, entra=0.0):
    """Le pietre ai lati della porta, una lunga e una corta. x dalla mezzeria."""
    m = LARGA / 2 - entra
    for s in (-1, 1):
        x = s * (m + 0.012)
        y0, y1 = (0.0, fondo) if s > 0 else (fondo, 0.0)
        malta(c, posa, [(x, y1, 0), (x, y0, 0), (x, y0, alto), (x, y1, alto)])
        t = corsi(c, alto, 0.30, 0.48)
        lunga = s > 0
        for z0, z1 in zip(t, t[1:]):
            w = c.a_caso(0.38, 0.47) if lunga else c.a_caso(0.23, 0.29)
            lunga = not lunga
            blocco(c, "pietra", (w, fondo + 0.04, z1 - z0 - 0.012), lambda p, s=s, w=w, z0=z0: posa(p + (-m - w if s < 0 else m, -0.04, z0 + 0.006)),
                   0.028, 0.18, 0.004, 0.010, tinta_pietra(c, 1.04) * sporco((z0 + z1) / 2), dentro=0.35, muschio=umido(z0) * c.a_caso(0, 1),
                   senza=((0, 0 if s < 0 else 1),))


def soglia(c, posa, fondo):
    """La pietra consumata nel mezzo: si passa sempre lì."""
    def consuma(p):
        q = p + (-0.78, -0.20, -0.10)
        q[:, 2] -= np.where(p[:, 2] > 0.06, 0.014 * np.exp(-(q[:, 0] / 0.33) ** 2), 0)
        return posa(q)

    blocco(c, "pietra", (1.56, 0.20 + fondo, 0.128), consuma, 0.02, 0.13, 0.002, 0.004, tinta_pietra(c, 1.0) * 0.95, dentro=0.2, muschio=0.12,
           senza=((2, 0),))


def anta(c, posa, colore, y, cardini=1, obliqua=False):
    """La porta chiusa: assi, bandelle, anello con la sua piastra. y: quanto è incassata."""
    q = np.array([(-0.7, y + 0.045, 0), (0.7, y + 0.045, 0), (0.7, y + 0.045, ALTA + 0.1), (-0.7, y + 0.045, ALTA + 0.1)], float)
    c.aggiungi("legno", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], (0.05, 0.045, 0.04), False)  # il buio fra le assi
    assito(c, LARGA + 0.06, ALTA + 0.02, lambda p: posa(p + (-LARGA / 2 - 0.03, y, 0.03)), 0.05, colore=colore, asse=(0.15, 0.23))
    m = LARGA / 2
    if obliqua:  # traverse e saetta, come le ante grandi del porto
        for h in (0.22, 1.72):
            trave(c, *posa(np.array([(-m, y - 0.015, h), (m, y - 0.015, h)], float)), 0.035, 0.14, colore * 0.85, tondo=0.008)
        trave(c, *posa(np.array([(-m * 0.86, y - 0.013, 0.30), (m * 0.80, y - 0.013, 1.64)], float)), 0.032, 0.12, colore * 0.9, tondo=0.008)
    for h in (0.22, 1.72):
        bandella(c, posa, cardini * m, -cardini * m * 0.62, h, y - (0.033 if obliqua else 0.0))
    x = -cardini * (m - 0.17)
    blocco(c, "ferro", (0.11, 0.014, 0.13), lambda p: posa(p + (x - 0.055, y - 0.012, 1.02)), 0.006, 0.05, 0, 0, FERRO)
    anello(c, np.array([x, y - 0.026, 1.02]), 0.062, 0.009, posa, colore=FERRO * 1.2)
    blocco(c, "ferro", (0.03, 0.035, 0.035), lambda p: posa(p + (x - 0.015, y - 0.042, 1.065)), 0.006, 0.3, 0, 0, FERRO)


def porta(c, casa):
    tipo = casa.scheda["porta"]
    base = casa.parete("davanti", PIETRA)
    posa = lambda p: base(p + (casa.largo / 2, 0, 0))
    if tipo == "aperta":  # il vano è libero e l'anta grigia resta contro il muro, dentro
        fondo = PIETRA + MURO - 0.01
        soglia(c, posa, fondo)
        spalle(c, posa, ALTA - 0.02, PIETRA + MURO - pianta.SPALLA_CASA, SCALPORE)  # più dentro ci sono le pietre della stanza
        for y, w in ((0.10, 0.28), (0.385, 0.27)):  # due travi affiancate portano il muro sopra la porta
            esce = 0.42 if y < 0.2 else 0.18
            a, b = posa(np.array([(-LARGA / 2 - esce, y, ALTA + 0.12), (LARGA / 2 + esce, y, ALTA + 0.12)]))
            trave(c, a, b, w + 0.02, 0.28, GRIGIO * 0.85, tondo=0.022, storta=0.01)
        return
    soglia(c, posa, 0.2)
    if tipo == "arco":
        imposta = ALTA - 0.36
        spalle(c, posa, imposta, 0.3)
        arco(c, LARGA, imposta, ALTA - imposta, 0.3, posa, conci=7, alto=0.34, sporge=0.05, muschio=0.08)
        anta(c, posa, GRIGIO * 1.0, 0.13, obliqua=False)
    else:
        spalle(c, posa, ALTA, 0.3)
        blocco(c, "pietra", (LARGA + 0.72, 0.34, 0.30), lambda p: posa(p + (-LARGA / 2 - 0.36, -0.045, ALTA)), 0.03, 0.2, 0.005, 0.014,
               tinta_pietra(c, 1.0), dentro=0.3, senza=((1, 1),))
        anta(c, posa, VERDE * 0.92, 0.12, cardini=-1)


# ---------------------------------------------------------------- legni, bovindo, tettoia, comignolo

def legni(c, casa):
    """Trave fra pietra e intonaco, montanti d'angolo e, nelle punte, il monaco: quello che si vede dell'ossatura."""
    s = casa.scheda
    h = s.get("trave", s["zoccolo"] + 0.10)
    libere = ["davanti"] + ([s["libera"]] if "libera" in s else [])
    for quale in libere:
        largo, posa = casa.misura(quale), casa.parete(quale, CALCE)
        P = lambda *q: posa(np.array([q], float))[0]
        fuori = P(0, -1, 0) - P(0, 0, 0)
        trave(c, P(-0.06, 0.03, h), P(largo + 0.06, 0.03, h), 0.22, 0.22, GRIGIO * 0.86, tondo=0.02, passo=0.4, storta=0.009)
        if quale == "davanti" and "trave" in s:  # teste delle travi del solaio
            for x in np.arange(0.5, largo - 0.2, (largo - 1.0) / 4 - 1e-6):
                trave(c, P(x, -0.20, h - 0.20), P(x, 0.1, h - 0.20), 0.17, 0.18, GRIGIO * 0.8, tondo=0.02)
        cima = casa.alto_gronda - 0.03
        for x in (0.10, largo - 0.10):
            trave(c, P(x, 0.05, h + 0.1), P(x, 0.05, cima), 0.2, 0.2, GRIGIO * 0.8, su=fuori, tondo=0.018)
        if casa.a_punta(quale):
            trave(c, P(0.1, 0.05, cima - 0.02), P(largo - 0.1, 0.05, cima - 0.02), 0.17, 0.18, GRIGIO * 0.82)
            trave(c, P(largo / 2, 0.05, cima), P(largo / 2, 0.05, casa.alto_colmo - 0.05), 0.17, 0.17, GRIGIO * 0.8, su=fuori)
    for quale in ("est", "ovest"):  # punte sul vicolo e sulla scala: solo i legni che si vedono dall'alto
        if casa.a_punta(quale):
            largo, posa = casa.misura(quale), casa.parete(quale, CALCE)
            P = lambda *q: posa(np.array([q], float))[0]
            fuori, cima = P(0, -1, 0) - P(0, 0, 0), casa.alto_gronda - 0.05
            trave(c, P(0.0, 0.05, cima), P(largo, 0.05, cima), 0.15, 0.18, GRIGIO * 0.82, passo=0.6)
            trave(c, P(largo / 2, 0.05, cima), P(largo / 2, 0.05, casa.alto_colmo - 0.05), 0.16, 0.16, GRIGIO * 0.8, su=fuori)
            x = 0.10 if quale == "est" else largo - 0.10
            trave(c, P(x, 0.05, max(h, s.get("est_da", 0))), P(x, 0.05, cima), 0.18, 0.18, GRIGIO * 0.8, su=fuori)


def falda_piccola(c, posa, x0, x1, fuori, basso, alto):
    """Un tettuccio appoggiato al muro: ardesie, tavolato sotto e mantovane."""
    falda_leggera(c, x0, x1, (-fuori, basso + 0.012), (0.03, alto + 0.012), posa, esposta=0.24, pezzo=(0.22, 0.40))
    q = np.array([(x0, -fuori, basso), (x1, -fuori, basso), (x1, 0.03, alto), (x0, 0.03, alto)])
    c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], np.array([[(0, 0), (0, x1 - x0), (0.9, x1 - x0), (0.9, 0)]]), GRIGIO * 0.6, False)
    for x in (x0 + 0.02, x1 - 0.02):
        trave(c, *posa(np.array([(x, -fuori - 0.01, basso - 0.01), (x, 0.0, alto - 0.01)])), 0.04, 0.13, GRIGIO * 0.78, tondo=0.008)
    trave(c, *posa(np.array([(x0, -fuori - 0.005, basso - 0.03), (x1, -fuori - 0.005, basso - 0.03)])), 0.05, 0.11, GRIGIO * 0.75)


def bovindo(c, casa):
    b = casa.scheda["bovindo"]
    base = casa.parete("davanti", CALCE)
    posa = lambda p: base(p + (b["centro"], 0, 0))
    m, f, giu, su = b["largo"] / 2, b["fuori"], b["basso"], b["alto"]
    P = lambda *q: posa(np.array([q], float))[0]
    fuori = P(0, -1, 0) - P(0, 0, 0)
    for x in (-m + 0.14, 0.0, m - 0.14):  # mensole: trave, puntone e appoggio a muro
        trave(c, P(x, 0.1, giu - 0.10), P(x, -f - 0.13, giu - 0.10), 0.18, 0.20, GRIGIO * 0.8, tondo=0.02)
        trave(c, P(x, -0.05, giu - 0.86), P(x, -0.05, giu - 0.19), 0.15, 0.12, GRIGIO * 0.8, su=fuori, tondo=0.02)
        trave(c, P(x, -0.06, giu - 0.74), P(x, -f + 0.12, giu - 0.17), 0.13, 0.14, GRIGIO * 0.85, tondo=0.02)
    for h, alto in ((giu + 0.09, 0.20), (su - 0.08, 0.16)):  # corree sotto e sopra
        trave(c, P(-m - 0.07, -f + 0.06, h), P(m + 0.07, -f + 0.06, h), 0.20, alto, GRIGIO * 0.86, tondo=0.02)
        for s in (-1, 1):
            trave(c, P(s * (m - 0.07), -f + 0.1, h), P(s * (m - 0.07), 0.05, h), 0.19, alto, GRIGIO * 0.84, tondo=0.02)
    for s in (-1, 1):
        trave(c, P(s * (m - 0.08), -f + 0.08, giu + 0.18), P(s * (m - 0.08), -f + 0.08, su - 0.14), 0.17, 0.17, GRIGIO * 0.8, su=fuori, tondo=0.02)
    q = np.array([(-m, -f, giu), (m, -f, giu), (m, 0, giu), (-m, 0, giu)], float)  # il pavimento visto da sotto
    c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], q[None][:, ::-1, [1, 0]], GRIGIO * 0.6, False)
    larga, sotto, alta = 1.1, giu + 0.92, 1.02
    v = larga / 2 + 0.07
    colore = GRIGIO * 0.98 + BRUNO * 0.10
    da, a = giu + 0.18, su - 0.15
    tavole = lambda x0, x1, z0, z1: assito(c, x1 - x0, z1 - z0, lambda p: posa(p + (x0, -f + 0.05, z0)), 0.03, colore=colore, asse=(0.15, 0.24))
    tavole(-m + 0.15, m - 0.15, da, sotto - 0.05)
    tavole(-m + 0.15, m - 0.15, sotto + alta + 0.05, a)
    tavole(-m + 0.15, -v, sotto - 0.05, sotto + alta + 0.05)
    tavole(v, m - 0.15, sotto - 0.05, sotto + alta + 0.05)
    finestra(c, larga, alta, lambda p: posa(p + (0, -f + 0.04, sotto)), (0.97, 0.93))
    for s in (-1, 1):  # i due fianchi, con una luce stretta per guardare lungo la terrazza
        lato = (lambda p: posa(np.stack([m - 0.05 - p[:, 1], -f + 0.16 + p[:, 0], p[:, 2]], 1))) if s > 0 else \
               (lambda p: posa(np.stack([-m + 0.05 + p[:, 1], 0.0 - p[:, 0], p[:, 2]], 1)))
        assito(c, f - 0.16, a - da, lambda p: lato(p + (0, 0, da)), 0.03, colore=colore, asse=(0.14, 0.2))
        telaio(c, lambda p: lato(p + ((f - 0.16) / 2, 0, sotto)), 0.36, alta, y=-0.045, grosso=0.06, buio=0.035)
        r = np.array([(s * (m - 0.05), -f, su - 0.02), (s * (m - 0.05), 0, su - 0.02), (s * (m - 0.05), 0, b["colmo"] - 0.02)], float)
        c.aggiungi("legno", posa(r), [[0, 1, 2] if s > 0 else [2, 1, 0]], r[None][:, :, 1:], colore * 0.8, False)
    falda_piccola(c, posa, -m - 0.14, m + 0.14, f + 0.18, su - 0.06, b["colmo"])


def tettoia(c, casa):
    """Sulla porta di Casa 3: chi apre con le mani piene resta all'asciutto."""
    t = casa.scheda["tettoia"]
    base = casa.parete("davanti", CALCE)
    posa = lambda p: base(p + (casa.largo / 2, 0, 0))
    m = t["largo"] / 2
    P = lambda *q: posa(np.array([q], float))[0]
    fuori = P(0, -1, 0) - P(0, 0, 0)
    for x in (-m + 0.12, m - 0.12):
        trave(c, P(x, -0.03, t["basso"] - 0.62), P(x, -0.03, t["alto"] - 0.08), 0.13, 0.11, GRIGIO * 0.8, su=fuori, tondo=0.016)
        trave(c, P(x, 0.0, t["basso"] - 0.03), P(x, -t["fuori"] + 0.04, t["basso"] - 0.03), 0.12, 0.13, GRIGIO * 0.82, tondo=0.016)
        trave(c, P(x, -0.05, t["basso"] - 0.50), P(x, -t["fuori"] + 0.24, t["basso"] - 0.07), 0.10, 0.11, GRIGIO * 0.86, tondo=0.016)
    falda_piccola(c, posa, -m, m, t["fuori"], t["basso"] + 0.06, t["alto"])


def comignolo(c, casa):
    """Di pietra, a cavallo del colmo, sopra il focolare della stanza: la canna piega nel muro di fondo."""
    x, y = CANNA
    w, d = 0.92, 0.80
    da, a = casa.colmo - (abs(y - (casa.y0 + casa.y1) / 2) + d / 2) * casa.pendenza - 0.12, casa.colmo + casa.scheda["comignolo"]
    t = corsi(c, a - da, 0.20, 0.30) + da
    pietra = lambda p0, m, **k: blocco(c, "pietra", m, p0, 0.03, 0.3, 0.005, 0.014, tinta_pietra(c, 1.02), dentro=0.35, muschio=0.10 * c.a_caso(0, 1), **k)
    for i, (z0, z1) in enumerate(zip(t, t[1:])):  # ogni corso copre le giunte di quello sotto
        s = 0.05 if i == 0 or z1 == t[-1] else 0.0
        g = c.a_caso(0.30, 0.42) if i % 2 else c.a_caso(0.52, 0.64)
        for dy, verso in ((-d / 2 - s, 1), (0.0, 0)):
            taglio = w * (g if dy < 0 else 1 - g)
            for ax, bx, lato in ((-w / 2 - s, -w / 2 + taglio, 1), (-w / 2 + taglio, w / 2 + s, 0)):
                pietra((x + ax + 0.004, y + dy + 0.004, z0 + 0.005), (bx - ax - 0.008, d / 2 + s - 0.008, z1 - z0 - 0.010), senza=((1, verso), (0, lato)))
    for sx in (-1, 1):  # quattro piedi e una lastra: il fumo esce di lato e la pioggia non entra
        for sy in (-1, 1):
            pietra((x + sx * (w / 2 - 0.12) - 0.11, y + sy * (d / 2 - 0.12) - 0.11, a - 0.01), (0.22, 0.22, 0.24))
    blocco(c, "pietra", (w - 0.2, d - 0.2, 0.03), (x - w / 2 + 0.1, y - d / 2 + 0.1, a - 0.01), 0.01, 0.5, 0, 0, (0.07, 0.065, 0.06))
    pietra((x - w / 2 - 0.09, y - d / 2 - 0.09, a + 0.23), (w + 0.18, d + 0.18, 0.11))


def corda(c, casa):
    """Una cima raccolta a un piolo, accanto alla porta."""
    base = casa.parete("davanti", PIETRA)
    posa = lambda p: base(p + (casa.scheda["corda"], -0.02, 1.62))
    blocco(c, "legno", (0.04, 0.22, 0.04), lambda p: posa(p + (-0.02, -0.15, -0.02)), 0.008, 0.3, 0.001, 0.001, BRUNO * 0.8, fibra=1)
    for i in range(6):
        r = c.a_caso(0.13, 0.17)
        anello(c, np.array([c.a_caso(-0.015, 0.015), -0.035 - i * 0.012, 0.02 - r * 1.9]), r, 0.0105, posa, "corda",
               np.array([0.62, 0.50, 0.33]) * c.a_caso(0.8, 1.12), 20, 5, 1.9)
    anello(c, np.array([0, -0.065, -0.13]), 0.034, 0.012, lambda p: posa((p - (0, -0.065, -0.13))[:, [0, 2, 1]] * (1.7, 1.5, 1) + (0, -0.065, -0.13)), "corda",
           (0.5, 0.40, 0.27), 12, 5)


# ---------------------------------------------------------------- tetto

def tetto(c, casa):
    L, T, k = casa.lungo, casa.traverso, casa.pendenza
    for giro in (0, 1):
        posa = casa.tetto if not giro else (lambda p: casa.tetto(np.stack([L - p[:, 0], T - p[:, 1], p[:, 2]], 1)))
        s, (inizio, fine) = casa.gronde[giro], casa.capi[::-1] if giro else casa.capi
        a, b, giu = -inizio, L + fine, casa.quota(-s)
        falda_leggera(c, a, b, (-s, giu + 0.03), (T / 2, casa.colmo + 0.03), posa)
        q = np.array([(a, -s, giu), (b, -s, giu), (b, T / 2, casa.colmo), (a, T / 2, casa.colmo)])
        c.aggiungi("legno", posa(q), [[3, 2, 1, 0]], np.array([[(0, 0), (0, b - a), (4.3, b - a), (4.3, 0)]]), GRIGIO * 0.55, False)
        nascosta = casa.asse == "x" and giro  # la gronda dietro sta sotto il parapetto della veleria
        if not nascosta:
            n = int((b - a) / 0.62)
            for i in range(n + 1):
                u = a + 0.08 + (b - a - 0.16) * i / n
                trave(c, *posa(np.array([(u, -s + 0.06, giu - 0.045), (u, 0.12, giu - 0.045 + (s + 0.06) * k)])), 0.09, 0.11, GRIGIO * 0.75, passo=0.5)
        for u in (a + 0.02, b - 0.02):
            trave(c, *posa(np.array([(u, -s - 0.02, giu - 0.07), (u, T / 2, casa.colmo - 0.06)])), 0.045, 0.22, GRIGIO * 0.78, tondo=0.008, passo=0.6)
    a, b = -casa.capi[0], L + casa.capi[1]
    u = a
    while u < b - 0.05:  # pietre di colmo
        w = min(c.a_caso(0.34, 0.60), b - u)
        if b - u - w < 0.2:
            w = b - u
        largo, h = c.a_caso(0.28, 0.34), c.a_caso(0.14, 0.20)
        blocco(c, "pietra", (w - 0.012, largo, h), lambda p, u=u, l=largo: casa.tetto(p + (u + 0.006, T / 2 - l / 2, casa.colmo - 0.02)), 0.04, 0.2, 0.006, 0.016,
               tinta_pietra(c, 0.94), dentro=0.3, muschio=0.2 * c.a_caso(0, 1), senza=((2, 0),))
        u += w


# ---------------------------------------------------------------- la casa intera, divisa per oggetto del glb

def casa(cantieri, nome):
    global LARGA, ALTA
    LARGA, ALTA = pianta.PORTE.get(nome, (1.2, 2.2))
    muri, tetti, buchi, ombre = cantieri
    k = Casa(nome)
    s = k.scheda
    parete(muri, k, "davanti", s["zoccolo"])
    cantonali(muri, k, s["cantonali"])
    for quale in ("ovest", "est"):
        libera = s.get("libera") == quale
        parete(muri, k, quale, s["zoccolo"] if libera else 0, da=s.get("est_da", 0.0) if quale == "est" else 0.0,
               passo=0.34, passo_calce=0.35 if libera else 0.8)
    if "dietro" in s:  # solo la parte che spunta sopra il piano della veleria
        parete(muri, k, "dietro", 0, da=s["dietro"], passo_calce=0.8)
    legni(muri, k)
    for _ in range(int(k.largo * 3)):  # muschio al piede, mai davanti alla porta
        x = muri.a_caso(0.1, k.largo - 0.1)
        if abs(x - k.largo / 2) > LARGA / 2 + 0.25:
            cuscino(muri, (k.x0 + x, k.y0 - PIETRA - muri.a_caso(0.02, 0.07), k.z + 0.008), muri.a_caso(0.03, 0.09))
    porta(buchi, k)
    aperture(buchi, k)
    for chiave, fai in (("bovindo", bovindo), ("tettoia", tettoia), ("corda", corda)):
        if chiave in s:
            fai(buchi, k)
    if "comignolo" in s:
        comignolo(tetti, k)
    tetto(tetti, k)
    ombra(ombre, k)


def ombra(c, k):
    """Muri pieni e falde semplici, un po' più piccoli del vero; la porta aperta resta aperta e la stanza vuota."""
    r, giu = 0.07, k.z - 0.3
    x0, x1, y0, y1 = k.x0 + r, k.x1 - r, k.y0 + r, k.y1 - r
    if k.visitata:
        dentro, vano, sopra = MURO - r, (k.x0 + k.x1) / 2, k.z + pianta.INTERNI[k.nome][0] + 0.05
        aperte = [(vano - LARGA / 2, vano + LARGA / 2, 0.0, ALTA)] + [(k.x0 + b[0], k.x0 + b[1], b[2], b[3]) for b in map(buco, k.finestre("davanti")) if b[3] < 3.0]
        fila = x0
        for a, b, sotto, alto_ in sorted(aperte):  # il sole entra dalle finestre vere
            scatola(c, fila, a - r, y0, k.y0 + dentro, giu, sopra)
            scatola(c, a - r, b + r, y0, k.y0 + dentro, k.z + alto_ + r, sopra)
            if sotto:
                scatola(c, a - r, b + r, y0, k.y0 + dentro, giu, k.z + sotto - r)
            fila = b + r
        scatola(c, fila, x1, y0, k.y0 + dentro, giu, sopra)
        a, b, _, fondo = pianta.STANZA_CASA_2
        scatola(c, x0, a - r, k.y0 + dentro, fondo + r, giu, sopra)
        scatola(c, b + r, x1, k.y0 + dentro, fondo + r, giu, sopra)
        scatola(c, a - r, b + r, fondo + r, fondo + 0.4, giu, sopra)
        scatola(c, x0, x1, y1, fondo + 0.4, sopra, sopra + 0.2)
        scatola(c, x0, x1, y0, y1, sopra, k.gronda)
    else:
        scatola(c, x0, x1, y0, y1, giu, k.gronda)
    a, b, (s0, s1), T = -k.capi[0], k.lungo + k.capi[1], k.gronde, k.traverso
    p = np.array([(u, v, z - 0.02) for u in (a, b) for v, z in ((-s0, k.quota(-s0)), (T + s1, k.quota(-s1)), (T / 2, k.colmo))])
    c.aggiungi("ombra", k.tetto(p), [[0, 3, 5, 2], [4, 1, 2, 5], [1, 4, 3, 0]], np.zeros((3, 4, 2)), (1, 1, 1), False)
    c.aggiungi("ombra", k.tetto(p), [[0, 2, 1], [3, 4, 5]], np.zeros((2, 3, 2)), (1, 1, 1), False)

    def cuneo(centro, m, fuori, basso, alto, sotto):
        """Il tettuccio con quello che ha sotto: un prisma appoggiato al muro."""
        q = np.array([(x, y, z) for x in (-m, m) for y, z in ((0.1, sotto), (-fuori, sotto), (-fuori, basso), (0.1, alto))]) + (k.x0 + centro, k.y0, k.z)
        c.aggiungi("ombra", q, [[0, 1, 2, 3], [7, 6, 5, 4], [1, 5, 6, 2], [2, 6, 7, 3], [0, 4, 5, 1], [3, 7, 4, 0]], np.zeros((6, 4, 2)), (1, 1, 1), False)

    if "bovindo" in k.scheda:
        v = k.scheda["bovindo"]
        cuneo(v["centro"], v["largo"] / 2 - r, v["fuori"] - r, v["alto"], v["colmo"] - 0.02, v["basso"] + 0.02)
        cuneo(v["centro"], v["largo"] / 2 + 0.12, v["fuori"] + 0.16, v["alto"] - 0.06, v["colmo"] - 0.02, v["alto"] - 0.08)
    if "tettoia" in k.scheda:
        v = k.scheda["tettoia"]
        cuneo(k.largo / 2, v["largo"] / 2 - 0.03, v["fuori"] - 0.03, v["basso"] + 0.05, v["alto"], v["basso"] + 0.02)
    if "comignolo" in k.scheda:
        x, y = CANNA
        scatola(c, x - 0.40, x + 0.40, y - 0.34, y + 0.34, k.colmo - 0.5, k.colmo + k.scheda["comignolo"] + 0.3)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nomi = ("CaseMuri", "CaseTetti", "CaseAperture", "Ombra_Case")
    cantieri = [Cantiere(300 + i) for i in range(len(nomi))]
    for nome in SCHEDE:
        casa(cantieri, nome)
    for c, nome in zip(cantieri, nomi):
        o = c.finisci(nome)
        print(f"{nome}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli")


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
