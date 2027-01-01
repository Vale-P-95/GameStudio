"""Dentro la nave nera: stiva a calce con la zavorra e il carico, cabina a pannelli con gli arredi, e cio' che ci tengono i pescatori.

    python3 relitto_dentro.py USCITA.glb

Un modello a parte da relitto_nave.py, che non cambia: qui ci sono solo pezzi che si aggiungono, posati sul suo fasciame e sul suo ponte.
Posti e ingombri sono quelli di relitto.py; le foto vere (HMS Victory, HMS Trincomalee, Shtandart) sono in design/levels/narrows/relitto-secca.md.
GrataChiusa e GrataAperta sono i due aspetti del cancello, ciascuno con la scala della stiva al suo posto: campo `modello` in relitto.costruisci.
Coordinate come in relitto_nave.py: P(f, u, w, z) in unita' della nave (1,25 m); `qui(x, y, h)` e' in metri, sul posto del pezzo.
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
import relitto_nave as N  # noqa: E402
import relitto_poppa as V  # noqa: E402
import relitto_alberatura as A  # noqa: E402
from corderia import costruisci, griglia  # noqa: E402
from pezzi_interni import assi_di  # noqa: E402
from pezzi_veri import onda  # noqa: E402

V.N = A.N = N
pv.LATI.update(stiva_calce=1.0, pannello_avorio=1.0, rovere_cabina=1.0, macina=1.5, mattone=1.5, cenere=1.5, vimini_nassa=0.16, ghiaia_zavorra=1.6, carta_nave=1.0)
P, S, VERO, SALA, TETTO = N.P, R.SCALA, R.vero, R.STIVA, R.CASSERO
CALCE, AVORIO, ROVERE, TRAVE, SOLE, FERRO, TELA = "stiva_calce", "pannello_avorio", "rovere_cabina", "trave_relitto", "legno_nave", "ferro_nave", "tela_cerata"
CALDO, GRIGIO, RUGGINE, BIANCO = N.CALDO, N.GRIGIO, N.RUGGINE, np.ones(3)
FREDDO = np.array([0.68, 0.75, 0.83])  # toglie il rosso a ferro_nave: ferro scuro, non ruggine viva
SU = np.array([0, 0, 1.0])
VELO = 0.235  # fin qui arrivano le ordinate leggere: la fodera ci si inchioda sopra, le forti restano in vista


def norma(v):
    return v / np.linalg.norm(v)


def lontano(vicino, da_lontano):
    return da_lontano if orti.LONTANO else vicino


AVANTI, PORTO = norma(np.subtract(R.p(1, 0), R.p(0, 0))), norma(np.subtract(R.p(0, 1), R.p(0, 0)))


def in_stiva(u, w, gira=0.0, alza=0.0):
    """Un posto sul pagliolo: x lungo la nave, y verso il porto, h in alto; `gira` in gradi."""
    o, a = P(R.p, u, w, SALA) + SU * alza, math.radians(gira)
    n, m = AVANTI * math.cos(a) + PORTO * math.sin(a), PORTO * math.cos(a) - AVANTI * math.sin(a)
    return lambda x, y, h: o + n * x + m * y + SU * h


def in_cabina(u, w, gira=0.0):
    """Lo stesso sul ponte della cabina, che pende."""
    o, a = P(R.p, u, w, R.ponte(u, w)), math.radians(gira)
    n = norma(P(R.p, u + 1, w, R.ponte(u + 1, w)) - o)
    m = P(R.p, u, w + 1, R.ponte(u, w + 1)) - o
    m = norma(m - n * (m @ n))
    k = np.cross(n, m)
    n, m = n * math.cos(a) + m * math.sin(a), m * math.cos(a) - n * math.sin(a)
    return lambda x, y, h: o + n * x + m * y + k * h


def asse(c, qui, a, b, larga, alta, m=SOLE, colore=CALDO, su=None):
    """Un legno squadrato fra due punti di `qui`; `su` e' il verso dell'altezza, di solito quello del piano."""
    v = qui(*(su or (0, 0, 1))) - qui(0, 0, 0)
    N.trave(c, qui(*a), qui(*b), larga, alta, colore, v, m, passo=3)


def tondo(c, qui, x, y, h, profilo, m, colore, k=14, tinte=None):
    """Un pezzo tornito ritto: profilo di (raggio, altezza), dal basso."""
    def posa(p):
        return np.array([qui(x + a, y + b, h + z) for a, b, z in p])
    N.TORNITO(c, profilo, posa, m, colore, lontano(k, 6), tinte)


# ---------------------------------------------------------------- la stiva

def fodera_a_calce(lato):
    """Le assi lunghe inchiodate sulle ordinate e passate a calce: fanno luce e tengono il carico lontano dal fasciame."""
    def fai(c):
        alta = 0.25
        for i in range(17):
            h = 0.44 + i * alta

            def bordo(u, v, h=h):
                return np.clip(R.ponte(np.asarray(u, float), lato * 3.4) - h - (alta - 0.012) * (1 - v), SALA - 0.03, 9)
            prova = np.linspace(-6.42, 6.2, 260)
            vivi = bordo(prova, 1.0) - bordo(prova, 0.0) > 0.06
            for x, stato in V.SPORTELLI:  # davanti agli sportelli la fodera si apre: di li' entrano aria e luce
                vivi &= ~((np.abs(prova - x) < 0.37) & (h - 0.02 < 1.05))
            cambi = np.flatnonzero(np.diff(np.r_[0, vivi.astype(int), 0]))
            for a, b in zip(cambi[::2], cambi[1::2]):
                ua, ub = prova[a], prova[min(b, len(prova)) - 1]
                rotta = ub > 6.1
                if rotta:
                    ub -= c.a_caso(0.0, 1.0)
                if ub - ua < 0.3:
                    continue

                def pos(u, v, d):
                    z = bordo(u, v)
                    return P(R.p, u, lato * (N.largo(u, z) - VELO - 0.030 + d), z)
                capi = [ua] + [g for g in sorted(c.caso.choice(N.COSTE[1:-2], 2, replace=False)) if ua + 1.0 < g < ub - 1.0] + [ub]
                umido = 1 - 0.34 * np.clip((i - 7) / 7, 0, 1)  # in basso la calce ha preso acqua
                for k, (x, y) in enumerate(zip(capi, capi[1:])):
                    if 0 < i < 12 and y - x < 4.0 and c.caso.random() < 0.13:
                        continue  # un'asse tolta: dietro si vede com'e' fatta la nave
                    ultimo = rotta and k == len(capi) - 2
                    N.striscia(c, CALCE, N.passi(x + 0.006, y - 0.006, 0.9), pos, 0.030, np.array([1.0, umido ** 0.3, umido ** 0.6]) * umido, (True, not ultimo), None, 0.06)
                    if ultimo:
                        N.schegge(c, TRAVE, y - 0.006, 1, pos, 0.030, (0.08, 0.3), 2)
    return fai


def specchio_a_calce(c):
    """La stessa fodera contro lo specchio di poppa, ai due lati del dritto e della porta segata."""
    for s, w0 in ((-1, 0.27), (1, R.PORTA[1] + 0.14)):
        for i in range(16):
            h = 0.44 + i * 0.25
            z1 = float(R.ponte(-6.3, 0)) - h
            z0 = max(z1 - 0.238, SALA - 0.02)
            fine = float(N.largo(-6.3, (z0 + z1) / 2)) - VELO
            if z1 - z0 < 0.05 or fine - w0 < 0.1 or (0 < i < 12 and c.caso.random() < 0.08):
                continue
            umido = 1 - 0.34 * np.clip((i - 7) / 7, 0, 1)
            N.striscia(c, CALCE, np.linspace(w0, fine, 3), lambda w, v, d, s=s, z0=z0, z1=z1: P(R.p, -6.27 - d, s * w, z0 + v * (z1 - z0)), 0.03, np.array([1.0, umido ** 0.3, umido ** 0.6]) * umido, smusso=0.06)


def braccioli(c):
    """Le squadre di quercia curva che legano ogni baglio alla sua ordinata, con i perni di ferro."""
    punte, versi = [], []
    for lato in (-1, 1):
        for u in (-3.05, -2.4, -0.6, 1.2, 2.8, 4.4, 5.6):
            z0 = float(R.ponte(u, lato * 2.6)) - 0.35
            t = np.linspace(0, 1, lontano(7, 3))
            braccio, gamba = 0.78, 0.86
            fuori, dentro = [], []
            for k in t:  # fuori segue baglio e fianco, dentro e' la curva del ramo
                a, b = (braccio * (1 - 2 * k), 0.0) if k < 0.5 else (0.0, gamba * (2 * k - 1))
                fuori.append((a, b))
                s = k * math.pi / 2
                dentro.append((braccio * (1 - math.sin(s)) + 0.09 * math.sin(s), gamba * (1 - math.cos(s)) + 0.09 * math.cos(s)))

            def punto(q, lungo, lato=lato, u=u, z0=z0):
                z = z0 - q[1]
                return P(R.p, u + lungo, lato * (float(N.largo(u, z)) - 0.36 - q[0]), z + lato * 0.05 * 0)
            g = 0.075
            n = len(t)
            anello = [(fuori, -g), (fuori, g), (dentro, g), (dentro, -g)]
            p = np.array([[punto(q, lungo) for q in linea] for linea, lungo in anello])
            uv = np.stack(np.meshgrid([0, 0.19, 0.44, 0.63, 0.88], t * 1.5), -1).transpose(1, 0, 2)
            if lato > 0:
                p = p[::-1]
            griglia(c, TRAVE, p, uv + c.caso.random(2), CALDO * c.a_caso(0.72, 0.95) * np.ones((4, n, 1)), True)
            for q in (dentro[1 if n > 3 else 0], dentro[-2]):
                for lungo in (-0.035, 0.035):
                    punte.append(punto(q, lungo) - PORTO * lato * 0.0)
                    versi.append(-PORTO * lato - SU * 0.8)
    N.teste(c, punte, versi, 0.022)


def dentro_scafo(u, z=SALA):
    return float(N.largo(u, z)) - VELO


MUCCHI = [(-1, -3.9, 5.9, 0.98, 0.34), (1, 0.5, 5.6, 0.66, 0.30)]  # lato, da, a, quanto e' largo, quanto e' alto contro il fianco


def alta_zavorra(u, w):
    """Quanto e' alta la ghiaia in un punto del pagliolo: la usano anche le botti e le macine, che ci stanno affondate."""
    for lato, u0, u1, largo, alto in MUCCHI:
        if w * lato > 0 and u0 < u < u1:
            k = np.clip((w * lato - (dentro_scafo(u) - largo)) / largo, 0, 1)
            capo = np.clip(min(u - u0, u1 - u) / 0.7, 0, 1)
            return float(alto * (k ** 0.8) * (capo * (2 - capo)))
    return 0.0


