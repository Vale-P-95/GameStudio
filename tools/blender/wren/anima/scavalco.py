"""Scavalco di un muretto in corsa, dalle pose approvate: entra dalla corsa, mano e piede sulla pietra, riprende la corsa.

python3 scavalco.py schede/scavalco.json rig.blend uscita.blend [cima in metri] [giri di controllo]

Le pose sono scritte nel mondo del muretto (faccia davanti a y 0, Wren va verso -y). Lo script sposta le parti che poggiano
sulla cima chiesta, monta il movimento, poi misura la mesh fotogramma per fotogramma e corregge finche' stivali e mano
non entrano nella pietra ne' nel terreno. La mossa salvata resta sul posto; `<uscita>_moto.json` da' i metri percorsi.
Accanto a rig.blend serve la corsa nominata nella scheda.
"""

import json
import os
import sys

import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator

import appoggia_cintura
import appoggia_giacca
import cammina as C
import salti as S
import scavalco_pose as V

ROTOLA = {"DEF-spine.001": 0.35, "DEF-spine.002": 0.7, "DEF-spine.003": 1.0, "DEF-neck": 0.6, "DEF-head": 0.2}
MAX_GINOCCHIO = np.array([[139.0], [128.0]])  # sinistro (passa raccolto, come negli atleti) e destro (porta il peso): oltre, il bacino sale


def sulla_cima(x, dz, segue):
    """La stessa posa per un muretto piu' alto o piu' basso di dz."""
    x = json.loads(json.dumps(x))
    sopra = False
    for q in "LR":
        if "poggia_" + q in x:
            x["poggia_" + q][0][2] += dz
            sopra = True
        if x.get("piede_" + q, [0, 0, 0])[2] > 0.5:
            x["piede_" + q][2] += dz
            sopra = True
    quota = 1.0 if sopra else {"1 stacco": segue["stacco"], "passaggio": segue["passaggio"], "discesa": segue["discesa"]}.get(x["nome"], 0.0)
    x["bacino"][2] += dz * quota
    return x


def con_la_corsa(scheda, X):
    """Aggiunge i fotogrammi della corsa prima e dopo. Ritorna le chiavi di prima e di dopo."""
    r, v = scheda["corsa"], scheda["corsa"]["velocita"]
    giro = r["giro"]
    v0 = (X[0]["bacino"][1] - X[1]["bacino"][1]) / (X[1]["t"] - X[0]["t"])
    v1 = (X[-2]["bacino"][1] - X[-1]["bacino"][1]) / (X[-1]["t"] - X[-2]["t"])
    prima, t, y = [], -r["entra_s"], X[0]["bacino"][1] + r["entra_s"] * (v0 + v) / 2
    for k in range(r["prima"]):
        vel = v0 + (v - v0) * min(1.0, (-t) / 0.18)
        f = r["entra"] - k
        prima.append({"da": "corsa", "f": f % giro, "t": t, "y": y})
        passo = v / vel / C.FPS
        t, y = t - passo, y + v / C.FPS
    dopo, t, y, f = [], X[-1]["t"] + r["esce_s"], X[-1]["bacino"][1] - r["esce_s"] * (v1 + 0.3), r["esce"]
    while t < X[-1]["t"] + r["dopo_s"]:
        u = min(1.0, (t - X[-1]["t"]) / 0.45)
        u = u * u * (3 - 2 * u)
        dopo.append({"da": "corsa", "f": f % giro, "t": t, "y": y, "bacino_piu": [0, 0, -0.04 * (1 - u)], "busto_piu": 9.0 * (1 - u)})
        vel = v1 + (v - v1) * u
        t, y, f = t + v / vel / C.FPS, y - v / C.FPS, f + 1
    return prima[::-1], dopo


