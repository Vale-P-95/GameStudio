"""La poppa della nave nera e cio' che sporge dai fianchi: lo usa relitto_nave.py, che passa se stesso in N.

Specchio piatto a tavole oblique sotto, sbalzo con la cabina sopra, finestre a piccoli vetri, intagli con lo stemma dell'ariete,
timone sui suoi cardini, lanterna; sui fianchi cinte, mensole con bigotte e sartie, sportelli e i ferri che li tengono.
Modelli: HMS Surprise, Mayflower II, Vasa, USS Constitution (foto e autori in design/levels/narrows/relitto-secca.md).
Coordinate della nave come in relitto.py: u verso prua, w verso il porto, z in alto.
"""
import math

import numpy as np

import orti
import pezzi_veri as pv
import relitto as R

N = None
NERO, LEGNO, INTAGLIO = np.array([1.0, 1.0, 1.0]), np.array([1.0, 0.95, 0.88]), np.array([1.0, 0.94, 0.84])
MEZZO = 0.33  # mezza larghezza di uno sportello
SPORTELLI = [(-5.2, "chiuso"), (-3.37, "chiuso"), (-1.5, "aperto"), (0.3, "pendente"), (4.0, "chiuso")]
SARTIE = [-1.1, -0.72, -0.34, 0.04, 0.72, 0.98]
SILL, HEAD = R.FINESTRE
PIEDE = 4.4  # dove finisce lo specchio piatto
N_FIN = 5


def M(nome):
    return N.MATERIE[nome]


def largo(z):
    return N.largo(-6.5, z)


def piano(s, z, fuori=0.0):
    """Punto della parete delle finestre: s da -1 a 1 lungo la larghezza, `fuori` verso poppa. Il piano e' appena bombato."""
    s, z = np.asarray(s, float), np.asarray(z, float)
    u = R.SPECCHIO - R.SBALZO - 0.10 * (z - 5.1) + 0.30 * s ** 2 - fuori
    return N.P(R.p, u, s * largo(z), z)


def cima(s):
    """Il bordo alto del coronamento: arco ribassato con due spalle."""
    s = np.abs(np.asarray(s, float))
    return 7.72 + 0.66 * np.sqrt(np.clip(1 - (s / 0.80) ** 2, 0, 1))


def listone(c, s0, s1, z, alta, fuori, m, colore, grossa=None, passo=0.1):
    """Un listello orizzontale della parete di poppa. z: quota del centro, o funzione di s."""
    zz = z if callable(z) else (lambda s: np.full(np.shape(s), z))
    N.striscia(c, m, N.passi(s0, s1, passo), lambda s, v, d: piano(s, zz(s) + (v - 0.5) * alta, fuori - d), grossa or fuori + 0.05, colore, smusso=0.16)


def modanatura(c, s0, s1, z, scala=1.0, m=None, colore=LEGNO):
    """Cornice a tre ordini: due listelli sottili e quello che fa ombra."""
    m = m or M("intaglio")
    zz = z if callable(z) else (lambda s: np.full(np.shape(s), z))
    for dz, alta, fuori in ((-0.085, 0.05, 0.05), (-0.03, 0.06, 0.09), (0.045, 0.09, 0.15)):
        listone(c, s0, s1, lambda s, dz=dz: zz(s) + dz * scala, alta * scala, fuori * scala, m, colore)


def tubo(c, punti, raggi, m, colore, spicchi=8, lato=1.0, tinta=None):
    """Un tondo che segue una linea; `raggi` uno o uno per punto."""
    p = np.asarray(punti, float)
    if orti.LONTANO:
        spicchi = 4
        tieni = np.unique(np.r_[np.arange(0, len(p), 3), len(p) - 1])
        raggi = np.broadcast_to(raggi, len(p))[tieni]
        tinta = None if tinta is None else tinta[tieni]
        p = p[tieni]
    r = np.broadcast_to(np.asarray(raggi, float), len(p))
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.cross(t[0], (0.3, 0.2, 0.93) if abs(t[0][2]) < 0.9 else (1, 0, 0))
    giri, a = [], np.arange(spicchi) * math.tau / spicchi
    for q, d, k in zip(p, t, r):
        n = n - d * np.dot(n, d)
        n /= np.linalg.norm(n) + 1e-9
        b = np.cross(d, n)
        giri.append(q + k * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * b))
    v = np.concatenate(giri)
    i, j = (x.ravel() for x in np.meshgrid(np.arange(len(p) - 1), np.arange(spicchi), indexing="ij"))
    f = np.stack([i * spicchi + j, i * spicchi + (j + 1) % spicchi, (i + 1) * spicchi + (j + 1) % spicchi, (i + 1) * spicchi + j], 1)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    giro = np.arange(spicchi + 1) * math.tau * max(r.mean(), 0.01) / spicchi
    uv = np.stack([np.stack([giro[j], lungo[i]], 1), np.stack([giro[j + 1], lungo[i]], 1), np.stack([giro[j + 1], lungo[i + 1]], 1), np.stack([giro[j], lungo[i + 1]], 1)], 1)
    col = np.repeat(np.asarray(colore)[None] * (np.ones((len(p), 1)) if tinta is None else tinta[:, None]), spicchi, 0)
    c.aggiungi(m, v, f, uv * lato, col)
    for e, verso in ((v[:spicchi], -1), (v[-spicchi:], 1)):
        g = np.array([[0, x, x + 1] for x in range(1, spicchi - 1)])[:, ::verso]
        c.aggiungi(m, e, g, e[g][..., :2], np.asarray(colore) * 0.7, False)


def bozza(c, centro, raggi, m, colore, base=None, liscia=12, forma=None):
    """Un volume tondo intagliato. `centro` e `raggi` in (s lungo w, z, fuori), in metri sul posto dato da `base`."""
    n, k = (5, 6) if orti.LONTANO else (liscia // 2 + 2, liscia)
    t, a = np.linspace(0, math.pi, n), np.arange(k) * math.tau / k
    q = np.stack([np.sin(t)[:, None] * np.cos(a), np.repeat(np.cos(t)[:, None], k, 1), np.sin(t)[:, None] * np.sin(a)], -1).reshape(-1, 3)
    if forma:
        q = forma(q)
    v = base(q * raggi + centro)
    i, j = (x.ravel() for x in np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij"))
    f = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], 1)
    w = v[f]
    nn = np.cross(w[:, 1] - w[:, 0], w[:, 3] - w[:, 0]) + np.cross(w[:, 3] - w[:, 2], w[:, 1] - w[:, 2])
    if (nn * (w.mean(1) - v.mean(0))).sum() < 0:
        f = f[:, ::-1]
    pieghe = np.clip(0.55 + 0.5 * (q[:, 2]), 0.45, 1.05)  # scuro verso il fondo, dove resta lo sporco
    c.aggiungi(m, v, f, np.stack([v[f][..., 0] + v[f][..., 1], v[f][..., 2]], -1), np.asarray(colore) * pieghe[:, None])


