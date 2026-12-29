"""Scheletro nuovo di Wren sulle proporzioni della tavola del corpo, con torsione e correzioni, e prova dei volumi.

    python tools/blender/wren/scheletro.py CARTELLA_DI_USCITA [--render]

Le misure vengono dalla tavola approvata 1-corpo.png, portata a 1,70 m. I nomi delle 53 ossa del Wren di oggi
restano, così i movimenti gia' pronti si trasferiscono; torsione e correzioni sono ossa figlie in piu'.
Scrive misure.json (proporzioni, volumi con e senza le ossa nuove), scheletro.blend e, con --render, le pose.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

VECCHIO = os.path.join(os.path.dirname(__file__), "../../../assets/art/3d/characters/wren/char_wren_v01.glb")
PX = 1.70 / 888  # metri per pixel sulla tavola ridotta a 1800 px: cranio a y 40, terra a y 928

# Giunture del lato sinistro e del centro, in metri: x fuori, y dietro, z su.
G = {
    "bacino": (0, .010, .930), "vita": (0, .020, 1.020), "torace": (0, .032, 1.130), "petto": (0, .045, 1.250),
    "collo": (0, .035, 1.430), "testa": (0, .004, 1.505), "cima": (0, .004, 1.700),
    "clavicola": (.020, -.010, 1.405), "spalla": (.168, .040, 1.368), "gomito": (.281, .046, 1.145),
    "polso": (.406, -.010, .955), "nocche": (.440, -.028, .868), "punta_mano": (.466, -.040, .787),
    "anca": (.088, .004, .875), "ginocchio": (.112, -.004, .485), "caviglia": (.142, .032, .085),
    "avampiede": (.150, -.092, .022), "punta_piede": (.153, -.172, .018),
}
# Sezioni dei tubi: (tratto, quota 0-1 lungo il tratto, semilarghezza di fronte, semiprofondita' di fianco).
BRACCIO = [("spalla", -.10, .040, .046), ("spalla", .0, .052, .058), ("spalla", .25, .049, .056), ("spalla", .5, .045, .052),
           ("spalla", .75, .040, .046), ("gomito", 0, .037, .041), ("gomito", .25, .042, .045), ("gomito", .5, .036, .039),
           ("gomito", .8, .026, .029), ("polso", 0, .023, .027), ("polso", .5, .018, .038), ("nocche", 0, .016, .043),
           ("nocche", .6, .011, .036), ("nocche", 1, .005, .020)]
GAMBA = [("anca", -.08, .072, .088), ("anca", .10, .080, .094), ("anca", .4, .066, .082), ("anca", .75, .054, .067),
         ("ginocchio", 0, .051, .061), ("ginocchio", .3, .055, .063), ("ginocchio", .6, .044, .050),
         ("ginocchio", .9, .032, .036), ("caviglia", 0, .034, .040)]
TRATTI = {"spalla": "gomito", "gomito": "polso", "polso": "nocche", "nocche": "punta_mano", "anca": "ginocchio",
          "ginocchio": "caviglia", "caviglia": "avampiede"}
GIRO = 32


def v(nome, lato=1):
    x, y, z = G[nome]
    return Vector((x * lato, y, z))


def liscio(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- scheletro
def costruisci():
    """Crea l'armatura: ossa di oggi sulle nuove proporzioni, piu' torsione e correzioni."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(VECCHIO))
    vecchia = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    dati = {b.name: (b.parent.name if b.parent else None, b.head_local.copy(), b.tail_local.copy(), b.z_axis.copy())
            for b in vecchia.data.bones}
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    arm = bpy.data.armatures.new("Wren")
    ob = bpy.data.objects.new("Wren", arm)
    sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")

    centro = {"root": ((0, 0, 0), (0, 0, .2)), "DEF-hips": (G["bacino"], G["vita"]), "DEF-spine.001": (G["vita"], G["torace"]),
              "DEF-spine.002": (G["torace"], G["petto"]), "DEF-spine.003": (G["petto"], G["collo"]),
              "DEF-neck": (G["collo"], G["testa"]), "DEF-head": (G["testa"], G["cima"])}
    lati = {"DEF-shoulder": ("clavicola", "spalla"), "DEF-upper_arm": ("spalla", "gomito"), "DEF-forearm": ("gomito", "polso"),
            "DEF-hand": ("polso", "nocche"), "DEF-thigh": ("anca", "ginocchio"), "DEF-shin": ("ginocchio", "caviglia"),
            "DEF-foot": ("caviglia", "avampiede"), "DEF-toe": ("avampiede", "punta_piede")}

    def nuova(nome, testa, coda, padre, z, deforma=True):
        b = arm.edit_bones.new(nome)
        b.head, b.tail = Vector(testa), Vector(coda)
        b.align_roll(z)
        b.parent = arm.edit_bones.get(padre) if padre else None
        b.use_deform = deforma
        return b

    for nome, (padre, testa, coda, z) in dati.items():
        base, _, lato = nome.rpartition(".")
        segno = {"L": 1, "R": -1}.get(lato)
        if nome in centro:
            nuova(nome, *centro[nome], padre, z, nome != "root")
        elif segno and base in lati:
            a, b = lati[base]
            giro = (dati[nome][2] - dati[nome][1]).rotation_difference(v(b, segno) - v(a, segno))
            nuova(nome, v(a, segno), v(b, segno), padre, giro @ z)
        else:  # dita: disposizione di oggi, portata alla mano nuova
            m = dati["DEF-hand." + lato]
            punta_v = dati["DEF-f_middle.03." + lato][2]
            nuovo_asse = v("punta_mano", segno) - v("polso", segno)
            giro = (punta_v - m[1]).rotation_difference(nuovo_asse)
            scala = nuovo_asse.length / (punta_v - m[1]).length
            porta = lambda p: v("polso", segno) + (giro @ (p - m[1])) * scala
            nuova(nome, porta(testa), porta(coda), padre, giro @ z)

    for lato, s in (("L", 1), ("R", -1)):
        # Torsione: le ossa di braccio e coscia annullano il giro verso la radice, quelle di avambraccio e polpaccio
        # lo distribuiscono verso l'estremita'.
        for osso, a, b in (("upper_arm", "spalla", "gomito"), ("forearm", "gomito", "polso"),
                           ("thigh", "anca", "ginocchio"), ("shin", "ginocchio", "caviglia")):
            capo = arm.edit_bones[f"DEF-{osso}.{lato}"]
            for n, q in ((1, 0.0), (2, 1 / 3), (3, 2 / 3)):
                p = v(a, s).lerp(v(b, s), q)
                nuova(f"DEF-{osso}.tw{n}.{lato}", p, p + (v(b, s) - v(a, s)) / 3, capo.name, capo.z_axis.copy())
        # Correzioni: un osso per giuntura, che gira della meta' dell'angolo e spinge verso l'esterno della piega.
        for nome, giunto, capo, padre in (("elbow", "gomito", "forearm", "upper_arm"), ("knee", "ginocchio", "shin", "thigh")):
            c = arm.edit_bones[f"DEF-{capo}.{lato}"]  # stessi assi dell'osso che le comanda
            nuova(f"DEF-{nome}.{lato}", v(giunto, s), v(giunto, s) + c.vector.normalized() * .05, f"DEF-{padre}.{lato}", c.z_axis.copy())
        for nome, giunto, capo, padre in (("deltoid", "spalla", "upper_arm", "DEF-shoulder." + lato), ("glute", "anca", "thigh", "DEF-hips")):
            c = arm.edit_bones[f"DEF-{capo}.{lato}"]
            nuova(f"DEF-{nome}.{lato}", v(giunto, s), v(giunto, s) + c.vector.normalized() * .05, padre, c.z_axis.copy())
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def torsione(q):
    """Angolo di giro attorno all'asse dell'osso (y locale)."""
    a = 2 * math.atan2(q.y, q.w)
    return (a + math.pi) % (2 * math.pi) - math.pi