def zavorra(c):
    """Ghiaia di mare contro i fianchi: i pescatori l'hanno spalata via dal mezzo per passare. Sul bordo i sassi sono veri."""
    for lato, u0, u1, largo, _ in MUCCHI:
        us, ks = np.linspace(u0, u1, lontano(54, 10)), np.linspace(0, 1, lontano(9, 3))
        p, uv, col = [], [], []
        for u in us:
            d, riga = dentro_scafo(u), []
            for k in ks:
                orlo = 0.10 * float(onda(np.array([[u, lato * 3.0, 0]]), 11, 0.5)[0]) * (1 - k)
                w = d - largo * (1 - k) + orlo + 0.06 * k
                h = alta_zavorra(u, lato * (d - largo * (1 - k)))
                gobbo = 0.035 * float(onda(np.array([[u * 1.25, w * 1.25, lato]]), 12, 0.45)[0]) * min(1, h * 8)
                riga.append(P(R.p, u, lato * w, SALA - 0.012 + h + gobbo))
            p.append(riga), uv.append([(u * S, k * largo * S) for k in ks])
            col.append([np.array([1.0, 0.98, 0.94]) * (0.70 + 0.32 * min(1, 2.2 * k) - 0.22 * max(0, k - 0.7) / 0.3) for k in ks])
        p, uv, col = np.array(p), np.array(uv), np.array(col)
        if lato > 0:
            p, uv, col = p[::-1], uv[::-1], col[::-1]
        griglia(c, "ghiaia_zavorra", p[::-1], uv[::-1], col[::-1])
        if orti.LONTANO:
            continue
        for _ in range(150 if lato < 0 else 85):
            u, k = c.a_caso(u0 - 0.1, u1 + 0.1), abs(c.caso.normal(0, 0.22))
            w = lato * (dentro_scafo(u) - largo * (1 - k) - (c.a_caso(0, 0.22) if c.caso.random() < 0.35 else 0))
            r = c.a_caso(0.022, 0.060)
            misure, a = np.array([1, c.a_caso(0.7, 1), c.a_caso(0.5, 0.8)]) * r, c.a_caso(0, 3)
            gira = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
            o = P(R.p, u, w, SALA + alta_zavorra(u, w)) + SU * misure[2] * 0.3
            giro = np.array([-1.1, 0.0, 0.85, math.pi / 2])
            N.TORNITO(c, np.stack([np.cos(giro).clip(0.02), np.sin(giro)], 1), lambda q, misure=misure, gira=gira, o=o: (q * misure) @ gira + o, "pietra_licheni", pv.tinta_pietra(c, c.a_caso(0.9, 1.4)), 6)


def botte(c, posa, r=0.36, alta=0.94, aperta=False, doghe=15):
    """Una botte a doghe: fra l'una e l'altra c'e' un solco, i cerchi sono di ferro. posa(punti locali), base al centro."""
    pancia = lambda z: r * (0.83 + 0.17 * np.sin(math.pi * np.clip(z / alta, 0, 1)) ** 0.8)  # noqa: E731
    if orti.LONTANO:
        z = np.array([0, 0.5, 1]) * alta
        N.TORNITO(c, [(0.01, 0.02), *zip(pancia(z), z), (0.01, alta - 0.03)], posa, SOLE, CALDO * 0.7, 9)
        return
    z = np.linspace(0, alta, 7)
    a0 = np.arange(doghe) * math.tau / doghe
    mezza = math.pi / doghe
    a = np.stack([a0 - mezza, a0 - mezza * 0.90, a0 + mezza * 0.90], 1).ravel()
    fondo = np.tile([0.007, 0, 0], doghe)
    rr = pancia(z)[None] - fondo[:, None]
    p = posa(np.stack([np.cos(a)[:, None] * rr, np.sin(a)[:, None] * rr, np.broadcast_to(z, rr.shape)], -1).reshape(-1, 3)).reshape(len(a), len(z), 3)
    uv = np.stack(np.meshgrid(np.r_[a, a[0] + math.tau] * r, z, indexing="ij"), -1)
    tono = np.repeat(c.caso.uniform(0.70, 1.0, doghe), 3) * np.tile([0.35, 1, 1], doghe)
    griglia(c, SOLE, p, uv + c.caso.random(2), (CALDO * np.array([1.0, 0.94, 0.86]))[None, None] * tono[:, None, None] * np.ones((1, len(z), 1)), True)
    for h in (0.07, 0.25, 0.75, 0.93):
        q = h * alta
        N.TORNITO(c, [(pancia(q - 0.022) + 0.0005, q - 0.022), (pancia(q - 0.022) + 0.006, q - 0.021), (pancia(q + 0.022) + 0.006, q + 0.021), (pancia(q + 0.022) + 0.0005, q + 0.022)], posa, FERRO, FREDDO * c.a_caso(0.36, 0.52), 20)
    bocca = pancia(alta)
    N.TORNITO(c, [(bocca - 0.007, alta), (bocca - 0.026, alta), (bocca - 0.026, alta - (0.20 if aperta else 0.045))], posa, SOLE, CALDO * 0.7, 20)
    capi = [(alta - 0.045, 1)] if not aperta else []
    for q, verso in capi + [(0.03, -1)]:  # i fondi, a quattro tavole
        k = np.linspace(-1, 1, 5)
        d = bocca - 0.022
        for x0, x1 in zip(k, k[1:]):
            x0, x1 = x0 * d + 0.002, x1 * d - 0.002
            y0, y1 = (math.sqrt(max(d * d - x * x, 1e-4)) for x in (x0, x1))
            g = np.array([(x0, -y0, q), (x1, -y1, q), (x1, y1, q), (x0, y0, q)])[::verso]
            c.aggiungi(SOLE, posa(g), [[0, 1, 2, 3]], g[None, :, :2] + c.caso.random(2), CALDO * c.a_caso(0.7, 0.95), False)


BOTTI = [(-3.25, -1.28, 0), (-2.42, -1.30, 0), (-1.58, -1.27, 0), (-2.84, -1.52, 1), (1.75, 1.80, 0), (2.62, 1.84, 0)]  # u, w, piano: stese lungo la nave


def botti(c):
    """Le botti della nave stanno ancora nella ghiaia, stese come si usava; due le ha prese chi pesca, per il sale e il pesce."""
    for u, w, piano in BOTTI:
        o = P(R.p, u, w, SALA) + SU * ((0.36 + 0.5 * alta_zavorra(u, w)) if not piano else 0.98)
        gira, storta = c.a_caso(0, 6), c.a_caso(-0.05, 0.05)
        n = norma(AVANTI + PORTO * storta)
        m = norma(np.cross(SU, n))

        def stesa(p, o=o, n=n, m=m, gira=gira):
            p = np.asarray(p, float)
            x, y = p[:, 0] * math.cos(gira) - p[:, 1] * math.sin(gira), p[:, 0] * math.sin(gira) + p[:, 1] * math.cos(gira)
            return o + n * (p[:, 2:] - 0.47) + m * x[:, None] + np.cross(n, m) * y[:, None]
        botte(c, stesa)
    for u, w, aperta in ((-5.30, 1.52, True), (-2.62, 1.72, False)):
        qui = in_stiva(u, w, 20)
        botte(c, lambda p, qui=qui: qui(0, 0, 0) + p, 0.31, 0.80, aperta)
        if aperta and not orti.LONTANO:  # dentro c'e' il sale
            g = np.linspace(0, 1, 4)
            tondo(c, qui, 0, 0, 0, [(0.245 * (1 - x) + 0.005, 0.64 + 0.05 * x ** 0.7) for x in g], "cenere", BIANCO * 1.3, 14)


PARATIA = -0.72


def paratia(c):
    """La paratia a listelli che divide le botti dalle macine: lascia passare l'aria."""
    u = PARATIA
    alto = float(R.ponte(u, -1.5)) - 0.30
    for w in (-0.98, -1.62):
        N.trave(c, P(R.p, u, w, SALA), P(R.p, u, w, alto), 0.13, 0.13, CALDO * 0.9, AVANTI, TRAVE, passo=3)
    for z in np.arange(SALA + 0.16, alto - 0.05, 0.215):
        fuori = -float(N.largo(u, z)) + VELO
        if c.caso.random() < 0.12:
            continue
        storta = c.a_caso(-0.015, 0.015)
        N.trave(c, P(R.p, u + 0.075, fuori, z), P(R.p, u + 0.075, -0.93, z + storta), 0.028, 0.12, GRIGIO * c.a_caso(0.8, 1.0), SU, SOLE, passo=3)




def puntali(c):
    """I ritti che portano i bagli in mezzo alla stiva, consumati ad altezza di spalla."""
    for u, w in R.PUNTALI:
        cima = float(R.ponte(u, w)) - 0.34
        N.trave(c, P(R.p, u, w, SALA), P(R.p, u, w, cima), 0.19, 0.19, CALDO, AVANTI, TRAVE, passo=0.5)
        N.trave(c, P(R.p, u - 0.30, w, cima - 0.06), P(R.p, u + 0.30, w, cima - 0.06), 0.21, 0.13, CALDO * 0.9, SU, TRAVE, passo=3)
        N.trave(c, P(R.p, u - 0.20, w, SALA + 0.04), P(R.p, u + 0.20, w, SALA + 0.04), 0.30, 0.10, CALDO * 0.8, SU, TRAVE, passo=3)
        if not orti.LONTANO:  # un piolo per appendere, con la sua cima
            q = P(R.p, u, w, SALA + 1.35)
            V.tubo(c, [q + PORTO * 0.06, q + PORTO * 0.24 + SU * 0.05], 0.016, SOLE, CALDO, 6)
            if u < 0:
                A.matassa(c, q + PORTO * 0.19 + SU * 0.05, 0.55, PORTO, AVANTI)


