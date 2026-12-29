"""I tre alberi pieni del porto: corbezzolo, leccio e Hawserwood (l'albero gomena), tre livelli ciascuno.

    python3 alberi_porto.py FOGLIO_COLORE.webp USCITA.glb

Il legno e' una pelle sola: tronco, radici e rami grossi si fondono in un campo di distanze e poi si riducono; le UV si
calcolano dopo, dal ramo piu' vicino, cosi' la fibra segue ogni ramo. Le chiome sono nuvole coperte di mazzetti: ogni carta e'
tagliata sul contorno del suo disegno (poco vuoto da disegnare) e bombata. Ogni albero nasce nell'origine, cielo in z, e il
vento soffia verso +x.

Vertici delle foglie: rosso = meta' del tono, verde = quanto le muove il vento, blu = eta' (nell'Hawserwood: a quanto vento la
foglia si gira e mostra il rame), alfa = luce che arriva. Vertici del legno: colore che moltiplica la corteccia (ombra dei solchi).
"""
import math
import multiprocessing
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

from foglie_alberi import ALTO, LARGO, PEZZI

SU = np.array([0.0, 0, 1])
FITTO = 0.015  # passo dei campioni lungo un ramo (m)
CUBO = 0.024  # lato delle celle del campo di distanze (m)
FINO_A = 0.032  # sotto questo raggio un ramo e' un tubo e non entra nel campo


def norma(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Ramo:
    """Una curva liscia per i punti dati, con il raggio e un riferimento che non si avvita."""

    def __init__(self, punti, raggi, giri=None):
        punti = np.asarray(punti, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(punti, axis=0), axis=1))]
        n = max(int(s[-1] / FITTO), 6)
        u = np.linspace(0, s[-1], n)
        self.p = CubicSpline(s, punti)(u) if len(punti) > 2 else np.array([np.interp(u, s, punti[:, k]) for k in range(3)]).T
        self.r = np.interp(u, np.linspace(0, s[-1], len(raggi)), raggi)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.t = norma(np.gradient(self.p, axis=0))
        lato = norma(np.cross(self.t[0], [0.31, 0.95, 0.05]))
        self.a = np.zeros_like(self.p)
        for i, t in enumerate(self.t):
            lato = lato - t * (lato @ t)
            lato /= np.linalg.norm(lato)
            self.a[i] = lato
        self.b = np.cross(self.t, self.a)
        self.giri = giri or max(round(2 * math.pi * self.r.mean() / 0.9), 1)


