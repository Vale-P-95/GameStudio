"""L'orlo del prato del promontorio scende fino alla roccia: senza, resta un foglio sospeso a mezzo metro dalla rupe.

    python3 orlo_a_terra.py            (serve trimesh con embreex; non serve Blender)

Si lancia dopo `zone/vedetta.py`, che rifa' il prato piano, e prima di `riappoggia.py`, che riposa le piante. Cambia solo la
quota dei vertici vicini all'orlo in vedetta_terra.glb, le normali, e toglie le facce dell'orlo sopra una tacca della roccia, che
scendendo diventerebbero lembi d'erba appesi alla parete. Colori e disegno restano quelli. Rilanciarlo non fa danni.
Dove l'orlo tocca un muro, un gradino o un sentiero non si muove: li' il prato deve restare al suo posto.
"""
import json
import struct
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

ARTE = Path(__file__).resolve().parents[3] / "assets/art/environments"
TERRA = ARTE / "narrows_porto/vedetta_terra.glb"
# che cosa regge il prato, e che cosa lo tocca di lato
ROCCE = (("narrows_riva/riva_porto.glb", "rupe_"), ("narrows_porto/vedetta.glb", "Sperone"), ("narrows_porto/discesa.glb", "Rupe"))
MURI = (("narrows_porto/vedetta.glb", ""), ("narrows_porto/discesa.glb", ""), ("narrows_porto/discesa_terra.glb", ""), ("narrows_porto/protezioni.glb", ""))
LARGO = 0.9  # quanto dentro comincia la discesa (m)
FONDO = 1.3  # una roccia piu' in basso di cosi' non e' l'appoggio di quell'orlo (m)
TACCA = 0.7  # oltre, l'orlo si ritira invece di scendere (m)
AFFONDA = 0.06
CALPESTATO = 0.35  # rosso del colore del prato: oltre, e' sentiero


def leggi(file):
    b = file.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:]), b[:28 + n]


def vista(j, dati, k):
    a = j["accessors"][k]
    bv = j["bufferViews"][a["bufferView"]]
    tipo = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
    largo = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    assert "byteStride" not in bv
    return np.frombuffer(dati, tipo, a["count"] * largo, bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, largo)


def maglia(elenco, salta=()):
    pezzi = []
    for file, inizio in elenco:
        s = trimesh.load(ARTE / file, process=False)
        for n in s.graph.nodes_geometry:
            if n.startswith(inizio) and not n.startswith(("Lontano", "Ombra", *salta)):
                m, g = s.graph[n]
                o = s.geometry[g].copy()
                o.apply_transform(m)
                pezzi.append(trimesh.Trimesh(o.vertices, o.faces, process=False))
    return trimesh.util.concatenate(pezzi)


def sotto(roccia, p, da=0.25):
    """Quanto sta piu' in basso la roccia sotto ogni punto (negativo: esce dal prato); infinito se non c'e'."""
    o = p + (0, da, 0)
    qui, raggio, _ = roccia.ray.intersects_location(o, np.tile((0, -1.0, 0), (len(p), 1)), multiple_hits=False)
    g = np.full(len(p), np.inf)
    g[raggio] = p[raggio, 1] - qui[:, 1]
    return g


if __name__ == "__main__":
    j, dati, testa = leggi(TERRA)
    parte = j["meshes"][0]["primitives"][0]
    p = vista(j, dati, parte["attributes"]["POSITION"])
    col = vista(j, dati, parte["attributes"]["COLOR_0"]).astype(float)
    col /= col.max()
    facce = vista(j, dati, parte["indices"]).reshape(-1, 3)
    unici, di = np.unique(p.round(4), axis=0, return_inverse=True)
    di = di.ravel()
    f = di[facce]

    def contorno(f):
        lati = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        coppie, volte = np.unique(lati, axis=0, return_counts=True)
        return np.unique(coppie[volte == 1])

    battuto = np.zeros(len(unici))
    np.maximum.at(battuto, di, col[:, 0])
    vuoto = sotto(maglia(ROCCE), unici)
    muri = maglia(MURI, salta=("Sperone", "Rupe"))
    punti = trimesh.sample.sample_surface(muri, 400000, seed=1)[0]
    al_muro = cKDTree(punti).query(unici, distance_upper_bound=0.45)[0] < 0.45
    tutte = len(f)
    for _ in range(8):  # l'orlo si ritira dalle tacche, una fila di facce alla volta
        orlo = contorno(f)
        cade = np.zeros(len(unici), bool)
        cade[orlo] = (vuoto[orlo] > TACCA) & (battuto[orlo] < CALPESTATO) & ~al_muro[orlo]
        if not cade.any():
            break
        resta = ~cade[f].any(1)
        facce, f = facce[resta], f[resta]
    orlo = contorno(f)
    vicino = al_muro[orlo]
    buoni = orlo[(vuoto[orlo] > 0.02) & (vuoto[orlo] < FONDO) & (battuto[orlo] < CALPESTATO) & ~vicino]
    d, i = cKDTree(unici[buoni][:, [0, 2]]).query(unici[:, [0, 2]], k=6)
    pesi = 1 / (d + 0.05)
    quanto = ((vuoto[buoni][i] + AFFONDA) * pesi).sum(1) / pesi.sum(1)
    quanto[buoni] = vuoto[buoni] + AFFONDA
    t = np.clip(1 - d[:, 0] / LARGO, 0, 1)
    fermo = np.clip((battuto - 0.15) / (CALPESTATO - 0.15), 0, 1)
    giu = np.maximum(np.minimum(quanto * t * t * (3 - 2 * t) * (1 - fermo), np.where(np.isfinite(vuoto), vuoto + AFFONDA, 9)), 0)
    nuovi = unici.astype(float)
    nuovi[:, 1] -= giu
    norme = trimesh.Trimesh(nuovi, f, process=False).vertex_normals
    p[:, 1] = nuovi[di, 1]
    n = vista(j, dati, parte["attributes"]["NORMAL"])
    mossi = giu[di] > 1e-4
    n[mossi] = norme[di][mossi]
    a = j["accessors"][parte["attributes"]["POSITION"]]
    k = j["accessors"][parte["indices"]]
    vista(j, dati, parte["indices"])[:facce.size] = facce.ravel()[:, None]
    k["count"] = int(facce.size)
    k.pop("min", None), k.pop("max", None)
    a["min"], a["max"] = p.min(0).tolist(), p.max(0).tolist()
    testo = json.dumps(j, separators=(",", ":")).encode()
    testo += b" " * (-len(testo) % 4)
    TERRA.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(testo) + len(dati)) + struct.pack("<I4s", len(testo), b"JSON") + testo + struct.pack("<I4s", len(dati), b"BIN\0") + dati)
    print(f"orlo: {len(orlo)} punti, {len(buoni)} portati alla roccia, {int((vuoto[orlo] >= FONDO).sum())} senza roccia sotto, {int(vicino.sum())} contro un muro; discesa massima {giu.max():.2f} m, {tutte - len(f)} facce tolte su {tutte}, mediana dell'orlo {np.median(giu[buoni]):.2f} m")
