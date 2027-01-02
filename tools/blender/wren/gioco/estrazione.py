"""Costruisce a mano estrazione e rinfodero della spada di Wren, con polsi che restano nei limiti di un polso vero.

python estrazione.py <cartella definitivo> <uscita> [scrivi]      (circa un minuto; con scrivi, pochi secondi, solo dalle curve gia' trovate)

python estrazione.py <cartella definitivo> <pose.json di tools/godot/wren_stance.gd>      misure nel gioco

Scrive wren_spada.glb e wren_spada.json. `Estrae` arriva in `Calma`, `Estrae_Allerta` in `Allerta`, `Rinfodera` parte da `Calma` (attesa.py).
La lama e' lunga quanto il braccio: per farla uscire dritta la sinistra gira il fodero quasi orizzontale e lo tira indietro mentre la destra
tira avanti, e il busto si apre. Finche' la punta e' nel fodero la lama scorre solo lungo il suo asse, e la mano non gira attorno al manico.
I tempi e le pose indicative sono in MOSSE. Attorno a quelle si cercano le curve piu' lisce che tengono polsi, gomiti e spalle comodi e la lama
lontana dal corpo; gomiti e spalle si ricavano. Le curve trovate stanno in estrazione_curve.npz: partendo da zero la ricerca puo' fermarsi prima.
La mano vuota scivola fra il manico e il ventre e si chiude solo li': non attraversa mai l'elsa. La sinistra sul fodero e' quella di fodero.py, la destra quella di impugna.py."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.interpolate import BSpline, PchipInterpolator
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import attesa, fodero, mosse, polsi
from attesa import SCALA, SCHIENA, fra, liscia, sposta
from mosse import glb, inv, u

GUARDIA = .096 * SCALA  # con la spada in fondo la guardia sta qui sopra la bocca del fodero (m)
CORSA = .665 * SCALA  # quanto deve scorrere perche' la punta esca dalla bocca
TIRA = .095  # quanto la sinistra puo' spostare la bocca del fodero dal suo posto: di piu' la cintura non da' (m)
LAMA = np.linspace(.03, .754, 12)

# Tempi in fotogrammi (60 al secondo). corsa: quanto la lama e' fuori (1: la punta e' alla bocca). busto: giro a sinistra +, chinata, piega (gradi).
# testa: rispetto al mondo. fodero: direzione della punta (sinistra, alto, avanti) e spostamento della bocca. lama: direzione fuori dal fodero.
MOSSE = {
    "Estrae": dict(
        dura=72, presa=16, esce=36, colpo=40, da="Fermo", a="Calma", sinistra=((0, 18), None),
        corsa=[(14, 0), (16, .002), (20, .035), (24, .25), (28, .55), (32, .83), (36, 1)],
        busto=[(0, 0, 0, 0), (13, 15, 7, 2), (20, 12, 6, 2), (36, -22, 4, 3), (46, -19, 2, 1), (60, -3, 1, -2), (72, 0, 1, -1.5)],
        testa=[(0, 0, 0, 0), (11, 14, 12, 0), (24, 8, 8, 0), (36, -3, 1, 0), (72, 3, 1, 0)],
        fodero=[(0, None, 0), (12, None, 0), (21, (.60, -.66, -.45), .4), (29, (.86, -.38, -.34), .9), (37, (.93, -.25, -.27), 1), (46, (.80, -.5, -.35), .6), (64, None, 0)],
        lama=[(46, (.45, .05, .9)), (54, (-.10, -.25, .9)), (62, (-.33, -.78, .52))]),
    "Rinfodera": dict(
        dura=112, colpo=41, presa=46, esce=76, libera=87, da="Calma", a="Fermo", sinistra=(None, (84, 108)),
        corsa=[(42, 1.06), (46, 1), (52, .88), (60, .56), (68, .20), (74, .03), (76, 0)],
        busto=[(0, 0, 1, -1.5), (16, -6, 2, 0), (44, -18, 6, 3), (60, 2, 7, 3), (76, 12, 7, 2), (86, 10, 5, 1), (112, 0, 0, 0)],
        testa=[(0, 3, 1, 0), (20, 14, 12, 0), (62, 16, 15, 0), (82, 10, 8, 0), (112, 0, 0, 0)],
        fodero=[(0, None, 0), (14, None, 0), (36, (.90, -.32, -.28), .9), (48, (.93, -.25, -.27), 1), (62, (.84, -.42, -.34), .7), (76, (.50, -.72, -.48), .2), (90, None, 0)],
        lama=[(14, (-.10, .05, .98)), (28, (.50, .25, .80))]),
}
MOSSE["Estrae_Allerta"] = dict(MOSSE["Estrae"], a="Allerta", sinistra=((0, 18), (42, 66)),
                               busto=MOSSE["Estrae"]["busto"][:5] + [(60, -13, 9, 0), (72, -12, 11, 0)], testa=MOSSE["Estrae"]["testa"][:4] + [(72, 0, 3, 0)],
                               lama=[(46, (.50, .10, .85)), (58, (.42, -.25, .75))])


def curva(punti, t):
    p = np.array(punti, float)
    return PchipInterpolator(p[:, 0], p[:, 1:], axis=0)(np.clip(t, p[0, 0], p[-1, 0]))


def base(t, t0, t1, ogni, inizio=2, fine=2):
    """curve lisce fra t0 e t1 che partono e arrivano a zero: con 2 anche con velocita' zero, con 1 no"""
    n = max(round((t1 - t0) / ogni), 2) + 1
    k = np.linspace(t0, t1, n)
    B = BSpline.design_matrix(np.clip(t, t0, t1 - 1e-9), np.r_[[k[0]] * 3, k, [k[-1]] * 3], 3).toarray()
    return B[:, inizio:B.shape[1] - fine]


