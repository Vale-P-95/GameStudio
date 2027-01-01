"""Toglie una macchia nera da una stanza già cotta: i punti al buio prendono la luce del punto simile più vicino che ne ha.

    python3 luce_in_prestito.py STANZA MATERIALE X0 X1 Y0 Y1 Z0 Z1 BUIO

La cottura lascia quasi nera la malta chiusa fra pietre, che un'anta o un mobile prima nascondevano. Non si ricuoce niente: dentro la scatola
(misure di Blender) chi ha meno luce di BUIO cambia soltanto la seconda UV. Locanda, accanto alla porta, 1/1/2027:
    python3 luce_in_prestito.py locanda_interno pietra 18.70 19.50 55.47 55.51 23.0 24.15 0.004
"""
import sys

import bpy
import numpy as np

import cuoci_luce as cl
from togli_dalla_stanza import dati, leggi, scrivi

if __name__ == "__main__":
    nome, materiale = sys.argv[1:3]
    x0, x1, y0, y1, z0, z1, buio = map(float, sys.argv[3:10])
    foto = bpy.data.images.load(str(cl.CARTELLA / f"{nome}_luce.exr"))
    luce = np.empty(foto.size[0] * foto.size[1] * 4, "f4")
    foto.pixels.foreach_get(luce)
    luce = luce.reshape(foto.size[1], foto.size[0], 4)[::-1, :, :3].mean(2).reshape(2 + len(cl.ORE_SOLE), -1, cl.LARGA)
    luce = luce[0] + luce[1]  # cielo e fuoco: quello che c'è a ogni ora
    g, corpo = leggi(cl.CARTELLA / f"{nome}.glb")
    fogli = [dati(g, corpo, i).copy() for i in range(len(g["accessors"]))]
    for q in (q for m in g["meshes"] for q in m["primitives"] if g["materials"][q["material"]]["name"] == materiale):
        a = q["attributes"]
        p, n, uv = (fogli[a[k]] for k in ("POSITION", "NORMAL", "TEXCOORD_1"))
        l = luce[np.floor(uv[:, 1] * len(luce)).astype(int), np.floor(uv[:, 0] * cl.LARGA).astype(int)]
        b = p[:, [0, 2, 1]] * (1, -1, 1)
        qui = ((b > (x0, y0, z0)) & (b < (x1, y1, z1))).all(1)
        vicini = ((b > (x0 - 1, y0, z0 - 0.3)) & (b < (x1 + 1, y1, z1 + 0.3))).all(1)
        male, bene = np.flatnonzero(qui & (l < buio)), np.flatnonzero(vicini & (l >= buio) & (l < buio * 8))
        if not len(male) or not len(bene):
            continue
        for i in male:
            d = np.linalg.norm(b[bene] - b[i], axis=1) + 0.5 * (1 - n[bene] @ n[i])
            uv[i] = fogli[a["TEXCOORD_1"]][bene[d.argmin()]]
        print(materiale, "punti al buio", len(male), "luce presa da", len(bene))
    scrivi(cl.CARTELLA / f"{nome}.glb", g, fogli)
