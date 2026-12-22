"""Quattro ali d'insetto con le nervature fatte di righe scritte, modellate a parte e attaccate alla schiena di una fata.

La sagoma è geometria (una griglia curva), la membrana è una texture con alfa: velo chiaro, bordo seppia sottile e, al posto
delle nervature, righe di una scrittura che non significa nulla, disegnate con tratti a caso da un seme fisso. Ogni ala è un
oggetto con l'origine alla radice, così si anima ruotandola.

Uso: blender -b --python-exit-code 1 --python ali_scritte.py -- corpo.glb uscita.glb ali.json [lato_texture=2048] [passi=36]

ali.json (lunghezze in frazioni dell'altezza della creatura, angoli in gradi, colori sRGB 0-1):
    nome, radice [x, altezza], velo, base (colore vicino alla radice),
    ali {Alta|Bassa: {lungo, largo, su, dietro, dz, picco (dove l'ala è più larga, 0-1), punta (dove inizia a chiudersi), righe, seme}}
"""
import json
import math
import os
import sys

import bpy
import cv2
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import CubicSpline

arg = sys.argv[sys.argv.index("--") + 1:]
IN, OUT = arg[:2]
conf = json.load(open(arg[2], encoding="utf-8"))
NOME, ALI, RADICE = conf["nome"], conf["ali"], conf["radice"]
TX = int(arg[3]) if len(arg) > 3 else 2048
PASSI = int(arg[4]) if len(arg) > 4 else 36

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
P = np.array([corpo.matrix_world @ v.co for v in corpo.data.vertices])
schiena = BVHTree.FromPolygons([Vector(v) for v in P], [p.vertices[:] for p in corpo.data.polygons])
zmin, H = P[:, 2].min(), np.ptp(P[:, 2])
xm = (P[:, 0].max() + P[:, 0].min()) / 2


def profilo(nome, s):
    """Bordo d'attacco e bordo d'uscita (in larghezze) lungo l'ala: stretta alla radice, tonda in punta."""
    punta = np.clip(1 - ((s - ALI[nome]["punta"]) / (1 - ALI[nome]["punta"])).clip(0) ** 2.4, 0, 1) ** .5
    largo = (.10 + .90 * np.sin(np.pi / 2 * np.clip(s / ALI[nome]["picco"], 0, 1)) ** 1.15) * punta
    sopra = .30 * largo + .10 * np.sin(np.pi * s)
    return sopra, sopra - largo


# segni corsivi inventati: punti di passaggio (x, y) con la linea di base a 0 e l'occhio a 1, più l'avanzamento
SEGNI = [
    ([(0, 0), (.45, .55), (.35, 1.0), (.05, .6), (.35, 0)], .75),                                   # occhiello
    ([(0, 0), (.15, .9), (.30, .1), (.50, 1.0), (.70, .1)], 1.0),                                  # due punte
    ([(0, 0), (.55, 1.4), (.45, 2.2), (.18, 1.5), (.30, .1)], .75),                                # asta alta
    ([(0, .1), (.20, 1.0), (.40, .9), (.45, 0), (.75, .05)], .95),                                 # arco
    ([(0, 1.0), (.10, .1), (.45, .1), (.55, 1.0), (.50, -.7), (.15, -1.0), (.30, -.2)], .95),      # coda sotto
    ([(0, 0), (.50, .95), (.15, .95), (.05, .3), (.40, 0), (.62, .7), (.70, 0)], 1.0),             # tondo
    ([(0, .2), (.40, .5), (.80, .15)], .85),                                                       # legatura lunga
]


