"""Rupe a strati, scoglio che esce dalla sabbia e letti di ciottoli e pietrame, da scansioni vere, in tre livelli.

    python3 rocce_rupe.py CARTELLA_SCANSIONI USCITA.glb

La rupe e' un guscio aperto dietro (y positivo): si appoggia al terreno. L'origine sta al piede, in mezzo.
I letti di ciottoli sono mucchi veri: ogni pietra si posa su quelle gia' cadute.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Matrix, Vector

SCANSIONI, USCITA = Path(sys.argv[1]), sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
PIETRE = {"rupe_a": ("namaqualand_cliff_02", (42000, 12000, 3200)), "rupe_b": ("namaqualand_cliff_01", (17000, 5200, 1400)), "affiora": ("coast_rocks_05", (15000, 4200, 1100))}


def carica(nome):
    prima = set(S.objects)
    bpy.ops.import_scene.gltf(filepath=str(SCANSIONI / nome / (nome + ".gltf")))
    o = next(o for o in S.objects if o not in prima and o.type == "MESH")
    o.data.transform(o.matrix_world)
    o.parent, o.matrix_world = None, Matrix()
    b = bmesh.new(); b.from_mesh(o.data)  # nel file ogni faccia ha i suoi punti: si saldano, altrimenti la riduzione apre crepe
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    b.to_mesh(o.data); b.free()
    return o


def ridotta(o, facce):
    o.modifiers.clear()
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(facce / len(o.data.polygons), 1)
    return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))


def metti(nome, me, *materiali):
    for a in list(me.attributes):
        if a.name.startswith("custom"):
            me.attributes.remove(a)
    quale = [p.material_index for p in me.polygons]
    me.materials.clear()
    for m in materiali:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set("material_index", [min(q, len(materiali) - 1) for q in quale])
    for p in me.polygons:
        p.use_smooth = True
    S.collection.objects.link(bpy.data.objects.new(nome, me))


def me_alta(me):
    z = [a.co.z for a in me.vertices]
    return max(z) - min(z)


def chiudi(me, quanto):
    """La scansione e' un guscio: i bordi si prolungano dentro la collina, cosi' di lato non si vede il vuoto."""
    b = bmesh.new(); b.from_mesh(me)
    orlo = [e for e in b.edges if e.is_boundary]
    vecchie = len(b.faces)
    alto = max(v.co.z for v in b.verts)
    for e in orlo:
        e.smooth = False  # la faccia della scansione non deve piegare la luce del fianco
    for giro in range(3):
        nuovi = bmesh.ops.extrude_edge_only(b, edges=orlo)["geom"]
        for v in (g for g in nuovi if isinstance(g, bmesh.types.BMVert)):
            cima = min(max(v.co.z / alto - 0.45, 0) / 0.2, 1)  # in alto scende sotto il prato, invece di uscirne
            v.co.y += quanto / 3 * (1 - 0.75 * cima)
            v.co.z -= quanto / 3 * cima
            v.co.x *= 1 - 0.012 * giro
        orlo = [g for g in nuovi if isinstance(g, bmesh.types.BMEdge) and g.is_boundary]
        vicini = {}
        for e in orlo:
            for v in e.verts:
                vicini.setdefault(v, []).append(e.other_vert(v))
        for _ in range(4):  # l'orlo frastagliato si calma, o il fianco diventa una tenda a pieghe
            medie = {v: sum((u.co for u in altri), Vector()) / len(altri) for v, altri in vicini.items() if len(altri) == 2}
            for v, m in medie.items():
                v.co = v.co.lerp(m, 0.6)
    b.faces.ensure_lookup_table()
    for f in b.faces[vecchie:]:
        f.material_index = 1  # sul prolungamento la scansione si stirerebbe in strisce: porta la pietra della rupe di fondo
    b.to_mesh(me); b.free()


def colletto(o, passo):
    """Sabbia attorno al lastrone: mucchio dalla parte di terra, solco scavato dall'acqua verso il mare, base bagnata.

    Verde dei vertici = bagnato, blu = ghiaia, come nel terreno della riva. L'orlo finisce sotto la sabbia vera."""
    me = o.data
    p = np.array([a.co for a in me.vertices])
    piede = p[np.abs(p[:, 2] - 0.03) < 0.07][:, :2]
    c = piede.mean(0)
    raggio = np.zeros(72)
    ang = np.arctan2(piede[:, 1] - c[1], piede[:, 0] - c[0])
    dist = np.hypot(*(piede - c).T)
    for i in range(72):
        scarto = np.abs((ang - i * math.pi / 36 + math.pi) % (2 * math.pi) - math.pi)
        raggio[i] = dist[scarto < 0.12].max() if (scarto < 0.12).any() else 0
    pieni = np.flatnonzero(raggio)
    raggio = np.interp(np.arange(72), pieni, raggio[pieni], period=72)
    raggio = sum(np.roll(raggio, k) for k in (-1, 0, 1)) / 3
    giri = np.r_[-0.35, np.arange(-0.14, 1.15, passo), 1.15]
    n = max(int(2 * math.pi * raggio.mean() / passo), 24)
    v, col = [], []
    r = np.random.default_rng(5)
    fasi = r.uniform(0, 6.283, 6)
    for d in giri:
        for j in range(n):
            a = j / n * 2 * math.pi
            R = np.interp(a / (math.pi / 36), np.arange(72), raggio, period=72) + d
            terra = 0.5 + 0.5 * math.sin(a)  # y positivo = verso terra
            mosso = sum(math.sin(a * (k + 2) + d * 3 * (k % 3) + fasi[k]) for k in range(6)) / 6
            e = max(d, 0)
            h = 0.05 + (0.05 + 0.13 * terra) * math.exp(-(e / 0.30) ** 2) * (1 + 0.7 * mosso) - 0.075 * (1 - terra) * math.exp(-((e - 0.10) / 0.13) ** 2) + 0.012 * mosso
            fine = min(max((e - 0.45) / 0.65, 0), 1)
            v.append((c[0] + math.cos(a) * R, c[1] + math.sin(a) * R, h * (1 - fine) - 0.06 * fine))
            bagnato = 0.22 + (0.40 + 0.38 * (1 - terra)) * math.exp(-(e / 0.28) ** 2) * (1 + 0.3 * mosso)
            col.append((0, min(bagnato, 1), 0.75 * math.exp(-e / 0.25), 1))
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(giri) - 1) for j in range(n)]
    s = bpy.data.meshes.new("s"); s.from_pydata(v, [], f)
    s.uv_layers.new(name="UVMap")
    s.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(col, np.float32).ravel())
    s.materials.append(bpy.data.materials.get("terreno") or bpy.data.materials.new("terreno"))
    for q in s.polygons:
        q.use_smooth = True
    a = bpy.data.objects.new("s", s); S.collection.objects.link(a)
    me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.ones(len(me.vertices) * 4, np.float32))
    with bpy.context.temp_override(active_object=o, selected_editable_objects=[o, a], selected_objects=[o, a]):
        bpy.ops.object.join()


