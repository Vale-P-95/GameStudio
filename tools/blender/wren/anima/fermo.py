"""Wren fermo sul posto: posa viva che si ripete e tre gesti che ne escono e ci rientrano.

    python3 fermo.py rig.blend cartella [fermo guarda giacca spalle]

Per ogni mossa scrive <nome>.blend e <nome>_volto.json (occhi e palpebre, un valore per fotogramma).
La posa viva dura 16 s: quattro respiri e il peso che passa da una gamba all'altra. Ogni gesto e' la stessa posa viva
dal suo inizio con un movimento sopra: finito il gesto, il ciclo riprende dallo stesso secondo senza salti.
Angoli in gradi, metri, coordinate di Blender: Wren guarda verso -Y, la sua sinistra e' +X.
"""

import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cammina as C  # noqa: E402
import chiavi as K  # noqa: E402
import tocca_corpo  # noqa: E402
from mani import cornice, giro_su_osso, ruota_su, verso  # noqa: E402

CICLO = 16.0
RESPIRO = 4.0
DURATE = {"fermo": CICLO, "guarda": 5.6, "giacca": 4.2, "spalle": 4.6}
# piede: x, y della caviglia, giro, tallone alzato, quota
PIEDI = {"L": (0.128, -0.045, 15.0, 0.0, 0.0), "R": (-0.122, 0.075, -19.0, 0.0, 0.0)}
SBATTE = {  # secondi in cui si chiudono gli occhi: mai a intervalli uguali
    "fermo": (1.1, 4.7, 7.9, 8.25, 12.3, 14.9),
    "guarda": (0.42, 2.62, 4.45),
    "giacca": (0.35, 3.1),
    "spalle": (0.7, 3.6),
}


def sale(t, da, a):
    """0 prima di `da`, 1 dopo `a`, senza spigoli di velocita' ne' di accelerazione."""
    x = min(1.0, max(0.0, (t - da) / (a - da)))
    return x**3 * (x * (6 * x - 15) + 10)


def su_e_giu(t, da, pieno, lascia, fine):
    return sale(t, da, pieno) - sale(t, lascia, fine)


def respiro(t):
    """Da 0 a 1: l'aria entra in 1,6 s, esce in 2 e si ferma un attimo."""
    x = t % RESPIRO
    return sale(x, 0.0, 1.7) - sale(x, 1.75, 3.9)


def onda(t, giri, fase):
    return math.sin(2 * math.pi * (giri * t / CICLO + fase))


def peso(t):
    """1 = tutto sulla destra, -1 = sulla sinistra. Il passaggio non e' simmetrico e ha un piccolo assestamento."""
    x = t % CICLO
    base = 1 - 1.7 * (sale(x, 7.2, 9.3) - sale(x, 14.0, 15.9))
    return base + 0.10 * (su_e_giu(x, 8.9, 9.6, 9.6, 10.6)) + 0.05 * onda(t, 3, 0.2)


def dita_vive(t, q):
    """Gradi in piu' per dito: respirano piano, ognuno col suo tempo, e ogni tanto uno si muove da solo."""
    f = 0.0 if q == "L" else 0.43
    lento = [4.0 * onda(t, 2, f + 0.17 * j) + 2.5 * onda(t, 3 + j % 2, f + 0.31 * j) for j in range(5)]
    x = (t + (0 if q == "L" else 9.0)) % CICLO
    lento[1] += 9 * su_e_giu(x, 5.0, 5.35, 5.5, 6.3)
    lento[2] += 13 * su_e_giu(x, 5.1, 5.5, 5.6, 6.6)
    lento[4] += 10 * su_e_giu(x, 12.0, 12.5, 12.9, 13.8)
    return [x + d for x, d in zip(lento, (0, 0, 4, 0, 0) if q == "L" else (-5, 3, 0, 5, 0))]


