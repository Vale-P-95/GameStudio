"""Braccio vero e manica che lo segue: python3 81_braccio_manica.py wren_intero.glb originale.glb uscita.glb [--nudo]

Sotto la giacca il modello non aveva il braccio: la carne cominciava dopo il gomito e la manica era stretta attorno al vuoto, piu' sottile
di un braccio sotto l'ascella e con il gomito a palla. Qui la forma viene da un braccio anatomico (`braccio_guida.npz`, fatto da
`braccio_guida.py`): la manica diventa quel braccio piu' l'agio della stoffa, e tiene le pieghe che aveva. Anche i pesi vengono dal
braccio: la mezza piega sta in 4,5 cm invece che in 10, cosi' il gomito piegato fa la punta. `originale.glb` e' il modello prima di
78_polsino_aderente: da li' torna l'avambraccio pieno dentro la manica. Vale anche per i LOD e per OmbraWren. Triangoli e UV non cambiano.
Con --nudo aggiunge il braccio guida come pezzo `prova_braccio`, solo per guardarlo: nel gioco e' tutto coperto e non serve.
"""

import importlib
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
g, p78, p80 = (importlib.import_module(x) for x in ("72_collo", "78_polsino_aderente", "80_ascella"))
sfuma, T = p78.sfuma, p78.T
SOPRA, PIENO = -0.205, -0.150  # metri dal gomito: qui comincia, qui e' tutto braccio
AGIO = 0.0075  # metri fra pelle e fuori della manica: camicia, aria e cuoio
INTERNO = 0.0055  # in meno verso il fianco, dove il braccio schiaccia la stoffa
PIEGHE = 0.6  # quanto resta delle pieghe sopra il gomito: erano gradini nel contorno; verso il fianco la meta'
PUNTA = 0.0045  # in piu' dietro il gomito, dove la stoffa tira quando si piega
BOCCA = (0.010, 0.046)  # qui la manica passa dal braccio al risvolto
RISVOLTO = 0.0130  # metri fra pelle e fuori del risvolto arrotolato
FODERA = 0.0025  # la stoffa non entra mai piu' di cosi' vicino alla pelle
SUL_BRACCIALE = 0.0110  # lo stesso a sinistra, sopra il bracciale
CARNE = (0.030, 0.085)  # dal braccio guida all'avambraccio di Wren
FIANCO = (0.0, 0.75)  # sotto l'ascella: da quanto braccio sente la stoffa a quanto ne deve sentire tutta la manica; il fianco cede piano
MEZZA = (-0.045, 0.0, 0.040)  # la mezza piega del gomito comincia, e' piena, finisce


def leggi_pezzi(j, dati, inizi):
    out = []
    for m in j["meshes"]:
        if m["name"].startswith(inizi):
            for p in m["primitives"]:
                a = {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
                out.append((m["name"], p, a, g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)))
    return out


def pieno_modello(nome):
    return "_l1" not in nome and "_l2" not in nome


def pesi_braccio(pos, ossa, lato, spalla, gomito, polso):
    """Quote sulle ossa: torsione dell'omero a terzi, mezza piega attorno al gomito, poi il risvolto che non si torce."""
    b = {o: ossa.index(f"DEF-{o}.{lato}") for o in ("upper_arm.tw1", "upper_arm.tw2", "upper_arm.tw3", "elbow", "cuff")}
    lungo = np.linalg.norm(gomito - spalla)
    u = (pos - spalla) @ (gomito - spalla) / lungo**2
    t = (pos - gomito) @ (polso - gomito) / np.linalg.norm(polso - gomito)
    w = np.zeros((len(pos), len(ossa)))
    sotto = sfuma(MEZZA[1], MEZZA[2], t)
    mezzo = sfuma(MEZZA[0], MEZZA[1], t) * (1 - sotto)
    x = np.clip(u * 3 - 0.5, 0, 2)
    for k in range(3):
        w[:, b[f"upper_arm.tw{k + 1}"]] = (1 - sotto - mezzo) * np.clip(1 - abs(x - k), 0, 1)
    w[:, b["elbow"]], w[:, b["cuff"]] = mezzo, sotto
    return w


def tutti_i_pesi(a, n):
    w = a["WEIGHTS_0"].astype(float)
    w /= w.sum(1, keepdims=True)
    d = np.zeros((len(w), n))
    for k in range(4):
        np.add.at(d, (np.arange(len(w)), a["JOINTS_0"][:, k].astype(int)), w[:, k])
    return d


