"""Massi in fondo alla spiaggia: al posto dei solidi grigi, le rocce finite della riva (massi_riva.glb).

    python3 tools/blender/narrows_porto/zone/massi_spiaggia.py

A cosa servono: chiudono la spiaggia a sud e a levante senza un muro, e rompono l'onda. Ogni masso grigio diventa un gruppo di
due-quattro rocce: la grande ne riempie la sagoma, le altre i vuoti che restano. La grande la dice CAPI, perche' due vicine non abbiano mai
la stessa forma ne' la stessa faccia in su; le altre sono sempre di una forma che nel gruppo non c'e' ancora. Ai piedi restano le schegge. Forma, giro e misura si cercano confrontando
l'altezza dei due ingombri vista dall'alto; sporgere costa piu' che restare dentro, perche' i percorsi non si stringano.
Scrive massi_spiaggia.tres e schegge_spiaggia.tres in src/levels/narrows_porto/zone. Non serve Blender.
"""

import json
import os
import struct
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.ndimage import maximum_filter
from scipy.spatial import ConvexHull

RADICE = Path(__file__).resolve().parents[4]
ROCCE = RADICE / "assets/art/environments/narrows_riva/massi_riva.glb"
PIANTA = RADICE / "src/levels/narrows_porto/data/zone_grigio.json"
USCITA = RADICE / "src/levels/narrows_porto/zone/massi_spiaggia.tres"
NOME = "masso della spiaggia"
PASSO = 0.25  # metri fra due punti del confronto
FUORI = 1.6  # quanto costa sporgere, contro 1 di un vuoto
SCALA = {"masso_a": (0.6, 2.0), "masso_b": (0.9, 2.5), "masso_c": (0.9, 2.5), "masso_d": (0.6, 1.95), "masso_e": (1.0, 2.5), "masso_f": (0.9, 2.9)}
# Quale faccia guarda il cielo: 0 come nella scansione, 1 rovesciato, 2 e 3 coricato sui fianchi.
# Solo le facce con il piede largo: le altre, a quest'altezza, sembrano in bilico.
FACCE = (np.eye(3), np.diag([1.0, -1.0, -1.0]), np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]), np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]]))
GIRABILI = {"masso_a": (0, 2, 3), "masso_b": (0, 1, 2), "masso_c": (0, 2), "masso_d": (0, 1, 3), "masso_e": (0,), "masso_f": (0, 2)}
# La scansione di masso_e ha sotto un piede piatto con il colore tirato: quanto si puo' inclinare, e quanto va sotto la sabbia per ogni unita' di misura.
PIEDE = {"masso_e": (0.06, 0.19)}
# La roccia grande di ogni gruppo, da ponente a levante: forma e faccia; quanto del grigio riempie in altezza, perche' la fila non sia pari.
CAPI = (("d", 0, 0.9), ("a", 0, 1.0), ("f", 0, 0.85), ("d", 3, 0.8), ("e", 0, 0.8), ("d", 1, 1.0), ("c", 0, 0.85), ("a", 3, 1.0),
        ("f", 2, 0.9), ("e", 0, 0.75), ("d", 1, 1.0), ("a", 2, 0.85), ("b", 0, 0.8), ("d", 0, 1.0), ("f", 2, 1.0), ("a", 0, 0.8))
SCHEGGE = 5  # sassi caduti ai piedi di ogni gruppo
STORTA = 1.22  # una misura contro le altre: oltre, la roccia sembra tirata