def disegna(nome, seme, largo_reale):
    """Texture dell'ala: u lungo l'ala, v dal bordo d'uscita (0) al bordo d'attacco (1), in coordinate fisiche."""
    rng = np.random.default_rng(seme)
    K = 2
    w, h = TX * K, TX * K // 4
    s = np.linspace(0, 1, 400)
    so, sotto = profilo(nome, s)
    v0, v1 = sotto.min() - .03, so.max() + .03
    px = lambda a, b: np.stack([(.01 + .98 * np.asarray(a)) * w, (1 - (np.asarray(b) - v0) / (v1 - v0)) * h], -1)  # noqa: E731
    ink = np.zeros((h, w), np.uint8)

    def linea(a, b, spesso, valore=255):
        q = np.round(px(a, b) * 16).astype(np.int32)
        cv2.polylines(ink, [q.reshape(-1, 1, 2)], False, int(valore), max(1, round(spesso * w / 4096)), cv2.LINE_AA, 4)

    linea(s, so - .012, 26)
    linea(s, sotto + .012, 15)
    # nervature portanti: a ventaglio dalla radice
    quote = np.linspace(0, 1, ALI[nome]["righe"] + 1)
    apre = np.tanh(s / .16)
    riga = lambda q: so + (sotto - so) * (q * apre + .30 * (1 - apre))  # noqa: E731
    for i, q in enumerate(quote[1:-1]):
        fine = .97 - .10 * abs(q - .45)
        k = s <= fine
        linea(s[k], riga(q)[k], 11 if i else 15)
    # scrittura: una riga per spazio tra due nervature, parole di segni corsivi inventati, col tratto di un pennino
    for q in np.arange(.5, len(quote) - 1) / (len(quote) - 1):
        a = .17 + rng.uniform(0, .05)
        while a < .94 - .22 * abs(q - .45):
            alta = abs(np.interp(a, s, so) - np.interp(a, s, sotto)) / (len(quote) - 1) * np.interp(a, s, apre)
            corpo_ = alta * .30                                      # altezza delle lettere piccole
            tratti, x = [], 0.0
            for _ in range(rng.integers(3, 8)):
                g, passo = SEGNI[rng.integers(len(SEGNI))]
                g = np.array(g, float) * [rng.uniform(.9, 1.15), rng.uniform(.88, 1.1)]
                tratti.append(g + [x, 0])
                x += passo
            f = np.concatenate(tratti)
            n = np.arange(len(f))
            m = np.linspace(0, len(f) - 1, len(f) * 14)
            f = CubicSpline(n, f, axis=0)(m)
            f[:, 1] = 1 - f[:, 1]                                    # segni capovolti: nessuna lettera vera
            f[:, 0] += .22 * f[:, 1]                                 # inclinazione
            unit = corpo_ * largo_reale
            aa = a + f[:, 0] * unit
            bb = np.interp(aa, s, riga(q)) + corpo_ * (f[:, 1] - .55)
            for d in (-1, 0, 1):
                linea(aa + d * .0006, bb + d * .0032, 5)
            a += (x + rng.uniform(.7, 1.3)) * unit
    ink = cv2.resize(ink, (w // K, h // K), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    vv, uu = np.mgrid[0 : h // K, 0 : w // K]
    uu = (uu / (w // K) - .01) / .98
    velo = np.array(conf["velo"]) * (1 - .55 * np.clip(1 - uu / .28, 0, 1))[..., None] + np.array(conf["base"]) * (.55 * np.clip(1 - uu / .28, 0, 1))[..., None]
    seppia, oro = np.array([.29, .19, .13]), np.array([.72, .52, .20])
    tinta = seppia * (1 - .35 * uu[..., None].clip(0, 1)) + oro * .35 * uu[..., None].clip(0, 1)
    rgb = velo * (1 - ink[..., None]) + tinta * ink[..., None]
    base = .34 + .22 * np.clip(1 - uu / .35, 0, 1)
    return np.dstack([rgb, np.maximum(base, ink * .95)]), (v0, v1)


for nome, a_ in ALI.items():
    lungo, largo, su, dietro, dz = (a_[k] for k in ("lungo", "largo", "su", "dietro", "dz"))
    foto, (v0, v1) = disegna(nome, a_["seme"], largo / lungo)
    h, w = foto.shape[:2]
    im = bpy.data.images.new(f"T_{NOME}_Ala_{nome}", w, h, alpha=True)
    im.pixels.foreach_set(foto[::-1].astype(np.float32).ravel())
    im.pack()
    mat = bpy.data.materials.new(f"M_{NOME}_Ala_{nome}")
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .35
    t = mat.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    mat.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    mat.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    s = (1 - np.cos(np.linspace(0, np.pi, PASSI + 1))) / 2
    s[-1] = .9995
    so, sotto = profilo(nome, s)
    M = max(PASSI // 5, 4)
    for lato, segno in (("R", -1), ("L", 1)):
        vs, uvs, fs = [], [], []
        for i, a in enumerate(s):
            for c in range(M + 1):
                q = sotto[i] + (so[i] - sotto[i]) * c / M
                onda = .018 * math.sin(math.pi * a) + .010 * math.sin(6 * math.pi * c / M) * a * (1 - a) * 2
                vs.append((segno * a * lungo * H, onda * H, q * largo * H))
                uvs.append((.01 + .98 * a, (q - v0) / (v1 - v0)))
        for i in range(PASSI):
            for c in range(M):
                j = i * (M + 1) + c
                f = (j, j + M + 1, j + M + 2, j + 1)
                fs.append(f if segno < 0 else f[::-1])
        m = bpy.data.meshes.new(f"{NOME}_Ala_{nome}_{lato}")
        m.from_pydata(vs, [], fs)
        lay = m.uv_layers.new(name="UVMap")
        for lo in m.loops:
            lay.data[lo.index].uv = uvs[lo.vertex_index]
        m.materials.append(mat)
        for p in m.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(m.name, m)
        bpy.context.scene.collection.objects.link(o)
        x, z = segno * RADICE[0], RADICE[1] + dz
        # la schiena è il primo punto che un raggio incontra venendo da dietro
        colpo = schiena.ray_cast(Vector((xm + x * H, 9, zmin + z * H)), Vector((0, -1, 0)))[0]
        y = colpo.y - .004 * H
        mondo = (
            Matrix.Translation(Vector((xm + x * H, y, zmin + z * H)))
            @ Matrix.Rotation(segno * math.radians(dietro), 4, "Z")
            @ Matrix.Rotation(-segno * math.radians(su), 4, "Y")
        )
        o.parent = corpo
        o.matrix_parent_inverse = corpo.matrix_world.inverted()
        o.matrix_world = mondo
        print("ala", o.name, "radice", [round(q, 4) for q in mondo.translation], "facce", len(m.polygons))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT", len(bpy.data.objects))
