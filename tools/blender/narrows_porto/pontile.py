"""Il pontile della spiaggia: assi di traverso su due travi e sei pali, chiodate.

    python3 pontile.py USCITA.glb

Le misure sono quelle del «pontile della spiaggia» nella pianta delle zone (zone/zone.py): 7,8 × 2 m, piano a
0,25 m, pali fino al fondo. Ogni asse ha la sua larghezza, storta e tinta; fra un'asse e l'altra si vede l'acqua.
"""

import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pezzi_veri import Cantiere, blocco  # noqa: E402

X0, X1, Y0, Y1, PIANO = -9.4, -1.6, -7.0, -5.0, 0.25
PALI_X = (-9.0, -5.5, -2.4)
MARE = -0.3
SPESSO = 0.055
TRAVI_Y = (Y0 + 0.28, Y1 - 0.28)


def marea(p, colore):
    """Il legno che il mare bagna due volte al giorno: scuro e verde sotto, asciutto sopra."""
    t = np.clip((p[:, 2] - MARE - 0.05) / 0.35, 0, 1)[:, None]
    return np.array([0.36, 0.40, 0.30]) * (1 - t) + colore * t


def tinto(can, materiale, posa_colore, fai):
    """Aggiunge i pezzi di `fai` e poi ritinge con l'altezza quelli appena messi."""
    prima = len(can.parti[materiale])
    fai()
    for i in range(prima, len(can.parti[materiale])):
        p, f, u, c, liscio = can.parti[materiale][i]
        can.parti[materiale][i] = (p, f, u, posa_colore(p, c), liscio)


def assi(c):
    x = X0
    while x < X1 - 0.08:
        largo = min(c.a_caso(0.16, 0.25), X1 - x)
        giu, fuori = c.a_caso(0, 0.008), c.a_caso(-0.035, 0.035)
        storta, chiaro, bruno = c.a_caso(-0.009, 0.009), c.a_caso(0.66, 1.14), c.a_caso(0, 1) ** 2
        # quasi tutte grigie d'argento, qualche asse cambiata da poco, più bruna
        tono = chiaro * (np.array([1.0, 0.99, 0.97]) * (1 - bruno) + np.array([1.02, 0.86, 0.68]) * bruno)
        lungo = Y1 - Y0 + c.a_caso(-0.02, 0.05)

        def posa(p, x=x, giu=giu, fuori=fuori, storta=storta, largo=largo, lungo=lungo):
            v = p[:, 1] / lungo - 0.5
            return np.stack([x + p[:, 0] + storta * v, Y0 + p[:, 1] + fuori, PIANO - giu - SPESSO + p[:, 2]], 1)

        blocco(c, "assito", (largo - c.a_caso(0.008, 0.016), lungo, SPESSO), posa, 0.007, 0.22, 0.0012, 0.003, tono, fibra=1, dentro=0.22)
        for y in TRAVI_Y:  # due chiodi per trave, con l'alone di ruggine
            for dx in (0.045, largo - 0.055):
                chiodo(c, x + dx + c.a_caso(-0.008, 0.008), y + c.a_caso(-0.015, 0.015), PIANO - giu)
        x += largo


def chiodo(c, x, y, z):
    spicchi = 8
    a = np.linspace(0, 2 * np.pi, spicchi, endpoint=False)
    for raggio, alto, materiale, colore in ((0.013, 0.0004, "assito", (0.50, 0.36, 0.27)), (0.007, 0.004, "ferro", (0.30, 0.24, 0.21))):
        giro = np.c_[np.cos(a) * raggio, np.sin(a) * raggio, np.zeros(spicchi)]
        punti = np.r_[[(0, 0, alto)], giro + (0, 0, alto * 0.4)] + (x, y, z)
        facce = [[0, 1 + i, 1 + (i + 1) % spicchi, 1 + (i + 2) % spicchi] for i in range(0, spicchi, 2)]
        uv = np.array([punti[f][:, :2] for f in facce])
        c.aggiungi(materiale, punti, facce, uv, colore)


def sostegni(c):
    tono = np.array([0.72, 0.66, 0.58])
    for y in TRAVI_Y:
        tinto(c, "assito", marea, lambda y=y: blocco(
            c, "assito", (X1 - X0 - 0.1, 0.14, 0.17), (X0 + 0.05, y - 0.07, PIANO - SPESSO - 0.175),
            0.012, 0.3, 0.002, 0.006, tono, fibra=0))
    for x in PALI_X:
        for y in (Y0, Y1):
            alto = 0.9 - MARE + 1.4 + c.a_caso(-0.08, 0.06)
            posa = (x - 0.11 + c.a_caso(-0.02, 0.02), y - 0.11, 0.9 - alto + c.a_caso(-0.05, 0.03))
            tinto(c, "assito", marea, lambda posa=posa, alto=alto: blocco(
                c, "assito", (0.22, 0.22, alto), posa, 0.065, 0.14, 0.004, 0.012, tono * 0.95, fibra=2))


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Cantiere(901)
    assi(c)
    sostegni(c)
    o = c.finisci("Pontile")
    print(f"Pontile: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli")


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