for pietra, (nome, livelli) in PIETRE.items():
    o = carica(nome)
    if pietra == "affiora":  # via la sabbia scansionata attorno: resta il lastrone, che affonda nella sabbia vera
        b = bmesh.new(); b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < 0.22], context="VERTS")
        isole, viste = [], set()
        for v in b.verts:
            if v in viste:
                continue
            isola, coda = [], [v]
            viste.add(v)
            while coda:
                w = coda.pop(); isola.append(w)
                for e in w.link_edges:
                    u = e.other_vert(w)
                    if u not in viste:
                        viste.add(u); coda.append(u)
            isole.append(isola)
        isole.sort(key=len)
        bmesh.ops.delete(b, geom=[v for i in isole[:-1] for v in i], context="VERTS")
        b.to_mesh(o.data); b.free()
    v = np.array([a.co for a in o.data.vertices])
    sposta = -Vector(((v[:, 0].min() + v[:, 0].max()) / 2, 0 if pietra != "affiora" else (v[:, 1].min() + v[:, 1].max()) / 2, np.percentile(v[:, 2], 2)))
    for k, facce in enumerate(livelli):
        me = ridotta(o, facce)
        me.transform(Matrix.Translation(sposta))
        if pietra == "affiora":
            me.transform(Matrix.Translation((0, 0, -0.42 * me_alta(me))) @ Matrix.Rotation(math.radians(7), 4, "X"))
        else:
            chiudi(me, 2.2)
        me.uv_layers[0].name = "UVMap"
        if "Color" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["Color"])
        if pietra != "affiora":  # la tinta della rupe di fondo, per i bordi prolungati
            me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.tile(np.float32((0.8, 0.77, 0.71, 1)), len(me.vertices)))
        metti(f"{pietra}_l{k}", me, *([pietra] if pietra == "affiora" else [pietra, "rupe_fondo"]))
        if pietra == "affiora":
            colletto(S.objects[f"{pietra}_l{k}"], (0.07, 0.12, 0.25)[k])
    bpy.data.objects.remove(o)
    print(pietra, livelli, flush=True)

