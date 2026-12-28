"""Porto grigio con le masse di piante e rocce, per decidere posti e misure prima di modellare.

    python verde.py CARTELLA foto [SCENA] [FOTOGRAMMA]     una foto per scena, senza scritte
    python verde.py CARTELLA video SCENA                   i fotogrammi di una scena
    python verde.py CARTELLA specie                        le specie in fila, alla stessa scala
    python verde.py CARTELLA controllo                     distanza dai percorsi, nessuna immagine

Legge le misure da tools/blender/narrows_porto/pianta.py (che resta com'è) e non scrive nulla nel gioco.
Un'altra cartella con pianta.py si indica con PIANTA=cartella. PROVA=1 rende anteprime piccole e veloci;
SENZA=1 toglie il manichino, per le guide delle tavole.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("PIANTA", os.path.join(QUI, "..", "narrows_porto")))
import pianta as P  # noqa: E402
T0 = __import__("time").time()

USCITA, MODO = os.path.abspath(sys.argv[1]), sys.argv[2]
FPS = 24
B, T, V, L = P.BANCHINA, P.TERRAZZA, P.VELERIA, P.LOCANDA
rnd = random.Random(7)

# colori dei gruppi: servono a leggere il video, non sono i colori finali
COLORI = {
    "alga bruna": (0.23, 0.13, 0.03), "alga verde": (0.17, 0.32, 0.05), "alga rossa": (0.32, 0.03, 0.05),
    "lichene giallo": (0.52, 0.30, 0.04), "lichene grigio": (0.46, 0.50, 0.40), "fascia nera": (0.035, 0.035, 0.035),
    "muschio": (0.10, 0.20, 0.03), "erba": (0.36, 0.42, 0.12), "foglia": (0.12, 0.21, 0.07), "carnosa": (0.20, 0.32, 0.20),
    "fiore rosa": (0.66, 0.26, 0.38), "fiore giallo": (0.85, 0.55, 0.03), "erica": (0.24, 0.12, 0.17),
    "ginestrone": (0.10, 0.15, 0.05), "ago": (0.06, 0.15, 0.06), "tronco": (0.22, 0.15, 0.10), "balani": (0.66, 0.62, 0.52),
    "scoglio": (0.25, 0.25, 0.25), "ciottolo": (0.42, 0.41, 0.39), "pozza": (0.05, 0.20, 0.24),
}
MAT = {}


def mat(nome):
    if nome not in MAT:
        m = bpy.data.materials.new("v " + nome)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*COLORI[nome], 1)
        b.inputs["Roughness"].default_value = 0.12 if nome == "pozza" else 0.85
        MAT[nome] = m
    return MAT[nome]


class Pezzo:
    """Triangoli di una pianta con, per ogni vertice, quanto cede al vento (0 fermo, 1 cima) e la fase."""

    def __init__(self):
        self.v, self.f, self.m, self.cede, self.fase, self.nomi = [], [], [], [], [], []

    def _mat(self, nome):
        if nome not in self.nomi:
            self.nomi.append(nome)
        return self.nomi.index(nome)

    def aggiungi(self, v, f, nome, cede=0.0, fase=0.0):
        k, i = len(self.v), self._mat(nome)
        self.v += [tuple(p) for p in v]
        self.f += [tuple(a + k for a in q) for q in f]
        self.m += [i] * len(f)
        self.cede += list(cede) if hasattr(cede, "__len__") else [cede] * len(v)
        self.fase += [fase] * len(v)

    def nastro(self, punti, largo, nome, cede, fase, punta=0.15, lato=None):
        """Nastro che segue i punti e si stringe verso la punta."""
        n = len(punti)
        v, f, c = [], [], []
        for i, p in enumerate(punti):
            p = Vector(p)
            d = (Vector(punti[min(i + 1, n - 1)]) - Vector(punti[max(i - 1, 0)])).normalized()
            s = lato or d.cross(Vector((0, 0, 1)))
            s = s.normalized() if s.length > 0.05 else Vector((1, 0, 0))
            w = largo * (1 - (1 - punta) * (i / (n - 1)) ** 1.6) / 2
            v += [p - s * w, p + s * w]
            c += [cede * (i / (n - 1)) ** 2] * 2
            if i:
                f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        self.aggiungi(v, f, nome, c, fase)

    def palla(self, centro, raggi, nome, giri=8, fette=6, ruvida=0.0, seme=0, cede=0.0, fase=0.0, sotto=-1.0):
        v, f = [], []
        for j in range(fette + 1):
            a = math.pi * j / fette
            for i in range(giri):
                b = 2 * math.pi * i / giri
                d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), max(math.cos(a), sotto)))
                r = 1 + ruvida * noise.noise(d * 2.1 + Vector((seme, 3 * seme, 0)))
                v.append((centro[0] + d.x * raggi[0] * r, centro[1] + d.y * raggi[1] * r, centro[2] + d.z * raggi[2] * r))
        for j in range(fette):
            for i in range(giri):
                f.append((j * giri + i, (j + 1) * giri + i, (j + 1) * giri + (i + 1) % giri, j * giri + (i + 1) % giri))
        self.aggiungi(v, f, nome, cede, fase)

    def maglia(self, nome):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for n in self.nomi:
            me.materials.append(mat(n))
        me.polygons.foreach_set("material_index", self.m)
        me.shade_smooth()
        me.update()
        me["vento"] = 1 if max(self.cede) > 0 else 0
        VENTO[nome] = (np.array(self.v, np.float32), np.array(self.cede, np.float32), np.array(self.fase, np.float32))
        return me


VENTO = {}


def erba(r, alta, fili, larga, piega=0.35, nome="erba", spighe=0):
    p = Pezzo()
    for i in range(fili):
        a, d = r.uniform(0, 2 * math.pi), larga * math.sqrt(r.random()) * 0.35
        h, q = alta * r.uniform(0.55, 1.0), r.uniform(0.3, 1.0) * piega
        o = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        u = Vector((math.cos(a), math.sin(a), 0)) * (larga * 0.5) + Vector((h * q, 0, 0))  # piegata dal vento di mare
        punti = [o + u * t ** 1.8 + Vector((0, 0, h * (t - 0.25 * q * t * t))) for t in (0, 0.3, 0.6, 0.85, 1)]
        p.nastro(punti, r.uniform(0.004, 0.008) * (1 + alta), nome, alta * 0.28, r.uniform(0, 1.2))
        if i < spighe:
            p.nastro([punti[-1] - Vector((0, 0, 0.05)), punti[-1], punti[-1] + Vector((0.02, 0, 0.05))], 0.014, "fiore rosa", 0, 0)
    return p


def armeria(r):
    p = Pezzo()
    g = r.uniform(0.10, 0.17)
    p.palla((0, 0, 0), (g, g * r.uniform(0.8, 1.1), g * 0.55), "foglia", 12, 7, 0.25, r.random() * 9, sotto=-0.1)
    for _ in range(70):
        a, e = r.uniform(0, 6.28), r.uniform(0.2, 1.4)
        o = Vector((math.cos(a) * math.cos(e) * g, math.sin(a) * math.cos(e) * g, math.sin(e) * g * 0.5))
        p.nastro([o, o * 1.15 + Vector((0, 0, 0.02)), o * 1.3 + Vector((0, 0, 0.045))], 0.005, "foglia", 0, 0)
    for _ in range(r.randint(9, 16)):
        a, d, h, f = r.uniform(0, 6.28), g * math.sqrt(r.random()), r.uniform(0.12, 0.24), r.uniform(0, 1.5)
        o, c = Vector((math.cos(a) * d, math.sin(a) * d, g * 0.4)), Vector((math.cos(a) * d * 1.5 + 0.02, math.sin(a) * d * 1.5, g * 0.4 + h))
        p.nastro([o, (o + c) / 2, c], 0.005, "foglia", 0.03, f, 1)
        p.palla(c, (0.013, 0.013, 0.010), "fiore rosa", 7, 4, cede=0.03, fase=f)
    return p


def finocchio(r):
    """Finocchio marino: steli carnosi che si biforcano."""
    p = Pezzo()
    for _ in range(26):
        a, h, f = r.uniform(0, 6.28), r.uniform(0.12, 0.30), r.uniform(0, 1.5)
        fuori = Vector((math.cos(a), math.sin(a), 0))
        cima = fuori * h * r.uniform(0.3, 0.9) + Vector((0, 0, h * 0.8))
        p.nastro([(0, 0, 0), cima * 0.5 + Vector((0, 0, 0.02)), cima], 0.012, "carnosa", 0.012, f, 0.8)
        for _ in range(7):
            b = cima * r.uniform(0.55, 1.0)
            q = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.3, 1.2))).normalized() * r.uniform(0.03, 0.06)
            p.nastro([b, b + q * 0.6, b + q], 0.011, "carnosa", 0.012, f, 0.4)
        if r.random() < 0.3:
            p.palla(cima + Vector((0, 0, 0.03)), (0.035, 0.035, 0.012), "lichene giallo", 8, 4, cede=0.012, fase=f)
    return p


def felce(r):
    p = Pezzo()
    for _ in range(11):
        a, lung, f = r.uniform(0, 6.28), r.uniform(0.14, 0.30), r.uniform(0, 2)
        u, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        asse = [u * lung * t + Vector((0, 0, lung * (0.75 * t - 0.75 * t * t))) for t in np.linspace(0, 1, 9)]
        p.nastro(asse, 0.004, "tronco", 0.02, f)
        for i in range(1, 9):
            w = 0.045 * math.sin(math.pi * (i / 9) ** 0.7)
            for lato in (-1, 1):
                p.nastro([asse[i], asse[i] + s * lato * w * 0.6 + u * 0.008, asse[i] + s * lato * w + u * 0.012], 0.02, "foglia", 0.0, f, 0.4, u)
    return p


def fuco(r, lungo, fronde, pende=False, nome="alga bruna"):
    """Fronde che si biforcano: distese a raggiera (bassa marea) o appese a un muro (y negativo = fuori dal muro)."""
    p = Pezzo()

    def ramo(o, d, lun, largo, livello, f):
        fine = o + d * lun
        if not pende:
            fine.z = max(0.012 + 0.03 * r.random(), fine.z - lun * 0.5)
        else:
            fine.y = min(fine.y, -0.01 - 0.05 * r.random())
        p.nastro([o, (o + fine) / 2 + Vector((0, 0, 0.0 if pende else 0.015)), fine], largo, nome, 0.0, f, 0.85, None if not pende else Vector((1, 0.35, 0)))
        if livello:
            for s in (-1, 1):
                g = d.copy()
                g.rotate(__import__("mathutils").Euler((0, s * r.uniform(0.15, 0.45), 0) if pende else (0, 0, s * r.uniform(0.25, 0.6))))
                ramo(fine, g, lun * r.uniform(0.7, 0.95), largo * 0.85, livello - 1, f)

    for _ in range(fronde):
        a, f = r.uniform(0, 6.28), r.uniform(0, 2)
        if pende:
            ramo(Vector((r.uniform(-0.2, 0.2), -0.01, r.uniform(-0.08, 0.08))), Vector((r.uniform(-0.2, 0.2), -0.05, -1)).normalized(), lungo / 3.4, 0.022, 3, f)
        else:
            ramo(Vector((0, 0, 0.05)), Vector((math.cos(a), math.sin(a), 0.25)), lungo / 3.4, 0.024, 3, f)
    return p


def cespo(r, largo, alto, nome, fiore, quanti, foglia, fiori=0.12):
    """Arbusto a cuscino: più alto sottovento (x positivo), raso dal lato del mare."""
    p = Pezzo()
    forma = [Vector((r.uniform(-0.5, 0.5) * largo, r.uniform(-0.45, 0.45) * largo, 0)) for _ in range(9)]
    cuore = []
    for c in forma:
        h = alto * (0.45 + 0.55 * (c.x / largo + 0.5)) * (1 - 0.7 * (c.y / largo) ** 2 * 2)
        rr = largo * r.uniform(0.17, 0.26)
        cuore.append((c, h, rr))
        p.palla((c.x, c.y, h * 0.33), (rr, rr, h * 0.56), nome, 14, 10, 0.5, r.random() * 9)
    for _ in range(quanti):
        c, h, rr = r.choice(cuore)
        a, e = r.uniform(0, 6.28), r.uniform(0.0, 1.5)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        o = Vector((c.x + d.x * rr * 0.93, c.y + d.y * rr * 0.93, h * 0.35 + d.z * h * 0.56))
        q = (d + Vector((0.5, 0, 0.5))).normalized()
        f = o.x * 2
        p.nastro([o, o + q * foglia * 0.5, o + q * foglia], foglia * 0.20, fiore if r.random() < fiori else nome, 0.03 * alto, f, 0.1)
    return p


def pino(r, alto):
    """Pino marittimo quasi dritto (scelta di Valerio, 28/12): lieve inclinazione diversa per ogni albero, chioma a piani."""
    p = Pezzo()
    pende = r.uniform(-0.05, 0.09)
    asse = [Vector((alto * pende * t ** 1.3 + 0.05 * math.sin(t * 5 + r.random()), 0.05 * math.sin(t * 4), alto * t)) for t in np.linspace(0, 1, 9)]

    def tubo(punti, r0, r1):
        v, f, n = [], [], 7
        for i, q in enumerate(punti):
            w = r0 + (r1 - r0) * i / (len(punti) - 1)
            v += [(q[0] + w * math.cos(6.283 * k / n), q[1] + w * math.sin(6.283 * k / n), q[2]) for k in range(n)]
            if i:
                f += [((i - 1) * n + k, (i - 1) * n + (k + 1) % n, i * n + (k + 1) % n, i * n + k) for k in range(n)]
        p.aggiungi(v, f, "tronco")

    tubo(asse, 0.22, 0.05)
    for k in range(9):
        t = 0.52 + 0.48 * k / 8
        o = asse[min(8, round(t * 8))]
        a = k * 2.4 + r.uniform(-0.4, 0.4)  # rami tutt'attorno
        lung = alto * r.uniform(0.20, 0.34) * (1.25 - 0.5 * t)
        fine = o + Vector((math.cos(a) * lung, math.sin(a) * lung, lung * 0.25))
        tubo([o, (o + fine) / 2 + Vector((0, 0, 0.08)), fine], 0.06, 0.03)
        for _ in range(26):
            c = o.lerp(fine, r.uniform(0.45, 1.1)) + Vector((r.gauss(0, 0.4), r.gauss(0, 0.45), r.uniform(0.0, 0.32)))
            f = c.x
            for _ in range(20):
                d = Vector((r.gauss(0, 0.6), r.gauss(0, 0.6), r.uniform(-0.05, 0.9))).normalized() * r.uniform(0.24, 0.40)
                p.nastro([c, c + d * 0.55, c + d], 0.028, "ago", 0.06, f, 0.2)
    return p


def scoglio(r, raggi, seme, marea=None, collare=True):
    """Masso a facce e fratture; sotto la linea di marea porta balani e alghe."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    tagli = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.2, 0.8))).normalized(), r.uniform(0.62, 0.9)) for _ in range(11)]
    for v in bm.verts:
        p = v.co.copy()
        for n, d in tagli:
            s = p.dot(n)
            if s > d:
                p -= n * (s - d) * 0.92
        q = p * 2.2 + Vector((seme * 3.1, seme, 0))
        p *= 1 + 0.10 * noise.noise(q) + 0.05 * noise.noise(q * 3.1) - 0.09 * max(0, 0.12 - abs(noise.noise(q * 1.3))) / 0.12
        v.co = Vector((p.x * raggi[0], p.y * raggi[1], p.z * raggi[2]))
    me = bpy.data.meshes.new(f"scoglio{seme}")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat("scoglio"))
    if marea is not None:
        me.materials.append(mat("fascia nera"))
        me.materials.append(mat("balani"))
        for f in me.polygons:
            z = f.center.z + 0.12 * noise.noise(f.center * 2)
            f.material_index = 2 if marea[0] < z < marea[1] else 1 if marea[1] <= z < marea[2] else 0
    return me


