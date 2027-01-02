"""Costruisce a mano le due pose da fermo di Wren con la spada in pugno (D-156) e i passaggi fra loro.

python attesa.py <cartella definitivo> <uscita>      (circa 20 secondi; vuole numpy e scipy)

Scrive wren_attesa.glb e wren_attesa.json: `Calma` (tranquillo, mano sinistra sul fodero) e `Allerta` (ginocchia piegate, sinistra aperta
davanti), due cicli di respiro e peso; `Allerta_Calma`, `Calma_Allerta`, `Fermo_Calma`, `Calma_Fermo`, un solo passo del piede destro.
Il piede sinistro non si sposta mai: nessun piede scivola da una posa all'altra.
Si decide dove stanno bacino, busto, testa, piedi e spada; gomiti e ginocchia si ricavano. La mano destra e' quella della presa approvata
(wren_impugnatura.json), la sinistra sul fodero quella di fodero.py. Stampa gli angoli dei polsi e le distanze da terra."""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fodero, mosse, polsi
from mosse import glb, inv, u

SCALA = 1.0594  # SWORD_SCALE in real_wren.gd
# dove il fodero pende dalla cintura: SHEATH_RING e SHEATH_POINT in real_wren.gd
FODERO_PUNTA = np.array([.12, -.85, -.53])
SCHIENA = ("DEF-spine.001", "DEF-spine.002", "DEF-spine.003")
DITA = ("DEF-f_", "DEF-thumb")
g2r = np.radians

# Posa: bacino (m e gradi: giro a sinistra +, chinato avanti +, piegato a destra +), busto rispetto al bacino, testa rispetto al mondo, piede destro
# (x, z, giro all'esterno), elsa (punto del manico nel pugno), direzione della lama, gomiti indicativi, spalle (gradi, su +).
POSE = {
    "Calma": dict(bacino=(-.040, .982, -.030), gira=(-2, 0, 1), busto=(0, 1, -1.5), testa=(3, 1, 0), destro=(-.228, -.035, 16),
                  elsa=(-.325, .895, .020), lama=(-.24, -.57, .53), gomito=(-.345, 1.14, -.10), gomito_s=(.27, 1.14, -.17)),
    "Allerta": dict(bacino=(-.100, .888, -.105), gira=(-16, 9, 0), busto=(-12, 11, 0), testa=(0, 3, 0), destro=(-.335, -.290, 36),
                    elsa=(-.435, .835, .030), lama=(.36, -.38, .62), gomito=(-.50, 1.07, -.25), gomito_s=(.36, 1.06, -.07),
                    mano=(.275, .945, .175))
}


def giro(a):
    """(giro, chinata, piega) in gradi -> matrici, per fotogramma"""
    return Ro.from_euler("YXZ", np.radians(np.atleast_2d(a))).as_matrix()


def sposta(R, p):
    M = np.repeat(np.eye(4)[None], len(p), 0)
    M[:, :3, :3], M[:, :3, 3] = R, p
    return M


def rigida(M):
    """stessa posizione e direzione, senza scala"""
    M = np.array(M, float)
    M[..., :3, :3] /= np.linalg.norm(M[..., :3, :3], axis=-2, keepdims=True)
    return M


def fra(A, B, w):
    return polsi.fra(A, B, w)