class Albero:
    def __init__(self, nome, seme, foglie, corteccia, morbido):
        self.nome, self.r = nome, np.random.default_rng(seme)
        self.foglie, self.corteccia, self.morbido = foglie, corteccia, morbido
        self.rami, self.nuvole, self.liv = [], [], []

    # ---- legno

    def attacca(self, meta, arriva, sale=0.25, dal=0):
        """Un ramo nuovo dal punto migliore di quelli che ci sono fino a `meta`, che ci arriva nel verso `arriva`."""
        meta, scelto = np.asarray(meta, float), None
        for ramo in self.rami[dal:]:
            v = meta - ramo.p
            d = np.linalg.norm(v, axis=1)
            costo = d * (1.35 - 0.55 * (norma(v) * ramo.t).sum(1)) + 0.5 * (1 - ramo.s / ramo.s[-1]) + 3.0 * (ramo.p[:, 2] < self.primo)
            i = int(costo.argmin())
            if scelto is None or costo[i] < scelto[0]:
                scelto = (costo[i], ramo, i, d[i])
        _, ramo, i, d = scelto
        p0, t0 = ramo.p[i], ramo.t[i]
        v = norma(meta - p0)
        p1 = p0 + norma(t0 * 0.55 + v + SU * sale * 0.3) * d * 0.36
        p2 = meta - norma(np.asarray(arriva) + v * 0.8 + SU * sale) * d * 0.30
        u = np.linspace(0, 1, 7)[:, None]
        c = (1 - u) ** 3 * p0 + 3 * u * (1 - u) ** 2 * p1 + 3 * u * u * (1 - u) * p2 + u ** 3 * meta
        c[1:-1] += self.r.normal(0, 0.028, (5, 3)) * min(d, 1.5)
        base = min(ramo.r[i] * 0.72, 0.018 + 0.030 * d)
        self.rami.append(Ramo(c, [base, base * 0.72, base * 0.45, 0.009]))

    def campo(self):
        grossi = [q for q in self.rami if q.r[0] > 0.045 or q.r.max() > 0.06]
        tagli = []
        for q in grossi:
            fine = np.nonzero(q.r > FINO_A)[0]
            tagli.append(slice(0, fine[-1] + 1))
        tutti = np.vstack([q.p[t] for q, t in zip(grossi, tagli)])
        lo, hi = tutti.min(0) - 0.7, tutti.max(0) + 0.7
        forma = np.ceil((hi - lo) / CUBO).astype(int)
        D = np.full(forma, 0.5, np.float32)
        for q, t in zip(grossi, tagli):
            for k in range(0, t.stop, 40):  # a tratti: ognuno tocca solo le celle vicine
                z = slice(max(k - 1, 0), min(k + 41, t.stop))
                P, R = q.p[z], q.r[z]
                m = R.max() + 0.20
                a = np.maximum(((P.min(0) - m - lo) / CUBO).astype(int), 0)
                b = np.minimum(((P.max(0) + m - lo) / CUBO).astype(int) + 2, forma)
                g = np.stack(np.meshgrid(*[np.arange(a[i], b[i]) * CUBO + lo[i] for i in range(3)], indexing="ij"), -1)
                d, j = cKDTree(P).query(g.reshape(-1, 3), distance_upper_bound=m * 1.8)
                j = np.minimum(j, len(P) - 1)
                nuovo = np.where(np.isfinite(d), d - R[j], 0.5).reshape(g.shape[:3]).astype(np.float32)
                q.__dict__.setdefault("pezzi", []).append((a, b, nuovo))
        for q in grossi:  # prima ogni ramo intero, poi l'unione morbida: le giunzioni si gonfiano, i tratti no
            a = np.min([x[0] for x in q.pezzi], 0)
            b = np.max([x[1] for x in q.pezzi], 0)
            E = np.full(b - a, 0.5, np.float32)
            for x, y, n in q.pezzi:
                z = tuple(slice(x[i] - a[i], y[i] - a[i]) for i in range(3))
                E[z] = np.minimum(E[z], n)
            z = tuple(slice(a[i], b[i]) for i in range(3))
            k = self.morbido * min(max(q.r.max(), 0.05) / 0.2, 1.4)
            h = np.clip(0.5 + 0.5 * (D[z] - E) / k, 0, 1)
            D[z] = D[z] * (1 - h) + E * h - k * h * (1 - h)
            del q.pezzi
        return D, lo, grossi

    def legno(self):
        D, lo, grossi = self.campo()
        v, f, _, _ = marching_cubes(D, 0.0)
        self.D, self.lo, self.grossi = D, lo, grossi
        return v * CUBO + lo, f

    def nel_campo(self, p):
        return map_coordinates(self.D, ((p - self.lo) / CUBO).T, order=1, mode="nearest")

    def veste_legno(self, v, f):
        """Normali, ombra dei solchi e UV di una pelle gia' ridotta. Torna triangoli con vertici propri per ogni ramo."""
        e = 0.02
        n = norma(np.stack([self.nel_campo(v + e * d) - self.nel_campo(v - e * d) for d in np.eye(3)], 1))
        ombra = np.clip(sum(np.clip(self.nel_campo(v + n * h) / h, 0, 1) for h in (0.05, 0.12, 0.25)) / 3, 0, 1)
        c = v[f].mean(1)
        costo = np.stack([(lambda d, j, q: d - q.r[j])(*cKDTree(q.p).query(c), q) for q in self.grossi], 1)
        di = costo.argmin(1)
        vv, nn, cc, uv, ff = [], [], [], [], []
        base = 0
        for k, q in enumerate(self.grossi):
            T = f[di == k]
            if not len(T):
                continue
            w = T.ravel()
            _, j = cKDTree(q.p).query(v[w])
            o = v[w] - q.p[j]
            u = np.arctan2((o * q.b[j]).sum(1), (o * q.a[j]).sum(1)) / (2 * math.pi)
            u = u.reshape(-1, 3)
            u = np.where(u - u[:, :1] > 0.5, u - 1, np.where(u - u[:, :1] < -0.5, u + 1, u)).ravel()
            alto = q.s[j] + (o * q.t[j]).sum(1)
            tutto = np.c_[v[w], np.round(u, 4) * q.giri + k * 0.37, alto / 0.9 + k * 0.21, w]
            unici, inv = np.unique(np.round(tutto, 5), axis=0, return_inverse=True)
            vi = unici[:, 5].astype(int)
            vv.append(v[vi]); nn.append(n[vi]); uv.append(unici[:, 3:5]); cc.append(self.tinta(v[vi], n[vi], ombra[vi]))
            ff.append(inv.reshape(-1, 3) + base)
            base += len(unici)
        return [np.vstack(x) for x in (vv, nn, cc, uv, ff)]

    def tinta(self, p, n, ombra):
        c = np.ones((len(p), 4)) * (0.30 + 0.70 * ombra)[:, None]
        umido = np.clip(1 - p[:, 2] / 0.5, 0, 1) * 0.35  # al piede il legno e' scuro e un po' verde
        c[:, :3] *= 1 - umido[:, None] * np.array([0.9, 0.62, 1.0])
        if self.nome == "gomena":  # la faccia al vento e' consumata e schiarita dal sale
            sale = np.clip(-n[:, 0] - 0.1, 0, 1) * ombra
            c[:, :3] *= (0.35 + 0.65 * np.clip(ombra * 1.25 - 0.25, 0, 1))[:, None]  # sporco e umido restano fra i trefoli
            c[:, :3] = c[:, :3] * (1 - 0.10 * (1 - sale[:, None])) * (1 + 0.10 * sale[:, None])
        sporco = np.clip(1 - p[:, 2] / 0.17, 0, 1)[:, None]  # dove tocca, la terra sale sul legno
        c[:, :3] *= 1 - sporco * np.array([0.42, 0.52, 0.62])
        c[:, 3] = 1
        return np.clip(c, 0, 1)

    def tubi(self, lati, passo, minimo):
        vv, nn, cc, uv, ff, base = [], [], [], [], [], 0
        for k, q in enumerate(self.rami):
            i0 = 0
            if any(q is g for g in self.grossi):
                fine = np.nonzero(q.r > FINO_A)[0][-1]
                i0 = max(fine - 6, 0)
            if q.r[i0] < minimo or i0 > len(q.p) - 4:
                continue
            m = max(int(np.ceil((q.s[-1] - q.s[i0]) / passo)), 1) + 1
            I = np.linspace(i0, len(q.p) - 1, m).astype(int)
            a = np.arange(lati + 1) / lati * 2 * math.pi
            n = q.a[I][:, None] * np.cos(a)[None, :, None] + q.b[I][:, None] * np.sin(a)[None, :, None]
            v = q.p[I][:, None] + n * q.r[I][:, None, None]
            t = np.stack(np.broadcast_arrays(a[None] / (2 * math.pi), (q.s[I] / 0.9)[:, None]), -1)
            g = np.arange(m - 1)[:, None] * (lati + 1) + np.arange(lati)[None] + base
            g = g.ravel()
            ff.append(np.vstack([np.c_[g, g + 1, g + lati + 2], np.c_[g, g + lati + 2, g + lati + 1]]))
            vv.append(v.reshape(-1, 3)); nn.append(n.reshape(-1, 3)); uv.append(t.reshape(-1, 2))
            c = np.full((m * (lati + 1), 4), 0.72); c[:, 3] = 1
            cc.append(c)
            base += m * (lati + 1)
        return [np.vstack(x) for x in (vv, nn, cc, uv, ff)]

    # ---- chioma

    def dentro(self, p, gonfia=1.0):
        """Quanto un punto sta dentro le nuvole: sotto 1 e' dentro."""
        C, R = np.array([n[0] for n in self.nuvole]), np.array([n[1] for n in self.nuvole])
        m = np.full(len(p), 9.0)
        for c, r in zip(C, R):
            m = np.minimum(m, np.linalg.norm((p - c) / (r * gonfia), axis=1))
        return m

    def luce(self, p, n):
        """Cielo che arriva a un punto: raggi verso l'alto e verso fuori, spenti dalle nuvole che attraversano."""
        somma, pesi = np.zeros(len(p)), 0
        for dir_, peso in ((SU, 2.0), ([0.7, 0, 0.7], 1), ([-0.7, 0, 0.7], 1), ([0, 0.7, 0.7], 1), ([0, -0.7, 0.7], 1), (None, 2.0)):
            v = n if dir_ is None else np.asarray(dir_)
            chiuso = sum((self.dentro(p + v * h, 0.92) < 1).astype(float) for h in (0.35, 0.7, 1.2, 1.9)) / 4
            somma += peso * (1 - chiuso)
            pesi += peso
        return somma / pesi

    def rametti(self, lato, centro):
        """I rametti che rompono il bordo: nascono sulla pelle delle nuvole, solo dove fuori c'e' aria, e puntano ognuno altrove."""
        r, P, N = self.r, [], []
        for c, R in self.nuvole:
            m = int(4 * math.pi * R.prod() ** (2 / 3) / (lato * 0.40) ** 2)
            d = norma(r.normal(0, 1, (m, 3)))
            p, n = c + d * R * r.uniform(0.90, 1.08, (m, 1)), norma(d / R)
            aria = self.dentro(p + n * 0.22, 0.98) > 1
            aria &= (n[:, 2] > -0.35) | (r.random(m) < 0.4)
            P.append(p[aria]); N.append(n[aria])
        P, N = np.vstack(P), np.vstack(N)
        verso = norma(norma(N * [1, 1, 0.75]) + r.normal(0, 0.34, P.shape) + SU * 0.22)
        fuori = norma(P - centro + SU * 0.6)
        m = len(P)
        return {"p": P, "v": verso, "n": norma(fuori * 0.6 + verso * 0.30 + r.normal(0, 0.20, P.shape)), "luce": self.luce(P, N),
                "largo": norma(np.cross(verso, r.normal(0, 1, P.shape))), "s": lato * r.uniform(0.48, 0.74, m), "ordine": r.permutation(m) / m,
                "tono": r.uniform(0.90, 1.14, m), "eta": r.random(m) if self.nome == "gomena" else r.uniform(0, 0.07, m)}

    def stendi(self, q, quota, cresce):
        """Un rametto e' un rettangolo piegato in punta: piede, gomito e cima, quattro triangoli."""
        s = q["ordine"] < quota
        p, v, l, n, g = q["p"][s], q["v"][s], q["largo"][s], q["n"][s], (q["s"][s] * cresce)[:, None]
        m, x, y, t = len(p), *PEZZI["ciuffo_" + self.nome]
        giu = norma(np.cross(v, l)) * g * 0.14
        file = [p + v * g * h - giu * h * h + l * g * k for h in (-0.10, 0.45, 0.90) for k in (-0.5, 0.5)]
        a = np.tile([[(x + 1 + (t - 2) * u) / LARGO, 1 - (y + 1 + (t - 2) * w) / ALTO] for w in (1, 0.45, 0) for u in (0, 1)], (m, 1))
        nm = np.stack([norma(n + l * k * 0.35) for _ in range(3) for k in (-1, 1)], 1).reshape(-1, 3)
        alto = np.clip(p[:, 2] / q["p"][:, 2].max(), 0, 1)
        c = np.stack([np.c_[q["tono"][s] * 0.5, np.minimum(0.25 + 0.6 * alto + h, 1), q["eta"][s], q["luce"][s] * z] for h, z in ((0, 0.75), (0.03, 0.95), (0.08, 1.0)) for _ in range(2)], 1)
        f = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4]])
        return np.stack(file, 1).reshape(-1, 3), nm, c.reshape(-1, 4), a, (np.arange(m)[:, None, None] * 6 + f).reshape(-1, 3)

    def carte(self, lato, copre, interne, tasselli, lontano, comba=0.0):
        """`lato` della carta in metri, `copre` strati di foglie sulla pelle di ogni nuvola."""
        if not CONTORNI:  # a chi semina serve solo il legno
            return
        r, P, N, S, quale, ordine, piedi = self.r, [], [], [], [], [], []
        centro = np.mean([n[0] for n in self.nuvole], 0)
        for c, R in self.nuvole:
            area = 4 * math.pi * ((R[0] * R[1]) ** 1.6 / 3 + (R[0] * R[2]) ** 1.6 / 3 + (R[1] * R[2]) ** 1.6 / 3) ** (1 / 1.6)
            m = max(int(area / (lato * lato * 0.62) * copre), 12)
            i = np.arange(m) + 0.5
            z, a = 1 - 2 * i / m, i * 2.399963 + r.uniform(0, 6.28)
            d = norma(np.c_[np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z] + r.normal(0, 0.10, (m, 3)))
            # la pelle della nuvola e' mossa, e quattro fronde su dieci stanno in piedi: il contorno e' fatto di foglie, non e' una palla
            mossa = 1 + 0.13 * np.sin(d @ r.normal(0, 3.4, 3) + r.uniform(0, 6)) + 0.09 * np.sin(d @ r.normal(0, 6, 3))
            in_piedi = r.random(m) < 0.45
            p = c + d * R * (mossa * np.where(in_piedi, r.uniform(0.80, 0.94, m), r.uniform(0.76, 0.96, m)))[:, None]
            n = norma(d / R)
            altre = [q for q in self.nuvole if q[0] is not c]
            sepolto = np.zeros(m, bool)
            for q in altre:
                sepolto |= np.linalg.norm((p - q[0]) / q[1], axis=1) < 0.74
            sotto = (n[:, 2] < -0.45) & (r.random(m) < 0.45)
            tieni = ~sepolto & ~sotto
            P.append(p[tieni]); N.append(n[tieni]); S.append(r.uniform(0.86, 1.14, tieni.sum()) * lato); piedi.append(in_piedi[tieni])
            quale.append(np.zeros(tieni.sum(), int)); ordine.append(r.permutation(tieni.sum()) / max(tieni.sum(), 1))
            if interne:  # nel cuore, scure: chiudono i buchi e danno fondo
                P.append(c + r.normal(0, 0.16, (interne, 3)) * R); N.append(norma(r.normal(0, 1, (interne, 3)) + SU * 0.5))
                S.append(np.full(interne, lato * 1.5)); quale.append(np.ones(interne, int)); ordine.append(np.arange(interne) / interne); piedi.append(np.zeros(interne, bool))
        P, N, S, quale, ordine, piedi = np.vstack(P), np.vstack(N), np.hstack(S), np.hstack(quale), np.hstack(ordine), np.hstack(piedi)
        luce = self.luce(P, N) * np.where(quale == 1, 0.35, 1)
        fuori = norma(P - centro + SU * 0.6)
        verso = norma(N + r.normal(0, 0.30, P.shape) + SU * 0.30 + np.array([comba, 0, 0]))
        ritta = norma(np.cross(N, r.normal(0, 1, P.shape)) + N * 0.25)
        verso = np.where(piedi[:, None], ritta, verso)
        tono = r.uniform(0.91, 1.09, len(P))
        soffio = np.clip(0.88 * r.random(len(P)) + 0.12 * (0.5 + 0.5 * fuori[:, 0]), 0, 1)  # sopravvento si girano appena prima
        eta = soffio if self.nome == "gomena" else r.uniform(0, 0.07, len(P))
        alto = P[:, 2] / P[:, 2].max()
        gira, tess = r.uniform(0, 6.28, len(P)), r.random(len(P))
        # la luce segue la chioma intera e ogni fronda pende a modo suo: se seguisse la nuvola, ogni nuvola sembrerebbe una palla
        storta = r.normal(0, 0.20, P.shape)
        rametti = self.rametti(lato, centro)
        self.liv = []
        for k, (quota, cresce, lati) in enumerate(((1.0, 1.0, 9), (0.50, 1.36, 7), (0.15, 2.30, 6))):
            vv, nn, cc, uv, ff, base = [], [], [], [], [], 0
            s0 = ordine < quota
            for i in np.nonzero(s0)[0]:
                nome = lontano if k == 2 else next(t for t, soglia in tasselli if tess[i] < soglia)
                raggi = CONTORNI[nome, lati]
                x, y, l = PEZZI[nome]
                w = verso[i]
                a = norma(np.cross(w, [0.2, 0.97, 0.1]))
                b = np.cross(w, a)
                ang = np.arange(lati) / lati * 2 * math.pi
                ca, sa = np.cos(ang) * raggi, np.sin(ang) * raggi
                g0, g1 = math.cos(gira[i]), math.sin(gira[i])
                A, B = a * g0 + b * g1, -a * g1 + b * g0
                m = S[i] * 0.5 * cresce
                orlo = P[i] + (ca[:, None] * A + sa[:, None] * B) * m - w * (0.17 * m * raggi ** 2)[:, None]
                vv.append(np.vstack([P[i] + w * 0.10 * m, orlo]))
                piano = norma(ca[:, None] * A + sa[:, None] * B)
                cielo = w * (0.0 if piedi[i] else 0.16)
                nm = norma(np.vstack([cielo + N[i] * 0.18 + fuori[i] * 0.60 + storta[i], cielo + N[i] * 0.18 + fuori[i] * 0.60 + storta[i] + piano * 0.30]))
                nn.append(nm)
                # le righe dell'immagine scendono: la v del foglio e' gia' quella di Blender, capovolta
                uv.append(np.c_[(x + l / 2 + np.r_[0, ca] * l / 2) / LARGO, 1 - (y + l / 2 - np.r_[0, sa] * l / 2) / ALTO])
                luc = np.r_[luce[i] * 0.92, np.full(lati, luce[i])]
                cc.append(np.c_[np.full(lati + 1, tono[i] * 0.5), np.full(lati + 1, 0.25 + 0.6 * alto[i]), np.full(lati + 1, eta[i]), luc])
                g = np.arange(lati)
                ff.append(np.c_[np.zeros(lati, int), g + 1, (g + 1) % lati + 1] + base)
                base += lati + 1
            for q, z in zip((vv, nn, cc, uv, ff), self.stendi(rametti, (1.0, 0.60, 0.22)[k], (1.0, 1.25, 1.9)[k])):
                q.append(z + base if q is ff else z)
            self.liv.append([np.vstack(q) for q in (vv, nn, cc, uv, ff)])