# ---- scena ----
P.costruisci(USCITA, viste=False)
for o in bpy.context.scene.objects:  # l'ultima alzata di ogni rampa è una lastra di 2 cm a filo del pianerottolo: due facce coincidenti, nere nel render
    if o.type == "MESH" and o.name.split(".")[0] in P.SCALE:
        xs, ys = [v.co.x for v in o.data.vertices], [v.co.y for v in o.data.vertices]
        if max(ys) - min(ys) < 0.03:
            o.location.y -= 0.015
        elif max(xs) - min(xs) < 0.03:
            o.location.x -= 0.015 * (-1 if P.SCALE[o.name.split(".")[0]][3] == "-x" else 1)
S = bpy.context.scene
for o in list(S.objects):
    if o.name.split(".")[0] in ("tronco", "chioma"):
        bpy.data.objects.remove(o)
POSATE = []


def rupe(o, passo=0.45):
    """Dà a un blocco di roccia strati, cenge e fratture, scavando solo verso l'interno: i passaggi non si stringono."""
    import bmesh
    x0, x1 = min(v.co.x for v in o.data.vertices), max(v.co.x for v in o.data.vertices)
    y0, y1 = min(v.co.y for v in o.data.vertices), max(v.co.y for v in o.data.vertices)
    z0, z1 = min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices)
    m = o.data.materials[0]
    v, f, idx = [], [], {}
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))

    def sposta(p, n):
        q = Vector(p)
        strato = q.z * 0.62 + q.x * 0.11 + q.y * 0.05 + 1.2 * noise.noise(q * 0.10)
        k = strato - math.floor(strato)
        a = 0.45 * k + 0.75 * max(0, noise.noise(Vector((q.x * 0.16, q.y * 0.16, math.floor(strato) * 3.7))))
        a += 0.35 * max(0, noise.noise(q * 0.7)) + 0.55 * max(0, 0.10 - abs(noise.noise(Vector((q.x * 0.33, q.y * 0.33, q.z * 0.05))))) / 0.10
        alto = (q.z - z0) / (z1 - z0)
        a += 2.6 * max(0, alto - 0.35) ** 1.5 * (0.7 + 0.6 * noise.noise(q * 0.08))  # la parete si corica salendo
        return q - Vector(n) * a if n[2] == 0 else q - Vector((0, 0, 0.5 + 0.8 * abs(noise.noise(q * 0.2))))

    def faccia(orig, u, w, nu, nw, n):
        k = len(v)
        for j in range(nw + 1):
            for i in range(nu + 1):
                v.append(sposta(Vector(orig) + Vector(u) * i / nu + Vector(w) * j / nw, n))
        for j in range(nw):
            for i in range(nu):
                a = k + j * (nu + 1) + i
                f.append((a, a + 1, a + nu + 2, a + nu + 1))

    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    nx, ny, nz = (max(2, int(d / passo)) for d in (dx, dy, dz))
    faccia((x0, y0, z0), (dx, 0, 0), (0, 0, dz), nx, nz * 2, (0, -1, 0))
    faccia((x0, y1, z0), (0, -dy, 0), (0, 0, dz), ny, nz * 2, (-1, 0, 0))
    faccia((x0, y0, z1), (dx, 0, 0), (0, dy, 0), nx, ny, (0, 0, 1))
    me = bpy.data.meshes.new("rupe")
    me.from_pydata(v, [], f)
    me.materials.append(m)
    me.update()
    o.data = me