FORME = []
for nome in ("namaqualand_boulder_04", "namaqualand_boulder_05", "namaqualand_boulder_06"):
    o = carica(nome)
    q = []
    for facce in (230, 80, 26):
        me = ridotta(o, facce)
        p = np.array([a.co for a in me.vertices]); p -= (p.max(0) + p.min(0)) / 2; p /= np.abs(p).max(0)
        q.append((p, np.array([list(f.vertices)[:3] for f in me.polygons])))
    FORME.append(q)
    bpy.data.objects.remove(o)

TINTE = ((0.8, 0.8, 0.82), (1.1, 1.02, 0.92), (0.62, 0.62, 0.66), (1.25, 1.22, 1.15), (1.1, 0.86, 0.76))


def letto(nome, seme, lungo, largo, quante, grande, tondi):
    """Una fascia irregolare al piede della rupe: gruppi fitti, vuoti e pietre isolate mezze nella sabbia. Le grosse cadono per prime, le piccole riempiono; `tondi` 1 = ciottoli levigati dal mare, 0 = pietrame spigoloso."""
    r = np.random.default_rng(seme)
    passo = 0.014
    gy, gx = np.mgrid[-2.2 * largo:2.2 * largo:passo, -1.5 * lungo:1.5 * lungo:passo]
    quota = np.zeros(gx.shape, np.float32)
    nuclei = [(r.uniform(-0.8, 0.8) * lungo, r.normal(0, 0.3) * largo, r.uniform(0.10, 0.26) * lungo) for _ in range(6)]
    misure = np.sort(0.018 + grande * r.random(quante) ** 2.6)[::-1]
    livelli = [([], [], []) for _ in range(3)]
    for g in misure:
        nx, ny, ns = nuclei[int(r.integers(6))]
        sparsa = r.random() < 0.22
        x = r.uniform(-1.3, 1.3) * lungo if sparsa else r.normal(nx, ns)
        y = r.normal(0, 0.75) * largo if sparsa else r.normal(ny, min(ns, 0.45 * largo))
        x, y = float(np.clip(x, -1.35 * lungo, 1.35 * lungo)), float(np.clip(y, -1.9 * largo, 1.9 * largo))
        semi = g * np.array([r.uniform(0.85, 1.35), r.uniform(0.65, 1.0), r.uniform(0.40, 0.80)])
        dist = ((gx - x) ** 2 + (gy - y) ** 2) / (g * 0.85) ** 2
        sotto = dist < 1
        base = float(np.percentile(quota[sotto], 25)) if sotto.any() else 0.0
        z = base + semi[2] * (0.62 if base > 0.01 else r.uniform(0.05, 0.5))  # sulla sabbia affondano, chi piu' chi meno
        cima = z + semi[2] * 0.9 * np.sqrt(np.clip(1 - dist[sotto], 0, 1))
        quota[sotto] = np.maximum(quota[sotto], cima)
        giro = np.array(Matrix.Rotation(r.uniform(0, 6.283), 3, "Z") @ Matrix.Rotation(r.normal(0, 0.30), 3, "X"))
        tinta = np.array(TINTE[int(r.integers(5))]) * r.uniform(0.75, 1.1) / 1.5
        forma = FORME[int(r.integers(3))]
        for k in range(3):
            if k == 2 and g < 0.035:
                continue
            p, f = forma[k]
            fuori = p / np.linalg.norm(p, axis=1)[:, None]
            q = (p * (1 - 0.65 * tondi) + fuori * 0.65 * tondi) * semi
            vv, ff, cc = livelli[k]
            ff.append(f + sum(len(a) for a in vv))
            vv.append(q @ giro.T + (x, y, z))
            luce = np.clip(0.55 + (vv[-1][:, 2] - base) / (2 * semi[2]), 0.5, 1)  # in basso, fra una pietra e l'altra, e' scuro
            cc.append(tinta * luce[:, None])
    for k, (vv, ff, cc) in enumerate(livelli):
        me = bpy.data.meshes.new(nome); vv, ff, cc = map(np.concatenate, (vv, ff, cc))
        me.from_pydata(vv.tolist(), [], ff.tolist())
        me.uv_layers.new(name="UVMap")
        me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[np.clip(cc, 0, 1), np.ones(len(cc))].astype(np.float32).ravel())
        metti(f"{nome}_l{k}", me, "ciottolo_a")
        print(nome, k, len(ff), flush=True)


letto("ciottoli_a", 1, 1.7, 0.50, 430, 0.085, 1.0)
letto("ciottoli_b", 2, 1.0, 0.38, 210, 0.060, 1.0)
letto("pietrame_a", 3, 1.6, 0.50, 230, 0.200, 0.25)
letto("pietrame_b", 4, 0.9, 0.40, 110, 0.140, 0.25)
bpy.ops.export_scene.gltf(filepath=USCITA, export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_vertex_color="ACTIVE", export_tangents=False)
