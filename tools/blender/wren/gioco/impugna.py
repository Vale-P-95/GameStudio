"""Chiude le mani di Wren sulla spada, per contatto, sulla pelle e sulla spada vere del gioco. Riferimento: tavola approvata 8b.

python impugna.py <cartella definitivo> <uscita.json>      (circa 40 s)

Ogni dito parte dalla mano aperta e piega solo come un dito vero: assi presi dalle ossa, limiti umani (BASSO, ALTO). Il pollice piega verso il palmo,
mai di lato, e la sua base gira su se stessa al massimo di 35 gradi. Si cercano insieme il posto della spada nella mano e le dita:
  palmo largo contro il manico, che lo attraversa in diagonale; dita chiuse attorno; polpastrello del pollice sull'indice; la pelle non si tira.
Scrive per le due mani la spada nello spazio dell'osso della mano e le rotazioni locali delle dita; poi i due giri di polso che il gioco aggiunge
alle mosse nate senza questa presa: "abbassata" (fermo, cammino, corsa: la punta guarda dove guardava) e "alta" (passo furtivo)."""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mosse, presa
from presa import glb, DITA

inv = np.linalg.inv
SCALA = 1.0594  # SWORD_SCALE di real_wren.gd e la scala della matrice "spada" di wren_mosse.json
BASSA = [-5.0, 0.0, 37.6]  # gradi attorno agli assi della spada di cui la punta scende in gioco fuori dai colpi
ALTA = .5  # parte del giro che riporta la lama com'era nelle mosse: nel passo furtivo la mano e' al ginocchio
# la spada dei colpi sta di traverso (90 gradi fra lama e mano); da li' parte la ricerca: giri attorno a y, x, z della spada, poi quanto possono cambiare
DIAGONALE, BANDA = np.radians([5, -14, 36]), np.r_[.02, .035, .03, np.radians([12, 5, 5])]
SINISTRA = .131  # la sinistra sta questo tratto piu' in basso sul manico (m)
GIRO_SINISTRA = np.radians(120)  # e sta girata attorno al manico: nel colpo pesante cosi' il polso resta dritto
# assi di piega e di apertura delle dita, uguali per tutte, nel sistema di ogni osso della destra
PIEGA, APRE = np.array([-.63, 0, -.777]), np.array([-.777, 0, .63])
# gradi dal riposo. Pollice: base piega (negativo = verso il palmo), base apre, base gira, nocca piega, nocca di lato, punta; dita: apre, tre pieghe
BASSO = np.radians([-50, -50, -35, 0, -6, -5] + [-10, 20, 30, 10] * 4)
ALTO = np.radians([20, 15, 35, 60, 6, 75] + [12, 95, 110, 70] * 4)
RAGGIO = dict(thumb=.0098, f_index=.0085, f_middle=.0087, f_ring=.0082, f_pinky=.0072)
TRATTO = np.linspace(0, 1, 5)[:, None]