class Wren:
    def __init__(s, cartella):
        s.O = mosse.Ossa(f"{cartella}/wren_intero.glb")
        s.presa = json.load(open(f"{cartella}/wren_impugnatura.json"))
        zone = json.load(open(f"{cartella}/wren_correttive.json"))["zones"]
        s.cerniera = next(z for z in zone if z["zone"] == "gomito")["axis"]
        s.fermo = s.posa(cartella, "wren_mosse", "Fermo", 0)
        s.G0 = {n: m[0] for n, m in s.O.mondo(s.fermo).items()}
        s.torce = {}
        d = s.G0["DEF-toe.R"][:3, 3] - s.G0["DEF-foot.R"][:3, 3]
        s.fuori = np.arctan2(-d[0], d[2])  # quanto il piede destro guarda in fuori da fermo
        # quanto coscia e stinco sono girati su se stessi nella posa da fermo di sempre: si tiene uguale, o la pelle si torce nei passaggi
        _, G = s.tronco(s.ferma())
        for n in [a + l for a in ("DEF-thigh", "DEF-shin") for l in (".L", ".R")]:
            d = Ro.from_matrix(s.G0[n][:3, :3] @ G[n][0, :3, :3].T).as_rotvec()
            s.torce[n] = float(d @ s.G0[n][:3, 1])
        fotogrammi = json.load(open(f"{cartella}/wren_spada.json"))["Rinfodera"]["fodero"]
        s.tesa = 0
        q = lambda v: sposta(Ro.from_quat(v[:4]).as_matrix()[None], np.array([v[4:7]]))[0]
        bacino = s.O.glo["DEF-hips"]
        s.fodero = inv(bacino) @ q(fotogrammi[0])  # nello spazio del bacino, come _sheath_rest
        s.mano_fodero = np.diag([SCALA] * 3 + [1]) @ inv(np.array(s.presa["fodero"]["fodero"]))  # fodero.py
        s.tiene = inv(np.array(s.presa["destra"]["spada"]))

    def posa(s, cartella, file, nome, k):
        j, d = glb.apri(f"{cartella}/{file}.glb")
        _, L = mosse.leggi(j, d, next(a for a in j["animations"] if a["name"] == nome), s.O)
        return {n: m[k:k + 1] for n, m in L.items()}

    def tronco(s, P):
        """bacino, schiena, collo, testa e gambe; ritorna pose locali e globali"""
        T = len(P["bacino"])
        L = {n: np.repeat(m, T, 0) for n, m in s.fermo.items()}
        G = {"Wren": L["Wren"], "root": L["Wren"] @ L["root"]}
        R = giro(P["gira"])
        testa = giro(P["testa"])
        busto = [giro(P["busto"] * k) for k in (.25, .6, 1)]
        gira = {"DEF-hips": R}
        gira.update({n: R @ b for n, b in zip(SCHIENA, busto)})
        meta = Ro.from_matrix(testa @ gira[SCHIENA[2]].transpose(0, 2, 1)).as_rotvec() * .45
        gira["DEF-neck"], gira["DEF-head"] = Ro.from_rotvec(meta).as_matrix() @ gira[SCHIENA[2]], testa
        for n in ("DEF-hips",) + SCHIENA + ("DEF-neck", "DEF-head"):
            p = P["bacino"] if n == "DEF-hips" else (G[s.O.padre[n]] @ L[n])[:, :3, 3]
            G[n] = sposta(gira[n] @ s.G0[n][:3, :3], p)
            L[n] = inv(G[s.O.padre[n]]) @ G[n]
        for lato in (".L", ".R"):
            s.gamba(P, L, G, lato)
        return L, G

    def gamba(s, P, L, G, lato):
        a, b, c = (n + lato for n in ("DEF-thigh", "DEF-shin", "DEF-foot"))
        T = len(P["bacino"])
        fine = np.repeat(s.G0[c][None], T, 0)
        if lato == ".R":
            x, z, apre, alza, punta = P["destro"].T
            gira = s.fuori - np.radians(apre)
            V = Ro.from_euler("YX", np.stack([gira, np.radians(punta)], 1)).as_matrix()
            # il tallone si stacca prima: il piede gira attorno alla punta
            perno = s.G0["DEF-toe.R"][:3, 3] - s.G0[c][:3, 3]
            Y = Ro.from_euler("Y", gira[:, None]).as_matrix()
            fine[:, :3, :3] = V @ s.G0[c][:3, :3]
            fine[:, :3, 3] = np.stack([x, s.G0[c][1, 3] + alza, z], 1) + Y @ perno - V @ perno
        A = (G["DEF-hips"] @ L[a])[:, :3, 3]
        l1, l2 = np.linalg.norm(s.O.loc[b][:3, 3]), np.linalg.norm(s.O.loc[c][:3, 3])
        v = fine[:, :3, 3] - A
        d = np.linalg.norm(v, axis=1)
        s.tesa = max(getattr(s, "tesa", 0), (d / (l1 + l2)).max())
        d, v = np.minimum(d, (l1 + l2) * .998), u(v)
        avanti = fine[:, :3, :3] @ inv(s.G0[c][:3, :3]) @ u((s.G0["DEF-toe" + lato] - s.G0[c])[:3, 3] * [1, 0, 1])
        avanti = avanti * .75 + G["DEF-hips"][:, :3, :3] @ inv(s.G0["DEF-hips"][:3, :3]) @ np.array([0, 0, 1]) * .25
        polo = u(avanti - v * (avanti * v).sum(1, keepdims=True))
        cos = np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
        K = A + (v * cos[:, None] + polo * np.sqrt(1 - cos ** 2)[:, None]) * l1
        fine[:, :3, 3] = A + v * d[:, None]
        # il ginocchio e' una cerniera: la parte davanti di coscia e stinco guarda dove guarda il polo
        lati = u(np.cross(polo, v))
        for n, da, al, rif in ((a, A, K, b), (b, K, fine[:, :3, 3], c)):
            asse0 = u(s.O.glo[rif][:3, 3] - s.O.glo[n][:3, 3])[None]
            Q0 = polsi.quadro(asse0, np.array([[1.0, 0, 0]]))[0]
            torce = Ro.from_rotvec([s.torce.get(n, 0), 0, 0]).as_matrix()
            G[n] = sposta(polsi.quadro(u(al - da), lati) @ torce @ Q0.T @ s.O.glo[n][:3, :3], da)
        G[c] = fine
        L[a], L[b], L[c] = inv(G["DEF-hips"]) @ G[a], inv(G[a]) @ G[b], inv(G[b]) @ G[c]
        G["DEF-toe" + lato] = G[c] @ L["DEF-toe" + lato]

    def spada(s, elsa, lama, a):
        """spada con il pugno in elsa, la punta verso lama, girata di a attorno a se stessa"""
        y = u(np.array(lama, float))
        M = sposta(polsi.quadro(y[None], np.array([[0.0, 0, 1]]) @ np.eye(3))[:, :, [1, 0, 2]] * [1, 1, -1], np.array([elsa]))[0]
        M[:3, :3] = M[:3, :3] @ Ro.from_rotvec([0, a, 0]).as_matrix() * SCALA
        M[:3, 3] += y * .055 * SCALA  # il pugno sta sotto la guardia
        return M

    def braccio(s, G, L, lato, gomito):
        g = dict(G)
        for n in ("DEF-shoulder", "DEF-upper_arm", "DEF-forearm"):
            g[n + lato] = g[s.O.padre[n + lato]] @ L[n + lato]
        b = polsi.Braccio(s.O, g, lato, s.cerniera)
        b.gomito = gomito
        return b

    def scegli(s, G, L, lato, gomito, mano, libero, peso):
        """gomito, spalla e un grado di liberta' della mano (lama o fodero): il polso piu' comodo"""
        b = s.braccio(G, L, lato, np.array([gomito]))

        def f(x):
            r = b.risolvi(mano(x[1:1 + libero])[None], x[:1], x[None, 1 + libero:])
            a, c = b.sforzo(r)
            palmo = (r["giro"] - g2r(30)) * (.5 if lato == ".R" else 0)  # palmo verso il corpo in tutte e due le pose: fra l'una e l'altra la mano non si rivolta
            return np.r_[a[0], c[0] * (.5 if lato == ".R" else 4), x[1 + libero:] * 1.5, peso(x[1:1 + libero]), r["corto"] * 300, palmo]
        prove = [least_squares(f, np.r_[g2r(p), np.full(libero, 0.0) if libero != 1 else q, 0, 0, 0]) for p in (-40, 0, 40) for q in (np.arange(-180, 180, 45) * np.pi / 180 if libero == 1 else [0])]
        x = min(prove, key=lambda r: r.cost).x
        r = b.risolvi(mano(x[1:1 + libero])[None], x[:1], x[None, 1 + libero:])
        return r, mano(x[1:1 + libero]), x[1 + libero:]

    def statica(s, nome):
        """una posa ferma, e i suoi punti d'appoggio nello spazio del busto e del bacino"""
        q = POSE[nome]
        P = {k: np.array([q[k]], float) for k in ("bacino", "gira", "busto", "testa")}
        P["destro"] = np.array([[*q["destro"], 0, 0]], float)
        L, G = s.tronco(P)
        busto, bacino = G[SCHIENA[2]][0], G["DEF-hips"][0]
        o = dict(P)
        r, H, cl = s.scegli(G, L, ".R", q["gomito"], lambda x: s.spada(q["elsa"], q["lama"], x[0]) @ s.tiene, 1, lambda x: [0.0])
        polsi.misura(nome + " destra", r)
        o["destra"], o["gomito"], o["spalla"] = inv(busto) @ H, (inv(busto) @ np.r_[r["E"][0], 1])[:3], cl
        S = H @ inv(s.tiene)
        print(f"    punta a {S[1, 3] + S[1, 1] * .754:.3f} m da terra, in {np.round((S @ [0, .754, 0, 1])[:3], 2)}")
        if "mano" in q:  # aperta davanti: palmo in basso e un po' in dentro
            d = u(np.array([-.12, -.28, .9]))
            m0 = s.O.glo["DEF-hand.L"][:3, :3]
            dita0 = u(s.O.glo["DEF-f_middle.02.L"][:3, 3] - s.O.glo["DEF-hand.L"][:3, 3])
            trasv0 = u(s.O.glo["DEF-f_index.01.L"][:3, 3] - s.O.glo["DEF-f_pinky.01.L"][:3, 3])

            def mano(x):
                lato = Ro.from_rotvec(d * (x[0] * .5 + g2r(18))).apply([-1.0, 0, 0])  # indice verso il centro: palmo in basso
                R = polsi.quadro(d[None], lato[None])[0] @ polsi.quadro(dita0[None], trasv0[None])[0].T
                return sposta((Ro.from_rotvec([x[1] * .5, x[2] * .5, 0]).as_matrix() @ R @ m0)[None], np.array([q["mano"]]))[0]
            libero, peso, telaio = 3, lambda x: x * .6, busto
        else:
            F = bacino @ s.fodero

            def mano(x):
                return F @ s.mano_fodero
            libero, peso, telaio = 0, lambda x: [0.0], bacino
        r, H, cl = s.scegli(G, L, ".L", q["gomito_s"], mano, libero, peso)
        polsi.misura(nome + " sinistra", r)
        o["sinistra"], o["gomito_s"], o["spalla_s"] = inv(bacino) @ H, (inv(busto) @ np.r_[r["E"][0], 1])[:3], cl
        o["sinistra_busto"] = inv(busto) @ H
        o["dita_s"] = {n: s.fermo[n][0].copy() for n in s.fermo if n.startswith(DITA) and n.endswith(".L")}
        if "mano" not in q:
            for n, v in s.presa["fodero"]["dita"].items():
                o["dita_s"][n][:3, :3] = Ro.from_quat(v).as_matrix()
        o["appesa"] = 1.0 if "mano" in q else 0.0  # 1: la sinistra segue il busto, 0: sta sul fodero e segue il bacino
        return o

    def ferma(s):
        """la posa da fermo di sempre, con la spada bassa, solo per i passaggi: le braccia le muovono Estrae e Rinfodera"""
        return dict(bacino=s.G0["DEF-hips"][:3, 3][None], gira=np.zeros((1, 3)), busto=np.zeros((1, 3)), testa=np.zeros((1, 3)),
                    destro=np.array([[*s.G0["DEF-foot.R"][[0, 2], 3], np.degrees(s.fuori), 0, 0]], float))

    def completa(s, P, braccia):
        """P: curve del corpo; braccia: mani (4x4) e gomiti nel mondo, spalle"""
        L, G = s.tronco(P)
        for lato, (H, E, cl) in braccia(G).items():
            b = s.braccio(G, L, lato, E)
            r = b.risolvi(H, np.zeros(len(H)), cl)
            zero = lambda a: np.repeat(a[None], len(H), 0)
            A = r["C"] @ zero(s.O.loc[b.a])
            A[:, :3, :3] = r["U"]
            F = zero(np.eye(4))
            F[:, :3, :3], F[:, :3, 3] = r["F"], (A @ zero(s.O.loc[b.f]))[:, :3, 3]
            M = F @ zero(s.O.loc[b.h])
            M[:, :3, :3] = H[:, :3, :3]
            L[b.c], L[b.a], L[b.f], L[b.h] = inv(G[s.O.padre[b.c]]) @ r["C"], inv(r["C"]) @ A, inv(A) @ F, inv(F) @ M
            s.conti = getattr(s, "conti", {})
            s.conti[lato] = r
        return L


