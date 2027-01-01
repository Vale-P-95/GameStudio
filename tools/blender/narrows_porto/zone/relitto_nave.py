"""La nave spezzata sulla secca, finita: scafo con ossatura, ponte, stiva, cabina, rampa, puntelli.

    python3 relitto_nave.py USCITA.glb

Misure, quote e sezioni sono quelle grigie di relitto.py: dove Wren cammina, sale o si appoggia la forma non cambia. L'aspetto viene dalle
tavole approvate il 28/12/2026 (design/levels/narrows/relitto-secca.md). Il fasciame sta nei 7 cm di fuori, le ordinate nello spessore che
nel grigio era muro pieno: cosi' dietro ogni asse c'e' un legno che la regge e nessuna parete e' un foglio.
Coordinate della nave come in relitto.py: u da poppa a prua, w verso il porto, z in alto (1 unita' = 1,25 m).
Gli slot dei materiali stanno in MATERIE: per cambiarli basta quel dizionario.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import relitto as R  # noqa: E402
from corderia import costruisci, trave  # noqa: E402
from gru_ruota import FERRO  # noqa: E402
from pezzi_veri import onda  # noqa: E402

TORNITO = pv.tornito  # quello vero: da lontano alla_buona() toglie i torniti piccoli, qui i ciottoli
MATERIE = dict(scafo="nave_fasciame", legno="quercia_argento", ferro="ferro", sasso="pietra_licheni")
pv.LATI.update(nave_fasciame=1.0)
S = R.SCALA
GRIGIO, CALDO, UMIDO = np.array([0.80, 0.765, 0.70]), np.array([0.60, 0.47, 0.34]), np.array([0.42, 0.335, 0.25])
ROTTO = np.array([0.98, 0.93, 0.84])  # le rotture sono vecchie: appena piu' chiare del fasciame
CORSO, ASSE = 0.34, 0.056  # alto un corso, spesso il fasciame (unita' della nave)
VERO = R.vero
SALA = R.STIVA
TETTO = R.CASSERO
DENTRO = 0.2  # fin qui arriva il muro grigio: le ordinate leggere non lo passano
POPPA0, ROTTURA, PRUA0 = -6.5, 6.5, -4.5


def P(f, u, w, z):
    u, w, z = np.broadcast_arrays(*(np.asarray(a, float) for a in (u, w, z)))
    return np.stack(f(u, w, z), -1)


def dolce(z, mezza=0.3):
    """La sezione del grigio senza i suoi spigoli."""
    z = np.asarray(z, float)
    zz, kk = np.array(R.SEZIONE).T
    return sum(np.interp(z + d, zz, kk) for d in np.linspace(-mezza, mezza, 7)) / 7


def largo(u, z):
    return R.MEZZA * dolce(z) * np.minimum(1.0, 0.80 + 0.2 * (np.asarray(u, float) + 6.5) / 5.5)


def dritto_u(z):
    """Dove passa il dritto di prua."""
    return 5.3 + (np.asarray(z, float) + 0.6) * 1.2 / 4.2


def largo_prua(u, z):
    u = np.asarray(u, float)
    v = np.minimum(u, 4.9)
    base = R.MEZZA * dolce(np.asarray(z, float) + 0.9) * np.sqrt(np.clip(1 - (np.abs(v + 4.5) / 10.6) ** 2.4, 0, None))
    t = np.clip((u - 4.9) / np.maximum(dritto_u(z) - 4.9, 0.05), 0, 1)
    return base * (1 - t ** 1.5) + 0.10 * t


# ---------------------------------------------------------------- un'asse che segue una superficie

def striscia(c, m, s, pos, spesso, colore, tappi=(True, True), nv=3, passo_v=None):
    """Asse chiusa. `pos(s, v, d)` da' i punti: s lungo l'asse, v di traverso da 0 a 1, d di quanto si entra (unita' della nave)."""
    s = np.asarray(s, float)
    if orti.LONTANO:
        giro = [(0, 0), (1, 0), (1, 1), (0, 1)]
    else:
        b = 0.05
        giro = [(v, 0) for v in np.linspace(b, 1 - b, nv)] + [(1, 0.14), (1, 0.9), (1 - b, 1), (b, 1), (0, 0.9), (0, 0.14)]
    v, d = np.array(giro).T
    k, n = len(giro), len(s)
    ss, vv, dd = np.repeat(s, k), np.tile(v, n), np.tile(d, n)
    seme = int(c.caso.integers(1 << 30))
    punti = pos(ss, vv, dd * spesso)
    if not orti.LONTANO:  # la vena che si e' scavata
        fuori = pos(ss, vv, dd * spesso - 0.01) - punti
        punti = punti + fuori / 0.0125 * (onda(np.stack([ss * 0.5, vv * 1.1, dd], 1), seme, 0.7) * 0.0035 * (dd < 0.5))[:, None]
    q = punti.reshape(n, k, 3)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, 0], axis=0), axis=1))]
    largo_ = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 1) - q, axis=2).mean(0))]
    i, j = (a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij"))
    f = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], 1)
    uv = np.stack([np.stack([largo_[j], lungo[i]], 1), np.stack([largo_[j + 1], lungo[i]], 1), np.stack([largo_[j + 1], lungo[i + 1]], 1), np.stack([largo_[j], lungo[i + 1]], 1)], 1)
    tono = np.asarray(colore) * c.a_caso(0.80, 1.10) * (1, c.a_caso(0.97, 1.01), c.a_caso(0.93, 1.02))
    col = tono * (1 + 0.10 * onda(punti, seme + 1, 0.6))[:, None] * np.where((vv < 0.03) | (vv > 0.97), 0.62, 1.0)[:, None]
    sposta = c.caso.random(2)
    c.aggiungi(m, punti, f, uv + sposta, col)
    for quale, tappo in zip((0, n - 1), tappi):
        if tappo:
            e = np.concatenate([q[quale], q[quale].mean(0)[None]])
            t = np.array([[a, (a + 1) % k, k] for a in range(k)])
            c.aggiungi(m, e, t, np.stack([e[t][..., 0] + e[t][..., 1], e[t][..., 2]], -1), tono * 0.9, False)