class Pugno:
    def __init__(s, cartella, lato, campo):
        s.lato, s.verso, s.campo = lato, 1 if lato == ".R" else -1, campo
        O = mosse.Ossa(cartella + "/wren_intero.glb")
        m = presa.Mano(cartella + "/wren_intero.glb", "wren_mano_dx" if lato == ".R" else "wren_mano_sx")
        g = inv(O.glo["DEF-hand" + lato])
        s.X0 = m.X @ g.T
        s.ossa = [f"DEF-{d}.0{i}{lato}" for d in DITA for i in (1, 2, 3)]
        P = np.stack([m.P[:, m.ossa.index(o)] for o in s.ossa], 1)
        s.P = np.c_[1 - P.sum(1), P]
        s.loc = {o: O.loc[o] for o in s.ossa}
        s.riposo_inv = np.stack([np.eye(4)] + [inv(g @ O.glo[o]) for o in s.ossa])
        s.mano = np.where(s.X0[:, 1] > -.005)[0]
        s.palmo = (s.P[:, 0] > .6) & (s.X0[:, 1] > .02) & (s.X0[:, 0] * s.verso > 0)
        # lati dei triangoli del pollice e della sua base: quanto si tira la pelle
        E = np.unique(np.sort(np.vstack([m.i.reshape(-1, 3)[:, a] for a in ([0, 1], [1, 2], [2, 0])]), 1), axis=0)
        lungo = np.linalg.norm(s.X0[E[:, 0], :3] - s.X0[E[:, 1], :3], axis=1)
        k = (lungo > 3e-4) & (s.P[:, 1:4].sum(1)[E].max(1) > .15)
        s.lati, s.lungo = E[k], lungo[k]

    def _specchio(s, v):
        return np.asarray(v) * ([1, 1, 1] if s.verso > 0 else [1, -1, -1])

    def dita(s, v):
        """v: 6 gradi di liberta' del pollice, poi 4 per dito (vedi BASSO)"""
        R = lambda a: Ro.from_rotvec(s._specchio(a))
        giri = [R([0, 0, v[1]]) * R([-v[0], 0, 0]) * R([0, v[2], 0]), R([-v[3], 0, v[4]]), R([-v[5], 0, 0])]
        for a, b, c, d in v[6:].reshape(4, 4):
            giri += [R(APRE * a) * R(PIEGA * b), R(PIEGA * c), R(PIEGA * d)]
        return {o: Ro.from_matrix(s.loc[o][:3, :3]) * g for o, g in zip(s.ossa, giri)}

    def catene(s, q):
        o = []
        for i, n in enumerate(s.ossa):
            l = s.loc[n].copy()
            l[:3, :3] = q[n].as_matrix()
            o.append(l if i % 3 == 0 else o[-1] @ l)
        return np.stack(o)

    def pelle(s, M, chi=slice(None)):
        return np.einsum("vk,kij,vj->vi", s.P[chi], np.concatenate([np.eye(4)[None], M]) @ s.riposo_inv, s.X0[chi])[:, :3]

    def spada(s, base, t):
        S = base.copy()
        S[:3, :3] = S[:3, :3] @ Ro.from_euler("yxz", t[3:6]).as_matrix()
        S[:3, 3] += t[:3] * [s.verso, 1, 1]
        return S

    def distanze(s, S, X):
        return s.campo((np.c_[X, np.ones(len(X))] @ inv(S).T)[:, :3]) * SCALA

    def capsule(s, M, d):
        p = M[3 * DITA.index(d):][:3]
        punta = p[2] @ [0 if d == "thumb" else .004 * s.verso, .021, 0, 1]
        n = [p[0][:3, 3], p[1][:3, 3], p[2][:3, 3], punta[:3]]
        return [a + (b - a) * TRATTO for a, b in zip(n, n[1:])]

    def stira(s, M):
        X = s.pelle(M)
        return np.linalg.norm(X[s.lati[:, 0]] - X[s.lati[:, 1]], axis=1) / s.lungo

    def costo(s, x, base, t0, pollice, guardia):
        S, M = s.spada(base, x[:6]), s.catene(s.dita(x[6:]))
        X = s.pelle(M, s.pochi)
        D = s.distanze(S, X)
        entra = np.minimum(D + s.cede, 0) * 260
        e = [entra if pollice else np.where(s.del_pollice, 0, entra)]
        vicini = lambda o, n=8: np.sort(D[s.zone[o + s.lato]])[:n].mean()
        e.append([(np.maximum(np.sort(D[s.palmo[s.pochi]])[:60], -.001).mean() + .0005) * 700])  # palmo largo contro il manico
        e.append([max(vicini(f"DEF-{d}.0{i}") + .0005, 0) * (150, 350, 450)[i - 1] for d in DITA[1:] for i in (1, 2, 3)])
        C = {d: s.capsule(M, d) for d in DITA}
        tra = lambda a, b: np.linalg.norm(a[:, None] - b[None], axis=-1)
        for a, b in zip(DITA[1:], DITA[2:]):  # le dita non si attraversano
            e.append([min(tra(C[a][i], C[b][k])[1:, 1:].min() - (RAGGIO[a] + RAGGIO[b]) * .9, 0) * 400 for i in range(3) for k in range(3)])
        if pollice:
            e.append([min(tra(C["thumb"][i], C[d][k]).min() - (RAGGIO["thumb"] + RAGGIO[d]) * .93, 0) * 500 for d in DITA[1:3] for k in range(3) for i in (1, 2)])
            asse, sotto = S[:3, 1] / SCALA, .6 * C["f_index"][2][1] + .4 * C["f_middle"][2][1]
            fuori = sotto - S[:3, 3]
            fuori -= (fuori @ asse) * asse
            e.append((C["thumb"][2][3] - sotto - fuori / np.linalg.norm(fuori) * (RAGGIO["thumb"] + RAGGIO["f_index"]) * .95) * 150)
            e.append([max(vicini("DEF-thumb.02") - .0005, 0) * 200])
            r = s.stira(M)
            e += [np.maximum(r - 1.3, 0) * 1.2, np.maximum(.55 - r, 0) * .8]
        V = x[12:].reshape(4, 4)
        e += [V[:, 0], (V[:, 3] - .6 * V[:, 2]) * .8, np.diff(V[:, 1]) * 5, np.diff(V[:, 2]) * .8, x[6:12] * [.3, .5, 1.5, .25, 1.5, .25], x[3:6] - t0[3:6]]
        if guardia:
            h = (np.c_[X, np.ones(len(X))] @ inv(S).T)[:, 1] * SCALA
            e.append([(np.sort(h[s.zone[f"DEF-f_index.01{s.lato}"]])[-10:].mean() - .047) * 150])
        else:
            e.append([(np.linalg.inv(base)[1, :3] * SCALA ** 2 @ (S[:3, 3] - base[:3, 3] - t0[:3])) * 150])  # la mano resta al suo posto lungo il manico
        return np.concatenate([np.ravel(a) for a in e])

    def cerca(s, base, t0, guardia, da=None):
        """da: una presa gia' trovata da cui partire"""
        s.pochi = s.mano[::2]
        P = s.P[s.pochi]
        s.cede = .0012 + .0022 * (P[:, 0] > .5) + .0018 * (P[:, 1] > .4)  # di quanto la pelle cede: dita, palmo, base del pollice
        s.del_pollice = P[:, 1:4].sum(1) > .05
        s.zone = {o: np.where(P[:, 1 + i] > .6)[0] for i, o in enumerate(s.ossa)}
        lo, hi = np.r_[t0 - BANDA, BASSO], np.r_[t0 + BANDA, ALTO]
        fra = lambda x, a, b: np.clip(x, a + 1e-5, b - 1e-5)
        opz = dict(bounds=(lo, hi), x_scale=np.r_[[.01] * 3, np.ones(25)])
        intera = lambda x: least_squares(s.costo, fra(x, lo, hi), args=(base, t0, True, guardia), max_nfev=40, **opz)
        if da is not None:
            r = intera(da)
            return r.x, r.cost
        # 1. mano senza pollice
        x = least_squares(s.costo, fra(np.r_[t0, np.radians([15, 0, 0, 25, 0, 20] + [0, 60, 80, 45] * 4)], lo, hi), args=(base, t0, False, guardia), max_nfev=30, **opz).x
        # 2. pollice: molte pose a caso, si rifiniscono le migliori e diverse fra loro
        a, b = lo[6:12], hi[6:12]
        V = a + (b - a) * np.random.default_rng(0).random((1200, 6))
        V[:, 4] = 0
        solo = lambda v: s.costo(np.r_[x[:6], v, x[12:]], base, t0, True, guardia)
        scelte = []
        for i in np.argsort([(solo(v) ** 2).sum() for v in V])[:40]:
            if len(scelte) < 3 and all(np.linalg.norm(V[i] - V[j]) > .35 for j in scelte):
                scelte.append(i)
        giri = sorted((least_squares(solo, fra(V[i], a, b), bounds=(a, b), max_nfev=25) for i in scelte), key=lambda r: r.cost)[:2]
        # 3. tutto insieme
        r = min((intera(np.r_[x[:6], g.x, x[12:]]) for g in giri), key=lambda r: r.cost)
        return r.x, r.cost