def contorni(foglio):
    """Per ogni mazzetto il poligono a stella piu' stretto che contiene tutto il disegno."""
    a = np.asarray(Image.open(foglio))[..., 3] > 110
    fuori = {}
    for nome, (x, y, l) in PEZZI.items():
        yy, xx = np.nonzero(a[y:y + l, x:x + l])
        px, py = (xx + 0.5) / (l / 2) - 1, 1 - (yy + 0.5) / (l / 2)
        ang, rag = np.arctan2(py, px) % (2 * math.pi), np.hypot(px, py)
        for lati in (6, 7, 9):
            passo = 2 * math.pi / lati
            r = np.array([rag[np.abs((ang - i * passo + math.pi) % (2 * math.pi) - math.pi) < passo / 2].max() for i in range(lati)])
            for _ in range(60):  # si allarga solo dove un punto del disegno resta fuori dal lato
                i = np.floor(ang / passo).astype(int) % lati
                t = ang - i * passo
                r0, r1 = r[i], r[(i + 1) % lati]
                bordo = r0 * r1 * math.sin(passo) / (r0 * np.sin(t) + r1 * np.sin(passo - t))
                male = rag > bordo * 1.012
                if male.mean() < 0.004:
                    break
                for j in np.unique(i[male]):
                    r[j] *= 1.012
                    r[(j + 1) % lati] *= 1.012
            fuori[nome, lati] = np.minimum(r, 1.30)
    return fuori


