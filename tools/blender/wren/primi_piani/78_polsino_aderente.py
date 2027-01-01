"""Risvolto e bracciale aderenti al braccio: python3 78_polsino_aderente.py wren_intero.glb uscita.glb

Il risvolto della manica stava fino a 37 mm lontano dall'avambraccio da un lato e ci entrava dall'altro: si vedeva la manica vuota e la
fodera rotta. Il bracciale aveva lo stesso vuoto e bucava il risvolto. Qui ogni punto si sposta solo in senso radiale attorno
all'avambraccio: il bracciale si posa sulla pelle, il risvolto sulla pelle (destra) o sul bracciale (sinistra), e la stretta sfuma verso il
gomito. Il rotolo del risvolto si riduce a SPESSO. Lo stesso spostamento vale per i LOD e per OmbraWren. Le UV non cambiano.

La stoffa al gomito si piega ma non si torce: finora seguiva l'avambraccio anche quando il polso girava di 90 gradi e la manica si strizzava
come la carta di una caramella. Il risvolto passa a un osso nuovo, DEF-cuff, che nel gioco prende dall'avambraccio solo la piega
(`src/gameplay/player/sleeve_cuff.gd`). La manica sul bicipite si snellisce di SNELLO attorno al proprio centro.
"""

import importlib
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter, minimum_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARIA_PELLE = 0.0005  # metri fra stoffa e pelle; i massimi presi attorno ne aggiungono altri 3-4
ARIA_BRACCIALE = 0.0020  # metri fra bracciale (coi lacci) e risvolto
ALTO, BOCCA = -0.190, 0.030  # metri dal gomito: la stretta comincia a meta' del braccio, cosi' al gomito piegato non resta un pallone
SPESSO = 0.011  # metri fra dentro e fuori del risvolto arrotolato
PIEGHE = 0.018  # lo stesso sopra il risvolto, dove le pieghe della stoffa restano
AGIO = {"R": 0.012, "L": 0.005}  # metri in piu' al gomito: piegandosi la manica perde volume e sopra il risvolto si strozzava; a sinistra c'e' gia' il bracciale
FONDO = 0.5  # larghezza della pelle in fondo alla manica, rispetto a prima
RAGGIO = 0.115  # oltre e' il corpo della giacca
SNELLO = 0.16  # quanto si stringe la manica sul bicipite, dalla cucitura della spalla in giu'
CENTRO = 0.065  # metri dal gomito: la quota a cui il risvolto si tiene centrato sull'avambraccio
PASSO_T, GRADI = 0.004, 5
T = np.arange(-0.24, 0.30, PASSO_T)
A = np.arange(0, 360, GRADI)