def schegge(c, m, s, verso, pos, spesso, lunghe=(0.10, 0.45), quante=5):
    """La fine di un'asse spezzata: lingue di legno che si assottigliano, smussate dal tempo."""
    if orti.LONTANO:
        quante = 2
    tagli = np.linspace(0, 1, quante + 1)
    tagli[1:-1] += c.caso.uniform(-0.35, 0.35, quante - 1) / quante
    for v0, v1 in zip(tagli, tagli[1:]):
        lunga, meta, piega = c.a_caso(*lunghe), c.a_caso(v0, v1), c.a_caso(-0.35, 0.5) * spesso
        t = np.array([0, 0.35, 0.75, 1.0]) if not orti.LONTANO else np.array([0, 1.0])
        stretta = np.interp(t, (0, 0.35, 0.75, 1), (1, 0.85, 0.42, 0.14))

        def lingua(a, v, d, v0=v0, v1=v1, meta=meta, piega=piega):
            k = (a - s) / (verso * lunga)
            stringe = np.interp(k, t, stretta)
            centro = (v0 + v1) / 2 * (1 - k) + meta * k
            return pos(a, centro + (v - 0.5) * (v1 - v0) * stringe, spesso / 2 + (d - spesso / 2) * (0.35 + 0.65 * stringe) + piega * k * k)
        striscia(c, m, s + verso * lunga * t, lingua, spesso, ROTTO, (False, True), 2)


def teste(c, dove, verso, raggio=0.021):
    """Teste di chiodo ribattute, tutte insieme."""
    if orti.LONTANO or not len(dove):
        return
    dove, n = np.asarray(dove, float), np.asarray(verso, float)
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    a = np.cross(n, (0.31, 0.2, 0.93))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(n, a)
    t = np.arange(6) * math.pi / 3
    giro = np.cos(t)[None, :, None] * a[:, None] + np.sin(t)[None, :, None] * b[:, None]
    p = np.concatenate([dove[:, None] + giro * raggio - n[:, None] * 0.004, dove[:, None] + giro * raggio * 0.7 + n[:, None] * raggio * 0.5, (dove + n * raggio * 0.62)[:, None]], 1)
    base = [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)]
    cima = [[6 + j, 6 + (j + 1) % 6, 12] for j in range(6)]
    k = np.arange(len(p))[:, None, None] * 13
    tinta = np.repeat(FERRO * c.caso.uniform(0.8, 1.5, (len(p), 1)) * (1.15, 0.9, 0.72), 13, 0)
    for f in (np.array(base), np.array(cima)):
        g = (f[None] + k).reshape(-1, f.shape[1])
        c.aggiungi(MATERIE["ferro"], p.reshape(-1, 3), g, p.reshape(-1, 3)[g][..., :2], tinta)


def passi(a, b, fitto=0.2):
    return np.linspace(a, b, max(2, int(abs(b - a) / (fitto * (5 if orti.LONTANO else 1))) + 1))


# ---------------------------------------------------------------- i fianchi

def fianco(c, f, mezza, lato, alto, fondo, u0, u1, coste, rotta, salta=lambda u, h: False, fine=None):
    """Corsi sovrapposti lungo un fianco. `alto(u)`: bordo superiore; i corsi gli sono paralleli, contati dal ponte in giu'.

    `rotta`: -1 se e' spezzato il capo u0, +1 se lo e' u1. `salta(u, h)`: dove l'apertura sopra il ponte si porta via il corso."""
    chiodi, versi = [], []
    quote = np.arange(int(-3.6 / CORSO) - 1, 20) * CORSO
    for h in quote:  # h: quanto il bordo basso del corso sta sotto il ponte; negativo sopra
        def bordo(u, v, h=h):
            z = alto(u)[0] - h - CORSO * (1 - v)
            return np.clip(z, fondo, alto(u)[1])
        prova = np.linspace(u0, u1, 60)
        vivi = (bordo(prova, 1.0) - bordo(prova, 0.0) > 0.05) & ~np.array([salta(u, h) for u in prova])
        if not vivi.any():
            continue
        # i tratti dove il corso esiste
        cambi = np.flatnonzero(np.diff(np.r_[0, vivi.astype(int), 0]))
        for a, b in zip(cambi[::2], cambi[1::2]):
            ua, ub = prova[a], prova[min(b, len(prova)) - 1]
            if ub - ua < 0.3:
                continue
            spezzato_a, spezzato_b = rotta < 0 and a == 0, rotta > 0 and b == len(prova)
            if spezzato_a:
                ua += c.a_caso(-0.12, 0.3)
            if spezzato_b:
                ub += c.a_caso(-0.3, 0.12)
            if fine is not None and b == len(prova):
                ub = float(fine(np.mean(bordo(np.array([ub]), 0.5))))

            def pos(u, v, d):
                z = bordo(u, v)
                return P(f, u, lato * (mezza(u, z) + 0.022 * (1 - v) - d), z)
            # ogni corso e' di due o tre tavole, giuntate su un'ordinata
            giunti = [g for g in sorted(c.caso.choice(coste, 2, replace=False).tolist()) if ua + 1.2 < g < ub - 1.2]
            capi = [ua, *giunti, ub]
            for k, (x, y) in enumerate(zip(capi, capi[1:])):
                primo, ultimo = k == 0 and spezzato_a, k == len(capi) - 2 and spezzato_b
                striscia(c, MATERIE["scafo"], passi(x + 0.004, y - 0.004, 0.15), pos, ASSE, GRIGIO, (not primo, not ultimo), 4)
                if primo:
                    schegge(c, MATERIE["scafo"], x + 0.004, -1, pos, ASSE)
                if ultimo:
                    schegge(c, MATERIE["scafo"], y - 0.004, 1, pos, ASSE)
            for g in coste:
                if ua + 0.1 < g < ub - 0.1:
                    for v in (0.22, 0.72):
                        x = np.array([g + c.a_caso(-0.03, 0.03)])
                        if (bordo(x, v) - fondo > 0.1).all():
                            chiodi.append(pos(x, np.array([v]), np.array([0.0]))[0])
                            versi.append(chiodi[-1] - pos(x, np.array([v]), np.array([0.1]))[0])
    teste(c, chiodi, versi)


def ordinate(c, f, mezza, lati, quali, alto, fondo, forti=()):
    """Le coste dentro il fasciame: le forti dove il grigio ha la sua ordinata, le altre a filo del muro grigio."""
    for lato in lati:
        for i, u in enumerate(quali):
            forte = any(abs(u - k) < 0.05 for k in forti)
            dentro, mezzo = (0.40, 0.11) if forte else (DENTRO + 0.03, 0.085)
            cima = alto(np.array([u]))[2]
            cima = float(np.ravel(cima)[0])
            z = passi(fondo, cima, 0.22) if not orti.LONTANO else np.linspace(fondo, cima, 6)

            def pos(a, v, d, u=u, mezzo=mezzo, dentro=dentro):
                return P(f, u + (v - 0.5) * 2 * mezzo, lato * (mezza(u, a) - ASSE - (dentro - ASSE) * d), a)
            striscia(c, MATERIE["legno"], z, pos, 1.0, CALDO * np.interp(0.5, (0, 1), (0.8, 1.05)), (True, True), 3)


