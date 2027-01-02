"""Cio' che nel porto segue la marea (D-141, passo 3): barca con le gambe, approdi alti, pali con il contrappeso.

    python3 marea_pezzi.py CARTELLA_GLB

Scrive marea.glb, che `tide_works.gd` mostra solo con la marea accesa al posto di barca puntellata, pontile, pontiletto e pali.

- **Barca**: lo stesso scafo di `barche.py` senza taccate e cavalletti. Al loro posto due gambe imbullonate alla cinta, piu' corte
  della chiglia: in secca il peso sta sulla chiglia e la barca si corica di sei gradi sulla gamba verso il mare. Origine sotto la
  chiglia, a mezza barca.
- **Approdi**: piano a +0,95, sopra l'alta viva (+0,67). Dal lato della zattera meta' testata e' piano e meta' e' scala, cosi' c'e'
  sempre un gradino vicino al ponte della zattera, che va da +0,15 a +1,27. Verso terra scendono altri gradini.
- **Pali della fune**: in cima c'e' una ruota. La fune ci passa sopra e finisce in una pietra appesa, che la tiene tesa quando la
  zattera sale e scende. L'origine della pietra e' l'occhio a cui e' legata.
"""
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np

os.environ["SENZA_DANNI"] = "1"  # le rotture dei muri del porto non riguardano questi pezzi

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import barche  # noqa: E402
import orti  # noqa: E402
import pezzi_interni as pi  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pontile_cancello_panca as pcp  # noqa: E402
from corderia import CENERE, corda, costruisci, trave  # noqa: E402
from gru_ruota import FERRO, QUERCIA  # noqa: E402
from pontile_cancello_panca import LARICE, chiodo, perno, ritocca, smussa  # noqa: E402

CHIGLIA = 0.357  # sotto la chiglia, nelle quote di barche.py
CORICATA = math.radians(6.0)
GAMBA_X = 1.155
PIANO, SPESSO, TRAVE = 0.95, 0.055, 0.15
PEDATA, ALZATA = 0.28, 0.20
RUOTA, RUOTA_Z = 0.24, 1.40  # raggio e centro della ruota in cima al palo


# ---------------------------------------------------------------- la barca

def gambe(c, s, vicino):
    """Una per fianco, a mezza barca: imbullonate alla cinta, con una scarpa larga e due venti di canapa."""
    piede = CHIGLIA + GAMBA_X * math.tan(CORICATA)
    for lato in (-1, 1):
        x, fusto = lato * GAMBA_X, pi.trave_vera if vicino else barche.gr_trave
        extra = {} if vicino else {"su": (0, 1, 0)}
        fusto(c, (x, 0, piede + 0.03), (x, 0, 1.80), 0.11, 0.12, QUERCIA * 0.92, **({"su": (0, 1, 0)} | extra))
        fusto(c, (x, -0.19, piede + 0.03), (x, 0.19, piede + 0.03), 0.17, 0.06, QUERCIA * 0.78, **({"su": (0, 0, 1)} | extra))
        # il cuscino riempie il vuoto fra gamba e fasciame, piu' in basso della cinta
        qui = s.mezza_a(0.0, 1.10)
        fusto(c, (lato * (qui - 0.02), 0, 1.10), (x, 0, 1.10), 0.14, 0.12, QUERCIA * 0.86, **({"su": (0, 0, 1)} | extra))
        for z in (1.50, 1.10) if vicino else ():
            barche.caviglia(c, (x + lato * 0.055, 0, z), (lato, 0, 0), 0.022, 0.016, FERRO, "ferro", 6)
        for y in (-1.25, 1.25):
            orlo = s.pelle(s.t_a(y, 0.95), 0.95, lato, -0.02)
            barche.corda(c, (x, 0.05 * np.sign(y), piede + 0.16), orlo, 0.011, 0.015, vicino)
        if vicino:
            barche.giri(c, (x, 0, piede + 0.16), (0, 0, 1), 0.080, 4, 0.011)


def barca(vicino):
    c = pv.Cantiere(1300)
    vecchi, barche.puntelli = barche.puntelli, gambe
    barche.scafo_vela(c, vicino)
    barche.puntelli = vecchi
    barche.posa(c, lambda p: np.stack([p[:, 1], -p[:, 0], p[:, 2] - CHIGLIA], 1))
    pi.raddrizza(c)
    o = c.finisci(("" if vicino else "Lontano_") + "BarcaMarea")
    barche.segni(o, 77, lambda p, n: barche.alga_vela(p + barche.VELA_QUI + (0, 0, CHIGLIA), n))


# ---------------------------------------------------------------- gli approdi

