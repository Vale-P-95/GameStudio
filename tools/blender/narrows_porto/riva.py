"""Fra spiaggia e banchina: la scala sull'acqua, lo scivolo delle barche, le loro spalle e tutti i parapetti.

    python3 riva.py USCITA.glb

A che cosa servono: dalla scala si sbarca con ogni marea, i gradini bassi restano sott'acqua con l'alta; sullo scivolo
le barche salgono alla rimessa sopra due guide di quercia ingrassate, inchiodate nella pietra; i parapetti stanno
dove si cade. Le misure vengono da `pianta.py`. In fondo stampa da che distanza usare le versioni lontane.
"""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta  # noqa: E402
from gru_ruota import FERRO, QUERCIA, borchia  # noqa: E402
from pezzi_veri import Cantiere, corsi, onda, tinta_pietra  # noqa: E402

Z = pianta.BANCHINA
FILO = Z + 0.016  # la faccia di sopra delle lastre, come sul resto della banchina
RX0, RX1, RY0, RY1, RZ = pianta.SCIVOLO
SX, SY, SZ, _, LARGA, ALZATE, ALTA, PEDATA = pianta.SCALE["Scala sull'acqua"]
A0, A1 = SX - LARGA / 2, SX + LARGA / 2  # la gola della scala
SPALLA_EST = 40.0
FUORI = 0.020


def marea(z):
    """Asciutto in alto, scuro e verde dove il mare arriva: come il muro della banchina."""
    t = min(max((z - 0.2) / 1.1, 0), 1)
    return np.array([0.36, 0.42, 0.32]) * (1 - t) + np.array([1.0, 1.0, 0.98]) * t


def alga(z):
    return 0.12 + 0.55 * math.exp(-((z - 0.9) / 0.6) ** 2)


def pendio(y):
    """La quota dello scivolo."""
    return np.clip((np.asarray(y, float) - RY0) / (RY1 - RY0), 0, 1) * RZ


def gradino(y):
    """La quota della scala, sulla linea degli spigoli."""
    return np.clip((np.asarray(y, float) - SY) / PEDATA + 1, 0, ALZATE) * ALTA / ALZATE


def verso(chi, x0, y0, y1, z0):
    """Posa di un muro: a sud ("s", lungo x da x0), a est ("e") o a ovest ("o") lungo y."""
    if chi == "s":
        return lambda p: np.stack([x0 + p[:, 0], y0 - FUORI + p[:, 1] * 0.7, z0 + p[:, 2]], 1)
    if chi == "e":
        return lambda p: np.stack([x0 + FUORI - p[:, 1] * 0.7, y0 + p[:, 0], z0 + p[:, 2]], 1)
    return lambda p: np.stack([x0 - FUORI + p[:, 1] * 0.7, y1 - p[:, 0], z0 + p[:, 2]], 1)


def parete(c, chi, x0, y0, y1, z0, z1, lungo=None, fondo=None, cima=None, bagnata=True, **come):
    lungo = lungo or y1 - y0
    posa = verso(chi, x0, y0, y1, z0)
    if cima:  # il muro finisce sotto una linea inclinata: le pietre si tagliano lì
        dritta = posa
        posa = lambda p: (lambda q: np.c_[q[:, :2], np.minimum(q[:, 2], cima(q[:, 1]) - 0.02)])(dritta(p))
    come = {**dict(pezzo=(0.5, 1.1), corso=(0.34, 0.48), sporge=0.02, tondo=0.04, passo=0.34, sporco=0, chiara=0.97, storto=0.016, spesso=0.16), **come}
    if bagnata:
        come.update(tono=lambda z: marea(z + z0), muschio=lambda z: alga(z + z0))
    da = len(c.parti["pietra"])
    pv.muro(c, lungo, z1 - z0, posa, fondo=fondo, **come)
    if cima:
        sotto_la_linea(c, da, cima)
        q = np.array([(0, 0.035, 0), (lungo, 0.035, 0), (lungo, 0.035, z1 - z0), (0, 0.035, z1 - z0)])
        c.aggiungi("pietra", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], np.array([0.40, 0.38, 0.32]), False)


