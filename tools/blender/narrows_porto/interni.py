"""Interni del porto in grigio: locanda, casa dei pescatori, rimessa delle barche, loggia del pesce.

    python interni.py CARTELLA_DI_USCITA [stanza ...]

Le misure dei muri vengono da pianta.py; qui ci sono arredi, aperture, luci e giri di telecamera.
Per ogni stanza scrive STANZA.bin (triangoli con la luce già calcolata da Cycles, uno per vertice),
STANZA.json (giro della telecamera "Proposta", oggetti numerati, passaggi misurati). interni.html disegna.
"""
import json
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

import pianta as P
import telecamera as T

MAGLIA = 0.13  # lato massimo dei quadretti su cui si calcola la luce
COLORI = {
    "legno scuro": (0.25, 0.145, 0.08), "legno": (0.36, 0.22, 0.115), "legno chiaro": (0.60, 0.42, 0.24),
    "pietra": (0.36, 0.33, 0.29), "pietra bagnata": (0.33, 0.36, 0.365), "intonaco": (0.74, 0.68, 0.57),
    "intonaco rosa": (0.68, 0.46, 0.37), "tela": (0.62, 0.52, 0.38), "vela": (0.62, 0.33, 0.07), "ferro": (0.07, 0.07, 0.075),
    "coccio": (0.42, 0.19, 0.10), "corda": (0.46, 0.36, 0.22), "verde": (0.13, 0.22, 0.15), "sale": (0.80, 0.80, 0.78),
    "acqua": (0.10, 0.22, 0.24), "pesce": (0.42, 0.48, 0.52), "blu": (0.12, 0.20, 0.32), "banchina": (0.42, 0.39, 0.34),
    "fuoco": (1.0, 0.35, 0.06), "buio": (0.05, 0.04, 0.032), "rete": (0.30, 0.24, 0.16),
}