def sul_piano(s0, z0):
    """Da (di lato, in alto, in fuori), in metri, ai punti sulla parete di poppa. Di lato positivo: verso il porto."""
    def f(q):
        q = np.asarray(q, float)
        z = z0 + q[..., 1] / R.SCALA
        return piano(s0 + q[..., 0] / R.SCALA / float(largo(z0)), z, q[..., 2] / R.SCALA)
    return f


def colatura(c, pos, a, lunga, larga, tinta):
    """Una sbavatura che scende da `a`: un foglio con la trasparenza nella trama. pos(di lato, in giu', in fuori)."""
    if orti.LONTANO:
        return
    a = a + c.a_caso(-0.05, 0.05)
    storta, tinta = c.a_caso(-0.03, 0.03), np.asarray(tinta) * c.a_caso(0.55, 1.1)
    g = np.array([[pos(a + (x - 0.5) * larga * 1.25 + storta * y, y * lunga, 0.012) for x in (0, 1)] for y in np.linspace(0, 1, 5)]).reshape(-1, 3)
    f = np.array([[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(4)])
    fetta = int(c.caso.integers(8)) / 8
    uv = np.array([[[fetta + 0.005, 1 - i / 4], [fetta + 0.005, 1 - (i + 1) / 4], [fetta + 0.12, 1 - (i + 1) / 4], [fetta + 0.12, 1 - i / 4]] for i in range(4)])
    c.aggiungi(M("cola"), g, f, uv, np.asarray(tinta, float))


RUGGINE, SALE = (0.15, 0.052, 0.018), (0.17, 0.16, 0.14)


# ---------------------------------------------------------------- lo scafo della poppa

def specchio(c):
    """Sotto: tavole oblique, come nelle poppe quadre, che scendono dal bordo verso il dritto."""
    chiodi, versi = [], []
    pend, passo = 0.62, 0.30
    for lato in (-1, 1):
        for k, z0 in enumerate(np.arange(-2.4, PIEDE + 0.1, passo)):
            prova = np.linspace(0.14, 2.9, 300)
            z = z0 + pend * prova
            ok = (prova < largo(z) - 0.02) & (z > -0.35) & (z < PIEDE + 0.25)
            if lato > 0:
                ok &= ~((prova > R.PORTA[0] - 0.06) & (prova < R.PORTA[1] + 0.06) & (z < 2.92) & (z + passo > 0.3))
            cambi = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
            for a, b in zip(cambi[::2], cambi[1::2]):
                w0, w1 = prova[a], prova[b - 1]
                if w1 - w0 < 0.12:
                    continue

                def pos(w, v, d, z0=z0):
                    z = np.minimum(z0 + pend * w + v * (passo + 0.015), PIEDE + 0.28)  # oltre bucherebbe il pavimento della cabina
                    return N.P(R.p, R.SPECCHIO + d - 0.016 * (1 - v), lato * np.minimum(w, largo(z) + 0.01), z)
                N.striscia(c, M("pece"), N.passi(w0, w1, 0.35), pos, N.ASSE, NERO, dietro=M("marcio"))
                for w in (w0 + 0.12, w1 - 0.12):
                    for v in (0.25, 0.75):
                        g = [pos(np.array([w]), np.array([v]), np.array([d]))[0] for d in (0.0, 0.1)]
                        chiodi.append(g[0]), versi.append(g[0] - g[1])
        for s in (0.30, 0.75) if lato < 0 else (0.80,):  # i montanti, da dentro
            def posm(a, v, d, s=s):
                return N.P(R.p, R.SPECCHIO + N.ASSE + d * 0.17, lato * (s * largo(a) + (v - 0.5) * 0.18), a)
            N.striscia(c, M("trave"), N.passi(-0.1, PIEDE, 0.7), posm, 1.0, N.CALDO, smusso=0.12)

        def canto(a, v, d, lato=lato):  # il cantonale che chiude lo spigolo fra specchio e fianco
            return N.P(R.p, R.SPECCHIO - 0.12 + v * 0.36, lato * (largo(a) + 0.09 - d), a)
        N.striscia(c, M("nero"), N.passi(-0.3, PIEDE + 0.1, 0.4), canto, 0.30, NERO, smusso=0.14, orlo=1.15)
    N.teste(c, chiodi, versi)
    n = np.subtract(R.p(1, 0), R.p(0, 0))
    n /= np.linalg.norm(n)
    N.trave(c, N.P(R.p, -6.72, 0, -0.5), N.P(R.p, -6.72, 0, PIEDE + 0.3), 0.32 * R.SCALA, 0.42 * R.SCALA, NERO, n, M("nero"), fine=True)
    # il dragante: la trave di traverso su cui poggia tutto lo sbalzo
    m = float(largo(PIEDE)) + 0.05
    N.trave(c, N.P(R.p, R.SPECCHIO - 0.06, -m, PIEDE), N.P(R.p, R.SPECCHIO - 0.06, m, PIEDE), 0.34, 0.34, NERO, materiale=M("nero"), fine=True)
    # telaio della porta segata: legno nuovo di chi l'ha fatta, piu' chiaro
    a, b = R.PORTA
    for w, grosso in ((a - 0.02, 0.2), (b + 0.08, 0.28)):
        N.trave(c, N.P(R.p, R.SPECCHIO + 0.03, w, 0.3), N.P(R.p, R.SPECCHIO + 0.03, w, 2.95), grosso, 0.40, N.GRIGIO, n, M("sole"), fine=True)
    N.trave(c, N.P(R.p, R.SPECCHIO + 0.02, a - 0.12, 3.02), N.P(R.p, R.SPECCHIO + 0.02, b + 0.36, 3.02), 0.44, 0.28, N.GRIGIO, materiale=M("sole"), fine=True)
    N.teste(c, [N.P(R.p, R.SPECCHIO - 0.15, w, z) for w in (a, b + 0.08) for z in (0.8, 1.6, 2.4, 3.02)], [-n] * 8, 0.03)

    def soglia(u, w):
        return np.interp(u, (-8.9, -7.0, -6.4), (0.45, N.SALA, N.SALA))
    N.tavolato(c, R.p, soglia, lambda u: np.full(np.shape(u), a), lambda u: np.full(np.shape(u), b), -8.9, -6.45, N.CALDO, 0.06, 0.2, appoggi=(-8.6, -7.3))
    for w in (a + 0.12, b - 0.12):
        N.trave(c, N.P(R.p, -8.6, w, 0.36), N.P(R.p, -6.7, w, N.SALA - 0.13), 0.12, 0.14, N.UMIDO, materiale=M("marcio"))

    def giu(w, y, f):
        return N.P(R.p, R.SPECCHIO - 0.02 - f, w, PIEDE - 0.16 - y)
    for w in c.caso.uniform(-2.3, 2.3, 11):
        colatura(c, giu, w, c.a_caso(0.7, 1.8), c.a_caso(0.15, 0.4), SALE if c.caso.random() < 0.4 else RUGGINE)


def sbalzo(c):
    """La volta sotto la cabina, la parete fra le finestre, i due fianchi dello sbalzo, il pavimento e la panca."""
    def volta(s, t):  # t da 0 (dragante) a 1 (sotto il primo cordone): una gola
        z = PIEDE + 0.10 + 0.62 * (1 - math.sqrt(1 - 0.0)) + 0.62 * np.asarray(t) ** 1.7
        u0, u1 = R.SPECCHIO - 0.1, R.SPECCHIO - R.SBALZO + 0.30 * np.asarray(s) ** 2
        return N.P(R.p, u0 + (u1 - u0) * np.sin(np.asarray(t) * math.pi / 2), np.asarray(s) * largo(z), z)
    corsi = 6
    for k in range(corsi):
        def pos(s, v, d, k=k):
            q = volta(s, (k + v) / corsi)
            q[..., 2] += d * R.SCALA
            return q
        N.striscia(c, M("pece"), N.passi(-1, 1, 0.16), pos, N.ASSE, NERO, dietro=M("marcio"))
    # la parete: pece sotto il davanzale, legno fra e sopra le finestre
    for z in np.arange(5.08, 8.4, 0.23):
        if SILL - 0.1 < z < HEAD - 0.1:
            continue
        m = M("pece") if z < SILL or z > HEAD else M("nudo")
        s1 = 1.0 if z < 7.55 else float(np.interp(z, [7.55, 7.72, 8.1, 8.38], [0.99, 0.80, 0.62, 0.05]))
        if s1 < 0.1:
            continue

        def pos(s, v, d, z=z):
            q = z + v * 0.24
            return piano(s, np.minimum(q, np.maximum(cima(s), 7.6)), 0.0 - d + 0.014 * (1 - v))
        N.striscia(c, m, N.passi(-s1, s1, 0.13), pos, N.ASSE, NERO, dietro=M("marcio"))
    for i in range(N_FIN + 1):  # i montanti pieni fra una finestra e l'altra
        s = (-1 + 2 * i / N_FIN) * 0.93
        N.striscia(c, M("nudo"), np.linspace(SILL - 0.1, HEAD + 0.1, 3), lambda z, v, d, s=s: piano(s + (v - 0.5) * 0.17, z, 0.005 - d), 0.10, LEGNO, dietro=M("marcio"))
    for lato in (-1, 1):  # dove lo sbalzo si attacca allo scafo
        N.striscia(c, M("intaglio"), N.passi(5.0, 7.55, 0.4), lambda z, v, d, lato=lato: N.P(R.p, -6.58 + v * 0.26, lato * (largo(z) + 0.085 - d), z), 0.14, INTAGLIO)
        for h0, alta, fuori in ((0.62, 0.12, 0.10), (0.73, 0.05, 0.06), (R.CASSERO - 0.02, 0.16, 0.13), (R.CASSERO - 0.14, 0.06, 0.08)):  # le due cornici che corrono lungo la cabina
            def cornice(u, v, d, h0=h0, alta=alta, fuori=fuori, lato=lato):
                z = R.ponte(u, lato * 3.3) + h0 + (v - 0.5) * alta
                return N.P(R.p, u, lato * (N.largo(u, z) + fuori - d), z)
            N.striscia(c, M("intaglio"), N.passi(-6.40, -2.42, 0.5), cornice, fuori + 0.04, INTAGLIO, smusso=0.16)
    for lato in (-1, 1):  # i fianchi dello sbalzo, con una finestra per parte
        for z in np.arange(PIEDE - 0.1, 7.5, 0.25):
            finestra = SILL - 0.12 < z < HEAD - 0.05
            for a, b in (((0.0, 0.20), (0.80, 1.0)) if finestra else ((0.0, 1.0),)):
                def pos(t, v, d, z=z):
                    q = np.minimum(z + v * 0.265, 7.55)
                    # sotto, il bordo segue la gola della volta
                    fine = R.SPECCHIO - R.SBALZO * np.sin(np.clip((q - PIEDE - 0.08) / 0.62, 0.0, 1) ** (1 / 1.7) * math.pi / 2) - 0.10 * np.maximum(q - 5.1, 0) + 0.30
                    return N.P(R.p, -6.45 + t * (fine + 6.45), lato * (largo(q) + 0.03 * (1 - v) - d), q)
                N.striscia(c, M("pece") if z < SILL - 0.2 else M("alto"), np.linspace(a, b, 4), pos, N.ASSE, NERO, dietro=M("marcio"))

        def canto(a, v, d, lato=lato):
            return N.P(R.p, R.SPECCHIO - R.SBALZO - 0.10 * (a - 5.1) + 0.22 + v * 0.20, lato * (largo(a) + 0.05 - d), a)
        N.striscia(c, M("intaglio"), N.passi(4.95, 7.7, 0.4), canto, 0.2, INTAGLIO)
    b = float(largo(5.0)) - 0.06
    giu = R.fuori_poppa(5.0) + 0.36
    N.tavolato(c, R.p, R.ponte, lambda u: np.full(np.shape(u), -b), lambda u: np.full(np.shape(u), b), giu - 0.25, -6.43, N.CALDO, materia=M("marcio"), appoggi=(-6.6,))
    zp = R.ponte(-7.3, 0)
    N.tavolato(c, R.p, lambda u, w: np.full(np.shape(u), zp + R.vero(0.48)), lambda u: np.full(np.shape(u), -b + 0.1), lambda u: np.full(np.shape(u), b - 0.1), giu - 0.2, giu + 0.35, N.CALDO, 0.05, 0.3, materia=M("sole"), chiodi=False)
    for w in np.linspace(-b + 0.2, b - 0.2, 6):
        N.trave(c, N.P(R.p, giu + 0.30, w, zp - 0.05), N.P(R.p, giu + 0.30, w, zp + R.vero(0.43)), 0.12, 0.12, N.CALDO, (1, 0, 0), M("trave"))


def finestra(c, pos, larga, alta, rotti, anta=0.0):
    """Telaio, traversine e vetrini. pos(x, y, fuori): x da -larga/2, y da 0, in unita' della nave."""
    def asta(x0, y0, x1, y1, grossa, fuori, spessa, m):
        t = np.array([0.0, 1.0])
        dx, dy = x1 - x0, y1 - y0
        k = math.hypot(dx, dy)
        N.striscia(c, m, t, lambda a, v, d: pos(x0 + dx * a - dy / k * (v - 0.5) * grossa, y0 + dy * a + dx / k * (v - 0.5) * grossa, fuori - d), spessa, LEGNO, smusso=0.15)
    L, cols, righe = larga / 2, 4, 5
    for x in (-L, L):
        asta(x, 0, x, alta, 0.09, 0.05, 0.16, M("intaglio"))
    for y in (0, alta):
        asta(-L, y, L, y, 0.09, 0.055, 0.16, M("intaglio"))
    px, py = larga / cols, alta / righe
    for i in range(1, cols):
        asta(-L + i * px, 0, -L + i * px, alta, 0.028 if i != 2 else 0.05, 0.02, 0.05, M("sole"))
    for j in range(1, righe):
        asta(-L, j * py, L, j * py, 0.028, 0.018, 0.045, M("sole"))
    if orti.LONTANO:
        q = np.array([pos(x, y, -0.005) for x, y in ((-L, 0), (L, 0), (L, alta), (-L, alta))])
        c.aggiungi(M("vetro"), q, [[0, 1, 2, 3]], np.array([[[0, 0], [1, 0], [1, 1], [0, 1]]]), np.array([0.5, 0.6, 0.5]))
        return
    for i in range(cols):
        for j in range(righe):
            x0, x1, y0, y1 = -L + i * px, -L + (i + 1) * px, j * py, (j + 1) * py
            tono = np.array([0.50, 0.62, 0.52]) * c.a_caso(0.5, 1.25)
            g = c.caso.normal(0, 0.006, 4)  # ogni vetro e' montato un po' storto: i riflessi non sono tutti uguali
            if c.caso.random() < rotti:
                if c.caso.random() < 0.55:
                    continue
                # resta una scheggia in un angolo
                a, b = c.a_caso(0.4, 0.9), c.a_caso(0.4, 0.9)
                q = np.array([pos(x0, y0, g[0]), pos(x0 + a * px, y0, g[1]), pos(x0 + 0.35 * px, y0 + 0.4 * py, g[2]), pos(x0, y0 + b * py, g[3])])
            else:
                q = np.array([pos(x0, y0, g[0]), pos(x1, y0, g[1]), pos(x1, y1, g[2]), pos(x0, y1, g[3])])
            u = np.array([[[0, 0], [1, 0], [1, 1], [0, 1]]], float)
            c.aggiungi(M("vetro"), q, [[0, 1, 2, 3]], u, tono, False)


def centri():
    return [(-1 + (2 * i + 1) / N_FIN) * 0.93 for i in range(N_FIN)]


def vetrate(c):
    z = (SILL + HEAD) / 2
    larga = 2 * float(largo(z)) * 0.93 / N_FIN - 0.27
    for i, s in enumerate(centri()):
        finestra(c, lambda x, y, f, s=s: piano(s + np.asarray(x) / float(largo(z)), SILL + 0.06 + np.asarray(y), f - 0.03), larga, HEAD - SILL - 0.12, (0.10, 0.32, 0.08, 0.14, 0.55)[i])
    for lato in (-1, 1):
        def pos(x, y, f, lato=lato):
            q = SILL + 0.06 + np.asarray(y, float)
            return N.P(R.p, -6.93 + np.asarray(x, float), lato * (largo(q) + np.asarray(f, float) + 0.01), q)
        finestra(c, pos, 0.52, HEAD - SILL - 0.12, 0.2)


# ---------------------------------------------------------------- gli intagli

def voluta(s0, z0, verso, raggio, giri=1.6, n=34, su=1):
    """Una spirale sulla parete: dai punti (s, z) di partenza si arrotola verso `verso`."""
    a = np.linspace(0, giri * math.tau, n)
    r = raggio * (1 - a / a[-1]) ** 0.8 + raggio * 0.10
    return np.stack([verso * (raggio - r * np.cos(a)) + 0 * a, su * r * np.sin(a)], 1)


def intagli(c):
    ms, leg = M("intaglio"), INTAGLIO
    # cornici: sotto lo sbalzo, davanzale, architrave, arco del coronamento
    modanatura(c, -1.02, 1.02, 5.12, 1.1)
    modanatura(c, -1.02, 1.02, SILL - 0.03)
    modanatura(c, -1.02, 1.02, HEAD + 0.06, 1.25)
    for lato in (-1, 1):  # girano sui fianchi dello sbalzo e muoiono contro la prima cinta
        for z, k in ((5.12, 1.1), (SILL - 0.03, 1.0), (HEAD + 0.06, 1.25)):
            for dz, alta, fuori in ((-0.085, 0.05, 0.05), (-0.03, 0.06, 0.09), (0.045, 0.09, 0.15)):
                def pos(u, v, d, z=z, k=k, dz=dz, alta=alta, fuori=fuori):
                    q = np.full(np.shape(u), z + dz * k) + (v - 0.5) * alta * k
                    return N.P(R.p, u, lato * (largo(q) + fuori * k - d), q)
                N.striscia(c, ms, N.passi(R.fuori_poppa(z) + 0.28, -6.30, 0.4), pos, fuori * k + 0.05, leg, smusso=0.16)
    arco = np.linspace(-0.80, 0.80, 7 if orti.LONTANO else 41)
    for fuori, giu, grossa in ((0.20, 0.0, 0.11), (0.13, 0.11, 0.07), (0.08, 0.19, 0.05)):
        listone(c, -0.8, 0.8, lambda s, giu=giu: cima(s) - giu, grossa, fuori, ms, leg, passo=0.05)
    for lato in (-1, 1):  # le spalle orizzontali e la voluta che le chiude
        listone(c, lato * 0.78, lato * 1.03, 7.70, 0.12, 0.20, ms, leg)
        base = sul_piano(lato * 0.90, 7.90)
        v = voluta(0, 0, lato, 0.17)
        tubo(c, base(np.c_[v - (lato * 0.17, 0), np.full(len(v), 0.10)]), np.linspace(0.055, 0.03, len(v)), ms, leg)
    # dentellatura sotto l'architrave e perle sotto l'arco
    if not orti.LONTANO:
        for s in np.arange(-0.99, 1.0, 0.05):
            bozza(c, (0, 0, 0.05), (0.035, 0.045, 0.05), ms, leg * c.a_caso(0.8, 1.05), sul_piano(s, HEAD + 0.24), 6)
        for s in arco[1:-1]:
            if c.caso.random() > 0.12:  # qualcuna manca
                bozza(c, (0, 0, 0.05), (0.032, 0.032, 0.045), ms, leg * c.a_caso(0.8, 1.05), sul_piano(s, float(cima(s)) - 0.28), 6)
    # lesene fra le finestre: fusto scanalato, base, capitello con foglia
    bordi = [(-1 + 2 * i / N_FIN) * 0.93 for i in range(N_FIN + 1)]
    for s in bordi:
        for dx, g in ((-0.055, 0.045), (0.0, 0.05), (0.055, 0.045)):
            base = sul_piano(s, SILL)
            h = np.linspace(0.02, (HEAD - SILL) * R.SCALA - 0.02, 2 if orti.LONTANO else 7)
            tubo(c, base(np.c_[np.full(len(h), dx), h, np.full(len(h), 0.04)]), g, ms, leg, 6)
        for z, k in ((SILL + 0.10, 1.0), (HEAD - 0.13, 1.25)):
            bozza(c, (0, 0, 0.06), (0.11 * k, 0.065 * k, 0.085), ms, leg, sul_piano(s, z), 8)
        for dx in (-0.07, 0.0, 0.07):  # foglie del capitello
            bozza(c, (dx, 0.0, 0.10), (0.032, 0.09, 0.045), ms, leg, sul_piano(s, HEAD - 0.10), 6)
    # fregio sotto il davanzale: tralcio ondulato con foglie
    x = np.linspace(-0.96, 0.96, 120)
    onda = 0.055 * np.sin(x * 31)
    zf = (5.12 + SILL) / 2 + 0.0
    tubo(c, piano(x, zf + onda * 0.7, 0.04), 0.022, ms, leg, 6)
    if not orti.LONTANO:
        for k in range(20):
            s = -0.95 + k * 0.1
            su = 1 if k % 2 else -1
            gira = su * 0.5
            forma = lambda q, g=gira: np.stack([q[:, 0] * math.cos(g) - q[:, 1] * math.sin(g) * 0.5, q[:, 0] * math.sin(g) + q[:, 1] * 0.6, q[:, 2]], 1)  # noqa: E731
            bozza(c, (0, su * 0.02, 0.05), (0.10, 0.06, 0.04), ms, leg, sul_piano(s, zf), 8, forma)
    # mensole scolpite che reggono lo sbalzo: una S che nasce sullo specchio e finisce arrotolata sotto il cordone
    for s in (-0.86, -0.46, 0.46, 0.86):
        w = s * float(largo(4.6))
        t = np.linspace(0, 1, 5 if orti.LONTANO else 15)
        uu = R.SPECCHIO - 0.10 - 0.86 * t ** 1.5
        zz = 3.55 + 1.40 * t ** 0.62 - 0.10 * np.sin(t * math.pi)
        spess = 0.11 + 0.11 * np.sin(t * math.pi) + 0.05 * t

        def pos(a, v, d, w=w):
            u, z, g = (np.interp(a, t, q) for q in (uu, zz, spess))
            return N.P(R.p, u - g * (0.5 - d) * 0.9, w + (v - 0.5) * 0.24, z - g * (0.5 - d))
        N.striscia(c, ms, t, pos, 1.0, leg, smusso=0.12)
        for u, z, r in ((R.SPECCHIO - 0.15, 3.52, 0.17), (R.SPECCHIO - 0.97, 4.90, 0.14)):  # i due occhi delle volute
            centro = N.P(R.p, u, w, z)
            asse = np.subtract(R.p(0, 1), R.p(0, 0)) / R.SCALA
            tubo(c, [centro - asse * 0.19, centro - asse * 0.16, centro + asse * 0.16, centro + asse * 0.19], [r * 0.7, r, r, r * 0.7], ms, leg, 12)
            tubo(c, [centro - asse * 0.23, centro + asse * 0.23], r * 0.38, ms, leg * 0.9, 8)
        h = np.linspace(0.12, 0.9, 4 if orti.LONTANO else 12)  # la nervatura di foglia sul dorso
        tubo(c, N.P(R.p, np.interp(h, t, uu) - np.interp(h, t, spess) * 0.45, np.full(len(h), w), np.interp(h, t, zz) - np.interp(h, t, spess) * 0.5), 0.05 * np.sin(h * math.pi) + 0.02, ms, leg, 6)

    def giu(s, y, f):
        return piano(s, SILL - 0.16 - y, f + 0.01)
    for s in c.caso.uniform(-0.95, 0.95, 9):
        colatura(c, giu, s, c.a_caso(0.15, 0.28), c.a_caso(0.04, 0.09), SALE)


def stemma(c):
    """Testa d'ariete fra foglie d'acanto, dentro una gomena: la stessa bestia della polena. Il naso e una foglia li ha mangiati il mare."""
    ms, leg = M("intaglio"), INTAGLIO
    b = sul_piano(0.0, 7.42)
    bozza(c, (0, 0, -0.02), (0.72, 0.66, 0.08), ms, leg * 0.5, b, 24)
    for k in range(3):  # gomena a tre legnoli
        fitto = np.linspace(0, math.tau, 13 if orti.LONTANO else 181)
        r, f = 0.045 * np.cos(fitto * 18 + k * math.tau / 3), 0.045 * np.sin(fitto * 18 + k * math.tau / 3)
        tubo(c, b(np.c_[(0.72 + r) * np.cos(fitto), (0.66 + r) * np.sin(fitto), 0.09 + f]), 0.045, ms, leg, 6)
    # il muso, visto di fronte e chino: fronte larga, canna del naso che scende, narici, mascelle, arcate, occhi, orecchie
    for centro, raggi, liscia in (((0, 0.17, 0.14), (0.20, 0.19, 0.20), 18), ((0, 0.0, 0.20), (0.145, 0.24, 0.18), 18), ((0, -0.20, 0.24), (0.115, 0.17, 0.16), 16),
                                  ((0, -0.33, 0.25), (0.105, 0.085, 0.13), 16), ((0, 0.31, 0.16), (0.15, 0.07, 0.15), 12)):
        bozza(c, centro, raggi, ms, leg, b, liscia)
    for lato in (-1, 1):
        bozza(c, (lato * 0.135, 0.125, 0.27), (0.070, 0.038, 0.065), ms, leg, b, 10)
        bozza(c, (lato * 0.145, 0.075, 0.27), (0.036, 0.028, 0.050), ms, leg * 0.35, b, 8)
        bozza(c, (lato * 0.055, -0.325, 0.355), (0.022, 0.034, 0.022), ms, leg * 0.25, b, 6)
        bozza(c, (lato * 0.035, -0.385, 0.33), (0.045, 0.012, 0.03), ms, leg * 0.3, b, 6)
        bozza(c, (lato * 0.105, -0.07, 0.17), (0.065, 0.17, 0.12), ms, leg, b, 10)
        # corno: esce dalla fronte, sale in fuori, scende dietro l'orecchio e torna avanti sotto la guancia, con gli anelli di crescita
        n = 16 if orti.LONTANO else 90
        t = np.linspace(0, 1, n)
        ang = math.radians(152) - t * math.radians(470)
        rag = 0.26 * (1 - t) ** 0.55 + 0.035
        x, y = 0.41 + rag * np.cos(ang), 0.10 + rag * np.sin(ang)
        grosso = (0.085 * (1 - t) ** 0.7 + 0.016) * (1 + 0.09 * np.sin(t * 170))
        tubo(c, b(np.c_[lato * x, y, 0.13 + 0.20 * t ** 1.3]), grosso, ms, leg, 10, tinta=0.80 + 0.22 * np.sin(t * 170))
        bozza(c, (lato * 0.27, 0.06, 0.20), (0.09, 0.040, 0.045), ms, leg * 0.9, b, 8)
        # ramo d'acanto ai lati, che riempie il coronamento
        for (x0, y0), giro, lunga, r in (((0.74, -0.26), 0.35, 0.90, 0.20), ((0.76, 0.10), 0.1, 0.56, 0.15)):
            q = np.linspace(0, 1, 6 if orti.LONTANO else 26)
            fx = x0 + lunga * q
            fy = y0 - 0.10 * np.sin(q * math.pi * 1.2 + giro)
            tubo(c, b(np.c_[lato * fx, fy, np.full(len(q), 0.06)]), 0.05 * (1 - 0.5 * q), ms, leg, 6)
            v = voluta(0, 0, 1, r * 0.75, 1.5)
            tubo(c, b(np.c_[lato * (fx[-1] + v[:, 0] - r * 0.1), fy[-1] + v[:, 1], np.full(len(v), 0.07)]), np.linspace(0.045, 0.025, len(v)), ms, leg, 6)
            if orti.LONTANO:
                continue
            for k, h in enumerate(np.linspace(0.06, 0.94, 9)):
                if lato > 0 and y0 > 0 and k in (5, 6):
                    continue  # la foglia persa
                for su in (-1, 1):
                    g = su * 0.95
                    misura = 0.15 * (1 - 0.35 * h)
                    forma = lambda p, g=g: np.stack([p[:, 1] * math.cos(g) - p[:, 0] * math.sin(g) * 0.42, p[:, 1] * math.sin(g) + p[:, 0] * math.cos(g) * 0.42, p[:, 2] * 0.5 + 0.5 * p[:, 1] ** 2], 1)  # noqa: E731
                    bozza(c, (lato * (np.interp(h, q, fx) + 0.05), np.interp(h, q, fy) + su * misura * 0.75, 0.055), (lato * misura, misura, 0.07), ms, leg * c.a_caso(0.85, 1.05), b, 8, forma)


# ---------------------------------------------------------------- timone e lanterna

def timone(c):
    """La pala e' rimasta girata verso il mare: libera la porta. Quattro cardini, fasce di ferro, testa che entra nella volta."""
    giro = math.radians(20)
    dx, dy = math.cos(giro), math.sin(giro)

    def q(a, b, z):  # a: quanto dietro il perno, b: di traverso
        return N.P(R.p, -7.0 - a * dx + b * dy, -a * dy - b * dx, z)
    larga = lambda z: np.interp(z, (-0.3, 0.6, 2.2, 3.2, 4.7), (1.02, 0.98, 0.72, 0.42, 0.30))  # noqa: E731
    tagli = [0.0, 0.34, 0.68, 1.0]
    for i, (a0, a1) in enumerate(zip(tagli, tagli[1:])):
        alta = (4.9, 3.2, 2.45)[i]

        def pos(z, v, d, a0=a0, a1=a1):
            a = (a0 + (a1 - a0) * v) * larga(z)
            return q(a + 0.004 * v, 0.14 * (1 - 0.35 * a / 1.02) - d * 0.28 * (1 - 0.35 * a / 1.02), z)
        N.striscia(c, M("nero"), N.passi(-0.3 if i < 2 else -0.05, alta, 0.3), pos, 1.0, NERO * 1.1, smusso=0.06, orlo=1.25)
    chiodi, versi = [], []
    for z in (0.55, 1.55, 2.5, 3.5):
        for lato in (-1, 1):
            n = q(0, lato, 0) - q(0, 0, 0)
            m = float(larga(z))
            t = np.linspace(-0.05, m * 0.93, 4)
            p = [q(a, lato * (0.15 * (1 - 0.35 * max(a, 0) / 1.02) + 0.008), z) for a in t]
            for x, y in zip(p, p[1:]):
                N.trave(c, x, y, 0.022, 0.115, N.RUGGINE, materiale=M("ferro"))
            chiodi += [q(a, lato * (0.15 * (1 - 0.35 * a / 1.02) + 0.02), z) for a in np.linspace(0.08, m * 0.85, 4)]
            versi += [n] * 4
            # la femminella: due braccia sullo specchio, ai lati del dritto
            for a, b in (((-6.98, 0.17), (-6.60, 0.17)), ((-6.60, 0.17), (-6.585, 0.62 if lato < 0 or z > 3.2 else 0.24))):
                N.trave(c, N.P(R.p, a[0], lato * a[1], z - 0.13), N.P(R.p, b[0], lato * b[1], z - 0.13), 0.022, 0.11, N.RUGGINE, materiale=M("ferro"))
        centro = N.P(R.p, -6.99, 0, z - 0.06)
        tubo(c, [centro - (0, 0, 0.17), centro + (0, 0, 0.13)], 0.07, M("ferro"), N.RUGGINE, 10)
        tubo(c, [centro - (0, 0, 0.26), centro + (0, 0, 0.18)], 0.042, M("ferro"), N.RUGGINE * 0.8, 8)
        for lato in (-1, 1):
            def giu(a, y, f, lato=lato, z=z):
                return q(a, lato * (0.15 * (1 - 0.35 * a / 1.02) + f), z - 0.05 - y)
            for a in np.linspace(0.1, float(larga(z)) * 0.8, 3):
                colatura(c, giu, a, c.a_caso(0.35, 0.8), c.a_caso(0.08, 0.2), RUGGINE)
    N.teste(c, chiodi, versi, 0.022)
    # catena del timone: dall'occhio della pala al fianco, allentata
    a, b = q(0.55, -0.16, 2.35), N.P(R.p, R.SPECCHIO - 0.08, -1.75, 3.9)
    t = np.linspace(0, 1, 46)
    linea = a + (b - a) * t[:, None] - np.c_[t * 0, t * 0, np.sin(t * math.pi) * 0.75]
    if orti.LONTANO:
        tubo(c, linea, 0.03, M("ferro"), N.RUGGINE, 4)
    else:
        for i in range(len(linea) - 1):
            d = (linea[i + 1] - linea[i]) * 0.72
            n = np.cross(d, (0, 0, 1) if i % 2 else (0.7, 0.7, 0.2))
            n *= 0.035 / np.linalg.norm(n)
            m = (linea[i] + linea[i + 1]) / 2
            an = np.linspace(0, math.tau, 9)
            tubo(c, [m + d * math.cos(k) * 0.9 + n * math.sin(k) for k in an], 0.011, M("ferro"), N.RUGGINE, 5)


def lanterna(c):
    """Il fanale di poppa: gabbia esagonale di ferro su un braccio, tettuccio, vetri. E' spento e storto."""
    fe, col = M("ferro"), N.RUGGINE * 0.85
    o = piano(0.0, 8.42, 0.02)
    dietro = np.subtract(R.p(-1, 0), R.p(0, 0)) / R.SCALA
    lato = np.subtract(R.p(0, 1), R.p(0, 0)) / R.SCALA
    asse = np.array([0, 0, 1.0]) + dietro * 0.10 - lato * 0.07
    asse /= np.linalg.norm(asse)
    o = o + dietro * 0.34 + (0, 0, 0.22)

    def giro(r, h, k=6, sfasa=0.0):
        a = np.arange(k) * math.tau / k + sfasa
        return o + asse * h + r * (np.cos(a)[:, None] * dietro + np.sin(a)[:, None] * lato)
    base = piano(0.0, 8.0, 0.1)
    t = np.linspace(0, 1, 9)
    tubo(c, base + (o - base) * t[:, None] + dietro * (np.sin(t * math.pi) * 0.16)[:, None], 0.035, fe, col)
    for s in (-0.09, 0.09):
        tubo(c, [piano(s, 8.05, 0.1), piano(s * 0.3, 8.25, 0.25), o], 0.02, fe, col, 6)
    sotto, sopra = giro(0.20, 0.10), giro(0.30, 0.80)
    for a, b in zip(sotto, sopra):
        tubo(c, [a, b], 0.018, fe, col, 6)
    for r, h, g in ((0.20, 0.10, 0.028), (0.262, 0.52, 0.012), (0.30, 0.80, 0.030)):
        p = giro(r, h)
        for a, b in zip(p, np.roll(p, -1, 0)):
            tubo(c, [a, b], g, fe, col, 6)
    for i in range(6):
        if i == 2:
            continue  # un vetro manca
        a, b, d, e = sotto[i], sotto[(i + 1) % 6], sopra[(i + 1) % 6], sopra[i]
        c.aggiungi(M("vetro"), np.array([a, b, d, e]), [[0, 1, 2, 3]], np.array([[[0, 0], [1, 0], [1, 1], [0, 1]]], float), np.array([0.85, 0.75, 0.45]), False)
    anelli = [giro(r, h, 12) for r, h in ((0.02, 0.0), (0.20, 0.06), (0.20, 0.10))], [giro(r, h, 12) for r, h in ((0.37, 0.79), (0.35, 0.84), (0.20, 1.0), (0.10, 1.06), (0.10, 1.14), (0.15, 1.17), (0.04, 1.25), (0.005, 1.40))]
    for lista in anelli:
        v = np.concatenate(lista)
        i, j = (x.ravel() for x in np.meshgrid(np.arange(len(lista) - 1), np.arange(12), indexing="ij"))
        f = np.stack([i * 12 + j, (i + 1) * 12 + j, (i + 1) * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12], 1)
        for g in (f, f[:, ::-1]):
            c.aggiungi(fe, v, g, v[g][..., :2], col)


# ---------------------------------------------------------------- i fianchi: cinte, sportelli, sartie

def sul_fianco(lato):
    """pos(u, giu, fuori): giu' dal ponte, in unita' della nave."""
    def f(u, giu, fuori):
        u = np.asarray(u, float)
        z = R.ponte(u, lato * 3.3) - np.asarray(giu, float)
        return N.P(R.p, u, lato * (N.largo(u, z) + np.asarray(fuori, float)), z)
    return f


CINTE = [(0.20, 0.26, 0.17), (1.46, 0.24, 0.15), (2.35, 0.26, 0.19)]


def cinte(c, lato):
    """Tre travi grosse che fasciano lo scafo, con i perni passanti e il sale che cola sotto."""
    f = sul_fianco(lato)
    punte, versi = [], []
    for giu, alta, grossa in CINTE:
        capi = [-6.5, c.a_caso(-2.6, -1.9), c.a_caso(2.0, 3.0), 6.1 - c.a_caso(0, 0.5)]
        for a, b in zip(capi, capi[1:]):  # tre pezzi, giuntati di testa
            N.striscia(c, M("nero"), N.passi(a + 0.006, b - 0.006, 0.6), lambda u, v, d, giu=giu, alta=alta, grossa=grossa: f(u, giu + alta * (0.5 - v), grossa - d), grossa + 0.03, NERO * 1.1, smusso=0.10, orlo=1.25)
        for u in N.COSTE[:-1]:
            for k in (-0.06, 0.06):
                p = f(u + k * 0.6, giu + k, grossa + 0.002)
                punte.append(p), versi.append(p - f(u + k * 0.6, giu + k, grossa - 0.1))
            if c.caso.random() < 0.38:
                colatura(c, lambda x, y, o, giu=giu, alta=alta: f(x, giu + alta / 2 + y, o + 0.035), u, 0.15 + 0.95 * c.caso.random() ** 2, c.a_caso(0.08, 0.32), RUGGINE if c.caso.random() < 0.6 else SALE)
    N.teste(c, punte, versi, 0.034)


def sportelli(lato):
    def fai(c):
        f = sul_fianco(lato)
        alto_, basso = 0.50, 1.25
        for u, stato in SPORTELLI:
            A = MEZZO
            # il telaio che sporge: stipiti, soglia, e sopra la gronda che tiene fuori la pioggia
            for x in (-A - 0.03, A + 0.03):
                N.striscia(c, M("nero"), np.linspace(alto_ - 0.05, basso + 0.05, 3), lambda y, v, d, x=x: f(u + x + (v - 0.5) * 0.12, y, 0.075 - d), 0.28, NERO)
            for y, g in ((alto_ - 0.03, 0.10), (basso + 0.03, 0.12)):
                N.striscia(c, M("nero"), np.linspace(-A - 0.1, A + 0.1, 3), lambda x, v, d, y=y, g=g: f(u + x, y + (0.5 - v) * g, 0.08 - d), 0.28, NERO)
            t = np.linspace(-1, 1, 3 if orti.LONTANO else 13)
            tubo(c, f(u + t * (A + 0.10), alto_ - 0.10 - 0.09 * (1 - t ** 2), np.full(len(t), 0.06)), 0.032, M("ferro"), N.RUGGINE * 0.8, 6)
            apre, storto = {"chiuso": (c.a_caso(0.0, 0.07), 0.0), "aperto": (1.75, 0.0), "pendente": (0.35, 0.42)}[stato]
            perno = f(u, alto_, 0.09)
            asse = f(u + 0.1, alto_, 0.09) - perno
            asse /= np.linalg.norm(asse)
            fuori = f(u, alto_, 0.5) - perno
            fuori[2] = 0
            fuori /= np.linalg.norm(fuori)
            giu = f(u, basso, 0.09) - perno
            alta = np.linalg.norm(giu)
            giu /= alta
            ds, dc = math.sin(storto), math.cos(storto)

            def ante(x, y, d):  # x di lato, y dal perno in giu', d in fuori, in metri; gira sul perno, e se pende anche sul suo piano
                x, y, d = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, d)))
                if storto:
                    x0 = -A * R.SCALA
                    x, y = x0 + (x - x0) * dc + y * ds * -1, (x - x0) * ds + y * dc
                g = giu * math.cos(apre) + fuori * math.sin(apre)
                n = fuori * math.cos(apre) - giu * math.sin(apre)
                return perno + x[..., None] * asse + y[..., None] * g + d[..., None] * n
            L = A * R.SCALA - 0.015
            for k in range(3):
                x0, x1 = -L + k * 2 * L / 3, -L + (k + 1) * 2 * L / 3
                N.striscia(c, M("pece"), np.linspace(0.0, alta - 0.02, 3), lambda y, v, d, x0=x0, x1=x1: ante(x0 + 0.004 + (x1 - x0 - 0.008) * v, y, 0.035 - d), 0.06, NERO, dietro=M("marcio"))
            for y in (0.2, 0.78):
                N.striscia(c, M("marcio"), np.array([-L, L]), lambda x, v, d, y=y: ante(x, y * alta + v * 0.11, -0.02 - d), 0.035, N.CALDO)
            for x in (-0.55, 0.55):  # le bandelle, con l'occhio attorno al perno
                N.striscia(c, M("ferro"), np.linspace(-0.03, alta * 0.86, 4), lambda y, v, d, x=x: ante(x * L + (v - 0.5) * 0.075 * (1 - 0.35 * y), y, 0.052 - d), 0.018, N.RUGGINE)
                e = perno + asse * x * L
                tubo(c, [e - asse * 0.06, e + asse * 0.06], 0.032, M("ferro"), N.RUGGINE, 8)
                if not orti.LONTANO:
                    N.teste(c, [ante(x * L, y * alta, 0.053) for y in (0.15, 0.45, 0.75)], [ante(0, 0, 1) - ante(0, 0, 0)] * 3, 0.018)
                if stato == "chiuso":
                    colatura(c, lambda a, y, o, x=x: ante(a, 0.15 + y, 0.045 + o), x * L, alta * 0.8, 0.14, RUGGINE)
                colatura(c, lambda a, y, o: f(a, basso + 0.12 + y, o + 0.035), u + x * A, c.a_caso(0.3, 0.8), c.a_caso(0.08, 0.18), RUGGINE)
            if not orti.LONTANO:  # anello per tirarlo su
                an = np.linspace(0, math.tau, 15)
                tubo(c, ante(0.065 * np.cos(an), alta * 0.84 + 0.065 * np.sin(an), np.full(15, 0.07)), 0.011, M("ferro"), N.RUGGINE, 6)
    return fai


