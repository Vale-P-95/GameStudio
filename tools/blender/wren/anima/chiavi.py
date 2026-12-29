"""Pose chiave costruite da zero, senza cattura: bacino, busto, piedi, mani e lama si danno a mano in una scheda.

    python3 chiavi.py scheda.json rig.blend uscita.blend

Un fotogramma per posa: serve ad approvare le pose ferme prima di animarle. Lunghezze in metri, angoli in gradi.
Coordinate di Blender: Wren guarda verso -Y, la sua sinistra e' +X. I giri attorno alla verticale sono positivi verso
la sua sinistra. "mano" e' il centro del pugno destro negli assi del petto (sinistra, dietro, alto) dal mezzo delle
spalle; "lama" e "filo" sono direzioni nel mondo.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import azione as A  # noqa: E402
import cammina as C  # noqa: E402
from mani import cornice, giro_su_osso, ruota_su, verso  # noqa: E402

LATO = {"L": 1.0, "R": -1.0}


def gira_corpo(giro, avanti, lato):
    """Rotazione nel mondo: prima la piega in avanti e di lato, poi il giro attorno alla verticale."""
    return C.giro("Z", giro) @ C.giro("Y", lato) @ C.giro("X", avanti)


def mezza(a, b, t):
    return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(), t).to_matrix())


def metti_tronco(P, posa, riposo):
    bacino, petto, testa = (gira_corpo(*posa[k]) for k in ("giro_bacino", "giro_petto", "giro_testa"))
    P.inizia(np.array(posa["bacino"], float) - riposo * np.array([0, 1, 0]))
    P.metti("DEF-hips", bacino)
    for i, t in enumerate((0.3, 0.65, 1.0), 1):
        P.metti(f"DEF-spine.00{i}", mezza(bacino, petto, t))
    P.metti("DEF-neck", mezza(petto, testa, 0.5))
    P.metti("DEF-head", testa)
    return petto


def metti_gamba(P, q, piede, forma, distesa=0.99):
    """piede: x, y del tallone-caviglia a piede piatto, giro, quanto si alza il tallone sull'avampiede, quota."""
    x, y, giro, tallone, alto = piede
    caviglia, perno = (np.array(forma[q][k], float) for k in ("caviglia", "pianta"))
    rz = C.giro("Z", giro)
    base = np.array([x, y, 0.0])
    a_terra = base + rz @ np.array([0, perno[1] - caviglia[1], perno[2]]) + np.array([0, 0, alto])
    rp = rz @ C.giro("X", tallone)
    cav = a_terra + rp @ (caviglia - perno)
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("thigh", "shin"))
    anca = P.posto(f"DEF-thigh.{q}")
    guarda = verso(rz @ np.array([0.08 * LATO[q], -1, 0]) + 0.35 * P.d["DEF-hips"] @ np.array([0.1 * LATO[q], -1, 0]))
    g, cav, tesa = C.due_ossa(anca, cav, a, b, guarda, distesa)
    asse = np.cross(verso(g - anca), guarda)
    t0, h0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("thigh", "shin"))
    lat = np.cross(t0, np.array([0.05 * LATO[q], -1, 0]))
    P.metti(f"DEF-thigh.{q}", cornice(g - anca, asse) @ cornice(t0, lat).T)
    P.metti(f"DEF-shin.{q}", cornice(cav - g, asse) @ cornice(h0, lat).T)
    P.metti(f"DEF-foot.{q}", rp)
    P.metti(f"DEF-toe.{q}", rz @ C.giro("X", tallone * 0.12 if alto <= 0.001 else tallone))
    piega = 180 - math.degrees(math.acos(np.clip(np.dot(verso(anca - g), verso(cav - g)), -1, 1)))
    return {"allungo": tesa, "ginocchio": piega}


def metti_clavicola(P, q, petto, polso):
    """La spalla accompagna il braccio: sale quando la mano sale, va avanti quando la mano attraversa il petto."""
    nome = f"DEF-shoulder.{q}"
    P.metti(nome, petto)
    v = petto.T @ verso(polso - P.posto(f"DEF-upper_arm.{q}"))
    s = LATO[q]
    su = 24.0 * max(0.0, v[2] + 0.35)
    avanti = 18.0 * max(0.0, -v[1]) + 26.0 * max(0.0, -v[0] * s)
    P.metti(nome, petto @ C.giro("Z", -s * avanti) @ C.giro("Y", -s * su))
    return su, avanti


