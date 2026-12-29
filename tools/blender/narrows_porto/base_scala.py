"""La base in muratura su cui poggia la scala a giro della torre della luce. La usa `torre.py`.

Come si regge. Un contrafforte pieno, spesso un metro, gira intorno al fusto insieme ai gradini: parte accanto alla porta, sale con loro
e scende dritto fino al fondale, con la stessa pendenza del muro della torre. Al piede ha massi grandi che stanno nell'acqua; più su le
pietre si fanno piccole, perché ogni pezzo l'hanno portato a braccia. Sotto le lastre corre un cordone di conci che sale con la scala e
fa da letto ai gradini. Davanti alla tavola di marea il muro si ferma a una spalla: la tavola si deve leggere dal mare e dal ripiano, e
allora la scala la scavalca con un arco zoppo. Dall'altra parte l'arco posa su un peduccio, corsi che sporgono uno sull'altro murati nel
fusto, che porta anche l'arrivo in galleria.
L'acqua. Quella che corre sui gradini esce da quattro doccioni sotto il cordone; quella che entra nel muro esce dai fori al piede. Le tre
feritoie coperte dal muro restano vive in fondo a una strombatura.
Le pietre. Scisto della scogliera a corsi irregolari, pietra scura avanzata dal fusto, blocchi con i licheni dove batte il sole, rappezzi
di arenaria dove il muro è stato rifatto; cantoni chiari come quelli della torre. In alto a ponente il mare ha portato via le punte di sei
gradini e con loro il cordone: lì si vede il pietrame di dentro.
Le misure sono in `pianta.GIRO` (`BASE`, `facciata`, `linea`).
"""

import math

import gru_ruota as gr
import numpy as np
import pezzi_veri as pv
import pianta
import scala_a_giro as sg
import torre as t
from pezzi_veri import corsi, onda

pv.LATI.update(scisto=1.6, arenaria=1.7, pietra_licheni=1.9)
PIETRE = ("pietra", "scisto", "arenaria", "pietra_licheni")

G = pianta.GIRO
FONDALE = -1.6
SPALLA = -0.95  # sul lato della tavola di marea: dove il muro si ferma e comincia l'arco
CORDONE = 0.42  # dalla linea dei gradini al letto del cordone
MEZZA, FRECCIA, IMPOSTA, SALE, CONCIO = 0.95, 0.85, 14.49, 0.60, 0.33  # l'arco zoppo: mezza luce, freccia, quota in mezzo, pendenza, spessore
PEDUCCIO = (12.2, 15.06)  # dove i corsi cominciano a sporgere e dove sono fuori del tutto
FERITOIE = [(3, 7.0, 7.52), (5, 9.40, 9.94), (5, 12.30, 12.84)]
DOCCIONI = [(1, 0.55), (2, 1.05), (3, -0.75), (5, -0.55)]  # lato, x: sotto il cordone
SCOLI = [(1, -0.4, 2.6), (1, 1.1, 2.6), (2, 0.2, 2.6), (3, -0.9, 2.6), (3, 0.8, 2.6), (4, 0.1, 2.6), (5, 0.7, 2.6)]
USCITE = [(1, 0.9, 5.3), (2, 0.5, 6.4), (4, 0.75, 8.7), (4, -0.9, 6.1), (5, -0.95, 7.9), (3, 0.9, 9.3)]  # pietre cadute dalla faccia
ROTTI = {1: [(4.6, 1.1, 0.13)], 2: [(8.0, 0.8, 0.12)], 3: [(6.2, 1.7, 0.16)], 4: [(9.8, 1.5, 0.16), (4.2, 0.9, 0.12)], 5: [(11.4, 1.3, 0.15), (6.0, 1.0, 0.12)]}


def gradi(k, x, ap):
    return k * 45 + np.degrees(np.arctan2(x, ap))


def crollo(g):
    """Quanto manca in cima al muro nel tratto rovinato."""
    u = np.clip((np.asarray(g, float) - (G.DA + 32 * G.PASSO)) / (4 * G.PASSO), 0, 1)
    return 0.72 * np.sin(math.pi * u) ** 0.7 * (1 + 0.22 * np.sin(u * 23) + 0.12 * np.sin(u * 51))


def cima(k, x, ap):
    """Il letto del cordone: fin lì arrivano i corsi."""
    g = gradi(k, x, ap)
    return np.where(g > G.A, t.PIANO - 0.22, G.linea(g) - CORDONE - crollo(g))


def mosso(p):
    """Un muro tirato su a occhio: i corsi ondeggiano di due dita."""
    p = np.asarray(p, float).copy()
    p[:, 2] += 0.022 * onda(p * (1, 1, 0.3), 901, 4.0)
    return p


def pelle(k, x, z):
    """Che pietra tocca a quel punto: i materiali stanno a chiazze, come arrivavano i carichi."""
    return su(k, np.array([x]), np.zeros(1), np.array([z]))


def su(k, x, y, z, ap=None):
    return t.su_lato(k, np.asarray(x, float), y, z, G.facciata(z) if ap is None else ap)


def quale(c, k, x, z, piatta=False):
    p = pelle(k, x, z)
    rappezzo = float(onda(p, 911, 2.6)[0]) + 0.25 * c.a_caso(-1, 1)
    vecchia = float(onda(p, 912, 3.4)[0]) + 0.35 * c.a_caso(-1, 1)
    if rappezzo > 0.95 and z > 2.4:
        return "arenaria", pv.tinta_pietra(c, c.a_caso(0.72, 0.92))
    if vecchia > 0.72 and not piatta:
        return "pietra", sg.tono_scuro(c, 1.25)
    if vecchia < -0.80 and z > 4:
        return "pietra_licheni", pv.tinta_pietra(c, c.a_caso(0.62, 0.86))
    caldo = c.a_caso(0, 1)
    return "scisto", (np.array([1.0, 0.97, 0.92]) * caldo + np.array([0.80, 0.86, 0.92]) * (1 - caldo)) * c.a_caso(0.78, 1.18)


def fitta(z, k=0):
    """La rete delle pietre: fitta dove si arriva a toccarle dalla banchina, più larga verso il mare, che si guarda da otto metri."""
    return (0.17 if z < 7.5 else 0.24) if k < 3 else (0.24 if z < 5 else 0.33)


