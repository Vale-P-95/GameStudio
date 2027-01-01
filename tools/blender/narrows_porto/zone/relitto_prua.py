"""La prua della nave nera: scafo a pece con cinte, sperone con la polena d'ariete, bompresso spezzato, cubie, gru e ancora.

Lo usa relitto_nave.py, che passa se stesso in N. Modelli: galeone di kuma chan, replica nera di CaptMikey9, Vasa (foto e autori in
design/levels/narrows/relitto-secca.md). Coordinate come in relitto.py: q(u, w, z) con u verso prua, w verso il porto, z in alto.
Ogni pezzo regge qualcosa: il tagliamare porta lo sperone, lo sperone la polena e le trinche che tengono giu' il bompresso; le cubie fanno
passare la gomena dell'ancora, la gru la tiene lontana dallo scafo.
"""
import math

import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator

import orti
import relitto as R
import relitto_alberatura as A
import relitto_poppa as V
from pezzi_veri import onda

N = None
NERO, INTAGLIO = V.NERO, V.INTAGLIO
M = V.M
CINTE = [(0.20, 0.26, 0.17), (1.46, 0.24, 0.15)]
BOMPRESSO = (np.array(R.BOMPRESSO[0]), np.array(R.BOMPRESSO[1]))
GRU = 4.0  # dove sta la gru dell'ancora


def Q(u, w, z):
    return N.P(R.q, u, w, z)


def asse_u():
    return np.subtract(R.q(1, 0), R.q(0, 0)) / R.SCALA


def asse_w():
    return np.subtract(R.q(0, 1), R.q(0, 0)) / R.SCALA


SU = np.array([0, 0, 1.0])


def sul_fianco(lato):
    """pos(u, giu dal ponte, fuori): lo spessore si misura in fuori dalla curva, non di traverso alla nave."""
    def f(u, giu, fuori):
        u, giu = np.asarray(u, float), np.asarray(giu, float)
        z = R.ponte_di_prua(u) - giu
        pende = (N.largo_prua(u + 0.05, z) - N.largo_prua(u - 0.05, z)) / 0.1
        return Q(u, lato * (N.largo_prua(u, z) + np.asarray(fuori, float) * np.sqrt(1 + np.minimum(pende ** 2, 3.0))), z)
    return f


def murata(u):
    """Altezza del fasciame sopra il ponte: sale verso il dritto."""
    return R.vero(np.interp(u, (-3.0, 1.0, 5.6), (0.42, 0.50, 0.80)))


def bordi(u):
    u = np.asarray(u, float)
    q = R.ponte_di_prua(u)
    alto = np.where(u > -3.0, murata(u), 0.0)
    return q, q + alto, q + np.where(u > -3.0, murata(u), -0.05)


# ---------------------------------------------------------------- lo scafo

def scafo(c):
    for lato in (-1, 1):
        N.fianco(c, R.q, N.largo_prua, lato, bordi, -0.2, N.PRUA0, 5.3, N.COSTE_PRUA, -1, fine=lambda z: N.dritto_u(z) - 0.02, mano=lambda k: "pece", fitto=0.42, nodi=(-3.01, -2.99, 4.9))
        N.ordinate(c, R.q, N.largo_prua, (lato,), N.COSTE_PRUA, bordi, -0.1)
        f = sul_fianco(lato)
        punte, versi = [], []
        for giu, alta, grossa in CINTE:
            fine = float(N.dritto_u(R.ponte_di_prua(5.7) - giu)) - 0.03
            capi = [-4.45 + c.a_caso(-0.1, 0.4), c.a_caso(-0.3, 0.7), fine]
            for a, b in zip(capi, capi[1:]):
                N.striscia(c, M("nero"), N.passi(a + 0.006, b - 0.006, 0.4), lambda u, v, d, giu=giu, alta=alta, grossa=grossa: f(u, giu + alta * (0.5 - v), grossa - d), grossa + 0.03, NERO * 1.1, smusso=0.10, orlo=1.25)
            for u in N.COSTE_PRUA:
                if R.ponte_di_prua(u) - giu < R.SCOGLI + 0.05:
                    continue
                for k in (-0.06, 0.06):
                    p = f(u + k * 0.6, giu + k, grossa + 0.002)
                    punte.append(p), versi.append(p - f(u + k * 0.6, giu + k, grossa - 0.1))
                if c.caso.random() < 0.4:
                    V.colatura(c, lambda x, y, o, giu=giu, alta=alta: f(x, giu + alta / 2 + y, o + 0.035), u, 0.15 + 0.8 * c.caso.random() ** 2, c.a_caso(0.08, 0.30), V.RUGGINE if c.caso.random() < 0.6 else V.SALE)
        N.teste(c, punte, versi, 0.034)
        # capo di banda sopra il fasciame, poi la ringhiera aperta fino alla gru
        N.striscia(c, M("sole"), N.passi(-2.95 + c.a_caso(0, 0.3), 5.75, 0.45), lambda u, v, d: Q(u, lato * (N.largo_prua(u, R.ponte_di_prua(u) + murata(u)) - 0.07 + (v - 0.5) * 0.24), R.ponte_di_prua(u) + murata(u) + 0.05 - d), 0.06, N.GRIGIO)
        for a, b in ((-2.9 + c.a_caso(0, 0.4), 3.5),):
            A.ringhiera(c, lambda u, h, d: Q(u, lato * (N.largo_prua(u, R.ponte_di_prua(u) + murata(u)) - 0.07 + d), R.ponte_di_prua(u) + murata(u) + 0.05 + h), a, b, 0.40)
    n = asse_w()
    N.trave(c, Q(5.25, 0, -0.7), Q(6.55, 0, 3.75), 0.40, 0.50, NERO * 1.1, n, M("nero"), fine=True)


