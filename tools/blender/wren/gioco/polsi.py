"""Rifa' le braccia delle mosse con la spada in pugno, perche' i polsi pieghino come polsi veri con la presa di impugna.py.

python polsi.py <wren_intero.glb> <cartella con le mosse di prima> <wren_impugnatura.json> <uscita>      (circa 1 minuto)

La spada resta dov'era, fotogramma per fotogramma: stessa punta, stessa strada, stessi tempi. Cambiano la mano che la tiene, il gomito, un poco la
spalla e, di pochi gradi, il giro della lama su se stessa. Nel colpo pesante la sinistra tiene il manico sotto la destra.
Il gomito e' una cerniera (asse di wren_correttive.json); il resto del giro lo fanno spalla e avambraccio. Prima si sceglie la strada migliore fra tutte
le posizioni del gomito (programmazione dinamica), poi si rifinisce con curve lisce.
Da lanciare sulle mosse di mosse.py, una volta sola: sulle mosse gia' corrette non serve."""
import json, os, shutil, sys
import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mosse
from mosse import glb, inv, u

r_ = np.radians
# gradi: comodi e da non passare. Ulnare +, flessione +, giro dell'avambraccio (il pollice in alto a gomito piegato vale -32)
COMODI = dict(ulnare=(-12, 22), flessione=(-30, 25), giro=(-95, 30))
DURI = dict(ulnare=(-18, 30), flessione=(-45, 45), giro=(-110, 45))
# mossa: file, fotogrammi in cui la lama taglia (li' gira su se stessa al massimo di 15 gradi), se la sinistra tiene il manico
MOSSE = {"Colpo_Leggero": ("wren_mosse", (9, 24), False), "Colpo_Pesante": ("wren_mosse", (28, 47), True),
         "Estrae": ("wren_spada", None, False), "Rinfodera": ("wren_spada", None, False)}
PRENDE = 15  # fotogrammi in cui la mano passa dalla posa della mossa alla presa


def quadro(d, n):
    n = u(n - d * (n * d).sum(-1, keepdims=True))
    return np.stack([d, n, np.cross(d, n)], -1)


def fuori(x, lim, peso):
    return peso * (np.maximum(x - r_(lim[1]), 0) + np.minimum(x - r_(lim[0]), 0))


