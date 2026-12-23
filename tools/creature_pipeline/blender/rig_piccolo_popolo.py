"""Scheletro da gioco per leprecauni e fate: corpo a due gambe più le parti che si muovono da sole.

Ossa del corpo: root, hips, spine, chest, neck, head e per lato shoulder, upper_arm, forearm, hand, fingers, thigh, shin, foot, toe.
Ossa secondarie, scelte nel file .json della creatura: zaino, pancia, catene (barba, treccia, falde), corona di gonna, punte di baffi;
occhi, ali e accessori si agganciano da soli dai nomi degli oggetti. Le animazioni le muovono con una molla (`clip_piccolo_popolo.py`).

I punti del file .json sono in metri: [x verso la sua sinistra, avanti, alto]; il lato destro si specchia. Se `avanti` è null si prende il centro
del volume in quel punto. Per una versione ricavata (`base` + `forma`) i punti si spostano come i vertici vicini, quindi basta il file della base.

Pesi: calore delle ossa (`bind_mesh` della skill blender-character-rigging), poi le zone rigide e le catene si scrivono sopra per regione.

Con una bocca aperta da `apri_bocca.py` (ingresso .blend) si aggiungono le ossa jaw e tongue; gli anelli `Splendor_N` hanno ossa ring_NN.

Uso: blender -b --python-exit-code 1 --python rig_piccolo_popolo.py -- modello.glb punti.json uscita.blend [uscita.glb] [--base base.glb]
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from scipy.spatial import cKDTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(QUI, "..", "..", "..", ".claude", "skills", "blender-character-rigging", "scripts")))
import bind_mesh

arg = sys.argv[sys.argv.index("--") + 1 :]
BASE = None
if "--base" in arg:
    k = arg.index("--base")
    BASE = arg[k + 1]
    del arg[k : k + 2]
with open(arg[1], encoding="utf-8") as f:
    conf = json.load(f)


def liscio(v, a, b):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


CB = None


def carica(percorso):
    prima = set(bpy.data.objects)
    if percorso.endswith(".blend"):                                  # uscita di apri_bocca.py
        with bpy.data.libraries.load(os.path.abspath(percorso)) as (da, a):
            a.objects = da.objects
        for o in a.objects:
            bpy.context.scene.collection.objects.link(o)
    else:
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(percorso))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    bpy.context.view_layer.update()
    corpo = max((o for o in nuovi if o.type == "MESH" and "_Accessori" not in o.name and "_Bocca" not in o.name), key=lambda o: len(o.data.polygons))
    return corpo, nuovi


def punti(o):
    """Vertici in (x, avanti, alto) metri."""
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", v)
    m = np.array(o.matrix_world)
    v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    return v * [1, -1, 1]


def tinta(o):
    """Colore della texture ai vertici, 0-1 in sRGB."""
    nodi = o.data.materials[0].node_tree.nodes
    im = next(n for n in nodi if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node
    while im.type != "TEX_IMAGE":                                    # si risale fino alla texture
        im = next(q_.links[0].from_node for q_ in im.inputs if q_.is_linked)
    im = im.image
    L, A_ = im.size
    px = np.empty(L * A_ * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(A_, L, 4)[..., :3]
    g_ = max(1, L // 1024)
    px = px[: A_ // g_ * g_, : L // g_ * g_].reshape(A_ // g_, g_, L // g_, g_, 3).mean((1, 3))
    uv_ = np.empty(len(o.data.loops) * 2)
    o.data.uv_layers.active.data.foreach_get("uv", uv_)
    v_ = np.empty(len(o.data.loops), int)
    o.data.loops.foreach_get("vertex_index", v_)
    i_ = (uv_.reshape(-1, 2) * [px.shape[1], px.shape[0]]).astype(int) % [px.shape[1], px.shape[0]]
    C_ = np.zeros((len(o.data.vertices), 3))
    C_[v_] = px[i_[:, 1], i_[:, 0]]
    return C_


bpy.ops.wm.read_factory_settings(use_empty=True)
if BASE:
    b, nuovi = carica(BASE)
    VB = punti(b)
    CB = tinta(b) if conf.get("braccia") == "taglio" else None
    for o in nuovi:
        bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
corpo, tutti = carica(arg[0])
V = punti(corpo)
if not BASE:
    VB = V
H = np.ptp(VB[:, 2])


def centro(x, z, r):
    """Centro del volume lungo l'asse avanti-dietro nel punto (x, z)."""
    m = np.hypot(VB[:, 0] - x, VB[:, 2] - z) < r
    a = VB[m, 1]
    return float((np.percentile(a, 3) + np.percentile(a, 97)) / 2)


def punto(p, raggio=None):
    x, a, z = p
    return np.array([x, centro(x, z, raggio or 0.022 * H) if a is None else a, z], float)


if BASE:
    albero = cKDTree(VB)

    def sposta(p):
        """Porta un punto della base sulla forma nuova: media degli spostamenti dei vertici vicini, pesata con la distanza."""
        d, i = albero.query(p, 400)
        s = d[0] + 0.02 * H
        w = np.exp(-((d / s) ** 2))
        return p + (w[:, None] * (V[i] - VB[i])).sum(0) / w.sum()
else:

    def sposta(p):
        return p


