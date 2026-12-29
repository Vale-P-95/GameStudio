"""Quando il busto si piega, l'orlo della giacca si posa sulla schiena invece di restare dritto in aria.

    python3 appoggia_giacca.py mossa.blend uscita.blend

Le ossa dei lembi seguono il petto: se la schiena si curva sotto di loro, l'orlo sporge come una pinna. Qui ogni lembo che guarda
in alto cade per il suo peso verso la schiena e si ferma quando tocca farsetto o braghe. Cambia solo le ossa dei lembi.
"""

import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

SCHIENA = ("DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003")
LEMBI = ("FL", "SL", "B", "SR", "FR")
SOTTO = ("w_farsetto_l1", "w_farsetto_sotto_l1", "w_braghe_l1")  # la versione piu' leggera non ha la schiena del farsetto, coperta dalla giacca
MARGINE = 0.06  # parte della caduta lasciata in aria: le versioni leggere non coincidono al millimetro con quella piena


def appoggia(ob, n):
    sc, pb, ossa = bpy.context.scene, ob.pose.bones, ob.data.bones
    centri = [(ossa[o].head_local.z + ossa[o].tail_local.z) / 2 for o in SCHIENA]

    def sulla_schiena(p):
        """Dove va un punto del corpo in piedi quando la schiena si piega."""
        x = float(np.interp(p.z, centri, range(len(SCHIENA))))
        i = min(int(x), len(SCHIENA) - 2)
        a, b = (pb[o].matrix @ ossa[o].matrix_local.inverted() @ p for o in SCHIENA[i : i + 2])
        return a.lerp(b, x - i)

    # quanto cade ogni lembo: 1 se la sua faccia guarda in alto, 0 se e' di lato o sotto
    pesa = {q: np.zeros(n) for q in LEMBI}
    fuori = {}
    for q in LEMBI:
        v = ossa[f"DEF-jacket.{q}.1"].head_local - ossa["DEF-spine.003"].head_local
        v.z = 0
        fuori[q] = v.normalized()
    base = []
    for k in range(n):
        sc.frame_set(k)
        base.append({f"DEF-jacket.{q}.{i}": pb[f"DEF-jacket.{q}.{i}"].rotation_quaternion.copy() for q in LEMBI for i in (1, 2)})
        petto = (pb["DEF-spine.003"].matrix @ ossa["DEF-spine.003"].matrix_local.inverted()).to_3x3()
        for q in LEMBI:
            u = min(1.0, max(0.0, ((petto @ fuori[q]).normalized().z - 0.3) / 0.4))
            pesa[q][k] = u * u * (3 - 2 * u)
    i = np.arange(n)
    w = np.exp(-0.5 * ((i[:, None] - i[None] - 1) / 2.0) ** 2)  # la stoffa arriva un attimo dopo
    pesa = {q: (w * x[None]).sum(1) / w.sum(1) for q, x in pesa.items()}
    nascosti = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in (*SOTTO, "w_giacca_l2") and not o.hide_viewport]
    for o in nascosti:
        o.hide_viewport = True
    giacca = bpy.data.objects["w_giacca_l2"]
    gruppi = {g.index: g.name[11:-2] for g in giacca.vertex_groups if g.name.startswith("DEF-jacket.")}
    punti = {q: [] for q in LEMBI}
    for v in giacca.data.vertices:
        somma = {q: sum(w.weight for w in v.groups if gruppi.get(w.group) == q) for q in LEMBI}
        q = max(somma, key=somma.get)
        if somma[q] > 0.3:
            punti[q].append(v.index)

    def vertici(nome):
        o = bpy.data.objects[nome]
        m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        v = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", v)
        w = np.array(o.matrix_world)
        return v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]

    facce, da = [], 0
    for nome in SOTTO:
        d = bpy.data.objects[nome].data
        facce += [(f.vertices[0] + da, f.vertices[j] + da, f.vertices[j + 1] + da) for f in d.polygons for j in range(1, len(f.vertices) - 1)]
        da += len(d.vertices)
    facce = np.array(facce)

    def affonda(albero, punti):
        """Il farsetto e' un guscio doppio: un punto sta sotto se, andando via dalla schiena, incontra ancora stoffa. Ritorna i metri."""
        linea = np.array([(pb[o].head[:], pb[o].tail[:]) for o in SCHIENA])
        a, d = linea[:, 0], linea[:, 1] - linea[:, 0]
        u = np.clip(((punti[:, None] - a) * d).sum(2) / (d * d).sum(1), 0, 1)
        via = punti[:, None] - (a + d * u[..., None])
        via = via[np.arange(len(punti)), np.linalg.norm(via, axis=2).argmin(1)]
        via /= np.linalg.norm(via, axis=1)[:, None]
        colpi = (albero.ray_cast(Vector(p), Vector(v), 0.1)[3] for p, v in zip(punti, via, strict=True))
        return np.array([c or 0.0 for c in colpi])

    def metti(k, q, parte):
        """Il lembo q a una parte (0-1) della caduta intera."""
        angolo = 0.0
        for i in (1, 2):
            p = pb[f"DEF-jacket.{q}.{i}"]
            p.rotation_quaternion = base[k][p.name]
            bpy.context.view_layer.update()
            h = p.head.copy()
            giro = (p.tail - h).rotation_difference(sulla_schiena(ossa[p.name].tail_local) - h)
            angolo = max(angolo, float(np.degrees(giro.angle) * parte))
            p.matrix = Matrix.Translation(h) @ Quaternion().slerp(giro, float(parte)).to_matrix().to_4x4() @ Matrix.Translation(-h) @ p.matrix
            p.location = (0, 0, 0)
        return angolo

    cade = {q: np.zeros(n) for q in LEMBI}
    for k in np.flatnonzero(sum(pesa.values()) > 0.01):
        sc.frame_set(int(k))
        attivi = [q for q in LEMBI if pesa[q][k] > 0.01]
        corpo = np.vstack([vertici(x) for x in SOTTO])
        albero = BVHTree.FromPolygons(corpo.tolist(), facce.tolist())
        v = vertici("w_giacca_l2")
        gia = {q: affonda(albero, v[punti[q]]) for q in attivi}  # quello che gia' entrava non conta
        basso, alto = {q: 0.0 for q in attivi}, {q: 1.0 for q in attivi}
        for _ in range(5):
            for q in attivi:
                metti(k, q, (basso[q] + alto[q]) / 2)
            bpy.context.view_layer.update()
            v = vertici("w_giacca_l2")
            for q in attivi:
                x = (basso[q] + alto[q]) / 2
                if (affonda(albero, v[punti[q]]) - gia[q]).max() > 0.002:
                    alto[q] = x
                else:
                    basso[q] = x
        for q in attivi:
            cade[q][k] = max(0.0, basso[q] - MARGINE)
    i = np.arange(n)
    w = np.exp(-0.5 * ((i[:, None] - i[None]) / 2.0) ** 2)
    for q in LEMBI:
        x = np.array([cade[q][max(0, j - 2) : j + 3].min() for j in i])  # prima il minimo dei vicini: morbido senza entrare nella stoffa
        cade[q] = (w * x[None]).sum(1) / w.sum(1) * pesa[q]
    gradi = {q: 0.0 for q in LEMBI}
    ultimo = {}
    for k in range(n):
        sc.frame_set(k)
        for q in LEMBI:
            gradi[q] = max(gradi[q], metti(k, q, cade[q][k]))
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
    for o in nascosti:
        o.hide_viewport = False
    print("GIACCA cade di gradi", {q: round(float(x), 1) for q, x in gradi.items()})


def main():
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    appoggia(ob, int(ob.animation_data.action.frame_range[1]) + 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]), compress=True)


if __name__ == "__main__":
    main()