class Scena(attesa.Wren):
    """le gambe servono solo alla fine: mentre si cerca non si calcolano"""
    svelto = False

    def gamba(s, P, L, G, lato):
        if not s.svelto:
            return super().gamba(P, L, G, lato)
        a, b, c = (n + lato for n in ("DEF-thigh", "DEF-shin", "DEF-foot"))
        G[a] = G["DEF-hips"] @ L[a]
        G[b] = G[a] @ L[b]
        G[c] = G[b] @ L[c]


class Mossa:
    def __init__(s, w, nome):
        s.w, s.nome, s.m = w, nome, MOSSE[nome]
        m = s.m
        s.pose = {n: attesa.Posa(w, n) for n in {m["da"], m["a"]} - {"Fermo"}}
        # ossa della mano destra: da che parte sta il manico, e dita distese
        S = np.array(w.presa["destra"]["spada"])
        asse, p = u(S[:3, 1]), S[:3, 3]
        palmo = w.O.loc["DEF-f_middle.01.R"][:3, 3] * .75
        q = p - asse * (asse @ (p - palmo))
        s.verso = u(q - palmo - u(palmo) * (u(palmo) @ (q - palmo)))  # dal palmo al manico
        s.palmi = np.c_[np.zeros(7), np.linspace(-.08, .17, 7), np.zeros(7), np.ones(7)]  # dal polso alle dita distese
        s.pollice = s.apri_pollice(asse, p)
        s.pugno = {n: Ro.from_quat(v) for n, v in w.presa["pugno"].items()}
        s.tempi(np.arange(0, m["dura"] + 1.0, 2))

    def apri_pollice(s, asse, p):
        """quanto si scosta il pollice, dalla sua base, perche' il manico passi fra lui e il palmo"""
        O, catena = s.w.O, [f"DEF-thumb.0{i}.R" for i in (1, 2, 3)]
        L = [s.w.fermo[n][0] if n in s.w.fermo else O.loc[n] for n in catena]

        def ossa(x):
            a = L[0].copy()
            a[:3, :3] = a[:3, :3] @ Ro.from_rotvec(x).as_matrix()
            b = a @ L[1]
            c = b @ L[2]
            q = np.stack([a[:3, 3], b[:3, 3], c[:3, 3], (c @ [0, .03, 0, 1])[:3]])
            return np.concatenate([q[:-1] * (1 - k) + q[1:] * k for k in (.25, .5, .75, 1)])

        def f(x):
            e = []
            for via in np.linspace(0, .05, 6):
                v = ossa(x) - (p + s.verso * via)
                e.append(np.maximum(.029 - np.linalg.norm(v - (v @ asse)[:, None] * asse, axis=1), 0) * 60)
            return np.concatenate(e + [x * .5, np.maximum(abs(x) - .7, 0) * 20])
        r = min((least_squares(f, np.array(v, float)) for v in ((.3, 0, 0), (-.3, 0, 0), (0, 0, .3), (0, 0, -.3))), key=lambda r: r.cost)
        return r.x

    def tempi(s, t):
        """tutto cio' che dipende solo dal tempo"""
        m, w = s.m, s.w
        s.t, D = t, m["dura"]
        inizio, fine = s.estremo(m["da"], 0 * t[:1]), s.estremo(m["a"], 0 * t[:1])
        v = liscia(t / 42)[:, None]  # le gambe cambiano posto in 0,7 s (Fermo_Calma, Calma_Fermo)
        s.P = {k: inizio[0][k][:1] + (fine[0][k][:1] - inizio[0][k][:1]) * v for k in ("bacino", "gira", "destro")}
        if "Allerta" not in (m["da"], m["a"]):
            gira, giu = attesa.slancio(t / 60, m["a"] == "Fermo")
            s.P["gira"][:, 0] += gira
            s.P["bacino"][:, 1] += giu
        s.P["testa"], s.busto = curva(m["testa"], t), curva(m["busto"], t)
        s.corsa = curva(m["corsa"], t)[:, 0] * CORSA
        s.capi = inizio, fine
        F0 = w.fodero
        bacino = w.O.glo["DEF-hips"]
        asse0 = u((bacino @ F0)[:3, 1])
        giri, sposti = [], []
        for f, d, tira in m["fodero"]:
            d = asse0 if d is None else u(np.array(d, float))
            giri.append((f, *Ro.from_matrix(mosse.verso(asse0[None], d[None])[0]).as_rotvec()))
            sposti.append((f, *(np.array([.030, -.045, -.055]) * tira)))
        s.appeso = s.fine_fodero()
        s.giro_f, s.sposta_f = curva(giri, t), curva(sposti, t)
        entra = m["da"] == "Calma"
        primo, ultimo = m["corsa"][0][0], m["corsa"][-1][0]
        s.dentro = (t >= primo) & (t <= (m["libera"] if entra else ultimo))
        s.entra, s.a, s.b = entra, primo, (m["libera"] if entra else ultimo)
        s.prima, s.dopo = t < s.a, t > s.b
        s.Bt = base(t, 0, D, 7)
        s.Bp, s.Bd = base(t, 0, s.a, 5, 2, 1), base(t, s.b, D, 5, 1, 2)
        if s.entra:
            s.libero, s.vuoto = s.prima, s.dopo  # spada in aria; mano vuota
        else:
            s.libero, s.vuoto = s.dopo, s.prima
        s.lame = [(np.argmin(abs(t - f)), u(np.array(d, float))) for f, d in m["lama"]]

    def fine_fodero(s):
        """in Allerta la coscia scosta il fodero: dove pende lo dice wren_attesa.json"""
        if s.m["a"] != "Allerta":
            return None
        v = json.load(open(s.w.cartella + "/wren_attesa.json"))["Allerta"]["fodero"]
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = Ro.from_quat(v[:4]).as_matrix(), v[4:7]
        return inv(s.w.O.glo["DEF-hips"]) @ M

    def estremo(s, nome, t):
        """corpo, e mani rispetto a busto (destra) e bacino (sinistra), gomiti e spalle, in una delle pose ferme"""
        w = s.w
        if nome == "Fermo":
            P = w.ferma()
            G = w.O.mondo(w.fermo)
            b, h = G[SCHIENA[2]], G["DEF-hips"]
            o = {}
            for lato in (".R", ".L"):
                o[lato] = (G["DEF-hand" + lato], G["DEF-forearm" + lato][:, :3, 3], np.zeros((1, 3)))
            return P, o, b, h
        p = s.pose[nome]
        P = p.corpo(t)
        _, G = w.tronco(P)
        return P, p.braccia(t, G), G[SCHIENA[2]], G["DEF-hips"]

    def disfa(s, x):
        k, n = 0, []
        for B, c in ((s.Bt, 3), (s.Bt, 6), (s.Bt, 4), (s.Bt, 4), (s.Bp, 6), (s.Bd, 6)):
            n.append(B @ x[k:k + B.shape[1] * c].reshape(-1, c))
            k += B.shape[1] * c
        s.quante = k
        return n

    def posa(s, x):
        w, T = s.w, len(s.t)
        busto, fod, destra, sinistra, prima, dopo = s.disfa(x)
        P = dict(s.P, busto=s.busto + busto * 30)
        L, G = w.tronco(P)
        C, H0 = G[SCHIENA[2]], G["DEF-hips"]
        # il fodero, nello spazio del bacino
        bacino = w.O.glo["DEF-hips"]
        F = np.repeat((bacino @ w.fodero)[None], T, 0)
        if s.appeso is not None:
            F = fra(F, np.repeat((bacino @ s.appeso)[None], T, 0), liscia((s.t - s.b) / (s.m["dura"] - 4 - s.b)))
        fod = fod * (1 if s.entra else fodero.sfuma(s.t, 11, 19)[:, None])  # finche' la sinistra non lo tiene non si muove
        F[:, :3, :3] = Ro.from_rotvec(s.giro_f + fod[:, :3]).as_matrix() @ F[:, :3, :3]
        F[:, :3, 3] += s.sposta_f + fod[:, 3:] * .1
        Floc = F
        F = H0 @ inv(bacino) @ F
        # spada nel fodero e mano che la tiene
        S = F.copy()
        S[:, :3, 3] -= u(F[:, :3, 1]) * (GUARDIA + s.corsa)[:, None]
        S[:, :3, :3] = F[:, :3, :3] @ np.diag([-1.0, 1, -1]) * SCALA
        nel_fodero = S
        mano = S @ w.tiene
        cm = inv(C) @ mano
        i, j = np.where(s.dentro)[0][[0, -1]]
        (_, oa, ca, ha), (_, ob, cb, hb) = s.capi
        zero = lambda a: np.repeat(a[None], T, 0)
        A, B = inv(ca[0]) @ oa[".R"][0][0], inv(cb[0]) @ ob[".R"][0][0]
        H = cm.copy()
        for dove, da, a, q, t0, t1 in ((s.prima, A, cm[i], prima, 0, s.a), (s.dopo, cm[j], B, dopo, s.b, s.m["dura"])):
            v = liscia((s.t - t0) / (t1 - t0))
            M = fra(zero(da), zero(a), v)
            if s.nome == "Estrae" and dove is s.dopo:  # fino a `Calma` e' quasi mezzo giro: si va dalla parte in cui l'avambraccio puo' girare
                g = Ro.from_matrix(a[:3, :3] @ da[:3, :3].T).as_rotvec()
                M[:, :3, :3] = Ro.from_rotvec(g * (1 - 2 * np.pi / np.linalg.norm(g)) * v[:, None]).as_matrix() @ da[:3, :3]
            M[:, :3, :3] = Ro.from_rotvec(q[:, 3:]).as_matrix() @ M[:, :3, :3]
            M[:, :3, 3] += q[:, :3] * .2
            H[dove] = M[dove]
        H = C @ H
        S = np.where(s.vuoto[:, None, None], S, H @ inv(w.tiene))
        # mano sinistra
        arriva, lascia = s.m["sinistra"]
        p = np.ones(T)
        if arriva:
            p = np.minimum(p, np.clip((s.t - arriva[0]) / (arriva[1] - arriva[0]), 0, 1))
        if lascia:
            p = np.minimum(p, np.clip((lascia[1] - s.t) / (lascia[1] - lascia[0]), 0, 1))
        meta = lascia[0] - 1 if lascia else s.m["dura"] + 1
        W = np.where((s.t < meta)[:, None, None], C @ inv(ca[0]) @ oa[".L"][0][0], C @ inv(cb[0]) @ ob[".L"][0][0])
        s.p_sin, s.meta = p, meta
        dita = {}
        da_dove = s.dita_libere(T)
        HL = fodero.accosta(p, W, F, w.mano_fodero, w.presa["fodero"], da_dove, dita)
        conti = {}
        v = liscia(s.t / s.m["dura"])[:, None]
        for lato, M, q in ((".R", H, destra), (".L", HL, sinistra)):
            E = [np.einsum("tij,j->ti", C, np.r_[(inv(c0[0]) @ np.r_[o[lato][1][0], 1])[:3], 1])[:, :3] for o, c0 in ((oa, ca), (ob, cb))]
            b = w.braccio(G, L, lato, E[0] * (1 - v) + E[1] * v)
            cl = oa[lato][2][0] * (1 - v) + ob[lato][2][0] * v
            conti[lato] = (b, b.risolvi(M, q[:, 0], cl + q[:, 1:]), M)
        return dict(P=P, L=L, G=G, F=F, S=S, nel_fodero=nel_fodero, conti=conti, dita=dita, Floc=Floc, q=(busto, fod, destra, sinistra, prima, dopo))

    def dita_libere(s, T):
        """la sinistra parte dalle dita della prima posa e torna a quelle dell'ultima"""
        o = {}
        for n in s.w.presa["fodero"]["dita"]:
            capi = [s.pose[c].q["dita_s"][n] if c == "Allerta" else s.w.fermo[n][0] for c in (s.m["da"], s.m["a"])]
            o[n] = np.where((s.t < s.meta)[:, None, None], capi[0], capi[1])
        return o

    def costo(s, x):
        r = s.posa(x)
        G, t, F, S = r["G"], s.t, r["F"], r["S"]
        h = t[1] - t[0]
        C = G[SCHIENA[2]]
        e = []
        d2 = lambda a: np.diff(a, 2, axis=0) / h ** 2
        for lato, (b, q, M) in r["conti"].items():
            a, _ = b.sforzo(q)
            e += [a, np.maximum(np.hypot(q["ulnare"], q["flessione"]) - np.radians(30), 0) * 7, np.maximum(np.hypot(q["ulnare"], q["flessione"]) - np.radians(40), 0) * 25]
            ang = np.stack([q["ulnare"], q["flessione"], np.unwrap(q["giro"]), q["gomito"]], 1)
            e.append(q["corto"] * 1500)
            e += [d2(ang) * 14, d2(M[:, :3, 3]) * (170 if lato == ".R" else 110), d2(q["E"]) * 60]
            e.append(np.maximum(.16 - s.dal_busto(C, (q["E"] + M[:, :3, 3]) / 2), 0) * 30)
            e.append(np.maximum(.16 - s.dal_busto(C, M[:, :3, 3]), 0) * 30)
        # il fodero resta alla cintura, la punta mai davanti, lontano dalla coscia
        q = r["Floc"][:, :3, 3] - r["Floc"][0, :3, 3]
        y = u(r["F"][:, :3, 1])
        e += [np.maximum(np.linalg.norm(q, axis=1) - TIRA, 0) * 250, np.maximum(y[:, 2] + .15, 0) * 20, d2(y) * 20, d2(F[:, :3, 3]) * 90]
        # lama in aria: lontana da corpo, gambe, testa e sinistra, e per la strada voluta
        aria = s.libero
        Q = S[aria][:, None, :3, 3] + S[aria][:, None, :3, 1] * LAMA[None, :, None]
        e.append(np.maximum(.15 - s.dal_busto(C[aria][:, None], Q), 0) * 25)
        for a, b, rag in (("DEF-thigh", "DEF-shin", .12), ("DEF-shin", "DEF-foot", .09)):
            for lato in (".L", ".R"):
                z = np.linspace(0, 1, 6)[None, None, :, None]
                pt = G[a + lato][aria][:, None, None, :3, 3] * (1 - z) + G[b + lato][aria][:, None, None, :3, 3] * z
                e.append(np.maximum(rag - np.linalg.norm(Q[:, :, None] - pt, axis=-1).min(2), 0) * 25)
        testa = G["DEF-head"][aria][:, None, :3, 3] + [0, .08, .02]
        e.append(np.maximum(.20 - np.linalg.norm(Q - testa, axis=-1), 0) * 25)
        sin = r["conti"][".L"][2][aria][:, None, :3, 3]
        e.append(np.maximum(.09 - np.linalg.norm(Q[:, :9] - sin, axis=-1), 0) * 15)
        e.append(np.minimum(Q[:, :, 1] - .22, 0) * 20)
        L = np.einsum("tij,tkj->tki", inv(F[aria]), np.concatenate([Q, np.ones(Q.shape[:2] + (1,))], 2))
        e.append(np.where(L[:, :, 1] > 0, np.maximum(.06 - np.hypot(L[:, :, 0], L[:, :, 2]), 0), 0) * 20)  # mai dentro la bocca di traverso
        # la mano vuota gira al largo di fodero, guardia e manico finche' non e' il momento
        vuota = s.vuoto
        conto = np.clip((np.abs(t[vuota] - (s.b if s.entra else s.a)) - 1) / 4, 0, 1)
        mano = r["conti"][".R"][2][vuota]
        M = np.einsum("tij,kj->tki", mano, s.palmi)[:, :, :3]
        y = np.linspace(-.28, .06, 12)
        asta = F[vuota][:, None, :3, 3] + F[vuota][:, None, :3, 1] * y[None, :, None]
        v = asta[:, None] - M[:, :, None]  # dal palmo a ogni punto del manico
        lungo = np.einsum("tpki,ti->tpk", v, np.einsum("tij,j->ti", mano[:, :3, :3], s.verso))
        lato = np.sqrt(np.maximum((v ** 2).sum(-1) - lungo ** 2, 1e-9))
        # scivola fra il manico e il ventre nella direzione delle dita, e solo alla fine si accosta: al contrario quando lascia
        k = np.abs(t[vuota] - (s.b if s.entra else s.a))
        presa = (r["nel_fodero"] @ s.w.tiene)[vuota]
        via = u(presa[:, :3, 1]) * (.20 * attesa.liscia(k / 8))[:, None] + np.einsum("tij,j->ti", presa[:, :3, :3], s.verso) * (.045 * attesa.liscia(k / 4))[:, None]
        conta = np.clip((11 - k) / 4, 0, 1)[:, None]
        e.append((mano[:, :3, 3] - presa[:, :3, 3] + via) * conta * 22)
        e.append((mano[:, :3, :3] - presa[:, :3, :3]).reshape(len(k), -1) * conta * 1.0)
        # viene dalla parte del corpo: il manico le sta sempre davanti al palmo, mai dietro al dorso
        e.append((np.maximum(.036 - lungo, 0) * np.clip(1.3 - lato / .08, 0, 1) * 25 * conto[:, None, None]).max(-1))
        for i, d in s.lame:
            e.append((u(S[i, :3, 1]) - d) * .9)
        e.append(d2(u(S[:, :3, 1])) * 22)
        e.append(d2(u(S[:, :3, 0])) * 10)
        busto, fod, destra, sinistra, prima, dopo = r["q"]
        e += [busto * 1.0, d2(busto) * 30, d2(s.busto / 30 + busto) * 15, fod[:, :3] * .5, fod[:, 3:] * .5, d2(fod) * 20, d2(destra) * 20, d2(sinistra) * 20, destra[:, 1:] * 1.0, sinistra[:, 1:] * 1.0,
              np.maximum(abs(destra[:, 1:]) - .28, 0) * 15, np.maximum(abs(sinistra[:, 1:]) - .28, 0) * 15, prima * .15, dopo * .15, x * .01]
        e.append(np.maximum(abs(r["P"]["busto"]) - [32, 14, 10], 0) * .25)
        return np.concatenate([np.ravel(a) for a in e]) * h ** .5

    @staticmethod
    def dal_busto(C, Q):
        """distanza dall'asse del busto, schiacciato: .16 e' la pelle del farsetto (Q: punti nel mondo)"""
        if Q.ndim == 2:
            q = np.einsum("tji,tj->ti", C[:, :3, :3], Q - C[:, :3, 3])
        else:
            q = np.einsum("tnji,tkj->tki", C[:, :, :3, :3], Q - C[:, :, :3, 3])
        giu = np.maximum(-.42 - q[..., 1], 0) + np.maximum(q[..., 1] - .15, 0)
        return np.sqrt(q[..., 0] ** 2 + ((q[..., 2] - .025) * 1.25) ** 2 + giu ** 2)

    def cerca(s, x0=None, giri=14):
        s.w.svelto = True
        s.posa(np.zeros(10000))
        prove = [np.zeros(s.quante), np.zeros(s.quante)]
        n = s.Bt.shape[1]
        prove[1][n * 9:n * 13:4] = -.6
        if x0 is not None:  # se sono cambiati i tempi si tengono busto, fodero e braccia, e la strada in aria si rifa'
            prove = [x0 if len(x0) == s.quante else np.r_[x0[:n * 17], np.zeros(s.quante - n * 17)]]
        meglio = min((least_squares(s.costo, x, max_nfev=giri) for x in prove), key=lambda r: r.cost)
        s.x = meglio.x
        s.w.svelto = False
        return meglio.cost