def tavole(c, da, a, y0, y1, quota, larga=0.205):
    """Assi per traverso fra `da` e `a`, chiodate sui bordi."""
    n = max(1, round(abs(a - da) / larga))
    w = c.caso.uniform(0.85, 1.15, n)
    t = min(da, a) + np.r_[0, np.cumsum(w / w.sum())] * abs(a - da)
    for x0, x1 in zip(t[:-1], t[1:]):
        b0, b1 = y0 - c.a_caso(0, 0.03), y1 + c.a_caso(0, 0.03)
        giu, storta, fuga = c.a_caso(0, 0.006), c.a_caso(-0.006, 0.006), c.a_caso(0.008, 0.015)
        tono = LARICE * c.a_caso(0.70, 1.08) * (1, c.a_caso(0.96, 1.0), c.a_caso(0.90, 1.0))

        def posa(p, x0=x0, b0=b0, lungo=b1 - b0, giu=giu, storta=storta, larga=x1 - x0):
            conca = 0.004 * (2 * p[:, 0] / larga - 1) ** 2
            return np.stack([x0 + p[:, 0] + storta * (p[:, 1] / lungo - 0.5), b0 + p[:, 1], quota - giu - SPESSO + p[:, 2] + conca - 0.004], 1)
        pv.blocco(c, "larice_marea", (x1 - x0 - fuga, b1 - b0, SPESSO), posa, 0.009, 0.6 if orti.LONTANO else 0.13, 0.0012, 0.003, tono, fibra=1, dentro=0.30)
        for y in (y0 + 0.12, y1 - 0.12) if not orti.LONTANO else ():
            for x in (x0 + 0.045, x1 - fuga - 0.045):
                chiodo(c, x, y + c.a_caso(-0.02, 0.02), quota - giu - 0.001)


def scala(c, x, s, quanti, y0, y1, alzata):
    """Gradini che scendono da `x` verso `s`, su due cosciali inclinati."""
    for i in range(quanti):
        tavole(c, x + s * PEDATA * i, x + s * PEDATA * (i + 1), y0, y1, PIANO - alzata * (i + 1), PEDATA)
    lungo, giu = PEDATA * quanti, alzata * quanti
    for y in (y0 + 0.07, y1 - 0.07):
        trave(c, (x - s * 0.06, y, PIANO - SPESSO - 0.12), (x + s * lungo, y, PIANO - giu - SPESSO - 0.10), 0.07, 0.17, LARICE * 0.84, materiale="larice_marea", spacchi=1, storta=0.002)
        for i in range(quanti):  # il tacco che porta ogni pedata
            m = x + s * PEDATA * (i + 0.5)
            alto = PIANO - alzata * (i + 1) - SPESSO
            trave(c, (m - 0.11, y, alto - 0.05), (m + 0.11, y, alto - 0.05), 0.06, 0.10, LARICE * 0.8, materiale="larice_marea", spacchi=0, storta=0.0)


def approdo(c, mare, terra, y0, y1, pali, fondo, gradini, alzata):
    """Piano da `terra` a `mare`; la testata verso il mare e' per meta' scala. `pali`: dove stanno le coppie, dal mare."""
    s, mezzo = math.copysign(1, mare - terra), (y0 + y1) / 2
    fine = mare - s * PEDATA * 3
    sotto = PIANO - SPESSO - TRAVE
    tavole(c, terra, fine, y0, y1, PIANO)
    tavole(c, fine, mare, mezzo + 0.02, y1 - 0.02, PIANO)
    scala(c, fine, s, 3, y0 + 0.14, mezzo - 0.02, ALZATA)
    scala(c, terra, -s, gradini, y0 + 0.14, y1 - 0.14, alzata)
    for y, a in ((y0 + 0.28, fine), (mezzo + 0.09, mare - s * 0.03), (y1 - 0.28, mare - s * 0.03)):
        trave(c, (terra + s * 0.03, y, sotto + TRAVE / 2), (a, y, sotto + TRAVE / 2), 0.14, TRAVE, LARICE * 0.84, materiale="larice_marea", spacchi=2, storta=0.003)
    for i, x in enumerate(pali):
        for y in (y0, y1):
            z = PIANO + 0.62 + c.a_caso(-0.03, 0.03)
            ritocca(c, lambda: trave(c, (x, y, fondo), (x, y, z), 0.24, 0.24, LARICE * c.a_caso(0.86, 0.98), (0, 1, 0), "larice_palo", spacchi=3, storta=0.004, tondo=0.035, passo=0.08), smussa(z, (x, y), 0.12))
            if not orti.LONTANO and i < 2:
                pcp.denti_di_cane(c, x, y)
        # sotto la scala la traversa sta in basso e due puntelli corti portano il mezzo piano
        t, quota = x - s * 0.16, sotto - 0.095 - (0.55 if i == 0 else 0.0)
        trave(c, (t, y0 - 0.20, quota), (t, y1 + 0.20, quota), 0.14, 0.19, LARICE * 0.88, materiale="larice_marea", spacchi=2, storta=0.003, tondo=0.016)
        for y in (mezzo + 0.09, y1 - 0.28) if i == 0 else ():
            trave(c, (t, y, quota + 0.09), (t, y, sotto), 0.12, 0.12, LARICE * 0.86, (0, 1, 0), materiale="larice_marea", spacchi=1, storta=0.0)
        for y in (y0, y1):
            perno(c, (t - 0.07, y, quota), (-1, 0, 0))
            perno(c, (t + 0.07, y, quota), (1, 0, 0), 0.024)