def macina(c, centro, asse_, verso, r=0.62, alta=0.28, scolpita=True, seme=0):
    """Una mola di granito: la faccia ha i solchi a raggi, il bordo e' sbozzato a punta. `centro` a meta' altezza."""
    k, anelli = (48, (0.16, 0.24, 0.55, 0.97, 1.0)) if scolpita else (28, (0.72, 1.0))
    if orti.LONTANO:
        k, anelli = 10, (0.16, 1.0)
    base, _ = assi_di((0, 0, 0), asse_, verso)
    base = base[[1, 2, 0]]
    a = np.arange(k) * math.tau / k
    prof = [(x * r, alta / 2, x) for x in anelli] + [(r, alta * z, 2) for z in ((0.0,) if not orti.LONTANO else ())] + [(r, -alta / 2, 3), ((0.16 if scolpita else 0.72) * r, -alta / 2, 3)]
    punti, tinte = [], []
    for x, z, q in prof:
        g, t = np.stack([np.cos(a) * x, np.sin(a) * x, np.full(k, z)], 1), np.ones(k)
        if not orti.LONTANO:
            if 0.2 < x / r < 0.9 and q <= 1 and scolpita:
                solco = np.arange(k) % 4 == 0
                g[:, 2] -= 0.022 * solco * min(1, (x / r - 0.16) * 6)
                t = t - 0.45 * solco
            g[:, :2] *= (1 + (0.022 if q == 2 else 0.012) * onda(g + seme, seme, 0.13) * (x / r > 0.9))[:, None]
            if x / r > 0.985 and q != 2:
                g[:, :2] *= 0.975
                g[:, 2] -= np.sign(z) * 0.012
                t = t * 0.85
        if x / r < 0.2:  # l'occhio e' quadro
            g[:, :2] = np.stack([np.cos(a), np.sin(a)], 1) * (0.105 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))))[:, None]
        punti.append(g), tinte.append(t)
    if prof[0][2] < 0.2:  # il foro, chiuso da dentro
        punti.append(punti[0].copy()), tinte.append(np.full(k, 0.4))
        tinte[-2] = tinte[-2] * 0.4
    p = np.array(punti)
    col = (np.array(tinte)[..., None] * np.array([1.0, 0.97, 0.90]) * c.a_caso(0.78, 1.0)).transpose(1, 0, 2)
    i, j = (x.ravel() for x in np.meshgrid(np.arange(k), np.arange(len(p) - 1), indexing="ij"))
    n, w = len(p), (i + 1) % k
    f = np.stack([i * n + j, w * n + j, w * n + j + 1, i * n + j + 1], 1)[:, ::-1]
    piano = p.transpose(1, 0, 2).reshape(-1, 3)
    fianco = (j >= len(anelli) - 1) & (j < len(prof) - 2)
    alti = np.array([q[1] for q in prof] + [0.0])
    u1 = np.stack([np.stack([i / k, alti[j] / (math.tau * r)], 1), np.stack([(i + 1) / k, alti[j] / (math.tau * r)], 1), np.stack([(i + 1) / k, alti[j + 1] / (math.tau * r)], 1), np.stack([i / k, alti[j + 1] / (math.tau * r)], 1)], 1)[:, ::-1] * math.tau * r
    c.aggiungi("macina", (p @ base + np.asarray(centro)).transpose(1, 0, 2).reshape(-1, 3), f, np.where(fianco[:, None, None], u1, piano[f][..., :2]) + c.caso.random(2), col.reshape(-1, 3))


def macine(c):
    """Il carico che ha spezzato la nave: le pile sono dove le aveva messe l'equipaggio, affondate nella ghiaia."""
    fondo = R.alto(SALA)
    for q, (u, w, n) in enumerate(R.MACINE):
        x, y, _ = R.p(u, w)
        for i in range(n):
            a = c.a_caso(0, 6.28)
            storta = (0, 0) if i == 0 else c.caso.normal(0, 0.022, 2)
            macina(c, (x + 0.05 * i + storta[0], y + storta[1], fondo + 0.3 * i + 0.147), SU, (math.cos(a), math.sin(a), 0), scolpita=i == n - 1, alta=0.294, seme=100 * q + i)


def macina_fuori(c):
    x, y, z = R.p(9.4, -4.2, R.SCOGLI)
    a, b = np.array([x - 0.12, y, z + 0.52]), np.array([x + 0.12, y + 0.12, z + 0.62])
    macina(c, (a + b) / 2, b - a, SU, alta=0.285, seme=9)
    if orti.LONTANO:
        return
    d = np.array([1.0, 0.5, 0]) / 1.118
    for s, lungo in ((1, 0.35), (-1, 0.30)):  # due zeppe la tengono in piedi
        q = np.array([x, y, z + 0.06]) + d * s * 0.20
        N.trave(c, q, q + d * s * lungo, 0.22, 0.13, CALDO * 0.9, materiale=TRAVE)


def nassa(c, dove, gira, piega=0.0):
    """Una campana di vimini: stecche, cerchi, la bocca in alto con il manico di corda."""
    g = np.array([[math.cos(gira), -math.sin(gira), 0], [math.sin(gira), math.cos(gira), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(piega), -math.sin(piega)], [0, math.sin(piega), math.cos(piega)]])
    dove = np.asarray(dove, float)
    prof = np.array([(0.315, 0.0), (0.335, 0.07), (0.335, 0.16), (0.315, 0.25), (0.265, 0.33), (0.19, 0.39), (0.115, 0.43), (0.10, 0.475)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    lungo = lambda t: np.stack([np.interp(t * s[-1], s, prof[:, i]) for i in (0, 1)], -1)  # noqa: E731
    if orti.LONTANO:
        N.TORNITO(c, prof[::2], lambda p: p @ g.T + dove, "vimini_nassa", BIANCO * 0.45, 8)
        return

    def vimine(p, r, k=3):
        pv.filo(c, np.asarray(p) @ g.T + dove, r, "vimini_nassa", CALDO * c.a_caso(0.75, 1.15), k)
    stecche = 15
    for i in range(stecche):
        a, q = i * math.tau / stecche, lungo(np.linspace(0, 1, 7))
        vimine(np.stack([np.cos(a) * q[:, 0], np.sin(a) * q[:, 0], q[:, 1]], 1), 0.0075)
    for t, r in [(x, 0.0062) for x in np.linspace(0.09, 0.90, 8)] + [(0.0, 0.014), (0.34, 0.012), (1.0, 0.015)]:
        a = np.linspace(0, math.tau, 19)
        q = lungo(np.full(19, t))
        vimine(np.stack([np.cos(a) * q[:, 0], np.sin(a) * q[:, 0], q[:, 1]], 1), r)
    a = np.linspace(0, math.pi, 7)
    A.gomena(c, np.stack([np.cos(a) * 0.10, a * 0, 0.475 + np.sin(a) * 0.10], 1) @ g.T + dove, 0.011, k=4)


def nasse(c):
    """Le nasse di chi pesca sulla secca: la stiva e' il loro magazzino asciutto."""
    for u, z in ((-2.0, 0), (-1.3, 0), (-0.6, 0), (-1.65, 1), (-0.95, 1)):
        nassa(c, P(R.p, u, 1.95, SALA) + SU * (0.008 + 0.455 * z), c.a_caso(0, 6), 0.05 * z * (-1 if u < -1.2 else 1))


def cesta(c, qui, x, y, r=0.24, alta=0.34, pieno=None):
    """Una cesta bassa: il fianco e' un intreccio grosso, l'orlo una treccia."""
    k, righe = lontano(18, 7), lontano(6, 2)
    a, z = np.arange(k) * math.tau / k, np.linspace(0, alta, righe)
    rr = r * (0.80 + 0.2 * z / alta)[None] * (1 + (0.035 * np.cos(np.arange(k) * math.pi)[:, None] * np.cos(np.arange(righe) * math.pi)[None] if not orti.LONTANO else 0))
    rr = np.broadcast_to(rr, (k, righe))
    p = np.array([[qui(x + math.cos(b) * rr[i, j], y + math.sin(b) * rr[i, j], z[j]) for j in range(righe)] for i, b in enumerate(a)])
    uv = np.stack(np.meshgrid(np.arange(k + 1) / k * 0.16 * 9, z, indexing="ij"), -1)
    buio = 0.80 + 0.25 * (np.add.outer(np.arange(k), np.arange(righe)) % 2)
    griglia(c, "vimini_nassa", p, uv, CALDO * 1.1 * buio[..., None], True)
    griglia(c, "vimini_nassa", p[::-1], uv, CALDO * 0.45 * buio[..., None], True)
    if orti.LONTANO:
        return
    g = np.linspace(0, math.tau, 19)
    V.tubo(c, [qui(x + math.cos(b) * r, y + math.sin(b) * r, alta) for b in g], 0.018, "vimini_nassa", CALDO, 5)
    for s in (0, math.pi):
        t = np.linspace(0, math.pi, 7)
        V.tubo(c, [qui(x + math.cos(s) * r - math.sin(s) * math.cos(h) * 0.09, y + math.sin(s) * r + math.cos(s) * math.cos(h) * 0.09, alta + math.sin(h) * 0.10) for h in t], 0.012, "vimini_nassa", CALDO, 5)
    if pieno:
        tondo(c, qui, x, y, 0, [(r * 0.94, alta * 0.74), (r * 0.5, alta * 0.95), (0.005, alta * 1.02)], pieno, BIANCO * 0.9, 12)


def sacco(c, qui, x, y, seme, gira=0.0, steso=False):
    """Un sacco di tela pieno, legato in cima; da steso e' gonfio sotto e piatto dove poggia."""
    k, prof = lontano(16, 7), np.array([(0.02, 0), (0.19, 0.01), (0.235, 0.09), (0.245, 0.24), (0.22, 0.40), (0.15, 0.50), (0.05, 0.55), (0.06, 0.58), (0.10, 0.64)])
    a = np.arange(k) * math.tau / k
    q = np.stack([np.cos(a)[:, None] * prof[None, :, 0], np.sin(a)[:, None] * prof[None, :, 0] * 0.8, np.broadcast_to(prof[None, :, 1], (k, len(prof)))], -1)
    pieghe = onda(q.reshape(-1, 3), seme, 0.16).reshape(k, -1)
    q[..., :2] *= (1 + 0.09 * pieghe + 0.10 * np.cos(a * 5 + seme)[:, None] * np.clip((prof[:, 1] - 0.3) / 0.25, 0, 1))[..., None]
    if steso:
        q = np.stack([q[..., 2] - 0.3, q[..., 0], np.maximum(q[..., 1], -0.13) + 0.13], -1)
    cg, sg = math.cos(gira), math.sin(gira)
    p = np.array([[qui(x + v[0] * cg - v[1] * sg, y + v[0] * sg + v[1] * cg, v[2]) for v in riga] for riga in q])
    uv = np.stack(np.meshgrid(np.arange(k + 1) / k * 1.4, np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))], indexing="ij"), -1)
    griglia(c, TELA, p, uv + c.caso.random(2), np.array([0.80, 0.70, 0.54]) * (0.86 + 0.2 * pieghe)[..., None], True)


