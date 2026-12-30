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
ANELLI = [(2.86, 1.42), (2.86, 2.30), (2.86, 3.14)]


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
        pv.blocco(c, "arenaria" if i % 3 else "scisto", (largo, fuori + 0.14, alto), posa, 0.022, 0.05, 0.004, 0.010, tinta, dentro=0.35, muschio=0.55 if z < 1.3 else 0.12)


def anelli(c):
    n = 10 if orti.LONTANO else 26
    for k, (x, z) in enumerate(ANELLI):
        tono = FERRO * (0.7 if k == 0 else 1.0) + RUGGINE * (0.42 if k == 0 else 0.24)
        # la piastra e l'occhio murato nel giunto
        pv.blocco(c, "ferro", (0.15, 0.03, 0.15), lambda p, x=x, z=z: np.c_[x - 0.075 + p[:, 0], MURO - 0.045 + p[:, 1], z - 0.075 + p[:, 2]], 0.006, 0.05, 0.001, 0.003, tono)
        for dx, dz in ((-0.052, -0.052), (0.052, -0.052), (-0.052, 0.052), (0.052, 0.052)):
            borchia(c, (x + dx, MURO - 0.045, z + dz), (0, -1, 0), 0.013)
        a = np.linspace(-0.15, math.pi + 0.15, 5 if orti.LONTANO else 12)
        pv.filo(c, [(x, MURO - 0.030 - 0.052 * math.sin(t), z + 0.030 * math.cos(t)) for t in a], 0.013, "ferro", tono * 0.9, 8)
        # l'anello pende dall'occhio e si appoggia al muro, girato un poco
        raggio, filo, gira = 0.118, 0.0145, (0.10, -0.16, 0.07)[k]
        piega = 0.16

        def posa(p, x=x, z=z, gira=gira):
            y = p[:, 1] - (p[:, 2]) * math.sin(piega) * -1
            q = np.c_[p[:, 0] * math.cos(gira) - y * math.sin(gira), p[:, 0] * math.sin(gira) + y * math.cos(gira), p[:, 2] * math.cos(piega)]
            return q + (x, MURO - 0.066, z - 0.012)

        pv.anello(c, np.array([0, 0, -raggio + filo]), raggio, filo, posa, "ferro", tono, n, 6 if orti.LONTANO else 10)
    # un avanzo di cima legato all'anello piu' alto, che scende e si sfilaccia
    x, z = ANELLI[2]
    capo = [(x - 0.03, MURO - 0.10, z - 0.21), (x - 0.045, MURO - 0.115, z - 0.36), (x - 0.02, MURO - 0.10, z - 0.55), (x - 0.05, MURO - 0.095, z - 0.66)]
    corda(c, np.array(capo), 0.013, ORO * 0.72)
    giri(c, (x - 0.01, MURO - 0.083, z - 0.215), (1, 0, 0), 0.021, 0.0125, 3, ORO * 0.74)
    giri(c, (x - 0.032, MURO - 0.105, z - 0.27), (0, 0.1, 1), 0.017, 0.010, 4, ORO * 0.70)
    giri(c, (x - 0.049, MURO - 0.095, z - 0.64), (0, 0, 1), 0.014, 0.006, 5, CENERE)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci({"PietrePassanti": pietre, "AnelliOrmeggio": anelli}, 5230)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "anelli.glb"), **orti.FILE)
