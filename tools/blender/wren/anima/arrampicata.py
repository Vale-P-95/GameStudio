"""Ciclo di arrampicata dalle quattro pose approvate: python3 arrampicata.py schede/arrampicata.json rig.blend uscita.blend

Mano destra, mano sinistra, piede sinistro, piede destro: a fine giro Wren e' piu' in alto di "passo" metri, nella stessa posa.
Mani e punte in appoggio restano ferme sulla pietra; il corpo passa per le pose. La mossa salvata resta sul posto: nel gioco sale la
capsula, a velocita' costante (az["velocita"]). Alla fine si misurano presa, ginocchia, caviglie e stoffa che entra nel muro.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appoggia_cintura
import cammina as C
import parete_pose as W
from mani import verso

APERTA = (12.0, 22.0, 10.0)  # dita della mano che va a cercare la presa


def giro_chiuso(T, x, u, passo=0.0, morbido=True):
    """Curva periodica per le pose: x (pose per valori) ai tempi T, con un avanzamento per giro sul solo valore verticale."""
    x = np.asarray(x, float)
    x = x.reshape(len(T), -1)
    t = np.concatenate([np.array(T) + k for k in (-2, -1, 0, 1, 2)])
    y = np.concatenate([x + k * np.asarray(passo) for k in (-2, -1, 0, 1, 2)])
    return (CubicSpline if morbido else PchipInterpolator)(t, y)(u)


def volo(u, da, a):
    """Quanto e' avanzato il passo (0-1, parte e arriva piano) e quanto e' staccato dalla pietra (0-1)."""
    w = ((u - da) % 1.0) / (a - da)
    dentro = w < 1
    w = np.clip(w, 0, 1)
    s = w**3 * (10 - 15 * w + 6 * w * w)
    giri = np.floor(u - da) + 1  # passi gia' fatti
    return np.where(dentro, s, 1.0) + giri - 1, np.where(dentro, 4 * s * (1 - s), 0.0)


def curve(scheda, n):
    """I dati di ogni fotogramma, nella forma che vuole `parete_pose.posa`."""
    g, X = scheda["ciclo"], scheda["pose"]
    T, passo, u = g["tempi"], g["passo"], np.arange(n) / n
    esce = [{"nome": str(k)} for k in range(n)]

    def metti(nome, valori, **altro):
        v = giro_chiuso(T, valori, u, **altro)
        for k in range(n):
            esce[k][nome] = v[k].tolist()

    metti("bacino", [x["bacino"] for x in X], passo=[0, 0, passo])
    for nome in ("giro_bacino", "giro_petto", "giro_testa"):
        metti(nome, [x[nome] for x in X])
    for q in "LR":
        m, p = g["mano_" + q], g["piede_" + q]
        s, via = volo(u, *m["volo"])
        gomito, spalla, pende = (giro_chiuso(T, [x["presa_" + q][i] for x in X], u, morbido=False) for i in (1, 2, 3))
        sp, viap = volo(u, *p["volo"])
        resto = giro_chiuso(T, [[x["parete_" + q][2], x["parete_" + q][3]] for x in X], u, morbido=False)
        gin = giro_chiuso(T, [x["ginocchio_" + q] for x in X], u, morbido=False)
        for k in range(n):
            punto = [m["x"] + m["fuori"] * via[k], m["z"] + passo * s[k], W.SPORGE + m["stacca"] * via[k]]
            esce[k]["presa_" + q] = [punto, gomito[k].tolist(), spalla[k].tolist(), float(pende[k, 0])]
            esce[k]["libera_" + q] = float(min(1, 1.6 * via[k] ** 0.5))
            esce[k]["parete_" + q] = [p["x"], p["z"] + passo * sp[k], *resto[k].tolist(), 0.0, p["stacca"] * viap[k]]
            esce[k]["ginocchio_" + q] = gin[k].tolist()
    return esce


def ferma_mani(ob, P, pose, dati):
    """Dopo `scrivi`: la mano resta dov'e' la presa (niente molla del polso) e le dita si aprono in volo e si chiudono sul bordo."""
    n = len(dati)
    for f in range(n + 1):
        k = f % n
        P.d, P.p, P.scosta = pose[k]
        P.scrivi()
        for q in "LR":
            ob.pose.bones["DEF-hand." + q].keyframe_insert("rotation_quaternion", frame=f)
            d, x = C.MANI.j[q], dati[k]
            su = (W.AGGANCIO[0], W.AGGANCIO[1] - x["presa_" + q][3], W.AGGANCIO[2])
            piega = [a + (b - a) * x["libera_" + q] for a, b in zip(su, APERTA, strict=True)]
            for nome in ("f_index", "f_middle", "f_ring", "f_pinky"):
                asse = verso(np.cross(verso(d[nome][3] - d[nome][0]), C.MANI.palmo[q]))
                for i in range(3):
                    pb = ob.pose.bones[f"DEF-{nome}.0{i + 1}.{q}"]
                    pb.rotation_quaternion = (1, 0, 0, 0)
                    C.S.ruota(ob, pb.name, C.Vector(asse), piega[i])
                    pb.keyframe_insert("rotation_quaternion", frame=f)


def misura(ob, n):
    """Sulla mesh vestita: stoffa e cuoio che entrano nel muro (y < 0), e scatti fra un fotogramma e l'altro."""
    entra, prima, scatti = {}, None, 0.0
    urta = {k: np.zeros(n) for k in ("w_stivali L", "w_stivali R", "corpo")}
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        g = bpy.context.evaluated_depsgraph_get()
        for nome in ("w_stivali", "w_braghe", "w_giacca", "w_farsetto", "w_borsa", "wren_testa"):
            o = bpy.data.objects[nome]
            me = o.evaluated_get(g).to_mesh()
            v = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            for lato, sua in (("L", v[:, 0] > 0), ("R", v[:, 0] < 0)):
                i = np.argmin(np.where(sua, v[:, 1], 9))
                chiave = f"{nome} {lato}" if nome == "w_stivali" else "corpo"
                urta[chiave][f % n] = max(urta[chiave][f % n], -v[i, 1])
                if -v[i, 1] > entra.get(nome + " " + lato, (0.003, 0))[0]:
                    entra[nome + " " + lato] = (round(float(-v[i, 1]), 3), f, round(float(v[i, 2]), 2))
        ora = {b.name: (b.matrix.to_quaternion(), np.array(b.head)) for b in ob.pose.bones if b.name.startswith(("DEF-thigh.L", "DEF-thigh.R", "DEF-shin", "DEF-foot", "DEF-upper", "DEF-fore", "DEF-spine", "DEF-head"))}
        if prima:
            for b, (q, _) in ora.items():
                a = math.degrees(q.rotation_difference(prima[b][0]).angle)
                a = min(a, 360 - a)
                if a > scatti:
                    scatti, dove = a, (b, f)
        prima = ora
    print("NEL MURO m, fotogramma, quota:", entra or "niente", "| giro massimo in un fotogramma", round(scatti, 1), dove)
    i = np.arange(n)
    lontano = np.minimum(abs(i[:, None] - i), n - abs(i[:, None] - i))
    return {k: (np.exp(-0.5 * (lontano / 5) ** 2) * x[None]).max(1) for k, x in urta.items()}


