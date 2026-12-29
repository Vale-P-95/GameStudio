"""Vita delle braghe sotto il farsetto: python3 73_vita_braghe.py wren_intero.glb uscita.glb
                                        python3 73_vita_braghe.py mossa.blend uscita.blend

Le braghe finivano 3 cm sopra l'orlo del farsetto: con la coscia alta fra i due si apriva un buco nero, e l'orlo, che
seguiva la gamba con pesi suoi, entrava a punte nella stoffa. Qui le braghe salgono di altri 5,5 cm fin sotto la cintura
(con la stoffa pulita di sotto, perche' la loro texture li' in alto era nera) e l'orlo prende i pesi del punto di braghe che gli sta sotto, cosi' i due strati si muovono insieme.
Chinandosi si vedevano anche chiazze nere e il vuoto fra giacca e schiena: li' il farsetto sale di altri 11 cm e ha un'ombra morbida.
Vale per il modello pieno e per i LOD. La stoffa coperta rientra di 7 mm. Texture ed espressioni non cambiano.
"""

import importlib
import os
import sys

import bpy  # prima di bmesh, che esiste solo dentro Blender
import numpy as np

import bmesh  # isort: skip
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SALE = np.array([0.013, 0.028, 0.043, 0.055])  # metri sopra il bordo di oggi
RIENTRO = 0.007
SOTTO = 0.005  # quanto resta all'interno del farsetto
ORLO = (1.012, 1.045)  # sotto la prima quota l'orlo segue le braghe, sopra la seconda resta col bacino
PULITA = 0.945  # sopra questa quota la texture delle braghe e' scura o nera: li' il farsetto copriva la cottura
VITA = 0.98  # il bordo in alto delle braghe sta sopra questa quota