def prova(a):
    cartella, nome, x0 = a
    w = Scena(cartella)
    w.cartella = cartella
    s = Mossa(w, nome)
    c = s.cerca(x0)
    s.tempi(np.arange(0, s.m["dura"] + 1.0))
    return nome, s.x, c


def destra(s, L):
    """le dita della destra: distese mentre arriva al manico, chiuse sul pugno di impugna.py, e poi di nuovo libere"""
    d = (s.t - s.a) if not s.entra else (s.b - s.t)  # fotogrammi dal contatto, + se tiene
    sfuma = fodero.sfuma
    for n, pugno in s.pugno.items():
        fermo, teso = Ro.from_matrix(s.w.fermo[n][0, :3, :3]), Ro.from_matrix(s.w.O.loc[n][:3, :3])
        aperto = fermo * Ro.from_rotvec((fermo.inv() * teso).as_rotvec() * .8) if "thumb" not in n else fermo * Ro.from_rotvec(s.pollice * ("01" in n))
        r = Ro.from_quat(np.repeat(fermo.as_quat()[None], len(d), 0))
        tardi = {"index": 2.0, "ring": -1.0, "pinky": -2.0}.get(n.split("_")[-1].split(".")[0], 0) if "thumb" not in n else 2.5  # si chiudono dal mignolo
        for a, w in ((aperto, sfuma(d, -11, -3)), (pugno, sfuma(d, .5 + tardi * .5, 6 + tardi * .5))):
            r = r * Ro.from_rotvec((r.inv() * a).as_rotvec() * w[:, None])
        L[n] = np.repeat(L[n][:1], len(d), 0)
        L[n][:, :3, :3] = r.as_matrix()


