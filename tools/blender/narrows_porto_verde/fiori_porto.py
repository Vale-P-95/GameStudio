"""Cinque fiori di costa: silene marina, vulneraria, camomilla di mare, jasione (a terra) e ombelico di Venere (nelle fughe in ombra).

    python3 fiori_porto.py USCITA.glb

Guardate su foto vere (docs/ricerche/vegetazione-costiera/README.md), due forme per specie, tre livelli, lo stesso foglio di foglie
delle altre piante. Il livello lontano tiene la massa e i colori di quello vicino con meno pezzi piu' larghi, e resta sotto i 320 triangoli.
Quelle a terra nascono nell'origine con il cielo in alto (z); l'ombelico esce dal muro verso -y, come in piante_muro.py.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

from foglie_porto import LATO, PEZZI
from pianta_viva import LIBERA, SU, Pianta, a_caso, curva, esporta, sfera, tessera

GIRO = 2.39996


def giro(a, su=0.0):
    return Vector((math.cos(a), math.sin(a), su))


def sacco(P, k, c, asse, raggi, lungo, lati, pezzo, tono, luce):
    """Calice, campanella o bottone: anelli di raggio `raggi` lungo `asse`, chiusi dove il raggio e' zero."""
    x0, y0, x1, y1 = PEZZI[pezzo]
    u = asse.orthogonal().normalized()
    v, m, prima = asse.cross(u), len(raggi) - 1, None
    for i, q in enumerate(raggi):
        t, anello = i / m, []
        pende = (raggi[max(i - 1, 0)] - raggi[min(i + 1, m)]) / (lungo * (2 if 0 < i < m else 1) / m)
        for j in range(lati + 1):
            a = j / lati * 2 * math.pi
            n = u * math.cos(a) + v * math.sin(a)
            anello.append(P.vertice(k, c + asse * lungo * t + n * q, (n + asse * pende).normalized(),
                                    ((x0 + 3 + (x1 - x0 - 6) * j / lati) / LATO, 1 - (y0 + 3 + (y1 - y0 - 6) * t) / LATO), (tono * 0.5, 1.0, 0, luce)))
        if prima:
            for j in range(lati):
                P.l[k][1].append((prima[j], prima[j + 1], anello[j + 1], anello[j]))
                P.l[k][5].append(0)
        prima = anello


def petalo(P, k, c, m, fuori, lungo, largo, pezzo, tono, luce, apre=0.45, cade=0.5, passi=2):
    """Petalo dal centro `c` del fiore che guarda `m`: sale di `apre`, poi si piega indietro di `cade`."""
    lato, d, assi = fuori.cross(m).normalized(), (fuori + m * apre).normalized(), []
    for i in range(passi + 1):
        assi.append((c.copy(), lato.cross(d).normalized(), lato))
        c = c + d * lungo / passi
        d = (d - m * cade / passi).normalized()
    P.foglia(k, assi, largo, pezzo, tono, 0.0, (1.0, 1.0), (luce * 0.85, luce))


def gambo(P, assi, largo, tono, quali=(0, 1, 2), luce=(0.35, 1.0), pezzo="stelo"):
    """Stelo tondo a tre facce da vicino, una striscia sola da lontano. Le strisce in croce mostravano il rovescio: steli neri."""
    tono *= 1.9
    if 0 in quali:
        x0, y0, x1, y1 = PEZZI[pezzo]
        tratti, prima = assi[::2] if len(assi) % 2 else assi, None
        for i, (p, n, l) in enumerate(tratti):
            t, anello = i / (len(tratti) - 1), []
            for j in range(4):
                a = j / 3 * 2 * math.pi
                m = l * math.cos(a) + n * math.sin(a)
                anello.append(P.vertice(0, p + m * largo * 0.55, (m + SU * 0.6).normalized(), ((x0 + (x1 - x0) * (0.35 + 0.1 * j)) / LATO, 1 - (y0 + (y1 - y0) * (0.02 + 0.9 * t)) / LATO),
                                        (min(tono * 0.5, 1.0), 0.05 + 0.95 * t, 0.12, luce[0] + (luce[1] - luce[0]) * t)))
            if prima:
                for j in range(3):  # lato, normale e direzione: il giro che guarda in fuori
                    P.l[0][1].append((prima[j + 1], prima[j], anello[j], anello[j + 1]))
                    P.l[0][5].append(0)
            prima = anello
    for k in quali:
        if k:
            P.foglia(k, (assi, assi[::2] if len(assi) % 2 else [assi[0], assi[-1]], [assi[0], assi[-1]])[k], largo * (1, 1.6, 2.6)[k], pezzo, tono, 0.12, (0.05, 1.0), luce, piatta=0.8)