class Braccio:
    def __init__(s, O, G, lato, cerniera):
        s.verso = 1 if lato == ".L" else -1
        s.c, s.a, s.f, s.h = (b + lato for b in ("DEF-shoulder", "DEF-upper_arm", "DEF-forearm", "DEF-hand"))
        g, asse = O.glo, u(np.array(cerniera) * ([1, 1, 1] if lato == ".L" else [1, -1, -1]))
        s.l1, s.l2 = (np.linalg.norm(O.loc[n][:3, 3]) for n in (s.f, s.h))
        s.Qu = quadro(u(g[s.f][:3, 3] - g[s.a][:3, 3]), asse).T @ g[s.a][:3, :3]
        s.Qf = quadro(u(g[s.h][:3, 3] - g[s.f][:3, 3]), asse).T @ g[s.f][:3, :3]
        s.riposo = g[s.f][:3, :3].T @ g[s.h][:3, :3]
        s.spalla, s.omero, s.gomito = G[s.c], O.loc[s.a], G[s.f][:, :3, 3]
        s.petto = G["DEF-spine.003"][:, :3, 3]

    def risolvi(s, H, giro, clavicola):
        """H: dove sta la mano; giro del gomito attorno alla linea spalla-polso; clavicola: rotazione in piu' (assi del modello)"""
        C = s.spalla.copy()
        C[:, :3, :3] = Ro.from_rotvec(clavicola).as_matrix() @ C[:, :3, :3]
        A = (C @ s.omero)[:, :3, 3]
        v = H[:, :3, 3] - A
        d, e, tutto = np.linalg.norm(v, axis=1), u(v), s.l1 + s.l2 - .0005
        r = np.minimum(d, tutto)
        x = (s.l1 ** 2 + r ** 2 - s.l2 ** 2) / (2 * r)
        p = s.gomito - A
        p = Ro.from_rotvec(e * giro[:, None]).apply(u(p - e * (p * e).sum(1, keepdims=True)))
        E = A + e * x[:, None] + p * np.sqrt(np.maximum(s.l1 ** 2 - x ** 2, 1e-8))[:, None]
        du, df = u(E - A), u(A + e * r[:, None] - E)
        n = u(np.cross(du, df))
        U, F = quadro(du, n) @ s.Qu, quadro(df, n) @ s.Qf
        R = Ro.from_matrix(s.riposo.T @ F.transpose(0, 2, 1) @ H[:, :3, :3])
        q = R.as_quat()
        t = (2 * np.arctan2(q[:, 1], q[:, 3]) + np.pi) % (2 * np.pi) - np.pi
        w = (R * Ro.from_rotvec(np.c_[0 * t, -t, 0 * t])).as_rotvec()
        return dict(E=E, C=C, U=U, F=F, corto=np.maximum(d - tutto, 0), ulnare=w[:, 0], flessione=s.verso * w[:, 2], giro=s.verso * t,
                    gomito=np.arccos(np.clip((du * df).sum(1), -1, 1)))

    def sforzo(s, r):
        """residui per fotogramma: articolazioni, gomito vicino a dov'era e fuori dal busto"""
        e = [f(r[k], L[k], p) for k in COMODI for f, L, p in ((fuori, COMODI, 3), (fuori, DURI, 14))]
        e.append(fuori(r["gomito"], (12, 140), 6))
        e.append(np.maximum(r["E"][:, 1] - r["C"][:, 1, 3] + .12, 0) * 14)  # il gomito non si alza come un'ala
        X = r["E"] - s.petto
        return np.stack(e + [r["ulnare"] * .25, r["flessione"] * .25, r["corto"] * 200, np.minimum(np.linalg.norm(X[:, [0, 2]], axis=1) - .2, 0) * 20], 1), (r["E"] - s.gomito) * 1.2


def strada(b, mano, T, secondo, prezzo):
    """gomito ogni 12 gradi e secondo grado di liberta' (lama o mano sul manico) ogni 12: la successione che costa meno"""
    stati = np.array([(p, q) for q in secondo for p in r_(np.arange(-180, 180, 12.0))])
    K, E = np.zeros((T, len(stati))), np.zeros((T, len(stati), 3))
    for i, (p, q) in enumerate(stati):
        r = b.risolvi(mano(np.full(T, q)), np.full(T, p), np.zeros((T, 3)))
        a, c = b.sforzo(r)
        K[:, i], E[:, i] = (a ** 2).sum(1) + (c ** 2).sum(1) + (prezzo(np.full(T, q)) ** 2).sum(1), r["E"] - b.gomito
    V, scelte = K[0], []
    salto = ((stati[:, None, 1] - stati[None, :, 1]) * 1.5) ** 2
    for t in range(1, T):
        M = V[None] + ((E[t][:, None] - E[t - 1][None]) ** 2).sum(-1) * 144 + salto
        j = M.argmin(1)
        scelte.append(j)
        V = M[np.arange(len(j)), j] + K[t]
    i = V.argmin()
    o = [i]
    for j in scelte[::-1]:
        i = j[i]
        o.append(i)
    return stati[o[::-1]]


