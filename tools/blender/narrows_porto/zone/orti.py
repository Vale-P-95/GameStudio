"""Gli orti della locanda sull'altopiano: muretti a secco, aiuole, rastrelliere del pesce, vasca della sorgente, scesa dalla strada.

    python3 orti.py CARTELLA_GLB CARTELLA_TRES

Scrive orti.glb (le costruzioni), orti_terra.glb (terreno e acqua) e orti_plants.tres, orti_erba.tres (che cosa cresce e dove).
Tavola approvata il 29/12/2026: assets/ai-generated/prompts/orti-corderia-vedetta-2026-12-29.md. Le misure sono quelle dei pezzi
grigi di `revisione.py`, che restano a fermare Wren. Chi lo usa: la famiglia della locanda coltiva dietro i muretti, al riparo dal
sale; i pescatori seccano il pesce dove il vento non manca mai; l'acqua viene da una sorgente che filtra dalla rupe dietro la strada.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from pezzi_interni import CORDA, assi_di, filo_grosso  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

RADICE = QUI.parents[3]
DATI = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
Q, STRADA = 19.0, 23.0
pv.LATI.update(pietra_licheni=1.9, terra_orto=1.7, quercia_argento=1.0, stoccafisso=1.0)
pv.CURVA.update(quercia_argento=1.3)
LONTANO = False
MURO_Y = 52.40  # la faccia del muro della strada: la rupe comincia appena dietro
FILO_X = 45.7  # dove esce l'acqua
ARGENTO, FRESCO = np.array([0.98, 0.97, 0.95]), np.array([1.0, 0.80, 0.60])


def scatole(nome):
    for p in DATI["pezzi"]:
        if p["nome"] == nome:
            x0, z0, a, x1, z1, b = p["scatola"]
            yield x0, x1, -b, -a, z0, z1


MURETTI = sorted((s for s in scatole("muretto dell'orto")), key=lambda s: s[2])
AIUOLE = sorted((s for s in scatole("aiuola")), key=lambda s: s[2])
VASCA = next(scatole("vasca degli orti"))
MUCCHIO = next(scatole("mucchio d'alghe"))
PALI = sorted({(round(s[0], 2), round(s[2], 2)) for s in scatole("rastrelliera del pesce") if s[1] - s[0] < 0.2}, key=lambda q: (q[1], q[0]))  # fila per fila, a due a due


# ---------------------------------------------------------------- attrezzi

def veste(c, fai, scelta, malta=0.20):
    """Fa un pezzo con la pietra del porto e la cambia: `scelta(caso)` dice il materiale di ogni sasso. Fra i sassi, buio: qui non c'e' malta."""
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    fai(a)
    for p, f, uv, col, liscio in a.parti["pietra"]:
        m = scelta(a.caso) if liscio else "pietra"
        c.parti[m].append((p, f, uv * pv.LATI["pietra"] / pv.LATI[m], col if liscio or len(f) > 40 else col * malta, liscio))
    for m, v in a.parti.items():
        if m != "pietra":
            c.parti[m] += v


def tingi(c, quanto):
    """Ritocca il colore dei vertici secondo il posto: `quanto(punti)` torna tre fattori per punto."""
    for m, v in c.parti.items():
        c.parti[m] = [(p, f, uv, col * quanto(p), l) for p, f, uv, col, l in v]


def campo(caso):
    """Sassi di campo raccolti intorno: quasi tutti coperti di licheni, qualcuno spaccato da poco e nudo."""
    return "pietra_licheni" if caso.random() < 0.82 else "pietra"


def cava(caso):
    return "pietra_licheni" if caso.random() < 0.45 else "pietra"


def sasso(c, dove, misure, gira=0.0, pende=0.0, materiale="pietra_licheni", chiara=1.0, tondo=0.4, muschio=0.0):
    """Un sasso sciolto, appoggiato e mezzo affondato. `dove`: centro della base."""
    m = np.asarray(misure, float)
    g = np.array(Matrix.Rotation(gira, 3, "Z") @ Matrix.Rotation(pende, 3, "X"))
    pv.blocco(c, materiale, m, lambda p: (p - m * (0.5, 0.5, 0)) @ g.T + np.asarray(dove, float), min(m) * tondo, max(min(m) * 0.6, 0.07), 0.006, min(m) * 0.12,
              pv.tinta_pietra(c, chiara), dentro=0.15, muschio=muschio)


def legno(c, da, a, grosso, colore=ARGENTO, storto=0.008, rastrema=0.12):
    """Un tondo di quercia scortecciato, mai dritto del tutto, con le teste chiuse."""
    t = np.linspace(0, 1, 3 if LONTANO else 9)
    p = np.asarray(da, float) + t[:, None] * (np.asarray(a, float) - np.asarray(da, float))
    p[1:-1] += c.caso.normal(0, storto, (len(t) - 2, 3))
    filo_grosso(c, p, grosso * (1 + rastrema * (0.5 - t)) * (1 + 0.04 * np.sin(t * 15 + c.a_caso(0, 6))), "quercia_argento", colore * c.a_caso(0.82, 1.05), 6 if LONTANO else 14, 0 if LONTANO else 0.004)


def lega(c, dove, asse, raggio, giri=4, corda=0.008):
    if not LONTANO:
        base, _ = assi_di((0, 0, 0), asse)
        a = np.linspace(0, 2 * math.pi * giri, 13 * giri)
        pv.filo(c, np.stack([(a / a[-1] - 0.5) * giri * corda * 2.1, np.cos(a) * raggio, np.sin(a) * raggio], 1) @ base + np.asarray(dove, float), corda, colore=CORDA * c.a_caso(0.7, 1.0), k=6)


def stretta(c, centro, asse, tondi, giri=4, corda=0.007, passo=2.05, fitta=18, k=6):
    """Una legatura tesa: la corda fa il giro piu' corto attorno ai legni che stringe. `tondi`: (punto, direzione, raggio) di ognuno."""
    if LONTANO:
        return
    base, _ = assi_di((0, 0, 0), asse)  # righe: asse, e due versi nel piano del giro
    n, centro, punti = base[0], np.asarray(centro, float), []
    for dove, verso, raggio in tondi:
        d = np.asarray(verso, float) / np.linalg.norm(verso)
        a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        u = np.cross(d, (0.31, 0.52, 0.79))
        u /= np.linalg.norm(u)
        q = np.asarray(dove, float) + (raggio + corda * 0.8) * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * np.cross(d, u))
        q = q - ((q - centro) @ n / (d @ n))[:, None] * d  # lungo il legno fino al piano del giro
        punti.append((q - centro) @ base[1:].T)
    punti = np.concatenate(punti)
    giro = punti[ConvexHull(punti).vertices]
    giro = np.r_[giro, giro[:1]]
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(giro, axis=0), axis=1))]
    s = np.linspace(0, giri, fitta * giri + 1)
    p = np.stack([np.interp(s % 1.0, lungo / lungo[-1], giro[:, k]) for k in (0, 1)], 1)
    largo = (s / giri - 0.5) * giri * corda * passo
    pv.filo(c, centro + largo[:, None] * n + p @ base[1:], corda, colore=CORDA * c.a_caso(0.7, 1.0), k=k)