class Contatti:
    """Quanto stivali e mano entrano nel muretto o nel terreno."""

    def __init__(self, ob, cima, profondo):
        self.ob, self.cima, self.profondo = ob, cima, profondo

    def punti(self, nome, g):
        o = bpy.data.objects[nome]
        m = o.evaluated_get(g).to_mesh()
        v = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", v)
        w = np.array(o.matrix_world)
        return v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]

    def misura(self, n):
        e = {k: np.zeros((n, 2)) for k in ("L", "R", "mano", "braghe")}
        alta = {"mano": np.full(n, np.nan), "R": np.full(n, np.nan)}
        pb = self.ob.pose.bones
        for f in range(n):
            bpy.context.scene.frame_set(f)
            g = bpy.context.evaluated_depsgraph_get()
            v = self.punti("w_stivali", g)
            caviglia = {q: np.array(pb["DEF-foot." + q].head) for q in "LR"}
            mezzo = {q: (caviglia[q] + np.array(pb["DEF-shin." + q].head)) / 2 for q in "LR"}
            d = {q: np.minimum(np.linalg.norm(v - caviglia[q], axis=1), np.linalg.norm(v - mezzo[q], axis=1)) for q in "LR"}
            pezzi = {"L": v[d["L"] < d["R"]], "R": v[d["R"] <= d["L"]], "mano": self.punti("wren_mano_sx", g), "braghe": self.punti("w_braghe", g)}
            for k, p in pezzi.items():
                sopra = (p[:, 1] < 0.02) & (p[:, 1] > -self.profondo - 0.02)
                if k in alta and sopra.any():
                    alta[k][f] = p[sopra, 2].min() - self.cima
                dentro = p[(p[:, 1] < 0) & (p[:, 1] > -self.profondo) & (p[:, 2] < self.cima)]
                if len(dentro):
                    su, dietro, davanti = self.cima - dentro[:, 2].min(), dentro[:, 1].max() + self.profondo, -dentro[:, 1].min()
                    if k in ("mano", "braghe") or su <= min(dietro, davanti):
                        e[k][f, 0] = su
                    else:
                        e[k][f, 1] = -dietro if dietro < davanti else davanti
                if p[:, 2].min() < -0.002:
                    e[k][f, 0] = max(e[k][f, 0], -p[:, 2].min())
        return e, alta


def largo(x, s):
    """Ogni correzione si distende sui fotogrammi vicini, cosi' non si vede uno scatto."""
    i = np.arange(len(x))
    return (np.exp(-0.5 * ((i[:, None] - i[None]) / s) ** 2) * np.maximum(x, 0)[None]).max(1)