def aiuti(ob, attivi=True):
    """Calcola torsione e correzioni dalla posa. E' la stessa regola da portare in Godot in un SkeletonModifier3D."""
    pb = ob.pose.bones
    scala = ob.data.get("scala_corpo", 1.0)  # 23_altezza.py
    for lato in "LR":
        for osso, dopo in (("upper_arm", "forearm"), ("forearm", "hand"), ("thigh", "shin"), ("shin", "foot")):
            radice = osso in ("upper_arm", "thigh")
            giro = torsione(pb[f"DEF-{osso if radice else dopo}.{lato}"].matrix_basis.to_quaternion())
            for n in (1, 2, 3):
                quota = (-(4 - n) / 3 if radice else n / 3) * attivi
                p = pb[f"DEF-{osso}.tw{n}.{lato}"]
                p.rotation_mode = "QUATERNION"
                p.rotation_quaternion = Quaternion((0, 1, 0), giro * quota)
        for nome, osso, spinta in (("elbow", "forearm", .006), ("knee", "shin", .003), ("deltoid", "upper_arm", .006), ("glute", "thigh", .012)):
            q = pb[f"DEF-{osso}.{lato}"].matrix_basis.to_quaternion()
            q = q @ Quaternion((0, 1, 0), torsione(q)).inverted()  # solo la piega
            p = pb[f"DEF-{nome}.{lato}"]
            p.rotation_mode = "QUATERNION"
            mezza = Quaternion().slerp(q, .5)
            p.rotation_quaternion = mezza if attivi else Quaternion()
            fuori = Vector((0, 0, 0))
            if attivi and q.angle > .01:
                asse = Vector(q.axis)
                piega = spinta * (1 - math.cos(q.angle))
                if nome == "knee":  # molto chiuso: la rotula sporge, altrimenti il ginocchio si appiattisce
                    u = max(0.0, min(1.0, (math.degrees(q.angle) - 60) / 80))
                    piega += .018 * u * u * (3 - 2 * u)
                fuori = (mezza @ asse.cross(Vector((0, 1, 0)))) * -piega * scala
            p.location = fuori
    cintura(ob, attivi)
    bpy.context.view_layer.update()