def sotto_la_linea(c, da, cima):
    """Toglie le pietre finite tutte sopra la linea inclinata, e la malta a strisce, che lì non segue la linea."""
    tenute = []
    for p, f, uv, col, liscio in c.parti["pietra"][da:]:
        giu = (p[:, 2] < cima(p[:, 1]) - 0.021)[f].any(1)
        if len(f) > 1 and giu.any():
            tenute.append((p, f[giu], uv[giu], col, liscio))
    c.parti["pietra"][da:] = tenute


def cordolo(c, da, a, lungo_x=True, alto=0.34, largo=0.62, su=0.0):
    """Pietre lunghe sul bordo, consumate dalle cime. `da` e `a`: angoli opposti del piano, il bordo è il lato basso di y (o di x)."""
    s, fine = (da[0], a[0]) if lungo_x else (da[1], a[1])
    while s < fine - 0.05:
        w = min(c.a_caso(0.8, 1.35), fine - s)
        w = fine - s if fine - s - w < 0.45 else w
        giu = c.a_caso(0, 0.006)
        misure = (w - 0.014, largo, alto) if lungo_x else (largo, w - 0.014, alto)
        dove = (s + 0.007, da[1], FILO + su - alto - giu) if lungo_x else (da[0], s + 0.007, FILO + su - alto - giu)
        pv.blocco(c, "pietra", misure, dove, 0.045, 0.2, 0.004, 0.010, tinta_pietra(c, 0.98), dentro=0.3, muschio=0.35 * c.a_caso(0, 1), senza=((2, 0),))
        s += w


# ---------------------------------------------------------------- la scala

def scala(c):
    h = ALTA / ALZATE
    giunte = []
    for k in range(ALZATE):
        z, y = SZ + k * h, SY + k * PEDATA
        for _ in range(40):
            tagli = np.sort(c.caso.uniform(A0 + 0.5, A1 - 0.5, 1 if c.caso.random() < 0.4 else 2))
            if np.diff(np.r_[A0, tagli, A1]).min() > 0.5 and all(abs(a - b) > 0.15 for a in tagli for b in giunte):
                break
        giunte = list(tagli)
        ultimo = k == ALZATE - 1  # l'ultima pedata è già il bordo del piazzale: qui solo l'alzata, sotto le sue lastre
        fondo, sale = (0.10, -0.115) if ultimo else (PEDATA + 0.08, 0.016)
        for a, b in zip(np.r_[A0, tagli], np.r_[tagli, A1]):
            usa = lambda p, a=a, y=y, z=z: np.stack([a + 0.005 + p[:, 0], y - 0.012 + p[:, 1], z - 0.02 + p[:, 2]
                                                     - 0.016 * np.exp(-((a + p[:, 0] - SX) / 0.55) ** 2) * (p[:, 2] > h * 0.5)], 1)
            pv.blocco(c, "pietra", (b - a - 0.010, fondo, h + 0.02 + sale), usa, 0.026, 0.22, 0.003, 0.006, tinta_pietra(c, 1.0) * marea(z + h) * c.a_caso(0.92, 1.06),
                      dentro=0.34, senza=((2, 0), (1, 1)), muschio=alga(z + h) * c.a_caso(0.2, 1) * 0.8)
        q = np.array([(A0, y + 0.004, z - 0.01), (A1, y + 0.004, z - 0.01), (A1, y + 0.004, z + h - 0.004 + min(sale, 0)), (A0, y + 0.004, z + h - 0.004 + min(sale, 0)), (A1, y + PEDATA + 0.02, z + h - 0.004 + min(sale, 0)), (A0, y + PEDATA + 0.02, z + h - 0.004 + min(sale, 0))])
        f = np.array([[0, 1, 2, 3], [3, 2, 4, 5]])
        c.aggiungi("pietra", q, f, np.array([q[f[0]][:, [0, 2]], q[f[1]][:, :2]]), np.array([0.34, 0.31, 0.26]) * marea(z + h), False)
    # i fianchi della scala che sporgono sulla spiaggia, sotto i primi gradini
    sporge = lambda y: gradino(y) - ALTA / ALZATE + 0.02
    for chi, x in (("o", A0), ("e", A1)):
        parete(c, chi, x, SY, 0.0, -0.35, 0.62, cima=sporge, passo=0.4)
    # dentro la gola: i due muri sopra i gradini
    fine = SY + (ALZATE - 1) * PEDATA
    for chi, x in (("e", A0), ("o", A1)):
        lungo = (lambda s: s) if chi == "e" else (lambda s: fine - s)
        parete(c, chi, x, 0.0, fine, 0.3, FILO - 0.33, fondo=lambda s, g=lungo: np.maximum(gradino(g(np.asarray(s, float))) - 0.30 - 0.3, 0))
    cordolo(c, (A0 - 0.62, 0.62), (A0 - FUORI + 0.045, fine + 0.42), lungo_x=False, su=0.016)  # il bordo della gola verso la banchina
    # l'anello a cui si lega la barca mentre si sbarca
    dove = np.array([A0 + 0.07, 0.62, 2.35])
    pv.anello(c, np.zeros(3), 0.11, 0.015, lambda p: p[:, [2, 0, 1]] + dove - (0, 0, 0.11), "ferro", FERRO * 1.1, 20, 6)
    pv.blocco(c, "ferro", (0.14, 0.06, 0.06), dove - (0.12, 0.03, 0.03), 0.01, 0.3, 0, 0, FERRO)