def scrivi_pesi(a, quali, d):
    scala = {np.dtype(np.uint8): 255, np.dtype(np.uint16): 65535}.get(a["WEIGHTS_0"].dtype, 1)
    primi = np.argsort(-d, 1)[:, :4]
    w = np.take_along_axis(d, primi, 1)
    w /= w.sum(1, keepdims=True)
    if scala > 1:
        w = np.rint(w * scala)
        w[:, 0] += scala - w.sum(1)
    a["JOINTS_0"][quali] = np.where(w > 0, primi, 0).astype(a["JOINTS_0"].dtype)
    a["WEIGHTS_0"][quali] = w.astype(a["WEIGHTS_0"].dtype)


def distendi_pesi(d, pos, facce, quanto, giri=8):
    """Media dei pesi con i vicini, attraverso le cuciture: niente punti che seguono un osso diverso da quelli accanto."""
    gemelli = np.unique(np.round(pos, 5), axis=0, return_inverse=True)[1].reshape(-1)
    n = gemelli.max() + 1
    w, f = np.zeros((n, d.shape[1])), np.zeros(n)
    w[gemelli], f[gemelli] = d, quanto
    lati = gemelli[np.concatenate([facce[:, [0, 1]], facce[:, [1, 2]], facce[:, [2, 0]]])]
    lati = np.unique(np.sort(lati[lati[:, 0] != lati[:, 1]], 1), axis=0)
    lati = lati[(f[lati] > 0).any(1)]
    conta = np.maximum(np.bincount(lati.ravel(), minlength=n), 1)[:, None]
    for _ in range(giri):
        somma = np.zeros_like(w)
        np.add.at(somma, lati[:, 0], w[lati[:, 1]])
        np.add.at(somma, lati[:, 1], w[lati[:, 0]])
        w += (somma / conta - w) * 0.5 * f[:, None]
    return np.where((quanto > 0)[:, None], w[gemelli], d)


def fuori_e_dentro(pos, facce, centro, quali, vicino=0.014):
    """Per ogni punto della fodera (fra `quali`) la faccia di cuoio che ha sopra, e dove ci cade: (punti, vertici, pesi)."""
    norma = p78.normali(pos, facce, np.unique(np.round(pos, 5), axis=0, return_inverse=True)[1].reshape(-1))
    verso = np.einsum("ij,ij->i", norma, pos - centro)
    interni = np.nonzero(quali & (verso < 0))[0]
    esterne = facce[(verso[facce] >= 0).all(1)]
    albero = cKDTree(pos[esterne].mean(1))
    _, k = albero.query(pos[interni], 12)
    a, b, c = (pos[esterne[k]][:, :, i] for i in range(3))
    u, v, w = b - a, c - a, pos[interni][:, None] - a
    uu, uv, vv, wu, wv = (np.einsum("ijk,ijk->ij", x, y) for x, y in ((u, u), (u, v), (v, v), (w, u), (w, v)))
    den = np.maximum(uu * vv - uv * uv, 1e-16)
    q = np.stack([1 - (vv * wu - uv * wv + uu * wv - uv * wu) / den, (vv * wu - uv * wv) / den, (uu * wv - uv * wu) / den], 2)
    q = np.clip(q, 0, None)
    q /= q.sum(2, keepdims=True)
    verso_cuoio = np.einsum("ijk,ijkl->ijl", q, pos[esterne[k]]) - pos[interni][:, None]
    lontano = np.linalg.norm(verso_cuoio, axis=2)
    nf = np.cross(u, v)
    nf /= np.maximum(np.linalg.norm(nf, axis=2), 1e-12)[:, :, None]
    lontano[(np.einsum("ijk,ik->ij", nf, norma[interni]) > -0.5) | (np.einsum("ijk,ijk->ij", nf, verso_cuoio) <= 0)] = 1.0
    meglio = lontano.argmin(1)
    i = np.arange(len(interni))
    buoni = lontano[i, meglio] < vicino
    return interni[buoni], esterne[k[i, meglio]][buoni], q[i, meglio][buoni]


