"""Chiude la mano destra di Wren sulla spada, per contatto, sulla pelle e sulla spada vere del gioco. Riferimento: tavola approvata 8b.

python impugna.py <cartella definitivo> <uscita.json>

Parte dalla mano chiusa dei colpi approvati (Colpo_Leggero) e cerca, con meno cambiamenti possibile, dove sta la spada e quanto piega ogni dito
perche' il palmo e le dita tocchino il manico senza entrarci e la mano resti sotto la guardia. Due prese:
  ferma  la lama ha la stessa direzione di oggi rispetto alla mano: colpi, estrazione, passo furtivo
  bassa  la punta scende di BASSA gradi, come fa il gioco da fermo, in cammino e in corsa: POLSO gradi li fa il polso, il resto il pugno
La direzione della lama, il braccio e le mosse non cambiano. Scrive, per ogni presa, la spada nello spazio dell'osso della mano e le rotazioni locali delle dita."""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import presa
from presa import glb, DITA

L = ".R"
MANO = "DEF-hand" + L
BASSA = np.array([-5.0, 0.0, 37.6])  # gradi attorno agli assi della spada: media misurata in gioco da fermo e in cammino
POLSO = 12.0  # di questi, quelli che fa il polso (oggi sta a 6-14, un polso vero arriva a circa 30): il pugno resta piu' chiuso
SCALA = 1.0594  # SWORD_SCALE di real_wren.gd e la scala della matrice "spada" di wren_mosse.json
PELLE = .0015  # quanto la pelle cede sotto il manico
PALMO = .0035  # il palmo e' piu' morbido
# quanto ogni giuntura puo' cambiare rispetto al pugno (gradi): pollice tre giri alla base e due pieghe, dita apertura e tre pieghe
LIMITI = np.radians([[-75, -75, -50, -40, -30, *[-12, -55, -20, -15, -1] * 4], [50, 50, 50, 50, 50, *[12, 12, 20, 15, 1] * 4]])


def riposo(file):
    j, _ = glb.apri(file)
    N = j["nodes"]
    padre = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
    def loc(n):
        m = np.eye(4)
        m[:3, :3] = Ro.from_quat(n.get("rotation", [0, 0, 0, 1])).as_matrix()
        m[:3, 3] = n.get("translation", [0, 0, 0])
        return m
    return {n["name"]: loc(n) for n in N if "mesh" not in n}, {N[i]["name"]: N[p]["name"] for i, p in padre.items()}


def dita_di(file, mossa):
    """rotazioni locali delle dita nel primo fotogramma di una mossa"""
    j, d = glb.apri(file)
    a = next(a for a in j["animations"] if a["name"] == mossa)
    o = {}
    for c in a["channels"]:
        n = j["nodes"][c["target"]["node"]]["name"]
        if n.endswith(L) and n.startswith(("DEF-f_", "DEF-thumb")) and c["target"]["path"] == "rotation":
            o[n] = Ro.from_quat(glb.leggi(j, d, a["samplers"][c["sampler"]]["output"])[0])
    return o