# ---------------------------------------------------------------- lo scivolo

GUIDE = (RX0 + 1.45, RX1 - 1.45)
GUIDA = 0.24


def scivolo(c):
    da = {m: len(c.parti[m]) for m in c.parti}
    lungo_piano = RY1 - RY0
    ciuffo, pv.cuscino = pv.cuscino, lambda *_, **__: None  # niente ciuffi dove strisciano le chiglie
    strisce = [RX0 - 0.03, *(x for g in GUIDE for x in (g - GUIDA / 2 - 0.01, g + GUIDA / 2 + 0.01)), RX1 + 0.03]
    for i in range(0, 6, 2):  # tre strisce di lastre poste di traverso, perché i piedi e le chiglie facciano presa
        x0, x1 = strisce[i], strisce[i + 1]
        verde = lambda x, y: float(alga(pendio(y))) * 0.8
        sporco = lambda x, y: marea(float(pendio(y)))
        pv.lastricato(c, x0, x1, RY0 - 0.10, RY1 + 0.02, 0.012, riga=(0.30, 0.46), pezzo=(0.40, 0.85), spesso=0.20, sporco=sporco, muschio=verde, passo=0.3)
    for g in GUIDE:  # le guide: travi testa a testa, incassate, che sporgono due dita
        y = RY0 + 0.05
        while y < RY1 - 0.05:
            e = min(y + c.a_caso(3.0, 4.4), RY1 - 0.03)
            e = RY1 - 0.03 if RY1 - e < 1.2 else e
            lisa = 1.18 if y > RY0 + 5 else 0.72
            pv.trave(c, (g, y + 0.008, -0.055), (g, e - 0.008, -0.055), GUIDA, 0.17, QUERCIA * lisa * c.a_caso(0.92, 1.05), passo=0.5, tondo=0.022)
            for q in np.arange(y + 0.22, e - 0.1, 0.92):
                for s in (-1, 1):
                    borchia(c, (g + s * 0.07, q + s * 0.05, 0.029), (0, 0, 1), 0.017)
            pv.blocco(c, "ferro", (GUIDA + 0.10, 0.06, 0.012), (g - GUIDA / 2 - 0.05, y + 0.06, 0.028), 0.004, 0.3, 0.0005, 0.001, FERRO)
            y = e
    pv.cuscino = ciuffo
    for m, inizio in da.items():  # tutto questo è nato in piano: qui prende la pendenza
        for i in range(inizio, len(c.parti[m])):
            p, f, uv, col, liscio = c.parti[m][i]
            p = p.copy()
            p[:, 2] += (p[:, 1] - RY0) / lungo_piano * RZ
            c.parti[m][i] = (p, f, uv, col, liscio)
    for chi, x in (("o", RX0), ("e", RX1)):  # i fianchi sulla spiaggia
        parete(c, chi, x, RY0 + 0.6, 0.0, -0.35, RZ, cima=lambda y: pendio(y) - 0.05)


