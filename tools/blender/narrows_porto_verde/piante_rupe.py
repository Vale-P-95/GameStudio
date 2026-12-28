"""Le piante in cima alla rupe: festuca, ginestrone, erica e pino marittimo quasi dritto, ognuna in piu' forme e tre livelli.

    python3 piante_rupe.py USCITA.glb

Ogni pianta nasce nell'origine, con il cielo in alto (z). Il vento di mare viene da y negativo: i cespugli sono piu' bassi da quel lato.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

from pianta_viva import SU, Pianta, a_caso, curva, esporta

USCITA = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
LIBERA = -1e9  # nessuna parete dietro


def giro(a, su):
    return Vector((math.cos(a), math.sin(a), su)).normalized()


def incrocio(P, k, assi, larga, pezzo, tono, eta, vento, luce, piani=2, tonda=None):
    """La stessa striscia girata attorno al suo asse: un rametto pieno da ogni lato. `tonda`: centro da cui la chioma prende luce."""
    for q in range(piani):
        a = math.pi * q / piani
        nuovi = []
        for i, (p, n, l) in enumerate(assi):
            d = l.cross(n)
            n2 = n * math.cos(a) + l * math.sin(a)
            l2 = l * math.cos(a) - n * math.sin(a)
            nuovi.append((p, (n2 * 0.35 + (p - tonda).normalized()).normalized() if tonda else n2, l2))
        P.foglia(k, nuovi, larga, pezzo, tono, eta, vento, luce)


def festuca(nome, seme, R, fili, spighe):
    """Ciuffo di fili sottili che si aprono e ricadono, con qualche culmo di paglia."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_rupe")
    for i in range(fili):
        a, fuori = r.uniform(0, 6.283), r.random() ** 0.6
        p = Vector((math.cos(a), math.sin(a), 0)) * fuori * R * 0.30
        l = R * r.uniform(0.75, 1.55)
        eta = r.uniform(0.7, 1.0) if r.random() < 0.16 else r.uniform(0, 0.25)
        tono, s = r.uniform(0.95, 1.7), int(r.integers(1 << 30))
        for k in range(3):
            if (k == 1 and i % 3) or (k == 2 and i % 9):
                continue
            assi = curva(p, giro(a + r.normal(0, 0.5) * (k == 0), 2.6 - 1.7 * fuori), l, (5, 3, 2)[k], Vector((math.cos(a), math.sin(a), 0)) * 0.55 - SU * (0.5 + 0.9 * fuori),
                         np.random.default_rng(s), 0.12, LIBERA)
            P.foglia(k, assi, 0.0032 * (1, 2.6, 6.5)[k], "filo", tono, eta, (0, 1.0), (0.22, 1.0), piatta=0.7)
    for i in range(spighe):
        a = r.uniform(0, 6.283)
        assi = curva(Vector((math.cos(a), math.sin(a), 0)) * R * 0.12, giro(a, 3.5), R * r.uniform(1.6, 2.2), 5, Vector((0.25, 0.1, -0.35)), r, 0.12, LIBERA)
        for k in range(3):
            if k == 2:  # da lontano i culmi sono fili neri contro il cielo
                continue
            tratti = (assi, assi[::2] + assi[-1:], [assi[0], assi[-1]])[k]
            incrocio(P, k, tratti, R * 0.16 * (1, 1, 1.4)[k], "spiga", 1.5, 0, (0, 1.0), (0.4, 1.0), (2, 1, 1)[k])
    P.finisci()


def cespuglio(P, r, R, alto, quanti, posto, mosso=0.0):
    """Punti e direzioni su una cupola bitorzoluta, piu' bassa verso il mare; `posto(i, p, n, dentro)` ci mette il rametto. `mosso`: quanto la sagoma si rompe in teste diverse."""
    onde = [(a_caso(r) * r.uniform(1.6, 3.4), r.uniform(0, 6.283)) for _ in range(5)]
    gobbe = [(giro(r.uniform(0, 6.283), r.uniform(0.1, 1.6)), r.uniform(0.10, 0.26)) for _ in range(9)]
    for i in range(quanti):
        z = 1 - 0.98 * (i + 0.5) / quanti
        a = i * 2.39996 + r.normal(0, 0.2)
        q = math.sqrt(1 - z * z)
        n = Vector((q * math.cos(a), q * math.sin(a), z))
        forma = 0.86 + sum(h * max(n.dot(g) - 0.72, 0) / 0.28 for g, h in gobbe) + r.normal(0, 0.035)
        forma *= 1 + mosso * sum(math.sin(n.dot(v) + f) for v, f in onde) / 2.4
        dentro = 1.0 if i % 4 else r.uniform(0.55, 0.85)
        mare = 1 - 0.22 * max(-n.y, 0) * z
        p = Vector((n.x * R, n.y * R, n.z * alto * mare)) * forma * dentro
        p.z += alto * 0.05
        posto(i, p, Vector((n.x / R, n.y / R, n.z / alto)).normalized(), dentro)


