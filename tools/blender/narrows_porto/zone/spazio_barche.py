"""Quanto spazio ha una barca nel molo vecchio: entrata, giro, attracco e uscita, provati in pianta con lo scafo in scala.

    python3 tools/blender/narrows_porto/zone/spazio_barche.py CARTELLA                  misure e mari di prova
    python3 tools/blender/narrows_porto/zone/spazio_barche.py CARTELLA tavola FOTO.jpg  la pianta con le barche, dopo le misure

Non tocca i dati del gioco: ogni pianta ricalcola fondale e onde con `ampliamento.mare()` in CARTELLA. Lo scafo si muove a remi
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
# nome: accorcia il gancio di (m), sposta al largo di (m), canale (asse, mezza larghezza), accosto
MASSI_A_GALLA = [(24.4, 40.4), (20.6, 41.9)]  # i due massi appesi alle botti (ampliamento.GALLEGGIANTI), 3 x 2,2 m
OLTRE_IL_VARCO = [(32.0, 36.8), (35.2, 35.0)]  # gli stessi due, dall'altra parte del varco: liberano l'accosto
PIANTE = {
    "oggi": dict(corto=0, largo=0),
    "oggi, fondo largo": dict(corto=0, largo=0, canale=[(-16, 40), (-8, 32), (1.5, 29), (11, 32), (14, 41)], mezzo=4.5, dragato=-3.2, galla=OLTRE_IL_VARCO),
    "gancio 8 m": dict(corto=8, largo=0, canale=[(-16, 40), (-6, 33), (4, 31.5), (12, 36)], mezzo=5.0, galla=OLTRE_IL_VARCO),
    "senza gancio": dict(corto=16, largo=0, canale=[(-16, 40), (-6, 34), (4, 33), (12, 37)], mezzo=6.0, galla=OLTRE_IL_VARCO),
    "al largo 8 m": dict(corto=0, largo=8, canale=[(-16, 46), (-8, 36), (1.5, 31.5), (12, 35), (16, 44)], mezzo=5.5, galla=OLTRE_IL_VARCO),
    "al largo 12 m": dict(corto=0, largo=12, canale=[(-16, 46), (-8, 37), (1.5, 33.5), (12, 37), (16, 47)], mezzo=7.0, galla=OLTRE_IL_VARCO),
}


def prepara(p):
    """I volumi di ampliamento.py con il gancio piu' corto o tutto il braccio spostato: la radice si allunga, il resto trasla."""
    importlib.reload(A)
    A.GANCIO = [A.GANCIO[0], (1.5, 33.3 + p["corto"])]
    if p["corto"] >= 16:
        A.GANCIO = None
    gancio = A.GANCIO
    if gancio is None:
        A.GANCIO = [(1.5, 46.5), (1.5, 46.0)]
    A.molo()
    for q in A.pezzi:
        q["v"] = [(x, y, z + p["largo"] * (z > 18)) for x, y, z in q["v"]]
    if "canale" in p:
        A.CANALE, A.MEZZO_CANALE, A.DRAGATO = p["canale"], p["mezzo"], p.get("dragato", A.DRAGATO)
    A.ACCOSTO = [(x, z + p["largo"]) for x, z in A.ACCOSTO]
    return unary_union([Polygon([(x, z) for x, _y, z in q["v"][: len(q["v"]) // 2]]) for q in A.pezzi if q["materiale"] and q["v"][0][1] <= -2 and max(v[1] for v in q["v"]) > -1.9])


def galla(p):
    return [Point(x, z + p["largo"]).buffer(1.6) for x, z in p.get("galla", MASSI_A_GALLA)]


def ormeggiate(p):
    """Due barche da pesca gia' ferme contro la radice, dove spostando il molo nasce un lato dritto: chi entra deve passarci accanto."""
    if p["largo"] < 8:
        return []
    dz = p["largo"]
    fianco = 2.3 + 0.4 + BARCHE["pesca"][1] / 2
    dove = [(46 - fianco, 16.5 + dz, 90), (42.4 - 0.868 * fianco, 30.3 + dz - 0.496 * fianco, 119.7)]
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
    muro = LineString([(7, 49 - 2.3 + dz), (22, 47 - 2.3 + dz)])
    vicino = distance(points(X, Z), muro) < largo / 2 + FIANCO + 1.6
    attracchi = [k for k in range(VERSI) if abs(math.sin(2 * math.pi * k / VERSI - d)) < 0.14]
    dentro = (X > 3.5) & (X < 36) & (Z < 46 + dz)
    fermo = dal_largo[attracchi] & vicino & dentro
    giro = dal_largo.all(0) & dentro
    return {"attracca": bool(fermo.any()), "gira": bool(giro.any()), "pose": lib, "via": dal_largo, "fermo": fermo, "attracchi": attracchi, "giro": giro}


def cerchio(solido, bagnato, livello, pesca, dz):
    """Il cerchio piu' grande libero dentro il bacino, con l'acqua che serve."""
    chiuso = contains_xy(solido, X, Z) | (bagnato > livello - pesca - SOTTO)
    d = ndimage.distance_transform_edt(~chiuso) * PASSO
    d[(X < 3.5) | (X > 40) | (Z > 46 + dz)] = 0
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
        onda = {q: round(float(mare[int(z + 150), int(x + 150), 1]), 2) for q, (x, z) in {"attracco": (14, 43 + dz), "gancio, dentro": (6, 40 + dz), "varco": (24, 40 + dz), "fuori": (14, 58 + dz), "riva": (10, 21)}.items()}
        punta = molo.intersection(Polygon([(-8, 20), (4.2, 20), (4.2, 60 + dz), (-8, 60 + dz)]))
        letto, solido = fondo(mare), unary_union([molo, sassi, *galla(p), *ormeggiate(p)])
        riga = {"imbocco": round(punta.distance(sassi), 1), "onda": onda, "fondo attracco": round(float(mare[int(193 + dz), 164, 3]), 2), "barche": {}}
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


def rotta(r, arrivo=None):
    """La via piu' comoda dal largo all'attracco fra le pose libere: caselle di mezzo metro, 24 versi, prua avanti dove si puo'."""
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
    via = (21, int((60 - Z0) / PASSO), int((-24 - X0) / PASSO))  # a sud-ovest, prua a nord-est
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
                    storto = 1 - math.cos(math.atan2(dj, di) - math.radians(15 * k))
                    vicini.append((k, j + dj, i + di, PASSO * math.hypot(dj, di) * (1 + 2.5 * storto)))
        for k2, j2, i2, passo in vicini:
            if 0 <= j2 < lib.shape[1] and 0 <= i2 < lib.shape[2] and lib[k2, j2, i2]:
                v = c + passo * (1 + 2.0 / (1 + chiusi[j2, i2]))
                if v < costi.get((k2, j2, i2), 1e9) - 1e-9:
                    costi[k2, j2, i2] = v
                    da[k2, j2, i2] = n
                    heapq.heappush(coda, (v, (k2, j2, i2)))
    return None


COLORI = {"pesca": "#f2c14e", "cabotaggio": "#f08a4b", "carico": "#e4572e", "cocca": "#7b2d8b", "nave 29 m": "#444444"}
NOMI = {"pesca": "barca da pesca", "cabotaggio": "barca di costa", "carico": "piccola nave da carico", "cocca": "cocca", "nave 29 m": "nave del relitto"}


def tavola(cartella, uscita):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Polygon as Toppa

    plt.rcParams["font.family"] = "DejaVu Sans"
    cartella = Path(cartella)
    inchiostro = "#14252b"
    acqua = LinearSegmentedColormap.from_list("a", ["#2f7f93", "#64b0bd", "#a9d8d9", "#e6dcb4"])
    sassi = massi()
    carte = [
        ("oggi", "OGGI, com'è modellato", "cabotaggio", None),
        ("oggi, fondo largo", "A. Stesso molo, solo barche piccole", "carico", None),
        ("gancio 8 m", "B. Gancio lungo la metà (8 m)", "cocca", None),
        ("al largo 12 m", "C. Stesso molo, 12 m più al largo", "cocca", 15.5),
    ]
    figura = plt.figure(figsize=(20, 21), facecolor="#f4efe3")
    figura.text(0.03, 0.982, "Molo vecchio: quanto spazio hanno le barche", fontsize=27, weight="bold", color=inchiostro, va="center")
    figura.text(0.03, 0.9575, "Pianta vista dall'alto, nord in su, con la marea a metà. Barche in scala. I contorni leggeri sono le posizioni della barca mentre entra, a remi o tirata con i cavi.\nTratteggio: fin dove si ritira il mare con la marea più bassa. Cerchi marroni: i due massi appesi alle botti, che oggi occupano metà dell'attracco.", fontsize=13, color=inchiostro, va="center")
    for n, (nome, titolo, barca, arrivo) in enumerate(carte):
        p = PIANTE[nome]
        molo, dz = prepara(p), p["largo"]
        mare = np.frombuffer((cartella / nome.replace(" ", "_") / "ampliamento_mare.bin").read_bytes(), "<f2").reshape(256, 256, 4).astype(float)
        letto = fondo(mare)
        dati = json.loads((cartella / f"misure_{nome.replace(' ', '-')}.json").read_text())[nome]
        asse = figura.add_axes((0.03 + 0.485 * (n % 2), 0.642 - 0.315 * (n // 2), 0.455, 0.285))
        asse.set_title(titolo, fontsize=18, weight="bold", loc="left", color=inchiostro, pad=8)
        asse.set_facecolor("#2f7f93")
        prof = np.clip(MAREE["media"] - letto, -0.3, 5.2)
        asse.contourf(X, Z, -prof, levels=[-5.2, -4.4, -3.6, -2.8, -2, -1.2, -0.6, 0, 0.3], cmap=acqua, extend="both")
        asse.contour(X, Z, letto, levels=[MAREE["bassa viva"]], colors="white", linewidths=1.3, linestyles="--")

        def disegna(g, riempi, bordo="#2b2620", z=3, peso=0.8, **k):
            for q in getattr(g, "geoms", [g]):
                if q.geom_type == "Polygon":
                    asse.add_patch(Toppa(np.array(q.exterior.coords), facecolor=riempi, edgecolor=bordo, linewidth=peso, zorder=z, **k))

        for q in A.pezzi:
            if q["materiale"] and q["v"][0][1] <= -2:
                disegna(Polygon([(x, z) for x, _y, z in q["v"][: len(q["v"]) // 2]]), {"roccia": "#8d8678", "muro": "#b9ab8c"}.get(q["materiale"], "#e2d6b8"), z=3 if q["materiale"] == "roccia" else 4, peso=0.3)
        disegna(sassi, "#8d8678")
        asse.add_patch(Toppa([(-2, 0), (47, 0), (47, 16), (-2, 16)], facecolor="#e8d9a8", zorder=1))
        for g in galla(p):
            disegna(g, "#9a6b3f", z=5)
        for g in ormeggiate(p):
            disegna(g, COLORI["pesca"], z=6)
        solido = unary_union([molo, sassi, *galla(p), *ormeggiate(p)])
        esito = prova(solido, letto, MAREE["media"], BARCHE[barca], dz)
        via = rotta(esito, arrivo)
        pose, fine = via, COLORI[barca]
        if nome.startswith("oggi"):  # la cocca all'imbocco: con la marea a meta' non passa
            g = affinity.translate(affinity.rotate(scafo(*BARCHE["cocca"][:2]), -18, origin=(0, 0)), -17, 33.5)
            disegna(g, "none", bordo="#c1121f", z=8, peso=2.6)
            asse.text(-17, 33.5, "cocca:\nnon entra", color="#c1121f", fontsize=13, weight="bold", ha="center", va="center", zorder=10, bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=2))
        ultimo = None
        for i, (x, z, g) in enumerate(pose):
            vero = affinity.translate(affinity.rotate(scafo(*BARCHE[barca][:2]), g, origin=(0, 0)), x, z)
            if i == len(pose) - 1:
                disegna(vero, fine, z=8, peso=1.6)
            elif ultimo is None or math.hypot(x - ultimo[0], z - ultimo[1]) > 7 and math.hypot(x - pose[-1][0], z - pose[-1][1]) > 3:
                disegna(vero, "none", bordo="white", z=7, peso=1.4, alpha=0.9)
                ultimo = (x, z, g)
        if via:
            asse.plot([q[0] for q in via], [q[1] for q in via], color=fine, lw=3, zorder=7)
        asse.text(pose[-1][0], pose[-1][1], NOMI[barca], color="white", fontsize=11.5, weight="bold", ha="center", va="center", zorder=10, bbox=dict(facecolor=inchiostro, edgecolor="none", alpha=0.75, pad=2))
        punta = molo.intersection(Polygon([(-8, 20), (4.2, 20), (4.2, 60 + dz), (-8, 60 + dz)]))
        zp = punta.bounds[1]
        xm = 2.6
        za = zp - dati["imbocco"]
        asse.annotate("", (xm, zp), (xm, za), arrowprops=dict(arrowstyle="<->", color="#c1121f", lw=2.6), zorder=9)
        asse.text(xm - 0.8, (zp + za) / 2, f"{dati['imbocco']:.0f} m", color="#c1121f", fontsize=16, weight="bold", ha="right", va="center", zorder=10, bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=2))
        asse.set_xlim(-32, 56)
        asse.set_ylim(69.5, 10)
        asse.set_aspect("equal")
        asse.set_xticks([])
        asse.set_yticks([])
        asse.plot([40, 50], [67, 67], color="white", lw=4)
        asse.text(45, 65.6, "10 m", color="white", ha="center", fontsize=12, weight="bold")
        asse.annotate("onde", (-22, 24), (-31, 26.2), color="white", fontsize=13, weight="bold", arrowprops=dict(arrowstyle="->", color="white", lw=2.4), va="center")
    # confronto
    misure = [json.loads((cartella / f"misure_{c[0].replace(' ', '-')}.json").read_text())[c[0]] for c in carte]

    def entra(m, b):
        q = m["entra"][b]
        return "no" if not q else "sì, sempre" if q >= 99 else f"sì, {q}% del tempo"

    def gira(m, b):
        q = [n for n, v in m["barche"][b].items() if v["gira"] and v["attracca"]]
        return "no" if not q else "sempre" if len(q) == 5 else "con l'acqua alta" if "media" not in q else "non nelle basse"

    righe = [
        ("Larghezza dell'imbocco", [f"{m['imbocco']:.0f} m" for m in misure]),
        ("Cerchio libero per girarsi, marea a metà", [f"{m['barche']['carico']['media']['cerchio']:.0f} m" for m in misure]),
        ("Pesca e costa attraccano", [entra(m, "cabotaggio") for m in misure]),
        ("Piccola nave da carico attracca", [entra(m, "carico") for m in misure]),
        ("Cocca attracca", [entra(m, "cocca") for m in misure]),
        ("Cocca si gira dentro", [gira(m, "cocca") for m in misure]),
        ("Onda all'attracco, per 1 m al largo", [f"{100 * m['onda']['attracco']:.0f} cm" for m in misure]),
        ("Lavoro sul modello del molo", ["", "nessuno: solo fondale\ne i due massi sulle botti", "gancio e segnale\nda rifare", "si rigenera con 12 m\ndi muro in più"]),
    ]
    t = figura.add_axes((0.03, 0.125, 0.94, 0.185))
    t.axis("off")
    t.set_xlim(0, 1)
    t.set_ylim(len(righe) + 1, 0)
    colonne = (0.335, 0.5, 0.675, 0.85)
    for x, n in zip(colonne, ("Oggi", "A. Solo barche piccole", "B. Gancio a metà", "C. 12 m più al largo")):
        t.text(x, 0.5, n, fontsize=14.5, weight="bold", color=inchiostro, va="center")
    for i, (voce, valori) in enumerate(righe):
        t.axhline(i + 1, color="#c9bfa8", lw=1)
        t.text(0, i + 1.5, voce, fontsize=14, color=inchiostro, va="center")
        for x, v in zip(colonne, valori):
            t.text(x, i + 1.5, v, fontsize=12 if "\n" in v else 14, color="#c1121f" if v == "no" else inchiostro, weight="bold" if v == "no" else "normal", va="center", linespacing=1.0)
    # le barche, in scala fra loro
    f = figura.add_axes((0.03, 0.012, 0.94, 0.1))
    f.axis("off")
    f.set_aspect("equal")
    x = 0
    for b in ("pesca", "cabotaggio", "carico", "cocca"):
        lungo, largo, pesca = BARCHE[b]
        f.add_patch(Toppa(np.array(affinity.translate(scafo(lungo, largo), x + lungo / 2, 0).exterior.coords), facecolor=COLORI[b], edgecolor="#2b2620"))
        misura = f"{lungo:.0f} x {largo:.1f} m, pesca {pesca:.1f} m".replace(".", ",")
        f.text(x + lungo + 1, 0, f"{NOMI[b].capitalize()}\n{misura}" + (" (stima)" if b in ("cocca", "cabotaggio") else ""), fontsize=12.5, color=inchiostro, va="center")
        x += lungo + 29
    f.set_xlim(0, x)
    f.set_ylim(-5, 5)
    figura.savefig(uscita, dpi=100)
    plt.close(figura)


if __name__ == "__main__":
    if sys.argv[2:3] == ["tavola"]:
        tavola(sys.argv[1], sys.argv[3])
    else:
        main(sys.argv[1], sys.argv[2:])