def spalle(c):
    """I due blocchi di banchina ai lati dello scivolo: fronte, fianchi, bordo e lastre."""
    for x0, x1 in ((A1, RX0), (RX1, SPALLA_EST)):
        parete(c, "s", x0, 0.0, 0.0, -0.4, FILO - 0.33, lungo=x1 - x0)
        cordolo(c, (x0 - 0.02, -0.05), (x1 + 0.02, 0.0))
        pv.lastricato(c, x0 + 0.01, x1 - 0.01, 0.57, RY1, FILO, muschio=lambda x, y: 0.15, passo=0.4)
        quale, x = ("e", x1) if x1 == RX0 else ("o", x0)
        lungo = (lambda s: s) if quale == "e" else (lambda s: RY1 - s)
        parete(c, quale, x, 0.0, RY1, 1.9, FILO - 0.10, fondo=lambda s, g=lungo: np.maximum(pendio(g(np.asarray(s, float))) - 0.12 - 1.9, 0))
    # accanto alla rimessa, il muro che chiude il vuoto verso la rupe
    parete(c, "s", 39.0, 10.0, 0.0, Z - 0.1, 6.3, lungo=1.2, bagnata=False)
    copertina(c, 39.0, 40.2, 10.0, 10.5, 6.3)


def fianco(c):
    """La testa della banchina verso la torre: stessa pietra del fronte, dal fondale al filo del piano."""
    parete(c, "o", 0.0, 0.0, 10.0, -1.5, FILO - 0.33)
    cordolo(c, (-0.05, 0.62), (0.0, 10.0), lungo_x=False, su=0.016)


# ---------------------------------------------------------------- parapetti

def copertina(c, x0, x1, y0, y1, z):
    """Lastre in cima, che sporgono e fanno gocciolare l'acqua lontano dal muro."""
    lungo_x = x1 - x0 > y1 - y0
    s, fine = (x0 - 0.04, x1 + 0.04) if lungo_x else (y0 - 0.04, y1 + 0.04)
    while s < fine - 0.05:
        w = min(c.a_caso(0.6, 1.1), fine - s)
        w = fine - s if fine - s - w < 0.4 else w
        h = c.a_caso(0.09, 0.11)
        misure = (w - 0.012, y1 - y0 + 0.13, h) if lungo_x else (x1 - x0 + 0.13, w - 0.012, h)
        dove = (s + 0.006, y0 - 0.065, z - 0.055) if lungo_x else (x0 - 0.065, s + 0.006, z - 0.055)
        pv.blocco(c, "pietra", misure, dove, 0.034, 0.26, 0.004, 0.009, tinta_pietra(c, 1.04), dentro=0.25, muschio=0.5 * c.a_caso(0, 1))
        s += w