def liscia(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def salda(p):
    _, primo, m = np.unique(np.round(p, 5), axis=0, return_index=True, return_inverse=True)
    return m.ravel(), primo


def bordo_alto(p, facce):
    """Lati aperti in cima: (faccia, a, b) nel verso della faccia."""
    m, _ = salda(p)
    lati = {}
    for i, f in enumerate(facce):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            lati.setdefault(tuple(sorted((m[a], m[b]))), []).append((i, a, b))
    return [x[0] for x in lati.values() if len(x) == 1 and min(p[x[0][1], 2], p[x[0][2], 2]) > VITA]


def anelli(p, facce, lati, farsetto):
    """Posizioni nuove per ogni punto saldato del bordo: dict indice saldato -> (4, 3)."""
    m, _ = salda(p)
    centro = np.array([0.0, p[[a for _, a, _ in lati], 1].mean()])
    q = farsetto[farsetto[:, 2] < 1.12]
    fa, fr = np.arctan2(*(q[:, :2] - centro).T), np.hypot(*(q[:, :2] - centro).T)
    esce = {}
    for x in {x for _, a, b in lati for x in (a, b)}:
        if m[x] in esce:
            continue
        d = p[x, :2] - centro
        r, a = np.hypot(*d), np.arctan2(*d)
        giri = []
        for s in SALE:
            z = p[x, 2] + s
            vicini = (np.abs(np.angle(np.exp(1j * (fa - a)))) < 0.09) & (np.abs(q[:, 2] - z) < 0.014)
            r = min(r, fr[vicini].min() - SOTTO) if vicini.any() else r
            giri.append([*(centro + d / np.hypot(*d) * r), z])
        esce[m[x]] = np.array(giri)
    return m, centro, esce


def pende(p, uv, f, a, b):
    """Come cambia la UV salendo di un metro, letto dalla faccia che tocca il bordo."""
    t = next(x for x in f if x not in (a, b))
    lungo = p[b] - p[a]
    lungo = lungo / np.linalg.norm(lungo)
    giu = p[t] - p[a]
    x = giu @ lungo
    y = np.linalg.norm(giu - x * lungo)
    du = (uv[b] - uv[a]) / np.linalg.norm(p[b] - p[a])
    return (uv[t] - uv[a] - du * x) / max(y, 1e-6)


def crea(d, bacino, farsetto):
    """d: pos, uv (n, k), pesi (n, ossa), facce. Ritorna i punti nuovi (da quale punto nascono) e le facce nuove."""
    p, uv, facce = d["pos"], d["uv"], d["facce"]
    lati = bordo_alto(p, facce)
    m, centro, giri = anelli(p, facce, lati, farsetto)
    pend = {}
    for i, a, b in lati:
        g = pende(p, uv, facce[i], a, b)
        for x in (a, b):
            pend.setdefault(x, []).append(g)
    base, nati = {}, []
    for x, g in pend.items():
        base[x] = len(p) + len(nati)
        g = np.mean(g, 0)
        for k, s in enumerate(SALE):
            # la UV torna indietro come una stoffa ripiegata: resta dentro la sua isola
            w = d["pesi"][x] * (1 - liscia(s / SALE[2]))
            w[bacino] += liscia(s / SALE[2])
            fuori = np.append(giri[m[x]][k][:2] - centro, 0.0)
            nati.append({"da": x, "pos": giri[m[x]][k], "uv": uv[x] + g * s, "pesi": w, "nor": fuori / np.linalg.norm(fuori)})
    nuove = []
    for _, a, b in lati:
        ca, cb = [a] + [base[a] + k for k in range(len(SALE))], [b] + [base[b] + k for k in range(len(SALE))]
        for k in range(len(SALE)):
            nuove += [(cb[k], ca[k], ca[k + 1]), (cb[k], ca[k + 1], cb[k + 1])]
    return nati, nuove


def distendi(w, m, facce, quanto, volte):
    """Media dei pesi con i vicini lungo la stoffa. w e quanto sono per punto saldato, m porta dai punti a quelli saldati."""
    e = np.unique(np.sort(np.array([(m[f[k]], m[f[k - 1]]) for f in facce for k in range(len(f))]), 1), axis=0)
    e = e[(e[:, 0] != e[:, 1]) & (quanto[e] > 0).all(1)]
    grado = np.bincount(e.ravel(), minlength=len(w))[:, None]
    q = 0.6 * quanto[:, None] * (grado > 0)
    for _ in range(volte):
        somma = np.zeros_like(w)
        np.add.at(somma, e[:, 0], w[e[:, 1]])
        np.add.at(somma, e[:, 1], w[e[:, 0]])
        w = (1 - q) * w + q * somma / np.maximum(grado, 1)
    return w


def sedere(pos, pesi, facce):
    """Sul sedere due punti seguivano la coscia sbagliata: da accovacciato un triangolo si ribaltava in una fessura nera."""
    m, primo = salda(pos)
    return distendi(pesi[primo], m, facce, liscia((pos[primo, 2] - 0.82) / 0.06), 6)[m]


class Orlo:
    """Pesi dell'orlo del farsetto: quelli del punto di braghe piu' vicino, sfumati salendo. Cintura e fibbia restano rigide.

    Il farsetto ha due strati, e il punto piu' vicino salta da una piega all'altra: i pesi si mediano per angolo e quota,
    cosi' i due strati, e i LOD, si muovono allo stesso modo e l'orlo non si sfrangia.
    """

    LARGO = 0.012  # metri

    def __init__(self, pos, br_pos, br_pesi, br_facce):
        tri = [t for f in br_facce for t in ((f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1))]
        albero = BVHTree.FromPolygons(br_pos.tolist(), tri)
        p = pos[pos[:, 2] < ORLO[1] + 0.02]
        self.centro = np.array([0.0, p[:, 1].mean()])
        self.q, self.w = self.piano(p), np.zeros((len(p), br_pesi.shape[1]))
        for i, x in enumerate(p):
            l, _, k, _ = albero.find_nearest(Vector(x))
            a, b, c = (br_pos[v] for v in tri[k])
            t = np.linalg.lstsq(np.array([[*a, 1], [*b, 1], [*c, 1]]).T, np.array([*l, 1]), rcond=None)[0]
            t = np.clip(t, 0, None) / np.clip(t, 0, None).sum()
            self.w[i] = t @ br_pesi[list(tri[k])]

    def piano(self, p):
        a = np.arctan2(*(p[:, :2] - self.centro).T)
        return np.column_stack([np.cos(a) * 0.16, np.sin(a) * 0.16, p[:, 2]])

    def __call__(self, pos, pesi, bacino):
        esce = pesi.copy()
        i = np.where((pos[:, 2] < ORLO[1]) & (pesi[:, bacino] < 0.995))[0]
        d = ((self.piano(pos[i])[:, None] - self.q[None]) ** 2).sum(2)
        k = np.exp(-0.5 * d / self.LARGO**2)
        nuovi = k @ self.w / k.sum(1, keepdims=True)
        f = (1 - liscia((pos[i, 2] - ORLO[0]) / (ORLO[1] - ORLO[0]))) * liscia((0.995 - pesi[i, bacino]) / 0.1)
        esce[i] = (1 - f)[:, None] * pesi[i] + f[:, None] * nuovi
        # la fibbia sporge davanti alla stoffa: la sua punta bassa seguiva le cosce e l'anello si storceva
        fibbia = (np.abs(pos[:, 0]) < 0.05) & (pos[:, 1] < -0.1135) & (pos[:, 2] > 0.995)
        esce[fibbia] = np.eye(pesi.shape[1])[bacino]
        return esce


def schiena(d, giacca_pos, giacca_pesi):
    """Il farsetto sulla schiena finiva 9 cm sopra l'orlo della giacca: chinandosi si vedeva il vuoto sopra il suo bordo.

    Sale di altri 11 cm stando dentro la giacca; piu' sale piu' prende i pesi della giacca, cosi' non la buca mai.
    """
    p, uv, facce = d["pos"], d["uv"], d["facce"]
    lati = [x for x in bordo_alto(p, facce) if all(1.14 < p[v, 2] < 1.225 and p[v, 1] > -0.03 for v in x[1:])]
    centro = np.zeros(2)
    ga, gr = np.arctan2(*giacca_pos[:, :2].T), np.hypot(*giacca_pos[:, :2].T)
    base, nati, passi = {}, [], (0.25, 0.5, 0.75, 1.0)
    for i, a, b in lati:
        g = pende(p, uv, facce[i], a, b)
        for x in (a, b):
            if x in base:
                continue
            base[x] = len(p) + len(nati)
            fuori = p[x, :2] / np.linalg.norm(p[x, :2])
            ang, raggio = np.arctan2(*p[x, :2]), np.linalg.norm(p[x, :2])
            for t in passi:
                z = p[x, 2] + t * (1.30 - p[x, 2])
                vicini = (np.abs(np.angle(np.exp(1j * (ga - ang)))) < 0.12) & (np.abs(giacca_pos[:, 2] - z) < 0.02)
                raggio_qui = min(raggio, gr[vicini].min() - 0.008) if vicini.any() else raggio
                q = np.array([*(centro + fuori * raggio_qui), z])
                v = np.argsort(((giacca_pos - q) ** 2).sum(1))[:12]
                w = (1 - liscia(t)) * d["pesi"][x] + liscia(t) * giacca_pesi[v].mean(0)
                # la stoffa si ripiega: la mappa torna indietro di quanto la striscia e' alta davvero
                nati.append({"da": x, "pos": q, "uv": uv[x] + g * 0.05 * t, "pesi": w, "nor": np.array([*fuori, 0.0])})
    nuove = []
    for _, a, b in lati:
        ca, cb = [a] + [base[a] + k for k in range(4)], [b] + [base[b] + k for k in range(4)]
        for k in range(4):
            nuove += [(cb[k], ca[k], ca[k + 1]), (cb[k], ca[k + 1], cb[k + 1])]
    return nati, nuove


def specchia(pos, uv, facce):
    """UV nuove, angolo per angolo, delle facce sopra PULITA: {faccia: (3, k)}.

    Prendono la stoffa buona di sotto, capovolta come in un risvolto. Ogni faccia pesca da una sola isola grande.
    """
    facce = np.array(facce)
    isola = np.arange(len(pos))
    while True:
        n = isola.copy()
        for k in range(3):
            np.minimum.at(n, facce[:, k], isola[facce].min(1))
        if (n == isola).all():
            break
        isola = n
    basse = pos[facce, 2].min(1) < PULITA
    alberi = {}
    for s in np.unique(isola):
        t = facce[(isola[facce[:, 0]] == s) & basse]
        if len(t) > 60 and pos[t, 2].min() < PULITA - 0.15:
            alberi[s] = BVHTree.FromPolygons(pos.tolist(), t.tolist()), t

    def cerca(s, p):
        q = p.copy()
        if q[2] > PULITA:
            q[2] = PULITA - 0.6 * (q[2] - PULITA)
        l, _, k, d = alberi[s][0].find_nearest(Vector(q))
        return l, alberi[s][1][k], d

    esce, fatti = {}, {}
    # le schegge di mappa di pochi triangoli hanno preso il nero del fondo: anche loro pescano dalla stoffa accanto
    quante = np.bincount(isola[facce[:, 0]], minlength=len(pos))[isola[facce[:, 0]]]
    for i in np.where((pos[facce, 2].max(1) > PULITA) | (quante <= 12))[0]:
        f = facce[i]
        sua = isola[f[0]]
        s = sua if sua in alberi else min(alberi, key=lambda s: cerca(s, pos[f].mean(0))[2])
        esce[i] = uv[f].copy()
        for c, v in enumerate(f):
            if s == sua and pos[v, 2] <= PULITA:
                continue
            l, t, _ = cerca(s, pos[v] + 0.02 * (pos[f].mean(0) - pos[v]))
            w = np.linalg.lstsq(np.vstack([pos[t].T, np.ones(3)]), np.array([*l, 1]), rcond=None)[0]
            w = np.clip(w, 0, None) / np.clip(w, 0, None).sum()
            u = w @ uv[t]
            # due facce vicine che pescano quasi nello stesso posto tengono il punto in comune
            gia = next((x for x in fatti.setdefault((v, s), []) if np.abs(x[:2] - u[:2]).max() < 0.004), None)
            if gia is None:
                fatti[v, s].append(u)
            esce[i][c] = u if gia is None else gia
    return esce


def rientra(pos):
    """Dove il farsetto le copre, le braghe stanno qualche millimetro piu' dentro: l'orlo resta sempre sopra."""
    centro = np.array([0.0, pos[pos[:, 2] > VITA, 1].mean()])
    d = pos[:, :2] - centro
    esce = pos.copy()
    esce[:, :2] -= d / np.linalg.norm(d, axis=1, keepdims=True) * (RIENTRO * liscia((pos[:, 2] - 0.958) / 0.02))[:, None]
    return esce


def quattro(w):
    """Le quattro ossa piu' forti, a somma uno."""
    i = np.argsort(-w, 1)[:, :4]
    v = np.take_along_axis(w, i, 1)
    return np.where(v > 0, i, 0), (v / v.sum(1, keepdims=True)).astype(np.float32)


# ---------------------------------------------------------------- GLB
def tangenti(b, facce, quali):
    """Tangenti nuove (dove va la U sulla stoffa) per i punti delle facce date."""
    P, U, f = b["POSITION"], b["TEXCOORD_0"], facce[list(quali)]
    e1, e2, d1, d2 = P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]], U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    segno = np.where(det < 0, -1.0, 1.0)[:, None]
    t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * segno
    v = (e2 * d1[:, :1] - e1 * d2[:, :1]) * segno
    T, V = np.zeros_like(P, float), np.zeros_like(P, float)
    for k in range(3):
        np.add.at(T, f[:, k], t)
        np.add.at(V, f[:, k], v)
    i = np.unique(f)
    n = b["NORMAL"][i]
    x = T[i] - n * (T[i] * n).sum(1, keepdims=True)
    lungo = np.linalg.norm(x, axis=1)
    buoni = lungo > 1e-12
    # nel glTF la V scende: il verso e' quello della bitangente rispetto alla V cambiata di segno
    w = np.where((np.cross(n, x) * -V[i]).sum(1) < 0, -1.0, 1.0)
    b["TANGENT"][i[buoni]] = np.column_stack([x / np.maximum(lungo, 1e-12)[:, None], w])[buoni]


