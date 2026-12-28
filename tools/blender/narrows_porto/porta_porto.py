"""La porta del porto finita: arco di pietra, muro sopra e accanto, due ante di legno tenute aperte.

    python3 porta_porto.py USCITA.glb

Prende il posto dei pezzi grigi "porta" e "anta" di `pianta.py`; le collisioni restano quelle grigie.
Ogni elemento ha un motivo: le pietre d'angolo legano le spalle al muro, le imposte inclinate reggono la spinta
dell'arco, la copertina curva scarica la pioggia, le saette delle ante vanno dal cardine basso al bordo alto
e le tengono in squadra, i ganci le fermano contro il vento.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pianta  # noqa: E402
from pezzi_veri import (BRUNO, Cantiere, anello, arco, assito, blocco, corsi, curva_arco, cuscino, filo, scatola,  # noqa: E402
                        tinta_pietra, tornito, trave)

MEZZO, DIETRO, Z, _, LARGA, *_ = pianta.SCALE["Porta, prima rampa"]
XS, XD = MEZZO - LARGA / 2, MEZZO + LARGA / 2  # i due fianchi del vano
X0, X1 = pianta.EDIFICI["Loggia del pesce"][1] + 0.015, pianta.EDIFICI["Rimessa delle barche"][0] - 0.02
GRIGIO_Y0 = pianta.EDIFICI["Loggia del pesce"][2] - 0.05  # la faccia del muro grigio
FACCIA, RETRO = GRIGIO_Y0 - 0.045, DIETRO + 0.045  # le facce delle pietre: la malta resta davanti al grigio
RIENTRO = 0.014  # quanto le spalle entrano nel vano

IMPOSTA, CHIAVE, CONCIO = 6.10, 6.985, 0.56  # l'arco: dove nasce, sotto la chiave, altezza dei conci
PEDUCCIO = 0.27  # altezza della pietra d'imposta, sotto la nascita dell'arco
SPALLA = pianta.PORTA_CIMA + 0.02
COLMO_MURO, COPERTINA = SPALLA + 0.44, 0.23  # cima del muro ai lati e in mezzo; spessore della copertina
SBALZO = 0.06
APERTO = MEZZO - X0  # mezza corda della copertina curva

ANTA_LARGA, ANTA_SPESSA, ANTA_GIU, ANTA_SU = 1.22, 0.10, Z + 0.055, 6.9
CARDINE = 9.80  # y del bordo dell'anta dalla parte dei cardini
TRAVERSE = (0.42, 1.72, 3.02)  # mezzeria delle tre traverse, dal piede dell'anta
QUERCIA = BRUNO * np.array([1.36, 1.29, 1.15])
NERO = np.array([0.23, 0.215, 0.20])

RAGGIO, SOTTO = curva_arco(LARGA, CHIAVE - IMPOSTA)
ANGOLO = math.asin(LARGA / 2 / RAGGIO)
FUORI = RAGGIO + CONCIO * 1.03
PIEDE = FUORI * math.sin(ANGOLO)  # fin dove arriva l'arco, dalla mezzeria


def dorso(x):
    """Quota del dorso dei conci; oltre l'arco, la cima dei corsi di spalla."""
    d = np.abs(np.asarray(x, float) - MEZZO)
    return np.where(d < PIEDE, IMPOSTA - SOTTO + np.sqrt(np.maximum(FUORI ** 2 - d * d, 0)), IMPOSTA - PEDUCCIO)


def cima(x):
    """Quota della cima del muro, sotto la copertina."""
    r, sotto = curva_arco(APERTO * 2, COLMO_MURO - SPALLA)
    d = np.abs(np.asarray(x, float) - MEZZO)
    return np.where(d < APERTO, SPALLA - sotto + np.sqrt(np.maximum(r * r - d * d, 0)), SPALLA)


def davanti(p):
    return p + (0, FACCIA, 0)


def girata(p):
    """La faccia verso la scala: x corre al contrario attorno alla mezzeria della porta."""
    return np.stack([2 * MEZZO - p[:, 0], RETRO - p[:, 1], p[:, 2]], 1)


