"""Le cose della cava d'ardesia e della pineta: blocchi, argano, slitta, tettoia, banco, lastre pronte, muretto degli scarti, forno, portone.

    python3 cava.py CARTELLA_GLB CARTELLA_TRES

Scrive cava.glb e pineta_alberi.tres. Gli ingombri sono quelli grigi di `cava()` in zone.py; l'aspetto viene dalle due tavole della cava,
approvate il 28/12/2026. La roccia e' in cava_rupe.py.

Come si lavora: i cunei staccano i blocchi dal fronte, i rulli li portano all'argano, la slitta scende sui due solchi e l'argano la frena
con una fune sola, avvolta sul tamburo e stretta dalla leva. Sotto la tettoia si spaccano le lastre, che aspettano in piedi contro due
traverse. Gli scarti fanno il muretto dello scivolo e il pendio verso il mare. In pineta il forno cuoce i ceppi: la pece esce dalla
bocca bassa, corre nel canaletto e finisce nella giara. Il portone chiude la strada per le altre terre.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import numpy as np
from mathutils import Matrix

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from cava_rupe import ALTO, BASSO, CAVA, DATI, L, LUNGO, MEZZA, PINETA, U  # noqa: E402
from corderia import BRUNO, CENERE, ORO, PECE, corda, costruisci, giri, spina, trave  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402
from orti import ARGENTO, sasso  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

BLU = np.array([0.74, 0.83, 0.95])  # l'ardesia appena tagliata
VECCHIO = np.array([0.88, 0.80, 0.68])  # quercia al sole da anni, ancora calda
ARGANO = ALTO + U * 6.6
X_ASSE = np.array([U[1], -U[0]])  # lungo il tamburo

ARDESIA = np.array([0.70, 0.75, 0.80])  # sopra il blu dei tagli: la pietra grigia del porto vira al colore del fronte

def grigio(nome):
    """Le scatole con quel nome: x0, x1, y0, y1, z0, z1."""
    return [(a[0], a[3], -a[5], -a[2], a[1], a[4]) for a in (p["scatola"] for p in DATI["pezzi"] if p["nome"] == nome)]


# ---------------------------------------------------------------- i blocchi

def bloccone(c, x0, x1, y0, y1, z0, z1, seme, fori=None, gira=0.0):
    """Un blocco cavato: sopra e sotto spaccato lungo la vena, ai lati tagliato dai cunei. Non esce mai dal suo ingombro.

    `fori`: la faccia ('sud', 'nord', 'est', 'ovest') dove restano i mezzi fori dei cunei."""
    m = np.array([x1 - x0, y1 - y0, z1 - z0])
    n = tuple(max(3, int(k / (0.45 if orti.LONTANO else 0.055))) for k in m)
    q, facce, lato = pv._rete(n)
    p = q / np.array(n) * m
    centro = m / 2
    d = p - centro
    tieni = ~((lato[:, 0] == 2) & (lato[:, 1] == 0))
    facce, lato = facce[tieni], lato[tieni]
    w = p + (x0, y0, z0)
    g = np.stack([w[:, 0], w[:, 2], -w[:, 1]], 1) + seme * 3.7
    ai_lati = np.stack([np.sign(d[:, i]) * (np.abs(np.abs(d[:, i]) - centro[i]) < 1e-6) for i in (0, 1)], 1)
    vena = g[:, 1] * 6 + 1.6 * rumore(g * (0.25, 1, 0.25), 2.2, 9) + 0.12 * g[:, 0]
    sfoglie = 0.010 * (np.floor(vena) * 0.618 % 1.0) + 0.034 * np.clip(rumore(g, 1.3, 11) + 0.2, 0, 1) + 0.008 * np.abs(rumore(g, 6.0, 12))
    dentro = np.zeros(len(p)) + sfoglie
    scuro = 0.16 * np.exp(-((vena - np.round(vena)) / 0.07) ** 2) * (rumore(g, 1.1, 19) > -0.1)
    if fori:
        a, s = {"ovest": (0, -1), "est": (0, 1), "sud": (1, -1), "nord": (1, 1)}[fori]
        qui = ai_lati[:, a] == s
        t = p[:, 1 - a]
        r = np.abs((t / 0.21) % 1 - 0.5) * 0.21
        fondo = m[2] - 0.34 + 0.05 * rumore(g * (1, 0, 1), 3, 14)
        solco = np.sqrt(np.clip(0.030 ** 2 - (0.105 - r) ** 2, 0, None)) * (p[:, 2] > fondo) * qui
        dentro = np.where(qui, dentro * sfuma(m[2] - p[:, 2], 0.2, 0.5) + solco, dentro)
        scuro = scuro + (solco > 0) * 0.35
    for i in (0, 1):
        p[:, i] -= ai_lati[:, i] * dentro
    sopra = np.abs(p[:, 2] - m[2]) < 1e-6
    p[:, 2] -= sopra * (0.010 * np.clip(np.floor(2.2 * (rumore(g, 0.9, 15) + 1)), 0, 4) + 0.004 * np.abs(rumore(g, 5, 16)))
    # gli spigoli sono sbeccati
    bordo = np.minimum.reduce([np.where(ai_lati[:, i] != 0, 0, centro[i] - np.abs(d[:, i])) + np.where(ai_lati[:, i] != 0, 0, 0) for i in (0, 1)])
    k = np.exp(-((m[2] - p[:, 2]) / 0.05) ** 2) * (np.abs(ai_lati).sum(1) > 0) + (np.abs(ai_lati).sum(1) > 1)
    morso = np.clip(k, 0, 1) * (0.012 + 0.05 * np.clip(rumore(g, 2.3, 17), 0, 1))
    p[:, :2] -= np.sign(d[:, :2]) * morso[:, None] * (np.abs(ai_lati) > 0)
    p[:, 2] -= sopra * np.exp(-(bordo / 0.05) ** 2) * 0.02
    chiaro = 0.86 + 0.16 * frattale(g, 0.9, 18, 3) + 0.10 * np.clip(k, 0, 1)
    polvere = np.exp(-p[:, 2] / 0.16)[:, None] * 0.6 + 0.30 * sopra[:, None]
    col = (BLU * (1 - polvere) + np.array([1.05, 1.03, 0.98]) * polvere) * (chiaro * (1 - scuro))[:, None]
    uv = np.zeros((len(facce), 4, 2))
    for asse in range(3):
        chi = lato[:, 0] == asse
        a, b = [i for i in range(3) if i != asse]
        uv[chi, :, 0], uv[chi, :, 1] = p[facce[chi]][:, :, a], p[facce[chi]][:, :, b]
    co, se = math.cos(gira), math.sin(gira)
    r = p - centro * (1, 1, 0)
    p = np.stack([r[:, 0] * co - r[:, 1] * se, r[:, 0] * se + r[:, 1] * co, r[:, 2]], 1) + centro * (1, 1, 0) + (x0, y0, z0)
    c.aggiungi("pietra", p, facce, uv + c.caso.random(2), np.clip(col * ARDESIA, 0, 1.2), True)


def rulli(c, x0, x1, y0, y1, lungo_x):
    """Tondi di quercia sotto un blocco: con due leve lo si fa correre."""
    n = max(3, round(((x1 - x0) if lungo_x else (y1 - y0)) / 0.72))
    for i in range(n):
        t = (i + 0.5) / n + c.a_caso(-0.05, 0.05)
        a, b = ((x0 + (x1 - x0) * t, y0 - 0.02, CAVA + 0.075), (x0 + (x1 - x0) * t + c.a_caso(-0.08, 0.08), y1 + 0.02, CAVA + 0.075)) if lungo_x else \
               ((x0 - 0.02, y0 + (y1 - y0) * t, CAVA + 0.075), (x1 + 0.02, y0 + (y1 - y0) * t + c.a_caso(-0.08, 0.08), CAVA + 0.075))
        orti.legno(c, a, b, 0.074, VECCHIO * c.a_caso(0.75, 1.0), 0.004, 0.06)


def cuneo(c, dove, asse, alto=0.20):
    """Un cuneo di ferro fra due lamine, battuto a meta'."""
    base = np.array([[1, 0, 0], [0, 1, 0]] if asse == "x" else [[0, 1, 0], [-1, 0, 0]], float)

    def posa(p):
        k = 0.35 + 0.65 * p[:, 2:3] / alto
        return (p[:, :1] - 0.018) * k * base[1] + (p[:, 1:2] - 0.022) * base[0] + np.stack([0 * p[:, 0], 0 * p[:, 0], p[:, 2] - 0.09], 1) + np.asarray(dove, float)
    pv.blocco(c, "ferro", (0.036, 0.044, alto), posa, 0.004, 0.1, 0.0006, 0.002, FERRO * c.a_caso(0.9, 1.4))