def bordi_poppa(lato):
    """(quota del ponte, bordo del fasciame, cima delle ordinate) lungo la poppa."""
    def alto(u):
        u = np.asarray(u, float)
        ponte = R.ponte(u, lato * 3.5)
        murata = np.where(u > 4.4, VERO(0.9) - 1.3 * (u - 4.4), VERO(0.42))
        cima = np.where(u <= -2.4, ponte + TETTO, ponte + np.minimum(murata, VERO(0.42)))
        return ponte, cima, np.where(u <= -2.4, ponte + TETTO - 0.1, ponte + np.minimum(murata, VERO(0.42)) + 0.0)
    return alto


GRIGIE = [-6.1, -5.5, -4.3, -2.4, -0.6, 1.2, 2.8, 4.4, 5.6, 6.5]
COSTE = np.array([-6.1, -5.5, -4.9, -4.3, -3.7, -3.05, -2.4, -1.8, -1.2, -0.6, 0.0, 0.6, 1.2, 2.0, 2.8, 3.6, 4.4, 5.0, 5.6, 6.1, 6.5])


def poppa_fianco(lato):
    def fai(c):
        alto = bordi_poppa(lato)
        varco = (lambda u, h: 1.2 < u < 2.8 and h < -0.05) if lato < 0 else (lambda u, h: False)
        fianco(c, R.p, largo, lato, alto, -0.2, POPPA0, ROTTURA, COSTE, 1, varco)
        listello(c, lato)
    return fai


def poppa_coste(lato):
    def fai(c):
        alto = bordi_poppa(lato)
        ordinate(c, R.p, largo, (lato,), COSTE, alto, -0.1, GRIGIE)
        # serretta e dormiente: le travi lunghe che legano le coste e portano i bagli
        for giu, grossa in ((0.50, 0.15), (2.35, 0.11)):
            def pos(u, v, d, giu=giu, grossa=grossa):
                z = R.ponte(u, lato * 3.4) - giu - grossa * (1 - 2 * v)
                return P(R.p, u, lato * (largo(u, z) - DENTRO - 0.0 - d * 0.5), z)
            striscia(c, MATERIE["legno"], passi(-6.3, 6.25, 0.25), pos, 0.15, CALDO * 0.92, nv=3)
    return fai


def listello(c, lato):
    """Il capo di banda, le due cinte e la ringhiera della murata."""
    def cinta(u0, u1, giu, alta, grossa):
        def pos(u, v, d):
            z = R.ponte(u, lato * 3.5) - giu - alta * (0.5 - v)
            return P(R.p, u, lato * (largo(u, z) + 0.085 - d), z)
        striscia(c, MATERIE["legno"], passi(u0, u1, 0.3), pos, grossa, GRIGIO * 0.94)
    for giu in (0.14, 1.52):
        cinta(-6.5, 6.15, giu, 0.17, 0.10)
    tratti = [(-2.25, 5.0)] if lato > 0 else [(-2.25, 1.2), (2.8, 5.0)]
    for u0, u1 in tratti:
        for h, alta, largo_ in ((0.45, 0.07, 0.24), (0.9, 0.10, 0.22), (0.68, 0.08, 0.07)):
            def pos(u, v, d, h=h, alta=alta, largo_=largo_):
                z = R.ponte(u, lato * 3.5) + VERO(h) - VERO(alta) + d
                return P(R.p, u, lato * (largo(u, z) - 0.1 + (v - 0.5) * VERO(largo_)), z)
            striscia(c, MATERIE["legno"], passi(u0, u1 + c.a_caso(-0.3, 0.0), 0.3), pos, VERO(alta), GRIGIO)
        for u in np.linspace(u0 + 0.1, u1 - 0.25, max(2, round((u1 - u0) / 0.95))):
            z = R.ponte(u, lato * 3.5)
            a, b = (P(R.p, u, lato * (float(largo(u, z + h)) - 0.1), z + h) for h in (0.02, VERO(1.0)))
            trave(c, a, b, 0.13, 0.13, GRIGIO, (1, 0, 0), MATERIE["legno"])


# ---------------------------------------------------------------- tavolati

def tavolato(c, f, quota, sinistra, destra, u0, u1, colore, spesso=0.05, asse=0.17, buchi=(), rotta0=False, rotta1=False, materia=None, fitto=0.3, appoggi=(), chiodi=True):
    """Assi lungo la nave, larghe 20 cm circa, con i capi sfalsati. `buchi`: (u0, u1, w0, w1, strappato)."""
    materia = materia or MATERIE["legno"]
    prova = np.linspace(u0, u1, 90)
    a, b = sinistra(prova), destra(prova)
    w, punte, versi = a.min(), [], []
    while w < b.max() - 0.02:
        g = asse * c.a_caso(0.82, 1.2)
        w1 = min(w + g, b.max())
        centro = (w + w1) / 2
        vivi = (centro > a) & (centro < b)
        if vivi.any():
            tratti = [(prova[vivi][0], prova[vivi][-1], rotta0 and vivi[0], rotta1 and vivi[-1])]
            for bu0, bu1, bw0, bw1, strappo in buchi:
                if bw0 - 0.01 < centro < bw1 + 0.01:
                    nuovi = []
                    for x, y, r0, r1 in tratti:
                        if x < bu0:
                            nuovi.append((x, min(y, bu0), r0, strappo if y > bu0 else r1))
                        if y > bu1:
                            nuovi.append((max(x, bu1), y, strappo if x < bu1 else r0, r1))
                    tratti = nuovi

            def pos(u, v, d, w=w, w1=w1):
                x = np.clip(w + 0.003 + v * (w1 - w - 0.006), sinistra(u), destra(u))
                return P(f, u, x, quota(u, x) - d)
            for x, y, r0, r1 in tratti:
                x, y = x + (c.a_caso(-0.05, 0.3) if r0 else 0), y - (c.a_caso(-0.05, 0.3) if r1 else 0)
                if y - x < 0.12:
                    continue
                capi = [x, y]
                if y - x > 4.5:
                    capi.insert(1, c.a_caso(x + 1.5, y - 1.5))
                for k, (s, t) in enumerate(zip(capi, capi[1:])):
                    striscia(c, materia, passi(s + 0.002, t - 0.002, fitto), pos, spesso, colore, (not (r0 and k == 0), not (r1 and k == len(capi) - 2)), 3)
                if r0:
                    schegge(c, materia, x + 0.002, -1, pos, spesso, (0.08, 0.35), 3)
                if r1:
                    schegge(c, materia, y - 0.002, 1, pos, spesso, (0.08, 0.35), 3)
                for u in appoggi:
                    if chiodi and x + 0.05 < u < y - 0.05:
                        for v in (0.25, 0.75):
                            punte.append(pos(np.array([u]), np.array([v]), np.array([0.0]))[0])
                            versi.append((0, 0, 1))
        w = w1
    teste(c, punte, versi, 0.014)