def ginestrone(nome, seme, R, alto, quanti, fioriti):
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_rupe")
    macchie = [giro(r.uniform(0, 6.283), r.uniform(0.2, 1.4)) for _ in range(5)]
    for i in range(int(9 + R * 6)):
        a = r.uniform(0, 6.283)
        assi = curva((0.05 * math.cos(a), 0.05 * math.sin(a), -0.03), giro(a, r.uniform(0.5, 1.6)), alto * r.uniform(0.6, 0.85), 5, SU * 0.5, r, 0.35, LIBERA)
        for k in range(2):
            incrocio(P, k, (assi, assi[::2] + assi[-1:])[k], 0.022, "stelo", 0.9, 0.5, (0, 0.2), (0.25, 0.45))

    def rametto(i, p, n, dentro):
        d = (n + SU * 0.30 + a_caso(r) * 0.60).normalized()
        l = r.uniform(0.15, 0.24) * (0.75 + 0.35 * R)
        if r.random() < 0.10 and n.z > 0.15:  # getti dell'anno che escono dalla sagoma
            l *= r.uniform(1.5, 2.3)
            p = p + d * l * 0.42
        base = p - d * l * 0.75
        tono, eta = r.uniform(1.4, 2.0), (r.uniform(0.6, 1) if r.random() < 0.05 else r.uniform(0, 0.12))
        luce = (0.15, (0.55 if dentro < 1 else 0.8) + 0.2 * max(n.z, 0))
        s = int(r.integers(1 << 30))
        for k in range(3):
            if (k == 1 and i % 3 == 0) or (k == 2 and i % 4):
                continue
            assi = curva(base, d, l * (1, 1.12, 1.7)[k], (2, 1, 1)[k], SU * 0.25, np.random.default_rng(s), 0.15, LIBERA)
            incrocio(P, k, assi, l * 0.60 * (1, 1.45, 2.1)[k], "ginestrone_" + "ab"[i % 2], tono, eta, (0.1, 0.6), luce, 2, Vector((0, 0, alto * 0.1)))
        if dentro == 1 and p.z > alto * 0.18 and r.random() < fioriti * (2.3 if any(n.dot(m) > 0.80 for m in macchie) else 0.10):
            quanti_f = int(r.integers(7, 15))
            for j in range(quanti_f):
                t = r.uniform(0.45, 1.0)
                c = base + d * l * t
                v = (d.cross(a_caso(r)).normalized() + d * 0.35 + n * 0.3).normalized()
                lato = v.cross(a_caso(r)).normalized()
                fronte = lato.cross(v)
                fronte = fronte if fronte.dot(n) > 0 else -fronte
                h = r.uniform(0.018, 0.026)
                c = c + v * 0.006
                for k in range(3):
                    if (k == 1 and j % 2) or (k == 2 and (j % 5 or i % 2)):
                        continue
                    g = h * (1, 1.45, 2.8)[k]
                    P.foglia(k, [(c, (fronte + n).normalized(), lato), (c + v * g, (fronte + n + v * 0.4).normalized(), lato)], g, "fiore_ginestrone", r.uniform(0.80, 1.10), 0, (0.6, 0.6), (0.7, 1.0), 1)

    cespuglio(P, r, R, alto, quanti, rametto, 0.30)
    P.finisci()


