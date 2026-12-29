"""Da appeso al bordo a in piedi, dalle sei pose approvate: python3 appiglio.py schede/appiglio.json rig.blend uscita.blend

Il bacino e il busto passano per le pose. Mani e piedi hanno invece una loro tabella di contatti ("moto" nella scheda): finche'
poggiano restano fermi sulla pietra, poi si staccano, viaggiano e riatterrano. L'ultima parte prende la camminata e la segue.
Il mondo e' quello di `parete_pose.py`. La mossa salvata resta sul posto; `<uscita>_moto.json` da' i metri in avanti e in alto.
Accanto a rig.blend serve la camminata nominata nella scheda.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appoggia_cintura
import appoggia_giacca
import cammina as C
import parete_pose as W
import salti as S
import scavalco_pose as V
from colpo_chiavi import curva, giri
from mani import verso

DITA = ("f_index", "f_middle", "f_ring", "f_pinky")
NOCCHE = 0.04  # dal centro del palmo alle nocche
APERTA = (4.0, 14.0, 8.0)  # dita della mano che passa sopra il bordo


def liscio(x):
    x = np.clip(x, 0, 1)
    return x**3 * (10 - 15 * x + 6 * x * x)


def mezzo(a, b, w):
    return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(), float(w)).to_matrix())


def dalla_camminata(scheda, prese, pianta, alto, fine):
    """La camminata che segue: il piede sinistro e' gia' a terra e resta dov'e'. Ritorna tempi e stati."""
    c = scheda["cammina"]
    passo = c["velocita"] / C.FPS
    y0 = pianta[1] - prese[c["da"]]["pianta L"][1]
    tempi, stati = [], []
    for k, f in enumerate(range(c["da"], c["da"] + c["quanti"])):
        u = liscio(k / c["si_raddrizza"])
        s = S.aggiusta(prese[f % c["giro"]], {"busto_piu": c["busto_piu"] * (1 - u), "bacino_piu": [0, 0, c["bacino_piu"] * (1 - u)]})
        for nome in ("bacino", "pianta L", "pianta R"):
            s[nome] = s[nome] + np.array([0, y0 - passo * k, alto])
        tempi.append(fine + c["dopo"] + k / C.FPS)
        stati.append(s)
    return tempi, stati


def piedi(scheda, q, stati, forma, alto, coda):
    """Chiavi del piede: [tempo, punto d'appoggio, giro piede, giro punta, dove guarda il ginocchio]."""
    esce = []
    for x in scheda["moto"]["piede_" + q]:
        s = stati[x["posa"] - 1]
        punto = s["pianta " + q].copy() + np.array(x.get("piu", (0, 0, 0)), float)
        if "punto" in x:
            punto = np.array(x["punto"], float) + np.array([0, 0, alto + forma[q]["pianta"][2]])
        rot = [s["rot"][f"DEF-{o}.{q}"] for o in ("foot", "toe")]
        if "giu" in x:
            rot = [C.giro("X", x["giu"])] * 2
        for t in x["t"] if isinstance(x["t"], list) else [x["t"]]:
            esce.append((t, punto, *rot, s["ginocchio " + q]))
    for t, s in zip(*coda, strict=True):
        esce.append((t, s["pianta " + q], s["rot"][f"DEF-foot.{q}"], s["rot"][f"DEF-toe.{q}"], s["ginocchio " + q]))
    return esce


def tallone(X, T, q, t):
    """Di quanti gradi il palmo si alza dal polso mentre le nocche restano sulla pietra."""
    chiavi = [(b, [x["poggia_" + q][2]]) for b, x in zip(T, X, strict=True) if "poggia_" + q in x]
    return curva(*zip(*chiavi, strict=True), t, 2.0)[:, 0]


def mano(scheda, q, X, T, t, alto, su):
    """Polso e giro della mano a ogni fotogramma, e quanto e' appesa, quanto e' poggiata, quanto e' gia' libera."""
    m = scheda["moto"]["mano_" + q]
    passa, lascia = (liscio((t - a) / (b - a)) for a, b in (m["passa"], m["lascia"]))
    pende = np.interp(t, T[:2], [x["presa_" + q][3] for x in X[:2]])
    p3 = next(x["poggia_" + q] for x in X if "poggia_" + q in x)
    stacca = tallone(X, T, q, t)
    esce = []
    for k in range(len(t)):
        a, ra = W.polso_appeso(q, X[0]["presa_" + q][0], alto, pende[k])
        b, rb = V.polso_poggiato(q, np.array(p3[0]) + [0, 0, alto + su[k] + NOCCHE * math.sin(math.radians(stacca[k]))], p3[1], stacca[k])
        arco = 4 * passa[k] * (1 - passa[k])
        esce.append((a + (b - a) * passa[k] + np.array([0, 0.0, m["alza"] * arco]), mezzo(ra, rb, passa[k])))
    return esce, passa, lascia


def monta(P, scheda, X, stati, T, coda, forma, alto, n, via):
    t = np.arange(n) / C.FPS
    tt, ss = np.r_[T, coda[0]], stati + coda[1]
    tocca = sum("braccio_L" not in x for x in X)  # pose con le mani sulla pietra
    molle = scheda["moto"].get("morbido", 2.5)
    bacino = curva(tt, [s["bacino"] for s in ss], t, molle) + via["bacino"]
    rot = {o: giri(tt, [s["rot"][o] for s in ss], t, molle) for o in S.TRONCO}
    libere = slice(tocca, None)  # poi le braccia sono sciolte
    braccia = {f"{o}.{q}": giri(tt[libere], [s["rot"][f"{o}.{q}"] for s in ss[libere]], t, molle) for o in S.BRACCIO for q in "LR"}
    piede = {}
    for q in "LR":
        c = piedi(scheda, q, stati, forma, alto, coda)
        tp = [x[0] for x in c]
        piede[q] = (curva(tp, [x[1] for x in c], t, 1.0) + via["piede_" + q], *(giri(tp, [x[i] for x in c], t, 1.5) for i in (2, 3)), curva(tp, [x[4] for x in c], t, 3.0))
    gomito, spalla = {}, {}
    for q in "LR":
        g = [x.get("presa_" + q) or x["poggia_" + q] for x in X[:tocca]]
        gomito[q] = curva(T[:tocca], [verso(x[1] if "presa_" + q in y else x[3]) for x, y in zip(g, X, strict=False)], t, 3.0)
        spalla[q] = curva(T[:tocca], [x[2] if "presa_" + q in y else x[4] for x, y in zip(g, X, strict=False)], t, 3.0)
    mani = {q: mano(scheda, q, X, T, t, alto, via["mano_" + q]) for q in "LR"}
    pose, mis = [], {}
    for k in range(n):
        P.inizia(bacino[k].copy())
        for o in S.TRONCO:
            P.metti(o, rot[o][k])
        for q in "LR":
            punti, rp, rd, guarda = piede[q]
            tesa, piega = S.gamba(P, q, punti[k], rp[k], rd[k], verso(guarda[k]), forma)
            m = {"allungo": tesa, "ginocchio": piega, "caviglia": W.caviglia(P, q)}
            dove, _, lascia = mani[q]
            if lascia[k] < 1:
                b = W.braccio_a(P, q, *dove[k], P.d["DEF-spine.003"], gomito[q][k], spalla[q][k])
                m |= {"gomito": b["gomito"], "polso": b["polso piega"], "manca mm": b["manca mm"] if lascia[k] == 0 else 0}
            for o in S.BRACCIO:
                nome = f"{o}.{q}"
                P.metti(nome, mezzo(P.d[nome], braccia[nome][k], lascia[k]) if lascia[k] < 1 else braccia[nome][k])
            for v, x in m.items():
                mis.setdefault(f"{v} {q}", {})[k] = float(x)
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
    return pose, mis, mani


def ferma_mani(ob, P, pose, mani, X, T):
    """Dopo `scrivi`: finche' tocca, la mano resta dove poggia (niente molla del polso); le dita si agganciano al bordo o si stendono."""
    alza = {q: tallone(X, T, q, np.arange(len(pose)) / C.FPS) for q in "LR"}
    for f, p in enumerate(pose):
        bpy.context.scene.frame_set(f)
        molle = {q: ob.pose.bones["DEF-hand." + q].rotation_quaternion.copy() for q in "LR"}
        P.d, P.p, P.scosta = p
        P.scrivi()
        for q in "LR":
            _, passa, lascia = mani[q]
            pb = ob.pose.bones["DEF-hand." + q]
            r = pb.rotation_quaternion.copy()
            if r.dot(molle[q]) < 0:
                r.negate()
            pb.rotation_quaternion = r.slerp(molle[q], float(lascia[f]))
            pb.keyframe_insert("rotation_quaternion", frame=f)
            d = C.MANI.j[q]
            if passa[f] >= 1:
                piega = -float(alza[q][f] * (1 - lascia[f]))
                for nome in DITA:
                    pb = ob.pose.bones[f"DEF-{nome}.01.{q}"]
                    C.S.ruota(ob, pb.name, C.Vector(verso(np.cross(verso(d[nome][3] - d[nome][0]), C.MANI.palmo[q]))), piega)
                    pb.keyframe_insert("rotation_quaternion", frame=f)
                continue
            pende = np.interp(f / C.FPS, T[:2], [x["presa_" + q][3] for x in X[:2]])
            su = (W.AGGANCIO[0], W.AGGANCIO[1] - pende, W.AGGANCIO[2])
            apre = float(np.clip(passa[f] / 0.35, 0, 1))
            stende = float(liscio((passa[f] - 0.45) / 0.55))
            for nome in DITA:
                asse = verso(np.cross(verso(d[nome][3] - d[nome][0]), C.MANI.palmo[q]))
                for i in range(3):
                    pb = ob.pose.bones[f"DEF-{nome}.0{i + 1}.{q}"]
                    meta = pb.rotation_quaternion.copy()
                    pb.rotation_quaternion = (1, 0, 0, 0)
                    C.S.ruota(ob, pb.name, C.Vector(asse), su[i] + (APERTA[i] - su[i]) * apre)
                    r = pb.rotation_quaternion.copy()
                    if r.dot(meta) < 0:
                        meta.negate()
                    pb.rotation_quaternion = r.slerp(meta, stende)
                    pb.keyframe_insert("rotation_quaternion", frame=f)


PEZZI = ("w_stivali", "w_braghe", "w_giacca", "w_farsetto", "w_borsa", "w_pendente_1", "w_pendente_2", "wren_mano_sx", "wren_mano_dx")


def misura(ob, n, alto, profondo):
    """Quanto ogni pezzo entra nella pietra a ogni fotogramma: metri e se la via piu' corta per uscire e' in su o indietro."""
    esce = {}
    for f in range(n):
        bpy.context.scene.frame_set(f)
        g = bpy.context.evaluated_depsgraph_get()
        for nome in PEZZI:
            o = bpy.data.objects[nome]
            me = o.evaluated_get(g).to_mesh()
            v = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            w = np.array(o.matrix_world)
            v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
            lati = {"": np.ones(len(v), bool)} if nome != "w_stivali" else {" L": v[:, 0] > ob.pose.bones["DEF-hips"].head.x, " R": v[:, 0] <= ob.pose.bones["DEF-hips"].head.x}
            for lato, sua in lati.items():
                d = np.where(sua & (v[:, 1] > -profondo), np.minimum(-v[:, 1], alto - v[:, 2]), 0)
                i = d.argmax()
                e = esce.setdefault(nome + lato, np.zeros((n, 2)))
                if d[i] > 0:
                    e[f, 0 if alto - v[i, 2] <= -v[i, 1] else 1] = d[i]
            o.evaluated_get(g).to_mesh_clear()
    return esce


def largo(x, s):
    i = np.arange(len(x))
    return (np.exp(-0.5 * ((i[:, None] - i[None]) / s) ** 2) * np.maximum(x, 0)[None]).max(1)


def scatti(ob, n):
    prima, peggio = None, {}
    for f in range(n):
        bpy.context.scene.frame_set(f)
        ora = {b.name: b.matrix.to_quaternion() for b in ob.pose.bones if b.name.startswith(("DEF-thigh.", "DEF-shin.", "DEF-foot.", "DEF-upper_arm.", "DEF-forearm.", "DEF-hand.", "DEF-spine", "DEF-head", "DEF-hips")) and "tw" not in b.name}
        if prima:
            for b, r in ora.items():
                a = math.degrees(r.rotation_difference(prima[b]).angle)
                a = min(a, 360 - a)
                if a > peggio.get(b, (0, 0))[0]:
                    peggio[b] = (round(a, 1), f)
        prima = ora
    return peggio


def main():
    percorso, rig, uscita = sys.argv[1:4]
    giri_prova = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    with open(percorso) as f:
        scheda = json.load(f)
    X, alto, profondo, c = scheda["pose"], scheda["parete"]["alto"], scheda["parete"]["profondo"], scheda["cammina"]
    T = [x["t"] for x in X]
    mossa = os.path.join(os.path.dirname(os.path.abspath(rig)), c["mossa"])
    prese = S.leggi_mossa(mossa, [f % c["giro"] for f in range(c["da"], c["da"] + c["quanti"])], C.forma_scarpone)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    stati = []
    for x in X:
        W.posa(P, x, forma, alto)
        stati.append(S.stato(P, forma))
    coda = dalla_camminata(scheda, prese, stati[-1]["pianta L"], alto, T[-1])
    n = round(coda[0][-1] * C.FPS) + 1
    via = {"bacino": np.zeros((n, 3)), "piede_L": np.zeros((n, 3)), "piede_R": np.zeros((n, 3)), "mano_L": np.zeros(n), "mano_R": np.zeros(n)}
    az = None
    for giro in range(giri_prova):
        pose, mis, mani = monta(P, scheda, X, stati, T, coda, forma, alto, n, via)
        poggia = {q: mani[q][1] * (1 - mani[q][2]) for q in "LR"}
        vivo = {q: [(np.array((3, -4, 2, 5, 0)) * (1 - w) + np.array(scheda["moto"]["dita_stese"]) * w).tolist() for w in poggia[q]] for q in "LR"}
        chiude = {q: 0.25 * (1 - poggia[q]) for q in "LR"}
        if az:
            bpy.data.actions.remove(az)
        cc = {"n": n, "ciclo": False, "vivo": vivo, "lembi": np.zeros(n), "chiude_dita": chiude}
        az = C.scrivi(ob, cc, P, pose, scheda["nome"])
        ferma_mani(ob, P, pose, mani, X, T)
        e = misura(ob, n, alto, profondo)
        print("giro", giro, "nella pietra mm (fotogramma):", {k: (round(1000 * v.max()), int(v.max(1).argmax())) for k, v in e.items() if v.max() > 0.002}, flush=True)
        if giro == giri_prova - 1 or max(v.max() for k, v in e.items() if "mano" not in k) < 0.003:
            break
        for q in "LR":
            s = e["w_stivali " + q]
            via["piede_" + q] += np.column_stack([np.zeros(n), largo(s[:, 1], 2.5), largo(s[:, 0], 2.5)])
        corpo = np.max([v for k, v in e.items() if "mano" not in k and "stivali" not in k], axis=0)
        via["bacino"] += np.column_stack([np.zeros(n), largo(corpo[:, 1], 6), largo(corpo[:, 0], 6)])
    for k, m in mis.items():
        f, v = np.array(list(m)), np.array(list(m.values()))
        print(k, f"{v.min():.2f} a {f[v.argmin()]}, {v.max():.2f} a {f[v.argmax()]}")
    print("scatti gradi per fotogramma", {b[4:]: x for b, x in scatti(ob, n).items() if x[0] > 9})
    # sul posto: la strada e' quella del bacino, in avanti e in alto, senza tornare indietro
    bac = np.array([p[1]["DEF-hips"] for p in pose])
    nodi = np.unique(np.r_[0:n:6, n - 1])
    avanti = PchipInterpolator(nodi, np.maximum.accumulate(-bac[nodi, 1]))(np.arange(n))
    fine = liscio((np.arange(n) / C.FPS - T[2]) / (T[-1] + 0.2 - T[2]))
    piedi_a = np.maximum.accumulate(PchipInterpolator(nodi, bac[nodi, 2])(np.arange(n))) - P.testa["DEF-hips"][2]
    su = piedi_a * (1 - fine) + alto * fine
    sposta = np.column_stack([np.zeros(n), avanti, -su])
    ferme = [(d, {o: x + s for o, x in p.items()}, b + s) for (d, p, b), s in zip(pose, sposta, strict=True)]
    appoggia_cintura.appoggia(ob, n)
    appoggia_giacca.appoggia(ob, n)
    stati[0]["resto"] = {}
    S.raccorda(ob, az, stati + coda[1], np.r_[T, coda[0]].tolist(), n)
    anca = ob.pose.bones["DEF-hips"]
    for f, (_, _, b) in enumerate(ferme):
        anca.location = C.Vector(P.riposo["DEF-hips"].T @ b)
        anca.keyframe_insert("location", frame=f)
    moto = {"fps": C.FPS, "faccia": round(float(avanti[0]), 4), "bordo": round(float(alto - su[0]), 4)}
    moto["avanti"] = [round(float(v - avanti[0]), 4) for v in avanti]
    moto["su"] = [round(float(v - su[0]), 4) for v in su]
    moto["fasi"] = {x["nome"].split(" ")[0]: x["t"] for x in X}
    with open(os.path.splitext(uscita)[0] + "_moto.json", "w") as f:
        json.dump(moto, f)
    print("fotogrammi", n, "secondi", round(n / C.FPS, 2))
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
