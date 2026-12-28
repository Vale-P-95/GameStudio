"""Posa di piante e rocce nel porto dei Narrows: rupi, spiaggia, prati, promontorio e muro della banchina.

    python3 posa_porto.py PORTO_GRIGIO.json MODELLI USCITA_GLB USCITA_TRES [ANGOLO.glb]

MODELLI contiene rocce_rupe.glb, piante_rupe.glb e angolo_marea.glb. In USCITA_GLB nascono riva_porto.glb (terreni, rupi di
fondo e muro) e massi_riva.glb; in USCITA_TRES le liste di posa. Le misure vengono dal porto in grigio: se la pianta cambia,
si rilancia. Qui si ragiona in coordinate di Godot (y in alto, z verso il mare); `B` le porta in Blender.
Ogni pezzo viene controllato contro i percorsi: se ne occupa uno, il programma si ferma.
"""
import json
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent / "narrows_porto")]
import pezzi_veri as pv  # noqa: E402
from pianta import MINIMO, PERCORSI  # noqa: E402

PORTO, MODELLI, USCITA, POSE = json.loads(Path(sys.argv[1]).read_text()), *map(Path, sys.argv[2:5])
caso = np.random.default_rng(28)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
G = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # Blender -> Godot


# ------------------------------------------------------------------ attrezzi
def B(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def rumore(p, s, seme=0):
    """Rumore di valore, liscio, da -1 a 1; `p` (n, 2 o 3) in metri, `s` quante volte al metro."""
    p = np.asarray(p, float)
    if p.shape[-1] == 2:
        p = np.c_[p, np.zeros(len(p))]
    q = p * s + 1000 + seme * 17.3
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    tot = 0
    for k in range(8):
        d = np.array([k & 1, k >> 1 & 1, k >> 2])
        a = i + d
        h = (a[:, 0] * 374761393 + a[:, 1] * 668265263 + a[:, 2] * 1274126177 + seme * 9176) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        h = ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1
        tot = tot + h * np.prod(np.where(d, f, 1 - f), 1)
    return tot


def frattale(p, s, seme=0, n=4):
    return sum(rumore(p, s * 2.03 ** k, seme + k) / 2 ** k for k in range(n))


def sfuma(t, a, b):
    t = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mat(nome):
    return bpy.data.materials.get(nome) or bpy.data.materials.new(nome)


def maglia(nome, v, f, materiale, colori=None):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(B(v).tolist(), [], [list(map(int, q)) for q in f])
    uv = np.asarray(v)[[a.vertex_index for a in me.loops]][:, [0, 2]] / 2
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    if colori is not None:
        me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(colori, np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat(materiale))
    o = bpy.data.objects.new(nome, me)
    S.collection.objects.link(o)
    return o


def carica(file):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(MODELLI / file))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    for o in nuovi:
        if o.type == "MESH":
            o.data.transform(o.matrix_world)
    maglie = {o.name: o.data for o in nuovi if o.type == "MESH"}
    for o in nuovi:
        bpy.data.objects.remove(o)
    return maglie