def onda(t, durata, *voci):
    """somma di onde che tornano al punto di partenza: (ampiezza, quante volte nel ciclo, sfasamento)"""
    return sum(a * np.sin(2 * np.pi * (k * t / durata + f)) for a, k, f in voci)


def respiro(t, durata, volte):
    """0 vuoto, 1 pieno: si inspira piu' in fretta di quanto si espira"""
    x = (t / durata * volte) % 1
    return np.where(x < .42, .5 - .5 * np.cos(np.pi * x / .42), .5 + .5 * np.cos(np.pi * (x - .42) / .58))


# Vita da fermo: durata (s), respiri nel ciclo, ampiezze. In allerta respira piu' in fretta e si muove meno in largo, ma piu' spesso.
VITA = {
    "Calma": dict(dura=16.0, respiri=4, alza=.0035, petto=1.1, spalle=1.5, lato=((.011, 1, .05), (.004, 2, .3)), avanti=((.005, 1, .4), (.003, 3, .1)),
                  sguardo=((4.0, 1, .6), (1.8, 3, .2)), mento=((1.0, 2, .1),), lama=(1.2, .1)),
    "Allerta": dict(dura=12.0, respiri=5, alza=.006, petto=1.3, spalle=1.7, lato=((.008, 1, .1), (.005, 3, .45)), avanti=((.008, 2, .3), (.003, 5, .0)),
                    sguardo=((5.5, 1, .2), (2.2, 3, .7)), mento=((.8, 2, .5),), lama=(1.8, .14)),
}


