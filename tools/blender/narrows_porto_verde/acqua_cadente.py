"""L'acqua che cade nel porto: scolo della banchina, gronda e vasca degli orti, sorgente della loggia.

    python3 acqua_cadente.py USCITA.glb

Un solo modello in coordinate del porto. Ogni getto è un tubo tondo che segue la caduta vera (velocità all'uscita più gravità): si
assottiglia come si assottiglia l'acqua quando accelera. Nella UV c'è il tempo di caduta, non la lunghezza, così lo shader fa
scendere le strozzature alla velocità dell'acqua. I veli sono stesi a raggi sulla pietra già costruita, le pozze stanno al livello
che la riva consente, i cerchi e gli spruzzi nascono dove il getto arriva.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).resolve().parent
sys.path[:0] = [str(QUI.parent / "narrows_porto" / "zone"), str(QUI.parent / "narrows_porto")]
import innesta as inn  # noqa: E402
import loggia_interno as lo  # noqa: E402
import orti  # noqa: E402

AMBIENTI = QUI.parents[2] / "assets/art/environments"
G = 9.81
caso = np.random.default_rng(31)


def maglia(nome, v, f, materiale, uv=None, uv2=None, normali=None):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(np.asarray(v, float).tolist(), [], [tuple(map(int, q)) for q in f])
    giri = np.array([l.vertex_index for l in me.loops])
    for strato, q in (("UVMap", uv if uv is not None else np.asarray(v)[:, :2]), ("UV2", uv2)):
        if q is not None:
            me.uv_layers.new(name=strato).data.foreach_set("uv", np.asarray(q, np.float32)[giri].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if normali is not None:
        me.normals_split_custom_set_from_vertices(np.asarray(normali, float).tolist())
    me.materials.append(bpy.data.materials.get(materiale) or bpy.data.materials.new(materiale))
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)


def pietra(file, nome, materiali):
    """La pietra di un modello del gioco, per stenderci sopra l'acqua (assi di Blender)."""
    g, corpo = inn.leggi(AMBIENTI / file)
    v, f, base = [], [], 0
    nodo = next(n for n in g["nodes"] if n.get("name") == nome)
    for p in g["meshes"][nodo["mesh"]]["primitives"]:
        if g["materials"][p["material"]]["name"] not in materiali:
            continue
        q = np.frombuffer(inn.fetta(g, corpo, p["attributes"]["POSITION"])[0], "<f4").reshape(-1, 3)
        tipo = "<u4" if g["accessors"][p["indices"]]["componentType"] == 5125 else "<u2"
        v.append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1))
        f.append(np.frombuffer(inn.fetta(g, corpo, p["indices"])[0], tipo).reshape(-1, 3).astype(int) + base)
        base += len(q)
    return BVHTree.FromPolygons(np.concatenate(v).tolist(), np.concatenate(f).tolist())


def getto(nome, bocca, arrivo_z, esce, raggio, apre, lati=14):
    """`bocca`: dove l'acqua lascia la pietra; `esce`: velocità in avanti (verso -y); `apre`: quanto è larga sul labbro (m)."""
    dura = math.sqrt(2 * (bocca[2] - arrivo_z) / G)
    n = max(int((bocca[2] - arrivo_z) / 0.014), 30)
    t = np.linspace(0, 1, n) ** 0.75 * dura
    asse = np.stack([0 * t + bocca[0], bocca[1] - esce * t, bocca[2] - G * t ** 2 / 2], 1)
    corre = np.hypot(esce, G * t)
    r = raggio * np.sqrt(esce / corre) * (1 - 0.12 * t / dura)  # la portata è la stessa: più veloce, più sottile
    piatto = np.exp(-t / 0.05)  # sul labbro è una lingua larga, poi la tensione la chiude a corda
    largo, alto = r * (1 - piatto) + apre * piatto, r * (1 - piatto) + 0.007 * piatto
    avanti = np.stack([0 * t, -esce / corre, -G * t / corre], 1)
    lato = np.array([1.0, 0, 0])
    sopra = np.cross(avanti, lato)
    a = np.linspace(0, 2 * math.pi, lati + 1)
    v, norm, uv, uv2 = [], [], [], []
    for i in range(n):
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]
        v.append(asse[i] + lato * c * largo[i] + sopra[i] * s * alto[i])
        m = lato * c / largo[i] + sopra[i] * s / alto[i]
        norm.append(m / np.linalg.norm(m, axis=1, keepdims=True))
        uv.append(np.stack([a / (2 * math.pi), 0 * a + 1 - t[i]], 1))
        uv2.append(np.stack([0 * a + t[i] / dura, 0 * a + 1 - min(largo[i], alto[i])], 1))
    k = lati + 1
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(lati)]
    maglia("getto_" + nome, np.concatenate(v), f, "getto_acqua", np.concatenate(uv), np.concatenate(uv2), np.concatenate(norm))
    return asse[-1]


