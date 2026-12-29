"""La scala di pietra che gira intorno alla torre della luce, e le vesti di prova del suo muro.

    python3 scala_a_giro.py USCITA.glb [oggi | calce | scogliera | mattone]

La scala. Chi cura il fuoco esce sul pianerottolo della porta verde, piega verso il paese e gira intorno alla torre in senso
antiorario: sessanta gradini, quattro quinti di giro. Ogni gradino è una lastra infilata nel muro per una spanna, con una mensola sotto.
Il giro passa sopra la tavola di marea e sotto nessuna feritoia, e arriva al varco della balaustra che guarda la gru. In cima la
galleria sporge: lì le lastre si allungano, così la testa di Wren resta fuori dalle mensole. Il corrimano è una cima passata negli
occhielli di ritti di ferro. Il tratto rovinato è a ponente, dove battono le onde del largo: mancano le punte di sei gradini e la cima è
strappata, ma contro il muro restano sessanta centimetri buoni, quindi si passa sempre.

Le vesti cambiano solo il fusto. In tutte il tempo ha le stesse cause: vento e spruzzi da mare e ponente, acqua che cola sotto
mensole, gradini e ferri, alghe in basso e verso monte dove il sole non batte, fuliggine sopra il fuoco e sottovento.
"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import torre as t  # noqa: E402
from pezzi_veri import onda, tinta_pietra  # noqa: E402

GRADINI, DA, A, ARRIVO = 60, 14.0, 304.0, 326.0  # gradi intorno all'asse: 0 la porta, 90 il paese, 270 il mare
LARGA, IN_CIMA = 1.15, 4.62  # quanto sporge la lastra; in cima, la distanza dall'asse
ALZATA, PASSO = (t.PIANO - t.SOGLIA) / GRADINI, (A - DA) / GRADINI
ROVINA = {31: 0.98, 32: 0.74, 33: 0.62, 34: 0.60, 35: 0.70, 36: 0.92}  # gradino: quanto ne resta
VENTO = 225.0  # da dove battono vento e spruzzi: fra ponente e il mare
SPESSA = 0.20


def otto(g):
    """Quanto l'ottagono è più lontano dell'asse del lato, a quell'angolo."""
    return 1 / np.cos(np.radians((np.asarray(g, float) + 22.5) % 45 - 22.5))


def polo(g, ap, z):
    g, ap, z = np.broadcast_arrays(np.asarray(g, float), np.asarray(ap, float), np.asarray(z, float))
    r = ap * otto(g)
    return np.stack([t.X + np.cos(np.radians(g)) * r, t.Y + np.sin(np.radians(g)) * r, z], -1)


def quota(i):
    return t.SOGLIA + (i + 1) * ALZATA


def fuori(z):
    """Fin dove arriva la lastra, dall'asse."""
    muro = float(t.lama(z))
    k = min(max((z - 13.4) / 1.1, 0), 1)
    k = k * k * (3 - 2 * k)
    return muro + LARGA + (IN_CIMA - muro - LARGA) * k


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
        passi = consumo * np.exp(-(((dentro + v) - (float(t.lama(z)) + 0.62)) / 0.30) ** 2) * (p[:, 2] > SPESSA * 0.5)
        return polo(g0 + u * (g1 - g0), dentro + v, z - SPESSA + p[:, 2] - passi)
    pv.blocco(c, "pietra", (largo, lunga, SPESSA), porta, 0.022, 0.13, 0.004, 0.008, tinta, dentro=0.28, muschio=0.12 * c.a_caso(0, 1), senza=((1, 0),))


def mensola(c, g0, g1, z, sporge, alta, tinta):
    """Sotto la lastra: una pietra a quarto di cerchio, infilata nel muro."""
    muro = float(t.lama(z)) - 0.06
    largo = math.radians(g1 - g0) * (muro + sporge / 2)

    def porta(p):
        u, v, h = p[:, 0] / largo, p[:, 1] / sporge, p[:, 2] / alta
        sbalzo = v * (0.20 + (sporge - 0.20) * np.sin(np.clip(h, 0, 1) * math.pi / 2) ** 0.9)
        return polo(g0 + u * (g1 - g0), muro + sbalzo, z - SPESSA - alta + p[:, 2])
    pv.blocco(c, "pietra", (largo, sporge, alta), porta, 0.020, 0.15, 0.003, 0.006, tinta, dentro=0.3, senza=((1, 0), (2, 1)))