def cubie(c):
    """Gli occhi di ferro: cuscino di quercia, anello, buio dentro. Da quello di levante esce la gomena dell'ancora."""
    for lato in (-1, 1):
        f = sul_fianco(lato)
        u, giu = 5.02, 0.80
        o = f(u, giu, 0.03)
        fuori = f(u, giu, 0.3) - o
        lungo = f(u + 0.1, giu, 0.03) - f(u - 0.1, giu, 0.03)
        n = np.cross(lungo, SU) * lato
        n = n / np.linalg.norm(n) * np.sign(np.dot(n, fuori))
        t = np.cross(SU, n)
        def qui(q, o=o, n=n, t=t):
            return o + q[..., :1] * t + q[..., 1:2] * SU + q[..., 2:] * n
        V.bozza(c, (0, 0, -0.02), (0.36, 0.34, 0.14), M("nero"), NERO * 1.15, qui, 16)
        a = np.linspace(0, math.tau, 8 if orti.LONTANO else 21)
        V.tubo(c, qui(np.c_[0.165 * np.cos(a), 0.165 * np.sin(a), np.full(len(a), 0.115)]), 0.042, M("ferro"), N.RUGGINE, 8)
        g = np.arange(12) * math.tau / 12
        p = qui(np.r_[np.c_[0.15 * np.cos(g), 0.15 * np.sin(g), np.full(12, 0.122)], [[0, 0, 0.118]]])
        tri = np.array([[i, (i + 1) % 12, 12] for i in range(12)])
        if np.dot(np.cross(p[1] - p[0], p[12] - p[0]), n) < 0:
            tri = tri[:, ::-1]
        c.aggiungi(M("nero"), p, tri, p[tri][..., :2], NERO * 0.02, False)
        for s in (-0.09, 0.02, 0.10):
            V.colatura(c, lambda x, y, h: o + t * x - SU * (0.20 + y) + n * (0.06 + h), s, c.a_caso(0.5, 1.1), c.a_caso(0.10, 0.2), V.RUGGINE)
        if lato < 0:  # di qua la gomena e' stata tagliata
            A.gomena(c, V_curva([qui(np.array([0, 0, -0.1])), qui(np.array([0.0, 0.0, 0.22])), qui(np.array([0.03, -0.35, 0.34])), qui(np.array([0.05, -1.25, 0.26]))], 16), 0.050, k=8)


