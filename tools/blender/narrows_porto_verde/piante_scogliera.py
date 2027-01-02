"""Armeria e finocchio marino che crescono a terra: le stesse due piante di piante_muro.py, tonde da ogni lato invece che contro un muro.

    python3 piante_scogliera.py USCITA.glb

Ogni pianta nasce nell'origine, con il cielo in alto (z). Le forme continuano le lettere di quelle da muro (d, e, f) e usano lo
stesso foglio di foglie e fiori: nessuna texture in piu'. Se ne posano a centinaia, quindi il livello lontano resta sotto i 320 triangoli.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

from pianta_viva import SU, Pianta, a_caso, curva, esporta

USCITA = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
LIBERA = -1e9  # nessuna parete dietro


def sfera(i, quanti, basso=1.0):
    """Direzione i-esima su una cupola: i = 0 in cima, l'ultima all'orlo."""
    z = 1 - basso * (i + 0.5) / quanti
    q, a = math.sqrt(max(1 - z * z, 0)), i * 2.39996
    return Vector((q * math.cos(a), q * math.sin(a), z))


def tessera(P, k, c, n, h, r, pezzo, tono, eta, vento, luce):
    lato = n.cross(a_caso(r)).normalized()
    alto = m = n.cross(lato)
    P.foglia(k, [(c - m * h / 2, (n - alto * 0.3).normalized(), lato), (c + m * h / 2, (n + alto * 0.3).normalized(), lato)], h, pezzo, tono, eta, vento, luce)


def armeria(nome, seme, R, rosette, fiori):
    """Cuscino basso e fitto, piu' cuscinetti fusi insieme, con le teste rosa su steli nudi."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_rupe")
    gobbe = [(Vector((0, 0, 0)), 1.0)] + [(Vector((math.cos(a), math.sin(a), 0)) * R * r.uniform(0.5, 0.8), r.uniform(0.45, 0.7)) for a in r.uniform(0, 6.283, 3)]
    pesi = np.array([g[1] ** 2 for g in gobbe])
    punti = []
    for centro, g in gobbe:
        n_g = int(round(rosette * g * g / pesi.sum()))
        for i in range(n_g):
            n = (sfera(i, n_g, 1.02) + a_caso(r) * 0.12).normalized()
            p = centro + Vector((n.x, n.y, max(n.z, 0) * 0.55)) * R * 0.72 * g * r.uniform(0.9, 1.06)
            if all((p - c2).length > R * 0.55 * g2 for c2, g2 in gobbe if c2 is not centro):
                punti.append((p, n))
    for i, (p, n) in enumerate(punti):
        for k in range(3):  # il cuore di foglie vecchie chiude la vista sotto le punte
            if i % (2, 3, 6)[k] == 0:
                tessera(P, k, p * 0.86, n, R * (0.34, 0.46, 0.62)[k], r, "muschio_a", 1.25, 0.55, (0, 0), (0.45, 0.6))
        eta, tono = (1.0 if r.random() < 0.08 else r.uniform(0, 0.25)), r.uniform(1.35, 2.0)
        for j in range(13):
            d = (n * r.uniform(0.5, 1.3) + a_caso(r) * 0.85 + SU * 0.15).normalized()
            l, s = r.uniform(0.036, 0.060) * (0.8 + 2.0 * R), int(r.integers(1 << 30))
            for k in range(3):
                if (k == 1 and j % 4) or (k == 2 and j):
                    continue
                assi = curva(p - n * 0.014, d, l * (1, 1.1, 1.5)[k], (2, 1, 1)[k], SU * 0.35, np.random.default_rng(s), 0.10, LIBERA)
                P.foglia(k, assi, 0.0042 * (1, 2.4, 6.5)[k], "lama", (1, 1, 1.25)[k] * tono * r.uniform(0.85, 1.15), eta, (0.0, 0.05), (0.25, 1.0), piatta=0.5)
    for i in range(fiori):
        p, n = punti[int(r.integers(len(punti)))]
        secco = r.random() < 0.14
        l = r.uniform(0.09, 0.19) * (0.7 + 2.2 * R)
        assi = curva(p, n * 0.45 + SU * 0.9 + a_caso(r) * 0.25, l, 4, SU * 0.5, r, 0.14, LIBERA)
        for k in range(2 + (i % 2 == 0)):
            P.foglia(k, (assi, [assi[0], assi[-1]], [assi[0], assi[-1]])[k], 0.0026 * (1, 1.6, 3.0)[k], "stelo", 1.1, 0.0, (0.05, 1.0), (0.4, 1.0))
        P.foglia(0, [(q, s, m) for q, m, s in assi[::2]], 0.0026, "stelo", 1.1, 0.0, (0.05, 1.0), (0.4, 1.0))
        cima, su = assi[-1][0], (assi[-1][0] - assi[-2][0]).normalized()
        testa, semi = r.uniform(0.0110, 0.0155) * (0.75 if secco else 1), int(r.integers(1 << 30))
        giri = SU.rotation_difference(su)
        for k, (quanti, largo) in enumerate(((11, 0.0165), (4, 0.0270), (1, 0.0440))):
            if k == 2 and i % 2:
                continue
            g = np.random.default_rng(semi)
            for j in range(quanti):
                m = sfera(j, quanti, 1.25) if k < 2 else Vector((g.normal(0, 0.5), g.normal(0, 0.5), 0.6)).normalized()
                z = m.z
                m.rotate(giri)
                c = cima + su * testa * 0.3 + m * testa * g.uniform(0.72, 1.12) * (k < 2)
                m = (m + a_caso(g) * (0.5, 0.35, 0.2)[k]).normalized()
                h = largo * g.uniform(0.85, 1.1) * (0.72 if secco else 1)
                luce = 0.45 + 0.55 * max(z, 0)
                if k == 0 and not secco:  # da vicino i petali sono veri
                    lato = m.cross(a_caso(g)).normalized()
                    alto = m.cross(lato)
                    for e in range(5):
                        b = e * 1.2566 + j
                        fuori = lato * math.cos(b) + alto * math.sin(b)
                        via, traverso = (fuori * 0.80 + m * 0.60).normalized(), fuori.cross(m).normalized()  # dritto verso chi guarda: al rovescio il gioco gira la luce
                        P.foglia(0, [(c, (m - fuori * 0.6).normalized(), traverso), (c + via * h * 0.52, (m - fuori * 0.35).normalized(), traverso)], h * 0.42, "petalo", g.uniform(0.95, 1.35), 0.0, (1.0, 1.0), (luce * 0.8, luce))
                    continue
                tessera(P, k, c, m, h, g, "fiore_secco" if secco else ("fiore_a", "fiore_b")[j % 2], g.uniform(0.75, 1.20), 0.0, (1.0, 1.0), (luce, luce))
    P.finisci()


