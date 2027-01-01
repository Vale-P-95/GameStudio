"""Dietro l'orecchio: python3 79_dietro_orecchio.py wren_intero.glb cartella_texture uscita.glb uscita_texture

La pelle dietro l'orecchio portava dipinto un secondo orecchio (contorno, macchie rosse e peli chiari della base), e li' non c'erano capelli:
si vedeva una chiazza rossa con un bordo netto. Qui la zona prende colore e rilievo dalla pelle attorno, con la grana del collo, e la mappa
della luce che passa torna a zero. Poi ciocche corte, copiate da quelle subito dietro, chiudono lo spazio fino all'orecchio, anche nei LOD.
"""

import importlib
import os
import sys

import cv2
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CENTRO, RAGGI = np.array((1.667, -0.0335)), np.array((0.041, 0.0300))  # quota e profondita' (metri), ellisse vista di fianco
BORDO_ORECCHIO = -0.0165  # da qui in avanti e' il padiglione
GRANA_DA = np.array((-0.062, -0.002))  # la grana viene dal collo, sotto la zona
CIOCCHE = {"": 64, "_l1": 64, "_l2": 26}


def sfuma(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def texel(pos, uv, facce, lato):
    """Indice (riga, colonna) e posizione nello spazio dei texel coperti dalle facce."""
    righe, punti = [], []
    for f in facce:
        t = uv[f] * lato - 0.5
        a, b = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 2
        if (b - a).max() > lato / 20:  # triangoli a cavallo di due pezzi di mappa
            continue
        x, y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1]))
        m = np.c_[t[1] - t[0], t[2] - t[0]]
        if abs(np.linalg.det(m)) < 1e-9:
            continue
        w = np.linalg.solve(m, np.c_[x.ravel() - t[0, 0], y.ravel() - t[0, 1]].T).T
        ok = (w > -0.15).all(1) & (w.sum(1) < 1.15)
        righe.append(np.c_[y.ravel()[ok] % lato, x.ravel()[ok] % lato])
        punti.append(pos[f[0]] + w[ok] @ np.array((pos[f[1]] - pos[f[0]], pos[f[2]] - pos[f[0]])))
    righe, punti = np.vstack(righe), np.vstack(punti)
    _, unici = np.unique(righe[:, 0] * lato + righe[:, 1], return_index=True)
    return righe[unici], punti[unici]


def zona(p):
    q = np.hypot(*((p[:, 1:] - CENTRO) / RAGGI).T)
    # il padiglione sporge dal cranio: si riconosce perche' di fianco, nello stesso posto, c'e' pelle piu' interna
    x, yz = abs(p[:, 0]), np.floor(p[:, 1:] / 0.002).astype(int)
    yz -= yz.min(0) - 2
    cranio = np.full(yz.max(0) + 3, np.inf)
    np.minimum.at(cranio, tuple(yz.T), x)
    cranio = cranio.astype(np.float32)
    # nella conca dell'orecchio il cranio non c'e': li' vale quello a 8 mm, con il margine della sua curva
    cranio = np.minimum(cv2.erode(cranio, np.ones((3, 3))), cv2.erode(cranio, np.ones((9, 9))) + 0.003)
    sporge = x - cranio[tuple(yz.T)]
    return (1 - sfuma(0.72, 1.0, q)) * (1 - sfuma(0.006, 0.009, sporge)) * (1 - sfuma(-0.009, -0.004, p[:, 2])), q