BAGLI = [-6.1, -3.7, -3.05, -2.4, -1.5, -0.6, 0.3, 1.2, 2.0, 2.8, 3.6, 4.4, 5.0, 5.6, 6.25]


def baglio(c, f, u, mezza, quota, alto, grosso, giu=0.05, sporge=0.15, colore=CALDO, da=None, a=None):
    zz = quota(u, 0) - giu
    m = float(mezza(u, zz - alto / 2)) - sporge
    w0, w1 = -m if da is None else da, m if a is None else a
    trave(c, P(f, u, w0, quota(u, w0) - giu - alto / 2), P(f, u, w1, quota(u, w1) - giu - alto / 2), grosso * S, alto * S, colore, materiale=MATERIE["legno"])


def ponte_di_poppa(c):
    b = R.BOCCAPORTO
    lim = lambda s: (lambda u: s * (largo(u, R.ponte(u, s * 3.4)) - ASSE - 0.01))  # noqa: E731
    tavolato(c, R.p, R.ponte, lim(-1), lim(1), -6.45, 6.4, GRIGIO, buchi=[(b[0], b[1], b[2], b[3], False)], rotta1=True, appoggi=BAGLI)
    for u in BAGLI:
        baglio(c, R.p, u, largo, R.ponte, 0.30, 0.22)
    # la cornice del boccaporto, a filo: due mezzi bagli la portano
    for w in (b[2] - 0.07, b[3] + 0.07):
        trave(c, *(P(R.p, u, w, R.ponte(u, w) - 0.05 - 0.13) for u in (b[0] - 0.05, b[1] + 0.55)), 0.15, 0.32, CALDO, materiale=MATERIE["legno"])
    for u in (-5.5, -4.9):  # bagli interrotti dalla botola
        for w0, w1 in ((-float(largo(u, 4.6)) + 0.15, b[2] - 0.1), (b[3] + 0.1, float(largo(u, 4.6)) - 0.15)):
            baglio(c, R.p, u, largo, R.ponte, 0.30, 0.20, da=w0, a=w1)
    trave(c, *(P(R.p, b[0] - 0.07, w, R.ponte(b[0], w) - 0.18) for w in (b[2] - 0.15, b[3] + 0.15)), 0.15, 0.32, CALDO, materiale=MATERIE["legno"])


def stiva(c):
    lim = lambda s: (lambda u: s * (largo(u, 0.55) - DENTRO + 0.02))  # noqa: E731
    tavolato(c, R.p, lambda u, w: np.full(np.shape(u), SALA), lim(-1), lim(1), -6.9, 6.35, UMIDO, 0.06, 0.2, rotta1=True, appoggi=COSTE)
    for u in (6.2, 5.0):  # i madieri, in vista sotto il taglio
        m = float(largo(u, 0.4)) - 0.1
        trave(c, P(R.p, u, -m, SALA - 0.26), P(R.p, u, m, SALA - 0.26), 0.3, 0.45, UMIDO, materiale=MATERIE["legno"])
    trave(c, P(R.p, -7.0, 0, SALA - 0.36), P(R.p, 6.9, 0, SALA - 0.36), 0.42, 0.4, UMIDO * 0.9, materiale=MATERIE["legno"])


# ---------------------------------------------------------------- lo specchio di poppa