ROCCE = [o for o in S.objects if o.name.startswith("rupe")]
for o in ROCCE:
    rupe(o)
arco = S.objects["arco"]
mod = arco.modifiers.new("t", "TRIANGULATE")
mod = arco.modifiers.new("r", "REMESH")
mod.mode, mod.voxel_size = "VOXEL", 0.55
tx = bpy.data.textures.new("roccia", "CLOUDS")
tx.noise_scale, tx.noise_depth = 3.0, 4
mod = arco.modifiers.new("d", "DISPLACE")
mod.texture, mod.strength, mod.mid_level = tx, 2.0, 0.85
bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()

r = random.Random(3)
FORME = {
    "festuca": [erba(r, 0.30, 90, 0.26, 0.45).maglia(f"festuca{i}") for i in range(4)],
    "erba alta": [erba(r, 0.70, 120, 0.45, 0.4).maglia(f"alta{i}") for i in range(3)],
    "armeria": [armeria(r).maglia(f"armeria{i}") for i in range(5)],
    "finocchio": [finocchio(r).maglia(f"finocchio{i}") for i in range(4)],
    "felce": [felce(r).maglia(f"felce{i}") for i in range(3)],
    "fuco": [fuco(r, 0.42, 26).maglia(f"fuco{i}") for i in range(5)],
    "fuco appeso": [fuco(r, 0.45, 12, True).maglia(f"fucoapp{i}") for i in range(4)],
    "ascofillo": [fuco(r, 0.95, 12, True).maglia(f"asco{i}") for i in range(4)],
    "ulva": [fuco(r, 0.22, 20, True, "alga verde").maglia(f"ulva{i}") for i in range(3)],
    "ulva a terra": [fuco(r, 0.20, 20, False, "alga verde").maglia(f"ulvat{i}") for i in range(3)],
    "alga rossa": [fuco(r, 0.14, 22, False, "alga rossa").maglia(f"rossa{i}") for i in range(3)],
    "ginestrone": [cespo(r, 1.5, 0.85, "ginestrone", "fiore giallo", 4200, 0.10, 0.07).maglia(f"gine{i}") for i in range(4)],
    "erica": [cespo(r, 0.75, 0.32, "erica", "fiore rosa", 2400, 0.055, 0.35).maglia(f"erica{i}") for i in range(4)],
    "pino": [pino(r, h).maglia(f"pino{i}") for i, h in enumerate((7.2, 5.6, 6.4, 4.6))],
}
SCOGLI = [scoglio(r, d, i, (-9, 0.10, 0.42)) for i, d in enumerate([(1.0, .95, .85), (.8, .75, .7), (1.1, .8, .55), (.85, .8, .9), (.6, .55, .45)])]
NUDI = [scoglio(r, (1, 0.8, 0.6), 20 + i) for i in range(5)]
CIOTTOLI = [scoglio(r, (0.1, 0.075, 0.045), 40 + i) for i in range(4)]
for me in CIOTTOLI:
    me.materials[0] = mat("ciottolo")


