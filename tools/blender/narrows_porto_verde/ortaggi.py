"""Gli ortaggi degli orti di The Narrows, a tratti di filare: tre forme e tre livelli ciascuno, piu' il mucchio d'alghe.

    python3 ortaggi.py USCITA.glb

Un tratto e' lungo LUNGO e largo quanto l'aiuola: in scena se ne accostano tanti quanti servono. Nessuno supera il muretto (0,8 m),
che e' li' per ripararli dal sale. La terra e' a quota 0, il cielo in alto (z).
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

import foglie_orto
import pianta_viva
from pianta_viva import SU, Pianta, curva, esporta

pianta_viva.PEZZI = foglie_orto.PEZZI
LIBERA = -1e9
LUNGO, LARGO = 0.90, 0.74


def giro(a, su):
    return Vector((math.cos(a), math.sin(a), su)).normalized()


def larga(P, assi_di, pezzo, largo, tono, eta, vento, luce, cresta, chi):
    """Una foglia larga nei livelli dove `chi` la vuole; lontano ha meno pieghe ed e' un poco piu' grande."""
    for k, (passi, colonne) in enumerate(((5, 4), (3, 2), (2, 1))):
        if chi[k]:
            P.foglia(k, assi_di(passi), largo * (1, 1.12, 1.4)[k], pezzo, tono, eta, vento, luce, colonne, cresta if k < 2 else 0.0, 0.25)


def rosetta(P, r, centro, grande, pezzi, quante, alzata, piega, cresta, cuore=True, vecchie=2):
    """Foglie a giro, le vecchie basse e aperte, le giovani dritte e chiuse a coppa."""
    base = r.uniform(0, 6.28)
    for i in range(quante):
        t = i / (quante - 1)  # 0 fuori, 1 dentro
        a = base + i * 2.399
        su = alzata[0] + (alzata[1] - alzata[0]) * t ** 1.3
        l = grande * (1.0 - 0.45 * t) * r.uniform(0.88, 1.1)
        p = centro + Vector((math.cos(a), math.sin(a), 0)) * grande * 0.10 * (1 - t) + SU * grande * 0.22 * t
        verso_dentro = Vector((-math.cos(a), -math.sin(a), 0))
        s = int(r.integers(1 << 30))
        vecchia = i < vecchie
        assi = lambda n, a=a, su=su, l=l, p=p, s=s, t=t: curva(p, giro(a, su), l, n, verso_dentro * piega * t + SU * (-0.9 * (1 - t)), np.random.default_rng(s), 0.10, LIBERA)
        pezzo = "cavolo_vecchio" if vecchia and pezzi[0].startswith("cavolo") else pezzi[int(r.integers(len(pezzi)))]
        larga(P, assi, pezzo, l * r.uniform(0.80, 0.95), r.uniform(0.82, 1.12) * (0.92 + 0.22 * t), r.uniform(0.0, 0.10) + 0.25 * vecchia, (0, 0.10 * (1 - t)),
              (0.45 + 0.2 * t, 1.0), cresta * (0.6 + t), (True, i % 3 != 1, i % 2 == 0))
    if cuore:  # la palla: foglie chiuse una sull'altra
        for i in range(6):
            a, s = base + i * 1.05, int(r.integers(1 << 30))
            p = centro + Vector((math.cos(a), math.sin(a), 0)) * grande * 0.20 + SU * grande * 0.10
            assi = lambda n, a=a, p=p, s=s: curva(p, giro(a, 2.6), grande * 0.56, n, Vector((-math.cos(a), -math.sin(a), -0.10)) * 2.3, np.random.default_rng(s), 0.04, LIBERA)
            larga(P, assi, "cavolo_a", grande * 0.46, r.uniform(1.05, 1.25), 0, (0, 0), (0.55, 1.0), 0.22, (True, i % 2 == 0, i % 3 == 0))


def posti(r, file, per_fila, mosso):
    for j in range(file):
        for i in range(per_fila):
            if r.random() > 0.06:  # qualcuna l'hanno gia' colta
                yield Vector(((i + 0.5 + 0.25 * (j % 2) - 0.125) / per_fila * LUNGO - LUNGO / 2 + r.normal(0, mosso), ((j + 0.5) / file - 0.5) * LARGO + r.normal(0, mosso), 0.0))


def cavoli(nome, seme):
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_orto")
    for q in posti(r, 2, 2, 0.02):
        rosetta(P, r, q, r.uniform(0.22, 0.29), ("cavolo_a", "cavolo_a", "cavolo_b"), 12, (0.25, 1.9), 1.0, 0.13)
    P.finisci()


def cavolo_marino(nome, seme):
    """Foglie grigio azzurre e carnose, a cespo aperto, e sopra i mazzi di fiori bianchi: cresce da solo sulle spiagge."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_orto")
    for q in posti(r, 2, 2, 0.03):
        g = r.uniform(0.25, 0.32)
        rosetta(P, r, q, g, ("marino_a", "marino_b"), 11, (0.25, 1.5), 0.3, 0.10, cuore=False, vecchie=1)
        for i in range(int(r.integers(4, 7))):
            a, fuori, alto = r.uniform(0, 6.28), g * r.uniform(0.15, 0.75), g * r.uniform(1.05, 1.5)
            cima = q + Vector((math.cos(a) * fuori, math.sin(a) * fuori, alto))
            n = giro(a, 2.4)
            l = n.orthogonal().normalized()
            m = r.uniform(0.085, 0.13)
            for k in range(3):
                if k == 2 and i % 2:
                    continue
                for piano, storto in ((0, 0.0), (1, 0.35)) if k == 0 else ((0, 0.0),):
                    d = n.cross(l) if not piano else (n.cross(l) + n * storto).normalized()
                    o = m * (1, 1.1, 1.5)[k]
                    c = cima - SU * 0.018 * piano
                    P.foglia(k, [(c - d * o * 0.5, n, l), (c + n * o * 0.16, n, l), (c + d * o * 0.5, n, l)], o, "fiori", r.uniform(0.85, 1.1), 0, (0.25, 0.25), (0.9, 1.0), 2 if k == 0 else 1, 0.14)
            if i < 4:
                P.foglia(0, [(q + SU * 0.04, giro(a + 1.57, 0), giro(a, 0)), (cima - n * 0.02, giro(a + 1.57, 0), giro(a, 0))], 0.010, "gambo", 0.8, 0, (0, 0.25), (0.4, 0.9))
    P.finisci()


