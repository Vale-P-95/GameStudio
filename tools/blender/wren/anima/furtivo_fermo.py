"""Wren accovacciato fermo, e il passaggio da in piedi ad accovacciato e ritorno.

    python3 furtivo_fermo.py presa.npz rig.blend fermo.blend cartella

Scrive furtivo_fermo.blend (ciclo), furtivo_scende.blend e furtivo_sale.blend. La posa ferma e' quella dell'attore prima
di partire, primi 7 fotogrammi della stessa presa del passo: busto, braccia, piedi e quota. Respiro e peso sono quelli di
`fermo.py`. Nella presa l'attore e' gia' basso: scendere e rialzarsi uniscono la posa in piedi del gioco (fermo.blend,
primo fotogramma) a questa. Il piede destro resta dov'e', il sinistro fa un passo.
"""

import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "../corpo")]
import appoggia_cintura  # noqa: E402
import appoggia_giacca  # noqa: E402
import cammina as C  # noqa: E402
import fermo as V  # noqa: E402
import furtivo as F  # noqa: E402
import tocca_corpo  # noqa: E402

FERMI = slice(0, 7)  # fotogrammi del video in cui l'attore sta fermo
PASSO = slice(36, 84)  # il ciclo del passo: la posa ferma si misura rispetto alla sua media
CICLO = 8.0  # secondi: due respiri
PIATTO = {"L": -17.0, "R": -24.0}  # beccheggio letto dalla presa a piede piatto
SCENDE, SALE = 0.6, 0.6  # secondi
ALZA = 0.055  # metri: quanto si alza il piede che fa il passo
LATI = (("L", "Left"), ("R", "Right"))
TRONCO = ("DEF-spine", "DEF-neck", "DEF-head", "DEF-shoulder")


def posa_ferma(percorso, gamba):
    """Segnali costanti della posa ferma, in metri di Wren."""
    j, _, pos, rot = F.leggi(percorso)
    lung = lambda a, b: np.linalg.norm(pos[:, j[a]] - pos[:, j[b]], axis=1).mean()  # noqa: E731
    pos = pos * gamba / (lung("LeftUpLeg", "LeftLeg") + lung("LeftLeg", "LeftFoot"))
    d = pos[FERMI]
    s = {"quota": float(d[:, 0, 2].mean() - pos[PASSO, 0, 2].mean())}
    for nome, osso in (("r_bacino", "Hips"), ("r_petto", "Spine1"), ("r_testa", "Head")):
        w = C.in_vettore(rot[:, j[osso]])
        s[nome] = w[FERMI].mean(0) - w[PASSO].mean(0)
    for q, lato in LATI:
        p = lambda k, lato=lato: d[:, j[lato + k]]  # noqa: E731
        s["braccio" + q] = C.verso((p("ForeArm") - p("Arm")).mean(0))
        s["avambraccio" + q] = C.verso((p("Hand") - p("ForeArm")).mean(0))
        n = (-1 if q == "L" else 1) * np.cross(p("Index") - p("Hand"), p("Pinky") - p("Hand"))
        s["palmo" + q] = C.verso(n.mean(0))
        s["clavicola" + q] = np.array([1.0 if q == "L" else -1.0, 0, 0])
        ca, gi = C.verso(p("Foot") - p("UpLeg")), p("Leg") - p("UpLeg")
        s["ginocchio" + q] = C.verso((gi - (gi * ca).sum(1)[:, None] * ca).mean(0))
        punta = (p("ToeBase") - p("Foot")).mean(0)
        alzato = PIATTO[q] - np.degrees(np.arctan2(punta[2], -punta[1]))
        s["tallone" + q] = float(alzato) if alzato > 8 else 0.0
        s["pianta" + q] = (p("ToeBase") - d[:, 0]).mean(0)
    return s


def piede_a(forma, q, perno, giro, tallone, alto=0.0):
    """Caviglia con l'avampiede fermo in `perno` (x, y) e il tallone alzato di `tallone` gradi."""
    cav, pia = (np.array(forma[q][k], float) for k in ("caviglia", "pianta"))
    return np.array([*perno, pia[2] + alto]) + C.giro("Z", giro) @ C.giro("X", tallone) @ (cav - pia)


def piedi_fermi(s, forma):
    """Il destro sta dove lo tiene Wren in piedi; il sinistro alla distanza che ha l'attore."""
    x, y, giro = V.PIEDI["R"][:3]
    cav, pia = (np.array(forma["R"][k], float) for k in ("caviglia", "pianta"))
    destro = np.array([x, y]) + (C.giro("Z", giro) @ (pia - cav))[:2]
    bacino = destro - s["piantaR"][:2]
    return {"R": (destro, giro, s["talloneR"]), "L": (bacino + s["piantaL"][:2], 5.0, s["talloneL"])}, bacino