def blocchi(c, quali):
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(grigio("blocco di ardesia")):
        if i not in quali:
            continue
        su_rulli = i in (0, 4)
        if su_rulli:
            rulli(c, x0 + 0.1, x1 - 0.1, y0 + 0.02, y1 - 0.02, True)
        fori = {0: "nord", 1: "est", 2: "sud", 3: "est", 4: "sud", 5: "ovest", 6: "sud"}[i]
        bloccone(c, x0, x1, y0, y1, z0 + (0.148 if su_rulli else 0), z1, i + 1, fori)
        if i == 2:  # questo si sta spaccando: la fila dei cunei in mezzo e la crepa che corre
            x = np.arange(x0 + 0.22, x1 - 0.1, 0.27)
            for v in x:
                cuneo(c, (v, (y0 + y1) / 2 + 0.01 * math.sin(v * 9), z1), "x")
            t = np.linspace(x0 + 0.02, x1 - 0.02, 30)
            pv.filo(c, np.stack([t, (y0 + y1) / 2 + 0.01 * np.sin(t * 9) + 0.004 * np.sin(t * 31), np.full(30, z1 - 0.013)], 1), 0.007, "pietra", (0.10, 0.11, 0.13), 5)


def lastra_in_cima(c):
    (x0, x1, y0, y1, z0, z1), = grigio("lastra sul blocco")
    bloccone(c, x0, x1, y0, y1, z0 - 0.02, z1, 12, "est")


# ---------------------------------------------------------------- lastre e scaglie