def umido(z):
    """Verde in basso, dove schizza l'acqua, e sotto la copertina, dove la pietra asciuga tardi."""
    return 0.55 * math.exp(-(z - Z) / 0.45) + 0.12 + 0.30 * math.exp(-max(0.0, SPALLA + 0.2 - z) / 0.35)


def buio(z):
    return 1 - 0.32 * max(0.0, 1 - (z - Z) / 0.6)


def tinta(c, chiara=1.0):
    """Pietre raccolte in posti diversi: quasi tutte calde, qualcuna color ocra, qualcuna grigia e scura."""
    calda = np.array([1.07, 1.0, 0.89]) if c.caso.random() < 0.7 else np.array([1.10, 0.96, 0.78]) if c.caso.random() < 0.5 else np.array([0.86, 0.87, 0.87])
    return tinta_pietra(c, chiara) * calda * c.a_caso(0.86, 1.12)


def pietre(c, x0, x1, tagli, posa, giu=None, su=None, pezzo=(0.18, 0.74), passo=0.20, spesso=0.16, chiara=1.0, storto=0.018, sporge=0.024):
    """Come `muro`, ma tagliato anche in alto: corsi `tagli` (quote) fra le curve `giu` e `su`. x e z sono del mondo."""
    giu, su = giu or (lambda x: np.full_like(x, tagli[0])), su or (lambda x: np.full_like(x, tagli[-1]))
    gola = [MEZZO - PIEDE, MEZZO + PIEDE]
    g = 0.012
    for z0, z1 in zip(tagli[:-1], tagli[1:]):
        x = x0 - c.a_caso(0, pezzo[0])
        while x < x1 - 1e-6:
            a, b = max(x, x0), min(x + c.a_caso(*pezzo), x1)
            if x1 - b < pezzo[0] * 0.6:
                b = x1
            for s in gola:  # l'imposta dell'arco è un taglio netto
                if a + 0.03 < s < b - 0.03 and giu(np.array([s - 0.01, s + 0.01])).max() > z0 + 0.03:
                    b = s
            x = b
            if b - a < 0.05:
                continue
            xs = np.linspace(a + 0.004, b - 0.004, 15)
            alto = np.minimum(z1, su(xs)) - np.maximum(z0, giu(xs))
            buoni = xs[alto > 0.05]
            if not len(buoni) or alto.max() < 0.075:
                continue
            a, b = (buoni[0] if buoni[0] > xs[0] else a), (buoni[-1] if buoni[-1] < xs[-1] else b)
            if b - a < 0.06:
                continue
            h, fuori, zc = z1 - z0 - g, c.a_caso(-0.3, 1) * sporge, (z0 + z1) / 2

            def porta(p, a=a, z0=z0, z1=z1, h=h, fuori=fuori):
                gx = a + g / 2 + p[:, 0]
                q = np.clip(gx, a + 0.004, b - 0.004)
                s, t = np.maximum(z0, giu(q)) + g / 2, np.minimum(z1, su(q)) - g / 2
                return posa(np.stack([gx, p[:, 1] - fuori, s + p[:, 2] / h * np.maximum(t - s, 0.01)], 1))

            blocco(c, "pietra", (b - a - g, spesso, h), porta, c.a_caso(0.022, 0.045), passo, 0.005, storto, tinta(c, chiara) * buio(zc),
                   senza=((1, 1),), dentro=0.35, muschio=umido(zc) * c.a_caso(0, 1))
        xs = np.linspace(x0, x1, max(2, int((x1 - x0) / 0.1)))
        s, t = np.maximum(z0, giu(xs)), np.minimum(z1, su(xs))
        n = len(xs)
        f = np.array([[k, k + 1, n + k + 1, n + k] for k in range(n - 1) if max(t[k] - s[k], t[k + 1] - s[k + 1]) > 0.001])
        if len(f):
            q = np.stack([np.r_[xs, xs], np.full(2 * n, 0.035), np.r_[np.minimum(s, t), t]], 1)
            c.aggiungi("pietra", posa(q), f, q[f][:, :, [0, 2]], np.array([0.50, 0.46, 0.41]) * chiara * buio((z0 + z1) / 2), False)