# ---- le tre specie

def giro(a, su=0.0):
    return np.array([math.cos(a), math.sin(a), su])


def striscia(q, via, l, g, alto=0.045):
    """Dal colletto in fuori: una radice che serpeggia a fior di terra, si assottiglia e poco a poco ci entra."""
    lato, c = np.array([-via[1], via[0], 0]), q.normal(0, 1, 3)
    return ([via * l * u + lato * l * w - SU * h for u, w, h in ((0.30, 0.05 * c[0], -alto), (0.58, 0.10 * c[1], -0.2 * alto), (0.82, 0.10 * c[1] + 0.07 * c[2], 0.07), (1.0, 0.16 * c[2], 0.24))],
            [g * 0.74, g * 0.50, g * 0.34, g * 0.20])


def forca(A, q, ramo, verso, l, g):
    """Una radice minore che si stacca da `ramo` dove tocca terra."""
    k = int(np.argmin(np.abs(np.hypot(*ramo.p[:, :2].T) - verso[1]) + 9 * (ramo.p[:, 2] > 0.5)))
    p, via = ramo.p[k], norma(ramo.p[k] * [1, 1, 0])
    a = math.atan2(via[1], via[0]) + verso[0]
    punti, raggi = striscia(q, giro(a), l, g, 0.02)
    A.rami.append(Ramo([p - SU * 0.01] + [p * [1, 1, 0] + x for x in punti], [g] + raggi))