class Posa:
    """una posa che respira: le curve del corpo e delle mani a ogni istante, anche prima dello zero"""
    def __init__(s, w, nome):
        s.w, s.nome, s.q, s.v = w, nome, w.statica(nome), VITA[nome]

    def corpo(s, t):
        q, v, D = s.q, s.v, s.v["dura"]
        r = respiro(t, D, v["respiri"])
        lato = onda(t, D, *v["lato"])
        o = {k: np.repeat(q[k], len(t), 0) for k in ("bacino", "gira", "busto", "testa", "destro")}
        o["bacino"] += np.stack([lato, v["alza"] * (r - .5) - 2.0 * lato ** 2, onda(t, D, *v["avanti"])], 1)
        o["gira"] += np.stack([lato * 90, 0 * t, -lato * 110], 1)  # il peso va su una gamba e il fianco di quella parte sale
        o["busto"] += np.stack([-lato * 60, -v["petto"] * (r - .5), lato * 110], 1)
        o["testa"] += np.stack([onda(t, D, *v["sguardo"]), onda(t, D, *v["mento"]) - .3 * (r - .5), lato * 40], 1)
        return o

    def braccia(s, t, G):
        q, v, D = s.q, s.v, s.v["dura"]
        busto, bacino = G[SCHIENA[2]], G["DEF-hips"]
        ritardo = respiro(t - .12, D, v["respiri"]) - .5
        # il braccio pende dal busto e ne attenua i giri; la punta ondeggia appena, in ritardo sul respiro
        a, _ = v["lama"]
        dondola = Ro.from_rotvec(np.radians(np.stack([a * ritardo + onda(t, D, (a * .5, 2, .15)), onda(t, D, (a * .4, 1, .5)), 0 * t], 1))).as_matrix()
        H = busto @ q["destra"]
        perno = busto @ np.r_[q["gomito"], 1]
        M = np.repeat(np.eye(4)[None], len(t), 0)
        M[:, :3, :3] = dondola
        M[:, :3, 3] = perno[:, :3] - np.einsum("tij,tj->ti", dondola, perno[:, :3])
        H = M @ H
        if q["appesa"]:
            S = busto @ q["sinistra_busto"]
            S[:, 1, 3] += .004 * ritardo + onda(t, D, (.004, 2, .6))
            S[:, :3, :3] = Ro.from_rotvec(np.radians(np.stack([2.0 * ritardo, onda(t, D, (1.5, 1, .8)), 0 * t], 1))).as_matrix() @ S[:, :3, :3]
        else:
            S = bacino @ q["sinistra"]
        su = np.radians(v["spalle"]) * (ritardo + .5)
        spalla = np.stack([0 * t, 0 * t, -su], 1) + q["spalla"]
        spalla_s = np.stack([0 * t, 0 * t, su], 1) + q["spalla_s"]
        return {".R": (H, perno[:, :3], spalla), ".L": (S, (busto @ np.r_[q["gomito_s"], 1])[:, :3], spalla_s)}