def porri(nome, seme):
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_orto")
    for i, q in enumerate(posti(r, 3, 6, 0.012)):
        a0, h = r.uniform(0, 3.14), r.uniform(0.14, 0.19)
        for k in range(2):
            for g in range(2 if k == 0 else 1):
                l = giro(a0 + g * 1.57, 0)
                P.foglia(k, [(q - SU * 0.02, l.cross(SU), l), (q + SU * h, l.cross(SU), l)], 0.030, "gambo", 0.95, 0, (0, 0.05), (0.6, 0.9))
        for j in range(6):  # a ventaglio, su due lati
            lato = 1 if j % 2 else -1
            d = giro(a0, 0) * lato
            s, lungo = int(r.integers(1 << 30)), r.uniform(0.30, 0.42) * (1 - 0.05 * j)
            p = q + SU * h * (0.55 + 0.09 * j)
            for k in range(3):
                if (k == 1 and j in (0, 4)) or (k == 2 and (j in (0, 2, 4, 5) or i % 2)):
                    continue
                assi = curva(p, d + SU * (0.9 + 0.35 * j), lungo, (6, 3, 2)[k], d * 0.5 - SU * r.uniform(0.6, 1.4), np.random.default_rng(s), 0.08, LIBERA)
                P.foglia(k, assi, 0.034 * (1, 1.2, 2.4)[k], "porro", r.uniform(0.85, 1.15), r.uniform(0.5, 0.9) if j == 0 else 0.05, (0, 0.6), (0.6, 1.0), 2 if k == 0 else 1, -0.22)
    P.finisci()