def spada_dei_colpi(cartella):
    """la spada nello spazio dell'osso della mano destra, come l'hanno le mosse nate prima di questa presa"""
    O = mosse.Ossa(cartella + "/wren_intero.glb")
    return inv(O.glo["DEF-hand.R"]) @ np.array(json.load(open(cartella + "/wren_mosse.json"))["spada"])


def pugno_dei_colpi(cartella):
    j, d = glb.apri(cartella + "/wren_mosse.glb")
    a = next(a for a in j["animations"] if a["name"] == "Colpo_Leggero")
    o = {}
    for c in a["channels"]:
        n = j["nodes"][c["target"]["node"]]["name"]
        if n.endswith(".R") and n.startswith(("DEF-f_", "DEF-thumb")) and c["target"]["path"] == "rotation":
            o[n] = np.round(glb.leggi(j, d, a["samplers"][c["sampler"]]["output"])[0].astype(float), 6).tolist()
    return o


def main():
    cartella, uscita = sys.argv[1:3]
    campo = presa.Campo(presa.spada(cartella))
    vecchia = spada_dei_colpi(cartella)
    fuori, x = {}, None
    for nome, lato in (("destra", ".R"), ("sinistra", ".L")):
        p = Pugno(cartella, lato, campo)
        base, t0 = vecchia.copy(), np.r_[.001, -.0015, -.029, DIAGONALE]
        if lato == ".L":  # specchio della destra: il manico e' uguale dai due lati del piatto
            base = np.diag([-1.0, 1, 1, 1]) @ base @ np.diag([1.0, 1, -1, 1])
            t0[3:5] *= -1
            x[3:5] *= -1
            t0[3] += GIRO_SINISTRA
            x[3] += GIRO_SINISTRA
            S = p.spada(base, t0)
            base[:3, 3] += S[:3, 1] / SCALA * SINISTRA
        x, costo = p.cerca(base, t0, lato == ".R", x)
        S, M = p.spada(base, x[:6]), p.catene(p.dita(x[6:]))
        D, r, g = p.distanze(S, p.pelle(M, p.mano)) * 1000, p.stira(M), np.degrees(x[6:]).round().astype(int)
        y = S[:3, 1] / SCALA
        print(f"{nome}: costo {costo:.1f}, lama a {np.degrees(np.arccos(y[1])):.0f} gradi dalla mano, {(abs(D) < 1.5).sum()} punti a contatto, {(abs(D[p.palmo[p.mano]]) < 2).sum()} del palmo;"
              f" pelle dentro al massimo {-D.min():.1f} mm, tirata p99 {np.percentile(r, 99):.2f} massimo {r.max():.2f}\n   pollice {g[:6].tolist()} dita {g[6:].reshape(4, 4).tolist()}")
        fuori[nome] = dict(spada=np.round(S, 6).tolist(), dita={n: np.round(v.as_quat(), 6).tolist() for n, v in p.dita(x[6:]).items()})
    R = lambda m: Ro.from_matrix(np.array(m)[:3, :3] / SCALA)
    nuova = R(fuori["destra"]["spada"])
    fuori["abbassata"] = np.round((R(vecchia) * Ro.from_euler("xyz", BASSA, degrees=True) * nuova.inv()).as_quat(), 6).tolist()
    fuori["alta"] = np.round(Ro.from_rotvec((R(vecchia) * nuova.inv()).as_rotvec() * ALTA).as_quat(), 6).tolist()
    for k in ("abbassata", "alta"):
        print(k, "polso", np.degrees(Ro.from_quat(fuori[k]).as_rotvec()).round().astype(int).tolist())
    fuori["pugno"] = pugno_dei_colpi(cartella)
    json.dump(fuori, open(uscita, "w"))


if __name__ == "__main__":
    main()