def cuscino(nome, i, g, alto):
    p = Pezzo()
    rr = random.Random(i)
    for _ in range(9):
        a, d = rr.uniform(0, 6.28), g * math.sqrt(rr.random())
        w = g * rr.uniform(0.2, 0.5)
        p.palla((math.cos(a) * d, math.sin(a) * d, 0), (w, w * rr.uniform(0.6, 1), alto * rr.uniform(0.6, 1)), nome, 9, 5, 0.6, rr.random() * 9)
    return p.maglia(f"{nome} {i}")


FORME["muschio"] = [cuscino("muschio", i, 0.12, 0.03) for i in range(4)]
FORME["lichene giallo"] = [cuscino("lichene giallo", 10 + i, 0.16, 0.004) for i in range(4)]
FORME["lichene grigio"] = [cuscino("lichene grigio", 20 + i, 0.15, 0.005) for i in range(4)]


def dai_percorsi(p):
    """Distanza in pianta dal percorso più vicino alla stessa quota, meno la metà del passaggio richiesto."""
    meglio = 99
    for nome, (principale, quota, punti) in P.PERCORSI.items():
        prof = QUOTE[nome]
        lungo = 0
        for a, b in zip(punti, punti[1:]):
            ab, ap = (b[0] - a[0], b[1] - a[1]), (p[0] - a[0], p[1] - a[1])
            l2 = ab[0] ** 2 + ab[1] ** 2
            t = min(1, max(0, (ab[0] * ap[0] + ab[1] * ap[1]) / l2))
            z = np.interp(lungo + t * math.sqrt(l2), [q[0] for q in prof], [q[1] for q in prof])
            if abs(p[2] - z) < 2.0:
                meglio = min(meglio, math.hypot(ap[0] - ab[0] * t, ap[1] - ab[1] * t) - P.MINIMO[principale] / 2)
            lungo += math.sqrt(l2)
    return meglio


QUOTE = {k: v["profilo"] for k, v in json.load(open(USCITA + "/percorsi.json")).items()}
INGOMBRO = {"festuca": 0.2, "erba alta": 0.35, "armeria": 0.18, "finocchio": 0.22, "felce": 0.22, "fuco": 0.35, "ginestrone": 0.85, "erica": 0.42,
            "pino": 0.3, "ulva a terra": 0.18, "alga rossa": 0.12, "muschio": 0.05, "lichene giallo": 0.0, "lichene grigio": 0.0}


