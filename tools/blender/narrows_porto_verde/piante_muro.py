"""Le piante delle fessure: armeria, finocchio marino, felce marina e muschio, ognuna in tre forme e tre livelli di dettaglio.

    python3 piante_muro.py USCITA.glb

Ogni pianta nasce nell'origine con la parete dietro (y positivo) e il cielo in alto (z): la radice sta nella fessura.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

from pianta_viva import SU, Pianta, a_caso, curva, esporta

USCITA = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)


def armeria(nome, seme, R, fiori):
    """Cuscino fitto di rosette ad ago e teste di fiori rosa su steli nudi."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    asse = Vector((0, -0.62, 0.78)).normalized()
    quante = int(84 * (R / 0.10) ** 1.6)
    punti = []
    for i in range(quante):
        z = 1 - 1.15 * (i + 0.5) / quante
        a = i * 2.39996 + r.normal(0, 0.25)
        q = math.sqrt(max(1 - z * z, 0))
        n = Vector((q * math.cos(a), q * math.sin(a), z))
        n.rotate(SU.rotation_difference(asse))
        p = Vector((n.x * R * 1.20, n.y * R * 0.92, n.z * R * 0.62)) * r.uniform(0.80, 1.06)
        if p.y < 0.012:
            punti.append((p, n))
    for i in range(0, len(punti), 5):  # il cuore scuro di foglie vecchie: tra una rosetta e l'altra non si vede il muro
        n = punti[i][1]
        c, lato = punti[i][0] * 0.60, n.cross(a_caso(r)).normalized()
        alto, h = n.cross(lato), R * 0.33
        for k in range(3):
            P.foglia(k, [(c - alto * h, n, lato), (c + alto * h, n, lato)], h * 2, "muschio_a", 1.1, 0.85, (0, 0), (0.55, 0.55))
    for i, (p, n) in enumerate(punti):
        eta = 1.0 if r.random() < 0.07 else r.uniform(0, 0.25)
        tono = r.uniform(1.4, 2.0)
        for j in range(16):
            d = (n * r.uniform(0.35, 1.3) + a_caso(r) * 0.85).normalized()
            if d.dot(n) < 0.05:
                d = (d + n * 0.5).normalized()
            l = r.uniform(0.030, 0.052) * (0.8 + 2.0 * R)
            for k in range(3):
                if (k == 1 and j % 2) or (k == 2 and j % 5):
                    continue
                assi = curva(p - n * 0.016, d, l, (3, 2, 1)[k], SU * 0.35, np.random.default_rng(seme * 977 + i * 31 + j), 0.10)
                P.foglia(k, assi, 0.0040 * (1, 1.8, 4.0)[k], "lama", tono * r.uniform(0.85, 1.15), eta, (0.0, 0.05), (0.12, 1.0))
    for i in range(fiori):
        p, n = punti[int(r.integers(max(int(len(punti) * 0.62), 1)))]
        secco = r.random() < 0.18
        l = r.uniform(0.055, 0.125) * (0.7 + 3 * R)
        assi = curva(p, (n * 0.8 + SU * 0.5 + a_caso(r) * 0.35), l, 5, SU * 0.8, r, 0.12)
        for k in range(3):
            tratti = (assi, assi[::2] + assi[-1:], [assi[0], assi[-1]])[k]
            P.foglia(k, tratti, 0.0022 * (1, 1.4, 2.2)[k], "stelo", 1.1, 0.0, (0.05, 1.0), (0.35, 1.0))
            if k == 0:
                P.foglia(k, [(q, s, m) for q, m, s in tratti], 0.0022, "stelo", 1.1, 0.0, (0.05, 1.0), (0.35, 1.0))
        cima = assi[-1][0]
        su = (assi[-1][0] - assi[-2][0]).normalized()
        testa = r.uniform(0.0095, 0.0145) * (0.75 if secco else 1)
        for k, (n_f, largo) in enumerate(((17, 0.0140), (8, 0.0215), (3, 0.0310))):
            for j in range(n_f):
                z = 1 - 1.25 * (j + 0.4) / n_f
                a = j * 2.39996 + i
                q = math.sqrt(max(1 - z * z, 0))
                m = Vector((q * math.cos(a), q * math.sin(a), z)); m.rotate(SU.rotation_difference(su))
                c = cima + su * testa * 0.3 + m * testa * r.uniform(0.72, 1.12)
                m = (m + a_caso(r) * (0.55, 0.40, 0.2)[k]).normalized()  # ogni fiorellino guarda un po' dove vuole
                lato = m.cross(a_caso(r)).normalized(); alto = m.cross(lato)
                h = largo * r.uniform(0.85, 1.1) * (0.72 if secco else 1) / 2
                if k == 0 and not secco:  # da vicino i petali sono veri: cinque, a coppa, staccati
                    for e in range(5):
                        b = e * 1.2566 + j
                        fuori = lato * math.cos(b) + alto * math.sin(b)
                        via, traverso = (fuori * 0.80 + m * 0.60).normalized(), m.cross(fuori).normalized()
                        P.foglia(0, [(c, (m - fuori * 0.6).normalized(), traverso), (c + via * h * 1.02, (m - fuori * 0.35).normalized(), traverso)], h * 0.80, "petalo", r.uniform(0.95, 1.35), 0.0, (1.0, 1.0), (0.45 + 0.3 * max(z, 0), 0.65 + 0.35 * max(z, 0)))
                    continue
                P.foglia(k, [(c - alto * h, (m - alto * 0.3).normalized(), lato), (c + alto * h, (m + alto * 0.3).normalized(), lato)], h * 2,
                         "fiore_secco" if secco else ("fiore_a", "fiore_b")[j % 2], r.uniform(0.62, 1.20) * (0.72 + 0.33 * z), 0.0, (1.0, 1.0), (0.35 + 0.65 * max(z, 0),) * 2)
    P.finisci()