def vivo(t):
    """I numeri della posa viva al secondo t."""
    r, rit, p = respiro(t), respiro(t - 0.18), peso(t)
    pp = peso(t - 0.22)  # il busto segue il bacino, la testa segue il busto
    return {
        "bacino": np.array([-0.040 * p + 0.002 * onda(t, 5, 0.1), 0.004 * onda(t, 3, 0.6), 0.0]),
        "giro_bacino": np.array([-4.0 - 2.5 * p, 2.0 + 0.3 * onda(t, 2, 0.4), -3.4 * p]),
        "giro_petto": np.array([1.5 - 0.6 * pp + 0.6 * onda(t, 2, 0.15), 2.2 - 2.0 * r, 1.5 * pp]),
        "giro_testa": np.array([2.0 + 2.2 * onda(t, 1, 0.3) + 0.9 * onda(t, 3, 0.7), 1.0 - 0.5 * rit + 0.8 * onda(t, 2, 0.8), 0.8 * pp]),
        "spalla": {q: np.array([3.2 * respiro(t - 0.1), 0.0]) for q in "LR"},  # su, avanti
        "apri": {"L": 9.0 + 1.0 * rit, "R": 8.0 + 1.0 * rit},
        "avanti": {"L": 1.0 + 0.8 * onda(t, 2, 0.3), "R": 4.0 + 0.8 * onda(t, 2, 0.75)},
        "gomito": {"L": 19.0 + 1.0 * rit, "R": 24.0 + 1.0 * rit},
        "presa": {"L": 0.0, "R": 0.0},
        "tira": 0.0,
        "dita": {"L": 0.05 + 0.04 * onda(t, 3, 0.1), "R": 0.08 + 0.04 * onda(t, 2, 0.55)},
        # il palmo guarda la coscia e un poco indietro; il polso cede al peso e gira piano, mai insieme all'altro
        "palmo": {"L": (0.62 + 0.05 * onda(t, 2, 0.35), 0.22 + 0.10 * onda(t, 3, 0.6)), "R": (0.78 + 0.05 * onda(t, 3, 0.1), 0.30 + 0.10 * onda(t, 2, 0.9))},
        "vivo": {q: dita_vive(t, q) for q in "LR"},
        "occhi": np.array([0.0, 0.0]),  # verso la sua sinistra, verso l'alto
    }


def guarda(t, v):
    """Occhi, poi testa, poi spalle: a sinistra, sosta, passa in basso e va a destra, sosta, torna."""
    def giro(rit, sin, des, lento=1.0):
        a = sale(t, 0.35 + rit, 1.05 * lento + rit) * sin
        b = sale(t, 2.45 + rit, 3.35 * lento + rit) * (-sin - des)
        return a + b + sale(t, 4.45 + rit, 5.25 + 0.15 * rit) * des

    testa, petto, bacino = giro(0.08, 46, 50), giro(0.17, 11, 13), giro(0.12, 2.5, 3.5)
    passa = su_e_giu(t, 2.5, 2.95, 2.95, 3.5)
    v["giro_testa"] += [testa + 1.5 * math.sin(3.1 * t) * su_e_giu(t, 1.1, 1.5, 2.2, 2.6), 5 * passa - 2.0 * su_e_giu(t, 0.6, 1.2, 2.2, 2.7), -0.05 * testa]
    v["giro_petto"] += [petto, 0, 0]
    v["giro_bacino"] += [bacino, 0, 0]
    # gli occhi arrivano prima e la testa li raggiunge
    guardo = giro(-0.04, 58, 62, 0.86)
    v["occhi"] += [np.clip(guardo - testa, -24, 24), -3 * passa]
    for q in "LR":
        v["avanti"][q] += K.LATO[q] * -0.35 * petto


def giacca(t, v):
    """Prende i due lembi all'altezza del petto, li tira giu' e in avanti con un colpetto, li lascia."""
    v["presa"] = {"L": su_e_giu(t, 0.10, 1.15, 2.75, 3.85), "R": su_e_giu(t, 0.0, 1.05, 2.85, 3.95)}
    v["tira"] = su_e_giu(t, 1.35, 1.68, 1.85, 2.35)
    prepara = su_e_giu(t, 1.05, 1.32, 1.38, 1.6)
    preso = min(v["presa"].values())
    v["giro_testa"] += [2 * preso, 13 * su_e_giu(t, 0.25, 0.95, 1.6, 2.4) - 3 * su_e_giu(t, 1.9, 2.5, 2.8, 3.8), 0]
    v["giro_petto"] += [0, -2.5 * prepara - 2.0 * v["tira"], 0]
    for q in "LR":
        v["spalla"][q] += [5.0 * prepara - 3.0 * v["tira"] + 2.0 * preso, 4.0 * preso - 9.0 * v["tira"]]
        v["dita"][q] += 0.62 * su_e_giu(t, 0.75, 1.15, 2.45, 2.85)
    v["occhi"] += [0, -13 * su_e_giu(t, 0.05, 0.45, 1.5, 2.1)]