def radici(A, quante, attorno, grosse, lunghe):
    """Radici a costola: nascono alte dal tronco, si allargano al colletto e finiscono sotto terra, mai in punta sull'erba."""
    r, q = A.r, np.random.default_rng([7, quante])
    for i in range(quante):
        a = i / quante * 6.283 + r.normal(0, 0.18)
        l, g = lunghe * r.uniform(0.7, 1.2), grosse * r.uniform(0.75, 1.15)
        b = a + r.normal(0, 0.35)
        punti, raggi = striscia(q, giro(b), l * 1.75, g)
        A.rami.append(Ramo([giro(a) * attorno * 0.35 + SU * 0.62, giro(a) * attorno * 0.95 + SU * 0.19] + [giro(a) * attorno * 0.9 + x for x in punti], [g * 0.8, g] + raggi))
        if i % 3 != 2:
            forca(A, q, A.rami[-1], (0.55 * (-1) ** i, attorno + l * q.uniform(0.35, 0.75)), l * q.uniform(0.7, 1.0), g * 0.45)


def leccio():
    """Sette metri, tronco corto che si apre in cinque branche, cupola piena fatta di nuvole."""
    A = Albero("leccio", 41, "chioma_porto", "corteccia_leccio", 0.09)
    r, A.primo = A.r, 1.7
    A.rami.append(Ramo([[0, 0, -0.3], [0.03, 0.02, 0.6], [0.0, 0.06, 1.3], [0.05, 0.04, 2.15]], [0.47, 0.38, 0.355, 0.37, 0.33]))
    radici(A, 8, 0.42, 0.17, 0.95)
    for i in range(7):  # le costole del tronco vecchio: ogni radice risale fino alla sua branca
        a = i * 0.897 + r.normal(0, 0.12)
        b = a + r.normal(0.25, 0.12)
        g = r.uniform(0.10, 0.14)
        A.rami.append(Ramo([giro(a) * 0.40 + SU * 0.05, giro(a) * 0.335 + SU * 0.55, giro(b) * 0.315 + SU * 1.15, giro(b + 0.1) * 0.33 + SU * 1.8, giro(b + 0.1) * 0.42 + SU * 2.3], [g * 1.2, g, g * 0.85, g * 0.8, g * 0.5]))
    for i in range(5):
        a = i * 1.257 + r.normal(0, 0.16) + 0.4
        l = r.uniform(0.9, 1.15)
        A.rami.append(Ramo([[0.04, 0.05, 1.55], giro(a) * 0.30 + SU * 2.25, giro(a) * 0.95 * l + SU * 3.1, giro(a + 0.15) * 1.65 * l + SU * 4.1, giro(a + 0.1) * 2.1 * l + SU * 5.0], [0.21, 0.19, 0.14, 0.095, 0.045]))
    A.rami.append(Ramo([[0.04, 0.05, 1.7], [0.1, 0.0, 2.9], [0.0, 0.12, 4.2], [0.1, 0.1, 5.6]], [0.19, 0.15, 0.10, 0.045]))
    m = 31
    for i in range(m):
        z = 1 - (i + 0.5) / m * 1.10
        a = i * 2.39996
        q = math.sqrt(max(1 - z * z, 0))
        d = np.array([math.cos(a) * q, math.sin(a) * q, z]) * r.uniform(0.84, 1.10)
        g = r.choice([0.55, 0.72, 0.92, 1.10]) * r.uniform(0.92, 1.08)
        A.nuvole.append((np.array([0.05, 0.05, 3.85]) + d * [2.75, 2.75, 2.45], np.array([g, g, g * 0.62])))
    for i in range(4):
        a = i * 1.57 + r.normal(0, 0.1)
        A.nuvole.append((giro(a) * r.uniform(0.9, 1.6) + SU * r.uniform(4.3, 5.1), np.array([0.8, 0.8, 0.6])))
    for c, R in sorted(A.nuvole, key=lambda n: np.linalg.norm(n[0] - [0, 0, 3])):
        A.attacca(c - norma(c - [0, 0, 3.2]) * 0.25, norma(c - [0, 0, 3.2]))
    A.carte(0.54, 1.45, 1, (("leccio_a", 0.5), ("leccio_b", 1.1)), "leccio_l")
    return A