def spiaggia(c):
    approdo(c, -9.4, -1.6, -7.0, -5.0, (-9.0, -5.5, -2.4), -3.0, 4, PIANO / 5)
    # l'ormeggio della zattera, attorno al palo di testa
    ritocca(c, lambda: pcp.cima(c), lambda p: p + (0, 0, PIANO - pcp.PIANO))


def secca(c):
    approdo(c, -24.0, -27.5, -7.3, -4.7, (-24.16, -26.3), -3.2, 2, 0.15)


# ---------------------------------------------------------------- i pali della fune

def palo(c, x, y, fondo):
    """Un tronco spaccato in cima a forca: fra le due guance gira la ruota di quercia, su un perno di ferro."""
    r, lati = 0.155, 9 if orti.LONTANO else 20
    quote = [fondo, -0.6, 0.0, 0.5, 0.95, 1.10, 1.13]
    raggi = [r * 1.06, r * 1.04, r * 1.02, r, r * 0.97, r * 0.92, 0.0]

    def storto(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        k = 1 + 0.035 * np.sin(3 * a + 1) + 0.02 * np.sin(8 * a + p[:, 2] * 1.5)
        return np.stack([x + p[:, 0] * k, y + p[:, 1] * k, p[:, 2]], 1)
    pv.tornito(c, list(zip(raggi, quote)), storto, "larice_palo", LARICE * 0.9, lati)
    for s in (-1, 1):
        trave(c, (x, y + s * 0.085, 0.95), (x, y + s * 0.085, RUOTA_Z + 0.16), 0.20, 0.065, LARICE * 0.88, (0, 1, 0), "larice_marea", spacchi=1, storta=0.002, tondo=0.012)
        perno(c, (x, y + s * 0.118, RUOTA_Z), (0, s, 0), 0.030)
        perno(c, (x, y + s * 0.118, 1.03), (0, s, 0), 0.020)
    gola = [(0.02, -0.035), (RUOTA, -0.035), (RUOTA, -0.026), (RUOTA - 0.022, -0.010), (RUOTA - 0.022, 0.010), (RUOTA, 0.026), (RUOTA, 0.035), (0.02, 0.035)]
    pv.tornito(c, gola, lambda p: np.stack([x + p[:, 0], y + p[:, 2], RUOTA_Z - p[:, 1]], 1), "larice_marea", LARICE * 0.72, 14 if orti.LONTANO else 36)


def peso(c, seme):
    """Una pietra di mare lunga, legata in croce. L'origine e' l'occhio della legatura."""
    alta, larga = 0.36, 0.095
    lati, giri = (8, 6) if orti.LONTANO else (22, 15)
    k = np.linspace(0, math.pi, giri)
    profilo = [(larga * math.sin(a) ** 0.8 if 0 < a < math.pi - 1e-6 else 0.0, -0.07 - alta / 2 - alta / 2 * math.cos(a)) for a in k]
    pv.tornito(c, profilo, lambda p: p * (1 + 0.07 * pv.onda(p, seme, 0.12))[:, None] * (1, 1, 1), "pietra", np.array([0.62, 0.63, 0.62]), lati)
    for gira in (0.3, 0.3 + math.pi / 2):
        a = np.linspace(0, 2 * math.pi, 12 if orti.LONTANO else 40)
        r, h = (larga + 0.012) * np.sin(a), -0.07 - alta / 2 + (alta / 2 + 0.012) * np.cos(a)
        corda(c, np.c_[r * math.cos(gira), r * math.sin(gira), h], 0.013, CENERE)
    a = np.linspace(0, 2 * math.pi, 8 if orti.LONTANO else 20)
    corda(c, np.c_[0.028 * np.sin(a), a * 0, -0.030 + 0.034 * np.cos(a)], 0.012, CENERE * 1.05)


def piolo(c):
    """Il piolo piantato nella sabbia a cui va la cima di poppa. L'origine e' sulla sabbia."""
    pv.tornito(c, [(0.055, -0.5), (0.060, 0.0), (0.056, 0.7), (0.060, 1.02), (0.045, 1.06), (0.0, 1.065)],
               lambda p: p + np.c_[p[:, 2] * 0.10, p[:, 2] * 0.05, p[:, 2] * 0], "larice_palo", LARICE * 0.85, 8 if orti.LONTANO else 16)


def main(modelli):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pv.LATI["tela"], pv.CURVA["tela"] = 0.9, 1.6
    for vicino in (True, False):
        barca(vicino)
    costruisci({"ApprodoSpiaggia": spiaggia, "ApprodoSecca": secca, "RuotaPonente": lambda c: palo(c, -24.4, -4.3, -3.2),
                "RuotaSpiaggia": lambda c: palo(c, -2.0, -4.3, -2.0)}, 2700)
    for nome, fai in {"PesoPonente": lambda c: peso(c, 3), "PesoSpiaggia": lambda c: peso(c, 8), "Piolo": piolo}.items():
        c = pv.Cantiere(2710)  # piccoli: niente versione da lontano
        fai(c)
        c.finisci(nome)
    bpy.ops.export_scene.gltf(filepath=str(Path(modelli) / "marea.glb"), **orti.FILE)


if __name__ == "__main__":
    main(sys.argv[1])