def cintura(ob, attivi=True):
    """La borsa e i pendenti si alzano quando la coscia sale oltre i 45 gradi, cosi' restano appoggiati sopra la stoffa.

    Regola misurata sulla mesh: a 60, 75 e 90 gradi d'anca restano sotto le braghe meno del 2% dei punti della borsa.
    """
    pb = ob.pose.bones
    for nome, lato, giro, quanto in (("borsa", "R", 202, 1.05), ("pendente_1", "L", -30, .4), ("pendente_2", "L", -4, .3)):
        p = pb.get(f"DEF-{nome}")
        if p is None:
            continue
        coscia = pb[f"DEF-thigh.{lato}"]
        riposo = coscia.bone.matrix_local.to_3x3()
        verso = riposo @ coscia.matrix_basis.to_3x3() @ Vector((0, 1, 0))
        piega = math.degrees(math.atan2(-verso.y, -verso.z))
        alza = max(0.0, piega - 45) * attivi
        a = math.radians(giro + (1 if lato == "R" else -1) * min(25, alza * .55))
        asse = Vector((0, 0, -1)).cross(Vector((math.cos(a), math.sin(a), 0)))
        p.rotation_mode = "QUATERNION"
        q = p.bone.matrix_local.to_quaternion()
        p.rotation_quaternion = q.inverted() @ Quaternion(asse, math.radians(alza * quanto)) @ q


# ---------------------------------------------------------------- manichino
def tubo(nome, sezioni, lato):
    """Tubo a sezioni ellittiche lungo le giunture. Ritorna l'oggetto e, per ogni anello, tratto e quota."""
    s = 1 if lato == "L" else -1
    centri, larg, prof, dove = [], [], [], []
    for tr, q, a, b in sezioni:
        centri.append(v(tr, s) + (v(TRATTI[tr], s) - v(tr, s)) * q)
        larg.append(a), prof.append(b), dove.append((tr, q))
    # infittisce lungo la curva
    d = np.r_[0, np.cumsum([(centri[i + 1] - centri[i]).length for i in range(len(centri) - 1)])]
    passi = np.linspace(0, d[-1], int(d[-1] / .008) + 1)
    C = np.array([[c[k] for c in centri] for k in range(3)])
    P = np.array([np.interp(passi, d, C[k]) for k in range(3)]).T
    def morbido(val):
        y = np.interp(passi, d, val)
        k = np.exp(-.5 * (np.arange(-8, 9) / 3.0) ** 2)
        k /= k.sum()
        return np.convolve(np.pad(y, 8, mode="edge"), k, "valid")
    A, B = morbido(larg), morbido(prof)
    vert, facce, anelli = [], [], []
    for i, p in enumerate(P):
        t = Vector(P[min(i + 3, len(P) - 1)] - P[max(i - 3, 0)]).normalized()
        fianco = Vector((0, 1, 0)) - t * t.y
        fianco.normalize()
        fronte = fianco.cross(t)
        for g in range(GIRO):
            ang = 2 * math.pi * g / GIRO
            vert.append(Vector(p) + fronte * math.cos(ang) * A[i] + fianco * math.sin(ang) * B[i])
        if i:
            for g in range(GIRO):
                h = (g + 1) % GIRO
                facce.append(((i - 1) * GIRO + g, (i - 1) * GIRO + h, i * GIRO + h, i * GIRO + g))
    facce.append(tuple(range(GIRO))[::-1])
    facce.append(tuple(range((len(P) - 1) * GIRO, len(P) * GIRO)))
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(x) for x in vert], [], facce)
    me.update()
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    for f in me.polygons:
        f.use_smooth = len(f.vertices) == 4
    return o, passi, P


