"""Salti costruiti da pose chiave che nascono da una mossa gia' fatta e finiscono dentro un'altra.

    python3 salti.py scheda.json rig.blend uscita.blend

La scheda elenca le chiavi nel tempo. Una chiave presa da una mossa ("da", "f") porta la posa intera di quel
fotogramma; le altre danno bacino, busto, braccia e piedi a mano. Dei piedi si muove il punto sotto l'avampiede: mentre
il tallone si alza o scende il piede resta fermo a terra. Il corpo resta sul posto: avanti e in alto lo sposta il gioco.
Metri, gradi, secondi; Wren guarda verso -Y, la sua sinistra e' +X.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cammina as C
import chiavi as K
import tocca_corpo
from colpo_chiavi import curva, giri
from mani import cornice, giro_su_osso, ruota_su, verso

TRONCO = ["DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-neck", "DEF-head"]
BRACCIO = ["DEF-shoulder", "DEF-upper_arm", "DEF-forearm", "DEF-hand"]
GAMBA = ["DEF-thigh", "DEF-shin", "DEF-foot", "DEF-toe"]


def ossa(q):
    return [f"{o}.{q}" for o in BRACCIO + GAMBA]


def stato(P, forma):
    """Posa intera con i piedi detti dal punto d'appoggio e il ginocchio da dove guarda."""
    s = {"bacino": P.scosta.copy(), "rot": {n: P.d[n].copy() for n in TRONCO + ossa("L") + ossa("R")}}
    for q in "LR":
        caviglia, pianta = (np.array(forma[q][k], float) for k in ("caviglia", "pianta"))
        cav = P.p[f"DEF-foot.{q}"]
        s["pianta " + q] = cav + P.d[f"DEF-foot.{q}"] @ (pianta - caviglia)
        g, anca = P.p[f"DEF-shin.{q}"], P.p[f"DEF-thigh.{q}"]
        a = verso(cav - anca)
        s["ginocchio " + q] = verso(g - anca - np.dot(g - anca, a) * a)
    return s


def leggi_mossa(percorso, fotogrammi, forma_di):
    """Le pose di una mossa salvata, ai fotogrammi chiesti."""
    bpy.ops.wm.open_mainfile(filepath=percorso)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma, esce = C.Posa(ob), forma_di(ob), {}
    for f in sorted(set(fotogrammi)):
        bpy.context.scene.frame_set(int(f), subframe=f - int(f))
        P.inizia(np.zeros(3))
        for n in TRONCO + ossa("L") + ossa("R"):
            P.d[n] = np.array(ob.pose.bones[n].matrix.to_3x3()) @ P.riposo[n].T
            P.p[n] = np.array(ob.pose.bones[n].head)
        P.scosta = P.p["DEF-hips"] - P.testa["DEF-hips"]
        esce[f] = stato(P, forma)
        esce[f]["resto"] = {b.name: b.rotation_quaternion.copy() for b in ob.pose.bones if b.name not in P.d}
    return esce


def braccio(P, q, b, petto, pende=0.1):
    """b: avanti, apri, gomito, volge (l'avambraccio verso fuori), spalla su, spalla avanti."""
    s = K.LATO[q]
    avanti, apri, gomito, volge, su, spinge = b
    P.metti(f"DEF-shoulder.{q}", petto @ C.giro("Z", -s * spinge) @ C.giro("Y", -s * su))
    u = petto @ C.giro("X", -avanti) @ C.giro("Y", -s * apri) @ np.array([0, 0, -1.0])
    n = petto @ C.giro("X", -avanti) @ C.giro("Y", -s * apri) @ np.array([-1.0, 0, 0])
    n = ruota_su(np.eye(3), u, s * volge) @ n
    f = ruota_su(np.eye(3), n, gomito) @ u
    u0, f0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("upper_arm", "forearm"))
    n0 = np.cross(u0, f0)
    P.metti(f"DEF-upper_arm.{q}", cornice(u, n) @ cornice(u0, n0).T)
    av = cornice(f, n) @ cornice(f0, n0).T
    # il palmo guarda verso il corpo e un poco in basso
    palmo = verso(n * s + np.cross(f, n) * 0.35)
    mano = C.MANI.orienta(q, f, palmo, pende)
    P.metti(f"DEF-forearm.{q}", ruota_su(av, f, giro_su_osso(av, mano, f0) * 0.4))
    P.metti(f"DEF-hand.{q}", mano)


