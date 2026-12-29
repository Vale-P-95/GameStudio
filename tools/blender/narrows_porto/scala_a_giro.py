"""La scala di pietra che gira intorno alla torre della luce, la calce del fusto e i segni del tempo. La usa `torre.py`.

La scala. Chi cura il fuoco esce sul pianerottolo della porta verde, piega verso il paese e gira intorno alla torre in senso
antiorario: sessanta gradini, quattro quinti di giro. Ogni gradino è una lastra infilata nel muro per una spanna, che posa sul contrafforte di `base_scala.py`.
Il giro passa sopra la tavola di marea e non copre nessuna feritoia, e arriva al varco della balaustra che guarda la gru. In cima la
galleria sporge: lì le lastre si allungano, così la testa di Wren resta fuori dalle mensole. Il corrimano è una cima passata negli
occhielli di ritti di ferro. Il tratto rovinato è a ponente, dove battono le onde del largo: mancano le punte di sei gradini e la cima è
strappata, ma contro il muro restano sessanta centimetri buoni, quindi si passa sempre. Le misure sono in `pianta.GIRO`.

La veste. Il fusto è di pietra scura della scogliera con i cantonali di pietra chiara; sopra, una mano di calce che faceva da segnale di
giorno. Il tempo ha sempre una causa: la calce è caduta dove battono vento e spruzzi, al piede dove l'umido sale e attorno alle
lastre murate; l'acqua cola sotto mensole e gradini; le alghe stanno in basso e verso monte; la fuliggine sopra il fuoco e sottovento.
I colori moltiplicano la grana e il gioco li legge lineari: qui sono scritti così.
"""

import math

import gru_ruota as gr
import numpy as np
import pezzi_veri as pv
import pianta
import torre as t
from pezzi_veri import onda

G = pianta.GIRO
VENTO = 225.0  # da dove battono vento e spruzzi: fra ponente e il mare
SPESSA = 0.20
CALCE_DA = 4.3  # più giù gli spruzzi non le hanno mai dato tregua


def otto(g):
    """Quanto l'ottagono è più lontano dell'asse del lato, a quell'angolo."""
    return 1 / np.cos(np.radians((np.asarray(g, float) + 22.5) % 45 - 22.5))


def polo(g, ap, z):
    g, ap, z = np.broadcast_arrays(np.asarray(g, float), np.asarray(ap, float), np.asarray(z, float))
    r = ap * otto(g)
    return np.stack([t.X + np.cos(np.radians(g)) * r, t.Y + np.sin(np.radians(g)) * r, z], -1)


def raddrizza(c):
    """Nei pezzi scritti "verso fuori" lungo il giro le facce nascono a rovescio: Godot mostrerebbe il dentro della pietra."""
    p, f, uv, tinta, liscio = c.parti["pietra"][-1]
    c.parti["pietra"][-1] = (p, f[:, ::-1], uv[:, ::-1], tinta, liscio)


def lastra(c, g0, g1, dentro, orlo, z, tinta, rotta=False, consumo=0.018):
    """Una lastra dal muro all'orlo, incavata dai passi; se è rotta la punta è a scaglie."""
    largo = math.radians(g1 - g0) * (dentro + orlo) / 2
    lunga = orlo - dentro
    piani = [(c.a_caso(-0.5, 0.5), c.a_caso(-0.6, 0.6), c.a_caso(0, 0.09)) for _ in range(3)]

    def porta(p):
        u, v = p[:, 0] / largo, p[:, 1]
        if rotta:
            manca = np.max([d + a * (u - 0.5) * largo + b * (p[:, 2] - SPESSA / 2) for a, b, d in piani], axis=0)
            v = v - np.clip(manca, 0, 0.3) * np.clip((v - lunga + 0.3) / 0.3, 0, 1)
        passi = consumo * np.exp(-(((dentro + v) - (G.muro(z) + 0.62)) / 0.30) ** 2) * (p[:, 2] > SPESSA * 0.5)
        return polo(g0 + u * (g1 - g0), dentro + v, z - SPESSA + p[:, 2] - passi)
    pv.blocco(c, "pietra", (largo, lunga, SPESSA), porta, 0.022, 0.13, 0.004, 0.008, tinta, dentro=0.28, muschio=0.12 * c.a_caso(0, 1), senza=((1, 0),))
    raddrizza(c)


