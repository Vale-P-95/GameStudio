"""Massi in fondo alla spiaggia: al posto dei solidi grigi, le rocce finite della riva (massi_riva.glb).

    python3 tools/blender/narrows_porto/zone/massi_spiaggia.py

A cosa servono: chiudono la spiaggia a sud e a levante senza un muro, e rompono l'onda. Ogni masso grigio diventa un gruppo di
una-tre rocce: la grande ne riempie la sagoma, le altre i vuoti che restano. Forma, giro e misura si cercano confrontando
l'altezza dei due ingombri vista dall'alto; sporgere costa piu' che restare dentro, perche' i percorsi non si stringano.
Scrive src/levels/narrows_porto/zone/massi_spiaggia.tres. Non serve Blender.
"""

import json
import os
import struct
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.spatial import ConvexHull

RADICE = Path(__file__).resolve().parents[4]
ROCCE = RADICE / "assets/art/environments/narrows_riva/massi_riva.glb"
PIANTA = RADICE / "src/levels/narrows_porto/data/zone_grigio.json"
USCITA = RADICE / "src/levels/narrows_porto/zone/massi_spiaggia.tres"
NOME = "masso della spiaggia"
PASSO = 0.25  # metri fra due punti del confronto
FUORI = 1.6  # quanto costa sporgere, contro 1 di un vuoto
SCALA = {"masso_a": (0.7, 2.15), "masso_b": (0.9, 2.6), "masso_c": (0.9, 2.7)}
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


def cerca(g, forma, limiti, meta, ora, voluta, x, z, prove):
    """La posa di una roccia che lascia meno vuoti: tanti tiri, poi si aggiusta la migliore."""
    meglio, posa = np.inf, None
    for i in range(prove * 2):
        if i < prove:
            k = g.uniform(*limiti)
            p = np.r_[g.uniform(0, 2 * np.pi), g.uniform(-0.16, 0.16, 2), k * g.uniform(0.92, 1.1, 3), meta + g.normal(0, 0.5, 2), g.uniform(-0.7, -0.1)]
        else:
            p = posa + g.normal(0, 1, 9) * (0.12, 0.03, 0.03, 0.06, 0.06, 0.06, 0.12, 0.12, 0.06)
        m = p[3:6]
        if m.max() / m.min() > STORTA or m.min() < limiti[0] or m.max() > limiti[1] or abs(p[1:3]).max() > 0.2 or not -0.9 < p[8] < -0.08:
            continue
        q = forma @ base(p[0], p[1:3], m).T + (p[6], p[8], p[7])
        c = costo(np.maximum(ora, altezza(q, x, z)), voluta)
        if c < meglio:
            meglio, posa = c, p
    return meglio, posa


def riempi(i, pezzo, rocce):
    """Le rocce di un masso grigio: nomi, pose e una riga di resoconto."""
    g = np.random.default_rng(900 + i)
    v = np.array(pezzo["vertici"]).reshape(-1, 3)
    x, z = (m.ravel() for m in np.meshgrid(*(np.arange(v[:, k].min() - 1, v[:, k].max() + 1, PASSO) for k in (0, 2))))
    voluta = altezza(v, x, z)
    ora, intero, nomi, pose = np.zeros_like(voluta), voluta.sum(), [], []
    for giro in range(3):
        vuoto = np.maximum(voluta - ora, 0)
        meta = np.array([np.average(x, weights=vuoto**3), np.average(z, weights=vuoto**3)])
        partenza = costo(ora, voluta)
        scelte = []
        for nome, forma in rocce.items():
            c, p = cerca(g, forma, SCALA[nome], meta, ora, voluta, x, z, 500 if giro == 0 else 250)
            if p is not None:
                scelte.append((c, nome, p))
        c, nome, p = min(scelte, key=lambda s: s[0])
        if giro and partenza - c < 0.03 * intero:
            break
        b = base(p[0], p[1:3], p[3:6])
        ora = np.maximum(ora, altezza(rocce[nome] @ b.T + (p[6], p[8], p[7]), x, z))
        nomi.append(nome)
        pose.append([*b.ravel(), p[6], p[8], p[7]])
    d = ora - voluta
    detto = (f"{i:2} {v[:, 0].mean():6.1f} {v[:, 2].mean():5.1f}  vuoto {-d[d < 0].sum() / intero:4.0%}  fuori {d[d > 0].sum() / intero:4.0%}"
             f"  alto {voluta.max():.1f} -> {ora.max():.1f}  {' '.join(nomi)}")
    return nomi, pose, detto


# Una roccia in piedi nello stipite di levante della bocca della cantina, dove fra la grotta e la rupe si vedeva il cielo.
STIPITE = ("masso_a", (0, -0.85, 0, 1.9, 0, 0, 0, 0, 0.95, 6.3, 3.3, -49.1))


def main():
    rocce = forme()
    pezzi = [p for p in json.loads(PIANTA.read_text())["pezzi"] if p["nome"] == NOME]
    nomi, pose = [], []
    with Pool() as operai:
        for n, p, detto in operai.starmap(riempi, [(i, pezzo, rocce) for i, pezzo in enumerate(pezzi)], chunksize=1):
            nomi += n
            pose += p
            print(detto)
    nomi, pose = [*nomi, STIPITE[0]], [*pose, STIPITE[1]]
    righe = ", ".join("Transform3D(" + ", ".join(f"{n:.4f}" for n in p) + ")" for p in pose)
    USCITA.write_text(
        '[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
        '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n'
        '[resource]\nscript = ExtResource("1_planting")\n'
        f"kinds = PackedStringArray({', '.join(json.dumps(n) for n in nomi)})\nplaces = Array[Transform3D]([{righe}])\n"
    )
    print(len(nomi), "rocce")


if __name__ == "__main__":
    main()