def specchio(c):
    tetto = R.ponte(-6.5, 0) + TETTO
    cima = tetto + VERO(0.35)
    chiodi, versi = [], []
    for lato in (-1, 1):
        z = cima
        while z > -0.15:
            z0 = z - CORSO
            for a, b in ((z0, z),):
                porta, finestra = lato > 0 and a < 2.9 and b > 0.4, lato > 0 and a < 6.25 and b > 5.5

                def pos(s, v, d, a=a, b=b):
                    q = a + v * (b - a)
                    fuori = largo(-6.5, q)
                    w = s * fuori
                    u = -6.5 - 0.75 * (1 - s ** 2) - 0.022 * (1 - v)
                    return P(R.p, u + d, lato * w, q)
                mezzo = float(largo(-6.5, (a + b) / 2))
                if finestra:  # sopra e sotto la finestra i corsi si fermano al telaio
                    alto_, basso_ = min(b, 5.5), max(a, 6.25)
                    for p0, p1 in ((a, alto_), (basso_, b)):
                        if p1 - p0 > 0.05:
                            striscia(c, MATERIE["scafo"], passi(0.03, 1.0, 0.06), lambda s, v, d, p0=p0, p1=p1: pos(s, (p0 + v * (p1 - p0) - a) / (b - a), d), ASSE, GRIGIO)
                    continue
                s0 = 1.66 / mezzo if porta else 0.03
                striscia(c, MATERIE["scafo"], passi(s0, 1.0, 0.06), pos, ASSE, GRIGIO, nv=4)
                for s in np.arange(0.12, 1.0, 0.2):
                    if s > s0 + 0.05:
                        for v in (0.22, 0.72):
                            g = [pos(np.array([s]), np.array([v]), np.array([d]))[0] for d in (0.0, 0.1)]
                            chiodi.append(g[0]), versi.append(g[0] - g[1])
            z = z0
    teste(c, chiodi, versi)
    # montanti dello specchio, da dentro: lo spessore del muro grigio
    for lato in (-1, 1):
        for s in (0.22, 0.52, 0.80):
            for z0, z1 in (((-0.1, 5.5), (6.25, tetto)) if lato > 0 else ((-0.1, tetto),)):
                if lato > 0 and s * 3.0 < 1.7 and z0 < 0:
                    z0 = 2.9

                def pos(a, v, d, s=s):
                    w = s * largo(-6.5, a)
                    return P(R.p, -6.5 - 0.75 * (1 - s ** 2) + ASSE + d * 0.17, lato * (w + (v - 0.5) * 0.18), a)
                striscia(c, MATERIE["legno"], passi(z0, z1, 0.3), pos, 1.0, CALDO)
    for lato in (-1, 1):  # il cantonale: chiude l'angolo fra lo specchio e il fianco
        def pos(a, v, d, lato=lato):
            return P(R.p, -6.60 + v * 0.24, lato * (largo(-6.5, a) + 0.05 - d), a)
        striscia(c, MATERIE["legno"], passi(-0.15, tetto + VERO(0.3), 0.25), pos, 0.24, GRIGIO * 0.95)
    dritto = (P(R.p, -7.35, 0, z) for z in (-0.5, tetto + 1.1))
    trave(c, *dritto, 0.4 * S, 0.5 * S, GRIGIO, R.p(1, 0)[:2] + (0,), MATERIE["legno"], passo=0.1)
    n = np.subtract(R.p(1, 0), R.p(0, 0))
    n /= np.linalg.norm(n)
    for z in (1.1, 3.3, 5.1):  # i cardini del timone perduto: fascia attorno al dritto e braccia sul fasciame
        for w in (-0.215, 0.215):
            trave(c, P(R.p, -7.62, w, z), P(R.p, -7.05, w, z), 0.02, 0.13, FERRO * 1.5 * (1.2, 0.85, 0.62), materiale="ferro")
        trave(c, P(R.p, -7.62, -0.22, z), P(R.p, -7.62, 0.22, z), 0.02, 0.13, FERRO * 1.5 * (1.2, 0.85, 0.62), materiale="ferro")
        if not orti.LONTANO:
            pv.tornito(c, [(0.03, -0.1), (0.075, -0.1), (0.075, 0.1), (0.03, 0.1), (0.03, -0.1)], lambda p, z=z: p + P(R.p, -7.69, 0, z), "ferro", FERRO * 1.4 * (1.2, 0.85, 0.62), 12)
    # il telaio della porta segata: due ritti, l'architrave e la soglia che fa da rampa
    def guancia(w):
        return -6.5 - 0.75 * (1 - (w / float(largo(-6.5, 1.6))) ** 2)
    for w in (0.32, 1.72):
        trave(c, P(R.p, guancia(w) + 0.05, w, 0.3), P(R.p, guancia(w) + 0.05, w, 2.98), 0.17, 0.42, CALDO * 1.05, n, MATERIE["legno"])
    trave(c, P(R.p, guancia(0.3) + 0.02, 0.2, 3.02), P(R.p, guancia(1.9) + 0.02, 1.95, 3.02), 0.44, 0.24, CALDO * 1.05, materiale=MATERIE["legno"])
    def soglia(u, w):
        return np.interp(u, (-8.9, -7.0, -6.4), (0.45, SALA, SALA))
    tavolato(c, R.p, soglia, lambda u: np.full(np.shape(u), 0.25), lambda u: np.full(np.shape(u), 1.65), -8.9, -6.85, CALDO, 0.06, 0.2, appoggi=(-8.6, -7.3))
    for w in (0.4, 1.5):
        trave(c, P(R.p, -8.6, w, 0.36), P(R.p, -6.7, w, SALA - 0.13), 0.12, 0.14, UMIDO, materiale=MATERIE["legno"])
    # il telaio della finestra
    for z in (5.45, 6.30):
        def pos(s, v, d, z=z):
            return P(R.p, -6.5 - 0.75 * (1 - s ** 2) - 0.05 + d, s * largo(-6.5, z), z + (v - 0.5) * 0.12)
        striscia(c, MATERIE["legno"], passi(0.06, 1.0, 0.08), pos, 0.24, GRIGIO)


# ---------------------------------------------------------------- la cabina e il cassero

def quota_tetto(u, w):
    return R.ponte(u, w) + TETTO


def cassero(c):
    u0, u1, w0 = R.CROLLO
    lim = lambda s: (lambda u: s * (largo(u, 7.0) + 0.05))  # noqa: E731
    tavolato(c, R.p, quota_tetto, lim(-1), lim(1), -7.0, -2.36, GRIGIO, 0.045, 0.17, buchi=[(u0, u1, w0, 9.0, True)], appoggi=(-6.1, -5.5, -4.3, -3.05, -2.5))
    for u in (-6.2, -5.62, -4.3, -3.4, -2.72):
        dentro = u0 < u < u1
        m = float(largo(u, 7.0)) - ASSE
        trave(c, P(R.p, u, -m, quota_tetto(u, -m) - 0.15), P(R.p, u, w0 + 0.12 if dentro else m, quota_tetto(u, w0 if dentro else m) - 0.15), 0.18, 0.22, CALDO, materiale=MATERIE["legno"])
    # la trave lunga che regge il bordo del tetto rimasto
    trave(c, P(R.p, -6.3, w0 - 0.06, quota_tetto(-6.3, w0) - 0.33), P(R.p, -2.45, w0 - 0.06, quota_tetto(-2.45, w0) - 0.33), 0.18, 0.2, CALDO, materiale=MATERIE["legno"])
    # la ringhiera: capo, corrente e ritti
    for lato in (-1, 1):
        for h, alta in ((0.95, 0.10), (0.55, 0.08), (0.14, 0.10)):
            def pos(u, v, d, h=h, alta=alta):
                z = R.ponte(u, lato * 3) + TETTO + VERO(h) - d
                return P(R.p, u, lato * (largo(u, z) - 0.1 + (v - 0.5) * 0.14), z)
            striscia(c, MATERIE["legno"], passi(-6.5, -2.4, 0.3), pos, VERO(alta), GRIGIO)
        for u in np.linspace(-6.35, -2.5, 5):
            z = float(R.ponte(u, lato * 3) + TETTO)
            trave(c, *(P(R.p, u, lato * (float(largo(u, z + h)) - 0.1), z + h) for h in (-0.55, VERO(1.05))), 0.13, 0.13, GRIGIO, (1, 0, 0), MATERIE["legno"])
        for h in (0.95, 0.55):
            def pos(s, v, d, h=h):
                z = R.ponte(-6.5, 0) + TETTO + VERO(h) - d
                return P(R.p, -6.5 - 0.75 * (1 - s ** 2) + 0.1 + (v - 0.5) * 0.14, lato * s * (largo(-6.5, z) - 0.08), z)
            striscia(c, MATERIE["legno"], passi(0.06, 1.0, 0.08), pos, 0.08, GRIGIO)
    m = float(largo(-2.45, 7))
    for h in (0.95, 0.55, 0.14):
        trave(c, *(P(R.p, -2.47, w, quota_tetto(-2.47, w) + VERO(h - 0.05)) for w in (-m, m)), 0.14, 0.11, GRIGIO, materiale=MATERIE["legno"])
    for w in np.linspace(-m + 0.15, m - 0.15, 6):
        trave(c, *(P(R.p, -2.47, w, quota_tetto(-2.47, w) + h) for h in (-0.05, VERO(1.05))), 0.13, 0.13, GRIGIO, (1, 0, 0), MATERIE["legno"])