def cipolle(nome, seme):
    """Foglie a tubo, meta' piegate dal vento: quando cadono la cipolla e' pronta. Il bulbo sporge dalla terra."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_orto")
    for i, q in enumerate(posti(r, 4, 7, 0.010)):
        R = r.uniform(0.022, 0.034)
        for g in range(5):
            a = g * 1.257 + i
            P.foglia(0, curva(q + giro(a, 0) * R * 0.8 - SU * 0.01, giro(a, 1.2), R * 2.6, 3, Vector((-math.cos(a), -math.sin(a), 0.4)) * 2.2, np.random.default_rng(g), 0, LIBERA),
                     R * 1.45, "gambo", 0.95, 0.75, (0, 0), (0.6, 1.0), 1, 0.15)
        cade = r.random() < 0.45
        for j in range(5):
            a, s, lungo = r.uniform(0, 6.28), int(r.integers(1 << 30)), r.uniform(0.22, 0.34)
            for k in range(3):
                if (k == 1 and j > 2) or (k == 2 and (j or i % 2)):
                    continue
                assi = curva(q + SU * R * 1.6, giro(a, 3.2), lungo, (5, 3, 2)[k], giro(a, 0) * 0.4 - SU * (3.6 if cade else 0.9), np.random.default_rng(s), 0.12, LIBERA)
                for g in range(2 if k == 0 else 1):
                    nuovi = assi if g == 0 else [(p, l, -n) for p, n, l in assi]
                    P.foglia(k, nuovi, 0.012 * (1, 1.6, 4.0)[k], "cipolla", r.uniform(0.85, 1.2), 0.45 * cade, (0, 0.7), (0.6, 1.0))
    P.finisci()


def fave(nome, seme):
    """Fusti quadri alti mezzo metro, con le foglie grigioverdi, qualche fiore bianco e nero e i primi baccelli."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_orto")
    for i, q in enumerate(posti(r, 2, 6, 0.02)):
        alto, pende = r.uniform(0.48, 0.62), Vector((r.normal(0, 0.06), 0.10 + r.normal(0, 0.05), 0))
        for k in range(2):
            for g in range(2 if k == 0 else 1):
                l = giro(g * 1.57 + i, 0)
                P.foglia(k, [(q, l.cross(SU), l), (q + SU * alto * 0.96 + pende, l.cross(SU), l)], 0.013, "gambo", 0.7, 0.05, (0, 0.45), (0.3, 0.9))
        n = 9
        for j in range(n):
            t = (j + 1) / n
            a, s = j * 2.4 + i, int(r.integers(1 << 30))
            p = q + (SU * alto + pende) * t
            l = 0.24 * (1 - 0.45 * t)
            for k in range(3):
                if (k == 1 and j % 3 == 1) or (k == 2 and j % 3):
                    continue
                assi = curva(p, giro(a, 0.7 + 0.8 * t), l * (1, 1.1, 1.7)[k], (4, 2, 1)[k], -SU * 0.9, np.random.default_rng(s), 0.10, LIBERA)
                P.foglia(k, assi, l * 0.72 * (1, 1.1, 1.8)[k], "fava", r.uniform(0.85, 1.15), 0.5 if j == 0 else 0.05, (0.45 * t, 0.45 * t + 0.25), (0.3 + 0.6 * t, 0.4 + 0.6 * t), 2 if k == 0 else 1, 0.08)
            if 3 <= j <= 6:
                b = giro(a + 0.8, 0.3)
                if j == 3:
                    P.foglia(0, [(p, b.cross(SU).cross(b), b.cross(SU).normalized()), (p + b * 0.05 + SU * 0.05, b.cross(SU).cross(b), b.cross(SU).normalized())], 0.018, "baccello", 1, 0, (0.4, 0.4), (0.6, 0.9))
                else:
                    P.foglia(0, [(p, b, b.cross(SU).normalized()), (p + b * 0.02 + SU * 0.028, b, b.cross(SU).normalized())], 0.026, "fiore_fava", 1, 0, (0.4, 0.4), (0.8, 1.0))
    P.finisci()


def mucchio(nome, seme):
    """Le alghe portate su dalla spiaggia: nastri di laminaria e ciuffi di fuco a strati, i vecchi secchi e i nuovi lucidi."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_orto")
    for i in range(330):
        a, d = r.uniform(0, 6.28), r.random() ** 0.6
        p = Vector((math.cos(a) * d * 0.72, math.sin(a) * d * 0.57, 0.50 * (1 - d ** 2.2) + 0.02))
        n = Vector((math.cos(a) * d * 1.0, math.sin(a) * d * 1.0, 0.9)).normalized()
        g = r.uniform(0, 6.28)
        d0 = (Vector((math.cos(g), math.sin(g), 0)) - n * Vector((math.cos(g), math.sin(g), 0)).dot(n)).normalized()
        nastro, s = r.random() < 0.55, int(r.integers(1 << 30))
        lungo, wide = (r.uniform(0.30, 0.55), r.uniform(0.045, 0.085)) if nastro else (r.uniform(0.18, 0.30),) * 2
        for k in range(3):
            if (k == 1 and i % 2) or (k == 2 and i % 5):
                continue
            q, dir_, caso, assi = p.copy(), d0.copy(), np.random.default_rng(s), []
            passi = (6, 3, 2)[k]
            for j in range(passi + 1):  # segue la cupola, a onde, e all'orlo si adagia per terra
                R = math.hypot(q.x / 0.72, q.y / 0.57)
                q.z = max(0.50 * (1 - min(R, 1) ** 2.2), 0) + 0.022 + 0.030 * abs(math.sin(j * 1.7 + i))
                nn = Vector((q.x * 1.3, q.y * 1.6, 0.8)).normalized()
                assi.append((q.copy(), nn, dir_.cross(nn).normalized()))
                dir_ = (dir_ + Vector((caso.normal(0, 0.35), caso.normal(0, 0.35), 0))).normalized()
                q = q + dir_ * lungo / passi
            P.foglia(k, assi, wide * (1, 1.6, 3.2)[k], "laminaria" if nastro else "fuco", r.uniform(0.7, 1.5), r.uniform(0.3, 0.8) if r.random() < 0.35 else 0.0,
                     (0, 0), (0.55 + 0.3 * (1 - d), 1.0), 2 if k == 0 and nastro else 1, 0.12 if nastro else 0)
    P.finisci()


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for nome, fai in (("cavoli", cavoli), ("marino", cavolo_marino), ("porri", porri), ("cipolle", cipolle), ("fave", fave)):
        for i, lettera in enumerate("abc"):
            fai(f"{nome}_{lettera}", 60 + i * 7)
    mucchio("mucchio_a", 5)
    esporta(sys.argv[1])
