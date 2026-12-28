"""Superfici della linea di marea: balani, licheni, alghe e macchie. Zero crediti, nessuna foto.

    python3 superfici_marea.py CARTELLA_USCITA [balani licheni alghe rumore]

Misure prese dalle foto vere in ricerche/riferimenti-reali/vegetazione. Ogni balano e ogni rosetta porta nel canale
alfa il suo numero d'ordine: lo shader ne mostra di più o di meno senza mai tagliarne uno a metà.
"""

import math
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree


def rumore(seme, scala, ripido=1.8, lato=2048):
    """Rumore che si ripete, uniforme fra 0 e 1. `scala`: quante macchie grandi per lato."""
    caso = np.random.default_rng(seme)
    f = np.fft.rfft2(caso.standard_normal((lato, lato), dtype=np.float32))
    k = np.hypot(np.fft.fftfreq(lato)[:, None] * lato, np.fft.rfftfreq(lato)[None] * lato)
    f *= 1.0 / (1.0 + (k / scala) ** ripido)
    f[0, 0] = 0
    n = np.fft.irfft2(f, s=(lato, lato)).astype(np.float32)
    campione = np.sort(n[::8, ::8].ravel())
    return np.interp(n, campione, np.linspace(0, 1, campione.size)).astype(np.float32)


def sfuma(n, a, b):
    t = np.clip((n - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def normali(alto, forza, gira=True):
    """Normali OpenGL da un'altezza in pixel."""
    r = np.roll if gira else lambda m, n, a: np.concatenate([np.take(m, [0] if n > 0 else [-1], a)] + [np.delete(m, -1 if n > 0 else 0, a)][:1], a) if n > 0 \
        else np.concatenate([np.delete(m, 0, a), np.take(m, [-1], a)], a)
    gx = (r(alto, 1, 1) - r(alto, -1, 1)) * 0.5 * forza
    gy = (r(alto, -1, 0) - r(alto, 1, 0)) * 0.5 * forza
    l = np.sqrt(gx * gx + gy * gy + 1)
    return np.stack([gx / l, gy / l, 1 / l], -1) * 0.5 + 0.5


def salva(nome, dati):
    foto = Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8))
    foto.save(f"{A}/{nome}.webp", quality=93, method=4, exact=True)
    print(nome, foto.size, flush=True)


def celle(seme, quante, lato):
    """Per ogni pixel: cella più vicina, distanza dal centro e dal bordo della cella. Si ripete."""
    p = np.random.default_rng(seme).random((quante, 2)) * lato
    for _ in range(2):  # un paio di passi di rilassamento: celle vive ma non pigiate
        d, i = cKDTree(p, boxsize=lato).query(p, k=4)
        v = p[:, None] - p[i[:, 1:]]
        v -= np.round(v / lato) * lato
        p = (p + (v / np.maximum(d[:, 1:, None], 1e-3)).mean(1) * lato / math.sqrt(quante) * 0.18) % lato
    r, c = np.mgrid[0:lato, 0:lato].astype(np.float32)
    d, i = cKDTree(p, boxsize=lato).query(np.stack([r.ravel(), c.ravel()], 1) % lato, k=2, workers=-1)
    return p, i[:, 0].reshape(lato, lato), d[:, 0].reshape(lato, lato).astype(np.float32), (d[:, 1] - d[:, 0]).reshape(lato, lato).astype(np.float32)


