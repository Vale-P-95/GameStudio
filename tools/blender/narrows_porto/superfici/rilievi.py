"""Rilievi veri modellati in Blender e fotografati dall'alto: denti di cane, gomena di canapa, ferro battuto.

    python3 rilievi.py CARTELLA_USCITA [denti|gomena] [--lato 1024]

Serve Blender come modulo (pip install bpy==5.3.1) o `blender -b -P rilievi.py -- ...`. Zero crediti.
Ogni pezzo sta in una piastrella che si ripete: ciò che esce da un lato rientra dall'altro. Scrive NOME.npy
con tre canali: altezza in metri, un numero a caso per pezzo, quale parte del pezzo è.
"""

import sys
from pathlib import Path

import bpy
import numpy as np


def maglia(nome, punti, facce, dati):
    """dati: (n, 2), numero a caso e parte; l'altezza è la z del punto."""
    m = bpy.data.meshes.new(nome)
    m.from_pydata([], [], [])
    m.vertices.add(len(punti))
    m.vertices.foreach_set("co", punti.astype(np.float32).ravel())
    m.loops.add(facce.size)
    m.loops.foreach_set("vertex_index", facce.astype(np.int32).ravel())
    m.polygons.add(len(facce))
    m.polygons.foreach_set("loop_start", np.arange(0, facce.size, 4, dtype=np.int32))
    m.update(calc_edges=True)
    dice = m.attributes.new("dice", "FLOAT_VECTOR", "POINT")
    dice.data.foreach_set("vector", np.column_stack([punti[:, 2], dati]).astype(np.float32).ravel())
    o = bpy.data.objects.new(nome, m)
    bpy.context.scene.collection.objects.link(o)
    m.materials.append(materiale())
    return o


def materiale():
    if "dice" in bpy.data.materials:
        return bpy.data.materials["dice"]
    mat = bpy.data.materials.new("dice")
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    a = t.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "dice"
    e = t.nodes.new("ShaderNodeEmission")
    u = t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(a.outputs["Vector"], e.inputs["Color"])
    t.links.new(e.outputs[0], u.inputs["Surface"])
    return mat


def fotografa(nome, largo, lato, uscita):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", 12
    s.cycles.use_denoising = s.cycles.use_adaptive_sampling = False
    s.cycles.max_bounces = 0
    s.render.resolution_x = s.render.resolution_y = lato
    s.render.film_transparent = True
    s.view_settings.view_transform = "Raw"
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_mode, s.render.image_settings.color_depth = "RGB", "32"
    c = bpy.data.objects.new("occhio", bpy.data.cameras.new("occhio"))
    c.data.type, c.data.ortho_scale = "ORTHO", largo
    c.location = (largo / 2, largo / 2, 1)
    s.collection.objects.link(c)
    s.camera = c
    strada = Path(uscita) / f"{nome}.exr"
    s.render.filepath = str(strada)
    bpy.ops.render.render(write_still=True)
    f = bpy.data.images.load(str(strada))
    f.colorspace_settings.name = "Non-Color"
    d = np.empty(lato * lato * 4, np.float32)
    f.pixels.foreach_get(d)
    d = d.reshape(lato, lato, 4)[::-1, :, :3].copy()  # prima riga in alto, come nelle immagini
    strada.unlink()
    np.save(Path(uscita) / f"{nome}.npy", d)
    print(nome, d.reshape(-1, 3).min(0), d.reshape(-1, 3).max(0))


def quadri(righe, colonne, chiuso=True):
    i, j = np.mgrid[0 : righe - 1, 0 : colonne if chiuso else colonne - 1]
    k = (j + 1) % colonne
    return np.stack([i * colonne + j, i * colonne + k, (i + 1) * colonne + k, (i + 1) * colonne + j], -1).reshape(-1, 4)


def ripeti(punti, facce, dati, largo, raggio, centro):
    """Le copie che servono perché la piastrella continui oltre il bordo."""
    fuori = []
    for dx in (-largo, 0, largo):
        for dy in (-largo, 0, largo):
            x, y = centro[0] + dx, centro[1] + dy
            if -raggio < x < largo + raggio and -raggio < y < largo + raggio:
                fuori.append((punti + [dx, dy, 0], facce, dati))
    return fuori


def unisci(pezzi):
    base, p, f, d = 0, [], [], []
    for a, b, c in pezzi:
        p.append(a), f.append(b + base), d.append(c)
        base += len(a)
    return np.concatenate(p), np.concatenate(f), np.concatenate(d)


