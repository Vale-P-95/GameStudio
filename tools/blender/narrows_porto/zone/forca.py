"""La forca piantata nel mucchio d'alghe degli orti: dice che quel cumulo e' concime da spargere.

    python3 forca.py CARTELLA_GLB

Scrive forca.glb. Una forca da letame: manico di frassino tondo, un po' storto e lucidato dalle mani, gorbia di ferro con il suo chiodo, tre rebbi
piatti e curvi che restano mezzi fuori dalle alghe. Il manico sta quasi dritto: l'ingombro di chi passa resta quello del mucchio.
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
from corderia import costruisci  # noqa: E402
from gru_ruota import FERRO, borchia  # noqa: E402

RUGGINE = np.array([0.42, 0.25, 0.15])
FRASSINO = np.array([0.80, 0.66, 0.48])
LUNGO = 1.22  # il manico (m)


def forca(c):
    x0, x1, y0, y1, z0, _ = orti.MUCCHIO
    testa = np.array([(x0 + x1) / 2 + 0.10, (y0 + y1) / 2 + 0.02, z0 + 0.58])  # dove i rebbi si uniscono
    su = np.array([0.20, 0.16, 1.0])
    su /= np.linalg.norm(su)
    lato = np.cross(su, (0.5, -0.86, 0))
    lato /= np.linalg.norm(lato)
    avanti = np.cross(lato, su)
    fine = 6 if orti.LONTANO else 12

    # il manico: piu' grosso in mezzo, appena curvo, arrotondato in cima
    t = np.linspace(0, 1, 5 if orti.LONTANO else 15)
    curva = avanti * (0.030 * np.sin(t * math.pi) + 0.006 * np.sin(t * 9))[:, None] + lato * (0.010 * np.sin(t * 5))[:, None]
    grosso = 0.0165 + 0.0022 * np.sin(t * math.pi) + 0.0008 * np.sin(t * 23)
    punti = testa + su * (0.03 + t * LUNGO)[:, None] + curva
    punti = np.r_[punti, punti[-1:] + su * 0.009, punti[-1:] + su * 0.013]
    grosso = np.r_[grosso, grosso[-1] * 0.72, 0.0008]
    pv.filo(c, punti, grosso[:, None, None], "legno", FRASSINO, fine)
    # la gorbia, un cono di lamiera attorno al legno, e il suo chiodo
    tono = FERRO * 0.9 + RUGGINE * 0.30
    g = np.array([0.0, 0.03, 0.10, 0.17, 0.172])
    pv.filo(c, testa + su * g[:, None] + np.stack([np.interp(g - 0.03, t * LUNGO, curva[:, i]) for i in range(3)], 1), np.array([0.012, 0.018, 0.0205, 0.0215, 0.0165])[:, None, None], "ferro", tono, fine)
    if not orti.LONTANO:
        borchia(c, testa + su * 0.13 + avanti * 0.021, avanti, 0.007)
    # i rebbi: escono di lato dalla testa, scendono e si incurvano in avanti
    s = np.linspace(0, 1, 5 if orti.LONTANO else 12) ** 1.5
    for k in (-1, 0, 1):
        apre = k * 0.088 * np.minimum(s * 7, 1) ** 0.7
        p = testa + lato * apre[:, None] - su * (0.36 * np.maximum(s - 0.05 * abs(k) * np.exp(-s * 9), 0))[:, None] + avanti * (0.030 * np.sin(s * math.pi * 0.9) - 0.01 * s)[:, None]
        pv.filo(c, p, (0.0085 * (1 - s ** 3) + 0.0012)[:, None, None], "ferro", tono * (0.85 + 0.1 * k) + 0.05 * (k == 0), 5 if orti.LONTANO else 8)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    costruisci({"Forca": forca}, 6110)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[1]) / "forca.glb"), **orti.FILE)
