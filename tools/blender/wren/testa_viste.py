"""Viste di una testa GLB con luce, scala e inquadratura uguali per ogni generatore, per confrontarle con la tavola.

    python tools/blender/wren/testa_viste.py MODELLO.glb CARTELLA NOME GIRO ALTEZZA_TESTA luce,creta,colore fronte,profilo,...

GIRO: gradi attorno alla verticale perche' il naso guardi verso -Y. ALTEZZA_TESTA: cima-mento divisa per tutto il busto.
"luce" azzera metallo e tinta speculare: Hunyuan le esporta alterate e la pelle esce grigia con gli occhi neri.
"colore" mostra la sola texture: se differisce da "luce", il render sta leggendo male le mappe.
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

TESTA = .655    # altezza cima-mento comune a tutti, in unita' di scena
# angolo, larghezza inquadrata, quota del centro, pixel
VISTE = {"fronte": (0, 1.08, .5, 700), "trequarti_sx": (45, 1.08, .5, 700), "profilo_sx": (90, 1.08, .5, 700), "trequarti_dx": (-45, 1.08, .5, 700),
         "profilo_dx": (-90, 1.08, .5, 700), "nuca": (180, 1.08, .5, 700), "volto": (0, .50, .62, 1000), "occhi": (0, .26, .69, 1000)}


def carica(glb, giro, altezza):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    pezzi = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in pezzi:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pezzi[0]
    if len(pezzi) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.data.transform(Matrix.Rotation(math.radians(giro), 4, "Z") @ o.matrix_world)
    o.parent, o.matrix_world = None, Matrix()
    v = np.empty(len(o.data.vertices) * 3, "f")
    o.data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    basso, alto = v.min(0), v.max(0)
    k = TESTA / altezza / (alto[2] - basso[2])
    testa = v[v[:, 2] > basso[2] + .55 * (alto[2] - basso[2])]
    c = (testa.min(0) + testa.max(0)) / 2
    o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-c[0], -c[1], 1 / k - alto[2])))   # cima della testa a quota 1
    print(glb, "triangoli", len(o.data.polygons), "texture", [(i.name, tuple(i.size)) for i in bpy.data.images])
    return o


def prepara(mat, modo):
    t = mat.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    esce = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    if modo == "colore":
        e = t.nodes.new("ShaderNodeEmission")
        if b.inputs["Base Color"].is_linked:
            t.links.new(b.inputs["Base Color"].links[0].from_socket, e.inputs[0])
        t.links.new(e.outputs[0], esce.inputs[0])
        return
    t.links.new(b.outputs[0], esce.inputs[0])
    for nome, valore in (("Metallic", 0), ("Specular Tint", (1, 1, 1, 1)), ("Specular IOR Level", .4)):
        for legame in list(b.inputs[nome].links):
            t.links.remove(legame)
        b.inputs[nome].default_value = valore


def principale(glb, uscita, nome, giro, altezza, modi, viste):
    o = carica(glb, giro, altezza)
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    fondo = sc.world.node_tree.nodes["Background"]
    fondo.inputs[0].default_value = (1, 1, 1, 1)      # il grigio scuro di Blender annerisce tutte le teste
    r = sc.render
    r.engine, r.film_transparent, r.use_persistent_data = "CYCLES", True, True
    sc.cycles.use_denoising, sc.cycles.max_bounces = True, 3
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.type = "ORTHO"
    sole = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sole.data.angle, sole.parent = .4, cam
    for x in (cam, sole):
        sc.collection.objects.link(x)
    sc.camera = cam
    veri = list(o.data.materials)
    creta = bpy.data.materials.new("creta")
    creta.use_nodes = True
    creta.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.42, .42, .42, 1)
    creta.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
    for modo in modi:
        for i, m in enumerate(veri):
            o.data.materials[i] = creta if modo == "creta" else m
            if modo != "creta":
                prepara(m, modo)
        sc.cycles.samples = 4 if modo == "colore" else 12
        di_lato = modo == "creta"
        fondo.inputs[1].default_value = .02 if di_lato else .72
        sole.data.energy = 2.6 if di_lato else .85
        sole.rotation_euler = (math.radians(-35 if di_lato else -30), math.radians(-30 if di_lato else -12), 0)
        for v in viste:
            gradi, largo, quota, px = VISTE[v]
            a = math.radians(gradi)
            d = Vector((math.sin(a), -math.cos(a), 0))
            cam.location, cam.data.ortho_scale = Vector((0, 0, quota)) + d * 3, largo
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            r.resolution_x = r.resolution_y = px
            r.filepath = f"{uscita}/{nome}_{modo}_{v}.png"
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    principale(a[0], a[1], a[2], float(a[3]), float(a[4]), a[5].split(","), a[6].split(","))