class Stanza:
    """Raccoglie i pezzi di un interno; ogni pezzo è un gruppo di quadrilateri con un colore."""

    def __init__(self, nome):
        self.nome, self.pezzi, self.luci, self.caso = nome, [], [], random.Random(nome)

    def pezzo(self, v, f, colore, luce=0.0, varia=0.10):
        k = 1 + self.caso.uniform(-varia, varia)
        self.pezzi.append(([tuple(p) for p in v], f, tuple(c * k for c in COLORI[colore]), luce))

    def solido(self, v, f, colore, **k):
        """Come pezzo, ma gira le facce verso l'esterno (solidi convessi)."""
        v = [Vector(p) for p in v]
        c = sum(v, Vector()) / len(v)
        giuste = []
        for q in f:
            m = sum((v[i] for i in q), Vector()) / len(q)
            n = (v[q[2]] - v[q[0]]).cross(v[q[3]] - v[q[1]])
            giuste.append(q if n.dot(m - c) >= 0 else tuple(reversed(q)))
        self.pezzo(v, giuste, colore, **k)

    def lamina(self, q, colore, spesso=0.018, **k):
        """Foglio sottile visto dai due lati."""
        q = [Vector(p) for p in q]
        n = (q[2] - q[0]).cross(q[3] - q[1]).normalized() * spesso
        self.pezzo(q + [p - n for p in q], [(0, 1, 2, 3), (7, 6, 5, 4)], colore, **k)

    def box(self, x0, x1, y0, y1, z0, z1, colore, **k):
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        self.pezzo(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], colore, **k)

    def trave(self, a, b, largo, alto, colore, **k):
        """Parallelepipedo da a a b; `alto` è la misura in verticale (o lungo y se la trave è un palo)."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.cross(Vector((0, 0, 1)))
        u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0))
        w = u.cross(d).normalized()
        v = [p + u * s * largo / 2 + w * t * alto / 2 for p in (a, b) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.solido(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], colore, **k)

    def giro(self, base, profilo, colore, asse="z", n=12, **k):
        """Solido di rotazione: profilo = [(raggio, quota)] lungo l'asse."""
        x, y, z = base
        v = []
        for r, h in profilo:
            for i in range(n):
                c, s = r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)
                v.append({"z": (x + c, y + s, z + h), "x": (x + h, y + c, z + s), "y": (x + s, y + h, z + c)}[asse])
        m = len(profilo)
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
        for j, alla_rovescia in ((0, True), (m - 1, False)):
            c = len(v)
            x1, y1, z1 = base
            h = profilo[j][1]
            v.append({"z": (x1, y1, z1 + h), "x": (x1 + h, y1, z1), "y": (x1, y1 + h, z1)}[asse])
            for i in range(0, n, 2):
                q = (c, j * n + i, j * n + (i + 1) % n, j * n + (i + 2) % n)
                f.append(q[::-1] if alla_rovescia else q)
        self.pezzo(v, f, colore, **k)

    # --- superfici -----------------------------------------------------------------------------
    def assito(self, x0, x1, y0, y1, z, colore, verso="x", largo=0.24, giu=False):
        """Pavimento o soffitto di assi, ognuna di tono diverso."""
        a0, a1, b0, b1 = (x0, x1, y0, y1) if verso == "x" else (y0, y1, x0, x1)
        n = round((b1 - b0) / largo)
        for i in range(n):
            q0, q1 = b0 + (b1 - b0) * i / n + 0.003, b0 + (b1 - b0) * (i + 1) / n - 0.003
            t = a0
            while t < a1 - 0.01:
                u = min(a1, t + self.caso.uniform(1.8, 3.4))
                u = a1 if a1 - u < 0.6 else u
                v = [(t + 0.004, q0, z), (u - 0.004, q0, z), (u - 0.004, q1, z), (t + 0.004, q1, z)]
                v = v if verso == "x" else [(b, a, c) for a, b, c in v][::-1]
                self.pezzo(v, [(3, 2, 1, 0) if giu else (0, 1, 2, 3)], colore, varia=0.22)
                t = u
        self.box(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, *((z + 0.01, z + 0.05) if giu else (z - 0.05, z - 0.01)), "buio")

    def lastre(self, x0, x1, y0, y1, z, colore, lato=0.55):
        """Pavimento di pietra a corsi irregolari."""
        y = y0
        while y < y1 - 0.01:
            h = min(y1, y + lato * self.caso.uniform(0.75, 1.2))
            h = y1 if y1 - h < 0.25 else h
            x = x0
            while x < x1 - 0.01:
                w = min(x1, x + lato * self.caso.uniform(0.8, 1.9))
                w = x1 if x1 - w < 0.3 else w
                self.pezzo([(x + 0.006, y + 0.006, z), (w - 0.006, y + 0.006, z), (w - 0.006, h - 0.006, z), (x + 0.006, h - 0.006, z)],
                           [(0, 1, 2, 3)], colore, varia=0.16)
                x = w
            y = h
        self.box(x0, x1, y0, y1, z - 0.06, z - 0.015, "buio")

    def muro(self, lato, fisso, a0, a1, z0, z1, colore, vani=(), spesso=0.5, conci=None, zoccolo=None):
        """Muro pieno con vani (a0, a1, z0, z1, freccia dell'arco). `lato`: N, S, E, O; `fisso` = faccia interna."""
        fuori = {"N": 1, "S": -1, "E": 1, "O": -1}[lato]
        lungo_x = lato in "NS"
        dritta = (0, 1, 2, 3) if lato in "NO" else (3, 2, 1, 0)

        def pt(a, b, z):
            return (a, fisso + fuori * b, z) if lungo_x else (fisso + fuori * b, a, z)

        def blocco(p, q, za, zb):
            """Pezzo di muro senza testate: le spalle dei vani si aggiungono dopo."""
            v = [pt(a, b, h) for h in (za, zb) for a, b in ((p, 0), (q, 0), (q, spesso), (p, spesso))]
            f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)]
            self.solido(v, f, colore, varia=0)

        tagli = sorted({a0, a1, *[v[0] for v in vani], *[v[1] for v in vani]})
        rett = []
        for p, q in zip(tagli, tagli[1:]):
            v = next((v for v in vani if v[0] <= p and v[1] >= q), None)
            if v is None:
                rett.append((p, q, z0, z1))
            else:
                if v[2] > z0:
                    rett.append((p, q, z0, v[2]))
                if v[3] < z1:
                    rett.append((p, q, v[3], z1))
        for r in rett:
            blocco(*r)
        for v in vani:  # spalle
            cima = v[3] - (v[4] if len(v) > 4 else 0)
            m = Vector(pt((v[0] + v[1]) / 2, spesso / 2, (v[2] + cima) / 2))
            for e in v[:2]:
                q = [Vector(pt(e, b, h)) for b, h in ((0, v[2]), (spesso, v[2]), (spesso, cima), (0, cima))]
                verso = (q[2] - q[0]).cross(q[3] - q[1]).dot(m - q[0])
                self.pezzo(q, [(0, 1, 2, 3) if verso > 0 else (3, 2, 1, 0)], colore, varia=0)
        for v in vani:
            if len(v) > 4 and v[4]:
                n, c, m = 12, (v[0] + v[1]) / 2, (v[1] - v[0]) / 2
                prof = [(c + m * math.cos(math.pi * i / n), v[3] - v[4] + v[4] * math.sin(math.pi * i / n)) for i in range(n + 1)]
                for (p, zp), (q, zq) in zip(prof, prof[1:]):
                    w = [pt(a, b, z) for b in (0, spesso) for a, z in ((p, zp), (q, zq), (q, v[3]), (p, v[3]))]
                    self.solido(w, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1)], colore, varia=0.05)
                if conci:  # cunei dell'arco
                    for (p, zp), (q, zq) in zip(prof, prof[1:]):
                        e = [(c + (a - c) * 1.0 + 0.0, z) for a, z in ((p, zp), (q, zq))]
                        g = [(c + (a - c) * (1 + 0.24 / m), v[3] - v[4] + (z - v[3] + v[4]) * (1 + 0.24 / v[4])) for a, z in ((q, zq), (p, zp))]
                        self.pezzo([pt(a, -0.03, z) for a, z in e + g], [dritta[::-1]], conci[0], varia=0.18)
        if conci:  # faccia a conci sopra il muro
            tinta, h0 = conci
            for p, q, za, zb in rett:
                zb = min(zb, zoccolo) if zoccolo else zb
                z = za
                while z < zb - 0.02:
                    h = min(zb, z + h0 * self.caso.uniform(0.75, 1.25))
                    h = zb if zb - h < 0.12 else h
                    a = p
                    while a < q - 0.01:
                        b = min(q, a + h0 * self.caso.uniform(1.2, 2.6))
                        b = q if q - b < 0.2 else b
                        g, s = 0.005, -self.caso.uniform(0.006, 0.035)
                        self.pezzo([pt(a + g, s, z + g), pt(b - g, s, z + g), pt(b - g, s, h - g), pt(a + g, s, h - g)], [dritta], tinta, varia=0.2)
                        a = b
                    z = h

    # --- oggetti ricorrenti ----------------------------------------------------------------------
    def botte(self, x, y, z, r=0.3, h=0.85, asse="z", colore="legno", coperchio=True):
        p = [(r * k, h * t) for t, k in ((0, 0.8), (0.12, 0.88), (0.3, 0.98), (0.5, 1.0), (0.7, 0.98), (0.88, 0.88), (1, 0.8))]
        self.giro((x, y, z), p, colore, asse)
        for t in (0.14, 0.33, 0.67, 0.86):
            k = 1.03 * (0.8 + 0.2 * math.sin(math.pi * t) ** 0.6)
            self.giro((x, y, z), [(r * k, h * (t - 0.025)), (r * k, h * (t + 0.025))], "ferro", asse)

    def sgabello(self, x, y, z, h=0.45, colore="legno"):
        self.giro((x, y, z), [(0.17, h - 0.05), (0.17, h)], colore)
        for i in range(3):
            a = 2 * math.pi * i / 3
            self.trave((x + 0.18 * math.cos(a), y + 0.18 * math.sin(a), z), (x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), z + h - 0.04), 0.035, 0.035, colore)

    def tavolo(self, x0, x1, y0, y1, z, h=0.78, colore="legno"):
        self.assito(x0, x1, y0, y1, z + h, colore, "x" if x1 - x0 > y1 - y0 else "y", 0.22)
        self.box(x0, x1, y0, y1, z + h - 0.06, z + h - 0.012, colore)
        for x in (x0 + 0.18, x1 - 0.18):
            for y in (y0 + 0.12, y1 - 0.12):
                self.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z, z + h - 0.06, colore)
        if x1 - x0 > y1 - y0:
            self.box(x0 + 0.18, x1 - 0.18, (y0 + y1) / 2 - 0.03, (y0 + y1) / 2 + 0.03, z + 0.16, z + 0.26, colore)

    def panca(self, x0, x1, y0, y1, z, h=0.45, colore="legno"):
        self.box(x0, x1, y0, y1, z + h - 0.05, z + h, colore)
        largo = x1 - x0 > y1 - y0
        for t in (0.12, 0.88):
            if largo:
                x = x0 + (x1 - x0) * t
                self.box(x - 0.03, x + 0.03, y0 + 0.03, y1 - 0.03, z, z + h - 0.05, colore)
            else:
                y = y0 + (y1 - y0) * t
                self.box(x0 + 0.03, x1 - 0.03, y - 0.03, y + 0.03, z, z + h - 0.05, colore)

    def cesta(self, x, y, z, r=0.24, h=0.3, pieno=None):
        self.giro((x, y, z), [(r * 0.78, 0), (r * 0.92, h * 0.5), (r, h), (r * 0.9, h), (r * 0.85, h * 0.75)], "corda")
        if pieno:
            self.giro((x, y, z + h * 0.72), [(r * 0.86, 0), (r * 0.5, h * 0.22), (0.02, h * 0.3)], pieno)

    def brocca(self, x, y, z, k=1.0, colore="coccio"):
        self.giro((x, y, z), [(0.05 * k, 0), (0.085 * k, 0.07 * k), (0.075 * k, 0.15 * k), (0.04 * k, 0.2 * k), (0.05 * k, 0.24 * k)], colore, n=10)

    def rotolo(self, x, y, z, r=0.2, asse="z"):
        for i in range(3):
            self.giro((x, y, z), [(r - 0.05, 0.03 * i), (r, 0.03 * i), (r, 0.03 * i + 0.026), (r - 0.05, 0.03 * i + 0.026)], "corda", asse)

    def rete(self, a, b, giu, pancia=0.25, n=16, m=8, fondo=None):
        """Rete appesa fra a e b, alta `giu`, con la pancia al centro."""
        a, b = Vector(a), Vector(b)
        out = (b - a).cross(Vector((0, 0, 1))).normalized()

        def q(i, j):
            t, s = i / n, j / m
            p = a.lerp(b, t) + Vector((0, 0, -giu * s - pancia * math.sin(math.pi * t) * (0.4 + 0.6 * s)))
            p += out * (0.05 * math.sin(9 * t + 3 * s) + (fondo or 0) * s * s)
            return p
        for i in range(n + 1):
            for j in range(m):
                self.trave(q(i, j), q(min(n, i + (j % 2)), j + 1), 0.009, 0.009, "rete")
        for j in range(m + 1):
            for i in range(n):
                self.trave(q(i, j), q(i + 1, j), 0.022 if j in (0, m) else 0.009, 0.012, "corda" if j in (0, m) else "rete")

    def capriata(self, asse, c, a0, a1, gronda, colmo, colore, lato=0.24):
        """Capriata sul piano perpendicolare a x, alla coordinata c, fra a0 e a1."""
        m = (a0 + a1) / 2
        def p(a, z):
            return (c, a, z)
        self.trave(p(a0, gronda), p(a1, gronda), lato, lato * 1.2, colore)
        self.trave(p(a0, gronda + 0.1), p(m, colmo - 0.15), lato * 0.8, lato, colore)
        self.trave(p(a1, gronda + 0.1), p(m, colmo - 0.15), lato * 0.8, lato, colore)
        self.trave(p(m, gronda), p(m, colmo - 0.2), lato * 0.8, lato * 0.8, colore)
        for s in (-1, 1):
            self.trave(p(m, gronda + 0.35), p(m + s * (a1 - a0) * 0.24, gronda + (colmo - gronda) * 0.5), lato * 0.6, lato * 0.7, colore)

    def tetto(self, x0, x1, y0, y1, gronda, colmo, colore):
        """Falde viste da sotto, con travetti."""
        m = (y0 + y1) / 2
        for ya, s in ((y0, 1), (y1, -1)):
            n = 9
            for i in range(n):
                t, u = i / n, (i + 1) / n
                q = [(x, ya + s * (m - y0) * k, gronda + (colmo - gronda) * k) for x, k in ((x0, t), (x1, t), (x1, u - 0.006), (x0, u - 0.006))]
                self.pezzo(q, [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], colore, varia=0.2)
            self.pezzo([(x0, ya, gronda + 0.06), (x1, ya, gronda + 0.06), (x1, m, colmo + 0.06), (x0, m, colmo + 0.06)], [(0, 1, 2, 3)], "buio")
            x = x0 + 0.4
            while x < x1:
                self.trave((x, ya, gronda - 0.05), (x, m, colmo - 0.06), 0.09, 0.11, colore)
                x += 0.75
        for x, dritta in ((x0, (0, 1, 2, 3)), (x1, (3, 2, 1, 0))):
            self.pezzo([(x, y0, gronda), (x, y1, gronda), (x, m + 0.02, colmo), (x, m - 0.02, colmo)], [dritta], "intonaco rosa" if self.nome == "locanda" else "pietra")

    def fuoco(self, x, y, z, r=0.28, watt=90):
        for i in range(5):
            a = i * 1.3
            self.trave((x - r * math.cos(a), y - r * math.sin(a), z + 0.05), (x + r * math.cos(a), y + r * math.sin(a), z + 0.12), 0.07, 0.07, "legno scuro")
        for i in range(6):
            a, k = i * 2.1, 0.55 * r
            h = 0.22 + 0.2 * ((i * 37) % 5) / 5
            self.giro((x + k * math.cos(a), y + k * math.sin(a), z + 0.1), [(0.05, 0), (0.075, h * 0.3), (0.004, h)], "fuoco", n=8, luce=9)
        self.luci.append(("POINT", (x, y, z + 0.42), watt, (1.0, 0.48, 0.17), 0.16))

    def lume(self, x, y, z, watt=9):
        """Lume a olio di coccio: piattello, corpo e fiamma."""
        self.giro((x, y, z), [(0.06, 0), (0.07, 0.03), (0.035, 0.06), (0.02, 0.07)], "coccio", n=10)
        self.giro((x, y, z + 0.075), [(0.008, 0), (0.014, 0.02), (0.001, 0.06)], "fuoco", n=6, luce=16)
        self.luci.append(("POINT", (x, y, z + 0.16), watt, (1.0, 0.60, 0.27), 0.03))

    def finestra(self, lato, fisso, a0, a1, z0, z1, spesso=0.5, ante="verde", aperte=78):
        """Telaio e due ante di legno aperte verso l'interno, senza vetri."""
        fuori = {"N": 1, "S": -1, "E": 1, "O": -1}[lato]
        def pt(a, b, z):
            return (a, fisso + fuori * b, z) if lato in "NS" else (fisso + fuori * b, a, z)
        for a in (a0 + 0.04, a1 - 0.04):
            self.trave(pt(a, 0.04, z0), pt(a, 0.04, z1), 0.08, 0.08, "legno")
        for z in (z0 + 0.03, z1 - 0.03):
            self.trave(pt(a0, 0.04, z), pt(a1, 0.04, z), 0.10, 0.07, "legno")
        k, m = math.radians(aperte), (a1 - a0) / 2 - 0.05
        for a, s in ((a0, 1), (a1, -1)):
            p, q = pt(a, -0.03, 0), pt(a - s * m * math.cos(k) * -0.0 + s * m * math.cos(k), -0.03 - m * math.sin(k), 0)
            for h0, h1 in ((z0 + 0.05, z1 - 0.05),):
                self.trave((p[0], p[1], (h0 + h1) / 2), (q[0], q[1], (h0 + h1) / 2), 0.035, h1 - h0, ante)
        self.box(*sorted((pt(a0 - 0.08, 0, 0)[0], pt(a1 + 0.08, -0.12 if lato in "NS" else 0, 0)[0])) if lato in "NS" else sorted((fisso, fisso - fuori * 0.12)),
                 *(sorted((fisso, fisso - fuori * 0.12)) if lato in "NS" else (a0 - 0.08, a1 + 0.08)), z0 - 0.06, z0, "legno")

    def porta(self, x, y, z, larga=1.2, alta=2.2, gradi=100, colore="legno scuro", cardini=1):
        """Porta sul muro sud, aperta verso l'interno; cardini a destra (1) o a sinistra (-1) di chi entra."""
        k = math.radians(gradi)
        a = (x + cardini * larga / 2, y + 0.04)
        b = (a[0] - cardini * larga * math.cos(k), a[1] + larga * math.sin(k))
        self.trave((*a, z + alta / 2), (*b, z + alta / 2), 0.055, alta - 0.04, colore)
        for s in (-1, 1):
            self.box(x + s * (larga / 2 + 0.05) - 0.05, x + s * (larga / 2 + 0.05) + 0.05, y - 0.02, y + 0.05, z, z + alta + 0.1, colore)
        self.box(x - larga / 2 - 0.1, x + larga / 2 + 0.1, y - 0.02, y + 0.05, z + alta, z + alta + 0.14, colore)


