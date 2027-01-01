"""Ascella alta: python3 80_ascella.py wren_intero.glb uscita.glb [metri]

Il punto in cui la manica si unisce al fianco della giacca stava 15 cm sotto la spalla: appena il braccio si scostava la stoffa faceva
l'ala di pipistrello. Qui quel punto sale di ALZA; il fianco si allunga dietro di lui, la parte bassa della manica lo segue e fuori da
li' non si muove niente. Vale anche per i LOD e per OmbraWren. Ossa, pesi, UV e triangoli non cambiano.
"""

import importlib
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ALZA = 0.060  # metri
SOPRA, SOTTO = 0.115, 0.190  # metri sopra e sotto l'ascella in cui lo spostamento si spegne
DENTRO, FUORI = 0.10, 0.13  # lo stesso verso il petto e lungo la manica
GIRI = 14  # passate che distendono la stoffa attorno all'ascella, dove i punti si sono addensati
FIANCHI = 0.115  # lo stesso verso il davanti e il dietro


def distendi(pos, facce, gemelli, forza):
    """Media con i vicini, senza aprire le cuciture, pesata da quanto il punto si e' spostato."""
    n = gemelli.max() + 1
    p, f = np.zeros((n, 3)), np.zeros(n)
    p[gemelli], f[gemelli] = pos, np.clip(forza * 1.6 - 0.3, 0, 1)
    lati = gemelli[np.concatenate([facce[:, [0, 1]], facce[:, [1, 2]], facce[:, [2, 0]]])]
    lati = np.unique(np.sort(lati[lati[:, 0] != lati[:, 1]], 1), axis=0)
    conta = np.maximum(np.bincount(lati.ravel(), minlength=n), 1)[:, None]
    for _ in range(GIRI):
        somma = np.zeros((n, 3))
        np.add.at(somma, lati[:, 0], p[lati[:, 1]])
        np.add.at(somma, lati[:, 1], p[lati[:, 0]])
        p += (somma / conta - p) * 0.5 * f[:, None]
    return np.where((forza > 0)[:, None], p[gemelli], pos)


def main(entra, esce, alza_di=ALZA):
    g, p78 = importlib.import_module("72_collo"), importlib.import_module("78_polsino_aderente")
    sfuma = p78.sfuma
    j, dati = g.apri(entra)
    pelle = j["skins"][0]
    ossa = [j["nodes"][i]["name"] for i in pelle["joints"]]
    inv = np.asarray(g.leggi(j, dati, pelle["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
    teste = np.linalg.inv(inv)[:, :3, 3]
    pezzi = [(m["name"], p) for m in j["meshes"] for p in m["primitives"] if m["name"].startswith(("w_giacca", "OmbraWren"))]
    intera = np.concatenate([g.leggi(j, dati, p["attributes"]["POSITION"]) for n, p in pezzi if n.startswith("w_giacca") and "_l1" not in n and "_l2" not in n]).astype(float)
    campi = []
    for lato in "RL":
        spalla, gomito = (teste[ossa.index(f"DEF-{o}.{lato}")] for o in ("upper_arm", "forearm"))
        verso = -np.sign(spalla[0])  # verso il petto
        asse = (gomito - spalla)[:2] / np.linalg.norm((gomito - spalla)[:2])
        norma = np.array([-asse[1], asse[0]])
        norma *= np.sign(norma[0] * verso)

        def interno(q, spalla=spalla, norma=norma):
            return (q[:, :2] - spalla[:2]) @ norma

        fetta = intera[(abs(intera[:, 2] - spalla[2]) < 0.02) & (interno(intera) > 0.03) & (intera[:, 0] * verso < 0) & (intera[:, 1] < spalla[1] - 0.09) & (abs(intera[:, 0] - spalla[0]) < 0.05)]
        ascella = fetta[fetta[:, 1].argmax()]
        print(f"ascella {lato}: {(spalla[1] - ascella[1]) * 1000:.0f} mm sotto la spalla, sale di {alza_di * 1000:.0f}")
        campi.append((ascella, verso, interno))

    def alza(q, c, verso, interno):
        d = q - c
        su = (1 - sfuma(0, SOPRA, d[:, 1])) * (1 - sfuma(0, SOTTO, -d[:, 1]))
        x = d[:, 0] * verso
        lati = (1 - sfuma(0.02, DENTRO, x)) * (1 - sfuma(0.02, FUORI, -x))
        return su * lati * (1 - sfuma(0.02, FIANCHI, abs(d[:, 2]))) * sfuma(-0.01, 0.04, interno(q)) * (q[:, 0] * verso < 0)

    def sposta(q):
        out = q.copy()
        for c, verso, interno in campi:
            out[:, 1] += alza_di * alza(q, c, verso, interno)
        return out

    for nome, p in pezzi:
        a = {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
        facce = g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)
        pos = a["POSITION"].astype(float)
        nuova = sposta(pos)
        gemelli = np.unique(np.round(pos, 5), axis=0, return_inverse=True)[1].reshape(-1)
        nuova = distendi(nuova, facce, gemelli, sum(alza(pos, *c) for c in campi))
        vicini = np.linalg.norm(nuova - pos, axis=1) > 1e-6
        da, poi = p78.normali(pos, facce, gemelli), p78.normali(nuova, facce, gemelli)
        for k in ("NORMAL", "TANGENT"):
            if k in a:
                x = a[k].astype(float)
                x[vicini, :3] = p78.gira(x[vicini, :3], da[vicini], poi[vicini])
                x[vicini, :3] /= np.maximum(np.linalg.norm(x[vicini, :3], axis=1), 1e-9)[:, None]
                p["attributes"][k] = g.aggiungi(j, dati, x.astype(a[k].dtype), j["accessors"][p["attributes"][k]]["type"], 34962)
        p["attributes"]["POSITION"] = g.aggiungi(j, dati, nuova.astype(np.float32), "VEC3", 34962)
        print(f"{nome}: {vicini.sum()} punti")
    g.salva(j, dati, esce)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]))
