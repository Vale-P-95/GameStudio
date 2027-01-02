"""Quanto spazio ha una barca nel molo vecchio: entrata, giro, attracco e uscita, provati in pianta con lo scafo in scala.

    python3 tools/blender/narrows_porto/zone/spazio_barche.py CARTELLA                  misure e mari di prova
    python3 tools/blender/narrows_porto/zone/spazio_barche.py CARTELLA rotta            dopo le misure: rotta_navi.json, per la prova in gioco

Le misure non toccano i dati del gioco: ogni pianta ricalcola fondale e onde con `ampliamento.mare()` in CARTELLA. Lo scafo si muove a remi
o a cavi, quindi puo' girare sul posto: e' il caso piu' favorevole. Serve numpy, scipy, shapely.
"""
import heapq
import importlib
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from shapely import affinity, contains_xy, distance, points
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ampliamento as A  # noqa: E402

DATI = A.DATI
MAREE = {"bassa viva": -1.47, "bassa morta": -0.98, "media": -0.40, "alta morta": 0.18, "alta viva": 0.67}
# lungo, largo, pescaggio a carico (m). Fonti in design/levels/narrows/barche-e-molo.md
BARCHE = {
    "pesca": (11.2, 2.5, 0.5),
    "cabotaggio": (14.0, 3.7, 0.9),
    "carico": (16.0, 4.8, 1.0),
    "cocca": (23.3, 7.6, 2.3),
    "nave 29 m": (29.0, 8.0, 3.5),
}
SOTTO, FIANCO = 0.3, 0.5  # acqua sotto la chiglia, aria per lato
PASSO, X0, X1, Z0, Z1 = 0.5, -45.0, 58.0, 8.0, 75.0
VERSI = 48
ARRIVO = 15.5  # dove si ferma il mezzo della cocca all'attracco (x)
# nome: accorcia il gancio di (m), sposta al largo di (m). Le tre proposte di D-146 e la loro tavola sono nella storia di questo file (commit 3e5fde4d).
PIANTE = {"adesso": dict(corto=0, largo=0), "prima di D-146": dict(corto=0, largo=-12, canale=[(-16, 42), (-8, 31.5), (1.5, 28.5), (9, 31.5), (14, 41)], mezzo=2.5, galla=[(24.4, 52.4), (20.6, 53.9)])}