# ---------------------------------------------------------------- muretti a secco

CROLLI = {0: (39.3, 0.75), 1: (37.4, 0.60), 2: (43.6, 0.95)}  # dove la cima ha ceduto, e quanto e' larga la breccia


def muretto(c, i):
    """Un muretto dell'orto: due facce che si appoggiano una all'altra, pietre lunghe in testa, lastre messe di piatto sopra.

    In un punto la cima ha ceduto e i sassi stanno ancora ai piedi, dalla parte riparata: nessuno ha avuto tempo di rimetterli.
    """
    x0, x1, y0, y1, _, alto = MURETTI[i]
    largo, h, (cx, cw) = x1 - x0, alto - Q - 0.09, CROLLI[i]
    pancia = lambda x, z: 0.030 * np.sin(x * 1.1 + i * 2) * np.sin(np.clip(z / h, 0, 1) * np.pi)

    def cede(x):
        return 0.17 * np.exp(-(((x - cx) / (cw * 0.5)) ** 4))

    def faccia(verso, y):
        def posa(p):
            x = x0 + p[:, 0] if verso > 0 else x1 - p[:, 0]
            z = p[:, 2]
            scarpa = 0.045 * (1 - z / h)  # piu' largo al piede
            return np.stack([x, y + verso * (p[:, 1] - scarpa + 0.03 - pancia(x, z)), Q - 0.08 + z * (h + 0.08 - cede(x)) / h], 1)
        return posa

    come = dict(pezzo=(0.16, 0.52), corso=(0.075, 0.175), giunta=0.016, sporge=0.030, spesso=0.19, passo=0.20, tondo=0.026, storto=0.018, sporco=0.30, muschio=lambda z: 0.32 * math.exp(-z / 0.18))
    veste(c, lambda a: pv.muro(a, largo, h, faccia(1, y0), **come), campo)
    veste(c, lambda a: pv.muro(a, largo, h, faccia(-1, y1), **come), campo)
    for x, verso in ((x0, 1), (x1, -1)):  # le teste, a pietre passanti
        for a, b in zip(*(lambda t: (t[:-1], t[1:]))(pv.corsi(c, h, 0.10, 0.19))):
            l = c.a_caso(0.26, 0.42)
            sasso(c, (x + verso * (l / 2 - 0.045), (y0 + y1) / 2, Q + a - 0.02), (l, y1 - y0 + 0.05 + 0.05 * (1 - a / h), b - a - 0.006), 0, 0, campo(c.caso), 1.02, 0.18)
    x = x0 - 0.05
    while x < x1 + 0.02:  # la copertina
        w = min(c.a_caso(0.28, 0.72), x1 + 0.05 - x)
        w = x1 + 0.05 - x if x1 + 0.05 - x - w < 0.2 else w
        m = x + w / 2
        if abs(m - cx) > cw * 0.55:
            sasso(c, (m, (y0 + y1) / 2 + c.a_caso(-0.015, 0.015), alto - 0.10 - float(cede(m))), (w - 0.014, y1 - y0 + c.a_caso(0.05, 0.12), c.a_caso(0.075, 0.11)), c.a_caso(-0.03, 0.03), c.a_caso(-0.03, 0.03), "pietra_licheni", 1.08, 0.24)
        x += w
    for k in range(7):  # i sassi caduti
        s = c.a_caso(0.12, 0.30)
        sasso(c, (cx + c.a_caso(-0.6, 0.6), y1 + c.a_caso(0.10, 0.42), Q - 0.02), (s * 1.3, s, s * 0.55), c.a_caso(0, 3), c.a_caso(-0.3, 0.3), campo(c.caso), 1.0, 0.25, 0.2)


# ---------------------------------------------------------------- muro della strada

TRATTI = [(29.8, 35.4), (35.4, 41.0), (41.0, 44.0), (44.0, 48.6), (48.6, 54.6), (54.6, 60.0)]
SCOLI = (32.6, 38.9, 52.6)  # buchi al piede del parapetto: la terra dietro deve poter scolare


def bagnato(p):
    """Quanta acqua passa su quel punto del muro, da 0 a 1: sotto la sorgente e sotto gli scoli."""
    giu = np.clip((20.9 - p[:, 2]) / 1.2, 0, 1)
    q = np.exp(-(((p[:, 0] - FILO_X) / (0.22 + 0.45 * giu)) ** 2)) * (p[:, 2] < 21.0)
    for x in SCOLI:
        giu = np.clip((22.5 - p[:, 2]) / 3, 0, 1)
        q = np.maximum(q, 0.7 * np.exp(-(((p[:, 0] - x) / (0.09 + 0.20 * giu)) ** 2)) * (p[:, 2] < 22.5))
    return q


def frana(x, z):
    """Il rappezzo dopo una frana: un'apertura a V rovesciata, dal bordo storto, richiusa con le scaglie scure della cava."""
    largo = 1.15 + 0.62 * (z - Q) + 0.28 * math.sin(z * 5.3) + 0.18 * math.sin(z * 11 + 1)
    return abs(x - 37.6 - 0.15 * (z - Q)) < largo


def muro_intero():
    """Il muro nasce in un pezzo solo, poi ogni sasso va al suo tratto: nessuna giunta dritta da cima a fondo."""
    c = pv.Cantiere(1777 + LONTANO)
    inizio, lungo, alto = TRATTI[0][0], TRATTI[-1][1] - TRATTI[0][0], STRADA - Q + 0.35

    def posa(p):
        x, z = inizio + p[:, 0], p[:, 2]
        pancia = 0.02 + 0.040 * (1 + np.sin(x * 0.55 + 1)) * np.sin(np.clip(z / alto, 0, 1) * np.pi)
        scarpa = 0.10 * (1 - z / alto)
        onda = 0.035 * np.sin(x * 1.3) + 0.022 * np.sin(x * 3.1 + 2)  # i corsi non sono in bolla: il terreno ha ceduto
        return np.stack([x, MURO_Y - 0.04 + p[:, 1] - scarpa - pancia, Q - 0.30 + z + onda * np.sin(np.clip(z / alto, 0, 1) * np.pi)], 1)

    pv.muro(c, lungo, alto, posa, pezzo=(0.20, 0.86), corso=(0.13, 0.33), giunta=0.022, sporge=0.055, spesso=0.24, passo=0.22, tondo=0.040, storto=0.028, sporco=0.25,
            muschio=lambda z: 0.10 + 0.55 * math.exp(-z / 0.35))
    # a levante il terreno scende: la fondazione va giu' con lui, a sassi piu' grossi
    da = 50.6
    pv.muro(c, TRATTI[-1][1] - da, 2.7, lambda p: np.stack([da + p[:, 0], MURO_Y - 0.13 + p[:, 1], Q - 2.95 + p[:, 2]], 1), pezzo=(0.35, 1.05), corso=(0.22, 0.42), giunta=0.022,
            sporge=0.055, spesso=0.24, passo=0.24, tondo=0.045, storto=0.028, sporco=0.35, muschio=lambda z: 0.35)
    fatto = [{m: [] for m in pv.LATI} for _ in TRATTI]
    for p, f, uv, col, liscio in c.parti["pietra"]:
        if not (liscio and len(p) > 7):  # il fondo buio dei giunti: una striscia per ogni tratto
            for k, (a, b) in enumerate(TRATTI):
                q = p.copy()
                q[:, 0] = np.where(p[:, 0] < p[:, 0].mean(), a, b)
                q[:, 1] = MURO_Y - 0.012  # davanti alla faccia del grigio, che altrimenti si vede fra i sassi
                fatto[k]["pietra"].append((q, f, uv, col * 0.07, False))
            continue
        x, _, z = p.mean(0)
        k = next((i for i, (_, b) in enumerate(TRATTI) if x < b), len(TRATTI) - 1)
        if frana(x, z):
            m, tinta = ("lastra", 0.86) if c.caso.random() < 0.62 else ("pietra", 0.80)
        else:
            m, tinta = ("pietra_licheni", 0.98) if c.caso.random() < 0.55 else ("pietra", 0.94) if c.caso.random() < 0.8 else ("lastra", 0.95)
        if abs(x - 50.0) < 1.05 + 0.12 * math.sin(z * 7):
            tinta *= 0.80  # attorno alla scorciatoia il muro e' un po' piu' scuro di mani e stivali: le lastre chiare si leggono da lontano
        fatto[k][m].append((p, f, uv * pv.LATI["pietra"] / pv.LATI[m], col * tinta * c.a_caso(0.80, 1.06), liscio))
    return fatto


