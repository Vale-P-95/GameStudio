"""Il foglio di chiome dei tre alberi del porto (corbezzolo, leccio, Hawserwood) e le loro tre cortecce.

    python3 -I foglie_alberi.py SCANSIONI CARTELLA_USCITA [foglie] [cortecce]

Le foglie sono disegnate una per una guardando la tavola, senza usarne i pixel, e poi raccolte in mazzetti PIENI: sotto ce ne
sono sempre altre piu' scure, cosi' un mazzetto non ha buchi e il suo contorno resta fermo. SCANSIONI contiene le tre
cortecce di Poly Haven (CC0): japanese_camphor_bark, bark_willow_02, chinese_cedar_bark (`_Diffuse.jpg`, `_nor_gl.jpg`).
"""
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image

LARGO, ALTO, T = 4096, 2048, 1024
PEZZI = {  # x, y, lato in pixel; ogni mazzetto e' centrato, il gambo e' dietro
    "corbezzolo_a": (0, 0, T), "corbezzolo_b": (T, 0, T), "leccio_a": (2 * T, 0, T), "leccio_b": (3 * T, 0, T),
    "gomena_a": (0, T, T), "gomena_b": (T, T, T), "frutti": (3 * T, T, T),
    "corbezzolo_l": (2 * T, T, T // 2), "leccio_l": (2 * T + T // 2, T, T // 2), "gomena_l": (2 * T, T + T // 2, T // 2),
    "ciuffo_corbezzolo": (2 * T + T // 2, T + T // 2, T // 4), "ciuffo_leccio": (2 * T + 3 * T // 4, T + T // 2, T // 4),
    "ciuffo_gomena": (2 * T + T // 2, T + 3 * T // 4, T // 4),  # rametti con il piede in basso al centro
    "ciuffo_z_cadute": (2 * T + 3 * T // 4, T + 3 * T // 4, T // 4),  # quattro foglie sole, da spargere a terra
}
L = 512  # lato del disegno di una foglia: picciolo in alto al centro, punta in basso


def lin(h):
    return (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255) ** 2.2


def sfuma(t, a, b):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rumore(r, forma, scala):
    n = cv2.GaussianBlur(r.standard_normal(forma).astype(np.float32), (0, 0), scala)
    return n / n.std()


def griglia():
    y, x = np.mgrid[0:L, 0:L].astype(np.float32)
    return (x - L / 2) / (L / 2), y / L  # s da -1 a 1, t da 0 (picciolo) a 1 (punta)


def vene(s, t, quante, sale, largo=0.10):
    """Nervature che salgono dalla costa verso l'orlo: 1 al centro della nervatura."""
    f = (t - np.abs(s) * sale) * quante
    return np.exp(-(((f % 1) - 0.5) / largo) ** 2) * sfuma(np.abs(s), 0.02, 0.10)


def ovale(r, larga, dove, sopra, orlo, costa, n_vene, lucida, piega, tonda=0.72, denti=0.0):
    """Foglia intera: `larga` meta' larghezza, `dove` il punto piu' largo. Torna colore lineare, alfa, quota, luce che passa."""
    s, t = griglia()
    s = s - 0.05 * np.sin(t * 3 + r.uniform(0, 6)) * t
    q = np.clip((t - 0.10) / 0.87, 0, 1)
    p = np.log(0.5) / np.log(dove)
    w = larga * np.sin(np.pi * q ** p) ** tonda
    w = w * (1 - denti * np.abs(((t * 26) % 1) - 0.25) * sfuma(t, 0.2, 0.35))  # dentini rivolti alla punta
    w = np.where(t < 0.16, np.maximum(w, 0.022), w) * (t < 0.975)
    fuori = (np.abs(s) - w) * L / 2
    a = np.clip(0.5 - fuori, 0, 1) * (t > 0.01)
    v = vene(s, t, n_vene, 0.42)
    c0 = np.exp(-(s / (0.030 * (1.25 - t))) ** 2) * (t < 0.95)
    grana = rumore(r, s.shape, 3) * 0.035 + rumore(r, s.shape, 40) * 0.09
    lato = np.where(s > 0, 1 + piega, 1 - piega)  # le due meta' prendono luce diversa: la foglia e' piegata sulla costa
    c = sopra * (lato * (1 + grana - 0.10 * v))[..., None]
    c = c + (costa - c) * np.clip(c0 * 0.85 + v * 0.16, 0, 1)[..., None]
    c = c + (orlo - c) * (sfuma(fuori, -9, -1) * 0.55)[..., None]
    c = c + lucida * (np.exp(-((np.abs(s) / np.maximum(w, 0.02) - 0.48) / 0.24) ** 2) * sfuma(t, 0.15, 0.4) * (1 - sfuma(t, 0.7, 0.95)))[..., None] * (s > 0)[..., None]
    h = 20 * (1 - (np.abs(s) / np.maximum(w, 0.02)).clip(0, 1) ** 2) - 9 * c0 - 3 * v
    return c, a, h, np.full_like(a, 0.55) - 0.3 * c0


class Mazzetto:
    """Tela quadrata dove si posano le foglie, dalle piu' basse e scure alle piu' alte e chiare."""

    def __init__(self, lato):
        self.n, k = lato, np.zeros((lato, lato), np.float32)
        self.c, self.a, self.h, self.t = np.zeros((lato, lato, 3), np.float32), k.copy(), k.copy(), k.copy()
        self.g = k + 0.5  # un numero a caso per foglia: nell'Hawserwood dice quando si gira

    def posa(self, foglia, dove, verso, lunga, stretta, tono, quota, ombra=0.55):
        """`dove` il picciolo, `verso` l'angolo della punta, `stretta` quanto la foglia e' girata di taglio."""
        c, a, h, t = foglia
        k = lunga / L
        ux, uy = np.cos(verso), np.sin(verso)
        # colonne: asse largo della foglia, asse lungo
        M = np.array([[-uy * k * stretta, ux * k, 0], [ux * k * stretta, uy * k, 0]], np.float32)
        M[:, 2] = np.array(dove) - M[:, :2] @ np.array([L / 2, 0])
        # riduzione pulita: prima si sfoca quanto si rimpicciolisce
        sf = max(0.5 / (k * max(stretta, 0.35)) - 0.4, 0.01)
        g = lambda m: cv2.warpAffine(cv2.GaussianBlur(np.asarray(m, np.float32), (0, 0), sf) if sf > 0.2 else np.asarray(m, np.float32), M, (self.n, self.n), flags=cv2.INTER_LINEAR)
        A = g(a)
        C = g(c * a[..., None]) / np.maximum(A, 1e-3)[..., None]
        om = cv2.GaussianBlur(cv2.warpAffine(A, np.float32([[1, 0, 0.004 * self.n], [0, 1, 0.010 * self.n]]), (self.n, self.n)), (0, 0), self.n * 0.010)
        self.c *= (1 - ombra * om * (1 - A))[..., None]
        self.c = self.c * (1 - A[..., None]) + C * tono * A[..., None]
        self.h = np.where(A > 0.5, g(h * a) / np.maximum(A, 1e-3) * k * 2.2 + quota, self.h)
        self.t = self.t * (1 - A) + g(t * a) / np.maximum(A, 1e-3) * A
        self.g = np.where(A > 0.5, np.float32((np.sin(dove[0] * 12.99 + dove[1] * 78.23 + verso * 37.7) * 43758.5) % 1), self.g)
        self.a = np.maximum(self.a, A)

    def stelo(self, p, q, r, colore, quota):
        m = np.zeros((self.n, self.n), np.uint8)
        cv2.line(m, tuple(int(v * 16) for v in p), tuple(int(v * 16) for v in q), 255, max(int(r * 2), 1), cv2.LINE_AA, 4)
        A = m.astype(np.float32) / 255
        self.c = self.c * (1 - A[..., None]) + colore * A[..., None]
        self.h, self.a, self.t = np.where(A > 0.5, quota, self.h), np.maximum(self.a, A), self.t * (1 - A)

    def frutto(self, p, r, colore, seme):
        """Bacca tonda coperta di granelli, con la sua ombra sulle foglie."""
        y, x = np.mgrid[0:self.n, 0:self.n].astype(np.float32)
        dx, dy = (x - p[0]) / r, (y - p[1]) / r
        d = np.hypot(dx, dy)
        self.c *= (1 - 0.5 * np.exp(-(np.hypot(dx - 0.2, dy - 0.45) / 1.15) ** 4) * (d > 1))[..., None]
        A = np.clip((1 - d) * r + 0.5, 0, 1)
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        g = cv2.GaussianBlur(np.random.default_rng(seme).standard_normal(d.shape).astype(np.float32), (0, 0), r * 0.075)
        g = np.clip(g / g.std(), -1.5, 2)
        c = colore * (0.40 + 0.72 * z + 0.13 * g)[..., None] + 0.10 * np.exp(-((dx + 0.35) ** 2 + (dy + 0.40) ** 2) / 0.05)[..., None]
        self.c = self.c * (1 - A[..., None]) + np.maximum(c, 0) * A[..., None]
        self.h, self.a, self.t = np.where(A > 0.5, 70 + r * z + 2.2 * g, self.h), np.maximum(self.a, A), self.t * (1 - A)


def fronda(lato, r, fai, rose, foglie_rosa, lunga, stelo, giovani=0.0, frutti=0):
    """Un pezzo di chioma visto da fuori: tante rosette di foglie piccole, una addosso all'altra, senza buchi nel mezzo.

    `rose` quante rosette, `foglie_rosa` foglie di ognuna, `lunga` una foglia in parti del raggio, `giovani` quante
    rosette hanno in cima foglie nuove, piu' chiare.
    """
    M, m = Mazzetto(lato), lato / 2
    foglie = [fai(r) for _ in range(6)]
    nuove = [(np.clip(c * np.array([1.95, 1.65, 0.95]) + 0.01, 0, 1), a, h, t) for c, a, h, t in foglie[:3]]
    piena = 0.97 - lunga * 0.62  # le rosette d'orlo arrivano appena al bordo del riquadro
    for j in range(rose * 5):  # il fondo in ombra tappa ogni buco
        a, d = j * 2.39996, m * piena * 0.74 * (j / (rose * 5)) ** 0.5
        M.posa(foglie[j % 6], (m + np.cos(a) * d, m + np.sin(a) * d), a + (r.normal(0, 0.9) if j < rose * 3 else np.pi + r.normal(0, 0.6)), lunga * m * 1.35, 1.0, r.uniform(0.26, 0.40), 0, 0.3)
    # l'orlo invece resta aperto: le rosette di fuori sporgono e fra l'una e l'altra passa il cielo
    # e sotto a tutto il cuore della fronda: rami e foglie in ombra piena, dove il disegno non deve mai essere bucato
    yy, xx = np.mgrid[0:lato, 0:lato].astype(np.float32) - m
    cuore = np.hypot(xx, yy) < m * piena * 0.70
    vuoto = cuore & (M.a < 0.5)
    M.c[vuoto] = np.mean([(c * a[..., None]).sum((0, 1)) / a.sum() for c, a, _, _ in foglie], 0) * 0.22
    M.a[vuoto] = 1
    centri = [(piena * ((j + 0.35) / rose) ** 0.55 * r.uniform(0.93, 1.04), j * 2.39996 + r.normal(0, 0.10)) for j in range(rose)]
    alte = r.permutation(rose)  # chi sta davanti non dipende da dove sta
    for i, k in enumerate(alte):
        d, a = centri[k]
        p = np.array([m + np.cos(a) * d * m, m + np.sin(a) * d * m])
        su = i / max(rose - 1, 1)
        tono = (0.42 + 0.66 * su) * r.uniform(0.86, 1.14)
        pende = np.array([np.cos(a), np.sin(a)]) * d * 0.45  # verso l'orlo le rosette si vedono di lato
        for giro, (quante, dentro, corta, luce) in enumerate(((foglie_rosa, 0.16, 1.0, 0.72), (foglie_rosa - 2, 0.10, 0.90, 0.95), (max(foglie_rosa // 2, 3), 0.03, 0.66, 1.18))):
            g0 = r.uniform(0, 6.28)
            for j in r.permutation(quante):
                v = g0 + j / quante * 2 * np.pi + r.normal(0, 0.13)
                u = np.array([np.cos(v), np.sin(v)]) + pende
                l = lunga * m * corta * r.uniform(0.85, 1.12) * np.clip(np.linalg.norm(u), 0.55, 1.25)
                v = np.arctan2(u[1], u[0])
                q = p + np.array([np.cos(v), np.sin(v)]) * dentro * lunga * m
                e = q + np.array([np.cos(v), np.sin(v)]) * l - m
                if np.hypot(*e) > m * 0.985:
                    l -= (np.hypot(*e) - m * 0.985) * 1.1
                    if l < lunga * m * 0.4:
                        continue
                if stelo is not None and giro == 0 and j % 3 == 0:
                    M.stelo(p, q, lato * 0.003, stelo * tono, i * 5)
                pila = nuove if giro == 2 and k < giovani * rose else foglie
                M.posa(pila[r.integers(len(pila))], q, v, l, r.uniform(0.72, 1.0), tono * luce * r.uniform(0.86, 1.14), 4 + i * 5 + giro * 5, 0.45)
        if i >= rose - frutti:
            for j in range(r.integers(2, 4)):
                e = p + r.normal(0, 0.055 * m, 2)
                M.frutto(e, 0.041 * m * r.uniform(0.9, 1.1), lin(("#B4231A", "#B4231A", "#C9481C", "#D98A22")[r.integers(4)]), 90 + i * 5 + j)
    return M


def ciuffo(lato, r, fai, lunga, stelo):
    """Un rametto solo, visto di lato: foglie staccate lungo il gambo e una rosetta aperta in cima, con il cielo in mezzo."""
    M, foglie = Mazzetto(lato), [fai(r) for _ in range(5)]
    piede, cima = np.array([lato * 0.5, lato * 0.99]), np.array([lato * 0.53, lato * 0.47])
    M.stelo(piede, cima, lato * 0.008, stelo * 0.7, 1)
    for i, u in enumerate((0.22, 0.38, 0.52, 0.66, 0.80)):
        p, lato_f = piede + (cima - piede) * u, 1 if i % 2 else -1
        M.posa(foglie[i], p, -np.pi / 2 + lato_f * r.uniform(0.75, 1.10), lunga * lato * r.uniform(0.85, 1.05), r.uniform(0.75, 1.0), 0.72 + 0.06 * i, 5 + 5 * i)
    for i, v in enumerate((-1.75, 1.75, -1.0, 1.0, -0.38, 0.42)):
        l = min(lunga * lato * r.uniform(0.9, 1.08), lato * 0.44)
        M.posa(foglie[i % 5], cima, -np.pi / 2 + v + r.normal(0, 0.08), l, r.uniform(0.75, 1.0), 0.88 + 0.05 * i, 34 + 5 * i)
    return M


def salva(pezzi, dove):
    c, a = np.zeros((ALTO, LARGO, 3), np.float32), np.zeros((ALTO, LARGO), np.float32)
    n = np.zeros((ALTO, LARGO, 4), np.float32)
    n[..., :2] = 0.5
    for nome, M in pezzi.items():
        x, y, l = PEZZI[nome]
        z = np.s_[y:y + l, x:x + l]
        pieno, col = (M.a > 0.5).astype(np.float32), M.c.copy()
        for passo in (2, 8, 30, 90):  # il colore sborda oltre il ritaglio, ma resta nel suo riquadro
            g = cv2.GaussianBlur(pieno, (0, 0), passo)
            vicino = cv2.GaussianBlur(col * pieno[..., None], (0, 0), passo) / np.maximum(g, 1e-5)[..., None]
            vuoto = (pieno < 0.5) & (g > 0.003)
            col[vuoto] = vicino[vuoto]
            pieno = np.maximum(pieno, vuoto)
        col[pieno < 0.5] = (M.c * (M.a > 0.5)[..., None]).sum((0, 1)) / max((M.a > 0.5).sum(), 1)
        q = cv2.GaussianBlur(M.h, (0, 0), 1.3 * l / T)
        gx, gy = np.gradient(q, axis=1), np.gradient(q, axis=0)
        v = np.dstack([-gx * 0.40, gy * 0.40, np.ones_like(q)])
        v = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
        c[z], a[z] = col, M.a
        n[z] = np.dstack([v[..., :2], M.t, 0.1 + 0.9 * M.g])
    scrivi(f"{dove}/chiome_alberi_colore.webp", np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), a]))
    scrivi(f"{dove}/chiome_alberi_normali.webp", n)


def scrivi(nome, dati):
    Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8)).save(nome, quality=93, method=4, exact=True)


def avvolta(m, sx, sy=None):
    """Sfocatura che si ripete ai bordi, anche molto larga: in frequenza costa sempre uguale."""
    fy, fx = np.fft.fftfreq(m.shape[0])[:, None], np.fft.rfftfreq(m.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(m) * np.exp(-2 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * (sy or sx)) ** 2)), m.shape).astype(np.float32)


def corteccia(da, dove, nome, scuro, chiaro, forza, licheni, calma=0.0, vero=1.0, crepe=None):
    """La scansione da' solo il disegno: la luce larga si toglie e i colori sono quelli della tavola."""
    im = np.asarray(Image.open(f"{da}_Diffuse.jpg").convert("RGB")).astype(np.float32) / 255
    nm = np.asarray(Image.open(f"{da}_nor_gl.jpg").convert("RGB")).astype(np.float32) / 255
    g = (im ** 2.2) @ np.array([0.3, 0.6, 0.1], np.float32)
    largo = avvolta
    d = np.log(np.maximum(g, 1e-3))
    d = d - largo(d, 90)
    t = np.clip(0.5 + d / (d.std() * 4.2) * forza, 0, 1)[..., None]
    tinta = im ** 2.2 / np.maximum(g, 1e-3)[..., None]
    tinta = 1 + (np.clip(tinta / tinta.mean((0, 1)), 0.8, 1.25) - 1) * vero  # le differenze di colore vere, appena
    c = (lin(scuro) * (1 - t) + lin(chiaro) * t) * tinta
    r = np.random.default_rng(5)
    m = largo(r.standard_normal(g.shape).astype(np.float32), 26)
    f = largo(r.standard_normal(g.shape).astype(np.float32), 5)
    m = m / m.std() + 0.45 * f / f.std()
    for colore, soglia in licheni:
        k = sfuma(m, soglia, soglia + 0.25)[..., None] * (0.55 + 0.45 * t)
        c = c + (lin(colore) * (0.6 + 0.8 * t) - c) * k * 0.8
        m = np.roll(-m, 700, 1)
    n = nm.copy()
    n[..., :2] = 0.5 + (n[..., :2] - 0.5) * (1 - calma)
    if crepe is not None:
        # legno vecchio di mare: crepe lunghe lungo la fibra, scaglie sollevate, tratti lisciati e schiariti dal sale
        def fibra(seme, sx, sy):
            f = avvolta(np.random.default_rng(seme).standard_normal(g.shape).astype(np.float32), sx, sy)
            return f / f.std()
        storta = (fibra(11, 60, 160) * 16).astype(np.float32)
        yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(np.float32)
        piega = lambda f: cv2.remap(f, (xx + storta) % g.shape[1], yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        grana = np.clip(d / d.std(), -2, 2)  # i bordi delle macchie seguono la fibra, non un pennello
        liscio = sfuma(fibra(12, 34, 330) + 0.45 * fibra(18, 6, 60) + 0.25 * grana, 0.5, 1.7)
        dove_c = sfuma(fibra(13, 40, 90), -0.5, 0.5) * (1 - 0.8 * liscio)
        crepa = np.exp(-(piega(fibra(14, 14, 260)) / 0.12) ** 2) * dove_c
        fine = np.exp(-(piega(fibra(15, 5, 70)) / 0.14) ** 2) * (0.35 + 0.65 * dove_c) * (1 - 0.6 * liscio)
        scaglia = sfuma(piega(fibra(16, 9, 120)) + 0.35 * fibra(19, 4, 14) + 0.2 * grana, 0.85, 1.0) * (1 - liscio)
        c = c * (1 - 0.34 * scaglia)[..., None]
        c = c + (lin(crepe[1]) * (0.75 + 0.35 * t) - c) * (0.42 * liscio)[..., None]
        c = c * (1 - 0.88 * crepa - 0.46 * fine).clip(0.07, 1)[..., None]
        h = cv2.GaussianBlur((-9 * crepa - 3 * fine + 5 * scaglia).astype(np.float32), (0, 0), 1.0) * crepe[0]
        gx, gy = np.gradient(h, axis=1), np.gradient(h, axis=0)
        n[..., 0] -= gx * 0.30
        n[..., 1] += gy * 0.30
    scrivi(f"{dove}/{nome}_colore.webp", np.clip(c, 0, 1) ** (1 / 2.2))
    scrivi(f"{dove}/{nome}_normali.webp", n)


def mazzetti(nome):
    """Un mazzetto per nome: ognuno ha il suo seme, cosi' si rifanno da soli e insieme."""
    cv2.setNumThreads(1)
    r = np.random.default_rng([29, sorted(PEZZI, key=lambda p: (p.startswith("ciuffo"), p)).index(nome)])
    legno, rosso, chiaro = lin("#5A4632"), lin("#7A4030"), lin("#A79B82")
    corb = lambda r: ovale(r, r.uniform(0.34, 0.40), 0.56, lin("#546E2C") * r.uniform(0.85, 1.15), lin("#7E8C45"), lin("#A9A868"), 11, 0.06, 0.15, 0.80, 0.16)
    leccio = lambda r: ovale(r, r.uniform(0.44, 0.52), 0.54, lin("#424E28") * r.uniform(0.85, 1.15), lin("#6E8146"), lin("#8C9A5C"), 9, 0.055, 0.16, 0.58)
    gomena = lambda r: ovale(r, r.uniform(0.54, 0.62), 0.62, lin("#8FA08A") * r.uniform(0.92, 1.08), lin("#B9C2A6"), lin("#D3D3B4"), 8, 0.02, 0.10, 0.60)
    if nome == "ciuffo_z_cadute":
        M = Mazzetto(T // 4)
        for i, (fai, q) in enumerate(((corb, 0), (leccio, 1), (gomena, 2), (gomena, 3))):
            M.posa(fai(r), (64 + 128 * (q % 2), 6 + 128 * (q // 2)), np.pi / 2, 116, 1.0, 1.0, 5)
        return nome, M
    specie = nome.removeprefix("ciuffo_").split("_")[0]
    if nome == "frutti":
        return nome, fronda(T, r, corb, 12, 9, 0.31, rosso, 0.25, 8)
    fai, stelo, quante, lunga, giovani = {"corbezzolo": (corb, rosso, 9, 0.31, 0.35), "leccio": (leccio, legno, 9, 0.27, 0.45), "gomena": (gomena, chiaro, 7, 0.46, 0.0)}[specie]
    if nome.startswith("ciuffo"):
        return nome, ciuffo(T // 4, r, fai, {"corbezzolo": 0.42, "leccio": 0.37, "gomena": 0.45}[specie], stelo)
    if nome.endswith("_l"):  # da lontano: meno foglie, piu' grandi
        return nome, fronda(T // 2, r, fai, 5 if specie == "gomena" else 9, quante - 1, lunga * 1.25, None, giovani)
    return nome, fronda(T, r, fai, {"corbezzolo": 12, "leccio": 15, "gomena": 7}[specie], quante, lunga, stelo, giovani)


CORTECCE = (
    ("japanese_camphor_bark", "corteccia_leccio", "#2E2722", "#7E7364", 1.15, (("#9A9D88", 2.25), ("#9A8440", 2.6))),
    ("bark_willow_02", "corteccia_corbezzolo", "#432B21", "#A07A62", 1.1, (("#A6AA9A", 2.1),), 0.0, 0.5),
    ("chinese_cedar_bark", "corteccia_gomena", "#54483A", "#A89A80", 1.0, (("#9DA392", 1.35), ("#A8872E", 2.2)), 0.2, 0.2, (1.7, "#CDC4AF")),
)


def _corteccia(k):
    cv2.setNumThreads(1)
    da, dove = sys.argv[1:3]
    corteccia(f"{da}/{CORTECCE[k][0]}", dove, *CORTECCE[k][1:])


if __name__ == "__main__":
    quali = sys.argv[3:] or ["foglie", "cortecce"]
    with Pool() as gruppo:
        attesa = gruppo.map_async(_corteccia, range(3), 1) if "cortecce" in quali else None
        if "foglie" in quali:
            salva(dict(gruppo.map(mazzetti, PEZZI, 1)), sys.argv[2])
        if attesa:
            attesa.get()