def liscia(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


# Passaggi: durata e, in parti di essa, quando si muovono peso, piede destro, busto, braccio destro e testa; mano: quando la
# sinistra e' libera e quando stringe il fodero
PASSAGGI = {
    ("Allerta", "Calma"): dict(dura=1.3, alza=.055, peso=(0, .8), piede=(.2, .68), busto=(.08, .88), destra=(.12, .95), mano=(.1, .95), testa=(0, .7)),
    ("Calma", "Allerta"): dict(dura=.55, alza=.05, peso=(0, .95), piede=(.08, .8), busto=(.05, .95), destra=(.08, 1), mano=(1, 0), testa=(0, .6)),
}
# dalla posa senza spada, mentre le braccia estraggono o rinfoderano: un passo corto
GAMBE = {("Fermo", "Calma"): dict(dura=.7, alza=.03), ("Calma", "Fermo"): dict(dura=.7, alza=.03)}


def passo(da, a, t, c):
    """piede destro: un arco, con il tallone che si stacca per primo e che appoggia per primo"""
    x = np.clip((t / c["dura"] - c["piede"][0]) / (c["piede"][1] - c["piede"][0]), 0, 1)
    w = liscia(x)[:, None]
    o = da + (a - da) * w
    o[:, 3] += c["alza"] * np.sin(np.pi * x) ** 1.5
    o[:, 4] += 200 * c["alza"] * np.sin(np.pi * np.clip(x / .6, 0, 1)) ** 2
    return o


def passaggio(w, A, B, c):
    t = np.arange(round(c["dura"] * 60) + 1) / 60
    s = {k: liscia((t / c["dura"] - v[0]) / (v[1] - v[0])) for k, v in c.items() if isinstance(v, tuple)}
    p = np.clip((t / c["dura"] - c["mano"][0]) / (c["mano"][1] - c["mano"][0]), 0, 1)
    libera, dita = (A if A.q["appesa"] else B), {}
    ta, tb = t, t - c["dura"]  # B arriva all'istante zero del suo ciclo
    a, b = A.corpo(ta), B.corpo(tb)
    P = {k: a[k] + (b[k] - a[k]) * s[q][:, None] for k, q in (("bacino", "peso"), ("gira", "peso"), ("busto", "busto"), ("testa", "testa"))}
    P["destro"] = passo(a["destro"], b["destro"], t, c)
    # il peso passa sul piede sinistro finche' il destro e' in aria
    P["bacino"][:, 0] += .03 * np.sin(np.pi * np.clip((t / c["dura"]) / .9, 0, 1)) ** 2

    def braccia(G):
        x, y = A.braccia(ta, G), B.braccia(tb, G)
        busto = G[SCHIENA[2]]
        o = {}
        v, i = s["destra"], inv(busto)
        o[".R"] = (busto @ fra(i @ x[".R"][0], i @ y[".R"][0], v),) + tuple(x[".R"][n] + (y[".R"][n] - x[".R"][n]) * v[:, None] for n in (1, 2))
        x, y = (x, y) if libera is A else (y, x)
        v = fodero.sfuma(p, 0, .8)
        sue = {n: np.repeat(m[None], len(t), 0) for n, m in libera.q["dita_s"].items()}
        F = G["DEF-hips"] @ w.fodero
        o[".L"] = (fodero.accosta(p, x[".L"][0], F, w.mano_fodero, w.presa["fodero"], sue, dita),) + tuple(x[".L"][n] + (y[".L"][n] - x[".L"][n]) * v[:, None] for n in (1, 2))
        return o
    L = w.completa(P, braccia)
    L.update(dita)
    return t, L


def slancio(t, esce):
    """il bacino accompagna le braccia: estraendo va verso l'elsa e poi si apre scendendo un poco, rinfoderando si apre piano verso il fodero.
    Ritorna giro a sinistra (gradi) e altezza (m); zero ai capi"""
    onda = lambda a, b: np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)) ** 2
    if esce:
        return -5.0 * onda(.05, .7), -.006 * onda(0, .7)
    return 5.0 * onda(.02, .36) - 7.0 * onda(.30, .7), -.012 * onda(.22, .7)