def finocchio(nome, seme, R, gambi):
    """Foglie carnose che si aprono a tre e ancora a tre, lucide, ricadenti dalla fessura."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    for i in range(gambi):
        a, su = r.uniform(-1.5, 1.5), r.uniform(-0.35, 1.0)
        d = Vector((math.sin(a) * 1.0, -math.cos(a) * 0.9 - 0.25, su)).normalized()
        l = R * r.uniform(0.35, 0.95)
        eta = 0.9 if r.random() < 0.05 else r.uniform(0, 0.18)
        tono = r.uniform(1.25, 1.95)
        gambo = curva((r.normal(0, 0.012), -0.004, r.normal(0, 0.006)), d, l, 5, -SU * 0.55, r, 0.18)
        for k in range(3):
            P.foglia(k, (gambo, gambo[::2] + gambo[-1:], [gambo[0], gambo[-1]])[k], 0.0032 * (1, 1.2, 1.6)[k], "stelo", 1.5, 0, (0, 0.5), (0.10, 0.85), 1, 0.3)
        nodi = [(gambo[3], 0.8), (gambo[-1], 1.0)] if l > 0.09 else [(gambo[-1], 1.0)]
        for (p, n, lato), scala in nodi:
            avanti = n.cross(lato).normalized()
            avanti = avanti if avanti.dot(gambo[-1][0] - gambo[0][0]) > 0 else -avanti
            for b in (-1, 0, 1):
                db = (avanti * (1.0 if b == 0 else 0.55) + lato * b * 0.85 + n * r.normal(0.1, 0.25)).normalized()
                ramo = curva(p, db, R * r.uniform(0.11, 0.19) * scala, 2, SU * 0.25, r, 0.1)
                P.foglia(0, ramo, 0.0028, "stelo", 1.7, 0, (0.5, 0.65), (0.8, 0.95), 1, 0.3)
                q, m, s = ramo[-1]
                av = (ramo[-1][0] - ramo[0][0]).normalized()
                for g in (-1, 0, 1):
                    dg = (av * (1.0 if g == 0 else 0.50) + s * g * 0.88 + m * r.normal(0.12, 0.22)).normalized()
                    lf = R * r.uniform(0.13, 0.22) * scala * (1.12 if g == 0 else 1)
                    seme_f = int(r.integers(1 << 30))
                    for k in range(3):
                        if k == 2 and g != 0:
                            continue
                        assi = curva(q if k < 2 else p, dg if k < 2 else db, lf * (1, 1, 1.5)[k], (4, 2, 1)[k], SU * 0.75 - av * 0.1, np.random.default_rng(seme_f), 0.10)
                        P.foglia(k, assi, lf * 0.165 * (1, 1.15, 2.6)[k], "carnosa", tono * r.uniform(0.85, 1.15), eta, (0.65, 1.0), (0.65, 1.0), (2, 1, 1)[k], (0.45, 0.0, 0.0)[k], 0.2)
    P.finisci()


def felce(nome, seme, R, fronde):
    """Fronde arcuate con foglioline spesse e lucide a coppie sulla costa bruna."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    for i in range(fronde):
        a = -1.45 + 2.9 * (i + r.uniform(0.2, 0.8)) / fronde
        d = Vector((math.sin(a), -r.uniform(0.30, 1.0), 0.55 + 1.25 * math.cos(a) * r.uniform(0.6, 1.0))).normalized()
        l = R * r.uniform(0.6, 1.0)
        passi = 10
        asse = curva((r.normal(0, 0.008), -0.004, 0), d, l, passi, -SU * r.uniform(0.25, 0.8) - Vector((0, 0.3, 0)), r, 0.08)
        eta = 0.95 if r.random() < 0.08 else r.uniform(0, 0.15)
        tono = r.uniform(1.35, 1.95)
        for k in range(3):
            P.foglia(k, (asse, asse[::2], [asse[0], asse[5], asse[-1]])[k], 0.0024 * (1, 1.2, 1.5)[k], "stelo", 0.75, 0, (0, 0.6), (0.2, 0.9), 1, 0.3)
        coppie = max(int(l / 0.0145), 7)
        for j in range(coppie):
            t = 0.16 + 0.82 * j / (coppie - 1)
            u = t * passi
            b = min(int(u), passi - 1)
            p = asse[b][0].lerp(asse[b + 1][0], u - b)
            n, s = asse[b][1], asse[b][2]
            n = n if n.y < 0.3 or n.z > 0 else -n
            av = (asse[b + 1][0] - asse[b][0]).normalized()
            lung = 0.029 * (R / 0.20) ** 0.5 * (min(t / 0.30, 1) ** 0.5) * (1 - max(t - 0.45, 0) / 0.62) ** 0.9 * r.uniform(0.9, 1.1)
            for v in (-1, 1):
                dp = (s * v + av * (0.30 + 0.5 * t) + n * r.normal(0.10, 0.10)).normalized()
                lp = dp.cross(n).normalized()
                m = lp.cross(dp).normalized()
                m = m if m.dot(n) > 0 else -m
                pezzo = "pinna_" + "abc"[int(r.integers(3))]
                for k in range(3):
                    if k == 2 and j % 2:
                        continue
                    passi_f = (3, 1, 1)[k]
                    assi = [(p + dp * lung * q / passi_f - m * lung * 0.16 * (q / passi_f) ** 2 + m * 0.001, (m + dp * 0.35 * q / passi_f).normalized(), lp) for q in range(passi_f + 1)]
                    P.foglia(k, assi, lung * 0.44 * (1, 1, 1.9)[k], pezzo, tono * r.uniform(0.9, 1.1), eta, (0.05 + 0.5 * t, 0.1 + 0.6 * t), (0.45 + 0.4 * t, 0.7 + 0.3 * t), (2, 1, 1)[k], (0.10, 0, 0)[k], 0.15)
    P.finisci()