def letto(c, k, a, b, z0, z1, dietro=0.05, scuro=0.85):
    """La malta dietro una pietra."""
    n = 1 if cima(k, np.array([a, b]), 4.3).min() > z1 + 0.05 else 4
    x = np.linspace(a, b, n + 1)
    zt = np.clip(np.minimum(z1, cima(k, x, G.facciata(z1))), z0, None)
    q = np.r_[np.stack([x, np.full(n + 1, z0)], 1), np.stack([x, zt], 1)]
    f = np.array([[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)])
    c.aggiungi("pietra", mosso(su(k, q[:, 0], dietro, q[:, 1])), f, q[f], t.MALTA * scuro * c.a_caso(0.9, 1.12), False)


def concio(c, k, a, b, z0, z1, mat, tinta, fuori, spesso=0.16, tondo=0.034, fianco=False, malta=True):
    """Una pietra della faccia; quelle sotto il cordone sono tagliate sulla sua pendenza."""
    x = np.linspace(a, b, 9)
    libero = x[np.minimum(z1, cima(k, x, G.facciata(z1))) > z0 + 0.05]
    if malta:
        letto(c, k, a, b, z0, z1)
    if len(libero) < 2 or libero[-1] - libero[0] < 0.07:
        return
    a, b, h = libero[0], libero[-1], z1 - z0 - 0.014

    def porta(p):
        x = a + 0.007 + p[:, 0]
        alto = np.minimum(z1, cima(k, x, G.facciata(z1))) - z0 - 0.014
        z = z0 + 0.007 + p[:, 2] / h * alto
        return mosso(su(k, x, p[:, 1] - fuori, z))
    pv.blocco(c, mat, (b - a - 0.014, spesso, h), porta, tondo * c.a_caso(0.7, 1.4), fitta(z0, k), 0.006, 0.016, tinta, dentro=0.38,
              muschio=0.35 * c.a_caso(0, 1) * math.exp(-max(z0 - 1.5, 0) / 3), senza=((1, 1),))


def rotto(k, z):
    r = 0.0
    for zc, h, fondo in ROTTI.get(k, ()):
        r = max(r, fondo * math.sqrt(max(1 - ((z - zc) / h) ** 2, 0)))
    return r


def cantone(c, k, a, b, z0, z1, mat, tinta, fuori, ap=None):
    """La pietra piegata sullo spigolo fra il lato k e il successivo; dove il mare l'ha rotta è a scaglie."""
    faccia = ap or G.facciata
    male = rotto(k, (z0 + z1) / 2) * c.a_caso(0.6, 1.15)
    scaglie = [(male * c.a_caso(0.5, 1.0), c.a_caso(-0.45, 0.45), c.a_caso(-0.5, 0.5), c.a_caso(0.3, 0.6)) for _ in range(4)]
    lunga, h = a + b - 0.014, z1 - z0 - 0.014
    m = float(faccia(z1)) * t.TAN
    taglio = lambda s: np.where(s < 0, cima(k, m + s, float(faccia(z1))), cima((k + 1) % 8, s - m, float(faccia(z1)))) if ap is None else np.full(np.shape(s), 99.0)
    if taglio(np.array([-a])).max() < z0 + 0.05:
        return

    def porta(p, pezzo=(0.0, 1.0)):
        x = (pezzo[0] + (pezzo[1] - pezzo[0]) * p[:, 0] / lunga) * 2
        s = np.where(x < 1, (x - 1) * (a - 0.007), (x - 1) * (b - 0.007))
        z = z0 + 0.007 + p[:, 2] / h * np.clip(np.minimum(z1, taglio(s)) - z0 - 0.014, 0.02, None)
        y = p[:, 1] - fuori
        if male > 0.02:
            y = y + np.clip(np.max([d + i * (z - (z0 + z1) / 2) + j * s - r * np.abs(s) for d, i, j, r in scaglie], axis=0), 0, 0.15) * np.clip(1 - p[:, 1] / 0.2, 0, 1)
        return mosso(t.su_spigolo(k, s, y, z, faccia(z)))
    modi = dict(tondo=0.036, ruvido=0.006, grosso=0.015, colore=tinta, dentro=0.35, muschio=0.3 * c.a_caso(0, 1) * math.exp(-max(z0 - 1.5, 0) / 3))
    misure = (lunga, 0.2, h)
    if pv.blocco is gr.cassa:
        stato = c.caso.bit_generator.state
        for pezzo, chiuso in (((0.0, 0.5), 1), ((0.5, 1.0), -1)):
            c.caso.bit_generator.state = stato
            pv.blocco(c, mat, misure, lambda p, pezzo=pezzo: porta(p, pezzo), senza=((1, 1), (0, chiuso)), **modi)
    else:
        utile, passo = lunga - 2 * min(0.036, 0.3 * min(misure)), (0.07 if k < 2 else 0.09) if male > 0.02 else fitta(z0, k)
        pv.blocco(c, mat, misure, porta, passo=utile / 2 / max(1, round(utile / passo / 2)), senza=((1, 1),), **modi)
    if ap is None:  # la malta sulle due facce
        for lato, s0, s1 in ((k, m - a, m - 0.02), (k + 1, 0.02 - m, b - m)):
            letto(c, lato, s0, s1, z0, z1, 0.075 + 0.8 * male)


def vano(c, k, x0, x1, z0, z1, fondo, scuro=0.10):
    """Un buco nella faccia: quattro guance e il buio in fondo."""
    q = np.array([(x0, 0.03, z0), (x1, 0.03, z0), (x1, 0.03, z1), (x0, 0.03, z1), (x0, fondo, z0), (x1, fondo, z0), (x1, fondo, z1), (x0, fondo, z1)])
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]
    uv = np.array([q[i][:, [0, 1]] + q[i][:, [2, 2]] for i in f])
    c.aggiungi("pietra", mosso(su(k, q[:, 0], q[:, 1], q[:, 2])), f, uv, np.r_[np.full(4, 0.45), np.full(4, scuro)][:, None] * np.array([1, 0.95, 0.88]), False)