# ------------------------------------------------------------------------------------------------
def locanda(sera=False):
    """Sala alta fino al tetto: camino a est, bancone a ovest sotto il ballatoio, scala sul fondo."""
    s = Stanza("locanda")
    x0, x1, y0, y1, z, gronda, colmo, _ = P.EDIFICI["Locanda"]
    a, b, c, d = x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5
    fin = [(13.0, 14.2, z + 0.95, z + 2.15), (15.3, 16.6, z + 0.95, z + 2.15), (20.4, 21.9, z + 0.95, z + 2.15)]
    alte = [(15.6, 16.7, z + 3.7, z + 4.9), (20.6, 21.7, z + 3.7, z + 4.9)]
    porta = [(17.4, 18.6, z, z + 2.2)]
    s.assito(a, b, c, d, z, "legno", "x", 0.27)
    s.lastre(17.0, 19.0, c, c + 1.2, z + 0.004, "pietra", 0.5)
    zoc = z + 1.15
    s.muro("S", c, a, b, z, gronda, "intonaco rosa", porta + fin + alte, conci=("pietra", 0.26), zoccolo=zoc)
    s.muro("N", d, a, b, z, gronda, "intonaco rosa", conci=("pietra", 0.26), zoccolo=zoc)
    s.muro("E", b, c, d, z, gronda, "intonaco rosa", conci=("pietra", 0.26), zoccolo=zoc)
    ovest = [(55.7, 56.7, z + 0.95, z + 2.15), (57.7, 59.1, z + 3.85, z + 5.1)]
    s.muro("O", a, c, d, z, gronda, "intonaco rosa", ovest, conci=("pietra", 0.26), zoccolo=zoc)
    for f in ovest:
        s.finestra("O", a, *f)
    for f in fin + alte:
        s.finestra("S", c, *f)
    s.porta(18.0, c, z, gradi=172)
    s.tetto(a, b, c, d, gronda, colmo, "legno scuro")
    for x in (14.9, 17.0, 19.05, 22.3):
        s.capriata("x", x, c, d, gronda - 0.05, colmo, "legno scuro", 0.26)
    for x in (14.9, 17.0, 19.05, 22.3):  # montanti a muro sotto le capriate
        s.box(x - 0.13, x + 0.13, d - 0.14, d, z, gronda, "legno scuro")
        s.box(x - 0.13, x + 0.13, c, c + 0.14, z, gronda, "legno scuro")
    s.trave((17.0, 59.0, gronda - 0.05), (19.05, 59.0, gronda - 0.05), 0.18, 0.22, "legno scuro")  # regge la corona
    # ballatoio con i letti
    q = z + 2.9
    s.box(a, 14.9, c, d, q - 0.06, q - 0.02, "legno scuro")
    s.assito(a, 14.9, c, d, q, "legno", "y", 0.25)
    for i in range(6):
        y = c + 0.5 + i * 1.2
        s.trave((a, y, q - 0.17), (15.0, y, q - 0.17), 0.16, 0.2, "legno scuro")
    s.trave((14.9, c, q - 0.16), (14.9, d, q - 0.16), 0.24, 0.3, "legno scuro")
    s.box(14.78, 15.02, 58.9, 59.14, z, q - 0.3, "legno scuro")
    for y in [c + 0.05 + 0.42 * i for i in range(14)]:
        s.box(14.84, 14.92, y, y + 0.08, q, q + 0.95, "legno scuro")
    s.box(14.82, 14.94, c, 61.0, q + 0.95, q + 1.04, "legno scuro")
    for y in (55.7, 57.5, 59.3):
        s.box(11.55, 13.55, y, y + 0.95, q + 0.2, q + 0.36, "legno")
        s.box(11.6, 13.5, y + 0.05, y + 0.9, q + 0.36, q + 0.5, "tela")
        s.box(12.4, 13.52, y + 0.02, y + 0.93, q + 0.44, q + 0.53, "blu" if y != 57.5 else "vela")
        s.box(11.5, 11.56, y, y + 0.95, q, q + 0.95, "legno")
        s.box(13.7, 14.15, y + 0.15, y + 0.75, q, q + 0.4, "legno scuro")
    # scala sul fondo, sale verso ovest
    n, ped = 15, 0.28
    for i in range(n - 1):
        x = 18.82 - i * ped
        s.box(x - ped - 0.03, x, 61.06, 62.34, z + 2.9 * (i + 1) / n - 0.06, z + 2.9 * (i + 1) / n, "legno")
        s.box(x - 0.03, x, 61.06, 62.34, z + 2.9 * i / n, z + 2.9 * (i + 1) / n - 0.06, "legno scuro")
    s.trave((18.95, 61.04, z + 0.02), (14.9, 61.04, q - 0.12), 0.07, 0.34, "legno scuro")
    for i in range(0, 13, 2):
        x = 18.7 - i * ped
        s.box(x - 0.03, x + 0.03, 61.01, 61.07, z + 2.9 * i / n, z + 2.9 * i / n + 1.05, "legno scuro")
    s.trave((18.8, 61.04, z + 1.05), (14.95, 61.04, q + 0.98), 0.08, 0.07, "legno scuro")
    s.box(14.95, 17.3, 61.09, 61.14, z, z + 1.05, "legno")  # dispensa nel sottoscala
    s.box(14.95, 16.2, 61.09, 61.14, z + 1.05, z + 1.72, "legno")
    s.box(15.2, 15.95, 61.03, 61.09, z + 0.05, z + 1.68, "legno scuro")
    # bancone e botti
    s.box(13.95, 14.55, 57.1, 60.5, z, z + 1.0, "legno")
    for y in [57.1 + 0.425 * i for i in range(9)]:
        s.box(14.55, 14.6, y - 0.03, y + 0.03, z, z + 1.0, "legno scuro")
    s.assito(13.85, 14.75, 57.0, 60.6, z + 1.08, "legno chiaro", "y", 0.3)
    s.box(13.85, 14.75, 57.0, 60.6, z + 1.0, z + 1.068, "legno chiaro")
    s.box(14.75, 14.82, 57.0, 60.6, z + 0.16, z + 0.22, "ferro")
    for y in (57.4, 58.35, 59.3, 60.25):  # botti coricate con la spina
        s.botte(11.6, y, z + 0.95, 0.4, 0.95, "x")
        s.box(11.6, 12.5, y - 0.42, y + 0.42, z + 0.42, z + 0.52, "legno scuro")
        s.trave((12.55, y, z + 0.72), (12.7, y, z + 0.70), 0.04, 0.04, "legno chiaro")
    for y in (56.95, 57.88, 58.82, 59.77, 60.7):
        s.box(11.6, 12.5, y - 0.05, y + 0.05, z, z + 0.5, "legno scuro")
    for h in (1.62, 2.05):
        s.box(a, a + 0.3, 56.9, 60.8, z + h, z + h + 0.04, "legno")
        for i in range(14):
            s.brocca(a + 0.15, 57.05 + i * 0.27, z + h + 0.04, 0.8 + 0.25 * ((i * 7) % 3) / 2, "coccio" if i % 4 else "tela")
    for y, k in ((57.6, 1.1), (57.85, 0.9), (59.9, 1.2)):
        s.brocca(14.3, y, z + 1.08, k)
    for i in range(6):
        s.giro((14.2 + 0.13 * (i % 2), 58.6 + 0.14 * i, z + 1.08), [(0.035, 0), (0.042, 0.1)], "coccio", n=8)
    s.box(12.75, 13.65, 60.95, 61.85, z + 0.004, z + 0.03, "legno scuro")  # botola della cantina
    s.giro((13.2, 61.25, z + 0.03), [(0.07, 0), (0.07, 0.015)], "ferro")
    # camino
    s.box(23.2, b, 57.3, 60.7, z, z + 0.32, "pietra")
    for y in (57.45, 60.15):
        s.box(23.45, b, y, y + 0.4, z + 0.32, z + 1.75, "pietra")
    s.box(24.38, b, 57.8, 60.2, z + 0.32, z + 1.8, "buio")
    s.trave((23.55, 57.3, z + 1.88), (23.55, 60.7, z + 1.88), 0.34, 0.28, "legno scuro")
    v = [(23.4, 57.35, z + 2.02), (b, 57.35, z + 2.02), (b, 60.65, z + 2.02), (23.4, 60.65, z + 2.02),
         (23.95, 58.35, gronda), (b, 58.35, gronda), (b, 59.65, gronda), (23.95, 59.65, gronda)]
    s.solido(v, [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7)], "pietra")
    s.box(23.95, b, 58.35, 59.65, gronda, colmo - 1.6, "pietra")
    s.fuoco(24.0, 59.0, z + 0.32, 0.36, 420 if sera else 260)
    s.trave((24.0, 58.0, z + 1.5), (24.0, 60.0, z + 1.5), 0.04, 0.04, "ferro")
    s.trave((24.0, 59.35, z + 1.5), (24.0, 59.35, z + 1.05), 0.02, 0.02, "ferro")
    s.giro((24.0, 59.35, z + 0.78), [(0.08, 0), (0.2, 0.08), (0.22, 0.2), (0.18, 0.28)], "ferro")
    for i in range(22):
        s.giro((23.65, 61.05 + 0.17 * (i % 8), z + 0.09 + 0.15 * (i // 8)), [(0.075, 0), (0.075, 0.8)], "legno", "x", 7)
    for y in (60.9, 62.4):
        s.box(23.65, 24.45, y, y + 0.06, z, z + 0.75, "legno scuro")
    # panca col dorso alto nell'angolo caldo accanto al camino, dorso al muro
    s.box(23.86, 24.4, 55.92, 57.2, z + 0.05, z + 0.45, "legno scuro")
    s.box(24.4, 24.47, 55.86, 57.26, z, z + 1.65, "legno scuro")
    for y in (55.86, 57.2):
        s.box(23.82, 24.4, y, y + 0.06, z, z + 1.1, "legno scuro")
    s.box(23.88, 24.38, 55.95, 57.17, z + 0.45, z + 0.51, "vela")
    # tavolo lungo, tavolino della finestra, tavolo d'angolo
    s.tavolo(19.9, 22.1, 58.6, 59.5, z)
    s.panca(20.0, 22.0, 58.05, 58.35, z)
    s.panca(20.0, 22.0, 59.75, 60.05, z)
    s.brocca(21.0, 58.9, z + 0.78, 1.2)
    for x, y in ((20.3, 58.7), (20.4, 59.2), (21.5, 58.75), (21.7, 59.2)):
        s.giro((x, y, z + 0.78), [(0.06, 0), (0.1, 0.05), (0.085, 0.05), (0.05, 0.015)], "legno chiaro", n=10)
    s.lume(20.7, 59.05, z + 0.78, 14 if sera else 4)
    s.giro((15.95, 56.35, z), [(0.2, 0), (0.05, 0.06), (0.05, 0.7), (0.4, 0.72), (0.4, 0.77)], "legno", n=14)
    for x, y in ((15.35, 56.5), (16.55, 56.5)):
        s.sgabello(x, y, z)
    s.lume(15.95, 56.35, z + 0.77, 12 if sera else 3)
    s.tavolo(20.9, 22.5, 61.35, 62.05, z)
    s.box(20.6, 23.0, 62.12, d, z, z + 0.45, "legno")
    s.box(20.6, 23.0, 62.46, d, z + 0.45, z + 1.1, "legno")
    s.sgabello(21.3, 61.0, z)
    s.sgabello(22.1, 61.0, z)
    for x, y in ((21.3, 61.7), (21.6, 61.75), (21.85, 61.6)):
        s.giro((x, y, z + 0.78), [(0.035, 0), (0.042, 0.1)], "coccio", n=8)
    # remi dei naviganti sul muro di fondo
    for h in (1.0, 2.35):
        s.box(19.2, 20.5, 62.38, d, z + h, z + h + 0.09, "legno scuro")
    for i in range(6):
        x = 19.3 + i * 0.215
        s.trave((x, 62.36, z + 0.05), (x, 62.42, z + 2.4), 0.04, 0.04, "legno chiaro")
        s.box(x - 0.075, x + 0.075, 62.39, 62.42, z + 2.4, z + 3.1, ("vela", "legno chiaro", "blu", "tela", "verde", "legno chiaro")[i])
    # corona di lumi che si cala con la corda
    for i in range(16):
        g, h = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        s.trave((18.0 + 0.75 * math.cos(g), 59.0 + 0.75 * math.sin(g), z + 3.35), (18.0 + 0.75 * math.cos(h), 59.0 + 0.75 * math.sin(h), z + 3.35), 0.1, 0.07, "legno scuro")
    for i in range(6):
        g = 2 * math.pi * i / 6
        s.lume(18.0 + 0.75 * math.cos(g), 59.0 + 0.75 * math.sin(g), z + 3.385, 15 if sera else 14)
        if i % 2 == 0:
            s.trave((18.0 + 0.75 * math.cos(g), 59.0 + 0.75 * math.sin(g), z + 3.4), (18.0, 59.0, z + 4.4), 0.015, 0.015, "corda")
    s.trave((18.0, 59.0, z + 4.4), (18.0, 59.0, gronda - 0.2), 0.03, 0.03, "corda")
    s.trave((18.0, 59.0, gronda - 0.24), (19.05, 59.0, gronda - 0.24), 0.03, 0.03, "corda")
    s.trave((19.05, 59.0, gronda - 0.24), (19.05, d - 0.17, gronda - 0.24), 0.03, 0.03, "corda")
    s.trave((19.05, d - 0.17, gronda - 0.24), (19.05, d - 0.17, z + 1.3), 0.03, 0.03, "corda")
    s.box(18.99, 19.11, d - 0.22, d - 0.14, z + 1.2, z + 1.32, "legno chiaro")
    # mantelli bagnati ai pioli del muro sud, fra finestra e panca
    s.box(22.55, 23.7, c + 0.02, c + 0.06, z + 1.66, z + 1.76, "legno scuro")
    for i, col in enumerate(("vela", "tela", "blu", "vela")):
        s.trave((22.7 + i * 0.28, c + 0.05, z + 1.7), (22.7 + i * 0.28, c + 0.2, z + 1.74), 0.03, 0.03, "legno")
        s.giro((22.7 + i * 0.28, c + 0.17, z + 0.68), [(0.12, 0), (0.11, 0.5), (0.04, 1.0)], col, n=8)
    s.box(22.5, 23.75, c + 0.02, c + 0.36, z, z + 0.07, "pietra")
    esterno(s, 17.0, 26.0, y0, z, sera)
    return s


def casa():
    """Una stanza sola: la luce delle due finestre decide dove si lavora e dove si mangia."""
    s = Stanza("casa")
    x0, x1, y0, y1, z, *_ = P.EDIFICI["Casa 2"]
    a, b, c, d, h = x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, 3.0
    fin = [(14.5, 16.1, z + 0.85, z + 2.2), (18.5, 19.9, z + 1.0, z + 2.2)]
    s.lastre(a, b, c, c + 1.5, z, "pietra", 0.5)
    s.assito(a, b, c + 1.5, d, z, "legno chiaro", "x", 0.22)
    s.box(a, b, c + 1.46, c + 1.54, z - 0.02, z + 0.012, "legno")
    s.muro("S", c, a, b, z, z + h, "intonaco", [(16.7, 17.9, z, z + 2.2)] + fin)
    for lato, fisso, p, q in (("N", d, a, b), ("E", b, c, d), ("O", a, c, d)):
        s.muro(lato, fisso, p, q, z, z + h, "intonaco")
    for f in fin:
        s.finestra("S", c, *f, ante="blu")
    s.porta(17.3, c, z, colore="blu", gradi=96, cardini=-1)
    s.assito(a, b, c, d, z + h, "legno chiaro", "y", 0.26, giu=True)
    for i in range(6):
        y = c + 0.45 + i * 1.03
        s.trave((a, y, z + h - 0.1), (b, y, z + h - 0.1), 0.15, 0.18, "legno")
    # posto della rete, sotto la finestra grande
    s.box(14.45, 16.25, c + 0.02, c + 0.5, z, z + 0.42, "legno chiaro")
    s.box(14.5, 16.2, c + 0.04, c + 0.48, z + 0.42, z + 0.49, "tela")
    s.trave((14.15, 27.55, z + 2.45), (16.35, 27.55, z + 2.45), 0.06, 0.06, "legno")
    for x in (14.3, 16.2):
        s.trave((x, 27.55, z + 2.45), (x, 27.55, z + h - 0.15), 0.03, 0.03, "corda")
    s.rete((14.35, 27.55, z + 2.42), (16.15, 27.55, z + 2.42), 1.5, 0.12, fondo=0.75)
    s.cesta(14.42, 27.1, z, 0.22, 0.28, "vela")
    s.box(a, a + 0.04, 26.8, 27.6, z + 1.35, z + 1.5, "legno")
    for i in range(6):
        s.trave((a + 0.06, 26.88 + i * 0.13, z + 1.4), (a + 0.06, 26.88 + i * 0.13, z + 1.15), 0.02, 0.05, "legno chiaro")
    # letto chiuso nell'angolo
    s.box(a, 15.45, 30.0, d, z, z + 0.5, "legno")
    for y in (30.12, 31.1):
        s.box(15.45, 15.48, y, y + 0.86, z + 0.08, z + 0.42, "legno chiaro")
        s.giro((15.48, y + 0.43, z + 0.27), [(0.03, 0), (0.03, 0.03)], "ferro", "x", 8)
    s.box(a + 0.03, 15.4, 30.06, d - 0.03, z + 0.5, z + 0.66, "tela")
    s.box(a + 0.03, 15.42, 30.06, 31.2, z + 0.64, z + 0.71, "blu")
    s.box(a + 0.1, 15.3, 31.5, 32.0, z + 0.66, z + 0.8, "sale")
    for x, y in ((15.42, 30.04), (15.42, 32.02)):
        s.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z, z + 2.3, "legno")
    s.box(a, 15.5, 29.97, d, z + 2.3, z + 2.42, "legno")
    s.box(a, 15.5, 29.95, 30.02, z + 0.5, z + 2.3, "legno chiaro")
    for i in range(6):
        s.box(15.4, 15.47, 31.25 + i * 0.12, 31.33 + i * 0.12, z + 0.55, z + 2.28, "vela")
    for x in (14.4, 14.95):
        s.cesta(x, 30.8, z + 2.42, 0.22, 0.26)
    # scala ripida per la stanza di sopra
    for i in range(10):
        t = (i + 1) / 11
        s.box(16.15, 16.95, 30.85 + 1.0 * t, 30.85 + 1.0 * t + 0.2, z + (h - 0.1) * t - 0.04, z + (h - 0.1) * t, "legno chiaro")
    for x in (16.12, 16.98):
        s.trave((x, 30.85, z), (x, 32.0, z + h - 0.1), 0.05, 0.2, "legno")
    s.box(16.05, 17.05, 31.2, d, z + h - 0.03, z + h + 0.02, "buio")
    # focolare d'angolo
    s.box(19.0, b, 30.5, d, z, z + 0.4, "pietra")
    s.box(20.38, b, 30.6, d, z + 0.4, z + 1.7, "buio")
    s.box(19.1, b, 31.98, d, z + 0.4, z + 1.7, "buio")
    s.box(19.02, 19.22, 31.7, d, z + 0.4, z + 1.7, "intonaco")
    s.box(20.2, b, 30.5, 30.7, z + 0.4, z + 1.7, "intonaco")
    v = [(18.95, 30.45, z + 1.7), (b, 30.45, z + 1.7), (b, d, z + 1.7), (18.95, d, z + 1.7),
         (19.75, 31.25, z + h), (b, 31.25, z + h), (b, d, z + h), (19.75, d, z + h)]
    s.solido(v, [(0, 1, 5, 4), (3, 0, 4, 7), (3, 2, 1, 0)], "intonaco")
    s.trave((18.95, 30.47, z + 1.68), (b, 30.47, z + 1.68), 0.14, 0.14, "legno")
    s.trave((18.97, 30.45, z + 1.68), (18.97, d, z + 1.68), 0.14, 0.14, "legno")
    s.fuoco(19.85, 31.4, z + 0.4, 0.22, 60)
    s.giro((19.85, 31.4, z + 0.82), [(0.07, 0), (0.15, 0.06), (0.17, 0.16), (0.14, 0.22)], "ferro")
    s.trave((19.85, 31.4, z + 1.0), (19.85, 31.4, z + 1.75), 0.015, 0.015, "ferro")
    for i in range(4):  # pesci ad affumicare sotto la cappa
        s.giro((19.2 + i * 0.17, 30.62, z + 1.28), [(0.004, 0), (0.035, 0.1), (0.045, 0.2), (0.015, 0.32)], "pesce", n=8)
    s.box(19.0, 19.9, 30.5, 30.52, z + 0.02, z + 0.36, "buio")
    for i in range(10):
        s.giro((19.08 + 0.15 * (i % 5), 30.42, z + 0.1 + 0.14 * (i // 5)), [(0.065, 0), (0.065, 0.3)], "legno", "y", 7)
    s.sgabello(18.6, 31.2, z, 0.38, "legno chiaro")
    # culla appesa alla trave vicino al fuoco
    k = 18.0, 29.6
    for i in range(9):
        t, u = i / 9, (i + 1) / 9
        g = [(k[0] + 0.24 * math.cos(math.pi * (1 + q)), z + 1.02 + 0.24 * math.sin(math.pi * (1 + q))) for q in (t, u)]
        s.lamina([(g[0][0], k[1] - 0.42, g[0][1]), (g[1][0], k[1] - 0.42, g[1][1]), (g[1][0], k[1] + 0.42, g[1][1]), (g[0][0], k[1] + 0.42, g[0][1])],
                 "legno chiaro")
    for y in (k[1] - 0.42, k[1] + 0.42):
        v = [(k[0] + 0.24 * math.cos(math.pi * (1 + i / 8)), y + e, z + 1.02 + 0.24 * math.sin(math.pi * (1 + i / 8))) for e in (-0.012, 0.012) for i in range(9)]
        s.pezzo(v, [(0, 1, 2, 3), (0, 3, 4, 5), (0, 5, 6, 7), (0, 7, 8, 8), (12, 11, 10, 9), (14, 13, 12, 9), (16, 15, 14, 9), (17, 17, 16, 9)], "legno chiaro")
        for x in (-0.24, 0.24):
            s.trave((k[0] + x, y, z + 1.02), (k[0], k[1], z + h - 0.2), 0.016, 0.016, "corda")
    s.box(k[0] - 0.2, k[0] + 0.2, k[1] - 0.38, k[1] + 0.38, z + 0.9, z + 0.98, "tela")
    # tavolo a ribalta sotto la finestra piccola
    s.box(18.55, 20.35, c + 0.02, c + 0.72, z + 0.74, z + 0.79, "legno chiaro")
    for x in (18.75, 20.15):
        s.trave((x, c + 0.03, z + 0.3), (x, c + 0.62, z + 0.73), 0.05, 0.05, "legno")
    for x in (18.8, 19.45, 20.1):
        s.sgabello(x, c + 1.0 if x == 19.45 else c + 0.5, z, 0.42, "legno chiaro")
    for x, y in ((18.9, 0.4), (19.45, 0.5), (20.0, 0.4)):
        s.giro((x, c + y, z + 0.79), [(0.06, 0), (0.1, 0.05), (0.085, 0.05), (0.05, 0.015)], "coccio", n=10)
    s.brocca(19.2, c + 0.2, z + 0.79, 1.1, "tela")
    # stoviglie, acqua, mantelle
    for q in (1.3, 1.65):
        s.box(b - 0.22, b, 28.2, 29.6, z + q, z + q + 0.035, "legno")
        for i in range(6):
            s.brocca(b - 0.11, 28.32 + i * 0.23, z + q + 0.035, 0.7 + 0.12 * (i % 3), "coccio" if i % 3 else "tela")
    s.box(20.0, b, 28.3, 29.3, z, z + 0.5, "pietra")
    s.giro((20.25, 28.6, z + 0.5), [(0.1, 0), (0.19, 0.15), (0.17, 0.34), (0.1, 0.42), (0.12, 0.46)], "coccio")
    s.giro((20.25, 29.05, z + 0.5), [(0.12, 0), (0.16, 0.22), (0.16, 0.24)], "legno")
    s.box(a, a + 0.05, 28.2, 29.5, z + 1.7, z + 1.8, "legno")
    for i, col in enumerate(("vela", "vela", "tela")):
        s.giro((a + 0.14, 28.4 + i * 0.42, z + 0.75), [(0.14, 0), (0.13, 0.5), (0.05, 0.98)], col, n=8)
    s.box(a, a + 0.35, 28.15, 29.55, z, z + 0.08, "pietra")
    esterno(s, 12.0, 22.0, y0, z, False)
    return s


def scafo(s, cx, y0, lungo, mezza, fondo, chiglia):
    """Barca a metà lavoro: ossatura completa, fasciame fino a metà fianco."""
    def p(t, k, lato):
        b = mezza * math.sin(math.pi * min(1, 0.06 + 0.9 * t) ** 0.85) ** 0.62
        su = 0.42 * (2 * t - 1) ** 2
        return (cx + lato * b * math.sin(k * math.pi / 2) ** 0.75, y0 + lungo * t, chiglia + su * (0.35 + 0.65 * k) + fondo * (1 - math.cos(k * math.pi / 2)))
    n = 20
    for lato in (-1, 1):
        for j in range(8):
            fine = n if j < 5 else (13 if j == 5 else 0)
            if j == 7:
                fine = n
            for i in range(fine):
                q = [p(t, k, lato) for t, k in ((i / n, j / 8), ((i + 1) / n, j / 8), ((i + 1) / n, (j + 0.97) / 8), (i / n, (j + 0.97) / 8))]
                s.lamina(q if lato > 0 else q[::-1], "legno chiaro", varia=0.06)
        for i in range(1, 13):
            t = i / 13
            for j in range(7):
                a, b = Vector(p(t, j / 7, lato)), Vector(p(t, (j + 1) / 7, lato))
                m = Vector((-lato * 0.05, 0, 0.02))
                s.trave(a + m, b + m, 0.05, 0.07, "legno")
    s.trave((cx, y0 - 0.05, chiglia + 0.12), (cx, y0 + lungo, chiglia - 0.02), 0.1, 0.2, "legno")
    s.trave((cx, y0 + 0.02, chiglia), (cx, y0 - 0.3, chiglia + fondo + 0.62), 0.1, 0.16, "legno")
    s.trave((cx, y0 + lungo - 0.02, chiglia), (cx, y0 + lungo + 0.12, chiglia + fondo + 0.5), 0.1, 0.16, "legno")
    for t in (0.3, 0.55, 0.78):
        a, b = p(t, 0.72, -1), p(t, 0.72, 1)
        s.trave((a[0], a[1], a[2] + 0.08), (b[0], b[1], b[2] + 0.08), 0.22, 0.04, "legno chiaro")


def rimessa():
    """Una navata aperta sul mare: la barca davanti al suo arco, il legno davanti all'altro."""
    s = Stanza("rimessa")
    x0, x1, y0, y1, z, gronda, colmo, _ = P.EDIFICI["Rimessa delle barche"]
    a, b, c, d = x0 + 0.5, x1 - 0.5, y0 + 0.6, y1 - 0.5
    pila = (10 - 8) / 3
    archi = [(x0 + pila, x0 + pila + 4, z, z + 3.4, 1.35), (x0 + 2 * pila + 4, x1 - pila, z, z + 3.4, 1.35)]
    s.lastre(a, b, c, d, z, "pietra", 0.75)
    s.muro("S", c, x0, x1, z, gronda, "pietra", archi, spesso=0.6, conci=("pietra", 0.34))
    for lato, fisso, p, q in (("N", d, a, b), ("E", b, c, d), ("O", a, c, d)):
        s.muro(lato, fisso, p, q, z, gronda, "pietra", conci=("pietra", 0.34))
    s.tetto(a, b, c, d, gronda, colmo, "legno chiaro")
    for x in (31.6, 34.0, 36.4):
        s.capriata("x", x, c, d, gronda - 0.05, colmo, "legno chiaro", 0.24)
    # barca sulle taccate e guide unte fino all'arco
    cx = 35.5
    for dx in (-0.45, 0.45):
        s.box(cx + dx - 0.09, cx + dx + 0.09, 8.2, 16.2, z + 0.002, z + 0.075, "legno scuro")
    scafo(s, cx, 11.05, 4.3, 0.84, 0.78, z + 0.5)
    for y in (12.1, 13.5, 14.9):
        s.box(cx - 0.6, cx + 0.6, y - 0.1, y + 0.1, z + 0.075, z + 0.26, "legno")
        s.box(cx - 0.12, cx + 0.12, y - 0.12, y + 0.12, z + 0.26, z + 0.5, "legno")
        for lato in (-1, 1):
            s.trave((cx + lato * 0.98, y, z + 0.08), (cx + lato * 0.62, y, z + 0.92), 0.08, 0.08, "legno")
    # argano sul muro di fondo
    for x in (cx - 0.62, cx + 0.62):
        s.box(x - 0.08, x + 0.08, 16.75, d, z, z + 1.15, "legno scuro")
    s.giro((cx - 0.75, 17.0, z + 0.8), [(0.14, 0), (0.14, 1.5)], "legno", "x")
    s.giro((cx - 0.3, 17.0, z + 0.8), [(0.2, 0), (0.2, 0.6)], "corda", "x")
    s.giro((cx + 0.75, 17.0, z + 0.8), [(0.05, 0), (0.05, 0.05)], "ferro", "x")
    for i in range(4):
        g = math.pi / 4 + i * math.pi / 2
        s.trave((cx + 0.8, 17.0, z + 0.8), (cx + 0.8, 17.0 + 0.5 * math.cos(g), z + 0.8 + 0.5 * math.sin(g)), 0.05, 0.05, "legno")
    # cassa del vapore vicino alla poppa: focolare, caldaia, cassa lunga
    s.box(29.55, 30.75, 16.2, d, z, z + 0.55, "pietra")
    s.box(29.75, 30.5, 16.19, 16.25, z + 0.08, z + 0.42, "buio")
    s.fuoco(30.1, 16.45, z + 0.06, 0.14, 26)
    s.giro((30.15, 16.85, z + 0.55), [(0.3, 0), (0.33, 0.2), (0.26, 0.42), (0.08, 0.5)], "ferro")
    s.trave((30.15, 16.85, z + 1.02), (30.15, 16.85, z + 1.2), 0.07, 0.07, "ferro")
    s.trave((30.15, 16.85, z + 1.18), (31.1, 16.95, z + 1.18), 0.07, 0.07, "ferro")
    s.box(31.0, 33.9, 16.75, 17.2, z + 0.95, z + 1.35, "legno")
    for x in (31.4, 32.45, 33.5):
        s.box(x - 0.04, x + 0.04, 16.72, 17.23, z + 0.93, z + 1.37, "ferro")
        s.trave((x, 16.7, z), (x, 16.95, z + 0.95), 0.08, 0.08, "legno scuro")
        s.trave((x, 17.28, z), (x, 17.0, z + 0.95), 0.08, 0.08, "legno scuro")
    v = [(29.5, 16.1, z + 2.0), (30.85, 16.1, z + 2.0), (30.85, d, z + 2.0), (29.5, d, z + 2.0),
         (29.5, 16.9, z + 3.6), (30.2, 16.9, z + 3.6), (30.2, d, z + 3.6), (29.5, d, z + 3.6)]
    s.solido(v, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 2, 1, 0)], "pietra")
    s.box(29.5, 30.2, 16.9, d, z + 3.6, gronda + 1.0, "pietra")
    s.cesta(31.25, 16.25, z, 0.26, 0.36, "legno chiaro")
    # rastrelliera delle assi
    for y in (11.3, 12.8, 14.3, 15.5):
        s.box(a, a + 0.12, y - 0.06, y + 0.06, z, z + 2.35, "legno scuro")
        for h in (0.35, 0.85, 1.35, 1.85):
            s.trave((a + 0.1, y, z + h), (a + 0.85, y, z + h + 0.03), 0.09, 0.09, "legno scuro")
    for h, larghe in ((0.4, (0.24, 0.24, 0.2)), (0.9, (0.3, 0.3)), (1.4, (0.2, 0.18, 0.2)), (1.9, (0.26,))):
        x = a + 0.13
        for i, w in enumerate(larghe):
            y = 11.0 + 0.2 * ((i * 3 + int(h * 4)) % 4) / 2
            for k in range(3 if h < 1 else 2):
                s.box(x, x + w - 0.015, y + 0.07 * k, 15.75 - 0.12 * ((i + k) % 3), z + h + 0.04 + 0.055 * k, z + h + 0.09 + 0.055 * k, "legno chiaro", varia=0.2)
            x += w
    # sesti appesi alle capriate
    for i, (x, r) in enumerate(((31.6, 0.95), (31.6, 0.8), (34.0, 1.0), (34.0, 0.7))):
        y0s = 12.9 + (i % 2) * 2.3
        for j in range(9):
            g, h = math.pi * j / 9, math.pi * (j + 1) / 9
            s.trave((x + 0.16, y0s + r * math.cos(g), gronda - 0.35 - r * 0.8 * math.sin(g)), (x + 0.16, y0s + r * math.cos(h), gronda - 0.35 - r * 0.8 * math.sin(h)), 0.035, 0.14, "legno")
        s.trave((x + 0.16, y0s - r, gronda - 0.35), (x + 0.16, y0s + r, gronda - 0.35), 0.03, 0.06, "legno")
        for q in (-r * 0.8, r * 0.8):
            s.trave((x + 0.14, y0s + q, gronda - 0.35), (x + 0.06, y0s + q, gronda + 0.1), 0.015, 0.015, "corda")
    # banco, attrezzi e mezzo modello sul muro est
    s.box(37.9, b, 12.0, 15.2, z + 0.8, z + 0.9, "legno")
    for y in (12.15, 13.6, 15.05):
        s.box(37.95, 38.1, y - 0.07, y + 0.07, z, z + 0.8, "legno")
    s.box(37.95, b, 12.15, 15.05, z + 0.22, z + 0.27, "legno")
    s.box(37.78, 37.9, 12.4, 12.75, z + 0.55, z + 0.92, "legno scuro")
    s.box(38.42, b, 12.0, 15.2, z + 1.5, z + 1.62, "legno scuro")
    for i in range(11):
        y = 12.15 + i * 0.29
        s.trave((38.4, y, z + 1.58), (38.4, y, z + 1.58 - 0.34 - 0.12 * (i % 3)), 0.03, 0.03, "legno chiaro")
        s.box(38.36, 38.44, y - 0.03 - 0.05 * (i % 2), y + 0.05 + 0.04 * (i % 3), z + 1.05 - 0.12 * (i % 3), z + 1.2 - 0.12 * (i % 3), "ferro")
    s.box(38.44, b, 12.9, 14.5, z + 1.95, z + 2.5, "intonaco")
    for i in range(10):
        t = i / 10
        r = 0.16 * math.sin(math.pi * (t + 0.05)) ** 0.6
        s.box(38.44 - r, 38.45, 13.0 + 1.4 * t, 13.0 + 1.4 * (t + 0.1), z + 2.1, z + 2.1 + 0.16 + 0.06 * abs(2 * t - 1), "legno")
    for x, y, h in ((38.1, 13.2, 0.9), (38.2, 14.2, 0.9)):
        s.box(x - 0.08, x + 0.08, y - 0.2, y + 0.15, z + h, z + h + 0.12, "legno chiaro")
    s.sgabello(37.6, 14.4, z, 0.5)
    # pece e stoppa
    s.giro((37.95, 16.2, z), [(0.2, 0), (0.24, 0.1), (0.2, 0.36), (0.22, 0.38)], "ferro")
    s.botte(38.1, 16.9, z, 0.3, 0.8)
    s.box(38.3, b, 15.9, 17.2, z + 1.7, z + 1.78, "legno scuro")
    for i in range(4):
        s.giro((38.36, 16.1 + i * 0.3, z + 1.05), [(0.02, 0), (0.07, 0.15), (0.05, 0.6)], "corda", n=8)
    # trucioli sotto la barca
    for i in range(170):
        g, r = s.caso.uniform(0, 6.28), s.caso.uniform(0.2, 1.2)
        x, y, k = cx + r * math.cos(g) * 0.9, 13.4 + r * 1.9 * math.sin(g), s.caso.uniform(0.03, 0.07)
        s.box(x - k, x + k, y - 0.012, y + 0.012, z, z + s.caso.uniform(0.01, 0.035), "legno chiaro", varia=0.25)
    # remi finiti nell'angolo, accanto all'arco
    for i in range(4):
        s.trave((29.66 + 0.13 * i, 10.78, z), (29.62 + 0.12 * i, 10.68, z + 2.7), 0.045, 0.045, "legno chiaro")
        s.box(29.57 + 0.12 * i, 29.68 + 0.12 * i, 10.67, 10.7, z + 2.1, z + 2.75, "legno chiaro")
    esterno(s, 26.0, 40.0, y0, z, False)
    return s


def loggia():
    """Tutta pietra: archi trasversali e volte, l'acqua al centro, il lavoro sui due lati corti."""
    s = Stanza("loggia")
    x0, x1, y0, y1, z, *_ = P.EDIFICI["Loggia del pesce"]
    a, b, c, d = x0 + 0.5, x1 - 0.5, y0 + 0.6, y1 - 0.5
    alto = P.SALE - 0.3 - z
    pila = (14 - 4 * 2.6) / 5
    vani = [(x0 + pila + i * (2.6 + pila), x0 + pila + i * (2.6 + pila) + 2.6, z, z + 2.7, 1.15) for i in range(4)]
    s.lastre(a, b, c, d, z, "pietra bagnata", 0.6)
    s.muro("S", c, x0, x1, z, z + alto + 0.3, "pietra bagnata", vani, spesso=0.6, conci=("pietra bagnata", 0.36))
    for lato, fisso, p, q in (("N", d, a, b), ("E", b, c, d), ("O", a, c, d)):
        s.muro(lato, fisso, p, q, z, z + alto + 0.3, "pietra bagnata", conci=("pietra bagnata", 0.36))
    # archi trasversali sulle pile, e fra l'uno e l'altro una volta bassa di mattoni di pietra
    pile = [vani[i][1] + pila / 2 for i in range(3)]
    for x in pile:
        m, r, n = (c + d) / 2, (d - c) / 2, 18
        prof = [(m - r * math.cos(math.pi * i / n), z + 1.35 + 1.09 * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
        for (p, zp), (q, zq) in zip(prof, prof[1:]):
            v = [(x + e, y, h) for e in (-0.25, 0.25) for y, h in ((p, zp), (q, zq), (q, z + alto), (p, z + alto))]
            s.solido(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4)], "pietra bagnata", varia=0.16)
        for y in (c, d - 0.28):
            s.box(x - 0.25, x + 0.25, y, y + 0.28, z, z + 1.45, "pietra bagnata")
            s.box(x - 0.3, x + 0.3, y - (0.03 if y > m else 0), y + 0.31, z + 1.35, z + 1.47, "pietra bagnata")
    bordi = [a] + [q for x in pile for q in (x - 0.25, x + 0.25)] + [b]
    foro = (18.3, 19.5, 14.0, 15.2)
    for p, q in zip(bordi[::2], bordi[1::2]):
        n = 10
        for i in range(n):
            t, u = i / n, (i + 1) / n
            h = [z + alto - 0.42 + 0.4 * math.sin(math.pi * k) ** 0.75 for k in (t, u)]
            xa, xb = p + (q - p) * t, p + (q - p) * u
            y = c
            while y < d - 0.01:
                w = min(d, y + 0.42)
                if not (xb > foro[0] and xa < foro[1] and w > foro[2] and y < foro[3]):
                    s.pezzo([(xa + 0.006, y + 0.006, h[0]), (xa + 0.006, w - 0.006, h[0]), (xb - 0.006, w - 0.006, h[1]), (xb - 0.006, y + 0.006, h[1])], [(0, 1, 2, 3)], "pietra bagnata", varia=0.16)
                y = w
    s.box(a, foro[0], c, d, z + alto + 0.02, z + alto + 0.1, "buio")
    s.box(foro[1], b, c, d, z + alto + 0.02, z + alto + 0.1, "buio")
    s.box(foro[0], foro[1], c, foro[2], z + alto + 0.02, z + alto + 0.1, "buio")
    s.box(foro[0], foro[1], foro[3], d, z + alto + 0.02, z + alto + 0.1, "buio")
    # botola del deposito del sale con paranco
    for x in (foro[0], foro[1]):
        s.box(x - 0.09, x + 0.09, foro[2] - 0.09, foro[3] + 0.09, z + alto - 0.16, z + alto + 0.35, "legno")
    for y in (foro[2], foro[3]):
        s.box(foro[0], foro[1], y - 0.09, y + 0.09, z + alto - 0.16, z + alto + 0.35, "legno")
    mx, my = (foro[0] + foro[1]) / 2, (foro[2] + foro[3]) / 2
    s.trave((foro[0] - 0.4, my, z + alto + 1.7), (foro[1] + 0.4, my, z + alto + 1.7), 0.16, 0.2, "legno")
    s.trave((mx, my, z + alto + 1.6), (mx, my, z + 2.35), 0.03, 0.03, "corda")
    s.giro((mx - 0.04, my, z + 2.42), [(0.12, 0), (0.12, 0.08)], "legno", "x")
    s.trave((mx, my, z + 2.3), (mx, my, z + 2.08), 0.03, 0.05, "ferro")
    s.box(foro[0] - 1, foro[1] + 1, foro[2] - 1, foro[3] + 1, z + alto + 2.4, z + alto + 2.5, "legno")
    # fontana di sorgente al centro del fondo, canale e caditoia
    m = (x0 + x1) / 2
    s.box(m - 1.0, m + 1.0, 15.62, d, z, z + 0.72, "pietra bagnata")
    s.box(m - 0.88, m + 0.88, 15.74, d - 0.04, z + 0.72, z + 0.725, "acqua")
    for p, q, e, f in ((m - 1, m + 1, 15.62, 15.74), (m - 1, m - 0.88, 15.62, d), (m + 0.88, m + 1, 15.62, d)):
        s.box(p, q, e, f, z + 0.72, z + 0.8, "pietra bagnata")
    s.box(m - 0.3, m + 0.3, d - 0.16, d, z + 1.05, z + 1.5, "pietra bagnata")
    s.trave((m, d - 0.14, z + 1.2), (m, d - 0.42, z + 1.14), 0.12, 0.08, "pietra")
    s.trave((m, d - 0.42, z + 1.12), (m, d - 0.47, z + 0.73), 0.05, 0.03, "sale")
    s.box(m - 0.05, m + 0.05, 15.56, 15.62, z + 0.05, z + 0.7, "sale")
    s.box(m - 0.13, m + 0.13, 11.0, 15.62, z + 0.001, z + 0.003, "acqua")
    for lato in (-1, 1):
        s.box(m + lato * 0.18 - 0.05, m + lato * 0.18 + 0.05, 11.0, 15.62, z, z + 0.012, "pietra")
    for y in (11.9, 12.3, 12.7, 13.1, 13.5):  # lastre traforate dove si attraversa
        s.box(m - 0.2, m + 0.2, y, y + 0.33, z + 0.004, z + 0.02, "pietra")
    s.box(m - 0.3, m + 0.3, 10.68, 11.0, z + 0.001, z + 0.012, "ferro")
    # banco della pulitura (ovest): piano di pietra inclinato verso un labbro
    s.box(a, a + 0.85, 11.3, 15.6, z + 0.78, z + 0.9, "pietra")
    for y in (11.5, 13.45, 15.4):
        s.box(a + 0.05, a + 0.75, y - 0.14, y + 0.14, z, z + 0.78, "pietra bagnata")
    s.box(a + 0.8, a + 0.87, 11.3, 15.6, z + 0.9, z + 0.94, "pietra")
    for i, y in enumerate((11.9, 12.6, 13.3, 14.6)):
        s.giro((a + 0.2, y, z + 0.94), [(0.01, 0), (0.05, 0.1), (0.07, 0.25), (0.035, 0.42), (0.06, 0.5)], "pesce", "x", 8)
    s.box(a + 0.25, a + 0.6, 13.85, 14.3, z + 0.9, z + 0.93, "legno chiaro")
    for y in (12.1, 12.8, 14.3, 14.9):
        s.cesta(a + 0.42, y, z, 0.25, 0.34, "pesce" if y != 14.3 else None)
    s.trave((a + 0.05, 11.6, z + 1.75), (a + 0.05, 15.2, z + 1.75), 0.04, 0.05, "ferro")
    for i in range(5):
        s.box(a + 0.07, a + 0.1, 11.8 + i * 0.22, 11.84 + i * 0.22, z + 1.4, z + 1.72, "ferro")
    # banco della vendita (est) con la stadera
    s.box(b - 0.85, b, 11.3, 14.6, z + 0.7, z + 0.82, "pietra")
    for y in (11.5, 12.95, 14.4):
        s.box(b - 0.75, b - 0.05, y - 0.14, y + 0.14, z, z + 0.7, "pietra bagnata")
    for i in range(3):
        s.box(b - 0.78, b - 0.08, 11.45 + i * 0.75, 12.05 + i * 0.75, z + 0.82, z + 0.9, "legno chiaro")
        for k in range(5):
            s.giro((b - 0.7, 11.53 + i * 0.75 + k * 0.11, z + 0.93), [(0.008, 0), (0.035, 0.1), (0.045, 0.25), (0.02, 0.42), (0.045, 0.5)], "pesce", "x", 6)
    s.trave((b - 0.02, 14.05, z + 2.25), (b - 0.75, 14.05, z + 2.25), 0.06, 0.06, "ferro")
    s.trave((b - 0.6, 14.05, z + 2.25), (b - 0.6, 14.05, z + 1.9), 0.02, 0.02, "ferro")
    s.trave((b - 0.6, 13.75, z + 1.88), (b - 0.6, 14.75, z + 1.92), 0.025, 0.035, "ferro")
    for y in (-0.16, 0.16):
        s.trave((b - 0.6, 13.8, z + 1.86), (b - 0.6, 13.8 + y, z + 1.3), 0.012, 0.012, "ferro")
    s.giro((b - 0.6, 13.8, z + 1.24), [(0.05, 0), (0.2, 0.05), (0.21, 0.07)], "ferro")
    s.giro((b - 0.6, 14.55, z + 1.68), [(0.05, 0), (0.06, 0.12), (0.02, 0.2)], "ferro", n=8)
    # vasche del sale e botti pronte sotto la botola
    for i in range(3):
        p = 17.95 + i * 1.2
        s.box(p, p + 1.1, 15.7, d, z, z + 0.75, "pietra")
        s.box(p + 0.1, p + 1.0, 15.8, d - 0.05, z + 0.751, z + 0.77, "sale")
        if i != 1:
            for k in range(4):
                s.giro((p + 0.25 + k * 0.2, 15.85, z + 0.78), [(0.01, 0), (0.05, 0.12), (0.05, 0.3), (0.02, 0.45)], "pesce", "y", 6)
    s.trave((19.7, 15.9, z + 0.8), (20.0, 16.35, z + 1.25), 0.03, 0.03, "legno chiaro")
    s.botte(21.95, 15.95, z, 0.3, 0.82)
    s.botte(22.6, 16.05, z, 0.3, 0.82)
    # tonni appesi alla sbarra, sopra una canaletta
    s.trave((11.9, 16.1, z + 2.3), (14.9, 16.1, z + 2.3), 0.05, 0.06, "ferro")
    for x in (11.95, 13.4, 14.85):
        s.trave((x, 16.1, z + 2.3), (x, d, z + 2.3), 0.05, 0.05, "ferro")
    for i, (x, k) in enumerate(((12.3, 1.0), (12.85, 0.85), (13.8, 1.08), (14.4, 0.9))):
        s.giro((x, 16.1, z + 2.2 - 1.3 * k), [(0.01, 0), (0.09 * k, 0.15 * k), (0.17 * k, 0.5 * k), (0.12 * k, 0.9 * k), (0.03, 1.15 * k), (0.12 * k, 1.27 * k), (0.01, 1.3 * k)], "pesce", n=10)
    s.box(11.7, 15.2, 15.85, 16.35, z + 0.001, z + 0.014, "pietra")
    s.box(11.8, 15.45, 16.02, 16.18, z + 0.0145, z + 0.016, "acqua")
    esterno(s, 6.0, 27.0, y0, z, False)
    return s


def esterno(s, x0, x1, y, z, sera):
    """Lastricato davanti alla porta, cielo e sole: da fuori entra la luce vera."""
    s.box(x0 - 6, x1 + 6, y - 9, y, z - 0.4, z - 0.003, "banchina")
    s.box(x0, x1, y, y + 0.62, z - 0.4, z - 0.004, "banchina")  # soglia sotto il muro
    s.sera = sera


# giri: (x, y, metri al secondo); alla fine Wren si ferma e la telecamera gira attorno: gradi, secondi
GIRI = {
    "locanda": ([(18.0, 53.6, 1.6), (18.0, 56.2, 1.7), (18.1, 58.4, 1.5), (17.3, 59.2, 0)], (-200, 9.0)),
    "locanda-sera": ([(15.5, 58.3, 1.3), (17.4, 57.9, 1.4), (19.1, 57.6, 0)], (150, 7.5)),
    "casa": ([(17.3, 24.6, 1.4), (17.3, 26.9, 1.3), (17.2, 28.7, 0)], (-215, 9.0)),
    "rimessa": ([(31.7, 7.6, 2.0), (32.0, 11.6, 1.7), (32.7, 14.9, 0)], (-150, 7.0)),
    "loggia": ([(14.84, 8.0, 1.8), (14.6, 11.6, 1.6), (13.0, 13.4, 1.4), (15.5, 14.2, 1.5), (19.6, 13.2, 0)], (-160, 6.5)),
}

# passaggi da misurare: nome: (minimo, punti)
PASSAGGI = {
    "locanda": {"porta, bancone": (1.6, [(18.0, 55.6), (17.2, 57.6), (15.4, 58.6)]), "porta, scala": (1.4, [(18.0, 55.6), (18.3, 58.5), (19.0, 60.6)]),
                "porta, camino": (1.2, [(18.0, 55.6), (19.3, 57.4), (22.6, 57.45), (22.65, 59.0)]), "dietro il bancone": (1.2, [(13.2, 56.2), (13.2, 60.8)])},
    "casa": {"porta, focolare": (1.4, [(17.3, 26.2), (17.3, 28.4), (18.2, 30.6)]), "porta, letto": (1.4, [(17.3, 26.6), (16.9, 29.0), (15.9, 30.4)])},
    "rimessa": {"arco ovest, fondo": (2.0, [(32.2, 10.7), (32.4, 16.0)]), "attorno alla barca": (1.3, [(37.1, 10.9), (37.1, 16.1), (34.0, 16.2)])},
    "loggia": {"da un banco all'altro": (2.0, [(11.6, 13.2), (21.4, 13.2)]), "sotto gli archi": (2.0, [(14.8, 10.2), (14.8, 14.6)])},
}

OGGETTI = {
    "locanda": [
        ("Camino", 23.9, 59.0, "Scalda la sala e ci cuoce la minestra: il paiolo pende sul fuoco, dove tutti lo vedono."),
        ("Panca dal dorso alto", 24.1, 56.55, "Nell'angolo caldo accanto al camino, col dorso al muro: lascia libera la finestra."),
        ("Tavolo lungo", 21.0, 58.95, "Si mangia insieme, a un passo dal paiolo."),
        ("Remi dei naviganti", 19.85, 62.3, "Chi dorme qui lascia il remo in custodia e lo riprende quando parte: sei remi, sei ospiti."),
        ("Scala e ballatoio", 16.9, 61.8, "Si sale ai tre letti. Sotto la scala c'è la dispensa chiusa."),
        ("Bancone", 14.3, 58.8, "Guarda porta e camino insieme: l'oste vede chi entra e chi aspetta."),
        ("Botti con la spina", 12.0, 58.8, "Contro il muro nord-ovest, il più fresco, a portata di mano dell'oste."),
        ("Botola della cantina", 13.2, 61.4, "Le scorte scendono nella roccia, fuori dal passaggio degli ospiti."),
        ("Tavolino sul mare", 15.95, 56.4, "Per due, sotto la finestra che guarda il porto."),
        ("Mantelli bagnati", 23.1, 55.75, "Appesi ai pioli fra porta e camino: asciugano e sgocciolano sulla pietra."),
        ("Corona di lumi", 18.0, 59.0, "Si cala con la corda sul montante per accenderla."),
        ("Tavolo d'angolo", 21.7, 61.7, "Panca contro il muro, per chi gioca o parla piano."),
    ],
    "casa": [
        ("Posto della rete", 15.35, 26.9, "La rete pende davanti alla finestra grande: si ripara seduti, con la luce addosso."),
        ("Navette e galleggianti", 14.2, 27.2, "Gli attrezzi per la rete, a portata di braccio dalla panca."),
        ("Tavolo a ribalta", 19.45, 26.5, "Si chiude contro il muro quando serve spazio; gli sgabelli vanno sotto."),
        ("Mantelle cerate", 14.25, 28.8, "Sgocciolano su una vaschetta di pietra, non sulle assi."),
        ("Letto chiuso", 14.8, 31.0, "Una nicchia con la tenda tiene il caldo. Sotto ci sono i cassetti."),
        ("Scala ripida", 16.55, 31.5, "Porta alla stanza di sopra e occupa meno di un metro."),
        ("Culla appesa", 18.0, 29.6, "Pende dalla trave vicino al fuoco: la si dondola mentre si lavora."),
        ("Focolare d'angolo", 19.9, 31.4, "Rialzato, con il pesce ad affumicare sotto la cappa e la legna davanti."),
        ("Acqua e stoviglie", 20.2, 28.8, "La giara e il secchio su un ripiano di pietra, le ciotole sopra."),
    ],
    "rimessa": [
        ("Barca", 35.5, 13.4, "Davanti al suo arco e larga meno della luce: finita, esce senza girare."),
        ("Guide unte", 35.5, 9.6, "Due travi portano la barca fuori, verso lo scivolo."),
        ("Argano", 35.5, 17.1, "Sull'asse delle guide: tira a secco le barche da riparare."),
        ("Rastrelliera delle assi", 29.95, 13.4, "Le assi lunghe entrano dritte dall'altro arco e restano in ordine di misura."),
        ("Cassa del vapore", 31.6, 16.9, "Ammorbidisce le assi. È a pochi passi dalla barca, perché si piegano finché sono calde."),
        ("Sesti appesi", 31.8, 14.0, "Le sagome delle costole, una per ogni barca: stanno in alto perché servono di rado."),
        ("Banco e attrezzi", 38.2, 13.6, "Sul lato della barca, con asce, pialle e succhielli in fila."),
        ("Mezzo modello", 38.4, 13.7, "Lo scafo in piccolo da cui il carpentiere prende le misure."),
        ("Pece e stoppa", 38.0, 16.4, "Per chiudere le fessure, lontane dal fuoco del vapore."),
        ("Remi finiti", 29.85, 10.75, "Vicino all'uscita, pronti per chi li ritira."),
    ],
    "loggia": [
        ("Banco della pulitura", 10.4, 13.4, "Di pietra, con il labbro che ferma l'acqua. Le ceste piene stanno sotto."),
        ("Sbarra dei pesci grandi", 13.4, 16.1, "I tonni sgocciolano in una canaletta che va alla fontana."),
        ("Fontana di sorgente", 16.5, 16.1, "L'acqua esce dalla rupe: qui si lava il pesce."),
        ("Canale di scolo", 16.5, 13.0, "Corre sull'asse di un pilastro, coperto dove si passa, ed esce dalla bocca nel muro della banchina."),
        ("Vasche del sale", 19.7, 16.1, "Il pesce lavato si copre di sale."),
        ("Botola con paranco", 18.9, 14.6, "Le botti salgono al deposito del sale, sopra le volte."),
        ("Botti pronte", 22.3, 16.0, "Pesce salato in attesa di salire."),
        ("Banco della vendita", 22.6, 12.9, "Vicino alla porta del porto, da dove arriva chi compra."),
        ("Stadera", 22.4, 14.1, "Pesa il pesce davanti a chi lo compra."),
    ],
}


EDIFICIO = {"locanda": "Locanda", "casa": "Casa 2", "rimessa": "Rimessa delle barche", "loggia": "Loggia del pesce"}


def reticola(v, f):
    """Divide i quadrilateri in quadretti non più lunghi di MAGLIA; restituisce triangoli e normali."""
    tri = []
    for q in f:
        p = np.array([v[i] for i in q], float)
        n = max(1, math.ceil(max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[3])) / MAGLIA))
        m = max(1, math.ceil(max(np.linalg.norm(p[3] - p[0]), np.linalg.norm(p[2] - p[1])) / MAGLIA))
        s, t = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1), indexing="ij")
        s, t = s[..., None], t[..., None]
        g = (1 - s) * (1 - t) * p[0] + s * (1 - t) * p[1] + s * t * p[2] + (1 - s) * t * p[3]
        a, b, c, d = g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]
        tri.append(np.stack([a, b, c, d], 2).reshape(-1, 4, 3))
    return np.concatenate(tri)