def su_glb(entra, esce):
    g = importlib.import_module("72_collo")
    j, dati = g.apri(entra)
    ossa = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
    assert all([j["nodes"][i]["name"] for i in s["joints"]] == ossa for s in j["skins"])
    bacino = ossa.index("DEF-hips")
    zeta = lambda x: np.column_stack([x[:, 0], -x[:, 2], x[:, 1]])
    ipsilon = lambda x: np.column_stack([x[:, 0], x[:, 2], -x[:, 1]])

    def densi(a):
        w = np.zeros((len(a["JOINTS_0"]), len(ossa)))
        for k in range(4):
            w[np.arange(len(w)), a["JOINTS_0"][:, k]] += a["WEIGHTS_0"][:, k]
        return w

    def prime(nome):
        return next((m["primitives"] for m in j["meshes"] if m["name"] in (nome, nome + ".001")), [])

    def metti(p, b, facce):
        for k, v in b.items():
            vecchio = j["accessors"][p["attributes"][k]]
            p["attributes"][k] = g.aggiungi(j, dati, v, vecchio["type"], 34962)
            if vecchio.get("normalized"):
                j["accessors"][-1]["normalized"] = True
        p["indices"] = g.aggiungi(j, dati, facce.astype(np.uint16).reshape(-1), "SCALAR", 34963)

    leggi = lambda p: {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
    farsetto = np.concatenate([zeta(leggi(p)["POSITION"]) for p in prime("w_farsetto")])
    pieno = None
    for coda in ("", "_l1", "_l2"):
        (p,) = prime("w_braghe" + coda)
        a = leggi(p)
        a["POSITION"] = ipsilon(rientra(zeta(a["POSITION"]))).astype(np.float32)
        facce = g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)
        w = sedere(zeta(a["POSITION"]), densi(a), facce)
        a["JOINTS_0"][:], a["WEIGHTS_0"][:] = quattro(w)
        # la luce cotta li' era quasi zero, perche' il farsetto copriva: ora quella fascia si vede
        pieno_a = np.iinfo(a["COLOR_0"].dtype).max
        su = liscia((a["POSITION"][:, 1] - PULITA) / 0.03)
        a["COLOR_0"][:, 3] = np.maximum(a["COLOR_0"][:, 3], 0.5 * pieno_a * su).astype(a["COLOR_0"].dtype)
        # insieme alle UV viaggia l'angolo fra le due mappe, che sta nel colore dei vertici
        uv = np.hstack([a["TEXCOORD_0"], a["TEXCOORD_1"], a["COLOR_0"][:, 1:3] / pieno_a])
        nati, nuove = crea({"pos": zeta(a["POSITION"]), "uv": uv, "pesi": w, "facce": facce.tolist()}, bacino, farsetto)
        da = [n["da"] for n in nati]
        b = {k: np.concatenate([v, v[da]]) for k, v in a.items()}
        n0 = len(a["POSITION"])
        b["POSITION"][n0:] = ipsilon(np.array([n["pos"] for n in nati]))
        b["NORMAL"][n0:] = ipsilon(np.array([n["nor"] for n in nati]))
        nuv = np.array([n["uv"] for n in nati])
        i4, w4 = quattro(np.array([n["pesi"] for n in nati]))
        b["JOINTS_0"][n0:], b["WEIGHTS_0"][n0:] = i4, w4
        facce = np.concatenate([facce, nuove])
        # un punto per ogni coppia posto e UV
        tutte, coppie, da = np.vstack([uv, nuv]), {}, []
        cambiate = specchia(zeta(b["POSITION"]), tutte, facce)
        uvn = []
        nf = facce.copy()
        for i, f in enumerate(facce):
            for c, v in enumerate(f):
                u = cambiate[i][c] if i in cambiate else tutte[v]
                k = (v, *np.round(u, 5))
                if k not in coppie:
                    coppie[k] = len(da)
                    da.append(v)
                    uvn.append(u)
                nf[i, c] = coppie[k]
        b = {k: v[da] for k, v in b.items()}
        uvn, facce = np.array(uvn, np.float32), nf
        b["TEXCOORD_0"], b["TEXCOORD_1"] = uvn[:, :2].copy(), uvn[:, 2:4].copy()
        b["COLOR_0"][:, 1:3] = np.round(np.clip(uvn[:, 4:], 0, 1) * pieno_a).astype(b["COLOR_0"].dtype)
        tangenti(b, facce, [i for i in cambiate])
        assert len(da) < 65536
        metti(p, b, facce)
        print(f"w_braghe{coda}: +{len(da) - n0} punti, +{len(nuove)} triangoli")
        if pieno is None:
            pieno = Orlo(farsetto, zeta(b["POSITION"]), densi(b), facce.tolist())
        for q in prime("w_farsetto" + coda):
            f = leggi(q)
            w = densi(f)
            n = pieno(zeta(f["POSITION"]), w, bacino)
            cambia = np.abs(n - w).sum(1) > 1e-4
            i4, w4 = quattro(n)
            f["JOINTS_0"][cambia], f["WEIGHTS_0"][cambia] = i4[cambia], w4[cambia]
            for k in ("JOINTS_0", "WEIGHTS_0"):
                q["attributes"][k] = g.aggiungi(j, dati, f[k], "VEC4", 34962)
            print(f"  w_farsetto{coda}: pesi nuovi su {cambia.sum()} punti di {len(w)}")
        for p in prime("w_farsetto_sotto" + coda):
            a = leggi(p)
            giacca = [leggi(q) for q in prime("w_giacca" + coda)]
            facce = g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)
            uv = np.hstack([a["TEXCOORD_0"], a["TEXCOORD_1"]])
            strato = {"pos": zeta(a["POSITION"]), "uv": uv, "pesi": densi(a), "facce": facce.tolist()}
            nati, nuove = schiena(strato, np.concatenate([zeta(x["POSITION"]) for x in giacca]), np.concatenate([densi(x) for x in giacca]))
            n0 = len(uv)
            b = {k: np.concatenate([v, v[[n["da"] for n in nati]]]) for k, v in a.items()}
            b["POSITION"][n0:], b["NORMAL"][n0:] = (ipsilon(np.array([n[k] for n in nati])) for k in ("pos", "nor"))
            u = np.array([n["uv"] for n in nati])
            b["TEXCOORD_0"][n0:], b["TEXCOORD_1"][n0:] = u[:, :2], u[:, 2:]
            b["JOINTS_0"][n0:], b["WEIGHTS_0"][n0:] = quattro(np.array([n["pesi"] for n in nati]))
            facce = np.concatenate([facce, nuove])
            # la luce cotta sotto la giacca e' a chiazze nere: quella dei vertici la tiene in un'ombra morbida
            massimo, alto, dietro = np.iinfo(b["COLOR_0"].dtype).max, b["POSITION"][:, 1], liscia((-0.02 - b["POSITION"][:, 2]) / 0.03)
            ombra = 0.78 - 0.18 * liscia((alto - 1.08) / 0.08)
            f = dietro * liscia((alto - 1.055) / 0.02)
            b["COLOR_0"][:, 3] = (b["COLOR_0"][:, 3] * (1 - f) + ombra * massimo * f).astype(b["COLOR_0"].dtype)
            tangenti(b, facce, range(len(facce) - len(nuove), len(facce)))
            metti(p, b, facce)
            print(f"  w_farsetto_sotto{coda}: +{len(nati)} punti, +{len(nuove)} triangoli")
    g.salva(j, dati, esce)