def V_curva(punti, n):
    p = np.asarray(punti, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return PchipInterpolator(s, p)(np.linspace(0, s[-1], 7 if orti.LONTANO else n))


# ---------------------------------------------------------------- lo sperone

def bez(a, b, d, t):
    t = np.asarray(t, float)[..., None]
    return (1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(b) + t ** 2 * np.array(d)


def sopra(t):
    return bez((6.20, 2.62), (8.25, 2.72), (9.36, 4.22), t)


def sotto(t):
    return bez((5.72, 0.95), (8.05, 1.35), (9.60, 4.16), t)


# le ringhiere: (u, mezza larghezza, z) dal fianco alla polena; la larghezza None si prende dallo scafo
CORSE = [[(4.75, None, 3.52), (6.0, 1.02, 3.36), (7.3, 0.70, 3.52), (8.5, 0.38, 4.12), (9.28, 0.17, 4.78)],
         [(5.00, None, 3.02), (6.1, 0.84, 2.96), (7.3, 0.56, 3.12), (8.5, 0.30, 3.70), (9.34, 0.16, 4.40)],
         [(5.35, None, 2.52), (6.2, 0.56, 2.50), (7.3, 0.36, 2.68), (8.5, 0.22, 3.30), (9.42, 0.15, 4.08)]]
ROTTA = 0.60  # dove si e' spezzata la ringhiera alta di ponente


def corsa(k, lato):
    p = np.array([(u, N.largo_prua(u, z) - 0.02 if w is None else w, z) for u, w, z in CORSE[k]], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f = PchipInterpolator(s / s[-1], p)
    return lambda t: f(t) * (1, lato, 1)


def tagliamare(c):
    """Il gran ginocchio davanti al dritto, a strati di quercia imperniati, con il tralcio scolpito sui lati."""
    strati = 5
    t = np.linspace(0, 1, 5 if orti.LONTANO else 15)
    for i in range(strati):
        def pos(s, v, d, i=i):
            k = (i + v) / strati
            p = sotto(s) * (1 - k)[:, None] + sopra(s) * k[:, None]
            g = np.interp(s, (0, 1), (0.34, 0.22)) * (0.72 + 0.28 * min(1, i / 2 + 0.3))
            return Q(p[:, 0], g * (0.5 - d), p[:, 1])
        N.striscia(c, M("nero"), t, pos, 1.0, NERO * 1.1, smusso=0.05, orlo=1.3)
    perni, versi = [], []
    for lato in (-1, 1):
        for s in np.linspace(0.06, 0.9, 9):
            for k in (0.3, 0.72):
                p = sotto([s])[0] * (1 - k) + sopra([s])[0] * k
                perni.append(Q(p[0], lato * np.interp(s, (0, 1), (0.172, 0.112)), p[1])), versi.append(asse_w() * lato)
        # tralcio: gambo che segue lo sperone e tre volute che rimpiccioliscono
        s = np.linspace(0.08, 0.93, 6 if orti.LONTANO else 34)
        k = 0.56 + 0.10 * np.sin(s * 15)
        p = sotto(s) * (1 - k)[:, None] + sopra(s) * k[:, None]
        V.tubo(c, Q(p[:, 0], lato * (np.interp(s, (0, 1), (0.17, 0.11)) + 0.02), p[:, 1]), np.linspace(0.06, 0.03, len(s)), M("intaglio"), INTAGLIO, 7)
        for s0, r, su in ((0.20, 0.21, 1), (0.42, 0.17, -1), (0.62, 0.13, 1), (0.79, 0.10, -1)):
            o = sotto([s0])[0] * 0.44 + sopra([s0])[0] * 0.56
            v = V.voluta(0, 0, 1, r, 1.6, 22) * (1, su)
            w = lato * (np.interp(s0, (0, 1), (0.17, 0.11)) + 0.028)
            V.tubo(c, Q(o[0] + v[:, 0] / R.SCALA, np.full(len(v), w), o[1] + v[:, 1] / R.SCALA), np.linspace(0.05, 0.022, len(v)), M("intaglio"), INTAGLIO, 7)
            if not orti.LONTANO:
                for g in (-0.5, 0.2, 0.9):  # foglie che aprono la voluta
                    d = np.array([math.cos(g), su * math.sin(g) * -1])
                    def foglia(q, o=o, d=d, w=w, r=r, lato=lato):
                        a = o + (np.outer(q[:, 1], d) + np.outer(q[:, 0], (-d[1], d[0]))) / R.SCALA - np.array([r * 0.5, su * r * 0.2])
                        return Q(a[:, 0], w + lato * q[:, 2] / R.SCALA, a[:, 1])
                    V.bozza(c, (0, r * 1.15, 0.01), (0.05, r * 0.62, 0.035), M("intaglio"), INTAGLIO * c.a_caso(0.85, 1.05), foglia, 8)
    N.teste(c, perni, versi, 0.032)


def sperone(c):
    """Tre ringhiere per lato che dal fianco vanno a stringersi sotto la polena, le costole che le legano e il pavimento a graticcio."""
    ms = M("sole")
    for lato in (-1, 1):
        for k, (alta, grossa) in enumerate(((0.20, 0.13), (0.15, 0.11), (0.17, 0.12))):
            f = corsa(k, lato)
            fine = ROTTA if k == 0 and lato < 0 else 1.0

            def pos(t, v, d, f=f, alta=alta, grossa=grossa):
                p = f(np.clip(t, 0, 1))
                a = alta * np.interp(t, (0, 1), (1.0, 0.72))
                return Q(p[:, 0], p[:, 1] + lato * (grossa / 2 - d), p[:, 2] + (v - 0.5) * a)
            N.striscia(c, ms, N.passi(0, fine, 0.05), pos, grossa, N.GRIGIO * (0.96 if k else 1.0), (True, fine == 1.0), smusso=0.14, orlo=1.1)
            o = pos(np.array([0.012]), np.array([0.5]), np.array([0.0]))[0]  # la voluta che chiude il capo sullo scafo
            V.tubo(c, [o - asse_w() * 0.12, o - asse_w() * 0.10, o + asse_w() * 0.05, o + asse_w() * 0.07], np.array([0.08, 0.12, 0.12, 0.08]) * (alta / 0.17), M("intaglio"), INTAGLIO, 12)
            V.tubo(c, [o - asse_w() * 0.13, o + asse_w() * 0.10], 0.045, M("intaglio"), INTAGLIO * 0.9, 8)
            if fine < 1:
                N.schegge(c, ms, fine, 1, pos, grossa, (0.03, 0.09), 3)
            if not orti.LONTANO and fine == 1.0:  # il tondino scolpito sotto la ringhiera
                t = np.linspace(0.02, 0.98, 20)
                p = f(t)
                V.tubo(c, Q(p[:, 0], p[:, 1] + lato * grossa * 0.5, p[:, 2] - alta * 0.28), 0.022, M("intaglio"), INTAGLIO, 5)
        alte, medie, basse = (corsa(k, lato) for k in range(3))
        for s in (0.24, 0.42, 0.60, 0.76, 0.89):  # le costole: dalla ringhiera bassa alla testa che spunta sopra quella alta
            a, b, d = (g([s])[0] for g in (basse, medie, alte))
            if lato < 0 and s > ROTTA - 0.02:
                d = b + (d - b) * 0.35
            cima = d + (d - b) * 0.30
            g = 0.15 - 0.05 * s
            sotto_ = a + np.array([0, -lato * 0.06, -0.16])
            linea = np.array([sotto_, a + (0, lato * 0.03, 0), b + (0, lato * 0.03, 0), d + (0, lato * 0.02, 0), cima])
            h = np.linspace(0, 4, 5 if orti.LONTANO else 9)
            p = np.stack([np.interp(h, range(5), linea[:, j]) for j in range(3)], 1)
            def costa(x, v, dd, p=p, h=h, g=g):
                o = np.stack([np.interp(x, h, p[:, j]) for j in range(3)], 1)
                return Q(o[:, 0] + (v - 0.5) * g, o[:, 1] - lato * (dd - 0.5) * 0.14, o[:, 2])
            N.striscia(c, M("nero"), h, costa, 1.0, NERO * 1.15, smusso=0.14, orlo=1.3)
            if not (lato < 0 and s > ROTTA - 0.02):
                V.bozza(c, (0, 0, 0), (0.085, 0.085, 0.085), M("intaglio"), INTAGLIO, lambda q, o=Q(*cima): o + q, 8)
    # il graticcio: due correnti e traverse, qualcuna persa
    fm = corsa(1, 1)
    tt = np.linspace(0.16, 0.90, 60)
    pm = fm(tt)
    for u in np.arange(6.45, 8.75, 0.13):
        if c.caso.random() < 0.14:
            continue
        w, z = np.interp(u, pm[:, 0], pm[:, 1]) - 0.03, np.interp(u, pm[:, 0], pm[:, 2]) - 0.03
        N.trave(c, Q(u, -w, z), Q(u, w, z), 0.085, 0.05, N.GRIGIO, asse_u(), ms, passo=3)
    for s in (-0.5, 0, 0.5):
        u = np.linspace(6.3, 8.75, 3 if orti.LONTANO else 7)
        w, z = s * np.interp(u, pm[:, 0], pm[:, 1]), np.interp(u, pm[:, 0], pm[:, 2]) - 0.09
        for i in range(len(u) - 1):
            N.trave(c, Q(u[i], w[i], z[i]), Q(u[i + 1], w[i + 1], z[i + 1]), 0.08, 0.09, N.CALDO, materiale=M("trave"), passo=3)


# ---------------------------------------------------------------- la polena

_teste = {}


def muso(tondo, lato):
    """I rilievi di un lato del muso, in coordinate del muso: t lungo la canna del naso, h sopra la sua linea."""
    def qui(t, h, y):
        return 0.06 + 0.785 * t + 0.62 * h, lato * y, 0.92 - 0.62 * t + 0.785 * h
    tondo([qui(0.14, 0.255, 0.030), qui(0.30, 0.272, 0.036), qui(0.45, 0.248, 0.036), qui(0.62, 0.186, 0.032), qui(0.76, 0.122, 0.022)], (0.028, 0.040, 0.038, 0.030, 0.016), 10)  # l'osso del naso, arcuato
    tondo([qui(0.05, 0.085, 0.125), qui(0.17, 0.060, 0.142), qui(0.32, 0.055, 0.112), qui(0.46, 0.060, 0.080)], (0.036, 0.048, 0.034, 0.010), 10)  # lo zigomo
    tondo([qui(0.06, -0.13, 0.085), qui(0.17, -0.14, 0.105), qui(0.28, -0.12, 0.085)], (0.05, 0.090, 0.04), 12)  # la mascella
    a = np.linspace(-0.6, 3.9, 14)  # l'ala della narice, a virgola
    tondo([qui(0.765 + 0.042 * math.cos(b), 0.068 + 0.042 * math.sin(b), 0.082 - 0.0015 * i) for i, b in enumerate(a)], np.linspace(0.027, 0.014, 14), 8)
    tondo([qui(0.32, -0.040, 0.088), qui(0.48, -0.030, 0.084), qui(0.63, -0.028, 0.078), qui(0.76, -0.016, 0.068), qui(0.85, 0.004, 0.028)], (0.012, 0.025, 0.028, 0.028, 0.020), 8)  # labbro di sopra
    tondo([qui(0.34, -0.095, 0.080), qui(0.50, -0.090, 0.070), qui(0.63, -0.084, 0.058), qui(0.75, -0.078, 0.024)], (0.012, 0.023, 0.025, 0.018), 8)  # labbro di sotto
    for i, (t, y, lungo) in enumerate(((0.34, 0.075, 0.17), (0.43, 0.030, 0.25), (0.50, 0.062, 0.22), (0.58, 0.022, 0.27))):  # la barba, a ciocche ondulate
        x, _, z = qui(t, -0.13, 0)
        g = np.linspace(0, 1, 9)
        tondo(np.stack([x - 0.10 * g ** 1.5 + 0.018 * np.sin(g * 7 + i), np.full(9, lato * y), z + 0.03 - lungo * g], 1), 0.050 * (1 - g) ** 0.7 + 0.008, 8)
    for i, (y, lungo) in enumerate(((0.028, 0.30), (0.082, 0.24), (0.132, 0.16))):  # il ciuffo sulla fronte
        g = np.linspace(0, 1, 10)
        x, _, z = (np.array(v) for v in qui(-0.10 + lungo * g, 0.165 + 0.030 * np.sin(g * 9 + i * 1.7) - 0.02 * i, 0))
        tondo(np.stack([x, lato * (y + 0.012 * np.sin(g * 8 + i)), z], 1), 0.038 * (1 - g) ** 0.6 + 0.008, 8)


def scolpisci(fine):
    """La testa d'ariete in un solo corpo di legno. x avanti, y di lato, z in alto, in metri; corna a sezione triangolare con gli anelli di crescita."""
    if fine in _teste:
        return _teste[fine]
    solidi = []

    def corpo(anelli):
        n, k = anelli.shape[:2]
        f = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(n - 1) for j in range(k)]
        solidi.append((anelli.reshape(-1, 3), f + [list(range(k))[::-1], list(range((n - 1) * k, n * k))]))

    def tronco(linea, k=22, quadro=0.85):
        q = np.array(linea, float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
        q = PchipInterpolator(s, q)(np.linspace(0, s[-1], 46))
        d = np.gradient(q[:, :2], axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        a = np.arange(k) * math.tau / k
        ca, sa = (np.sign(f(a)) * np.abs(f(a)) ** quadro for f in (np.cos, np.sin))
        corpo(np.stack([q[:, :1] - d[:, 1:] * sa * q[:, 3:], ca * q[:, 2:3], q[:, 1:2] + d[:, :1] * sa * q[:, 3:]], -1))

    def tondo(p, r, k=12, forma=None):
        p, r = np.asarray(p, float), np.asarray(r, float)
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        v = np.cross(t, (0, 1.0, 0.001))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        w = np.cross(t, v)
        a = np.arange(k) * math.tau / k
        g = np.ones(k) if forma is None else forma(a)
        corpo(p[:, None] + (r[:, None] * g)[..., None] * (np.cos(a)[None, :, None] * v[:, None] + np.sin(a)[None, :, None] * w[:, None]))
    tronco([(-0.42, -0.62, 0.14, 0.24), (-0.28, -0.25, 0.19, 0.29), (-0.17, 0.12, 0.20, 0.29), (-0.12, 0.45, 0.175, 0.255), (-0.07, 0.72, 0.165, 0.215), (0.06, 0.92, 0.170, 0.185),
            (0.27, 0.90, 0.138, 0.172), (0.46, 0.76, 0.098, 0.148), (0.61, 0.60, 0.084, 0.118), (0.71, 0.48, 0.080, 0.092), (0.755, 0.425, 0.045, 0.05)])
    tronco([(0.10, 0.70, 0.105, 0.11), (0.30, 0.585, 0.082, 0.085), (0.48, 0.470, 0.064, 0.050), (0.60, 0.385, 0.055, 0.038), (0.635, 0.355, 0.028, 0.02)])
    for lato in (-1, 1):
        g = np.linspace(0, 1, 170)
        a = math.radians(70) + g * math.tau * 1.38
        raggio = 0.36 * (1 - g) ** 0.62 + 0.085 * g
        p = np.stack([-0.14 + np.cos(a) * raggio * 1.05, lato * (0.11 + 0.36 * g ** 0.8), 0.66 + np.sin(a) * raggio], 1)
        anelli = np.abs(np.sin(g * 62)) ** 0.5  # solchi stretti, creste larghe
        r = (0.150 * (1 - g) ** 0.75 + 0.018) * (0.76 + 0.27 * anelli)
        tondo(p, r, 16, lambda b: 1.0 + 0.20 * np.cos(3 * b + 0.6) * 0.8)
        tondo([(0.03, lato * 0.16, 0.76), (-0.01, lato * 0.28, 0.70), (-0.05, lato * 0.38, 0.60), (-0.07, lato * 0.43, 0.52)], (0.035, 0.060, 0.045, 0.010), 10)
        tondo([(0.08, lato * 0.095, 1.00), (0.20, lato * 0.160, 0.990), (0.34, lato * 0.140, 0.875)], (0.03, 0.050, 0.022), 8)
        tondo([(0.215, lato * 0.118, 0.895), (0.240, lato * 0.165, 0.888)], (0.052, 0.038), 12)
        muso(tondo, lato)
        for i in range(7):  # il vello del collo: file di riccioli che si coprono
            for j in range(4):
                lungo = 0.44 - i * 0.165
                fuori = -0.215 + j * 0.143 + (i % 2) * 0.05
                if i == 0 and j < 2:
                    continue
                x0 = np.interp(lungo, (-0.62, -0.25, 0.12, 0.45), (-0.42, -0.28, -0.17, -0.12))
                y = (0.14 if lungo < -0.4 else 0.185) * max(0.05, 1 - abs(fuori / 0.285) ** 2.3) ** (1 / 2.3)
                b = np.linspace(0, math.tau * 1.35, 20)
                w = 0.074 * (1 - b / b[-1] * 0.92)
                tondo(np.stack([x0 + fuori * 0.95 + np.cos(b + i) * w, lato * (y + 0.016 * b / b[-1]), lungo + fuori * 0.28 + np.sin(b + i) * w * 1.15], 1), np.linspace(0.020, 0.032, 20), 6)
    maglia = bpy.data.meshes.new("ariete")
    base, punti, facce = 0, [], []
    for p, f in solidi:
        punti += p.tolist()
        facce += [[i + base for i in g] for g in f]
        base += len(p)
    maglia.from_pydata(punti, [], facce)
    o = bpy.data.objects.new("ariete", maglia)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("uno", "REMESH")
    r.mode, r.voxel_size = "VOXEL", 0.0105 if fine else 0.045
    s = o.modifiers.new("liscio", "SMOOTH")
    s.factor, s.iterations = 0.5, 1
    o.modifiers.new("meno", "DECIMATE").ratio = 0.075 if fine else 0.25
    o.modifiers.new("tre", "TRIANGULATE")
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    p = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", p)
    f = np.array([list(q.vertices) for q in m.polygons])
    f = f[np.unique(np.sort(f, 1), axis=0, return_index=True)[1]]  # la riduzione lascia qualche faccia doppia
    bpy.data.objects.remove(o)
    _teste[fine] = p.reshape(-1, 3), f
    return _teste[fine]


def polena(c):
    p, f = scolpisci(not orti.LONTANO)
    x, y, z = p.T
    n = np.zeros_like(p)
    g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], g)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    # lungo il muso (t) e sopra o sotto la sua linea (h)
    t, h = (np.stack([x - 0.06, z - 0.92], 1) @ np.array([0.785, -0.62])), (np.stack([x - 0.06, z - 0.92], 1) @ np.array([0.62, 0.785]))
    buio, muso = np.ones(len(p)), (x > 0.34) & (np.abs(y) > 0.012)

    def solco(dist, largo, fondo, scuro=0.6):
        nonlocal buio
        q = np.exp(-(dist / largo) ** 2)
        buio = buio * (1 - scuro * q)
        return q[:, None] * n * fondo
    occhio = np.hypot(x - 0.232, z - 0.890)
    sposta = -solco(np.where(muso & (t > 0.36), h + 0.060, 9), 0.014, 0.014) - solco(np.where(muso, np.hypot(t - 0.768, h - 0.066), 9), 0.022, 0.020, 0.75)
    sposta -= solco(np.where((np.abs(y) > 0.10) & (x > 0.1), np.abs(occhio - 0.053), 9), 0.010, 0.010)
    corno = (np.abs(y) > 0.20) & (z > 0.2) & (x < 0.28)
    raggio = np.hypot(x + 0.14, z - 0.66)
    seme = int(c.caso.integers(1 << 30))
    col = np.ones((len(p), 1)) * INTAGLIO * (0.84 + 0.14 * onda(p, seme, 0.5))[:, None] * buio[:, None]
    col = np.where(corno[:, None], col * (1.0, 0.95, 0.84) * (0.80 + 0.25 * np.clip(raggio / 0.4, 0, 1))[:, None], col)
    col = col * (0.62 + 0.38 * np.clip(0.75 + 0.5 * n[:, 2], 0, 1))[:, None]  # sotto resta lo sporco, sopra lavora il sole
    p = p + sposta
    a, b = asse_u(), asse_w()
    ca, sa = math.cos(math.radians(14)), math.sin(math.radians(14))  # china in avanti
    xx, zz = p[:, 0] * ca + p[:, 2] * sa, -p[:, 0] * sa + p[:, 2] * ca
    o = Q(9.38, 0, 4.30)
    mondo = o + xx[:, None] * a + p[:, 1:2] * b + zz[:, None] * SU
    asse = np.abs(n[f].mean(1)).argmax(1)
    q = p[f]
    uv = np.where((asse == 1)[:, None, None], q[:, :, [0, 2]], np.where((asse == 0)[:, None, None], q[:, :, [1, 2]], q[:, :, [1, 0]]))
    fn = np.cross(mondo[f[:, 1]] - mondo[f[:, 0]], mondo[f[:, 2]] - mondo[f[:, 0]])
    if (fn * (mondo[f].mean(1) - mondo.mean(0))).sum() < 0:
        f, uv = f[:, ::-1], uv[:, ::-1]
    c.aggiungi(M("intaglio"), mondo, f, uv, col)


# ---------------------------------------------------------------- il bompresso

def bompresso(c):
    a, b = (Q(*k) for k in BOMPRESSO)
    d = (b - a) / np.linalg.norm(b - a)
    lungo = np.linalg.norm(b - a)
    A.fusto(c, [a, b], (0.28, 0.205), k=22, passo=0.28, crepe=8, rotto=True)
    r = lambda s: np.interp(s, (0, lungo), (0.28, 0.205))  # noqa: E731
    for s in (0.7, 2.6, 7.2, 8.9):
        A.fascia(c, a + d * s, d, r(s) * 1.03, 0.12)
    for s, quanti in ((4.3, 5), (6.3, 4), (8.0, 4)):
        A.avvolta(c, a + d * s, d, r(s), 0.022, quanti)
    # le trinche: giri che scendono nel tagliamare e tirano giu' il bompresso contro la spinta dello strallo
    for i in range(3 if orti.LONTANO else 8):
        k = i / (2 if orti.LONTANO else 7) - 0.5
        for_u = 7.35
        s = (for_u - BOMPRESSO[0][0]) / (BOMPRESSO[1][0] - BOMPRESSO[0][0])
        cu = BOMPRESSO[0] + (BOMPRESSO[1] - BOMPRESSO[0]) * s
        rr = r(s * lungo) / R.SCALA + 0.02
        g = np.linspace(-0.15, math.pi + 0.15, 11)
        arco = np.c_[np.full(11, cu[0] + k * 0.42), cu[1] + rr * np.cos(g), cu[2] + k * 0.42 * 0.44 + rr * np.sin(g)]
        fondo = [(for_u - k * 0.34, -0.17, 2.66), (for_u - k * 0.34, 0.17, 2.66)]
        p = np.array([*arco, *fondo, arco[0]])
        V.tubo(c, Q(*p.T), 0.026, M("fune"), A.CANAPA * c.a_caso(0.8, 1.0), 6)
    # le bitte che ne fermano il calcio, e la traversa
    u0, w0 = BOMPRESSO[0][:2]
    z = R.ponte_di_prua(u0)
    for s in (-1, 1):
        A.bitta(c, lambda x, y, h, s=s: Q(u0 - 0.10, w0 + s * 0.42, z) + asse_u() * x + asse_w() * y + SU * h, 0.30, 1.20)
    N.trave(c, Q(u0 - 0.10, w0 - 0.78, z + 0.60), Q(u0 - 0.10, w0 + 0.78, z + 0.60), 0.26, 0.24, N.GRIGIO, materiale=M("sole"), fine=True)
    N.trave(c, Q(u0 - 0.05, w0, z + 0.06), Q(u0 + 0.75, w0, z + 0.20), 0.42, 0.26, N.CALDO, materiale=M("trave"))
    if orti.LONTANO:
        return
    # cio' che resta dello strallo: un capo avvolto che pende dalla rottura, uno che torna sulla murata
    capo = a + d * (lungo - 0.55)
    A.avvolta(c, capo, d, r(lungo), 0.030, 3)
    A.gomena(c, V_curva([capo + asse_w() * 0.26, capo + asse_w() * 0.30 - SU * 0.9, capo + asse_w() * 0.22 - SU * 2.0 + asse_u() * 0.06], 14), 0.028, k=6)
    A.bozzello(c, capo + asse_w() * 0.22 - SU * 2.2 + asse_u() * 0.06, SU, asse_u(), 0.26)
    for lato, s, u, cala in ((1, 6.3, 3.9, 0.55), (-1, 6.3, 3.4, 0.35)):
        giu = Q(u, lato * (float(N.largo_prua(u, 3.0)) - 0.05), R.ponte_di_prua(u) + murata(u) + 0.10)
        A.gomena(c, A.pende(a + d * s - SU * 0.2, giu, cala, 20), 0.020, k=5)
        A.avvolta(c, giu, asse_u(), 0.10, 0.018, 3)


# ---------------------------------------------------------------- gru e ancora

def gru_capo(lato):
    w = float(N.largo_prua(GRU, 3.0))
    z = R.ponte_di_prua(GRU) + float(murata(GRU)) + 0.17
    dentro = np.array([GRU - 0.62, lato * (w - 0.95), z - 0.06])
    fuori = np.array([GRU + 0.62, lato * (w + 1.02), z + 0.26])
    return dentro, fuori


def gru(c):
    for lato in (-1, 1):
        a, b = (Q(*k) for k in gru_capo(lato))
        d = (b - a) / np.linalg.norm(b - a)
        N.trave(c, a, b, 0.30, 0.34, NERO * 1.15, materiale=M("nero"), fine=True)
        t = np.cross(SU, d)
        su = np.cross(d, t)
        # mensola scolpita sotto, e la testa di leone ridotta a una rosetta
        g = np.linspace(0, 1, 4 if orti.LONTANO else 10)
        f = sul_fianco(lato)
        basso = f(GRU + 0.02, 0.62, 0.12)
        alto = a + d * np.linalg.norm(b - a) * 0.80 - su * 0.17
        meta = (basso + alto) / 2 - SU * 0.22 + (alto - basso) * (0.12, 0.12, 0)
        linea = bez(basso, meta, alto, g)
        N.striscia(c, M("intaglio"), g, lambda s, v, h: np.stack([np.interp(s, g, linea[:, j]) for j in range(3)], 1) + t * ((v - 0.5) * 0.18)[:, None] + su * ((h - 0.5) * (0.12 + 0.12 * np.sin(np.clip(s, 0, 1) * 2.6)))[:, None], 1.0, INTAGLIO, smusso=0.14)
        V.tubo(c, [basso - t * 0.12, basso - t * 0.10, basso + t * 0.10, basso + t * 0.12], [0.07, 0.115, 0.115, 0.07], M("intaglio"), INTAGLIO, 12)
        V.tubo(c, [basso - t * 0.15, basso + t * 0.15], 0.045, M("intaglio"), INTAGLIO * 0.9, 8)
        N.trave(c, Q(*(np.array(gru_capo(lato)[0]) * (1, 1, 0) + (0.10, 0, R.ponte_di_prua(GRU) - 0.02))), a + d * 0.12 - su * 0.10, 0.24, 0.24, NERO * 1.15, d, M("nero"))
        base = lambda q, b=b, d=d, t=t, su=su: b + t * q[..., :1] + su * q[..., 1:2] + d * q[..., 2:]  # noqa: E731
        V.bozza(c, (0, 0, 0.0), (0.145, 0.16, 0.05), M("intaglio"), INTAGLIO, base, 14)
        if not orti.LONTANO:
            for k in range(8):
                x = k * math.tau / 8
                V.bozza(c, (0.10 * math.cos(x), 0.11 * math.sin(x), 0.035), (0.042, 0.042, 0.035), M("intaglio"), INTAGLIO * 0.95, base, 6)
        for s in (-0.07, 0.07):  # le due pulegge in testa
            V.tubo(c, [b - d * 0.26 + t * (s - 0.02) - su * 0.06, b - d * 0.26 + t * (s + 0.02) - su * 0.06], 0.135, M("ferro"), N.RUGGINE * 0.8, 14)
        for s in (0.55, 0.86):
            o = a + (b - a) * s
            for x, y, gx, gy in ((0, 0.178, 0.31, 0.016), (0.158, 0, 0.016, 0.35), (-0.158, 0, 0.016, 0.35), (0, -0.178, 0.31, 0.016)):
                m = o + t * x + su * y
                N.trave(c, m - d * 0.045, m + d * 0.045, gx, gy, N.RUGGINE, su, M("ferro"))
        if lato < 0 and not orti.LONTANO:  # di ponente il paranco e' stato tagliato
            p = b - d * 0.26 - su * 0.19
            A.gomena(c, [p + t * 0.07, p + t * 0.07 - SU * 0.5, p + t * 0.10 - SU * 1.05], 0.022, k=5)
            A.gomena(c, [p - t * 0.07, p - t * 0.06 - SU * 0.3], 0.022, k=5)


def ancora(c):
    """Ammiragliato: fuso, due marre a cuore, ceppo di quercia di traverso alle marre. Lunga 2,7 m: giusta per una nave di 28 metri."""
    a, b = (Q(*k) for k in gru_capo(1))
    d = (b - a) / np.linalg.norm(b - a)
    fe, ru = M("ferro"), N.RUGGINE
    capo = b - d * 0.26
    cicala = capo - SU * 0.95
    lato = asse_u() * 0.80 + asse_w() * 0.60  # il piano delle marre, di sbieco allo scafo
    lato /= np.linalg.norm(lato)
    ceppo = np.cross(SU, lato)
    pende = SU + lato * 0.05
    pende /= np.linalg.norm(pende)
    top, fondo = cicala - pende * 0.30, cicala - pende * 2.95
    N.trave(c, top + pende * 0.1, top - pende * 1.3, 0.125, 0.125, ru, lato, fe)
    N.trave(c, top - pende * 1.28, fondo, 0.15, 0.15, ru, lato, fe)
    an = np.linspace(0, math.tau, 9 if orti.LONTANO else 25)
    V.tubo(c, cicala - SU * 0.02 + 0.24 * (np.cos(an)[:, None] * lato + np.sin(an)[:, None] * SU), 0.042, M("fune"), A.CANAPA * 0.9, 8)
    for s in (-1, 1):
        t = np.linspace(0, 1, 4 if orti.LONTANO else 10)
        g = t * math.radians(66)
        braccio = fondo + lato * (s * 1.15 * np.sin(g))[:, None] + pende * (1.15 * (1 - np.cos(g)) * 1.15)[:, None]
        V.tubo(c, braccio, np.interp(t, (0, 0.8, 1), (0.095, 0.060, 0.022)), fe, ru, 8)
        # la patta: uno scudo piatto che guarda il fuso
        k = 7 if not orti.LONTANO else 5
        tan = braccio[k if k < len(t) else -1] - braccio[max(0, min(k, len(t) - 1) - 1)]
        tan /= np.linalg.norm(tan)
        nn = np.cross(ceppo, tan)
        o = braccio[int(0.72 * (len(t) - 1))]
        nn *= np.sign(np.dot(nn, top - o))
        sag = np.array([(-0.26, 0.0), (-0.20, 0.17), (0.02, 0.19), (0.34, 0.0), (0.02, -0.19), (-0.20, -0.17)])
        fuori = [o + tan * x + ceppo * y + nn * 0.075 for x, y in sag]
        dietro = [q - nn * 0.035 for q in fuori]
        p = np.array(fuori + dietro)
        fac = [[0, i, i + 1] for i in range(1, 5)]
        tri = np.array(fac + [[6 + x[0], 6 + x[2], 6 + x[1]] for x in fac] + [q for i in range(6) for q in ([i, 6 + i, (i + 1) % 6], [(i + 1) % 6, 6 + i, 6 + (i + 1) % 6])])
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), nn) < 0:
            tri = tri[:, ::-1]
        c.aggiungi(fe, p, tri, np.stack([p[tri] @ tan, p[tri] @ ceppo], -1), ru, False)
    V.bozza(c, (0, 0, 0), (0.16, 0.12, 0.14), fe, ru, lambda q: fondo + lato * q[..., :1] + pende * q[..., 1:2] + ceppo * q[..., 2:], 10)
    # il ceppo: due mezzi tronchi rastremati stretti da fasce
    o = top - pende * 0.12
    for s in (-1, 1):
        for x in (-1, 1):
            m = o + lato * x * 0.075
            q0, q1 = m + ceppo * s * 0.002, m + ceppo * s * 1.22
            N.striscia(c, M("nero"), np.linspace(0, 1, 3), lambda h, v, w, q0=q0, q1=q1, x=x: q0 + (q1 - q0) * h[:, None] + lato * (x * (w - 0.5) * 0.15 * np.interp(h, (0, 1), (1, 0.62)))[:, None] + pende * ((v - 0.5) * np.interp(h, (0, 1), (0.30, 0.17)))[:, None], 1.0, NERO * 1.3, smusso=0.14, orlo=1.3)
        for h in (0.22, 0.62, 1.05):
            k = np.interp(h, (0, 1.22), (1, 0.62))
            for x, y, gx, gy in ((0, 0.155 * k, 0.31, 0.014), (0, -0.155 * k, 0.31, 0.014), (0.155, 0, 0.014, 0.31 * k), (-0.155, 0, 0.014, 0.31 * k)):
                m = o + ceppo * s * h + lato * x + pende * y
                N.trave(c, m - ceppo * 0.03, m + ceppo * 0.03, gx, gy, ru, pende, fe)
    # il paranco di capone: bozzello con il gancio nella cicala, quattro tiri fino alla gru
    boz = cicala + SU * 0.40
    A.bozzello(c, boz, SU, d, 0.36)
    V.tubo(c, [boz - SU * 0.18, boz - SU * 0.24, cicala + SU * 0.27 + lato * 0.05, cicala + SU * 0.19, cicala + SU * 0.25 - lato * 0.06], 0.022, fe, ru, 6)
    t = np.cross(SU, d)
    for x in (-0.09, -0.05, 0.05, 0.09):
        A.gomena(c, [capo + t * x - SU * 0.05, boz + t * x * 0.9 + SU * 0.02], 0.017, k=5)
    # la gomena esce dalla cubia, fa pancia e arriva alla cicala
    f = sul_fianco(1)
    o = f(5.02, 0.80, 0.02)
    esce = f(5.02, 0.80, 0.30) - o
    s = cicala - SU * 0.24
    A.gomena(c, V_curva([o, o + esce * 0.9, (o + s) / 2 + esce * 0.5 - SU * 0.85, s - SU * 0.12 + esce * 0.15, s + SU * 0.06], 30), 0.050, k=8)


LAVORI = {"PruaScafo": scafo, "Cubie": cubie, "Tagliamare": tagliamare, "Sperone": sperone, "Polena": polena, "Bompresso": bompresso, "GruAncora": gru, "Ancora": ancora}
