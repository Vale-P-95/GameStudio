"""Ginocchio tondo a ogni piega: python3 75_ginocchio_tondo.py wren_intero.glb uscita.glb
                              python3 75_ginocchio_tondo.py mossa.blend uscita.blend

Oltre i 90 gradi il ginocchio diventava una scatola con lo spigolo, dietro si apriva un buco sopra lo stivale e la stoffa bucava il
risvolto (segnalato da Valerio, 29/12). La causa era nei pesi: la stessa sfumatura davanti e dietro. Qui davanti la piega si distende su
quasi 18 cm e segue un arco; dietro si chiude in pochi centimetri, come una grinza vera, e la coscia arriva fino al risvolto. Braghe e stivale
usano la stessa regola dietro il polpaccio, cosi' il cuoio cede insieme alla stoffa e nessuno dei due buca l'altro. Vale anche per i LOD.
La spinta della rotula sta in `aiuti` di ../scheletro.py e in `bulge` di src/gameplay/player/limb_helpers.gd: si cambiano insieme.
"""

import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DAVANTI = (0.12, 0.055)  # metri sopra e sotto il ginocchio in cui la stoffa passa dalla coscia allo stinco
DIETRO = (0.035, 0.045)
MEZZO = (0.60, 0.25)  # quanto prende l'osso di mezzo, davanti e dietro
CEDE = 0.18  # quanto cede dietro il risvolto dello stivale