def banco(c):
    """Il banco dove si aggiustano le nasse: due cavalletti e tavole della nave stessa, contro il fianco di levante."""
    qui = in_stiva(-4.02, 1.60)
    for y in (-0.22, 0.0, 0.22):
        asse(c, qui, (-0.84 + c.a_caso(-0.04, 0.04), y, 0.84), (0.84 + c.a_caso(-0.05, 0.05), y, 0.84), 0.212, 0.05, SOLE, CALDO * c.a_caso(0.9, 1.1))
    for x in (-0.58, 0.58):
        asse(c, qui, (x, -0.33, 0.77), (x, 0.33, 0.77), 0.09, 0.09, TRAVE)
        for y in (-1, 1):
            asse(c, qui, (x, y * 0.31, 0.0), (x, y * 0.20, 0.75), 0.08, 0.08, TRAVE, su=(1, 0, 0))
        asse(c, qui, (x, -0.27, 0.28), (x, 0.27, 0.28), 0.05, 0.08, TRAVE)
    if orti.LONTANO:
        return
    nassa(c, qui(-0.45, 0.0, 0.875), 1.0, 0.0)  # quella in riparazione
    for i in range(5):  # vimini tagliati, pronti
        y = -0.05 + i * 0.035
        V.tubo(c, [qui(0.02 + c.a_caso(-0.05, 0.05), y, 0.875), qui(0.72, y + c.a_caso(-0.05, 0.05), 0.885)], 0.006, "vimini_nassa", CALDO * 1.1, 4)
    asse(c, qui, (0.20, -0.21, 0.876), (0.34, -0.19, 0.876), 0.03, 0.022, SOLE, CALDO * 0.6)  # il coltello
    asse(c, qui, (0.34, -0.19, 0.872), (0.50, -0.165, 0.870), 0.028, 0.004, FERRO, BIANCO * 1.1)
    tondo(c, qui, 0.64, -0.20, 0.866, [(0.05, 0), (0.095, 0.045), (0.11, 0.075), (0.10, 0.075), (0.06, 0.02), (0.003, 0.016)], SOLE, CALDO, 12)
    # sotto: una cesta e la matassa di corda nuova
    cesta(c, qui, -0.15, 0.02, 0.22, 0.30)
    a = np.linspace(0, math.tau * 4, 50)
    r = 0.17 + 0.02 * np.sin(a * 1.7)
    A.gomena(c, [qui(0.28 + math.cos(t) * q, 0.02 + math.sin(t) * q, 0.03 + t / a[-1] * 0.13) for t, q in zip(a, r)], 0.018, k=5)


def remo(c, a, b):
    """Un remo appoggiato: manico tondo, pala piatta in basso."""
    d = norma(b - a)
    V.tubo(c, [a + d * 0.55, a + d * 1.2, b - d * 0.25, b - d * 0.24, b], [0.026, 0.028, 0.024, 0.017, 0.017], SOLE, CALDO, 7)
    N.trave(c, a, a + d * 0.62, 0.135, 0.022, GRIGIO, norma(np.cross(d, np.cross(SU, d)) + PORTO * 0.01), SOLE, passo=3)


def attrezzi(c):
    """Quello che lasciano i pescatori: remi contro il fianco, sacchi di sale, badile e cesta accanto alla ghiaia spalata, un paranco al baglio."""
    for u, k in ((-0.12, 0.0), (0.10, 0.07), (0.27, -0.05)):
        a, z = P(R.p, u, 1.72 + k, SALA), SALA + 2.1
        remo(c, a, P(R.p, u + 0.12 + k, float(N.largo(u, z)) - 0.47, z))
    qui = in_stiva(-5.55, -0.95, 15)
    for x, y, g, steso in ((0.0, 0.0, 0.2, False), (-0.42, 0.14, 1.3, False)):
        sacco(c, qui, x, y, int(x * 10) + 31, g, steso)
    qui = in_stiva(3.55, 1.28, 25)
    cesta(c, qui, 0.0, 0.0, 0.25, 0.32, "ghiaia_zavorra")
    # il badile, piantato nel mucchio
    u, w = 4.25, 1.62
    o = P(R.p, u, w, SALA + alta_zavorra(u, w))
    d = norma(SU + PORTO * 0.20 - AVANTI * 0.16)
    V.tubo(c, [o + d * 0.10, o + d * 0.98], 0.019, SOLE, CALDO, 7)
    V.tubo(c, [o + d * 1.0 - AVANTI * 0.075, o + d * 1.0 + AVANTI * 0.075], 0.018, SOLE, CALDO, 6)
    N.trave(c, o - d * 0.16, o + d * 0.17, 0.20, 0.012, RUGGINE, PORTO, FERRO, passo=3)
    # il paranco: cala dal baglio, serviva a tirare su le macine
    u, w = 2.8, 0.62
    alto = P(R.p, u, w, float(R.ponte(u, w)) - 0.20)
    a = np.linspace(0, math.tau, 13)
    A.gomena(c, alto + np.outer(np.cos(a) * 0.19, AVANTI) + np.outer(np.sin(a) * 0.24, SU), 0.020, k=5)
    b1, b2 = alto - SU * 0.46, alto - SU * 1.42
    A.bozzello(c, b1, SU, PORTO, 0.24)
    A.bozzello(c, b2, SU, PORTO, 0.22)
    for s in (-1, 1):
        A.gomena(c, [b1 + AVANTI * s * 0.09, b2 + AVANTI * s * 0.08], 0.012, k=5)
    A.gomena(c, A.pende(b1 + AVANTI * 0.09, P(R.p, u, 0.10, SALA + 1.35), 0.12, 9), 0.012, k=5)
    t = np.linspace(-0.3, 1.25 * math.pi, 10)
    V.tubo(c, np.r_[[b2 - SU * 0.13, b2 - SU * 0.20], b2 - SU * 0.27 + np.outer(np.sin(t) * 0.055 - 0.0, AVANTI) + np.outer(np.cos(t) * 0.055, SU)], 0.011, FERRO, RUGGINE * 1.1, 6)


def lanterna(c, o):
    """Una lanterna di ferro con le lamine di corno: di giorno e' spenta. `o`: la fiamma."""
    fe = RUGGINE * 0.55
    giro = lambda r, h, k=4, s=0.78: o + SU * h + r * (np.cos(np.arange(k) * math.tau / k + s)[:, None] * AVANTI + np.sin(np.arange(k) * math.tau / k + s)[:, None] * PORTO)  # noqa: E731
    sotto, sopra = giro(0.088, -0.13), giro(0.088, 0.13)
    for i in range(4):
        q = np.array([sotto[i], sotto[(i + 1) % 4], sopra[(i + 1) % 4], sopra[i]])
        c.aggiungi("corno", q, [[0, 1, 2, 3]], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float), (1, 1, 1), False)
        V.tubo(c, [sotto[i], sopra[i]], 0.009, FERRO, fe, 5)
        V.tubo(c, [(q[0] + q[1]) / 2 * 1.0, (q[2] + q[3]) / 2], 0.005, FERRO, fe, 4)
    gira = np.stack([AVANTI, PORTO, SU])
    N.TORNITO(c, [(0.004, -0.165), (0.105, -0.16), (0.11, -0.13), (0.004, -0.128)], lambda p: p @ gira + o, FERRO, fe, lontano(12, 5))
    N.TORNITO(c, [(0.004, 0.128), (0.118, 0.13), (0.10, 0.155), (0.05, 0.215), (0.045, 0.245), (0.06, 0.25), (0.004, 0.275)], lambda p: p @ gira + o, FERRO, fe, lontano(12, 5))
    a = np.linspace(0, math.tau, 11)
    V.tubo(c, o + SU * 0.315 + np.outer(np.cos(a) * 0.045, AVANTI) + np.outer(np.sin(a) * 0.045, SU), 0.006, FERRO, fe, 4)


def sotto_baglio(u, w, cabina):
    """Il punto sotto un baglio da cui pende una lanterna, e la sua fiamma."""
    su = P(R.p, u, w, float(R.ponte(u, w)) + (TETTO - 0.15 if cabina else -0.35)) - SU * (0.11 if cabina else 0.0)
    return su, su - SU * (0.48 if cabina else 1.05)


LANTERNE = {"LanternaStiva": (-3.7, 1.15, False), "LanternaCabina": (-6.2, -0.35, True)}


def appesa(nome):
    def fai(c):
        su, fiamma = sotto_baglio(*LANTERNE[nome])
        lanterna(c, fiamma)
        V.tubo(c, [su + SU * 0.06, fiamma + SU * 0.36], 0.007, FERRO, RUGGINE * 0.7, 5)
    return fai


# ---------------------------------------------------------------- la cabina