def gamba(P, q, pianta, r_piede, r_punta, guarda, forma, distesa=0.995):
    caviglia, perno = (np.array(forma[q][k], float) for k in ("caviglia", "pianta"))
    cav = pianta + r_piede @ (caviglia - perno)
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("thigh", "shin"))
    anca = P.posto(f"DEF-thigh.{q}")
    g, cav, tesa = C.due_ossa(anca, cav, a, b, guarda, distesa)
    asse = np.cross(verso(cav - anca), guarda)  # dal piano anca-caviglia: con la coscia il lato si ribalta oltre `guarda`
    t0, h0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("thigh", "shin"))
    lat = np.cross(t0, np.array([0.05 * K.LATO[q], -1, 0]))
    P.metti(f"DEF-thigh.{q}", cornice(g - anca, asse) @ cornice(t0, lat).T)
    P.metti(f"DEF-shin.{q}", cornice(cav - g, asse) @ cornice(h0, lat).T)
    P.metti(f"DEF-foot.{q}", r_piede)
    P.metti(f"DEF-toe.{q}", r_punta)
    piega = 180 - math.degrees(math.acos(np.clip(np.dot(verso(anca - g), verso(cav - g)), -1, 1)))
    return tesa, piega


def posa_a_mano(P, x, forma):
    petto = K.metti_tronco(P, x, np.zeros(3))
    for q in "LR":
        braccio(P, q, x["braccio_" + q], petto, x.get("polso", 0.1))
        sx, sy, sz, punta_giu, giro = x["piede_" + q][:5]
        rz = C.giro("Z", giro)
        r = rz @ C.giro("X", punta_giu)
        dita = rz @ C.giro("X", punta_giu - x["piede_" + q][5] if len(x["piede_" + q]) > 5 else punta_giu)
        p = np.array([sx, sy, sz + forma[q]["pianta"][2]])
        guarda = verso(rz @ np.array([0.08 * K.LATO[q], -1, 0]) + 0.35 * P.d["DEF-hips"] @ np.array([0, -1, 0]) + np.array([0, 0, 0.5]))
        gamba(P, q, p, r, dita, guarda, forma)
    s = stato(P, forma)
    for q in "LR":
        s["pianta " + q] = np.array([*x["piede_" + q][:2], x["piede_" + q][2] + forma[q]["pianta"][2]])
    return s


def aggiusta(s, x):
    """Ritocchi a una posa presa da una mossa: bacino spostato, tronco piegato in avanti."""
    s = {k: (dict(v) if isinstance(v, dict) else v.copy()) for k, v in s.items()}
    s["bacino"] += np.array(x.get("bacino_piu", (0, 0, 0)), float)
    for i, n in enumerate(TRONCO[1:4], 1):
        s["rot"][n] = C.giro("X", x.get("busto_piu", 0.0) * i / 3) @ s["rot"][n]
    for q in "LR":
        s["pianta " + q] += np.array(x.get("piedi_piu", (0, 0, 0)), float)
        g = C.giro("X", -x.get("braccia_piu", {}).get(q, 0.0))
        for o in BRACCIO[1:]:
            s["rot"][f"{o}.{q}"] = g @ s["rot"][f"{o}.{q}"]
    return s


def strada(scheda, t):
    """Metri percorsi al secondo t, dalla velocita' data nella scheda."""
    v = np.array(scheda.get("velocita", [[0, 0.0], [1, 0.0]]), float)
    fitto = np.linspace(0, max(v[-1, 0], np.max(t)), 4000)
    vel = PchipInterpolator(v[:, 0], v[:, 1])(np.clip(fitto, v[0, 0], v[-1, 0]))
    return np.interp(t, fitto, np.r_[0, np.cumsum((vel[1:] + vel[:-1]) / 2 * np.diff(fitto))])