def main(entra, prima, esce, nudo=False):
    j, dati = g.apri(entra)
    pelle = j["skins"][0]
    ossa = [j["nodes"][i]["name"] for i in pelle["joints"]]
    inv = np.asarray(g.leggi(j, dati, pelle["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
    teste = np.linalg.inv(inv)[:, :3, 3]
    guida = np.load(os.path.join(QUI, "braccio_guida.npz"))
    pezzi = leggi_pezzi(j, dati, ("w_giacca", "w_bracciale", "w_lacci.", "wren_mano", "OmbraWren"))
    jo, do = g.apri(prima)
    mani = {(n, k): a["POSITION"].astype(float) for k, (n, _, a, _) in enumerate(leggi_pezzi(jo, do, ("wren_mano",)))}
    nuove = {id(a): a["POSITION"].astype(float) for _, _, a, _ in pezzi}
    braccia, tese = [], {}
    for lato, mano in (("R", "wren_mano_dx"), ("L", "wren_mano_sx")):
        spalla, gomito, polso = (teste[ossa.index(f"DEF-{o}.{lato}")] for o in ("upper_arm", "forearm", "hand"))
        del_lato = [i for i, n in enumerate(ossa) if n.endswith("." + lato) and any(k in n for k in ("arm", "elbow", "cuff"))]
        carne, facce_carne = next((mani[k], f) for k, (n, _, _, f) in zip(mani, [q for q in pezzi if q[0].startswith("wren_mano")]) if n.startswith(mano) and pieno_modello(n))
        b = p78.Braccio(spalla, gomito, polso, carne)
        nud, fac = guida[f"punti_{lato}"], guida[f"facce_{lato}"]
        # asse al centro del braccio vero, che poi diventa quello della carne
        t = (nud - gomito) @ b.x
        q = np.c_[(nud - gomito) @ b.u, (nud - gomito) @ b.v]
        quote = [x for x in T if -0.15 < x < 0.05 and (abs(t - x) < 0.009).sum() > 8]
        mezzi = np.array([(q[abs(t - x) < 0.009].max(0) + q[abs(t - x) < 0.009].min(0)) / 2 for x in quote])
        alto = T < -0.14
        for k in range(2):
            c = np.interp(T, quote, mezzi[:, k])
            c[alto] += (T[alto] + 0.14) * np.polyfit(quote[:20], mezzi[:20, k], 1)[0]
            v = sfuma(*CARNE, T)
            b.c[:, k] = gaussian_filter1d(c * (1 - v) + b.c[:, k] * v, 3)
        mappa = lambda p, f, m, b=b: p78.liscia(p78.riempi(b.mappa(p, f, m), m), 0.006, 8)
        v = sfuma(*CARNE, T)[:, None]
        braccio = mappa(nud, fac, np.maximum) * (1 - v) + mappa(carne, facce_carne, np.maximum) * v
        braccia.append((lato, b, braccio, nud, fac))

        suoi = {id(a): np.isin(a["JOINTS_0"], del_lato) * a["WEIGHTS_0"].astype(float) for _, _, a, _ in pezzi}
        suoi = {k: w.sum(1) / (65535 if w.max() > 255 else 255 if w.max() > 1.5 else 1) for k, w in suoi.items()}
        fuori_base = braccio.copy()
        if lato == "L":
            br = [x for x in pezzi if x[0].startswith("w_bracciale") and pieno_modello(x[0])]
            grezzo = np.maximum.reduce([b.mappa(a["POSITION"].astype(float), f, np.maximum) for _, _, a, f in br])
            dove = np.isfinite(grezzo).any(1)
            su = p78.liscia(p78.riempi(grezzo, np.maximum), 0.006, 8)
            fuori_base = np.maximum(braccio, su * sfuma(T[dove].min() - 0.035, T[dove].min(), T)[:, None])
            fuori_base = p78.liscia(fuori_base, 0.005, 5)

        # cuoio e risvolto sono una maglia sola tagliata in due: un campo solo, o lungo il taglio si aprono buchi
        alte = [x for x in pezzi if x[0].startswith("w_giacca") and pieno_modello(x[0])]
        retro = np.degrees(np.arctan2(*(np.array([-0.15 * (1 if lato == "L" else -1), -0.26, -0.95]) @ np.stack([b.v, b.u], 1)))) % 360
        gomito_ = np.exp(-((((p78.A - retro + 180) % 360 - 180) / 55) ** 2))[None] * np.exp(-(((T - 0.004) / 0.030) ** 2))[:, None]
        bocca = sfuma(*BOCCA, T)[:, None]
        fianco = np.degrees(np.arctan2(*(np.array([-1.0 if lato == "L" else 1.0, -0.5, 0]) @ np.stack([b.v, b.u], 1)))) % 360
        verso_fianco = np.exp(-((((p78.A - fianco + 180) % 360 - 180) / 60) ** 2))[None] * (1 - sfuma(-0.09, -0.03, T))[:, None]
        meta_ = fuori_base + (AGIO + PUNTA * gomito_ - INTERNO * verso_fianco) * (1 - bocca) + (RISVOLTO if lato == "R" else SUL_BRACCIALE) * bocca
        grezza = np.full((len(T), len(p78.A)), -np.inf)
        for _, _, a, f in alte:
            pos = a["POSITION"].astype(float)
            sua = (suoi[id(a)] > 0.5) & (b.cilindro(pos)[1] < 0.100)
            grezza = np.maximum(grezza, b.mappa(pos, f[sua[f].all(1)], np.maximum))
        tenute = 1 - (1 - PIEGHE * (1 - 0.5 * verso_fianco)) * (1 - sfuma(-0.03, 0.01, T))[:, None]
        base_ = p78.liscia(p78.riempi(grezza, np.maximum), 0.012, 14)

        for nome, _, a, facce in pezzi:
            ombra = nome == "OmbraWren"
            if not (nome.startswith("w_giacca") or ombra):
                continue
            pos, distesa = nuove[id(a)], tese.get(id(a), 0.0)
            t, r, ang = b.cilindro(pos)
            quanto = sfuma(SOPRA, PIENO, t) * sfuma(0.25, 0.55, suoi[id(a)]) * (r < 0.100)
            base, meta = b.leggi(base_, t, ang), b.leggi(meta_, t, ang) - 0.002 * ombra
            if ombra:
                quanto = quanto * (r > base - 0.012) * (t < 0.066)
            distesa = distesa + b.leggi(verso_fianco, t, ang) * quanto * sfuma(-0.20, -0.17, t) * (1 - sfuma(-0.11, -0.07, t))
            micro = np.clip(r - base, -0.016, 0.008) * b.leggi(tenute, t, ang)
            poi = np.maximum(meta + micro, b.leggi(fuori_base, t, ang) + (0 if ombra else FODERA))
            nuove[id(a)] = np.where(quanto[:, None] > 0, b.porta(pos, r + (poi - r) * quanto), pos)
            tese[id(a)] = distesa
            # la manica resta sul braccio fino alla piega dell'ascella, e il fianco cede piano sotto di lei
            tutti = tutti_i_pesi(a, len(ossa))
            sul = np.isin(np.arange(len(ossa)), del_lato + [ossa.index(f"DEF-deltoid.{lato}")])
            parte = tutti[:, sul].sum(1)
            piega = spalla + np.array([-0.03 * np.sign(spalla[0]), -0.105, 0.0])
            giu = sfuma(0.05, 0.10, spalla[1] - pos[:, 1]) * (1 - sfuma(0.09, 0.17, np.linalg.norm((pos - piega) * [1, 0.8, 1], axis=1)))
            nuova_parte = parte + (sfuma(*FIANCO, parte) - parte) * giu
            tutti[:, sul] *= (nuova_parte / np.maximum(parte, 1e-6))[:, None]
            tutti[:, ~sul] *= ((1 - nuova_parte) / np.maximum(1 - parte, 1e-6))[:, None]
            tutti = distendi_pesi(tutti, a["POSITION"].astype(float), facce, giu)
            scrivi_pesi(a, giu > 0, tutti[giu > 0])
            # la fodera segue il cuoio che ha sopra, o nelle pose lo buca: sono a 2 mm l'una dall'altro
            centro = np.where((parte > 0.5)[:, None], gomito + np.outer(t, b.x), pos * [0, 1, 0] + [0, 0, spalla[2]])
            dentro, vert, q = fuori_e_dentro(a["POSITION"].astype(float), facce, centro, giu > 0)
            scrivi_pesi(a, dentro, np.einsum("ij,ijk->ik", q, tutti_i_pesi(a, len(ossa))[vert]))
            lega = sfuma(-0.150, -0.100, t) * (quanto > 0) * sfuma(0.35, 0.65, suoi[id(a)])
            quali = lega > 0
            vecchi = tutti_i_pesi(a, len(ossa))[quali]
            nuovi = pesi_braccio(nuove[id(a)][quali], ossa, lato, spalla, gomito, polso)
            scrivi_pesi(a, quali, vecchi * (1 - lega[quali, None]) + nuovi * lega[quali, None])
            print(f"{nome} {lato}: {(quanto > 0).sum()} punti, da {1000 * (poi - r)[quanto > 0.9].min():.0f} a {1000 * (poi - r)[quanto > 0.9].max():.0f} mm")
        # a destra l'avambraccio torna pieno: il risvolto adesso lo contiene
        if lato == "R":
            for (n, _), pos in mani.items():
                for nome, _, a, _ in pezzi:
                    if nome == n and nome.startswith(mano):
                        t, r, ang = b.cilindro(pos)
                        nuove[id(a)] = b.porta(pos, np.where(t < 0.062, np.minimum(r, b.leggi(braccio, t, ang) - 0.0015 * (1 - sfuma(0.045, 0.062, t))), r) * (0.80 + 0.20 * sfuma(0.030, 0.055, t)))

    for nome, p, a, facce in pezzi:
        pos, nuova = a["POSITION"].astype(float), nuove[id(a)]
        gemelli = np.unique(np.round(pos, 5), axis=0, return_inverse=True)[1].reshape(-1)
        if id(a) in tese:  # sotto l'ascella, fra il vecchio e il nuovo, la stoffa si distende
            nuova = p80.distendi(nuova, facce, gemelli, tese[id(a)])
        mosso = np.linalg.norm(nuova - pos, axis=1)
        vicini = mosso > 1e-6
        if not vicini.any():
            continue
        da, poi = p78.normali(pos, facce, gemelli), p78.normali(nuova, facce, gemelli)
        for k in ("NORMAL", "TANGENT"):
            if k in a:
                x = a[k].astype(float)
                x[vicini, :3] = p78.gira(x[vicini, :3], da[vicini], poi[vicini])
                x[vicini, :3] /= np.maximum(np.linalg.norm(x[vicini, :3], axis=1), 1e-9)[:, None]
                p["attributes"][k] = g.aggiungi(j, dati, x.astype(a[k].dtype), j["accessors"][p["attributes"][k]]["type"], 34962)
        if nome.startswith("w_giacca") or nome == "OmbraWren":
            p["attributes"]["JOINTS_0"] = g.aggiungi(j, dati, a["JOINTS_0"], "VEC4", 34962)
            p["attributes"]["WEIGHTS_0"] = g.aggiungi(j, dati, a["WEIGHTS_0"], "VEC4", 34962)
            if a["WEIGHTS_0"].dtype != np.float32:
                j["accessors"][-1]["normalized"] = True
        p["attributes"]["POSITION"] = g.aggiungi(j, dati, nuova.astype(np.float32), "VEC3", 34962)
    if nudo:
        aggiungi_nudo(j, dati, ossa, teste, braccia)
    g.salva(j, dati, esce)


def aggiungi_nudo(j, dati, ossa, teste, braccia):
    p, f, w, n = [], [], [], 0
    for lato, b, braccio, nud, fac in braccia:
        t, _, ang = b.cilindro(nud)
        v = sfuma(0.0, 0.03, t)
        tieni = (t[fac] < 0.075).all(1)
        q = b.porta(nud, b.cilindro(nud)[1] * (1 - v) + b.leggi(braccio, t, ang) * v)
        p.append(q)
        f.append(fac[tieni] + n)
        w.append(pesi_braccio(q, ossa, lato, *(teste[ossa.index(f"DEF-{o}.{lato}")] for o in ("upper_arm", "forearm", "hand"))))
        n += len(nud)
    p, f, w = np.vstack(p), np.vstack(f), np.vstack(w)
    a = {"JOINTS_0": np.zeros((n, 4), np.uint16), "WEIGHTS_0": np.zeros((n, 4), np.float32)}
    scrivi_pesi(a, np.ones(n, bool), w)
    a |= {"POSITION": p.astype(np.float32), "NORMAL": p78.normali(p, f, np.arange(n)).astype(np.float32)}
    attr = {k: g.aggiungi(j, dati, x, "VEC3" if x.shape[1] == 3 else "VEC4", 34962) for k, x in a.items()}
    j["meshes"].append({"name": "prova_braccio", "primitives": [{"attributes": attr, "indices": g.aggiungi(j, dati, f.reshape(-1).astype(np.uint32), "SCALAR", 34963)}]})
    giacca = next(i for i, x in enumerate(j["nodes"]) if "mesh" in x and j["meshes"][x["mesh"]]["name"].startswith("w_giacca"))
    j["nodes"].append({"name": "prova_braccio", "mesh": len(j["meshes"]) - 1, "skin": j["nodes"][giacca].get("skin", 0)})
    sopra = [x for x in j["nodes"] if giacca in x.get("children", [])]
    (sopra[0]["children"] if sopra else j["scenes"][0]["nodes"]).append(len(j["nodes"]) - 1)


if __name__ == "__main__":
    main(*sys.argv[1:4], nudo="--nudo" in sys.argv)