def strombatura(c, k, z0, z1):
    """La feritoia della torre vista da fuori: guance che si aprono, soglia in pendenza, architrave chiaro."""
    m, giu, su_ = 0.29, z0 - 0.12, z1 + 0.18
    q = np.array([(-m, giu), (m, giu), (m, su_), (-m, su_), (-0.15, z0), (0.15, z0), (0.15, z1), (-0.15, z1)])
    y = np.r_[np.full(4, 0.04), G.facciata(q[4:, 1]) - t.lama(q[4:, 1]) + 0.02]
    p = mosso(su(k, q[:, 0], y, q[:, 1]))
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    uv = np.array([np.stack([y[i], q[i].sum(1)], 1) for i in f])
    c.aggiungi("scisto", p, f, uv, np.r_[np.full(4, 0.75), np.full(4, 0.40)][:, None] * np.ones(3), False)
    concio(c, k, -m - 0.17, m + 0.19, su_, su_ + 0.24, "pietra", sg.tono_chiaro(c, 0.95), 0.035, 0.3)
    concio(c, k, -m - 0.10, m + 0.12, giu - 0.13, giu, "pietra", sg.tono_chiaro(c, 0.85), 0.055, 0.3)


def quote_dei_corsi(c):
    """Massi al piede, pietre da due braccia a mezzo, pezzi piccoli in alto; ogni tanto un corso sottile che rimette in piano."""
    fisse = [FONDALE, 2.35]
    for _, z0, z1 in sorted(FERITOIE, key=lambda f: f[1]):
        fisse += [z0 - 0.25, z0 - 0.12, z1 + 0.18, z1 + 0.42]
    fisse += [17.4]
    quote = [FONDALE]
    for da, a in zip(fisse[:-1], fisse[1:]):
        misura = (0.40, 0.58) if a < 2.4 else (0.26, 0.40) if a < 7 else (0.19, 0.33)
        quote += (da + corsi(c, a - da, *misura)[1:]).tolist() if a - da > 0.45 else [a]
    piene = [quote[0]]
    for z0, z1 in zip(quote[:-1], quote[1:]):
        if z1 - z0 > 0.29 and 3 < z0 and c.caso.random() < 0.22 and not any(abs(z0 - (f - 0.12)) < 0.02 or abs(z1 - f + 0.12) < 0.02 for _, f, _ in FERITOIE):
            piene.append(z0 + 0.12)
        piene.append(z1)
    return piene


def muro(c, da, a):
    """I lati da `da` ad `a`, ognuno con il cantone che lo chiude."""
    quote = quote_dei_corsi(pv.Cantiere(77))
    for j, (z0, z1) in enumerate(zip(quote[:-1], quote[1:])):
        zm, h = (z0 + z1) / 2, z1 - z0
        mezzo, piatta = float(G.facciata(zm)) * t.TAN, h < 0.16
        c.caso = np.random.default_rng(5000 + j * 10)
        orli = {}
        for k in range(-1, 6):  # tutti, anche se poi se ne disegna una parte: i due pezzi si toccano sul cantone
            grande = 1.35 if z0 < 2.3 else 1.0
            lunga, corta = c.a_caso(0.42, 0.62) * grande, c.a_caso(0.20, 0.30) * grande
            orli[k] = (lunga, corta) if (j + k) % 2 else (corta, lunga)
        for k in range(da, a + 1):
            c.caso = np.random.default_rng(5000 + j * 10 + k + 1)
            if k < 6:
                mat, tinta = ("arenaria", pv.tinta_pietra(c, 0.88)) if c.caso.random() < 0.16 else ("pietra", sg.tono_chiaro(c, 0.86))
                cantone(c, k, *orli[k], z0, z1, mat, tinta, c.a_caso(0.012, 0.04))
            x0 = 1.0 if k == 0 else -mezzo + orli[k - 1][1]
            x1 = SPALLA if k == 6 else mezzo - orli[k][0]
            if k == 0 and z1 < pianta.BANCHINA - 0.2 or cima(k, np.array([x0, x1]), 4.3).max() < z0 + 0.05:
                continue
            tratti = [(x0, x1)]
            for lato, f0, f1 in FERITOIE:
                if lato != k:
                    continue
                g = 0.29 if f0 - 0.13 < zm < f1 + 0.19 else 0.48 if f1 + 0.17 < zm < f1 + 0.43 else 0.41 if f0 - 0.26 < zm < f0 - 0.11 else 0
                if g:
                    tratti = [(x0, -g), (g + (0 if g == 0.29 else -0.0), x1)]
            for x0, x1 in tratti:
                s = x0
                while x1 - s > 0.05:
                    e = s + min(c.a_caso(1.3, 2.7) * max(h, 0.2), 1.15) * (1.9 if piatta else 1)
                    e = x1 if x1 - e < max(0.16, h * 0.7) else e
                    foro = next((x for q, x, z in SCOLI if q == k and z0 < z <= z1 and s < x < e), None)
                    if foro is not None:
                        vano(c, k, foro - 0.05, foro + 0.05, z0, z0 + min(0.2, h), 0.5, 0.03)
                        for u, v in ((s, foro - 0.05), (foro + 0.05, e)):
                            if v - u > 0.05:
                                concio(c, k, u, v, z0, z1, *quale(c, k, (u + v) / 2, zm), c.a_caso(0.0, 0.03))
                    elif any(q == k and z0 < z <= z1 and s < x <= e for q, x, z in USCITE):
                        vano(c, k, s, e, z0, z1, 0.15, 0.62)
                    else:
                        fine = k == 6 and e == x1
                        mat, tinta = quale(c, k, (s + e) / 2, zm, piatta)
                        if fine:
                            mat, tinta = "pietra", sg.tono_chiaro(c, 0.86)
                        concio(c, k, s, e, z0, z1, mat, tinta, c.a_caso(-0.008, 0.042) + (0.012 if piatta else 0), (0.44 if j % 2 else 0.66) if fine else 0.16)
                    s = e