# ---------------------------------------------------------------- blend
def su_blend(entra, esce):
    bpy.ops.wm.open_mainfile(filepath=entra)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ossa = [b.name for b in ob.data.bones]
    bacino = ossa.index("DEF-hips")

    def leggi(o):
        me, nomi = o.data, {g.index: ossa.index(g.name) for g in o.vertex_groups if g.name in ossa}
        w = np.zeros((len(me.vertices), len(ossa)))
        for v in me.vertices:
            for x in v.groups:
                if x.group in nomi:
                    w[v.index, nomi[x.group]] = x.weight
        return np.array([o.matrix_world @ v.co for v in me.vertices]), w, [tuple(f.vertices) for f in me.polygons]

    def scrivi(o, w, quali):
        for i in quali:
            for x in list(o.data.vertices[i].groups):
                o.vertex_groups[x.group].remove([int(i)])
            for k in np.argsort(-w[i])[:4]:
                if w[i, k] > 1e-4:
                    (o.vertex_groups.get(ossa[k]) or o.vertex_groups.new(name=ossa[k])).add([int(i)], float(w[i, k]), "REPLACE")

    def cuci(o, pos, w, facce, fabbrica, rifai_uv):
        """Aggiunge a `o` i punti e le facce che `fabbrica` ricava; ritorna posizioni, pesi e facce di tutto il pezzo."""
        me = o.data
        strati = list(me.uv_layers)
        # un punto per ogni coppia vertice e UV, come nel GLB
        coppie, uv, divise = {}, [], []
        for f in me.polygons:
            g = []
            for l in f.loop_indices:
                u = [x for s in strati for x in s.data[l].uv]
                v = me.loops[l].vertex_index
                k = (v, *(round(x, 5) for x in u))
                if k not in coppie:
                    coppie[k] = len(uv)
                    uv.append(u)
                g.append(coppie[k])
            divise.append(tuple(g))
        di, uv = np.array([k[0] for k in coppie]), np.array(uv)
        nati, nuove = fabbrica({"pos": pos[di], "uv": uv, "pesi": w[di], "facce": divise})
        inv, n0, mat = o.matrix_world.inverted(), len(pos), me.polygons[0].material_index
        tutte = np.vstack([uv, [n["uv"] for n in nati]])
        su = np.vstack([pos[di], [n["pos"] for n in nati]])
        nuove_uv = specchia(su, tutte, divise + nuove) if rifai_uv else {len(divise) + i: tutte[list(f)] for i, f in enumerate(nuove)}
        vero = np.concatenate([di, n0 + np.arange(len(nati))])
        bm = bmesh.new()
        bm.from_mesh(me)
        for n in nati:
            bm.verts.new(inv @ Vector(n["pos"]))
        bm.verts.ensure_lookup_table()
        livelli = [bm.loops.layers.uv[s.name] for s in strati]
        for f in nuove:
            x = bm.faces.new([bm.verts[vero[i]] for i in f])
            x.smooth, x.material_index = True, mat
        bm.faces.ensure_lookup_table()
        for i, u in nuove_uv.items():
            for c, l in enumerate(bm.faces[i].loops):
                for k, s in enumerate(livelli):
                    l[s].uv = u[c, 2 * k : 2 * k + 2]
        bm.to_mesh(me)
        bm.free()
        w = np.vstack([w, [n["pesi"] for n in nati]])
        scrivi(o, w, range(n0, len(w)))
        print(f"{o.name}: +{len(nati)} punti, +{len(nuove)} triangoli")
        return np.vstack([pos, [n["pos"] for n in nati]]), w, facce + [tuple(vero[list(f)]) for f in nuove]

    farsetto = leggi(bpy.data.objects["w_farsetto"])[0]
    pieno = None
    for coda in ("", "_l1", "_l2"):
        o = bpy.data.objects.get("w_braghe" + coda)
        if o is not None:
            pos, w, facce = leggi(o)
            w = sedere(pos, w, facce)
            scrivi(o, w, np.where(pos[:, 2] > 0.8)[0])
            pos = rientra(pos)
            for v, x in zip(o.data.vertices, pos):
                v.co = o.matrix_world.inverted() @ Vector(x)
            tutto = cuci(o, pos, w, facce, lambda d: crea(d, bacino, farsetto), True)
            pieno = pieno or Orlo(farsetto, *tutto)
        o = bpy.data.objects.get("w_farsetto" + coda)
        if o is not None:
            pos, w, _ = leggi(o)
            n = pieno(pos, w, bacino)
            scrivi(o, n, np.where(np.abs(n - w).sum(1) > 1e-4)[0])
        o, giacca = bpy.data.objects.get("w_farsetto_sotto" + coda), bpy.data.objects.get("w_giacca" + coda)
        if o is not None and giacca is not None:
            gp, gw, _ = leggi(giacca)
            cuci(o, *leggi(o), lambda d, gp=gp, gw=gw: schiena(d, gp, gw), False)
    bpy.ops.wm.save_as_mainfile(filepath=esce, compress=True)


if __name__ == "__main__":
    (su_glb if sys.argv[1].endswith(".glb") else su_blend)(sys.argv[1], sys.argv[2])
