"""Rifa' le sole dita di una mossa a mani vuote: python3 dita_vive.py mossa.blend uscita.blend chiude [ciclo]

chiude: 0 = mano a riposo, 1 = pugno. Ogni dito ha un piccolo movimento suo; con "ciclo" si richiude sul primo fotogramma.
Il resto della mossa non cambia.
"""

import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cammina as C  # noqa: E402


def main():
    entra, esce, chiude = sys.argv[1], sys.argv[2], float(sys.argv[3])
    ciclo = "ciclo" in sys.argv[4:]
    bpy.ops.wm.open_mainfile(filepath=entra)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    sc = bpy.context.scene
    dita = [b for b in ob.pose.bones if b.name.startswith(("DEF-f_", "DEF-thumb"))]
    ultimo = int(ob.animation_data.action.frame_range[1])
    periodo = ultimo if ciclo else 96.0
    prima = {}
    for f in range(ultimo + 1):
        sc.frame_set(f)
        for b in dita:
            b.rotation_quaternion = (1, 0, 0, 0)
        for q in "LR":
            fase = 0.0 if q == "L" else 0.43
            vivo = [4.0 * math.sin(2 * math.pi * (f / periodo + fase + 0.13 * j)) for j in range(5)]
            C.MANI.dita(ob, C.S.ruota, q, chiude, 0.0, vivo)
        for b in dita:
            r = b.rotation_quaternion.copy()
            if b.name in prima and prima[b.name].dot(r) < 0:
                r = -r
                b.rotation_quaternion = r
            prima[b.name] = r
            b.keyframe_insert("rotation_quaternion", frame=f)
    bpy.ops.wm.save_as_mainfile(filepath=esce, compress=True)


if __name__ == "__main__":
    main()
