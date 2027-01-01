"""Quando la schiena si curva, la giacca la segue e resta posata, invece di aprirsi dietro come un guscio.

    python3 appoggia_giacca.py mossa.blend uscita.blend

Le ossa dei lembi sono figlie del petto: se la vita si piega sotto di loro, l'orlo sporge dritto in aria. Qui ogni lembo gira e scorre
con la schiena, tanto piu' quanto e' curva. Cambia solo le ossa dei lembi.
"""

import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion

SCHIENA = ("DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003")
LEMBI = ("FL", "SL", "B", "SR", "FR")
CURVA = (20.0, 50.0)  # gradi fra bacino e petto: da qui la giacca comincia a seguire, qui segue del tutto
SEGUE = {"FL": 0.5, "SL": 1.0, "B": 1.0, "SR": 1.0, "FR": 0.5}  # davanti cade in parte dritta, fra le cosce


def appoggia(ob, n, ciclo=False):
    """In un ciclo n comprende l'ultimo fotogramma, uguale al primo."""
    sc, pb, ossa = bpy.context.scene, ob.pose.bones, ob.data.bones
    centri = [(ossa[o].head_local.z + ossa[o].tail_local.z) / 2 for o in SCHIENA]

    def sulla_schiena(p):
        """Dove va un punto del corpo in piedi quando la schiena si piega."""
        x = float(np.interp(p.z, centri, range(len(SCHIENA))))
        i = min(int(x), len(SCHIENA) - 2)
        a, b = (pb[o].matrix @ ossa[o].matrix_local.inverted() @ p for o in SCHIENA[i : i + 2])
        return a.lerp(b, x - i)

    segue = np.zeros(n)
    base = []
    for k in range(n):
        sc.frame_set(k)
        base.append({f"DEF-jacket.{q}.{i}": pb[f"DEF-jacket.{q}.{i}"].rotation_quaternion.copy() for q in LEMBI for i in (1, 2)})
        u = (np.degrees(pb["DEF-hips"].vector.angle(pb["DEF-spine.003"].vector)) - CURVA[0]) / (CURVA[1] - CURVA[0])
        u = min(1.0, max(0.0, u))
        segue[k] = u * u * (3 - 2 * u)
    i = np.arange(n)
    lontano = np.abs(i[:, None] - i[None])
    if ciclo:
        lontano = np.minimum(lontano, n - 1 - lontano)
    w = np.exp(-0.5 * (lontano / 2.0) ** 2)
    w /= w.sum(1)[:, None]
    segue = w @ segue
    nascosti = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]
    for o in nascosti:
        o.hide_viewport = True

    def metti(k, q):
        """Il lembo q gira e scorre con la schiena; ritorna i gradi."""
        parte, angolo = float(segue[k] * SEGUE[q]), 0.0
        for i in (1, 2):
            p = pb[f"DEF-jacket.{q}.{i}"]
            p.rotation_quaternion, p.location = base[k][p.name], (0, 0, 0)
            bpy.context.view_layer.update()
            h = p.head.copy()
            su, giu = sulla_schiena(ossa[p.name].head_local), sulla_schiena(ossa[p.name].tail_local)
            giro = (p.tail - h).rotation_difference(giu - su)
            angolo = max(angolo, float(np.degrees(giro.angle) * parte))
            p.matrix = Matrix.Translation(h.lerp(su, parte)) @ Quaternion().slerp(giro, parte).to_matrix().to_4x4() @ Matrix.Translation(-h) @ p.matrix
            bpy.context.view_layer.update()
        return angolo

    gradi = {q: 0.0 for q in LEMBI}
    ultimo = {}
    for k in range(n):
        sc.frame_set(k)
        for q in LEMBI:
            gradi[q] = max(gradi[q], metti(k, q))
            for i in (1, 2):
                p = pb[f"DEF-jacket.{q}.{i}"]
                r = p.rotation_quaternion.copy()
                if p.name in ultimo and ultimo[p.name].dot(r) < 0:
                    r.negate()
                p.rotation_quaternion = r
                if p.name in ultimo:
                    passo = np.degrees(ultimo[p.name].rotation_difference(r).angle)
                    gradi["passo"] = max(gradi.get("passo", 0), min(passo, 360 - passo))
                ultimo[p.name] = r
                p.keyframe_insert("rotation_quaternion", frame=k)
                p.keyframe_insert("location", frame=k)
    for o in nascosti:
        o.hide_viewport = False
    print("GIACCA gira di gradi", {q: round(float(x), 1) for q, x in gradi.items()})


def main():
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    appoggia(ob, int(ob.animation_data.action.frame_range[1]) + 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]), compress=True)


if __name__ == "__main__":
    main()