def spruzzi(nome, dove, quanti):
    """Goccioline: quattro punti nello stesso posto, lo shader li apre e li lancia. UV l'angolo, UV2 due numeri a caso."""
    semi = np.repeat(caso.random((quanti, 2)), 4, 0)
    v = np.tile(dove, (quanti * 4, 1)) + np.tile([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], (quanti, 1)) * 0.3
    uv = np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (quanti, 1))
    maglia("spruzzi_" + nome, v, np.arange(quanti * 4).reshape(-1, 4), "spruzzi_acqua", uv, semi, np.tile((0, 0, 1.0), (quanti * 4, 1)))


def cerchi(nome, dove, raggio):
    n = 32
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    giro = np.stack([np.cos(a), np.sin(a)], 1)
    v = np.r_[[dove + (0, 0, 0.003)], np.c_[giro * raggio, 0 * a + 0.003] + dove]
    maglia("cerchi_" + nome, v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], "cerchi_acqua", np.r_[[(0.5, 0.5)], giro * 0.5 + 0.5], np.full((n + 1, 2), raggio))


def velo(nome, sasso, x, orlo, da_dentro, in_basso, largo, materiale="velo_acqua", colonne=25):
    """Acqua che scavalca l'orlo e scende aderente: raggi dall'alto sull'orlo, poi di fronte sulla parete."""
    righe_x = np.linspace(x - largo / 2, x + largo / 2, colonne)
    file_ = []
    for y in np.arange(da_dentro, -0.1, -0.005):
        colpi = [sasso.ray_cast(Vector((u, orlo + y, in_basso + 2)), Vector((0, 0, -1)))[0] for u in righe_x]
        if None in colpi or (file_ and min(q.z for q in colpi) < min(q.z for q in file_[-1]) - 0.03):
            break  # oltre lo spigolo: da qui la parete si prende di fronte
        file_.append(colpi)
    cime = np.array([q.z for q in file_[-1]]) - 0.008  # ogni colonna scende dal suo orlo: in una tacca sono diversi
    for k in np.linspace(0, 1, int((cime.max() - in_basso) / 0.016)):
        zz = cime * (1 - k) + in_basso * k
        colpi = [sasso.ray_cast(Vector((u, orlo - 0.07, z)), Vector((0, 1, 0)))[0] for u, z in zip(righe_x, zz)]
        # sotto il piede della pietra l'acqua continua a piombo
        file_.append([q or Vector((prima.x, prima.y, z)) for q, prima, z in zip(colpi, file_[-1], zz)])
    p = np.array([[tuple(q) for q in riga] for riga in file_])
    liscio = p.copy()
    for _ in range(2):  # l'acqua non entra in ogni buco dello scalpello
        liscio[1:-1] = (liscio[:-2] + 2 * liscio[1:-1] + liscio[2:]) / 4
        liscio[:, 1:-1] = (liscio[:, :-2] + 2 * liscio[:, 1:-1] + liscio[:, 2:]) / 4
    giu, lato = np.gradient(liscio, axis=0), np.gradient(liscio, axis=1)
    m = np.cross(giu, lato)
    m /= np.linalg.norm(m, axis=2, keepdims=True)
    m *= np.sign((m * np.array([0, -1, 1.0])).sum(2, keepdims=True))
    sotto = np.maximum(((p - liscio) * m).sum(2, keepdims=True), 0)
    liscio += m * (sotto + 0.004)
    righe, c = liscio.shape[:2]
    passi = np.linalg.norm(np.diff(liscio, axis=0), axis=2).mean(1)
    lungo = np.r_[0, np.cumsum(passi)]
    uv = np.stack([np.tile(np.linspace(0, 1, c), righe), 1 - np.repeat(lungo, c)], 1)
    uv2 = np.stack([np.tile((np.linspace(0, 1, c) - 0.5) * largo, righe), 1 - np.repeat(lungo / lungo[-1], c)], 1)
    f = [(i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1) for i in range(righe - 1) for j in range(c - 1)]
    maglia("velo_" + nome, liscio.reshape(-1, 3), f, materiale, uv, uv2, m.reshape(-1, 3))