def muro_strada(c, k, tutto):
    """Quattro metri di pietra a secco che portano la strada."""
    a, b = TRATTI[k]
    c.parti = {m: v + tutto[k][m] for m, v in c.parti.items()}
    for x in SCOLI:
        if a < x < b:  # una lastra bucata e la sua gocciola
            sasso(c, (x, MURO_Y - 0.09, 22.52), (0.44, 0.42, 0.07), 0, -0.10, "lastra", 0.95, 0.25)
            for s in (-1, 1):
                sasso(c, (x + s * 0.15, MURO_Y + 0.01, 22.58), (0.12, 0.30, 0.13), 0, 0, "pietra", 0.95, 0.2)
    piede = b - a
    for _ in range(int(piede * 1.6)):  # scaglie cadute al piede
        x, s = c.a_caso(a, b), c.a_caso(0.06, 0.17)
        if not (VASCA[0] - 0.2 < x < VASCA[1] + 0.2 or 49.0 < x < 51.0):
            sasso(c, (x, MURO_Y - 0.16 - c.a_caso(0, 0.16), Q - 0.015), (s * 1.4, s, s * 0.6), c.a_caso(0, 3), 0, cava(c.caso), 0.95, 0.25, 0.3)
    tingi(c, lambda p: 1 - bagnato(p)[:, None] * (0.52, 0.44, 0.62))


def scesa(c):
    """La scorciatoia degli ortolani: lastre lunghe murate di traverso, sfalsate. Dove si mettono mani e piedi sono lisce e piu' chiare."""
    n = 10
    for i in range(n):
        z = Q + 0.34 + i * (STRADA - Q - 0.56) / (n - 1)
        x = 50.0 + (0.41 if i % 2 else -0.41) + c.a_caso(-0.04, 0.04)
        m = np.array([c.a_caso(0.64, 0.80), 0.72, c.a_caso(0.10, 0.135)])
        fuori = 0.39 + c.a_caso(-0.015, 0.02)
        giu = c.a_caso(-0.02, 0.02)
        da = len(c.parti["pietra"]) + len(c.parti["lastra"])
        materiale = "lastra" if i in (3, 8) else "pietra"  # due le hanno gia' cambiate
        pv.blocco(c, materiale, m, lambda p, x=x, z=z, m=m, fuori=fuori, giu=giu: np.stack(
            [x - m[0] / 2 + p[:, 0] + 0.03 * np.sin(p[:, 1] * 9 + x * 7), MURO_Y - fuori + p[:, 1] + 0.05 * ((p[:, 0] / m[0] - 0.5) * 2) ** 2,
             z - m[2] + p[:, 2] + giu * (p[:, 0] - m[0] / 2) - 0.014 * np.exp(-((p[:, 0] - m[0] / 2) / 0.16) ** 2) * (p[:, 2] > m[2] * 0.5)], 1),
            0.026, 0.09, 0.003, 0.010, pv.tinta_pietra(c, 0.98), dentro=0.12)
        assert len(c.parti["pietra"]) + len(c.parti["lastra"]) == da + 1
        p, f, uv, col, l = c.parti[materiale][-1]
        liscia = np.clip((p[:, 2] - z + 0.02) / 0.02, 0, 1) * np.exp(-(((p[:, 0] - x) / 0.20) ** 2)) * np.clip((MURO_Y - p[:, 1]) / 0.05, 0, 1)
        c.parti[materiale][-1] = (p, f, uv, col * (1 + 0.30 * liscia[:, None]), l)


# ---------------------------------------------------------------- vasca, gronda, canaletta

TACCA = 46.42  # dove l'acqua trabocca
CANALE = [(TACCA, 51.27), (TACCA + 0.10, 50.7), (47.62, 49.4), (47.72, 44.0), (47.60, 40.6), (46.4, 39.2), (45.66, 38.95)]