def spalle(t, v):
    """Un giro lento della spalla destra, poi il collo si piega verso sinistra e si scioglie."""
    f = 2 * math.pi * sale(t, 0.25, 2.15)
    forza = su_e_giu(t, 0.2, 0.8, 1.6, 2.3)
    su, dietro = forza * (0.5 - 0.5 * math.cos(f)) , forza * math.sin(f)
    v["spalla"]["R"] += [17 * su, 13 * dietro]
    v["spalla"]["L"] += [3.5 * su, 4 * dietro]
    v["giro_petto"] += [-4 * su, -2.5 * su, 2.0 * su]
    v["apri"]["R"] += 5 * su
    v["gomito"]["R"] += 12 * su
    v["avanti"]["R"] += 5 * dietro
    collo = su_e_giu(t, 1.55, 2.4, 2.9, 3.9)
    gira = su_e_giu(t, 2.2, 3.0, 3.1, 4.1)
    v["giro_testa"] += [-5 * su + 9 * gira, 3 * su + 7 * su_e_giu(t, 2.3, 2.9, 3.0, 3.7), 17 * collo - 4 * su]
    v["spalla"]["R"] += [-4 * collo, 0]
    v["occhi"] += [0, -6 * collo]


GESTI = {"guarda": guarda, "giacca": giacca, "spalle": spalle}


def quota(P, bacino, r_bac, forma, distesa=0.993):
    """La gamba che porta il peso resta quasi tesa: il bacino sta alla quota che lei consente."""
    b0 = P.testa["DEF-hips"]
    alti = []
    for q in "LR":
        x, y = PIEDI[q][:2]
        lungo = distesa * sum(np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("thigh", "shin"))
        anca = bacino + b0 + r_bac @ (P.testa[f"DEF-thigh.{q}"] - b0)
        d = np.array([x, y, forma[q]["caviglia"][2]]) - anca
        alti.append(d[2] + math.sqrt(lungo**2 - d[0] ** 2 - d[1] ** 2))
    return -0.004 * math.log(sum(math.exp(-a / 0.004) for a in alti))


def braccio(P, q, v, petto, via, misure):
    s = K.LATO[q]
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("upper_arm", "forearm"))
    su, avanti = v["spalla"][q]
    P.metti(f"DEF-shoulder.{q}", petto @ C.giro("Z", -s * avanti) @ C.giro("Y", -s * su))
    spalla = P.posto(f"DEF-upper_arm.{q}")
    # il braccio pende: segue il giro del busto ma solo in parte le sue inclinazioni
    segue = C.giro("Z", v["giro_petto"][0]) @ K.mezza(np.eye(3), C.giro("Z", -v["giro_petto"][0]) @ petto, 0.35)
    u = C.giro("Y", -s * v["apri"][q]) @ C.giro("X", -v["avanti"][q]) @ np.array([0, 0, -1.0])
    norma = verso(np.array([-1.0, -0.22 * s, 0]))
    norma = verso(norma - np.dot(norma, u) * u)
    f = ruota_su(np.eye(3), norma, v["gomito"][q]) @ u
    u, f, norma = segue @ u, segue @ f, segue @ norma
    if via is not None:
        w = C.da_vettore(via)
        u, f, norma = w @ u, w @ f, w @ norma
    dietro, pende = v["palmo"][q]
    palmo = segue @ np.array([-s * math.cos(dietro), math.sin(dietro), 0.0])
    mano = C.MANI.orienta(q, f, palmo, pende)
    w = v["presa"][q]
    if w > 1e-4:
        # la mano sul lembo della giacca: punti e direzioni negli assi del petto
        base = P.p["DEF-spine.003"]
        meta = np.array([0.178 * s, -0.170 - 0.020 * v["tira"], -0.035 - 0.050 * v["tira"]])
        polso_meta = base + petto @ meta
        polso = spalla + a * u + b * f
        largo = np.array([0.06 * s, -0.09, 0.0]) * math.sin(math.pi * w)  # la mano gira al largo, non striscia sul fianco
        qui = polso + (polso_meta - polso) * w + petto @ largo
        fuori = verso(petto @ np.array([0.75 * s, 0.25, -0.75]))
        vecchio = verso(spalla + a * u - (spalla + polso) / 2 + 1e-6)
        g, qui, _ = C.due_ossa(spalla, qui, a, b, verso(vecchio * (1 - w) + fuori * w), 0.995)
        u, f = verso(g - spalla), verso(qui - g)
        norma = verso(np.cross(u, f))
        # il polso resta quasi dritto: la mano prosegue l'avambraccio, il palmo gira verso il petto strada facendo
        g0 = sale(w, 0.0, 0.9)
        palmo = verso(palmo * (1 - g0) + petto @ verso([-0.45 * s, 0.85, 0.1]) * g0)
        punta = verso(f + 0.55 * g0 * (petto @ verso([-0.8 * s, 0.25, 0.45])))
        mano = cornice(punta, palmo) @ cornice(C.MANI.asse[q], C.MANI.palmo[q]).T
    u0, f0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("upper_arm", "forearm"))
    n0 = np.cross(u0, f0)
    P.metti(f"DEF-upper_arm.{q}", cornice(u, norma) @ cornice(u0, n0).T)
    av = cornice(f, norma) @ cornice(f0, n0).T
    tw = giro_su_osso(av, mano, f0)
    P.metti(f"DEF-forearm.{q}", ruota_su(av, f, tw * 0.4))
    P.metti(f"DEF-hand.{q}", mano)
    misure.setdefault("giro " + q, []).append(tw)
    misure.setdefault("polso " + q, []).append(math.degrees(math.acos(np.clip(np.dot(mano @ C.MANI.asse[q], f), -1, 1))))