def sistema(b, mano, T, secondo, prezzo, passo=3.5, gioco=.04):
    """curve lisce a partire dalla strada scelta; ritorna le pose e il secondo grado di liberta'"""
    s0 = strada(b, mano, T, secondo, prezzo)
    nodi = np.linspace(0, T - 1, max(round((T - 1) / passo), 3) + 1)
    B = BSpline.design_matrix(np.clip(np.arange(T), 0, T - 1 - 1e-9), np.r_[[nodi[0]] * 3, nodi, [nodi[-1]] * 3], 3).toarray()
    k = B.shape[1]
    x0 = np.linalg.lstsq(B, np.c_[np.unwrap(s0[:, 0]), s0[:, 1], np.zeros((T, 3))], rcond=None)[0]
    liscio = lambda a: np.diff(a, 2, axis=0)

    def f(x):
        v = B @ x.reshape(k, 5)
        r = b.risolvi(mano(v[:, 1]), v[:, 0], v[:, 2:])
        a, c = b.sforzo(r)
        angoli = np.stack([r["ulnare"], r["flessione"], np.unwrap(r["giro"])], 1)
        vecchio = liscio(b.gomito)
        e = [a, c, prezzo(v[:, 1]), (liscio(r["E"]) - vecchio) * 60, liscio(angoli) * 4, liscio(v) * [2, 6, 6, 6, 6], v[:, 2:] * .8, fuori(v[:, 2:], (-14, 14), 6)]
        return np.concatenate([np.ravel(q) for q in e])
    x = least_squares(f, x0.ravel(), max_nfev=40).x
    v = B @ x.reshape(k, 5)
    return b.risolvi(mano(v[:, 1]), v[:, 0], v[:, 2:]), v[:, 1]


def sulla_lama(a):
    M = np.repeat(np.eye(4)[None], len(a), 0)
    M[:, :3, :3] = Ro.from_rotvec(np.c_[0 * a, a, 0 * a]).as_matrix()
    return M


def fra(A, B, w):
    """da A a B, per fotogramma"""
    M = A.copy()
    a, b = Ro.from_matrix(A[:, :3, :3]), Ro.from_matrix(B[:, :3, :3])
    M[:, :3, :3] = (Ro.from_rotvec((b * a.inv()).as_rotvec() * w[:, None]) * a).as_matrix()
    M[:, :3, 3] += (B[:, :3, 3] - A[:, :3, 3]) * w[:, None]
    return M


def misura(nome, r):
    g = lambda k: np.degrees(np.unwrap(r[k]))
    print(f"  {nome:22s} ulnare {g('ulnare').min():4.0f}..{g('ulnare').max():3.0f}  flessione {g('flessione').min():4.0f}..{g('flessione').max():3.0f}  piega del polso al massimo"
          f" {np.degrees(np.hypot(r['ulnare'], r['flessione'])).max():3.0f}  avambraccio {g('giro').min():4.0f}..{g('giro').max():3.0f}  gomito {g('gomito').min():3.0f}..{g('gomito').max():3.0f}"
          f"  corto {r['corto'].max() * 1000:.1f} mm")


LAMA = np.array([[0, y, 0, 1] for y in np.linspace(-.15, .75, 25)] + [[x, .07, 0, 1] for x in (-.07, .07)])
ARIA = .06  # fra la mano libera e la spada (m, dal centro del palmo o delle dita)


def scosta(O, G, S, cerniera):
    """la sinistra, che nel colpo leggero non tiene nulla, passa accanto alla spada invece che attraverso: si sposta il meno possibile"""
    b, H, T = Braccio(O, G, ".L", cerniera), G["DEF-hand.L"], len(S)
    P = np.stack([G[n + ".L"][:, :3, 3] for n in ("DEF-hand", "DEF-f_index.01", "DEF-f_middle.02", "DEF-f_index.03", "DEF-f_pinky.02", "DEF-thumb.03")], 1)
    Q = np.einsum("tij,kj->tki", S, LAMA)[:, :, :3]
    destra = np.stack([G[n + ".R"][:, :3, 3] for n in ("DEF-hand", "DEF-f_middle.01", "DEF-f_middle.02", "DEF-f_pinky.01")], 1)
    Q = np.concatenate([Q, destra, destra[:, :1] * .6 + G["DEF-forearm.R"][:, None, :3, 3] * .4], 1)

    # anche fra un fotogramma e l'altro, altrimenti passa da un lato all'altro in un salto
    fra = lambda a: np.concatenate([a] + [a[:-1] * (1 - k) + a[1:] * k for k in (.25, .5, .75)])
    P, Q = fra(P), fra(Q)

    def f(x):
        x = x.reshape(T, 3)
        d = np.linalg.norm((P + fra(x)[:, None])[:, :, None] - Q[:, None], axis=-1).min((1, 2))
        return np.concatenate([(x * 1.0).ravel(), np.minimum(d - ARIA, 0) * 60, (np.diff(x, 2, axis=0) * 40).ravel(), x[[0, -1]].ravel() * 10])
    versi = np.array([v for v in np.ndindex(3, 3, 3) if v != (1, 1, 1)]) - 1.0
    prove = [least_squares(f, np.tile(v / np.linalg.norm(v), (T, 1)).ravel() * .05, max_nfev=25) for v in versi]
    x = min(prove, key=lambda r: r.cost).x.reshape(T, 3)
    d = np.linalg.norm((P + fra(x)[:, None])[:, :, None] - Q[:, None], axis=-1).min()
    print("    sinistra libera: mai a meno di %.0f mm dalle giunture della destra e dalla spada" % (d * 1000))
    M = H.copy()
    M[:, :3, 3] += x
    print("    sinistra scostata dalla spada al massimo di %.0f mm" % (np.linalg.norm(x, axis=1).max() * 1000))
    return b, b.risolvi(M, np.zeros(T), np.zeros((T, 3))), M