# --- ossa ---
G = {k: punto(p) for k, p in conf["giunti"].items()}
CORPO = [("hips", "root", "hips", "spine"), ("spine", "hips", "spine", "chest"), ("chest", "spine", "chest", "neck"), ("neck", "chest", "neck", "head"), ("head", "neck", "head", "cima")]
ARTI = [
    ("shoulder", "chest", "spalla", "braccio"), ("upper_arm", "shoulder", "braccio", "gomito"), ("forearm", "upper_arm", "gomito", "polso"),
    ("hand", "forearm", "polso", "nocche"), ("fingers", "hand", "nocche", "dita"),
    ("thigh", "hips", "anca", "ginocchio"), ("shin", "thigh", "ginocchio", "caviglia"), ("foot", "shin", "caviglia", "avampiede"), ("toe", "foot", "avampiede", "punta"),
]  # fmt: skip
arm_d = bpy.data.armatures.new("Scheletro")
arm = bpy.data.objects.new("Scheletro", arm_d)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_d.edit_bones
B = lambda p: Vector((p[0], -p[1], p[2]))


def osso(nome, padre, a, b, deforma=True, gia=False):
    a, b = (np.asarray(a, float), np.asarray(b, float)) if gia else (sposta(np.asarray(a, float)), sposta(np.asarray(b, float)))
    o = eb.new(nome)
    o.head, o.tail = B(a), B(b)
    if o.length < 1e-4 * H:
        o.tail = o.head + Vector((0, 0, 0.02 * H))
    d = (o.tail - o.head).normalized()
    x = Vector((1, 0, 0))
    o.align_roll(x.cross(d) if abs(d.x) < 0.95 else Vector((0, 0, 1)))
    o.use_deform = deforma
    if padre:
        o.parent = eb[padre]
    return o


osso("root", None, [0, 0, 0], [0, 0.12 * H, 0], False, True)
for n, p, a, b in CORPO:
    osso(n, p, G[a], G[b])
for lato, s in (("L", 1), ("R", -1)):
    for n, p, a, b in ARTI:
        k = np.array([s, 1, 1])
        osso(f"{n}.{lato}", p if p in ("chest", "hips") else f"{p}.{lato}", G[a] * k, G[b] * k)
corpo_ossa = {b.name for b in eb if b.use_deform}
LATO = np.array([1.0, 0, 0])                                         # asse su cui gira la mandibola
if "bocca_lato" in corpo:
    LATO = np.array(corpo["bocca_lato"])
    LATO = LATO * np.sign(LATO[0])
    pj = np.array(corpo["bocca_perno"], float)
    ment = np.array(conf["bocca"]["mento"][0], float)
    osso("jaw", "head", pj, [pj[0] + 0.0, ment[2:4].mean() * 0.5 + pj[1] * 0.5, ment[5]], True, True)
    av = np.array([LATO[1], LATO[0], 0])                                # avanti della testa, che può essere girata
    osso("tongue", "jaw", pj + av * 0.35 * conf["bocca"]["lingua"]["lunga"] - [0, 0, 0.3 * conf["bocca"]["pavimento"]], pj + av * 1.3 * conf["bocca"]["lingua"]["lunga"] - [0, 0, 0.3 * conf["bocca"]["pavimento"]], True, True)

# secondarie: solo osso, i pesi si scrivono dopo
sec = []                                                             # (nome, funzione dei pesi sui vertici)
P = VB                                                               # le regioni si leggono sulla base: stessi vertici


def cassa(c, sf, centro=False):
    """Peso 1 dentro il riquadro [x0, x1, a0, a1, z0, z1] (x in valore assoluto se x0 >= 0), sfumato ai bordi.

    `centro`: pieno fino alla mezzeria, senza sfumatura verso x = 0 (labbra di una bocca verticale)."""
    x = np.abs(P[:, 0]) if c[0] >= 0 else P[:, 0]
    w = np.ones(len(P))
    for q, lo, hi in ((x, c[0], c[1]), (P[:, 1], c[2], c[3]), (P[:, 2], c[4], c[5])):
        w *= (1 if centro and q is x else liscio(q, lo - sf, lo + sf)) * (1 - liscio(q, hi - sf, hi + sf))
    return w


def maschera(voce):
    w = np.zeros(len(P))
    for c in voce["zone"]:
        w = np.maximum(w, cassa(c, voce.get("sfuma", 0.01 * H), voce.get("centro", False)))
    for c in voce.get("esclusi", []):
        w *= 1 - cassa(c, voce.get("sfuma", 0.01 * H))
    if "semi" in voce:                                               # solo i pezzi che, dentro la zona, sono attaccati a questi punti
        w *= attaccati(w > 0, np.array(voce["semi"], float))
    return w


