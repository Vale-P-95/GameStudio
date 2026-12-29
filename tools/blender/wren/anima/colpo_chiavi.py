"""Anima un colpo dalle pose chiave approvate: ogni parte del corpo ha i suoi tempi, dal basso verso la lama.

    python3 colpo_chiavi.py schede/pesante_tempi.json rig.blend uscita.blend

Le pose vengono da chiavi.py (stessa scheda gia' approvata). Bacino, busto, mani e pugno passano dalle stesse chiavi in
momenti un poco diversi: il bacino parte prima, la lama arriva per ultima, tutto si incontra all'impatto. La spada segue
una rotazione sola del pugno, non due direzioni separate: il filo non puo' ribaltarsi fra una chiave e l'altra.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import azione as A  # noqa: E402
import cammina as C  # noqa: E402
import chiavi as K  # noqa: E402
from mani import ruota_su, verso  # noqa: E402


def morbida(x, sigma):
    r = 6
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    p = np.pad(np.asarray(x, float), ((r, r), (0, 0)), mode="edge")
    return np.column_stack([np.convolve(p[:, i], w / w.sum(), "valid") for i in range(p.shape[1])])


def curva(tempi, valori, t, sigma=1.3):
    """Passa dalle chiavi senza superarle; fuori dalle chiavi resta ferma."""
    v = PchipInterpolator(tempi, np.array(valori, float), axis=0)(np.clip(t, tempi[0], tempi[-1]))
    return morbida(v, sigma)


def giri(tempi, rotazioni, t, sigma=1.6):
    """Rotazioni nel tempo: l'angolo percorso segue una curva morbida lungo gli archi fra le chiavi."""
    q = [Matrix(r).to_quaternion() for r in rotazioni]
    for a, b in zip(q, q[1:]):
        if a.dot(b) < 0:
            b.negate()
    arco = np.r_[0, np.cumsum([max(1e-6, a.rotation_difference(b).angle) for a, b in zip(q, q[1:])])]
    s = PchipInterpolator(tempi, arco)(np.clip(t, tempi[0], tempi[-1]))
    esce = []
    for x in s:
        i = min(int(np.searchsorted(arco, x, "right")) - 1, len(q) - 2)
        esce.append(q[i].slerp(q[i + 1], (x - arco[i]) / (arco[i + 1] - arco[i]))[:])
    esce = morbida(np.array(esce), sigma)
    return [np.array(Quaternion(x / np.linalg.norm(x)).to_matrix()) for x in esce]


def leggi(percorso):
    with open(percorso) as f:
        s = json.load(f)
    with open(os.path.join(os.path.dirname(percorso), s["pose"])) as f:
        base = {p["nome"]: p for p in json.load(f)["pose"]}
    for nome, r in s["ritocchi"].items():
        base[nome] = base[r["da"]] | {k: v for k, v in r.items() if k != "da"}
    return s, [base[n] for n in s["chiavi"]]


def pugni(P, pose, forma, arma):
    """Alle chiavi: rotazione della mano destra, giro del pugno sinistro sul manico, gomiti."""
    destra, sinistra = [], []
    for x in pose:
        m = K.componi(None, P, x, forma, arma)
        destra.append(P.d["DEF-hand.R"].copy())
        sinistra.append([m["braccio L"]["pugno_girato"]])
    return destra, sinistra


def piede_pianta(forma, q, fermo, giro):
    """Il piede dietro gira sull'avampiede: resta fermo quello, non la caviglia."""
    braccio = np.array([0, forma[q]["pianta"][1] - forma[q]["caviglia"][1], 0])
    return (fermo - C.giro("Z", giro) @ braccio)[:2]