def metti_braccio(P, q, arma, manico, lama, filo, gomito, petto, libero=180.0):
    """filo: dove guardano le nocche. "libero": di quanti gradi il pugno puo' girare sul manico per non spezzare il polso."""
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("upper_arm", "forearm"))
    presa = arma.presa[q]
    P.metti(f"DEF-shoulder.{q}", petto)

    def prova(verso_filo):
        polso = manico
        mano = cornice(lama, verso_filo) @ cornice(presa["z"], presa["asse"]).T
        polso = manico - mano @ presa["centro"]
        clav = metti_clavicola(P, q, petto, polso)
        spalla = P.posto(f"DEF-upper_arm.{q}")
        go, arriva, _ = C.due_ossa(spalla, polso, a, b, petto @ np.array(gomito, float), 0.992)
        u, f = verso(go - spalla), verso(arriva - go)
        piega = math.degrees(math.acos(np.clip(np.dot(mano @ C.MANI.asse[q], f), -1, 1)))
        return piega + 400 * np.linalg.norm(polso - arriva), (mano, polso, arriva, clav, u, f, piega)

    base = filo if filo is not None else verso(manico - P.posto(f"DEF-upper_arm.{q}"))
    giri = np.arange(-libero, libero + 1, 5.0)
    conti = [prova(ruota_su(np.eye(3), lama, g) @ base) for g in giri]
    i = min(range(len(giri)), key=lambda k: conti[k][0] + 0.10 * abs(giri[k]))
    mano, polso, arriva, clav, u, f, piega = prova(ruota_su(np.eye(3), lama, giri[i]) @ base)[1]
    norma = verso(np.cross(u, f))
    u0, f0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("upper_arm", "forearm"))
    n0 = np.cross(u0, f0)
    P.metti(f"DEF-upper_arm.{q}", cornice(u, norma) @ cornice(u0, n0).T)
    av = cornice(f, norma) @ cornice(f0, n0).T
    tw = giro_su_osso(av, mano, f0)
    P.metti(f"DEF-forearm.{q}", ruota_su(av, f, tw * max(0.4, 1 - 150 / max(abs(tw), 1))))
    P.metti(f"DEF-hand.{q}", mano)
    return {
        "manca_mm": 1000 * float(np.linalg.norm(polso - arriva)),
        "gomito": math.degrees(math.acos(np.clip(np.dot(u, f), -1, 1))),
        "giro": tw,
        "polso": piega,  # oltre 50 gradi una mano vera che stringe un manico non arriva
        "lama_avambraccio": math.degrees(math.acos(np.clip(np.dot(lama, f), -1, 1))),
        "pugno_girato": giri[i],
        "nocche": mano @ C.MANI.asse[q],
        "clavicola": clav,
        # quanto il braccio attraversa il petto oltre il davanti: sopra i 30 gradi la manica rientra nella giacca
        "traversa": math.degrees(math.atan2(-LATO[q] * (petto.T @ u)[0], -(petto.T @ u)[1])),
    }


def componi(ob, P, posa, forma, arma):
    riposo = np.zeros(3)
    petto = metti_tronco(P, posa, riposo)
    m = {}
    for q in "LR":
        m["gamba " + q] = metti_gamba(P, q, posa["piede_" + q], forma)
        P.metti(f"DEF-shoulder.{q}", petto)
    mezzo = (P.posto("DEF-upper_arm.L") + P.posto("DEF-upper_arm.R")) / 2
    lama = verso(posa["lama"])
    filo = verso(posa["filo"]) if posa.get("filo") else None
    manico = mezzo + petto @ np.array(posa["mano"], float)
    m["braccio R"] = metti_braccio(P, "R", arma, manico, lama, filo, posa.get("gomito_R", (-0.6, 0.1, -0.8)), petto,
                                    posa.get("libero", 180.0))
    # la sinistra sta morbida sul fondo del manico: puo' girare un poco rispetto alla destra
    m["braccio L"] = metti_braccio(P, "L", arma, manico - lama * arma.sotto, lama, m["braccio R"]["nocche"],
                                    posa.get("gomito_L", (0.6, 0.0, -0.8)), petto, 60.0)
    m["punta"] = manico + lama * 0.70
    m["taglio"] = P.d["DEF-hand.R"] @ arma.presa["R"]["x"]  # verso del filo vero della spada
    return m


def main():
    percorso, rig, uscita = sys.argv[1:4]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
    with open(percorso) as f:
        scheda = json.load(f)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)
    pose = scheda["pose"]
    arma = A.Arma(P, ob, A.PREDEFINITI, len(pose), None)
    esce = []
    for x in pose:
        m = componi(ob, P, x, forma, arma)
        esce.append((dict(P.d), dict(P.p), P.scosta.copy()))
        print("==", x["nome"], "punta della lama", m["punta"].round(2), "filo", m["taglio"].round(2))
        for k in ("gamba L", "gamba R", "braccio R", "braccio L"):
            print("  ", k, {a: (round(float(b), 2) if np.isscalar(b) else [round(float(c), 1) for c in b]) for a, b in m[k].items()})
    c = {"n": len(pose), "ciclo": False, "chiude_dita": 0.3, "lembi": 0.0, "impugna": "RL"}
    C.scrivi(ob, c, P, esce, scheda["nome"])
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