def lastre(c):
    """Lastre gia' spaccate, in piedi su due traverse perche' asciughino e non si incollino. La cima e' ancora quella rotta dal banco."""
    for x0, x1, y0, y1, z0, z1 in grigio("lastre pronte"):
        for y in (y0 + 0.22, y1 - 0.22):
            trave(c, (x0 - 0.05, y, z0 + 0.05), (x1 + 0.05, y, z0 + 0.05), 0.12, 0.10, VECCHIO * c.a_caso(0.7, 0.9), materiale="legno", spacchi=1)
        for y in (y0 + 0.10, y1 - 0.10):
            orti.legno(c, (x1 - 0.06, y, z0), (x1 + 0.03, y, z0 + 0.80), 0.040, VECCHIO * 0.8, 0.004, 0.1)
        x = x0 + 0.02
        while x < x1 - 0.32:
            g = c.a_caso(0.016, 0.034)
            alta, larga, pende = c.a_caso(0.62, 0.80), c.a_caso(0.80, 1.06), 0.20 + c.a_caso(-0.03, 0.03)
            sposta = (y0 + y1) / 2 - larga / 2 + c.a_caso(-0.05, 0.05)
            f1, f2 = c.a_caso(0, 6), c.a_caso(2.0, 3.4)

            def posa(p, x=x, alta=alta, larga=larga, pende=pende, sposta=sposta, f1=f1, f2=f2):
                v = p[:, 1] / larga
                h = p[:, 2] * (1 - (p[:, 2] / alta) * (0.10 * (1 + np.sin(v * f2 * 3 + f1)) + 0.30 * np.abs(v - 0.45) ** 1.5))
                return np.stack([x + p[:, 0] + h * pende, sposta + p[:, 1], z0 + 0.10 + h], 1)
            pv.blocco(c, "ardesia", (g, larga, alta), posa, 0.004, 0.5 if orti.LONTANO else 0.12, 0.002, 0.003, BLU * c.a_caso(0.85, 1.3), dentro=0.12)
            x += g + c.a_caso(0.010, 0.030)


