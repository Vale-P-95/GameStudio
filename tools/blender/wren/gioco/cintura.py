"""Cintura, borsa e pendagli nelle pose, e vita dei calzoni.

Le forme correttive della coscia alzavano la borsa fino a metterla in orizzontale gia' con un passo; quelle delle braccia alzate si
portavano dietro la cintura di 4 cm. Qui borsa e pendagli sono rigidi, girano attorno alla cintura del minimo che serve per non entrare
nella coscia, e in vita le braccia non tirano piu'. Lo usa corpo.py; le matrici delle ossa vengono da ossa.gd."""
import json
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ls = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
strato = lambda e: (e["COLOR_0"][:, 0] * 8).round().astype(int)


def pezzo(e):
    k = np.unique((e["POSITION"] * 1e5).round().astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    t = k[e["i"]]
    return connected_components(coo_matrix((np.ones(len(t) * 2), (t[:, [0, 1]].ravel(), t[:, [1, 2]].ravel())), (k.max() + 1,) * 2))[1][k]


def cima(e):
    """per ogni punto la quota piu' alta del suo pezzo: i passanti arrivano in cima alla cintura, il laccetto della borsa no"""
    g = pezzo(e)
    y = np.full(g.max() + 1, -9.0)
    np.maximum.at(y, g, e["POSITION"][:, 1])
    return y[g]


def pelle(e, ossa, posa):
    A = np.stack([np.array(posa["ossa"][n]).reshape(3, 4) for n in ossa])
    return np.einsum("vk,vkij->vij", e["WEIGHTS_0"] / e["WEIGHTS_0"].sum(1)[:, None], A[e["JOINTS_0"].astype(int)])


def posato(e, ossa, posa):
    x, n = e["POSITION"].astype(float), e["NORMAL"].astype(float)
    for k, f in e["forme"].items():
        w = posa["forme"].get(k, 0)
        if w > 0.001:
            x, n = x + w * f["POSITION"], n + w * f["NORMAL"]
    M = pelle(e, ossa, posa)
    return np.einsum("vij,vj->vi", M[:, :, :3], x) + M[:, :, 3], un(np.einsum("vij,vj->vi", M[:, :, :3], n))


def gira(asse, a):
    K = np.array([[0, -asse[2], asse[1]], [asse[2], 0, -asse[0]], [-asse[1], asse[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def normali(x, t):
    f = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]])
    n = np.zeros_like(x)
    for a in range(3):
        np.add.at(n, t[:, a], f)
    return un(n)


def punte(P, posa, nome, inizio, soglia=0.0035, giri=24):
    """dove una forma correttiva lascia una piega a punta (ascella, inguine) la stoffa si distende li' attorno, e solo li'"""
    ossa = P[nome]["ossa"]
    for e in P[nome]["parti"]:
        k = np.unique((np.c_[e["POSITION"], e["NORMAL"] * 0] * 1e5).round().astype(np.int64), axis=0, return_inverse=True)[1].ravel()
        t, n = k[e["i"]], k.max() + 1
        A = coo_matrix((np.ones(len(t) * 6), (t[:, [0, 1, 2, 1, 2, 0]].ravel(), t[:, [1, 2, 0, 0, 1, 2]].ravel())), (n, n)).tocsr()
        A.data[:] = 1
        L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
        primo = np.zeros(n, int)
        primo[k] = np.arange(len(k))
        x0 = e["POSITION"][primo].astype(float)
        curva0 = np.linalg.norm(x0 - L @ x0, axis=1)
        for p in [q for q in posa if q.startswith(inizio)]:
            y0 = posato(e, ossa, posa[p])[0][primo]
            y = y0.copy()
            tocco = np.zeros(n)
            for _ in range(giri):
                c = L @ y - y
                m = ls((np.linalg.norm(c, axis=1) - curva0 - soglia) / 0.004)
                if m.max() < 0.05:
                    break
                for _ in range(3):
                    m = np.maximum(m, 0.85 * (L @ m))
                tocco = np.maximum(tocco, m)
                y += 0.6 * m[:, None] * c
            if not tocco.any():
                continue
            M = pelle(e, ossa, posa[p])
            inv = np.linalg.inv(M[:, :, :3])
            d = np.einsum("vij,vj->vi", inv, (y - y0)[k])
            dn = np.einsum("vji,vj->vi", M[:, :, :3], (normali(y, t) - normali(y0, t))[k])
            print(f"   {nome} {p}: pieghe a punta distese, spostamento massimo {np.linalg.norm(d, axis=1).max() * 1e3:.0f} mm su {int((tocco > 0.05).sum())} punti")
            for lato, g in (("L", 1), ("R", -1)):
                f = e["forme"].get(f"cor_{p}_{lato}")
                if f:
                    q = (e["POSITION"][:, :1] * g > 0) * (tocco[k][:, None] > 0.02)
                    f["POSITION"] = (f["POSITION"] + d * q).astype("f")
                    f["NORMAL"] = (f["NORMAL"] + dn * q).astype("f")


def sistema(P, dati):
    """P: nome -> {parti, ossa}, com'escono da glb.pezzi. Cambia sul posto"""
    posa = json.load(open(dati))
    ossa = P["wren_cintura"]["ossa"]
    punte(P, posa, "wren_giacca", "spalla")
    punte(P, posa, "wren_calzoni", "anca")
    vicini = [e for n in ("wren_cintura", "wren_fibbie") for e in P[n]["parti"]]
    for n in ("wren_cintura", "wren_fibbie", "wren_farsetto", "wren_farsetto_sotto", "wren_calzoni"):
        for e in P[n]["parti"]:
            q = ls((e["POSITION"][:, 1:2] - 1.0) / 0.25)
            for k, f in e["forme"].items():
                if k.startswith("cor_spalla"):
                    for c in f:
                        f[c] = (f[c] * q).astype("f")
    # la vita dei calzoni sale sotto la cintura: da seduto, sotto l'orlo del farsetto, non si vede piu' il vuoto
    far = np.concatenate([e["POSITION"] for e in P["wren_farsetto"]["parti"]]), np.concatenate([e["NORMAL"] for e in P["wren_farsetto"]["parti"]])
    T = cKDTree(far[0])
    for e in P["wren_calzoni"]["parti"]:
        x = e["POSITION"].astype(float)
        m = x[:, 1] > 0.95
        z = x[m] + np.c_[0 * x[m, 0], 0.035 * ls((x[m, 1] - 0.95) / 0.045), 0 * x[m, 0]]
        i = T.query(z)[1]
        fuori = ((z - far[0][i]) * far[1][i]).sum(1)
        x[m] = z - far[1][i] * np.clip(fuori + 0.004, 0, 0.02)[:, None] * ls((z[:, 1:2] - 0.96) / 0.02)
        e["POSITION"] = x.astype("f")
    # passanti e fibbia stanno fermi sulla cintura: seguono il suo cuoio, non la coscia
    e = P["wren_cintura"]["parti"][0]
    c = pezzo(e)
    fascia = c == max(np.unique(c), key=lambda g: np.ptp(e["POSITION"][c == g, 0]))
    vic = [cKDTree(e["POSITION"][fascia]).query(q["POSITION"])[1] for q in vicini]
    for k, f in e["forme"].items():
        if k.startswith("cor_anca"):
            for canale in f:
                b = f[canale][fascia]
                for q, i in zip(vicini, vic):
                    if k in q["forme"]:
                        q["forme"][k][canale][:] = b[i]
    gruppi = {
        "borsa": (".R", 1.012, lambda e: (e["POSITION"][:, 0] < -0.08) & (np.isin(strato(e), (2, 6)) | (cima(e) < 1.015)) & (e["POSITION"][:, 2] > 0.02)),
        "pendagli": (".L", 0.985, lambda e: (e["POSITION"][:, 0] > 0.09) & (e["POSITION"][:, 1] < 0.985)),
    }
    for nome, (lato, perno_y, scelta) in gruppi.items():
        S = [(e, np.where(scelta(e))[0]) for e in vicini]
        S = [(e, m) for e, m in S if len(m)]
        x = np.concatenate([e["POSITION"][m] for e, m in S]).astype(float)
        n = np.concatenate([e["NORMAL"][m] for e, m in S]).astype(float)
        peso = np.zeros(len(ossa))
        for e, m in S:
            np.add.at(peso, e["JOINTS_0"][m].astype(int).ravel(), e["WEIGHTS_0"][m].ravel())
        o4 = np.argsort(-peso)[:4]
        p4 = peso[o4] / peso[o4].sum()
        for e, m in S:
            e["JOINTS_0"][m], e["WEIGHTS_0"][m] = o4, p4
        i = T.query(x)[1]
        fuori = far[1][i].mean(0) * [1, 0, 1]
        fuori = un(fuori)
        asse = np.cross(fuori, [0, 1.0, 0])
        alto = x[:, 1] > perno_y - 0.02
        perno = np.array([*x[alto].mean(0)]) * [1, 0, 1] + [0, perno_y, 0]
        perno -= fuori * ((perno - x[alto]) @ fuori).max()  # sul dorso, contro la cintura
        q = ls((perno_y - x[:, 1]) / 0.015)[:, None]
        riferimento = None
        for p in ["riposo"] + [k for k in posa if k.startswith("anca")]:
            A = np.einsum("k,kij->ij", p4, np.stack([np.array(posa[p]["ossa"][ossa[k]]).reshape(3, 4) for k in o4]))
            muri = [posato(e, ossa, posa[p]) for k in ("wren_calzoni", "wren_farsetto") for e in P[k]["parti"]]
            mx, mn = np.concatenate([a for a, _ in muri]), np.concatenate([b for _, b in muri])
            M = cKDTree(mx)

            def tocca(a, su=0.0):
                y = x + q * ((x - perno) @ gira(asse, a).T + perno - x + su * (fuori + [0, 0.6, 0]))
                z = y @ A[:, :3].T + A[:, 3]
                d, i = M.query(z, k=4)
                s = np.einsum("ijk,ijk->ij", z[:, None] - mx[i], mn[i]).mean(1)
                return y, np.where(d[:, 0] < 0.06, s, 1.0)
            y, s = tocca(0.0)
            if p == "riposo":
                riferimento = np.minimum(s, 0.002)
                continue
            entra = lambda a, su=0.0: -np.percentile((tocca(a, su)[1] - riferimento)[q[:, 0] > 0.9], 4)
            prove = np.radians(np.arange(0, 88, 3))
            dentro = np.array([entra(a) for a in prove])
            scelto, su = prove[np.argmax(dentro < 0.006)] if (dentro < 0.006).any() else prove[dentro.argmin()], 0.0
            while entra(scelto, su) > 0.006 and su < 0.045:  # coscia contro la cintura: si scosta anche in fuori
                su += 0.003
            y, s = tocca(scelto, su)
            R = gira(asse, scelto)
            dn = q * (n @ R.T - n)
            print(f"   {nome} {p}: gira di {np.degrees(scelto):.0f} gradi e si scosta di {su * 1e3:.0f} mm; prima entrava di {dentro[0] * 1e3:.0f} mm, ora {entra(scelto, su) * 1e3:.0f}")
            b = 0
            for e, m in S:
                f = e["forme"][f"cor_{p}{'_' + lato[1]}"]
                f["POSITION"][m], f["NORMAL"][m] = (y - x)[b:b + len(m)], dn[b:b + len(m)]
                b += len(m)
                altra = e["forme"].get(f"cor_{p}_{'L' if lato == '.R' else 'R'}")
                if altra:
                    altra["POSITION"][m] = altra["NORMAL"][m] = 0
