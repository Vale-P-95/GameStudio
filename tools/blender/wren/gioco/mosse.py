"""Porta le mosse approvate dallo scheletro di prima a quello del corpo nuovo, che ha spalle, braccia e bacino di misure diverse.

Tronco e testa girano quanto giravano. Piedi e dita arrivano nello stesso punto di prima e con la stessa direzione: caviglie, gomiti e ginocchia
si ricalcolano con la lunghezza vera delle ossa, piegando dalla stessa parte. Cosi' appigli, passi, oggetti presi ed elsa restano dove erano.
Da fermo (DISTESE) le mani non toccano nulla: li' il gomito piega quanto piegava e la mano scende con la spalla.
Le ossa di giacca, borsa e pendenti non ci sono piu'; quelle di torsione le muove LimbHelpers nel gioco.

python mosse.py <wren_intero.glb di prima> <wren_intero.glb nuovo> <cartella con le mosse di prima> <uscita>"""
import json, os, sys
import numpy as np
from scipy.spatial.transform import Rotation as Ro

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo-nuovo"))
import glb

FILE = ("wren_mosse", "wren_spada", "wren_presa", "wren_furtivo")
ARTI = [(a + s, b + s, c + s) for a, b, c in (("DEF-thigh", "DEF-shin", "DEF-foot"), ("DEF-upper_arm", "DEF-forearm", "DEF-hand")) for s in (".L", ".R")]
DISTESE = ("Fermo", "Guarda", "Giacca", "Spalle")  # le mosse da fermo: cominciano e finiscono nella stessa posa
AIUTI = (".tw", "elbow", "knee", "deltoid", "glute")


def locale(n):
    m = np.eye(4)
    m[:3, :3] = Ro.from_quat(n.get("rotation", [0, 0, 0, 1])).as_matrix() * np.array(n.get("scale", [1, 1, 1]))
    m[:3, 3] = n.get("translation", [0, 0, 0])
    return m


class Ossa:
    def __init__(s, file):
        j, _ = glb.apri(file)
        N = j["nodes"]
        padre = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
        s.loc = {n["name"]: locale(n) for n in N if "mesh" not in n}
        s.padre = {N[i]["name"]: N[padre[i]]["name"] if i in padre else None for i in range(len(N)) if "mesh" not in N[i]}
        s.ordine = []

        def metti(n):
            if n not in s.ordine:
                if s.padre[n]:
                    metti(s.padre[n])
                s.ordine.append(n)
        for n in s.loc:
            metti(n)
        s.glo = s.mondo({n: m[None] for n, m in s.loc.items()})
        s.glo = {n: m[0] for n, m in s.glo.items()}

    def mondo(s, loc):
        g = {}
        for n in s.ordine:
            g[n] = g[s.padre[n]] @ loc[n] if s.padre[n] else loc[n]
        return g


def leggi(j, d, a, ossa):
    """le pose di tutte le ossa a 60 al secondo"""
    t = np.unique(np.concatenate([glb.leggi(j, d, a["samplers"][c["sampler"]]["input"])[:, 0] for c in a["channels"]]))
    fine = t[-1]
    t = np.arange(round(fine * 60) + 1) / 60
    P = {n: [np.repeat(m[None, :3, 3], len(t), 0), np.repeat(Ro.from_matrix(m[:3, :3]).as_quat()[None], len(t), 0)] for n, m in ossa.loc.items()}
    for c in a["channels"]:
        s = a["samplers"][c["sampler"]]
        assert s.get("interpolation", "LINEAR") != "CUBICSPLINE"
        x, y = glb.leggi(j, d, s["input"])[:, 0], glb.leggi(j, d, s["output"]).astype(float)
        n, k = j["nodes"][c["target"]["node"]]["name"], c["target"]["path"]
        if k == "scale":
            assert np.abs(y - 1).max() < 0.02, (n, y.min(), y.max())
            continue
        if k == "rotation":
            y *= np.cumprod(np.r_[1, np.where((y[1:] * y[:-1]).sum(1) < 0, -1, 1)])[:, None]
        v = np.stack([np.interp(t, x, y[:, i]) for i in range(y.shape[1])], 1)
        P[n][k == "rotation"] = v / np.linalg.norm(v, axis=1)[:, None] if k == "rotation" else v
    L = {}
    for n, (p, q) in P.items():
        m = np.repeat(np.eye(4)[None], len(t), 0)
        m[:, :3, :3], m[:, :3, 3] = Ro.from_quat(q).as_matrix(), p
        L[n] = m
    return t, L


u = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
inv = np.linalg.inv