def balani():
    """Balani comuni: coni a sei piastre da 4 a 13 mm, pigiati a gruppi. Una ripetizione = 0,5 m."""
    lato, mm = 2048, 2048 / 500
    caso = np.random.default_rng(3)
    folto = rumore(4, 7)
    alto = np.zeros((lato, lato), np.float32)
    colore = np.zeros((lato, lato, 3), np.float32) + np.array([0.30, 0.28, 0.24], np.float32)
    ordine = np.zeros((lato, lato), np.float32)
    presi, raggi = [], []
    griglia = {}
    for _ in range(120000):
        r = mm * (1.9 + 4.4 * caso.random() ** 1.9)
        y, x = caso.random(2) * lato
        if caso.random() > 0.16 + 0.84 * folto[int(y), int(x)] ** 1.2:
            continue
        cella = 28
        cy, cx, n = int(y // cella), int(x // cella), lato // cella + 1
        vicini = [k for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for k in griglia.get(((cy + a) % n, (cx + b) % n), ())]
        if any((dx * dx + dy * dy) < ((r + raggi[k]) * 0.80) ** 2 for k in vicini
               for dy, dx in [((y - presi[k][0] + lato / 2) % lato - lato / 2, (x - presi[k][1] + lato / 2) % lato - lato / 2)]):
            continue
        griglia.setdefault((cy, cx), []).append(len(presi))
        presi.append((y, x)), raggi.append(r)
    for (y, x), r in zip(presi, raggi):
        m = int(r * 1.35) + 2
        yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
        a, giro = caso.uniform(0.82, 1.18), caso.uniform(0, math.pi)
        u, v = (xx * math.cos(giro) + yy * math.sin(giro)) * a, (-xx * math.sin(giro) + yy * math.cos(giro)) / a
        ang = np.arctan2(v, u)
        f1, f2 = caso.uniform(0, 6.28, 2)
        # sei piastre: il bordo di ognuna sta un po' sopra la vicina, con costole larghe e irregolari
        sesto = (ang - f2) / (math.pi / 3)
        pi = np.floor(sesto); den = sesto - pi
        alza = np.random.default_rng(int(caso.integers(1 << 30))).uniform(-1, 1, 14)
        costola = np.abs(np.sin((sesto + 0.18 * np.sin(sesto * 2.3 + f1)) * math.pi * 1.5))
        orlo = 1 + 0.06 * alza[pi.astype(int) % 6] + 0.10 * costola + 0.05 * np.sin(ang * 2 + f1)
        d = np.hypot(u, v) / (r * orlo)
        bocca = 0.40 + 0.12 * caso.random()
        db = (np.abs(u) * 0.80 + np.abs(v) * 1.18) / r * 0.75 + np.hypot(u, v * 1.3) / r * 0.25  # rombo
        fianco = np.clip((1 - d) / (1 - bocca * 0.8), 0, 1) ** 0.62
        solco = np.exp(-(np.minimum(den, 1 - den) * d * r * 1.05 / 0.9) ** 2)
        dentro = sfuma(db, bocca * 1.05, bocca * 0.88)
        fessura = np.exp(-(v / (r * 0.045 + 0.35)) ** 2)
        placche = 0.38 + 0.20 * np.clip(1 - np.abs(v) / (r * bocca), 0, 1) - 0.22 * fessura
        h = (fianco * (1 + 0.10 * alza[(pi.astype(int) % 6) + 7]) + 0.10 * costola * (1 - d) - 0.16 * solco * (d > 0.2)) * (1 - dentro) + placche * dentro
        h *= r * caso.uniform(0.75, 1.15)
        base = np.array([0.66, 0.635, 0.565]) * caso.uniform(0.80, 1.12)
        c = base * ((0.60 + 0.40 * np.clip(fianco * 1.3, 0, 1)) * (0.86 + 0.14 * costola) - 0.30 * solco * (d < 1))[..., None]
        labbro = np.exp(-((db - bocca) / 0.07) ** 2)
        interno = np.array([0.42, 0.40, 0.35]) * (0.45 + 0.75 * np.clip(np.abs(v) / (r * bocca), 0, 1))[..., None] * (1 - 0.8 * fessura)[..., None]
        c = c * (1 - dentro[..., None]) + interno * dentro[..., None]
        c = c * (1 - 0.45 * labbro * dentro)[..., None]
        ii = np.ix_(np.arange(int(y) - m, int(y) + m + 1) % lato, np.arange(int(x) - m, int(x) + m + 1) % lato)
        su = (d < 1) & (h > alto[ii])
        q = alto[ii]; q[su] = h[su]; alto[ii] = q
        q = colore[ii]; q[su] = c[su]; colore[ii] = q
        q = ordine[ii]; q[su] = 0.25 + 0.75 * caso.random() ** 0.8; ordine[ii] = q
    print(len(presi), "balani, coperto", round(float((ordine > 0).mean()), 2))
    g = rumore(9, 300, 1.0)
    colore *= (0.84 + 0.32 * g)[..., None]
    # sotto l'alfa zero resta il colore vicino: niente aloni scuri nelle mipmap
    pieno = (ordine > 0).astype(np.float32)
    s = gaussian_filter(pieno, 6, mode="wrap")[..., None] + 1e-4
    vicino = np.stack([gaussian_filter(colore[..., k] * pieno, 6, mode="wrap") for k in range(3)], -1) / s
    colore = np.where(pieno[..., None] > 0, colore, vicino)
    salva("balani_colore", np.dstack([colore, ordine]))
    n = normali(gaussian_filter(alto + g * 0.8, 0.6, mode="wrap"), 0.85)
    ombra = np.clip(1 - 0.10 * (gaussian_filter(alto, 7, mode="wrap") - alto), 0.25, 1)
    salva("balani_normali", np.dstack([n[..., :2], ombra, np.ones_like(ombra)])[..., :3])  # z si ricava, qui c'è l'ombra


def licheni():
    """Rosette di lichene giallo e grigio dal bordo lobato e dal centro increspato. Una ripetizione = 1 m."""
    lato = 2048
    caso = np.random.default_rng(12)
    yy, xx = np.mgrid[0:lato, 0:lato].astype(np.float32)
    n1, n2, n3 = rumore(14, 60, 1.5) - 0.5, rumore(15, 150, 1.4) - 0.5, rumore(17, 330, 1.2) - 0.5
    grande = rumore(18, 14, 1.6) - 0.5
    ordine, quota = np.zeros((lato, lato), np.float32), np.zeros((lato, lato), np.float32)
    colore = np.zeros((lato, lato, 3), np.float32)
    crespo = np.abs(n2 + 0.6 * n3)  # creste sottili fra i lobi
    crespo = 1 - np.clip(crespo * 3.2, 0, 1)
    for k in range(150):
        cy, cx = caso.random(2) * lato
        R = lato * (0.007 + 0.050 * caso.random() ** 2.1)
        m = int(R * 1.5) + 4
        iy, ix = np.arange(int(cy) - m, int(cy) + m) % lato, np.arange(int(cx) - m, int(cx) + m) % lato
        z = np.ix_(iy, ix)
        dy, dx = np.mgrid[-m:m, -m:m].astype(np.float32)
        r = np.hypot(dx, dy)
        giallo = caso.random() < 0.40
        campo = 1 - r / R + grande[z] * 0.9 + n1[z] * 0.42 + n2[z] * (0.42 if giallo else 0.30) * min(60 / R + 0.35, 1)
        if R > 40 and caso.random() < 0.6:  # le rosette vecchie si aprono al centro
            campo = np.minimum(campo, (r / R - caso.uniform(0.15, 0.4)) * 2.2 + n1[z] * 1.5 + n2[z])
        su = campo > 0
        orlo = np.exp(-campo / 0.16) * su
        h = su * (3.0 + 3.0 * orlo + 5.0 * (1 - crespo[z]) + 3 * n3[z])
        if giallo:
            c = np.array([0.52, 0.315, 0.030]) + orlo[..., None] * np.array([0.16, 0.13, 0.03])
        else:
            c = np.array([0.33, 0.335, 0.295]) + orlo[..., None] * np.array([0.17, 0.17, 0.155])
        c = c * (0.50 + 0.50 * (1 - crespo[z]) + 0.30 * (n1[z] + 0.5) + 0.25 * n3[z])[..., None]
        q = ordine[z]; q[su] = 0.2 + 0.8 * caso.random(); ordine[z] = q
        q = quota[z]; q[su] = h[su]; quota[z] = q
        q = colore[z]; q[su] = c[su]; colore[z] = q
    su = (ordine > 0).astype(np.float32)
    media = np.stack([gaussian_filter(colore[..., k] * su, 8, mode="wrap") for k in range(3)], -1) / (gaussian_filter(su, 8, mode="wrap")[..., None] + 1e-4)
    colore = np.where(su[..., None] > 0, colore, np.clip(media, 0, 1))
    salva("licheni_colore", np.dstack([colore, ordine]))
    alto = gaussian_filter(quota, 0.7, mode="wrap")
    n = normali(alto, 0.42)
    salva("licheni_normali", np.dstack([n[..., :2], np.clip(1 - 0.10 * (gaussian_filter(alto, 5, mode="wrap") - alto), 0.3, 1)]))


def macchie():
    """Quattro rumori in un foglio solo: grande, medio, fine, crosta screpolata del lichene nero."""
    lato = 1024
    _, _, _, bordo = celle(21, 9000, lato)
    crosta = sfuma(bordo, 0.0, 3.2) * (0.7 + 0.3 * rumore(22, 200, 1.0, lato))
    salva("macchie", np.dstack([rumore(23, 3, 2.0, lato), rumore(24, 12, 1.7, lato), rumore(25, 60, 1.5, lato), crosta]))


def rumore_libero(seme, scala, alto, largo, ripido=1.5):
    return rumore(seme, scala, ripido, max(alto, largo))[:alto, :largo]


class Fronda:
    """Una fronda intera come campo di distanze: i rami si fondono alle biforcazioni, niente giunti a salsicciotto."""

    def __init__(self, box):
        self.box = box
        l, a = box[2] - box[0], box[3] - box[1]
        self.yy, self.xx = np.mgrid[0:a, 0:l].astype(np.float32)
        self.fuori = np.full((a, l), 99.0, np.float32)      # distanza dal bordo, in pixel (negativa = dentro)
        self.s = np.full((a, l), 9.0, np.float32)           # 0 sulla costa, 1 sul bordo
        self.r = np.ones((a, l), np.float32)
        self.t = np.zeros((a, l), np.float32)               # 0 alla radice, 1 in punta
        self.quota = np.zeros((a, l), np.float32)
        self.gonfio = np.zeros((a, l), np.float32)

    def ramo(self, punti, raggi, t0, t1):
        for i in range(len(punti) - 1):
            a, b, ra, rb = punti[i], punti[i + 1], raggi[i], raggi[i + 1]
            m = max(ra, rb) * 2 + 8
            x0, x1 = max(int(min(a[0], b[0]) - m), 0), min(int(max(a[0], b[0]) + m), self.xx.shape[1])
            y0, y1 = max(int(min(a[1], b[1]) - m), 0), min(int(max(a[1], b[1]) + m), self.xx.shape[0])
            if x1 <= x0 or y1 <= y0:
                continue
            z = np.s_[y0:y1, x0:x1]
            ab = b - a
            u = np.clip(((self.xx[z] - a[0]) * ab[0] + (self.yy[z] - a[1]) * ab[1]) / max(ab @ ab, 1e-6), 0, 1)
            r = ra + (rb - ra) * u
            d = np.hypot(self.xx[z] - a[0] - u * ab[0], self.yy[z] - a[1] - u * ab[1])
            f = d - r
            k = 5.0  # unione morbida: l'ascella della biforcazione è tonda
            h = np.clip(0.5 + 0.5 * (self.fuori[z] - f) / k, 0, 1)
            self.fuori[z] = self.fuori[z] * (1 - h) + f * h - k * h * (1 - h)
            meglio = d / r < self.s[z]
            q = self.s[z]; q[meglio] = (d / r)[meglio]; self.s[z] = q
            q = self.r[z]; q[meglio] = np.broadcast_to(r, d.shape)[meglio]; self.r[z] = q
            q = self.t[z]; q[meglio] = (t0 + (t1 - t0) * (i + u) / (len(punti) - 1))[meglio]; self.t[z] = q

    def bolla(self, c, r, lungo=1.0, verso=(0, 1), alta=0.8):
        m = int(r * 1.6 * lungo) + 3
        x0, x1, y0, y1 = max(int(c[0]) - m, 0), int(c[0]) + m, max(int(c[1]) - m, 0), int(c[1]) + m
        z = np.s_[y0:y1, x0:x1]
        dx, dy = self.xx[z] - c[0], self.yy[z] - c[1]
        u, v = dx * verso[0] + dy * verso[1], -dx * verso[1] + dy * verso[0]
        d = np.hypot(u / lungo, v) / r
        g = np.sqrt(np.clip(1 - d * d, 0, 1))
        self.quota[z] = np.maximum(self.quota[z], g * r * alta)
        self.gonfio[z] = np.maximum(self.gonfio[z], sfuma(1 - d, 0, 0.25))
        self.fuori[z] = np.minimum(self.fuori[z], (d - 1) * r)


def curva(p, dp, q, dq, n):
    """Tratto liscio da p a q con le direzioni date."""
    t = np.linspace(0, 1, n + 1)[:, None]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * dp + (-2 * t ** 3 + 3 * t ** 2) * q + (t ** 3 - t ** 2) * dq


def biforca(F, r, radice, larghi, alto, livelli, bolle=0.0, gonfie=0.0, onda=0.10, ventaglio=0.0, primo=0.75, corti=0.16):
    """Biforcazioni successive; a ogni ramo tocca una fetta di foglio, così non si incrociano mai."""
    l = F.xx.shape[1]
    quote = np.r_[0, np.cumsum(np.r_[primo, np.linspace(1.15, 0.9, livelli)])]
    quote = quote / quote[-1]
    coda = [(np.array(radice, float), np.array([0.0, 1.0]), 0, 14.0, l - 14.0, larghi[0] * 0.42)]
    while coda:
        p, verso, k, x0, x1, r0 = coda.pop(0)
        corto = k >= 2 and r.random() < corti
        punta = k == livelli or corto
        y = alto * min(quote[k + 1] * r.uniform(0.94, 1.05), 0.985)
        if corto:
            y = p[1] + (y - p[1]) * r.uniform(0.6, 0.95)
        meta = (x0 + x1) / 2 + r.uniform(-0.10, 0.10) * (x1 - x0)
        if ventaglio:  # le punte ai lati si fermano prima: bordo tondo
            y = min(y, alto * (1 - ventaglio * (abs(meta - l / 2) / (l / 2)) ** 2.2))
        q = np.array([meta, max(y, p[1] + 18)])
        L = np.hypot(*(q - p))
        fine = np.array([(meta - p[0]) / L * 0.45 + r.normal(0, 0.10), 1.0]); fine /= np.hypot(*fine)
        n = max(int(L / 13), 5)
        punti = curva(p, verso * L * 0.9, q, fine * L * 0.9, n)
        t = np.linspace(0, 1, n + 1)
        r1 = min(larghi[min(k, len(larghi) - 1)] * r.uniform(0.85, 1.15), (x1 - x0) * 0.40)
        raggi = r0 + (r1 - r0) * sfuma(t, 0, 0.55)
        raggi = raggi * (1 + onda * np.sin(t * L * 0.045 + r.uniform(0, 6)) + onda * 0.6 * np.sin(t * L * 0.11 + r.uniform(0, 6)))
        if punta:
            raggi = raggi * np.interp(t, [0, 0.6, 0.88, 1], [1, 1.12, 0.92, 0.55])
        F.ramo(punti, raggi, quote[k], quote[k + 1])
        if bolle and k >= 1:
            for t0 in np.arange(0.22, 0.86, 0.17):
                if r.random() < bolle:
                    i = int(t0 * n); d = punti[i + 1] - punti[i]; d = d / np.hypot(*d); no = np.array([-d[1], d[0]])
                    rb = raggi[i] * r.uniform(0.40, 0.54)
                    for segno in ((-1, 1) if r.random() < 0.75 else (1,)):
                        F.bolla(punti[i] + no * segno * raggi[i] * 0.55, rb, 1.18, d)
        if punta:
            if r.random() < gonfie:  # ricettacoli: due corna gonfie e granulose
                for segno in (-1, 1):
                    v = np.array([segno * 0.42, 0.9])
                    F.bolla(q + v * r1 * 0.75, r1 * 0.55, 1.7, v / np.hypot(*v), 0.7)
            continue
        taglio = x0 + (x1 - x0) * r.uniform(0.40, 0.60)
        for a, b in ((x0, taglio), (taglio, x1)):
            d = np.array([np.sign((a + b) / 2 - meta) * 0.42, 0.9])
            coda.append((q.copy(), d / np.hypot(*d), k + 1, a, b, raggi[-1] * 0.72))


def alghe():
    """Otto fronde di fuco, quattro ciuffi di ulva, tre ventagli di alga rossa. Foglio 4096 x 2048, 0,3 mm per pixel."""
    L, H = 4096, 2048
    colore, alfa = np.zeros((H, L, 3), np.float32), np.zeros((H, L), np.float32)
    quota, passa = np.zeros((H, L), np.float32), np.zeros((H, L), np.float32)
    fine, media, larga = rumore(32, 420, 1.1, L)[:H], rumore(33, 90, 1.4, L)[:H], rumore(34, 16, 1.7, L)[:H]
    lunga = gaussian_filter(np.random.default_rng(35).standard_normal((H, L)).astype(np.float32), (26, 1.3))  # venature lungo la fronda
    lunga /= lunga.std() * 4

    def posa(F, dipingi, scura=0.55):
        x0, y0, x1, y1 = F.box
        z = np.s_[y0:y1, x0:x1]
        cop = np.clip(0.5 - F.fuori, 0, 1)
        c, h, p = dipingi(F, fine[z], media[z], larga[z], lunga[z])
        ombra = 1 - scura * np.clip(1 - F.fuori / 12, 0, 1) * (cop < 1)  # la lamina sotto si scurisce accanto a quella sopra
        q = cop[..., None]
        colore[z] = colore[z] * ombra[..., None] * (1 - q) + c * q
        quota[z] = np.where(cop > 0.5, quota[z] * 0.35 + h, quota[z])
        passa[z] = passa[z] * (1 - cop) + p * cop
        alfa[z] = np.maximum(alfa[z], cop)

    def fuco(F, fi, me, la, lu):
        """Lamina piatta con la nervatura in mezzo, vescichette a coppie, punte ambra."""
        s = np.clip(F.s, 0, 1)
        costa = np.exp(-(s * F.r / 5.5) ** 2) * np.clip(1.2 - F.t, 0.25, 1)
        punta = sfuma(F.t + (la - 0.5) * 0.16 + (me - 0.5) * 0.08, 0.55, 1.15)
        orlo = sfuma(s, 0.75, 1.0)
        m = np.clip(0.60 * punta + 0.22 * orlo * (0.2 + punta) - 0.20 * costa, 0, 1)[..., None]
        c = np.array([0.0175, 0.0150, 0.0060]) * (1 - m) + np.array([0.046, 0.030, 0.0075]) * m
        g = F.gonfio[..., None]
        c = c * (1 - g * 0.6) + np.array([0.070, 0.056, 0.022]) * g * 0.6
        c = c * ((0.86 + 0.20 * me + 0.22 * la + 0.16 * lu) * (1 - 0.35 * np.exp(-(s * F.r / 3.2) ** 2)))[..., None]
        c = c + (fi > 0.972)[..., None] * (1 - g) * 0.022  # criptostomi: puntini chiari sulla lamina
        h = 5 * np.sqrt(np.clip(1 - s ** 6, 0, 1)) + 7.5 * costa + F.quota + 5.0 * (me - 0.5) + 0.8 * lu
        return c, h, np.clip(0.34 - 0.30 * costa - 0.15 * g[..., 0], 0, 1)

    def rossa(F, fi, me, la, lu):
        s = np.clip(F.s, 0, 1)
        m = np.clip(F.t * 0.9 + 0.40 * sfuma(s, 0.6, 1) - 0.30 + (la - 0.5) * 0.6, 0, 1)[..., None]
        c = np.array([0.038, 0.0075, 0.0135]) * (1 - m) + np.array([0.108, 0.019, 0.026]) * m
        h = 5 * np.sqrt(np.clip(1 - s ** 6, 0, 1)) + 6 * (me - 0.5) + 0.6 * lu
        return c * (0.80 + 0.25 * me + 0.25 * la + 0.12 * lu)[..., None], h, 0.62 * np.ones_like(s)

    def ulva(tinta):
        def dipingi(F, fi, me, la, lu):
            """Lamina di due cellule: niente nervature, solo pieghe larghe e lisce; dove e' doppia il verde si fa piu' scuro."""
            s = np.clip(F.s, 0, 1)
            piega = np.sin(F.yy * 0.021 + 8 * la + 2.2 * s * np.sign(F.xx - 188)) * sfuma(s, 0.05, 0.8)
            doppia = alfa[F.box[1]:F.box[3], F.box[0]:F.box[2]]
            c = tinta * (0.86 + 0.20 * la + 0.12 * piega + 0.16 * sfuma(s, 0.86, 1.0))[..., None] * (1 - 0.30 * doppia)[..., None]
            return c, 9.0 * piega + 10 * (la - 0.5), np.clip(0.95 - 0.35 * doppia, 0, 1)
        return dipingi

    for i in range(8):
        r = np.random.default_rng(40 + i)
        x0, y0 = (i % 4) * 640, (i // 4) * 1024
        for sopra in range(2):  # due rami dallo stesso piede, uno sull'altro
            F = Fronda((x0 + 5, y0, x0 + 635, y0 + 1020))
            biforca(F, r, (315 + r.normal(0, 8), 3), [24, 24, 26, 25, 23, 20], 1006 * (0.985, 0.78)[sopra], 4 - (sopra and i % 2),
                    (0.42, 0.30, 0.20, 0.50, 0.36, 0.12, 0.46, 0.28)[i], (0.5, 0.2, 0.7, 0.0, 0.8, 0.4, 0.3, 0.6)[i], onda=0.045, ventaglio=0.12, primo=0.45, corti=0.22)
            posa(F, fuco)
    for i in range(4):
        r = np.random.default_rng(60 + i)
        x0, y0 = 2562 + (i % 2) * 384, (i // 2) * 1024
        for k in range(3):  # tre lamine larghe, dalla piu' lunga dietro alla piu' corta davanti
            F = Fronda((x0 + 4, y0, x0 + 380, y0 + 1020))
            q = np.array([188 + r.normal(0, 26), 3.0]); a = r.normal(0, 0.10); meta = 110 + 156 * ((k * 0.618 + r.uniform(0, 0.2)) % 1)
            lung = 1010 * np.clip(1.02 - 0.20 * k + r.normal(0, 0.05), 0.35, 0.985); n = 40; punti = [q.copy()]
            for j in range(n):
                a = a * 0.86 + r.normal(0, 0.11) + (meta - q[0]) / 376 * 0.16
                q = q + np.array([math.sin(a), math.cos(a)]) * lung / n
                q[0] = np.clip(q[0], 100, 276); q[1] = min(q[1], 1000); punti.append(q.copy())
            t = np.linspace(0, 1, n + 1)
            mosso = np.interp(t * n, np.arange(0, n + 1, 2), r.normal(0, 1, n // 2 + 1))
            raggi = np.minimum(r.uniform(74, 104) * np.interp(t, [0, 0.10, 0.35, 0.8, 1], [0.12, 0.5, 1, 1.05, 0.7]) * (1 + 0.20 * mosso), np.minimum(np.array(punti)[:, 0], 376 - np.array(punti)[:, 0]) - 6)
            F.ramo(np.array(punti), np.maximum(raggi, 5), 0, 1)
            z = np.s_[y0:y0 + 1020, x0 + 4:x0 + 380]
            orlo = 6 * np.sin(F.yy * 0.060 + 7 * larga[z] + 0.02 * F.xx) * (0.3 + larga[z]) + 20 * (media[z] - 0.5) + 60 * (larga[z] - 0.5)
            F.fuori = F.fuori + orlo * sfuma(F.s, 0.5, 1.0)  # orlo arricciato e strappato qua e la'
            posa(F, ulva(np.array([0.034, 0.074, 0.009]) * r.uniform(0.75, 1.2) + np.array([0.022, 0.010, 0]) * r.random()), 0.12)
    for i in range(3):
        r = np.random.default_rng(70 + i)
        for sopra in range(2):
            F = Fronda((3338, i * 682 + 2, 4092, i * 682 + 678))
            biforca(F, r, (377 + r.normal(0, 12), 4), [17, 24, 31, 34, 31], 668 * (1, 0.72)[sopra], 4 - sopra, onda=0.10,
                    ventaglio=0.46, primo=0.30, corti=0.28)
            posa(F, rossa)

    pieno = (alfa > 0.5).astype(np.float32)
    c = colore.copy()
    for passo in (3, 12, 48):  # il colore sborda oltre il ritaglio: da lontano i bordi non diventano neri
        s = gaussian_filter(pieno, passo)[..., None]
        vicino = np.stack([gaussian_filter(c[..., k] * pieno, passo) for k in range(3)], -1) / np.maximum(s, 1e-4)
        vuoto = (pieno < 0.5) & (s[..., 0] > 0.004)
        c[vuoto] = vicino[vuoto]; pieno = np.maximum(pieno, vuoto)
    salva("alghe_colore", np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), alfa]))
    n = normali(gaussian_filter(quota, (2.6, 1.2)), 0.42)  # più liscio per il lungo: niente gradini fra un tratto e l'altro
    salva("alghe_normali", np.dstack([n[..., :2], passa]))


if __name__ == "__main__":
    A = sys.argv[1]
    for f in [globals()[n] for n in sys.argv[2:]] or [balani, licheni, macchie, alghe]:
        f()
