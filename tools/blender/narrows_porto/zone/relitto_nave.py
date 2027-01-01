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

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import relitto as R  # noqa: E402
import relitto_poppa as V  # noqa: E402
import relitto_alberatura as A  # noqa: E402
import relitto_prua as B  # noqa: E402
from corderia import costruisci, trave as trave_fine  # noqa: E402
from pezzi_interni import assi_di  # noqa: E402
from pezzi_veri import onda  # noqa: E402

pv.LATI.update(albero_nave=1.0, vela_ocra=1.2, fasciame_nero=1.0, fasciame_consumato=1.0, cinta_nera=1.2, legno_scolpito=0.8, vetro_nave=1.0, colatura=1.0)
TORNITO = pv.tornito  # quello vero: da lontano alla_buona() toglie i torniti piccoli, qui i ciottoli
# superfici in assets/art/environments/narrows_porto/superfici/README.md: qui solo quale va dove
MATERIE = dict(nudo="fasciame_nudo", pece="fasciame_nero", alto="fasciame_consumato", ponte="assi_calpestate", trave="trave_relitto", sole="legno_nave",
               marcio="stiva_legno", cabina="stiva_legno", fascia="trave_relitto", intaglio="legno_scolpito", nero="cinta_nera", vetro="vetro_nave", cola="colatura", fune="corda", ferro="ferro_nave", piombo="piombo", sasso="pietra_licheni")
S = R.SCALA
# tinte sopra i materiali: 1 e' il colore del materiale
GRIGIO, CALDO, UMIDO = np.array([1.0, 0.95, 0.88]), np.array([1.0, 0.93, 0.84]), np.array([0.90, 0.84, 0.76])
ROTTO = np.array([1.0, 0.84, 0.62])  # le rotture sono vecchie: appena piu' chiare e calde del fasciame
RUGGINE = np.array([1.0, 0.86, 0.74])
CORSO, ASSE = 0.25, 0.056  # alto un corso, spesso il fasciame (unita' della nave)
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
    a = np.interp(z, *np.array(R.RIENTRO).T)
    return R.MEZZA * dolce(z) * (a + (1 - a) * np.clip((np.asarray(u, float) + 6.5) / 5.5, 0, 1))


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