def riquadro(c, pos, s0, s1, h0, h1, m, colore, b=0.05, su=0.016):
    """Un pannello con il campo rialzato e lo smusso tutt'intorno. pos(s, h, in dentro)."""
    s, h = np.array([s0, s0 + b, s1 - b, s1]), np.r_[h0, h0 + b, np.linspace(h0 + b, h1 - b, 3)[1:-1], h1 - b, h1]
    if orti.LONTANO:
        s, h, su = s[[0, 3]], h[[0, -1]], 0
    H, Q = np.meshgrid(h, s)
    fondo = np.zeros(H.shape)
    fondo[1:-1, 1:-1] = su
    p = pos(Q.ravel(), H.ravel(), fondo.ravel()).reshape(*H.shape, 3)
    buio = np.where(fondo > 0, 1.0, 0.62 if su else 1.0)
    uv = np.stack([Q, H], -1) * S
    # da che parte guarda: verso il centro della cabina
    n = np.cross(p[-1, 0] - p[0, 0], p[0, -1] - p[0, 0])
    if n @ (P(R.p, -4.9, 0, 6.3) - p[0, 0]) < 0:
        p, uv, buio = p[::-1], uv[::-1], buio[::-1]
    griglia(c, m, p, uv + c.caso.random(2), np.asarray(colore) * c.a_caso(0.86, 1.02) * buio[..., None])


def listello(c, pos, a, b, larga, m=ROVERE, colore=CALDO, fuori=0.024):
    """Un pezzo del telaio fra due punti (s, h) della parete."""
    a, b = np.array(a, float), np.array(b, float)
    lungo = np.linalg.norm(b - a)
    d = (b - a) / lungo
    n = np.array([-d[1], d[0]])

    def qui(t, v, g):
        q = a + np.outer(t, d) + np.outer((v - 0.5) * larga, n)
        return pos(q[:, 0], q[:, 1], fuori - g)
    N.striscia(c, m, np.linspace(0, lungo, max(2, int(lungo / lontano(0.55, 3)) + 1)), qui, fuori + 0.004, colore, smusso=0.10, orlo=0.85)


DADO, CORNICE = 0.84, TETTO - 0.42  # quota del listone e della cornice alta, dal ponte


def pannelli(c):
    """Pareti a telai di rovere: sotto il listone il legno e' nudo, sopra resta la vernice avorio. Dove piove dal tetto rotto ne mancano."""
    for lato in (-1, 1):
        def pos(u, h, d, lato=lato):
            z = R.ponte(u, lato * 3.4) + h
            return P(R.p, u, lato * (N.largo(u, z) - VELO - 0.006 - d), z)
        ritti = [-6.36, -5.5, -4.9, -4.3, -3.66, -3.02, -2.52]
        for u0, u1 in zip(ritti, ritti[1:]):
            a, b = u0 + 0.05, u1 - 0.05
            rovinato = lato > 0 and -5.5 < (u0 + u1) / 2 < -2.9
            riquadro(c, pos, a, b, 0.06, DADO - 0.05, ROVERE, CALDO * 0.92)
            if rovinato and -4.9 < (u0 + u1) / 2 < -3.7 and u0 != -4.3:
                continue
            riquadro(c, pos, a, b, DADO + 0.05, CORNICE - 0.04, AVORIO, BIANCO * (0.82 if rovinato else 0.96))
        for u in ritti:
            listello(c, pos, (u, 0.0), (u, CORNICE), 0.10)
        for h, larga, fuori in ((0.06, 0.15, 0.030), (DADO, 0.10, 0.042), (CORNICE, 0.12, 0.040)):
            listello(c, pos, (ritti[0] - 0.05, h), (ritti[-1] + 0.05, h), larga, fuori=fuori)
    # la parete verso il ponte: telai ai lati della porta e cornici alle finestre
    fw, fm, f0, f1 = N.VETRI
    for s in (-1, 1):
        def pos(w, h, d, s=s):
            z = R.ponte(-2.5, s * w) + h
            return P(R.p, -2.545 - d, s * np.minimum(w, N.largo(-2.5, z) - VELO), z)
        m = float(N.largo(-2.5, 5.0)) - VELO - 0.06
        for w0, w1 in ((0.88, fw), (fw, m)):
            riquadro(c, pos, w0 + 0.05, w1 - 0.05, 0.06, DADO - 0.09, ROVERE, CALDO * 0.92)
        for w0, w1 in ((0.88, fw - fm - 0.09), (fw + fm + 0.09, m)):
            riquadro(c, pos, w0 + 0.03, w1 - 0.03, DADO + 0.03, CORNICE - 0.04, AVORIO, BIANCO * 0.95)
        riquadro(c, pos, fw - fm - 0.04, fw + fm + 0.04, f1 + 0.10, CORNICE - 0.04, AVORIO, BIANCO * 0.95, 0.03)
        for w in (0.88, m):
            listello(c, pos, (w, 0.0), (w, CORNICE), 0.10)
        listello(c, pos, (fw, 0.0), (fw, DADO), 0.10)
        for w in (fw - fm - 0.05, fw + fm + 0.05):
            listello(c, pos, (w, DADO), (w, f1 + 0.05), 0.09, fuori=0.045)
        listello(c, pos, (fw - fm - 0.1, f1 + 0.05), (fw + fm + 0.1, f1 + 0.05), 0.09, fuori=0.045)
        for h, larga, fuori in ((0.06, 0.15, 0.030), (DADO, 0.10, 0.060), (CORNICE, 0.12, 0.040)):
            listello(c, pos, (0.84, h), (m + 0.05, h), larga, fuori=fuori)


def tela_a_scacchi(c):
    """La tela dipinta che faceva da tappeto: lisa dove si passa, rialzata e strappata sull'orlo di prua, dove e' entrata l'acqua."""
    lato, n, m = 0.33, 11, 5
    u0, w0 = -6.55, -0.52
    caso = np.random.default_rng(5)
    chiaro, scuro = np.array([0.80, 0.76, 0.66]), np.array([0.095, 0.105, 0.115])
    fitto = lontano(3, 1)
    for i in range(n):
        for j in range(m):
            orlo = i == n - 1 or (i > n - 4 and j in (0, m - 1))
            if orlo and caso.random() < 0.55 or (i, j) in ((6, 0), (4, 4)):
                continue
            t = np.linspace(0, 1, fitto + 1)
            a, b = np.meshgrid(u0 + (i + t) * lato, w0 + (j + t) * lato, indexing="ij")
            q = np.stack([a.ravel(), b.ravel(), a.ravel() * 0], 1)
            alza = 0.010 + 0.006 * np.abs(onda(q, 21, 0.5)) + 0.055 * np.clip((q[:, 0] - (u0 + (n - 1.6) * lato)) / lato, 0, 1.6) ** 1.6
            p = P(R.p, q[:, 0], q[:, 1], R.ponte(q[:, 0], q[:, 1]) + alza).reshape(*a.shape, 3)
            liso = np.clip(0.55 + 0.5 * onda(q, 22, 0.8), 0, 1)[:, None]
            col = (scuro if (i + j) % 2 else chiaro)
            col = (col * (1 - 0.45 * liso) + np.array([0.36, 0.30, 0.23]) * 0.45 * liso) * (0.92 + 0.12 * onda(q, 23, 0.25))[:, None]
            griglia(c, TELA, p, np.stack([a, b], -1) * S, col.reshape(*a.shape, 3))


def tavolo(c):
    """Il tavolo del capitano, davanti alla panca: ci restano la carta e i candelieri; le ciotole sono di chi ci mangia adesso."""
    u, w = R.TAVOLO
    qui = in_cabina(u, w)
    alto = 0.76
    for x in (-0.255, -0.085, 0.085, 0.255):
        asse(c, qui, (x, -0.78, alto - 0.022), (x, 0.78, alto - 0.022), 0.168, 0.044, ROVERE, CALDO * c.a_caso(0.9, 1.05))
    for s in (-1, 1):
        asse(c, qui, (s * 0.25, -0.66, alto - 0.10), (s * 0.25, 0.66, alto - 0.10), 0.035, 0.11, ROVERE, CALDO * 0.85)
        asse(c, qui, (-0.25, s * 0.66, alto - 0.10), (0.25, s * 0.66, alto - 0.10), 0.035, 0.11, ROVERE, CALDO * 0.85)
        asse(c, qui, (s * 0.25, -0.66, 0.13), (s * 0.25, 0.66, 0.13), 0.06, 0.06, ROVERE, CALDO * 0.85)
        for t in (-1, 1):  # gambe tornite a bulbo, come nel Seicento
            tondo(c, qui, s * 0.25, t * 0.66, 0, [(0.045, 0), (0.045, 0.17), (0.028, 0.19), (0.062, 0.33), (0.058, 0.42), (0.028, 0.53), (0.045, 0.56), (0.045, alto - 0.05)] if not orti.LONTANO else [(0.05, 0), (0.05, alto - 0.05)], ROVERE, CALDO * 0.9, 10)
    if orti.LONTANO:
        return
    # la carta: un capo si e' arrotolato, l'altro lo tiene il candeliere
    lungo = lambda y: 0.011 + 0.06 * np.clip((y - 0.20) / 0.14, 0, 1) ** 2 + 0.004 * np.sin(y * 19)  # noqa: E731
    y, x = np.meshgrid(np.linspace(-0.44, 0.34, 30), np.linspace(-0.25, 0.20, 3), indexing="ij")
    p = np.array([[qui(a, b, alto + lungo(b)) for a, b in zip(*r)] for r in zip(x, y)])
    foglio = np.stack([(y + 0.44) / 0.78, (0.20 - x) / 0.45], -1)
    griglia(c, "carta_nave", p[::-1], foglio[::-1], np.array([0.84, 0.81, 0.76]) * (0.96 + 0.04 * np.cos(y * 21))[..., None])
    for x, y, sta in ((0.10, -0.46, 0.10), (-0.20, 0.50, 0.05)):  # due candelieri di ferro, la cera e' colata
        tondo(c, qui, x, y, alto, [(0.062, 0), (0.060, 0.012), (0.022, 0.026), (0.016, 0.07), (0.028, 0.085), (0.014, 0.10), (0.018, 0.16), (0.038, 0.168), (0.038, 0.178), (0.020, 0.18), (0.021, 0.215), (0.016, 0.215)], FERRO, FREDDO * 0.5, 12)
        tondo(c, qui, x, y, alto + 0.20, [(0.024, -0.02), (0.018, 0.02), (0.014, sta), (0.010, sta + 0.008), (0.002, sta + 0.003)], TELA, np.array([1.0, 0.95, 0.78]), 8)
    for x, y, r in ((-0.02, 0.60, 0.085), (0.18, 0.42, 0.075)):
        tondo(c, qui, x, y, alto, [(r * 0.5, 0), (r * 0.9, r * 0.4), (r, r * 0.75), (r * 0.9, r * 0.75), (r * 0.55, r * 0.22), (0.003, r * 0.18)], ROVERE, CALDO * 1.25 * c.a_caso(0.8, 1.0), 12)
    V.tubo(c, [qui(-0.07, 0.57, alto + 0.03), qui(0.02, 0.66, alto + 0.075)], [0.014, 0.006], SOLE, CALDO, 5)  # il cucchiaio
    tondo(c, qui, 0.20, 0.64, alto, [(0.040, 0), (0.044, 0.05), (0.038, 0.105), (0.031, 0.105), (0.032, 0.02), (0.002, 0.018)], ROVERE, CALDO, 10)