def posa(specie, p, n=(0, 0, 1), scala=1.0, giro=None, vincolo=True):
    p = Vector(p)
    g = INGOMBRO.get(specie, 0.1) * scala
    if vincolo and dai_percorsi(p) < g:
        return None
    o = bpy.data.objects.new(specie, rnd.choice(FORME[specie]))
    n = Vector(n).normalized()
    if specie in ("muschio", "lichene giallo", "lichene grigio"):
        q = n.to_track_quat("Z", "Y")
        q = q @ __import__("mathutils").Quaternion((0, 0, 1), rnd.uniform(0, 6.28))
    else:
        su = (Vector((0, 0, 1)) * 2 + n).normalized() if n.z < 0.97 else Vector((0, 0, 1))
        q = __import__("mathutils").Quaternion((0, 0, 1), giro if giro is not None else rnd.uniform(-0.5, 0.5))
        q = Vector((0, 0, 1)).rotation_difference(su) @ q
    o.rotation_mode, o.rotation_quaternion = "QUATERNION", q
    o.location, o.scale = p, (scala,) * 3
    S.collection.objects.link(o)
    POSATE.append((specie, tuple(p), g))
    return o


def tocca(da, verso, lungo=60):
    ok, p, n, _, o, _ = S.ray_cast(DG, Vector(da), Vector(verso).normalized(), distance=lungo)
    return (p, n, o.name.split(".")[0]) if ok else None


def masso(me, p, scala, giro=0, storto=0.0):
    o = bpy.data.objects.new("masso", me)
    o.location, o.scale, o.rotation_euler = p, scala if hasattr(scala, "__len__") else (scala,) * 3, (storto, 0, giro)
    S.collection.objects.link(o)
    POSATE.append(("masso", tuple(p), max(o.scale) * 1.0))
    return o


# 1. riva: scogli raccolti in tre gruppi, mai sulla sabbia dove si cammina o si tirano le barche
MASSI = [(20.6, -2.2, 0.35, 0, 1.2), (22.3, -1.5, 0.2, 2, 0.95), (19.2, -1.3, 0.2, 4, 0.9), (21.9, -3.4, 0.1, 4, 0.8), (18.0, -1.9, 0.1, 1, 0.6),
         (1.2, -2.2, 0.3, 3, 1.3), (-0.8, -4.0, 0.1, 0, 1.5), (3.0, -1.2, 0.2, 2, 1.0), (-3.6, -5.6, -0.3, 2, 1.8), (-7.5, -3.8, -0.2, 1, 1.7), (-9.6, -1.0, -0.3, 0, 1.6),
         (41.5, 0.2, 0.5, 0, 1.6), (43.6, -1.4, 0.4, 3, 1.7), (45.6, 0.4, 0.7, 1, 2.0), (42.0, -2.4, 0.1, 4, 1.2), (47.4, -1.6, 0.3, 2, 1.8), (40.9, -1.7, 0.1, 4, 0.9),
         (5.6, -14.5, -0.1, 2, 1.6), (3.4, -15.6, -0.2, 0, 1.4), (7.4, -16.0, -0.1, 4, 1.7), (1.6, -13.6, -0.3, 1, 1.3), (-12, -13, -0.6, 2, 2.4), (-15, -11, -0.7, 0, 2.0)]
for x, y, z, k, g in MASSI:
    masso(SCOGLI[k], (x, y, z), (g, g * rnd.uniform(0.85, 1.1), g), rnd.uniform(0, 6.28))
for _ in range(420):  # ciottoli e detrito al piede della rupe e del muro
    if rnd.random() < 0.55:
        x, y = rnd.uniform(39.5, 48), 1.6 - abs(rnd.gauss(0, 1.6))
    else:
        x, y = rnd.uniform(0, 24.5), -0.15 - abs(rnd.gauss(0, 0.35))
    if dai_percorsi((x, y, 0)) > 0.2:
        g = rnd.uniform(0.5, 2.2)
        o = bpy.data.objects.new("ciottolo", rnd.choice(CIOTTOLI))
        o.location, o.scale, o.rotation_euler = (x, y, 0.01), (g, g, g), (0, 0, rnd.uniform(0, 6))
        S.collection.objects.link(o)
# banco di roccia con le pozze
for i, (x, y, a, b) in enumerate(((5.0, -12.2, 2.6, 1.5), (9.2, -13.4, 1.8, 1.1), (6.6, -10.0, 1.2, 0.9))):
    masso(NUDI[i], (x, y, -0.02), (a * 1.25, b * 1.6, 0.5), rnd.uniform(-0.3, 0.3))
    p = Pezzo()
    p.palla((0, 0, 0), (a * 0.62, b * 0.62, 0.012), "pozza", 22, 4, 0.5, i)
    o = bpy.data.objects.new("pozza", p.maglia(f"pozza{i}"))
    o.location = (x, y, 0.30)
    S.collection.objects.link(o)
bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()
for x, y, z, k, g in MASSI:  # alghe sugli scogli: corona fino alla linea di marea
    for _ in range(int(20 * g)):
        a = rnd.uniform(0, 6.28)
        q = tocca((x + math.cos(a) * g * 1.8, y + math.sin(a) * g * 1.8, rnd.uniform(0.05, 0.5)), (-math.cos(a), -math.sin(a), 0), 4)
        if q and q[2] == "masso":
            o = posa("fuco", q[0], (0, 0, 1), rnd.uniform(0.5, 0.95), rnd.uniform(0, 6.28))
            if o:
                o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((q[1] + Vector((0, 0, 0.5))).normalized())
    for _ in range(int(5 * g)):
        q = tocca((x + rnd.gauss(0, g * 0.4), y + rnd.gauss(0, g * 0.4), 6), (0, 0, -1))
        if q and q[2] == "masso" and q[0].z > 0.65:
            o = posa(rnd.choice(("lichene giallo", "lichene grigio")), q[0], q[1], rnd.uniform(0.6, 1.4))
            if o and q[0].z < 1.25:  # dentro la fascia nera non ci sono licheni chiari
                bpy.data.objects.remove(o)
                POSATE.pop()
for i, (x, y, a, b) in enumerate(((5.0, -12.2, 2.6, 1.5), (9.2, -13.4, 1.8, 1.1), (6.6, -10.0, 1.2, 0.9))):
    for k in range(34):
        t = 6.283 * k / 34 + rnd.uniform(-0.1, 0.1)
        s = rnd.choice(("alga rossa", "fuco", "ulva a terra", "alga rossa"))
        q = tocca((x + math.cos(t) * a * 0.72, y + math.sin(t) * b * 0.72, 3), (0, 0, -1))
        if q:
            posa(s, q[0], (0, 0, 1), rnd.uniform(0.6, 1.0), rnd.uniform(0, 6.28))