def finisci(s, r):
    """le pose locali di tutte le ossa, e la riga di wren_spada.json"""
    O, L, m = s.w.O, r["L"], s.m
    r["G"].update({"DEF-hand" + lato: H for lato, (_, _, H) in r["conti"].items()})
    polsi.metti(O, r["G"], L, r["conti"])
    L.update(r["dita"])
    destra(s, L)
    q = Ro.from_matrix(r["Floc"][:, :3, :3]).as_quat()
    sec = lambda f: round(f / 60, 4)
    primo, ultimo = (m["presa"], m["esce"])
    return dict(fps=60, dura=sec(m["dura"]), dentro=[sec(primo), sec(ultimo)], fodero=np.round(np.c_[q, r["Floc"][:, :3, 3], np.minimum(s.corsa, CORSA)], 5).tolist(),
                presa=sec(primo), libera=sec(m.get("libera", ultimo)), colpo=sec(m.get("colpo", primo)))


def racconta(s, r):
    for lato, (b, q, M) in r["conti"].items():
        polsi.misura(s.nome + (" destra" if lato == ".R" else " sinistra"), q)
        print("     piega ogni 4:", " ".join("%d:%d" % (t, v) for t, v in zip(s.t[::4], np.degrees(np.hypot(q["ulnare"], q["flessione"]))[::4])))
    d = np.linalg.norm(r["Floc"][:, :3, 3] - r["Floc"][0, :3, 3], axis=1)
    print(f"     bocca del fodero spostata al massimo di {d.max() * 1000:.0f} mm; punta", [u(r["F"][int(k), :3, 1]).round(2).tolist() for k in (s.a, (s.a + s.b) // 2, s.b)])
    print("     busto", [(int(k), r["P"]["busto"][int(k)].round().tolist()) for k in np.linspace(0, s.m["dura"], 8)])
    v = np.linalg.norm(np.diff(r["S"][:, :3, 3], axis=0), axis=1) * 60
    print("     manico m/s ogni 4:", v[::4].round(1).tolist())


def nel_gioco(cartella, file):
    """pose scritte da tools/godot/wren_stance.gd: polsi, scatti, e quanto spada e fodero entrano in pelle e vestiti, fotogramma per fotogramma"""
    import trimesh
    from scipy.spatial import cKDTree
    O = mosse.Ossa(cartella + "/wren_intero.glb")
    j, d = glb.apri(cartella + "/wren_intero.glb")
    pelle = {}
    for n in j["nodes"]:
        if "mesh" not in n or "skin" not in n or any(k in n["name"] for k in ("_l1", "_l2", "Ombra", "capelli", "ciglia", "occhio", "cornea", "bocca", "umido", "car", "sopra")):
            continue
        K = j["skins"][n["skin"]]
        B, nomi = glb.leggi(j, d, K["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1), [j["nodes"][k]["name"] for k in K["joints"]]
        for p in j["meshes"][n["mesh"]]["primitives"]:
            X, N, J, W = (glb.leggi(j, d, p["attributes"][k]) for k in ("POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0"))
            q = slice(None, None, 2 if "mano" in n["name"] else 1)
            pelle[n["name"]] = (np.c_[X, np.ones(len(X))][q], N[q], J[q].astype(int), W[q] / W[q].sum(1, keepdims=True), B, nomi)
    punti = {}
    for n, f in (("sword", "wpn_wren_sword"), ("sheath", "wpn_wren_scabbard")):
        m = trimesh.util.concatenate([trimesh.Trimesh(q["POSITION"], q["i"], process=False) for v in glb.pezzi(f"{cartella}/spada/{f}.glb").values() for q in v["parti"]])
        X = np.array(trimesh.sample.sample_surface(m, 3000, seed=1)[0]) * SCALA
        punti[n] = np.c_[X, np.ones(len(X))]
    cerniera = next(z for z in json.load(open(cartella + "/wren_correttive.json"))["zones"] if z["zone"] == "gomito")["axis"]
    D = json.load(open(file))
    def matrici(k):
        v = np.array([r[k] for r in D])
        return sposta(Ro.from_quat(v[:, 3:]).as_matrix(), v[:, :3])
    G = {k: matrici(k) for k in D[0] if isinstance(D[0][k], list)}
    for lato in (".R", ".L"):
        b = polsi.Braccio(O, G, lato, cerniera)
        # le ossa del gioco sono rigide: si rilegge l'angolo fra avambraccio e mano
        R = Ro.from_matrix(b.riposo.T @ G[b.f][:, :3, :3].transpose(0, 2, 1) @ G[b.h][:, :3, :3])
        q = R.as_quat()
        t = (2 * np.arctan2(q[:, 1], q[:, 3]) + np.pi) % (2 * np.pi) - np.pi
        v = (R * Ro.from_rotvec(np.c_[0 * t, -t, 0 * t])).as_rotvec()
        piega = np.degrees(np.hypot(v[:, 0], v[:, 2]))
        print(f"polso {lato[1]}: massimo {piega.max():.0f} al {piega.argmax()}; ogni 4:", " ".join(f"{k}:{x:.0f}" for k, x in list(enumerate(piega))[::4]))
    for o in ("DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R", "DEF-hand.L", "DEF-forearm.L", "DEF-head", "sword", "sheath"):
        r = np.degrees((Ro.from_matrix(G[o][1:, :3, :3]) * Ro.from_matrix(G[o][:-1, :3, :3]).inv()).as_rotvec())
        a, m = np.linalg.norm(np.diff(r, axis=0), axis=1), np.linalg.norm(np.diff(G[o][:, :3, 3], 2, axis=0), axis=1) * 1000
        print(f"  {o:16s} gira al massimo {np.linalg.norm(r, axis=1).max():4.1f} gradi/fot., cambio {a.max():4.1f} al {a.argmax() + 1}; spostamento, cambio {m.max():4.1f} mm al {m.argmax() + 1}")
    righe, dove = {}, {}
    for k in range(len(D)):
        for nome, (X, N, J, W, B, nomi) in pelle.items():
            M = np.stack([G[o][k] if o in G else np.eye(4) for o in nomi]) @ B
            V = np.einsum("vi,vixy->vxy", W, M[J])
            x, n = np.einsum("vxy,vy->vx", V, X)[:, :3], u(np.einsum("vxy,vy->vx", V[:, :3, :3], N))
            T = cKDTree(x)
            for cosa in ("sword", "sheath"):
                p = (punti[cosa] @ G[cosa][k].T)[:, :3]
                l, i = T.query(p, distance_upper_bound=.03)
                ok = l < .03
                if ok.any():
                    fondo = -((p[ok] - x[i[ok]]) * n[i[ok]]).sum(1) * 1000
                    righe.setdefault((cosa, nome), {})[k] = fondo.max()
                    c = i[ok][fondo.argmax()]
                    dove[cosa, nome, k] = nomi[J[c][W[c].argmax()]]
    for (cosa, nome), v in sorted(righe.items()):
        m = max(v, key=v.get)
        if v[m] > 1:
            print(f"  {cosa:6s} in {nome:22s} al massimo {v[m]:4.1f} mm al {m}; oltre 3 mm:", " ".join(f"{k}:{x:.0f}" for k, x in v.items() if x > 3)[:420])
            if "mano" in nome:
                print("        oltre 6 mm:", " ".join(f"{k}:{dove[cosa, nome, k][4:]}" for k, x in v.items() if x > 6)[:420])


if __name__ == "__main__":
    if sys.argv[2].endswith(".json"):
        nel_gioco(*sys.argv[1:3])
        sys.exit()
    cartella, uscita = sys.argv[1:3]
    nomi = sys.argv[3:] or ["Estrae", "Estrae_Allerta", "Rinfodera"]
    os.environ["OMP_NUM_THREADS"] = "1"
    file = os.path.splitext(os.path.abspath(__file__))[0] + "_curve.npz"  # le curve approvate: si riparte da quelle
    vecchie = dict(np.load(file)) if os.path.exists(file) else {}
    if nomi == ["scrivi"]:  # riscrive i file dalle curve gia' trovate
        nomi = ["Estrae", "Estrae_Allerta", "Rinfodera"]
        fatte = [(n, vecchie[n], 0) for n in nomi]
    else:
        with ProcessPoolExecutor(min(3, len(nomi))) as e:
            fatte = list(e.map(prova, [(cartella, n, vecchie.get(n)) for n in nomi]))
    np.savez(file, **dict(vecchie, **{n: x for n, x, _ in fatte}))
    w = Scena(cartella)
    w.cartella = cartella
    clip, dati = {}, {}
    for n, x, c in fatte:
        s = Mossa(w, n)
        s.tempi(np.arange(0, s.m["dura"] + 1.0))
        print(f"{n}: costo {c:.1f}")
        r = s.posa(x)
        racconta(s, r)
        dati[n] = finisci(s, r)
        clip[n] = s.t / 60, r["L"]
    if len(nomi) == 3:
        attesa.scrivi_glb(w, clip, uscita + "/wren_spada.glb")
        json.dump(dati, open(uscita + "/wren_spada.json", "w"))