def pesa(o, passi, giunte, prima, catena, lato, aiuto):
    """Pesi lungo il tubo. giunte: distanze delle giunture; catena: ossa fra una giuntura e l'altra."""
    gruppi = {}
    def dai(i, nome, w):
        if w > 1e-4:
            g = gruppi.get(nome) or gruppi.setdefault(nome, o.vertex_groups.new(name=nome))
            g.add(list(range(i * GIRO, (i + 1) * GIRO)), w, "REPLACE")
    for i, d in enumerate(passi):
        pesi = {}
        k = sum(d >= g for g in giunte) - 1  # tratto
        k = max(k, 0)
        osso = catena[k]
        lung = max((giunte[k + 1] if k + 1 < len(giunte) else passi[-1]) - giunte[k], 1e-6)
        q = max((d - giunte[k]) / lung, 0)
        if aiuto and osso in ("upper_arm", "forearm", "thigh", "shin"):
            f = q * 3
            if osso in ("upper_arm", "thigh"):  # tw1 a 0, tw2 a 1/3, tw3 a 2/3, osso a 1
                nomi = [f"{osso}.tw1", f"{osso}.tw2", f"{osso}.tw3", osso]
            else:
                nomi = [osso, f"{osso}.tw1", f"{osso}.tw2", f"{osso}.tw3"]
            n = min(int(f), 2)
            pesi[nomi[n]] = 1 - (f - n)
            pesi[nomi[n + 1]] = f - n
        else:
            pesi[osso] = 1.0
        # sfumature alle giunture
        for j, g in enumerate(giunte):
            sopra = catena[j - 1] if j else prima
            if aiuto and sopra in ("forearm", "shin"):
                sopra += ".tw3"  # la sfumatura parte dall'osso gia' girato
            largo = (.035, .05, .02, .02)[min(j, 3)] if len(catena) > 3 else (.06, .085, .03)[min(j, 2)]
            x = (d - g) / largo
            if abs(x) < 1:
                w = liscio((x + 1) / 2)
                centro = {"forearm": "elbow", "shin": "knee", "upper_arm": "deltoid", "thigh": "glute"}.get(catena[j])
                lontano = {n: p for n, p in pesi.items()}
                if x < 0:
                    qui, la = lontano, {f"{catena[j]}.tw1" if aiuto and catena[j] in ("upper_arm", "thigh") else catena[j]: 1.0}
                else:
                    qui, la = {(sopra): 1.0}, lontano
                mezzo = 1 - (2 * w - 1) ** 2 if aiuto and centro else 0.0
                pesi = {}
                for n, p in qui.items():
                    pesi[n] = pesi.get(n, 0) + p * (1 - w) * (1 - mezzo)
                for n, p in la.items():
                    pesi[n] = pesi.get(n, 0) + p * w * (1 - mezzo)
                if mezzo:
                    pesi[centro] = mezzo
        tot = sum(pesi.values())
        # al massimo 4 influenze, come nel gioco
        for n, p in sorted(pesi.items(), key=lambda kv: -kv[1])[:4]:
            dai(i, f"DEF-{n}.{lato}" if n not in ("hips", "spine.003") else f"DEF-{n}", p / tot)