def specchio(nome, x0, x1, y0, y1, z):
    maglia("pozza_" + nome, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], "pozza")


def rigagnolo(nome, linea, larghi, alti):
    """Acqua lungo il solco: più larga del solco, dove la sabbia è più alta la copre."""
    linea = np.asarray(linea, float)
    d = np.gradient(linea, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    fianco = np.stack([-d[:, 1], d[:, 0]], 1) * np.asarray(larghi)[:, None]
    z = np.asarray(alti)[:, None]
    v = np.stack([np.c_[linea - fianco, z], np.c_[linea + fianco, z]], 1).reshape(-1, 3)
    maglia("pozza_" + nome, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::-1] for i in range(len(linea) - 1)], "pozza")


def main(uscita):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # lo scolo della banchina: cade nel solco che si è scavato e corre alla pozza grande
    x = 16.5
    fine = getto("scolo", (x, -0.352, 0.893), -0.004, 0.55, 0.050, 0.085)
    spruzzi("scolo", fine, 130)
    cerchi("scolo", fine, 0.62)
    # il fondo sotto il getto sta fino a 6 cm piu' giu' della sabbia attorno: l'acqua lo riempie fin quasi all'orlo
    specchio("conca", 15.5, 17.7, -1.62, -0.12, -0.004)
    rigagnolo("scolo", [(16.58, -1.62), (16.66, -2.0), (16.78, -2.5), (17.1, -3.2), (17.45, -3.75)],
              [0.40, 0.28, 0.26, 0.30, 0.34], [-0.004, -0.012, -0.022, -0.034, -0.041])
    # la gronda degli orti nella sua vasca, e il trabocco dalla tacca
    _, _, y0, _, _, alto = orti.VASCA
    livello = alto - 0.075
    fine = getto("gronda", (orti.FILO_X, orti.MURO_Y - 0.36, orti.Q + 1.842), livello, 0.42, 0.054, 0.062)
    spruzzi("gronda", fine, 150)
    cerchi("gronda", fine, 0.36)
    velo("tacca", pietra("narrows_porto/orti.glb", "Vasca", ("pietra", "lastra", "pietra_licheni")), orti.TACCA, y0, 0.13, orti.Q + 0.03, 0.50, "velo_vasca")
    # la sorgente della loggia: vasca piena fino all'orlo, acqua che scavalca e va nel canale
    m, z = lo.M, lo.Z
    pieno = z + 0.728
    fine = getto("loggia", (m, lo.D - 0.655, z + 1.232), pieno, 0.45, 0.032, 0.040)
    spruzzi("loggia", fine, 70)
    cerchi("loggia", fine, 0.34)
    specchio("loggia", m - 0.9, m + 0.9, lo.VASCA + 0.09, lo.D - 0.02, pieno)
    specchio("canale", m - 0.13, m + 0.13, 10.72, lo.VASCA + 0.02, lo.SUOLO - 0.022)
    velo("loggia", pietra("narrows_porto/loggia_interno.glb", "LoggiaAcqua", ("pietra",)), m, lo.VASCA, 0.13, lo.SUOLO - 0.025, 0.46)
    for o in bpy.data.objects:
        o.data.calc_loop_triangles()
    print({o.name: len(o.data.loop_triangles) for o in bpy.data.objects}, flush=True)
    bpy.ops.export_scene.gltf(filepath=uscita, export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE", export_tangents=False)


if __name__ == "__main__":
    main(sys.argv[1])