def liscia(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def pesi(braghe, pos, w, ossa, giunti):
    """Pesi densi nuovi (punti per ossa). giunti: lato -> anca, ginocchio, caviglia, in metri con z in alto."""
    w = w.copy()
    for lato, (anca, gin, cav) in giunti.items():
        n = {o: ossa.index(f"DEF-{o}.{lato}") for o in ("thigh", "thigh.tw3", "knee", "shin", "shin.tw1", "shin.tw2")}
        s = pos[:, 2] - gin[2]
        verso = np.where((s < 0)[:, None], (cav - gin) / (cav - gin)[2], (anca - gin) / (anca - gin)[2])
        dx, dy = (pos[:, :2] - gin[:2] - verso[:, :2] * s[:, None] - (0, 0.004)).T
        coseno = dy / np.maximum(np.hypot(dx, dy), 1e-6)  # -1 davanti, 1 dietro
        dietro = liscia((coseno * 0.5 + 0.25) / 0.6)
        cede = CEDE * liscia((coseno + 0.35) / 1.35) * liscia((s + 0.20) / 0.13)
        mia = pos[:, 0] * (1 if lato == "L" else -1) > 0
        if not braghe:
            z = mia & (s > -0.21)
            for o in ("thigh", "thigh.tw3", "knee"):
                w[z, n["shin"]] += w[z, n[o]]
                w[z, n[o]] = 0
            for o in ("shin", "shin.tw1", "shin.tw2"):
                w[z, n[o]] *= 1 - cede[z]
            w[z, n["knee"]] += cede[z]
            continue
        su, giu, mezzo = (a * (1 - dietro) + b * dietro for a, b in ((DAVANTI[0], DIETRO[0]), (DAVANTI[1], DIETRO[1]), MEZZO))
        t = liscia((su - s) / (su + giu))
        k = np.maximum(mezzo * 4 * t * (1 - t), cede * t)
        alla_coscia = np.minimum(k / 2, 1 - t)
        coscia, stinco = 1 - t - alla_coscia, np.maximum(t - k + alla_coscia, 0)
        q = np.clip((anca[2] - pos[:, 2]) / (anca[2] - gin[2]) * 3 - 2, 0, 1)
        h = np.clip(-s / (gin[2] - cav[2]) * 3, 0, 1)
        nuovo = np.zeros_like(w)
        for o, v in (("thigh", coscia * q), ("thigh.tw3", coscia * (1 - q)), ("knee", k), ("shin", stinco * (1 - h)), ("shin.tw1", stinco * h)):
            nuovo[:, n[o]] = v
        nuovo /= nuovo.sum(1, keepdims=True)
        passa = (liscia((DAVANTI[0] + 0.04 - s) / 0.04) * mia)[:, None]
        w = w * (1 - passa) + nuovo * passa
    np.put_along_axis(w, np.argsort(-w, 1)[:, 4:], 0, 1)
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def su_glb(entra, esce):
    g, vita = importlib.import_module("72_collo"), importlib.import_module("73_vita_braghe")
    j, dati = g.apri(entra)
    pelle = j["skins"][0]
    ossa = [j["nodes"][i]["name"] for i in pelle["joints"]]
    inv = np.asarray(g.leggi(j, dati, pelle["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
    teste = np.linalg.inv(inv)[:, :3, 3][:, [0, 2, 1]] * (1, -1, 1)
    giunti = {x: [teste[ossa.index(f"DEF-{o}.{x}")] for o in ("thigh", "shin", "foot")] for x in "LR"}
    for m in j["meshes"]:
        if not m["name"].startswith(("w_stivali", "w_braghe")):
            continue
        for p in m["primitives"]:
            a = {k: g.leggi(j, dati, p["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")}
            w = np.zeros((len(a["JOINTS_0"]), len(ossa)))
            for k in range(4):
                w[np.arange(len(w)), a["JOINTS_0"][:, k]] += a["WEIGHTS_0"][:, k]
            w /= w.sum(1, keepdims=True)
            x, y, z = a["POSITION"].T
            nuovi = pesi("braghe" in m["name"], np.column_stack([x, -z, y]), w, ossa, giunti)
            cambia = np.abs(nuovi - w).sum(1) > 1e-4
            i4, w4 = vita.quattro(nuovi)
            j4, p4 = a["JOINTS_0"].copy(), a["WEIGHTS_0"].copy()
            j4[cambia], p4[cambia] = i4[cambia], w4[cambia]
            p["attributes"]["JOINTS_0"] = g.aggiungi(j, dati, j4, "VEC4", 34962)
            p["attributes"]["WEIGHTS_0"] = g.aggiungi(j, dati, p4, "VEC4", 34962)
            print(f"{m['name']}: pesi nuovi su {cambia.sum()} punti di {len(w)}")
    g.salva(j, dati, esce)


def su_blend(entra, esce):
    bpy.ops.wm.open_mainfile(filepath=entra)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ossa = [b.name for b in rig.data.bones]
    giunti = {x: [np.array(rig.data.bones[f"DEF-{o}.{x}"].head_local) for o in ("thigh", "shin", "foot")] for x in "LR"}
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith(("w_stivali", "w_braghe")):
            continue
        verso = rig.matrix_world.inverted() @ o.matrix_world
        pos = np.array([verso @ v.co for v in o.data.vertices])
        nomi = {x.index: ossa.index(x.name) for x in o.vertex_groups if x.name in ossa}
        w = np.zeros((len(pos), len(ossa)))
        for v in o.data.vertices:
            for x in v.groups:
                if x.group in nomi:
                    w[v.index, nomi[x.group]] = x.weight
        w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        nuovi = pesi("braghe" in o.name, pos, w, ossa, giunti)
        cambia = np.flatnonzero(np.abs(nuovi - w).sum(1) > 1e-4)
        for i in cambia:
            for k in np.flatnonzero(np.abs(nuovi[i] - w[i]) > 1e-6):
                gruppo = o.vertex_groups.get(ossa[k]) or o.vertex_groups.new(name=ossa[k])
                if nuovi[i, k] > 0:
                    gruppo.add([int(i)], float(nuovi[i, k]), "REPLACE")
                else:
                    gruppo.remove([int(i)])
        print(f"{o.name}: pesi nuovi su {len(cambia)} punti di {len(pos)}")
    rotula(rig)
    bpy.ops.wm.save_as_mainfile(filepath=esce, compress=True)


def rotula(rig):
    """Nelle mosse gia' animate riscrive i fotogrammi dell'osso di mezzo con la spinta nuova."""
    if not (rig.animation_data and rig.animation_data.action):
        return
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    aiuti, sc = importlib.import_module("scheletro").aiuti, bpy.context.scene
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        aiuti(rig)
        for lato in "LR":
            rig.pose.bones[f"DEF-knee.{lato}"].keyframe_insert("location", frame=f)
    print(f"rotula: {sc.frame_end - sc.frame_start + 1} fotogrammi")


if __name__ == "__main__":
    (su_glb if sys.argv[1].endswith(".glb") else su_blend)(sys.argv[1], sys.argv[2])