class Presa:
    def __init__(s, cartella):
        s.mano = presa.Mano(cartella + "/wren_intero.glb")
        s.campo = presa.Campo(presa.spada(cartella))
        s.loc, padre = riposo(cartella + "/wren_intero.glb")
        s.pugno, s.aperta = dita_di(cartella + "/wren_mosse.glb", "Colpo_Leggero"), dita_di(cartella + "/wren_mosse.glb", "Fermo")
        g = np.eye(4)
        n, catena = MANO, []
        while n in s.loc:
            catena.append(n)
            n = padre.get(n)
        for n in reversed(catena):
            g = g @ s.loc[n]
        s.spada0 = np.linalg.inv(g) @ np.array(json.load(open(cartella + "/wren_mosse.json"))["spada"])
        # punti della mano nello spazio dell'osso della mano, a riposo; un terzo basta per cercare
        m = s.mano
        s.X0 = m.X @ np.linalg.inv(g).T
        ossa = [f"DEF-{d}.0{i}{L}" for d in DITA for i in (1, 2, 3)]
        s.ossa = ossa
        P = np.stack([m.P[:, m.ossa.index(o)] for o in ossa], 1)
        s.P = np.c_[1 - P.sum(1), P]
        s.riposo_inv = {o: np.linalg.inv(s.catena({}, o)) for o in ossa}
        s.padre = padre
        s.scelti = np.where(s.X0[:, 1] > .0)[0]
        # assi di piega: da mano aperta a pugno, nel sistema dell'osso prima
        s.asse = {}
        for o in ossa:
            v = (s.pugno[o] * s.aperta[o].inv()).as_rotvec()
            s.asse[o] = v / np.linalg.norm(v)
        k = s.X0[:, :3]
        s.zone = {o: np.where((P[:, i] > .6))[0] for i, o in enumerate(ossa)}
        s.palmo = np.where((s.P[:, 0] > .8) & (k[:, 1] > .03))[0]

    def catena(s, q, osso):
        """matrice di un osso delle dita nello spazio della mano"""
        d, i = osso[4:].rsplit(".", 2)[0], int(osso.rsplit(".", 2)[1])
        m = np.eye(4)
        for k in range(1, i + 1):
            n = f"DEF-{d}.0{k}{L}"
            l = s.loc[n].copy()
            if n in q:
                l[:3, :3] = q[n].as_matrix()
            m = m @ l
        return m

    def pelle(s, q, chi):
        M = np.stack([np.eye(4)] + [s.catena(q, o) @ s.riposo_inv[o] for o in s.ossa])
        return np.einsum("vk,kij,vj->vi", s.P[chi], M, s.X0[chi])[:, :3]

    def dita(s, x):
        """x: per ogni dito allarga, piega 1, 2, 3 in piu' rispetto al pugno; il pollice ha tre giri alla base"""
        q = {}
        for k, d in enumerate(DITA):
            v = x[5 * k:5 * k + 5]
            o = [f"DEF-{d}.0{i}{L}" for i in (1, 2, 3)]
            base = Ro.from_rotvec(v[:3]) if d == "thumb" else Ro.from_rotvec([v[0], 0, 0]) * Ro.from_rotvec(s.asse[o[0]] * v[1])
            q[o[0]] = base * s.pugno[o[0]]
            q[o[1]] = Ro.from_rotvec(s.asse[o[1]] * (v[3] if d == "thumb" else v[2])) * s.pugno[o[1]]
            q[o[2]] = Ro.from_rotvec(s.asse[o[2]] * (v[4] if d == "thumb" else v[3])) * s.pugno[o[2]]
        return q

    def spada(s, t, giro):
        m = s.spada0.copy()
        R = m[:3, :3] @ Ro.from_euler("xyz", giro, degrees=True).as_matrix() if np.any(giro) else m[:3, :3]
        m[:3, :3] = R
        m[:3, 3] = s.spada0[:3, 3] + R / SCALA @ t
        return m

    def distanze(s, q, S, chi):
        X = s.pelle(q, chi)
        return s.campo((np.c_[X, np.ones(len(X))] @ np.linalg.inv(S).T)[:, :3]) * SCALA, X

    def capsule(s, q, d):
        p = [s.catena(q, f"DEF-{d}.0{i}{L}") for i in (1, 2, 3)]
        punta = p[2] @ [0, .022, 0, 1]
        return [(p[0][:3, 3], p[1][:3, 3]), (p[1][:3, 3], p[2][:3, 3]), (p[2][:3, 3], punta[:3])]

    def cerca(s, giro, pollice0=None):
        """prima la spada e le quattro dita, poi il pollice sopra a loro"""
        pollice = s.P[:, [1 + s.ossa.index(f"DEF-thumb.0{i}{L}") for i in (1, 2, 3)]].sum(1)
        quattro, uno = s.scelti[pollice[s.scelti] < .05][::2], s.scelti[pollice[s.scelti] > .05]
        r = dict(thumb=.0095, f_index=.0085, f_middle=.0087, f_ring=.0082, f_pinky=.0072)
        T = np.linspace(0, 1, 5)[:, None]
        posto = {v: i for i, v in enumerate(quattro)}
        zone = {o: np.array([posto[v] for v in z if v in posto]) for o, z in s.zone.items() if "thumb" not in o}
        palmo = np.array([posto[v] for v in s.palmo if v in posto])
        cede = np.full(len(quattro), PELLE)
        cede[palmo] = PALMO
        punti = lambda q, d: [a + (b - a) * T for a, b in s.capsule(q, d)]

        def res4(x):
            t, v = x[:3], np.r_[np.zeros(5), x[3:]]
            q = s.dita(v)
            D, _ = s.distanze(q, s.spada(t, giro), quattro)
            e = [np.minimum(D + cede, 0) * 250, [(np.sort(D[palmo])[:12].mean() + .001) * 300]]
            for d in DITA[1:]:
                for i in (1, 2, 3):
                    e.append([max(np.sort(D[zone[f"DEF-{d}.0{i}{L}"]])[:8].mean() + .0005, 0) * (40, 350, 500)[i - 1]])
            C = {d: punti(q, d) for d in DITA[1:]}
            for a, b in zip(DITA[1:], DITA[2:]):                       # le dita non si attraversano
                for i in (1, 2):
                    for k in (1, 2):
                        e.append([min(np.linalg.norm(C[a][i][:, None] - C[b][k][None], axis=-1).min() - (r[a] + r[b]) * .9, 0) * 400])
            e.append(v[5:] * np.tile([1.5, .5, .5, .5, .01], 4))
            for k in range(1, 5):                                      # la punta del dito segue la falange prima
                e.append([(v[5 * k + 3] - .6 * v[5 * k + 2]) * .8])
            e.append((t - [0, .015, 0]) * [20, 60, 20])                # la mano resta appena sotto la guardia
            return np.concatenate([np.ravel(a) for a in e])

        alto, basso = np.r_[[.012, .030, .012], LIMITI[1][5:]], np.r_[[-.012, .016 if np.any(giro) else .021, -.012], LIMITI[0][5:]]
        scala = np.radians(np.r_[[0] * 3, *([0, -a, 5, 5, 0] for a in (40, 20, 5, 0))])  # il manico va di traverso: l'indice si apre piu' del mignolo
        if not np.any(giro):  # nel colpo pesante anche la sinistra tiene il manico: la spada scorre solo lungo la lama
            alto[[0, 2]], basso[[0, 2]] = .002, -.002
        parti = [np.r_[0, .022, 0, np.zeros(20)] + k * scala for k in ((0, 1) if np.any(giro) else (0,))]
        b4 = min((least_squares(res4, np.clip(p, basso + 1e-4, alto - 1e-4), bounds=(basso, alto), x_scale=np.r_[[.01] * 3, np.ones(20)], max_nfev=50) for p in parti), key=lambda b: b.cost)
        t, v4 = b4.x[:3], b4.x[3:]
        S = s.spada(t, giro)
        q4 = s.dita(np.r_[np.zeros(5), v4])
        C = {d: punti(q4, d) for d in DITA[1:3]}
        lungo = np.linalg.inv(S)[1, :3] * SCALA
        # si chiude di traverso: il polpastrello posa sull'ultima falange di indice e medio, dal lato del palmo (tavola 8b)
        sotto = .65 * C["f_index"][2][1] + .35 * C["f_middle"][2][1]
        asse, centro = S[:3, 1] / SCALA, S[:3, 3]
        fuori = sotto - centro - ((sotto - centro) @ asse) * asse
        posa = sotto + fuori / np.linalg.norm(fuori) * (r["thumb"] + r["f_index"]) * .92

        def res1(v):
            q = s.dita(np.r_[v, v4])
            D, _ = s.distanze(q, S, uno)
            P = punti(q, "thumb")
            e = [np.minimum(D + PELLE, 0) * 700]
            g = [np.linalg.norm(P[i][:, None] - C[d][k][None], axis=-1) - (r["thumb"] + r[d]) * .92 for d in C for k in (0, 1, 2) for i in (1, 2)]
            e.append([min(a.min(), 0) * 400 for a in g])
            e.append((P[2][3] - posa) * 200)
            e.append(v * [1.5, 1.5, 2.5, 1, 1])
            return np.concatenate([np.ravel(a) for a in e])

        giri = [np.zeros(3), *(np.eye(3)[i] * a for i in range(3) for a in (-.8, .8))]
        if pollice0 is not None:
            giri.append(pollice0[:3])
        b1 = min((least_squares(res1, np.r_[g, .3, .3], bounds=(LIMITI[0][:5], LIMITI[1][:5]), max_nfev=40) for g in giri), key=lambda b: b.cost)
        print(f"  costo dita {b4.cost:.2f} pollice {b1.cost:.2f}")
        return np.r_[t, b1.x, v4], b4.cost + b1.cost