def corbezzolo():
    """Cinque metri, dritto: tre fusti rossastri da un ceppo, chioma tonda e fitta, frutti rossi e arancio."""
    A = Albero("corbezzolo", 52, "chioma_porto", "corteccia_corbezzolo", 0.10)
    r, A.primo = A.r, 1.2
    A.rami.append(Ramo([[0, 0, -0.25], [0, 0, 0.12], [0.02, 0, 0.42]], [0.33, 0.29, 0.20]))
    radici(A, 6, 0.26, 0.10, 0.6)
    for i, (a, fuori, alto, g) in enumerate(((0.5, 0.42, 4.5, 0.155), (2.7, 0.62, 3.9, 0.125), (4.7, 0.58, 3.7, 0.115))):
        A.rami.append(Ramo([giro(a) * 0.06 + SU * 0.05, giro(a) * 0.17 + SU * 0.55, giro(a + 0.25) * fuori * 0.55 + SU * 1.45, giro(a - 0.1) * fuori * 0.85 + SU * 2.5, giro(a + 0.1) * fuori * 1.25 + SU * alto], [g * 1.1, g, g * 0.84, g * 0.6, 0.035]))
    m = 24
    for i in range(m):
        z = 1 - (i + 0.5) / m * 1.45
        a, q = i * 2.39996, math.sqrt(max(1 - z * z, 0))
        largo = 1.85 if z > -0.1 else 1.60
        g = r.choice([0.42, 0.54, 0.68]) * r.uniform(0.92, 1.08)
        A.nuvole.append((np.array([0.03, 0.0, 3.05]) + np.array([math.cos(a) * q * largo, math.sin(a) * q * largo, z * 1.75]) * r.uniform(0.84, 1.12), np.array([g, g, g * 0.62])))
    for c, R in sorted(A.nuvole, key=lambda n: np.linalg.norm(n[0] - [0, 0, 2])):
        A.attacca(c - norma(c - [0, 0, 2.4]) * 0.2, norma(c - [0, 0, 2.2]), 0.5)
    A.carte(0.46, 1.45, 1, (("frutti", 0.46), ("corbezzolo_a", 0.73), ("corbezzolo_b", 1.1)), "corbezzolo_l")
    return A