def ridipingi(colore, normale, mappe, pos, uv, facce):
    for s in (-1, 1):
        c = pos[facce].mean(1)
        vicine = (c[:, 0] * s > 0.03) & (c[:, 1] > 1.55) & (c[:, 1] < 1.74) & (c[:, 2] > -0.10) & (c[:, 2] < 0.02)
        for img in (colore, normale):
            rc, p = texel(pos, uv, facce[vicine], img.shape[0])
            v = img[rc[:, 0], rc[:, 1]].astype(np.float64)
            w, q = zona(p)
            dentro = np.flatnonzero(w > 0)
            anello = np.flatnonzero((q > 1.0) & (q < 1.35) & (p[:, 2] < BORDO_ORECCHIO - 0.004))
            # sopra l'orecchio la base ha peli chiari e macchie: la fonte sta sotto e dietro
            anello = anello[(p[anello, 1] < CENTRO[0] + 0.012) | (p[anello, 2] < CENTRO[1] - 0.012)]
            rng = np.random.default_rng(3)
            anello = rng.choice(anello, min(len(anello), 6000), replace=False)
            griglia = rng.choice(dentro, min(len(dentro), 1500), replace=False)
            d2 = ((p[griglia, None] - p[None, anello]) ** 2).sum(2)
            k = 1 / (d2 + 0.004**2) ** 1.6
            base = (k @ v[anello]) / k.sum(1)[:, None]
            d, i = cKDTree(p[griglia]).query(p[dentro], 8)
            k = np.exp(-((d / 0.003) ** 2)) + 1e-9
            base = (base[i] * k[..., None]).sum(1) / k.sum(1)[:, None]
            # grana: scarto dalla media locale nella pelle del collo
            largo = cv2.blur(cv2.blur(img, (41, 41)), (41, 41)).astype(np.float32)
            scarto = (v - largo[rc[:, 0], rc[:, 1]]).clip(-14, 14)
            collo = np.flatnonzero((p[:, 2] < 0.0) & (p[:, 1] < 1.66))
            _, da = cKDTree(p[collo, 1:]).query(p[dentro, 1:] + GRANA_DA, workers=-1)  # di fianco: in 3D il punto cade dentro la testa
            da = collo[da]
            nuovo = base + scarto[da] * (0.8 if img is colore else 1.0)
            a = w[dentro][:, None]
            img[rc[dentro, 0], rc[dentro, 1]] = np.rint(v[dentro] * (1 - a) + nuovo * a).clip(0, 255).astype(np.uint8)
        rc, p = texel(pos, uv, facce[vicine], mappe.shape[0])
        w, _ = zona(p)
        b = mappe[rc[:, 0], rc[:, 1], 0].astype(float)  # BGR: 0 = B, quanto passa la luce
        mappe[rc[:, 0], rc[:, 1], 0] = np.rint(b * (1 - w)).astype(np.uint8)
        print(f"lato {s:+d}: {len(dentro)} texel di rilievo ridipinti")


