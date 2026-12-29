"""Angoli anatomici delle gambe: python3 angoli_gambe.py mossa.blend [altra.blend ...]

Scrive minimo e massimo di ogni giuntura (o tutti i valori, se i fotogrammi sono meno di nove) e l'escursione naturale
con cui confrontarli. Flessione d'anca positiva in avanti, "lato" positivo in fuori. Sono osservazioni, non un giudizio.
"""

import sys

import bpy
import numpy as np
from scipy.spatial.transform import Rotation

# da CDC (uomini 20-44 anni) per anca, ginocchio e caviglia; lato e rotazione dell'anca da un manuale: docs/ricerche/scavalco
NATURALE = {
    "anca avanti": (-17, 130),
    "anca lato": (-30, 50),
    "anca giro": (-60, 60),
    "ginocchio": (0, 138),
    "caviglia": (-13, 55),
}


def terna(osso):
    """A riposo: z lungo l'osso verso l'alto, y all'indietro, x di lato."""
    z = -np.array(osso.tail_local - osso.head_local)
    z /= np.linalg.norm(z)
    y = np.array([0, 1.0, 0]) - z[1] * z
    y /= np.linalg.norm(y)
    return np.c_[np.cross(y, z), y, z]


def angoli(ob):
    ossa = ob.data.bones

    def giro(nome):
        return np.array((ob.pose.bones[nome].matrix @ ossa[nome].matrix_local.inverted()).to_3x3())

    def tra(padre, figlio, a, b):
        return Rotation.from_matrix(a.T @ giro(padre).T @ giro(figlio) @ b).as_euler("XYZ", degrees=True)

    uscita = {}
    for q, s in (("L", 1), ("R", -1)):
        coscia, stinco, piede = (f"DEF-{n}.{q}" for n in ("thigh", "shin", "foot"))
        t, h = terna(ossa[coscia]), terna(ossa[stinco])
        anca = tra("DEF-hips", coscia, np.eye(3), t)
        uscita[q] = {
            "anca avanti": -anca[0],
            "anca lato": -anca[1] * s,
            "anca giro": anca[2] * s,
            "ginocchio": tra(coscia, stinco, t, h)[0],
            "caviglia": tra(stinco, piede, h, h)[0],
        }
    return uscita


def main():
    for percorso in sys.argv[1:]:
        bpy.ops.wm.open_mainfile(filepath=percorso)
        scena = bpy.context.scene
        ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        valori = {}
        for f in range(scena.frame_start, scena.frame_end + 1):
            scena.frame_set(f)
            for q, x in angoli(ob).items():
                for k, v in x.items():
                    valori.setdefault((q, k), []).append(v)
        print("##", percorso)
        for (q, k), v in valori.items():
            basso, alto = NATURALE[k]
            fuori = sum(not basso <= x <= alto for x in v)
            testo = " ".join(f"{x:.0f}" for x in v) if len(v) < 9 else f"da {min(v):.0f} a {max(v):.0f}"
            print(f"{q} {k:12} {testo:32} naturale {basso}..{alto}" + (f"  fuori in {fuori} fotogrammi" if fuori else ""))


if __name__ == "__main__":
    main()
