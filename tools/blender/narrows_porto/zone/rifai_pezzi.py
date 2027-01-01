"""Rifà solo i pezzi chiamati per nome e li mette nei modelli del gioco, senza toccare gli altri (vedi innesta.py).

    python3 rifai_pezzi.py discesa|orti|cantina|case

discesa: le funi con i loro ferri. orti: le rastrelliere del pesce. cantina: il banco. case: il fondo delle finestre, che da legno
dipinto di scuro diventa la stanza finta dello shader.
"""
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent)]
import innesta as inn  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402

MODELLI = QUI.parents[3] / "assets/art/environments/narrows_porto"
BUIO = np.array([0.005, 0.004, 0.003])  # come resta nel file il colore del fondo di `telaio` e `finestra`


def rifai(file, lavori):
    """`lavori`: nome -> (seme del cantiere nel suo script, funzione)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nomi = []
    for prefisso in ("", "Lontano_"):
        orti.LONTANO = bool(prefisso)
        if prefisso:
            orti.gr.alla_buona()
        for nome, (seme, fai) in lavori.items():
            c = pv.Cantiere(seme)
            fai(c)
            c.finisci(prefisso + nome)
            nomi.append(prefisso + nome)
    orti.gr.alla_buona(vero=True)
    orti.LONTANO = False
    with tempfile.TemporaryDirectory() as via:
        nuovo = f"{via}/nuovo.glb"
        bpy.ops.export_scene.gltf(filepath=nuovo, **orti.FILE)
        print(inn.innesta(MODELLI / file, nuovo, nomi))


def finestre(file, nome):
    """Le facce dipinte di buio passano al materiale della stanza finta: la maglia è la stessa, cambia solo chi la disegna."""
    g, corpo = inn.leggi(MODELLI / file)
    maglia = g["meshes"][next(n for n in g["nodes"] if n.get("name") == nome)["mesh"]]
    if "stanza_finta" in [m["name"] for m in g["materials"]]:
        return print("già fatto")
    g["materials"].append({"name": "stanza_finta"})
    for p in list(maglia["primitives"]):
        if g["materials"][p["material"]]["name"] != "legno":
            continue
        a = g["accessors"][p["attributes"]["COLOR_0"]]
        tipo, pieno = {5126: ("<f4", 1), 5123: ("<u2", 65535), 5121: ("u1", 255)}[a["componentType"]]
        col = np.frombuffer(inn.fetta(g, corpo, p["attributes"]["COLOR_0"])[0], tipo).reshape(a["count"], -1)[:, :3] / pieno
        di = g["accessors"][p["indices"]]
        k = np.frombuffer(inn.fetta(g, corpo, p["indices"])[0], "<u4" if di["componentType"] == 5125 else "<u2").reshape(-1, 3)
        buie = (np.abs(col - BUIO).max(1) < 0.001)[k].all(1)
        print("facce buie", int(buie.sum()), "su", len(k))
        assert buie.any()
        for quali, materiale in ((~buie, p["material"]), (buie, len(g["materials"]) - 1)):
            byte = k[quali].tobytes()
            g["bufferViews"].append({"buffer": 0, "byteOffset": len(corpo), "byteLength": len(byte), "target": 34963})
            corpo += byte + b"\0" * (-len(byte) % 4)
            g["accessors"].append({**{c: w for c, w in di.items() if c in ("componentType", "type")}, "count": int(quali.sum()) * 3, "bufferView": len(g["bufferViews"]) - 1})
            if materiale == p["material"]:
                p["indices"] = len(g["accessors"]) - 1
            else:
                maglia["primitives"].append({**p, "indices": len(g["accessors"]) - 1, "material": materiale})
    inn.scrivi(MODELLI / file, g, corpo, {})


if __name__ == "__main__":
    che = sys.argv[1]
    if che == "discesa":
        import discesa as d

        rifai("discesa.glb", {"FuneAlta": (3108, lambda c: d.fune(c, "alta", 8, 7)), "FuneMedia": (3109, lambda c: d.fune(c, "media", 8, 7)),
                              "FuneBassa": (3110, lambda c: d.fune(c, "bassa", 8, 3, (5,)))})
    elif che == "orti":
        rifai("orti.glb", {f"Rastrelliera{i}": (1315 + i, lambda c, i=i: orti.rastrelliera(c, i)) for i in range(6)})
    elif che == "cantina":
        import cantina

        rifai("cantina.glb", {"Banco": (4105, cantina.di_casa(cantina.lavoro))})
    elif che == "case":
        finestre("case_terrazza.glb", "CaseAperture")