def parete_cabina(c):
    """Assi ritte fra il ponte e il tetto, con la porta."""
    def riga(w0, w1, h0, h1):
        w = w0
        while w < w1 - 0.02:
            g = min(w1 - w, 0.19 * c.a_caso(0.8, 1.15))

            def pos(h, v, d, w=w, g=g):
                x = w + 0.003 + v * (g - 0.006)
                z = R.ponte(-2.4, x) + h
                bordo = largo(-2.4, z) - ASSE * 0.4  # arriva dentro il fasciame a ogni quota: nessuna fessura nell'angolo
                return P(R.p, -2.35 - d, np.clip(x, -bordo, bordo), z)
            striscia(c, MATERIE["scafo"], passi(h0, h1, 0.15), pos, 0.05, CALDO, nv=3)
            w += g
    m = float(largo(-2.4, 5)) + 0.06
    riga(-m, -0.62, 0.0, TETTO - 0.05)
    riga(0.62, m, 0.0, TETTO - 0.05)
    riga(-0.62, 0.62, 2.1, TETTO - 0.05)
    for lato in (-1, 1):  # il ritto d'angolo: il fianco finisce qui e la parete ci batte contro
        def pos(h, v, d, lato=lato):
            z = R.ponte(-2.4, lato * 3.4) + h
            return P(R.p, -2.66 + v * 0.36, lato * (largo(-2.4, z) + 0.05 - d), z)
        striscia(c, MATERIE["legno"], passi(-0.1, TETTO + 0.06, 0.25), pos, 0.24, GRIGIO * 0.95)
    for w in (-0.70, 0.70):
        trave(c, *(P(R.p, -2.43, w, R.ponte(-2.43, w) + h) for h in (0.0, 2.2)), 0.16, 0.26, GRIGIO, (1, 0, 0), MATERIE["legno"])
    trave(c, *(P(R.p, -2.43, w, R.ponte(-2.43, w) + 2.19) for w in (-0.85, 0.85)), 0.27, 0.17, GRIGIO, materiale=MATERIE["legno"])
    for h in (0.10, 1.25, 2.45):
        for w0, w1 in ((-m + 0.2, -0.79), (0.79, m - 0.2)) if h < 2.1 else ((-m + 0.3, m - 0.3),):
            trave(c, *(P(R.p, -2.46, w, R.ponte(-2.46, w) + h) for w in (w0, w1)), 0.10, 0.14, CALDO, materiale=MATERIE["legno"])


def tetto_caduto(c):
    """Le tavole del tetto cadute dentro: la rampa, con le due traverse che le tengono insieme."""
    def quota(u, w):
        return R.ponte(u, w) + np.interp(u, (-5.45, -3.3), (1.35, 0.02))
    w0, w1 = 1.75, 2.95
    tavolato(c, R.p, quota, lambda u: np.full(np.shape(u), w0), lambda u: np.full(np.shape(u), w1), -5.5, -3.3, GRIGIO, 0.05, 0.22, rotta0=True, appoggi=(-5.0, -3.9))
    for u in (-5.0, -3.9):
        trave(c, P(R.p, u, w0 + 0.05, quota(u, w0) - 0.10), P(R.p, u, w1 - 0.05, quota(u, w1) - 0.10), 0.14, 0.10, CALDO, materiale=MATERIE["legno"])
    for w in (w0 + 0.2, w1 - 0.2):  # il moncone di baglio su cui si sono fermate
        trave(c, P(R.p, -5.25, w, R.ponte(-5.25, w)), P(R.p, -5.25, w, quota(-5.25, w) - 0.06), 0.16, 0.16, CALDO, (1, 0, 0), MATERIE["legno"])


# ---------------------------------------------------------------- fuori: rampa, puntelli, ciottoli

def rampa(c):
    fondo = 6.45 + (R.ponte(6.45, 2.2) - R.SCOGLI) / 0.75

    def quota(u, w):
        return R.ponte(6.45, w) - 0.75 * (u - 6.45)
    lim = lambda w: (lambda u: np.full(np.shape(u), w))  # noqa: E731
    tavolato(c, R.p, quota, lim(1.5), lim(3.2), 6.42, fondo - 0.02, GRIGIO, 0.055, 0.21, rotta1=True, appoggi=np.linspace(6.9, fondo - 0.5, 5))
    for w in (1.75, 2.95):
        trave(c, P(R.p, 6.25, w, quota(6.25, w) - 0.19), P(R.p, fondo - 0.25, w, quota(fondo - 0.25, w) - 0.15), 0.16, 0.20, CALDO, materiale=MATERIE["legno"])
    for u in np.linspace(6.9, fondo - 0.5, 5):  # le traverse che tengono il piede
        trave(c, P(R.p, u, 1.55, quota(u, 1.55) + 0.015), P(R.p, u, 3.15, quota(u, 3.15) + 0.015), 0.07, 0.035, CALDO, materiale=MATERIE["legno"])


def puntelli(c):
    n = np.subtract(R.p(1, 0), R.p(0, 0))
    for u in (-5.0, -2.6, -0.4):
        su = P(R.p, u, -float(largo(u, 3.4)) - 0.03, 3.4)
        giu = P(R.p, u - 0.4, -6.4, 0.36)
        trave(c, giu, su, 0.30, 0.30, GRIGIO, n, MATERIE["legno"], passo=0.1)
        # il tacco inchiodato allo scafo e la zeppa sulla roccia
        trave(c, P(R.p, u - 0.35, -float(largo(u, 3.62)) - 0.05, 3.62), P(R.p, u + 0.35, -float(largo(u, 3.62)) - 0.05, 3.62), 0.16, 0.24, CALDO, materiale=MATERIE["legno"])
        trave(c, P(R.p, u - 0.8, -6.5, R.SCOGLI + 0.05), P(R.p, u, -6.5, R.SCOGLI + 0.05), 0.42, 0.16, UMIDO, materiale=MATERIE["legno"])