def ciocche(a, facce, testa, norma, quante, seme):
    """Attributi e facce delle ciocche nuove."""
    pos = a["POSITION"].astype(float)
    n = len(pos)
    lati = np.r_[facce[:, [0, 1]], facce[:, [1, 2]]]
    _, c = connected_components(sp.coo_matrix((np.ones(len(lati)), lati.T), (n, n)), False)
    ordine = np.argsort(c, kind="stable")
    gruppi = np.split(ordine, np.flatnonzero(np.diff(c[ordine])) + 1)
    albero = cKDTree(testa)
    rng = np.random.default_rng(seme)
    piu = {k: [] for k in a}
    nuove, conta = [], n
    facce_di = {}
    for f in facce:
        facce_di.setdefault(c[f[0]], []).append(f)
    for s in (-1, 1):
        fonti = []
        for g in gruppi:
            v = a["TEXCOORD_0"][g, 1]
            r, t = pos[g[v < v.min() + 1e-4]].mean(0), pos[g[v > v.max() - 1e-4]].mean(0)
            if r[0] * s > 0.03 and 1.645 < r[1] < 1.725 and -0.085 < r[2] < -0.045 and t[2] < r[2] + 0.006 and t[1] < r[1] - 0.012 and 0.02 < np.linalg.norm(t - r) < 0.055:
                fonti.append((g, r))
        cuoio = np.flatnonzero((testa[:, 0] * s > 0.03) & (testa[:, 2] < BORDO_ORECCHIO - 0.006) & (testa[:, 2] > -0.060) & (testa[:, 1] > 1.648) & (testa[:, 1] < 1.712))
        # piu' fitte in alto e indietro, rade verso il collo e l'orecchio
        peso = 0.25 + sfuma(1.648, 1.690, testa[cuoio, 1])
        for _ in range(quante):
            g, r = fonti[rng.integers(len(fonti))]
            k = rng.choice(cuoio, p=peso / peso.sum())
            dove = testa[k] + rng.normal(0, 0.0015, 3)
            _, kr = albero.query(r)
            da, al = norma[kr], norma[k]
            asse, co = np.cross(da, al), da @ al
            K = np.array([[0, -asse[2], asse[1]], [asse[2], 0, -asse[0]], [-asse[1], asse[0], 0]])
            R = np.eye(3) + K + K @ K / (1 + co)
            lungo = rng.uniform(0.55, 0.85)
            p = dove + (pos[g] - r) @ R.T * lungo
            p[:, 2] = np.minimum(p[:, 2], BORDO_ORECCHIO - 0.005 + 0.002 * rng.random())
            _, q = albero.query(p)
            alto = ((p - testa[q]) * norma[q]).sum(1)
            p += norma[q] * np.maximum(0.0012 + 0.0025 * (a["TEXCOORD_0"][g, 1] > 0.3) - alto, 0)[:, None]
            posto = {v: conta + i for i, v in enumerate(g)}
            nuove += [[posto[v] for v in f] for f in facce_di[c[g[0]]]]
            conta += len(g)
            for nome, x in a.items():
                y = x[g].copy()
                if nome == "POSITION":
                    y = p.astype(x.dtype)
                elif nome in ("NORMAL", "TANGENT"):
                    y[:, :3] = y[:, :3] @ R.T
                piu[nome].append(y)
    return {k: np.vstack([a[k], *v]) for k, v in piu.items()}, np.vstack([facce, nuove])


def main(entra, tex, esce, tex_esce):
    g = importlib.import_module("72_collo")
    j, dati = g.apri(entra)
    _, t = g.maglia(j, dati, "wren_testa")
    pos, uv, facce = t["POSITION"].astype(float), t["TEXCOORD_0"].astype(float), t["i"]
    immagini = {n: cv2.imread(f"{tex}/{n}.png", cv2.IMREAD_UNCHANGED) for n in ("volto_colore", "volto_normale", "wren_mappe")}
    ridipingi(*immagini.values(), pos, uv, facce)
    os.makedirs(tex_esce, exist_ok=True)
    for n, i in immagini.items():
        cv2.imwrite(f"{tex_esce}/{n}.png", i, [cv2.IMWRITE_PNG_COMPRESSION, 6])
    norma = g.normali_somma({"POSITION": pos, "i": facce})
    norma /= np.maximum(np.linalg.norm(norma, axis=1), 1e-12)[:, None]
    for m in j["meshes"]:
        if not m["name"].startswith("wren_capelli"):
            continue
        livello = next((x for x in ("_l1", "_l2") if x in m["name"]), "")
        for p in m["primitives"]:
            a = {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
            f = g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(np.int64)
            nuovi, tri = ciocche(a, f, pos, norma, CIOCCHE[livello], 11)
            print(f"{m['name']}: +{len(nuovi['POSITION']) - len(a['POSITION'])} punti, +{len(tri) - len(f)} triangoli")
            for k, v in nuovi.items():
                vecchio = j["accessors"][p["attributes"][k]]
                p["attributes"][k] = g.aggiungi(j, dati, v, vecchio["type"], 34962)
                if vecchio.get("normalized"):
                    j["accessors"][-1]["normalized"] = True
            tipo = np.uint16 if len(nuovi["POSITION"]) < 65536 else np.uint32
            p["indices"] = g.aggiungi(j, dati, tri.astype(tipo).reshape(-1), "SCALAR", 34963)
    g.salva(j, dati, esce)


if __name__ == "__main__":
    main(*sys.argv[1:5])