def spalla(c, ovest):
    """Una spalla: pietre d'angolo lunghe e corte alternate, passanti nello spessore, e i corsi del muro accanto."""
    base = IMPOSTA - PEDUCCIO
    tagli = corsi(c, base - Z, 0.20, 0.48) + Z
    filo_x = XS + RIENTRO if ovest else XD - RIENTRO
    verso = -1 if ovest else 1
    fine = X0 if ovest else X1
    fondo = RETRO - FACCIA
    for i, (a, b) in enumerate(zip(tagli[:-1], tagli[1:])):
        h, zc = b - a - 0.012, (a + b) / 2
        largo = c.a_caso(0.40, 0.48) if i % 2 else c.a_caso(0.24, 0.32)
        if ovest and i % 2:
            largo = abs(filo_x - fine) - 0.004  # il muro qui è stretto: la pietra lunga lo prende tutto
        giunto = fondo * (c.a_caso(0.36, 0.46) if i % 2 else c.a_caso(0.56, 0.66))
        for y0, y1, w in ((0, giunto, largo), (giunto, fondo, 0.30)):
            f = c.a_caso(0.004, 0.024) if y0 == 0 else 0.0
            posa = (min(filo_x, filo_x + verso * w), FACCIA + y0 - f + (0.006 if y0 else 0), a + 0.006)
            nascoste = ((0, 0 if ovest else 1),) if (i % 2 and ovest) or y0 else ()
            blocco(c, "pietra", (w, y1 - y0 + f - 0.006, h), posa, c.a_caso(0.024, 0.045), 0.18, 0.003, 0.008, tinta(c, 1.02) * buio(zc),
                   dentro=0.35, muschio=umido(zc) * c.a_caso(0, 1), senza=nascoste)
        p, q = sorted((filo_x + verso * (largo + 0.006), fine))
        if q - p > 0.08:
            pietre(c, p, q, (a, b), davanti)
    # l'imposta: un solo pezzo col letto inclinato, su cui spinge l'arco
    pende = math.cos(ANGOLO) / math.sin(ANGOLO)
    w = PIEDE - LARGA / 2 + RIENTRO - 0.008
    if ovest:
        w = min(w, filo_x - fine - 0.002)

    def peduccio(p):
        d = np.maximum(p[:, 0] if not ovest else w - p[:, 0], RIENTRO) - RIENTRO
        x = filo_x + p[:, 0] if not ovest else filo_x - w + p[:, 0]
        return np.stack([x, FACCIA - 0.028 + p[:, 1], base + 0.006 + p[:, 2] / PEDUCCIO * (PEDUCCIO + d * pende - 0.014)], 1)

    blocco(c, "pietra", (w, fondo + 0.028, PEDUCCIO), peduccio, 0.026, 0.14, 0.003, 0.006, tinta(c, 1.04), dentro=0.35, muschio=0.1)
    # malta dentro le giunte
    p, q = sorted((XS + 0.003 if ovest else XD - 0.003, filo_x + verso * 0.24))
    blocco(c, "pietra", (q - p, fondo - 0.06, IMPOSTA - Z - 0.02), (p, FACCIA + 0.03, Z), 0.01, 3.0, 0, 0, (0.45, 0.42, 0.37), senza=((2, 0), (2, 1)))
    for _ in range(5):
        x = c.a_caso(X0 + 0.05, XS - 0.05) if ovest else c.a_caso(XD + 0.12, X1 - 0.1)
        cuscino(c, (x, FACCIA - c.a_caso(0.02, 0.08), Z + 0.006), c.a_caso(0.04, 0.10))