def foglia3(P, i, p, d, l, largo, pezzo, tono, eta, r, luce, passi=(2, 1, 1), salta=(1, 3, 12), lunga=(1, 1.45, 2.1), larga=(1, 1.9, 4.6), piega=0.35, vento=(0.0, 0.12)):
    """La stessa foglia nei tre livelli: da lontano ne resta una ogni tanto, piu' grande, con la stessa area in tutto."""
    seme = int(r.integers(1 << 30))
    for k in range(3):
        if i % salta[k] == 0:
            assi = curva(p, d, l * lunga[k], passi[k], SU * piega, np.random.default_rng(seme), 0.10, LIBERA)
            P.foglia(k, assi, largo * larga[k], pezzo, tono, eta, vento, luce, piatta=0.5)


def silene(nome, seme, R, getti, fiori):
    """Stuoia grigio-verde di getti sdraiati con foglie a coppie; fiori bianchi a cinque petali divisi che escono da un calice gonfio e rosa."""
    r, P, n_f, cime = np.random.default_rng(seme), Pianta(nome, "foglie_rupe"), 0, []
    largo = [r.uniform(0.75, 1.1) for _ in range(7)]
    for i in range(getti):
        t, a = math.sqrt((i + 0.5) / getti), i * GIRO + r.normal(0, 0.2)
        q = R * t * largo[int(a / 6.2832 * 7) % 7]
        base = giro(a) * q * 0.66
        base.z = 0.006 + 0.10 * R * (1 - t)
        d = (giro(a, 0.10 + 1.1 * (1 - t) ** 1.5) + a_caso(r) * 0.35).normalized()
        l = R * r.uniform(0.34, 0.52)
        assi = curva(base, d, l, 6, SU * 0.45, r, 0.30, LIBERA)
        for s in assi:
            s[0].z = max(s[0].z, 0.006)
        gambo(P, assi, 0.0022, 1.3, (0,), (0.15, 0.7))
        cime.append((assi[-1][0], (assi[-1][0] - assi[-2][0]).normalized(), t))
        tono = r.uniform(1.05, 1.5)
        for j in range(1, 7):
            p, n, lato = assi[j]
            avanti = (assi[j][0] - assi[j - 1][0]).normalized()
            for s in (-1, 1):
                fuori = (lato if j % 2 else n) * s
                v = (fuori * (0.95 - 0.09 * j) + avanti * 0.55 + SU * 0.18 + a_caso(r) * 0.15).normalized()
                foglia3(P, n_f, p, v, r.uniform(0.019, 0.029) * (0.75 + 0.9 * R), 0.0082, "silene_foglia", tono * r.uniform(0.85, 1.15), 0.8 if r.random() < 0.03 else r.uniform(0, 0.12), r, (0.25 + 0.09 * j, 0.45 + 0.09 * j), salta=(1, 3, 10))
                n_f += 1
    for i in range(getti * 2):  # il tappeto sotto i getti: foglie basse e larghe che chiudono la vista sulla terra
        t, a = math.sqrt((i + 0.5) / getti / 2), i * GIRO + 1.0
        p = giro(a) * R * 0.95 * t * largo[int(a / 6.2832 * 7) % 7] + SU * (0.006 + r.uniform(0.0, 0.14) * R * (1.1 - t))
        foglia3(P, i, p, (giro(r.uniform(0, 6.28), 0.35) + giro(a) * 0.4).normalized(), r.uniform(0.022, 0.031) * (0.75 + 0.9 * R), 0.0105, "silene_foglia", r.uniform(0.95, 1.4), 0.9 if r.random() < 0.06 else r.uniform(0, 0.15), r, (0.35, 0.60), salta=(1, 3, 15))
    for i in range(fiori):
        p, d, t = cime[int((i + 0.5) / fiori * len(cime) * 0.98)]
        assi = curva(p, d * 0.5 + SU * 0.8 + a_caso(r) * 0.25, r.uniform(0.025, 0.055), 2, a_caso(r) * 0.5 + giro(i * GIRO) * 0.5, r, 0.1, LIBERA)
        gambo(P, assi, 0.0017, 1.2, (0, 1), (0.6, 1.0))
        cima = assi[-1][0]
        asse = (giro(i * GIRO + r.normal(0, 0.4), r.uniform(-0.05, 0.65)) + a_caso(r) * 0.2).normalized()
        boccio = i % 4 == 3
        lc, rc = 0.0175, 0.0068
        if boccio:
            lc *= 0.75
        for k, lati in ((0, 7), (1, 4)):
            profilo = ((0.0008, rc * 0.85, rc, rc * 0.82, rc * (0.15 if boccio else 0.55)), (0.0008, rc * 1.05, rc * 0.5))[k]
            sacco(P, k, cima, asse, profilo, lc, lati, "silene_calice", r.uniform(0.95, 1.25), 0.95)
        if boccio:
            continue
        bocca, h, tono = cima + asse * lc * 0.96, r.uniform(0.0115, 0.0135), r.uniform(0.98, 1.12)
        u = asse.orthogonal().normalized()
        v = asse.cross(u)
        for e in range(5):
            b = e * 1.2566 + r.normal(0, 0.05)
            petalo(P, 0, bocca, asse, u * math.cos(b) + v * math.sin(b), h, h * 1.06, "silene_petalo", tono, 1.0, 0.40, 0.75)
        for e in range(5):  # stami
            b = e * 1.2566 + 0.6
            petalo(P, 0, bocca, asse, u * math.cos(b) + v * math.sin(b), 0.007, 0.0012, "lama", 2.4, 1.0, 1.8, 0.1, 1)
        tessera(P, 1, bocca + asse * 0.002, asse, h * 2.05, r, "testa_silene", tono, 0.0, (1.0, 1.0), (1.0, 1.0))
        tessera(P, 2, bocca, (asse + SU * 0.3).normalized(), h * 2.35, r, "testa_silene", tono * 0.97, 0.0, (1.0, 1.0), (1.0, 1.0))
    P.finisci()