def gambe(w, posa, esce, c):
    """solo bacino e gambe contano: il resto lo copre la mossa della spada"""
    t = np.arange(round(c["dura"] * 60) + 1) / 60
    F = {k: np.repeat(v, len(t), 0) for k, v in w.ferma().items()}
    B = posa.corpo(t if esce else t - c["dura"])
    a, b = (B, F) if esce else (F, B)
    v = liscia(t / c["dura"])[:, None]
    P = {k: a[k] + (b[k] - a[k]) * v for k in a}
    P["destro"] = passo(a["destro"], b["destro"], t, dict(c, piede=(.15, .8)))
    gira, giu = slancio(t, esce)
    P["gira"][:, 0] += gira
    P["bacino"][:, 1] += giu
    P["bacino"][:, 0] += .022 * np.sin(np.pi * np.clip((t / c["dura"]) / .95, 0, 1)) ** 2
    L = w.completa(P, lambda G: posa.braccia(t if esce else t - c["dura"], G))
    for n, m in posa.q["dita_s"].items():
        L[n] = np.repeat(m[None], len(t), 0)
    return t, L


def fodero_libero(w, L):
    """il fodero pende dal fianco: quando la coscia si alza lo scosta, girandolo attorno alla bocca il meno possibile.
    Ritorna giro e posto come in wren_spada.json"""
    def lontano(G, F):
        asse = np.einsum("tij,kj->tki", G["DEF-hips"] @ F, np.array([[0, y, 0, 1] for y in np.linspace(.08, .75, 20)]))[:, :, :3]
        p = [(G["DEF-thigh.L"] * (1 - k) + G["DEF-shin.L"] * k)[:, :3, 3] for k in np.linspace(0, 1, 15)]
        p += [(G["DEF-shin.L"] * (1 - k) + G["DEF-foot.L"] * k)[:, :3, 3] for k in np.linspace(0, 1, 15)]
        return np.linalg.norm(asse[:, :, None] - np.stack(p, 1)[:, None], axis=-1).min()
    gira = lambda x: w.fodero @ sposta(Ro.from_rotvec([x[0], 0, x[1]]).as_matrix()[None], np.zeros((1, 3)))[0]
    G0 = {n: m[None] for n, m in w.G0.items()}
    G = w.O.mondo({n: m[::30] for n, m in L.items()})
    serve = lontano(G0, w.fodero)
    prove = [least_squares(lambda x: np.r_[x, min(lontano(G, gira(x)) - serve, 0) * 200], x0) for x0 in ([.1, .1], [-.1, .1], [.1, -.1], [-.1, -.1])]
    x = min(prove, key=lambda r: r.cost).x
    F = w.O.glo["DEF-hips"] @ gira(x)
    print(f"  fodero scostato di {np.degrees(np.linalg.norm(x)):.0f} gradi: dall'osso della gamba {lontano(G, gira([0, 0])):.3f} -> {lontano(G, gira(x)):.3f} m (da fermo {serve:.3f})")
    return np.round(np.r_[Ro.from_matrix(F[:3, :3]).as_quat(), F[:3, 3]], 5).tolist()