def mensola(c, g0, g1, z, sporge, alta, tinta):
    """Sotto la lastra: una pietra a quarto di cerchio, infilata nel muro."""
    muro = G.muro(z) - 0.06
    largo = math.radians(g1 - g0) * (muro + sporge / 2)

    def porta(p):
        u, v, h = p[:, 0] / largo, p[:, 1] / sporge, p[:, 2] / alta
        sbalzo = v * (0.20 + (sporge - 0.20) * np.sin(np.clip(h, 0, 1) * math.pi / 2) ** 0.9)
        return polo(g0 + u * (g1 - g0), muro + sbalzo, z - SPESSA - alta + p[:, 2])
    pv.blocco(c, "pietra", (largo, sporge, alta), porta, 0.020, 0.15, 0.003, 0.006, tinta, dentro=0.3, senza=((1, 0), (2, 1)))
    raddrizza(c)


def senza_traccia(c, fai):
    """Fa scorrere i numeri a caso senza tenere i pezzi."""
    prima = {m: len(v) for m, v in c.parti.items()}
    fai()
    for m, v in c.parti.items():
        del v[prima[m]:]


def scala(c):
    """I gradini, il pianerottolo davanti al varco, i ritti e la cima."""
    for i in range(G.GRADINI):
        z, g = G.quota(i), G.DA + i * G.PASSO
        orlo, muro, rotta = G.orlo(z), G.muro(z), i in G.ROVINA
        lastra(c, g + 0.05, g + G.PASSO + 0.55, muro - 0.05, G.resta(i) + (0 if rotta else c.a_caso(-0.02, 0.02)), z - c.a_caso(0, 0.008), tono_chiaro(c, 0.98), rotta)
        if not rotta or G.ROVINA[i] > 0.7:  # le mensole di prima: ora c'è il contrafforte. Restano i loro numeri a caso, così le lastre approvate non cambiano
            senza_traccia(c, lambda: mensola(c, g + G.PASSO * 0.14, g + G.PASSO * 0.88, z, min((orlo - muro) * 0.70, G.ROVINA.get(i, 9) * 0.7), 0.24 + 0.26 * (orlo - muro - G.LARGA) / 0.6, tono_chiaro(c, 0.92)))
    giri = np.linspace(G.A, G.ARRIVO, 5)
    for a, b in zip(giri[:-1], giri[1:]):
        lastra(c, a + 0.06, b - 0.06, 3.40, G.IN_CIMA, t.PIANO, tono_chiaro(c, 1.0), consumo=0.0)
        senza_traccia(c, lambda: mensola(c, a + 1.3, b - 1.3, t.PIANO, 1.45, 0.62, tono_chiaro(c, 0.94)))
    ferro = np.array([0.30, 0.20, 0.14])  # mangiato dal sale
    ritti = []
    for i, g, z, ap in G.ritti():
        storto = c.a_caso(-0.35, 0.35) if i < G.GRADINI else 0.0
        ritti.append((i, g, z, ap, storto))
        pv.filo(c, [polo(g, ap, z - 0.12), polo(g, ap, z + 0.4), polo(g + storto * 0.5, ap + 0.01, z + 0.75), polo(g + storto, ap + 0.015, z + 1.0)], 0.017, "ferro", ferro, 7)
        for h in (0.95, 0.50):
            pv.anello(c, np.zeros(3), 0.036, 0.008, lambda p, d=polo(g + storto * (h > 0.7), ap - 0.02, z + h): p[:, [0, 2, 1]] + d, "ferro", ferro, 10, 5)
        pv.anello(c, np.zeros(3), 0.035, 0.014, lambda p, d=polo(g, ap, z + 0.008): p + d, "ferro", ferro, 10, 5)
    canapa = np.array(gr.CANAPA) * 0.92
    for h, grosso in ((0.95, 0.021), (0.50, 0.015)):
        capi = [(i, polo(g + storto * (h > 0.7), ap - 0.02, z + h)) for i, g, z, ap, storto in ritti]
        for (i, a), (j, b) in zip(capi[:-1], capi[1:]):
            if G.strappo(i, j):  # due capi che pendono
                for capo, verso in ((a, 1), (b, -1)):
                    giu = c.a_caso(0.9, 1.5) if h > 0.7 else 0.5
                    pv.filo(c, [capo, capo + (0.02, 0.03 * verso, -0.12), capo + (0.0, 0.05 * verso, -giu * 0.5), capo + (0.03, 0.03 * verso, -giu)], grosso, "corda", canapa, 7)
                continue
            u = np.linspace(0, 1, 9)
            p = a + (b - a) * u[:, None]
            p[:, 2] -= (0.10 + c.a_caso(-0.03, 0.05)) * 4 * u * (1 - u)
            pv.filo(c, p, grosso, "corda", canapa * c.a_caso(0.9, 1.05), 7)


