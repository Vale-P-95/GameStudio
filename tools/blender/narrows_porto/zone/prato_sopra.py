"""La roccia coperta dalla terra le sta sotto davvero, non di un pelo sopra: niente macchie grigie in mezzo a una strada o a un prato.

    python3 prato_sopra.py [prova]     (dopo cava_rupe.py, prima di riesportare CARTELLA; mezzo minuto)

Un foglio di prato segue la roccia a maglie di venti centimetri, la roccia ne ha di piu' fitte: fra un punto e l'altro la roccia puo'
spuntare di un millimetro, e un pezzo di sasso appare in mezzo alla terra. Qui si misura ogni PASSO quanto il foglio sta sopra la roccia
che copre e, dove manca, si abbassano i punti di quella roccia fino a stare sotto di FILO. La terra non si muove, perche' i passaggi di
passaggi.py le poggiano sopra. Ai bordi, dove il foglio si tuffa di proposito nella roccia, e dove la roccia affiora per piu' di ALTA, non
si tocca niente. Si riscrivono solo le altezze, nel file com'e'.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import binary_erosion, label, maximum

from passaggi import apri, dati

MODELLI = Path(__file__).resolve().parents[4] / "assets/art/environments/narrows_porto"
MODELLO = "cava_terra.glb"
PASSO = 0.03  # (m)
FILO = 0.008  # quanto la roccia deve stare sotto (m)
ALTA = 0.03  # una roccia piu' alta di cosi' affiora davvero (m)
BORDO = 5  # passi dal bordo del foglio che non si toccano
GIRI = 3  # quante volte si rimisura


def scena(triangoli):
    s = rtcore_scene.EmbreeScene()
    TriangleMesh(s, np.ascontiguousarray(triangoli, np.float32))
    return s


def colpo(s, x, z, da):
    """Quota e triangolo della prima faccia sotto ogni punto."""
    o = np.c_[x, da, z].astype(np.float32)
    r = s.run(o, np.tile(np.float32([0, -1, 0]), (len(o), 1)), query="INTERSECT", output=True)
    return np.where(r["primID"] >= 0, da - r["tfar"], np.nan), r["primID"]


def manca(prato, roccia):
    """I triangoli di roccia che stanno troppo in alto sotto la terra, di quanto, e quante macchie fanno."""
    (x0, _, z0), (x1, _, z1) = prato.reshape(-1, 3).min(0), prato.reshape(-1, 3).max(0)
    x, z = np.meshgrid(np.arange(x0, x1, PASSO), np.arange(z0, z1, PASSO), indexing="ij")
    terra, _ = colpo(scena(prato), x.ravel(), z.ravel(), np.full(x.size, 60.0))
    c = ~np.isnan(terra)
    sotto, chi = np.full(x.size, np.nan), np.full(x.size, -1)
    sotto[c], chi[c] = colpo(scena(roccia), x.ravel()[c], z.ravel()[c], terra[c] + 0.6)
    esce = np.nan_to_num(sotto - terra, nan=-9.0).reshape(x.shape)
    dentro = binary_erosion(c.reshape(x.shape), iterations=BORDO)
    macchie, n = label(esce > 0)
    vera = np.zeros(n + 1, bool)
    if n:
        k = np.arange(1, n + 1)
        vera[1:] = (maximum(~dentro, macchie, k) > 0) | (maximum(esce, macchie, k) > ALTA)
    si = dentro & (esce > -FILO) & ~vera[macchie]
    spunta = (esce > 0) & ~vera[macchie]
    return chi.reshape(x.shape)[si], esce[si] + FILO, int((~vera[1:]).sum()), float(spunta.sum() * PASSO**2)


def main(prova):
    file = MODELLI / MODELLO
    j, b = apri(file)
    pezzi = [(n["name"], s) for n in j["nodes"] if "mesh" in n for s in j["meshes"][n["mesh"]]["primitives"]]
    fogli = [(n, dati(j, b, s["attributes"]["POSITION"]), dati(j, b, s["indices"]).reshape(-1, 3)) for n, s in pezzi]
    prato = np.concatenate([v[f] for n, v, f in fogli if n.startswith("prato_cava")])
    roccia = [k for k, (n, _, _) in enumerate(fogli) if not n.startswith("prato")]
    quanti = np.cumsum([0, *(len(fogli[k][1]) for k in roccia)])
    v = np.concatenate([fogli[k][1] for k in roccia]).astype(float)
    f = np.concatenate([fogli[k][2].astype(int) + o for k, o in zip(roccia, quanti)])
    # i punti doppi sulle giunte fra due pezzi scendono insieme
    stesso = np.unique(v.round(4), axis=0, return_inverse=True)[1].ravel()
    prima = v[:, 1].copy()
    for giro in range(GIRI + 1):
        chi, quanto, macchie, area = manca(prato, v[f])
        print(f"giro {giro}: {macchie} macchie, {area:.3f} m2")
        if giro == GIRI or not len(chi):
            break
        giu = np.zeros(stesso.max() + 1)
        for a in range(3):
            np.maximum.at(giu, stesso[f[chi, a]], quanto)
        v[:, 1] -= giu[stesso]
    scesi = prima - v[:, 1]
    print(f"{(scesi > 0).sum()} punti scesi, al massimo {scesi.max() * 1000:.0f} mm")
    if prova:
        return
    scritto = bytearray(b)
    for k, o in zip(roccia, quanti):
        a = j["accessors"][pezzi[k][1]["attributes"]["POSITION"]]
        p = v[o : o + len(fogli[k][1])].astype("<f4")
        da = j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        scritto[da : da + p.nbytes] = p.tobytes()
        a["min"], a["max"] = p.min(0).tolist(), p.max(0).tolist()
    testa = json.dumps(j, separators=(",", ":")).encode()
    testa += b" " * (-len(testa) % 4)
    lungo = 12 + 8 + len(testa) + 8 + len(scritto)
    file.write_bytes(struct.pack("<4sII", b"glTF", 2, lungo) + struct.pack("<I4s", len(testa), b"JSON") + testa + struct.pack("<I4s", len(scritto), b"BIN\0") + scritto)


if __name__ == "__main__":
    main("prova" in sys.argv)
