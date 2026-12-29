"""I due stenditoi delle reti sulla terrazza: cavalletti di pali scortecciati, una stanga e la rete ad asciugare.

    python stenditoi.py USCITA.glb [USCITA.blend]

Stanno dove la pianta mette "Stenditoio delle reti". Quello davanti alla casa dei pescatori ha la rete
raccolta da un lato: chi è in casa vede il mare dalla finestra. Si veste con i materiali del porto.
"""
import sys

import bpy
import numpy as np

import pianta as P
from pezzi_interni import CASTAGNO, CORDA, filo_grosso, nodo, pesa_normali, rete_appesa, ritorta
from pezzi_veri import Cantiere, filo

Z, Y, STANGA = P.TERRAZZA, 19.0, 1.72
GRIGIO = CASTAGNO * (1.15, 1.35, 1.6)  # legno di mare, sbiancato da sale e sole


OMBRE = []  # (da, a, raggio): i segni che fanno ombra, in stecche di tre facce


def palo(c, da, a, grosso):
    OMBRE.append((da, a, grosso))
    t = np.linspace(0, 1, 9)
    p = np.asarray(da, float) + t[:, None] * (np.asarray(a, float) - np.asarray(da, float))
    p[1:-1] += c.caso.normal(0, 0.006, (7, 3))
    filo_grosso(c, p, grosso * (1.08 - 0.2 * t) * (1 + 0.05 * np.sin(t * 17 + c.a_caso(0, 6))), "legno", GRIGIO * c.a_caso(0.85, 1.1), 11, 0.004)


def stenditoio(c, x0, x1, rete_da, rete_a, scende):
    for x in (x0 + 0.35, x1 - 0.35):
        for lato in (-1, 1):  # le gambe si incrociano sopra la stanga e la reggono nella forcella
            palo(c, (x + lato * 0.03, Y - lato * 0.36, Z - 0.02), (x - lato * 0.02, Y + lato * 0.065, Z + STANGA + 0.16), 0.034)
        nodo(c, (x, Y, Z + STANGA - 0.06), (0, 0, 1), 0.058, 0.010, 4)
        palo(c, (x, Y - 0.27, Z + 0.42), (x, Y + 0.27, Z + 0.44), 0.020)
    palo(c, (x0 + 0.02, Y, Z + STANGA), (x1 - 0.02, Y, Z + STANGA + 0.01), 0.033)

    def telo(lato, lungo):
        def stende(u, v):
            piega = 0.045 * np.sin(u * 19 + lato) * v + 0.02 * np.sin(u * 47) * v
            festone = 0.10 * np.sin(u * 9 + lato * 2) * v
            x = rete_da + (rete_a - rete_da) * (u * (1 - 0.06 * v) + 0.03 * v)
            fuori = lato * (0.036 + 0.10 * np.sin(np.clip(v, 0, 1) * 2.2)) + piega
            return np.stack([x, Y + fuori, Z + STANGA + 0.03 - 0.03 * v - v * (lungo + festone)], -1)
        return stende
    larga = rete_a - rete_da
    for lato, lungo in ((-1, scende), (1, scende * 0.8)):
        t = telo(lato, lungo)
        rete_appesa(c, t, larga, lungo, 0.085, 0.0034)
        if lato < 0:  # basta un telo, a maglie larghe il triplo: a terra l'ombra vera è una velatura
            n, m = round(larga / 0.24), round(lungo / 0.24)
            nodi = [[t(np.array([i / n]), np.array([j / m]))[0] for j in range(m + 1)] for i in range(n + 1)]
            for i in range(n):
                for j in range(m):
                    OMBRE.extend(((nodi[i][j], nodi[i + 1][j + 1], 0.005), (nodi[i + 1][j], nodi[i][j + 1], 0.005)))
        v = np.linspace(0, 1, 40)
        filo(c, t(v, 0 * v + 1), 0.007, colore=CORDA * 0.8)
        for u in (0.0, 1.0):
            filo(c, t(0 * v + u, v), 0.006, colore=CORDA * 0.8)
        for u in np.linspace(0.06, 0.94, 6):  # piombi sulla lima bassa
            q = t(np.array([u]), np.array([1.0]))[0]
            nodo(c, q, (1, 0, 0), 0.010, 0.006, 3, CORDA * 0.6)
    a = np.linspace(0, 1, 12)
    ritorta(c, np.stack([x1 - 0.35 + 0.10 * np.sin(a * 9), Y - 0.07 - 0.02 * a, Z + STANGA - 0.05 - 0.55 * a], 1), 0.009)


def ombra():
    """Le stecche che nessuno vede: la mappa delle ombre disegna queste al posto di tutta la rete."""
    punti, facce = [], []
    for da, a, r in OMBRE:
        da, a = np.asarray(da, float), np.asarray(a, float)
        lungo = (a - da) / np.linalg.norm(a - da)
        u = np.cross(lungo, (0.31, 0.9, 0.17))
        u /= np.linalg.norm(u)
        v, k = np.cross(lungo, u), len(punti)
        for fine in (da, a):
            punti += [fine + r * (np.cos(g) * u + np.sin(g) * v) for g in (0, 2.0944, 4.1888)]
        facce += [(k + i, k + (i + 1) % 3, k + 3 + (i + 1) % 3, k + 3 + i) for i in range(3)]
    m = bpy.data.meshes.new("Ombra_Stenditoi")
    m.from_pydata([tuple(p) for p in punti], [], facce)
    m.materials.append(bpy.data.materials["legno"])
    o = bpy.data.objects.new("Ombra_Stenditoi", m)
    bpy.context.scene.collection.objects.link(o)
    print(o.name, len(facce) * 2, "triangoli")


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Cantiere(77)
    stenditoio(c, 8.0, 12.0, 8.55, 11.45, 1.15)
    stenditoio(c, 14.5, 18.5, 16.55, 18.0, 1.05)
    o = c.finisci("Stenditoi")
    pesa_normali(o)
    ombra()
    print(o.name, len(o.data.vertices), "punti", sum(len(p.vertices) - 2 for p in o.data.polygons), "triangoli")


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    if len(sys.argv) > 2:
        bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
