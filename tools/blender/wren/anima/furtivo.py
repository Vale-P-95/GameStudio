"""Passo furtivo di Wren, dalla presa letta da GEM-X su un video di lato.

    python3 furtivo.py presa.npz rig.blend uscita.blend

Il ciclo va da un appoggio destro al successivo. Dalla presa vengono tempi, pose, braccia e busto. Si correggono a mano:
la deriva in altezza e in profondita' di GEM-X, il ritmo (i due passi durano uguale), l'appoggio (neutro: arriva tutta la
pianta, appena prima il tallone, e resta a terra finche' la caviglia lo permette) e la quota, cosi' la testa resta sotto i ripari. Coordinate di Blender: avanti -Y, sinistra +X.
"""

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation, RotationSpline

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "../corpo")]
import appoggia_cintura  # noqa: E402
import appoggia_giacca  # noqa: E402
import cammina as C  # noqa: E402
import tocca_corpo  # noqa: E402

APPOGGI = (36.0, 62.0, 83.3)  # fotogrammi del video: destro, sinistro, destro
DURATA = 118  # fotogrammi a 60 al secondo: 1,97 s, come nel video
PASSO = 1.65  # metri di un ciclo, due passi
# contatto, pianta tutta giu', tallone che si alza, stacco: frazioni del ciclo dal proprio appoggio
FASI = (0.0, 0.07, 0.31, 0.585)
REGOLE = C.REGOLE | {
    "falcata": 1.0,
    "quota": -0.30,  # bacino sotto quello in piedi
    "bacino_verticale": 0.6,
    "bacino_arco": 0.0,
    "bacino_giro": 1.0,
    "bacino_laterale": 1.0,  # gia' in metri, vedi ONDEGGIA
    "inclina_bacino": 30.0,
    "inclina_petto": 55.0,
    "inclina_testa": 4.0,
    "petto_giro": 1.0,
    "testa": 0.35,
    "clavicola": 0.6,
    "braccia": 1.0,
    "gomito": 1.0,
    "gomito_minimo": 10.0,
    "apri_braccia": 0.0,
    "larghezza_passo": 0.088,
    "ginocchio_fuori": 0.2,
    "luce_punta": 0.03,
    "piega_punta": 44.0,
    "raccordo": 16,
    "stacco": -74.0,
    "polso_pende": 0.0,
    "chiude_dita": 0.12,
    "pareggia": 0.6,
    "lembi": 1.0,
}
ALZATA = 0.6  # quanto resta dell'altezza del piede in volo
ARRIVO = 5.0  # gradi del piede al contatto: punta appena su
SPINTA = 0.7  # quanto resta dell'alzata del tallone dell'attore, in spinta e in volo
PUNTA_SU = 7.0  # gradi: l'attore passa con la punta alta 40, Wren la tiene quasi parallela al terreno
OLTRE = 0.01  # metri oltre il punto d'appoggio a cui il piede puo' arrivare in volo
ONDEGGIA = 0.025  # metri: il peso va sopra il piede d'appoggio (dal video di fronte)
NOMI = {"Hips": "Hips", "Spine1": "Chest", "Neck": "Neck1", "Head": "Head"}
for _s in ("Left", "Right"):
    NOMI |= {_s + a: _s + b for a, b in (("UpLeg", "Leg"), ("Leg", "Shin"), ("Foot", "Foot"), ("ToeBase", "ToeBase"), ("Arm", "Arm"),
                                          ("ForeArm", "ForeArm"), ("Hand", "Hand"), ("Index", "HandIndex1"), ("Pinky", "HandPinky1"))}


def leggi(percorso):
    """Ossa nel mondo dritto (Z in alto, avanti -Y), viste dalla camera: li' la quota non deriva."""
    d = np.load(percorso, allow_pickle=False)
    nomi = [str(x) for x in d["names"]][1:]
    quali = [nomi.index(x) for x in NOMI.values()]
    def netta(m):
        u, _, vt = np.linalg.svd(m)
        return u @ vt
    a_mondo = netta(np.einsum("tab,tcb->tac", d["post_T"][:, 1, :3, :3], d["cam_T"][:, 1, :3, :3]).mean(0))
    pos = d["cam_P"] @ a_mondo.T
    riposo = netta(d["rest_T"][1:, :3, :3])
    rot = a_mondo @ netta(d["cam_T"][:, 1:, :3, :3]) @ riposo.transpose(0, 2, 1)
    h = pos[:, nomi.index("Hips")]
    v = h[round(APPOGGI[2])] - h[round(APPOGGI[0])]
    m = C.CAMBIO @ np.array(Matrix.Rotation(-math.atan2(v[0], v[2]), 3, "Y"))
    pos = np.einsum("ab,tjb->tja", m, pos[:, quali])
    rot = np.einsum("ab,tjbc,dc->tjad", m, rot[:, quali], C.CAMBIO)
    return {n: i for i, n in enumerate(NOMI)}, float(d["sample_fps"]), pos, rot


