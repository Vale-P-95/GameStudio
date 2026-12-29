"""tavola_scheletro.py: tavola di controllo dello scheletro, ricavata dal modello.

Uso: tavola_scheletro.py personaggio.blend cartella
Scrive il corpo in grigio da tre lati e per le mani (PNG) e le ossa proiettate sugli stessi pixel (scheletro.json):
le misure sono quelle vere del modello, non un disegno. La tavola si compone con tavola_scheletro_componi.py.
"""

import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

blend, dove = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=blend)
s = bpy.context.scene
rig = bpy.data.objects["Wren"]
for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]:
    bpy.data.objects.remove(o)
s.render.engine = "CYCLES"
s.cycles.samples = 20
s.cycles.use_denoising = True
s.cycles.max_bounces = 2
s.cycles.transparent_max_bounces = 40
s.render.film_transparent = True
s.view_settings.view_transform = "Standard"
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
creta = bpy.data.materials.new("creta")
creta.use_nodes = True
creta.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.42, 0.44, 1)
creta.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
for o in bpy.data.objects:
    if o.type == "MESH":
        for q in o.material_slots:
            q.material = creta
cam = bpy.data.cameras.new("c")
cam.type = "ORTHO"
co = bpy.data.objects.new("c", cam)
s.collection.objects.link(co)
s.camera = co
perno = bpy.data.objects.new("p", None)
s.collection.objects.link(perno)
for p, e, d in (((-1.6, -3.0, 2.8), 95, 1.6), ((2.4, -2.4, 1.4), 40, 2.0)):
    luce = bpy.data.lights.new("l", "AREA")
    luce.energy, luce.size = e, d
    o = bpy.data.objects.new("l", luce)
    o.location = p
    o.rotation_euler = (Vector((0, 0, 1)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    o.parent = perno
    s.collection.objects.link(o)
ossa = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
VISTE = {  # angolo, centro, altezza inquadrata, larghezza e altezza in pixel
    "fronte": (0, (0, 0, 0.86), 1.80, 1120, 1800),
    "lato": (90, (0, 0, 0.86), 1.80, 760, 1800),
    "retro": (180, (0, 0, 0.86), 1.80, 1120, 1800),
    "mano_palmo": (180, (0.405, 0, 0.850), 0.24, 760, 900),
    "mano_lato": (62, (0.405, 0.01, 0.850), 0.24, 620, 900),
}
esito = {}
K = rig.data.get("scala_corpo", 1.0)
for nome, (ang, c, alt, W, H) in VISTE.items():
    c, alt = Vector(c) * K, alt * K
    a = np.radians(ang)
    avanti, destra = Vector((np.sin(a), -np.cos(a), 0)), Vector((np.cos(a), np.sin(a), 0))
    co.location = c + avanti * 5
    co.rotation_euler = (np.pi / 2, 0, a)
    perno.rotation_euler[2] = a
    cam.ortho_scale = alt * max(1, W / H)
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.filepath = f"{dove}/{nome}.png"
    bpy.ops.render.render(write_still=True)
    k = H / alt
    pr = lambda p: [W / 2 + (p - c).dot(destra) * k, H / 2 - (p.z - c.z) * k, (p - c).dot(avanti)]
    esito[nome] = {n: [pr(h), pr(t)] for n, (h, t) in ossa.items()}

# quanto ogni giuntura e' al centro della sua sezione: distanza dalla superficie nelle quattro direzioni
dg = bpy.context.evaluated_depsgraph_get()
vs, fs = [], []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name in ("wren_capelli", "w_borsa") or "pendente" in o.name:
        continue
    b = len(vs)
    vs += [o.matrix_world @ v.co for v in o.data.vertices]
    fs += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
albero = BVHTree.FromPolygons(vs, fs)


def fuori(p, d):
    """Ultima superficie incontrata andando dal punto verso l'esterno, entro 16 cm."""
    q, tot, ultimo = p.copy(), 0.0, None
    while tot < 0.16:
        h = albero.ray_cast(q, d, 0.16 - tot)
        if h[0] is None:
            break
        tot += h[3]
        ultimo = tot
        q = h[0] + d * 1e-4
        tot += 1e-4
    return None if ultimo is None else round(ultimo * 100, 1)


GIUNTURE = {"spalla": "DEF-upper_arm", "gomito": "DEF-forearm", "polso": "DEF-hand", "anca": "DEF-thigh", "ginocchio": "DEF-shin", "caviglia": "DEF-foot"}
mis = {}
for g, osso in GIUNTURE.items():
    h, t = ossa[osso + ".L"]
    asse = (t - h).normalized()
    if g == "caviglia":
        asse = Vector((0, 0, 1))
    dy = (Vector((0, 1, 0)) - asse * asse.y).normalized()
    dx = asse.cross(dy).normalized()
    dx *= 1 if dx.x > 0 else -1
    mis[g] = {"davanti": fuori(h, -dy), "dietro": fuori(h, dy), "esterno": fuori(h, dx), "interno": fuori(h, -dx)}
lung = lambda n: round((ossa[n][1] - ossa[n][0]).length * 100, 1)
esito["centro"] = mis
esito["lunghezze"] = {k: lung(v) for k, v in {"braccio": "DEF-upper_arm.L", "avambraccio": "DEF-forearm.L", "coscia": "DEF-thigh.L", "gamba": "DEF-shin.L"}.items()}
json.dump(esito, open(f"{dove}/scheletro.json", "w"))
print(json.dumps(mis), esito["lunghezze"])
