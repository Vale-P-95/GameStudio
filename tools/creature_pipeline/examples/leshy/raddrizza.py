"""Il corpo della base guarda 21 gradi verso la sua destra (riferimento a tre quarti) mentre il volto guarda avanti: qui il corpo torna dritto.

Il volto e la barba non girano, il busto sì; tra collo e spalle la torsione è graduale. Serve allo scheletro, che è simmetrico, e alla camminata.

Uso: python raddrizza.py <leshy.glb> <uscita.glb> <uscita_pos.npy> <uscita_nor.npy>
"""
import os
import sys

import bpy
import numpy as np

modello, esce, fpos, fnor = sys.argv[1:5]
GRADI, ASSE, TESTA = 21.0, np.array([-0.01, 0.04]), 0.028            # gradi, perno (x, y Blender), metri che la testa torna al centro


def liscio(v, lo, hi):
    k = np.clip((v - lo) / (hi - lo), 0, 1)
    return k * k * (3 - 2 * k)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(modello))
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    m = np.array(o.matrix_world)
    n = len(o.data.vertices)
    v = np.empty(n * 3)
    o.data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    nv = np.zeros((n, 3))
    vi = np.empty(len(o.data.loops), int)
    o.data.loops.foreach_get("vertex_index", vi)
    cn = np.empty(len(vi) * 3)
    o.data.corner_normals.foreach_get("vector", cn)
    nv[vi] = cn.reshape(-1, 3) @ np.linalg.inv(m[:3, :3])
    x, a, z = v[:, 0], -v[:, 1], v[:, 2]
    if "Occhio" in o.name:
        w = np.ones(n)
    else:
        w = liscio(z, 1.68, 1.90)
        b = liscio(z, 1.42, 1.47) * liscio(a, 0.105 + (z - 1.45) * 0.1, 0.135 + (z - 1.45) * 0.1)
        b *= liscio(x, np.interp(z, [1.45, 1.75], [-0.10, -0.15]), np.interp(z, [1.45, 1.75], [-0.055, -0.115])) * (1 - liscio(x, np.interp(z, [1.45, 1.58, 1.75], [-0.012, -0.002, 0.075]), np.interp(z, [1.45, 1.58, 1.75], [0.004, 0.014, 0.115])))
        w = np.maximum(w, b)
    g = np.radians(GRADI) * (1 - w)
    c, s = np.cos(g), np.sin(g)
    # il davanti è -y: girare da (-sin, -cos) a (0, -1) è una rotazione positiva attorno a z
    p = v[:, :2] - ASSE
    q = np.stack([c * p[:, 0] - s * p[:, 1], s * p[:, 0] + c * p[:, 1]], 1) + ASSE
    q[:, 0] += TESTA * w
    v[:, :2] = q
    nv = np.stack([c * nv[:, 0] - s * nv[:, 1], s * nv[:, 0] + c * nv[:, 1], nv[:, 2]], 1)
    nv /= np.linalg.norm(nv, axis=1, keepdims=True).clip(1e-9)
    o.parent = None
    o.matrix_world.identity()
    o.data.vertices.foreach_set("co", v.ravel())
    o.data.update()
    o.data.normals_split_custom_set_from_vertices(nv.tolist())
for o in list(bpy.data.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(esce), export_format="GLB", export_yup=True)

# posizione e normale di ogni texel, per `tessuto.py`
o = bpy.data.objects["leshy"]
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 1
o.select_set(True)
bpy.context.view_layer.objects.active = o
nodi, legami = o.data.materials[0].node_tree.nodes, o.data.materials[0].node_tree.links
em, ge = nodi.new("ShaderNodeEmission"), nodi.new("ShaderNodeNewGeometry")
legami.new(em.outputs[0], next(k for k in nodi if k.type == "OUTPUT_MATERIAL").inputs[0])
for uscita, f in (("Position", fpos), ("Normal", fnor)):
    im = bpy.data.images.new(uscita, 4096, 4096, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.generated_color = (0, 0, 0, 0)
    t = nodi.new("ShaderNodeTexImage")
    t.image = im
    nodi.active = t
    legami.new(ge.outputs[uscita], em.inputs[0])
    bpy.ops.object.bake(type="EMIT", margin=0, use_clear=True)
    px = np.empty(4096 * 4096 * 4, np.float32)
    im.pixels.foreach_get(px)
    np.save(f, px.reshape(4096, 4096, 4)[::-1].astype(np.float16))
print("RESULT raddrizzato", GRADI)