def gomena():
    """Otto metri: cinque fusti avvolti come i trefoli di una gomena, che in basso fanno le radici e in alto le branche."""
    A = Albero("gomena", 63, "chioma_gomena", "corteccia_gomena", 0.014)
    r, A.primo = A.r, 3.3
    terra = np.random.default_rng(64)
    fine = [(0.0, 2.60, 4.55), (1.25, 1.90, 6.45), (2.5, 2.55, 5.45), (3.75, 1.15, 7.35), (5.0, 2.45, 4.75)]
    for i in range(5):
        a0 = i * 1.2566
        punti, raggi = [], []
        l = r.uniform(1.0, 1.5)
        b = a0 + r.normal(0, 0.15) - 0.55
        p, g = striscia(terra, giro(b + 0.06), l * 1.45, 0.175)
        punti += [giro(b + 0.10) * 0.45 + x for x in p[::-1]] + [giro(a0 - 0.28) * 0.52 + SU * 0.24]
        raggi += g[::-1] + [0.185]
        for z in np.linspace(0.62, 3.35, 9):  # un giro intero in tre metri, sempre nello stesso verso
            u = (z - 0.62) / 2.73
            punti.append(giro(a0 + u * 5.7) * (0.300 - 0.040 * math.sin(u * math.pi)) + SU * z + r.normal(0, 0.008, 3))
            raggi.append(0.200 - 0.040 * u)
        a = a0 + 5.7
        # la branca esce dalla parte dove il trefolo sta girando
        _, fuori, alto = fine[i]
        for u, g in ((0.25, 0.150), (0.6, 0.110), (1.0, 0.05)):
            punti.append(giro(a + 0.55 * u + 0.25) * (0.27 + (fuori - 0.27) * u) + SU * (3.35 + (alto - 0.35 - 3.35) * u ** 0.85))
            raggi.append(g)
        q = Ramo(punti, raggi, giri=1)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(punti), axis=0), axis=1))]
        q.r = np.interp(q.s / q.s[-1], s / s[-1], raggi)
        # vecchio: rigonfi, strozzature e un tratto di fibra consumato
        q.r *= 1 + 0.05 * np.sin(q.s * 5.1 + i) + 0.035 * np.sin(q.s * 11.7 + 2 * i)
        A.rami.append(q)
        for lato, quando in ((0.6, 0.35), (-0.55, 0.62))[: 1 + i % 2]:
            forca(A, terra, q, (lato, 0.5 + l * quando), terra.uniform(0.7, 1.05), 0.075)
        # i monconi dei rami persi con le burrasche, corti e spezzati
        k = int(np.searchsorted(q.s, q.s[-1] * (0.36 + 0.07 * i)))
        via = norma(q.p[k] * [1, 1, 0]) + SU * 0.35
        if i % 2 == 0:
            A.rami.append(Ramo([q.p[k], q.p[k] + via * 0.20, q.p[k] + via * r.uniform(0.27, 0.36)], [0.105, 0.062, 0.050]))
        c = q.p[-1]
        A.nuvole.append((c + SU * 0.30, np.array([1.20, 1.20, 0.30]) * r.uniform(0.92, 1.08)))
        for j, (da, dr, dz) in enumerate(((0.66, -0.20, 0.22), (-0.66, -0.30, -0.10), (0.05, 0.75, -0.16))):
            ang = math.atan2(c[1], c[0]) + da
            m = np.hypot(c[0], c[1]) + dr
            g = r.uniform(0.74, 0.98)
            A.nuvole.append((giro(ang) * m + SU * (c[2] + dz + 0.25), np.array([g, g, g * 0.30])))
    for a, m, z in ((0.6, 0.55, 7.75), (3.4, 0.85, 6.15)):
        A.nuvole.append((giro(a) * m + SU * z, np.array([0.80, 0.80, 0.26])))
    for c, R in sorted(A.nuvole, key=lambda n: n[0][2]):
        A.attacca(c - SU * R[2] * 0.55, norma(c - [0, 0, 3.4]) * [1, 1, 0.3], 0.35)
    A.carte(0.62, 1.55, 1, (("gomena_a", 0.5), ("gomena_b", 1.1)), "gomena_l")
    return A


