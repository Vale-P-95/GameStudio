"""Presa di un oggetto da terra o da un ripiano, con la mano libera, e gesto che lo ripone alla cintura.

    python3 raccogli.py schede/raccogli.json rig.blend wren_mosse.json cartella [Raccogli Raccogli_Spada Prendi Prendi_Spada]

Per ogni mossa scrive <nome>.blend e <nome>_fodero.json con i tempi della presa: `presa` (le dita si chiudono),
`riposto` (l'oggetto sparisce alla cintura) e `punto`, dove arrivano le dita rispetto ai piedi. Con la spada in mano
prende la sinistra e la destra tiene la lama bassa, di lato, lontana da terra e gambe.
Metri, gradi, coordinate di Blender: Wren guarda verso -Y, la sua sinistra e' +X. Parte e arriva in Wren fermo.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "../corpo")]
import cammina as C  # noqa: E402
import chiavi as K  # noqa: E402
import estrae as E  # noqa: E402
import fermo as F  # noqa: E402
from mani import cornice, ruota_su, verso  # noqa: E402

DITA = 0.155  # dal polso ai polpastrelli che stringono


def curva(punti, t):
    p = np.array(punti, float)
    return PchipInterpolator(p[:, 0], p[:, 1:], axis=0)(np.clip(t, p[0, 0], p[-1, 0]))


def morbida(chiavi, n):
    """Curva delle chiavi per tutti i fotogrammi, con gli spigoli di velocita' smussati (4 fotogrammi)."""
    p = np.array(chiavi, float)
    y = np.array([curva(p, k / C.FPS) for k in range(-12, n + 12)])
    r = np.arange(-12, 13)
    w = np.exp(-0.5 * (r / 2.6) ** 2)
    y = np.pad(y, ((12, 12), (0, 0)), mode="edge")
    return np.stack([np.convolve(y[:, i], w / w.sum(), "valid") for i in range(y.shape[1])], 1)[12:-12]


def orienta(q, punta, palmo):
    """Mano con le dita verso `punta` e il palmo verso `palmo`."""
    return cornice(punta, palmo) @ cornice(C.MANI.asse[q], C.MANI.palmo[q]).T


def anima(ob, s, m, att, forma):
    P = C.Posa(ob)
    n = round(m["durata"] * C.FPS) + 1
    canali = {k: morbida(m[k], n) for k in ("scende", "giro_bacino", "giro_petto", "giro_testa", "piede_L", "piede_R")}
    pose, mis, dita, vive = [], {}, {"L": [], "R": []}, {"L": [], "R": []}
    prende = m["mano"]
    for k in range(n):
        t = k / C.FPS
        v = F.vivo(0.0)
        for cosa in ("giro_bacino", "giro_petto", "giro_testa"):
            v[cosa] = v[cosa] + canali[cosa][k]
        r_bac = K.gira_corpo(*v["giro_bacino"])
        v["bacino"] = v["bacino"] + np.array([canali["scende"][k][0], canali["scende"][k][1], 0])
        in_piedi = F.quota(P, v["bacino"], r_bac, forma)
        v["bacino"][2] = in_piedi + canali["scende"][k][2]
        petto = K.metti_tronco(P, v, np.zeros(3))
        for q in "LR":
            piede = np.array(F.PIEDI[q]) + canali["piede_" + q][k]
            g = K.metti_gamba(P, q, piede, forma, 0.997)
            mis.setdefault("ginocchio " + q, []).append(g["ginocchio"])
        salva = dict(P.d), dict(P.p)
        fermo = E.vive(P, v, petto)
        P.d, P.p = dict(salva[0]), dict(salva[1])
        mezzo = (P.posto("DEF-spine.003")).copy()
        for q in "LR":
            polso, mano, gomito = fermo[q]
            tappe = m["mani"][q]
            # ogni tappa: secondo, spazio (terra o petto, bacino), polso, punta delle dita, palmo, gomito, chiusura
            punti, ori, gom = [], [], []
            for x in tappe:
                if x["in"] == "vivo":
                    punti.append(polso), ori.append(mano), gom.append(gomito)
                    continue
                base, r = {"terra": (np.zeros(3), np.eye(3)), "petto": (mezzo, petto), "bacino": (P.posto("DEF-hips"), r_bac)}[x["in"]]
                if "lama" in x:
                    lama = verso(r @ np.array(x["lama"], float))
                    o = cornice_lama(lama, np.array([0.3, 0.2, -1.0])) @ att.mano_rot.T
                    # il pugno gira attorno alla lama finche' il polso e' in linea con l'avambraccio
                    fine = base + r @ np.array(x["polso"], float)
                    av = fine - P.posto(f"DEF-upper_arm.{q}") - 0.26 * verso(petto @ np.array(x["gomito"], float) + np.array([0, 0, -0.6]))
                    e = o @ C.MANI.asse[q]
                    a, b = av - np.dot(av, lama) * lama, e - np.dot(e, lama) * lama
                    o = ruota_su(o, lama, math.degrees(math.atan2(np.dot(np.cross(b, a), lama), np.dot(b, a))))
                else:
                    o = orienta(q, verso(r @ np.array(x["punta"], float)), r @ np.array(x["palmo"], float))
                w = base + r @ np.array(x["polso"], float)
                if x.get("dita"):  # la posizione data e' quella dei polpastrelli
                    w = w - o @ C.MANI.asse[q] * DITA
                punti.append(w), ori.append(o), gom.append(verso(petto @ np.array(x["gomito"], float)))
            tt = [x["t"] for x in tappe]
            if len(tt) == 1:
                w, o, g = punti[0], ori[0], gom[0]
            else:
                w = PchipInterpolator(tt, np.array(punti))(np.clip(t, tt[0], tt[-1]))
                i = int(np.clip(np.searchsorted(tt, t, "right") - 1, 0, len(tt) - 2))
                u = float(C.liscio(np.clip((t - tt[i]) / (tt[i + 1] - tt[i]), 0, 1)))
                o = K.mezza(ori[i], ori[i + 1], u)
                g = verso(gom[i] * (1 - u) + gom[i + 1] * u)
            E.braccio(P, q, petto, w, o, g, mis)
            base = F.vivo(0.0)
            dita[q].append(float(curva(m["chiude_" + q], t)[0]) if "chiude_" + q in m else base["dita"][q])
            vive[q].append(base["vivo"][q])
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
    return P, n, pose, mis, dita, vive, prende