def vivo(ob, s, forma):
    """Il ciclo fermo: respiro nel petto e nelle spalle, peso che si sposta piano, piedi inchiodati."""
    n = round(CICLO * C.FPS)
    t = np.arange(n) / C.FPS
    r = np.array([V.respiro(x) for x in t])
    onda = lambda g, f: np.sin(2 * np.pi * (g * t / CICLO + f))  # noqa: E731
    fermi, centro = piedi_fermi(s, forma)
    c = {"n": n, "chiude_dita": F.REGOLE["chiude_dita"], "lembi": F.REGOLE["lembi"]}
    c["bacino"] = np.column_stack([centro[0] + 0.007 * onda(1, 0.1), centro[1] + 0.004 * onda(1, 0.35), 0.003 * r + 0.002 * onda(1, 0.6)])
    g = np.radians
    c["r_bacino"] = s["r_bacino"] + np.column_stack([g(0.4) * onda(1, 0.2), 0 * t, g(0.7) * onda(1, 0.1)])
    c["r_petto"] = s["r_petto"] + np.column_stack([g(-1.8) * r, 0 * t, g(0.8) * onda(1, 0.0)])
    c["r_testa"] = s["r_testa"] + np.column_stack([g(1.5) * r, 0 * t, g(5.0) * onda(1, 0.3) + g(2.0) * onda(2, 0.1)])
    for q, _ in LATI:
        for k in ("braccio", "avambraccio", "palmo", "ginocchio"):
            c[k + q] = np.tile(s[k + q], (n, 1))
        c["clavicola" + q] = C.verso(s["clavicola" + q] + np.outer(0.045 * (r - r.mean()), [0, 0, 1]))
    regole = F.REGOLE | {"quota": F.REGOLE["quota"] + s["quota"], "bacino_verticale": 1.0}

    def piede(q, _c, _forma, _regole):
        perno, giro, tallone = fermi[q]
        uno = np.ones(n)
        return np.outer(uno, piede_a(forma, q, perno, giro, tallone)), -tallone * uno, 0 * t, giro, uno > 0, {"tallone": 0}

    c["vivo"] = {q: [V.dita_vive(x * 2, q) for x in t] for q in "LR"}
    C.piede = piede
    return c, regole


def ferma(presa, rig, uscita):
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    forma = C.forma_scarpone(ob)
    s = posa_ferma(presa, ob.data.bones["DEF-thigh.L"].length + ob.data.bones["DEF-shin.L"].length)
    c, regole = vivo(ob, s, forma)
    P, pose, _, misure = C.anima(ob, c, regole, forma)
    azione = C.scrivi(ob, c, P, pose, "furtivo_fermo")
    corpo, scosta = tocca_corpo.Corpo(), {q: np.zeros(3) for q in "LR"}
    for _ in range(4):  # una sola correzione per tutto il ciclo: il braccio fermo non deve tremare
        peggio = corpo.peggiore(0)
        print("mani e avambracci nel corpo, mm:", {q: round(1000 * x[0]) for q, x in peggio.items()})
        if all(x[0] < 0.004 for x in peggio.values()):
            break
        for q, (dentro, p, fuori, *_) in peggio.items():
            if dentro > 0.003:
                leva = p - corpo.ossa[f"DEF-upper_arm.{q}"].head
                scosta[q] = scosta[q] + np.array(leva.cross(fuori)) / leva.length_squared * (dentro + 0.004)
        P, pose, _, misure = C.anima(ob, c, regole, forma, {q: np.tile(w, (c["n"], 1)) for q, w in scosta.items()})
        bpy.data.actions.remove(azione)
        azione = C.scrivi(ob, c, P, pose, "furtivo_fermo")
    appoggia_giacca.appoggia(ob, c["n"] + 1, True)
    appoggia_cintura.appoggia(ob, c["n"], True)
    bpy.context.scene.frame_end = c["n"]
    print("posa ferma:", {k: np.round(x, 2).tolist() for k, x in s.items() if k.startswith(("quota", "tallone", "pianta"))}, "bacino", round(misure["quota"], 3))
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


def nel_mondo(ob):
    """Rotazioni dal riposo e posto del bacino del fotogramma mostrato, come le vuole C.Posa."""
    ossa = {pb.name: np.array((pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()).normalized()) for pb in ob.pose.bones}
    return ossa, np.array(ob.pose.bones["DEF-hips"].head) - np.array(ob.data.bones["DEF-hips"].head_local)