def spalla(c):
    """Il fianco del muro verso la tavola di marea, fino all'imposta dell'arco."""
    quote = quote_dei_corsi(pv.Cantiere(77))
    for j, (z0, z1) in enumerate(zip(quote[:-1], quote[1:])):
        if z0 > IMPOSTA + 0.4:
            break
        fuori, zm = 0.44 if j % 2 else 0.66, (z0 + z1) / 2
        fondo = float(G.facciata(zm) - t.lama(zm)) + 0.10
        tagli = [fuori - 0.05, fondo] if fondo - fuori < 0.5 else [fuori - 0.05, fuori + c.a_caso(0.22, 0.34), fondo]
        for y0, y1 in zip(tagli[:-1], tagli[1:]):
            porta = lambda p, y0=y0, z0=z0, s=c.a_caso(-0.012, 0.018): mosso(su(6, SPALLA - 0.36 + s + p[:, 0], y0 + 0.007 + p[:, 1], z0 + 0.007 + p[:, 2]))
            pv.blocco(c, *[(m, (0.36, y1 - y0 - 0.014, z1 - z0 - 0.014), porta) for m in (quale(c, 6, SPALLA, zm)[0],)][0], 0.03, 0.2, 0.006, 0.014,
                      sg.tono_scuro(c, 1.3) if c.caso.random() < 0.3 else pv.tinta_pietra(c, 0.9), dentro=0.35, senza=((0, 0),))
        q = np.array([(0.03, z0), (fondo, z0), (fondo, z1), (0.03, z1)])
        c.aggiungi("pietra", mosso(su(6, np.full(4, SPALLA - 0.05), q[:, 0], q[:, 1])), [[0, 1, 2, 3]], q[None], t.MALTA * 0.8, False)


def cordone(c):
    """Un concio per gradino: piano di sopra, dove posa la lastra, in pendenza di sotto."""
    for i in range(G.GRADINI):
        c.caso = np.random.default_rng(7000 + i)
        a, b = G.DA + i * G.PASSO, G.DA + (i + 1) * G.PASSO
        if i in G.ROVINA and G.ROVINA[i] < 0.9:
            continue
        sopra, ap = G.quota(i) - sg.SPESSA, float(G.facciata(G.quota(i)))
        largo = math.radians(b - a) * ap
        fuori = 0.045 + c.a_caso(0, 0.015)

        def porta(p, a=a, sopra=sopra, largo=largo, fuori=fuori):
            g = a + 0.08 + p[:, 0] / largo * (G.PASSO - 0.16)
            sotto = G.linea(g) - CORDONE
            z = sotto + (sopra + 0.03 - sotto) * p[:, 2] / 0.34
            return sg.polo(g, G.facciata(z) + fuori - p[:, 1], z)
        vecchio = c.caso.random() < 0.25
        pv.blocco(c, "pietra" if vecchio else "arenaria", (largo, 0.32, 0.34), porta, 0.026, 0.17, 0.004, 0.010,
                  sg.tono_chiaro(c, 0.86) if vecchio else pv.tinta_pietra(c, 0.92), dentro=0.32, muschio=0.25 * c.a_caso(0, 1), senza=((1, 1),))


def sotto_il_cordone(c, da, a):
    """Una striscia di malta dietro il cordone e l'ultimo corso, tagliato in pendenza: lì le pietre non arrivano da sole a chiudere."""
    g = np.arange(max(da, G.DA - 1.5), min(a, G.FINE_BASE) + 0.1, 1.5)
    alto = G.linea(g) - CORDONE - crollo(g) + 0.06 * (crollo(g) < 0.02)
    n = len(g)
    p = mosso(np.concatenate([sg.polo(g, G.facciata(z) - 0.07, z) for z in (alto - 0.75, alto)]))
    f = np.array([[i, i + 1, n + i + 1, n + i] for i in range(n - 1)])
    uv = np.stack([np.tile(g / 57.3 * 4.2, 2), np.repeat([0, 0.75], n)], 1)[f]
    c.aggiungi("pietra", p, f, uv, t.MALTA * 0.8, False)


def mensole(c):
    """In alto le lastre si allungano: quel che esce dal muro lo porta una mensola per gradino."""
    dove = [(G.quota(i), G.DA + (i + 0.14) * G.PASSO, G.DA + (i + 0.88) * G.PASSO, G.orlo(G.quota(i))) for i in range(G.GRADINI)]
    dove += [(t.PIANO, a + 1.0, b - 1.0, G.IN_CIMA) for a, b in zip(np.linspace(G.A, G.ARRIVO, 5)[:-1], np.linspace(G.A, G.ARRIVO, 5)[1:])]
    for z, g0, g1, orlo in dove:
        muro = float(G.facciata(z))
        sporge = orlo - muro - 0.10
        if sporge < 0.14:
            continue
        alta, largo = 0.20 + 0.45 * sporge, math.radians(g1 - g0) * (muro + sporge / 2)

        def porta(p, g0=g0, g1=g1, z=z, muro=muro, sporge=sporge, alta=alta, largo=largo):
            v, h = p[:, 1] / (sporge + 0.12), np.clip(p[:, 2] / alta, 0, 1)
            sbalzo = -0.12 + v * (0.18 + (sporge - 0.06) * np.sin(h * math.pi / 2) ** 0.9)
            return sg.polo(g0 + p[:, 0] / largo * (g1 - g0), muro + sbalzo, z - sg.SPESSA - alta + p[:, 2])
        pv.blocco(c, "pietra", (largo, sporge + 0.12, alta), porta, 0.022, 0.21, 0.003, 0.007, sg.tono_chiaro(c, 0.92), dentro=0.3, senza=((1, 0), (2, 1)))
        sg.raddrizza(c)


def arco_in(th, h=0.0):
    """Un punto dell'arco zoppo sul lato della tavola: x e quota; h va verso fuori."""
    x, z = MEZZA * np.cos(th), IMPOSTA + SALE * MEZZA * np.cos(th) + FRECCIA * np.sin(th)
    dx, dz = -MEZZA * np.sin(th), -SALE * MEZZA * np.sin(th) + FRECCIA * np.cos(th)
    n = np.hypot(dx, dz)
    return x + dz / n * h, z - dx / n * h