def forme():
    """I vertici di ogni masso, dal livello di mezzo."""
    b = ROCCE.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j, dati = json.loads(b[20 : 20 + n]), b[28 + n :]
    trovate = {}
    for nodo in j["nodes"]:
        if nodo.get("name", "").endswith("_l1"):
            a = j["accessors"][j["meshes"][nodo["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
            v = j["bufferViews"][a["bufferView"]]
            da = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            passo = v.get("byteStride", 12)
            p = np.ndarray((a["count"], 3), "<f4", dati, da, (passo, 4)).astype(float)
            trovate[nodo["name"][:-3]] = p[ConvexHull(p).vertices]
    return trovate


def altezza(punti, x, z):
    """Quanto e' alto sul terreno un solido convesso in ogni punto (0 dove non c'e')."""
    piani = ConvexHull(punti).equations
    su = piani[piani[:, 1] > 1e-3]
    lati = ConvexHull(punti[:, [0, 2]]).equations
    y = np.min(-(su[:, 0, None] * x + su[:, 2, None] * z + su[:, 3, None]) / su[:, 1, None], 0)
    dentro = np.all(lati[:, 0, None] * x + lati[:, 1, None] * z + lati[:, 2, None] <= 0, 0)
    return np.where(dentro, np.maximum(y, 0), 0)


def base(giro, piega, misura):
    c, s, a, b = np.cos(giro), np.sin(giro), np.sin(piega[0]), np.sin(piega[1])
    ca, cb = np.cos(piega[0]), np.cos(piega[1])
    gira = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return gira @ np.array([[1, 0, 0], [0, ca, -a], [0, a, ca]]) @ np.array([[cb, -b, 0], [b, cb, 0], [0, 0, 1]]) @ np.diag(misura)


def costo(ora, voluta):
    d = ora - voluta
    return np.sum(np.where(d > 0, FUORI * d, -d))


def cerca(g, nome, forma, meta, ora, voluta, x, z, prove):
    """La posa di una roccia che lascia meno vuoti: tanti tiri, poi si aggiusta la migliore."""
    meglio, posa = np.inf, None
    limiti, (storta, sotto) = SCALA[nome], PIEDE.get(nome, (0.2, 0.0))
    for i in range(prove * 2):
        if i < prove:
            k = g.uniform(*limiti)
            p = np.r_[g.uniform(0, 2 * np.pi), g.uniform(-0.8 * storta, 0.8 * storta, 2), k * g.uniform(0.92, 1.1, 3), meta + g.normal(0, 0.5, 2), g.uniform(-0.7, -0.1)]
        else:
            p = posa + g.normal(0, 1, 9) * (0.12, 0.03, 0.03, 0.06, 0.06, 0.06, 0.12, 0.12, 0.06)
        m = p[3:6]
        if m.max() / m.min() > STORTA or m.min() < limiti[0] or m.max() > limiti[1] or abs(p[1:3]).max() > storta or not -0.9 < p[8] < -max(0.08, sotto * m.max()):
            continue
        q = forma @ base(p[0], p[1:3], m).T + (p[6], p[8], p[7])
        c = costo(np.maximum(ora, altezza(q, x, z)), voluta)
        if c < meglio:
            meglio, posa = c, p
    return meglio, posa


def voltata(forma, faccia):
    """La roccia con un'altra faccia in su, di nuovo centrata e con il piede a zero; e lo spostamento che serve."""
    q = forma @ FACCE[faccia].T
    via = -np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min(), (q[:, 2].min() + q[:, 2].max()) / 2])
    return q + via, via


def posa(nome, faccia, via, b, dove):
    """La trasformata per Godot: prima si volta la roccia, poi la si posa."""
    return [*(b @ FACCE[faccia]).ravel(), *(b @ via + dove)]


def riempi(i, pezzo, rocce):
    """Le rocce di un masso grigio: nomi, pose e una riga di resoconto."""
    g = np.random.default_rng(900 + i)
    v = np.array(pezzo["vertici"]).reshape(-1, 3)
    x, z = (m.ravel() for m in np.meshgrid(*(np.arange(v[:, k].min() - 1, v[:, k].max() + 1, PASSO) for k in (0, 2))))
    grigio = altezza(v, x, z)
    capo, faccia, quanto = CAPI[i]
    voluta = grigio * quanto
    ora, intero, nomi, pose = np.zeros_like(voluta), voluta.sum(), [], []
    for giro in range(4):
        vuoto = np.maximum(voluta - ora, 0)
        meta = np.array([np.average(x, weights=vuoto**3), np.average(z, weights=vuoto**3)])
        partenza = costo(ora, voluta)
        prove = [(f"masso_{capo}", faccia)] if giro == 0 else [(n, int(g.choice(GIRABILI[n]))) for n in rocce if n not in nomi]
        scelte = []
        for nome, volta in prove:
            forma, via = voltata(rocce[nome], volta)
            c, p = cerca(g, nome, forma, meta, ora, voluta, x, z, 600 if giro == 0 else 250)
            if p is not None:
                scelte.append((c, nome, volta, p))
        c, nome, volta, p = min(scelte, key=lambda s: s[0])
        if giro > 1 and partenza - c < 0.02 * intero:
            break
        forma, via = voltata(rocce[nome], volta)
        b, dove = base(p[0], p[1:3], p[3:6]), np.array([p[6], p[8], p[7]])
        ora = np.maximum(ora, altezza(forma @ b.T + dove, x, z))
        nomi.append(nome)
        pose.append(posa(nome, volta, via, b, dove))
    d = ora - grigio
    detto = (f"{i:2} {v[:, 0].mean():6.1f} {v[:, 2].mean():5.1f}  vuoto {-d[d < 0].sum() / grigio.sum():4.0%}  fuori {d[d > 0].sum() / grigio.sum():4.0%}"
             f"  alto {grigio.max():.1f} -> {ora.max():.1f}  {' '.join(nomi)}")
    # le schegge: sul bordo del gruppo, mezze nella sabbia, mai fuori dal grigio di piu' di un passo
    largo = len(np.unique(x))
    schegge = []
    bordo = np.flatnonzero((ora <= 0) & (maximum_filter(ora.reshape(-1, largo), 3).ravel() > 0))
    for k in range(SCHEGGE):
        q = g.choice(bordo)
        nome = ("masso_f", "masso_c", "masso_d", "masso_e", "masso_b")[(i + k) % 5]
        volta = int(g.choice(GIRABILI[nome]))
        forma, via = voltata(rocce[nome], volta)
        misura = g.uniform(0.35, 1.0) ** 1.6 * 1.15 / np.ptp(forma, axis=0).max()
        storta, sotto = PIEDE.get(nome, (0.25, 0.0))
        b = base(g.uniform(0, 2 * np.pi), g.uniform(-storta, storta, 2), misura * g.uniform(0.9, 1.1, 3))
        fondo = np.ptp(forma[:, 1]) * misura
        giu = -max(fondo * g.uniform(0.25, 0.45), sotto * misura * 1.1)
        schegge.append((nome, posa(nome, volta, via, b, np.array([x[q] + g.normal(0, 0.15), giu, z[q] + g.normal(0, 0.15)]))))
    return nomi, pose, schegge, detto


# Una roccia in piedi nello stipite di levante della bocca della cantina, dove fra la grotta e la rupe si vedeva il cielo.
STIPITE = ("masso_a", (0, -0.85, 0, 1.9, 0, 0, 0, 0, 0.95, 6.3, 3.3, -49.1))


def scrivi(file, nomi, pose):
    righe = ", ".join("Transform3D(" + ", ".join(f"{n:.4f}" for n in p) + ")" for p in pose)
    file.write_text(
        '[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
        '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n'
        '[resource]\nscript = ExtResource("1_planting")\n'
        f"kinds = PackedStringArray({', '.join(json.dumps(n) for n in nomi)})\nplaces = Array[Transform3D]([{righe}])\n"
    )
    print(file.name, len(nomi), "rocce", {n: nomi.count(n) for n in sorted(set(nomi))})


def main():
    rocce = forme()
    pezzi = [p for p in json.loads(PIANTA.read_text())["pezzi"] if p["nome"] == NOME]
    nomi, pose, schegge = [], [], []
    with Pool() as operai:
        for n, p, s, detto in operai.starmap(riempi, [(i, pezzo, rocce) for i, pezzo in enumerate(pezzi)], chunksize=1):
            nomi += n
            pose += p
            schegge += s
            print(detto)
    scrivi(USCITA, [*nomi, STIPITE[0]], [*pose, STIPITE[1]])
    scrivi(USCITA.with_name("schegge_spiaggia.tres"), *zip(*schegge))


if __name__ == "__main__":
    main()