def metti(O, G, L, conti):
    """le braccia trovate, nelle pose locali"""
    zero = lambda a: np.repeat(a[None], len(G["DEF-hand.R"]), 0)
    for lato, (b, r, H) in conti.items():
        A = (r["C"] @ zero(O.loc[b.a]))
        A[:, :3, :3] = r["U"]
        F = zero(np.eye(4))
        F[:, :3, :3], F[:, :3, 3] = r["F"], (A @ zero(O.loc[b.f]))[:, :3, 3]
        M = F @ zero(O.loc[b.h])
        M[:, :3, :3] = H[:, :3, :3]
        L[b.c] = inv(G[O.padre[b.c]]) @ r["C"]
        L[b.a], L[b.f], L[b.h] = inv(r["C"]) @ A, inv(A) @ F, inv(F) @ M


def riscrivi(j, d, q, L, lati=(".R", ".L")):
    """stessi tempi, stessi canali: si riscrivono i numeri al loro posto"""
    for c in q["channels"]:
        n = j["nodes"][c["target"]["node"]]["name"]
        if c["target"]["path"] != "rotation" or not n.endswith(lati) or not n.startswith(("DEF-shoulder", "DEF-upper_arm", "DEF-forearm", "DEF-hand", "DEF-f_", "DEF-thumb")):
            continue
        w = Ro.from_matrix(L[n][:, :3, :3]).as_quat()
        w *= np.cumprod(np.r_[1, np.where((w[1:] * w[:-1]).sum(1) < 0, -1, 1)])[:, None]
        acc = j["accessors"][q["samplers"][c["sampler"]]["output"]]
        assert acc["count"] == len(w) and acc["componentType"] == 5126, n
        o = j["bufferViews"][acc["bufferView"]].get("byteOffset", 0) + acc.get("byteOffset", 0)
        d[o:o + w.size * 4] = w.astype("<f4").tobytes()


