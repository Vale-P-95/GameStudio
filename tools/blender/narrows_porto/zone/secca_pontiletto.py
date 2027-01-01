"""Il pontiletto della secca e i due pali della fune della zattera.

    python3 secca_pontiletto.py CARTELLA_GLB

Scrive secca.glb. Fratello del pontile della spiaggia (`pontile_cancello_panca.py`): stesso larice, stessi perni. Qui la roccia fa da
riva, quindi bastano due pali, in acqua: verso terra le travi posano su due dormienti fermati alla roccia con spine di ferro. Il palo
della fune sta accanto, a parte, perche' chi tira la zattera non scuota il tavolato. Le misure sono quelle dei pezzi grigi, che
restano a fermare Wren.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pontile_cancello_panca as pcp  # noqa: E402
from corderia import CENERE, corda, costruisci, giri, trave  # noqa: E402
from pontile_cancello_panca import LARICE, chiodo, perno, ritocca, smussa  # noqa: E402

X0, X1, Y0, Y1, PIANO, SPESSO = -27.5, -24.0, -7.3, -4.7, 0.5, 0.055
TRAVI_Y = (Y0 + 0.32, (Y0 + Y1) / 2, Y1 - 0.32)
SOTTO = PIANO - SPESSO - 0.15  # dove le travi posano
PALI = ((X1 - 0.16, Y0 + 0.12), (X1 - 0.16, Y1 - 0.12))
FUNE_Z = 1.15


def assito(c):
    n = 17
    w = c.caso.uniform(0.8, 1.2, n)
    t = X0 + np.r_[0, np.cumsum(w / w.sum())] * (X1 - X0)
    for i, (a, b) in enumerate(zip(t[:-1], t[1:])):
        palo = b > PALI[0][0] - 0.13  # le ultime si fermano fra i due pali
        y0, y1 = (Y0 + 0.26, Y1 - 0.26) if palo else (Y0 - c.a_caso(0, 0.05), Y1 + c.a_caso(0, 0.05))
        giu, storta, fuga = c.a_caso(0, 0.006), c.a_caso(-0.008, 0.008), c.a_caso(0.009, 0.018)
        tono = LARICE * c.a_caso(0.66, 1.06) * (1, c.a_caso(0.96, 1.0), c.a_caso(0.90, 1.0))

        def posa(p, a=a, y0=y0, lungo=y1 - y0, giu=giu, storta=storta, larga=b - a):
            conca = 0.004 * (2 * p[:, 0] / larga - 1) ** 2
            return np.stack([a + p[:, 0] + storta * (p[:, 1] / lungo - 0.5), y0 + p[:, 1], PIANO - giu - SPESSO + p[:, 2] + conca - 0.004], 1)

        def passi(p, colore):
            via = np.exp(-(((p[:, 1] - (Y0 + Y1) / 2 + 0.1 * np.sin(p[:, 0] * 1.3)) / 0.55) ** 2))
            return colore * (0.86 + 0.26 * via)[:, None]
        ritocca(c, lambda: pv.blocco(c, "larice_marea", (b - a - fuga, y1 - y0, SPESSO), posa, 0.009, 0.6 if orti.LONTANO else 0.13, 0.0012, 0.003, tono, fibra=1, dentro=0.30), colore=passi)
        if not orti.LONTANO:
            for y in TRAVI_Y:
                for x in (a + 0.045, b - fuga - 0.045):
                    chiodo(c, x + c.a_caso(-0.008, 0.008), y + c.a_caso(-0.022, 0.022), PIANO - giu - 0.001)


def reggenti(c):
    for y in TRAVI_Y:
        trave(c, (X0 + 0.04, y, SOTTO + 0.075), (X1 - 0.06, y, SOTTO + 0.075), 0.14, 0.152, LARICE * 0.84, materiale="larice_marea", spacchi=2, storta=0.003)
    for x in (X0 + 0.35, -26.1):  # i dormienti sulla roccia, con le spine piantate nei fori
        trave(c, (x, Y0 + 0.05, SOTTO - 0.10), (x, Y1 - 0.05, SOTTO - 0.10), 0.22, 0.20, LARICE * 0.74, materiale="larice_marea", spacchi=3, storta=0.004)
        for y in (Y0 + 0.16, Y1 - 0.16):
            pv.tornito(c, [(0.0, -0.06), (0.016, -0.06), (0.016, 0.035), (0.026, 0.038), (0.024, 0.055), (0.0, 0.058)], lambda p, x=x, y=y: p + (x, y, SOTTO), "ferro", pcp.FERRO * 1.2, 5 if orti.LONTANO else 10)
    for x, y in PALI:
        z = 0.95 + c.a_caso(-0.03, 0.03)
        ritocca(c, lambda: trave(c, (x, y, -3.2), (x, y, z), 0.24, 0.24, LARICE * c.a_caso(0.86, 0.98), (0, 1, 0), "larice_palo", spacchi=3, storta=0.004, tondo=0.035, passo=0.08), smussa(z, (x, y), 0.12))
        if not orti.LONTANO:
            pcp.denti_di_cane(c, x, y)
    t = PALI[0][0] - 0.16
    trave(c, (t, Y0 - 0.12, SOTTO - 0.095), (t, Y1 + 0.12, SOTTO - 0.095), 0.14, 0.19, LARICE * 0.88, materiale="larice_marea", spacchi=2, storta=0.003, tondo=0.016)
    for x, y in PALI:
        perno(c, (t - 0.07, y, SOTTO - 0.09), (-1, 0, 0))
        perno(c, (x + 0.12, y, SOTTO - 0.09), (1, 0, 0), 0.024)


def palo(c, x, y, verso, fondo):
    """Un tronco scortecciato con la gola consumata dalla fune, due giri e il nodo. `verso`: da che parte parte la fune."""
    r, lati = 0.155, 9 if orti.LONTANO else 20
    quote = [fondo, -0.6, 0.0, 0.5, 0.95, FUNE_Z - 0.08, FUNE_Z, FUNE_Z + 0.08, 1.35, 1.60, 1.68, 1.70]
    raggi = [r * 1.06, r * 1.04, r * 1.02, r, r * 0.98, r * 0.96, r * 0.90, r * 0.95, r * 0.96, r * 0.94, r * 0.82, 0.0]

    def storto(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        k = 1 + 0.035 * np.sin(3 * a + 1) + 0.02 * np.sin(8 * a + p[:, 2] * 1.5)
        return np.stack([x + p[:, 0] * k + 0.02 * np.sin(p[:, 2] * 1.1), y + p[:, 1] * k, p[:, 2]], 1)
    pv.tornito(c, list(zip(raggi, quote)), storto, "larice_palo", LARICE * 0.9, lati)
    for dz in (-0.045, 0.0, 0.045):
        a = np.linspace(0, 2 * math.pi, 10 if orti.LONTANO else 36)
        corda(c, np.c_[x + 0.02 + np.cos(a) * (r * 0.90 + 0.02), y + np.sin(a) * (r * 0.90 + 0.02), FUNE_Z + dz + 0.012 * np.sin(a)], 0.022, CENERE * 1.1)
    capo = np.array([x + verso * (r + 0.06), y + 0.02, FUNE_Z])
    giri(c, capo, (verso, 0, 0), 0.026, 0.014, 5, CENERE)
    corda(c, [capo, capo + (verso * 0.05, 0.05, -0.12), capo + (verso * 0.02, 0.07, -0.34)], 0.018, CENERE * 1.1)


def main(modelli):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci({"Assito": assito, "Reggenti": reggenti, "PaloPonente": lambda c: palo(c, -24.4, -4.3, 1, -3.2), "PaloSpiaggia": lambda c: palo(c, -2.0, -4.3, -1, -2.0)}, 2600)
    bpy.ops.export_scene.gltf(filepath=str(Path(modelli) / "secca.glb"), **orti.FILE)


if __name__ == "__main__":
    main(sys.argv[1])