def ombra(c):
    """Un cuneo pieno per gradino: l'ombra della scala, appena dentro le pietre."""
    for i in range(G.GRADINI):
        z, a, b = G.quota(i), G.DA + i * G.PASSO, G.DA + (i + 1) * G.PASSO
        muro, resta = G.muro(z) - 0.08, G.resta(i) - 0.03
        gr.prisma(c, [G.punto(g, r, q) for g, r, q in ((a, muro, z - 0.40), (a, resta, z - 0.17), (b, resta, z - 0.17), (b, muro, z - 0.40))],
                  [G.punto(g, r, z - 0.03) for g, r in ((a, muro), (a, resta), (b, resta), (b, muro))])
    for a, b in ((G.A, 315.0), (315.0, G.ARRIVO)):
        gr.prisma(c, [G.punto(g, r, t.PIANO - h) for g, r, h in ((a, 2.9, 0.7), (a, G.IN_CIMA - 0.03, 0.17), (b, G.IN_CIMA - 0.03, 0.17), (b, 2.9, 0.7))],
                  [G.punto(g, r, t.PIANO - 0.03) for g, r in ((a, 2.9), (a, G.IN_CIMA - 0.03), (b, G.IN_CIMA - 0.03), (b, 2.9))])


# ---------------------------------------------------------------- la veste

def giro(p):
    return np.degrees(np.arctan2(p[:, 1] - t.Y, p[:, 0] - t.X)) % 360


def verso(g, da, largo):
    """Uno dove si guarda verso `da`, zero oltre `largo` gradi."""
    d = np.abs((g - da + 180) % 360 - 180)
    return np.clip(1 - d / largo, 0, 1)


def sotto_i_gradini(p):
    """L'acqua che cola sul muro sotto la scala: uno appena sotto, zero un metro e mezzo più giù."""
    g = giro(p)
    z = t.SOGLIA + (g - G.DA) / G.PASSO * G.ALZATA
    giu = z - 0.25 - p[:, 2]
    dentro = (g > G.DA) & (g < G.ARRIVO) & (giu > -0.05)
    return dentro * np.clip(1 - giu / 1.5, 0, 1)