def lungo_canale(passo):
    p = np.array(CANALE)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(2, int(s[-1] / passo)))
    q = np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)
    for _ in range(int(0.5 / passo)):  # gli angoli si arrotondano
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def vasca(c):
    """Un masso solo, scavato a scalpello: orlo consumato dai secchi, la tacca da cui trabocca, verde dove e' sempre bagnato."""
    x0, x1, y0, y1, _, alto = VASCA
    cx, cy, a, b = (x0 + x1) / 2, (y0 + MURO_Y) / 2, (x1 - x0) / 2, (MURO_Y - y0) / 2
    n = 40 if LONTANO else 168
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False)

    def giro(k):
        """Rettangolo con gli angoli tondi: quanto e' lontano l'orlo in ogni direzione."""
        ca, sa = np.cos(ang), np.sin(ang)
        r = (np.abs(ca / k[0]) ** 9 + np.abs(sa / k[1]) ** 9) ** (-1 / 9)
        return ca * r, sa * r

    fitto = 1 if LONTANO else 3
    anelli = [(0.0, -0.06, 1), (0.0, 0.10, 1), (0.0, 0.25, 1), (0.005, 0.40, 1), (0.01, alto - Q - 0.05, 1), (0.035, alto - Q - 0.012, 0), (0.07, alto - Q, 0), (0.12, alto - Q - 0.006, 0),
              (0.155, alto - Q - 0.04, 0), (0.175, 0.42, 2), (0.20, 0.28, 2), (0.26, 0.20, 2), (0.40, 0.17, 2)]
    if fitto > 1:
        t = np.arange(0, len(anelli) - 1 + 1e-6, 1 / fitto)
        q = np.array(anelli)
        anelli = np.stack([np.interp(t, np.arange(len(q)), q[:, k]) for k in range(3)], 1)
    punti, colori = [], []
    for dentro, z, _ in anelli:
        X, Y = giro((a - dentro, b - dentro))
        p = np.stack([cx + X, cy + Y, np.full(n, Q + z)], 1)
        colpi = pv.onda(p * (1, 1, 1.6), 5, 0.14) * 0.007 + pv.onda(p, 6, 0.6) * 0.016 + 0.004 * np.sin((p[:, 0] + p[:, 1]) * 60 + p[:, 2] * 85)  # i segni dello scalpello, in diagonale
        fuori = np.stack([X, Y], 1) / np.linalg.norm(np.stack([X, Y], 1), axis=1, keepdims=True)
        p[:, :2] += fuori * colpi[:, None] * (1 if z < 0.55 else 0.4)
        orlo = np.exp(-((z - 0.62) / 0.05) ** 2)
        davanti = np.clip(-(Y / b) * 3 - 1.5, 0, 1)
        p[:, 2] -= orlo * davanti * (0.085 * np.exp(-(((p[:, 0] - TACCA) / 0.07) ** 4)) + 0.022 * np.exp(-(((p[:, 0] - cx + 0.35) / 0.40) ** 2)))
        cola = np.exp(-(((p[:, 0] - TACCA) / 0.11) ** 2)) * davanti
        verde = np.clip(0.75 * cola + 0.65 * (dentro > 0.13) + 0.95 * np.exp(-(z / 0.21) ** 2) * (dentro < 0.1) + 0.25 * pv.onda(p, 9, 0.4), 0, 0.85)[:, None]
        tinta = np.array([0.44, 0.38, 0.29]) * (1 + 0.22 * pv.onda(p, 8, 0.5) + 0.14 * orlo * davanti)[:, None]
        colori.append(tinta * (1 - verde) + np.array([0.13, 0.15, 0.06]) * verde)
        punti.append(p)
    m = len(anelli)
    p, col = np.concatenate(punti), np.concatenate(colori)
    f = np.array([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.stack(punti)[:, 0], axis=0), axis=1))]
    giri = 2 * (2 * a + 2 * b)
    uv = np.array([[(j / n * giri / 2, s[i]), ((j + 1) / n * giri / 2, s[i]), ((j + 1) / n * giri / 2, s[i + 1]), (j / n * giri / 2, s[i + 1])] for i in range(m - 1) for j in range(n)])
    c.aggiungi("pietra", p, f, uv, col)
    fondo = [(cx - a + 0.36, cy - b + 0.30), (cx + a - 0.36, cy - b + 0.30), (cx + a - 0.36, cy + b - 0.30), (cx - a + 0.36, cy + b - 0.30)]
    c.aggiungi("pietra", [(x, y, Q + 0.175) for x, y in fondo], [[0, 1, 2, 3]], np.array([fondo]), (0.24, 0.27, 0.15))
    for x in (x0 + 0.05, x1 - 0.05):  # due zeppe la tengono in piano
        sasso(c, (x, y0 + 0.05, Q - 0.03), (0.30, 0.22, 0.13), c.a_caso(-0.3, 0.3), 0, "pietra", 0.8, 0.2, 0.5)
    # la gronda: un blocco scavato a canale, che esce dal muro
    for m_, d in (((0.34, 0.60, 0.11), (FILO_X - 0.17, MURO_Y - 0.40, Q + 1.70)), ((0.095, 0.58, 0.13), (FILO_X - 0.17, MURO_Y - 0.385, Q + 1.79)), ((0.095, 0.58, 0.13), (FILO_X + 0.075, MURO_Y - 0.385, Q + 1.79)),
                  ((0.42, 0.40, 0.14), (FILO_X - 0.21, MURO_Y - 0.17, Q + 1.92))):
        pv.blocco(c, "pietra", m_, d, 0.030, 0.08, 0.004, 0.010, np.array([0.78, 0.78, 0.68]) * c.a_caso(0.9, 1.05), dentro=0.2, muschio=0.35)
    # la canaletta: due file di pietre basse, a filo del sentiero, fino alla prima aiuola
    via = lungo_canale(0.05)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(via, axis=0), axis=1))]
    for lato in (-1, 1):
        s = c.a_caso(0, 0.1)
        while s < lungo[-1] - 0.15:
            w = c.a_caso(0.16, 0.42)
            i = np.searchsorted(lungo, min(s + w / 2, lungo[-1] - 0.06))
            d = via[min(i + 1, len(via) - 1)] - via[i - 1]
            d /= np.linalg.norm(d)
            if c.caso.random() > 0.05:
                sasso(c, (*(via[i] + lato * 0.145 * np.array([-d[1], d[0]])), Q - 0.085), (w - 0.012, c.a_caso(0.10, 0.15), c.a_caso(0.105, 0.125)), math.atan2(d[1], d[0]) + c.a_caso(-0.04, 0.04), 0,
                      "lastra" if c.caso.random() < 0.4 else "pietra_licheni", 0.92, 0.22, 0.45)
            s += w
    f = [(4 * 0 + 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(via) - 1)]
    d = np.gradient(via, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    fianco = np.stack([-d[:, 1], d[:, 0]], 1) * 0.12
    p = np.stack([np.c_[via + fianco, np.full(len(via), Q - 0.035)], np.c_[via - fianco, np.full(len(via), Q - 0.035)]], 1).reshape(-1, 3)
    c.aggiungi("lastra", p, np.array(f)[:, ::-1], p[np.array(f)[:, ::-1]][:, :, :2], (0.30, 0.31, 0.22))


# ---------------------------------------------------------------- aiuole

COLTURE = [("fave", "cavoli"), ("cavoli", "cavoli"), ("porri", "cipolle"), ("marino", "marino"), ("marino", "cavoli"), ("cipolle", "porri")]


def rilievo_aiuola(i, x, y):
    x0, x1, y0, y1, _, alto = AIUOLE[i]
    bordo = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))
    file = 0.022 * np.cos((y - y0) / (y1 - y0) * 2 * math.pi * 3)  # la terra rincalzata fra una fila e l'altra
    p = np.stack([x, y], -1).reshape(-1, 2)
    return Q + 0.115 + 0.06 * np.clip(bordo / 0.22, 0, 1) + (file + 0.020 * frattale(p, 0.22, 90 + i, 3).reshape(x.shape)) * np.clip(bordo / 0.15, 0, 1)