def distanza(p, linea):
    """Da ogni punto (n, 2) alla spezzata."""
    p, m = np.asarray(p, float), np.full(len(p), 1e9)
    for a, b in zip(np.asarray(linea[:-1], float), np.asarray(linea[1:], float)):
        t = np.clip(((p - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)[:, None]
        m = np.minimum(m, np.linalg.norm(p - a - t * (b - a), axis=1))
    return m


STRADE = {n: (MINIMO[pr] / 2, np.array([(x, -y) for x, y in pp])) for n, (pr, _, pp) in PERCORSI.items()}
SENTIERO = np.array([(-12.6, -52.0), (-15.0, -51.6), (-17.0, -50.6), (-19.4, -51.2), (-21.6, -53.4), (-23.4, -54.4), (-25.4, -53.0), (-26.6, -49.6), (-26.4, -47.6)])
STRADE["Sentiero del promontorio"] = (0.75, SENTIERO)


def libero(x, z, raggio, *strade):
    return all(distanza([(x, z)], STRADE[s][1])[0] > STRADE[s][0] + raggio for s in (strade or STRADE))


class Posa:
    """Una lista di posa: che cosa, dove, girato come, grande quanto."""

    def __init__(self):
        self.che, self.dove = [], []

    def metti(self, che, x, y, z, gira=0.0, scala=1.0, alza=0.0, verso=None):
        """`gira`: attorno alla verticale; `alza`: quanto la cima viene in avanti; `verso`: normale su cui appoggia."""
        m = Matrix.Rotation(gira, 4, "Y") @ Matrix.Rotation(alza, 4, "X")
        if verso is not None:
            m = Vector((0, 1, 0)).rotation_difference(Vector(verso)).to_matrix().to_4x4() @ m
        self.che.append(che)
        self.dove.append(Matrix.Translation((x, y, z)) @ m @ Matrix.Scale(scala, 4))
        return self.dove[-1]

    def salva(self, nome):
        righe = ["Transform3D(" + ", ".join(f"{m[r][c]:.4f}" for r in range(3) for c in range(3)) + "".join(f", {m[r][3]:.3f}" for r in range(3)) + ")" for m in self.dove]
        (POSE / nome).write_text('[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
                                 '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\n'
                                 'script = ExtResource("1_planting")\n'
                                 "kinds = PackedStringArray(" + ", ".join(f'"{k}"' for k in self.che) + ")\n"
                                 "places = Array[Transform3D]([" + ", ".join(righe) + "])\n")
        print(nome, len(self.che), flush=True)


rocce, massi, piante, pini, fiori = Posa(), Posa(), Posa(), Posa(), Posa()
ROCCE = carica("rocce_rupe.glb")
ANGOLO = carica("angolo_marea.glb")

# ------------------------------------------------------------------ le pareti: pezzi scansionati sopra una rupe di fondo
# da, a (x, z), normale verso chi guarda, quota al piede e in cima, scala, quanto la cima viene avanti (gradi), sporgenza a mezza altezza
PARETI = {
    "est_bassa": ((40.6, -2.0), (61.0, -2.0), (0, 1), -0.4, 13.0, 1.12, 12, 0.1),
    "est_fianco": ((40.0, -17.0), (40.0, -3.0), (-1, 0), 3.0, 13.0, 1.0, 10, -0.9),
    "est_media": ((39.0, -18.2), (61.0, -18.2), (0, 1), 12.4, 19.0, 1.12, 10, 0.2),
    "dietro_rimessa": ((30.0, -18.7), (40.0, -18.7), (0, 1), 10.4, 19.0, 1.05, 16, -0.4),
    "est_scala": ((30.3, -36.4), (30.3, -22.0), (-1, 0), 11.6, 19.0, 1.0, 20, -0.4),
    "est_alta": ((31.0, -56.0), (61.0, -56.0), (0, 1), 20.4, 34.0, 1.1, 14, -2.4),
    "dietro_angolo": ((27.0, -66.0), (27.0, -59.5), (-1, 0), 20.4, 34.0, 1.0, 18, -0.4),
    "dietro": ((1.0, -66.0), (28.0, -66.0), (0, 1), 20.4, 34.0, 1.15, 12, 0.0),
    "locanda": ((1.6, -49.0), (26.4, -49.0), (0, 1), 16.8, 22.9, 1.12, 20, 0.5),
    "locanda_mare": ((1.0, -65.5), (1.0, -49.5), (-1, 0), -1.4, 22.6, 1.35, 22, 0.4),
    "veleria_mare": ((5.0, -48.5), (5.0, -36.5), (-1, 0), -1.4, 16.9, 1.25, 22, 0.3),
    "arco_mare": ((-32.4, -45.0), (-24.4, -45.0), (0, 1), -1.4, 12.0, 1.0, 22, 0.2),
    "arco_porto": ((-8.0, -61.5), (-8.0, -45.5), (1, 0), -1.4, 13.6, 1.15, 22, 0.2),
}
ALTA = {"rupe_a": 6.9, "rupe_b": 4.8}
SOTTO_UN_PIANO = ("locanda", "locanda_mare", "veleria_mare")  # sopra si cammina: la roccia non esce
MEZZO = {"rupe_a": 0.5, "rupe_b": 0.2}  # dove sta la faccia, a meta' altezza, rispetto all'origine
for nome, (da, a, n, y0, y1, s, alza, sporge) in PARETI.items():
    da, a, n = np.array(da), np.array(a), np.array(n, float)
    lungo = np.linalg.norm(a - da)
    d = (a - da) / lungo
    gira = math.atan2(n[0], n[1])
    righe = max(1, math.ceil((y1 - y0 - 5.5 * s) / (3.9 * s)) + 1)  # ogni fila nasce dietro la cima di quella sotto
    for r in range(righe):
        y = y0 + r * ((y1 - y0) - 5.5 * s) / max(righe - 1, 1)
        t = 0.0
        prossimo = "rupe_a" if (r + len(nome)) % 2 and lungo > 15 else "rupe_b"
        while t < lungo - 1.0:
            mezza = (8.2 if prossimo == "rupe_a" else 3.7) * s
            if prossimo == "rupe_a" and t + 2 * mezza > lungo + 4:
                prossimo, mezza = "rupe_b", 3.7 * s
            c = min(t + mezza * 0.92, lungo - mezza * 0.55)
            k = s * caso.uniform(0.94, 1.1)
            avanti = sporge + MEZZO[prossimo] * k + caso.uniform(-0.2, 0.2) - 0.75 * r
            p = da + d * c + n * avanti
            piede = y + caso.uniform(-0.3, 0.1)
            if nome in SOTTO_UN_PIANO:
                piede = min(piede, y1 - ALTA[prossimo] * k)
            rocce.metti(prossimo, p[0], piede, p[1], gira + caso.normal(0, 0.07), k, math.radians(alza + caso.uniform(-3, 3)))
            t = c + mezza * 0.80
            prossimo = "rupe_b" if prossimo == "rupe_a" or caso.random() < 0.45 or lungo < 15 else "rupe_a"
for y, k, rientra in ((-0.6, 1.15, 0.0), (3.4, 1.1, 0.35), (7.6, 1.1, 0.7)):  # lo spigolo accanto alla rimessa, dove due pareti mostrano il fianco
    rocce.metti("rupe_b", 39.9 + rientra, y, -1.9 - rientra, math.radians(-45), k, math.radians(9))
for gradi, k in ((-100, 1.12), (-35, 1.18), (28, 1.12), (170, 1.05)):  # lo sperone della torre: quattro blocchi attorno
    a = math.radians(gradi)
    rocce.metti("rupe_b", -4.5 + math.sin(a) * 3.9, -0.6, -4.0 + math.cos(a) * 3.9, a, k, math.radians(14))

# ------------------------------------------------------------------ rupe di fondo: i blocchi grigi, scolpiti a strati
ROCCIA = {"est": ("rupe est bassa", "rupe est media", "rupe est alta", "Uscita a piedi"), "nord": ("rupe dietro", "Piano della locanda"),
          "veleria": ("Piano della veleria",), "arco": ("arco",), "sperone": ("sperone",)}
RITIRO = 1.1


def blocchi(nomi):
    bm = bmesh.new()
    for p in PORTO["pezzi"]:
        if p["nome"] not in nomi:
            continue
        if "scatola" in p:
            x0, y0, z0, x1, y1, z1 = p["scatola"]
            y0 = -10.0 if y0 < 0 and x0 < 40 and z1 < 0 else y0
            m = Matrix.Translation(((x0 + x1) / 2, -(z0 + z1) / 2, (y0 + y1) / 2)) @ Matrix.Diagonal((x1 - x0 + 0.1, z1 - z0 + 0.1, y1 - y0, 1))
            bmesh.ops.create_cube(bm, size=1, matrix=m)
        else:
            v = np.array(p["vertici"]).reshape(-1, 3)
            v[v[:, 1] < -1.4, 1] = -10.0  # il fondale qui scende a nove metri
            vv = [bm.verts.new(q) for q in B(v)]
            for f in np.array(p["facce"]).reshape(-1, 3):
                try:
                    bm.faces.new([vv[i] for i in f])
                except ValueError:
                    pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free()
    return me


FONDI = {}
for gruppo, nomi in ROCCIA.items():
    o = bpy.data.objects.new("t", blocchi(nomi)); S.collection.objects.link(o)
    r = o.modifiers.new("r", "REMESH"); r.mode, r.voxel_size = "VOXEL", 0.34 if gruppo in ("arco", "sperone") else 0.5
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    n = np.array([q.normal for q in me.vertices])
    p, n = np.c_[v[:, 0], v[:, 2], -v[:, 1]], np.c_[n[:, 0], n[:, 2], -n[:, 1]]
    # strati inclinati: una faccia ripida e una cengia; giunti verticali che spezzano i banchi
    u = p[:, 1] + 0.16 * p[:, 0] - 0.10 * p[:, 2] + 0.9 * frattale(p, 0.10, 3, 3)
    k = u / 1.9 + 0.35 * rumore(p, 0.35, 9)
    banco = (k % 1.0)
    dente = (sfuma(banco, 0.0, 0.18) - banco) * 0.95
    taglio = np.abs(frattale(p * (1, 0.25, 1), 0.33, 21, 2))
    fuori = 0.70 * dente + 0.75 * frattale(p, 0.16, 31, 4) - 0.55 * np.exp(-(taglio / 0.07) ** 2) + 0.10 * frattale(p, 1.1, 41, 2)
    lato = sfuma(1 - np.abs(n[:, 1]), 0.25, 0.8)
    q = p + n * (np.clip(fuori - 0.25, -1.3, 0.55) * lato * (1.0 if gruppo != "sperone" else 0.7))[:, None]
    q[:, 1] -= (0.22 + 0.1 * np.abs(rumore(p, 0.4, 5))) * sfuma(n[:, 1], 0.3, 0.8)  # le cime stanno sotto i prati
    for nome, (da, a, nn, y0, y1, _, _, sporge) in PARETI.items():  # dietro i pezzi scansionati la rupe si ritira
        da, a, nn = np.array(da), np.array(a), np.array(nn, float)
        d = (a - da) / np.linalg.norm(a - da)
        w = q[:, [0, 2]] - da
        lungo, dietro = w @ d, -(w @ nn)
        dentro = sfuma(lungo, -1.0, 1.0) * sfuma(np.linalg.norm(a - da) - lungo, -1.0, 1.0) * sfuma(p[:, 1], y0 - 1.5, y0 + 0.5) * (p[:, 1] < y1 + 1) * (dietro > -1.2) * (1 - sfuma(dietro, 0.5, 5.0))
        q[:, [0, 2]] -= nn * (dentro * (RITIRO + max(-sporge, 0)) * (0.4 + 0.9 * np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1)))[:, None]
    me.vertices.foreach_set("co", B(q).ravel())
    if gruppo == "veleria":  # la casa dei pescatori entra nella rupe: li' non c'e' roccia
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if 13.2 < (c := f.calc_center_median()).x < 21.4 and c.y < 35.0 and 10.0 < c.z < 14.8], context="FACES")
        bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("t", me); S.collection.objects.link(o)
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, {"est": 26000, "nord": 18000, "veleria": 9000, "arco": 30000, "sperone": 6000}[gruppo] / max(len(me.polygons) * 2, 1))
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    v = np.array([a.co for a in me.vertices]); p = np.c_[v[:, 0], v[:, 2], -v[:, 1]]
    f = [list(q.vertices) for q in me.polygons]
    tono = np.clip(0.78 + 0.22 * frattale(p, 0.22, 51, 3), 0.45, 1.0)
    caldo = 0.5 + 0.5 * rumore(p, 0.13, 61)
    FONDI[gruppo] = maglia(f"fondo_{gruppo}", p, f, "rupe_fondo", np.c_[tono, tono * (0.93 + 0.03 * caldo), tono * (0.84 + 0.08 * caldo), np.ones(len(p))])
    print("fondo", gruppo, len(f), flush=True)