def main():
    cartella, uscita = sys.argv[1:3]
    s = Presa(cartella)
    fuori, pollice = {}, None
    for nome, giro in (("bassa", BASSA - [0, 0, POLSO]), ("ferma", np.zeros(3))):
        x, costo = s.cerca(giro, pollice)
        pollice = x[3:8]
        S, q = s.spada(x[:3], giro), s.dita(x[3:])
        D, X = s.distanze(q, S, s.scelti)
        alto = (np.c_[X, np.ones(len(X))] @ np.linalg.inv(S).T)[:, 1] > presa.GUARDIA
        print(f"{nome}: costo {costo:.3f}, spada spostata di {np.round(x[:3] * 1000, 1)} mm, a contatto {(abs(D[~alto]) < .0015).sum()}, dentro manico {D[~alto].min() * 1000:.1f}"
              f" guardia {D[alto].min() * 1000 if alto.any() else 0:.1f} mm, oltre 2 mm {(D < -.002).sum()}")
        for k, d in enumerate(DITA):
            print("  ", d, np.degrees(x[3 + 5 * k:8 + 5 * k]).round().astype(int).tolist(), "punta", round(float(np.percentile(s.distanze(q, S, s.zone[f'DEF-{d}.03{L}'])[0], 10)) * 1000, 1), "mm")
        fuori[nome] = dict(spada=np.round(S, 6).tolist(), dita={n: np.round(v.as_quat(), 6).tolist() for n, v in q.items()})
    piatto = s.spada0[:3, 2] / SCALA  # il polso gira attorno al piatto della lama
    fuori["polso"] = np.round(Ro.from_rotvec(piatto * np.radians(POLSO)).as_quat(), 6).tolist()
    fuori["pugno"] = {n: np.round(v.as_quat(), 6).tolist() for n, v in s.pugno.items()}
    json.dump(fuori, open(uscita, "w"))


if __name__ == "__main__":
    main()
