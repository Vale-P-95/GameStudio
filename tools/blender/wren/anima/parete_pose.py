"""Pose chiave ferme su una parete (appiglio e arrampicata): python3 parete_pose.py schede/appiglio.json rig.blend uscita.blend

Il mondo e' quello della parete: la faccia sta a y = 0 e la pietra occupa y < 0, il bordo e' a z = "alto". Wren guarda
verso -Y. In ogni posa il "bacino" e' dato dal bordo: [di lato, distanza dalla parete, quota rispetto al bordo].
Mani: "presa_L" = dita agganciate a un bordo [x, z dal bordo, sporgenza o distanza dalla parete]; "poggia_L" come nello scavalco, sopra la cima.
Piedi: "parete_L" = punta sulla pietra [x, z dal bordo, tallone giu', giro, dita, distanza]; altrimenti "piede_L"/"gamba_L".
"""

import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appoggia_cintura
import cammina as C
import chiavi as K
import salti as S
import scavalco_pose as V
from mani import cornice, giro_su_osso, ruota_su, verso

SPORGE = 0.05  # quanto escono dal muro le pietre che fanno da appiglio
STACCO = 0.030  # dalla pietra all'asse del polso, a mano appesa
AGGANCIO = (8.0, 78.0, 14.0)  # nocca, seconda e terza falange: le dita girano sul bordo


def braccio_a(P, q, polso, mano, petto, gomito, spalla):
    """Porta il polso in un punto con la mano gia' orientata. gomito: verso cui si apre; spalla: [su, avanti]."""
    s = K.LATO[q]
    P.metti(f"DEF-shoulder.{q}", petto @ C.giro("Z", -s * spalla[1]) @ C.giro("Y", -s * spalla[0]))
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("upper_arm", "forearm"))
    alto = P.posto(f"DEF-upper_arm.{q}")
    go, arriva, tesa = C.due_ossa(alto, polso, a, b, np.array(gomito, float), 0.99)
    u, f = verso(go - alto), verso(arriva - go)
    n = verso(np.cross(u, f))
    u0, f0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("upper_arm", "forearm"))
    n0 = np.cross(u0, f0)
    P.metti(f"DEF-upper_arm.{q}", cornice(u, n) @ cornice(u0, n0).T)
    av = cornice(f, n) @ cornice(f0, n0).T
    gira = giro_su_osso(av, mano, f0)
    P.metti(f"DEF-forearm.{q}", ruota_su(av, f, gira * 0.55))
    P.metti(f"DEF-hand.{q}", mano)
    gradi = lambda x, y: round(math.degrees(math.acos(np.clip(np.dot(verso(x), verso(y)), -1, 1))))
    return {"teso": round(float(tesa), 2), "gomito": gradi(u, f), "omero": gradi(u, petto @ np.array([0, 0, -1.0])),
            "polso piega": gradi(mano @ C.MANI.asse[q], f), "polso gira": round(gira),
            "manca mm": round(1000 * float(np.linalg.norm(arriva - polso)))}


def polso_appeso(q, dove, alto, pende=0.0):
    """Polso e giro della mano appesa: palmo contro la pietra, dita piegate sopra il bordo. pende: gradi del polso staccato dalla pietra."""
    x, z, *y = dove
    y = y[0] if y else 0.0
    su = C.giro("X", pende) @ np.array([0, 0, 1.0])
    mano = cornice(su, C.giro("X", pende) @ np.array([0, -1.0, 0])) @ cornice(C.MANI.asse[q], C.MANI.palmo[q]).T
    d = C.MANI.j[q]
    falange = np.linalg.norm(d["f_middle"][1] - d["f_middle"][0])
    lungo = np.linalg.norm(d["f_middle"][0] - d["polso"]) + falange * 0.95
    polso = np.array([x, STACCO + y, alto + z]) + np.array([0, 0, 0.012]) - su * lungo
    return polso, mano


def presa(P, q, dove, petto, gomito, spalla, alto, pende=0.0):
    return braccio_a(P, q, *polso_appeso(q, dove, alto, pende), petto, gomito, spalla)


def piede_parete(P, q, dove, forma, alto, guarda):
    """La punta dello stivale preme sulla pietra. dove: [x, z della punta dal bordo, tallone giu', giro, dita]."""
    x, z, giu, giro = dove[:4]
    dita = dove[4] if len(dove) > 4 else 0.0
    lontano = dove[5] if len(dove) > 5 else 0.0
    rz = C.giro("Z", giro)
    r = rz @ C.giro("X", -giu)
    rt = r @ C.giro("X", -dita)
    punta, pianta = (np.array(forma[q][k], float) for k in ("punta", "pianta"))
    perno = np.array([x, 0.004 + lontano, alto + z]) - rt @ (punta - pianta)
    g = verso(np.array(guarda, float))
    tesa, piega = S.gamba(P, q, perno, r, rt, g, forma)
    return {"allungo": round(float(tesa), 2), "ginocchio": round(piega)}