def pianta_ferma(punto, scheda, t):
    """Durante un appoggio il piede resta fermo nel mondo, qualunque sia la velocita' del corpo."""
    for x in scheda.get("appoggi", []):
        y = x["y"] + strada(scheda, t) - strada(scheda, np.array([x["da"]]))[0]
        fuori = np.maximum(np.maximum(x["da"] - t, t - x["a"]), 0) / 0.05
        w = 1 - np.clip(fuori, 0, 1)
        w = w * w * (3 - 2 * w)
        p = punto["pianta " + x["piede"]]
        p[:, 1] = p[:, 1] * (1 - w) + y * w


def anima(P, scheda, stati, tempi, forma, via=None, ritocca=None):
    """ritocca(punto, rot, t): correzioni alle curve prima di montare i fotogrammi (contatti con un muretto, per esempio)."""
    n = round(tempi[-1] * C.FPS) + 1
    t = np.arange(n) / C.FPS
    ritardi = scheda.get("ritardi", {})
    da = np.array([0.0 if "da" in x else 1.0 for x in scheda["chiavi"]])  # le pose prese da una mossa non si spostano
    morbido = scheda.get("morbido", 1.2)

    def quando(parte):
        return np.array(tempi) + da * ritardi.get(parte, 0.0)

    rot = {}
    for nome in TRONCO + ossa("L") + ossa("R"):
        parte = nome.replace("DEF-", "").split(".")[0]
        rot[nome] = giri(quando(parte), [s["rot"][nome] for s in stati], t, morbido)
    punto = {k: curva(quando(k.split()[0]), [s[k] for s in stati], t, morbido) for k in stati[0] if k not in ("rot", "resto")}
    pianta_ferma(punto, scheda, t)
    if ritocca:
        ritocca(punto, rot, t)
    pose, mis = [], {}
    for k in range(n):
        P.inizia(punto["bacino"][k].copy())
        for nome in TRONCO:
            P.metti(nome, rot[nome][k])
        for q in "LR":
            m = gamba(P, q, punto["pianta " + q][k], rot[f"DEF-foot.{q}"][k], rot[f"DEF-toe.{q}"][k], verso(punto["ginocchio " + q][k]), forma)
            mis.setdefault("ginocchio " + q, []).append(m[1])
            mis.setdefault("allungo " + q, []).append(m[0])
            w = C.da_vettore(via[q][k]) if via else np.eye(3)
            for o in BRACCIO:
                P.metti(f"{o}.{q}", rot[f"{o}.{q}"][k] if o == "DEF-shoulder" else w @ rot[f"{o}.{q}"][k])
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
    c = {
        "n": n,
        "ciclo": False,
        "chiude_dita": curva(tempi, [[x.get("dita", 0.3)] for x in scheda["chiavi"]], t, 2.0)[:, 0],
        "vivo": {q: [[4 * math.sin(6.28 * (x / 1.6 + 0.13 * j + (q == "R") * 0.43)) for j in range(5)] for x in t] for q in "LR"},
        "lembi": curva(tempi, [[x.get("lembi", 1.0)] for x in scheda["chiavi"]], t, 2.0)[:, 0],
    }
    return c, pose, mis


def raccorda(ob, az, stati, tempi, n, entra=8, esce=14):
    """Giacca, cintura, capelli e dita partono e finiscono come nella mossa da cui il salto nasce e in cui finisce."""
    for primo, quanti in ((True, entra), (False, esce)):
        for k in range(quanti):
            f = k if primo else n - 1 - k
            i = min(range(len(tempi)), key=lambda j: abs(tempi[j] - f / C.FPS))
            i = max(j for j in range(i + 1) if "resto" in stati[j]) if primo else min(j for j in range(i, len(stati)) if "resto" in stati[j])
            x = 1 - k / quanti
            x = x * x * (3 - 2 * x)
            bpy.context.scene.frame_set(f)
            for nome, meta in stati[i]["resto"].items():
                pb = ob.pose.bones[nome]
                q = pb.rotation_quaternion.copy()
                if q.dot(meta) < 0:
                    meta = -meta
                pb.rotation_quaternion = q.slerp(meta, x)
                pb.keyframe_insert("rotation_quaternion", frame=f)