def striscia(c, m, s, pos, spesso, colore, tappi=(True, True), dietro=None, smusso=0.05, orlo=None):
    """Asse chiusa. `pos(s, v, d)` da' i punti: s lungo l'asse, v di traverso da 0 a 1, d di quanto si entra (unita' della nave).

    Sei lati: la faccia, due smussi scuri che disegnano la giunta, i due fianchi, il retro (`dietro`: il suo materiale, se e' diverso)."""
    s = np.asarray(s, float)
    giro = [(0, 0), (1, 0), (1, 1), (0, 1)] if orti.LONTANO else [(smusso, 0), (1 - smusso, 0), (1, 0.3), (1, 1), (0, 1), (0, 0.3)]
    buio = np.array([1, 1, 0.8, 0.8] if orti.LONTANO else [1, 1, 0.30, 0.55, 0.55, 0.30])
    if orlo and not orti.LONTANO:  # spigolo consumato, piu' chiaro della faccia: un pezzo che sporge si legge anche in ombra
        buio[[2, 5]] = orlo
    v, d = np.array(giro, float).T
    k, n = len(giro), len(s)
    ss, vv, dd = np.repeat(s, k), np.tile(v, n), np.tile(d, n)
    punti = pos(ss, vv, dd * spesso)
    q = punti.reshape(n, k, 3)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, 0], axis=0), axis=1))]
    largo_ = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 1) - q, axis=2).mean(0))]
    tono = np.asarray(colore) * c.a_caso(0.70, 1.06) * (1, c.a_caso(0.96, 1.01), c.a_caso(0.90, 1.02))
    col = tono * np.tile(buio, n)[:, None] * (1 + 0.08 * onda(punti, int(c.caso.integers(1 << 30)), 0.9))[:, None]
    # da che parte guarda ogni faccia si decide qui: la faccia di fuori sta verso d = 0
    x0, x1 = q[n // 2 - 1 if n > 1 else 0], q[n // 2]
    gira = np.dot(np.cross(x0[1] - x0[0], x1[0] - x0[0]), x0[0] - x0[k // 2 + 1]) < 0
    sposta = c.caso.random(2)
    for mat, lati in ((m, [j for j in range(k) if not (dietro and j == k // 2)]), (dietro, [k // 2] if dietro else [])):
        if not lati:
            continue
        i, j = (x.ravel() for x in np.meshgrid(np.arange(n - 1), np.array(lati), indexing="ij"))
        f = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], 1)
        uv = np.stack([np.stack([largo_[j], lungo[i]], 1), np.stack([largo_[j + 1], lungo[i]], 1), np.stack([largo_[j + 1], lungo[i + 1]], 1), np.stack([largo_[j], lungo[i + 1]], 1)], 1)
        if gira:
            f, uv = f[:, ::-1], uv[:, ::-1]
        c.aggiungi(mat, punti, f, uv + sposta, col / np.tile(buio, n)[:, None] * 0.92 if mat is dietro and dietro else col)
    for quale, tappo in zip((0, n - 1), tappi):
        if tappo:
            t = np.array([[0, a, a + 1] for a in range(1, k - 1)])
            e = q[quale]
            if (quale == 0) != gira:
                t = t[:, ::-1]
            c.aggiungi(m, e, t, np.stack([e[t][..., 0] + e[t][..., 1], e[t][..., 2]], -1), tono * 0.8, False)


def trave(c, da, a, largo, alto, colore=CALDO, su=(0, 0, 1), materiale=None, passo=0.7, fine=False):
    """Trave squadrata con gli spigoli consumati; `fine`: quella ad ascia con gli spacchi, per i pochi legni grossi che si guardano da vicino."""
    materiale = materiale or MATERIE["trave"]
    if orti.LONTANO or fine:
        trave_fine(c, da, a, largo, alto, colore, su, materiale, **({} if orti.LONTANO else dict(passo=0.14)))
        return
    da, a = np.asarray(da, float), np.asarray(a, float)
    base, lungo = assi_di(da, a, su)
    b, L, H = min(0.022, largo * 0.2, alto * 0.2), largo / 2, alto / 2
    giro = np.array([(-L + b, -H), (L - b, -H), (L, -H + b), (L, H - b), (L - b, H), (-L + b, H), (-L, H - b), (-L, -H + b)])
    t = np.linspace(0, lungo, max(2, int(lungo / passo) + 1))
    n, k = len(t), 8
    loc = np.concatenate([np.repeat(t, k)[:, None], np.tile(giro, (n, 1))], 1)
    seme = int(c.caso.integers(1 << 30))
    loc[:, 1:] *= 1 + 0.035 * onda(loc, seme, 0.8)[:, None]
    p = loc @ base + da
    w = np.r_[0, np.cumsum(np.linalg.norm(np.roll(giro, -1, 0) - giro, axis=1))]
    i, j = (x.ravel() for x in np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij"))
    f = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], 1)
    uv = np.stack([np.stack([w[j], t[i]], 1), np.stack([w[j + 1], t[i]], 1), np.stack([w[j + 1], t[i + 1]], 1), np.stack([w[j], t[i + 1]], 1)], 1)
    tono = np.asarray(colore) * c.a_caso(0.78, 1.06)
    c.aggiungi(materiale, p, f, uv + c.caso.random(2), tono * (1 + 0.1 * onda(p, seme + 1, 0.7))[:, None])
    for e, verso in ((p[:k], -1), (p[-k:], 1)):
        g = np.array([[0, x, x + 1] for x in range(1, k - 1)])[:, ::verso]
        c.aggiungi(materiale, e, g, giro[g] + 0.5, tono * 0.85, False)


def schegge(c, m, s, verso, pos, spesso, lunghe=(0.10, 0.45), quante=4, dietro=None):
    """La fine di un'asse spezzata: lingue di legno che si assottigliano, smussate dal tempo."""
    if orti.LONTANO:
        quante = 2
    tagli = np.linspace(0, 1, quante + 1)
    tagli[1:-1] += c.caso.uniform(-0.35, 0.35, quante - 1) / quante
    for v0, v1 in zip(tagli, tagli[1:]):
        lunga, meta, piega = c.a_caso(*lunghe), c.a_caso(v0, v1), c.a_caso(-0.35, 0.5) * spesso
        t = np.array([0, 0.4, 1.0]) if not orti.LONTANO else np.array([0, 1.0])
        stretta = np.interp(t, (0, 0.35, 0.75, 1), (1, 0.85, 0.42, 0.14))

        def lingua(a, v, d, v0=v0, v1=v1, meta=meta, piega=piega):
            k = (a - s) / (verso * lunga)
            stringe = np.interp(k, t, stretta)
            centro = (v0 + v1) / 2 * (1 - k) + meta * k
            return pos(a, centro + (v - 0.5) * (v1 - v0) * stringe, spesso / 2 + (d - spesso / 2) * (0.35 + 0.65 * stringe) + piega * k * k)
        striscia(c, m, s + verso * lunga * t, lingua, spesso, ROTTO, (False, True), dietro)


def teste(c, dove, verso, raggio=0.025, k=5):
    """Teste di chiodo ribattute, tutte insieme: `k` facce l'una, il materiale fa il resto."""
    if orti.LONTANO or not len(dove):
        return
    dove, n = np.asarray(dove, float), np.asarray(verso, float)
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    a = np.cross(n, (0.31, 0.2, 0.93))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(n, a)
    t = np.arange(k) * math.tau / k
    giro = np.cos(t)[None, :, None] * a[:, None] + np.sin(t)[None, :, None] * b[:, None]
    p = np.concatenate([dove[:, None] + giro * raggio - n[:, None] * 0.003, (dove + n * raggio * 0.6)[:, None]], 1)
    g = (np.array([[j, (j + 1) % k, k] for j in range(k)])[None] + np.arange(len(p))[:, None, None] * (k + 1)).reshape(-1, 3)
    p = p.reshape(-1, 3)
    c.aggiungi(MATERIE["ferro"], p, g, p[g][..., :2], np.repeat(RUGGINE * c.caso.uniform(0.65, 1.0, (len(dove), 1)), k + 1, 0))


def passi(a, b, fitto=0.2, nodi=()):
    """Punti lungo un'asse; `nodi`: dove la forma cambia di colpo e un punto serve comunque."""
    t = np.linspace(a, b, max(2, int(abs(b - a) / (fitto * (3 if orti.LONTANO else 1))) + 1))
    return np.union1d(t, [x for x in nodi if min(a, b) + 0.02 < x < max(a, b) - 0.02]) if len(nodi) else t


# ---------------------------------------------------------------- i fianchi

def fianco(c, f, mezza, lato, alto, fondo, u0, u1, coste, rotta, salta=lambda u, h: False, fine=None, mano=lambda k: "nudo", fitto=0.55, nodi=()):
    """Corsi sovrapposti lungo un fianco. `alto(u)`: bordo superiore; i corsi gli sono paralleli, contati dal ponte in giu'.

    `rotta`: -1 se e' spezzato il capo u0, +1 se lo e' u1. `salta(u, h)`: dove l'apertura sopra il ponte si porta via il corso."""
    chiodi, versi = [], []
    for h in np.arange(int(-3.6 / CORSO) - 1, 27) * CORSO:  # h: quanto il bordo basso del corso sta sotto il ponte; negativo sopra
        def bordo(u, v, h=h):
            z = alto(u)[0] - h - (CORSO + 0.02) * (1 - v)  # due centimetri sopra il corso di sotto: nessuna fessura
            return np.clip(z, fondo, alto(u)[1])
        prova = np.linspace(u0, u1, 400)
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
                return P(f, u, lato * (mezza(u, z) + 0.032 * (1 - v) - d), z)
            # ogni corso e' di due o tre tavole, giuntate su un'ordinata
            giunti = [g for g in sorted(c.caso.choice(coste, 2, replace=False).tolist()) if ua + 1.2 < g < ub - 1.2]
            capi = [ua, *giunti, ub]
            for k, (x, y) in enumerate(zip(capi, capi[1:])):
                primo, ultimo = k == 0 and spezzato_a, k == len(capi) - 2 and spezzato_b
                m = MATERIE[mano(round(h / CORSO))]
                striscia(c, m, passi(x + 0.004, y - 0.004, fitto, nodi), pos, ASSE, GRIGIO, (not primo, not ultimo), MATERIE["marcio"])
                if primo:
                    schegge(c, MATERIE["nudo"], x + 0.004, -1, pos, ASSE, dietro=MATERIE["marcio"])
                if ultimo:
                    schegge(c, MATERIE["nudo"], y - 0.004, 1, pos, ASSE, dietro=MATERIE["marcio"])
            for g in coste:
                if ua + 0.1 < g < ub - 0.1:
                    for v in (0.28, 0.76):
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
            z = passi(fondo, cima, 0.5) if not orti.LONTANO else np.linspace(fondo, cima, 6)

            def pos(a, v, d, u=u, mezzo=mezzo, dentro=dentro):
                return P(f, u + (v - 0.5) * 2 * mezzo, lato * (mezza(u, a) - ASSE - (dentro - ASSE) * d), a)
            striscia(c, MATERIE["trave"], z, pos, 1.0, CALDO, smusso=0.14)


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


def mano_poppa(k):
    """La pece arriva fin sopra il ponte; le murate e la cabina hanno la pece consumata dal sole, con il rovere che affiora."""
    return "pece" if k >= -1 else "alto"


def poppa_fianco(lato):
    def fai(c):
        alto = bordi_poppa(lato)
        def varco(u, h):
            return (lato < 0 and 1.2 < u < 2.8 and h < -0.05) or (0.45 < h < 1.05 and any(abs(u - x) < V.MEZZO for x, stato in V.SPORTELLI if stato != "chiuso"))
        fianco(c, R.p, largo, lato, alto, -0.2, POPPA0, ROTTURA, COSTE, 1, varco, mano=mano_poppa, nodi=(-2.405, -2.395, -1.0, 4.4, 5.1))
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
            striscia(c, MATERIE["trave"], passi(-6.3, 6.25, 0.8), pos, 0.15, CALDO * 0.92)
    return fai


def listello(c, lato):
    """Il capo di banda, le due cinte e la ringhiera della murata."""
    V.cinte(c, lato)
    for u0, u1 in [(-2.25, 5.0)] if lato > 0 else [(-2.25, 1.2), (2.8, 5.0)]:
        def qui(u, h, d):
            z = R.ponte(u, lato * 3.5) + VERO(0.45) + h
            return P(R.p, u, lato * (largo(u, z) - 0.1 + d), z)
        striscia(c, MATERIE["sole"], passi(u0, u1 + c.a_caso(-0.2, 0.0), 0.7), lambda u, v, d: qui(u, -d, (v - 0.5) * 0.24), 0.065, GRIGIO)
        A.ringhiera(c, qui, u0, u1, VERO(0.50))


# ---------------------------------------------------------------- tavolati

def tavolato(c, f, quota, sinistra, destra, u0, u1, colore, spesso=0.05, asse=0.17, buchi=(), rotta0=False, rotta1=False, materia=None, fitto=1.3, appoggi=(), chiodi=True, dietro=None, stoppa=None):
    """Assi lungo la nave, larghe 20 cm circa, con i capi sfalsati. `stoppa`: il materiale della pece nei giunti. `buchi`: (u0, u1, w0, w1, strappato)."""
    materia = materia or MATERIE["ponte"]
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
                    striscia(c, materia, passi(s + 0.002, t - 0.002, fitto), pos, spesso, colore, (not (r0 and k == 0), not (r1 and k == len(capi) - 2)), dietro)
                if stoppa and not orti.LONTANO:  # un filo di pece in ogni giunto, un po' sbavato sulle assi
                    t = passi(x + 0.002, y - 0.002, 0.45)
                    g = 0.007 * (1 + 0.8 * np.abs(onda(np.c_[t, t * 0 + w, t * 0], int(w * 997) % 991, 0.5)))
                    q = np.stack([P(f, t, np.clip(w1 + k * g, sinistra(t), destra(t)), quota(t, w1) + 0.0025) for k in (-1, 1)], 1).reshape(-1, 3)
                    i = np.arange(len(t) - 1) * 2
                    h = np.stack([i, i + 2, i + 3, i + 1], 1)
                    if np.cross(q[2] - q[0], q[1] - q[0])[2] < 0:
                        h = h[:, ::-1]
                    c.aggiungi(stoppa, q, h, q[h][..., :2], np.array([0.5, 0.5, 0.5]))
                if r0:
                    schegge(c, materia, x + 0.002, -1, pos, spesso, (0.08, 0.35), 2)
                if r1:
                    schegge(c, materia, y - 0.002, 1, pos, spesso, (0.08, 0.35), 2)
                for u in appoggi:
                    if chiodi and x + 0.05 < u < y - 0.05:
                        for v in (0.25, 0.75):
                            punte.append(pos(np.array([u]), np.array([v]), np.array([0.0]))[0])
                            versi.append((0, 0, 1))
        w = w1
    teste(c, punte, versi, 0.018, 3 if stoppa is None else 4)


BAGLI = [-6.1, -3.7, -3.05, -2.4, -1.5, -0.6, 0.3, 1.2, 2.0, 2.8, 3.6, 4.4, 5.0, 5.6, 6.25]


def baglio(c, f, u, mezza, quota, alto, grosso, giu=0.05, sporge=0.15, colore=CALDO, da=None, a=None):
    zz = quota(u, 0) - giu
    m = float(mezza(u, zz - alto / 2)) - sporge
    w0, w1 = -m if da is None else da, m if a is None else a
    trave(c, P(f, u, w0, quota(u, w0) - giu - alto / 2), P(f, u, w1, quota(u, w1) - giu - alto / 2), grosso * S, alto * S, colore, materiale=MATERIE["trave"])


def ponte_di_poppa(c):
    b = R.BOCCAPORTO
    lim = lambda s: (lambda u: s * (largo(u, R.ponte(u, s * 3.4)) - ASSE - 0.01))  # noqa: E731
    # dentro la cabina il sole non ha mai sbiancato le tavole: restano brune
    tavolato(c, R.p, R.ponte, lim(-1), lim(1), -6.45, -2.43, CALDO, buchi=[(b[0], b[1], b[2], b[3], False)], materia=MATERIE["marcio"], appoggi=BAGLI)
    tavolato(c, R.p, R.ponte, lim(-1), lim(1), -2.43, 6.4, GRIGIO, buchi=[(*R.CARICO, False)], rotta1=True, appoggi=BAGLI, stoppa=MATERIE["nero"], dietro=MATERIE["marcio"])
    g0, g1, gw0, gw1 = R.CARICO
    for u in BAGLI:
        if g0 < u < g1:
            m = float(largo(u, 4.1)) - 0.15
            baglio(c, R.p, u, largo, R.ponte, 0.30, 0.22, da=-m, a=gw0 - 0.06)
            baglio(c, R.p, u, largo, R.ponte, 0.30, 0.22, da=gw1 + 0.06, a=m)
        else:
            baglio(c, R.p, u, largo, R.ponte, 0.30, 0.22)
    for w in (gw0 - 0.08, gw1 + 0.08):
        trave(c, *(P(R.p, u, w, R.ponte(u, w) - 0.05 - 0.15) for u in (g0 - 0.2, g1 + 0.35)), 0.18, 0.34, CALDO, materiale=MATERIE["trave"])
    # la cornice del boccaporto, a filo: due mezzi bagli la portano
    for w in (b[2] - 0.07, b[3] + 0.07):
        trave(c, *(P(R.p, u, w, R.ponte(u, w) - 0.05 - 0.13) for u in (b[0] - 0.05, b[1] + 0.55)), 0.15, 0.32, CALDO, materiale=MATERIE["trave"])
    for u in (-5.5, -4.9):  # bagli interrotti dalla botola
        for w0, w1 in ((-float(largo(u, 4.6)) + 0.15, b[2] - 0.1), (b[3] + 0.1, float(largo(u, 4.6)) - 0.15)):
            baglio(c, R.p, u, largo, R.ponte, 0.30, 0.20, da=w0, a=w1)
    trave(c, *(P(R.p, b[0] - 0.07, w, R.ponte(b[0], w) - 0.18) for w in (b[2] - 0.15, b[3] + 0.15)), 0.15, 0.32, CALDO, materiale=MATERIE["trave"])


def stiva(c):
    lim = lambda s: (lambda u: s * (largo(u, 0.55) - DENTRO + 0.02))  # noqa: E731
    tavolato(c, R.p, lambda u, w: np.full(np.shape(u), SALA), lim(-1), lim(1), -6.9, 6.35, UMIDO, 0.06, 0.2, materia=MATERIE["marcio"], rotta1=True, appoggi=COSTE)
    for u in (6.2, 5.0):  # i madieri, in vista sotto il taglio
        m = float(largo(u, 0.4)) - 0.1
        trave(c, P(R.p, u, -m, SALA - 0.26), P(R.p, u, m, SALA - 0.26), 0.3, 0.45, UMIDO, materiale=MATERIE["marcio"])
    trave(c, P(R.p, -7.0, 0, SALA - 0.36), P(R.p, 6.9, 0, SALA - 0.36), 0.42, 0.4, UMIDO * 0.9, materiale=MATERIE["marcio"])


# ---------------------------------------------------------------- lo specchio di poppa

# ---------------------------------------------------------------- la cabina e il cassero

def quota_tetto(u, w):
    return R.ponte(u, w) + TETTO


def cassero(c):
    u0, u1, w0 = R.CROLLO
    lim = lambda s: (lambda u: s * (largo(u, 7.0) + 0.05))  # noqa: E731
    tavolato(c, R.p, quota_tetto, lim(-1), lim(1), -7.65, -2.36, GRIGIO, 0.045, 0.17, buchi=[(u0, u1, w0, 9.0, True)], appoggi=(-6.1, -5.5, -4.3, -3.05, -2.5), dietro=MATERIE["marcio"])
    for u in (-6.2, -5.62, -4.3, -3.4, -2.72):
        dentro = u0 < u < u1
        m = float(largo(u, 7.0)) - ASSE
        trave(c, P(R.p, u, -m, quota_tetto(u, -m) - 0.15), P(R.p, u, w0 + 0.12 if dentro else m, quota_tetto(u, w0 if dentro else m) - 0.15), 0.18, 0.22, CALDO, materiale=MATERIE["trave"])
    # la trave lunga che regge il bordo del tetto rimasto
    trave(c, P(R.p, -6.3, w0 - 0.06, quota_tetto(-6.3, w0) - 0.33), P(R.p, -2.45, w0 - 0.06, quota_tetto(-2.45, w0) - 0.33), 0.18, 0.2, CALDO, materiale=MATERIE["trave"])
    # la ringhiera: capo, corrente e ritti
    for lato in (-1, 1):
        for h, alta in ((0.95, 0.10), (0.55, 0.08), (0.14, 0.10)):
            def pos(u, v, d, h=h, alta=alta):
                z = R.ponte(u, lato * 3) + TETTO + VERO(h) - d
                return P(R.p, u, lato * (largo(u, z) - 0.1 + (v - 0.5) * 0.14), z)
            striscia(c, MATERIE["sole"], passi(-6.5, -2.4, 0.9), pos, VERO(alta), GRIGIO)
        for u in np.linspace(-6.35, -2.5, 5):
            z = float(R.ponte(u, lato * 3) + TETTO)
            trave(c, *(P(R.p, u, lato * (float(largo(u, z + h)) - 0.1), z + h) for h in (-0.55, VERO(1.05))), 0.13, 0.13, GRIGIO, (1, 0, 0), MATERIE["sole"])
    m = float(largo(-2.45, 7))
    for h in (0.95, 0.55, 0.14):
        trave(c, *(P(R.p, -2.47, w, quota_tetto(-2.47, w) + VERO(h - 0.05)) for w in (-m, m)), 0.14, 0.11, GRIGIO, materiale=MATERIE["sole"])
    for w in np.linspace(-m + 0.15, m - 0.15, 6):
        trave(c, *(P(R.p, -2.47, w, quota_tetto(-2.47, w) + h) for h in (-0.05, VERO(1.05))), 0.13, 0.13, GRIGIO, (1, 0, 0), MATERIE["sole"])


VETRI = (1.70, 0.44, 0.92, 1.86)  # finestre della facciata: centro, mezza larghezza, davanzale e architrave sopra il ponte


def parete_cabina(c):
    """La facciata verso il ponte: assi ritte di rovere impeciato, porta e due finestre con cornici intagliate."""
    def riga(w0, w1, h0, h1):
        w = w0
        while w < w1 - 0.02:
            g = min(w1 - w, 0.19 * c.a_caso(0.8, 1.15))

            def pos(h, v, d, w=w, g=g):
                x = w - 0.004 + v * (g + 0.008)
                z = R.ponte(-2.4, x) + h
                bordo = largo(-2.4, z) - ASSE * 0.4  # arriva dentro il fasciame a ogni quota: nessuna fessura nell'angolo
                return P(R.p, -2.35 - d, np.clip(x, -bordo, bordo), z)
            striscia(c, MATERIE["alto"], passi(h0, h1, 0.9), pos, 0.05, GRIGIO, dietro=MATERIE["cabina"])
            w += g
    m = float(largo(-2.4, 5)) + 0.06
    fw, fm, f0, f1 = VETRI
    for s in (-1, 1):
        for a, b, h0, h1 in ((0.62, fw - fm, 0.0, TETTO - 0.05), (fw - fm, fw + fm, 0.0, f0), (fw - fm, fw + fm, f1, TETTO - 0.05), (fw + fm, m, 0.0, TETTO - 0.05)):
            riga(*sorted((s * a, s * b)), h0, h1)

        def vetro(x, y, f, s=s):
            x, y, f = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, f)))
            return P(R.p, -2.36 + f, s * fw + x, R.ponte(-2.36, s * fw) + f0 + 0.05 + y)
        V.finestra(c, vetro, 2 * fm - 0.09, f1 - f0 - 0.10, 0.25 if s > 0 else 0.12)
    riga(-0.62, 0.62, 2.1, TETTO - 0.05)

    def sulla(w, h, fuori=0.0):
        return P(R.p, -2.35 + fuori, w, R.ponte(-2.35, w) + h)
    ms, leg = MATERIE["intaglio"], V.INTAGLIO
    for h, alta, fuori in ((TETTO - 0.10, 0.13, 0.13), (TETTO - 0.21, 0.07, 0.08)):  # la cornice sotto il tetto
        striscia(c, ms, passi(-m + 0.12, m - 0.12, 0.6), lambda w, v, d, h=h, alta=alta, fuori=fuori: sulla(w, h + (v - 0.5) * alta, fuori - d), fuori + 0.02, leg, smusso=0.16)
    if not orti.LONTANO:
        for w in np.arange(-m + 0.22, m - 0.2, 0.17):
            trave(c, sulla(w, TETTO - 0.31, 0.03), sulla(w, TETTO - 0.245, 0.03), 0.10, 0.09, leg, (1, 0, 0), ms)
    for s in (-1, 1):
        for h, alta, fuori, piu in ((f1 + 0.05, 0.13, 0.14, 0.14), (f0 - 0.04, 0.11, 0.17, 0.12)):
            striscia(c, ms, np.linspace(s * fw - fm - piu, s * fw + fm + piu, 3), lambda w, v, d, h=h, alta=alta, fuori=fuori: sulla(w, h + (v - 0.5) * alta, fuori - d), fuori + 0.02, leg, smusso=0.16)
        for x in (-fm - 0.06, fm + 0.06):  # lesene ai lati dei vetri, mensoline sotto il davanzale
            for dx in (-0.028, 0.028):
                V.tubo(c, [sulla(s * fw + x + dx, h, 0.03) for h in np.linspace(f0, f1, 3)], 0.042, ms, leg, 6)
            V.tubo(c, [sulla(s * fw + x - 0.06, f0 - 0.15, 0.07), sulla(s * fw + x + 0.06, f0 - 0.15, 0.07)], 0.075, ms, leg, 9)
        # le volute sopra la porta
        v = V.voluta(0, 0, -s, 0.24, 1.7, 30)
        V.tubo(c, np.array([sulla(s * 0.36 + a / S, 2.44 + b / S - 0.02, 0.05) for a, b in v]), np.linspace(0.055, 0.024, len(v)), ms, leg, 7)
    V.bozza(c, (0, 0, 0), (0.15, 0.17, 0.10), ms, leg, lambda q: sulla(0, 2.44, 0.04) + q[..., :1] * np.subtract(R.p(0, 1), R.p(0, 0)) / S + q[..., 1:2] * np.array([0, 0, 1.0]) + q[..., 2:] * np.subtract(R.p(1, 0), R.p(0, 0)) / S, 12)
    for lato in (-1, 1):  # il ritto d'angolo: il fianco finisce qui e la parete ci batte contro
        def pos(h, v, d, lato=lato):
            z = R.ponte(-2.4, lato * 3.4) + h
            return P(R.p, -2.66 + v * 0.36, lato * (largo(-2.4, z) + 0.05 - d), z)
        striscia(c, MATERIE["sole"], passi(-0.1, TETTO + 0.06, 0.5), pos, 0.24, GRIGIO * 0.95)
    for w in (-0.70, 0.70):
        trave(c, *(P(R.p, -2.43, w, R.ponte(-2.43, w) + h) for h in (0.0, 2.2)), 0.16, 0.26, GRIGIO, (1, 0, 0), MATERIE["sole"])
    trave(c, *(P(R.p, -2.43, w, R.ponte(-2.43, w) + 2.19) for w in (-0.85, 0.85)), 0.27, 0.17, GRIGIO, materiale=MATERIE["sole"])
    for h in (0.10, 0.55):
        for w0, w1 in ((-m + 0.2, -0.79), (0.79, m - 0.2)):
            trave(c, *(P(R.p, -2.46, w, R.ponte(-2.46, w) + h) for w in (w0, w1)), 0.10, 0.14, CALDO, materiale=MATERIE["trave"])


def fodera(c):
    """Le assi ritte dipinte che chiudono la cabina fra una costa e l'altra: le coste ne escono a meta', e nessun legno sta staccato dalla parete."""
    def riveste(pos, lungo, h0, h1, rotte=lambda s: False):
        s = 0.0
        while s < lungo - 0.02:
            g = min(lungo - s, 0.18 * c.a_caso(0.8, 1.2))
            cima = h1 - (c.a_caso(0.0, 0.35) if rotte(s) else 0.0)
            striscia(c, MATERIE["cabina"], passi(h0, cima, 0.9), lambda h, v, d, s=s, g=g: pos(s + 0.002 + v * (g - 0.004), h, d), 0.03, (1, 1, 1))
            s += g

    def corre(pos, lungo, h, alta, m, spesso=0.03, colore=(1, 1, 1)):
        striscia(c, m, passi(0, lungo, 0.5), lambda s, v, d: pos(s, h + v * alta, d - 0.022), spesso, colore)
    for lato in (-1, 1):
        def lungo_nave(s, h, d, lato=lato):
            u = -6.45 + s
            z = R.ponte(u, lato * 3.4) + h
            return P(R.p, u, lato * (largo(u, z) - 0.115 - (0.03 - d)), z)
        riveste(lungo_nave, 3.98, 0.0, TETTO - 0.04, lambda s: lato > 0 and R.CROLLO[0] < s - 6.45 < R.CROLLO[1])

        for pos, lungo in ((lungo_nave, 3.98),):
            corre(pos, lungo, 0.0, 0.26, MATERIE["marcio"], colore=CALDO)
            corre(pos, lungo, 0.26, 0.24, MATERIE["fascia"])
            corre(pos, lungo, TETTO - 0.34, 0.26, MATERIE["fascia"])


def tetto_caduto(c):
    """Le tavole del tetto cadute dentro: la rampa, con le due traverse che le tengono insieme."""
    def quota(u, w):
        return R.ponte(u, w) + np.interp(u, (-5.45, -3.3), (R.RAMPA, 0.02))
    w0, w1 = 1.3, 2.3
    tavolato(c, R.p, quota, lambda u: np.full(np.shape(u), w0), lambda u: np.full(np.shape(u), w1), -5.5, -3.3, GRIGIO, 0.05, 0.22, rotta0=True, appoggi=(-5.0, -3.9))
    for u in (-5.0, -3.9):
        trave(c, P(R.p, u, w0 + 0.05, quota(u, w0) - 0.10), P(R.p, u, w1 - 0.05, quota(u, w1) - 0.10), 0.14, 0.10, CALDO, materiale=MATERIE["trave"])
    for w in (w0 + 0.2, w1 - 0.2):  # il moncone di baglio su cui si sono fermate
        trave(c, P(R.p, -5.25, w, R.ponte(-5.25, w)), P(R.p, -5.25, w, quota(-5.25, w) - 0.06), 0.16, 0.16, CALDO, (1, 0, 0), MATERIE["trave"])
    for w, largo_asse, h, storta in ((1.42, 0.21, 0.02, 0.03), (1.67, 0.22, -0.06, -0.02), (1.92, 0.19, 0.10, 0.02), (2.17, 0.22, -0.02, -0.04)):  # le assi spezzate che pendono dal bordo
        trave(c, P(R.p, -5.53, w + storta, R.ponte(-5.53, w) + R.RAMPA + h), P(R.p, -5.53, w, R.ponte(-5.53, w) + R.CASSERO - 0.03), 0.05, largo_asse, GRIGIO, (1, 0, 0), MATERIE["trave"])


# ---------------------------------------------------------------- fuori: rampa, puntelli, ciottoli

def rampa(c):
    fondo = 6.45 + (R.ponte(6.45, 2.2) - R.SCOGLI) / 0.75

    def quota(u, w):
        return R.ponte(6.45, w) - 0.75 * (u - 6.45)
    lim = lambda w: (lambda u: np.full(np.shape(u), w))  # noqa: E731
    tavolato(c, R.p, quota, lim(1.5), lim(3.2), 6.42, fondo - 0.02, GRIGIO, 0.055, 0.21, rotta1=True, appoggi=np.linspace(6.9, fondo - 0.5, 5))
    for w in (1.75, 2.95):
        trave(c, P(R.p, 6.25, w, quota(6.25, w) - 0.19), P(R.p, fondo - 0.25, w, quota(fondo - 0.25, w) - 0.15), 0.16, 0.20, CALDO, materiale=MATERIE["trave"])
    for u in np.linspace(6.9, fondo - 0.5, 5):  # le traverse che tengono il piede
        trave(c, P(R.p, u, 1.55, quota(u, 1.55) + 0.015), P(R.p, u, 3.15, quota(u, 3.15) + 0.015), 0.07, 0.035, CALDO, materiale=MATERIE["trave"])


def puntelli(c):
    n = np.subtract(R.p(1, 0), R.p(0, 0))
    for u in (-5.0, -2.6, -0.4):
        su = P(R.p, u, -float(largo(u, 3.4)) - 0.03, 3.4)
        giu = P(R.p, u - 0.4, -6.4, 0.36)
        trave(c, giu, su, 0.30, 0.30, GRIGIO, n, MATERIE["sole"], fine=True)
        # il tacco inchiodato allo scafo e la zeppa sulla roccia
        trave(c, P(R.p, u - 0.35, -float(largo(u, 3.62)) - 0.05, 3.62), P(R.p, u + 0.35, -float(largo(u, 3.62)) - 0.05, 3.62), 0.16, 0.24, CALDO, materiale=MATERIE["trave"])
        trave(c, P(R.p, u - 0.8, -6.5, R.SCOGLI + 0.05), P(R.p, u, -6.5, R.SCOGLI + 0.05), 0.42, 0.16, UMIDO, materiale=MATERIE["marcio"])


def ciottoli(c):
    """La zavorra uscita dalla rottura e i sassi che il mare ha spinto contro lo scafo: chiudono il piede."""
    def giu(f, u, w, r):
        x, y, _ = R.__dict__[f](u, w)
        misure = np.array([1.0, c.a_caso(0.7, 1.0), c.a_caso(0.6, 0.85)]) * r
        a, n = c.a_caso(0, 3.1), 2
        gira = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        giro = np.linspace(-math.pi * 0.42, math.pi / 2, n + 1)
        profilo = np.stack([np.cos(giro).clip(0.02), np.sin(giro)], 1)
        tinta = pv.tinta_pietra(c, c.a_caso(0.9, 1.35))
        TORNITO(c, profilo, lambda p: (p * misure) @ gira * (1 + 0.06 * onda(p, int(r * 1e5), 1.5))[:, None] + (x, y, R.SCOGLI + misure[2] * 0.35), MATERIE["sasso"], tinta, 4 if orti.LONTANO else 7)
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


# ---------------------------------------------------------------- la prua: scafo e sperone stanno in relitto_prua.py

COSTE_PRUA = np.array([-4.4, -3.7, -3.0, -2.25, -1.5, -0.75, 0.0, 0.75, 1.5, 2.25, 3.0, 3.7, 4.4])


def prua_ponte(c):
    lim = lambda s: (lambda u: s * (largo_prua(u, R.ponte_di_prua(u)) - ASSE - 0.01))  # noqa: E731
    quota = lambda u, w=0: R.ponte_di_prua(u)  # noqa: E731
    bagli = (-4.2, -3.35, -2.6, -1.9, -1.1, -0.4, 0.4, 1.1, 1.9, 2.6, 3.4, 4.1, 4.8)
    tavolato(c, R.q, quota, lim(-1), lim(1), PRUA0, 5.75, GRIGIO, rotta0=True, appoggi=bagli, fitto=0.6, stoppa=MATERIE["nero"])
    for u in bagli:
        baglio(c, R.q, u, largo_prua, quota, 0.18, 0.18)
    # l'asse per salire, due tavole larghe con le traverse
    def sale(u, w):
        return 0.45 + (R.ponte_di_prua(-4.4) - 0.45) * np.minimum(1.0, (u + 6.6) / 2.2)
    piatto = lambda w: (lambda u: np.full(np.shape(u), w))  # noqa: E731
    tavolato(c, R.q, sale, piatto(1.9), piatto(3.2), -6.6, -4.3, GRIGIO, 0.06, 0.32, appoggi=(-6.2, -4.7))
    for u in np.linspace(-6.2, -4.7, 5):
        trave(c, P(R.q, u, 2.0, sale(u, 0) + 0.015), P(R.q, u, 3.1, sale(u, 0) + 0.015), 0.06, 0.035, CALDO, materiale=MATERIE["trave"])
    for w in (2.1, 3.0):
        trave(c, P(R.q, -6.3, w, sale(-6.3, 0) - 0.13), P(R.q, -4.35, w, sale(-4.35, 0) - 0.13), 0.13, 0.14, CALDO, materiale=MATERIE["trave"])


# ---------------------------------------------------------------- uscita

LAVORI = {"PoppaPonente": poppa_fianco(-1), "PoppaLevante": poppa_fianco(1), "CostePonente": poppa_coste(-1), "CosteLevante": poppa_coste(1),
          "PontePoppa": ponte_di_poppa, "Stiva": stiva, "Specchio": V.specchio, "Sbalzo": V.sbalzo, "Vetrate": V.vetrate, "Intagli": V.intagli, "Stemma": V.stemma, "Timone": V.timone, "Lanterna": V.lanterna,
          "SartiePonente": V.sartie(-1), "SartieLevante": V.sartie(1), "SportelliPonente": V.sportelli(-1), "SportelliLevante": V.sportelli(1), "Cassero": cassero, "PareteCabina": parete_cabina, "Fodera": fodera, "TettoCaduto": tetto_caduto,
          "RampaPonte": rampa, "Puntelli": puntelli, "Ciottoli": ciottoli, "PruaPonte": prua_ponte} | B.LAVORI | A.LAVORI

if __name__ == "__main__":
    V.N = A.N = B.N = sys.modules[__name__]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci(LAVORI, 8800)
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], **orti.FILE)
