"""Scheletro del Sasabonsam: corpo a due gambe, tre dita e pollice per mano, tre uncini per piede e il ramo su cui siede.

I pesi nascono dal calore delle ossa (skill blender-character-rigging, `bind_mesh`), poi:
- il volto davanti a `volto` segue solo la testa, così la faccia non si deforma mai;
- ogni uncino è corno e resta rigido: conta un osso solo, scelto per vicinanza;
- un vertice della mano o del piede non prende mai l'altra gamba o il busto che gli passa accanto.
L'osso `perch` non tocca la pelle: dice al gioco di quanto si piega il ramo.

Uso: python rig_sasabonsam.py modello.glb sasabonsam_rig.json uscita.blend
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(QUI, "..", "..", "..", ".claude", "skills", "blender-character-rigging", "scripts")))
import bind_mesh

arg = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
with open(arg[1], encoding="utf-8") as f:
    conf = json.load(f)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(arg[0]))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
m = corpo.matrix_world.copy()
corpo.parent = None
corpo.matrix_world = m
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
corpo.select_set(True)
bpy.context.view_layer.objects.active = corpo
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.data.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o)

arm_d = bpy.data.armatures.new("Scheletro")
arm = bpy.data.objects.new("Scheletro", arm_d)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_d.edit_bones


def osso(nome, padre, a, b, deforma=True):
    o = eb.new(nome)
    o.head, o.tail = Vector(a), Vector(b)
    d = (o.tail - o.head).normalized()
    x = Vector((1, 0, 0))
    o.align_roll(x.cross(d) if abs(d.x) < 0.95 else Vector((0, 0, 1)))
    o.use_deform = deforma
    if padre:
        o.parent = eb[padre]


osso("root", None, (0, 0, 0), (0, -0.5, 0), False)
osso("perch", "root", (0, 0, 0), (0, 0, 0.4), False)
padre = "root"
for n, (a, b) in conf["centro"].items():
    osso(n, padre, a, b)
    padre = n
for lato, s in (("L", 1), ("R", -1)):
    for n, (p, a, b) in conf["arti"].items():
        k = np.array([s, 1, 1])
        osso(f"{n}.{lato}", p if p in conf["centro"] else f"{p}.{lato}", np.array(a) * k, np.array(b) * k)
bpy.ops.object.mode_set(mode="OBJECT")

esito = bind_mesh.run(armature="Scheletro", meshes=[corpo.name], method=conf.get("metodo", "auto"), limit=6, clean=0.003)
print("BIND", esito["meshes"])
nomi = [b.name for b in arm_d.bones if b.use_deform]
ix = {n: i for i, n in enumerate(nomi)}
V = np.empty(len(corpo.data.vertices) * 3)
corpo.data.vertices.foreach_get("co", V)
V = V.reshape(-1, 3)
W = np.zeros((len(V), len(nomi)))
gi = {g.index: g.name for g in corpo.vertex_groups}
for i, v in enumerate(corpo.data.vertices):
    for g in v.groups:
        if gi[g.group] in ix:
            W[i, ix[gi[g.group]]] = g.weight


def somma(w):
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def liscio(v, a, b):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def distanza(p, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = ((p - a) @ (b - a) / ((b - a) @ (b - a))).clip(0, 1)
    return np.linalg.norm(p - a - u[:, None] * (b - a), axis=1), u


W = somma(W)
# niente influenze tra parti che si sfiorano a riposo: mano e coscia, piede e piede
fam = {n: ("braccio" if n.split(".")[0] in ("upper_arm", "forearm", "hand") or n[:4] in ("fing", "thum") else "gamba" if n.split(".")[0] in ("thigh", "shin", "foot") or n[:4] == "hook" else "busto") + (n[-2:] if "." in n else "") for n in nomi}
F = np.array([fam[n] for n in nomi])
capo = {}
for f_ in np.unique(F):
    capo[f_] = W[:, F == f_].sum(1)
for lato, s in (("L", 1), ("R", -1)):
    br, ga = capo[f"braccio.{lato}"], capo[f"gamba.{lato}"]
    W[np.ix_(br > ga, F == f"gamba.{lato}")] = 0
    W[np.ix_(ga >= br, F == f"braccio.{lato}")] = 0
    altro = "R" if lato == "L" else "L"                              # oltre il mezzo solo l'inguine sfuma
    W[np.ix_(V[:, 0] * s < -0.12, F == f"gamba.{lato}")] = 0
    W[np.ix_(V[:, 0] * s < 0, F == f"braccio.{lato}")] = 0
W = somma(W)

# levigatura lungo la superficie
e = np.empty(len(corpo.data.edges) * 2, int)
corpo.data.edges.foreach_get("vertices", e)
e = e.reshape(-1, 2)
_, di = np.unique(np.round(V, 5), axis=0, return_inverse=True)       # sulle cuciture UV i vertici sono doppi
di = di.ravel()
from scipy.sparse import coo_matrix, diags

q = di[e]
n = di.max() + 1
A = coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 0]])), shape=(n, n)).tocsr()
A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
primo = np.zeros(n, int)
primo[di] = np.arange(len(di))


def leviga(w, giri):
    u = w[primo]
    for _ in range(giri):
        u = 0.5 * u + 0.5 * (A @ u)
    return u[di]


mani = np.isin(F, ["braccio.L", "braccio.R"]) & np.array([x[:4] in ("hand", "fing", "thum") for x in nomi])
piega = 1 - liscio(W[:, mani].sum(1), 0.3, 0.8)[:, None]             # le dita sono sottili: poca levigatura
W = leviga(W, 3) * (1 - piega) + leviga(W, 14) * piega
# volto rigido
k = 1 - liscio(V[:, 1], conf["volto"] - 0.0, conf["volto"] + 0.28)
k = k * (np.abs(V[:, 0]) < 0.6) * (V[:, 2] > 4.3)
W *= 1 - k[:, None]
W[:, ix["head"]] += k
# uncini rigidi: dalla radice in fuori comanda solo il loro osso
for lato, s in (("L", 1), ("R", -1)):
    for nome in ("hook_mid", "hook_out", "hook_back"):
        a, b = (np.array(p) * [s, 1, 1] for p in conf["arti"][nome][1:])
        u = (V - a) @ (b - a) / ((b - a) @ (b - a))
        vicino = (V[:, 2] < 0.52) & (V[:, 0] * s > 0.1) & (np.abs((V - a) @ np.cross((b - a) / np.linalg.norm(b - a), [0, 0, 1])) < 0.2)
        g = liscio(u, -0.02, 0.16) * vicino
        W *= 1 - g[:, None]
        W[:, ix[f"{nome}.{lato}"]] += g
        W[:, ix[f"{nome}.{lato}"]] *= np.where(vicino & (u > -0.35), 1, 0)
W = somma(W)
np.put_along_axis(W, np.argsort(-W, 1)[:, 4:], 0, 1)
W[W < 0.004] = 0
W = somma(W)
vuoti = W.sum(1) < 0.5
corpo.vertex_groups.clear()
for j, nome in enumerate(nomi):
    w = np.round(W[:, j], 3)
    g = corpo.vertex_groups.new(name=nome)
    for x in np.unique(w[w > 0]):
        g.add(np.where(w == x)[0].tolist(), float(x), "REPLACE")
if not any(x.type == "ARMATURE" for x in corpo.modifiers):
    corpo.modifiers.new("Armature", "ARMATURE").object = arm
corpo.name = "Sasabonsam"
ossa = list(arm_d.bones)
np.savez_compressed(
    os.path.splitext(arg[2])[0] + "_pesi.npz", W=W, nomi=np.array(nomi), V=V, ossa=np.array([b.name for b in ossa]),
    padri=np.array([b.parent.name if b.parent else "" for b in ossa]), teste=np.array([b.head_local for b in ossa]), code=np.array([b.tail_local for b in ossa]),
    lato=np.array([1.0, 0, 0]),
)  # fmt: skip
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg[2]))
print("RESULT", {"ossa": len(ossa), "vertici": len(V), "senza_pesi": int(vuoti.sum())})