def prepara(p):
    """I volumi di ampliamento.py con il gancio piu' corto o tutto il braccio spostato: la radice si allunga, il resto trasla."""
    importlib.reload(A)
    A.GANCIO = [A.GANCIO[0], (1.5, 45.3 + p["corto"])]
    A.molo()
    for q in A.pezzi:
        q["v"] = [(x, y, z + p["largo"] * (z > 18)) for x, y, z in q["v"]]
    if "canale" in p:
        A.CANALE, A.MEZZO_CANALE, A.DRAGATO = p["canale"], p["mezzo"], p.get("dragato", A.DRAGATO)
    A.ACCOSTO = [(x, z + p["largo"]) for x, z in A.ACCOSTO]
    return unary_union([Polygon([(x, z) for x, _y, z in q["v"][: len(q["v"]) // 2]]) for q in A.pezzi if q["materiale"] and q["v"][0][1] <= -2 and max(v[1] for v in q["v"]) > -1.9])


def galla(p):
    return [Point(x, z + p["largo"]).buffer(1.6) for x, z in p.get("galla", A.GALLEGGIANTI)]


def ormeggiate(p):
    """Due barche da pesca gia' ferme contro la radice, dove spostando il molo nasce un lato dritto: chi entra deve passarci accanto."""
    if p["largo"] < -4:
        return []
    dz = p["largo"]
    fianco = 2.3 + 0.4 + BARCHE["pesca"][1] / 2
    dove = [(46 - fianco, 28.5 + dz, 90), (42.4 - 0.868 * fianco, 42.3 + dz - 0.496 * fianco, 119.7)]
    return [affinity.translate(affinity.rotate(scafo(*BARCHE["pesca"][:2]), g, origin=(0, 0)), x, z) for x, z, g in dove]


def massi():
    fuori = []
    for q in json.loads((DATI / "zone_grigio.json").read_text())["pezzi"]:
        if q["nome"] in ("masso della spiaggia", "scoglio") and "vertici" in q:
            v = np.array(q["vertici"]).reshape(-1, 3)
            if not any(A._copre(q, x, z) for n, x, z in A.DATI_DI_GIOCO["toglie"] if n == q["nome"]):
                fuori.append(MultiPoint(v[:, [0, 2]][v[:, 1] > -2.5]).convex_hull)
    return unary_union(fuori)


def scafo(lungo, largo):
    t = np.linspace(-1, 1, 25)
    mezza = largo / 2 * np.where(t > 0.1, 1 - np.maximum((t - 0.1) / 0.9, 0) ** 2.2, 1 - 0.75 * np.maximum((-t - 0.2) / 0.8, 0) ** 2.5)
    return Polygon([*zip(t * lungo / 2, mezza), *zip(t[::-1] * lungo / 2, -mezza[::-1])])


X, Z = np.meshgrid(np.arange(X0, X1, PASSO) + PASSO / 2, np.arange(Z0, Z1, PASSO) + PASSO / 2)


def fondo(mare):
    return ndimage.map_coordinates(mare[..., 3], [Z + 150 - 0.5, X + 150 - 0.5], order=1)


def libere(chiuso, lungo, largo):
    """Per ogni verso, dove puo' stare il centro dello scafo."""
    n = int(lungo / 2 / PASSO) + 3
    c = np.arange(-n, n + 1) * PASSO
    gx, gz = np.meshgrid(c, c)
    fuori = []
    for k in range(VERSI):
        s = affinity.rotate(scafo(lungo, largo).buffer(FIANCO), 360 * k / VERSI, origin=(0, 0))
        m = contains_xy(s, gx, gz).astype(float)
        fuori.append(signal.fftconvolve(chiuso.astype(float), m[::-1, ::-1], mode="same") < 0.5)
    return np.array(fuori)


def prova(solido, bagnato, livello, barca, dz):
    """Entra dal largo fino all'attracco? Puo' girarsi dentro e uscire di prua?"""
    lungo, largo, pesca = barca
    chiuso = contains_xy(solido, X, Z) | (bagnato > livello - pesca - SOTTO)
    chiuso[[0, -1]] = True
    chiuso[:, -1] = True
    lib = libere(chiuso, lungo, largo)
    zone, _ = ndimage.label(np.concatenate([lib, lib]))  # due giri: il verso 0 tocca l'ultimo
    a, b = zone[:VERSI], zone[VERSI:]
    capi = {}

    def capo(i):
        while capi.get(i, i) != i:
            i = capi[i]
        return i

    for i, j in set(zip(a[lib].tolist(), b[lib].tolist())):
        i, j = capo(i), capo(j)
        if i != j:
            capi[i] = j
    mappa = np.array([capo(i) for i in range(zone.max() + 1)])
    a = mappa[a]
    via = a[:, int((60 - Z0) / PASSO), int((-28 - X0) / PASSO)]
    dal_largo = np.isin(a, [v for v in via if v]) & lib
    # attracco: fianco al braccio di ponente, entro un metro e mezzo dai parabordi
    d = math.atan2(-2, 15)
    muro = LineString([(7, 61 - 2.3 + dz), (22, 59 - 2.3 + dz)])
    vicino = distance(points(X, Z), muro) < largo / 2 + FIANCO + 1.6
    attracchi = [k for k in range(VERSI) if abs(math.sin(2 * math.pi * k / VERSI - d)) < 0.14]
    dentro = (X > 3.5) & (X < 36) & (Z < 58 + dz)
    fermo = dal_largo[attracchi] & vicino & dentro
    giro = dal_largo.all(0) & dentro
    return {"attracca": bool(fermo.any()), "gira": bool(giro.any()), "pose": lib, "via": dal_largo, "fermo": fermo, "attracchi": attracchi, "giro": giro}


def cerchio(solido, bagnato, livello, pesca, dz):
    """Il cerchio piu' grande libero dentro il bacino, con l'acqua che serve."""
    chiuso = contains_xy(solido, X, Z) | (bagnato > livello - pesca - SOTTO)
    d = ndimage.distance_transform_edt(~chiuso) * PASSO
    d[(X < 3.5) | (X > 40) | (Z > 58 + dz)] = 0
    i = np.unravel_index(d.argmax(), d.shape)
    return 2 * float(d.max()), float(X[i]), float(Z[i])


def soglia(solido, bagnato, barca, dz):
    """Il mare piu' basso (m, a passi di 5 cm) con cui la barca arriva all'attracco; None se non ci arriva mai."""
    livelli = np.arange(-1.47, 0.68, 0.05)
    if not prova(solido, bagnato, livelli[-1], barca, dz)["attracca"]:
        return None
    a, b = -1, len(livelli) - 1
    while b - a > 1:
        m = (a + b) // 2
        a, b = (a, m) if prova(solido, bagnato, livelli[m], barca, dz)["attracca"] else (m, b)
    return float(livelli[b])


def tempo(livello):
    """Parte del tempo in cui il mare sta sopra `livello` (piano-maree)."""
    t = np.arange(0, 24 * 30, 0.05)
    return float((-0.40 + 0.822 * np.cos(2 * np.pi * t / 12.42) + 0.245 * np.cos(2 * np.pi * t / 12) >= livello).mean())


def main(cartella, nomi=None):
    """`ampliamento.mare()` lascia modificato il modulo del mare: ogni pianta gira in un processo suo."""
    if not nomi:
        processi = [subprocess.Popen([sys.executable, __file__, str(cartella), n]) for n in PIANTE]
        sys.exit(max(p.wait() for p in processi))
    cartella = Path(cartella)
    sassi, fuori = massi(), {}
    for nome, p in PIANTE.items():
        if nomi and nome not in nomi:
            continue
        c = cartella / nome.replace(" ", "_")
        c.mkdir(parents=True, exist_ok=True)
        molo = prepara(p)
        for f in ("zone_grigio.json", "zone_mare.bin", "zone_sponde.bin"):
            shutil.copy(DATI / f, c)
        A.DATI = c
        if not (c / "ampliamento_mare.bin").exists():
            A.mare()
        mare = np.frombuffer((c / "ampliamento_mare.bin").read_bytes(), "<f2").reshape(256, 256, 4).astype(float)
        dz = p["largo"]
        onda = {q: round(float(mare[int(z + 150), int(x + 150), 1]), 2) for q, (x, z) in {"attracco": (14, 55 + dz), "gancio, dentro": (6, 52 + dz), "varco": (24, 52 + dz), "fuori": (14, 70 + dz), "riva": (10, 21)}.items()}
        punta = molo.intersection(Polygon([(-8, 20), (4.2, 20), (4.2, 72 + dz), (-8, 72 + dz)]))
        letto, solido = fondo(mare), unary_union([molo, sassi, *galla(p), *ormeggiate(p)])
        riga = {"imbocco": round(punta.distance(sassi), 1), "onda": onda, "fondo attracco": round(float(mare[int(205 + dz), 164, 3]), 2), "barche": {}}
        for b, m in BARCHE.items():
            riga["barche"][b] = {}
            y = soglia(solido, letto, m, dz)
            riga.setdefault("entra", {})[b] = 0 if y is None else round(100 * tempo(y - 0.01 if y > -1.46 else -9))
            for q, y in MAREE.items():
                r = prova(solido, letto, y, m, dz)
                riga["barche"][b][q] = {"attracca": r["attracca"], "gira": r["gira"], "cerchio": round(cerchio(solido, letto, y, m[2], dz)[0], 1)}
        fuori[nome] = riga
        print(nome, riga["imbocco"], onda, riga["fondo attracco"], "entra (% del tempo):", riga["entra"])
        for b, r in riga["barche"].items():
            print("   ", f"{b:11s}", "  ".join(f"{q}: {'A' if v['attracca'] else '-'}{'G' if v['gira'] else '-'} {v['cerchio']:.0f}" for q, v in r.items()))
    (cartella / ("misure_" + "_".join(n.replace(" ", "-") for n in fuori) + ".json")).write_text(json.dumps(fuori, ensure_ascii=False, indent=1))


def rotta(r, arrivo=None, verso=1):
    """Con `verso` -1 la prua guarda fuori: letta al contrario e' la via per uscire di prua.

    La via piu' comoda dal largo all'attracco fra le pose libere: caselle di mezzo metro, 24 versi, prua avanti dove si puo'."""
    lib = r["pose"][::2]
    chiusi = ndimage.distance_transform_edt(lib.any(0)) * PASSO
    meta = np.zeros(lib.shape, bool)
    for k, f in zip(r["attracchi"], r["fermo"]):
        if k % 2 == 0:
            meta[k // 2] = f
    if arrivo is not None:
        meta &= np.abs(X - arrivo) < 1.1
    if not meta.any():
        return None
    via = (21 if verso > 0 else 9, int((60 - Z0) / PASSO), int((-24 - X0) / PASSO))  # a sud-ovest, prua a nord-est
    costi, da, coda = {via: 0.0}, {}, [(0.0, via)]
    while coda:
        c, n = heapq.heappop(coda)
        if c > costi[n]:
            continue
        if meta[n]:
            fuori = [n]
            while fuori[-1] in da:
                fuori.append(da[fuori[-1]])
            return [(X[0][i], Z[:, 0][j], 15 * k) for k, j, i in fuori[::-1]]
        k, j, i = n
        vicini = [((k + d) % 24, j, i, 0.9) for d in (-1, 1)]
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                if dj or di:
                    storto = 1 - verso * math.cos(math.atan2(dj, di) - math.radians(15 * k))
                    vicini.append((k, j + dj, i + di, PASSO * math.hypot(dj, di) * (1 + 2.5 * storto)))
        for k2, j2, i2, passo in vicini:
            if 0 <= j2 < lib.shape[1] and 0 <= i2 < lib.shape[2] and lib[k2, j2, i2]:
                v = c + passo * (1 + 2.0 / (1 + chiusi[j2, i2]))
                if v < costi.get((k2, j2, i2), 1e9) - 1e-9:
                    costi[k2, j2, i2] = v
                    da[k2, j2, i2] = n
                    heapq.heappush(coda, (v, (k2, j2, i2)))
    return None


PROVA = DATI / "rotta_navi.json"


def scrivi_rotta(cartella):
    """Per la prova in gioco (test_narrows_wider_walk.gd): le pose della cocca che entra con la bassa viva e, con l'alta viva, si gira dentro."""
    nome, p = next(iter(PIANTE.items()))
    molo, lungo = prepara(p), BARCHE["cocca"]
    letto = fondo(np.frombuffer((Path(cartella) / nome.replace(" ", "_") / "ampliamento_mare.bin").read_bytes(), "<f2").reshape(256, 256, 4).astype(float))
    solido = unary_union([molo, massi(), *galla(p), *ormeggiate(p)])
    basso, alto = (prova(solido, letto, MAREE[m], lungo, p["largo"]) for m in ("bassa viva", "alta viva"))
    entrata = rotta(basso, ARRIVO)
    giri = np.argwhere(alto["giro"])
    comodo = ndimage.distance_transform_edt(alto["giro"])[tuple(giri.T)]
    j, i = giri[comodo.argmax()]
    li = {**alto, "attracchi": range(VERSI), "fermo": (np.hypot(X - X[0][i], Z - Z[:, 0][j]) < 0.1) & alto["via"]}

    def tappe(via):
        return [[round(float(v), 2) for v in q] for q in via]

    fuori = {"generato_da": "tools/blender/narrows_porto/zone/spazio_barche.py rotta", "nave": lungo, "bassa": MAREE["bassa viva"], "alta": MAREE["alta viva"], "sotto": SOTTO,
             "giro": [float(X[0][i]), float(Z[:, 0][j])], "entrata": tappe(entrata), "al_giro": tappe(rotta(li)), "uscita": tappe(rotta(li, verso=-1)[::-1])}
    PROVA.write_text(json.dumps(fuori, separators=(",", ":")))
    print("entrata", len(entrata), "pose, fino a", entrata[-1], "; si gira in", fuori["giro"])


if __name__ == "__main__":
    if sys.argv[2:3] == ["rotta"]:
        scrivi_rotta(sys.argv[1])
    else:
        main(sys.argv[1], sys.argv[2:])