def ciottoli(c):
    """La zavorra uscita dalla rottura e i sassi che il mare ha spinto contro lo scafo: chiudono il piede."""
    def giu(f, u, w, r):
        x, y, _ = R.__dict__[f](u, w)
        misure = np.array([1.0, c.a_caso(0.7, 1.0), c.a_caso(0.6, 0.85)]) * r
        a, n = c.a_caso(0, 3.1), 2 if orti.LONTANO else 5
        gira = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        giro = np.linspace(-math.pi * 0.42, math.pi / 2, n + 1)
        profilo = np.stack([np.cos(giro).clip(0.02), np.sin(giro)], 1)
        tinta = pv.tinta_pietra(c, c.a_caso(0.9, 1.35))
        TORNITO(c, profilo, lambda p: (p * misure) @ gira * (1 + 0.06 * onda(p, int(r * 1e5), 1.5))[:, None] + (x, y, R.SCOGLI + misure[2] * 0.35), MATERIE["sasso"], tinta, 5 if orti.LONTANO else 9)
    for lato in (-1, 1):
        for u in np.arange(-6.4, 6.4, 0.16):
            giu("p", u, lato * (float(largo(u, 0.5)) + abs(c.caso.normal(0.02, 0.10))), c.a_caso(0.05, 0.16))
        for u in np.arange(-4.4, 5.3, 0.17):
            giu("q", u, lato * (float(largo_prua(u, 0.5)) + abs(c.caso.normal(0.02, 0.10))), c.a_caso(0.05, 0.16))
    for _ in range(150):
        u, w = 6.5 + abs(c.caso.normal(0, 0.55)), c.caso.normal(-1.0, 1.1)
        giu("p", u, w, c.a_caso(0.04, 0.12))
    for w in np.arange(-2.3, 1.4, 0.13):
        giu("p", 6.42 + c.a_caso(-0.05, 0.12), w, c.a_caso(0.09, 0.17))


# ---------------------------------------------------------------- la prua

def bordi_prua(u):
    u = np.asarray(u, float)
    q = R.ponte_di_prua(u)
    return q, q + np.where(u > -3.0, VERO(0.40), 0.0), q + np.where(u > -3.0, VERO(0.40), -0.05)


COSTE_PRUA = np.array([-4.4, -3.7, -3.0, -2.25, -1.5, -0.75, 0.0, 0.75, 1.5, 2.25, 3.0, 3.7, 4.4])


def prua_scafo(c):
    for lato in (-1, 1):
        fianco(c, R.q, largo_prua, lato, bordi_prua, -0.2, PRUA0, 5.3, COSTE_PRUA, -1, fine=lambda z: dritto_u(z) - 0.02)
        ordinate(c, R.q, largo_prua, (lato,), COSTE_PRUA, bordi_prua, -0.1)
        for giu in (0.12, 1.1):
            def pos(u, v, d, giu=giu):
                z = R.ponte_di_prua(u) - giu - 0.16 * (0.5 - v)
                return P(R.q, u, lato * (largo_prua(u, z) + 0.08 - d), z)
            striscia(c, MATERIE["legno"], passi(-4.2, 5.95, 0.3), pos, 0.10, GRIGIO * 0.94)
        for h, alta, largo_ in ((0.43, 0.07, 0.24), (0.75, 0.10, 0.2)):
            def pos(u, v, d, h=h, alta=alta, largo_=largo_):
                z = R.ponte_di_prua(u) + VERO(h) - d
                return P(R.q, u, lato * (largo_prua(u, z) - 0.09 + (v - 0.5) * VERO(largo_)), z)
            striscia(c, MATERIE["legno"], passi(-2.95 + c.a_caso(0, 0.5), 5.7, 0.3), pos, VERO(alta), GRIGIO)
        for u in np.arange(-2.7, 5.5, 0.95):
            z = float(R.ponte_di_prua(u))
            trave(c, *(P(R.q, u, lato * (float(largo_prua(u, z + h)) - 0.09), z + h) for h in (0.1, VERO(0.82))), 0.12, 0.12, GRIGIO, (1, 0, 0), MATERIE["legno"])
    n = np.subtract(R.q(0, 1), R.q(0, 0))
    trave(c, P(R.q, 5.25, 0, -0.7), P(R.q, 6.55, 0, 3.75), 0.40, 0.50, GRIGIO, n, MATERIE["legno"], passo=0.1)
    trave(c, P(R.q, 6.5, 0, 3.6), P(R.q, 6.9, 0, 5.5), 0.36, 0.42, GRIGIO, n, MATERIE["legno"], passo=0.1)


def prua_ponte(c):
    lim = lambda s: (lambda u: s * (largo_prua(u, R.ponte_di_prua(u)) - ASSE - 0.01))  # noqa: E731
    quota = lambda u, w=0: R.ponte_di_prua(u)  # noqa: E731
    bagli = (-4.2, -3.35, -2.6, -1.9, -1.1, -0.4, 0.4, 1.1, 1.9, 2.6, 3.4, 4.1, 4.8)
    tavolato(c, R.q, quota, lim(-1), lim(1), PRUA0, 5.75, GRIGIO, rotta0=True, appoggi=bagli)
    for u in bagli:
        baglio(c, R.q, u, largo_prua, quota, 0.18, 0.18)
    # l'asse per salire, due tavole larghe con le traverse
    def sale(u, w):
        return 0.45 + (R.ponte_di_prua(-4.4) - 0.45) * np.minimum(1.0, (u + 6.6) / 2.2)
    piatto = lambda w: (lambda u: np.full(np.shape(u), w))  # noqa: E731
    tavolato(c, R.q, sale, piatto(1.9), piatto(3.2), -6.6, -4.3, GRIGIO, 0.06, 0.32, appoggi=(-6.2, -4.7))
    for u in np.linspace(-6.2, -4.7, 5):
        trave(c, P(R.q, u, 2.0, sale(u, 0) + 0.015), P(R.q, u, 3.1, sale(u, 0) + 0.015), 0.06, 0.035, CALDO, materiale=MATERIE["legno"])
    for w in (2.1, 3.0):
        trave(c, P(R.q, -6.3, w, sale(-6.3, 0) - 0.13), P(R.q, -4.35, w, sale(-4.35, 0) - 0.13), 0.13, 0.14, CALDO, materiale=MATERIE["legno"])