def ciclo(percorso, gamba):
    j, fps, pos, rot = leggi(percorso)
    # tempo: i due passi durano uguale, senza gradino di velocita' fra uno e l'altro
    a, b, z = APPOGGI
    quando = PchipInterpolator([-0.5, 0, 0.5, 1, 1.5], [b - (z - a), a, b, z, b + (z - a)])(np.arange(DURATA + 1) / DURATA)
    t = np.arange(len(pos))
    pos = CubicSpline(t, pos, axis=0)(quando)
    rot = np.stack([RotationSpline(t, Rotation.from_matrix(rot[:, k]))(quando).as_matrix() for k in range(rot.shape[1])], 1)
    lung = lambda x, y: np.linalg.norm(pos[:, j[x]] - pos[:, j[y]], axis=1).mean()  # noqa: E731
    scala = gamba / (lung("LeftUpLeg", "LeftLeg") + lung("LeftLeg", "LeftFoot"))
    # la profondita' letta da un video di lato balla di 20 cm: conta solo la posizione rispetto al bacino
    u = np.arange(DURATA + 1) / DURATA
    bacino = pos[:, 0].copy()
    avanti = bacino[:, 1] - bacino[0, 1] - u * (bacino[-1, 1] - bacino[0, 1])
    strada = np.column_stack([-ONDEGGIA * np.sin(2 * np.pi * (u - 0.06)) / scala, -PASSO / scala * u + 0.5 * (avanti - avanti.mean()), bacino[:, 2]])
    pos = pos - bacino[:, None] + strada[:, None]
    c = C.segnali(j, 1 / C.FPS, rot, pos, gamba, REGOLE)
    for q, lato in (("L", "Left"), ("R", "Right")):
        p = lambda k, lato=lato: pos[:, j[lato + k]]  # noqa: E731
        s = 1 if q == "L" else -1
        n = -s * np.cross(p("Index") - p("Hand"), p("Pinky") - p("Hand"))
        c["palmo" + q] = C.verso(C.campiona(C.periodico(C.verso(n), 3), c["n"]))
    c["fasi"] = {}
    for q, parte in (("R", 0.0), ("L", 0.5)):
        tocca, giu, su, via = (round((parte + f) * c["n"]) for f in FASI)
        # piede piatto: il beccheggio della cattura a meta' dell'appoggio pieno
        b = c["beccheggio" + q]
        zero = float(np.median([b[k % c["n"]] for k in range(giu + 4, su - 2)]))
        alto = np.maximum(b - zero, 0)
        b -= alto - PUNTA_SU * np.tanh(alto / PUNTA_SU)
        b += (1 - SPINTA) * np.maximum(zero - b, 0)
        for k in range(tocca - 16, giu + 1):  # il piede si mette quasi pari prima del contatto
            w = C.liscio((k - tocca + 16) / 13)
            b[k % c["n"]] = b[k % c["n"]] * (1 - w) + (zero + ARRIVO) * w
        c["fasi"][q] = (zero, tocca, giu, su, via)
        # volo: l'attore calcia avanti per cercare il tallone; qui il piede resta basso e scende dove appoggia
        cav, n = c["caviglia" + q], c["n"]
        basso, arrivo = cav[:, 2].min(), cav[tocca % n, 1] - OLTRE
        cav[:, 2] = basso + (cav[:, 2] - basso) * ALZATA
        cav[:, 1] = arrivo + 0.02 * np.log1p(np.exp((cav[:, 1] - arrivo) / 0.02))
    return c


def main():
    presa, rig, uscita = sys.argv[1:4]
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    gamba = ob.data.bones["DEF-thigh.L"].length + ob.data.bones["DEF-shin.L"].length
    c = ciclo(presa, gamba) | {k: REGOLE[k] for k in ("chiude_dita", "lembi")}
    forma = C.forma_scarpone(ob)
    P, pose, piedi, misure = C.anima(ob, c, REGOLE, forma)
    azione = C.scrivi(ob, c, P, pose, "furtivo")
    if "svelto" not in sys.argv:
        corpo, scosta = tocca_corpo.Corpo(), {q: np.zeros((c["n"], 3)) for q in "LR"}
        for _ in range(4):
            spinte, peggio = corpo.spinte(c["n"], True)
            print("mani e avambracci nel corpo, mm:", round(1000 * peggio))
            if peggio < 0.005:
                break
            scosta = {q: scosta[q] + spinte[q] for q in "LR"}
            P, pose, piedi, misure = C.anima(ob, c, REGOLE, forma, scosta)
            bpy.data.actions.remove(azione)
            azione = C.scrivi(ob, c, P, pose, "furtivo")
        appoggia_giacca.appoggia(ob, c["n"] + 1, True)
        appoggia_cintura.appoggia(ob, c["n"], True)
    azione["velocita"] = c["velocita"]
    bpy.context.scene.frame_end = c["n"]  # l'ultimo fotogramma ripete il primo: nel gioco il giro si chiude senza sosta
    print("durata %.3f s, velocita' %.2f m/s, ciclo %.2f m, bacino %.3f m, fasi %s"
          % (c["durata"], c["velocita"], c["passo"], misure["quota"], c["fasi"]))
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