def albero(oggetti, mondo=None):
    """Un BVH in coordinate di Godot."""
    v, f = [], []
    for me, m in oggetti:
        base = len(v)
        m = (m or Matrix()) @ G if mondo is None else mondo
        v += [m @ a.co for a in me.vertices]
        f += [[i + base for i in q.vertices] for q in me.polygons]
    return BVHTree.FromPolygons(v, f)


ROCCIA_VERA = albero([(ROCCE[f"{k}_l1"], m) for k, m in zip(rocce.che, rocce.dove)] + [(o.data, None) for o in FONDI.values()])


def sotto(x, z, da=60.0, giu=80.0, dove=ROCCIA_VERA):
    p, n, _, _ = dove.ray_cast(Vector((x, da, z)), Vector((0, -1, 0)), giu)
    return (p.y, n) if p else (None, None)


# ------------------------------------------------------------------ i prati e i piani di terra
def piano(nome, x0, x1, z0, z1, quota, passo, strade=(), gobbe=0.25, bordo=0.0, orlo=1.6, giu=0.5, piatto=False, materiale="prato"):
    """Un pezzo di terreno a griglia. Vicino ai percorsi e' piano e battuto; verso l'orlo (`bordo` lati liberi) scende nella roccia."""
    nx, nz = int(round((x1 - x0) / passo)) + 1, int(round((z1 - z0) / passo)) + 1
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz))
    p = np.c_[X.ravel(), Z.ravel()]
    dorlo = np.minimum.reduce([p[:, 0] - x0, x1 - p[:, 0], p[:, 1] - z0, z1 - p[:, 1]]) + 0.7 * rumore(p, 0.45, 71)
    via = np.full(len(p), 9.0)
    for s in strade:
        via = np.minimum(via, distanza(p, STRADE[s][1]) - STRADE[s][0])
    via = via + 0.28 * frattale(p, 0.8, 73, 3)
    alto = (np.clip(0.5 + 0.8 * frattale(p, 0.17, 75, 3), 0, 1.3) * gobbe + 0.035 * frattale(p, 1.3, 77, 2) + 0.02) * sfuma(via, -0.1, 1.6)
    h = quota + alto - (0 if piatto else giu) * (1 - sfuma(dorlo, -0.2, orlo)) * sfuma(via, 0.0, 0.6)
    battuto = 1 - sfuma(via, -0.35, 0.55)
    col = np.c_[battuto, np.clip(0.5 + 0.6 * frattale(p, 0.21, 79, 3), 0, 1), 1 - sfuma(dorlo, 0.2, 1.8) if not piatto else battuto * 0, np.ones(len(p))]
    f = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(nz - 1) for i in range(nx - 1)]
    if not piatto:  # dove sotto non c'e' roccia il prato finisce, non resta sospeso
        regge = np.array([ROCCIA_VERA.ray_cast(Vector((x, y + 0.6, z)), Vector((0, -1, 0)), 1.7)[0] is not None for (x, z), y in zip(p, h)])
        f = [q for q in f if regge[list(q)].sum() > 2]
    o = maglia(nome, np.c_[p[:, 0], h, p[:, 1]], f, materiale, col)
    return o, albero([(o.data, None)])