def correggi(O, nome, L, presa, spada, cerniera, esce=None):
    """L: pose locali della mossa; le cambia sul posto. esce: fotogramma in cui la lama si vede nella mano invece che nel fodero"""
    _, taglio, due = MOSSE[nome]
    G = O.mondo(L)
    T = len(G["DEF-hand.R"])
    f = np.arange(T)
    S = G["DEF-hand.R"] @ inv(O.glo["DEF-hand.R"]) @ spada
    peso = np.ones(T)
    if taglio is None:  # estrae e rinfodera: la mano va alla presa solo mentre e' chiusa sull'elsa
        q = Ro.from_matrix(L["DEF-f_middle.02.R"][:, :3, :3])
        chiusa = (q * Ro.from_quat(presa["pugno"]["DEF-f_middle.02.R"]).inv()).magnitude() < .2
        dentro = np.where(chiusa)[0]
        lontano = np.maximum(dentro[0] - f, f - dentro[-1])
        peso = 1 - np.clip(lontano / PRENDE, 0, 1)
        peso = peso ** 2 * (3 - 2 * peso)
    attivo = np.zeros(T) if taglio is None else 1 / (1 + np.exp(taglio[0] - f)) / (1 + np.exp((f - taglio[1]) / 1.5))
    zero = lambda a: np.repeat(a[None], T, 0)
    conti = {}
    b = Braccio(O, G, ".R", cerniera)
    misura(nome + " destra, prima", b.risolvi(G[b.h], np.zeros(T), np.zeros((T, 3))))
    tiene = inv(np.array(presa["destra"]["spada"]))
    mano = lambda a: fra(G[b.h], S @ sulla_lama(a) @ tiene, peso)
    mezzo = lambda a: a - np.pi * np.round(a / np.pi)  # due fili uguali: girata di mezzo giro la lama e' la stessa
    prezzo = lambda a: np.stack([a * .08, attivo * fuori(mezzo(a), (-15, 15), 4)], 1)
    if esce is not None:  # estrae e rinfodera: la mano puo' scorrere attorno all'elsa finche' la lama e' nascosta, non quando esce o entra
        attivo = np.exp(-(((f - esce) / 5) ** 2))
        prezzo = lambda a: np.stack([a * .3, attivo * a * 40, fuori(a, (-35, 35), 6)], 1)
    r, lama = sistema(b, mano, T, r_(np.arange(-180, 181, 15.0) if taglio else np.arange(-60, 61, 12.0)), prezzo)
    conti[".R"] = (b, r, mano(lama))
    if nome == "Colpo_Leggero":
        conti[".L"] = scosta(O, G, S, cerniera)
    misura(nome + " destra, dopo", r)
    print("    lama girata su se stessa al massimo di %.0f gradi, mentre taglia o esce dal fodero %.0f" % (np.degrees(abs(lama)).max(), np.degrees(abs((lama + np.pi / 2) % np.pi - np.pi / 2) * (attivo > .5)).max()))
    if due:
        b = Braccio(O, G, ".L", cerniera)
        misura(nome + " sinistra, prima", b.risolvi(G[b.h], np.zeros(T), np.zeros((T, 3))))
        tiene2, S2 = inv(np.array(presa["sinistra"]["spada"])), S @ sulla_lama(lama)
        mano2 = lambda a: S2 @ sulla_lama(a) @ tiene2
        r, _ = sistema(b, mano2, T, r_(np.arange(-24, 25, 12.0)), lambda a: np.stack([a * .5, fuori(a, (-20, 20), 8)], 1))
        conti[".L"] = (b, r, mano2(_))
        misura(nome + " sinistra, dopo", r)
        for o, q in presa["sinistra"]["dita"].items():
            L[o][:, :3, :3] = Ro.from_quat(q).as_matrix()
    metti(O, G, L, conti)
    return conti


def main():
    intero, da, presa, a = sys.argv[1:5]
    O, presa = mosse.Ossa(intero), json.load(open(presa))
    spada = np.array(json.load(open(f"{da}/wren_mosse.json"))["spada"])
    zone = json.load(open(os.path.join(os.path.dirname(intero), "wren_correttive.json")))["zones"]
    cerniera = next(z for z in zone if z["zone"] == "gomito")["axis"]
    fodero = json.load(open(os.path.join(da, "wren_spada.json")))
    os.makedirs(a, exist_ok=True)
    for file in sorted({m[0] for m in MOSSE.values()}):
        j, d = glb.apri(f"{da}/{file}.glb")
        d = bytearray(d)
        for q in j["animations"]:
            if q["name"] not in MOSSE:
                continue
            _, L = mosse.leggi(j, bytes(d), q, O)
            dentro = fodero[q["name"]]["dentro"] if q["name"] in fodero else None
            correggi(O, q["name"], L, presa, spada, cerniera, dentro and 60 * dentro[1 if q["name"] == "Estrae" else 0])
            riscrivi(j, d, q, L)
        t = open(f"{da}/{file}.glb", "rb").read()
        open(f"{a}/{file}.glb", "wb").write(t[:len(t) - len(d)] + bytes(d))
    if os.path.abspath(da) != os.path.abspath(a):
        shutil.copy(f"{da}/wren_mosse.json", a)


if __name__ == "__main__":
    main()