def bigotta(c, centro, fuori, su):
    """Il disco di legno a tre fori, con lo stroppo di ferro attorno."""
    fuori = fuori / np.linalg.norm(fuori)
    su = su - fuori * np.dot(su, fuori)
    su /= np.linalg.norm(su)
    lato = np.cross(su, fuori)
    k = 8 if orti.LONTANO else 18
    tubo(c, [centro - fuori * d for d in (0.075, 0.06, 0.02, -0.02, -0.06, -0.075)], [0.07, 0.125, 0.135, 0.135, 0.125, 0.07], M("nero"), NERO * 1.2, k)
    if not orti.LONTANO:
        for a in (-0.05, 0.0, 0.05):
            p = centro + lato * a + su * (0.03 if a == 0 else -0.012)
            tubo(c, [p + fuori * 0.05, p + fuori * 0.082], 0.016, M("fune"), LEGNO * 0.4, 6)
    a = np.linspace(0, math.tau, 8 if orti.LONTANO else 21)
    tubo(c, centro + 0.145 * (np.cos(a)[:, None] * lato + np.sin(a)[:, None] * su), 0.017, M("ferro"), N.RUGGINE, 6)


def sartie(lato):
    """La mensola, i ferri che la scaricano sulla seconda cinta, le bigotte. L'albero pende verso il porto: le sartie del lato
    di mare lo tengono e sono tese, quelle del porto hanno ceduto e pendono sul fianco."""
    def fai(c):
        f = sul_fianco(lato)
        su = np.array([0, 0, 1.0])
        fuori = f(0, 0, 1) - f(0, 0, 0)
        fuori[2] = 0
        u0, u1 = -1.35, 1.12
        for k in range(2):
            N.striscia(c, M("nero"), N.passi(u0, u1, 0.4), lambda u, v, d, k=k: f(u, 0.03 + d, 0.02 + (k + v) * 0.25) , 0.10, NERO, smusso=0.06)
        N.striscia(c, M("nero"), N.passi(u0, u1, 0.4), lambda u, v, d: f(u, 0.14 - v * 0.13, 0.56 - d), 0.05, NERO)
        for u in (-1.25, -0.15, 0.4, 1.03):  # braccioli sotto la mensola
            N.trave(c, f(u, 0.62, 0.10), f(u, 0.12, 0.47), 0.09, 0.12, NERO, f(1, 0, 0) - f(0, 0, 0), M("nero"))
        albero = np.array(R.p(2.35, 1.6, 10.6))
        for i, u in enumerate(SARTIE):
            sotto = f(u, -0.14, 0.50)
            # il ferro: dalla bigotta alla seconda cinta, in due pezzi con il perno
            piede = f(u * 0.96 - 0.01, 1.46, 0.17)
            gomito = f(u * 0.98, 0.45, 0.42)
            for a, b in ((sotto - su * 0.15, gomito), (gomito, piede)):
                N.trave(c, a, b, 0.055, 0.022, N.RUGGINE, fuori, M("ferro"))
            tubo(c, [piede - fuori * 0.01, piede + fuori * 0.045], 0.05, M("ferro"), N.RUGGINE, 8)
            colatura(c, lambda x, y, o: f(x, 1.60 + y, o + 0.035), u * 0.96, c.a_caso(0.2, 1.2), c.a_caso(0.12, 0.34), RUGGINE)
            bigotta(c, sotto, fuori, su)
            if lato < 0:
                verso = albero - sotto
                verso /= np.linalg.norm(verso)
                sopra = sotto + verso * 0.72
                bigotta(c, sopra, fuori, verso)
                tratto = np.cross(verso, fuori / np.linalg.norm(fuori))
                for a in (-0.05, 0.0, 0.05):
                    for o in (0.05, -0.05):
                        d = fuori / np.linalg.norm(fuori) * o
                        tubo(c, [sotto + tratto * a + d, sopra + tratto * (a * 0.9 + (0.02 if o > 0 else -0.02)) + d], 0.012, M("fune"), LEGNO * 0.8, 5)
                if i == 4:  # una ha ceduto: resta il moncone
                    t = np.linspace(0, 1, 14)
                    linea = sopra + verso * 0.14 + su * (0.9 * np.sin(t * 2.2))[:, None] + fuori / np.linalg.norm(fuori) * (0.55 * t ** 1.5)[:, None]
                    tubo(c, linea, 0.032, M("fune"), LEGNO * 0.24, 7)
                else:
                    t = np.linspace(0, 1, 16)
                    linea = sopra + verso * 0.13 + (albero - sopra) * t[:, None] * 0.985 - su * (0.12 * np.sin(t * math.pi))[:, None]
                    tubo(c, linea, 0.032, M("fune"), LEGNO * 0.24, 7)
                    for h in (0.05, 0.075, 0.10):  # le legature
                        p = sopra + (albero - sopra) * h
                        tubo(c, [p - verso * 0.04, p + verso * 0.04], 0.045, M("fune"), LEGNO * 0.7, 7)
            else:
                # sganciata: la sartia scavalca la mensola e pende, con la bigotta di sopra in fondo
                lunga = (2.5, 1.1, 1.9, 0.5, 2.9, 1.5)[i]
                n = 22
                t = np.linspace(0, 1, n)
                giu = np.interp(t, (0, 0.22, 0.34, 1), (-0.95, -0.55, -0.02, lunga))
                largo_ = np.interp(t, (0, 0.22, 0.34, 0.5, 1), (-0.25, 0.05, 0.64, 0.66, 0.42 + 0.02 * i))
                uu = u + 0.19 + 0.13 * np.sin(t * (3 + i) + i) + (0.35, -0.25, 0.1, -0.5, -0.15, 0.3)[i] * t ** 2
                linea = f(uu, giu, largo_)
                for _ in range(3):  # ammorbidisce la piega
                    linea[1:-1] = (linea[:-2] + 2 * linea[1:-1] + linea[2:]) / 4
                tubo(c, linea, 0.032, M("fune"), LEGNO * 0.24, 7)
                if i % 2 == 0:
                    bigotta(c, linea[-1] - su * 0.13, fuori, su)
                else:  # capo sfilacciato
                    for _ in range(6):
                        d = c.caso.normal(0, 0.06, 3)
                        tubo(c, [linea[-1], linea[-1] + d * 0.5 - su * 0.10, linea[-1] + d - su * 0.2], [0.014, 0.010, 0.004], M("fune"), LEGNO * 0.6, 4)
    return fai