def malta_arco(c):
    """Il letto di malta fra i conci: sotto, davanti e dietro, appena dentro le pietre."""
    a = np.linspace(-ANGOLO, ANGOLO, 33)
    # i conci sono ondulati fino a 17 mm: più in fuori di così la malta li buca
    sotto = RAGGIO + 0.030
    strati = [(sotto, FACCIA + 0.03), (sotto, RETRO - 0.03), (FUORI + 0.03, RETRO - 0.03), (FUORI + 0.03, FACCIA + 0.03)]
    p = np.concatenate([np.stack([MEZZO + np.sin(a) * r, np.full_like(a, y), IMPOSTA - SOTTO + np.cos(a) * r], 1) for r, y in strati])
    n = len(a)
    f = [[s * n + k, t * n + k, t * n + k + 1, s * n + k + 1] for s, t in ((0, 1), (1, 2), (3, 0)) for k in range(n - 1)]
    # la grana corre lungo l'arco e nello spessore: proiettata dal davanti, sotto si stirava
    s, y = np.concatenate([a * r for r, _ in strati]), p[:, 1]
    lungo, fronte = np.stack([s, y], 1), p[:, [0, 2]]
    f = np.array(f)
    uv = np.concatenate([lungo[f[:2 * (n - 1)]], fronte[f[2 * (n - 1):]]])
    c.aggiungi("pietra", p, f, uv, (0.45, 0.42, 0.37), False)


def muro_porta(c):
    spalla(c, True)
    spalla(c, False)
    # due archi affiancati nello spessore, coi giunti sfalsati
    fondo = RETRO - FACCIA
    primo = fondo * 0.55
    arco(c, LARGA, IMPOSTA, CHIAVE - IMPOSTA, primo - 0.006, lambda p: p + (MEZZO, FACCIA, 0), conci=13, alto=CONCIO, sporge=0.035, muschio=0.12)
    arco(c, LARGA, IMPOSTA, CHIAVE - IMPOSTA, fondo - primo - 0.006, lambda p: girata(p + (MEZZO, 0, 0)), conci=11, alto=CONCIO, sporge=0.02, muschio=0.12)
    malta_arco(c)
    base = IMPOSTA - PEDUCCIO
    tagli = corsi(c, COLMO_MURO - base, 0.15, 0.36) + base
    pietre(c, X0, X1, tagli, davanti, dorso, cima, pezzo=(0.15, 0.62))
    # verso la scala; dietro la spalla est c'è il vuoto fra la porta e la rimessa: pietre più grosse e basta
    specchio = lambda x: 2 * MEZZO - x
    tagli = corsi(c, COLMO_MURO - base, 0.20, 0.42) + base
    pietre(c, specchio(X1), specchio(X0), tagli, girata, dorso, cima, pezzo=(0.24, 0.80), passo=0.30, chiara=0.95)
    pietre(c, specchio(X1), specchio(XD + 0.29), corsi(c, base - Z, 0.30, 0.42) + Z, girata, pezzo=(0.35, 0.7), passo=0.4, chiara=0.9)

    # la copertina: pietre larghe che sporgono da una parte e dall'altra, curve sopra l'arco e piane sulla spalla
    arco(c, APERTO * 2, SPALLA, COLMO_MURO - SPALLA, fondo + SBALZO, lambda p: p + (MEZZO, FACCIA, 0), conci=9, alto=COPERTINA, sporge=SBALZO,
         chiara=1.0, muschio=0.42)
    x = MEZZO + APERTO + 0.03
    while x < X1 - 0.02:
        w = min(c.a_caso(0.42, 0.62), X1 - x)
        w = X1 - x if X1 - x - w < 0.25 else w
        blocco(c, "pietra", (w - 0.012, fondo + SBALZO * 2, COPERTINA * c.a_caso(0.92, 1.08)), (x + 0.006, FACCIA - SBALZO, SPALLA + 0.004), 0.035, 0.16,
               0.005, 0.013, tinta(c, 1.0), dentro=0.35, muschio=0.42 * c.a_caso(0, 1))
        x += w
    xs = np.r_[np.linspace(X0, MEZZO + APERTO, 15), X1]
    n = len(xs)
    p = np.concatenate([np.stack([xs, np.full(n, y), cima(xs) + 0.02], 1) for y in (FACCIA + 0.02, RETRO - 0.02)])
    f = [[k, k + 1, n + k + 1, n + k] for k in range(n - 1)]
    c.aggiungi("pietra", p, f, p[np.array(f)][:, :, :2], (0.42, 0.40, 0.34), False)
    for _ in range(16):  # muschio nelle giunte della copertina
        x = c.a_caso(X0 + 0.1, X1 - 0.5)
        cuscino(c, (x, c.a_caso(FACCIA, RETRO), float(cima(x)) + COPERTINA + 0.003), c.a_caso(0.03, 0.08))
    togli_sepolte(c)
    # la giunta di malta contro il pilastro della loggia: senza, si vede il cielo fra i due muri
    y = GRIGIO_Y0 + 0.06
    p = np.array([(X0 - 0.09, y, Z), (X0 + 0.05, y, Z), (X0 + 0.05, y, SPALLA), (X0 - 0.09, y, SPALLA)])
    c.aggiungi("pietra", p, [[0, 1, 2, 3]], p[None][:, :, [0, 2]], (0.45, 0.42, 0.37), False)