PRATI = {
    "promontorio": piano("prato_promontorio", -29.3, -11.7, -62.2, -44.9, 23.02, 0.3, ["Sentiero del promontorio", "Ponte di corda"], 0.55, orlo=1.3, giu=0.35),
    "locanda": piano("prato_locanda", 1.2, 27.0, -66.0, -49.2, 23.005, 0.5, ["Dalla locanda al ponte", "Dentro la locanda", "Dalla veleria alla locanda"], 0.03, piatto=True),
    "uscita": piano("prato_uscita", 27.0, 48.4, -56.4, -52.6, 23.005, 0.5, ["Uscita a piedi", "Dalla veleria alla locanda"], 0.05, piatto=True),
    "veleria": piano("prato_veleria", 5.1, 27.0, -49.0, -33.2, 17.005, 0.6, ["Dalle case alla veleria"], 0.05, piatto=True),
    "est_bassa": piano("prato_est_bassa", 40.2, 60.0, -19.0, -3.2, 12.9, 0.55, [], 1.0, orlo=2.5, giu=0.8),
    "est_media": piano("prato_est_media", 30.6, 60.0, -52.3, -19.4, 18.8, 0.7, [], 1.1, orlo=2.0, giu=0.6),
    "est_alta": piano("prato_est_alta", 27.4, 60.0, -90.0, -57.6, 33.8, 1.0, [], 1.6, orlo=2.2, giu=0.9),
    "dietro": piano("prato_dietro", 1.2, 28.0, -90.0, -67.4, 33.8, 1.0, [], 1.6, orlo=2.2, giu=0.9),
}