def finocchio(nome, seme, R, gambi):
    """Cespo basso di foglie carnose che si aprono a tre e ancora a tre, steso sulla roccia."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_rupe")
    for i in range(gambi):
        t = (i + 0.5) / gambi
        a, su = i * 2.39996 + r.normal(0, 0.3), 1.35 * (1 - t) ** 1.3 + r.uniform(0.15, 0.45)
        d = Vector((math.cos(a), math.sin(a), su)).normalized()
        l, tono = R * r.uniform(0.55, 1.0) * (0.75 + 0.25 * t), r.uniform(1.25, 1.95)
        eta = 0.9 if r.random() < 0.05 else r.uniform(0, 0.18)
        gambo = curva((r.normal(0, 0.02), r.normal(0, 0.02), -0.01), d, l, 4, -SU * 0.45 * t, r, 0.18, LIBERA)
        for q in gambo:
            q[0].z = max(q[0].z, 0.012)
        for k in range(2):
            P.foglia(k, (gambo, [gambo[0], gambo[-1]])[k], 0.0036 * (1, 1.4)[k], "stelo", 1.5, 0, (0, 0.5), (0.2, 0.85))
        for (p, n, lato), scala in ((gambo[2], 0.85), (gambo[-1], 1.0)):
            avanti = (gambo[-1][0] - gambo[1][0]).normalized()
            lato = (lato - avanti * lato.dot(avanti)).normalized()
            n = lato.cross(avanti)
            n = n if n.z > 0 else -n
            for b in (-1, 0, 1):
                db = (avanti * (1.0 if b == 0 else 0.55) + lato * b * 0.85 + n * r.normal(0.15, 0.25)).normalized()
                ramo = curva(p, db, R * r.uniform(0.12, 0.20) * scala, 1, SU * 0.25, r, 0.1, LIBERA)
                P.foglia(0, ramo, 0.0030, "stelo", 1.7, 0, (0.5, 0.65), (0.8, 0.95))
                q, m, s = ramo[-1]
                for g in (-1, 0, 1):
                    dg = (db * (1.0 if g == 0 else 0.50) + s * g * 0.88 + m * r.normal(0.12, 0.22)).normalized()
                    lf, seme_f = R * r.uniform(0.15, 0.24) * scala, int(r.integers(1 << 30))
                    for k in range(3):
                        if (k == 1 and g == 1 and b) or (k == 2 and (g or b != (i % 3) - 1)):
                            continue
                        assi = curva(q if k < 2 else p, dg if k < 2 else db, lf * (1, 1.1, 2.0)[k], (3, 1, 1)[k], SU * 0.6, np.random.default_rng(seme_f), 0.10, LIBERA)
                        P.foglia(k, assi, lf * 0.145 * (1, 1.5, 3.8)[k], "carnosa", tono * r.uniform(0.85, 1.15), eta, (0.65, 1.0), (0.65, 1.0), piatta=0.5)
    P.finisci()


for i, (R, rosette, fiori) in enumerate(((0.17, 92, 34), (0.24, 130, 52), (0.11, 54, 14))):
    armeria("armeria_" + "def"[i], 111 + i, R, rosette, fiori)
for i, (R, gambi) in enumerate(((0.24, 34), (0.32, 48), (0.17, 22))):
    finocchio("finocchio_" + "def"[i], 121 + i, R, gambi)
esporta(USCITA)