def anima(P, s, pose, forma, arma):
    n = round(s["durata"] * C.FPS) + 1
    t = np.arange(n) / C.FPS
    T = s["tempi"]
    v = {k: curva(T[k], [p[k] for p in pose], t) for k in ("bacino", "giro_bacino", "giro_petto", "giro_testa", "mano")}
    destra, sinistra = pugni(P, pose, forma, arma)
    mano_r = giri(T["pugno"], destra, t)
    giro_l = curva(T["pugno"], sinistra, t, 3.0)
    gomiti = {q: curva(T["mano"], [verso(p[f"gomito_{q}"]) for p in pose], t, 3.0) for q in "LR"}
    pl, pr = (np.array(s["piedi"][q], float) for q in "LR")
    sin, des = curva(pl[:, 0], pl[:, 1:], t), curva(pr[:, 0], pr[:, 1:], t, 0.8)
    x0, y0, g0 = pose[0]["piede_L"][:3]
    fermo = np.array([x0, y0, 0]) + C.giro("Z", g0) @ np.array([0, forma["L"]["pianta"][1] - forma["L"]["caviglia"][1], 0])
    esce, mis = [], {}
    asse = {q: arma.presa[q] for q in "LR"}
    for k in range(n):
        posa = {c: v[c][k] for c in ("bacino", "giro_bacino", "giro_petto", "giro_testa")}
        petto = K.metti_tronco(P, posa, np.zeros(3))
        lx, ly = piede_pianta(forma, "L", fermo, sin[k][0])
        piedi = {"L": (lx, ly, *sin[k]), "R": tuple(des[k])}
        for q in "LR":
            g = K.metti_gamba(P, q, piedi[q], forma)
            mis.setdefault("allungo " + q, []).append(g["allungo"])
            mis.setdefault("ginocchio " + q, []).append(g["ginocchio"])
            P.metti(f"DEF-shoulder.{q}", petto)
        mezzo = (P.posto("DEF-upper_arm.L") + P.posto("DEF-upper_arm.R")) / 2
        manico = mezzo + petto @ v["mano"][k]
        lama = verso(mano_r[k] @ asse["R"]["z"])
        nocche = mano_r[k] @ asse["R"]["asse"]
        r = K.metti_braccio(P, "R", arma, manico, lama, nocche, gomiti["R"][k], petto, 0.0)
        ns = ruota_su(np.eye(3), lama, giro_l[k][0]) @ r["nocche"]
        sx = K.metti_braccio(P, "L", arma, manico - lama * arma.sotto, lama, ns, gomiti["L"][k], petto, 0.0)
        for q, m in (("R", r), ("L", sx)):
            for c in ("manca_mm", "gomito", "polso", "giro", "traversa"):
                mis.setdefault(f"{c} {q}", []).append(m[c])
        mis.setdefault("punta", []).append(manico + lama * 0.72)
        esce.append((dict(P.d), dict(P.p), P.scosta.copy()))
    return n, esce, mis


def main():
    percorso, rig, uscita = sys.argv[1:4]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
    s, pose = leggi(percorso)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    arma = A.Arma(P, ob, A.PREDEFINITI, len(pose), None)
    n, esce, mis = anima(P, s, pose, forma, arma)
    c = {"n": n, "ciclo": False, "chiude_dita": 0.3, "lembi": 1.0, "impugna": "RL"}
    az = C.scrivi(ob, c, P, esce, s["nome"])
    for nome, quando in s["fasi"].items():
        az.pose_markers.new(nome).frame = round(quando * C.FPS)
    punta = np.array(mis.pop("punta"))
    vel = np.linalg.norm(np.gradient(punta, axis=0), axis=1) * C.FPS
    print("punta m/s ogni 3 fotogrammi:", [round(float(x), 1) for x in vel[::3]])
    for k, m in mis.items():
        salto = np.abs(np.diff(m)).max()
        print(f"{k}: da {min(m):.1f} a {max(m):.1f}, peggio al {int(np.argmax(m))}, salto {salto:.1f} al {int(np.argmax(np.abs(np.diff(m))))}")
    # scatti: quanto cambia la velocita' angolare di ogni osso fra un fotogramma e il successivo
    peggio = []
    for osso in ("hips", "spine.003", "head", "upper_arm.R", "upper_arm.L", "forearm.R", "forearm.L", "hand.R", "hand.L", "thigh.R", "shin.R", "foot.R", "thigh.L", "foot.L"):
        w = [Matrix(b[0]["DEF-" + osso] @ a[0]["DEF-" + osso].T).to_quaternion().to_exponential_map() for a, b in zip(esce, esce[1:])]
        w = np.degrees(np.array(w))
        d = np.linalg.norm(np.diff(w, axis=0), axis=1)
        peggio.append((round(float(np.linalg.norm(w, axis=1).max()), 1), round(float(d.max()), 1), int(d.argmax()), osso))
    print("gradi/fotogramma, cambio, dove:", peggio)
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