def costruisci(s, uscita, nome):
    """Crea la scena, calcola la luce su ogni quadretto e scrive il modello illuminato."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    materiali = {}

    def materiale(colore, luce):
        k = (tuple(round(c, 3) for c in colore), luce)
        if k not in materiali:
            m = bpy.data.materials.new("m")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*colore, 1)
            b.inputs["Roughness"].default_value = 1
            b.inputs["Specular IOR Level"].default_value = 0
            if luce:
                b.inputs["Emission Color"].default_value = (*colore, 1)
                b.inputs["Emission Strength"].default_value = luce * 0.1
            materiali[k] = m
        return materiali[k]

    # solidi che fanno ombra
    vv, ff, mm = [], [], []
    quadri, tinte, lume, chi = [], [], [], []
    ordine = {}
    for k_pezzo, (v, f, col, luce) in enumerate(s.pezzi):
        if luce == 0:
            k = len(vv)
            vv += v
            ff += [tuple(k + i for i in q) for q in f]
            m = materiale(tuple(round(c * 40) / 40 if c > 0.1 else round(c * 100) / 100 for c in col), 0)
            mm += [ordine.setdefault(m, len(ordine))] * len(f)
        g = reticola(v, f)
        quadri.append(g)
        tinte.append(np.tile(col, (len(g), 1)))
        lume.append(np.full(len(g), luce))
        chi.append(np.full(len(g), k_pezzo))
    me = bpy.data.meshes.new("solidi")
    me.from_pydata(vv, [], [tuple(dict.fromkeys(q)) for q in ff])
    for m in ordine:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mm)
    me.update()
    sol = bpy.data.objects.new("solidi", me)
    sc.collection.objects.link(sol)

    quadri, tinte, lume = np.concatenate(quadri), np.concatenate(tinte), np.concatenate(lume)
    # quadretti staccati e un po' rientrati: così la luce non si legge dentro gli spigoli
    c = quadri.mean(1, keepdims=True)
    d1, d2 = quadri[:, 2] - quadri[:, 0], quadri[:, 3] - quadri[:, 1]
    nor = np.cross(d1, d2)
    nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
    piccoli = c + (quadri - c) * 0.86 + nor[:, None] * 0.004
    n = len(piccoli)
    print(nome, "quadretti", n, flush=True)
    bm = bpy.data.meshes.new("luce")
    bm.vertices.add(n * 4)
    bm.vertices.foreach_set("co", piccoli.reshape(-1).astype("f4"))
    bm.loops.add(n * 4)
    bm.loops.foreach_set("vertex_index", np.arange(n * 4, dtype="i4"))
    bm.polygons.add(n)
    bm.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype="i4"))
    bm.update(calc_edges=True)
    bianco = materiale((0.8, 0.8, 0.8), 0)
    bm.materials.append(bianco)
    bm.attributes.new("luce", "FLOAT_COLOR", "CORNER")
    bm.color_attributes.active_color = bm.color_attributes["luce"]
    o = bpy.data.objects.new("luce", bm)
    sc.collection.objects.link(o)
    for a in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
        setattr(o, a, False)

    # luce: cielo, sole, fuochi
    w = bpy.data.worlds.new("cielo")
    w.use_nodes = True
    sf = w.node_tree.nodes["Background"]
    sf.inputs[0].default_value = (0.10, 0.16, 0.34, 1) if s.sera else (0.60, 0.78, 1.0, 1)
    sf.inputs[1].default_value = 0.6 if s.sera else 4.0
    sc.world = w
    if not s.sera:
        so = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
        so.data.energy, so.data.angle, so.data.color = 9, 0.02, (1.0, 0.87, 0.68)
        alt, az = {"locanda": (34, 24), "casa": (36, 18), "rimessa": (44, -40), "loggia": (30, 30)}[s.nome]
        so.rotation_euler = (math.radians(90 - alt), 0, math.radians(az))  # sole dal mare, verso la rupe
        so.rotation_euler = Vector((math.sin(math.radians(az)), math.cos(math.radians(az)), -math.tan(math.radians(alt)))).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(so)
    for tipo, dove, watt, col, r in s.luci:
        lu = bpy.data.objects.new("lume", bpy.data.lights.new("lume", tipo))
        lu.data.energy, lu.data.color, lu.data.shadow_soft_size = watt, col, r
        lu.location = dove
        sc.collection.objects.link(lu)

    # misura dei passaggi e giro della telecamera sullo stesso modello
    bpy.context.view_layer.update()
    o.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def raggio(da, verso, lungo):
        da, verso = Vector(da), Vector(verso).normalized()
        ok, p, *_ = sc.ray_cast(dg, da, verso, distance=lungo)
        return (p - da).length if ok else lungo

    z = P.EDIFICI[EDIFICIO[s.nome]][4]
    passaggi = {}
    for k, (minimo, punti) in PASSAGGI[s.nome].items():
        stretto, dove = 99, None
        for a, b in zip(punti, punti[1:]):
            a, b = Vector((*a, z)), Vector((*b, z))
            d = (b - a).normalized()
            lato = Vector((-d.y, d.x, 0))
            for i in range(int((b - a).length / 0.1) + 1):
                p = a + d * 0.1 * i
                for h in (0.35, 0.7, 1.1, 1.6):
                    q = p + Vector((0, 0, h))
                    t = raggio(q, lato, 6) + raggio(q, -lato, 6)
                    if t < stretto:
                        stretto, dove = t, (round(p.x, 1), round(p.y, 1), h)
        passaggi[k] = [round(stretto, 2), minimo]
        print("   ", "OK" if stretto >= minimo else "NO", k, round(stretto, 2), "minimo", minimo, dove)
    tratto, (gira, secondi) = GIRI[nome]
    g = T.percorso([(nome, tratto)], raggio, z)
    n0, n1 = len(g["x"]), int(secondi * T.FPS)
    g["piedi"], g["quota"] = [z] * n0, [z] * n0
    for k in ("x", "y", "piedi", "quota", "corpo", "vel"):
        g[k] = g[k] + [0.0 if k == "vel" else g[k][-1]] * n1
    fine = g["vista"][-1]
    g["vista"] = g["vista"] + [fine + math.radians(gira) * (0.5 - 0.5 * math.cos(math.pi * (i + 1) / n1)) for i in range(n1)]
    foto, minimo, coperto = T.segui(g, "proposta", raggio)
    print("   giro", round(len(foto) / T.FPS, 1), "s, telecamera al più vicino", round(minimo, 2), "m, Wren coperto in", coperto, "fotogrammi")
    o.hide_viewport = False

    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 256
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 5
    sc.cycles.sample_clamp_indirect = 6
    sc.render.bake.target = "VERTEX_COLORS"
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True
    sc.render.bake.use_pass_color = False
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="DIFFUSE")
    luce = np.zeros(n * 16, "f4")
    bm.attributes["luce"].data.foreach_get("color", luce)
    luce = luce.reshape(n, 4, 4)[..., :3]
    # vertici in comune sullo stesso piano dello stesso pezzo: una luce sola, senza grana
    chiave = np.concatenate([np.repeat(np.concatenate(chi), 4)[:, None], np.round(quadri.reshape(-1, 3) * 500), np.round(np.repeat(nor, 4, 0) * 3)], 1).astype("i8")
    _, inv = np.unique(chiave, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    conta = np.bincount(inv)
    piatta = luce.reshape(-1, 3)
    for _ in range(3):
        piatta = np.stack([np.bincount(inv, piatta[:, i])[inv] / conta[inv] for i in range(3)], 1)
        q4 = piatta.reshape(n, 4, 3)
        piatta = (q4 * 0.6 + q4.mean(1, keepdims=True) * 0.4).reshape(-1, 3) if _ < 2 else piatta
    luce = piatta.reshape(n, 4, 3)
    # gli angoli in ombra piena di un altro pezzo prendono la media del quadretto
    med = np.median(luce, axis=1, keepdims=True)
    luce = np.maximum(luce, med * 0.55)
    col = luce * tinte[:, None]
    acceso = lume > 0
    col[acceso] = (tinte[acceso] * lume[acceso, None])[:, None]
    # posizioni e colori in fila, quattro vertici per quadretto
    with open(f"{uscita}/{nome}.bin", "wb") as f:
        f.write(quadri.astype("<f4").tobytes())
        f.write(col.astype("<f4").tobytes())
    json.dump(dict(fps=T.FPS, foto=foto, passaggi=passaggi, z=z, soglia=P.EDIFICI[EDIFICIO[s.nome]][2], sera=s.sera, oggetti=OGGETTI[s.nome],
                   luci=[(list(d), w, list(c)) for _, d, w, c, _ in s.luci]), open(f"{uscita}/{nome}.json", "w"), ensure_ascii=False)


STANZE = {"locanda": locanda, "locanda-sera": lambda: locanda(True), "casa": casa, "rimessa": rimessa, "loggia": loggia}

if __name__ == "__main__":
    for quale in sys.argv[2:] or STANZE:
        costruisci(STANZE[quale](), sys.argv[1], quale)