def denti(lato, uscita, largo=0.4):
    """Balani: coni tronchi di sei piastre, stretti a colonie, larghi da 3 a 17 mm."""
    caso = np.random.default_rng(7)
    giri, passi = 36, 11
    ang = np.linspace(0, 2 * np.pi, giri, endpoint=False)
    # profilo dal piede alla bocca, poi giù dentro: raggio, altezza, parte (0 fianco, 1 labbro, 2 dentro)
    prof = np.array([[1, 0, 0], [0.97, 0.10, 0], [0.86, 0.32, 0], [0.74, 0.56, 0], [0.62, 0.78, 0], [0.53, 0.93, 0.3],
                     [0.48, 1.0, 1], [0.43, 0.95, 1.3], [0.38, 0.70, 2], [0.25, 0.52, 2], [0.02, 0.60, 1.7]])
    facce = quadri(passi, giri)
    gruppi = caso.random((26, 2)) * largo
    messi, pezzi = [], []
    for giro, (quanti, da, a) in enumerate([(330, 0.0052, 0.0086), (1000, 0.0036, 0.0060), (3600, 0.0014, 0.0038)]):
        for _ in range(quanti):
            for _ in range(16):
                g = gruppi[caso.integers(len(gruppi))]
                c = (g + caso.normal(0, 0.045 + 0.02 * giro, 2)) % largo if caso.random() < 0.5 else caso.random(2) * largo
                r = caso.uniform(da, a)
                if messi:
                    m = np.array(messi)
                    q = np.abs(m[:, :2] - c)
                    q = np.minimum(q, largo - q)
                    if (np.hypot(*q.T) < (m[:, 2] + r) * 0.80).any():
                        continue
                messi.append([*c, r])
                piastre = 1 + 0.07 * np.abs(np.sin(3 * ang + caso.uniform(0, 6))) ** 0.4 - 0.05
                coste = 1 + 0.045 * np.sin(ang * caso.integers(15, 24) + caso.uniform(0, 6))
                ovale = 1 + caso.uniform(0, 0.22) * np.cos(2 * (ang - caso.uniform(0, 3.14)))
                rag = r * prof[:, :1] * ovale * np.where(prof[:, 2:] < 1.5, piastre * coste, 1 + 0.25 * np.cos(2 * ang))
                alto = r * caso.uniform(0.55, 1.05) * prof[:, 1:2] * (1 + 0.10 * np.sin(6 * ang + caso.uniform(0, 6)) * (prof[:, 1:2] > 0.7))
                pende = caso.normal(0, 0.12, 2)
                x, y = rag * np.cos(ang), rag * np.sin(ang)
                z = alto + x * pende[0] + y * pende[1]
                punti = np.stack([x + c[0] + pende[0] * alto, y + c[1] + pende[1] * alto, z + 0.0003], -1).reshape(-1, 3)
                dati = np.column_stack([np.full(len(punti), caso.random()), np.repeat(prof[:, 2], giri)])
                pezzi += ripeti(punti, facce, dati, largo, r * 1.5, c)
                break
    maglia("denti", *unisci(pezzi))
    fotografa("denti", largo, lato, uscita)
    print("balani", len(messi))


def gomena(lato, uscita, largo=0.16):
    """La gomena srotolata: tre legnoli a 45 gradi, ognuno di sedici filacce attorte al contrario, più i peli."""
    caso = np.random.default_rng(5)
    pezzi = []
    lungo = largo * np.sqrt(2)
    fianco = largo / 3 / np.sqrt(2)
    verso, lato_v = np.array([1, 1]) / np.sqrt(2), np.array([-1, 1]) / np.sqrt(2)
    grosso, filo, filacce = fianco * 0.50, fianco * 0.115, 16
    t = np.linspace(-0.25, 1.25, 260)
    ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    facce = quadri(len(t), len(ang))
    numeri = caso.random((3, filacce))
    for k in range(-3, 5):
        for i in range(filacce):
            giro = -2 * np.pi * 2 * t + 2 * np.pi * i / filacce
            storto = 1 + 0.03 * np.sin(2 * np.pi * (t * 3 + numeri[k % 3, i]))
            cx, cz = np.sin(giro) * grosso * storto, np.cos(giro) * grosso * storto
            asse = np.outer(t * lungo, verso) + np.outer(cx + (k + 0.5) * fianco, lato_v)
            spessore = filo * (1 + 0.16 * np.sin(2 * np.pi * (t * 5 + numeri[k % 3, i] * 9)))
            fuori = np.stack([np.sin(giro), np.cos(giro)], -1)
            lungo_lato = np.stack([np.cos(giro), -np.sin(giro)], -1)
            sez = (fuori[:, None] * np.cos(ang)[None, :, None] + lungo_lato[:, None] * np.sin(ang)[None, :, None]) * spessore[:, None, None]
            xy = asse[:, None] + sez[..., :1] * lato_v
            p = np.concatenate([xy, (cz[:, None] + sez[..., 1])[..., None]], -1).reshape(-1, 3)
            dati = np.column_stack([np.full(len(p), numeri[k % 3, i]), np.full(len(p), 0.0)])
            pezzi.append((p, facce, dati))
    # peli di canapa che sfuggono: quasi lungo la cima
    for _ in range(170):
        c, n = caso.random(2) * largo, 14
        s = np.linspace(0, caso.uniform(0.006, 0.022), n)
        a = caso.normal(0, 0.45) + np.cumsum(caso.normal(0, 0.10, n))
        x = np.cumsum(np.cos(a)) * (s[1] - s[0])
        y = np.cumsum(np.sin(a)) * (s[1] - s[0])
        z = grosso + filo + 0.0002 + 0.0012 * np.sin(np.linspace(0, np.pi, n))
        r = caso.uniform(0.00005, 0.00010)
        bordo = np.array([[-1, 0], [1, 0]]) * r
        p = np.stack([np.stack([x - np.sin(a) * b[0], y + np.cos(a) * b[0], z], -1) for b in bordo], 1).reshape(-1, 3) + [*c, 0]
        pezzi += ripeti(p, quadri(n, 2, False), np.column_stack([np.full(len(p), caso.random()), np.full(len(p), 1.0)]), largo, 0.03, c)
    maglia("gomena", *unisci(pezzi))
    fotografa("gomena", largo, lato, uscita)


if __name__ == "__main__":
    argomenti = [a for a in sys.argv[1:] if not a.startswith("-")] if "--" not in sys.argv else sys.argv[sys.argv.index("--") + 1 :]
    lato = int(sys.argv[sys.argv.index("--lato") + 1]) if "--lato" in sys.argv else 1024
    scelti = [a for a in argomenti[1:] if a in ("denti", "gomena")] or ["denti", "gomena"]
    for nome in scelti:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        globals()[nome](lato, argomenti[0])
