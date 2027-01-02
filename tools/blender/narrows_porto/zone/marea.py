"""Maree del porto: misure, mappe e sezioni (design/levels/narrows/maree.md).

    python3 tools/blender/narrows_porto/zone/marea.py CARTELLA

Serve numpy, scipy e matplotlib, e i modelli di bassa quota già presi dalla cache LFS. Legge i
modelli finiti, il grigio e il fondale; non cambia niente del gioco. Scrive in CARTELLA le tavole e
`misure.json`. Le costanti della marea sono le stesse di prototypes/maree/tide.gd.
"""

import json
import math
import struct
import sys
from pathlib import Path

import matplotlib
import numpy as np
from scipy import ndimage

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

RADICE = Path(__file__).resolve().parents[4]
DATI = RADICE / "src/levels/narrows_porto/data"
MODELLI = RADICE / "assets/art/environments"
# Due maree vere sommate: la luna (12,42 ore) e il sole (12 ore). Quando battono insieme è marea viva.
# Ampiezze misurate dal mareografo di Lymington, sullo stretto fra l'isola di Wight e la costa.
MEDIO, LUNA, SOLE = -0.4, 0.822, 0.245  # m
ORE_LUNA, ORE_SOLE, PRIMA_ALTA = 12.4206, 12.0, 18.75  # h; l'alta viva del giorno 0
OGGI = -0.3
BASSA_VIVA, ALTA_VIVA = MEDIO - LUNA - SOLE, MEDIO + LUNA + SOLE
BASSA_MORTA, ALTA_MORTA = MEDIO - LUNA + SOLE, MEDIO + LUNA - SOLE
CORSA, ANNEGA = 0.55, 1.2  # m: TOO_DEEP_TO_RUN in harbour_sea.gd, DROWNS in narrows_porto.gd
CELLA, X0, X1, Z0, Z1 = 0.5, -70.0, 64.0, -70.0, 62.0
TIPI = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
QUANTI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def livello(ora):
    """Quota del mare (m) a `ora`, in ore dal giorno 0 a mezzanotte."""
    t = np.asarray(ora, float) - PRIMA_ALTA
    return MEDIO + LUNA * np.cos(2 * np.pi * t / ORE_LUNA) + SOLE * np.cos(2 * np.pi * t / ORE_SOLE)