def scaglie(c):
    """Lo scarto di chi spacca: scaglie piatte attorno ai blocchi, davanti al banco e ai piedi dell'argano. Fuori dai passaggi."""
    centri = [((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 26) for x0, x1, y0, y1, _, _ in grigio("blocco di ardesia")]
    centri += [(56.4, 43.6, 1.0, 0.4, 60), (75.5, 29.8, 1.0, 1.4, 40)]
    for cx, cy, mx, my, n in centri:
        for _ in range(n):
            a = c.a_caso(0, 6.283)
            r = 1.02 + abs(c.caso.normal(0, 0.22))
            x, y = cx + math.cos(a) * mx * 1.25 * r, cy + math.sin(a) * my * 1.25 * r
            if x < 54.3 or y > 45.7 or y < 27.3 or x > 77.3:
                continue
            s = c.a_caso(0.04, 0.17)
            g, t = c.a_caso(0, 6.28), c.a_caso(-0.12, 0.12)
            sasso(c, (x, y, CAVA - 0.012), (s * c.a_caso(1.0, 1.9), s, c.a_caso(0.010, 0.030)), g, t, "ardesia", c.a_caso(0.9, 1.5), 0.3)


# ---------------------------------------------------------------- l'argano e la slitta

def argano(c):
    """Tamburo di quercia fra due cavalletti incassati nella roccia, la fune avvolta, la leva che stringe il freno sulla corona."""
    base = np.stack([X_ASSE.tolist() + [0], [-X_ASSE[1], X_ASSE[0], 0], [0, 0, 1]])  # x lungo il tamburo, y verso lo scivolo o via, z su
    qui = np.r_[ARGANO, CAVA]

    def m(p):
        return np.atleast_2d(p) @ base + qui

    def tr(a, b, largo, alto, colore, su=(0, 0, 1), **k):
        trave(c, m(a)[0], m(b)[0], largo, alto, colore, np.asarray(su, float) @ base, "legno", **k)

    asse = lambda p: np.stack([p[:, 2], p[:, 1], -p[:, 0]], 1)
    tornio = lambda centro=(0, 0, 0.75): (lambda p: m(asse(p) + np.asarray(centro, float)))
    for s in (-1, 1):
        x = s * 1.05
        for v in (-1, 1):  # le due gambe, aperte
            tr((x, v * 0.36, -0.06), (x, v * 0.10, 1.02), 0.24, 0.20, VECCHIO * c.a_caso(0.85, 1.0), (1, 0, 0), spacchi=3)
        tr((x, -0.40, 0.10), (x, 0.40, 0.10), 0.20, 0.16, VECCHIO * 0.8, spacchi=2)
        tr((x, -0.24, 1.05), (x, 0.24, 1.05), 0.28, 0.20, VECCHIO * 0.95, spacchi=2)
        for v in (-0.13, 0.13):
            for z in (0.10, 1.05):
                if not orti.LONTANO:
                    borchia(c, m((x + s * 0.145, v, z))[0], X_ASSE.tolist() + [0] if s > 0 else (-X_ASSE).tolist() + [0], 0.020)
        for v in (-1, 1):  # le zeppe nei buchi della roccia
            a = m((x, v * 0.44, -0.02))[0]
            sasso(c, a, (0.16, 0.22, 0.10), c.a_caso(0, 3), 0.2, "scisto", 1.0, 0.3)
    for v in (-1, 1):
        tr((-1.0, v * 0.33, 0.13), (1.0, v * 0.33, 0.13), 0.12, 0.13, VECCHIO * 0.85, spacchi=1)
    pv.tornito(c, [(0, -1.18), (0.075, -1.18), (0.080, -0.90), (0.30, -0.88), (0.30, 0.52), (0.42, 0.54), (0.42, 0.74), (0.30, 0.76), (0.28, 0.88), (0.080, 0.90), (0.075, 1.18), (0, 1.18)],
               tornio(), "legno", VECCHIO * 0.82, 14 if orti.LONTANO else 40)
    for x, r in ((0.57, 0.423), (0.71, 0.423), (-0.84, 0.303)):
        pv.tornito(c, [(r - 0.01, -0.022), (r + 0.005, -0.020), (r + 0.005, 0.020), (r - 0.01, 0.022)], tornio((x, 0, 0.75)), "ferro", FERRO, 14 if orti.LONTANO else 36)
    # la fune: due strati di spire, poi via verso lo scivolo
    grosso = 0.026
    if orti.LONTANO:
        pv.tornito(c, [(0.30, -0.78), (0.35, -0.78), (0.35, 0.48), (0.30, 0.48)], tornio(), "corda", ORO * 0.85, 14)
    else:
        spire = 23
        a = np.linspace(0, 2 * math.pi * spire, spire * 22)
        r = 0.30 + grosso
        corda(c, m(np.stack([-0.76 + a / a[-1] * 1.22, r * np.sin(a), 0.75 + r * np.cos(a)], 1)), grosso, ORO * 0.92, k=5)
    verso = 1 if (np.array([-X_ASSE[1], X_ASSE[0]]) @ -U) > 0 else -1  # da che parte sta lo scivolo
    punta = SLITTA_QUI + SLITTA_VERSO * 0.98
    parte = m((-0.10, verso * 0.12, 0.75 + 0.335))[0]
    u = np.linspace(0, 1, 60)[:, None]
    meta = np.r_[(ARGANO - U * 2.4), CAVA + 0.03]
    fine = np.r_[punta, CAVA + 0.26]
    via = (1 - u) ** 2 * parte + 2 * u * (1 - u) * (meta - (0, 0, 0.35)) + u ** 2 * fine
    via[:, :2] += L * (0.16 * np.sin(u * 7) * np.sin(u * math.pi))
    via[:, 2] = np.maximum(via[:, 2], CAVA + 0.022)
    corda(c, via, grosso, ORO * 0.88, k=5)
    # la leva e il ceppo: chi frena sta di fianco, non davanti
    tr((0.64, -verso * 0.50, 0.30), (0.64, -verso * 0.62, 2.05), 0.085, 0.085, VECCHIO * 1.05, (1, 0, 0), spacchi=2)
    tr((0.64, -verso * 0.545, 0.60), (0.64, -verso * 0.44, 0.92), 0.17, 0.10, PECE * 1.4, (1, 0, 0), spacchi=1)
    giri(c, m((0.64, -verso * 0.61, 1.86))[0], np.array([0, -verso * 0.07, 1.0]) @ base, 0.052, 0.009, 7, CENERE)
    tr((0.42, -verso * 0.40, 0.33), (1.05, -verso * 0.40, 0.33), 0.10, 0.10, VECCHIO * 0.8, spacchi=1)


SLITTA_QUI = ALTO + U * 1.3 + L * 1.42
SLITTA_GIRA = math.atan2(U[1], U[0]) + 0.16
SLITTA_VERSO = np.array([math.cos(SLITTA_GIRA), math.sin(SLITTA_GIRA)])


def slitta(c):
    """Vuota, tirata fuori dai solchi in cima: qui si carica. Due pattini ferrati, tre traverse, i paletti che tengono il blocco."""
    lato = np.array([-SLITTA_VERSO[1], SLITTA_VERSO[0]])
    qui = np.r_[SLITTA_QUI, CAVA]

    def m(x, y, z):
        return qui + np.r_[SLITTA_VERSO * x + lato * y, z]
    fianco = np.r_[lato, 0]
    for s in (-1, 1):
        trave(c, m(-0.98, s * 0.50, 0.10), m(0.80, s * 0.50, 0.10), 0.13, 0.17, VECCHIO * 0.85, materiale="legno", spacchi=3)
        trave(c, m(0.74, s * 0.50, 0.12), m(1.04, s * 0.50, 0.27), 0.125, 0.15, VECCHIO * 0.88, materiale="legno", spacchi=1)  # la punta alzata
        trave(c, m(-0.95, s * 0.50, 0.010), m(0.82, s * 0.50, 0.010), 0.075, 0.012, np.array([0.46, 0.45, 0.44]), materiale="ferro", spacchi=0)
        for x in (-0.74, 0.62):
            trave(c, m(x, s * 0.545, 0.20), m(x, s * 0.545, 0.62), 0.07, 0.07, VECCHIO, np.r_[SLITTA_VERSO, 0], "legno", spacchi=1)
    for x in (-0.80, -0.08, 0.68):
        trave(c, m(x, -0.60, 0.245), m(x, 0.60, 0.245), 0.16, 0.12, VECCHIO * c.a_caso(0.8, 1.0), materiale="legno", spacchi=2)
        for s in (-1, 1):
            spina(c, m(x, s * 0.50, 0.305), (0, 0, 1), 0.016)
    for y in (-0.30, 0.0, 0.30):
        trave(c, m(-0.86, y, 0.325), m(0.76, y, 0.325), 0.17, 0.04, VECCHIO * c.a_caso(0.75, 1.05), materiale="legno", spacchi=1)
    t = np.linspace(-1, 1, 16)
    corda(c, np.array([m(1.02 - 0.05 * (1 - v * v) + 0.0, 0.50 * v, 0.27) for v in t]), 0.022, ORO * 0.85)
    for s in (-1, 1):
        giri(c, m(0.93, s * 0.50, 0.215), fianco, 0.095, 0.016, 3, ORO * 0.8)


# ---------------------------------------------------------------- la tettoia

TX0, TX1, TY0, TY1 = 54.0, 58.8, 41.2, 46.0
DAVANTI, DIETRO = CAVA + 3.02, CAVA + 2.42


def alta(y):
    return DAVANTI + (np.asarray(y, float) - TY0) / (TY1 - TY0) * (DIETRO - DAVANTI)


def tettoia(c):
    """Quattro pali su piedi di pietra, saette, una falda che scende verso la parete: l'acqua finisce nel canaletto, non su chi lavora."""
    for x in (54.525, 58.325):
        for y in (41.725, 45.525):
            for z0, l, h in ((-0.06, 0.40, 0.22), (0.165, 0.34, 0.17)):
                sasso(c, (x, y, CAVA + z0), (l, l * 0.96, h), c.a_caso(-0.04, 0.04), 0, "pietra", c.a_caso(0.85, 1.0), 0.14)
            trave(c, (x, y, CAVA + 0.32), (x, y, alta(y) - 0.33), 0.20, 0.20, VECCHIO * c.a_caso(0.85, 1.02), (0, 1, 0), "legno", spacchi=4)
    for y in (41.725, 45.525):
        trave(c, (TX0 + 0.10, y, alta(y) - 0.235), (TX1 - 0.02, y, alta(y) - 0.235), 0.18, 0.20, VECCHIO * 0.88, materiale="legno", spacchi=3)
        for x, s in ((54.525, 1), (58.325, -1)):
            trave(c, (x + s * 0.06, y, alta(y) - 0.95), (x + s * 0.68, y, alta(y) - 0.32), 0.10, 0.11, VECCHIO * 0.92, (0, 1, 0), "legno", spacchi=1)
            spina(c, (x + s * 0.22, y - 0.056, alta(y) - 0.78), (0, -1, 0), 0.015)
            spina(c, (x + s * 0.53, y - 0.056, alta(y) - 0.46), (0, -1, 0), 0.015)
    for x, s in ((54.525, 1), (58.325, 1)):
        trave(c, (x, 41.80, alta(41.8) - 0.95), (x, 42.45, alta(42.45) - 0.15), 0.10, 0.11, VECCHIO * 0.90, (1, 0, 0), "legno", spacchi=1)
    for x in np.linspace(TX0 + 0.16, TX1 - 0.12, 8):
        trave(c, (x, TY0 + 0.02, alta(TY0 + 0.02) - 0.085), (x + c.a_caso(-0.02, 0.02), TY1 - 0.14, alta(TY1 - 0.14) - 0.085), 0.09, 0.10, VECCHIO * c.a_caso(0.75, 0.95), materiale="legno", spacchi=1)
    y = TY0
    while y < TY1 - 0.20:
        w = c.a_caso(0.14, 0.22)
        pende = (DIETRO - DAVANTI) / (TY1 - TY0)

        def asse(p, y=y):
            v = y + p[:, 1]
            return np.stack([TX0 + 0.03 + p[:, 0], v, alta(v) - 0.034 + p[:, 2]], 1)
        pv.blocco(c, "legno", (TX1 - TX0 - 0.06, w - 0.012, 0.022), asse, 0.004, 0.6, 0.001, 0.003, VECCHIO * c.a_caso(0.6, 0.85), fibra=0)
        y += w
    pv.falda(c, -TX1 - 0.04, -TX0 + 0.02, (-TY1 + 0.10, float(alta(TY1 - 0.10))), (-TY0 + 0.05, float(alta(TY0 - 0.05))), lambda p: p * (-1, -1, 1), esposta=0.26, pezzo=(0.22, 0.46), spesso=0.024)
    for x, s in ((54.525, 1), ):  # gli attrezzi appesi al palo
        pv.filo(c, [(x + 0.11, 41.70, CAVA + 1.74), (x + 0.17, 41.70, CAVA + 1.75), (x + 0.18, 41.70, CAVA + 1.79)], 0.007, "ferro", FERRO, 6)


def manico(c, a, b, r, colore):
    pv.filo(c, np.linspace(a, b, 3 if orti.LONTANO else 7), r, "legno", colore, 5 if orti.LONTANO else 10)


def banco(c):
    """Dove si spaccano le lastre: piano grosso segnato dai colpi, una lastra a meta' lavoro, mazzuolo e scalpello largo dove li si e' posati."""
    (x0, x1, y0, y1, z0, z1), = grigio("banco dei cavatori")
    for i, (a, b) in enumerate(((y0, y0 + 0.27), (y0 + 0.275, y0 + 0.53), (y0 + 0.535, y1))):
        pv.blocco(c, "legno", (x1 - x0, b - a, 0.095), (x0, a, z1 - 0.097), 0.012, 0.6 if orti.LONTANO else 0.08, 0.003, 0.006, VECCHIO * c.a_caso(0.80, 1.05), fibra=0, dentro=0.25)
    for x in (x0 + 0.22, x1 - 0.22):
        for y, s in ((y0 + 0.12, 1), (y1 - 0.12, -1)):
            trave(c, (x, y - s * 0.05, z0 - 0.01), (x, y, z1 - 0.09), 0.13, 0.13, VECCHIO * c.a_caso(0.75, 0.95), (1, 0, 0), "legno", spacchi=2)
        trave(c, (x, y0 + 0.06, z0 + 0.24), (x, y1 - 0.06, z0 + 0.24), 0.08, 0.10, VECCHIO * 0.8, materiale="legno", spacchi=1)
    trave(c, (x0 + 0.22, (y0 + y1) / 2, z0 + 0.24), (x1 - 0.22, (y0 + y1) / 2, z0 + 0.24), 0.09, 0.09, VECCHIO * 0.8, materiale="legno", spacchi=1)
    trave(c, (x0 + 0.62, y0 + 0.10, z1 + 0.025), (x0 + 0.62, y1 - 0.10, z1 + 0.025), 0.06, 0.055, VECCHIO * 0.7, materiale="legno", spacchi=0)  # il fermo
    for i, (h, dx) in enumerate(((0.0, 0.0), (0.024, 0.012), (0.052, -0.010))):  # la lastra che si apre a libro
        pv.blocco(c, "ardesia", (0.62, 0.46, 0.020), lambda p, h=h, dx=dx, i=i: np.stack([x0 + 0.68 + dx + p[:, 0], y0 + 0.16 + p[:, 1], z1 + h + p[:, 2] + (0.05 * p[:, 0] if i == 2 else 0)], 1), 0.004, 0.10, 0.002, 0.005, BLU * c.a_caso(0.95, 1.35), dentro=0.1)
    t = np.array([x0 + 1.62, y0 + 0.30, z1 + 0.066])
    manico(c, t, t + (0.36, 0.08, -0.045), 0.017, VECCHIO * 1.05)
    d = np.array([-0.21, 0.98, 0])
    pv.tornito(c, [(0, -0.085), (0.052, -0.085), (0.062, -0.05), (0.064, 0.05), (0.054, 0.085), (0, 0.085)], lambda p: p[:, 2:3] * d + p[:, :1] * np.array([0.98, 0.21, 0]) + p[:, 1:2] * np.array([0, 0, 1.0]) + t, "legno", BRUNO * 1.1, 12 if orti.LONTANO else 22)
    a = np.array([x0 + 2.05, y0 + 0.24, z1 + 0.012])
    pv.blocco(c, "ferro", (0.20, 0.095, 0.012), lambda p: np.stack([a[0] + p[:, 0], a[1] + (p[:, 1] - 0.0475) * (1 - p[:, 0] * 2.2), a[2] + p[:, 2] * (0.4 + p[:, 0] * 3)], 1), 0.002, 0.05, 0.0005, 0.001, FERRO * 1.4)
    manico(c, a + (0.19, 0, 0.012), a + (0.34, 0, 0.016), 0.014, VECCHIO)
    # mazza e leva appoggiate alla gamba, a portata di chi va ai blocchi
    giu, su = np.array([x1 + 0.12, y0 + 0.10, z0 + 0.09]), np.array([x1 + 0.03, y0 + 0.22, z0 + 0.92])
    manico(c, giu, su, 0.019, VECCHIO)
    pv.blocco(c, "ferro", (0.075, 0.20, 0.080), giu - (0.037, 0.10, 0.045), 0.008, 0.08, 0.001, 0.003, FERRO * 1.1)
    pv.filo(c, np.array([(x1 + 0.10, y0 + 0.50, z0), (x1 + 0.05, y0 + 0.50, z0 + 0.6), (x1 + 0.02, y0 + 0.50, z0 + 1.05), (x1 - 0.03, y0 + 0.50, z0 + 1.16)]), 0.013, "ferro", FERRO, 6)


# ---------------------------------------------------------------- il muretto degli scarti

def muretto(c, da, a):
    """A secco, coi pezzi che nessuno vuole: due facce di scaglie grosse posate in piano a gradini lungo lo scivolo, e sopra le piu' pesanti."""
    tratto = LUNGO / 7
    for faccia, k0 in ((0, -1.02), (1, -1.28)):
        t = da * LUNGO
        while t < a * LUNGO - 0.05:
            w = c.a_caso(0.36, 0.78)
            i = min(int(t / tratto), 6)
            alto = 1.0 + 0.22 * (i % 3) + c.a_caso(-0.05, 0.02)
            piede = 3.5 + 10.5 * (t + w * 0.5) / LUNGO
            z = -0.16
            while z < alto - 0.04:
                h = min(c.a_caso(0.13, 0.27), alto - z)
                l, prof = w * c.a_caso(0.85, 1.12), c.a_caso(0.26, 0.36)
                k = k0 * MEZZA + (0.15 if faccia == 0 else -0.15) * -1 + c.a_caso(-0.02, 0.02)
                k = (k0 * MEZZA - prof / 2) if faccia == 0 else (k0 * MEZZA + prof / 2 - 0.02)
                xy = BASSO + U * (t + w / 2 + c.a_caso(-0.04, 0.04)) + L * (k + c.a_caso(-0.015, 0.015))
                sasso(c, (*xy, piede + z), (l, prof, h - 0.006), math.atan2(U[1], U[0]) + c.a_caso(-0.07, 0.07), c.a_caso(-0.03, 0.03),
                      "scisto" if c.caso.random() < 0.72 else "pietra_licheni", c.a_caso(0.80, 1.12), 0.16, 0.25 * math.exp(-(z + 0.1) / 0.3) * c.a_caso(0, 1) if faccia else 0.05)
                z += h
            t += w
    t = da * LUNGO
    while t < a * LUNGO - 0.1:
        w = c.a_caso(0.38, 0.75)
        i = min(int(t / tratto), 6)
        xy = BASSO + U * (t + w / 2) - L * MEZZA * 1.15
        sasso(c, (*xy, 3.5 + 10.5 * (t + w / 2) / LUNGO + 0.93 + 0.22 * (i % 3)), (w, 0.60, c.a_caso(0.08, 0.13)), math.atan2(U[1], U[0]) + c.a_caso(-0.05, 0.05), c.a_caso(-0.05, 0.05), "scisto", c.a_caso(0.85, 1.1), 0.2, c.a_caso(0, 0.3))
        t += w


def ciglio(c):
    """Lo scarto buttato sull'orlo: pezzi grossi mezzi affondati, che fermano chi scarica la carriola."""
    for x in np.arange(57.3, 69.8, 0.42):
        for _ in range(2):
            s = c.a_caso(0.22, 0.60)
            sasso(c, (x + c.a_caso(-0.2, 0.2), 26.72 + c.a_caso(-0.24, 0.16), CAVA + 0.72 + c.a_caso(-0.1, 0.12)), (s * 1.4, min(s, 0.45), s * c.a_caso(0.35, 0.7)), c.a_caso(0, 3.14), c.a_caso(-0.35, 0.35), "scisto" if c.caso.random() < 0.7 else "pietra_licheni", c.a_caso(0.8, 1.1), 0.22, 0.1)


def piazzale(c):
    """L'arrivo dello scivolo: lastre spesse, rotte dove le slitte si fermano."""
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    pv.lastricato(a, 40.0, 43.38, 4.42, 10.4, 3.5, (0.55, 0.95), (0.6, 1.4), 0.10, 0.92, muschio=lambda x, y: 0.10)
    for m, v in a.parti.items():
        for p, f, uv, col, l in v:
            x, y = p[:, 0].mean(), p[:, 1].mean()
            t, k = (np.array([x, y]) - BASSO) @ U, (np.array([x, y]) - BASSO) @ L
            if t > 0.05 and abs(k) < MEZZA + 0.1 or k > MEZZA + 0.35:
                continue
            c.parti["scisto" if m == "lastra" else m].append((p, f, uv * pv.LATI[m] / pv.LATI["scisto" if m == "lastra" else m], col, l))


# ---------------------------------------------------------------- la pineta

def forno(c):
    """Il forno della pece: argilla su un piede di sassi, sfiato in cima, bocca bassa verso il sentiero, canaletto di pietra e giara."""
    x, y = 73.0, 62.2
    n, m = (14, 6) if orti.LONTANO else (72, 34)
    a, h = np.meshgrid(np.linspace(0, 2 * math.pi, n), np.linspace(0, 1, m), indexing="ij")
    p3 = np.stack([np.cos(a).ravel() * 1.2, h.ravel() * 1.7, np.sin(a).ravel() * 1.2], 1)
    gobbe = 0.045 * frattale(p3, 0.9, 701, 3) + 0.012 * rumore(p3, 5, 702)
    r = 0.97 - 0.42 * h.ravel() ** 1.5 + gobbe
    # la bocca guarda a sud, verso il sentiero
    da_bocca = np.abs((a.ravel() - 1.5 * math.pi + math.pi) % (2 * math.pi) - math.pi)
    bocca = (da_bocca < 0.20) & (h.ravel() < 0.27)
    r = np.where(bocca, r - 0.40, r)
    p = np.stack([x + np.cos(a).ravel() * r, y + np.sin(a).ravel() * r, PINETA - 0.05 + h.ravel() * 1.72], 1)
    fumo = np.exp(-((1 - h.ravel()) / 0.16) ** 2) * 0.6 + np.exp(-(da_bocca / 0.42) ** 2) * np.exp(-((h.ravel() - 0.32) / 0.22) ** 2) * 0.6
    col = np.array([0.86, 0.60, 0.42]) * (0.9 + 0.2 * frattale(p3, 1.4, 703, 3))[:, None] * (1 - np.clip(fumo, 0, 0.85))[:, None]
    col = np.where(bocca[:, None], np.array([0.07, 0.055, 0.05]), col)
    from corderia import griglia
    uv = np.stack([a.ravel() * 0.9, h.ravel() * 1.7], 1).reshape(n, m, 2)
    griglia(c, "calce", p.reshape(n, m, 3), uv, col.reshape(n, m, 3))
    pv.tornito(c, [(0.56, 1.64), (0.50, 1.70), (0.36, 1.68), (0.33, 1.50), (0.0, 1.45)], lambda q: q + (x, y, PINETA - 0.03), "calce", np.array([0.20, 0.15, 0.12]), 12 if orti.LONTANO else 36)
    for giro, (z, quanti, s) in enumerate(((-0.06, 19, 0.34), (0.14, 21, 0.28), (0.31, 20, 0.22))):
        for i in range(quanti):
            t = 2 * math.pi * (i + 0.5 * (giro % 2) + c.a_caso(-0.15, 0.15)) / quanti
            if abs((t - 1.5 * math.pi + math.pi) % (2 * math.pi) - math.pi) < 0.27:
                continue
            rr = 1.00 - 0.05 * giro
            sasso(c, (x + math.cos(t) * rr, y + math.sin(t) * rr, PINETA + z), (s * c.a_caso(0.85, 1.2), 0.26, s * c.a_caso(0.6, 0.85)), t + math.pi / 2, 0, ("pietra", "pietra_licheni")[int(c.caso.integers(2))], c.a_caso(0.8, 1.05), 0.35, 0.15)
    for s in (-1, 1):  # gli stipiti e l'architrave della bocca
        sasso(c, (x + s * 0.26, y - 0.98, PINETA - 0.03), (0.17, 0.30, 0.40), 0, 0, "pietra", 0.85, 0.15)
    sasso(c, (x, y - 0.96, PINETA + 0.36), (0.72, 0.32, 0.16), 0, 0, "pietra", 0.80, 0.15)
    for i in range(4):  # il canaletto
        yy = y - 1.22 - i * 0.27
        for s in (-1, 1):
            sasso(c, (x + s * 0.13, yy, PINETA - 0.03), (0.12, 0.26, 0.17 - 0.012 * i), c.a_caso(-0.04, 0.04), 0, "pietra", c.a_caso(0.8, 1.0), 0.18)
    pv.blocco(c, "calce", (0.16, 1.12, 0.03), (x - 0.08, y - 2.22, PINETA + 0.035), 0.004, 0.2, 0.002, 0.004, (0.24, 0.13, 0.06), fibra=1)
    pv.tornito(c, [(0, 0), (0.13, 0), (0.20, 0.09), (0.225, 0.20), (0.19, 0.31), (0.135, 0.355), (0.165, 0.39), (0.145, 0.395), (0.115, 0.35), (0.0, 0.30)], lambda q: q + (x, y - 2.44, PINETA - 0.16), "calce", np.array([0.62, 0.34, 0.21]), 12 if orti.LONTANO else 32)


def portone(c):
    """Due spalle di pietra, un arco ribassato e due ante di tavole grosse con cinque traverse di ferro. E' la fine della strada."""
    import vedetta
    posa = lambda y0, x, z=PINETA: vedetta.verso("ovest", y0, x, z)
    k = dict(pezzo=(0.24, 0.62), corso=(0.18, 0.32), scelta=lambda caso: "pietra" if caso.random() < 0.7 else "pietra_licheni")
    # la faccia che si vede guarda a ponente; `verso` corre da nord a sud
    vedetta.muratura(c, 4.8, 4.6, posa(62.4, 90.0), buchi=((0.8, 4.0, 0.0, 3.6),), **k)
    vedetta.muratura(c, 0.8, 3.0, vedetta.verso("sud", 90.0, 61.6, PINETA), **k)
    vedetta.muratura(c, 0.8, 3.0, vedetta.verso("nord", 90.8, 58.4, PINETA), **k)
    pv.arco(c, 3.2, 2.70, 0.86, 0.50, lambda p: vedetta.verso("ovest", 60.0, 90.0, PINETA)(p + (0, -0.05, 0)), conci=15, alto=0.44)
    for y in np.arange(57.7, 62.3, 0.62):
        sasso(c, (90.4, y + 0.3, PINETA + 4.55), (0.86, 0.60, 0.14), c.a_caso(-0.03, 0.03), 0, "scisto", c.a_caso(0.85, 1.05), 0.15, 0.2)
    for s in (-1, 1):
        y = 60.0
        while abs(y - 60.0) < 1.56:
            w = c.a_caso(0.18, 0.27)
            a, b = (y, y + w) if s > 0 else (y - w, y)
            alto = 2.72 + 0.86 * (1 - (abs((a + b) / 2 - 60) / 1.6) ** 2) - 0.05
            pv.blocco(c, "quercia_argento", (0.075, w - 0.008, alto), (90.24, a + 0.004, PINETA + 0.03), 0.006, 0.8 if orti.LONTANO else 0.2, 0.002, 0.004, ARGENTO * np.array([0.80, 0.68, 0.55]) * c.a_caso(0.75, 1.0), fibra=2, dentro=0.2)
            y += s * w
        for z in (0.42, 1.45, 2.48):
            pv.blocco(c, "ferro", (0.014, 1.38, 0.085), (90.228, 60.03 if s > 0 else 58.59, PINETA + z), 0.003, 0.4, 0.0006, 0.002, FERRO)
            if not orti.LONTANO:
                for d in np.arange(0.14, 1.4, 0.24):
                    borchia(c, (90.228, 60 + s * d, PINETA + z + 0.042), (-1, 0, 0), 0.022)
        pv.anello(c, np.zeros(3), 0.095, 0.012, lambda p, s=s: np.stack([90.20 + p[:, 1], 60 + s * 0.20 + p[:, 0], PINETA + 1.22 + p[:, 2]], 1), "ferro", FERRO * 1.2, 20, 6)
    trave(c, (90.17, 58.7, PINETA + 1.02), (90.17, 61.3, PINETA + 1.02), 0.13, 0.15, BRUNO * 0.8, materiale="legno", spacchi=3)  # la stanga
    for y in (58.95, 60.0, 61.05):
        pv.blocco(c, "ferro", (0.17, 0.05, 0.19), (90.085, y - 0.025, PINETA + 0.925), 0.004, 0.2, 0.0006, 0.002, FERRO)


def alberi(cartella):
    """I dieci pini del grigio, ognuno girato a modo suo."""
    caso, posa = np.random.default_rng(66), orti.Posa()
    for i, p in enumerate(q for q in DATI["pezzi"] if q["nome"] == "tronco" and max(q["vertici"][0::3]) > 60):
        v = np.array(p["vertici"]).reshape(-1, 3)
        giu = v[v[:, 1] < v[:, 1].min() + 0.1]
        x, z, y = giu[:, 0].mean(), giu[:, 1].mean() + 0.6, -giu[:, 2].mean()
        posa.metti("pino_" + "abcd"[i % 4], x, y, z - 0.10, caso.uniform(0, 6.28), PINO * caso.uniform(0.9, 1.12))
    posa.salva(Path(cartella) / "pineta_alberi.tres")


PINO = 1.0

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"BlocchiPonente": lambda c: blocchi(c, (0, 1)), "BlocchiMezzo": lambda c: blocchi(c, (2, 3, 4)), "BlocchiMonte": lambda c: (blocchi(c, (5, 6)), lastra_in_cima(c)),
              "Lastre": lastre, "Scaglie": scaglie, "Argano": argano, "SlittaCava": slitta, "TettoiaCava": tettoia, "BancoCava": banco,
              "MurettoBasso": lambda c: muretto(c, 0.0, 3 / 7), "MurettoAlto": lambda c: muretto(c, 3 / 7, 1.0), "Ciglio": ciglio, "PiazzaleCava": piazzale, "Forno": forno, "Portone": portone}
    costruisci(lavori, 6300)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "cava.glb"), **orti.FILE)
    alberi(sys.argv[2])