def main():
    percorso, rig, uscita = sys.argv[1:4]
    with open(percorso) as f:
        scheda = json.load(f)
    qui = os.path.dirname(os.path.abspath(rig))
    chiavi, prese = scheda["chiavi"], {}
    for m in {x["da"] for x in chiavi if "da" in x}:
        prese[m] = leggi_mossa(os.path.join(qui, scheda["mosse"][m]), [x["f"] for x in chiavi if x.get("da") == m], C.forma_scarpone)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    stati = [aggiusta(prese[x["da"]][x["f"]], x) if "da" in x else posa_a_mano(P, x, forma) for x in chiavi]
    tempi = [x["t"] for x in chiavi]
    c, pose, mis = anima(P, scheda, stati, tempi, forma)
    az = C.scrivi(ob, c, P, pose, scheda["nome"])
    corpo, n = tocca_corpo.Corpo(), c["n"]
    via = {q: np.zeros((n, 3)) for q in "LR"}
    for giro in range(4):
        spinte, peggio = {q: np.zeros((n, 3)) for q in "LR"}, {}
        for f in range(0, n, 3):
            for q, (dentro, p, fuori, pezzo, dove) in corpo.peggiore(f).items():
                if dentro > peggio.get(q, (0,))[0]:
                    peggio[q] = (round(dentro, 4), f, pezzo, dove)
                if dentro > 0.003:
                    leva = p - corpo.ossa[f"DEF-upper_arm.{q}"].head
                    spinte[q][f] = np.array(leva.cross(fuori)) / leva.length_squared * (dentro + 0.004)
        print("giro", giro, "mani nei vestiti (m, fotogramma):", peggio)
        if all(x[0] < 0.005 for x in peggio.values()):
            break
        if giro == 3:
            break
        peso = np.exp(-0.5 * ((np.arange(n)[:, None] - np.arange(n)[None]) / 6.0) ** 2)
        for q in "LR":  # la spinta si distende su una decina di fotogrammi attorno, senza scatti
            forza = np.linalg.norm(spinte[q], axis=1)
            massimo = (peso * forza[None]).max(1)
            media = (peso[:, :, None] * spinte[q][None]).sum(1)
            via[q] += media / np.maximum(1e-9, np.linalg.norm(media, axis=1))[:, None] * massimo[:, None]
        orlo = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 14.0, 0, 1)[:, None]
        orlo = orlo * orlo * (3 - 2 * orlo)  # ai due capi le braccia sono quelle della mossa vicina
        c, pose, mis = anima(P, scheda, stati, tempi, forma, {q: v * orlo for q, v in via.items()})
        bpy.data.actions.remove(az)
        az = C.scrivi(ob, c, P, pose, scheda["nome"])
    raccorda(ob, az, stati, tempi, n)
    for q in "LR":
        print("gamba corta", q, [(i, round(x, 2)) for i, x in enumerate(mis["allungo " + q]) if x > 1.0])
    for k, m in mis.items():
        print(k, [round(float(x), 2) for x in (min(m), max(m))], "salto fra fotogrammi", round(float(np.abs(np.diff(m)).max()), 2))
    passo = {o: max(math.degrees(np.linalg.norm(C.in_vettore([a[0][o] @ b[0][o].T]))) for a, b in zip(pose, pose[1:])) for o in pose[0][0] if o != "root"}
    print("gradi per fotogramma:", {o[4:]: round(x, 1) for o, x in passo.items() if x > 12})
    for k, v in scheda.get("fasi", {}).items():
        az["fase_" + k] = v
    if "velocita" in scheda:
        with open(os.path.splitext(uscita)[0] + "_moto.json", "w") as f:
            json.dump({"fps": C.FPS, "avanti": [round(float(x), 4) for x in strada(scheda, np.arange(n) / C.FPS)]}, f)
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