def armadio(c):
    """La credenza del capitano, fissata al fianco: un'anta e' rimasta aperta e dentro non c'e' quasi piu' niente."""
    qui = in_cabina(*R.ARMADIO)
    L, W, H = 0.56, 0.22, 1.42  # mezza lunghezza, mezza profondita', altezza; il fronte guarda il porto (+y)
    for x in (-L + 0.02, 0.0, L - 0.02):
        asse(c, qui, (x, 0, 0.06), (x, 0, H), 2 * W - 0.03, 0.035, ROVERE, CALDO * 0.85, (1, 0, 0))
    for h in (0.10, 0.62, 0.98, H - 0.02):
        asse(c, qui, (-L, 0, h), (L, 0, h), 2 * W - 0.03, 0.03, ROVERE, CALDO * 0.8)
    asse(c, qui, (-L, -W + 0.01, H / 2), (L, -W + 0.01, H / 2), H - 0.06, 0.02, ROVERE, CALDO * 0.5, (0, 1, 0))
    asse(c, qui, (-L - 0.05, 0.02, H + 0.02), (L + 0.05, 0.02, H + 0.02), 2 * W + 0.09, 0.05, ROVERE, CALDO)
    asse(c, qui, (-L - 0.025, 0.01, H - 0.03), (L + 0.025, 0.01, H - 0.03), 2 * W + 0.04, 0.05, ROVERE, CALDO * 0.9)
    asse(c, qui, (-L - 0.03, 0.01, 0.05), (L + 0.03, 0.01, 0.05), 2 * W + 0.04, 0.10, ROVERE, CALDO * 0.8)

    def anta(x0, verso, gradi, h0, h1):
        a = math.radians(gradi)

        def pos(s, h, d):
            s, h, d = np.broadcast_arrays(*(np.asarray(v, float) for v in (s, h, d)))
            return np.array([qui(x0 + verso * (i * math.cos(a)) + verso * (-k) * -math.sin(a) * -1, W + i * math.sin(a) + k * math.cos(a), j) for i, j, k in zip(s.ravel(), h.ravel(), d.ravel())])
        larga = L - 0.03
        for s in (0.035, larga - 0.035):
            listello(c, pos, (s, h0), (s, h1), 0.07)
        for h in (h0 + 0.035, h1 - 0.035):
            listello(c, pos, (0.0, h), (larga, h), 0.07)
        riquadro(c, pos, 0.06, larga - 0.06, h0 + 0.06, h1 - 0.06, ROVERE, CALDO * 0.95, 0.045, 0.014)
        if gradi and not orti.LONTANO:  # il rovescio dell'anta aperta
            q = np.array([pos(s, h, -0.006)[0] for s, h in ((0, h0), (0, h1), (larga, h1), (larga, h0))])
            f = [[0, 1, 2, 3]] if np.cross(q[1] - q[0], q[2] - q[0]) @ (pos(0.2, 1, 0)[0] - pos(0.2, 1, 0.1)[0]) > 0 else [[3, 2, 1, 0]]
            uv = np.array([[(0, h0), (0, h1), (larga, h1), (larga, h0)]])
            c.aggiungi(ROVERE, q, f, uv if f[0][0] == 0 else uv[:, ::-1], CALDO * 0.6, False)
        if not orti.LONTANO:
            V.bozza(c, (0, 0, 0), (0.018, 0.018, 0.018), "bronzo_verde", BIANCO, lambda q: pos(larga - 0.05, (h0 + h1) / 2, 0.045)[0] + q, 8)
    anta(-L + 0.015, 1, 0, 0.12, H - 0.05)
    anta(L - 0.015, -1, 74, 0.12, H - 0.05)
    if orti.LONTANO:
        return
    for x, y, h, alta in ((0.16, 0.02, 0.635, 0.24), (0.27, -0.06, 0.635, 0.21), (0.44, 0.04, 0.995, 0.25)):
        tondo(c, qui, x, y, h, [(0.045, 0), (0.050, 0.02), (0.050, alta * 0.5), (0.018, alta * 0.68), (0.015, alta * 0.95), (0.020, alta), (0.003, alta)], "vetro_nave", np.array([0.55, 0.75, 0.55]), 10)
    for i, (x, alta) in enumerate(((0.08, 0.21), (0.125, 0.24), (0.175, 0.20), (0.225, 0.23))):  # quattro libri gonfi d'acqua
        asse(c, qui, (x, -0.03, 0.995), (x + 0.01 * i, -0.03, 0.995 + alta), 0.15, 0.042, TELA, [(0.34, 0.13, 0.09), (0.16, 0.18, 0.13), (0.36, 0.25, 0.13), (0.20, 0.11, 0.08)][i], (1, 0, 0))


def cassa(c):
    qui = in_cabina(-5.0, 0.7)
    su = qui(0, 0, 1) - qui(0, 0, 0)
    L, W = 0.55, 0.30
    for h0 in (0.02, 0.15, 0.28):  # tre assi per lato
        for s in (-1, 1):
            asse(c, qui, (-L, s * (W - 0.02), h0 + 0.06), (L, s * (W - 0.02), h0 + 0.06), 0.04, 0.126, SOLE)
            asse(c, qui, (s * (L - 0.02), -W + 0.04, h0 + 0.06), (s * (L - 0.02), W - 0.04, h0 + 0.06), 0.04, 0.126, SOLE, CALDO * 0.95)
    for y, h, p in ((-0.235, 0.455, -0.30), (-0.08, 0.492, -0.08), (0.08, 0.492, 0.08), (0.235, 0.455, 0.30)):  # il coperchio, appena bombato
        asse(c, qui, (-L - 0.02, y, h), (L + 0.02, y, h), 0.168, 0.045, SOLE, GRIGIO, (0, p, 1))
    for s in (-1, 1):
        asse(c, qui, (s * (L - 0.005), -W, 0.43), (s * (L - 0.005), W, 0.43), 0.035, 0.07)
        asse(c, qui, (-L, s * (W - 0.012), 0.43), (L, s * (W - 0.012), 0.43), 0.035, 0.05)
    if orti.LONTANO:
        return
    n, m = qui(1, 0, 0) - qui(0, 0, 0), qui(0, 1, 0) - qui(0, 0, 0)
    for x in (-0.34, 0.34):  # le cinghie di ferro: salgono davanti, passano sul coperchio, scendono dietro
        A.staffa(c, [qui(x, y, h) for y, h in ((-W - 0.003, 0.01), (-W - 0.003, 0.40), (-W - 0.012, 0.445), (-0.16, 0.500), (0, 0.517), (0.16, 0.500), (W + 0.012, 0.445), (W + 0.003, 0.40), (W + 0.003, 0.01))], 0.055, -n)
        N.teste(c, [qui(x, s * (W + 0.010), h) for s in (-1, 1) for h in (0.08, 0.34)], [m * s for s in (-1, 1) for _ in range(2)], 0.013)
    for s in (-1, 1):  # la piastra di bronzo con il buco della chiave, davanti e dietro uguale
        a = np.arange(16) * math.tau / 16
        r = 0.062 * (1 + 0.22 * np.cos(a * 4))
        foglia = np.r_[np.stack([np.cos(a) * r, np.sin(a) * r * 1.25], 1), [[0, 0]]]
        p = np.array([qui(x, s * (W + 0.006 + (0.007 if i == 16 else 0)), 0.375 + h) for i, (x, h) in enumerate(foglia)])
        g = np.array([[16, i, (i + 1) % 16] for i in range(16)])[:, ::-s]
        c.aggiungi("bronzo_verde", p, g, foglia[g], BIANCO, False)
        t = np.linspace(-1, 1, 7)
        A.gomena(c, [qui(s * (L + 0.012 + 0.045 * (1 - k * k)), k * 0.10, 0.27 - 0.10 * (1 - k * k)) for k in t], 0.013, k=5)


def panno(c, qui, x0, x1, y0, y1, h, colore, seme, pieghe=0.03, n=(14, 11), cala=0.0):
    """Una stoffa buttata su un piano, con le sue pieghe; `cala`: quanto scende oltre il bordo y0."""
    x, y = np.meshgrid(np.linspace(x0, x1, lontano(n[0], 3)), np.linspace(y0, y1, lontano(n[1], 3)), indexing="ij")
    q = np.stack([x.ravel(), y.ravel(), x.ravel() * 0], 1)
    alza = h + pieghe * np.abs(onda(q * (1, 0.35, 1), seme, 0.22)) + pieghe * 0.5 * np.abs(onda(q, seme + 1, 0.13))
    giu = np.clip((y0 + cala - q[:, 1]) / max(cala, 1e-6), 0, 1) if cala else 0 * q[:, 1]
    yy = q[:, 1] + giu * cala * 0.96
    orlo = np.minimum.reduce([q[:, 0] - x0, x1 - q[:, 0], y1 - q[:, 1]])
    alza = np.where(giu > 0, alza - giu * cala, h + (alza - h) * np.clip(orlo / 0.05, 0.1, 1))
    p = np.array([qui(a + 0.02 * math.sin(b * 9), b - 0.02 * g, k) for a, b, k, g in zip(q[:, 0], yy, alza, giu)]).reshape(*x.shape, 3)
    ombra = (0.84 + 0.2 * np.abs(onda(q * (1, 0.35, 1), seme, 0.22))).reshape(*x.shape, 1)
    griglia(c, TELA, p, np.stack([x, y], -1) + c.caso.random(2), np.asarray(colore) * ombra)