# 2. muro della banchina: verde e bruno sotto la marea, fascia nera negli spruzzi, licheni sul bordo asciutto
for _ in range(150):
    x = rnd.uniform(0.2, 26.2)
    a = rnd.random()
    z = rnd.uniform(0.25, 1.0)
    specie = "ascofillo" if z > 0.6 and a < 0.6 else "fuco appeso"
    o = bpy.data.objects.new(specie, rnd.choice(FORME[specie]))
    o.location, o.scale = (x, -0.02, z), (rnd.uniform(0.7, 1.05),) * 3
    S.collection.objects.link(o)
fascia = Pezzo()
for _ in range(210):
    x, z = rnd.uniform(0, 26.4), 1.0 + abs(rnd.gauss(0, 0.16))
    fascia.palla((x, -0.002, z), (rnd.uniform(0.2, 0.7), 0.006, rnd.uniform(0.05, 0.14)), "fascia nera", 9, 5, 0.6, rnd.random() * 9)
for _ in range(900):
    x, z = rnd.uniform(0, 26.4), rnd.uniform(0.05, 0.95)
    fascia.palla((x, -0.004, z), (0.05, 0.012, 0.04), "balani", 6, 4, 0.5, rnd.random() * 9)
S.collection.objects.link(bpy.data.objects.new("fascia", fascia.maglia("fascia")))
for _ in range(26):  # bocca dello scolo della loggia (x 16,5 in interni.py): solo qui l'alga verde, bagnata e sotto la fascia nera
    o = bpy.data.objects.new("ulva", rnd.choice(FORME["ulva"]))
    o.location, o.scale = (16.5 + rnd.gauss(0, 0.11), -0.02, rnd.uniform(0.2, 0.95)), (rnd.uniform(0.7, 1.2),) * 3
    S.collection.objects.link(o)
suolo = random.Random(5)
for i in range(16):  # il rivolo prosegue sulla sabbia, adagiato
    y = -0.12 - 0.075 * i
    o = bpy.data.objects.new("ulva a terra", suolo.choice(FORME["ulva a terra"]))
    o.location, o.scale = (16.5 + 0.12 * i ** 0.5 + suolo.gauss(0, 0.07), y, 0.015), (suolo.uniform(0.6, 1.0),) * 2 + (0.35,)
    o.rotation_euler = (0, 0, suolo.uniform(0, 6.28))
    S.collection.objects.link(o)
for _ in range(150):
    posa(rnd.choice(("lichene giallo", "lichene giallo", "lichene grigio")), (rnd.uniform(0.2, 26), -0.004, 3.46 - abs(rnd.gauss(0, 0.45))), (0, -1, 0), rnd.uniform(0.25, 0.7))

# 3. crepe: piede dei muri, giunte, parapetti. (x0, y0, x1, y1, quota, normale del muro, all'ombra?)
PIEDI = [(9.7, 10, 23.3, 10, B, (0, -1, 0), False), (29.1, 9.95, 39, 9.95, B, (0, -1, 0), False), (5.45, 18.05, 23.9, 18.05, T, (0, 1, 0), True), (5.45, 18.5, 5.45, 32.5, T, (1, 0, 0), False),
         (8.1, 25.55, 26.3, 25.55, T, (0, -1, 0), True), (5.1, 33.45, 26.5, 33.45, V, (0, 1, 0), True), (10, 35.95, 24, 35.95, V, (0, -1, 0), False),
         (1.5, 49.45, 26.8, 49.45, L, (0, 1, 0), True), (11, 54.95, 25, 54.95, L, (0, -1, 0), False), (0.1, 9.45, 9.4, 9.45, B, (0, -1, 0), False),
         (29.45, 23.2, 29.45, 25.3, T, (-1, 0, 0), True), (27.05, 25.6, 27.05, 30, None, (1, 0, 0), True), (29.45, 25.6, 29.45, 30, None, (-1, 0, 0), True),
         (27.05, 31.8, 27.05, 33, None, (1, 0, 0), True), (29.45, 31.8, 29.45, 36.5, None, (-1, 0, 0), True), (24.05, 11, 24.05, 22.9, None, (1, 0, 0), True)]
for x0, y0, x1, y1, z, n, ombra in PIEDI:
    lung = math.hypot(x1 - x0, y1 - y0)
    for _ in range(int(lung * 5)):
        t = rnd.random()
        x, y = x0 + (x1 - x0) * t + n[0] * 0.04, y0 + (y1 - y0) * t + n[1] * 0.04
        if noise.noise(Vector((x * 0.9, y * 0.9, 5))) < 0.02:  # a ciuffi, non in fila
            continue
        zz = z
        if z is None:
            q = tocca((x + n[0] * 0.06, y, 24 if y > 24 else 6.6 if y < 16 else 10.6), (0, 0, -1), 25)
            if not q or q[2] not in P.SCALE and "erottolo" not in q[2]:
                continue
            zz = q[0].z
        s = rnd.choice(("muschio", "muschio", "muschio", "felce", "festuca") if ombra else ("festuca", "festuca", "armeria", "finocchio", "muschio"))
        posa(s, (x, y, zz), (0, 0, 1) if s != "muschio" else (n[0] * 0.5, n[1] * 0.5, 1), rnd.uniform(0.35, 0.75) if s != "muschio" else rnd.uniform(0.6, 1.6))
for x0, x1, y, z in ((5, 24, 17.6, T + 0.35), (5, 27, 33, V + 0.3), (1, 27, 49, L + 0.3)):  # facce al mare dei muri alti
    for _ in range(int((x1 - x0) * 1.6)):
        h = rnd.uniform(0.3, 5.5 if y > 20 else 1.0)
        q = tocca((rnd.uniform(x0, x1), y - 4, z - h), (0, 1, 0), 6)
        if q and q[2] in ("Terrazza delle reti", "Piano della veleria", "Piano della locanda", "parapetto"):
            posa(rnd.choice(("lichene giallo", "lichene grigio", "armeria", "finocchio", "festuca", "felce")), q[0], q[1], rnd.uniform(0.5, 1.1), 0)