def anima(ob, nome, forma, via=None):
    P = C.Posa(ob)
    n = round(DURATE[nome] * C.FPS) + (0 if nome == "fermo" else 1)
    pose, volto, misure = [], [], {}
    dita, tira, vive = {"L": [], "R": []}, [], {"L": [], "R": []}
    for k in range(n):
        t = k / C.FPS
        v = vivo(t)
        if nome in GESTI:
            GESTI[nome](t, v)
        r_bac = K.gira_corpo(*v["giro_bacino"])
        v["bacino"][2] = quota(P, v["bacino"], r_bac, forma)
        petto = K.metti_tronco(P, v, np.zeros(3))
        for q in "LR":
            m = K.metti_gamba(P, q, PIEDI[q], forma, 0.997)
            misure.setdefault("ginocchio " + q, []).append(m["ginocchio"])
            braccio(P, q, v, petto, via[q][k] if via else None, misure)
            dita[q].append(v["dita"][q])
            vive[q].append(v["vivo"][q])
        tira.append(v["tira"])
        chiuso = max((su_e_giu(t, b, b + 0.07, b + 0.09, b + 0.24) for b in SBATTE[nome]), default=0.0)
        volto.append([round(float(x), 3) for x in (chiuso, *v["occhi"])])
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
    tira = np.array(tira)
    c = {"n": n, "ciclo": nome == "fermo", "chiude_dita": {q: np.array(d) for q, d in dita.items()}, "lembi": 0.35, "vivo": vive}
    c["tira_giacca"] = {x: tira * g for x, g in (("FL", 7.0), ("FR", 7.0), ("SL", 2.5), ("SR", 2.5), ("B", 0.0))}
    return P, c, pose, volto, misure


def prova(ob, nome, forma):
    """Scosta le braccia finche' mani e avambracci non entrano nei vestiti, guardando un fotogramma ogni pochi."""
    P, c, pose, volto, misure = anima(ob, nome, forma)
    az = C.scrivi(ob, c, P, pose, nome)
    corpo, n = tocca_corpo.Corpo(), c["n"]
    passo = 48 if nome == "fermo" else 12
    via = {q: np.zeros((n, 3)) for q in "LR"}
    for giro in range(5):
        spinte, peggio = {q: np.zeros((n, 3)) for q in "LR"}, {}
        for f in range(0, n, passo):
            for q, (dentro, p, fuori, pezzo, dove) in corpo.peggiore(f).items():
                if dentro > peggio.get(q, (0,))[0]:
                    peggio[q] = (round(dentro, 4), f, pezzo, dove)
                if dentro > 0.003:
                    leva = p - corpo.ossa[f"DEF-upper_arm.{q}"].head
                    spinte[q][f] = np.array(leva.cross(fuori)) / leva.length_squared * (dentro + 0.004)
        print(nome, "giro", giro, "mani nei vestiti (m, fotogramma):", peggio)
        if nome == "giacca" or all(x[0] < 0.005 for x in peggio.values()):
            break
        for q in "LR":  # una sola correzione per tutta la mossa: il braccio che pende non deve tremare
            i = np.argmax(np.linalg.norm(spinte[q], axis=1))
            via[q] = via[q] + spinte[q][i]
        P, c, pose, volto, misure = anima(ob, nome, forma, via)
        bpy.data.actions.remove(az)
        az = C.scrivi(ob, c, P, pose, nome)
    print(nome, {k: [round(float(x), 1) for x in (min(m), max(m))] for k, m in misure.items()})
    print(nome, "braccio scostato, gradi:", {q: round(math.degrees(np.linalg.norm(w[0])), 1) for q, w in via.items()})
    return volto


def main():
    rig, cartella = sys.argv[1:3]
    for nome in sys.argv[3:] or DURATE:
        bpy.ops.wm.open_mainfile(filepath=rig)
        ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        volto = prova(ob, nome, C.forma_scarpone(ob))
        with open(os.path.join(cartella, nome + "_volto.json"), "w") as f:
            json.dump({"fps": C.FPS, "campi": ["chiuso", "occhi_sinistra", "occhi_su"], "valori": volto}, f)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(cartella, nome + ".blend"), compress=True)


if __name__ == "__main__":
    main()