def arco(c):
    n = 11
    tagli = np.linspace(math.pi, 0, n + 1) + np.r_[0, [c.a_caso(-0.03, 0.03) for _ in range(n - 1)], 0]
    for i, (a, b) in enumerate(zip(tagli[:-1], tagli[1:])):
        x, z = arco_in(np.array([a, b]), CONCIO / 2)
        largo, fuori = float(np.hypot(x[1] - x[0], z[1] - z[0])), 0.035 + c.a_caso(0, 0.02)

        def porta(p, a=a, b=b, largo=largo, fuori=fuori):
            x, z = arco_in(a + (b - a) * (0.008 + 0.984 * p[:, 0] / largo), p[:, 2])
            return su(6, x, p[:, 1] - fuori, z)
        pv.blocco(c, "arenaria" if i % 4 == 1 else "pietra", (largo, 1.22, CONCIO), porta, 0.026, 0.17, 0.004, 0.009,
                  pv.tinta_pietra(c, 0.90) if i % 4 == 1 else sg.tono_chiaro(c, 0.90), dentro=0.34, senza=((1, 1),))
    th = np.linspace(math.pi, 0, 19)  # la malta fra i conci, vista da sotto
    x, z = arco_in(th, 0.05)
    p = np.concatenate([su(6, x, y, z) for y in (0.03, 1.15)])
    f = np.array([[i, i + 19, i + 20, i + 1] for i in range(18)])
    c.aggiungi("pietra", p, f, np.stack([np.tile(th, 2), np.repeat([0, 1.1], 19)], 1)[f], t.MALTA * 0.6, True)
    # sopra i reni: il riempimento fra l'arco e il cordone
    th = np.linspace(math.pi, 0, 25)
    ex, ez = arco_in(th, CONCIO - 0.02)
    ex[0], ex[-1] = -1.45, 1.45
    ez[0], ez[-1] = ez[1], ez[-2]
    for dietro in (0.063, 0.9):  # la malta davanti, e dietro un secondo piano che chiude la vista
        q = np.r_[np.stack([ex, ez], 1), np.stack([ex, np.maximum(cima(6, ex, 3.9), ez)], 1)]
        f = np.array([[i, i + 1, 26 + i, 25 + i] for i in range(24)])
        c.aggiungi("pietra", su(6, q[:, 0], dietro, q[:, 1]), f, q[f], t.MALTA * 0.85, False)
    for verso in (-1, 1):
        z = ez[1] if verso < 0 else ez[-2]
        while z < 17.0:
            z1 = z + c.a_caso(0.17, 0.27)
            meta = ex[ez > (z + z1) / 2]
            if not len(meta):
                break
            orlo = float(meta.min() if verso < 0 else meta.max())
            fine = float(G.facciata(z)) * t.TAN - 0.24
            x0, x1 = (-fine, orlo) if verso < 0 else (orlo, fine)
            if verso < 0:
                x0 = SPALLA - 0.02  # più a sinistra c'è già il muro
            s = x0
            while x1 - s > 0.08:
                e = s + c.a_caso(0.24, 0.46)
                e = x1 if x1 - e < 0.15 else e
                concio(c, 6, s, e, z, z1, *quale(c, 6, (s + e) / 2, z), c.a_caso(0, 0.025), malta=False)
                s = e
            z = z1


def peduccio(c):
    """Corsi murati nel fusto che sporgono uno sull'altro, e sopra il pezzo di muro che porta l'arrivo."""
    z0, z1 = PEDUCCIO
    quote = z0 + corsi(c, z1 - z0, 0.27, 0.36)
    quote = np.r_[quote, z1 + corsi(c, t.PIANO - 0.22 - z1, 0.20, 0.32)[1:]]
    pieno = lambda z: 1.05 * np.clip((np.asarray(z, float) - z0) / (z1 - z0), 0, 1) ** 0.85
    for j, (a, b) in enumerate(zip(quote[:-1], quote[1:])):
        s = min((b - z0) / (z1 - z0), 1.0)
        d0, d1 = float(pieno(a)), float(pieno(b))

        def faccia(z, a=a, b=b, d0=d0, d1=d1):
            h = np.clip((np.asarray(z, float) - a) / (b - a), 0, 1)
            return t.lama(z) + d0 + (d1 - d0) * np.sin(h * math.pi / 2) ** 0.7
        sinistra, destra = MEZZA + 0.27 * (1 - s), -0.35 + 1.08 * s ** 0.7
        m0, m1 = (float(faccia(b)) * t.TAN,) * 2
        lunga = j % 2
        if a > z1 - 0.01:  # a destra dell'arco i corsi li mette `arco`
            sinistra = m0 - 0.24
        la, lb = min(m0 - sinistra, 0.44 if lunga else 0.26), 0.30 if lunga else 0.50
        cantone(c, 6, la, lb, a, b, "pietra", sg.tono_chiaro(c, 0.90), 0.01, faccia)
        for k, x0, x1 in ((6, sinistra, m0 - la), (7, -m1 + lb, destra)):
            s0 = x0
            while x1 - s0 > 0.06:
                e = s0 + c.a_caso(0.34, 0.60)
                e = x1 if x1 - e < 0.2 else e
                fondo = d1 + 0.14

                def porta(p, k=k, s0=s0, a=a, b=b, faccia=faccia, fondo=fondo):
                    z = a + 0.006 + p[:, 2]
                    ap = faccia(z)
                    return t.su_lato(k, s0 + 0.006 + p[:, 0], p[:, 1] / fondo * (ap - t.lama(z) + 0.12), z, ap)
                mat, tinta = quale(c, k, (s0 + e) / 2, (a + b) / 2)
                if a < z1 - 0.01 and c.caso.random() < 0.6:
                    mat, tinta = "pietra", sg.tono_chiaro(c, 0.84)
                pv.blocco(c, mat, (e - s0 - 0.012, fondo, b - a - 0.012), porta, 0.030, 0.19, 0.005, 0.011, tinta, dentro=0.36, senza=((1, 1),))
                s0 = e
        # l'anima: dietro le giunte non si deve vedere il cielo
        for k, x0, x1 in ((6, sinistra + 0.03, m0 - 0.05), (7, 0.05 - m1, destra - 0.04)):
            if x1 - x0 > 0.05 and d0 > 0.1:
                gr.cassa(c, "pietra", (x1 - x0, d0, b - a), lambda p, k=k, x0=x0, a=a, d0=d0: t.su_lato(k, x0 + p[:, 0], p[:, 1], a + p[:, 2] - 0.004 * (k == 7), t.lama(a + p[:, 2]) + d0 - 0.05), 0.01, 0.5, 0.0, 0.0, t.MALTA * 0.75)