def main():
    percorso, rig, uscita = sys.argv[1:4]
    with open(percorso) as f:
        scheda = json.load(f)
    alto, profondo = scheda["muretto"]["alto"], scheda["muretto"]["profondo"]
    cima = float(sys.argv[4]) if len(sys.argv) > 4 else alto
    giri = int(sys.argv[5]) if len(sys.argv) > 5 else 9
    X = [sulla_cima(x, cima - alto, scheda["segue_cima"]) for x in scheda["pose"]]
    prima, dopo = con_la_corsa(scheda, X)
    mossa = os.path.join(os.path.dirname(os.path.abspath(rig)), scheda["mosse"]["corsa"])
    prese = S.leggi_mossa(mossa, [x["f"] for x in prima + dopo], C.forma_scarpone)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, forma = C.Posa(ob), C.forma_scarpone(ob)

    def dalla_corsa(x):
        s = S.aggiusta(prese[x["f"]], x)
        for k in ("bacino", "pianta L", "pianta R"):
            s[k][1] += x["y"]
        return s

    stati = [dalla_corsa(x) for x in prima]
    for x in X:
        V.posa(P, x, forma)
        stati.append(S.stato(P, forma))
    stati += [dalla_corsa(x) for x in dopo]
    inizio = prima[0]["t"]
    chiavi = prima + X + dopo
    tempi = [x["t"] - inizio for x in chiavi]
    scheda = {"nome": scheda["nome"], "chiavi": chiavi, "ritardi": {"head": -0.02}, "morbido": 1.2}
    n = round(tempi[-1] * C.FPS) + 1
    t = np.arange(n) / C.FPS
    i0 = len(prima)
    T = [x["t"] - inizio for x in X]
    mano = [i for i, x in enumerate(X) if "poggia_L" in x]
    piede = [i for i, x in enumerate(X) if x.get("piede_R", [0, 0, 0])[2] > 0.2]
    posata = (t >= T[mano[0]] - 1e-6) & (t <= T[mano[-1]] + 1e-6)
    fermo = (t >= T[piede[0]] - 1e-6) & (t <= T[piede[-1]] + 1e-6)
    spinge = {q: np.zeros((n, 3)) for q in "LR"}
    via = {q: np.zeros((n, 3)) for q in "LR"}
    su_mano, bacino, rotola = np.zeros(n), np.zeros(n), np.zeros(n)
    arrivo = next(i for i, x in enumerate(X) if x["nome"].startswith("6"))

    punta = P.testa["DEF-toe.L"] - np.array(forma["L"]["pianta"], float)

    def ritocca(punto, rot, t):
        # piede a terra fermo nel mondo: l'ultimo passo prima dello stacco e il primo dopo il muretto
        for i, a, b in ((i0, T[0] - 0.05, T[0] + 0.055), (i0 + arrivo, T[arrivo], T[arrivo] + 0.05)):
            y = stati[i]["pianta L"][1] + (np.array(stati[i]["rot"]["DEF-foot.L"]) @ punta)[1]
            w = 1 - np.clip(np.maximum(a - t, t - b) / 0.05, 0, 1)
            w = w * w * (3 - 2 * w)
            leva = np.array([(np.array(r) @ punta)[1] for r in rot["DEF-foot.L"]])  # quando il tallone si alza e' la punta che resta ferma
            punto["pianta L"][:, 1] = punto["pianta L"][:, 1] * (1 - w) + (y - leva) * w
        punto["bacino"][:, 2] += bacino
        for q in "LR":
            punto["pianta " + q] += spinge[q]
        for nome, r in rot.items():
            peso = ROTOLA.get(nome, 1.0 if any(k in nome for k in ("shoulder", "arm", "hand")) else 0.0)
            if peso:
                rot[nome] = np.array([C.giro("Y", float(peso * g)) @ np.array(m) for g, m in zip(rotola, r, strict=True)])

    def lungo(k, voce):
        return np.array([np.interp(t[k], [T[i] for i in mano], [np.ravel(X[i]["poggia_L"][voce])[j] for i in mano]) for j in range(np.size(X[mano[0]]["poggia_L"][voce]))])

    contatti = Contatti(ob, cima, profondo)
    az = None
    for giro in range(giri):
        c, pose, mis = S.anima(P, scheda, stati, tempi, forma, via, ritocca)
        for k in np.flatnonzero(posata):
            P.inizia(np.zeros(3))
            P.d, P.p, P.scosta = dict(pose[k][0]), dict(pose[k][1]), pose[k][2].copy()
            punto = lungo(k, 0) + np.array([0, 0, su_mano[k]])
            V.braccio_poggiato(P, "L", punto, P.d["DEF-spine.003"], lungo(k, 1)[0], lungo(k, 2)[0], lungo(k, 3), lungo(k, 4))
            pose[k] = (dict(P.d), dict(P.p), P.scosta.copy())
        w = np.clip(np.minimum((t - T[mano[0]]) / 0.12 + 1, (T[mano[-1]] - t) / 0.12 + 1), 0, 1)
        w = w * w * (3 - 2 * w)
        c["vivo"]["L"] = [(np.array(a) * (1 - x) + np.array(V.STESA) * x).tolist() for a, x in zip(c["vivo"]["L"], w, strict=True)]
        c["chiude_dita"] = {"L": c["chiude_dita"] * (1 - w), "R": c["chiude_dita"]}
        if az:
            bpy.data.actions.remove(az)
        az = C.scrivi(ob, c, P, pose, scheda["nome"])
        e, alta = contatti.misura(n)
        ginocchia = np.array([np.array(mis["ginocchio " + q]) for q in "LR"])
        stacco = np.where(posata, np.nan_to_num(alta["mano"]), 0)
        print(
            f"giro {giro}: dentro mm",
            {k: round(1000 * float(np.abs(v).max())) for k, v in e.items()},
            "mano alta mm",
            round(1000 * float(stacco.max())),
            "ginocchia",
            ginocchia.max(1).round(),
            "a",
            ginocchia.argmax(1),
            "bacino su mm",
            round(1000 * float(bacino.max())),
            "rollio",
            round(float(rotola.max()), 1),
            flush=True,
        )
        fatto = max(np.abs(v).max() for v in e.values()) < 0.004 and stacco.max() < 0.012 and (ginocchia - MAX_GINOCCHIO).max() < 3
        if fatto or giro == giri - 1:
            break
        rotola += np.minimum(largo(np.maximum(stacco - 0.004, 0), 3.0) * 60, 12 - rotola)
        spinge["L"][:, 2] += largo(e["L"][:, 0], 1.0)
        spinge["R"][:, 2] += np.where(fermo, largo(np.where(fermo, e["R"][:, 0], 0), 0.5), largo(e["R"][:, 0], 2.0))
        for q in "LR":
            spinge[q][:, 1] += largo(e[q][:, 1], 2.0) - largo(-e[q][:, 1], 2.0)
        bacino += largo((ginocchia - MAX_GINOCCHIO).max(0), 1.5) * 0.0025 * (t > T[0]) * (t < T[arrivo])
        bacino += np.minimum(largo(e["braghe"][:, 0], 3.0) * 0.3, 0.01)  # il ginocchio che passa urta lo spigolo: si sale un poco prima
        su_mano += np.where(posata, largo(np.where(posata, 1.5 * e["mano"][:, 0], 0), 0.5), 0)
        libera = largo(np.where(posata, 0, e["mano"][:, 0]), 2.0)
        for k in np.flatnonzero(~posata & (libera > 1e-4)):
            leva = pose[k][1]["DEF-hand.L"] - pose[k][1]["DEF-upper_arm.L"]
            via["L"][k] += np.cross(leva, [0, 0, 1.0]) / (leva @ leva) * libera[k] * 2
    # sul posto: la strada e' quella del bacino, senza tornare mai indietro
    y = np.array([p[2][1] for p in pose])
    nodi = np.unique(np.r_[0:n:6, n - 1])
    strada = -PchipInterpolator(nodi, np.minimum.accumulate(y[nodi]))(np.arange(n))
    ferme = [(d, {o: q + np.array([0, s, 0]) for o, q in p.items()}, b + np.array([0, s, 0])) for (d, p, b), s in zip(pose, strada, strict=True)]
    bpy.data.actions.remove(az)
    az = C.scrivi(ob, c, P, ferme, scheda["nome"])
    S.raccorda(ob, az, stati, tempi, n)
    appoggia_cintura.appoggia(ob, n)
    appoggia_giacca.appoggia(ob, n)
    for k, i in (("stacco", 0), ("mano", mano[0]), ("arrivo", arrivo), ("libero", len(X) - 1)):
        az["fase_" + k] = T[i]
    az["cima"] = cima
    moto = {"fps": C.FPS, "cima": cima, "profondo": profondo, "faccia_davanti": round(float(strada[0]) * -1, 4), "avanti": [round(float(s - strada[0]), 4) for s in strada]}
    moto["fasi"] = {k[5:]: round(az[k], 4) for k in az.keys() if k.startswith("fase_")}  # noqa: SIM118
    with open(os.path.splitext(uscita)[0] + "_moto.json", "w") as f:
        json.dump(moto, f)
    for k, m in mis.items():
        print(k, [round(float(x), 2) for x in (min(m), max(m))], "salto fra fotogrammi", round(float(np.abs(np.diff(m)).max()), 2))
    print("fotogrammi", n, "velocita' minima e massima", (np.diff(strada) * C.FPS).min().round(1), (np.diff(strada) * C.FPS).max().round(1))
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)


if __name__ == "__main__":
    main()