for _ in range(120):  # torre e sperone: licheni verso il mare
    a, h = rnd.uniform(3.4, 6.0), rnd.uniform(2.0, 10.5)
    q = tocca((P.TORRE[0] + 7 * math.cos(a), P.TORRE[1] + 7 * math.sin(a), h), (-math.cos(a), -math.sin(a), 0), 8)
    if q and q[2] in ("torre", "sperone"):
        posa("lichene giallo" if rnd.random() < 0.55 else "lichene grigio", q[0], q[1], rnd.uniform(0.4, 1.0))

# 4. rupe: erba e fiori sulle cenge, felci nelle fratture in ombra, arbusti in alto
def sulla_rupe(quanti, x, y, z, scelte, pend, scala=(0.7, 1.2), vicino=None):
    fatti = 0
    for _ in range(quanti * 12):
        if fatti >= quanti:
            break
        px, py = rnd.uniform(*x), rnd.uniform(*y)
        q = tocca((px, py, 60), (0, 0, -1), 70)
        if not q or q[2] not in ("rupe est bassa", "rupe est media", "rupe est alta", "rupe dietro", "arco") or not z[0] < q[0].z < z[1] or not pend[0] < q[1].z <= pend[1]:
            continue
        if noise.noise(q[0] * 0.23) < -0.05:  # a gruppi, con roccia nuda in mezzo
            continue
        fatti += posa(rnd.choice(scelte), q[0], q[1], rnd.uniform(*scala)) is not None
    return fatti


def in_parete(quanti, da, verso, lato, x, z, scelte, scala=(0.7, 1.2)):
    for _ in range(quanti):
        a, h = rnd.uniform(*x), rnd.uniform(*z)
        q = tocca(tuple(Vector(da) + Vector(lato) * a + Vector((0, 0, h))), verso, 12)
        if q and q[2].startswith("rupe") and noise.noise(q[0] * 0.3) > -0.1:
            s = rnd.choice(scelte)
            if s in ("ginestrone", "erica", "erba alta"):  # gli arbusti vogliono terra: solo sulla cengia sopra il punto toccato
                q = tocca(q[0] + Vector((0, 0.25, 1.2)), (0, 0, -1), 2.5) or q
                if q[1].z < 0.4:
                    continue
            posa(s, q[0] - Vector((0, 0, 0.03)), q[1], rnd.uniform(*scala))


EST = ("festuca",) * 6 + ("armeria",) * 3 + ("erba alta",) * 2 + ("finocchio",)
sulla_rupe(900, (30, 40), (18, 52), (8, 19.6), EST + ("erica",) * 3 + ("ginestrone",), (0.6, 1))
sulla_rupe(420, (40, 58), (2, 18), (6, 13.6), EST + ("erica",) * 2 + ("ginestrone",) * 2, (0.6, 1))
sulla_rupe(260, (40, 60), (18, 52), (8, 19.6), ("ginestrone", "erica", "erba alta", "festuca"), (0.6, 1), (0.8, 1.3))
sulla_rupe(260, (2, 58), (56, 76), (24, 34.5), ("ginestrone", "ginestrone", "erica", "erba alta"), (0.5, 1), (0.9, 1.4))
sulla_rupe(1000, (-33, -9), (42, 64), (20, 25), ("festuca",) * 7 + ("armeria",) * 2 + ("erica", "erba alta", "erba alta"), (0.75, 1), (0.8, 1.4))
in_parete(170, (30, 14.5, 0), (0, 1, 0), (1, 0, 0), (0.3, 10), (11, 19), EST)
in_parete(260, (38, -4, 0), (0, 1, 0), (1, 0, 0), (2, 18), (2.0, 12.6), EST + ("felce", "finocchio", "finocchio"))
in_parete(480, (27, 52, 0), (0, 1, 0), (1, 0, 0), (0, 25), (24, 34), EST + ("erica", "ginestrone"))
for px, py, h, k in ((-20, 56, 0, 0), (-24, 53, 0, 1), (-17, 58, 0, 2), (-27, 57, 0, 3)):
    q = tocca((px, py, 60), (0, 0, -1), 70)
    o = posa("pino", q[0] - Vector((0, 0, 0.15)), (0, 0, 1), 1.0, rnd.uniform(-0.25, 0.25))
    if o:
        o.data = FORME["pino"][k]
bpy.context.view_layer.update()


# muri della scala fra le case e la veleria: pietra al sole da una parte, in ombra dall'altra
for _ in range(150):
    y, ovest = rnd.uniform(25.5, 41), rnd.random() < 0.5
    terra = tocca((28.25, y, T + 9), (0, 0, -1), 12)
    q = terra and tocca((28.25, y, terra[0].z + rnd.uniform(0.15, 2.3)), (-1, 0, 0) if ovest else (1, 0, 0), 4)
    if q:
        scelte = ("muschio", "muschio", "felce", "lichene grigio") if ovest else ("lichene giallo", "lichene grigio", "lichene grigio", "finocchio", "armeria")
        posa(rnd.choice(scelte), q[0], q[1], rnd.uniform(0.6, 1.0))


def wren(x, y, z, giro):
    if "SENZA" in os.environ:  # guide per le tavole: senza manichino
        return None
    p = Pezzo()
    for c, g in (((0, 0, 1.68), (0.085, 0.10, 0.12)), ((0, 0, 1.28), (0.20, 0.12, 0.27)), ((0, 0, 0.98), (0.16, 0.11, 0.16)),
                 ((0.09, 0, 0.48), (0.075, 0.08, 0.48)), ((-0.09, 0, 0.48), (0.075, 0.08, 0.48)), ((0.25, 0, 1.12), (0.05, 0.055, 0.33)), ((-0.25, 0, 1.12), (0.05, 0.055, 0.33)),
                 ((0.09, -0.05, 0.04), (0.05, 0.13, 0.04)), ((-0.09, -0.05, 0.04), (0.05, 0.13, 0.04))):
        p.palla(c, g, "tronco", 14, 10)
    me = p.maglia("Wren")
    me.materials[0] = bpy.data.materials["wren"]
    o = bpy.data.objects.new("Wren", me)
    o.location, o.rotation_euler = (x, y, z), (0, 0, giro)
    S.collection.objects.link(o)
    return o


if MODO == "controllo":
    male = [(s, [round(v, 1) for v in p]) for s, p, g in POSATE if dai_percorsi(p) < g - 1e-6]
    conta = {}
    for s, _, _ in POSATE:
        conta[s] = conta.get(s, 0) + 1
    print("posate:", conta, "\ndentro un passaggio:", len(male), male[:12])
    sys.exit()