def caviglia(P, q):
    """Gradi della caviglia: + punta giu', - punta verso lo stinco. Dal vero circa da -30 a 45."""
    stinco = P.d[f"DEF-shin.{q}"] @ (P.coda[f"DEF-shin.{q}"] - P.testa[f"DEF-shin.{q}"])
    avanti = P.d[f"DEF-foot.{q}"] @ np.array([0, -1.0, 0])
    return round(90 - math.degrees(math.acos(np.clip(np.dot(verso(stinco), avanti), -1, 1))))


def posa(P, x, forma, alto):
    m = {}
    x = dict(x)
    x["bacino"] = np.array(x["bacino"], float) + np.array([0, 0, alto]) - P.testa["DEF-hips"] * np.array([1, 1, 1])
    petto = K.metti_tronco(P, x, np.zeros(3))
    for q in "LR":
        if "presa_" + q in x:
            d = x["presa_" + q]
            m["mano " + q] = presa(P, q, d[0], petto, d[1], d[2], alto, *(d[3:4]))
        elif "poggia_" + q in x:
            p, *resto = x["poggia_" + q]
            m["mano " + q] = V.braccio_poggiato(P, q, [p[0], p[1], alto + p[2]], petto, *resto)
        else:
            S.braccio(P, q, x["braccio_" + q], petto, x.get("polso", 0.1))
        guarda = x.get("ginocchio_" + q, [0.35 * K.LATO[q], -1.0, 0.3])
        if "parete_" + q in x:
            m["gamba " + q] = piede_parete(P, q, x["parete_" + q], forma, alto, guarda)
        elif "gamba_" + q in x:
            m["gamba " + q] = V.gamba_angoli(P, q, x["gamba_" + q])
        else:
            px, py, pz, giu, giro = x["piede_" + q][:5]
            rz = C.giro("Z", giro)
            r, dita = rz @ C.giro("X", giu), x["piede_" + q][5] if len(x["piede_" + q]) > 5 else 0.0
            punto = np.array([px, py, alto + pz + forma[q]["pianta"][2]])
            tesa, piega = S.gamba(P, q, punto, r, rz @ C.giro("X", giu - dita), verso(np.array(guarda, float)), forma)
            m["gamba " + q] = {"allungo": round(float(tesa), 2), "ginocchio": round(piega)}
        m["gamba " + q] = {**m["gamba " + q], "caviglia": caviglia(P, q)}
    return m


def aggancia_dita(ob, pose):
    """Dopo `scrivi`: sulle mani in presa le dita si rifanno, piegate attorno al bordo."""
    for f, x in enumerate(pose):
        for q in "LR":
            if "presa_" + q not in x:
                continue
            d = C.MANI.j[q]
            inclina = x["presa_" + q][3] if len(x["presa_" + q]) > 3 else 0.0
            piega = (AGGANCIO[0], AGGANCIO[1] - inclina, AGGANCIO[2])  # le dita restano piatte sulla cima
            for nome in ("f_index", "f_middle", "f_ring", "f_pinky"):
                w = verso(d[nome][3] - d[nome][0])
                asse = verso(np.cross(w, C.MANI.palmo[q]))
                for i in range(3):
                    pb = ob.pose.bones[f"DEF-{nome}.0{i + 1}.{q}"]
                    pb.rotation_quaternion = (1, 0, 0, 0)
                    C.S.ruota(ob, pb.name, C.Vector(asse), piega[i])
                    pb.keyframe_insert("rotation_quaternion", frame=f)


def appigli(pose, alto):
    """Pietre sporgenti sotto le dita e sotto le punte, una serie per posa: si vedono solo nel loro fotogramma."""
    for f, x in enumerate(pose):
        for lar, z, sotto in x.get("pietre", []):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(lar, SPORGE / 2 - 0.01, alto + z - sotto / 2))
            o = bpy.context.object
            o.name, o.scale = f"pietra_{f}", (0.24, SPORGE + 0.02, sotto)
            for k in range(len(pose)):
                o.hide_render = k != f
                o.keyframe_insert("hide_render", frame=k)


def main():
    percorso, rig, uscita = sys.argv[1:4]
    with open(percorso) as f:
        scheda = json.load(f)
    alto = scheda["parete"]["alto"]
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    pose = []
    for x in scheda["pose"]:
        m = posa(P, x, forma, alto)
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
        print("==", x["nome"])
        for k, v in m.items():
            print("  ", k, v)
    vivo = {q: [V.STESA if "poggia_" + q in x else (3, -4, 2, 5, 0) for x in scheda["pose"]] for q in "LR"}
    chiude = {q: np.array([0.0 if "poggia_" + q in x else x.get("dita", 0.25) for x in scheda["pose"]]) for q in "LR"}
    c = {"n": len(pose), "ciclo": False, "vivo": vivo, "lembi": np.zeros(len(pose)), "chiude_dita": chiude}
    C.scrivi(ob, c, P, pose, scheda["nome"])
    aggancia_dita(ob, scheda["pose"])
    appoggia_cintura.appoggia(ob, len(pose), ferme=True)
    appigli(scheda["pose"], alto)
    pro = scheda["parete"]["profondo"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -pro / 2, alto / 2))
    muro = bpy.context.object
    muro.name, muro.scale = "muretto", (2.4, pro, alto)
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