def aiuola(c, i):
    """Terra scura alzata, tenuta da sassi tondi di spiaggia; dove mancavano sassi hanno messo una tavola."""
    x0, x1, y0, y1, _, _ = AIUOLE[i]
    passo = 0.30 if LONTANO else 0.065
    X, Y = np.meshgrid(np.linspace(x0 + 0.03, x1 - 0.03, int((x1 - x0) / passo)), np.linspace(y0 + 0.03, y1 - 0.03, max(4, int((y1 - y0) / passo))), indexing="ij")
    p = np.stack([X, Y, rilievo_aiuola(i, X, Y)], -1).reshape(-1, 3)
    n, m = X.shape
    f = np.array([[a * m + b, (a + 1) * m + b, (a + 1) * m + b + 1, a * m + b + 1] for a in range(n - 1) for b in range(m - 1)])
    umido = 0.86 + 0.16 * pv.onda(p, 33 + i, 1.4) + 1.4 * (p[:, 2] - Q - 0.16)
    c.aggiungi("terra_orto", p, f, p[f][:, :, :2] + c.caso.random(2), np.array([1.0, 0.97, 0.93]) * np.clip(umido, 0.5, 1.2)[:, None])
    tavola = {1: (x0 + 2.2, 2.6), 3: (x1 - 4.4, 2.2), 4: (x0 + 5.0, 2.9)}.get(i)
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        lungo, s = math.hypot(bx - ax, by - ay), 0.0
        ux, uy = (bx - ax) / lungo, (by - ay) / lungo
        while s < lungo - 0.06:
            w = c.a_caso(0.12, 0.30)
            x, y = ax + ux * (s + w / 2), ay + uy * (s + w / 2)
            s += w
            if tavola and ay == by == y1 and tavola[0] - 0.05 < x < tavola[0] + tavola[1] + 0.05:
                continue
            if c.caso.random() < 0.04:
                continue
            sasso(c, (x, y, Q - 0.05), (w * 0.97, c.a_caso(0.12, 0.19), c.a_caso(0.17, 0.24)), math.atan2(uy, ux) + c.a_caso(-0.2, 0.2), c.a_caso(-0.12, 0.12),
                  ("pietra_licheni", "pietra", "lastra")[int(c.caso.choice(3, p=(0.55, 0.3, 0.15)))], c.a_caso(0.85, 1.12), 0.42, 0.25)
    if tavola:
        a, l = tavola
        pv.blocco(c, "quercia_argento", (l, 0.035, 0.20), (a, y1 - 0.01, Q - 0.03), 0.006, 0.3, 0.002, 0.006, ARGENTO * 0.86, fibra=0)
        for x in (a + 0.18, a + l - 0.22):
            legno(c, (x, y1 + 0.055, Q - 0.05), (x + 0.02, y1 + 0.06, Q + 0.27), 0.022, ARGENTO * 0.8)


def sostegni(c):
    """Le bacchette di nocciolo delle fave: legate a due a due, piu' basse del muretto."""
    x0, x1, y0, y1, _, _ = AIUOLE[0]
    meta = (x0 + x1) / 2
    for x in np.arange(x0 + 0.35, meta - 0.1, 0.52):
        for y in (y0 + 0.27, y1 - 0.27):
            legno(c, (x + c.a_caso(-0.03, 0.03), y, Q + 0.08), (x + c.a_caso(-0.05, 0.05), y + (0.08 if y < (y0 + y1) / 2 else -0.08), Q + c.a_caso(0.70, 0.77)), 0.010, FRESCO * 0.55, 0.005, 0.5)
    for y in (y0 + 0.33, y1 - 0.33):
        pv.filo(c, np.array([(x, y + 0.004 * math.sin(x * 9), Q + 0.50 + 0.015 * math.sin(x * 12)) for x in np.linspace(x0 + 0.33, meta - 0.1, 30)]), 0.004, colore=CORDA * 0.8, k=4)


# ---------------------------------------------------------------- rastrelliere

RAIL = Q + 1.785