# ------------------------------------------------------------------ la spiaggia, con il buco per l'angolo di marea
AX0, AX1, AZ = 11.5, 24.5, 8.0
orlo_angolo = albero([(ANGOLO["terreno"], None)])
passi_x = np.unique(np.r_[np.arange(-2, 60.01, 0.4), AX0 + 0.2, AX1 - 0.2, AX0, AX1])
passi_z = np.unique(np.r_[np.arange(0, 12, 0.3), np.arange(12, 40.01, 0.5), AZ - 0.2, AZ])
X, Z = np.meshgrid(passi_x, passi_z)
p = np.c_[X.ravel(), Z.ravel()]
MASSI_SPIAGGIA = []
fuori = np.hypot(np.maximum(np.maximum(AX0 - p[:, 0], p[:, 0] - AX1), 0), np.maximum(p[:, 1] - AZ, 0))
via = distanza(p, STRADE["Dalla spiaggia alla porta"][1])
arrivo = PORTO["luoghi"]["Spiaggia"]["punto"]  # anche dove Wren compare la sabbia e' battuta, alla quota della pianta
via = np.minimum(via, np.hypot(p[:, 0] - arrivo[0], p[:, 1] - arrivo[2]))
riva = sfuma(p[:, 1], 40, 33) * sfuma(p[:, 0], -2, 1.5) * sfuma(p[:, 0], 60.5, 58)
h = (0.05 + 0.055 * frattale(p, 0.16, 81, 3) + 0.012 * frattale(p, 0.9, 83, 2)) * riva * sfuma(via, 0.4, 2.2)
h = np.maximum(h, 0.004) + 0.28 * np.exp(-p[:, 1] / 1.1) * (0.6 + 0.4 * rumore(p, 0.5, 85)) * sfuma(via, 1.5, 3.0) * sfuma(p[:, 0], -2, 0)
vicino = np.c_[np.clip(p[:, 0], AX0 + 0.02, AX1 - 0.02), np.clip(p[:, 1], 0.02, AZ - 0.02)]
quote = np.array([sotto(x, z, 5, 9, orlo_angolo)[0] if d < 2.6 else 0.0 for (x, z), d in zip(vicino, fuori)], float)
f_ = 1 - sfuma(fuori, 0.0, 2.5)
h = h * (1 - f_) + quote * f_
sotto_angolo = (p[:, 0] > AX0 + 0.05) & (p[:, 0] < AX1 - 0.05) & (p[:, 1] < AZ - 0.05)
h[sotto_angolo] -= 0.05
umido = np.clip(0.10 + 0.30 * sfuma(p[:, 1], 24, 40) + 0.10 * frattale(p, 0.2, 87, 3) + 0.14 * f_, 0, 1)
ghiaia = np.clip(0.75 * np.exp(-p[:, 1] / 0.7) + 0.5 * sfuma(frattale(p, 0.13, 89, 3), 0.25, 0.7) + 0.55 * np.exp(-np.abs(p[:, 1] - 27 - 1.5 * rumore(p, 0.1, 91)) / 0.5), 0, 1)
# verso i bordi la spiaggia prende la tinta del fondale, che continua oltre: nessuna riga fra le due sabbie
dentro = sfuma(p[:, 1], 40, 30) * sfuma(p[:, 0], -2, 6) * sfuma(p[:, 0], 60.5, 52)
umido = 0.30 + (umido - 0.30) * dentro
ghiaia = ghiaia * dentro
nx = len(passi_x)
f = []
for j in range(len(passi_z) - 1):
    for i in range(nx - 1):
        cx, cz = (passi_x[i] + passi_x[i + 1]) / 2, (passi_z[j] + passi_z[j + 1]) / 2
        if AX0 + 0.2 < cx < AX1 - 0.2 and cz < AZ - 0.2:
            continue
        a = j * nx + i
        f.append((a, a + nx, a + nx + 1, a + 1))
spiaggia = maglia("spiaggia", np.c_[p[:, 0], h, p[:, 1]], f, "spiaggia", np.c_[0.5 * (1 - f_) * dentro, umido, ghiaia, np.ones(len(p))])
SABBIA = albero([(spiaggia.data, None), (ANGOLO["terreno"], None)])


def quota_sabbia(x, z):
    return sotto(x, z, 1.5, 4, SABBIA)[0] or 0.0


# ------------------------------------------------------------------ il muro della banchina, ai lati dell'angolo
for nome, x0, x1, seme in (("muro_ovest", 0.0, AX0, 11), ("muro_est", AX1, 26.5, 12)):
    c = pv.Cantiere(seme)
    pv.muro(c, x1 - x0, 3.75, lambda q, x0=x0: q + (x0, -0.045, -0.6), spesso=0.22, pezzo=(0.7, 1.55), corso=(0.42, 0.62), giunta=0.009, sporge=0.030, tondo=0.026,
            passo=0.13, sporco=0, chiara=0.95, storto=0.02)
    x = x0
    while x < x1 - 0.05:
        w = min(c.a_caso(0.9, 1.5), x1 - x)
        w = x1 - x if x1 - x - w < 0.5 else w
        pv.blocco(c, "pietra", (w - 0.014, 0.9, 0.36), (x + 0.007, -0.07, 3.5 - 0.344 - c.a_caso(0, 0.006)), 0.05, 0.13, 0.005, 0.012, pv.tinta_pietra(c, 0.98), dentro=0.3)
        x += w
    c.finisci(nome)
# le alghe del muro si riprendono dall'angolo e si appoggiano alle pietre nuove
vecchio = albero([(ANGOLO["muro"], None)])
nuovo = albero([(o.data, None) for o in S.objects if o.name.startswith("muro_")])


def faccia(x, y, dove):
    q = dove.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))[0]
    return q.z if q and q.z > -0.3 else 0.03