def cuccetta(c):
    """La cuccetta a cassone: il materasso e' vecchio, la coperta e' di chi ci dorme quando il mare non lascia tornare."""
    qui = in_cabina(-6.37, 1.65)
    L, W = 0.85, 0.45
    for s in (-1, 1):
        asse(c, qui, (-L, s * (W - 0.02), 0.25), (L, s * (W - 0.02), 0.25), 0.04, 0.40, ROVERE)
        asse(c, qui, (s * (L - 0.02), -W, 0.28), (s * (L - 0.02), W, 0.28), 0.04, 0.46, ROVERE, CALDO * 0.95)
        for t in (-1, 1):
            asse(c, qui, (s * (L - 0.03), t * (W - 0.03), 0), (s * (L - 0.03), t * (W - 0.03), 0.60), 0.075, 0.075, ROVERE, CALDO * 0.85, (1, 0, 0))

    def pos(x, h, d):
        x, h, d = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, h, d)))
        return np.array([qui(a, -W - k, b) for a, b, k in zip(x.ravel(), h.ravel(), d.ravel())])
    for x0, x1 in ((-0.75, -0.03), (0.03, 0.75)):
        riquadro(c, pos, x0, x1, 0.09, 0.40, ROVERE, CALDO, 0.04, 0.014)
    panno(c, qui, -L + 0.04, L - 0.04, -W + 0.04, W - 0.04, 0.46, (0.72, 0.62, 0.46), 7, 0.035, (12, 8))
    panno(c, qui, -0.20, 0.72, -W - 0.16, W - 0.06, 0.485, (0.27, 0.32, 0.36), 9, 0.05, (17, 15), 0.16)
    if not orti.LONTANO:
        V.bozza(c, (0, 0, 0), (1, 1, 1), TELA, np.array([0.84, 0.76, 0.60]), lambda q: np.array([qui(-0.62 + a * 0.15, b * 0.29, 0.525 + k * 0.06) for a, b, k in np.sign(q) * np.abs(q) ** 0.75]), 12)


def focolare(c):
    """Il focolare di bordo, rimesso in uso: un cassone di quercia, mattoni su tre lati, sabbia e cenere, la pentola al gancio."""
    qui = in_cabina(-3.1, -2.3)
    for s in (-1, 1):
        asse(c, qui, (-0.60, s * 0.61, 0.11), (0.60, s * 0.61, 0.11), 0.08, 0.22, TRAVE, CALDO * 0.8)
        asse(c, qui, (s * 0.56, -0.57, 0.11), (s * 0.56, 0.57, 0.11), 0.08, 0.22, TRAVE, CALDO * 0.8)
        for t in (-1, 1):
            asse(c, qui, (s * 0.555, t * 0.605, 0.0), (s * 0.555, t * 0.605, 0.27), 0.11, 0.11, TRAVE, CALDO * 0.85, (1, 0, 0))

    def mattone(x, y, h, lungo_x):
        b = np.array([0.235, 0.112, 0.062] if lungo_x else [0.112, 0.235, 0.062]) * (1 - c.a_caso(0, 0.04))
        g = c.a_caso(-0.03, 0.03)
        fumo = 1 - 0.55 * c.caso.random() ** 2
        tono = np.array([1.0, c.a_caso(0.82, 1.0), c.a_caso(0.80, 1.0)]) * c.a_caso(0.7, 1.05) * fumo

        def posa(p):
            return np.array([qui(x + a * math.cos(g) - d * math.sin(g), y + a * math.sin(g) + d * math.cos(g), h + k) for a, d, k in p - b * (0.5, 0.5, 0)])
        pv.blocco(c, "mattone", b, posa, 0.010, 0.5, 0.004, 0.004, tono)
    for f in range(3):
        h, sfasa = 0.225 + f * 0.070, 0.122 if f % 2 else 0.0
        for y in np.arange(-0.44 + sfasa, 0.46, 0.245):
            for s in (-1, 1):
                if not (y > 0.30 and f == 2 and s > 0):  # due mattoni caduti
                    mattone(s * 0.50, y, h, False)
        for x in np.arange(-0.34 + sfasa * 0.6, 0.40, 0.245):
            mattone(x, -0.53, h, True)
    k = lontano(13, 5)
    x, y = np.meshgrid(np.linspace(-0.45, 0.45, k), np.linspace(-0.48, 0.58, k), indexing="ij")
    q = np.stack([x.ravel(), y.ravel(), x.ravel() * 0], 1)
    cuore = np.exp(-(q[:, 0] ** 2 + (q[:, 1] + 0.05) ** 2) / 0.06)
    h = 0.235 + 0.075 * cuore + 0.014 * onda(q, 3, 0.12)
    p = np.array([qui(a, b, z) for (a, b, _), z in zip(q, h)]).reshape(k, k, 3)
    griglia(c, "cenere", p, np.stack([x, y], -1), (0.62 + 0.38 * cuore + 0.10 * onda(q, 4, 0.15)).reshape(k, k, 1) * np.array([1.0, 0.98, 0.95]))
    if orti.LONTANO:
        return
    for i in range(7):  # tizzoni spenti, con le teste verso il centro come si spingono nel fuoco
        a, r = i * 0.9 + c.a_caso(-0.25, 0.25), c.a_caso(0.07, 0.11)
        d, lungo = np.array([math.cos(a), math.sin(a)]), c.a_caso(0.12, 0.24)
        o, e = d * r + (0, -0.05), d * (r + lungo) + (0, -0.05)
        for k0, k1, tinta in ((0.0, 0.45, 0.10), (0.45, 1.0, 0.45)):
            p0, p1 = o + (e - o) * k0, o + (e - o) * k1
            V.tubo(c, [qui(*p0, 0.345 - 0.05 * k0), qui(*p1, 0.345 - 0.05 * k1)], (0.022 + 0.006 * k0, 0.022 + 0.006 * k1), TRAVE, CALDO * tinta, 6)
    # legna della nave, pronta contro il cassone
    for i, (y, h) in enumerate(((0.73, 0.05), (0.84, 0.05), (0.785, 0.13))):
        asse(c, qui, (-0.34 + 0.05 * i, y, h), (0.20 + 0.06 * i, y + 0.02, h), 0.09, 0.075, SOLE, GRIGIO * c.a_caso(0.8, 1.0))
    # la catena e la pentola: pendono dal baglio, a piombo
    alto = P(R.p, -3.4, -2.3, R.ponte(-3.4, -2.3) + R.CASSERO) - SU * 0.30
    base = qui(0, 0, 0)
    fondo = base[2] + 0.56
    t = np.linspace(0, math.tau, 9)
    passo = 0.085
    quanti = int((alto[2] - fondo - 0.42) / passo)
    for i in range(quanti):
        d = AVANTI if i % 2 else PORTO
        V.tubo(c, alto - SU * (i * passo) + np.outer(np.cos(t) * 0.020, d) + np.outer(np.sin(t) * 0.052, SU), 0.0075, FERRO, FREDDO * (1.1, 1.0, 0.9) * 0.62, 4)
    o = alto - SU * (quanti * passo + 0.01)
    V.tubo(c, [o + SU * 0.05, o - SU * 0.10, o - SU * 0.14 + PORTO * 0.03, o - SU * 0.11 + PORTO * 0.055], 0.009, FERRO, FREDDO * (1.1, 1.0, 0.9) * 0.62, 5)
    sta = o - SU * 0.42
    gira = np.stack([AVANTI, PORTO, SU])
    N.TORNITO(c, [(0.004, 0.0), (0.09, 0.008), (0.145, 0.06), (0.155, 0.12), (0.130, 0.175), (0.145, 0.20), (0.132, 0.20), (0.118, 0.175), (0.13, 0.10), (0.004, 0.06)], lambda p: p @ gira + sta, FERRO, FREDDO * 0.34, 16)
    a = np.linspace(0, math.pi, 10)
    V.tubo(c, sta + SU * 0.18 + np.outer(np.cos(a) * 0.14, AVANTI) + np.outer(np.sin(a) * 0.125, SU), 0.008, FERRO, FREDDO * 0.45, 5)


def cuscino(c, qui, x, y, h, a, b, alto, colore, seme, n=(20, 10), squadra=6):
    """Un sacco imbottito posato in piano: mezzi lati a e b, gonfio in mezzo, l'orlo che torna a terra."""
    t, v = (np.sin(np.linspace(-1, 1, lontano(k, 4)) * math.pi / 2) for k in n)
    i, j = np.meshgrid(t, v, indexing="ij")
    q = np.stack([i.ravel() * a, j.ravel() * b, i.ravel() * 0], 1)
    gonfio = ((1 - np.abs(i) ** squadra) * (1 - np.abs(j) ** squadra)) ** (1 / 3)
    mosso = onda(q, seme, 0.24).reshape(i.shape)
    p = np.array([qui(x + k[0], y + k[1], h + g) for k, g in zip(q, (gonfio * (alto + alto * 0.14 * mosso)).ravel())]).reshape(*i.shape, 3)
    griglia(c, TELA, p, np.stack([i * a, j * b], -1) + c.caso.random(2), np.asarray(colore) * (0.72 + 0.28 * gonfio + 0.10 * mosso)[..., None])