def sfuma(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


class Braccio:
    def __init__(self, spalla, gomito, polso, pelle):
        self.o = gomito
        self.x = (polso - gomito) / np.linalg.norm(polso - gomito)
        u = np.cross(self.x, (0, 0, 1.0))
        self.u = u / np.linalg.norm(u)
        self.v = np.cross(self.x, self.u)
        self.c = np.zeros((len(T), 2))
        q = pelle - gomito
        t, p = q @ self.x, np.c_[q @ self.u, q @ self.v]
        buone = [i for i, x in enumerate(T) if 0.03 < x < 0.24 and (abs(t - x) < 0.01).sum() > 8]
        medi = np.array([(p[abs(t - T[i]) < 0.01].max(0) + p[abs(t - T[i]) < 0.01].min(0)) / 2 for i in buone])
        for k in range(2):  # asse dell'avambraccio vero, non la retta fra le ossa
            self.c[:, k] = gaussian_filter1d(np.interp(T, T[buone], medi[:, k]), 4)
        # sopra il gomito l'asse gira verso la spalla
        s = spalla - gomito
        for k, asse in enumerate((self.u, self.v)):
            self.c[:, k] = gaussian_filter1d(self.c[:, k] + np.minimum(T, 0) * (s @ asse) / (s @ self.x), 3)

    def cilindro(self, pos):
        q = pos - self.o
        t = q @ self.x
        a, b = (q @ k - np.interp(t, T, self.c[:, i]) for i, k in enumerate((self.u, self.v)))
        return t, np.hypot(a, b), np.degrees(np.arctan2(b, a)) % 360

    def mappa(self, punti, facce, f):
        """Raggio minimo o massimo della superficie su una griglia quota x angolo, campionando le facce."""
        w = np.array([(i, k, 6 - i - k) for i in range(7) for k in range(7 - i)]) / 6
        t, r, a = self.cilindro(np.einsum("kc,fcd->fkd", w, punti[facce]).reshape(-1, 3))
        ok = (r < RAGGIO) & (t > T[0]) & (t < T[-1])
        g = np.full((len(T), len(A)), np.inf if f is np.minimum else -np.inf)
        f.at(g, (np.rint((t[ok] - T[0]) / PASSO_T).astype(int).clip(0, len(T) - 1), np.rint(a[ok] / GRADI).astype(int) % len(A)), r[ok])
        return g

    def leggi(self, campo, t, a):
        i, k = np.clip((t - T[0]) / PASSO_T, 0, len(T) - 1.001), a / GRADI
        i0, k0 = i.astype(int), k.astype(int)
        di, dk = i - i0, k - k0
        g = lambda p, q: campo[p, q % len(A)]
        return (1 - di) * ((1 - dk) * g(i0, k0) + dk * g(i0, k0 + 1)) + di * ((1 - dk) * g(i0 + 1, k0) + dk * g(i0 + 1, k0 + 1))

    def sposta(self, pos, campo, quali):
        t, r, a = self.cilindro(pos)
        q = pos - self.o
        d = np.outer(q @ self.u - np.interp(t, T, self.c[:, 0]), self.u) + np.outer(q @ self.v - np.interp(t, T, self.c[:, 1]), self.v)
        k = self.leggi(campo, t, a) * quali
        return pos + d / np.maximum(r, 1e-6)[:, None] * k[:, None]

    def porta(self, pos, raggio):
        t, r, _ = self.cilindro(pos)
        q = pos - self.o
        d = np.outer(q @ self.u - np.interp(t, T, self.c[:, 0]), self.u) + np.outer(q @ self.v - np.interp(t, T, self.c[:, 1]), self.v)
        return pos + d * (raggio / np.maximum(r, 1e-6) - 1)[:, None]


def riempi(g, meglio):
    """Mezzo passo di minimo o massimo sui vicini, poi i buchi prendono il valore della quota piu' vicina."""
    filtro = minimum_filter if meglio is np.minimum else maximum_filter
    g = filtro(g, size=(3, 5), mode=("nearest", "wrap"))
    for k in range(g.shape[1]):
        ok = np.isfinite(g[:, k])
        if ok.any():
            g[:, k] = np.interp(T, T[ok], g[ok, k])
    return g


def liscia(g, st, sa):
    return gaussian_filter(g, (st / PASSO_T, sa / GRADI), mode=("nearest", "wrap"))


def snellisci(pos, t, peso):
    """Stringe la manica attorno al proprio centro, quota per quota; alla spalla resta com'era."""
    buoni = peso > 0.6
    quote = np.array([x for x in T if (buoni & (abs(t - x) < 0.008)).sum() > 20])
    centri = np.array([(pos[z].max(0) + pos[z].min(0)) / 2 for z in (buoni & (abs(t - x) < 0.008) for x in quote)])
    return lambda q, u, w: q - (q - np.stack([np.interp(u, quote, gaussian_filter1d(centri[:, k], 3)) for k in range(3)], 1)) * (
        SNELLO * sfuma(-0.26, -0.16, u) * (1 - sfuma(-0.02, BOCCA, u)) * sfuma(0.4, 0.9, w)
    )[:, None]


def osso_risvolto(j, pelle, inv, ossa, lato, centro):
    """DEF-cuff: girato come l'avambraccio e figlio del braccio, ma al centro della carne: li' il risvolto resta centrato se il polso gira."""
    fa = next(i for i, n in enumerate(j["nodes"]) if n.get("name") == f"DEF-forearm.{lato}")
    nodo = {k: v for k, v in j["nodes"][fa].items() if k != "children"} | {"name": f"DEF-cuff.{lato}"}
    inversa = inv[ossa.index(f"DEF-forearm.{lato}")]
    qui = (inversa @ np.append(centro, 1))[:3]
    x, y, z, w = nodo["rotation"]
    gira_ = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    nodo["translation"] = (np.array(nodo["translation"]) + gira_ @ (qui * nodo.get("scale", [1, 1, 1]))).tolist()
    sposta = np.eye(4)
    sposta[:3, 3] = -qui
    j["nodes"].append(nodo)
    next(n for n in j["nodes"] if fa in n.get("children", []))["children"].append(len(j["nodes"]) - 1)
    pelle["joints"].append(len(j["nodes"]) - 1)
    ossa.append(nodo["name"])
    return np.concatenate([inv, (sposta @ inversa)[None]])


def lega(a, quali, t, ossa, lato):
    """I pesi dell'avambraccio passano al risvolto; fra gomito e risvolto il passaggio e' graduale."""
    scala = {np.dtype(np.uint8): 255, np.dtype(np.uint16): 65535}.get(a["WEIGHTS_0"].dtype, 1)
    d = np.zeros((quali.sum(), len(ossa)))
    for k in range(4):
        np.add.at(d, (np.arange(len(d)), a["JOINTS_0"][quali, k].astype(int)), a["WEIGHTS_0"][quali, k] / scala)
    via = [i for i, n in enumerate(ossa) if n.startswith("DEF-forearm") and n.endswith("." + lato)]
    gomito, risvolto = ossa.index(f"DEF-elbow.{lato}"), ossa.index(f"DEF-cuff.{lato}")
    tutto = d[:, via].sum(1) + d[:, gomito]
    d[:, via] = 0
    d[:, risvolto] = tutto * sfuma(-0.035, 0.030, t[quali])
    d[:, gomito] = tutto - d[:, risvolto]
    primi = np.argsort(-d, 1)[:, :4]
    w = np.take_along_axis(d, primi, 1)
    w /= w.sum(1, keepdims=True)
    if scala > 1:
        w = np.rint(w * scala)
        w[:, 0] += scala - w.sum(1)
    a["JOINTS_0"][quali] = np.where(w > 0, primi, 0).astype(a["JOINTS_0"].dtype)
    a["WEIGHTS_0"][quali] = w.astype(a["WEIGHTS_0"].dtype)


def normali(pos, facce, gemelli):
    f = np.cross(pos[facce[:, 1]] - pos[facce[:, 0]], pos[facce[:, 2]] - pos[facce[:, 0]])
    n = np.zeros((gemelli.max() + 1, 3))
    for k in range(3):
        np.add.at(n, gemelli[facce[:, k]], f)
    n = n[gemelli]
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def gira(x, da, a):
    """Applica a x la rotazione piu' corta che porta `da` in `a`."""
    w, c = np.cross(da, a), (da * a).sum(1)
    k = 1 / np.maximum(1 + c, 0.05)
    return x * c[:, None] + np.cross(w, x) + w * ((w * x).sum(1) * k)[:, None]


def main(entra, esce):
    g = importlib.import_module("72_collo")
    j, dati = g.apri(entra)
    pelle = j["skins"][0]
    ossa = [j["nodes"][i]["name"] for i in pelle["joints"]]
    inv = np.asarray(g.leggi(j, dati, pelle["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
    teste = np.linalg.inv(inv)[:, :3, 3]
    pezzi = []
    for m in j["meshes"]:
        for p in m["primitives"]:
            if m["name"].startswith(("w_giacca", "w_bracciale", "w_lacci.", "w_lacci_l", "wren_mano", "OmbraWren")):
                a = {k: g.leggi(j, dati, i) for k, i in p["attributes"].items()}
                pezzi.append((m["name"], p, a, g.leggi(j, dati, p["indices"]).reshape(-1, 3).astype(int)))

    def pieno(inizio, braccio, f, pos=None):
        out = None
        for nome, _, a, facce in pezzi:
            if nome.startswith(inizio) and "_l1" not in nome and "_l2" not in nome:
                n = braccio.mappa((pos or {}).get(id(a), a["POSITION"]).astype(float), facce, f)
                out = n if out is None else f(out, n)
        return out

    nuove = {id(a): a["POSITION"].astype(float) for _, _, a, _ in pezzi}
    base = {k: v.copy() for k, v in nuove.items()}
    stretta = sfuma(ALTO, BOCCA, T)[:, None]
    for lato, mano in (("R", "wren_mano_dx"), ("L", "wren_mano_sx")):
        spalla, gomito, polso = (teste[ossa.index(f"DEF-{o}.{lato}")] for o in ("upper_arm", "forearm", "hand"))
        carne = next(a for n, _, a, _ in pezzi if n.startswith(mano) and "_l" not in n)["POSITION"].astype(float)
        b = Braccio(spalla, gomito, polso, carne)
        sotto = liscia(riempi(pieno(mano, b, np.maximum), np.maximum), 0.006, 8) + ARIA_PELLE
        suoi = {id(a): a["WEIGHTS_0"] * np.isin(a["JOINTS_0"], [i for i, n in enumerate(ossa) if n.endswith("." + lato) and ("arm" in n or "elbow" in n)]) for _, _, a, _ in pezzi}
        suoi = {k: w.sum(1) / (65535 if w.max() > 255 else 255 if w.max() > 1.5 else 1) for k, w in suoi.items()}

        c = [np.interp(CENTRO, T, b.c[:, k]) for k in range(2)]
        inv = osso_risvolto(j, pelle, inv, ossa, lato, b.o + CENTRO * b.x + c[0] * b.u + c[1] * b.v)
        grossa = next(a for n, _, a, _ in pezzi if n.startswith("w_giacca") and "_l1" not in n and "_l2" not in n)
        stringi = snellisci(base[id(grossa)], b.cilindro(base[id(grossa)])[0], suoi[id(grossa)])
        for nome, _, a, _ in pezzi:
            if nome.startswith("w_giacca"):
                base[id(a)] = stringi(base[id(a)], b.cilindro(base[id(a)])[0], suoi[id(a)])
                del_lato = suoi[id(a)] > 0
                nuove[id(a)][del_lato] = base[id(a)][del_lato]

        def applica(inizio, campo):
            for nome, _, a, _ in pezzi:
                if nome.startswith(inizio):
                    t, r, _ = b.cilindro(nuove[id(a)])
                    nuove[id(a)] = b.sposta(nuove[id(a)], campo, (r < RAGGIO) * sfuma(0.2, 0.6, suoi[id(a)]))

        def ombra(campo, dentro, da):
            for nome, _, a, _ in pezzi:
                if nome == "OmbraWren":
                    t, r, ang = b.cilindro(a["POSITION"].astype(float))
                    vale = (r < RAGGIO) & (r > b.leggi(dentro, t, ang) - 0.003) & (t > da) & (suoi[id(a)] > 0.5)
                    nuove[id(a)] = np.where(vale[:, None], b.sposta(nuove[id(a)], campo, vale), nuove[id(a)])

        # in fondo, dove la piega del gomito la scopriva, la pelle rientra: il risvolto stretto la nasconde tutta
        for nome, _, a, _ in pezzi:
            if nome.startswith(mano):
                t, r, _ = b.cilindro(a["POSITION"].astype(float))
                entra_di = np.maximum(0.022 - t, 0) * 0.7
                nuove[id(a)] = b.porta(a["POSITION"].astype(float), r * (FONDO + (1 - FONDO) * sfuma(0.030, 0.066, t))) + entra_di[:, None] * b.x
        bracciale = None
        if lato == "L":
            dentro = riempi(pieno("w_bracciale", b, np.minimum), np.minimum)
            campo = np.minimum(liscia(sotto + 0.002 - dentro, 0.010, 10), 0.003)
            applica(("w_bracciale", "w_lacci.", "w_lacci_l"), campo)
            bracciale = (campo, dentro)
            fuori = riempi(pieno(("w_bracciale", "w_lacci."), b, np.maximum, nuove), np.maximum)
            inizio = T[np.isfinite(pieno("w_bracciale", b, np.maximum, nuove)).any(1)].min()
            print(f"bracciale: comincia a {inizio * 1000:.0f} mm, stretto fino a {-campo.min() * 1000:.0f} mm")
            sotto = np.maximum(sotto, liscia(fuori, 0.006, 8) + ARIA_BRACCIALE)
        dentro = liscia(riempi(pieno("w_giacca", b, np.minimum, base), np.minimum), 0.008, 10)
        fuori = liscia(riempi(pieno("w_giacca", b, np.maximum, base), np.maximum), 0.008, 10)
        orlo = T[(np.isfinite(pieno("w_giacca", b, np.minimum, base))).sum(1) > len(A) / 2].max()
        largo = np.maximum(fuori - dentro, 0.004)
        campo = (sotto, dentro, largo, np.minimum(largo, SPESSO + (PIEGHE - SPESSO) * (1 - sfuma(-0.02, 0.02, T))[:, None]))
        fermo = np.argmin(abs(T - BOCCA))
        sotto[:fermo] = sotto[fermo] + AGIO[lato] * (1 - sfuma(0.0, BOCCA, T[:fermo]))[:, None]
        cambia = (sotto + campo[3] - fuori) * stretta
        if os.environ.get("PROFILO"):
            for k in range(0, len(T), 4):
                print(f"{T[k] * 1000:5.0f} " + " ".join(f"{x * 1000:4.0f}" for x in fuori[k, ::9]), " poi ", " ".join(f"{x * 1000:4.0f}" for x in (fuori + cambia)[k, ::9]))
        print(f"risvolto {lato}: orlo a {orlo * 1000:.0f} mm, fuori rientra fino a {-cambia.min() * 1000:.0f} mm, esce fino a {cambia.max() * 1000:.0f} mm")
        for nome, _, a, _ in pezzi:
            if nome.startswith("w_giacca") or nome == "OmbraWren":
                ora, prima = nuove[id(a)], base[id(a)]
                if nome == "OmbraWren":  # la manica dell'ombra e' ogni punto fuori dalla fodera
                    t, r, ang = b.cilindro(prima)
                    manica = (suoi[id(a)] > 0.6) & (t < orlo + 0.004) & ((r > b.leggi(campo[1], t, ang) - 0.003) | (t < -0.02))
                    prima = np.where(manica[:, None], stringi(prima, t, suoi[id(a)]), prima)
                    ora = np.where(manica[:, None], prima, ora)
                t, r, ang = b.cilindro(prima)
                s, d, l, n = (b.leggi(x, t, ang) for x in campo)
                quanto = sfuma(ALTO, BOCCA, t) * (r < RAGGIO) * sfuma(0.2, 0.6, suoi[id(a)])
                if nome == "OmbraWren":
                    quanto = quanto * (r > d - 0.003) * (t < orlo + 0.004)
                poi = r + (s + np.clip((r - d) / l, -0.1, 1.15) * n - r) * quanto
                nuove[id(a)] = np.where(quanto[:, None] > 0, b.porta(prima, poi), ora)
                lega(a, (suoi[id(a)] > 0.6) & (t > -0.13) & (manica if nome == "OmbraWren" else r < RAGGIO), t, ossa, lato)
        if bracciale:
            ombra(*bracciale, orlo + 0.004)
    for nome, p, a, facce in pezzi:
        pos = a["POSITION"].astype(float)
        nuova = nuove[id(a)]
        mosso = np.linalg.norm(nuova - pos, axis=1)
        if mosso.max() < 1e-6:
            continue
        gemelli = np.unique(np.round(pos, 5), axis=0, return_inverse=True)[1].reshape(-1)
        da, poi = normali(pos, facce, gemelli), normali(nuova, facce, gemelli)
        vicini = mosso > 1e-6
        for k in ("NORMAL", "TANGENT"):
            if k in a:
                x = a[k].astype(float)
                x[vicini, :3] = gira(x[vicini, :3], da[vicini], poi[vicini])
                x[vicini, :3] /= np.maximum(np.linalg.norm(x[vicini, :3], axis=1), 1e-9)[:, None]
                p["attributes"][k] = g.aggiungi(j, dati, x.astype(a[k].dtype), j["accessors"][p["attributes"][k]]["type"], 34962)
        if nome.startswith("w_giacca") or nome == "OmbraWren":
            p["attributes"]["JOINTS_0"] = g.aggiungi(j, dati, a["JOINTS_0"], "VEC4", 34962)
            p["attributes"]["WEIGHTS_0"] = g.aggiungi(j, dati, a["WEIGHTS_0"], "VEC4", 34962)
            if a["WEIGHTS_0"].dtype != np.float32:
                j["accessors"][-1]["normalized"] = True
        p["attributes"]["POSITION"] = g.aggiungi(j, dati, nuova.astype(np.float32), "VEC3", 34962)
        print(f"{nome}: {vicini.sum()} punti, al massimo {mosso.max() * 1000:.0f} mm")
    pelle["inverseBindMatrices"] = g.aggiungi(j, dati, inv.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32), "MAT4", None)
    del j["bufferViews"][-1]["target"]
    g.salva(j, dati, esce)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