# ---------------------------------------------------------------- le ante

def chiodo(c, posa, u, v, w, fuori, raggio=0.013):
    """Testa di chiodo battuta a mano, a sei facce. `fuori`: +1 o -1, verso cui sporge lungo v."""
    a = np.linspace(0, 2 * math.pi, 6, endpoint=False) + c.a_caso(0, 1)
    r = raggio * c.a_caso(0.85, 1.15)
    p = np.concatenate([np.stack([u + np.cos(a) * r * k, np.full(6, v + fuori * h), w + np.sin(a) * r * k], 1) for k, h in ((1, -0.002), (0.62, 0.007))])
    f = [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)] + [[6, 7, 8, 9], [6, 9, 10, 11]]
    f = np.array(f) if fuori < 0 else np.array(f)[:, ::-1]
    c.aggiungi("ferro", posa(p), f, p[f][:, :, [0, 2]], NERO * c.a_caso(0.85, 1.25), False)


def ferretto(c, posa, p0, misure, tinta=1.0):
    """Un piccolo ferro squadrato: sei facce bastano. p0: lo spigolo più basso, in (u, v, w)."""
    p = np.array([(x, y, z) for z in (0, 1) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], float) * misure + p0
    f = np.array([[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    c.aggiungi("ferro", posa(p), f, p[f][:, :, [0, 2]], NERO * tinta, False)


def anta(c):
    """L'anta est. Locale: u dal cardine al bordo libero, v dalla faccia verso il vano a quella esterna, w dal piede.

    Chiusa, batte contro la faccia del muro: le doghe guardano il mare, traverse e saette stanno al riparo.
    """
    posa = lambda p: np.stack([XD + p[:, 1], CARDINE - p[:, 0], ANTA_GIU + p[:, 2]], 1)
    alta, L, T = ANTA_SU - ANTA_GIU, ANTA_LARGA, ANTA_SPESSA
    m, s = 0.115, 0.048  # montanti e spessore di traverse e doghe

    def legno(da, a, largo, spesso, colore, **k):
        """Un pezzo squadrato fra due punti (u, w); la faccia verso il vano sta a v = da[1]."""
        p, q = np.array([(da[0], da[1] + spesso / 2, da[2]), (a[0], a[1] + spesso / 2, a[2])])
        trave(c, *posa(np.array([p, q])), largo, spesso, colore, su=(1, 0, 0), **k)

    for u in (m / 2, L - m / 2):
        legno((u, 0.004, 0), (u, 0.004, alta - c.a_caso(0, 0.012)), m, T - 0.004, QUERCIA * 1.02, tondo=0.010, passo=0.6, storta=0.004)
    assito(c, L - 2 * m - 0.006, alta - 0.05, lambda p: posa(p + (m + 0.003, T - s, 0.015)), s, colore=QUERCIA * 0.92, asse=(0.11, 0.17))
    h = 0.165
    for w in TRAVERSE:
        legno((0.012, -0.002, w), (L - 0.012, -0.002, w), h, s, QUERCIA * 0.98, tondo=0.009, passo=0.55, storta=0.003)
        for i in range(8):  # i chiodi passano traversa e doga e sono ribattuti fuori
            u = m + 0.06 + i * (L - 2 * m - 0.12) / 7
            chiodo(c, posa, u, T, w + (0.045 if i % 2 else -0.045), 1)
            if i > 5:
                chiodo(c, posa, u, -0.002, w + (0.045 if i % 2 else -0.045), -1)
    for giu, su in zip(TRAVERSE[:-1], TRAVERSE[1:]):  # saette: dal cardine, in basso, al bordo libero, in alto
        da, al = np.array([m + 0.075, 0.004, giu + h * 0.35]), np.array([L - m - 0.075, 0.004, su - h * 0.35])
        legno(da, al, 0.115, s - 0.006, QUERCIA * 0.90, tondo=0.008, passo=0.55, storta=0.003)
        for t in (0.12, 0.38, 0.62, 0.88):
            u, _, w = da + (al - da) * t
            chiodo(c, posa, u, 0.004, w, -1)

    # cardini a bandella: il ferro abbraccia il perno murato e corre sulla traversa, che porta il peso
    perno_u, perno_v = -0.036, 0.030
    for w in TRAVERSE:
        lunga, r = 0.80, 0.024

        def bandella(p, w=w):
            t = p[:, 0] / lunga
            stretta = np.where(t < 0.9, 1 - 0.35 * t, np.maximum(0.685 * (1 - t) / 0.1, 0.12) + 0.10)
            return posa(np.stack([p[:, 0] + perno_u, p[:, 1] - 0.010, w + (p[:, 2] - 0.0375) * stretta], 1))

        blocco(c, "ferro", (lunga, 0.009, 0.075), bandella, 0.002, 0.13, 0.0004, 0.0008, NERO, fibra=0, senza=((1, 1),))
        for u in (0.05, 0.17, 0.33, 0.49, 0.65):
            chiodo(c, posa, u, -0.011, w + c.a_caso(-0.006, 0.006), -1, 0.012)
        # l'occhio della bandella attorno al perno, il perno e la sua staffa murata nella pietra d'angolo
        gira = lambda p, w=w: posa(np.stack([p[:, 1] + perno_u, p[:, 0] + perno_v - 0.012, p[:, 2] + w], 1))
        tornito(c, [(0.0, -0.040), (r, -0.040), (r, 0.040), (0.0, 0.040)], gira, "ferro", NERO * 1.1, 10)
        tornito(c, [(0.0, -0.062), (0.015, -0.062), (0.015, 0.058), (0.010, 0.068), (0.0, 0.070)], gira, "ferro", NERO * 0.9, 8)
        ferretto(c, posa, (perno_u - 0.155, perno_v - 0.027, w - 0.072), (0.16, 0.030, 0.026), 0.9)

    for v, verso in ((-0.004, -1), (T, 1)):  # un anello per tirarla e uno per spingerla
        u, w = L - 0.06, 1.16
        ferretto(c, posa, (u - 0.031, v - 0.004, w - 0.055), (0.062, 0.008, 0.11))
        for dw in (-0.042, 0.042):
            chiodo(c, posa, u, v + verso * 0.004, w + dw, verso, 0.009)
        ferretto(c, posa, (u - 0.013, v + verso * 0.012 - 0.013, w - 0.013), (0.026, 0.026, 0.026))
        anello(c, np.array([u, v + verso * 0.017, w - 0.068]), 0.068, 0.0085, posa, colore=NERO * 1.1, n=16, k=5)

    # il gancio: un ferro dal muro all'anta, di sbieco, che chiude il triangolo e la tiene aperta
    w = 1.02
    da, al = np.array([CARDINE - FACCIA, 0.42, w]), np.array([0.40, T + 0.022, w - 0.02])
    sdraiato = lambda k: (lambda p: posa(p[:, [0, 2, 1]] * (1, 1, -1) + k))
    for centro, codolo in ((da + (0.022, 0, 0), (-0.078, -0.009, -0.009)), (al, (-0.009, -0.045, -0.009))):  # uno murato, uno nell'anta
        anello(c, np.zeros(3), 0.020, 0.006, sdraiato(centro), colore=NERO, n=10, k=5)
        ferretto(c, posa, centro + codolo, (0.06, 0.018, 0.018) if codolo[0] < -0.05 else (0.018, 0.03, 0.018))
    a, b = da + (0.04, -0.01, 0), al + (-0.004, 0.012, 0)
    punti = [a + (-0.012, 0.012, -0.012), a, a + (b - a) * 0.5 + (0, 0, -0.012), b + (a - b) * 0.05 + (0, 0, 0.008), b + (0, 0, 0.004), b + (0.004, -0.006, -0.05)]
    filo(c, posa(np.array(punti)), 0.0075, "ferro", NERO * 1.1, 6)

    # intemperie: il piede beve l'acqua del selciato e annerisce, la testa ingrigisce al sole
    nuovi = []
    for p, f, uv, col, l in c.parti["legno"]:
        w = p[:, 2] - ANTA_GIU
        scuro = 1 - 0.34 * np.exp(-np.maximum(w, 0) / 0.22) - 0.10 * np.exp(-np.maximum(alta - w, 0) / 0.15)
        nuovi.append((p, f, uv, col * scuro[:, None], l))
    c.parti["legno"] = nuovi


def ante(c):
    anta(c)
    altra = Cantiere(311)
    anta(altra)
    for materiale, parti in altra.parti.items():  # la gemella a ovest, allo specchio e con legni suoi
        for p, f, uv, col, l in parti:
            c.parti[materiale].append((p * (-1, 1, 1) + (2 * MEZZO, 0, 0), f[:, ::-1], uv[:, ::-1], col, l))


def togli_sepolte(c):
    """Via le facce chiuse nel corpo del muro, dietro la malta: nessuno le vede."""
    for materiale, parti in c.parti.items():
        nuove = []
        for p, f, uv, col, l in parti:
            d = np.abs(p[:, 0] - MEZZO)
            raggio = np.hypot(d, p[:, 2] - (IMPOSTA - SOTTO))
            dentro = (p[:, 1] > FACCIA + 0.04) & (p[:, 1] < RETRO - 0.04) & (p[:, 2] < cima(p[:, 0]) + 0.01) & (p[:, 0] < X1 - 0.03)
            dentro &= np.where(p[:, 2] < IMPOSTA, d > LARGA / 2 + 0.045, raggio > RAGGIO + 0.05)
            tieni = ~dentro[f].all(1)
            if tieni.any():
                usati, f = np.unique(f[tieni], return_inverse=True)
                nuove.append((p[usati], f.reshape(-1, uv.shape[1]), uv[tieni], col[usati], l))
        c.parti[materiale] = nuove


def ombra(c):
    """Spalle piene e una volta a spicchi, più piccole del vero: niente sole fra le pietre."""
    r = 0.07
    y0, y1 = FACCIA + r, RETRO - r
    scatola(c, X0 + r, XS - r, y0, y1, Z - 0.1, IMPOSTA + 0.15)
    scatola(c, XD + r, X1 - r, y0, y1, Z - 0.1, SPALLA)
    xs = np.r_[X0 + r, np.linspace(XS - r, XD + r, 9), X1 - r]
    d = np.abs(xs - MEZZO)
    giu = np.where(d < LARGA / 2 + r - 0.001, IMPOSTA - SOTTO + np.sqrt(np.maximum((RAGGIO + r) ** 2 - d * d, 0)), IMPOSTA + 0.05)
    su = cima(xs) + COPERTINA - r
    n = len(xs)
    p = np.concatenate([np.stack([xs, np.full(n, y), z], 1) for y, z in ((y0, giu), (y0, su), (y1, su), (y1, giu))])
    f = [[s * n + k, s * n + k + 1, t * n + k + 1, t * n + k] for s, t in ((0, 1), (1, 2), (2, 3), (3, 0)) for k in range(n - 1)]
    f += [[0, n, 2 * n, 3 * n], [n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1]]
    c.aggiungi("ombra", p, f, np.zeros((len(f), 4, 2)), (1, 1, 1), False)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, (nome, fai) in enumerate((("PortaMuro", muro_porta), ("PortaAnte", ante), ("Ombra_Porta", ombra))):
        c = Cantiere(300 + i)
        fai(c)
        o = c.finisci(nome)
        print(f"{nome}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli")


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