def cornice_lama(lama, filo):
    x = verso(filo - np.dot(filo, lama) * lama)
    return np.column_stack([x, np.cross(lama, x), lama])



def main():
    scheda, rig, mosse, cartella = sys.argv[1:5]
    with open(scheda) as f:
        s = json.load(f)
    for nome in sys.argv[5:] or s["mosse"]:
        m = s["mosse"][nome]
        if "come" in m:  # variante: le chiavi non scritte sono quelle dell'altra mossa
            m = {**s["mosse"][m["come"]], **m}
        bpy.ops.wm.open_mainfile(filepath=rig)
        ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        att = E.Attrezzi(ob, mosse, json.load(open(os.path.join(QUI, "schede/spada_fodero.json"))))
        P, n, pose, mis, dita, vive, prende = anima(ob, s, m, att, C.forma_scarpone(ob))
        c = {"n": n, "ciclo": False, "chiude_dita": {q: np.array(d) for q, d in dita.items()}, "lembi": 0.35, "vivo": vive}
        if m.get("spada"):
            c["impugna"] = "R"
        C.scrivi(ob, c, P, pose, nome)
        for x, y in mis.items():
            y = np.array(y)
            d = np.abs(np.diff(y))
            print(f"{nome} {x}: {y.min():.0f}..{y.max():.0f} (al {y.argmax()}), salto {d.max():.1f} al {d.argmax()}; ogni 8:", y[::8].round().astype(int).tolist())
        k = round(m["presa"] * C.FPS)
        bpy.context.scene.frame_set(k)
        o = ob.pose.bones[f"DEF-hand.{prende}"]
        punto = np.array(o.head) + np.array((o.matrix.to_3x3() @ ob.data.bones[o.name].matrix_local.to_3x3().inverted())) @ C.MANI.asse[prende] * DITA
        print(nome, "polpastrelli alla presa", punto.round(3))
        dati = {"presa": m["presa"], "riposto": m["riposto"], "mano": prende, "punto": (E.A @ punto).round(4).tolist()}
        json.dump(dati, open(os.path.join(cartella, nome + "_fodero.json"), "w"))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(cartella, nome + ".blend"), compress=True)


if __name__ == "__main__":
    main()