def vulneraria(nome, seme, R, steli, ciuffi):
    """Ciuffo basso di foglie a fogliette strette e capolini gialli e lanosi, spesso due vicini, su steli arcuati."""
    r, P, n_f = np.random.default_rng(seme), Pianta(nome, "foglie_rupe"), 0

    def composta(p, d, l, coppie, tono, luce):
        nonlocal n_f
        assi = curva(p, d, l, coppie, -SU * 0.35, r, 0.12, LIBERA)
        gambo(P, assi, 0.0016, 1.5, (0,), (luce * 0.5, luce))
        for j in range(1, coppie + 1):
            q, n, lato = assi[j]
            avanti = (assi[j][0] - assi[j - 1][0]).normalized()
            for s in ((-1, 1, 0) if j == coppie else (-1, 1)):
                v = (lato * s * 0.85 + avanti * (0.6 if s else 1.0) + n * 0.12 + a_caso(r) * 0.12).normalized()
                foglia3(P, n_f, q, v, l * (0.34 if s else 0.50) * r.uniform(0.85, 1.15), l * 0.095 * (1 if s else 1.5), "vulneraria_foglia", tono * r.uniform(0.9, 1.12), 0.7 if r.random() < 0.04 else r.uniform(0, 0.15), r, (luce * 0.75, luce), salta=(1, 3, 11), piega=0.15)
                n_f += 1

    for i in range(ciuffi):
        t = (i + 0.5) / ciuffi
        composta(giro(i * GIRO) * R * 0.30 * math.sqrt(t) + SU * 0.004, (giro(i * GIRO + r.normal(0, 0.3), 1.5 * (1 - t) + 0.25)).normalized(), R * r.uniform(0.34, 0.60), 4, r.uniform(1.1, 1.65), r.uniform(0.55, 0.85))
    for i in range(steli):
        a = i * GIRO + 0.7
        d = giro(a + r.normal(0, 0.3), r.uniform(0.7, 2.4))
        assi = curva(giro(a) * R * 0.28 * r.random() + SU * 0.004, d, r.uniform(0.11, 0.21) * (0.6 + 1.6 * R), 4, SU * 0.9, r, 0.16, LIBERA)
        gambo(P, assi, 0.0023, 1.35)
        for j in (1, 2):
            composta(assi[j][0], (giro(a + j * 2.3, 0.7)).normalized(), 0.042, 2, r.uniform(1.2, 1.6), 0.9)
        su = (assi[-1][0] - assi[-2][0]).normalized()
        secco = r.random() < 0.12
        for g in range(2 if i % 3 else 1):
            m0 = (su + a_caso(r) * 0.35 + (assi[-1][2] * (0.9 if g else -0.2))).normalized()
            c = assi[-1][0] + assi[-1][2] * 0.011 * g
            if g:
                c = c - su * 0.006
            T, tono, eta = r.uniform(0.0120, 0.0150), r.uniform(0.95, 1.2), 0.85 if secco else 0.0
            giri = SU.rotation_difference(m0)
            for j in range(36):  # scaglie lanose embricate, strette in alto: il capolino resta chiuso
                m = sfera(j, 36, 1.60)
                luce = 0.62 + 0.38 * max(m.z, 0)
                m.rotate(giri)
                d = (m0 * 0.80 + m * 0.80 + a_caso(r) * 0.20).normalized()
                n = m + a_caso(r) * 0.15
                n = (n - d * n.dot(d)).normalized()
                lato = d.cross(n)
                q = c + m0 * T * 0.20 + m * T * 0.62 * r.uniform(0.85, 1.12)
                h = T * r.uniform(0.85, 1.15)
                P.foglia(0, [(q - d * h * 0.45, (n + SU * 0.3).normalized(), lato), (q + d * h * 0.15 + n * T * 0.10, (n + SU * 0.3).normalized(), lato), (q + d * h * 0.62, (n + d * 0.5).normalized(), lato)],
                         T * 0.42, "vulneraria_fiore", tono * r.uniform(0.85, 1.25), max(eta, 0.45 * (r.random() < 0.15)), (1.0, 1.0), (luce * 0.75, luce))
            for k, quante in ((1, 5), (2, 1)):
                for j in range(quante):
                    m = sfera(j, quante, 1.2) if k == 1 else Vector(r.normal(0, 0.45, 3)) + SU
                    m.rotate(giri)
                    tessera(P, k, c + m0 * T * 0.30 + m * T * 0.35 * (k == 1), m.normalized(), T * (1.9, 2.5)[k - 1], r, "testa_vulneraria", tono * 0.97, eta, (1.0, 1.0), (0.92, 0.95))
    P.finisci()