def intemperie(c, fuliggine=False):
    """Il tempo sul colore: colate, alghe, sale, licheni, fumo. Ogni macchia ha la sua causa."""
    for nome in ("pietra", "calce"):
        for i, (p, f, uv, tinta, liscio) in enumerate(c.parti.get(nome, [])):
            tinta = np.asarray(tinta, float) * np.ones((len(p), 1))
            z, g = p[:, 2], giro(p)
            striscia = np.clip(onda(p * (1, 1, 0.10), 61, 0.34) * 0.9 + onda(p * (1, 1, 0.05), 62, 0.13) * 0.5 + 0.35, 0, 1)
            chiazza = np.clip(onda(p, 63, 0.9) * 0.7 + onda(p, 64, 0.25) * 0.4 + 0.5, 0, 1)
            cola = np.maximum(sotto_i_gradini(p), np.clip((z - t.MENSOLE + 2.6) / 2.6, 0, 1) * (z < t.MENSOLE + 0.1))
            cola = np.maximum(cola, 0.7 * np.clip((z - t.FASCIA + 1.5) / 1.5, 0, 1) * (z < t.FASCIA))
            bagna = 0.80 * cola * striscia
            tinta = tinta * (1 - bagna[:, None]) + tinta * np.array([0.22, 0.23, 0.19]) * bagna[:, None]
            # le alghe: al piede dove arrivano gli spruzzi, e più su dalla parte di monte
            monte = verso(g, 70.0, 100.0)
            alga = np.clip(1.25 * np.exp(-np.maximum(z - t.PIEDE, 0) / (0.8 + 1.5 * monte)) * (0.45 + chiazza) - 0.18, 0, 0.8)
            tinta = tinta * (1 - alga[:, None]) + np.array([0.10, 0.14, 0.055]) * (0.6 + 0.6 * chiazza[:, None]) * alga[:, None]
            # il sale: dove batte il vento la superficie schiarisce
            sale = 0.12 * verso(g, VENTO, 95.0) * np.clip(chiazza * 1.5 - 0.45, 0, 1) * np.clip((z - 5.5) / 2, 0, 1) * (z < t.PIANO)
            sporca = 0.30 * verso(g, VENTO, 110.0) * np.clip(striscia * 1.6 - 0.5, 0, 1) * (nome == "calce")  # gli spruzzi colano e la ingrigiscono
            tinta = tinta * (1 - sporca[:, None] * np.array([0.8, 0.85, 1.0]))
            tinta = tinta * (1 - sale[:, None]) + np.array([0.86, 0.85, 0.80]) * sale[:, None]
            # l'ocra dei licheni, a isole
            ocra = 0.5 * np.clip((onda(p, 51, 1.5) * 0.75 + onda(p, 52, 0.40) * 0.45 - 0.62) / 0.4, 0, 1) * (z < t.PIANO + 1.1)
            tinta = tinta * (1 - ocra[:, None]) + t.OCRA * np.clip(tinta.mean(1, keepdims=True) / 0.85, 0.45, 1.05) * ocra[:, None]
            if fuliggine:  # il fumo sale e va sottovento
                fumo = np.clip((z - t.PIANO - 1.5) / 1.5, 0, 1) * (0.35 + 0.45 * verso(g, VENTO + 180, 120.0)) * (0.5 + 0.6 * chiazza)
                tinta = tinta * (1 - np.clip(fumo, 0, 0.75)[:, None] * np.array([0.80, 0.82, 0.86]))
            c.parti[nome][i] = (p, f, uv, tinta, liscio)


def tono_scuro(c, chiara=1.0):
    """La pietra della scogliera: grigio ferro, ogni pezzo un po' più verde o più bruno. Il gioco legge la tinta lineare: qui è scritta così."""
    base = np.array([(0.21, 0.225, 0.245), (0.16, 0.175, 0.19), (0.26, 0.25, 0.235), (0.19, 0.215, 0.20)])[c.caso.integers(4)]
    return base * c.a_caso(0.80, 1.15) * chiara


def tono_chiaro(c, chiara=1.0):
    return np.array([1.12, 1.08, 0.99]) * c.a_caso(0.90, 1.08) * chiara


def caduta(Q, Z, muro):
    """Dove la calce è venuta via: sopra lo zero si vede la pietra, sotto è sana."""
    da_z = CALCE_DA
    caduto = onda(muro, 81, 2.6) * 0.75 + onda(muro, 82, 0.8) * 0.26 + onda(muro, 83, 0.17) * 0.09
    caduto += 0.80 * verso(Q, VENTO, 115.0) - 0.52  # dal lato del vento
    caduto += 1.3 * np.exp(-np.maximum(Z - da_z, 0) / 0.55)  # al piede l'umido sale e la stacca
    vicino = np.abs(Z - (t.SOGLIA + (Q - G.DA) / G.PASSO * G.ALZATA)) * (Q > G.DA - 4) + 9 * (Q <= G.DA - 4)
    caduto += 0.55 * np.exp(-((vicino / 0.30) ** 2))  # attorno alle lastre murate, che si muovono
    caduto -= 0.35 * np.clip((Z - 15.2) / 0.8, 0, 1)  # sotto le mensole è riparata
    caduto = np.where((np.abs(Z - t.FASCIA) < 0.13), 9, caduto)
    for k, m, z0, z1 in t.APERTURE:
        d = np.radians((Q - k * 45 + 180) % 360 - 180)
        x = np.tan(np.clip(d, -1.2, 1.2)) * t.lama(Z)
        largo = 0.20 if m > 0.3 else 0.10
        caduto = np.where((np.abs(d) < 1) & (np.abs(x) < m + largo) & (Z > z0 - 0.06) & (Z < z1 + 0.42), 9, caduto)
    return caduto