def scala(c, tono):
    """I gradini, il pianerottolo davanti al varco, i ritti e la cima."""
    ritti = []
    for i in range(GRADINI):
        z, g = quota(i), DA + i * PASSO
        orlo, muro = fuori(z), float(t.lama(z))
        rotta = i in ROVINA
        tinta = tono(c, 0.98)
        lastra(c, g + 0.05, g + PASSO + 0.55, muro - 0.05, muro + ROVINA[i] if rotta else orlo + c.a_caso(-0.02, 0.02), z - c.a_caso(0, 0.008), tinta, rotta)
        lungo = (orlo - muro) * 0.70
        if not rotta or ROVINA[i] > 0.7:
            mensola(c, g + PASSO * 0.14, g + PASSO * 0.88, z, min(lungo, ROVINA.get(i, 9) * 0.7), 0.24 + 0.26 * (orlo - muro - LARGA) / 0.6, tono(c, 0.92))
        if i % 3 == 1 and not rotta:
            ritti.append((i, g + PASSO * 0.5, z, orlo - 0.10))
    giri = np.linspace(A, ARRIVO, 5)
    for a, b in zip(giri[:-1], giri[1:]):
        lastra(c, a + 0.06, b - 0.06, 3.40, IN_CIMA, t.PIANO, tono(c, 1.0), consumo=0.0)
        mensola(c, a + 1.3, b - 1.3, t.PIANO, 1.45, 0.62, tono(c, 0.94))
    ritti += [(60 + j, g, t.PIANO, IN_CIMA - 0.10) for j, g in enumerate((307.0, 316.0, 325.0))]
    ritti += [(70, 325.0, t.PIANO, 3.95)]
    ferro = np.array([0.30, 0.20, 0.14])  # mangiato dal sale
    for _, g, z, ap in ritti:
        storto = c.a_caso(-0.35, 0.35)
        pv.filo(c, [polo(g, ap, z - 0.12), polo(g, ap, z + 0.4), polo(g + storto * 0.5, ap + 0.01, z + 0.75), polo(g + storto, ap + 0.015, z + 1.0)], 0.017, "ferro", ferro, 7)
        for h in (0.95, 0.50):
            pv.anello(c, np.zeros(3), 0.036, 0.008, lambda p, d=polo(g + storto * (h > 0.7), ap - 0.02, z + h): p[:, [0, 2, 1]] + d, "ferro", ferro, 10, 5)
        pv.anello(c, np.zeros(3), 0.035, 0.014, lambda p, d=polo(g, ap, z + 0.008): p + d, "ferro", ferro, 10, 5)
    canapa = np.array(gr.CANAPA) * 0.92
    for h, grosso in ((0.95, 0.021), (0.50, 0.015)):
        prima = None
        for i, g, z, ap in ritti:
            qui = polo(g, ap - 0.02, z + h)
            if prima is not None:
                if prima[0] < 33 < i:  # strappata: due capi che pendono
                    for capo, verso in ((prima[1], 1), (qui, -1)):
                        giu = c.a_caso(0.9, 1.5) if h > 0.7 else 0.5
                        pv.filo(c, [capo, capo + (0.02, 0.03 * verso, -0.12), capo + (0.0, 0.05 * verso, -giu * 0.5), capo + (0.03, 0.03 * verso, -giu)], grosso, "corda", canapa, 7)
                else:
                    u = np.linspace(0, 1, 9)
                    p = prima[1] + (qui - prima[1]) * u[:, None]
                    p[:, 2] -= (0.10 + c.a_caso(-0.03, 0.05)) * 4 * u * (1 - u)
                    pv.filo(c, p, grosso, "corda", canapa * c.a_caso(0.9, 1.05), 7)
            prima = (i, qui)


# ---------------------------------------------------------------- le vesti

def giro(p):
    return np.degrees(np.arctan2(p[:, 1] - t.Y, p[:, 0] - t.X)) % 360


def verso(g, da, largo):
    """Uno dove si guarda verso `da`, zero oltre `largo` gradi."""
    d = np.abs((g - da + 180) % 360 - 180)
    return np.clip(1 - d / largo, 0, 1)


def sotto_i_gradini(p):
    """L'acqua che cola sul muro sotto la scala: uno appena sotto, zero un metro e mezzo più giù."""
    g = giro(p)
    z = t.SOGLIA + (g - DA) / PASSO * ALZATA
    giu = z - 0.25 - p[:, 2]
    dentro = (g > DA) & (g < ARRIVO) & (giu > -0.05)
    return dentro * np.clip(1 - giu / 1.5, 0, 1)


def intemperie(c, veste, fuliggine):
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
            sale = (0.12 if veste == "scogliera" else 0.30) * verso(g, VENTO, 95.0) * np.clip(chiazza * 1.5 - 0.45, 0, 1) * np.clip((z - 5.5) / 2, 0, 1) * (z < t.PIANO)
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
    base = np.array([(0.18, 0.195, 0.22), (0.13, 0.145, 0.16), (0.23, 0.22, 0.21), (0.16, 0.185, 0.175)])[c.caso.integers(4)]
    return base * c.a_caso(0.80, 1.15) * chiara


