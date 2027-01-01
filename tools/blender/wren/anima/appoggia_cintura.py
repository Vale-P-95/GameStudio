"""La borsa e le linguette della cintura si appoggiano sulla coscia che si alza, invece di entrarci.

    python3 appoggia_cintura.py mossa.blend uscita.blend [ciclo]

Per ogni fotogramma cerca il giro piu' piccolo (in avanti e in fuori) che tiene il pezzo sopra i pantaloni, poi lo
distende nel tempo senza mai scendere sotto il minimo. Cambia solo le ossa della cintura.
"""

import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

PEZZI = {"DEF-borsa": ("w_borsa", -1), "DEF-pendente_1": ("w_pendente_1", 1), "DEF-pendente_2": ("w_pendente_2", 1)}
SOPRA = 0.003  # quanto un pezzo morbido puo' affondare nella stoffa
PENA = 4000.0  # gradi per metro: un millimetro che affonda vale quattro gradi di giro, cosi' non si ribalta per un'inezia
SCOSTA = [(x, y) for x in (0, 0.01, 0.02, 0.03, 0.045, 0.06) for y in (0, 0.015, 0.03)]  # metri, in fuori e indietro lungo la cintura: a coscia molto alta la linguetta parte da dentro la stoffa, girarla non basta
COSTA = 400.0  # gradi per metro di quello spostamento
AVANTI, FUORI = np.arange(0, 91, 6.0), np.arange(0, 49, 6.0)
PENDENTE = 78.0  # da accovacciato la linguetta si sdraia sulla coscia; oltre starebbe dritta in aria


def punti_rigidi(ob, nome_maglia, osso):
    """Punti che seguono solo quell'osso, nello spazio dell'osso a riposo."""
    o = bpy.data.objects.get(nome_maglia)
    if o is None:
        return None
    g = o.vertex_groups[osso].index
    p = [o.matrix_world @ v.co for v in o.data.vertices if any(w.group == g and w.weight > 0.6 for w in v.groups)]
    inv = (ob.matrix_world @ ob.data.bones[osso].matrix_local).inverted()
    p = np.array(p)
    if len(p) and "pendente" in osso:  # del passante conta solo la faccia fuori: quella dentro sta contro la cintura
        su, largo = p[:, 2] > (ob.matrix_world @ ob.data.bones[osso].head_local).z, np.hypot(p[:, 0], p[:, 1])
        p = p[~su | (largo > np.median(largo[su]) if su.any() else ~su)]
    p = np.array([inv @ Vector(x) for x in p])
    return p[:: max(1, len(p) // 100)]


def braghe():
    """Le braghe piu' leggere: per sapere cosa sta dentro bastano."""
    return bpy.data.objects.get("w_braghe_l2") or bpy.data.objects["w_braghe"]


def affonda(v, facce, albero, punti):
    """Quanto entra il punto peggiore. Dentro o fuori lo dice l'angolo solido, che regge anche le aperture in vita e al ginocchio."""
    a, b, c = (v[facce[:, k]][None] - punti[:, None] for k in range(3))
    la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c))
    sopra = np.einsum("ijk,ijk->ij", a, np.cross(b, c))
    sotto = la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb
    giri = np.arctan2(sopra, sotto).sum(1) / (2 * np.pi)
    return max((albero.find_nearest(Vector(p))[3] for p in punti[np.abs(giri) > 0.5]), default=0.0)


def distendi(x, ciclo, largo=6):
    """Prima il massimo dei vicini, poi la media pesata: morbido e mai sotto il minimo di quel fotogramma."""
    n, k = len(x), np.arange(-2 * largo, 2 * largo + 1)
    prendi = (lambda i: i % n) if ciclo else (lambda i: np.clip(i, 0, n - 1))
    alto = np.array([x[prendi(i + np.arange(-largo, largo + 1))].max() for i in range(n)])
    peso = np.exp(-0.5 * (k / (largo / 1.6)) ** 2) * (np.abs(k) <= largo)
    return np.array([(alto[prendi(i + k)] * peso).sum() / peso.sum() for i in range(n)])