def muschio(nome, seme, lungo, quanti):
    """Fila di cuscinetti lungo una fuga, con i fili delle capsule in controluce."""
    r, P = np.random.default_rng(seme), Pianta(nome)
    for i in range(quanti):
        c = Vector((r.uniform(-0.5, 0.5) * lungo, 0.004, r.normal(0, 0.008)))
        raggio = r.uniform(0.008, 0.024) * (1 - 0.5 * abs(c.x) / lungo)
        tono, eta = r.uniform(0.9, 1.6), r.uniform(0, 0.35)
        for k, (n_c, largo) in enumerate(((26, 0.95), (9, 1.5), (3, 2.2))):
            for j in range(n_c):
                z = 1 - 1.0 * (j + 0.3) / n_c
                a, q = j * 2.39996 + i, math.sqrt(max(1 - z * z, 0))
                n = Vector((q * math.cos(a), -z, q * math.sin(a)))
                p = c + Vector((n.x * 1.25, n.y * 0.75, n.z * 0.85)) * raggio
                lato = n.cross(a_caso(r)).normalized(); alto = n.cross(lato); h = raggio * largo * 0.5
                if j % 3 == 1:  # uno su tre sta ritto: il profilo e' di ciuffi, non di sasso liscio
                    p, alto = p + n * h * 0.35, (n + alto * 0.35).normalized()
                P.foglia(k, [(p - alto * h, (n - alto * 0.3).normalized(), lato), (p + alto * h, (n + alto * 0.3).normalized(), lato)], h * 2, ("muschio_a", "muschio_b")[j % 2],
                         tono * r.uniform(0.8, 1.2), eta, (0, 0), (0.45 + 0.55 * z,) * 2)
        if r.random() < 0.65:
            for j in range(int(r.integers(8, 20))):
                p = c + Vector((r.normal(0, 0.6), -0.45, r.normal(0, 0.4))) * raggio
                l = r.uniform(0.012, 0.022)
                s_ = int(r.integers(1 << 30))
                for k in range(2):
                    if k and j % 2:
                        continue
                    P.foglia(k, curva(p, (r.normal(0, 0.35), -0.6, 0.75), l, (3, 1)[k], SU * 0.5, np.random.default_rng(s_), 0.1), 0.0030 * (1, 1.6)[k], "seta", r.uniform(0.8, 1.2), 0, (0, 0.35), (0.4, 1.0))
    P.finisci()


for i, (R, fiori) in enumerate(((0.120, 48), (0.170, 84), (0.085, 20))):
    armeria("armeria_" + "abc"[i], 11 + i, R, fiori)
for i, (R, gambi) in enumerate(((0.18, 32), (0.24, 46), (0.13, 18))):
    finocchio("finocchio_" + "abc"[i], 21 + i, R, gambi)
for i, (R, fronde) in enumerate(((0.19, 19), (0.25, 26), (0.13, 12))):
    felce("felce_" + "abc"[i], 31 + i, R, fronde)
for i, (lungo, quanti) in enumerate(((0.26, 30), (0.46, 54), (0.11, 12))):
    muschio("muschio_" + "abc"[i], 41 + i, lungo, quanti)
esporta(USCITA)