def tono_chiaro(c, chiara=1.0):
    return np.array([1.12, 1.08, 0.99]) * c.a_caso(0.90, 1.08) * chiara


def mattoni(c, k, a, b, z0, z1, tinta, muschio, sporge, ap=None, spesso=0.12, tondo=0.028):
    """Al posto di una pietra, i suoi mattoni: il sale ne ha scavati molti dal lato del vento, la malta è rimasta in fuori."""
    n = max(1, round((z1 - z0) / 0.078))
    h = (z1 - z0) / n
    for j in range(n):
        z = z0 + j * h
        s = a - (0.12 if (round(z / h) % 2) else 0.0)
        while s < b - 0.01:
            e = s + 0.245
            da, fino = max(s, a), min(e, b)
            s = e
            if fino - da < 0.035:
                continue
            centro = t.su_lato(k, np.array([(da + fino) / 2]), np.zeros(1), np.array([z]))
            vento = float(verso(giro(centro), VENTO, 110.0)[0])
            malato = float(onda(centro, 71, 1.1)[0]) * 0.6 + float(onda(centro, 72, 0.35)[0]) * 0.35 + 0.55 * vento - 0.42
            scavo = np.clip(malato, 0, 1) * c.a_caso(0.3, 1.0) * 0.085
            if scavo > 0.058 and c.a_caso(0, 1) < 0.4:
                continue  # si è sbriciolato: resta il letto di malta
            cotto = np.array([(0.86, 0.50, 0.37), (0.76, 0.42, 0.31), (0.93, 0.59, 0.43), (0.66, 0.38, 0.30), (0.84, 0.55, 0.43)])[c.caso.integers(5)] ** 1.7 * c.a_caso(0.84, 1.08)
            if scavo > 0.012:  # dove la pelle è andata il cotto è più chiaro e polveroso
                cotto = cotto * 0.72 + np.array([0.68, 0.42, 0.29]) * 0.28

            def porta(p, da=da, z=z, scavo=scavo):
                bordo = np.clip(np.minimum(p[:, 0], fino - da - p[:, 0]) / 0.05, 0, 1)
                return t.su_lato(k, da + 0.005 + p[:, 0], p[:, 1] + scavo * (0.75 + 0.25 * bordo) + c.a_caso(-0.004, 0.004), z + 0.005 + p[:, 2])
            gr.cassa(c, "pietra", (fino - da - 0.010, 0.09, h - 0.010), porta, 0.010, 0.3, 0.0, 0.0, cotto, dentro=0.25, senza=((1, 1),))


def intonaco(c, da_z, a_z):
    """La calce: una pelle di tre dita, liscia dov'è sana; dove è caduta scende dietro le pietre, che tornano a vista."""
    passo = 0.045
    n, righe = int(2 * math.pi * 3.2 / passo), int((a_z - da_z) / passo)
    g, z = np.linspace(0, 360, n + 1), np.linspace(da_z, a_z, righe + 1)
    G, Z = np.meshgrid(g, z)
    G, Z = G.ravel(), Z.ravel()
    muro = polo(G, t.lama(Z), Z)
    muro[np.isclose(G, 360), :2] = polo(0.0, t.lama(Z[np.isclose(G, 360)]), 0.0)[:, :2]
    caduto = onda(muro, 81, 2.6) * 0.75 + onda(muro, 82, 0.8) * 0.26 + onda(muro, 83, 0.17) * 0.09
    caduto += 0.80 * verso(G, VENTO, 115.0) - 0.52  # dal lato del vento
    caduto += 1.3 * np.exp(-np.maximum(Z - da_z, 0) / 0.55)  # al piede l'umido sale e la stacca
    vicino = np.abs(Z - (t.SOGLIA + (G - DA) / PASSO * ALZATA)) * (G > DA - 4) + 9 * (G <= DA - 4)
    caduto += 0.55 * np.exp(-((vicino / 0.30) ** 2))  # attorno alle lastre murate, che si muovono
    caduto -= 0.35 * np.clip((Z - 15.2) / 0.8, 0, 1)  # sotto le mensole è riparata
    caduto = np.where((np.abs(Z - t.FASCIA) < 0.13), 9, caduto)
    for k, m, z0, z1 in t.APERTURE:
        d = np.radians((G - k * 45 + 180) % 360 - 180)
        x = np.tan(np.clip(d, -1.2, 1.2)) * t.lama(Z)
        largo = 0.20 if m > 0.3 else 0.10
        caduto = np.where((np.abs(d) < 1) & (np.abs(x) < m + largo) & (Z > z0 - 0.06) & (Z < z1 + 0.42), 9, caduto)
    sano = np.clip(0.5 - caduto / 0.07, 0, 1)
    gonfio = 0.010 * onda(muro, 84, 0.8) + 0.004 * onda(muro, 85, 0.2)
    sp = -0.055 + sano * (0.055 + 0.036) + gonfio * sano
    p = polo(G, t.lama(Z) + sp, Z)
    q = (np.arange(righe)[:, None] * (n + 1) + np.arange(n)[None]).ravel()
    f = np.stack([q, q + 1, q + n + 2, q + n + 1], 1)
    f = f[(sano[f] > 0.02).any(1)]
    usati, f2 = np.unique(f, return_inverse=True)
    f2 = f2.reshape(f.shape)
    uv = np.stack([G / 360 * 20.0, Z], 1)[f]
    calce = np.array([1.0, 0.965, 0.89]) * (1 + 0.07 * onda(muro, 86, 1.3) + 0.04 * onda(muro, 87, 0.3))[:, None]
    orlo = np.clip(1 - np.abs(caduto + 0.06) / 0.10, 0, 1)  # il bordo della caduta è sporco e umido
    calce = calce * (1 - 0.35 * orlo[:, None])
    calce = np.where((sano < 0.9)[:, None], calce * np.array([0.66, 0.62, 0.55]), calce)
    c.aggiungi("calce", p[usati], f2, uv, calce[usati], True)


