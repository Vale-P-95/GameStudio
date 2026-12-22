"""Attrezzi del leprecauno calzolaio per il banco di Stillmere: martello, scarpa sulla forma di ferro, pedana, attrezzi sparsi. Zero crediti.

Ogni pezzo è un oggetto del GLB con lo stesso materiale cotto (colore, ORM e normali 4K in un solo atlante). Misure in metri nello spazio del
leprecauno (fronte = -Y), le stesse di `tools/creature_pipeline/clip_piccolo_popolo.py`: la bocca del martello cade su BATTE, il piano è a z 0,325.
Forma del martello e della scarpa dalla tavola `assets/art/concept/creatures/leprecauno/leprecauno_tavola_multivista.jpg`.

Uso: blender -b --python-exit-code 1 --python cobbler_kit.py -- <uscita.glb> [lato_texture=4096]
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

arg = sys.argv[sys.argv.index("--") + 1 :]
LATO = int(arg[1]) if len(arg) > 1 else 4096
BATTE, PIANO, BOCCA = Vector((-0.012, -0.285, 0.412)), 0.325, Vector((0, -0.115, -0.030))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


# --- materiali procedurali, poi cotti ---
def lin(h):
    c = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1)


def materiale(nome, scuro, chiaro, spigolo, ruvido=0.7, metallo=0.0, scala=40, allunga=(1, 1, 1), rilievo=0.25, vene=0.0, consumo=0.8):
    """Colore dipinto a macchie, spigoli consumati, ombra negli incavi: tutto nel colore, come sulle creature."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt, N = m.node_tree, m.node_tree.nodes
    L = nt.links.new

    def nodo(tipo, **k):
        n = N.new(tipo)
        for a, v in k.items():
            setattr(n, a, v)
        return n

    def mate(op, a, b=0.0, limita=True):
        n = nodo("ShaderNodeMath", operation=op, use_clamp=limita)
        for i, v in enumerate((a, b)):
            if hasattr(v, "node"):
                L(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def mescola(f, a, b, modo="MIX"):
        n = nodo("ShaderNodeMix", data_type="RGBA", blend_type=modo)
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, "node"):
                L(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[2]

    tc = nodo("ShaderNodeTexCoord").outputs["Object"]
    mp = nodo("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = allunga
    L(tc, mp.inputs[0])

    def rumore(s, dett=6, dist=0.0):
        n = nodo("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = s, dett, dist
        L(mp.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    a, b, fine = rumore(scala, 5, 0.6), rumore(scala * 0.28, 3, 0.3), rumore(scala * 7, 8)
    macchia = mate("MULTIPLY_ADD", a, 2.6)
    macchia.node.inputs[2].default_value = -0.8
    col = mescola(macchia, lin(scuro), lin(chiaro))
    alto = fine
    if vene:
        w = nodo("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
        for k, v in (("Scale", vene), ("Distortion", 5.0), ("Detail", 4.0), ("Detail Scale", 1.4)):
            w.inputs[k].default_value = v
        L(mp.outputs[0], w.inputs["Vector"])
        v = mate("POWER", w.outputs[1], 2.5)
        col = mescola(mate("MULTIPLY", v, 0.55), col, lin(scuro))
        alto = mate("SUBTRACT", fine, mate("MULTIPLY", v, 0.7), False)
    col = mescola(mate("MULTIPLY", mate("SUBTRACT", b, 0.42), 1.6), col, mescola(0.5, lin(scuro), (0.012, 0.008, 0.005, 1)))
    ao = nodo("ShaderNodeAmbientOcclusion", samples=16)
    ao.inputs["Distance"].default_value = 0.022
    bev = nodo("ShaderNodeBevel", samples=8)
    bev.inputs["Radius"].default_value = 0.0022
    geo = nodo("ShaderNodeNewGeometry")
    dot = nodo("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    L(bev.outputs[0], dot.inputs[0])
    L(geo.outputs["Normal"], dot.inputs[1])
    bordo = mate("MULTIPLY", mate("SUBTRACT", 1.0, dot.outputs["Value"]), 9.0)
    bordo = mate("MULTIPLY", mate("MULTIPLY", bordo, mate("POWER", ao.outputs[1], 2.0)), mate("MULTIPLY", mate("ADD", a, 0.35), consumo))
    col = mescola(bordo, col, lin(spigolo))
    col = mescola(mate("MULTIPLY", mate("SUBTRACT", 1.0, mate("POWER", ao.outputs[1], 1.4)), 0.85), col, (0.018, 0.010, 0.006, 1))
    ruv = mate("ADD", mate("MULTIPLY", mate("SUBTRACT", fine, 0.5, False), 0.35, False), mate("SUBTRACT", ruvido, mate("MULTIPLY", bordo, 0.18), False))
    bump = nodo("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = rilievo, 0.0012
    L(alto, bump.inputs["Height"])
    L(bev.outputs[0], bump.inputs["Normal"])
    comb = nodo("ShaderNodeCombineColor")
    L(ao.outputs[1], comb.inputs[0])
    L(ruv, comb.inputs[1])
    comb.inputs[2].default_value = metallo
    m["passi"] = [col.node.name, comb.name, bump.name]
    return m


ACCIAIO = materiale("acciaio", "#5A6066", "#8E969B", "#D5DADB", 0.42, 0.85, 60, rilievo=0.18, consumo=1.0)
FERRO = materiale("ferro", "#33302F", "#55504C", "#8C8883", 0.62, 0.7, 55, rilievo=0.5, consumo=0.8)
OTTONE = materiale("ottone", "#A87424", "#DDAE48", "#FBE39A", 0.36, 0.85, 80, rilievo=0.1, consumo=1.0)
FRASSINO = materiale("frassino", "#8A5A32", "#BE8A52", "#E2B77C", 0.55, 0, 30, (6, 1, 6), 0.35, 9, 0.6)
ASSE = materiale("asse", "#5E3D28", "#8B5E3C", "#B98A5C", 0.8, 0, 16, (1, 7, 7), 0.6, 5, 0.9)
SUOLA = materiale("suola", "#B07A46", "#D9A66A", "#EDC894", 0.68, 0, 45, rilievo=0.35, consumo=0.5)
TOMAIA = materiale("tomaia", "#4A2115", "#7C3B22", "#B4693F", 0.45, 0, 38, rilievo=0.45, consumo=0.7)
CUOIO = materiale("cuoio", "#3A2016", "#5C3524", "#8D5B3C", 0.6, 0, 50, rilievo=0.45, consumo=0.8)
REFE = materiale("refe", "#C9B78E", "#EFE3C2", "#FFF6DC", 0.9, 0, 120, rilievo=0.5, consumo=0.3)
ROSSO = materiale("panno", "#7A1F18", "#A83428", "#CC5A42", 0.92, 0, 90, rilievo=0.6, consumo=0.5)
CERA = materiale("cera", "#B98B3A", "#E3BC66", "#F6DFA0", 0.4, 0, 60, rilievo=0.2, consumo=0.5)


# --- forme ---
def mesh(nome, V, F, mat, bevel=0.0, seg=2, sub=0, liscio=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in V], [], F)
    me.materials.append(mat)
    o = bpy.data.objects.new(nome, me)
    sc.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit, b.harden_normals = bevel, seg, "ANGLE", math.radians(35), True
    if sub:
        s = o.modifiers.new("s", "SUBSURF")
        s.levels = s.render_levels = sub
    for p in me.polygons:
        p.use_smooth = liscio
    return o


def anelli(nome, sez, mat, chiudi=True, **k):
    """Corpo per sezioni: ogni voce è una lista di punti, tutte lunghe uguali."""
    n = len(sez[0])
    V = [p for s in sez for p in s]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(sez) - 1) for i in range(n)]
    if chiudi:
        F += [tuple(range(n))[::-1], tuple((len(sez) - 1) * n + i for i in range(n))]
    return mesh(nome, V, F, mat, **k)


def tornio(nome, profilo, mat, M=Matrix(), n=28, **k):
    sez = [[M @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in profilo]
    return anelli(nome, sez, mat, **k)


def tubo(nome, punti, r, mat, n=8, chiuso=False, sub=0):
    P = [Vector(p) for p in punti]
    sez, su = [], Vector((0.31, 0.22, 0.92)).normalized()
    for i, p in enumerate(P):
        t = (P[(i + 1) % len(P)] - P[i - 1]) if chiuso else (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        t.normalize()
        a = t.cross(su).normalized()
        b = t.cross(a)
        q = r if isinstance(r, float) else r[i]
        sez.append([p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * q for k in range(n)])
    if chiuso:
        sez.append(sez[0])
    return anelli(nome, sez, mat, chiudi=not chiuso, sub=sub)


def blocco(nome, x0, x1, y0, y1, z0, z1, mat, M=Matrix(), bevel=0.004, storto=0.0):
    V = [M @ Vector((x + random.uniform(-storto, storto), y + random.uniform(-storto, storto), z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return mesh(nome, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, bevel, 3)


def unisci(nome, pezzi, perno):
    """Applica i modificatori, unisce e sposta l'origine sul perno."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in pezzi:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
        o.data = me
    bpy.ops.object.select_all(action="DESELECT")
    for o in pezzi:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pezzi[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = nome
    o.data.transform(Matrix.Translation(-Vector(perno)))
    o.location = perno
    return o


# --- martello: origine nell'impugnatura, manico verso -Y, bocca verso il basso ---
def martello():
    P, y = [], BOCCA.y
    # manico: ovale, rigonfio in fondo, strozzato prima della testa
    prof = [(0.062, 0.0062, 0.0080), (0.059, 0.0082, 0.0104), (0.045, 0.0084, 0.0106), (0.020, 0.0072, 0.0092), (-0.010, 0.0070, 0.0090), (-0.045, 0.0058, 0.0074), (-0.080, 0.0050, 0.0064), (-0.100, 0.0054, 0.0068), (-0.128, 0.0056, 0.0070), (-0.1295, 0.0044, 0.0058)]
    P.append(anelli("manico", [[Vector((a * math.cos(t), yy, b * math.sin(t) + 0.0012 * math.sin(yy * 26))) for t in np.linspace(0, 2 * math.pi, 24, False)] for yy, a, b in prof], FRASSINO, sub=1))
    P.append(blocco("cuneo", -0.0011, 0.0011, y - 0.0155, y - 0.0132, -0.005, 0.005, FERRO, bevel=0.0004))
    # testa: bocca tonda bombata, collo, occhio squadrato, penna a taglio
    def quadro(z, ax, ay, tondo, dy=0.0):
        """Sezione tra cerchio (tondo 1) e quadrato (0)."""
        p = []
        for t in np.linspace(0, 2 * math.pi, 32, False):
            c, s = math.cos(t), math.sin(t)
            k = (abs(c) ** (2 / (2 + 6 * (1 - tondo))) * math.copysign(1, c), abs(s) ** (2 / (2 + 6 * (1 - tondo))) * math.copysign(1, s))
            p.append(Vector((k[0] * ax, y + dy + k[1] * ay, z)))
        return p
    z = BOCCA.z
    sez = [quadro(z, 0.0030, 0.0030, 1), quadro(z + 0.0004, 0.0105, 0.0105, 1), quadro(z + 0.0022, 0.0136, 0.0136, 1), quadro(z + 0.0060, 0.0138, 0.0138, 1), quadro(z + 0.0085, 0.0112, 0.0112, 1), quadro(z + 0.0150, 0.0086, 0.0090, 0.9),
           quadro(z + 0.0200, 0.0112, 0.0128, 0.25), quadro(z + 0.0230, 0.0118, 0.0138, 0.05), quadro(z + 0.0375, 0.0118, 0.0138, 0.05), quadro(z + 0.0405, 0.0108, 0.0126, 0.15), quadro(z + 0.0540, 0.0098, 0.0072, 0.1, 0.001), quadro(z + 0.0680, 0.0106, 0.0030, 0.1, 0.004), quadro(z + 0.0695, 0.0098, 0.0014, 0.2, 0.0045)]  # fmt: skip
    P.append(anelli("testa", sez, ACCIAIO, bevel=0.0006))
    # refe avvolto dove tiene la mano
    for i in range(9):
        yy = 0.030 - i * 0.0031
        P.append(tubo("giro", [(0.0083 * math.cos(t), yy - 0.0031 * t / (2 * math.pi), 0.0103 * math.sin(t) + 0.0012 * math.sin(yy * 26)) for t in np.linspace(0, 2 * math.pi, 25)], 0.0015, CUOIO, 6))
    return unisci("Hammer", P, (0, 0, 0))


# --- scarpa capovolta sulla forma di ferro ---
def pianta(u):
    """Contorno della suola: u da 0 a 1 lungo il bordo. x di traverso, y dal tacco (0) alla punta (1)."""
    P = np.array([(0, 0.0), (0.20, 0.015), (0.31, 0.10), (0.30, 0.24), (0.245, 0.42), (0.30, 0.60), (0.375, 0.73), (0.33, 0.88), (0.17, 0.985), (-0.03, 1.0), (-0.22, 0.93), (-0.345, 0.79), (-0.36, 0.66), (-0.27, 0.47), (-0.255, 0.28), (-0.30, 0.12), (-0.19, 0.015)])
    k = u * len(P)
    i, f = int(k) % len(P), k % 1
    a, b, c, d = (P[(i + j) % len(P)] for j in (-1, 0, 1, 2))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f**3)


def scarpa():
    LUNGA, N = 0.150, 64
    gira = Matrix.Rotation(math.radians(-14), 4, "Z")
    # la suola è in alto (z = BATTE.z), il tacco verso il calzolaio, la punta verso chi guarda
    base = Matrix.Translation((BATTE.x, BATTE.y, 0)) @ gira @ Matrix.Translation((0, 0.58 * LUNGA, 0))
    U = [pianta(i / N) for i in range(N)]
    c = np.mean(U, 0)

    def bordo(s, z, y0=0.0, imbarca=1.0):
        """Contorno ristretto di s metri alla quota z sotto la suola; la punta si alza un poco (capovolta: scende)."""
        q = []
        for u in U:
            d = (c - u) * [1, 1]
            d = d / np.linalg.norm(d)
            p = u * [LUNGA * 0.88, LUNGA] + d * s
            su = 0.010 * max(0, (p[1] / LUNGA - 0.62) / 0.38) ** 2 * imbarca
            q.append(base @ Vector((p[0], -p[1] + y0, BATTE.z - z - su)))
        return q

    P = [anelli("suola", [bordo(0.012, 0.0), bordo(0.0016, 0.0002), bordo(0, 0.0012), bordo(0, 0.0042), bordo(0.0012, 0.0050)], SUOLA)]
    P.append(anelli("guardolo", [bordo(0.0014, 0.0048), bordo(-0.0012, 0.0052), bordo(-0.0012, 0.0076), bordo(0.0016, 0.0082)], CUOIO))
    # tacco: tre strati di cuoio e una lunetta di ferro
    orlo = [u for u in np.roll(U, N // 2, 0) if u[1] <= 0.27]         # solo la parte del tacco, chiusa da un taglio dritto
    orlo = [np.array([orlo[0][0], 0.27]), *orlo, np.array([orlo[-1][0], 0.27])]
    orlo += [orlo[-1] + (orlo[0] - orlo[-1]) * k for k in (0.2, 0.4, 0.6, 0.8)]
    mezzo = np.array([0.0, 0.14])

    def tacco(s, z):
        q = []
        for u in orlo:
            d = (mezzo - u) / np.linalg.norm(mezzo - u) * s
            q.append(base @ Vector((u[0] * LUNGA * 0.88 + d[0], -u[1] * LUNGA - d[1], BATTE.z + z)))
        return q

    for i, (a, b) in enumerate(((0.0, 0.0050), (0.0053, 0.0100), (0.0103, 0.0150))):
        P.append(anelli("tacco", [tacco(0.0008 + 0.0005 * i, a), tacco(0.0004 * i, a + 0.0006), tacco(0.0004 * i, b - 0.0006), tacco(0.0008 + 0.0005 * i, b)], (SUOLA, CUOIO, SUOLA)[i]))
    for t in np.linspace(-1.15, 1.15, 7):
        p = base @ Vector((0.0145 * math.sin(t * 1.25), -(0.15 * LUNGA - 0.0135 * math.cos(t * 1.25)), BATTE.z + 0.0150))
        P.append(tornio("chiodo", [(0.0004, 0.0009), (0.0014, 0.0006), (0.0017, -0.0002)], OTTONE, Matrix.Translation(p), 10))
    # tomaia: dalla suola scende, stretta al collo del piede, aperta sul fondo dove entra la forma
    def tomaia(k, z):
        q = []
        for u in U:
            yy = u[1]
            alt = 0.030 + 0.026 * max(0, min(1, (0.62 - yy) / 0.42)) - 0.012 * max(0, (yy - 0.7) / 0.3)       # la punta è bassa, il collo alto
            largo = 1.0 - (0.10 + 0.16 * (yy > 0.5) * (yy - 0.5) * 2) * k**2.2
            gonfia = 0.10 * math.sin(math.pi * min(k * 1.25, 1)) * (0.5 + yy * 0.5)
            x = u[0] * (largo + gonfia) * LUNGA * 0.86
            y2 = (yy - 0.30) * (1 - (0.60 * max(0, yy - 0.30) / 0.7 + 0.05) * k**2.4 * 1.05) + 0.30
            su = 0.010 * max(0, (y2 - 0.62) / 0.38) ** 2
            q.append(base @ Vector((x, -y2 * LUNGA, BATTE.z - 0.0072 - su - alt * k)))
        return q
    ks = [0, 0.05, 0.14, 0.28, 0.44, 0.60, 0.75, 0.88, 1.0]
    P.append(anelli("tomaia", [tomaia(k, 0) for k in ks] + [[p + Vector((0, 0, 0.004)) for p in [ce + (p - ce) * 0.86 for p in tomaia(1.0, 0) for ce in [sum(tomaia(1.0, 0), Vector()) / N]]]], TOMAIA, chiudi=True))
    # cuciture del guardolo e bullette di ottone sulla suola
    for i in range(0, 96):
        u = pianta(i / 96)
        d = c - u
        d = d / np.linalg.norm(d)
        q = [np.array(u * [LUNGA * 0.88, LUNGA] + d * 0.0044 + np.array([-d[1], d[0]]) * s) for s in (-0.0013, 0.0013)]
        if u[1] < 0.29:
            continue
        pts = [base @ Vector((p[0], -p[1], BATTE.z + 0.0002 - 0.010 * max(0, (p[1] / LUNGA - 0.62) / 0.38) ** 2)) for p in q]
        P.append(tubo("punto", [pts[0], (pts[0] + pts[1]) / 2 + Vector((0, 0, 0.0004)), pts[1]], 0.00055, REFE, 5))
    for x, yv in [(-0.20, 0.62), (-0.07, 0.60), (0.07, 0.60), (0.20, 0.63), (-0.17, 0.72), (0.16, 0.73), (-0.10, 0.82), (0.05, 0.83), (-0.13, 0.36), (0.0, 0.35), (0.12, 0.36)]:
        su = 0.010 * max(0, (yv - 0.62) / 0.38) ** 2
        p = base @ Vector((x * LUNGA * 0.88, -yv * LUNGA, BATTE.z - su))
        P.append(tornio("bulletta", [(0.0004, 0.0011), (0.0015, 0.0008), (0.0021, -0.0002)], OTTONE, Matrix.Translation(p), 12))
    # l'ultima bulletta è ancora mezza fuori: è quella che batte
    P.append(tornio("bulletta", [(0.0004, 0.0004), (0.0019, 0.0001), (0.0021, -0.0006), (0.0007, -0.0012), (0.0006, -0.004)], OTTONE, Matrix.Translation(BATTE), 12))
    # forma di ferro: gambo, collare e base a tre razze
    f = base @ Vector((0, -0.36 * LUNGA, 0))
    q = PIANO
    P.append(tornio("gambo", [(0.030, 0.0), (0.030, 0.0035), (0.0245, 0.0060), (0.0130, 0.0085), (0.0098, 0.0140), (0.0092, 0.030), (0.0120, 0.0345), (0.0120, 0.038), (0.0095, 0.041), (0.010, 0.060)], FERRO, Matrix.Translation((f.x, f.y, q)), 32))
    for a in (20, 140, 260):
        r = math.radians(a)
        P.append(tornio("bullone", [(0.0042, 0.0), (0.0042, 0.0022), (0.0030, 0.0032), (0.0006, 0.0034)], OTTONE, Matrix.Translation((f.x + 0.0235 * math.cos(r), f.y + 0.0235 * math.sin(r), q + 0.0048)), 8))
    return unisci("Shoe", P, (BATTE.x, BATTE.y, PIANO))


# --- pedana su cui sta in piedi: tre assi su due travetti, chiodi di ferro ---
def pedana():
    P, H = [], 0.137
    for i, (y0, y1) in enumerate(((-0.165, -0.052), (-0.048, 0.062), (0.066, 0.176))):
        s = random.uniform(-0.008, 0.008)
        P.append(blocco("asse", -0.235 + s, 0.235 + s * 0.6, y0, y1, -0.026, 0.0, ASSE, bevel=0.004, storto=0.0025))
        for x in (-0.175, 0.175):
            for y in (y0 + 0.028, y1 - 0.028):
                P.append(tornio("chiodo", [(0.0006, 0.0014), (0.0036, 0.0010), (0.0048, -0.0004)], FERRO, Matrix.Translation((x + random.uniform(-0.004, 0.004), y, 0.0)), 9))
    for x in (-0.175, 0.175):
        P.append(blocco("travetto", x - 0.024, x + 0.024, -0.150, 0.160, -H, -0.027, ASSE, bevel=0.005, storto=0.002))
    P.append(blocco("traversa", -0.150, 0.150, 0.000, 0.026, -0.098, -0.056, ASSE, bevel=0.004, storto=0.0015))
    return unisci("Step", P, (0, 0, 0))


# --- attrezzi sul banco: ciotola di bullette, rocchetto di refe, lesina, cera, ritagli, una moneta ---
def attrezzi():
    P, q = [], PIANO
    C = Matrix.Translation((0.200, -0.365, q))
    P.append(tornio("ciotola", [(0.020, 0.0), (0.021, 0.003), (0.034, 0.012), (0.040, 0.021), (0.0405, 0.0235), (0.0375, 0.0225), (0.031, 0.013), (0.018, 0.0065), (0.001, 0.006)], OTTONE, C, 40))
    for _ in range(60):
        r, a = 0.026 * math.sqrt(random.random()), random.uniform(0, 6.28)
        M = C @ Matrix.Translation((r * math.cos(a), r * math.sin(a), 0.0115 + 0.006 * random.random() + 7 * r * r)) @ Matrix.Rotation(random.uniform(0, 3.1), 4, Vector((random.random() - 0.5, random.random() - 0.5, 0.1)).normalized())
        P.append(tornio("bulletta", [(0.0004, 0.0008), (0.0020, 0.0004), (0.0022, -0.0002), (0.0006, -0.0008), (0.0002, -0.0085)], random.choice((OTTONE, ACCIAIO)), M, 8))
    R = Matrix.Translation((0.135, -0.425, q))
    P.append(tornio("rocchetto", [(0.017, 0.0), (0.0185, 0.0015), (0.0185, 0.005), (0.0085, 0.008), (0.0085, 0.036), (0.0185, 0.039), (0.0185, 0.0425), (0.017, 0.044), (0.005, 0.044), (0.0045, 0.041)], FRASSINO, R, 32))
    P.append(tubo("filo", [R @ Vector(((0.0135 + 0.0016 * math.sin(t * 0.31)) * math.cos(t), (0.0135 + 0.0016 * math.sin(t * 0.31)) * math.sin(t), 0.0092 + 0.0262 * abs((t / 40) % 2 - 1))) for t in np.linspace(0, 2 * math.pi * 26, 26 * 14)], 0.0011, REFE, 5))
    P.append(tubo("coda", [R @ Vector(p) for p in ((-0.0135, 0, 0.012), (-0.022, 0.004, 0.0030), (-0.040, 0.016, 0.0012), (-0.058, 0.010, 0.0012), (-0.072, 0.020, 0.0012), (-0.082, 0.038, 0.0012))], 0.0009, REFE, 5, sub=1))
    # lesina
    A = Matrix.Translation((0.262, -0.262, q + 0.0095)) @ Matrix.Rotation(math.radians(118), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
    P.append(tornio("lesina", [(0.002, -0.034), (0.0085, -0.031), (0.0095, -0.022), (0.0075, -0.006), (0.0055, 0.008), (0.0062, 0.012)], FRASSINO, A, 24, sub=1))
    P.append(tornio("ghiera", [(0.0062, 0.010), (0.0064, 0.0165), (0.0034, 0.0175)], OTTONE, A, 20))
    P.append(tornio("punta", [(0.0018, 0.016), (0.0016, 0.035), (0.0012, 0.050), (0.0001, 0.062)], ACCIAIO, A, 10))
    # cera con il solco del refe
    P.append(blocco("cera", -0.017, 0.017, -0.012, 0.012, 0, 0.013, CERA, Matrix.Translation((0.062, -0.452, q)) @ Matrix.Rotation(0.5, 4, "Z"), 0.0032, 0.0015))
    # ritagli di cuoio e di panno
    for (x, y, a, r, mat) in ((-0.250, -0.440, 0.3, 0.046, CUOIO), (-0.205, -0.462, 1.4, 0.034, SUOLA), (-0.290, -0.395, 2.2, 0.030, ROSSO), (0.300, -0.440, 0.8, 0.036, TOMAIA)):
        n, f = 22, [random.uniform(0, 6.28) for _ in range(3)]
        q0 = [r * (1 + 0.28 * math.sin(2 * t + f[0]) + 0.13 * math.sin(3 * t + f[1])) for t in np.linspace(0, 2 * math.pi, n, False)]
        onda_ = lambda p: 0.0030 * (1 + math.sin(p.x * 95 + f[2]))  # noqa: E731
        sez = []
        for s, z in ((0.25, 0.0002), (0.7, 0.0002), (1.0, 0.0), (1.0, 0.0022), (0.7, 0.0024), (0.25, 0.0024)):
            riga = []
            for t, d in zip(np.linspace(0, 2 * math.pi, n, False), q0):
                p = Vector((x + d * s * math.cos(t + a), y + 0.75 * d * s * math.sin(t + a), 0))
                p.z = q + z + onda_(p) * s
                riga.append(p)
            sez.append(riga)
        P.append(anelli("ritaglio", sez, mat))
    for x, y, z in ((-0.060, -0.440, 0), (-0.056, -0.437, 0.0024), (-0.090, -0.455, 0)):
        P.append(tornio("moneta", [(0.0010, 0.0), (0.0118, 0.0), (0.0124, 0.0006), (0.0124, 0.0018), (0.0116, 0.0024), (0.0104, 0.0024), (0.0098, 0.0018), (0.0060, 0.0018), (0.0045, 0.0023), (0.0004, 0.0023)], OTTONE, Matrix.Translation((x, y, q + z)), 32))
    return unisci("Tools", P, (0, -0.41, PIANO))


pezzi = [martello(), scarpa(), pedana(), attrezzi()]

# --- UV in un atlante solo: più texel a martello e scarpa ---
bpy.ops.object.select_all(action="DESELECT")
for o in pezzi:
    o.select_set(True)
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
bpy.context.view_layer.objects.active = pezzi[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0)
bpy.ops.object.mode_set(mode="OBJECT")
for o, k in zip(pezzi, (2.4, 2.2, 0.62, 1.7)):
    uv = o.data.uv_layers[0].data
    a = np.empty(len(uv) * 2, np.float32)
    uv.foreach_get("uv", a)
    P2 = a.reshape(-1, 2)
    # scala in metri per texel: area mesh / area UV
    me = o.data
    me.calc_loop_triangles()
    t = np.array([x.loops[:] for x in me.loop_triangles])
    e, f = P2[t[:, 1]] - P2[t[:, 0]], P2[t[:, 2]] - P2[t[:, 0]]
    au = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum() / 2
    am = sum(x.area for x in me.loop_triangles)
    uv.foreach_set("uv", (P2 * math.sqrt(am / au) * k).ravel())
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0022, shape_method="AABB")
bpy.ops.object.mode_set(mode="OBJECT")

# --- cottura: pezzi lontani tra loro, così non si fanno ombra ---
posti = [o.location.copy() for o in pezzi]
for i, o in enumerate(pezzi):
    o.location.x += 3 * i
sc.render.engine = "CYCLES"
sc.cycles.samples = 6
sc.render.bake.margin = max(2, LATO // 1000)
sc.world = bpy.data.worlds.new("w")
img = {}
for nome, i, colore in (("albedo", 0, True), ("orm", 1, False), ("normal", 2, False)):
    im = bpy.data.images.new(f"T_CobblerKit_{dict(albedo='BC', orm='ORM', normal='N')[nome]}", LATO, LATO, alpha=False)
    im.colorspace_settings.name = "sRGB" if colore else "Non-Color"
    img[nome] = im
    for m in {s.material for o in pezzi for s in o.material_slots}:
        N, L = m.node_tree.nodes, m.node_tree.links
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
        t = N.get("cotto") or N.new("ShaderNodeTexImage")
        t.name, t.image = "cotto", im
        N.active = t
        if nome == "normal":
            b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
            L.new(N[m["passi"][2]].outputs[0], b.inputs["Normal"])
            L.new(b.outputs[0], out.inputs[0])
        else:
            e = N.get("luce") or N.new("ShaderNodeEmission")
            e.name = "luce"
            L.new(N[m["passi"][i]].outputs[2 if i == 0 else 0], e.inputs[0])
            L.new(e.outputs[0], out.inputs[0])
    bpy.ops.object.bake(type="NORMAL" if nome == "normal" else "EMIT", use_clear=True)
    print("RESULT cotto", nome, flush=True)

M = bpy.data.materials.new("M_CobblerKit")
M.use_nodes = True
N, L = M.node_tree.nodes, M.node_tree.links
b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
T = {}
for k, im in img.items():
    T[k] = N.new("ShaderNodeTexImage")
    T[k].image = im
    im.filepath_raw = os.path.splitext(os.path.abspath(arg[0]))[0] + f"_{k}.png"
    im.file_format = "PNG"
    im.save()
L.new(T["albedo"].outputs[0], b.inputs["Base Color"])
sep = N.new("ShaderNodeSeparateColor")
L.new(T["orm"].outputs[0], sep.inputs[0])
L.new(sep.outputs[1], b.inputs["Roughness"])
L.new(sep.outputs[2], b.inputs["Metallic"])
nm = N.new("ShaderNodeNormalMap")
L.new(T["normal"].outputs[0], nm.inputs[1])
L.new(nm.outputs[0], b.inputs["Normal"])
for o in pezzi:
    o.data.materials.clear()
    o.data.materials.append(M)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
for o, p in zip(pezzi, posti):
    o.location = p
bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(os.path.abspath(arg[0]))[0] + ".blend")
bpy.ops.export_scene.gltf(filepath=os.path.abspath(arg[0]), export_format="GLB", export_yup=True, export_image_format="JPEG", export_image_quality=92, export_animations=False)
print("RESULT", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pezzi})