def triangoli(percorso):
    """{nome del nodo: triangoli nel mondo} di un GLB non compresso."""
    dati = Path(percorso).read_bytes()
    if len(dati) < 1000:
        raise SystemExit(f"manca il modello vero (è un puntatore LFS): {percorso}")
    n = struct.unpack("<I", dati[12:16])[0]
    j, corpo = json.loads(dati[20 : 20 + n]), dati[28 + n :]

    def leggi(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        tipo, quanti = np.dtype(TIPI[a["componentType"]]), QUANTI[a["type"]]
        passo = v.get("byteStride", 0) or tipo.itemsize * quanti
        da = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        r = np.ndarray((a["count"], quanti), tipo, corpo, da, (passo, tipo.itemsize)).astype(float)
        return r / np.iinfo(tipo).max if a.get("normalized") else r

    def posa(nodo):
        m = np.eye(4)
        if "matrix" in nodo:
            return np.array(nodo["matrix"]).reshape(4, 4).T
        x, y, z, w = nodo.get("rotation", [0, 0, 0, 1])
        giro = np.array(
            [
                [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
            ]
        )
        m[:3, :3] = giro * nodo.get("scale", [1, 1, 1])
        m[:3, 3] = nodo.get("translation", [0, 0, 0])
        return m

    fuori = {}

    def scendi(i, sopra):
        nodo = j["nodes"][i]
        m = sopra @ posa(nodo)
        if "mesh" in nodo:
            pezzi = []
            for p in j["meshes"][nodo["mesh"]]["primitives"]:
                v = leggi(p["attributes"]["POSITION"]) @ m[:3, :3].T + m[:3, 3]
                ordine = leggi(p["indices"])[:, 0].astype(int) if "indices" in p else np.arange(len(v))
                pezzi.append(v[ordine].reshape(-1, 3, 3))
            fuori[nodo.get("name", "?")] = np.concatenate(pezzi)
        for c in nodo.get("children", []):
            scendi(c, m)

    for r in j["scenes"][j.get("scene", 0)]["nodes"]:
        scendi(r, np.eye(4))
    return fuori


def mare(nome):
    return np.frombuffer((DATI / nome).read_bytes(), "<f2").reshape(256, 256, 4)[..., 3].astype(float)


def stendi(quote, tri):
    """Alza la griglia al punto più alto di ogni triangolo, per campioni fitti un quarto di metro."""
    lati = np.linalg.norm(tri - np.roll(tri, 1, 1), axis=2).max(1)
    for n in (1, 2, 4, 8, 16, 32, 64, 128, 256):
        scelti = tri[(lati > 0.25 * n / 2) & (lati <= 0.25 * n)] if n > 1 else tri[lati <= 0.25]
        if not len(scelti):
            continue
        a, b = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n)
        buoni = a + b <= 1.0001
        a, b = a[buoni], b[buoni]
        for blocco in np.array_split(scelti, max(1, len(scelti) * len(a) // 2_000_000)):
            p = (
                blocco[:, None, 0] * (1 - a - b)[None, :, None]
                + blocco[:, None, 1] * a[None, :, None]
                + blocco[:, None, 2] * b[None, :, None]
            ).reshape(-1, 3)
            i = ((p[:, 0] - X0) / CELLA).astype(int)
            k = ((p[:, 2] - Z0) / CELLA).astype(int)
            ok = (p[:, 0] >= X0) & (p[:, 2] >= Z0) & (i < quote.shape[1]) & (k < quote.shape[0])
            np.maximum.at(quote, (k[ok], i[ok]), p[ok, 1])


def terreno():
    """Quota più alta di terra, roccia e pietra per casella; il fondale dove non c'è altro."""
    x = np.arange(X0 + CELLA / 2, X1, CELLA)
    z = np.arange(Z0 + CELLA / 2, Z1, CELLA)
    gx, gz = np.meshgrid(x, z)
    fondo = mare("zone_mare.bin")
    quote = ndimage.map_coordinates(fondo, [gz + 149.5, gx + 149.5], order=1)
    scelta = {
        "narrows_porto/secca_terra.glb": ("secca_", "spiaggia_"),
        "narrows_porto/secca.glb": ("Assito",),
        "narrows_porto/pontile.glb": ("Assi",),
        "narrows_porto/relitto.glb": ("Poppa", "Prua", "Stiva", "Specchio", "Rampa"),
        "narrows_porto/riva_scivolo.glb": ("Riva",),
        "narrows_porto/banchina.glb": ("Banchina",),
        "narrows_porto/cengia.glb": ("Roccia", "Muro", "Scala", "Terrazza", "Fronte"),
        "narrows_porto/discesa.glb": ("Rupe", "Rampa", "Ponente", "Levante"),
        "narrows_riva/riva_porto.glb": ("spiaggia", "rupe_", "muro_"),
    }
    for nome, inizi in scelta.items():
        for nodo, tri in triangoli(MODELLI / nome).items():
            if nodo.startswith(inizi):
                stendi(quote, tri)
    # dentro le rupi e le case i modelli sono vuoti: ciò che il mare aperto non tocca è terra
    zone, _ = ndimage.label(quote < -1.0)
    quote[(quote < -1.0) & (zone != zone[0, 0])] = 3.5
    return x, z, quote


def barca_a_galla():
    """Immersione a cui la barca sotto la gru galleggia, dai tagli del suo scafo."""
    tri = triangoli(MODELLI / "narrows_porto/barche.glb")["BarcaVela"]
    lati = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    passo = 0.02
    volume, tavola = 0.0, []
    stazioni = np.arange(4.5, 11.5, 0.25)
    puntelli = [(6.0, 7.1), (9.1, 10.2)]  # m in x: qui lo scafo si legge fra un puntello e l'altro
    for y in np.arange(0.38, 1.6, passo):
        a, b = lati[:, 0], lati[:, 1]
        taglia = (a[:, 1] - y) * (b[:, 1] - y) < 0
        a, b = a[taglia], b[taglia]
        p = a + (b - a) * ((y - a[:, 1]) / (b[:, 1] - a[:, 1]))[:, None]
        larghi = []
        for s in stazioni:
            q = p[(p[:, 0] >= s) & (p[:, 0] < s + 0.25)]
            coperto = any(s + 0.25 > u and s < v for u, v in puntelli)
            larghi.append(np.nan if coperto else (np.ptp(q[:, 2]) if len(q) > 1 else 0.0))
        larghi = np.array(larghi)
        buchi = np.isnan(larghi)
        larghi[buchi] = np.interp(stazioni[buchi], stazioni[~buchi], larghi[~buchi])
        volume += larghi.sum() * 0.25 * passo
        tavola.append((y + passo, volume))
    return tavola


def classi(quote, acqua):
    """0 asciutto, 1 si corre, 2 si cammina piano, 3 troppo fondo."""
    prof = acqua - quote
    return np.select([prof <= 0.02, prof < CORSA, prof < ANNEGA], [0, 1, 2], 3)


COLORI = ["#e9dfcb", "#b7d3f6", "#5598e7", "#184f95"]
NOMI = ["asciutto", "acqua fino a 55 cm: si corre", "55-120 cm: si cammina piano", "oltre 120 cm: non si passa"]


def mappe(x, z, quote, cartella):
    stati = [
        ("Bassa viva", BASSA_VIVA), ("Bassa morta", BASSA_MORTA), ("Oggi nel gioco", OGGI),
        ("Alta morta", ALTA_MORTA), ("Alta viva", ALTA_VIVA),
    ]
    fig, assi = plt.subplots(2, 3, figsize=(20, 13.6), dpi=100, facecolor="white")
    alto = quote > 2.2
    conti = {}
    for asse, (nome, acqua) in zip(assi.flat, stati):
        c = classi(quote, acqua).astype(float)
        asse.imshow(c, cmap=ListedColormap(COLORI), vmin=-0.5, vmax=3.5, extent=(X0, X1, Z1, Z0), interpolation="nearest")
        asse.imshow(np.where(alto, 1.0, np.nan), cmap=ListedColormap(["#a39e93"]), extent=(X0, X1, Z1, Z0))
        asse.set_title(f"{nome}: mare a {acqua:+.2f} m", fontsize=16, loc="left", color="#0b0b0b")
        for testo, px, pz in (("Spiaggia", 30, 22), ("Gru e barca", 8, 7), ("Nave", -41, -14), ("Guado", -14, 15),
                              ("Banchina", 14, -6), ("Cengia", -6, -25), ("Cantina", 8, -58), ("Discesa", -42, -45)):
            asse.text(px, pz, testo, fontsize=11, ha="center", color="#0b0b0b",
                      bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
        asse.tick_params(labelsize=10, colors="#52514e")
        bassa = ~alto & (quote > -2.5)
        conti[nome] = {n: round(float((bassa & (c == i)).sum() * CELLA**2)) for i, n in enumerate(NOMI[:3])}
    ultimo = assi.flat[5]
    ultimo.axis("off")
    for i, (colore, nome) in enumerate(zip([*COLORI, "#a39e93"], [*NOMI, "oltre 2,2 m: banchina, rupi, scafo"])):
        ultimo.add_patch(plt.Rectangle((0.02, 0.86 - i * 0.11), 0.08, 0.07, fc=colore, ec="#c3c2b7"))
        ultimo.text(0.13, 0.895 - i * 0.11, nome, fontsize=15, va="center", color="#0b0b0b")
    ultimo.text(0.02, 0.24, "Dai modelli finiti e dal fondale del gioco.\nCaselle di mezzo metro, misure in metri.\n"
                "Nord in alto, mare aperto a sinistra.", fontsize=14, va="top", color="#52514e")
    ultimo.set_xlim(0, 1)
    ultimo.set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig(cartella / "mappe-marea.png")
    plt.close(fig)
    return conti


def sezione(asse, s, quote, titolo, segni):
    asse.fill_between(s, -3, quote, color="#cdbfa3", lw=0, zorder=2)
    asse.plot(s, quote, color="#52514e", lw=2, zorder=3)
    asse.fill_between(s, quote, ALTA_VIVA, where=quote < ALTA_VIVA, color="#b7d3f6", lw=0, zorder=1)
    asse.fill_between(s, quote, BASSA_VIVA, where=quote < BASSA_VIVA, color="#5598e7", lw=0, zorder=1)
    for nome, y in (("alta viva", ALTA_VIVA), ("alta morta", ALTA_MORTA), ("oggi", OGGI), ("bassa morta", BASSA_MORTA), ("bassa viva", BASSA_VIVA)):
        asse.axhline(y, color="#256abf", lw=1, ls="-" if nome == "oggi" else (0, (5, 4)), zorder=4)
        asse.text(s[-1] + 0.3, y, f"{nome} {y:+.2f}", fontsize=11, va="center", color="#0b0b0b")
    for testo, px, py in segni:
        asse.text(px, py, testo, fontsize=12, ha="center", color="#0b0b0b", zorder=5)
    asse.set_title(titolo, fontsize=15, loc="left", color="#0b0b0b")
    asse.set_xlim(s[0], s[-1])
    asse.set_ylabel("quota (m)", fontsize=11)
    for lato in ("top", "right"):
        asse.spines[lato].set_visible(False)


def sezioni(x, z, quote, cartella, galla):
    fig, assi = plt.subplots(2, 1, figsize=(17, 11), dpi=100, facecolor="white")
    i = int((8.0 - X0) / CELLA)
    parte = (z > -6) & (z < 60)
    sezione(assi[0], z[parte], quote[parte, i], "Dalla banchina al mare, sotto la gru (x 8)", [("banchina +3,5", -3, 3.75), ("spiaggia, quasi piana", 22, 1.0)])
    assi[0].set_ylim(-2.6, 4.4)
    assi[0].add_patch(plt.Polygon([(2.05, 1.7), (4.35, 1.7), (4.0, 0.7), (3.3, 0.36), (3.1, 0.36), (2.4, 0.7)], fc="#eb6834", ec="white", zorder=6))
    assi[0].text(5.0, 1.75, f"barca com'è oggi, galleggia a {galla:+.2f}", fontsize=12, zorder=6)
    k = int((6.0 - Z0) / CELLA)
    parte = (x > -42) & (x < 6)
    sezione(assi[1], x[parte], quote[k - 1 : k + 2, parte].min(0), "Il guado fra la nave e la spiaggia, lungo la fune della zattera (z 6)", [("secca della nave", -27, 1.0), ("pontiletto", -7, 1.0), ("corsa della zattera", -16.7, 1.0)])
    assi[1].set_ylim(-2.6, 2.0)
    assi[1].plot([-22.4, -10.95], [0.9, 0.9], color="#eb6834", lw=2)
    for a in assi:
        a.set_xlabel("metri", fontsize=11)
    fig.tight_layout()
    fig.subplots_adjust(right=0.89)
    fig.savefig(cartella / "sezioni-marea.png")
    plt.close(fig)


def curve(cartella):
    fig, assi = plt.subplots(2, 1, figsize=(17, 9.5), dpi=100, facecolor="white")
    t = np.linspace(0, 24, 481)
    for giorno, colore, nome in ((0, "#2a78d6", "marea viva (giorno 0)"), (7, "#eb6834", "marea morta (giorno 7)")):
        y = livello(t + 24 * giorno)
        assi[0].plot(t, y, color=colore, lw=2, label=nome)
        for m in np.flatnonzero((np.diff(np.sign(np.diff(y))) != 0)) + 1:
            su = y[m] > MEDIO
            assi[0].plot(t[m], y[m], "o", ms=8, color=colore, mec="white", mew=2)
            assi[0].annotate(f"{int(t[m]):02d}:{int(t[m] % 1 * 60):02d}  {y[m]:+.2f}", (t[m], y[m]), (0, 12 if su else -20), textcoords="offset points", ha="center", fontsize=12)
    assi[0].axvspan(0, 6, color="#f0efec", lw=0)
    assi[0].axvspan(19, 24, color="#f0efec", lw=0)
    assi[0].text(0.2, 0.98, "notte", fontsize=12, color="#52514e")
    assi[0].set_xticks(range(0, 25, 3), [f"{h:02d}:00" for h in range(0, 25, 3)])
    assi[0].set_title("Un giorno: con la marea viva il mezzogiorno è in secca e il tramonto è pieno", fontsize=15, loc="left")
    assi[0].legend(loc="lower right", bbox_to_anchor=(1, 1.0), ncols=2, frameon=False, fontsize=12)
    g = np.linspace(0, 15, 3001)
    assi[1].plot(g, livello(g * 24), color="#2a78d6", lw=2)
    assi[1].set_title("Quindici giorni: le alte crescono e calano, e ogni giorno arrivano circa 50 minuti dopo", fontsize=15, loc="left")
    assi[1].set_xlabel("giorni di gioco", fontsize=12)
    for a in assi:
        a.set_xlim(0, 24 if a is assi[0] else 15)
        a.set_ylim(-1.85, 1.15)
        a.grid(axis="y", color="#e1e0d9", lw=1)
        a.set_ylabel("quota del mare (m)", fontsize=12)
        for lato in ("top", "right"):
            a.spines[lato].set_visible(False)
    fig.tight_layout()
    fig.savefig(cartella / "orari-marea.png")
    plt.close(fig)


def main():
    cartella = Path(sys.argv[1])
    cartella.mkdir(parents=True, exist_ok=True)
    x, z, quote = terreno()
    tavola = barca_a_galla()
    misure = {"livelli": {"bassa viva": BASSA_VIVA, "bassa morta": BASSA_MORTA, "alta morta": ALTA_MORTA, "alta viva": ALTA_VIVA}}
    misure["barca"] = {f"{kg} kg": round(next(y for y, v in tavola if v * 1025 >= kg), 2) for kg in (900, 1200, 1500, 1800)}
    galla = misure["barca"]["1500 kg"]
    misure["aree_m2"] = mappe(x, z, quote, cartella)
    sezioni(x, z, quote, cartella, galla)
    curve(cartella)
    # il guado: il punto più fondo della via migliore fra spiaggia e secca, per soglie crescenti
    inizio = (int((6 - Z0) / CELLA), int((10 - X0) / CELLA))
    arrivo = (int((3.5 - Z0) / CELLA), int((-33.5 - X0) / CELLA))
    for soglia in np.arange(0.0, -3.0, -0.05):
        zone, _ = ndimage.label(quote >= soglia)
        if zone[inizio] and zone[inizio] == zone[arrivo]:
            misure["fondo_del_guado"] = round(float(soglia), 2)
            break
    ore = np.linspace(0, 24 * 14.765, 20000)
    acqua = livello(ore)
    fondo = misure["fondo_del_guado"]
    misure["tempo"] = {
        "guado a piedi": round(float((acqua - fondo < ANNEGA).mean()), 2),
        "guado di corsa": round(float((acqua - fondo < CORSA).mean()), 2),
        "spiaggia sott'acqua": round(float((acqua > 0.05).mean()), 2),
        "secca bagnata": round(float((acqua > 0.5).mean()), 2),
        "barca a galla, com'è": round(float((acqua > galla).mean()), 2),
        "barca a galla, 30 cm più bassa": round(float((acqua > galla - 0.3).mean()), 2),
        "velocità massima m/ora": round(float(np.abs(np.gradient(acqua, ore)).max()), 2),
    }
    misure["alte e basse"] = {
        f"giorno {g}": [f"{h % 24:05.2f}" for h in np.arange(g * 24, g * 24 + 24, 0.01)
                        if (livello(h) - livello(h - 0.01)) * (livello(h + 0.01) - livello(h)) < 0] for g in (0, 3, 7, 11)
    }
    (cartella / "misure.json").write_text(json.dumps(misure, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(misure, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
