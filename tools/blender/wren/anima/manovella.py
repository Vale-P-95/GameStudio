"""Manovella della gru sul Wren definitivo: il movimento gia' approvato, portato dallo scheletro di prima.

    python3 manovella.py manovella.json rig.blend uscita.blend

`manovella.json` lo scrive tools/godot/estrai_manovella_wren.gd dalla mossa in gioco (turn_crank.res): per ogni osso il
giro nel mondo rispetto al riposo e il posto, in due giri di manovella. Bacino, busto e testa tengono gli stessi giri;
piedi, ginocchia, polsi e gomiti gli stessi posti, in scala con gambe e braccia nuove. Nel gioco le mani finiscono
sulla barra con RealHands.
"""

import json
import os
import sys

import bpy
import numpy as np
from mathutils import Quaternion

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "../corpo")]
import cammina as C  # noqa: E402
import estrae as E  # noqa: E402
import fermo as F  # noqa: E402
from mani import cornice, verso  # noqa: E402

# La barra negli assi di Wren al suo posto (harbour_crane.gd: crank_at, stand, stand_aside): centro, in alto, in avanti
BARRA = np.array([[-0.199, -0.382, 0.999], [0.0, 0.0, 0.25], [-0.125, -0.2165, 0.0]])
LUNGO_BARRA, FRA_MANI = np.array([0.866, -0.5, 0.0]), 0.09
PIEGA = np.array([20.0, 0.10, 0.05])  # al massimo: gradi di busto in piu', bacino piu' basso, bacino piu' avanti


def main():
    sorgente, rig, uscita = sys.argv[1:4]
    with open(sorgente) as f:
        m = json.load(f)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, n, mis = C.Posa(ob), m["n"], {}
    giri = {k: [E.A.T @ np.array(Quaternion(q).to_matrix()) @ E.A for q in v] for k, v in m["ossa"].items()}
    posti = {k: np.array(v) @ E.A for k, v in m["posti"].items()}
    riposo = {k: E.A.T @ np.array(v) for k, v in m["riposo"].items()}

    def lungo(p, *ossa):
        return sum(np.linalg.norm(p[b] - p[a]) for a, b in zip(ossa, ossa[1:]))

    gamba = lungo(P.testa, "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L") / lungo(riposo, "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L")
    braccio = lungo(P.testa, "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L") / lungo(riposo, "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L")

    def tronco(k, u):
        """Il busto approvato, piegato di `u` in piu' verso la barra: le braccia nuove da sole non ci arrivano."""
        gradi, giu, avanti = PIEGA * u
        P.inizia((posti["DEF-hips"][k] - riposo["DEF-hips"]) * gamba + np.array([0, -avanti, -giu]))
        for osso, parte in (("hips", 0.4), ("spine.001", 0.6), ("spine.002", 0.8), ("spine.003", 1.0), ("neck", 0.7), ("head", 0.4)):
            P.metti("DEF-" + osso, C.giro("X", gradi * parte) @ giri["DEF-" + osso][k])

    def manca(k, u):
        tronco(k, u)
        a = 4 * np.pi * k / n
        barra = np.array([1, np.cos(a), np.sin(a)]) @ BARRA
        lontano = 0
        for q, s in (("L", 1), ("R", -1)):
            P.metti(f"DEF-shoulder.{q}", P.d["DEF-spine.003"])
            lontano = max(lontano, np.linalg.norm(barra + s * FRA_MANI * LUNGO_BARRA - P.posto(f"DEF-upper_arm.{q}")))
        return lontano - 0.955 * (lungo(P.testa, "DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L") + 0.055)

    prove = np.linspace(0, 1, 41)
    serve = np.array([next((u for u in prove if manca(k, u) <= 0), 1.0) for k in range(n)])
    largo = np.max([np.roll(serve, d) for d in range(-7, 8)], axis=0)  # arriva prima e se ne va dopo, senza scatti
    w = np.exp(-0.5 * (np.arange(-20, 21) / 6.0) ** 2)
    piega = np.convolve(np.tile(largo, 3), w / w.sum(), "same")[n : 2 * n]
    print("piega in piu', da-a:", piega.min().round(2), piega.max().round(2), "resta fuori mm", round(1000 * max(manca(k, piega[k]) for k in range(n))))
    pose = []
    for k in range(n):
        tronco(k, piega[k])
        for q in "LR":
            coscia, stinco, piede, punta = (f"DEF-{o}.{q}" for o in ("thigh", "shin", "foot", "toe"))
            anca = P.posto(coscia)
            meta = P.testa[piede] + (posti[piede][k] - riposo[piede]) * gamba
            guarda = verso(posti[stinco][k] - (posti[coscia][k] + posti[piede][k]) / 2)
            a, b = lungo(P.testa, coscia, stinco), lungo(P.testa, stinco, piede)
            g, cav, _ = C.due_ossa(anca, meta, a, b, guarda, 0.997)
            asse = np.cross(verso(g - anca), guarda)
            t0, h0 = P.testa[stinco] - P.testa[coscia], P.testa[piede] - P.testa[stinco]
            lat = np.cross(t0, np.array([0.05 if q == "L" else -0.05, -1, 0]))
            P.metti(coscia, cornice(g - anca, asse) @ cornice(t0, lat).T)
            P.metti(stinco, cornice(cav - g, asse) @ cornice(h0, lat).T)
            P.metti(piede, giri[piede][k])
            P.metti(punta, giri[punta][k])
            mis.setdefault("piede manca mm " + q, []).append(1000 * np.linalg.norm(meta - cav))
        for q in "LR":
            spalla, gomito, mano = (posti[f"DEF-{o}.{q}"][k] for o in ("upper_arm", "forearm", "hand"))
            P.metti(f"DEF-shoulder.{q}", P.d["DEF-spine.003"])
            polso = P.posto(f"DEF-upper_arm.{q}") + (mano - spalla) * braccio
            E.braccio(P, q, P.d["DEF-spine.003"], polso, giri[f"DEF-hand.{q}"][k], verso(gomito - (spalla + mano) / 2), mis)
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
    vivo = F.vivo(0.0)
    c = {"n": n, "ciclo": True, "chiude_dita": {q: np.full(n, 0.6) for q in "LR"}, "lembi": 0.35, "vivo": {q: [vivo["vivo"][q]] * n for q in "LR"}}
    C.scrivi(ob, c, P, pose, "Manovella")
    for x, y in mis.items():
        print(x, np.round([min(y), max(y)], 1), "salto", round(float(np.abs(np.diff(y)).max()), 1))
    print("scala gambe e braccia", round(gamba, 3), round(braccio, 3))
    bpy.context.scene.frame_end = n  # il fotogramma che chiude il giro
    with open("/tmp/wren-corpo/presa.json") as f:
        presa = json.load(f)
    k, prese = ob.data.get("scala_corpo", 1.0), {}
    for q in "LR":  # centro e asse del pugno chiuso, negli assi dell'osso della mano
        r, z = P.riposo[f"DEF-hand.{q}"], np.array(presa[q]["lungo"])
        centro = (np.array(presa[q]["centro"]) + z * (presa[q]["guardia"] - 0.054)) * k - P.testa[f"DEF-hand.{q}"]
        prese[q] = {"centro": (r.T @ centro).round(5).tolist(), "asse": (r.T @ z).round(5).tolist()}
    with open(uscita.replace(".blend", "_fodero.json"), "w") as f:
        json.dump({"giri": 2, "prese": prese}, f)
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