def erica(nome, seme, R, alto, quanti):
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_rupe")

    def spiga(i, p, n, dentro):
        d = (n * 0.55 + SU * 0.9 + a_caso(r) * 0.30).normalized()
        l = r.uniform(0.13, 0.21) * (0.8 + 0.5 * alto)
        s, tono = int(r.integers(1 << 30)), r.uniform(1.0, 1.8)
        eta = r.uniform(0.7, 1.0) if r.random() < 0.10 else 0.0
        for k in range(3):
            if (k == 1 and i % 3 == 0) or (k == 2 and i % 4):
                continue
            assi = curva(p - d * l * 0.62, d, l, (2, 1, 1)[k], SU * 0.2, np.random.default_rng(s), 0.2, LIBERA)
            incrocio(P, k, assi, l / 3 * (1, 1.35, 2.3)[k], "erica_" + "ab"[i % 2], tono, eta, (0.05, 0.7), (0.12, 0.85 + 0.15 * max(n.z, 0)), 2, Vector((0, 0, -alto * 0.3)))

    cespuglio(P, r, R, alto, quanti, spiga)
    P.finisci()


def pino(nome, seme, alto, pende, chioma, rado=0.66, larga=1.0):
    """Pino marittimo adulto: tronco quasi dritto, monconi secchi sotto, palchi che salgono in punta, aghi a ciuffi."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_alte", "corteccia")
    n = 22
    fase, verso = r.uniform(0, 6.28), r.uniform(0, 6.28)
    tronco = []
    for i in range(n + 1):
        t = i / n
        ondeggia = 0.09 * math.sin(t * 5.2 + fase) * t * (1 - 0.4 * t)
        fuori = math.tan(math.radians(pende)) * alto * t * (1 - 0.35 * t)
        tronco.append(Vector((math.cos(verso) * fuori + ondeggia, math.sin(verso) * fuori + ondeggia * 0.6, alto * t - 0.12)))
    grosso = alto * 0.021
    raggi = [grosso * ((1 - i / n) ** 0.75 * 0.93 + 0.07) * (1 + 0.55 * math.exp(-i / n * 26)) for i in range(n + 1)]
    for k, (lati, passo) in enumerate(((14, 1), (9, 2), (6, 4))):
        idx = list(range(0, n, passo)) + [n]
        P.tubo(k, [tronco[i] for i in idx], [raggi[i] for i in idx], lati, (0, 0.25), 1, 1.1)

    def punto(t):
        i = min(int(t * n), n - 1)
        return tronco[i].lerp(tronco[i + 1], t * n - i), raggi[i]

    centro = Vector((tronco[-1].x, tronco[-1].y, alto * (chioma + 1) * 0.5))
    ciuffi = []

    def ramo(p, d, l, grosso_r, livello, vento):
        passi = 6 if livello == 0 else 2
        assi = curva(p, d, l, passi, SU * (0.22 if livello == 0 else 0.55), r, 0.34, LIBERA)
        punti = [a[0] for a in assi]
        rag = [max(grosso_r * (1 - 0.82 * i / passi), 0.006) for i in range(passi + 1)]
        for k in range(3 if livello == 0 else 2):
            idx = (list(range(passi + 1)), list(range(0, passi, 2)) + [passi], [0, passi])[k]
            P.tubo(k, [punti[i] for i in idx], [rag[i] for i in idx], ((6, 4, 3) if livello == 0 else (3, 3))[k], vento, 1, 0.8)
        fine = (assi[-1][0] - assi[-2][0]).normalized()
        if livello == 0:
            figli = max(int(l * 6.2), 4)
            for j in range(figli):
                t = 0.34 + 0.66 * (j + r.uniform(0.2, 0.8)) / figli
                i = min(int(t * passi), passi - 1)
                q = punti[i].lerp(punti[i + 1], t * passi - i)
                asse = (punti[i + 1] - punti[i]).normalized()
                lato = asse.cross(SU).normalized() * (1 if j % 2 else -1)
                ramo(q, asse * 0.75 + lato * r.uniform(0.55, 1.05) + SU * r.uniform(-0.05, 0.30), l * r.uniform(0.28, 0.46) * (1.15 - 0.45 * t), grosso_r * 0.42, 1, (vento[1] * 0.6, vento[1]))
        else:
            for t in (0.36, 0.62, 0.84):
                i = min(int(t * passi), passi - 1)
                ciuffi.append((punti[i].lerp(punti[i + 1], t * passi - i), (fine + a_caso(r) * 0.75 + SU * 0.25).normalized(), vento[1]))
        ciuffi.append((punti[-1] - fine * 0.05, (fine + SU * 0.2).normalized(), vento[1]))

    palchi = int((1 - chioma) * alto / rado)
    for w in range(palchi):
        t = chioma + (0.985 - chioma) * (w + r.uniform(-0.2, 0.2)) / (palchi - 1)
        t = min(max(t, chioma), 0.985)
        u = (t - chioma) / (1 - chioma)
        l = alto * 0.31 * (0.72 + 0.6 * u if u < 0.35 else 0.93 * (1 - ((u - 0.35) / 0.70) ** 1.7)) + 0.25
        l *= 1.18 * larga * r.uniform(0.72, 1.18)
        for j in range(int(r.integers(2, 5))):
            a = w * 2.1 + j * 6.283 / 4.5 + r.normal(0, 0.3)
            p, rr = punto(t)
            ramo(p, giro(a, -0.02 + 0.55 * u ** 1.6 + r.normal(0, 0.10)), l * r.uniform(0.70, 1.12), rr * r.uniform(0.32, 0.48), 0, (0.2, 0.7))
    ciuffi.append((tronco[-1] - SU * 0.1, SU, 0.8))
    for j in range(9):  # rami secchi spezzati sotto la chioma
        p, rr = punto(chioma * r.uniform(0.45, 0.98))
        a = r.uniform(0, 6.283)
        assi = curva(p, giro(a, r.uniform(-0.15, 0.3)), r.uniform(0.12, 0.65), 3, -SU * 0.2, r, 0.3, LIBERA)
        for k in range(2):
            P.tubo(k, [q[0] for q in assi], [0.022, 0.017, 0.012, 0.005], (5, 3)[k], (0, 0), 1, 0.8)
    for i, (p, d, v) in enumerate(ciuffi):
        fondo = min((p - centro).length / (alto * 0.30), 1)
        su = 0.5 + 0.5 * max(min((p.z - centro.z) / (alto * 0.3) + 0.4, 1), -1)
        luce = (0.25 + 0.30 * fondo, 0.42 + 0.33 * fondo + 0.25 * su)
        tono, eta = r.uniform(1.35, 2.0), (r.uniform(0.5, 0.9) if r.random() < 0.03 else r.uniform(0, 0.10))
        l, s = r.uniform(0.52, 0.76), int(r.integers(1 << 30))
        for k in range(3):
            if (k == 1 and i % 4 == 0) or (k == 2 and i % 4):
                continue
            g = l * (1, 1.2, 2.0)[k]
            assi = curva(p - d * g * 0.12, d, g, 2 if k == 0 and i % 3 == 0 else 1, SU * 0.2, np.random.default_rng(s), 0.1, LIBERA)
            incrocio(P, k, assi, g, "aghi_" + "ab"[i % 2] if k == 0 else "aghi_lontani", tono, eta, (v * 0.8, v), luce, 2, centro - SU * alto * 0.12)
    print("ciuffi", len(ciuffi))
    P.finisci()


for i, (R, fili, spighe) in enumerate(((0.20, 260, 5), (0.27, 360, 9), (0.14, 170, 0))):
    festuca("festuca_" + "abc"[i], 51 + i, R, fili, spighe)
for i, (R, alto, quanti, fioriti) in enumerate(((0.75, 1.15, 1500, 0.40), (0.55, 0.70, 900, 0.50), (0.36, 0.45, 420, 0.25))):
    ginestrone("ginestrone_" + "abc"[i], 61 + i, R, alto, quanti, fioriti)
for i, (R, alto, quanti) in enumerate(((0.36, 0.34, 420), (0.52, 0.42, 720), (0.22, 0.24, 200))):
    erica("erica_" + "abc"[i], 71 + i, R, alto, quanti)
pino("pino_a", 81, 8.4, 2.0, 0.46, 0.60)
pino("pino_b", 86, 6.6, 3.5, 0.38, 0.46)
pino("pino_c", 93, 9.6, 1.2, 0.58, 0.60, 1.15)
pino("pino_d", 97, 5.0, 5.0, 0.26, 0.56, 0.90)
esporta(USCITA)