def parapetto(c, x0, x1, y0, y1, z0, z1):
    come = dict(pezzo=(0.36, 0.82), corso=(0.28, 0.40), passo=0.42, sporge=0.016, tondo=0.034, chiara=1.02, spesso=0.14, storto=0.014, sporco=0.22,
                muschio=lambda z: 0.10 + 0.5 * math.exp(-z / 0.25))
    alto = z1 - z0 - 0.045
    giri = [(x1 - x0, lambda p: np.stack([x0 + p[:, 0], y0 - FUORI + p[:, 1], z0 + p[:, 2]], 1)),
            (y1 - y0, lambda p: np.stack([x1 + FUORI - p[:, 1], y0 + p[:, 0], z0 + p[:, 2]], 1)),
            (x1 - x0, lambda p: np.stack([x1 - p[:, 0], y1 + FUORI - p[:, 1], z0 + p[:, 2]], 1)),
            (y1 - y0, lambda p: np.stack([x0 - FUORI + p[:, 1], y1 - p[:, 0], z0 + p[:, 2]], 1))]
    for lungo, posa in giri:
        pv.muro(c, lungo, alto, posa, **come)
    copertina(c, x0, x1, y0, y1, z1)


def elenco_parapetti():
    dati = json.loads((Path(__file__).parents[3] / "src/levels/narrows_porto/data/porto_grigio.json").read_text())
    for p in dati["pezzi"]:
        if p["nome"] == "parapetto":
            x0, z0, a, x1, z1, b = p["scatola"]
            yield x0, x1, -b, -a, z0, z1


def tutto(prefisso, conti, lontani):
    lavori = [("RivaScala", scala), ("RivaScivolo", scivolo), ("RivaSpalle", spalle)]
    lavori += [(f"Parapetto{i}", lambda c, q=q: parapetto(c, *q)) for i, q in enumerate(elenco_parapetti())]
    lavori += [("RivaFianco", fianco)]
    for i, (nome, fai) in enumerate(lavori):
        c = Cantiere(1000 + i)
        fai(c)
        o = c.finisci(prefisso + nome)
        conti[prefisso + nome] = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if not prefisso:  # Godot misura dal centro: un muro lungo cambia più tardi
            lontani[nome] = float(math.ceil(20 + max(o.dimensions) / 2))


def ombre(conti):
    """Corpi pieni un dito dentro le pietre: la stessa ombra dei blocchi, con pochi triangoli."""
    d, giu = 0.03, -0.35
    corpi = {f"Parapetto{i}": [(x0 + d, x1 - d, y0 + d, y1 - d, z0 - 0.05, z1)] for i, (x0, x1, y0, y1, z0, z1) in enumerate(elenco_parapetti())}
    corpi["RivaSpalle"] = [(x0 + d, x1 - d, d, RY1, giu, FILO - d) for x0, x1 in ((A1, RX0), (RX1, SPALLA_EST))] + [(39.0, 40.2, 10.0 + d, 10.5 - d, Z - 0.1, 6.3)]
    h = ALTA / ALZATE
    corpi["RivaScala"] = [(A0 + d, A1 - d, SY + k * PEDATA + d, SY + (k + 1) * PEDATA + d, giu, SZ + (k + 1) * h - d) for k in range(ALZATE)]
    corpi["RivaFianco"] = [(d, 0.5, d, 10.0 - d, -1.5, FILO - d)]
    corpi["RivaScivolo"] = []
    for nome, scatole in corpi.items():
        c = Cantiere(0)
        for q in scatole:
            gr.cassone(c, *q)
        if nome == "RivaScivolo":
            x0, x1 = RX0 + d, RX1 - d
            sotto = [(x0, RY0, giu), (x1, RY0, giu), (x1, RY1, giu), (x0, RY1, giu)]
            gr.prisma(c, sotto, [(x, y, float(pendio(y)) - 0.05) for x, y, _ in sotto])
        o = c.finisci("Ombra_" + nome)
        conti["Ombra_" + nome] = sum(len(p.vertices) - 2 for p in o.data.polygons)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    conti, lontani = {}, {}
    tutto("", conti, lontani)
    gr.alla_buona()
    tutto("Lontano_", conti, lontani)
    gr.alla_buona(vero=True)
    ombre(conti)
    print("vicino", sum(v for k, v in conti.items() if not k.startswith("Lontano")), "lontano", sum(v for k, v in conti.items() if k.startswith("Lontano")))
    print("far_from", json.dumps(lontani))


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