# ---------------------------------------------------------------- pittura, pece, alghe: dove sta ogni colore e perche'

OCRA, GIALLO, PECE, ALGA, SALE = (np.array(v) for v in ((0.25, 0.062, 0.036), (0.40, 0.215, 0.055), (0.105, 0.078, 0.052), (0.10, 0.12, 0.035), (0.62, 0.60, 0.55)))


def nave_da_mondo(p, centro, gradi):
    c, s = math.cos(math.radians(gradi)), math.sin(math.radians(gradi))
    x, y = p[:, 0] - centro[0], p[:, 1] - centro[1]
    return (x * c + y * s) / S, (-x * s + y * c) / S, R.SCOGLI + (p[:, 2] - R.SCOGLI) / S


def vernicia(o):
    """Nel colore dei vertici del fasciame: rgb e' la tinta del legno dove alfa vale 1, la mano di colore dove alfa scende."""
    me = o.data
    if MATERIE["scafo"] not in me.materials:
        return
    n = len(me.vertices)
    p = np.empty(n * 3)
    me.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    di = np.zeros(n, bool)
    quale = [m.name == MATERIE["scafo"] for m in me.materials]
    for f in me.polygons:
        if quale[f.material_index]:
            di[list(f.vertices)] = True
    poppa = "Prua" not in o.name
    u, w, z = nave_da_mondo(p, *((R.POPPA, R.GRADI_POPPA) if poppa else (R.PRUA, R.GRADI_PRUA)))
    ponte = R.ponte(u, np.sign(w) * 3.5) if poppa else R.ponte_di_prua(u)
    giu = ponte - z
    mezza = (largo if poppa else largo_prua)(u, z)
    parete = "Parete" in o.name
    if parete:
        giu = R.ponte(u, w) - z
    fuori = (np.abs(w) > mezza - ASSE * 0.5) | ("Specchio" in o.name) & (u < -6.5 - 0.75 * (1 - np.clip(w / mezza, -1, 1) ** 2) + ASSE * 0.5)
    fuori = fuori & (not parete)
    # ogni asse ha un colore solo: il corso si legge dal centro del suo pezzo, non da ogni punto
    spigoli = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", spigoli)
    asse = np.arange(n)
    while True:  # l'etichetta piu' bassa si allarga lungo gli spigoli
        prima, (a, b) = asse.copy(), spigoli.reshape(-1, 2).T
        minimo = np.minimum(asse[a], asse[b])
        np.minimum.at(asse, a, minimo), np.minimum.at(asse, b, minimo)
        asse = asse[asse]
        if (asse == prima).all():
            break
    _, asse = np.unique(asse, return_inverse=True)
    medio = np.bincount(asse, giu) / np.bincount(asse)
    sorte = np.random.default_rng(12).uniform(-0.16, 0.16, len(medio))[asse]  # la mano tiene su un'asse e non sulla vicina
    corso = np.floor(medio[asse] / CORSO)
    if "Specchio" in o.name:  # i suoi corsi sono in piano, contati dalla cima
        corso = np.floor((R.ponte(-6.5, 0) + TETTO + VERO(0.35) - (np.bincount(asse, z) / np.bincount(asse))[asse]) / CORSO) - 9
    macchia = onda(p, 5, 1.6) * 0.5 + onda(p, 6, 0.45) * 0.45 + sorte
    riparo = np.where(w > 0, 0.14, -0.10)  # la pioggia batte da ponente
    cop, col = np.zeros(n), np.tile(PECE, (n, 1))

    def mano(dove, tinta, quanta):
        cop[dove], col[dove] = np.clip(quanta, 0, 1)[dove] if np.ndim(quanta) else quanta, tinta
    striscia_rossa, striscia_gialla = np.isin(corso, (1, -3, -7) if poppa else ()), np.isin(corso, (2, -6) if poppa else ())
    mano(fuori & striscia_rossa, OCRA, 0.42 + riparo + 0.40 * macchia)
    mano(fuori & striscia_gialla, GIALLO, 0.36 + riparo + 0.40 * macchia)
    mano(fuori & (corso >= 5), PECE, 0.42 + 0.3 * macchia + 0.05 * (giu - 1.7))
    dentro = ~fuori & (giu < 0.02) & poppa
    fascia = (corso == -1) | (corso <= -7)
    if parete:
        fascia = (giu > -0.3) | (giu < -2.3)
    mano(dentro & ~fascia, OCRA, 0.56 + 0.35 * macchia)
    mano(dentro & fascia, GIALLO, 0.50 + 0.35 * macchia)
    stiva_ = ~fuori & (giu >= 0.02)
    mano(stiva_ & (z < 2.1), PECE, 0.55 + 0.3 * macchia)
    mano(stiva_ & (z >= 2.1), SALE, 0.30 + 0.35 * macchia)
    metri = (z - R.SCOGLI) * S
    verde = np.clip(0.95 - metri / 0.9 + 0.5 * macchia, 0, 1) * np.where(w < 0, 1.0, 0.55) * fuori
    forte = verde > cop
    mano(forte, ALGA, verde)
    dati = me.color_attributes["Color"].data
    c = np.empty(n * 4)
    dati.foreach_get("color", c)
    c = c.reshape(-1, 4)
    # il velo scuro alle giunte resta anche sotto il colore
    lume = c[:, :3].mean(1, keepdims=True) / max(float(c[di, :3].mean()), 1e-3)
    con = di & (cop > 0.02)
    c[con, :3] = np.clip(col * lume.clip(0.45, 1.25), 0, 1)[con]
    c[:, 3] = 1.0
    c[con, 3] = 1 - np.clip(cop, 0, 1)[con]
    dati.foreach_set("color", c.ravel())


def chiudi(o):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()


LAVORI = {"PoppaPonente": poppa_fianco(-1), "PoppaLevante": poppa_fianco(1), "CostePonente": poppa_coste(-1), "CosteLevante": poppa_coste(1),
          "PontePoppa": ponte_di_poppa, "Stiva": stiva, "Specchio": specchio, "Cassero": cassero, "PareteCabina": parete_cabina, "TettoCaduto": tetto_caduto,
          "RampaPonte": rampa, "Puntelli": puntelli, "Ciottoli": ciottoli, "PruaScafo": prua_scafo, "PruaPonte": prua_ponte}

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci(LAVORI, 8800)
    for o in list(bpy.context.scene.objects):
        chiudi(o)
        vernicia(o)
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], **orti.FILE)
