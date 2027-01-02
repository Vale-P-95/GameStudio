"""Ciuffi radi e sassi sparsi lungo la strada della cava, dove l'erba lascia il posto alla ghiaia.

    python3 ciuffi_bordi.py     (dopo passaggi.py e fossi.py; si puo' rilanciare: toglie prima i suoi)

I ciuffi entrano in cava_piante.tres, i sassi in schegge_spiaggia.tres, che il porto disegna gia': nessun nodo nuovo nella scena.
Si riconoscono dalla quota, scritta con cinque cifre invece di tre.
"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import passaggi
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

ZONA = passaggi.RADICE / "src/levels/narrows_porto/zone"
FIRMA = re.compile(r"-?\d+\.\d{5}$")
STRADA = ((45.8, 61.5), (-57.6, -52.6))  # x, z
CIUFFI, SASSI = 85, 46


def terreno():
    """Triangoli dei fogli d'erba e delle fasce attorno alla strada, con battuto ed erba dei vertici."""
    T, C = [], []
    for file in (passaggi.USCITA, *sorted((passaggi.AMBIENTI / "narrows_porto").glob("cava_terra.glb"))):
        j, b = passaggi.apri(file)
        for n in j["nodes"]:
            p = j["meshes"][n["mesh"]]["primitives"][0]
            m = j["materials"][p["material"]]["name"]
            if m not in ("prato", "orlo_terreno") or "COLOR_0" not in p["attributes"]:
                continue
            v, c = (passaggi.dati(j, b, p["attributes"][a]) for a in ("POSITION", "COLOR_0"))
            f = passaggi.dati(j, b, p["indices"]).reshape(-1, 3).astype(int)
            q = v[f]
            qui = (q[:, :, 0].max(1) > STRADA[0][0]) & (q[:, :, 0].min(1) < STRADA[0][1]) & (q[:, :, 2].max(1) > STRADA[1][0]) & (q[:, :, 2].min(1) < STRADA[1][1]) & (np.abs(q[:, :, 1] - 23.2).max(1) < 1)
            c = c[f][qui] / np.iinfo(c.dtype).max
            T.append(q[qui])
            C.append(np.where((c[..., 2] > 0.5) | (m == "prato"), c[..., 0], 1.0).mean(1))
    return np.concatenate(T), np.concatenate(C)


def scrivi(file, kinds, posti):
    t = file.read_text()
    k0 = re.search(r"kinds = PackedStringArray\((.*?)\)\n", t, re.S)
    p0 = re.search(r"places = Array\[Transform3D\]\(\[(.*)\]\)", t, re.S)
    nomi, dove = re.findall(r'"(\w+)"', k0[1]), re.findall(r"Transform3D\([^)]*\)", p0[1])
    tieni = [i for i, d in enumerate(dove) if not FIRMA.match(d[12:-1].split(", ")[10])]
    nomi, dove = [nomi[i] for i in tieni] + kinds, [dove[i] for i in tieni] + posti
    t = t[: p0.start(1)] + ", ".join(dove) + t[p0.end(1) :]
    t = t[: k0.start(1)] + ", ".join(f'"{n}"' for n in nomi) + t[k0.end(1) :]
    file.write_text(t)
    print(file.name, "nuovi", len(kinds), "in tutto", len(nomi))


def main():
    T, C = terreno()
    s = rtcore_scene.EmbreeScene()
    TriangleMesh(s, np.float32(T))
    caso = np.random.default_rng(7)
    p = np.c_[caso.uniform(*STRADA[0], 30000), np.full(30000, 24.3), caso.uniform(*STRADA[1], 30000)]
    r = s.run(np.float32(p), np.tile(np.float32([0, -1, 0]), (len(p), 1)), query="INTERSECT", output=True)
    ok = r["primID"] >= 0
    p, battuto = p[ok], C[r["primID"][ok]]
    p[:, 1] -= r["tfar"][ok]
    for file, quanti, pesi, distanza in (
        ("cava_piante.tres", CIUFFI, np.where(battuto < 0.3, 0.35, np.where(battuto < 0.75, 1.0, 0.015)), 0.28),
        ("schegge_spiaggia.tres", SASSI, np.where(battuto < 0.25, 0.25, np.where(battuto < 0.9, 1.0, 0.05)), 0.35),
    ):
        presi = []
        for i in caso.choice(len(p), 4000, False, pesi / pesi.sum()):
            if all(np.hypot(*(p[i] - p[k])[[0, 2]]) > distanza for k in presi):
                presi.append(i)
            if len(presi) == quanti:
                break
        nomi, posti = [], []
        for i in presi:
            g = caso.uniform(0, 2 * np.pi)
            if "cava" in file:
                n, k, giu = f"festuca_{caso.choice(list('abc'))}", caso.uniform(0.45, 1.0), 0.01
                m = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]]) * k
            else:
                n, k, giu = f"masso_{caso.choice(list('bcdef'))}", 0.035 + 0.06 * caso.random() ** 2, 0.006
                m = np.array([[np.cos(g), 0, np.sin(g)], [0, 0.8, 0], [-np.sin(g), 0, np.cos(g)]]) * k
            nomi.append(n)
            posti.append("Transform3D(" + ", ".join(f"{x:.4f}" for x in m.ravel()) + f", {p[i][0]:.3f}, {p[i][1] - giu:.4f}1, {p[i][2]:.3f})")
        scrivi(ZONA / file, nomi, posti)


if __name__ == "__main__":
    main()
