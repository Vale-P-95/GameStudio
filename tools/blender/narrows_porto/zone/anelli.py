"""Gli anelli d'ormeggio sul muro della banchina, accanto alla torre: di li' chi sbarca sulla spiaggia si arrampica in banchina.

    python3 anelli.py CARTELLA_GLB

Scrive anelli.glb. La parete da scalare resta quella di zone.py ("Anelli d'ormeggio", 1,7 m per 3,6 m), che e' solida e non si vede; qui c'e' quello
che prima era un riquadro giallo. Tre anelli di ferro, uno sopra l'altro come sale la marea, per legare le barche a ogni livello dell'acqua;
fra l'uno e l'altro le pietre passanti che sporgono dal muro, dove il barcaiolo mette i piedi per arrivarci. In alto il labbro consumato dalle funi.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
from corderia import CENERE, ORO, corda, costruisci, giri  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402

MURO = -0.02  # il filo della banchina; le pietre ci entrano per mezzo metro, qui solo di un palmo
SPORGE = 0.155  # fin dove arriva la parete da scalare
RUGGINE = np.array([0.40, 0.25, 0.16])
SASSI = [(2.30, 0.42), (3.02, 0.80), (2.34, 1.24), (3.06, 1.66), (2.30, 2.10), (3.04, 2.52), (2.27, 2.92)]  # x del bordo e quota
# x, quota, faccia della piastra e pietra su cui l'anello si appoggia in basso: misurate sul muro vero (`muro_ovest` in riva_porto.glb), che
# sporge dal filo da 2 a 8 cm. Con una piastra sul filo restavano sospesi davanti alle pietre
ANELLI = [(2.86, 1.42, -0.073, -0.061), (2.86, 2.30, -0.080, -0.044), (2.86, 3.14, -0.068, -0.043)]
RAGGIO, TONDO = 0.118, 0.017


def marea(p):
    """Nera e verde fin dove arriva l'acqua, piu' chiara in alto."""
    z = p[:, 2]
    bagnata = np.clip((1.35 - z) / 0.8, 0, 1)[:, None]
    return 1 - bagnata * np.array([0.46, 0.38, 0.50])


def pietre(c):
    for i, (x, z) in enumerate(SASSI):
        largo, alto = c.a_caso(0.32, 0.42), c.a_caso(0.13, 0.17)
        storta = c.a_caso(-0.03, 0.03)
        fuori = SPORGE - c.a_caso(0.0, 0.015)

        def posa(p, x=x, z=z, largo=largo, storta=storta, fuori=fuori, alto=alto):
            u = (p[:, 0] - largo / 2) / largo
            sopra = np.clip(p[:, 2] / alto, 0, 1)
            davanti = np.clip(1 - p[:, 1] / 0.12, 0, 1)
            conca = 0.022 * np.exp(-((u / 0.28) ** 2)) * sopra * davanti  # il piede ci ha scavato
            return np.c_[x + p[:, 0], MURO - fuori + 0.02 + p[:, 1], z + p[:, 2] - conca + u * storta]

        tinta = pv.tinta_pietra(c, c.a_caso(0.92, 1.05)) * marea(np.array([[x, 0, z]]))[0]
        pv.blocco(c, "pietra", (largo, fuori + 0.14, alto), posa, 0.022, 0.05, 0.004, 0.010, tinta, dentro=0.35, muschio=0.55 if z < 1.3 else 0.12)


def anelli(c):
    n = 10 if orti.LONTANO else 26
    for k, (x, z, faccia, pietra) in enumerate(ANELLI):
        tono = FERRO * (0.7 if k == 0 else 1.0) + RUGGINE * (0.42 if k == 0 else 0.24)
        # la piastra entra nelle pietre e la tengono quattro chiodi grossi
        pv.blocco(c, "ferro", (0.19, 0.045 - faccia, 0.25), lambda p, x=x, z=z, f=faccia: np.c_[x - 0.095 + p[:, 0], f + p[:, 1], z - 0.125 + p[:, 2]], 0.008, 0.05, 0.001, 0.003, tono)
        for dx in (-0.066, 0.066):
            for dz in (-0.094, 0.094):
                borchia(c, (x + dx, faccia, z + dz), (0, -1, 0), 0.021)
        # l'occhio, un tondo piegato e ribattuto dietro la piastra
        a = np.linspace(-0.25, math.pi + 0.25, 6 if orti.LONTANO else 14)
        pv.filo(c, [(x, faccia - 0.072 * math.sin(t), z + 0.045 * math.cos(t)) for t in a], 0.017, "ferro", tono * 0.9, 9)
        # l'anello posa sul braccio basso dell'occhio e in fondo tocca il muro, girato un poco
        gira, alto = (0.06, -0.08, 0.04)[k], faccia - 0.034
        piega = math.asin((pietra - TONDO + 0.003 - alto) / (2 * RAGGIO))

        def posa(p, x=x, z=z, gira=gira, alto=alto, piega=piega):
            y = p[:, 1] - p[:, 2] * math.sin(piega)
            return np.c_[p[:, 0] * math.cos(gira) - y * math.sin(gira), p[:, 0] * math.sin(gira) + y * math.cos(gira), p[:, 2] * math.cos(piega)] + (x, alto, z - 0.010)

        pv.anello(c, np.array([0, 0, -RAGGIO]), RAGGIO, TONDO, posa, "ferro", tono, n, 6 if orti.LONTANO else 10)
    # un avanzo di cima legato all'anello piu' alto, che scende lungo il muro e si sfilaccia
    x, z, _, pietra = ANELLI[2]
    y, z = pietra - TONDO, z - 0.246
    corda(c, np.array([(x - 0.03, y - 0.017, z + 0.024), (x - 0.045, y - 0.032, z - 0.126), (x - 0.02, y - 0.020, z - 0.316), (x - 0.05, y - 0.018, z - 0.426)]), 0.013, ORO * 0.72)
    giri(c, (x - 0.01, y, z + 0.004), (1, 0, 0), 0.025, 0.0125, 3, ORO * 0.74)
    giri(c, (x - 0.032, y - 0.022, z - 0.036), (0, 0.1, 1), 0.017, 0.010, 4, ORO * 0.70)
    giri(c, (x - 0.049, y - 0.018, z - 0.406), (0, 0, 1), 0.014, 0.006, 5, CENERE)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci({"PietrePassanti": pietre, "AnelliOrmeggio": anelli}, 5230)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "anelli.glb"), **orti.FILE)