def main():
    percorso, rig, uscita = sys.argv[1:4]
    with open(percorso) as f:
        scheda = json.load(f)
    g, alto = scheda["ciclo"], scheda["parete"]["alto"]
    n = round(g["durata"] * C.FPS)
    dati = curve(scheda, n)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    for giro in range(3):  # la prima passata misura, le altre staccano piedi e bacino di quanto entravano
        pose, mis = [], []
        for k, x in enumerate(dati):
            mis.append(W.posa(P, x, forma, alto - g["passo"] * k / n))
            pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
        c = {"n": n, "ciclo": True, "vivo": {q: [(3, -4, 2, 5, 0)] * n for q in "LR"}, "lembi": np.zeros(n), "chiude_dita": {q: np.full(n, 0.25) for q in "LR"}}
        az = C.scrivi(ob, c, P, pose, scheda["nome"])
        ferma_mani(ob, P, pose, dati)
        urta = misura(ob, n)
        if giro == 2 or max(x.max() for x in urta.values()) < 0.003:
            break
        for k, x in enumerate(dati):
            for q in "LR":
                x["parete_" + q][5] += float(urta["w_stivali " + q][k])
            x["bacino"][1] += float(urta["corpo"][k])
        bpy.data.actions.remove(az)
    for arto in ("mano L", "mano R", "gamba L", "gamba R"):
        voci = {v: np.array([m[arto][v] for m in mis]) for v in mis[0][arto]}
        print(arto, {v: f"{x.min():g} a {x.argmin()}, {x.max():g} a {x.argmax()}" for v, x in voci.items()})
    appoggia_cintura.appoggia(ob, n, True)
    az["velocita"], az["passo"] = g["passo"] / g["durata"], g["passo"]
    pietre = [(g["mano_" + q]["x"], g["mano_" + q]["z"]) for q in "LR"] + [(g["piede_" + q]["x"], g["piede_" + q]["z"] + 0.018) for q in "LR"]
    az["pietre"] = [v for x, z in pietre for v in (x, alto + z)]
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
