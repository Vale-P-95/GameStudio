"""Viste della spada di gioco nella stessa impaginazione della tavola 4-spada.png, dai GLB reimportati.

    python tools/blender/wren/spada_viste.py CARTELLA_GLB CARTELLA_DI_USCITA [larghezza] [tavola.png] [nomi...]

Scrive modello.jpg (come la tavola), le viste singole e, se c'e' la tavola, confronto.jpg.
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

P = .95 / 1091 / (3840 / 1900)   # metri per pixel della tavola intera
W, H = 3840, 2160
# orientamenti: colonne = dove vanno x, y, z del modello (X destra, Y alto, Z verso la camera)
FRONTE = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
RETRO = ((0, -1, 0), (0, 0, -1), (1, 0, 0))
TAGLIO = ((0, 0, -1), (0, 1, 0), (1, 0, 0))
SU = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))     # lama verso l'alto
FONDO = (.60, .535, .505)
# dettagli: riquadro sulla tavola, orientamento, quota al centro (dal piano della guardia), larghezza inquadrata, scarto, pezzo
DETTAGLI = {
    "guardia": ((22, 1532, 780, 2120), SU, .016, .186, 0, "spada"),
    "lama": ((803, 1532, 1538, 2120), SU, .606, .086, 0, "spada"),
    "acciaio": ((1561, 1532, 2300, 2120), FRONTE, .440, .050, .010, "spada"),
    "manico": ((2324, 1532, 3060, 2120), FRONTE, -.090, .088, 0, "spada"),
    "pomo": ((3084, 1532, 3818, 2120), FRONTE, -.222, .088, 0, "spada"),
}


def carica(cartella):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pezzi = {}
    for nome, f in (("spada", "wpn_wren_sword.glb"), ("fodero", "wpn_wren_scabbard.glb")):
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f"{cartella}/{f}")
        nuovi = [o for o in bpy.data.objects if o not in prima]
        pezzi[nome] = next(o for o in nuovi if o.type == "MESH")
        print(f, "reimportato:", len(pezzi[nome].data.polygons), "triangoli, nodi", [(o.name, tuple(round(v, 4) for v in o.location)) for o in nuovi if o.type == "EMPTY"],
              "scatola", [round(v, 4) for v in pezzi[nome].dimensions], [(i.name, i.size[:]) for i in bpy.data.images])
        pezzi[nome].hide_render = True
    return pezzi


def posa(o, righe, x, y, quota0, scala=1.0, alto=0.0):
    """Mette una copia: quota0 = quota del modello che cade nel punto (x, y) in metri."""
    c = o.copy()
    c.hide_render = False
    bpy.context.scene.collection.objects.link(c)
    m = Matrix(righe).transposed().to_4x4()
    c.matrix_world = Matrix.Translation((x, y, alto)) @ Matrix.Scale(scala, 4) @ m @ Matrix.Translation((0, 0, -quota0))
    return c


def scena(campioni):
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    n, l = sc.world.node_tree.nodes, sc.world.node_tree.links
    # cielo da studio: piu' chiaro in alto nell'immagine, dove stanno le luci della tavola
    t, s, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(t.outputs["Generated"], s.inputs[0])
    l.new(s.outputs[1], r.inputs[0])
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.0, (.30, .275, .26, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .75, (1.0, .96, .92, 1)
    l.new(r.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = .74
    sc.render.engine = "CYCLES"
    if os.environ.get("FILI"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["FILI"])
    sc.cycles.samples, sc.cycles.use_denoising = campioni, True
    sc.view_settings.view_transform = "Standard"
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    c.data.type = "ORTHO"
    c.location = (0, 0, 2)
    sc.collection.objects.link(c)
    sc.camera = c
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    piano = bpy.context.object
    m = bpy.data.materials.new("fondo")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*FONDO, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    piano.data.materials.append(m)
    for pos, en, dim in (((-.5, 1.15, 1.25), 21, .60), ((.9, .5, 1.6), 6, 1.0)):
        a = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
        a.data.energy, a.data.size, a.location = en, dim, pos
        a.rotation_mode = "QUATERNION"
        a.rotation_quaternion = Vector(pos).to_track_quat("Z", "Y")
        sc.collection.objects.link(a)
    return sc, c


def scatta(sc, c, x, y, largo, px, py, file):
    c.location = (x, y, 2)
    c.data.ortho_scale = largo if px >= py else largo * py / px
    sc.render.resolution_x, sc.render.resolution_y = px, py
    sc.render.filepath = file
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(file)
    a = np.empty(px * py * 4, "f")
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(py, px, 4)


def salva(a, file):
    im = bpy.data.images.new("t", a.shape[1], a.shape[0])
    im.pixels.foreach_set(a.astype("f").ravel())
    im.filepath_raw, im.file_format = file, "JPEG" if file.endswith("jpg") else "PNG"
    im.save(quality=93) if file.endswith("jpg") else im.save()


def principale(glb, uscita, largo=1920, tavola=None, solo=()):
    os.makedirs(uscita, exist_ok=True)
    pezzi = carica(glb)
    sp, fo = pezzi["spada"], pezzi["fodero"]
    sc, c = scena(int(os.environ.get("CAMPIONI", 96)))
    s = largo / W
    # punto sulla tavola -> metri, con lo zero al centro
    def m(px, py):
        return (px - W / 2) * P, (H / 2 - py) * P
    # nel GLB della spada lo zero e' alla mano: la guardia (zero dei profili) sta a +0,05; nel fodero lo zero e' la bocca
    meta = (407 + 1498) / 2 * .95 / 1091 - 690 * .95 / 1091 + .05
    cx = (825 + 3030) / 2
    copie = []
    for orient, py, alto in ((FRONTE, 237, .021), (TAGLIO, 550, .087), (RETRO, 855, .021)):
        copie.append(posa(sp, orient, *m(cx, py), meta, 1, alto))
    ks = .793
    zero = .0965                        # la spada nel fodero: SwordSocket
    x, y = m(94, 1251)
    copie.append(posa(sp, FRONTE, x, y, -.195, ks, .0215 * ks))
    copie.append(posa(fo, FRONTE, x, y, -.195 - zero, ks, .0215 * ks))
    x, y = m(2121, 1258)
    copie.append(posa(fo, RETRO, x, y, 0, 1.0, .0135))
    tela = np.ones((H * largo // W, largo, 4), "f")
    if not solo or "tavola" in solo:
        tela = scatta(sc, c, 0, 0, W * P, largo, H * largo // W, f"{uscita}/_intera.png")
        alt = tela.shape[0]
        for nome, (y0, y1, x0, x1) in {"fronte": (20, 450, 780, 3080), "taglio": (480, 620, 780, 3080), "spada-nel-fodero": (1060, 1440, 60, 1960), "fodero-retro": (1080, 1440, 2080, 3780)}.items():
            salva(tela[alt - int(y1 * s):alt - int(y0 * s), int(x0 * s):int(x1 * s)], f"{uscita}/{nome}.png")
        os.remove(f"{uscita}/_intera.png")
    for o in copie:
        o.hide_render = True
    for nome, ((x0, y0, x1, y1), orient, quota, w, scarto, _) in DETTAGLI.items():
        if solo and nome not in solo:
            continue
        o = posa(sp, orient, 0, 0, quota + .05, 1, .024)
        px, py = int((x1 - x0) * s), int((y1 - y0) * s)
        f = max(1, float(os.environ.get("DETTAGLIO", 1100)) / px)           # il file singolo e' piu' grande del riquadro
        a = scatta(sc, c, 0, scarto, w, int(px * f), int(py * f), f"{uscita}/dettaglio-{nome}.png")
        o.hide_render = True
        iy, ix = np.linspace(0, a.shape[0] - 1, py).astype(int), np.linspace(0, a.shape[1] - 1, px).astype(int)
        basso = tela.shape[0] - int(y1 * s)
        tela[basso:basso + py, int(x0 * s):int(x0 * s) + px] = a[iy][:, ix]
    salva(tela, f"{uscita}/modello.jpg")
    if tavola:
        im = bpy.data.images.load(tavola)
        im.scale(largo, tela.shape[0])
        t = np.empty(tela.size, "f")
        im.pixels.foreach_get(t)
        salva(np.concatenate([t.reshape(tela.shape), np.ones((tela.shape[0], 12, 4), "f"), tela], 1), f"{uscita}/confronto.jpg")


if __name__ == "__main__":
    a = sys.argv[1:]
    principale(os.path.abspath(a[0]), os.path.abspath(a[1]), int(a[2]) if len(a) > 2 else 1920, a[3] if len(a) > 3 else None, a[4:])