def attaccati(dentro, semi):
    """Vertici che si raggiungono dai semi camminando sulla superficie senza uscire da `dentro`: il piede vicino alla clava resta fuori."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    e = np.empty(len(corpo.data.edges) * 2, int)
    corpo.data.edges.foreach_get("vertices", e)
    u = np.unique(np.round(P / H, 6), axis=0, return_inverse=True)[1].ravel()
    k = dentro[e.reshape(-1, 2)].all(1)
    e = u[e.reshape(-1, 2)[k]]
    pezzo = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(u.max() + 1,) * 2), False)[1][u]
    q = np.where(dentro)[0]
    return np.isin(pezzo, pezzo[q[cKDTree(P[q]).query(semi)[1]]]) & dentro


for v in conf.get("rigide", []):                                     # zaino, pancia, orecchie: un osso, una zona
    if v.get("specchio"):
        for lato, s in (("L", 1), ("R", -1)):
            k = np.array([s, 1, 1])
            osso(f"{v['osso']}.{lato}", v["padre"].replace("$", lato), punto(v["da"]) * k, punto(v["a"]) * k)
            sec.append((f"{v['osso']}.{lato}", maschera(v) * liscio(P[:, 0] * s, -0.002 * H, 0.002 * H) * v.get("forza", 1)))
    else:
        osso(v["osso"], v["padre"], punto(v["da"]), punto(v["a"]))
        sec.append((v["osso"], maschera(v) * v.get("forza", 1)))
for v in conf.get("catene", []):                                     # barba, treccia, falde: i pesi scorrono lungo la catena
    for lato, s in (("L", 1), ("R", -1)) if v.get("specchio") else ((None, 1),):
        q = np.array([punto(p) for p in v["punti"]]) * [s, 1, 1]
        m = maschera(v)
        if lato:
            m = m * liscio(P[:, 0] * s, -0.002 * H, 0.002 * H)
        nomi = [f"{v['osso']}_{i + 1:02d}" + (f".{lato}" if lato else "") for i in range(len(q) - 1)]
        for i, n in enumerate(nomi):
            osso(n, v["padre"] if i == 0 else nomi[i - 1], q[i], q[i + 1])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        best, t = np.full(len(P), 1e9), np.zeros(len(P))
        for i in range(len(q) - 1):
            d = q[i + 1] - q[i]
            k = (((P - q[i]) @ d) / (d @ d)).clip(0 if i else -1, 1)
            e = np.linalg.norm(P - (q[i] + k[:, None] * d), axis=1)
            u = e < best
            best[u], t[u] = e[u], (L[i] + k * (L[i + 1] - L[i]))[u]
        t = t / L[-1] * len(nomi)                                    # 0..n lungo la catena
        entra = liscio(t, 0, v.get("entrata", 0.35))
        for i, n in enumerate(nomi):
            # rampa tra il centro di un osso e il successivo
            c = i + 0.5
            w = np.interp(t, [c - 1, c, c + 1], [0, 1, 0]) if 0 < i < len(nomi) - 1 else np.where(t < c, 1.0, np.interp(t, [c, c + 1], [1, 0])) if i == 0 else np.interp(t, [c - 1, c], [0, 1])
            if len(nomi) == 1:
                w = np.ones(len(P))
            sec.append((n, m * entra * w))
if "gonna" in conf:                                                  # corona di ossa attorno ai fianchi
    v = conf["gonna"]
    n, z0, z1 = v["ossa"], v["alto"], v["basso"]
    cx = np.array([0, v["avanti"]])
    r0, r1 = v["raggio_alto"], v["raggio_basso"]
    ang = np.arctan2(P[:, 0], P[:, 1] - cx[1])
    r = np.hypot(P[:, 0], P[:, 1] - cx[1])
    m = 1 - liscio(P[:, 2], z1 + (z0 - z1) * 0.55, z0)
    for lato in (1, -1):                                             # fuori dalle gambe
        g = np.array([G["anca"], G["ginocchio"], G["caviglia"]]) * [lato, 1, 1]
        gx = np.interp(P[:, 2], g[::-1, 2], g[::-1, 0])
        ga = np.interp(P[:, 2], g[::-1, 2], g[::-1, 1])
        d = np.hypot(P[:, 0] - gx, P[:, 1] - ga)
        rg = v["gamba"]
        m = m * liscio(d, rg * 0.92, rg * 1.25)
    m = m * (P[:, 2] > v.get("fondo", z1 - 0.05 * H))
    for c in v.get("esclusi", []):
        m = m * (1 - cassa(c, v.get("sfuma", 0.006 * H)))
    passo = 2 * np.pi / n
    for i in range(n):
        th = i * passo
        su = np.array([np.sin(th) * r0[0], cx[1] + np.cos(th) * r0[1], z0])
        giu = np.array([np.sin(th) * r1[0], cx[1] + np.cos(th) * r1[1], z1])
        osso(f"skirt_{i + 1:02d}", "hips", su, giu)
        d = np.abs((ang - th + np.pi) % (2 * np.pi) - np.pi) / passo
        sec.append((f"skirt_{i + 1:02d}", m * (1 - liscio(d, 0, 1)).clip(0)))
for b in eb:
    if b.name not in corpo_ossa:
        b.use_deform = b.use_deform and b.name != "root"

# --- occhi, ali, accessori: oggetti a parte, un osso ciascuno (o più, per gli accessori) ---
altri = [o for o in tutti if o.type == "MESH" and o is not corpo]
rigidi = {}
for o in altri:
    q = punti(o)
    c = (q.min(0) + q.max(0)) / 2
    if "_Occhio_" in o.name:
        lato = "L" if c[0] > 0 else "R"
        osso(f"eye.{lato}", "head", c, c + [0, 0.05 * H, 0], True, True)
        rigidi[o.name] = f"eye.{lato}"
    elif o.name.startswith("Splendor_"):
        r = np.array(o.matrix_world.translation) * [1, -1, 1]
        nome = f"ring_{int(o.name.split('_')[1].split('.')[0]):02d}"
        osso(nome, "root" if nome == "ring_07" else "hips", r, r + [0, 0.1 * H, 0], True, True)
        rigidi[o.name] = nome
    elif "_Ala_" in o.name:
        lato = "L" if c[0] > 0 else "R"
        nome = ("wing_high." if "Alta" in o.name else "wing_low.") + lato
        r = np.array(o.matrix_world.translation) * [1, -1, 1]
        lon = q[np.argmax(np.linalg.norm(q - r, axis=1))]
        osso(nome, "chest", r, lon, True, True)
        rigidi[o.name] = nome


def isole(o):
    n = len(o.data.vertices)
    e = np.empty(len(o.data.edges) * 2, int)
    o.data.edges.foreach_get("vertices", e)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    # nel glTF i vertici si dividono sulle cuciture: si riuniscono per posizione
    q = punti(o)
    _, di = np.unique(np.round(q / H, 5), axis=0, return_inverse=True)
    di = di.ravel()
    e = di[e.reshape(-1, 2)]
    m = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(di.max() + 1,) * 2)
    return connected_components(m, False)[1][di], n


pesi_acc = {}
pelle_acc = []                                                       # pezzi che seguono la pelle sotto di loro
acc = next((o for o in altri if "_Accessori" in o.name), None)
if acc is not None:
    q = punti(acc)
    isola, n = isole(acc)
    pezzo = np.zeros(n, int)
    if "pezzo" in acc.data.attributes:
        acc.data.attributes["pezzo"].data.foreach_get("value", pezzo)
    alzate = np.zeros(n)                                             # "alza": metri in più, per lasciare spazio al cappello che si china
    for v in conf.get("accessori", {}).get(acc.name.split("_Accessori")[0], []):
        for lato, s in (("L", 1), ("R", -1)) if v.get("specchio") else ((None, 1),):
            k = np.array([s, 1, 1])
            nome = v.get("osso", "") + (f".{lato}" if lato else "")
            if lato and "padre" in v:
                v = {**v, "padre": v["padre"].replace("$", lato)}
            if v.get("alza") and not v.get("allunga"):
                v = {**v, "da": [*v["da"][:2], v["da"][2] + v["alza"]], "a": [*v["a"][:2], v["a"][2] + v["alza"]]}
            catena = v.get("punti")
            if "usa" in v:                                           # pezzi in più su ossa del corpo già fatte (ciocche dei baffi)
                nomi = [n_ + (f".{lato}" if lato else "") for n_ in v["usa"]]
            elif catena:
                nomi = [f"{v['osso']}_{i + 1:02d}" + (f".{lato}" if lato else "") for i in range(len(catena) - 1)]
                for i, m in enumerate(nomi):
                    osso(m, v["padre"] if i == 0 else nomi[i - 1], np.array(catena[i]) * k, np.array(catena[i + 1]) * k, True, True)
            elif "da" in v:
                nomi = [nome]
                osso(nome, v["padre"], np.array(v["da"]) * k, np.array(v["a"]) * k, True, True)
            else:
                nomi = [v["padre"]]
            for h in np.unique(isola):                               # un'isola appartiene alla voce se il suo centro sta nella zona
                m = isola == h
                c = (q[m].min(0) + q[m].max(0)) / 2 * k
                if v.get("pezzo", pezzo[m][0]) != pezzo[m][0]:
                    continue
                z = v.get("zona", [0 if lato else -9, 9, -9, 9, -9, 9])
                if not (z[0] <= c[0] <= z[1] and z[2] <= c[1] <= z[3] and z[4] <= c[2] <= z[5]) or h in pesi_acc.setdefault("prese", set()):
                    continue
                pesi_acc["prese"].add(h)
                if v.get("alza"):
                    alzate[m] = v["alza"] * (liscio(q[m][:, 2], *v["allunga"]) if "allunga" in v else 1)
                if "pelle" in v:                                     # {"modo": vertice|radice, "ossa": [...], "molla": 0-1}
                    pelle_acc.append((np.where(m)[0], v["pelle"], nomi if catena else [], np.array(catena, float) * k if catena else None))
                    continue
                if len(nomi) == 1 and not v.get("penzola"):
                    pesi_acc.setdefault(nomi[0], np.zeros(n))[m] = 1
                else:
                    pp = np.array(catena, float) * k
                    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))])
                    best, t = np.full(m.sum(), 1e9), np.zeros(m.sum())
                    for i in range(len(pp) - 1):
                        d = pp[i + 1] - pp[i]
                        u = (((q[m] - pp[i]) @ d) / (d @ d)).clip(0, 1)
                        e = np.linalg.norm(q[m] - (pp[i] + u[:, None] * d), axis=1)
                        j = e < best
                        best[j], t[j] = e[j], (L[i] + u * (L[i + 1] - L[i]))[j]
                    t = t / L[-1] * len(nomi)
                    if v.get("rigida"):
                        t[:] = np.median(t)
                    entra = liscio(t, 0, 0.6)
                    pesi_acc.setdefault(v["padre"], np.zeros(n))[m] = 1 - entra
                    for i, g in enumerate(nomi):
                        w = np.interp(t, [i - 0.5, i + 0.5, i + 1.5], [1.0 if i == 0 else 0, 1, 1.0 if i == len(nomi) - 1 else 0])
                        pesi_acc.setdefault(g, np.zeros(n))[m] = w * entra
    pesi_acc = {k_: w_ for k_, w_ in pesi_acc.items() if k_ == "prese" or w_.any()}
    prese = pesi_acc.pop("prese", set())
    if alzate.any():
        co = np.empty(n * 3)
        acc.data.vertices.foreach_get("co", co)
        su = np.linalg.inv(np.array(acc.matrix_world))[:3, 2]        # l'alto del mondo nelle coordinate dell'oggetto
        acc.data.vertices.foreach_set("co", (co.reshape(-1, 3) + alzate[:, None] * su).ravel())
        acc.data.update()
    persi = set(np.unique(isola)) - prese
    if persi:
        c = [np.round(q[isola == h].mean(0), 3).tolist() for h in list(persi)[:6]]
        print("ATTENZIONE accessori senza osso, vanno alla testa:", len(persi), c)
        pesi_acc.setdefault("head", np.zeros(n))[np.isin(isola, list(persi))] = 1
bpy.ops.object.mode_set(mode="OBJECT")

# --- pesi del corpo: il calore vede solo le ossa del corpo ---
sec_nomi = [b.name for b in arm_d.bones if b.use_deform and b.name not in corpo_ossa]
for n in sec_nomi:
    arm_d.bones[n].use_deform = False
for o in altri:                                                      # via dalla gerarchia prima del bind
    m = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = m
m = corpo.matrix_world.copy()
corpo.parent = None
corpo.matrix_world = m
corpo.data.materials[0].use_backface_culling = not conf.get("facce_doppie", False)
esito = bind_mesh.run(armature="Scheletro", meshes=[corpo.name], method=conf.get("metodo", "proxy"), limit=6, clean=0.005)
print("BIND", esito["meshes"])
for n in sec_nomi:
    arm_d.bones[n].use_deform = True
nomi = [b.name for b in arm_d.bones if b.use_deform]
ix = {n: i for i, n in enumerate(nomi)}
W = np.zeros((len(V), len(nomi)))
gi = {g.index: g.name for g in corpo.vertex_groups}
for i, v in enumerate(corpo.data.vertices):
    for g in v.groups:
        if gi[g.group] in ix:
            W[i, ix[gi[g.group]]] = g.weight


def somma(w):
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


W = somma(W)
for v in conf.get("solo", []):                                       # correzioni: in questa zona contano solo certe ossa
    m = maschera(v)[:, None]
    T = np.zeros_like(W)
    for n in v["ossa"]:
        T[:, ix[n]] = W[:, ix[n]] if len(v["ossa"]) > 1 else 1
    vuoti = T.sum(1) < 1e-4
    T[vuoti, ix[v["ossa"][0]]] = 1
    W = W * (1 - m) + somma(T) * m
# levigatura sulla superficie: niente spigoli tra una zona e l'altra
e = np.empty(len(corpo.data.edges) * 2, int)
corpo.data.edges.foreach_get("vertices", e)
_, di = np.unique(np.round(VB / H, 6), axis=0, return_inverse=True)
di = di.ravel()
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components

e = di[e.reshape(-1, 2)]
n = di.max() + 1
A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
primo = np.zeros(n, int)
primo[di] = np.arange(len(di))


def leviga(w, giri):
    u = w[primo]
    for _ in range(giri):
        u = 0.5 * u + 0.5 * (A @ u)
    return u[di]


# braccia: un osso comanda solo la pelle raggiungibile camminando sulla superficie dalla mano; il fianco, anche se vicino, è lontano
from scipy.sparse.csgraph import dijkstra

PV = VB[primo]
lung = coo_matrix((np.linalg.norm(PV[e[:, 0]] - PV[e[:, 1]], axis=1) + 1e-9, (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
# isole vicine (polsini, manica): si collegano dove si toccano
vic = cKDTree(PV)
isola_ = connected_components(A, False)[1]
if isola_.max():
    cp = np.array(list(vic.query_pairs(0.004 * H)))
    cp = cp[isola_[cp[:, 0]] != isola_[cp[:, 1]]]
    lung = lung + coo_matrix((np.linalg.norm(PV[cp[:, 0]] - PV[cp[:, 1]], axis=1) + 1e-9, (cp[:, 0], cp[:, 1])), shape=(n, n)).tocsr()
nel_braccio = np.zeros(len(P), bool)
via = np.zeros(len(corpo.data.polygons), bool)                       # facce che saldano il braccio al vestito: si tagliano
FT = np.empty(len(via) * 3, int)
corpo.data.polygons.foreach_get("vertices", FT)                      # le basi sono tutte a triangoli
FT = FT.reshape(-1, 3)
for lato, s in (("L", 1), ("R", -1)):
    k = np.array([s, 1, 1])
    punta = vic.query(G["dita"] * k, 12)[1]
    geo = dijkstra(lung, directed=False, indices=punta, min_only=True)
    quota = {j: float(np.median(geo[vic.query(G[j] * k, 60)[1]])) for j in ("braccio", "gomito")}
    # e solo entro la grossezza del braccio, letta dal lato esterno: dove la mano tocca il vestito la superficie è una sola
    q = np.array([G[j] for j in ("braccio", "gomito", "polso", "nocche", "dita")]) * k
    ls = np.linalg.norm(np.diff(q, axis=0), axis=1)
    d, t, fuori = np.full(len(P), 1e9), np.zeros(len(P)), np.zeros(len(P))
    for i in range(4):
        v_ = q[i + 1] - q[i]
        u = ((P - q[i]) @ v_ / (v_ @ v_)).clip(0, 1)
        o_ = P - (q[i] + u[:, None] * v_)
        r_ = np.linalg.norm(o_, axis=1)
        b_ = r_ < d
        d[b_], t[b_], fuori[b_] = r_[b_], i + u[b_], (o_[:, 0] * s / np.maximum(r_, 1e-9))[b_]
    pelle = (fuori > 0.6) & (W[:, [ix[f"{x}.{lato}"] for x in ("upper_arm", "forearm", "hand", "fingers")]].sum(1) > 0.5)
    tt = np.linspace(0.3, 3.0, 12)
    rr = np.array([np.percentile(d[pelle & (np.abs(t - x) < 0.3)], 80) if (pelle & (np.abs(t - x) < 0.3)).sum() > 8 else np.nan for x in tt])
    rr = np.interp(tt, tt[~np.isnan(rr)], rr[~np.isnan(rr)])
    rr = np.where(tt > 1.9, np.maximum(rr, 0.55 * (ls[2] + ls[3])), rr)
    raggio = np.interp(t, tt, rr)
    dentro_ = 1 - liscio(d / raggio, 1.15, 1.45) * liscio(t, 0.10, 0.35) if conf.get("braccia") else 1.0      # non con maniche larghe
    print("BRACCIO grossezza", lato, np.round(rr / H, 3).tolist())
    for osso_, j, dopo in (("upper_arm", "braccio", "gomito"), ("forearm", "gomito", "polso"), ("hand", "gomito", "polso"), ("fingers", "gomito", "polso")):
        L_ = np.linalg.norm(G[j] - G[dopo])
        m = (1 - liscio(geo[di], quota[j] + 0.25 * L_, quota[j] + 0.75 * L_)) * dentro_
        c = ix[f"{osso_}.{lato}"]
        tolto = W[:, c] * (1 - m)
        W[:, c] -= tolto
        sopra = P[:, 2] > G["chest"][2]
        fianchi = P[:, 2] < G["spine"][2]
        W[:, ix["chest"]] += np.where(sopra, tolto, 0)
        W[:, ix["spine"]] += np.where(sopra | fianchi, 0, tolto)
        W[:, ix["hips"]] += np.where(fianchi, tolto, 0)
        print("BRACCIO", osso_, lato, "peso tolto dal busto", round(float(tolto.sum()), 1), "su", round(float(W[:, c].sum()), 1))
    e_braccio = W[:, [ix[f"{x}.{lato}"] for x in ("upper_arm", "forearm", "hand", "fingers")]].sum(1) / np.maximum(W.sum(1), 1e-9) > 0.5
    c = e_braccio[FT].sum(1)
    if conf.get("braccia") == "taglio":
        # petalo o pelle? dove la mano è saldata al vestito decide il colore della base, poi contano solo i pezzi interi
        CB = tinta(corpo) if CB is None else CB
        petalo = (CB[:, 2] < 0.42 * CB[:, 0]) & (CB[:, 1] < 0.88 * CB[:, 0]) & (CB[:, 0] > 0.3)
        pw = np.zeros(n)
        np.maximum.at(pw, di, petalo.astype(float))
        for _ in range(3):
            pw = 0.5 * pw + 0.5 * (A @ pw)
        lungo_braccio = (t > 0.28) & (d < 0.3 * H) & (P[:, 0] * s > 0)
        e_braccio = np.where(lungo_braccio, (d < 2.3 * raggio) & (pw[di] < 0.5), e_braccio)
        for valore in (True, False):                                 # pezzetti isolati: passano dalla parte che li circonda
            u_ = np.zeros(n, bool)
            u_[di[e_braccio == valore]] = True
            ok = u_[e[:, 0]] & u_[e[:, 1]]
            cc = connected_components(coo_matrix((np.ones(ok.sum()), (e[ok, 0], e[ok, 1])), shape=(n, n)), False)[1]
            quanti = np.bincount(cc[u_], minlength=cc.max() + 1)
            grande = quanti.argmax() if valore else None
            piccoli = u_ & ((cc != grande) if valore else (quanti[cc] < 150))
            e_braccio = np.where(piccoli[di] & lungo_braccio, not valore, e_braccio)
        ib = [ix[f"{x}.{lato}"] for x in ("upper_arm", "forearm", "hand", "fingers")]
        va = np.zeros((len(P), len(nomi)))                           # pesi netti: da una parte solo braccio, dall'altra solo busto
        va[:, ib] = W[:, ib]
        manca = (va.sum(1) < 0.05) & e_braccio & lungo_braccio
        for h_, b_ in enumerate(ib):
            va[manca & (np.minimum(t.astype(int), 3) == h_), b_] = 1
        W = np.where((e_braccio & lungo_braccio)[:, None], va, W)
        fuori_ = ~e_braccio & lungo_braccio
        W[np.ix_(fuori_, ib)] = 0
        vuoti = fuori_ & (W.sum(1) < 0.05)
        W[vuoti, ix["hips"]] = np.where(P[vuoti, 2] < G["spine"][2], 1, 0)
        W[vuoti, ix["spine"]] = np.where(P[vuoti, 2] < G["spine"][2], 0, 1)
        c = e_braccio[FT].sum(1)
        via |= (c > 0) & (c < 3) & (t[FT].min(1) > 0.28) & (d[FT].max(1) < 0.2 * H)
        nel_braccio |= e_braccio
W = somma(W)
if via.any():                                                        # la levigatura non deve passare per il taglio
    tenute = FT[~via]
    ee = di[np.concatenate([tenute[:, [0, 1]], tenute[:, [1, 2]], tenute[:, [2, 0]]])]
    A = coo_matrix((np.ones(len(ee) * 2), (np.r_[ee[:, 0], ee[:, 1]], np.r_[ee[:, 1], ee[:, 0]])), shape=(n, n)).tocsr()
    A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
W = leviga(W, conf.get("leviga", 6))
S = np.zeros_like(W)
for n_, w in sec:
    S[:, ix[n_]] = np.maximum(S[:, ix[n_]], w)
S = leviga(S, 4)
if via.any():                                                        # le molle della gonna non prendono mai il braccio staccato
    S[nel_braccio] = 0
tot = S.sum(1, keepdims=True)
S = S / np.maximum(tot, 1)
W = somma(W) * (1 - S.sum(1, keepdims=True)) + S
for v in conf.get("leviga_zone", []):                                # pieghe che si aprono molto (inguine, ascella): transizione più larga
    m = leviga(maschera(v)[:, None], 6)
    W = W * (1 - m) + leviga(W, v["giri"]) * m


def attributo(o, nome):
    a = np.zeros(len(o.data.vertices), np.float32)
    if nome in o.data.attributes:
        o.data.attributes[nome].data.foreach_get("value", a)
    return a.astype(float)


if "jaw" in ix:                                                      # dopo la levigatura: labbra sopra e sotto stanno nello stesso punto
    k = attributo(corpo, "mandibola")
    resto = W - S
    W = W - resto * k[:, None]
    W[:, ix["jaw"]] += resto.sum(1) * k
ordine = np.argsort(-W, 1)[:, 4:]
np.put_along_axis(W, ordine, 0, 1)
W[W < 0.004] = 0
W = somma(W)


def scrivi(o, pesi, nomi_):
    o.vertex_groups.clear()
    for j, nome in enumerate(nomi_):
        w = pesi[:, j]
        if w.max() <= 0:
            continue
        g = o.vertex_groups.new(name=nome)
        q = np.round(w, 3)
        for x in np.unique(q[q > 0]):
            g.add(np.where(q == x)[0].tolist(), float(x), "REPLACE")


def aggancia(o):
    for mod in [m for m in o.modifiers if m.type == "ARMATURE"]:
        o.modifiers.remove(mod)
    m = o.matrix_world.copy()
    o.parent = arm
    o.matrix_world = m
    mod = o.modifiers.new("Armature", "ARMATURE")
    mod.object = arm


def stacca(o, via):
    """Toglie le facce ponte e chiude i due buchi (braccio e vestito) con il colore del bordo."""
    import bmesh
    from mathutils.geometry import tessellate_polygon

    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    uv = bm.loops.layers.uv.active
    bordo = {}                                                       # lato saldato -> verso che serve alla toppa
    tolte = [bm.faces[i] for i in np.where(via)[0]]
    segnati = {f_.index for f_ in tolte}
    lati = {}
    for f_ in bm.faces:
        for q_ in f_.loops:
            a, b = di[q_.vert.index], di[q_.link_loop_next.vert.index]
            lati.setdefault((a, b), []).append((f_.index, q_.vert, q_[uv].uv.copy()))
    for (a, b), v in lati.items():                                   # vicino tolto, faccia rimasta: è orlo
        if any(x[0] not in segnati for x in v) and any(x[0] in segnati for x in lati.get((b, a), [])):
            bordo.setdefault(b, []).append((a, next(x for x in lati[(b, a)] if x[0] in segnati)[1], next(x for x in v if x[0] not in segnati)))
    bmesh.ops.delete(bm, geom=tolte, context="FACES_ONLY")
    toppe = 0
    # la toppa del vestito prende il colore dei petali vicini, non quello della pelle che ci stava saldata sopra
    petalo_ = (CB[:, 2] < 0.36 * CB[:, 0]) & (CB[:, 1] > 0.5 * CB[:, 0]) & (CB[:, 1] < 0.8 * CB[:, 0]) & (CB[:, 0] > 0.42)
    uv_v = np.zeros((len(CB), 2))
    for f_ in bm.faces:
        for q_ in f_.loops:
            uv_v[q_.vert.index] = q_[uv].uv
    scelti = np.where(petalo_)[0]
    albero = cKDTree(CB[scelti])
    vicini = cKDTree(P[scelti])
    while bordo:
        inizio = next(iter(bordo))
        giro, uv_, x = [], [], inizio
        while x in bordo:
            v = bordo[x]
            a, vert, resta = v.pop()
            if not v:
                del bordo[x]
            giro.append(vert)
            uv_.append(resta[2])
            x = a
        if x != inizio or len(giro) < 3:
            continue
        # un orlo aperto fino all'ascella passa dal braccio al vestito: si chiude ognuno per conto suo, mai uno sull'altro
        cl = np.array([nel_braccio[g_.index] for g_ in giro])
        for lato_ in (True, False):
            if not (cl == lato_).any():
                continue
            k0 = int(np.argmax((cl == lato_) & (np.roll(cl, 1) != lato_))) if cl.any() and not cl.all() else 0
            arco = [j for j in ((k0 + h) % len(giro) for h in range(len(giro))) if cl[j] == lato_]
            if len(arco) < 3:
                continue
            m_ = uv_[arco[len(arco) // 2]]
            for tri in tessellate_polygon([[giro[j].co for j in arco]]):
                try:
                    f_ = bm.faces.new([giro[arco[j]] for j in tri])
                except ValueError:
                    continue
                f_.smooth = True
                if not lato_:
                    qui = scelti[vicini.query(np.mean([P[v_.index] for v_ in f_.verts], 0), 40)[1]]
                    m_ = Vector(uv_v[scelti[albero.query(np.median(CB[qui], 0))[1]]])
                for j, q_ in enumerate(f_.loops):                    # tinta del bordo, senza attraversare l'atlante
                    q_[uv].uv = m_ + Vector(((j == 1) * 0.0004, (j == 2) * 0.0004))
                toppe += 1
    bm.to_mesh(o.data)
    bm.free()
    return toppe


if via.any():
    print("TAGLIO facce ponte tolte", int(via.sum()), "toppe", stacca(corpo, via))
scrivi(corpo, W, nomi)
aggancia(corpo)
for o in altri:
    if o is acc:
        w = np.zeros((len(acc.data.vertices), len(nomi)))
        for x, y in pesi_acc.items():
            w[:, ix[x]] = y
        k = nomi
        if pelle_acc:
            q = punti(acc)
            for ii, come, cat, pp in pelle_acc:
                buone = np.array([any(x_ == y_ or x_.startswith(y_ + "_") or x_.startswith(y_ + ".") for y_ in come["ossa"]) for x_ in nomi]) if "ossa" in come else np.ones(len(nomi), bool)
                WB = somma(np.where(buone, W, 0))
                ok = np.where((W * buone).sum(1) > 0.25)[0]
                alb = cKDTree(V[ok])
                if come["modo"] == "radice":
                    r_ = ii[np.argmin(alb.query(q[ii])[0])]
                    w[ii] = WB[ok[alb.query(q[r_], 6)[1]]].mean(0)
                else:
                    w[ii] = WB[ok[alb.query(q[ii], 6)[1]]].mean(1)
                if cat:                                              # la punta della ciocca dondola con la catena, la radice resta sulla pelle
                    best, t = np.full(len(ii), 1e9), np.zeros(len(ii))
                    for i in range(len(pp) - 1):
                        d = pp[i + 1] - pp[i]
                        u = (((q[ii] - pp[i]) @ d) / (d @ d)).clip(0, 1)
                        e_ = np.linalg.norm(q[ii] - (pp[i] + u[:, None] * d), axis=1)
                        j = e_ < best
                        best[j], t[j] = e_[j], (i + u)[j]
                    zz = q[ii][:, 2]
                    giu = come["molla"] * liscio((zz.max() - zz) / 0.42, 0.15, 1.0)
                    w[ii] *= (1 - giu)[:, None]
                    for i, g in enumerate(cat):
                        w[ii, ix[g]] += giu * np.interp(t, [i - 0.5, i + 0.5, i + 1.5], [1.0 if i == 0 else 0, 1, 1.0 if i == len(cat) - 1 else 0])
        np.put_along_axis(w, np.argsort(-w, 1)[:, 4:], 0, 1)
        scrivi(o, somma(w), k)
    elif "_Bocca" in o.name:
        j, li = attributo(o, "mandibola"), attributo(o, "lingua")
        scrivi(o, np.stack([1 - j, j * (1 - li), j * li], 1), ["head", "jaw", "tongue"])
    else:
        o.vertex_groups.clear()
        o.vertex_groups.new(name=rigidi.get(o.name, "head")).add(list(range(len(o.data.vertices))), 1, "REPLACE")
    aggancia(o)
for o in list(bpy.data.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o)
arm["creatura"] = os.path.basename(arg[0]).split(".")[0]
ossa = list(arm_d.bones)                                             # padri prima dei figli: serve a chi calcola le clip senza Blender
np.savez_compressed(
    arg[2].replace(".blend", "_pesi.npz"), W=W, nomi=np.array(nomi), V=V, ossa=np.array([b.name for b in ossa]),
    padri=np.array([b.parent.name if b.parent else "" for b in ossa]), teste=np.array([b.head_local for b in ossa]), code=np.array([b.tail_local for b in ossa]),
    lato=LATO,
)  # fmt: skip
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg[2]))
if len(arg) > 3:
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(arg[3]), export_format="GLB", export_yup=True, export_skins=True)
print("RESULT", {"ossa": len(arm_d.bones), "vertici": len(V), "senza_pesi": int((W.sum(1) < 0.5).sum())})