def passaggio(rig, da, a, uscita, nome, durata, scende):
    """Dalla posa `da` alla posa `a` (nel_mondo): il bacino guida, il busto segue, la testa resta sul bersaglio."""
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    forma, P, n = C.forma_scarpone(ob), C.Posa(ob), round(durata * C.FPS) + 1
    quali = [o for o in CHIAVI if o in da[0]]
    lunga = {q: [np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("thigh", "shin")] for q in "LR"}

    def unisci(x, y, w):
        return np.array(Matrix(x).to_quaternion().slerp(Matrix(y).to_quaternion(), w).to_matrix())

    def caviglie(posa):
        P.inizia(posa[1])
        for o in quali:
            P.metti(o, posa[0][o])
        out = {}
        for q in "LR":
            pia, cav = np.array(forma[q]["pianta"], float), P.posto(f"DEF-foot.{q}").copy()
            an, gi = P.p[f"DEF-thigh.{q}"], P.p[f"DEF-shin.{q}"]
            ca = C.verso(cav - an)
            out[q] = cav + posa[0][f"DEF-foot.{q}"] @ (pia - P.testa[f"DEF-foot.{q}"]), C.verso(gi - an - np.dot(gi - an, ca) * ca)
        return out

    prima, dopo = caviglie(da), caviglie(a)
    pose = []
    for k in range(n):
        u = k / (n - 1)
        # scendendo il busto si chiude insieme alle gambe; salendo spingono le gambe e il busto si apre dopo
        corpo = V.sale(u, 0.0, 0.92)
        busto = V.sale(u, 0.0, 0.85) if scende else V.sale(u, 0.12, 1.0)
        braccia = V.sale(u, 0.06, 1.0)
        passo = V.sale(u, 0.14, 0.72)
        P.inizia(da[1] + (a[1] - da[1]) * np.array([corpo, corpo, V.sale(u, 0.02, 1.0) if scende else corpo]))
        for o in quali:
            if o.startswith(("DEF-thigh", "DEF-shin", "DEF-foot", "DEF-toe")):
                continue
            w = corpo if o == "DEF-hips" else busto if o.startswith(TRONCO) else braccia
            P.metti(o, unisci(da[0][o], a[0][o], w))
        for q in "LR":
            w = passo if q == "L" else corpo
            (p0, g0), (p1, g1) = prima[q], dopo[q]
            perno = p0 + (p1 - p0) * w + np.array([0, 0, ALZA * np.sin(np.pi * passo) ** 2 if q == "L" else 0.0])
            r = unisci(da[0][f"DEF-foot.{q}"], a[0][f"DEF-foot.{q}"], w)
            if q == "L":  # il tallone si stacca per primo, la punta tocca per prima
                r = r @ C.giro("X", 16.0 * np.sin(np.pi * passo))
            cav = perno + r @ (P.testa[f"DEF-foot.{q}"] - np.array(forma[q]["pianta"], float))
            an, verso_g = P.posto(f"DEF-thigh.{q}"), C.verso(g0 * (1 - w) + g1 * w)
            g, cav, _ = C.due_ossa(an, cav, *lunga[q], verso_g, 0.998)
            asse = np.cross(C.verso(g - an), verso_g)
            for o, d in (("thigh", g - an), ("shin", cav - g)):
                o = f"DEF-{o}.{q}"
                v0 = P.coda[o] - P.testa[o]
                # il giro attorno all'osso viene dalle due pose, cosi' agli estremi combacia
                giri = []
                for posa, ginocchio in ((da, g0), (a, g1)):
                    lato = np.cross(posa[0][o] @ v0, ginocchio)
                    giri.append(C.cornice(posa[0][o] @ v0, lato).T @ posa[0][o])
                P.metti(o, C.cornice(d, asse) @ unisci(giri[0], giri[1], w))
            P.metti(f"DEF-foot.{q}", r)
            P.metti(f"DEF-toe.{q}", unisci(da[0][f"DEF-toe.{q}"], a[0][f"DEF-toe.{q}"], w))
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
    chiude = np.array([0.065 + 0.055 * V.sale(k / (n - 1), 0, 1) for k in range(n)])
    c = {"n": n, "ciclo": False, "chiude_dita": {q: chiude if scende else chiude[::-1] for q in "LR"}, "lembi": F.REGOLE["lembi"]}
    C.scrivi(ob, c, P, pose, nome)
    appoggia_giacca.appoggia(ob, n)
    appoggia_cintura.appoggia(ob, n)
    bpy.context.scene.frame_end = n - 1
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


CHIAVI = ["DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-neck", "DEF-head"] + [
    f"DEF-{o}.{q}" for q in "LR" for o in ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")
]


def main():
    presa, rig, in_piedi, cartella = sys.argv[1:5]
    fermo = os.path.join(cartella, "furtivo_fermo.blend")
    if "passaggi" not in sys.argv:
        ferma(presa, rig, fermo)
    estremi = []
    for file in (in_piedi, fermo):
        bpy.ops.wm.open_mainfile(filepath=file, load_ui=False)
        bpy.context.scene.frame_set(0)
        estremi.append(nel_mondo(next(o for o in bpy.data.objects if o.type == "ARMATURE")))
    su, giu = estremi
    passaggio(rig, su, giu, os.path.join(cartella, "furtivo_scende.blend"), "furtivo_scende", SCENDE, True)
    passaggio(rig, giu, su, os.path.join(cartella, "furtivo_sale.blend"), "furtivo_sale", SALE, False)


if __name__ == "__main__":
    main()