def apri_il_muretto(c, nome):
    """Sul pianerottolo della porta il muretto verso il paese si apre: da lì parte il giro."""
    if nome == "TorreScala":
        mezzo = lambda p: (p.min(0) + p.max(0)) / 2
        via = lambda m: m[0] < -0.40 and m[1] > 4.7 and m[2] > 5.68
        c.parti["pietra"] = [q for q in c.parti["pietra"] if not via(mezzo(q[0]))]


def costruisci(uscita, veste):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pv.LATI["calce"] = 2.4
    dritta, piegata, vecchi_licheni, muretto = t.pietra_dritta, t.pietra_piegata, t.licheni, t.scala
    tono_scala = {"oggi": tinta_pietra, "calce": tinta_pietra, "scogliera": tono_chiaro, "mattone": tono_scuro}[veste]
    fusto_scuro = lambda z: veste == "scogliera" or (veste == "mattone" and z < t.MEZZO)

    def vestita(c, k, a, b, z0, z1, tinta, muschio, sporge, ap=None, **q):
        fascia = abs((z0 + z1) / 2 - t.FASCIA) < 0.1
        if veste == "mattone" and z0 >= t.MEZZO - 0.01 and not fascia and b - a < 0.75 and q.get("grande") is None and ap is None and not architrave(k, a, b, z0):
            return mattoni(c, k, a, b, z0, z1, tinta, muschio, sporge)
        if fusto_scuro(z0) and not fascia:
            tinta = tono_scuro(c, t.tempo(z0))
        elif veste == "scogliera":
            tinta = tono_chiaro(c, t.tempo(z0))
        dritta(c, k, a, b, z0, z1, tinta, muschio, sporge, ap, **q)

    def architrave(k, a, b, z0):
        return any(k == lato and abs(a + b) < 0.01 and abs(z0 - su) < 0.06 for lato, _, _, su in t.APERTURE)

    def angolo(c, k, a, b, z0, z1, tinta, muschio, sporge, ap=None, **q):
        if veste == "scogliera":
            tinta = tono_chiaro(c, t.tempo(z0))
        elif veste == "mattone":
            tinta = tono_scuro(c, 1.05 * t.tempo(z0)) if z0 < t.MEZZO - 0.01 else tinta
        piegata(c, k, a, b, z0, z1, tinta, muschio, sporge, ap, **q)

    if veste != "oggi":
        t.pietra_dritta, t.pietra_piegata = vestita, angolo
        t.licheni = lambda c: None
    for i, nome, fai in ((0, "TorreMuro", t.muro_basso), (0, "TorreMuroAlto", t.muro_alto), (1, "TorreScala", muretto), (2, "TorreFuoco", t.lanterna),
                         (3, "TorreTetto", t.tetto), (4, "TorreRipiano", t.ripiano), (7, "TorreGiro", lambda c: scala(c, tono_scala))):
        c = t.Cantiere(900 + i)
        c.parti.setdefault("calce", [])
        if veste == "oggi":
            fai(c)
            apri_il_muretto(c, nome)
            vecchi_licheni(c)
        else:
            fai(c)
            apri_il_muretto(c, nome)
            if veste == "calce" and nome == "TorreMuro":
                intonaco(c, 4.3, t.MEZZO + 0.02)
            if veste == "calce" and nome == "TorreMuroAlto":
                intonaco(c, t.MEZZO, t.MENSOLE + 0.04)
            intemperie(c, veste, nome in ("TorreFuoco", "TorreTetto"))
        o = c.finisci(nome)
        print(nome, sum(len(q.vertices) - 2 for q in o.data.polygons))
    bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")


if __name__ == "__main__":
    costruisci(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "oggi")