def scrivi_glb(w, clip, file):
    W, N = glb.Scrivi(), w.O
    W.scheletro([(n, N.padre[n] if N.padre[n] != "Wren" else None, N.glo[n]) for n in N.ordine if n != "Wren"])
    W.j["animations"] = []
    for nome, (t, L) in clip.items():
        an = dict(name=nome, channels=[], samplers=[])
        tempo = W.acc(t.astype("f")[:, None], "SCALAR")
        W.j["accessors"][tempo].update(min=[float(t[0])], max=[float(t[-1])])
        for n, m in L.items():
            if n == "Wren" or any(x in n for x in mosse.AIUTI):
                continue
            r = Ro.from_matrix(m[:, :3, :3]).as_quat()
            r *= np.cumprod(np.r_[1, np.where((r[1:] * r[:-1]).sum(1) < 0, -1, 1)])[:, None]
            for via, y, tipo in (("rotation", r, "VEC4"), ("translation", m[:, :3, 3], "VEC3")):
                if via == "translation" and n not in ("root", "DEF-hips"):
                    continue
                an["channels"].append(dict(sampler=len(an["samplers"]), target=dict(node=W.nomi.index(n), path=via)))
                an["samplers"].append(dict(input=tempo, output=W.acc(y.astype("f"), tipo), interpolation="LINEAR"))
        W.j["animations"].append(an)
    del W.j["materials"], W.j["meshes"]
    W.salva(file)