def intonaco(c, da_z, a_z, passo=0.055):
    """La calce: una pelle di tre dita, liscia dov'è sana; dove è caduta scende dietro le pietre, che tornano a vista."""
    n, righe = int(2 * math.pi * 3.2 / passo), int((a_z - da_z) / passo)
    g, z = np.linspace(0, 360, n + 1), np.linspace(da_z, a_z, righe + 1)
    Q, Z = (v.ravel() for v in np.meshgrid(g, z))
    muro = polo(Q, t.lama(Z), Z)
    muro[np.isclose(Q, 360), :2] = polo(0.0, t.lama(Z[np.isclose(Q, 360)]), 0.0)[:, :2]
    caduto = caduta(Q, Z, muro)
    sano = np.clip(0.5 - caduto / 0.07, 0, 1)
    gonfio = 0.010 * onda(muro, 84, 0.8) + 0.004 * onda(muro, 85, 0.2)
    sp = -0.055 + sano * (0.055 + 0.036) + gonfio * sano
    p = polo(Q, t.lama(Z) + sp, Z)
    q = (np.arange(righe)[:, None] * (n + 1) + np.arange(n)[None]).ravel()
    f = np.stack([q, q + 1, q + n + 2, q + n + 1], 1)
    f = f[(sano[f] > 0.02).any(1)]
    usati, f2 = np.unique(f, return_inverse=True)
    f2 = f2.reshape(f.shape)
    uv = np.stack([Q / 360 * 20.0, Z], 1)[f]
    calce = np.array([0.90, 0.86, 0.77]) * (1 + 0.07 * onda(muro, 86, 1.3) + 0.04 * onda(muro, 87, 0.3))[:, None]
    orlo = np.clip(1 - np.abs(caduto + 0.06) / 0.10, 0, 1)  # il bordo della caduta è sporco e umido
    calce = calce * (1 - 0.35 * orlo[:, None])
    calce = np.where((sano < 0.9)[:, None], calce * np.array([0.66, 0.62, 0.55]), calce)
    c.aggiungi("calce", p[usati], f2, uv, calce[usati], True)

    # le pietre tutte sotto la calce sana non le vede nessuno
    def scoperta(pietra):
        p = np.asarray(pietra[0])
        z = p[:, 2]
        if z.min() < da_z + 0.02 or z.max() > a_z - 0.02 or len(p) < 5:
            return True
        return bool((caduta(giro(p), z, p) > -0.13).any())
    c.parti["pietra"] = [q for q in c.parti["pietra"] if scoperta(q)]

    # vicino al bordo la calce ha lasciato un velo nella grana: più si va lontano, più la pietra è nuda
    for i, (p, f, uv, tinta, liscio) in enumerate(c.parti["pietra"]):
        p = np.asarray(p)
        nuda = caduta(giro(p), p[:, 2], p)
        velo = 0.62 * np.clip(1 - nuda / 0.75, 0, 1) ** 1.3 * np.clip(0.75 + 0.6 * onda(p, 88, 0.45) + 0.35 * onda(p, 89, 0.12), 0.15, 1) * (p[:, 2] > da_z - 0.3)
        tinta = np.asarray(tinta, float) * np.ones((len(p), 1))
        c.parti["pietra"][i] = (p, f, uv, tinta * (1 - velo[:, None]) + np.array([0.66, 0.63, 0.56]) * velo[:, None], liscio)
