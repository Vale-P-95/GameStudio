"""Estrazione e rinfodero della spada dal fianco sinistro, dalle pose lette in una ripresa vera.

    python3 estrae.py schede/spada_fodero.json rig.blend wren_mosse.json cartella [Estrae Rinfodera]

Per ogni mossa scrive <nome>.blend e <nome>_fodero.json: a ogni fotogramma il fodero rispetto al bacino e quanto la spada
ne esce. Finche' la lama e' dentro la mano segue la spada, che scorre dritta sull'asse del fodero; fuori, la spada segue
la mano. Le gambe sono quelle di Wren fermo: nel gioco la mossa vale dal busto in su e si somma a passo e corsa.
Metri, gradi, coordinate di Blender: Wren guarda verso -Y, la sua sinistra e' +X.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "../corpo")]
import cammina as C  # noqa: E402
import chiavi as K  # noqa: E402
import fermo as F  # noqa: E402
import prova_presa  # noqa: E402
import scheletro as S  # noqa: E402
from mani import cornice, giro_su_osso, ruota_su, verso  # noqa: E402

A = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])  # da Blender a Godot
SOCKET = 0.096  # la guardia sta 9,6 cm sopra la bocca del fodero
LAMA = 0.665  # corsa che serve alla punta per uscire dalla bocca
PRESA_FODERO = 0.055  # dove la sinistra stringe il fodero, sotto la bocca
DITA = ("f_index", "f_middle", "f_ring", "f_pinky", "thumb")


def curva(punti, t):
    p = np.array(punti, float)
    return PchipInterpolator(p[:, 0], p[:, 1:], axis=0)(np.clip(t, p[0, 0], p[-1, 0]))


class Attrezzi:
    """Spada nella mano a riposo e fodero al fianco, con le stesse misure di real_wren.gd."""

    def __init__(self, ob, mosse, s):
        self.k = ob.data.get("scala_corpo", 1.0)
        m = np.array(json.load(open(mosse))["spada"])
        self.mano_rot = A.T @ (m[:3, :3] / self.k) @ A  # spada nella mano destra a riposo
        testa = np.array(ob.data.bones["DEF-hand.R"].head_local)
        self.mano_pos = A.T @ m[:3, 3] - testa
        asse = verso(np.array(s["fodero_punta"], float))
        fuori = verso(np.array([1.0, 0, 0]) - asse[0] * asse)
        g = np.column_stack([np.cross(asse, fuori), asse, fuori])  # assi di Godot: y lungo il fodero
        self.rot = A.T @ g @ A
        self.anello = A.T @ np.array(s["fodero_anello"], float)
        self.bocca = self.anello - self.rot @ (np.array([-0.059, 0, 0.074]) * self.k)
        self.bacino = np.array(ob.data.bones["DEF-hips"].head_local)
        presa = json.load(open("/tmp/wren-corpo/presa.json"))["L"]
        z = np.array(presa["lungo"])
        self.sin = cornice(z, C.MANI.asse["L"])
        self.sin_centro = (np.array(presa["centro"]) + z * (presa["guardia"] - 0.054)) * self.k - np.array(
            ob.data.bones["DEF-hand.L"].head_local)

    def fodero(self, tilt, s):
        """Rotazione e bocca rispetto al bacino a riposo; tilt 0 = appeso, 1 = inclinato dalla sinistra."""
        a0 = self.rot[:, 2]
        a1 = verso(np.array(s["fodero_estratto"], float))
        q = Vector(a0).rotation_difference(Vector(a1))
        r = np.array(Matrix.Identity(3).to_quaternion().slerp(q, tilt).to_matrix()) @ self.rot
        r = ruota_su(np.eye(3), r[:, 2], s["fodero_giro"] * tilt) @ r
        return r, self.bocca + np.array(s["fodero_tira"], float) * tilt


def braccio(P, q, petto, polso, mano, gomito, mis):
    """Mano data: due ossa fino al polso, spalla che accompagna, torsione divisa fra avambraccio e mano."""
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"]) for o in ("upper_arm", "forearm"))
    s = K.LATO[q]
    P.metti(f"DEF-shoulder.{q}", petto)
    v = petto.T @ (polso - P.posto(f"DEF-upper_arm.{q}")) / (a + b)
    su, avanti = 24 * max(0.0, v[2] + 0.45), 16 * max(0.0, -v[1] - 0.1) + 24 * max(0.0, -v[0] * s)
    P.metti(f"DEF-shoulder.{q}", petto @ C.giro("Z", -s * avanti) @ C.giro("Y", -s * su))
    spalla = P.posto(f"DEF-upper_arm.{q}")
    go, arriva, _ = C.due_ossa(spalla, polso, a, b, gomito, 0.992)
    u, f = verso(go - spalla), verso(arriva - go)
    norma = verso(np.cross(u, f))
    u0, f0 = (P.coda[f"DEF-{o}.{q}"] - P.testa[f"DEF-{o}.{q}"] for o in ("upper_arm", "forearm"))
    n0 = np.cross(u0, f0)
    P.metti(f"DEF-upper_arm.{q}", cornice(u, norma) @ cornice(u0, n0).T)
    av = cornice(f, norma) @ cornice(f0, n0).T
    tw = giro_su_osso(av, mano, f0)
    P.metti(f"DEF-forearm.{q}", ruota_su(av, f, tw * 0.6))
    P.metti(f"DEF-hand.{q}", mano)
    mis.setdefault("manca mm " + q, []).append(1000 * float(np.linalg.norm(polso - arriva)))
    mis.setdefault("giro " + q, []).append(tw)
    mis.setdefault("polso " + q, []).append(math.degrees(math.acos(np.clip(np.dot(mano @ C.MANI.asse[q], f), -1, 1))))
    mis.setdefault("gomito " + q, []).append(math.degrees(math.acos(np.clip(np.dot(u, f), -1, 1))))


def mezza(a, b, w):
    return K.mezza(a, b, min(max(w, 0.0), 1.0))


def vive(P, v, petto):
    """Mani e gomiti di Wren fermo: da qui le braccia partono e qui tornano."""
    esce = {}
    for q in "LR":
        F.braccio(P, q, v, petto, None, {})
        sp, go, po = (P.posto(f"DEF-{o}.{q}") for o in ("upper_arm", "forearm", "hand"))
        esce[q] = (po, P.d[f"DEF-hand.{q}"].copy(), verso(go - (sp + po) / 2))
    return esce


def volo(tempi, lame, x0, x1, t):
    """Orientamento della spada fuori dal fodero: la lama passa dalle direzioni date, il filo ruota il meno possibile."""
    fitto = np.linspace(tempi[0], tempi[-1], 200)
    d = PchipInterpolator(tempi, np.array(lame))(fitto)
    d /= np.linalg.norm(d, axis=1)[:, None]
    x = [x0]
    for z in d[1:]:
        x.append(verso(x[-1] - np.dot(x[-1], z) * z))
    resto = math.degrees(math.atan2(np.dot(np.cross(x[-1], x1), d[-1]), np.dot(x[-1], x1)))
    i = int(np.argmin(np.abs(fitto - t)))
    u = C.liscio((t - tempi[0]) / (tempi[-1] - tempi[0]))
    xx = ruota_su(np.eye(3), d[i], resto * u) @ x[i]
    return np.column_stack([xx, np.cross(d[i], xx), d[i]])


def rilassa(P, petto_di, att, s, t0, t1, entra, mezzo, posti, orienta, vuota):
    """Gradi da dare al pugno attorno alla lama, fuori dal fodero, perche' il polso resti in linea con l'avambraccio."""
    a, b = (np.linalg.norm(P.coda[f"DEF-{o}.R"] - P.testa[f"DEF-{o}.R"]) for o in ("upper_arm", "forearm"))
    n = len(petto_di)
    giro, prima = np.zeros(n), 0.0
    ordine = range(n) if entra else range(n - 1, -1, -1)
    for k in ordine:
        t = k / C.FPS
        if not t0 <= t <= t1:
            continue
        c = petto_di[k]
        pos, rot0 = mezzo(c) + c[1] @ posti(t), orienta(t)
        P.metti("DEF-shoulder.R", c[1])
        spalla, g = P.posto("DEF-upper_arm.R"), prima
        for _ in range(4):
            mano, polso = vuota(ruota_su(np.eye(3), rot0[:, 2], g) @ rot0, pos)
            go, arriva, _ = C.due_ossa(spalla, polso, a, b, c[1] @ verso(np.array(s["gomito_R_fuori"], float)), 0.992)
            f, e, z = verso(arriva - go), mano @ C.MANI.asse["R"], rot0[:, 2]
            f, e = f - np.dot(f, z) * z, e - np.dot(e, z) * z
            g += 0.7 * math.degrees(math.atan2(np.dot(np.cross(e, f), z), np.dot(e, f)))
        giro[k] = prima = g
    t = np.arange(n) / C.FPS
    u = np.clip((t - t0) / (t1 - t0), 0, 1)
    peso = C.liscio(np.clip(u / 0.4, 0, 1)) * C.liscio(np.clip((1 - u) / 0.4, 0, 1))
    r = np.arange(-9, 10)
    w = np.exp(-0.5 * (r / 3.0) ** 2)
    return np.convolve(np.pad(giro, 9, mode="edge"), w / w.sum(), "valid") * peso


def anima(ob, s, m, att, forma):
    P = C.Posa(ob)
    n = round(m["durata"] * C.FPS) + 1
    pose, mis, reg = [], {}, []
    entra = m["corsa"][0][1] > 0.5  # nel rinfodero la spada parte fuori
    dentro = [m["corsa"][0][0], m["corsa"][-1][0]]
    corpi = []
    for k in range(n):
        t = k / C.FPS
        v = F.vivo(0.0)
        for cosa in ("giro_bacino", "giro_petto", "giro_testa"):
            if cosa in m:
                v[cosa] = v[cosa] + curva(m[cosa], t)
        r_bac = K.gira_corpo(*v["giro_bacino"])
        v["bacino"][2] = F.quota(P, v["bacino"], r_bac, forma)
        petto = K.metti_tronco(P, v, np.zeros(3))
        for q in "LR":
            K.metti_gamba(P, q, F.PIEDI[q], forma, 0.997)
        tilt = float(np.clip(curva(m["tilt"], t)[0], 0, 1))
        r, b = att.fodero(tilt, s)
        fr, fp = r_bac @ r, P.posto("DEF-hips") + r_bac @ (b - att.bacino)
        corsa = float(np.clip(curva(m["corsa"], t)[0], 0, 1)) * LAMA
        corpi.append((v, petto, r_bac, fr, fp, corsa, vive(P, v, petto), r, b, dict(P.d), dict(P.p), P.scosta.copy()))
    centro_l = np.array([0, 0, PRESA_FODERO]) * att.k

    def nel_fodero(c):
        # la spada e' a due fili: nel fodero sta dal verso che il polso puo' stringere
        return ruota_su(np.eye(3), c[3][:, 2], 180) @ c[3], c[4] + c[3] @ np.array([0, 0, -SOCKET - c[5]]) * att.k

    def mano_da_spada(rot, pos):
        mano = rot @ att.mano_rot.T
        return mano, pos - mano @ att.mano_pos

    def spada_da_mano(mano, polso):
        return mano @ att.mano_rot, polso + mano @ att.mano_pos

    # presa della sinistra: giro attorno al fodero scelto nella posa piena
    def mano_l(c, giro):
        su = -c[3][:, 2]
        mano = cornice(su, ruota_su(np.eye(3), su, giro) @ c[3][:, 0]) @ att.sin.T
        return mano, c[4] + c[3] @ centro_l - mano @ att.sin_centro

    bordo = dentro[0] if entra is False else dentro[1]
    if entra:  # fuori: da t=0 al momento in cui la punta entra
        t0, t1 = 0.0, dentro[0]
    else:
        t0, t1 = dentro[1], m["durata"]
    ce = corpi[round((t1 if entra else t0) * C.FPS)]
    cv = corpi[0 if entra else -1]
    r_e, p_e = nel_fodero(ce)
    r_v, p_v = spada_da_mano(cv[6]["R"][1], cv[6]["R"][0])
    vie = m["volo"]  # secondo, posto del manico (assi del petto dal mezzo delle spalle), direzione della lama nel mondo
    tempi = [t0, *[x[0] for x in vie], t1]

    def mezzo(c):
        P.d, P.p, P.scosta = dict(c[9]), dict(c[10]), c[11]
        return (P.posto("DEF-upper_arm.L") + P.posto("DEF-upper_arm.R")) / 2

    capi = [(r_e, p_e, ce), (r_v, p_v, cv)]
    if entra:
        capi.reverse()
    locali = [np.array(x[1:4]) for x in vie]
    estremi = [c[1].T @ (p - mezzo(c)) for _, p, c in capi]
    # appena fuori la mano prosegue dritta con la velocita' che aveva: senza, al distacco c'e' uno scatto
    dt, segno = 0.05, -1 if entra else 1
    prima = np.array([curva(m["corsa"], ce_t)[0] for ce_t in ((t1 if entra else t0) - segno * 0.03, t1 if entra else t0)])
    passo = 0.4 * dt * abs(prima[1] - prima[0]) / 0.03 * LAMA * att.k
    vicino = ce[1].T @ (p_e - r_e[:, 2] * passo - mezzo(ce))
    if entra:
        tempi.insert(-1, t1 - dt)
        locali.append(vicino)
    else:
        tempi.insert(1, t0 + dt)
        locali.insert(0, vicino)
    posti = PchipInterpolator(tempi, np.array([estremi[0], *locali, estremi[1]]))
    lame = [capi[0][0][:, 2], *[verso(np.array(x[4:7], float)) for x in vie], capi[1][0][:, 2]]
    fianco = verso(r_e[:, 2] + 0.12 * (lame[-2] if entra else lame[1]))
    lame.insert(-1 if entra else 1, fianco)
    giri = np.arange(-180, 180, 10.0)

    def prova_l(giro):
        peggio = 0
        for k in range(round(m["sinistra"][1][0] * C.FPS), round(m["sinistra"][2][0] * C.FPS), 6):
            c = corpi[k]
            P.d, P.p, P.scosta = dict(c[9]), dict(c[10]), c[11]
            mano, polso = mano_l(c, giro)
            x = {}
            braccio(P, "L", c[1], polso, mano, c[1] @ verso(np.array(s["gomito_L"], float)), x)
            peggio = max(peggio, x["polso L"][0] + 5 * x["manca mm L"][0] + 0.3 * max(0, abs(x["giro L"][0]) - 60))
        return peggio

    giro_l = min(giri, key=prova_l)
    print("sinistra: giro sul fodero", giro_l, "costo", round(prova_l(giro_l), 1))
    giro_r = rilassa(P, petto_di=corpi, att=att, s=s, t0=t0, t1=t1, entra=entra, mezzo=mezzo, posti=posti,
                     orienta=lambda t: volo(tempi, lame, capi[0][0][:, 0], capi[1][0][:, 0], t), vuota=mano_da_spada)
    dita = {q: [] for q in "LR"}
    chiude = {q: [] for q in "LR"}
    for k, c in enumerate(corpi):
        t = k / C.FPS
        P.d, P.p, P.scosta = dict(c[9]), dict(c[10]), c[11]
        petto, vivo = c[1], c[6]
        # destra
        wr = float(np.clip(curva(m["destra"], t)[0], 0, 1))
        fuori = t < dentro[0] if entra else t > dentro[1]
        if fuori:
            rot = volo(tempi, lame, capi[0][0][:, 0], capi[1][0][:, 0], t)
            rot = ruota_su(np.eye(3), rot[:, 2], giro_r[k]) @ rot
            pos = mezzo(c) + petto @ posti(t)
            u = (t - t0) / (t1 - t0)
            pieno = C.liscio(np.clip((u if entra else 1 - u) / 0.45, 0, 1))
        else:
            rot, pos = nel_fodero(c)
            pieno = wr
        mano, polso = mano_da_spada(rot, pos)
        tratto = C.liscio(np.clip(c[5] / LAMA, 0, 1))
        guida = petto @ verso(np.array(s["gomito_R"], float) * (1 - tratto) + np.array(s["gomito_R_fuori"], float) * tratto)
        if fuori:
            w = pieno
            gomito = verso(vivo["R"][2] * (1 - w) + w * guida)
        else:
            w = wr
            arco = petto @ np.array(m.get("arco_R", (-0.03, -0.16, 0.03))) * math.sin(math.pi * w)
            polso = vivo["R"][0] * (1 - w) + polso * w + arco
            mano = mezza(vivo["R"][1], mano, w)
            gomito = verso(vivo["R"][2] * (1 - w) + w * guida)
        braccio(P, "R", petto, polso, mano, gomito, mis)
        # sinistra
        w = float(np.clip(curva(m["sinistra"], t)[0], 0, 1))
        mano, polso = mano_l(c, giro_l)
        arco = petto @ np.array((0.09, -0.05, 0.02)) * math.sin(math.pi * w)
        braccio(P, "L", petto, vivo["L"][0] * (1 - w) + polso * w + arco, mezza(vivo["L"][1], mano, w),
                verso(vivo["L"][2] * (1 - w) + w * (petto @ verso(np.array(s["gomito_L"], float)))), mis)
        for q, nome in (("R", "stringe_R"), ("L", "stringe_L")):
            chiude[q].append(float(curva(m[nome], t)[0]))
            dita[q].append(F.vivo(0.0)["dita"][q])
        pose.append((dict(P.d), dict(P.p), P.scosta.copy()))
        g = np.eye(4)
        g[:3, :3], g[:3, 3] = A @ c[7] @ A.T, A @ c[8]
        qq = Matrix(g[:3, :3].tolist()).to_quaternion()
        reg.append([round(float(x), 5) for x in (qq.x, qq.y, qq.z, qq.w, *g[:3, 3], c[5] * att.k)])
    return P, n, pose, mis, reg, dita, chiude, dentro


def stringi(ob, n, chiude):
    """Le dita passano da aperte alla presa vera misurata sul manico."""
    for f in range(n):
        bpy.context.scene.frame_set(f)
        for q in "LR":
            w = float(np.clip(chiude[q][f], 0, 1))
            ossa = [ob.pose.bones[f"DEF-{d}.0{i}.{q}"] for d in DITA for i in (1, 2, 3)]
            aperte = [b.rotation_quaternion.copy() for b in ossa]
            for b in ossa:
                b.rotation_quaternion = (1, 0, 0, 0)
            prova_presa.stringi(ob, q)
            for b, a in zip(ossa, aperte):
                c = b.rotation_quaternion.copy()
                if a.dot(c) < 0:
                    c.negate()
                b.rotation_quaternion = a.slerp(c, w)
                b.keyframe_insert("rotation_quaternion", frame=f)


def main():
    scheda, rig, mosse, cartella = sys.argv[1:5]
    with open(scheda) as f:
        s = json.load(f)
    for nome in sys.argv[5:] or s["mosse"]:
        m = s["mosse"][nome]
        bpy.ops.wm.open_mainfile(filepath=rig)
        ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        att = Attrezzi(ob, mosse, s)
        P, n, pose, mis, reg, dita, chiude, dentro = anima(ob, s, m, att, C.forma_scarpone(ob))
        c = {"n": n, "ciclo": False, "chiude_dita": {q: np.array(d) for q, d in dita.items()}, "lembi": 0.35}
        C.scrivi(ob, c, P, pose, nome)
        stringi(ob, n, chiude)
        for x, y in mis.items():
            y = np.array(y)
            d = np.abs(np.diff(y))
            print(f"{nome} {x}: {y.min():.0f}..{y.max():.0f} (al {y.argmax()}), salto {d.max():.1f} al {d.argmax()}; ogni 6:", y[::6].round().astype(int).tolist())
        for osso in ("upper_arm.R", "forearm.R", "hand.R", "upper_arm.L", "forearm.L", "hand.L", "head", "spine.003"):
            w = np.degrees([Matrix(b[0]["DEF-" + osso] @ a[0]["DEF-" + osso].T).to_quaternion().to_exponential_map()[:] for a, b in zip(pose, pose[1:])])
            d = np.linalg.norm(np.diff(w, axis=0), axis=1)
            print(f"   {osso}: gradi/fotogramma {np.linalg.norm(w, axis=1).max():.1f}, cambio {d.max():.1f} al {d.argmax()}")
        dati = {"dentro": dentro, "fodero": reg} | {x: m[x] for x in ("presa", "libera", "colpo") if x in m}
        json.dump(dati, open(os.path.join(cartella, nome + "_fodero.json"), "w"))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(cartella, nome + ".blend"), compress=True)


if __name__ == "__main__":
    main()