print("SCENA", round(__import__("time").time() - T0, 1), flush=True)
# ---- immagini ----
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 4 if MODO == "video" else 24, True
S.cycles.denoising_quality, S.cycles.denoising_input_passes = ("FAST", "RGB") if MODO == "video" else ("HIGH", "RGB_ALBEDO_NORMAL")
S.cycles.max_bounces, S.cycles.diffuse_bounces = 3, 2
S.render.use_persistent_data = True
S.cycles.use_adaptive_sampling = True
S.cycles.use_auto_tile = False
if "PROVA" in os.environ:
    S.cycles.samples = 6
S.render.resolution_x, S.render.resolution_y = (960, 540) if MODO == "video" or "PROVA" in os.environ else (1600, 900)
S.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("cielo")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.72, 0.80, 0.9, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.65
S.world = w
sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
sole.data.energy, sole.data.angle = 3.0, 0.02
sole.rotation_euler = (math.radians(44), 0, math.radians(-38))
S.collection.objects.link(sole)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
S.collection.objects.link(cam)
S.camera = cam

# da, verso, lente: inizio e fine del movimento
SCENE = {
    "marea": ((24.6, -7.6, 1.75), (18.6, -0.4, 0.75), (15.2, -5.6, 1.7), (9.5, -0.4, 1.1), 26),
    "banchina": ((28.1, 23.4, T + 1.9), (28.3, 31.0, T + 2.6), (28.2, 27.6, T + 2.9), (28.4, 37.0, T + 4.6), 24),
    "rupe": ((28.6, 53.4, L + 1.9), (39.0, 57.6, L + 2.6), (31.0, 53.6, L + 1.9), (42.0, 57.4, L + 2.3), 24),
    "promontorio": ((-14.6, 48.0, L + 1.9), (-22, 55.5, L + 1.9), (-16.6, 46.9, L + 1.9), (-27, 53, L + 1.7), 24),
    "insieme": ((22.0, -46, 27), (17, 20, 9), (-8, -44, 25), (10, 24, 10), 27),
}


def punta(nome, t):
    a, va, b, vb, lente = SCENE[nome]
    t = t * t * (3 - 2 * t)
    da, verso = Vector(a).lerp(Vector(b), t), Vector(va).lerp(Vector(vb), t)
    cam.location, cam.rotation_euler, cam.data.lens = da, (verso - da).to_track_quat("-Z", "Y").to_euler(), lente


def vento(s):
    """Raffiche lente che passano da ponente, più il tremito di ogni stelo."""
    for nome, (v, cede, fase) in VENTO.items():
        me = bpy.data.meshes.get(nome)
        if me is None or not me.get("vento"):
            continue
        k = 0.35 * (hash_(nome) % 7)
        raff = 0.55 + 0.45 * math.sin(0.9 * s + k)
        q = v.copy()
        q[:, 0] += cede * (raff + 0.35 * np.sin(4.2 * s + fase * 2 + k))
        q[:, 1] += cede * 0.3 * np.sin(3.1 * s + fase * 3 + k)
        q[:, 2] -= cede * 0.25 * raff
        me.vertices.foreach_set("co", q.ravel())
        me.update()


def hash_(s):
    return sum(ord(c) * (i + 1) for i, c in enumerate(s))


def scatta(file):
    S.render.image_settings.file_format = "JPEG"
    S.render.image_settings.quality = 93
    S.render.filepath = file
    t0 = __import__("time").time()
    bpy.ops.render.render(write_still=True)
    print("SCATTO", file, round(__import__("time").time() - t0, 1), flush=True)


if MODO == "foto":
    wren(17.3, -3.4, 0, 2.4), wren(15.4, 23.9, T, 1.2), wren(37.0, 54.4, L, 1.4), wren(-21.5, 51.5, L, 2.2)
    vento(1.0)
    for nome in ([sys.argv[3]] if len(sys.argv) > 3 else SCENE):
        for t in ([float(sys.argv[4])] if len(sys.argv) > 4 else (0.0, 1.0)):
            punta(nome, t)
            scatta(f"{USCITA}/{nome}_{int(t * 10):02d}.jpg")
elif MODO == "video":
    nome, secondi = sys.argv[3], float(sys.argv[4])
    wren(17.3, -3.4, 0, 2.4), wren(15.4, 23.9, T, 1.2), wren(37.0, 54.4, L, 1.4), wren(-21.5, 51.5, L, 2.2)
    n = int(secondi * FPS)
    os.makedirs(f"{USCITA}/{nome}", exist_ok=True)
    for i in range(n):
        f = f"{USCITA}/{nome}/{i:04d}.jpg"
        if os.path.exists(f):
            continue
        punta(nome, i / (n - 1))
        vento(i / FPS)
        scatta(f)
elif MODO == "specie":
    for o in list(S.objects):
        if o.type == "MESH":
            o.hide_render = True
    riga = [("fuco", 0), ("ulva a terra", 0), ("alga rossa", 0), ("lichene giallo", 0), ("lichene grigio", 0), ("muschio", 0), ("armeria", 0), ("finocchio", 0), ("felce", 0),
            ("festuca", 0), ("erba alta", 0), ("erica", 0), ("ginestrone", 0)]
    x = 200.0
    for s, k in riga:
        me = FORME[s][k]
        xs = [v.co.x for v in me.vertices]
        x += -min(xs) + 0.10
        o = bpy.data.objects.new("mostra", me)
        o.location = (x, 200, 0)
        S.collection.objects.link(o)
        print("SPECIE", s, round(x - 200, 2), "largo", round(max(xs) - min(xs), 2), "alto", round(max(v.co.z for v in me.vertices), 2))
        x += max(xs)
    wren(x + 0.6, 200, 0, 0)
    p = Pezzo()
    p.aggiungi([(190, 190, 0), (225, 190, 0), (225, 215, 0), (190, 215, 0)], [(0, 1, 2, 3)], "ciottolo")
    S.collection.objects.link(bpy.data.objects.new("piano", p.maglia("piano")))
    c = (200 + x + 0.9) / 2
    cam.data.type, cam.data.ortho_scale = "ORTHO", x + 1.3 - 200
    cam.location, cam.rotation_euler = (c, 180, 6.2), (math.radians(75), 0, 0)
    S.render.resolution_x, S.render.resolution_y = 2400, 720
    scatta(f"{USCITA}/specie.jpg")