def camomilla(nome, seme, R, steli):
    """Cespo di foglie a fili e margherite: raggi bianchi che ricadono, bottone giallo a cupola."""
    r, P, n_f = np.random.default_rng(seme), Pianta(nome, "foglie_rupe"), 0
    for i in range(steli):
        t, a = math.sqrt((i + 0.5) / steli), i * GIRO + r.normal(0, 0.2)
        l = R * r.uniform(0.80, 1.10)
        assi = curva(giro(a) * R * 0.14 * t + SU * 0.004, giro(a, 0.35 + 2.1 * (1 - t)), l, 6, SU * (0.35 + 0.8 * t), r, 0.16, LIBERA)
        gambo(P, assi, 0.0026, 1.35, (0, 1, 2) if i % 2 == 0 else (0, 1), (0.25, 0.9))
        tono = r.uniform(1.25, 1.8)
        for j in range(1, 6):
            q, n, lato = assi[j]
            avanti = (assi[j][0] - assi[j - 1][0]).normalized()
            for g in range(5):
                b = g * 1.2566 + j * 1.1 + r.normal(0, 0.3)
                v = (lato * math.cos(b) + n * math.sin(b) + avanti * 0.55 + SU * 0.15).normalized()
                luce = 0.35 + 0.10 * j
                foglia3(P, n_f, q - avanti * l / 6 * r.random(), v, R * r.uniform(0.17, 0.27) * (1.2 - 0.14 * j), R * 0.095, "camomilla_foglia", tono * r.uniform(0.85, 1.15), 0.75 if j == 1 and r.random() < 0.15 else r.uniform(0, 0.12), r, (luce * 0.8, min(luce * 1.2, 1)), lunga=(1, 1.35, 1.9), larga=(1, 1.5, 2.6), salta=(1, 2, 7), vento=(0.1 * j, 0.15 * j))
                n_f += 1
        cima, su = assi[-1][0], (assi[-1][0] - assi[-2][0]).normalized()
        m = (su * 0.6 + SU * 0.5 + giro(a) * 0.25 + a_caso(r) * 0.25).normalized()
        if i % 6 == 5:  # bocciolo ancora chiuso
            for k, lati in ((0, 7), (1, 4)):
                sacco(P, k, cima - m * 0.001, m, ((0.0010, 0.0045, 0.0050, 0.0030, 0.0), (0.0010, 0.0052, 0.0))[k], 0.0075, lati, "ombelico_campana", 0.8, 0.95)
            continue
        D, tono = r.uniform(0.0160, 0.0200), r.uniform(0.98, 1.12)  # mezzo fiore: da 3 a 4 cm in tutto
        cade, bd = r.choice((0.35, 0.8, 1.5), p=(0.5, 0.3, 0.2)), D * 0.36
        u = m.orthogonal().normalized()
        v = m.cross(u)
        raggi = int(r.integers(13, 18))
        for e in range(raggi):
            b = e * 2 * math.pi / raggi + r.normal(0, 0.06)
            fuori = u * math.cos(b) + v * math.sin(b)
            petalo(P, 0, cima + fuori * bd * 0.70, m, fuori, D * r.uniform(0.66, 0.76), D * 0.29, "raggio", tono * r.uniform(0.94, 1.03), 1.0, 0.22, cade + r.normal(0, 0.12))
        alto = bd * (0.75 + 0.35 * cade)
        sacco(P, 0, cima - m * bd * 0.10, m, (bd * 0.96, bd, bd * 0.86, bd * 0.55, 0.0), alto, 9, "disco", 1.05, 1.0)
        for s in (1, -1):  # involucro verde, sotto
            tessera(P, 0, cima - m * bd * 0.14, m * s, bd * 2.2, r, "ombelico_foglia", 0.85, 0.0, (1.0, 1.0), (0.6, 0.6))
        sacco(P, 1, cima, m, (bd, bd * 0.8, 0.0), alto, 5, "disco", 1.05, 1.0)
        tessera(P, 1, cima, m, D * 2.02, r, "testa_camomilla", tono, 0.0, (1.0, 1.0), (1.0, 1.0))
        tessera(P, 2, cima, m, D * 2.15, r, "testa_camomilla", tono, 0.0, (1.0, 1.0), (1.0, 1.0))
    P.finisci()