def anelli(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    a = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", a)
    e.to_mesh_clear()
    return a.reshape(-1, GIRO, 3)


def volume(A):
    """Volume del tubo chiuso fra il primo e l'ultimo anello."""
    c = A.mean((0, 1))
    A = A - c
    B = np.roll(A, -1, 1)
    q = (np.einsum("ijk,ijk->", np.cross(A[:-1], B[:-1]), B[1:]) + np.einsum("ijk,ijk->", np.cross(A[:-1], B[1:]), A[1:])) / 6
    for r, s in ((A[0], -1), (A[-1], 1)):
        m = r.mean(0)
        q += s * np.einsum("jk,jk->", np.cross(r, np.roll(r, -1, 0)), np.broadcast_to(m, r.shape)) / 6
    return abs(q)


def ruota(ob, nome, asse, gradi):
    """Ruota un osso attorno a un asse del mondo, dalla posa di riposo."""
    p = ob.pose.bones[nome]
    p.rotation_mode = "QUATERNION"
    m = p.bone.matrix_local.to_3x3()
    p.rotation_quaternion = Quaternion(m.inverted() @ Vector(asse), math.radians(gradi)) @ p.rotation_quaternion


def pose(ob):
    """Pose estreme: nome, tubo da misurare, giuntura, funzione."""
    def asse_braccio(s):
        t = (v("polso", s) - v("gomito", s)).normalized()
        u = (v("gomito", s) - v("spalla", s)).normalized()
        n = Vector((0, -1, 0))
        return u.cross(n).normalized()
    def gomito():
        ruota(ob, "DEF-forearm.L", asse_braccio(1), 135)
    def polso(gradi):
        return lambda: ruota(ob, "DEF-hand.L", (v("polso") - v("gomito")).normalized(), gradi)
    def spalla():
        ruota(ob, "DEF-upper_arm.L", (0, -1, 0), 95)
        ruota(ob, "DEF-shoulder.L", (0, -1, 0), 22)
    def giro_braccio():
        ruota(ob, "DEF-upper_arm.L", (v("gomito") - v("spalla")).normalized(), 85)
    def ginocchio():
        ruota(ob, "DEF-shin.L", (1, 0, 0), 130)
    def anca():
        ruota(ob, "DEF-thigh.L", (1, 0, 0), -105)
        ruota(ob, "DEF-shin.L", (1, 0, 0), 95)
    return [("Gomito piegato, 135°", "braccio", "gomito", gomito), ("Mano girata, 85°", "braccio", "avambraccio", polso(85)),
            ("Mano girata al contrario, 85°", "braccio", "avambraccio", polso(-85)), ("Braccio girato, 85°", "braccio", "omero", giro_braccio),
            ("Braccio alzato", "braccio", "spalla", spalla), ("Ginocchio piegato, 130°", "gamba", "ginocchio", ginocchio),
            ("Coscia alzata, 105°", "gamba", "anca", anca)]


def azzera(ob):
    for p in ob.pose.bones:
        p.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def manichino(ob, aiuto):
    """Braccia e gambe con i pesi. aiuto=False usa solo le ossa di oggi."""
    pezzi = {}
    for lato, s in (("L", 1), ("R", -1)):
        for nome, sez, giunti, prima, catena in (
                ("braccio", BRACCIO, ("spalla", "gomito", "polso", "nocche"), "shoulder", ["upper_arm", "forearm", "hand", "f_middle.01"]),
                ("gamba", GAMBA, ("anca", "ginocchio", "caviglia"), "hips", ["thigh", "shin", "foot"])):
            o, passi, P = tubo(f"{nome}.{lato}{'' if aiuto else '.oggi'}", sez, lato)
            dist = [float(passi[np.argmin([(Vector(p) - v(g, s)).length for p in P])]) for g in giunti]
            pesa(o, passi, dist, prima, catena, lato, aiuto)
            o.parent = ob
            o.modifiers.new("a", "ARMATURE").object = ob
            pezzi[f"{nome}.{lato}"] = (o, passi, dict(zip(giunti, dist)))
    return pezzi


def prova(ob, uscita):
    esiti = []
    insiemi = {"oggi": manichino(ob, False), "nuovo": manichino(ob, True)}
    azzera(ob)
    riposo = {k: {n: anelli(p[0]) for n, p in d.items()} for k, d in insiemi.items()}
    fin = {"gomito": ("gomito", .07), "spalla": ("spalla", .09), "ginocchio": ("ginocchio", .10), "anca": ("anca", .12)}
    for nome, tub, zona, fai in pose(ob):
        azzera(ob)
        fai()
        aiuti(ob)
        r = {"posa": nome}
        for k, d in insiemi.items():
            o, passi, g = d[tub + ".L"]
            A, R = anelli(o), riposo[k][tub + ".L"]
            if zona in fin:
                c, w = fin[zona]
                sel = np.abs(passi - g[c]) < w
            elif zona == "avambraccio":
                sel = (passi > g["gomito"]) & (passi < g["polso"] + .03)
            else:
                sel = (passi > g["spalla"] - .02) & (passi < g["gomito"])
            idx = np.where(sel)[0]
            # sezione piu' stretta della zona, che e' quella che l'occhio vede strizzata
            def area(X):
                Y = X - X.mean(1, keepdims=True)
                return np.linalg.norm(np.cross(Y, np.roll(Y, -1, 1)).sum(1), axis=1) / 2
            r[k] = {"volume": round(float(100 * volume(A[idx]) / volume(R[idx])), 1), "sezione_minima": round(100 * float((area(A[idx]) / area(R[idx])).min()), 1)}
        esiti.append(r)
        print(r)
    azzera(ob)
    aiuti(ob)
    alt = {k: (v(a) - v(b)).length for k, a, b in (("braccio", "spalla", "gomito"), ("avambraccio", "gomito", "polso"), ("mano", "polso", "punta_mano"), ("coscia", "anca", "ginocchio"), ("gamba", "ginocchio", "caviglia"))}
    mis = {"altezza": 1.70, "testa": round((152 - 40) * PX, 3), "teste": round(1.70 / ((152 - 40) * PX), 2), "larghezza_spalle": round(2 * G["spalla"][0], 3), **{k: round(x, 3) for k, x in alt.items()}, "ossa": len(ob.data.bones)}
    json.dump({"misure": mis, "prove": esiti}, open(f"{uscita}/misure.json", "w"), ensure_ascii=False, indent=1)
    print(mis)
    return insiemi


def rendi(ob, insiemi, uscita):
    """Le pose piu' dure, una per immagine: prova_N_oggi.png e prova_N_nuovo.png."""
    sc = bpy.context.scene
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    c.data.type = "ORTHO"
    sc.collection.objects.link(c)
    sc.camera = c
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.18, .18, .18, 1)
    m = bpy.data.materials.new("argilla")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.52, .46, .40, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7
    for d in insiemi.values():
        for o, *_ in d.values():
            o.data.materials.append(m)
    sole = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sole.data.energy, sole.data.angle = 3, .3
    sole.rotation_mode = "QUATERNION"
    sc.collection.objects.link(sole)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 24, True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 640
    vista = {"braccio": Vector((.25, -1, .15)), "gamba": Vector((1, -.35, .1))}
    for n, (nome, tub, _, fai) in enumerate(pose(ob)):
        azzera(ob)
        fai()
        aiuti(ob)
        for k, d in insiemi.items():
            for kk, dd in insiemi.items():
                for nn, (o, *_) in dd.items():
                    o.hide_render = not (kk == k and nn == tub + ".L")
            A = anelli(d[tub + ".L"][0]).reshape(-1, 3)
            dirz = vista[tub].normalized()
            q = dirz.to_track_quat("Z", "Y")
            B = A @ np.array(q.to_matrix())
            med = (B.min(0) + B.max(0)) / 2
            c.data.ortho_scale = float((B.max(0) - B.min(0))[:2].max()) * 1.12
            c.rotation_euler = q.to_euler()
            c.location = q @ Vector(med) + dirz * 3
            sole.rotation_quaternion = (q @ Vector((-.7, .8, .9))).to_track_quat("Z", "Y")
            sc.render.filepath = f"{uscita}/prova_{n}_{k}.png"
            bpy.ops.render.render(write_still=True)
    azzera(ob)
    aiuti(ob)


if __name__ == "__main__":
    uscita = os.path.abspath(sys.argv[1])
    os.makedirs(uscita, exist_ok=True)
    rig = costruisci()
    insiemi = prova(rig, uscita)
    if "--render" in sys.argv:
        rendi(rig, insiemi, uscita)
    bpy.ops.wm.save_as_mainfile(filepath=f"{uscita}/scheletro.blend")