def scrivi(w, clip, uscita):
    N = w.O
    scrivi_glb(w, clip, f"{uscita}/wren_attesa.glb")
    dati = {n: dict(fps=60, dura=round(float(t[-1]), 4)) for n, (t, _) in clip.items()}
    # dove stanno i piedi, sinistro e destro: posizione e direzione nello spazio del modello (stance_steps.gd)
    piedi = lambda G: [np.round(np.r_[G[o][:3, 3], Ro.from_matrix(G[o][:3, :3]).as_quat()], 5).tolist() for o in ("DEF-foot.L", "DEF-foot.R")]
    dati["piedi"] = {n: piedi({o: m[0] for o, m in N.mondo({o: m[:1] for o, m in clip[n][1].items()}).items()}) for n in POSE}
    dati["piedi"]["Fermo"] = piedi(w.G0)
    dati["Allerta"]["fodero"] = fodero_libero(w, clip["Allerta"][1])
    json.dump(dati, open(f"{uscita}/wren_attesa.json", "w"))


def controlla(w, nome, t, L):
    """ginocchia, piedi e spada lungo la mossa"""
    G = w.O.mondo(L)
    S = G["DEF-hand.R"] @ inv(w.tiene)
    lama = np.einsum("tij,kj->tki", S, np.array([[0, y, 0, 1] for y in np.linspace(.1, .754, 14)]))[:, :, :3]
    ossa = np.stack([(G[a + l] * (1 - k) + G[b + l] * k)[:, :3, 3] for l in (".L", ".R") for a, b in (("DEF-thigh", "DEF-shin"), ("DEF-shin", "DEF-foot"), ("DEF-foot", "DEF-toe")) for k in np.linspace(0, 1, 9)], 1)
    vicino = np.linalg.norm(lama[:, :, None] - ossa[:, None], axis=-1).min()
    piede = G["DEF-foot.L"][:, :3, 3]
    print(f"  {nome:15s} {t[-1]:5.2f} s | lama: punta ad almeno {lama[:, :, 1].min():.3f} m da terra, dalle ossa delle gambe {vicino:.3f} m | piede sinistro fermo entro"
          f" {np.ptp(piede, 0).max() * 1000:.1f} mm | giunture, scatto al massimo fra fotogrammi"
          f" {max(np.degrees((Ro.from_matrix(m[1:, :3, :3]) * Ro.from_matrix(m[:-1, :3, :3]).inv()).magnitude()).max() for n, m in L.items() if 'f_' not in n and 'thumb' not in n):.1f} gradi")
    for lato in (".R", ".L"):
        polsi.misura(nome + (" destra" if lato == ".R" else " sinistra"), w.conti[lato])


def main():
    cartella, uscita = sys.argv[1:3]
    os.makedirs(uscita, exist_ok=True)
    w = Wren(cartella)
    pose = {n: Posa(w, n) for n in POSE}
    clip = {}
    for n, p in pose.items():
        t = np.arange(round(p.v["dura"] * 60) + 1) / 60
        L = w.completa(p.corpo(t), lambda G: p.braccia(t, G))
        for d, m in p.q["dita_s"].items():
            L[d] = np.repeat(m[None], len(t), 0)
        clip[n] = t, L
        controlla(w, n, t, L)
    for (a, b), c in PASSAGGI.items():
        clip[f"{a}_{b}"] = passaggio(w, pose[a], pose[b], c)
        controlla(w, f"{a}_{b}", *clip[f"{a}_{b}"])
    for (a, b), c in GAMBE.items():
        clip[f"{a}_{b}"] = gambe(w, pose["Calma"], a == "Calma", c)
        controlla(w, f"{a}_{b}", *clip[f"{a}_{b}"])
    print("  gamba piu' tesa: %.3f della lunghezza" % w.tesa)
    scrivi(w, clip, uscita)


if __name__ == "__main__":
    main()