def pietrame(c):
    """Il tratto rovinato: il cordone è in mare, e del muro si vede il ripieno, che scende dal gradino all'orlo."""
    passi = [i for i in G.ROVINA if G.ROVINA[i] < 0.9]
    giri = np.linspace(G.DA + min(passi) * G.PASSO - 0.6, G.DA + (max(passi) + 1) * G.PASSO + 0.6, 26)
    righe = []
    for g in giri:
        i = int(np.clip((g - G.DA) / G.PASSO, min(passi), max(passi)))
        sotto = float(G.linea(G.DA + i * G.PASSO)) - 0.03
        k = int((g + 22.5) // 45)
        orlo = float(G.linea(g)) - CORDONE - float(crollo(g))
        muro, resta, fuori = G.muro(sotto), G.resta(i) - 0.10, float(G.facciata(orlo)) - 0.05
        righe.append([sg.polo(g, a, z) for a, z in ((muro - 0.05, sotto), (resta, sotto), ((resta + fuori) / 2, (sotto + orlo) / 2 + 0.05), (fuori, orlo), (fuori, orlo - 0.35))])
    p = np.array(righe).reshape(-1, 3)
    f = np.array([[i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5] for i in range(25) for j in range(4)])
    uv = np.stack([p[:, 0] + p[:, 1], p[:, 2] + p[:, 0]], 1)[f]
    c.aggiungi("pietra", p, f, uv, t.MALTA * 0.62, True)
    for n in range(74):
        g = c.a_caso(giri[0] + 1, giri[-1] - 1)
        i = int(np.clip((g - G.DA) / G.PASSO, min(passi), max(passi)))
        sotto, orlo = float(G.linea(G.DA + i * G.PASSO)) - 0.03, float(G.linea(g)) - CORDONE - float(crollo(g))
        resta, fuori = G.resta(i) - 0.08, float(G.facciata(orlo)) - 0.10
        u = (n % 5) / 4 * 0.9 + c.a_caso(0, 0.1)
        ap, z = resta + (fuori - resta) * u, sotto + (orlo - sotto) * u
        misure = np.array([c.a_caso(0.18, 0.40), c.a_caso(0.16, 0.30), c.a_caso(0.11, 0.21)])
        giro, piega = c.a_caso(-0.6, 0.6), c.a_caso(-0.3, 0.3)
        centro = sg.polo(g, ap - 0.02, min(z - misure[2] * 0.30, sotto - misure[2] * 0.62))
        ca, sa = math.cos(math.radians(g + 90) + giro), math.sin(math.radians(g + 90) + giro)

        def porta(p):
            q = p - misure / 2
            return centro + np.stack([q[:, 0] * ca - q[:, 1] * sa, q[:, 0] * sa + q[:, 1] * ca, q[:, 2] + piega * q[:, 1]], 1)
        mat, tinta = [("scisto", pv.tinta_pietra(c, 0.95)), ("pietra", sg.tono_scuro(c, 1.3)), ("scisto", pv.tinta_pietra(c, 0.8)), ("arenaria", pv.tinta_pietra(c, 0.75))][int(c.caso.integers(4))]
        pv.blocco(c, mat, tuple(misure), porta, 0.045, 0.16, 0.010, 0.022, tinta, dentro=0.30)


def doccioni(c, da, a):
    """Un canale di pietra che esce due spanne dal muro e butta l'acqua lontano dal piede."""
    for k, x in DOCCIONI:
        if not da <= k <= a:
            continue
        z = float(cima(k, x, 4.2)) - 0.20
        misure = (0.24, 0.78, 0.17)

        def porta(p, k=k, x=x, z=z):
            u, v = p[:, 0] - 0.12, 0.30 - p[:, 1]  # v: quanto esce dal muro, da 0,30 dentro a 0,48 fuori
            fuori = np.clip(0.48 - p[:, 1], -0.3, 0.48)
            gola = 0.075 * np.exp(-((u / 0.065) ** 4)) * (p[:, 2] > 0.1)
            stretto = 1 - 0.22 * np.clip(fuori / 0.48, 0, 1)
            return su(k, x + u * stretto, -fuori, z + p[:, 2] * (1 - 0.15 * np.clip(fuori / 0.48, 0, 1)) - gola - 0.10 * fuori, float(G.facciata(z)))
        pv.blocco(c, "pietra", misure, porta, 0.018, 0.04, 0.003, 0.006, sg.tono_chiaro(c, 0.80), dentro=0.25, muschio=0.35)


def raccordo(c):
    """Fra il piede del contrafforte e la banchina resterebbe una fessura sull'acqua: la chiude un corso di massi a filo del piano."""
    x0, x1, y1, sopra = -0.62, 0.03, 6.02, pianta.BANCHINA
    quote = np.r_[FONDALE, FONDALE + corsi(c, sopra - 0.14 - FONDALE, 0.40, 0.55)[1:]]
    for j, (z0, z1) in enumerate(zip(quote[:-1], quote[1:])):
        y0 = y1 - (0.7 if j % 2 else 0.45)
        mat, tinta = [("scisto", pv.tinta_pietra(c, 1.0)), ("pietra", sg.tono_chiaro(c, 0.82)), ("pietra", sg.tono_scuro(c, 1.4))][j % 3]
        esce = c.a_caso(-0.02, 0.03)
        pv.blocco(c, mat, (x1 - x0, y1 - y0, z1 - z0 - 0.012), lambda p, y0=y0, z0=z0, e=esce: np.stack([x0 + p[:, 0], y0 + p[:, 1] + e, z0 + 0.006 + p[:, 2]], 1),
                  0.035, 0.17, 0.006, 0.016, tinta, dentro=0.35, muschio=0.4 * c.a_caso(0, 1), senza=((1, 0), (0, 0)))
    y = 4.98
    while y < y1 + 0.02:
        e = min(y + c.a_caso(0.36, 0.52), y1 + 0.05)
        e = y1 + 0.05 if y1 + 0.05 - e < 0.2 else e
        pv.blocco(c, "pietra", (x1 - x0, e - y - 0.01, 0.14), (x0, y + 0.005, sopra - 0.143 - c.a_caso(0, 0.01)), 0.02, 0.2, 0.003, 0.006, pv.tinta_pietra(c, 0.88), dentro=0.32, muschio=0.4 * c.a_caso(0, 1))
        y = e
        if y >= y1 + 0.04:
            break


def imbiancato(k, x, z, p):
    """Dove la calce del fusto ha preso anche il contrafforte ed è rimasta: sotto lo zero è sana."""
    caduto = onda(p, 931, 3.0) * 0.80 + onda(p, 932, 0.9) * 0.30 + onda(p, 933, 0.18) * 0.10 + 0.30 + 0.45 * np.clip((z - 11.5) / 1.5, 0, 1)
    caduto += 1.6 * np.exp(-np.maximum(z - 4.4, 0) / 0.8)  # al piede l'umido la stacca
    giu = cima(k, x, G.facciata(z)) - z
    caduto += 0.7 * np.exp(-((np.clip(giu, 0, None) / 0.30) ** 2)) + 9 * (giu < 0.03)  # sotto il cordone la lava la pioggia
    for lato, z0, z1 in FERITOIE:
        if lato == k:
            caduto = np.where((np.abs(x) < 0.56) & (z > z0 - 0.32) & (z < z1 + 0.5), 9, caduto)
    mezzo = G.facciata(z) * t.TAN
    caduto += 0.75 * np.exp(-(((mezzo - np.abs(x)) / 0.30) ** 2))  # gli spigoli li consuma il vento
    for q, u, h in USCITE:
        if q == k:
            caduto += 1.2 * np.exp(-(((x - u) / 0.6) ** 2) - ((z - h) / 0.4) ** 2)
    return caduto


def calce(c, da, a):
    """La mano di calce che continua giù dal fusto: una pelle sottile, che dove è caduta scende dietro le pietre."""
    passo = 0.17 if pv.blocco is gr.cassa else 0.07 if da == 0 else 0.095
    for k in range(da, a + 1):
        largo = (SPALLA if k == 6 else 2.0)
        x, z = np.arange(-2.0, largo + passo, passo), np.arange(3.8, 15.4, passo)
        n = len(x)
        X, Z = (v.ravel() for v in np.meshgrid(x, z))
        mezzo = G.facciata(Z) * t.TAN
        X = np.clip(X, -mezzo, SPALLA - 0.02 if k == 6 else mezzo)
        if k == 0:
            X = np.maximum(X, 1.02)
        p = su(k, X, 0.0, Z)
        caduto = imbiancato(k, X, Z, p)
        sano = np.clip(0.5 - caduto / 0.08, 0, 1)
        fuori = -0.07 + sano * (0.07 + 0.040) + (0.012 * onda(p, 84, 0.5) + 0.006 * onda(p, 85, 0.16)) * sano
        q = (np.arange(len(z) - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
        f = np.stack([q, q + 1, q + n + 1, q + n], 1)
        f = f[(sano[f] > 0.02).any(1)]
        if not len(f):
            continue
        usati, f2 = np.unique(f, return_inverse=True)
        tinta = np.array([0.80, 0.76, 0.67]) * (1 + 0.09 * onda(p, 86, 1.3) + 0.05 * onda(p, 87, 0.3))[:, None]
        orlo = np.clip(1 - np.abs(caduto + 0.06) / 0.10, 0, 1)
        tinta = tinta * (1 - 0.35 * orlo[:, None]) * np.where((sano < 0.9)[:, None], np.array([0.66, 0.62, 0.55]), 1.0)
        c.aggiungi("calce", mosso(su(k, X, -fuori, Z))[usati], f2.reshape(-1, 4), np.stack([X + 5 * k, Z], 1)[f], tinta[usati], True)
    # il velo che la calce ha lasciato nella grana, attorno alle chiazze
    for m in PIETRE:
        for i, (p, f, uv, tinta, liscio) in enumerate(c.parti[m]):
            p = np.asarray(p, float)
            g = sg.giro(p)
            if len(p) < 9 or p[:, 2].max() < 4 or not (g.min() > da * 45 - 23 and g.max() < min(a * 45 + 23, 250)):
                continue
            k = int((np.median(g) + 22.5) // 45)
            ak = math.radians(k * 45)
            x = -math.sin(ak) * (p[:, 0] - t.X) + math.cos(ak) * (p[:, 1] - t.Y)
            nuda = imbiancato(k, x, p[:, 2], p)
            velo = 0.55 * np.clip(1 - nuda / 0.7, 0, 1) ** 1.3 * np.clip(0.75 + 0.6 * onda(p, 88, 0.45) + 0.35 * onda(p, 89, 0.12), 0.1, 1)
            tinta = np.asarray(tinta, float) * np.ones((len(p), 1))
            c.parti[m][i] = (p, f, uv, tinta * (1 - velo[:, None]) + np.array([0.68, 0.65, 0.58]) * velo[:, None], liscio)


# ---------------------------------------------------------------- il tempo

def intemperie(c):
    """Le stesse cause della torre, più il mare: fango d'alga dove sta l'acqua, denti di cane al filo della marea, colate sotto i doccioni."""
    bocche = [sg.polo(gradi(k, x, 4.3), float(G.facciata(6)) + 0.2, float(cima(k, x, 4.2)) - 0.2) for k, x in DOCCIONI]
    bocche += [np.asarray(su(k, np.array([x]), np.zeros(1), np.array([z])))[0] for k, x, z in SCOLI]
    for nome in (*PIETRE, "calce"):
        for i, (p, f, uv, tinta, liscio) in enumerate(c.parti.get(nome, [])):
            p = np.asarray(p, float)
            tinta = np.asarray(tinta, float) * np.ones((len(p), 1))
            z, g = p[:, 2], sg.giro(p)
            chiazza = np.clip(onda(p, 63, 0.9) * 0.7 + onda(p, 64, 0.25) * 0.4 + 0.5, 0, 1)
            striscia = np.clip(onda(p * (1, 1, 0.08), 61, 0.34) * 0.9 + onda(p * (1, 1, 0.05), 62, 0.13) * 0.5 + 0.35, 0, 1)
            monte = sg.verso(g, 70.0, 100.0)
            # sotto il cordone l'acqua dei gradini sbava, ma poco: la portano via i doccioni
            giu = G.linea(np.clip(g, G.DA, G.A)) - CORDONE - z
            bagna = 0.45 * np.clip(1 - giu / 0.9, 0, 1) * striscia * (giu > 0) * (nome != "arenaria")
            for q in bocche:
                lato = np.hypot(p[:, 0] - q[0], p[:, 1] - q[1])
                cala = q[2] - z
                bagna = np.maximum(bagna, 0.75 * np.exp(-((lato / (0.24 + 0.05 * np.clip(cala, 0, 4))) ** 2)) * np.clip(1 - cala / 5.0, 0, 1) * (cala > 0) * (0.45 + 0.55 * striscia))
            tinta = tinta * (1 - bagna[:, None]) + tinta * np.array([0.34, 0.37, 0.27]) * bagna[:, None]
            # il verde dell'umido, più alto dalla parte di monte
            umido = np.clip(1.05 * np.exp(-np.maximum(z - 1.6, 0) / (0.7 + 2.0 * monte)) * (0.35 + chiazza) - 0.25, 0, 0.62)
            tinta = tinta * (1 - umido[:, None]) + np.array([0.20, 0.25, 0.11]) * (0.6 + 0.6 * chiazza[:, None]) * umido[:, None]
            # la fascia di marea: nera sotto, orlata di denti di cane
            filo = 1.05 + 0.18 * onda(p, 921, 1.1)
            nera = np.clip((filo - z) / 0.35, 0, 1) * 0.80
            tinta = tinta * (1 - nera[:, None]) + np.array([0.085, 0.095, 0.065]) * (0.7 + 0.6 * chiazza[:, None]) * nera[:, None]
            denti = 0.55 * np.exp(-(((z - filo - 0.16) / 0.13) ** 2)) * np.clip(onda(p, 922, 0.10) + 0.35, 0, 1)
            tinta = tinta * (1 - denti[:, None]) + np.array([0.70, 0.68, 0.60]) * denti[:, None]
            sale = 0.16 * sg.verso(g, sg.VENTO, 95.0) * np.clip(chiazza * 1.5 - 0.45, 0, 1) * np.clip((z - 2.5) / 2, 0, 1)
            tinta = tinta * (1 - sale[:, None]) + np.array([0.82, 0.80, 0.74]) * sale[:, None]
            c.parti[nome][i] = (p, f, uv, tinta, liscio)


# ---------------------------------------------------------------- i pezzi per torre.py

def verso_il_paese(c):
    """Da accanto alla porta al lato di monte: quello che si vede dalla banchina."""
    muro(c, 0, 2)
    calce(c, 0, 2)
    c.caso = np.random.default_rng(8001)
    sotto_il_cordone(c, 0, 112.5)
    raccordo(c)
    doccioni(c, 0, 2)
    finito(c, lambda g: g < 112.4)


def verso_il_largo(c):
    muro(c, 3, 6)
    calce(c, 3, 6)
    c.caso = np.random.default_rng(8002)
    for k, z0, z1 in FERITOIE:
        strombatura(c, k, z0, z1)
    sotto_il_cordone(c, 112.5, 360)
    spalla(c)
    arco(c)
    peduccio(c)
    pietrame(c)
    mensole(c)
    doccioni(c, 3, 6)
    finito(c, lambda g: g >= 112.4)


def finito(c, mio):
    """Il cordone è uno solo: ogni pezzo tiene i conci del suo lato."""
    d = pv.Cantiere(0)
    cordone(d)
    for m, pietre in d.parti.items():
        c.parti[m] += [q for q in pietre if mio(float(sg.giro(np.mean(q[0], axis=0)[None])[0]))]
    intemperie(c)


def coperta(p):
    """Quali punti del fusto stanno dentro il contrafforte, dove nessuno li vede."""
    p = np.asarray(p, float)
    g = sg.giro(p)
    dentro = (g > 19) & (g < 250) & (p[:, 2] < G.linea(g) - CORDONE - crollo(g) - 0.30)
    for k, z0, z1 in FERITOIE:
        dentro &= ~((np.abs((g - k * 45 + 180) % 360 - 180) < 9) & (p[:, 2] > z0 - 0.4) & (p[:, 2] < z1 + 0.4))
    return dentro


def alleggerisci(c):
    """Toglie dal fusto pietre, malta e calce rimaste dietro il contrafforte."""
    for m, pietre in c.parti.items():
        tenute = []
        for p, f, uv, tinta, liscio in pietre:
            via = coperta(p)
            f = np.asarray(f)
            if m == "calce":
                sta = ~via[f].all(1)
                if not sta.any():
                    continue
                usati, f2 = np.unique(f[sta], return_inverse=True)
                p, f, uv, tinta = np.asarray(p)[usati], f2.reshape(-1, 4), np.asarray(uv)[sta], (np.asarray(tinta) * np.ones((len(p), 1)))[usati]
            elif via.all():
                continue
            tenute.append((p, f, uv, tinta, liscio))
        c.parti[m] = tenute


def ombra(c):
    """Corpi pieni appena dentro la faccia: uno ogni due gradini, più arco e peduccio."""
    ritaglio = 247.5 + 9.0
    for a, b, za, zb, ca, cb in G.spicchi_della_base():
        fa, fb, fg = (float(G.facciata(z)) - 0.05 for z in (za, zb, 0.0))
        gr.prisma(c, [G.punto(g, r, 0.0) for g, r in ((a, 2.7), (a, fg), (b, fg), (b, 2.7))], [G.punto(g, r, z - 0.04) for g, r, z in ((a, 2.7, za), (a, fa, za - ca), (b, fb, zb - cb), (b, 2.7, zb))])
    for a, b, za, zb in ((ritaglio, 270.0, 15.35, 15.35), (270.0, 284.0, 15.35, 15.9), (284.0, 292.5, 13.6, 13.4), (292.5, 308.0, 13.4, 13.7), (308.0, 325.0, 13.7, 14.6)):
        sa, sb = (float(min(G.linea(g), t.PIANO)) - 0.25 for g in (a, b))
        gr.prisma(c, [G.punto(g, r, z) for g, r, z in ((a, 2.7, za), (a, 3.45, za), (b, 3.45, zb), (b, 2.7, zb))], [G.punto(g, r, z) for g, r, z in ((a, 2.7, sa), (a, 3.78, sa), (b, 3.78, sb), (b, 2.7, sb))])