def appoggia(ob, n, ciclo=False, ferme=False, ogni=1):
    """ogni: nelle pose quasi ferme si misura un fotogramma ogni tanti e vale per tutti il giro piu' grande."""
    sc = bpy.context.scene
    dati = {b: (punti_rigidi(ob, m, b), s) for b, (m, s) in PEZZI.items() if b in ob.pose.bones}
    dati = {b: x for b, x in dati.items() if x[0] is not None and len(x[0])}
    serve = {b: np.zeros((n, 4)) for b in dati}
    veste = braghe()
    facce = np.array([(f.vertices[0], f.vertices[k], f.vertices[k + 1]) for f in veste.data.polygons for k in range(1, len(f.vertices) - 1)])
    prima, resta = {b: 0.0 for b in dati}, {b: 0.0 for b in dati}
    base = {b: [] for b in dati}

    for k in range(n):
        sc.frame_set(k)
        for b in dati:
            base[b].append(ob.pose.bones[b].rotation_quaternion.copy())

    def gira(b, m0, a, f, d, s):
        """Giro attorno alla cima del pezzo, negli assi del bacino: a in avanti e in alto, f in fuori, d lo scosta dal fianco."""
        h = (ob.matrix_world @ ob.pose.bones["DEF-hips"].matrix).to_3x3() @ ob.data.bones["DEF-hips"].matrix_local.to_3x3().inverted()
        r = Quaternion((0, 1, 0), np.radians(-s * f)).to_matrix() @ Quaternion((1, 0, 0), np.radians(-a)).to_matrix()
        r = h @ r @ h.inverted()
        t = m0.translation
        return Matrix.Translation(t + h @ Vector((s * d[0], d[1], 0))) @ r.to_4x4() @ Matrix.Translation(-t) @ m0

    for k in range(0, n, ogni):
        sc.frame_set(k)
        o = veste.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = o.to_mesh()
        v = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", v)
        w = np.array(o.matrix_world)
        v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
        o.to_mesh_clear()
        albero = BVHTree.FromPolygons(v.tolist(), facce.tolist())
        for b, (p, s) in dati.items():
            m0 = ob.matrix_world @ ob.pose.bones[b].matrix
            def quanto(a, f, d=(0, 0), b=b, p=p, s=s, m0=m0, v=v, albero=albero):
                g = np.array(gira(b, m0, a, f, d, s))
                return affonda(v, facce, albero, p @ g[:3, :3].T + g[:3, 3])

            d0 = quanto(0, 0)
            prima[b] = max(prima[b], d0)
            if d0 <= SOPRA:
                continue
            prove = sorted((a + 1.5 * f + COSTA * (d[0] + d[1]), a, f, d) for a in AVANTI for f in FUORI for d in SCOSTA if (a <= PENDENTE if b != "DEF-borsa" else d == (0, 0)))
            meglio = (PENA * (d0 - SOPRA), 0.0, 0.0, (0, 0))
            for giro, a, f, d in prove:
                if giro >= meglio[0]:
                    break
                costo = giro + PENA * max(0.0, quanto(a, f, d) - SOPRA)
                if costo < meglio[0]:
                    meglio = (costo, a, f, d)
            serve[b][k] = (*meglio[1:3], *meglio[3])
            resta[b] = max(resta[b], quanto(*meglio[1:]))
    if ogni > 1:
        serve = {b: np.tile(x.max(0), (n, 1)) for b, x in serve.items()}
    dopo = {}
    for b, (_, s) in dati.items():
        x = serve[b] if ferme else np.column_stack([distendi(serve[b][:, i], ciclo) for i in range(4)])
        pb, ultimo = ob.pose.bones[b], None
        for k in range(n + 1 if ciclo else n):
            sc.frame_set(k)
            pb.rotation_quaternion, pb.location = base[b][k % n], (0, 0, 0)
            bpy.context.view_layer.update()
            pb.matrix = ob.matrix_world.inverted() @ gira(b, ob.matrix_world @ pb.matrix, *x[k % n, :2], x[k % n, 2:], s)
            q = pb.rotation_quaternion.copy()
            if ultimo is not None and ultimo.dot(q) < 0:
                q = -q
            pb.rotation_quaternion = ultimo = q
            pb.keyframe_insert("rotation_quaternion", frame=k)
            pb.keyframe_insert("location", frame=k)
        dopo[b] = x.max(0).round(2)
    print("CINTURA affondava mm", {b: round(1000 * d) for b, d in prima.items()}, "resta", {b: round(1000 * d) for b, d in resta.items()}, "massimo avanti e fuori in gradi, fuori e indietro in metri", {b: d.tolist() for b, d in dopo.items()})


def main():
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ciclo = "ciclo" in sys.argv[3:]
    ultimo = int(ob.animation_data.action.frame_range[1])
    appoggia(ob, ultimo if ciclo else ultimo + 1, ciclo, "ferme" in sys.argv[3:])
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=True)


if __name__ == "__main__":
    main()
