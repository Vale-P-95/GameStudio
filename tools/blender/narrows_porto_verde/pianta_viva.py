"""Mattoni comuni alle piante del porto: strisce di foglia, tubi di legno, assi che si piegano, tre livelli insieme.

Vertici: rosso = meta' del tono (il file tiene solo 0..1), verde = quanto la muove il vento, blu = eta' (0 fresca, 1 secca),
alfa = luce che arriva (0 in fondo al cespo).
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from foglie_porto import LATO, PEZZI

SU = Vector((0, 0, 1))
LIBERA = -1e9  # per `curva`: nessuna parete dietro


class Pianta:
    """Tre livelli insieme: ogni pezzo dice in quali compare e quanto si allarga per coprire quelli tolti."""

    def __init__(self, nome, *materiali):
        self.nome, self.materiali = nome, materiali or ("foglie_porto",)
        self.l = [([], [], [], [], [], []) for _ in range(3)]

    def vertice(self, k, p, n, uv, c):
        v, _, uvs, cs, ns, _ = self.l[k]
        v.append(tuple(p)); ns.append(tuple(n)); uvs.append(uv); cs.append(c)
        return len(v) - 1

    def foglia(self, k, assi, larga, pezzo, tono, eta, vento, luce, colonne=1, cresta=0.0, piatta=0.0):
        """Striscia lungo `assi` (punto, normale, lato); `vento` e `luce` sono coppie radice, punta."""
        x0, y0, x1, y1 = PEZZI[pezzo]
        m, base = len(assi) - 1, None
        for i, (p, n, l) in enumerate(assi):
            t = i / m
            for j in range(colonne + 1):
                s = j / colonne * 2 - 1
                q = p + l * (larga * 0.5 * s) + n * (larga * cresta * (1 - s * s))
                nn = (n + l * s * (0.25 + cresta) + SU * piatta).normalized()
                a = self.vertice(k, q, nn, ((x0 + (x1 - x0) * (j / colonne)) / LATO, 1 - (y0 + (y1 - y0) * (0.004 + 0.992 * t)) / LATO),
                                 (tono * 0.5, vento[0] + (vento[1] - vento[0]) * t, eta, luce[0] + (luce[1] - luce[0]) * t))
                base = a if base is None else base
        for i in range(m):
            for j in range(colonne):
                a = base + i * (colonne + 1) + j
                self.l[k][1].append((a, a + 1, a + colonne + 2, a + colonne + 1))
                self.l[k][5].append(0)

    def tubo(self, k, punti, raggi, lati, vento=(0.0, 0.0), giri=1, passo=0.5):
        """Tronco o ramo: anelli lungo `punti`; la corteccia (secondo materiale) si ripete `giri` volte attorno e ogni `passo` metri."""
        su, lungo, prima = None, 0.0, None
        for i, (p, r) in enumerate(zip(punti, raggi)):
            d = (punti[min(i + 1, len(punti) - 1)] - punti[max(i - 1, 0)]).normalized()
            su = d.orthogonal().normalized() if su is None else (su - d * su.dot(d)).normalized()
            lungo += (p - punti[i - 1]).length if i else 0
            t = i / (len(punti) - 1)
            anello = []
            for j in range(lati + 1):
                a = j / lati * 2 * math.pi
                n = su * math.cos(a) + d.cross(su) * math.sin(a)
                anello.append(self.vertice(k, p + n * r, n, (j / lati * giri, lungo / passo), (0.5, vento[0] + (vento[1] - vento[0]) * t, 0, 1)))
            if prima:
                for j in range(lati):
                    self.l[k][1].append((prima[j], prima[j + 1], anello[j + 1], anello[j]))
                    self.l[k][5].append(1)
            prima = anello

    def finisci(self):
        for k, (v, f, uv, c, n, quale) in enumerate(self.l):
            me = bpy.data.meshes.new(f"{self.nome}_l{k}")
            me.from_pydata(v, [], f)
            idx = [l.vertex_index for l in me.loops]
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uv, np.float32)[idx].ravel())
            me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(c, np.float32).ravel())
            for p in me.polygons:
                p.use_smooth = True
            for m in self.materiali:
                me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
            me.polygons.foreach_set("material_index", quale)
            me.normals_split_custom_set_from_vertices(n)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))
        print(self.nome, [sum(len(q) - 2 for q in x[1]) for x in self.l], flush=True)


def curva(p, d, lungo, passi, piega, r, vaga=0.0, davanti=0.004):
    """Asse che parte da p verso d e si piega di `piega` (vettore) lungo la strada; non entra nella parete."""
    p, d, assi = Vector(p), Vector(d).normalized(), []
    lato = d.cross(SU)
    lato = lato.normalized() if lato.length > 0.05 else Vector((1, 0, 0))
    lato.rotate(Matrix.Rotation(r.normal(0, 0.5), 3, d))
    for i in range(passi + 1):
        lato = (lato - d * lato.dot(d)).normalized()
        n = lato.cross(d).normalized()
        assi.append((p.copy(), n, lato.copy()))
        d = (d + (Vector(piega) + Vector(r.normal(0, vaga, 3))) / passi).normalized()
        p = p + d * (lungo / passi)
        p.y = min(p.y, -davanti)
    return assi


def a_caso(r):
    v = Vector(r.normal(0, 1, 3))
    return v.normalized()


def sfera(i, quanti, basso=1.0):
    """Direzione i-esima su una cupola: i = 0 in cima, l'ultima all'orlo."""
    z = 1 - basso * (i + 0.5) / quanti
    q, a = math.sqrt(max(1 - z * z, 0)), i * 2.39996
    return Vector((q * math.cos(a), q * math.sin(a), z))


def tessera(P, k, c, n, h, r, pezzo, tono, eta, vento, luce):
    lato = n.cross(a_caso(r)).normalized()
    alto = m = n.cross(lato)
    P.foglia(k, [(c - m * h / 2, (n - alto * 0.3).normalized(), lato), (c + m * h / 2, (n + alto * 0.3).normalized(), lato)], h, pezzo, tono, eta, vento, luce)


def esporta(uscita):
    bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_tangents=False)