SPECIE = {"leccio": leccio, "corbezzolo": corbezzolo, "gomena": gomena}
CONTORNI = {}


def fai(dati):
    nome, foglio = dati
    CONTORNI.update(contorni(foglio))
    A = SPECIE[nome]()
    A.pelle = A.legno()
    return A


def maglia(bpy, nome, parti):
    """Una mesh da piu' parti (vertici, normali, colori, uv, triangoli, materiale)."""
    v, n, c, uv, f, q, base = [], [], [], [], [], [], 0
    for k, (vv, nn, cc, tt, ff, _) in enumerate(parti):
        v.append(vv); n.append(nn); c.append(cc); uv.append(tt); f.append(ff + base); q.append(np.full(len(ff), k)); base += len(vv)
    v, n, c, uv, f, q = map(np.concatenate, (v, n, c, uv, f, q))
    me = bpy.data.meshes.new(nome)
    me.vertices.add(len(v)); me.loops.add(f.size); me.polygons.add(len(f))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(len(f), dtype=np.int32) * 3)
    me.polygons.foreach_set("material_index", q.astype(np.int32))
    me.update()
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[f.ravel()].astype(np.float32).ravel())
    me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.astype(np.float32).ravel())
    for p in parti:
        me.materials.append(bpy.data.materials.get(p[5]) or bpy.data.materials.new(p[5]))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.normals_split_custom_set_from_vertices(n.astype(np.float32))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(nome, me))


def riduci(bpy, v, f, quanti):
    me = bpy.data.meshes.new("x")
    me.from_pydata(v, [], f.tolist())
    ob = bpy.data.objects.new("x", me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = quanti / len(f), True
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    vv, ff = np.empty(len(e.vertices) * 3, np.float32), np.empty(len(e.loop_triangles) * 3, np.int32)
    e.vertices.foreach_get("co", vv); e.loop_triangles.foreach_get("vertices", ff)
    vv, ff = vv.reshape(-1, 3).astype(float), ff.reshape(-1, 3)
    bpy.data.objects.remove(ob)
    return vv, ff


if __name__ == "__main__":
    foglio, uscita = sys.argv[1:3]
    with multiprocessing.get_context("spawn").Pool(3) as gruppo:
        alberi = gruppo.map(fai, [(n, foglio) for n in SPECIE], 1)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for A in alberi:
        v, f = A.pelle
        conta = []
        for k, (quanti, lati, passo, minimo) in enumerate(((10500, 5, 0.16, 0.0), (2600, 3, 0.40, 0.012), (560, 3, 1.2, 0.026))):
            legno = A.veste_legno(*riduci(bpy, v, f, quanti)) + [A.corteccia]
            foglie = A.liv[k] + [A.foglie + ("_l" if k == 2 else "")]
            tubi = A.tubi(lati, passo, minimo) + [A.corteccia]
            legno = [np.vstack([a, b]) for a, b in zip(legno[:4], tubi[:4])] + [np.vstack([legno[4], tubi[4] + len(legno[0])]), A.corteccia]
            maglia(bpy, f"{A.nome}_l{k}", [foglie, legno])
            conta.append((len(foglie[4]), len(legno[4])))
        print(A.nome, "foglie/legno", conta, flush=True)
    bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_tangents=False)