def jasione(nome, seme, R, steli, foglie):
    """Rosette di foglie strette e ondulate; steli nudi e sottili con un bottone azzurro spettinato in cima."""
    r, P, n_f = np.random.default_rng(seme), Pianta(nome, "foglie_rupe"), 0
    cuori = [Vector((0, 0, 0))] + [giro(a) * R * r.uniform(0.45, 0.75) for a in np.arange(4) * 1.57 + r.normal(0, 0.3, 4)]
    for i in range(foglie):
        c, t = cuori[i % len(cuori)], (i // len(cuori) + 0.5) / (foglie / len(cuori))
        a = i * GIRO
        foglia3(P, n_f, c + giro(a) * 0.004 + SU * 0.004, giro(a + r.normal(0, 0.2), 1.3 * (1 - t) + 0.12), R * r.uniform(0.24, 0.42), 0.0062, "vulneraria_foglia", r.uniform(0.95, 1.5), 0.85 if r.random() < 0.07 else r.uniform(0, 0.2), r, (0.35, 0.85), passi=(3, 1, 1), salta=(1, 3, 9), piega=0.0)
        n_f += 1
    for i in range(steli):
        c = cuori[i % len(cuori)]
        a = i * GIRO
        assi = curva(c + SU * 0.004, giro(a, r.uniform(1.2, 3.5)), r.uniform(0.13, 0.26) * (0.55 + 2.2 * R), 6, SU * 0.9, r, 0.16, LIBERA)
        gambo(P, assi, 0.0017, 1.25)
        for j in range(1, 4):  # foglioline solo in basso
            foglia3(P, n_f, assi[j][0], giro(a + j * 2.2, 0.9), 0.022 - 0.004 * j, 0.0040, "vulneraria_foglia", 1.3, 0.0, r, (0.6, 0.9), salta=(1, 3, 9))
            n_f += 1
        cima, su = assi[-1][0], (assi[-1][0] - assi[-2][0]).normalized()
        T, tono = r.uniform(0.0100, 0.0135) * (0.6 if i % 7 == 6 else 1), r.uniform(1.0, 1.2)
        giri = SU.rotation_difference(su)
        for j in range(34):
            m = sfera(j, 34, 1.45)
            luce = 0.60 + 0.40 * max(m.z, 0)
            m.rotate(giri)
            m = (m + a_caso(r) * 0.20).normalized()
            lato = m.cross(a_caso(r)).normalized()
            n = lato.cross(m)
            n = n if n.dot(su) >= 0 else -n
            lato = m.cross(n)
            verso = (n + m * 1.4).normalized()
            P.foglia(0, [(cima + su * T * 0.1 + m * T * 0.10, verso, lato), (cima + su * T * 0.1 + m * T * r.uniform(1.0, 1.3) + n * T * 0.10, verso, lato)], T * 0.95, "jasione_fili", 1.22 * tono * r.uniform(0.85, 1.15), 0.0, (1.0, 1.0), (luce * 0.7, luce))
        for g in range(7):  # brattee verdi sotto il bottone
            f = giro(g * 0.8976)
            f.rotate(giri)
            petalo(P, 0, cima - su * T * 0.12, su, f, T * 0.85, T * 0.36, "vulneraria_foglia", 1.2, 0.75, 0.1, -0.2, 1)
        for k, quante in ((1, 5), (2, 1)):
            for j in range(quante):
                m = sfera(j, quante, 1.2) if k == 1 else Vector(r.normal(0, 0.45, 3)) + SU
                m.rotate(giri)
                tessera(P, k, cima + su * T * 0.15 + m * T * 0.35 * (k == 1), m.normalized(), T * (2.05, 2.75)[k - 1], r, "testa_jasione", tono, 0.0, (1.0, 1.0), (0.92, 0.95))
    P.finisci()


def scudo(P, k, c, m, q, lati, tono, eta, luce, r):
    """Foglia tonda con il gambo al centro: conca in mezzo, orlo appena ondulato. La conca e' piu' scura dell'orlo: all'ombra, dove non
    c'e' sole a disegnarla, e' cio' che stacca una foglia da quella dietro."""
    x0, y0, x1, y1 = PEZZI["ombelico_foglia"]
    u = m.cross(a_caso(r)).normalized()
    v, onda = m.cross(u), r.uniform(0, 6.28)
    punto = lambda p, n, s, t, l=1.0: P.vertice(k, p, n.normalized(), ((x0 + (x1 - x0) * (0.5 + 0.5 * s)) / LATO, 1 - (y0 + (y1 - y0) * (0.5 + 0.5 * t)) / LATO), (tono * 0.5, 0.35, eta, luce * l))
    cuore = punto(c - m * q * 0.24, m, 0, 0, 0.45)
    giri = []
    for g, (s, z) in enumerate(((0.55, 0.0), (1.0, -0.06))):
        if lati < 8 and g == 0:
            continue
        anello = []
        for j in range(lati):
            a = j / lati * 2 * math.pi
            f = u * math.cos(a) + v * math.sin(a)
            orlo = 1 / math.cos(math.pi / lati) if g else 1  # il poligono tiene dentro il disegno tondo
            anello.append(punto(c + f * q * s * orlo + m * q * (z + 0.07 * g * math.sin(a * 3 + onda)), m + f * (-0.35 if g == 0 else 0.25), s * orlo * math.cos(a) * 0.96, s * orlo * math.sin(a) * 0.96, 1.0 if g else 0.68))
        giri.append(anello)
    for j in range(lati):
        i = (j + 1) % lati
        P.l[k][1].append((cuore, giri[0][j], giri[0][i]))
        P.l[k][5].append(0)
        if len(giri) > 1:
            P.l[k][1].append((giri[0][j], giri[1][j], giri[1][i], giri[0][i]))
            P.l[k][5].append(0)


def ombelico(nome, seme, R, foglie, spighe):
    """Dalla fuga escono foglie tonde e carnose su gambi lunghi e, piu' alte, le spighe di campanelle color crema."""
    r, P = np.random.default_rng(seme), Pianta(nome, "foglie_rupe")
    for i in range(foglie):
        t = (i + 0.5) / foglie
        a, grande = i * GIRO, t ** 0.5
        q = R * r.uniform(0.15, 0.25) * (1.15 - 0.45 * t)
        radice = Vector((r.normal(0, R * 0.30), 0, r.normal(0, 0.006)))
        d = Vector((math.cos(a) * 0.9, -r.uniform(0.7, 1.3), math.sin(a) * 0.55 + 0.25))
        assi = curva(radice, d, R * (0.20 + 0.50 * grande) * r.uniform(0.8, 1.15), 4, -SU * r.uniform(-0.2, 0.7), r, 0.12)
        eta = 0.45 if r.random() < 0.08 else r.uniform(0.06, 0.30)
        gambo(P, assi, 0.0028, 2.0, (0, 1), (0.25, 0.75), "carnosa")
        m = (Vector((math.cos(a) * 0.45, -0.70, 0.75)) + a_caso(r) * 0.45).normalized()
        c = assi[-1][0] + m * q * 0.22
        c.y = min(c.y, -q * 0.55)
        fuori = min(max((-c.y / R - 0.12) / 0.45, 0), 1)  # quelle contro il muro stanno all'ombra delle altre
        tono, luce = r.uniform(0.72, 1.28), 0.22 + 0.78 * fuori
        scudo(P, 0, c, m, q, 11, tono, eta, luce, r)
        scudo(P, 1, c, m, q, 6, tono, eta, luce, r)
        if i % 2 == 0:
            scudo(P, 2, c, m, q * 1.38, 4, tono, eta, luce, r)
    for i in range(spighe):
        l = R * r.uniform(1.0, 1.6)
        assi = curva((r.normal(0, R * 0.25), 0, 0.004), (r.normal(0, 0.25), -0.75, 0.75), l, 8, SU * 1.5, r, 0.08)
        gambo(P, assi, 0.0036, 1.6, (0,), (0.4, 1.0))
        gambo(P, assi[:3], 0.0036, 1.6, (1, 2), (0.4, 0.7))
        tono, fiori = r.uniform(0.95, 1.2), int(l * 480)
        for j in range(fiori):
            t = 0.34 + 0.66 * j / fiori
            g = min(int(t * 8), 7)
            p = assi[g][0].lerp(assi[g + 1][0], t * 8 - g)
            f = giro(j * GIRO)
            grosso = 1.0 - 0.60 * (j / fiori) ** 2
            giu = (f * 0.75 - SU * (0.75 - 0.5 * j / fiori)).normalized()
            rc, lc = 0.0025 * grosso, 0.0086 * grosso
            sacco(P, 0, p + f * 0.0028 * grosso, giu, (0.0006, rc * 1.08, rc * 0.60), lc, 4, "ombelico_campana", tono * 0.80 * r.uniform(0.85, 1.15), 0.95)
        # la spiga intera, in croce: la radice del disegno e' in basso
        alta = [(assi[i][0], Vector((0, -1, 0)), Vector((1, 0, 0))) for i in (2, 5, 8)]  # il diritto verso chi guarda il muro
        for k in (1, 2):
            tratto = alta if k == 1 else alta[::2]
            for g in range(2):
                P.foglia(k, [(p, (Vector((0, -1, 0.6)) + (lato if g else n) * 0.3).normalized(), -n if g else lato) for p, n, lato in tratto], 0.0190 * (1, 1.1)[k - 1], "ombelico_spiga", tono * 0.80, 0.0, (0.35, 1.0), (0.9, 1.0))
    P.finisci()


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, c in enumerate("ab"):
        silene(f"silene_{c}", 201 + i, (0.24, 0.15)[i], (104, 56)[i], (26, 11)[i])
        vulneraria(f"vulneraria_{c}", 211 + i, (0.20, 0.13)[i], (15, 8)[i], (40, 24)[i])
        camomilla(f"camomilla_{c}", 221 + i, (0.30, 0.19)[i], (18, 9)[i])
        jasione(f"jasione_{c}", 231 + i, (0.15, 0.10)[i], (17, 9)[i], (110, 64)[i])
        ombelico(f"ombelico_{c}", 241 + i, (0.15, 0.10)[i], (26, 15)[i], (4, 1)[i])
    esporta(sys.argv[1])