def verso(a, b):
    """la rotazione piu' corta da a a b, per ogni fotogramma"""
    c, d = np.cross(a, b), (a * b).sum(1)
    K = np.zeros((len(a), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -c[:, 2], c[:, 1], -c[:, 0]
    K -= K.transpose(0, 2, 1)
    return np.eye(3) + K + K @ K / (1 + d)[:, None, None]


def scarto_dita(V, N, lato):
    """quanto le dita sono spostate rispetto all'osso della mano: stessa mano, polso messo in un altro punto"""
    return N.loc["DEF-f_middle.01" + lato][:3, 3] - V.loc["DEF-f_middle.01" + lato][:3, 3]


def porta(V, N, L, distese=False):
    G = V.mondo(L)
    k = len(next(iter(L.values())))
    O, corto = {}, 0.0
    fatti = {n for a in ARTI for n in a}
    for n in N.ordine:
        p = N.padre[n]
        base = O[p] if p else np.repeat(np.eye(4)[None], k, 0)
        if n in fatti:
            a = next((a for a in ARTI if a[0] == n), None)
            if a is None:
                continue  # gia' fatto con la coscia o con il braccio
            A, B, C = a
            radice = (base @ N.loc[A])[:, :3, 3]
            l1, l2 = np.linalg.norm(N.loc[B][:3, 3]), np.linalg.norm(N.loc[C][:3, 3])
            if "foot" in C:
                fine = G[C] @ inv(V.glo[C]) @ N.glo[C]
            else:
                m = np.eye(4)
                m[:3, 3] = -scarto_dita(V, N, C[-2:])
                fine = G[C] @ m
            if distese and "hand" in C:
                # lungo il fianco si tiene l'angolo del gomito; quando la mano sale a toccare qualcosa torna il punto di prima
                a1, a2 = G[B][:, :3, 3] - G[A][:, :3, 3], G[C][:, :3, 3] - G[B][:, :3, 3]
                coseno = np.clip((u(a1) * u(a2)).sum(1), -1, 1)
                w = np.clip((np.degrees(np.arccos(coseno)) - 30) / 30, 0, 1)
                w = 1 - w * w * (3 - 2 * w)
                disteso = radice + u(a1 + a2) * np.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * coseno)[:, None]
                fine[:, :3, 3] += (disteso - fine[:, :3, 3]) * w[:, None]
            v = fine[:, :3, 3] - radice
            d = np.linalg.norm(v, axis=1)
            massimo = (l1 + l2) * 0.9995
            corto = max(corto, float((d - massimo).max()))
            d = np.clip(d, abs(l1 - l2) * 1.01, massimo)
            v = u(v)
            polo = G[B][:, :3, 3] - G[A][:, :3, 3]
            polo = u(polo - v * (polo * v).sum(1)[:, None])
            cos = np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
            mezzo = radice + (v * cos[:, None] + polo * np.sqrt(1 - cos ** 2)[:, None]) * l1
            fine[:, :3, 3] = radice + v * d[:, None]
            for osso, da, al in ((A, radice, mezzo), (B, mezzo, fine[:, :3, 3])):
                R = G[osso][:, :3, :3] if "foot" not in C else (G[osso] @ inv(V.glo[osso]) @ N.glo[osso])[:, :3, :3]
                m = np.repeat(np.eye(4)[None], k, 0)
                m[:, :3, :3] = verso(R[:, :, 1], u(al - da)) @ R
                m[:, :3, 3] = da
                O[osso] = m
            O[C] = fine
            continue
        m = base @ N.loc[n]
        if n in L and not any(x in n for x in AIUTI):
            if "f_" in n or "thumb" in n:
                m = base @ np.where(np.arange(4)[None, None] < 3, L[n], N.loc[n])  # le dita piegano come prima
            elif n in ("root", "DEF-hips") or p is None:
                m = G[n] @ inv(V.glo[n]) @ N.glo[n]
            else:
                m = m.copy()
                m[:, :3, :3] = (G[n] @ inv(V.glo[n]) @ N.glo[n])[:, :3, :3]
        O[n] = m
    return {n: inv(O[N.padre[n]]) @ O[n] if N.padre[n] else O[n] for n in N.ordine}, corto


def main():
    prima, nuovo, da, a = sys.argv[1:5]
    V, N = Ossa(prima), Ossa(nuovo)
    os.makedirs(a, exist_ok=True)
    for f in FILE:
        j, d = glb.apri(f"{da}/{f}.glb")
        W = glb.Scrivi()
        g = lambda n: N.glo[n]
        W.scheletro([(n, N.padre[n] if N.padre[n] != "Wren" else None, g(n)) for n in N.ordine if n != "Wren"])
        W.j["animations"] = []
        for q in j["animations"]:
            t, L = leggi(j, d, q, V)
            X, corto = porta(V, N, L, q["name"] in DISTESE)
            an = dict(name=q["name"], channels=[], samplers=[])
            tempo = W.acc(t.astype("f")[:, None], "SCALAR")
            W.j["accessors"][tempo].update(min=[float(t[0])], max=[float(t[-1])])
            for n, m in X.items():
                if n == "Wren" or any(x in n for x in AIUTI):
                    continue
                r = Ro.from_matrix(m[:, :3, :3]).as_quat()
                r *= np.cumprod(np.r_[1, np.where((r[1:] * r[:-1]).sum(1) < 0, -1, 1)])[:, None]
                for via, y, tipo in (("rotation", r, "VEC4"), ("translation", m[:, :3, 3], "VEC3")):
                    if via == "translation" and n not in ("root", "DEF-hips"):
                        continue
                    an["channels"].append(dict(sampler=len(an["samplers"]), target=dict(node=W.nomi.index(n), path=via)))
                    an["samplers"].append(dict(input=tempo, output=W.acc(y.astype("f"), tipo), interpolation="LINEAR"))
            W.j["animations"].append(an)
            print(f"{f} {q['name']:15s} {t[-1]:6.2f} s, arto troppo corto di {max(corto, 0) * 1000:.1f} mm")
        del W.j["materials"], W.j["meshes"]
        W.salva(f"{a}/{f}.glb")
    mosse = json.load(open(f"{da}/wren_mosse.json"))
    s = np.eye(4)
    s[:3, 3] = scarto_dita(V, N, ".R")
    mosse["spada"] = np.round(N.glo["DEF-hand.R"] @ s @ inv(V.glo["DEF-hand.R"]) @ np.array(mosse["spada"]), 5).tolist()
    json.dump(mosse, open(f"{a}/wren_mosse.json", "w"))
    presa = json.load(open(f"{da}/wren_presa.json"))
    for lato, q in presa["Manovella"]["prese"].items():
        q["centro"] = np.round(np.array(q["centro"]) + scarto_dita(V, N, "." + lato), 5).tolist()
    json.dump(presa, open(f"{a}/wren_presa.json", "w"))


if __name__ == "__main__":
    main()