def pagliericcio(c):
    """Un sacco di paglia per terra, accanto al tavolo: il secondo posto per chi resta bloccato dal mare."""
    qui = in_cabina(*R.PAGLIERICCIO, 90)
    cuscino(c, qui, 0, 0, 0, 1.06, 0.34, 0.185, (0.98, 0.84, 0.58), 31, squadra=12)
    cuscino(c, qui, -0.84, 0.02, 0.15, 0.17, 0.27, 0.10, (1.05, 0.96, 0.76), 33, (10, 10), 3)
    if not orti.LONTANO:
        panno(c, qui, -0.35, 0.80, -0.40, 0.30, 0.20, (0.62, 0.40, 0.28), 27, 0.035, (18, 15), 0.12)


def pelli_e_panni(c):
    """Sulla panca di poppa: una vela piegata per sedersi e un cesto da viaggio; alla parete, i cappotti di tela incerata."""
    def qui(x, y, h):
        u = -7.28 + x / S
        return P(R.p, u, y / S, R.ponte(-7.28, 0) + VERO(0.48)) + SU * h
    panno(c, qui, -0.17, 0.19, 1.05, 1.75, 0.045, (0.62, 0.54, 0.40), 15, 0.03, (8, 12))
    panno(c, qui, -0.15, 0.17, 1.10, 1.70, 0.085, (0.70, 0.62, 0.47), 17, 0.03, (8, 12))
    cesta(c, lambda x, y, h: qui(x, y, h + 0.01), 0.02, -1.55, 0.17, 0.22)


# ---------------------------------------------------------------- la grata

def anta(c, lato, aperta):
    """Mezza grata: telaio e listelli incastrati. Aperte, stanno rovesciate una sull'altra a levante: a ponente c'e' la credenza."""
    b0, b1, b2, b3 = R.BOCCAPORTO
    qui0 = in_cabina((b0 + b1) / 2, (b2 + b3) / 2)
    L, W = (b1 - b0) / 2 * S - 0.01, (b3 - b2) / 2 * S - 0.008

    def qui(x, y, h):
        if not aperta:
            return qui0(x, y, h)
        if lato > 0:
            return qui0(x, 2 * W + 0.03 - y, 0.095 - h)
        return qui0(0.05 - x + y * 0.06, 2 * W + 0.06 + y + x * 0.06, 0.195 - h)

    def legno(x0, y0, x1, y1, largo, alto_, h=0.0, tono=1.0):
        asse(c, qui, (x0, lato * y0, h - 0.045), (x1, lato * y1, h - 0.045), largo, alto_, SOLE, CALDO * tono)
    legno(-L, W - 0.05, L, W - 0.05, 0.10, 0.09)
    legno(-L, 0.055, L, 0.055, 0.10, 0.09)
    for x in (-L + 0.05, L - 0.05):
        legno(x, 0.10, x, W - 0.10, 0.10, 0.09)
    for x in np.linspace(-L + 0.10, L - 0.10, lontano(13, 7))[1:-1]:
        legno(x, 0.09, x, W - 0.09, 0.055, 0.045, 0.012, 0.9)
    for y in np.linspace(0.10, W - 0.10, 5)[1:-1]:
        legno(-L + 0.09, y, L - 0.09, y, 0.055, 0.04, -0.016, 0.85)
    if orti.LONTANO:
        return
    n = qui(1, 0, 0) - qui(0, 0, 0)
    for x in (-L * 0.62, L * 0.62):  # bandelle e cardini
        A.staffa(c, [qui(x, lato * y, 0.003) for y in (0.05, W + 0.02)], 0.06, n if (lato > 0) != aperta else -n, colore=FREDDO)


PIOLI, CAMPATA, SPALLA = 16, 0.3, 0.25  # i pioli che KitLadder fa salire: uno ogni 30 cm


def scala_a_pioli(c, qui, alta):
    """La scala della stiva: x di traverso, y lungo i montanti dal piede, h verso chi sale. Un piolo rifatto, uno fermato con la canapa."""
    tinta = CALDO * 0.92
    for s in (-1, 1):
        x = s * (SPALLA + 0.032)
        asse(c, qui, (x, 0.05, 0), (x, alta - 0.05, 0), 0.052, 0.095, SOLE, tinta * c.a_caso(0.9, 1.05))
        # il gancio di ferro che la tiene alla battuta del boccaporto
        su = [(x, alta - 0.50, -0.052), (x, alta - 0.25, -0.052), (x, alta - 0.03, -0.054), (x, alta + 0.02, -0.075), (x, alta + 0.032, -0.13), (x, alta + 0.03, -0.24)]
        A.staffa(c, [qui(*p) for p in su], 0.045, qui(1, 0, 0) - qui(0, 0, 0), colore=FREDDO)
        if orti.LONTANO:
            continue
        asse(c, qui, (x, 0.0, 0), (x, 0.14, 0), 0.062, 0.105, FERRO, FREDDO * 0.9)  # la scarpa
        N.teste(c, [qui(x, y, 0.049) for y in (0.45, alta * 0.5, alta - 0.40)], [qui(0, 0, 1) - qui(0, 0, 0)] * 3, 0.012)
    for i in range(PIOLI):
        y, r = (i + 0.5) * CAMPATA, 0.0215 * c.a_caso(0.95, 1.06)
        t = np.linspace(0, 1, lontano(9, 2))
        passi = np.exp(-(((t - 0.5) / 0.2) ** 2)) * (not orti.LONTANO)  # dove si mette il piede e' liscio, chiaro e un po' mangiato
        lungo = 2 * (SPALLA + 0.078)
        profilo = np.r_[[(0.0, 0.0)], np.stack([r * (1 - 0.14 * passi), t * lungo], 1), [(0.0, lungo)]]
        nuovo = i == 3
        tinte = (tinta * (1.25 if nuovo else c.a_caso(0.9, 1.08))) * (1 + 0.32 * np.r_[0, passi, 0])[:, None]
        storto = c.a_caso(-0.009, 0.009)
        N.TORNITO(c, profilo, lambda p, y=y, k=storto: np.array([qui(z - lungo / 2, y + b + k * (2 * z / lungo - 1), a) for a, b, z in p]), SOLE, tinta, 4 if orti.LONTANO else 8, tinte)
        if i == 5 and not orti.LONTANO:
            for s in (-1, 1):
                legatura(c, qui, s * (SPALLA + 0.032), y)


def legatura(c, qui, x, y):
    """Canapa incrociata fra piolo e montante."""
    for v in (-1, 1):
        a = np.linspace(0, 2 * math.pi * 3, 28)
        pv.filo(c, [qui(x + 0.036 * math.cos(b) + 0.004 * (b / 6 - 1.5), y + v * 0.036 * math.cos(b) + 0.006 * (b / 6 - 1.5), 0.056 * math.sin(b)) for b in a], 0.006, k=4)


def scala_calata(c):
    """Agganciata alla battuta di prua del boccaporto, ritta fino al pagliolo: dove KitLadder la fa salire."""
    u, w = R.BOCCAPORTO[1] - 0.05, (R.BOCCAPORTO[2] + R.BOCCAPORTO[3]) / 2
    piede = in_stiva(u, w)
    alta = float((P(R.p, u, w, R.ponte(u, w)) - piede(0, 0, 0)) @ SU)
    scala_a_pioli(c, lambda x, y, h: piede(-h, x, y), alta)


def scala_riposta(c):
    """Finche' la grata e' chiusa: coricata sotto i bagli, in braghe di canapa. Si vede attraverso la grata."""
    u, w = -6.65, (R.BOCCAPORTO[2] + R.BOCCAPORTO[3]) / 2
    ponte = in_cabina(u, w)
    sotto = -0.62
    alta = float((P(R.p, R.BOCCAPORTO[1], w, R.ponte(R.BOCCAPORTO[1], w)) - P(R.p, R.BOCCAPORTO[1], w, SALA)) @ SU)
    scala_a_pioli(c, lambda x, y, h: ponte(y, x, sotto - h), alta)
    for y in (0.35, alta - 0.55):
        for s in (-1, 1):
            x = s * (SPALLA + 0.032)
            giro = [(x - s * 0.01, -0.12), (x + s * 0.034, sotto + 0.07), (x + s * 0.036, sotto - 0.05), (x, sotto - 0.062), (x - s * 0.036, sotto - 0.05), (x - s * 0.034, sotto + 0.07), (x - s * 0.02, -0.12)]
            pv.filo(c, [ponte(y + 0.01 * k, a, h) for k, (a, h) in enumerate(giro)], 0.010, k=lontano(6, 3))


def grata(aperta):
    def fai(c):
        (scala_calata if aperta else scala_riposta)(c)
        for lato in (-1, 1):
            anta(c, lato, aperta)
        if not aperta and not orti.LONTANO:  # il paletto
            qui = in_cabina((R.BOCCAPORTO[0] + R.BOCCAPORTO[1]) / 2, (R.BOCCAPORTO[2] + R.BOCCAPORTO[3]) / 2)
            asse(c, qui, (0.45, -0.24, 0.045), (0.45, 0.24, 0.045), 0.07, 0.06)
            for y in (-0.15, 0.15):
                asse(c, qui, (0.38, y, 0.05), (0.52, y, 0.05), 0.06, 0.10, SOLE, CALDO * 0.85)
    return fai


LAVORI = {"CalcePonente": fodera_a_calce(-1), "CalceLevante": fodera_a_calce(1), "CalceSpecchio": specchio_a_calce, "Braccioli": braccioli, "Zavorra": zavorra, "Botti": botti, "Paratia": paratia, "Puntali": puntali,
          "Macine": macine, "MacinaFuori": macina_fuori, "Nasse": nasse, "Banco": banco, "Attrezzi": attrezzi, "LanternaStiva": appesa("LanternaStiva"),
          "Pannelli": pannelli, "TelaScacchi": tela_a_scacchi, "Tavolo": tavolo, "Armadio": armadio, "LanternaCabina": appesa("LanternaCabina"), "Cassa": cassa, "Cuccetta": cuccetta, "Focolare": focolare,
          "Panni": pelli_e_panni, "Pagliericcio": pagliericcio, "GrataChiusa": grata(False), "GrataAperta": grata(True)}

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci(LAVORI, 9900)
    print("fiamme", [[round(float(v), 3) for v in (q[0], q[2], -q[1])] for q in (sotto_baglio(*a)[1] for a in LANTERNE.values())])
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], **orti.FILE)