for livello in range(3):
    v, f, uv, col, nor = [], [], [], [], []
    for nome_, me in ANGOLO.items():
        if not nome_.startswith(f"alghe_l{livello}_"):
            continue
        gruppo = np.arange(len(me.vertices))
        bordi = np.array([e.vertices[:] for e in me.edges])
        for _ in range(60):  # ogni fronda e' un pezzo a se'
            m = np.minimum(gruppo[bordi[:, 0]], gruppo[bordi[:, 1]])
            prima = gruppo.copy()
            np.minimum.at(gruppo, bordi[:, 0], m); np.minimum.at(gruppo, bordi[:, 1], m)
            if (prima == gruppo).all():
                break
        co = np.array([a.co for a in me.vertices]); co = np.c_[co[:, 0], co[:, 2], -co[:, 1]]
        tinte = me.color_attributes[0]
        cc, tt, nn = np.ones((len(co), 4)), np.zeros((len(co), 2)), np.zeros((len(co), 3))
        for l in me.loops:
            tt[l.vertex_index] = me.uv_layers[0].data[l.index].uv; nn[l.vertex_index] = l.normal
            cc[l.vertex_index] = tinte.data[l.index if tinte.domain == "CORNER" else l.vertex_index].color
        facce = {}
        for q in me.polygons:
            facce.setdefault(gruppo[q.vertices[0]], []).append(list(q.vertices))
        for g, ff in facce.items():
            idx = np.flatnonzero(gruppo == g)
            c0 = co[idx]
            if c0[:, 2].max() > 0.34 or c0[:, 1].max() < 0.35 or abs(c0[:, 0].mean() - 16.5) < 0.8:
                continue
            x = c0[:, 0].mean()
            if abs(faccia(x, c0[:, 1].max(), vecchio) - c0[c0[:, 1].argmax(), 2]) > 0.05:
                continue  # sta su un masso, non sul muro
            for sposta in (36.0, 23.0, 49.4):  # allo specchio, cosi' non si riconosce
                x2 = sposta - x
                if not (0.15 < x2 < AX0 - 0.1 or AX1 + 0.1 < x2 < 26.35):
                    continue
                scarto = np.array([faccia(sposta - a[0], a[1], nuovo) - faccia(a[0], a[1], vecchio) for a in c0[::max(len(c0) // 6, 1)]])
                nuova = c0.copy(); nuova[:, 0] = sposta - c0[:, 0]; nuova[:, 2] += max(np.median(scarto), scarto.max() * 0.7)
                base = {a: len(v) + i for i, a in enumerate(idx)}
                v += nuova.tolist(); uv += tt[idx].tolist(); col += cc[idx].tolist(); nor += (nn[idx] * (-1, 1, 1)).tolist()
                f += [[base[a] for a in reversed(q)] for q in ff]
    o = maglia(f"alghe_l{livello}_muro", np.array(v), f, "alghe", col)
    o.data.uv_layers[0].data.foreach_set("uv", np.array(uv, np.float32)[[a.vertex_index for a in o.data.loops]].ravel())
    o.data.normals_split_custom_set_from_vertices(nor)
    print("alghe del muro", livello, len(f), flush=True)

# ------------------------------------------------------------------ massi, ciottoli, pietrame, lastroni
MASSO = {}
for k, m in enumerate("abc"):
    me = next(d for n, d in ANGOLO.items() if n.startswith("masso_") and n.endswith("_" + m) and len(d.polygons) > 8000).copy()
    v = np.array([a.co for a in me.vertices])
    me.transform(Matrix.Translation((-(v[:, 0].max() + v[:, 0].min()) / 2, -(v[:, 1].max() + v[:, 1].min()) / 2, -v[:, 2].min())))
    for l, facce in enumerate((9000, 2600, 700)):
        o = bpy.data.objects.new("t", me); S.collection.objects.link(o)
        d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, facce / len(me.polygons))
        r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        r.materials.clear(); r.materials.append(mat("masso_" + m)); r.name = f"masso_{m}_l{l}"
        MASSO[r.name] = r


def sasso(che, x, z, k=1.0, giu=0.15, gira=None, y=None):
    y = quota_sabbia(x, z) if y is None else y
    massi.metti(che, x, y - giu * k, z, caso.uniform(0, 6.28) if gira is None else gira, k)


# ai piedi della banchina: gruppi di tre, uno grande e due piccoli, mai in fila
for x, z, m, k in ((1.6, 0.9, "b", 1.25), (2.9, 1.5, "c", 0.8), (0.5, 2.0, "a", 0.5), (6.9, 0.8, "a", 0.8), (8.3, 1.3, "b", 0.75), (5.8, 1.9, "c", 0.55), (10.4, 0.7, "c", 1.0),
                   (37.6, 0.9, "b", 1.1), (39.2, 1.5, "a", 0.9), (38.2, 2.3, "c", 0.7), (44.5, 2.4, "a", 1.0), (46.2, 1.9, "b", 1.2), (47.1, 3.4, "c", 0.7), (52.4, 2.6, "b", 1.35), (53.9, 3.3, "a", 0.7),
                   (57.6, 2.2, "a", 1.1), (56.3, 6.8, "c", 1.1), (57.9, 7.9, "b", 0.9), (-0.9, 3.4, "b", 1.1), (30.4, 0.7, "c", 0.6)):
    if libero(x, z, k * 1.0, "Dalla spiaggia alla porta") and not (30.4 < x < 36.6 and z < 10.5 and z > 1.0):
        sasso("masso_" + m, x, z, k)
for x, z, k, g in ((4.6, 5.2, 0.9, 0.4), (8.9, 14.5, 1.15, 2.2), (42.5, 7.5, 1.1, 0.9), (50.0, 12.0, 1.25, 2.6), (55.0, 18.0, 1.0, 0.2), (21.0, 19.0, 1.2, 1.4), (2.0, 24.0, 1.1, 0.7)):
    rocce.metti("affiora", x, quota_sabbia(x, z), z, g, k)
for i in range(34):  # ciottoli dove il mare li ammucchia: ai piedi di muro, rupe e scivolo
    x, z = ((caso.uniform(0.5, 11.0), caso.uniform(0.5, 1.3)), (caso.uniform(40.5, 59), caso.uniform(1.4, 2.8)), (caso.uniform(36.8, 39.6), caso.uniform(0.6, 1.4)))[(0, 1, 1, 2)[i % 4]]
    che = ("ciottoli_a", "pietrame_a", "ciottoli_b", "pietrame_b")[int(caso.integers(4))]
    rocce.metti(che, x, quota_sabbia(x, z) - 0.01, z, caso.normal(0, 0.3) + (math.pi if caso.random() < 0.5 else 0), caso.uniform(0.9, 1.2))
for x, z in ((36.9, 3.5), (36.8, 6.6), (30.3, 3.4), (30.2, 7.2)):  # lungo i fianchi dello scivolo
    rocce.metti("ciottoli_b", x, quota_sabbia(x, z) - 0.01, z, math.pi / 2 + caso.normal(0, 0.1), 1.0)
for x, z, m, k in ((-9.8, -46.0, "b", 3.0), (-7.0, -50.5, "a", 2.6), (-6.6, -57.0, "b", 3.2), (-23.6, -44.0, "a", 2.6), (-30.5, -43.6, "b", 3.2), (-27.5, -43.2, "c", 3.0), (-20.8, -62.8, "b", 3.0), (-8.2, 0.6, "b", 1.9), (-5.2, 1.7, "a", 1.5), (-9.3, -3.2, "c", 1.9), (-2.2, 1.6, "c", 1.4)):
    massi.metti("masso_" + m, x, -1.1 if z > -10 else -1.6, z, caso.uniform(0, 6.28), k)  # scogli nell'acqua: escono a meta'

# ------------------------------------------------------------------ piante
occupati = []


def pianta(che, x, z, k, prato, raggio, lista=piante, giu=0.02, strade=()):
    if not libero(x, z, raggio, *strade) or any(math.hypot(x - a, z - b) < (raggio + c) * 0.75 for a, b, c in occupati):
        return False
    y, n = sotto(x, z, 60, 80, PRATI[prato][1])
    if y is None or n.y < 0.72:
        return False
    alto = sotto(x, z)[0]
    if alto is not None and alto > y + 0.03:
        return False  # li' esce la roccia
    lista.metti(che, x, y - giu, z, caso.uniform(0, 6.28), k)
    if raggio > 0.3:
        occupati.append((x, z, raggio))
    return True


def tappeto(prato, x0, x1, z0, z1, quante, fitto=None, misura=(0.7, 1.2)):
    """Festuca a chiazze, piu' alta e rada verso il vento, mai sul battuto."""
    p = np.c_[caso.uniform(x0, x1, quante), caso.uniform(z0, z1, quante)]
    chiazza = frattale(p, 0.30, 95, 3)
    for (x, z), c in zip(p, chiazza):
        if c > -0.30 and (fitto is None or caso.random() < fitto(x, z)):
            pianta("festuca_" + ("a", "b", "c")[int(caso.integers(3))], x, z, caso.uniform(*misura) * (1.15 if c > 0.2 else 0.9), prato, 0.06)


# promontorio, come nella tavola: quattro pini alti e due giovani, ginestrone ed erica a gruppi, sentiero in mezzo
for che, x, z, k in (("pino_c", -18.9, -56.4, 1.05), ("pino_a", -23.8, -51.4, 1.08), ("pino_b", -16.0, -59.0, 1.1), ("pino_a", -26.9, -57.4, 0.98), ("pino_d", -20.6, -59.6, 1.0), ("pino_d", -28.0, -52.0, 0.92)):
    assert pianta(che, x, z, k, "promontorio", 0.45, pini, 0.05), (che, x, z)
for che, x, z, k in (("ginestrone_a", -14.6, -55.2, 1.0), ("ginestrone_b", -15.9, -55.9, 1.05), ("ginestrone_c", -13.9, -56.4, 1.1), ("ginestrone_a", -24.6, -57.2, 1.1), ("ginestrone_b", -23.4, -58.2, 1.0),
                     ("ginestrone_b", -21.6, -56.6, 0.95), ("ginestrone_a", -18.6, -60.4, 1.05), ("ginestrone_c", -19.6, -48.6, 1.0), ("ginestrone_b", -20.6, -48.0, 0.9), ("ginestrone_c", -28.2, -55.0, 1.1)):
    pianta(che, x, z, k, "promontorio", 0.6)
for cx, cz in ((-14.8, -48.4), (-17.2, -54.0), (-22.6, -49.4), (-25.2, -55.2), (-21.0, -61.0), (-13.8, -59.0), (-27.8, -50.4)):
    for _ in range(9):
        pianta("erica_" + "abc"[int(caso.integers(3))], cx + caso.normal(0, 0.75), cz + caso.normal(0, 0.6), caso.uniform(0.75, 1.25), "promontorio", 0.32)
tappeto("promontorio", -29, -12, -62, -45.2, 4600)
# le cime delle rupi: fitte sull'orlo, dove si vedono dal porto; dietro, poche e grandi
for prato, x0, x1, z0, z1, orlo_z, erba, cespugli in (("est_bassa", 41, 59.5, -17, -3.6, -3.6, 620, 16), ("est_media", 31, 59.5, -50, -19.8, -19.8, 520, 18), ("est_alta", 28, 59, -70, -58, -58, 320, 14), ("dietro", 2, 27.5, -80, -67.8, -67.8, 320, 14)):
    for _ in range(cespugli):
        x, z = caso.uniform(x0, x1), orlo_z - abs(caso.normal(0, 4.0))
        pianta("ginestrone_" + "aabc"[int(caso.integers(4))], x, max(z, z0), caso.uniform(0.9, 1.35), prato, 0.7)
        for _ in range(3):
            pianta("erica_" + "abb"[int(caso.integers(3))], x + caso.normal(0, 1.3), max(z, z0) + caso.normal(0.4, 0.8), caso.uniform(0.9, 1.4), prato, 0.35)
    tappeto(prato, x0, x1, z0, z1, erba * 2, lambda x, z, o=orlo_z: math.exp(-(o - z) / 5), (0.9, 1.5))
for che, x, z, k, prato in (("pino_b", 47.5, -12.0, 1.0, "est_bassa"), ("pino_d", 50.2, -10.4, 1.0, "est_bassa"), ("pino_c", 41.5, -30.0, 1.0, "est_media"), ("pino_a", 52.0, -27.0, 1.0, "est_media"),
                            ("pino_c", 34.5, -63.0, 1.1, "est_alta"), ("pino_b", 38.0, -61.5, 1.0, "est_alta"), ("pino_a", 49.0, -64.0, 1.1, "est_alta"), ("pino_a", 6.0, -71.5, 1.1, "dietro"), ("pino_d", 9.0, -70.0, 1.1, "dietro"), ("pino_c", 21.5, -72.5, 1.05, "dietro")):
    pianta(che, x, z, k, prato, 0.5, pini, 0.08)
# erba bassa ai margini dei piani di sopra: lungo muri e parapetti, dove nessuno cammina
for prato, x0, x1, z0, z1, quante in (("locanda", 1.6, 26.5, -65.6, -49.8, 420), ("uscita", 30.2, 48, -56.2, -53, 200), ("veleria", 5.6, 26, -48.4, -43, 260)):
    case_ = [(9.8, 26.2, -64.0, -54.0)] if prato == "locanda" else [(9.4, 24.6, -42.6, -35.4)]
    for _ in range(quante):
        x, z = caso.uniform(x0, x1), caso.uniform(z0, z1)
        margine = min(x - x0, x1 - x, z - z0, z1 - z, *(max(a - x, x - b, c - z, z - d) for a, b, c, d in case_))
        if any(a < x < b and c < z < d for a, b, c, d in case_) or caso.random() > math.exp(-max(margine, 0) / 0.5):
            continue
        pianta("festuca_" + "abc"[int(caso.integers(3))], x, z, caso.uniform(0.6, 1.0), prato, 0.05)
# sullo sperone, attorno alla torre
for _ in range(900):
    a, r = caso.uniform(0, 6.28), caso.uniform(2.85, 4.4)
    x, z = -4.5 + math.sin(a) * r, -4.0 + math.cos(a) * r
    y, n = sotto(x, z, 12, 9)
    if y and n.y > 0.75 and y > 3.4 and libero(x, z, 0.1, "Alla torre"):
        piante.metti("festuca_" + "abc"[int(caso.integers(3))], x, y - 0.03, z, caso.uniform(0, 6.28), caso.uniform(0.6, 1.0))
# sulle cenge delle rupi, fuori dagli spruzzi: ciuffi d'erba, erica e armeria dove la roccia fa un gradino
cerca = [(caso.uniform(*x), caso.uniform(*z)) for x, z, n in (((40, 60), (-7.5, 0.5), 2600), ((30, 60), (-22, -17), 1200), ((1, 27), (-52, -46.5), 1100), ((-3, 2.5), (-66, -49), 900), ((2, 6.5), (-49, -33), 700),
                                                             ((-33, -22), (-49, -43.5), 700), ((-11, -5), (-62, -45), 900), ((28, 60), (-60, -55), 900), ((1, 28), (-70, -64.5), 900)) for _ in range(n)]
messe = 0
for x, z in cerca:
    da = 40.0
    for _ in range(4):
        y, n = sotto(x, z, da, 45)
        if y is None:
            break
        da = y - 0.6
        alto = 2.3 if z > -10 else 1.6
        coperto = ROCCIA_VERA.ray_cast(Vector((x, y + 0.1, z)), Vector((0, 1, 0)), 1.5)[0]
        prato_ = any((h := sotto(x, z, 60, 80, b)[0]) is not None and h > y - 0.05 for _, b in PRATI.values())
        if y > alto and n.y > 0.80 and not coperto and not prato_ and libero(x, z, 0.35):
            q = caso.random()
            che, k = ("festuca_" + "abc"[int(caso.integers(3))], caso.uniform(0.7, 1.2)) if q < 0.72 else ("erica_c", caso.uniform(0.8, 1.2)) if q < 0.88 else ("ginestrone_c", caso.uniform(0.6, 0.9))
            piante.metti(che, x, y - 0.03, z, caso.uniform(0, 6.28), k); messe += 1
            break
print("sulle cenge", messe, flush=True)

# ------------------------------------------------------------------ nessun percorso occupato
tutto = albero([(ROCCE[f"{k}_l1"], m) for k, m in zip(rocce.che, rocce.dove)] + [(MASSO[f"{k}_l1"], m) for k, m in zip(massi.che, massi.dove)] + [(o.data, None) for o in FONDI.values()])
QUOTE = {n: (r["punti"][0][1], r["arrivo"]) for n, r in PORTO["percorsi"].items()}
occupati_ = {}
for nome, (mezza, linea) in STRADE.items():
    y0, y1 = QUOTE.get(nome, (23.0, 23.0))
    lunghi = np.r_[0, np.cumsum(np.linalg.norm(np.diff(linea, axis=0), axis=1))]
    for s in np.arange(0, lunghi[-1], 0.25):
        q = np.array([np.interp(s, lunghi, linea[:, 0]), np.interp(s, lunghi, linea[:, 1])])
        if y0 != y1:
            continue  # le scale stanno fra muri: li' non si posa niente
        for h in (0.35, 1.0, 1.8):
            for g in np.arange(0, 6.28, 0.52):
                a, _, _, d = tutto.ray_cast(Vector((q[0], y0 + h, q[1])), Vector((math.cos(g), 0, math.sin(g))), mezza)
                if a is not None:
                    occupati_.setdefault(nome, []).append((round(float(q[0]), 1), round(float(q[1]), 1), round(d, 2)))
print("percorsi occupati:", occupati_, flush=True)

# ------------------------------------------------------------------ si salva
for lista, nome in ((rocce, "harbour_rocks.tres"), (massi, "harbour_boulders.tres"), (piante, "harbour_plants.tres"), (pini, "harbour_pines.tres")):
    lista.salva(nome)
FILE = dict(export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_tangents=False)
print({o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in S.objects}, flush=True)
bpy.ops.export_scene.gltf(filepath=str(USCITA / "riva_porto.glb"), **FILE)
for o in list(S.objects):
    bpy.data.objects.remove(o)
for nome, me in MASSO.items():
    S.collection.objects.link(bpy.data.objects.new(nome, me))
bpy.ops.export_scene.gltf(filepath=str(USCITA / "massi_riva.glb"), **FILE)
if occupati_:
    sys.exit("percorsi occupati")