def merluzzo(c, dove, gira, lungo, seme):
    """Un merluzzo aperto e secco, appeso per la coda: rigido, accartocciato, da una parte la carne e dall'altra la pelle."""
    nu, nv = (2, 4) if LONTANO else (8, 14)
    U, V = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")
    r = np.random.default_rng(seme)
    larga = np.interp(V, [0, 0.05, 0.10, 0.22, 0.45, 0.68, 0.86, 1.0], [0.42, 0.30, 0.13, 0.30, 0.70, 1.0, 0.92, 0.55]) * lungo * r.uniform(0.185, 0.215)
    chiuso = r.uniform(0.45, 1.05) * np.interp(V, [0, 0.12, 0.5, 1], [0.3, 1.3, 1.0, 0.75])  # quanto le due meta' si piegano una verso l'altra
    larga = larga * (1 + np.where(V > 0.14, 0.09, 0.0) * np.sin(V * 31 + seme + 2 * np.sign(U)) + 0.07 * np.sin(V * 13 + seme * 1.3))  # le pinne secche, a brandelli
    x = U * larga * np.cos(chiuso * np.abs(U) ** 0.7)
    y = np.abs(U) * larga * np.sin(chiuso * np.abs(U) ** 0.7) + 0.012 * np.sin(V * 11 + seme) * np.abs(U) + 0.02 * np.sin(V * 4 + seme)
    z = -V * lungo - 0.05 * lungo * np.abs(U) ** 2 * np.sin(V * 3) + 0.010 * np.sin(U * 5 + V * 17 + seme) * V
    z = z + np.where(V < 0.09, (0.09 - V) * 0.9 * np.abs(U) * lungo * 0.8, 0)  # la coda a forcella
    ca, sa = math.cos(gira), math.sin(gira)
    I, J = (k.ravel() for k in np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"))
    f = np.stack([I * (nv + 1) + J, I * (nv + 1) + J + 1, (I + 1) * (nv + 1) + J + 1, (I + 1) * (nv + 1) + J], 1)
    vecchio = r.uniform(0.80, 1.08)
    for faccia, scosta in (("carne", 0.004), ("pelle", -0.004)):
        q = np.stack([x, y + scosta, z], -1).reshape(-1, 3)
        q = np.stack([q[:, 0] * ca - q[:, 1] * sa, q[:, 0] * sa + q[:, 1] * ca, q[:, 2]], 1) + dove
        uv = np.stack([(U + 1) / 4 * 0.98 + 0.005 + (0 if faccia == "carne" else 0.5), V * 0.8 + r.uniform(0, 1)], -1).reshape(-1, 2)
        g = f[:, ::-1] if faccia == "carne" else f
        c.aggiungi("stoccafisso", q, g, uv[g], np.array([1.0, 0.97, 0.92]) * vecchio * (1 - 0.18 * np.abs(U.ravel()) ** 4)[:, None])


def rastrelliera(c, k):
    """Due montanti di quercia incalzati fra i sassi, due traversi legati nelle tacche, una saetta contro il vento, il pesce a coppie."""
    (x, y), (altro, fila) = PALI[2 * k], PALI[2 * k + 1]
    assert fila == y and 3 < altro - x < 4, "i due montanti non sono della stessa rastrelliera"
    x0, x1, y = x + 0.06, x + 3.66, y + 0.06
    pali, aste = [], []
    fatta_ieri = k == 3  # un traverso cambiato da poco: il legno e' ancora biondo
    for i, px in enumerate((x0, x1)):
        storto, pende = c.a_caso(-0.03, 0.03), c.a_caso(-0.03, 0.03)
        piede, testa = np.array((px, y, Q - 0.12)), np.array((px + storto, y + pende, Q + 1.93))
        pali.append((piede, testa - piede))
        legno(c, piede, testa, 0.082, ARGENTO * (0.80 if (k + i) % 3 else 1.0), 0.010, 0.18)
        n = 7
        for j in range(n):  # l'anello di sassi al piede
            a, s = j / n * 6.283 + c.a_caso(-0.2, 0.2), c.a_caso(0.16, 0.25)
            sasso(c, (px + math.cos(a) * 0.19, y + math.sin(a) * 0.19, Q - 0.05), (s * 1.15, s * 0.85, s * 0.80), a + 1.57, c.a_caso(-0.2, 0.2), campo(c.caso), 0.98, 0.42, 0.25)
    for h, sotto in ((0.925, True), (1.785, False)):
        # sta addosso ai montanti, che pendono ognuno a modo suo
        capi = [p + d * (Q + h - p[2]) / d[2] for p, d in pali]
        capi = [q + (0, -0.118, c.a_caso(-0.015, 0.015)) for q in capi]
        d = (capi[1] - capi[0]) / np.linalg.norm(capi[1] - capi[0])
        legno(c, capi[0] - d * 0.20, capi[1] + d * 0.19, 0.043, FRESCO if fatta_ieri and not sotto else ARGENTO * 0.95, 0.003, 0.15)
        aste.append((capi[0], d))
        for (p, su), q in zip(pali, capi):
            for v in (1, -1):
                stretta(c, q + (0, 0.05, 0), (0.75 * v, 0.0, 0.66), [(p, su, 0.083), (q, d, 0.047)], 3, 0.0075)
    if k in (0, 5):  # le due di testa prendono il vento: hanno la saetta
        px, v = (x0, 1) if k == 0 else (x1, -1)
        legno(c, (px + v * 0.62, y + 0.07, Q - 0.04), (px, y + 0.07, Q + 1.02), 0.040, ARGENTO * 0.75)
        p, su = pali[0 if k == 0 else 1]
        verso = np.array((-v * 0.62, 0, 1.06))
        stretta(c, (px, y + 0.03, Q + 0.94), (0, 0, 1), [(p, su, 0.083), ((px, y + 0.07, Q + 1.02), verso, 0.041)], 4)
    if k == 1:  # un montante spaccato, tenuto con due stecche e la corda
        for v in (-1, 1):
            legno(c, (x1 + v * 0.085, y + 0.02, Q + 0.42), (x1 + v * 0.085, y + 0.02, Q + 1.16), 0.024, FRESCO * 0.9, 0.003)
        for h in (0.52, 0.80, 1.06):
            stretta(c, (x1, y + 0.01, Q + h), (0, 0, 1), [(*pali[1], 0.084)] + [((x1 + v * 0.085, y + 0.02, Q + h), (0, 0, 1), 0.026) for v in (-1, 1)], 5)
    # il pesce: file mai uguali, qualcuna gia' alleggerita
    s, fine = x0 + 0.24, x1 - 0.20
    vuoto = {2: (x0 + 1.5, x0 + 2.9), 4: (x0 + 0.1, x0 + 0.9)}.get(k, (0, 0))
    while s < fine:
        if not vuoto[0] < s < vuoto[1]:
            lungo = c.a_caso(0.60, 0.80)
            # la coppia sta a cavallo del traverso: una coda per parte, addosso al legno, e sotto lo spago che le stringe insieme
            su, d = aste[1]
            asta = su + d * (s - su[0]) / d[0]
            for v in (-1, 1):
                gira = c.a_caso(-0.45, 0.45) + (0 if (v < 0) != (c.caso.random() < 0.5) else math.pi)
                merluzzo(c, asta + (v * 0.006, v * 0.049, 0.032), gira, lungo * c.a_caso(0.93, 1.05), int(c.caso.integers(1 << 30)))
            if not LONTANO:
                code = [(asta + (0, v * 0.049, -0.07), (0, 0, 1), 0.017) for v in (-1, 1)]
                stretta(c, asta + (0, 0, -0.058), (0, 0, 1), code, 4, 0.0042, fitta=12, k=4)
                stretta(c, asta + (0, 0, -0.01), d + (0, 0.10, 0), [(asta, d, 0.047)] + [(asta + (0, v * 0.052, 0), d, 0.010) for v in (-1, 1)], 2, 0.0042, fitta=14, k=4)
        s += c.a_caso(0.25, 0.36)


# ---------------------------------------------------------------- terreno e acqua

ORTO = [(30.42, 19.17), (41.32, 19.17), (50.05, 31.35), (51.9, 31.35), (51.9, 52.42), (30.42, 52.42)]
VIE = [((31.0, 39.9), (33.6, 41.6), (50, 41.7), (50, 52.2)), ((37.5, 42.4), (47.4, 41.5), (47.6, 36.4), (47.3, 35.0)), ((33.6, 41), (31.6, 37), (31.6, 23.5), (33, 22.2), (43, 22.6)),
       ((42.9, 22.6), (43.4, 28.6), (32.0, 29.0)), ((47.8, 33), (48.6, 41)), ((33, 34.7), (47.4, 34.8)), ((32, 45.95), (48.5, 45.95)), ((32, 49.0), (50, 49.6)), ((45.7, 50.6), (44.0, 49.4))]


def dentro(p, orto=ORTO):
    """Quanto un punto sta dentro il recinto degli orti (m, negativo fuori)."""
    q, segno, m = np.array(orto), np.zeros(len(p), bool), np.full(len(p), 1e9)
    for a, b in zip(q, np.roll(q, -1, 0)):
        t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None]
        m = np.minimum(m, np.linalg.norm(p - a - t * (b - a), axis=1))
        taglia = (a[1] > p[:, 1]) != (b[1] > p[:, 1])
        if a[1] != b[1]:
            segno ^= taglia & (p[:, 0] < (b[0] - a[0]) * (p[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(segno, m, -m)


def da_linea(p, linea):
    m = np.full(len(p), 1e9)
    for a, b in zip(np.array(linea[:-1], float), np.array(linea[1:], float)):
        t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None]
        m = np.minimum(m, np.linalg.norm(p - a - t * (b - a), axis=1))
    return m


def battuto(p):
    """Dove si cammina e si lavora la terra e' nuda: sentieri, corridoi fra le aiuole, sotto le rastrelliere, davanti alla vasca."""
    via = np.minimum.reduce([da_linea(p, v) for v in VIE]) - 0.62
    for x0, x1, y0, y1, *_ in AIUOLE:
        via = np.minimum(via, np.maximum(np.maximum(x0 - p[:, 0], p[:, 0] - x1), np.maximum(y0 - p[:, 1], p[:, 1] - y1)) - 0.32)
    for x, y in PALI[::2]:
        via = np.minimum(via, np.maximum(np.abs(p[:, 0] - x - 1.86) - 1.9, np.abs(p[:, 1] - y) - 0.45))
    return via + 0.30 * frattale(p, 0.8, 73, 3)


def terreno():
    """Rifa' il prato dell'altopiano: piano e battuto dentro gli orti, com'era prima al di la' dei parapetti."""
    bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments/narrows_riva/riva_porto.glb"))
    bpy.context.view_layer.update()
    vecchio = bpy.data.objects["prato_est_media"]
    v = np.array([vecchio.matrix_world @ q.co for q in vecchio.data.vertices])
    f = [tuple(q.vertices) for q in vecchio.data.polygons]
    colori = vecchio.data.color_attributes["Color"]
    letti = np.empty(len(colori.data) * 4, np.float32)
    colori.data.foreach_get("color", letti)
    col = letti.reshape(-1, 4)
    if colori.domain == "CORNER":  # il file importato tiene il colore sugli angoli
        col = np.empty((len(v), 4))
        col[[a.vertex_index for a in vecchio.data.loops]] = letti.reshape(-1, 4)
    albero = BVHTree.FromPolygons([Vector(q) for q in v], f)
    x0, y0, x1, y1 = v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max()
    righe = [np.unique(np.r_[np.arange(x0, 52.8, 0.24), np.arange(52.8, x1, 0.7), x1]), np.unique(np.r_[np.arange(y0, y1, 0.24), y1, MURO_Y + 0.02])]
    X, Y = np.meshgrid(*righe, indexing="ij")
    p = np.stack([X, Y], -1).reshape(-1, 2)
    alti, tinte, buono = np.empty(len(p)), np.empty((len(p), 4)), np.zeros(len(p), bool)
    for i, (x, y) in enumerate(p):
        colpo = albero.ray_cast(Vector((x, y, 30)), Vector((0, 0, -1)))
        if colpo[0] is None:
            colpo = albero.find_nearest(Vector((x, y, Q)))
        else:
            buono[i] = True
        alti[i] = colpo[0].z
        idx = list(f[colpo[2]])
        w = 1 / (np.linalg.norm(v[idx][:, :2] - (x, y), axis=1) + 1e-3)
        tinte[i] = (col[idx] * w[:, None]).sum(0) / w.sum()
    dove = dentro(p)
    k = sfuma(dove, -0.15, 0.55)
    nudo = 1 - sfuma(battuto(p), -0.20, 0.75)
    gobbe = np.clip(0.5 + 0.8 * frattale(p, 0.17, 75, 3), 0, 1.3) * 0.035 * (1 - nudo) + 0.010 * frattale(p, 1.1, 77, 3) * nudo + 0.012
    canale = da_linea(p, CANALE)
    gobbe = gobbe - 0.095 * (1 - sfuma(canale, 0.17, 0.34))
    muri = np.minimum(np.abs(p[:, 1] - MURO_Y), 9)
    gobbe = gobbe + 0.05 * np.exp(-((muri / 0.22) ** 2))  # la terra si accumula ai piedi del muro
    z = alti * (1 - k) + (Q + gobbe) * k
    verde = np.clip(0.42 + 0.5 * np.exp(-np.maximum(np.hypot(np.maximum(np.abs(p[:, 0] - (VASCA[0] + VASCA[1]) / 2) - (VASCA[1] - VASCA[0]) / 2, 0), np.maximum(VASCA[2] - p[:, 1], 0)), 0) / 0.25) + 0.55 * frattale(p, 0.21, 79, 3) + 0.35 * np.exp(-canale / 0.5), 0, 1)
    c = np.c_[nudo, verde, np.zeros(len(p)), np.ones(len(p))]
    c = tinte * (1 - k[:, None]) + c * k[:, None]
    buono |= dove > -0.1
    n, m = X.shape
    facce = [(a * m + b, (a + 1) * m + b, (a + 1) * m + b + 1, a * m + b + 1) for a in range(n - 1) for b in range(m - 1)]
    facce = [q for q in facce if buono[list(q)].all()]
    fatto = maglia("prato_orti", np.c_[p, z], facce, "prato", c)
    for o in list(bpy.data.objects):
        if o is not fatto:
            bpy.data.objects.remove(o)
    return BVHTree.FromPolygons([Vector(q) for q in np.c_[p, z]], facce)


def maglia(nome, v, f, materiale, colori=None, uv=None):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f])
    giri = [l.vertex_index for l in me.loops]
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", (np.asarray(uv) if uv is not None else np.asarray(v)[:, :2] / 2)[giri].astype(np.float32).ravel())
    if colori is not None:
        me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(colori, np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(bpy.data.materials.get(materiale) or bpy.data.materials.new(materiale))
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def acqua():
    """Lo specchio nella vasca, il filo che cade dalla gronda, il velo nella tacca e nella canaletta."""
    x0, x1, y0, _, _, alto = VASCA
    livello = alto - 0.075
    a, b, cx, cy = (x1 - x0) / 2 - 0.16, (MURO_Y - y0) / 2 - 0.16, (x0 + x1) / 2, (y0 + MURO_Y) / 2
    t = np.linspace(0, 2 * math.pi, 49)[:-1]
    r = (np.abs(np.cos(t) / a) ** 9 + np.abs(np.sin(t) / b) ** 9) ** (-1 / 9)
    v = np.r_[[(cx, cy, livello)], np.c_[cx + np.cos(t) * r, cy + np.sin(t) * r, np.full(48, livello)]]
    maglia("acqua_vasca", v, [(0, 1 + i, 1 + (i + 1) % 48) for i in range(48)], "pozza")
    via = lungo_canale(0.15)
    d = np.gradient(via, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    fianco = np.stack([-d[:, 1], d[:, 0]], 1) * 0.105
    v = np.stack([np.c_[via + fianco, np.full(len(via), Q - 0.022)], np.c_[via - fianco, np.full(len(via), Q - 0.022)]], 1).reshape(-1, 3)
    maglia("acqua_canaletta", v, [(2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3) for i in range(len(via) - 1)][::1], "pozza")

    def filo(nome, asse, larghi, gira):
        n = len(asse)
        lato = np.array([math.cos(gira), math.sin(gira), 0])
        v = np.stack([asse - lato * larghi[:, None] / 2, asse + lato * larghi[:, None] / 2], 1).reshape(-1, 3)
        uv = np.stack([np.tile([0, 1], n), np.repeat(np.linspace(0, 1, n), 2)], 1)
        maglia(nome, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], "filo_acqua", uv=uv)

    s = np.linspace(0, 1, 16)
    salto = Q + 1.835 - livello
    cade = np.stack([FILO_X + 0 * s, MURO_Y - 0.36 - 0.115 * s, livello + salto * (1 - s ** 2)], 1)
    for i, g in enumerate((0.0, 1.15)):
        filo(f"filo_gronda_{i}", cade, 0.105 - 0.022 * s + 0.012 * np.sin(s * 9), g)
    s = np.linspace(0, 1, 8)
    filo("filo_tacca", np.stack([TACCA + 0 * s, y0 + 0.02 - 0.055 * np.minimum(s * 4, 1), livello + 0.004 - (livello - Q + 0.02) * s ** 1.5], 1), 0.13 + 0.05 * s, 0.0)


# ---------------------------------------------------------------- che cosa cresce

class Posa:
    def __init__(self):
        self.che, self.dove = [], []

    def metti(self, che, x, y, z, gira=0.0, scala=1.0):
        self.che.append(che)
        self.dove.append(Matrix.Translation((x, z, -y)) @ Matrix.Rotation(gira, 4, "Y") @ Matrix.Scale(scala, 4))

    def salva(self, dove):
        righe = ["Transform3D(" + ", ".join(f"{m[r][c]:.4f}" for r in range(3) for c in range(3)) + "".join(f", {m[r][3]:.3f}" for r in range(3)) + ")" for m in self.dove]
        Path(dove).write_text('[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
                              '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\n'
                              'script = ExtResource("1_planting")\n'
                              "kinds = PackedStringArray(" + ", ".join(f'"{k}"' for k in self.che) + ")\n"
                              "places = Array[Transform3D]([" + ", ".join(righe) + "])\n")
        print(Path(dove).name, len(self.che), flush=True)


def semina(suolo, cartella):
    caso, orto, erba = np.random.default_rng(77), Posa(), Posa()
    for i, (x0, x1, y0, y1, _, _) in enumerate(AIUOLE):
        n = int((x1 - x0 - 0.1) / 0.90)
        for j in range(n):
            coltura = COLTURE[i][0 if j < n / 2 else 1]
            if (i, j) in ((0, 7), (0, 8), (1, 6), (3, 9), (5, 3)):
                continue  # gia' raccolto: resta la terra nuda; in fondo alla prima aiuola cresce la tidewort
            x = x0 + 0.05 + (j + 0.5) * (x1 - x0 - 0.1) / n
            orto.metti(f"{coltura}_{'abc'[int(caso.integers(3))]}", x, (y0 + y1) / 2, Q + 0.165, math.pi * int(caso.integers(2)), caso.uniform(0.94, 1.06))
    x0, x1, y0, y1, *_ = MUCCHIO
    orto.metti("mucchio_a", (x0 + x1) / 2, (y0 + y1) / 2, Q, 0.2, 1.0)
    # erba solo dove non si passa: ai piedi di muri e parapetti, lungo la canaletta, negli angoli
    p = np.c_[caso.uniform(30.5, 51.9, 24000), caso.uniform(19.2, 52.3, 24000)]
    margine = dentro(p)
    vicino = np.minimum(margine, da_linea(p, CANALE) - 0.2)
    for x0, x1, y0, y1, *_ in MURETTI:
        vicino = np.minimum(vicino, np.maximum(np.maximum(x0 - p[:, 0], p[:, 0] - x1), np.maximum(y0 - p[:, 1], p[:, 1] - y1)))
    nudo, chiazza = battuto(p), frattale(p, 0.5, 95, 3)
    ingombro = [(a - 0.1, b + 0.1, c - 0.1, d + 0.1) for a, b, c, d, *_ in (*AIUOLE, *MURETTI, VASCA, MUCCHIO)]
    for (x, y), v, m, q, z in zip(p, vicino, nudo, chiazza, margine):
        if z < 0.12 or v < 0.03 or any(a < x < b and c < y < d for a, b, c, d in ingombro) or (49.0 < x < 51.0 and y > 50.5) or da_linea(np.array([(x, y)]), CANALE)[0] < 0.25:
            continue
        orlo = math.exp(-v / 0.22)
        if caso.random() < (0.30 * orlo * (m > -0.25) + 0.10 * (m > 0.45) * (q > -0.1)):
            quota = suolo.ray_cast(Vector((x, y, 25)), Vector((0, 0, -1)))[0]
            if quota is None:
                continue
            erba.metti("festuca_" + "abc"[int(caso.integers(3))], x, y, quota.z - 0.02, caso.uniform(0, 6.28), caso.uniform(0.55, 0.95) * (1.1 if q > 0.2 else 0.85))
    for che, x, y, k in (("erica_a", 31.2, 20.0, 0.9), ("erica_b", 32.0, 19.8, 1.0), ("ginestrone_c", 40.4, 20.2, 0.8), ("erica_c", 39.6, 20.0, 1.0), ("erica_a", 48.9, 31.4, 0.9), ("ginestrone_b", 51.2, 33.6, 0.9),
                         ("erica_b", 51.3, 35.4, 1.1), ("erica_c", 51.0, 34.8, 0.9), ("ginestrone_a", 51.3, 44.0, 0.85), ("erica_a", 31.0, 51.7, 0.9), ("erica_c", 31.5, 51.9, 0.8)):
        quota = suolo.ray_cast(Vector((x, y, 25)), Vector((0, 0, -1)))[0] or Vector((x, y, Q))
        erba.metti(che, x, y, quota.z - 0.02, caso.uniform(0, 6.28), k)
    orto.salva(cartella / "orti_plants.tres")
    erba.salva(cartella / "orti_erba.tres")


# ---------------------------------------------------------------- insieme

def cassa_da_ritoccare(can, materiale, *resto, **come):
    """I blocchi delle versioni lontane, segnati come quelli veri: `veste` sceglie il materiale solo di quelli."""
    gr.cassa(can, materiale, *resto, **come)
    can.parti[materiale][-1] = (*can.parti[materiale][-1][:4], True)


FILE = dict(export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_tangents=False)


def costruisci():
    global LONTANO
    lavori = {f"Muretto{i}": (lambda c, i=i: muretto(c, i)) for i in range(3)}
    lavori |= {f"MuroStrada{i}": (lambda c, i=i: muro_strada(c, i, muro)) for i in range(len(TRATTI))}
    lavori |= {f"Aiuola{i}": (lambda c, i=i: aiuola(c, i)) for i in range(6)}
    lavori |= {f"Rastrelliera{i}": (lambda c, i=i: rastrelliera(c, i)) for i in range(6)}
    lavori |= {"Scesa": scesa, "Vasca": vasca, "Sostegni": sostegni}
    conti, far = {}, {}
    for prefisso in ("", "Lontano_"):
        LONTANO = bool(prefisso)
        if LONTANO:
            gr.alla_buona()
            pv.blocco = cassa_da_ritoccare
        muro = muro_intero()
        for i, (nome, fai) in enumerate(lavori.items()):
            c = pv.Cantiere(1300 + i)
            fai(c)
            if LONTANO:
                c.parti = {m: [(*q[:4], q[4] and len(q[0]) > 8) for q in v] for m, v in c.parti.items()}
            o = c.finisci(prefisso + nome)
            conti[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
            if not LONTANO:
                far[nome] = float(math.ceil(14 + max(o.dimensions) / 2))
    gr.alla_buona(vero=True)
    print(conti, sum(v for k, v in conti.items() if not k.startswith("L")))
    print("far_from", json.dumps(far))


if __name__ == "__main__":
    modelli, pose = Path(sys.argv[1]), Path(sys.argv[2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "orti.glb"), **FILE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    suolo = terreno()
    acqua()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "orti_terra.glb"), **FILE)
    semina(suolo, pose)
