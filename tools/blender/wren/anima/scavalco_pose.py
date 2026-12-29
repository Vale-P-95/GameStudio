"""Pose chiave ferme dello scavalco: python3 scavalco_pose.py schede/scavalco.json rig.blend uscita.blend

Tutto e' nel mondo del muretto: la faccia sta a y = 0, la cima arriva a y = -profondo, Wren corre verso -Y.
Una posa per fotogramma. Una mano puo' poggiare sul muretto ("poggia_L"): palmo in basso, dita stese in avanti.
"""

import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import angoli_gambe as A
import appoggia_cintura
import cammina as C
import chiavi as K
import salti as S
from mani import cornice, giro_su_osso, ruota_su, verso

SPESSORE = 0.037  # dal piano della pietra all'osso del polso
STESA = (-18.0, -36.0, -50.0, -60.0, -12.0)  # dita distese contro la pietra


def polso_poggiato(q, punto, giro, inclina):
    """Dove sta il polso e come gira la mano con il palmo in `punto`, dita in avanti."""
    avanti = C.giro("Z", giro) @ C.giro("X", inclina) @ np.array([0, -1.0, 0])
    palmo = verso(np.array([0, 0, -1.0]) - np.dot([0, 0, -1.0], avanti) * avanti)
    mano = cornice(avanti, palmo) @ cornice(C.MANI.asse[q], C.MANI.palmo[q]).T
    return np.array(punto, float) - avanti * 0.055 + np.array([0, 0, SPESSORE]), mano


def braccio_poggiato(P, q, punto, petto, giro, inclina, gomito, spalla):
    """Il palmo sta in `punto`; il gomito si apre verso `gomito`. Ritorna quanto e' teso il braccio e quanto piega il polso."""
    s = K.LATO[q]
    polso, mano = polso_poggiato(q, punto, giro, inclina)
    P.metti(f"DEF-shoulder.{q}", petto @ C.giro("Z", -s * spalla[1]) @ C.giro("Y", -s * spalla[0]))
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("upper_arm", "forearm"))
    alto = P.posto(f"DEF-upper_arm.{q}")
    go, arriva, tesa = C.due_ossa(alto, polso, a, b, np.array(gomito, float), 0.995)
    u, f = verso(go - alto), verso(arriva - go)
    n = verso(np.cross(u, f))
    u0, f0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("upper_arm", "forearm"))
    n0 = np.cross(u0, f0)
    P.metti(f"DEF-upper_arm.{q}", cornice(u, n) @ cornice(u0, n0).T)
    av = cornice(f, n) @ cornice(f0, n0).T
    giro_polso = giro_su_osso(av, mano, f0)
    P.metti(f"DEF-forearm.{q}", ruota_su(av, f, giro_polso * 0.55))
    P.metti(f"DEF-hand.{q}", mano)
    piega = math.degrees(math.acos(np.clip(np.dot(verso(mano @ C.MANI.asse[q]), f), -1, 1)))
    return {"braccio teso": round(tesa, 2), "polso piega": round(piega), "polso gira": round(giro_polso), "manca mm": round(1000 * float(np.linalg.norm(arriva - polso)))}


def gamba_angoli(P, q, angoli):
    """Gamba decisa dalle giunture: anca avanti, in fuori, giro; ginocchio; caviglia (+ punta giu'); dita. Vedi angoli_gambe.py."""
    s = K.LATO[q]
    avanti, fuori, giro, ginocchio, caviglia, dita = angoli
    ossa = P.ob.data.bones
    t, h = (A.terna(ossa[f"DEF-{n}.{q}"]) for n in ("thigh", "shin"))
    coscia = P.d["DEF-hips"] @ C.giro("X", -avanti) @ C.giro("Y", -s * fuori) @ C.giro("Z", s * giro) @ t.T
    stinco = coscia @ t @ C.giro("X", ginocchio) @ h.T
    piede = stinco @ h @ C.giro("X", caviglia) @ h.T
    for nome, rot in (("thigh", coscia), ("shin", stinco), ("foot", piede), ("toe", piede @ C.giro("X", -dita))):
        P.metti(f"DEF-{nome}.{q}", rot)
    return {"ginocchio": ginocchio}


def posa(P, x, forma):
    m = {}
    petto = K.metti_tronco(P, x, np.zeros(3))
    for q in "LR":
        if "poggia_" + q in x:
            m["mano " + q] = braccio_poggiato(P, q, *x["poggia_" + q][:1], petto, *x["poggia_" + q][1:])
        else:
            S.braccio(P, q, x["braccio_" + q], petto, x.get("polso", 0.1))
        if "gamba_" + q in x:
            m["gamba " + q] = gamba_angoli(P, q, x["gamba_" + q])
            continue
        px, py, pz, punta_giu, giro = x["piede_" + q][:5]
        rz = C.giro("Z", giro) @ C.giro("Y", x.get("rotola_" + q, 0.0))
        r = rz @ C.giro("X", punta_giu)
        dita = rz @ C.giro("X", punta_giu - (x["piede_" + q][5] if len(x["piede_" + q]) > 5 else 0.0))
        guarda = np.array(x.get("ginocchio_" + q, [0.1 * K.LATO[q], -1.0, 0.4]), float)
        tesa, piega = S.gamba(P, q, np.array([px, py, pz + forma[q]["pianta"][2]]), r, dita, verso(guarda), forma)
        m["gamba " + q] = {"allungo": round(float(tesa), 2), "ginocchio": round(piega)}
    return m


def main():
    percorso, rig, uscita = sys.argv[1:4]
    with open(percorso) as f:
        scheda = json.load(f)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    pose = []
    for x in scheda["pose"]:
        m = posa(P, x, forma)
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
        print("==", x["nome"], m, "bacino z", round(float(P.p["DEF-hips"][2]), 2))
    vivo = {q: [STESA if "poggia_" + q in x else (3, -4, 2, 5, 0) for x in scheda["pose"]] for q in "LR"}
    c = {
        "n": len(pose),
        "ciclo": False,
        "vivo": vivo,
        "lembi": np.zeros(len(pose)),
        "chiude_dita": {q: np.array([0.0 if "poggia_" + q in x else x.get("dita", 0.25) for x in scheda["pose"]]) for q in "LR"},
    }
    C.scrivi(ob, c, P, pose, scheda["nome"])
    appoggia_cintura.appoggia(ob, len(pose), ferme=True)
    lar, pro, alto = 1.6, scheda["muretto"]["profondo"], scheda["muretto"]["alto"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -pro / 2, alto / 2))
    muro = bpy.context.object
    muro.name, muro.scale = "muretto", (lar, pro, alto)
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
