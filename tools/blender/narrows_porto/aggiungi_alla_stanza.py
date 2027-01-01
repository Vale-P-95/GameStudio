"""Mette un pezzo nuovo in una stanza già finita, con la luce già calcolata e senza cuocerla di nuovo.

    python3 aggiungi_alla_stanza.py casa_pescatori CasaStruttura ribalta

Ogni punto del pezzo prende il texel di luce del punto più vicino della stanza che guarda dalla stessa parte: va bene per un pezzo
piatto o piccolo, in mezzo ad altri che prendono la stessa luce. Per uno grande o isolato la stanza va ricotta (cuoci_luce.py).
"""
import importlib
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
import innesta as inn  # noqa: E402
from pezzi_veri import Cantiere  # noqa: E402

CARTELLA = Path(__file__).resolve().parents[3] / "assets/art/environments/narrows_porto"


def luce_di(file):
    """Posizione, normale e UV della luce di ogni punto della stanza, nelle assi di Blender."""
    g, corpo = inn.leggi(file)
    fogli = {"POSITION": [], "NORMAL": [], "TEXCOORD_1": []}
    for m in g["meshes"]:
        for p in m["primitives"]:
            for k, v in fogli.items():
                v.append(np.frombuffer(inn.fetta(g, corpo, p["attributes"][k])[0], "<f4").reshape(-1, 2 if k[0] == "T" else 3))
    p, n, uv = (np.concatenate(v) for v in fogli.values())
    gira = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)
    return gira(p), gira(n), uv


def main(stanza, oggetto, funzione):
    modulo = importlib.import_module(stanza)
    file = CARTELLA / f"{stanza}.glb"
    dove, versi, uv = luce_di(file)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Cantiere(900)
    getattr(modulo, funzione)(c)
    modulo.raddrizza(c)
    o = c.finisci(oggetto)
    modulo.pesa_normali(o)
    modulo.sporca(o)
    me = o.data
    p = np.array([me.vertices[l.vertex_index].co[:] for l in me.loops])
    n = np.array([q.vector[:] for q in me.corner_normals])
    # accanto al pezzo ci sono le facce nascoste dalla cornice, che sono nere: si guarda da un palmo più in là
    via = ((dove > p.min(0) - 0.16) & (dove < p.max(0) + 0.16)).all(1)
    dove, versi, uv = dove[~via], versi[~via], uv[~via]
    lontano, chi = cKDTree(np.c_[dove, versi * 0.6]).query(np.c_[p, n * 0.6], workers=-1)
    print("il punto più lontano da cui si prende la luce (m)", lontano.max().round(2))
    strato = me.uv_layers.new(name="Luce").data
    strato.foreach_set("uv", np.stack([uv[chi, 0], 1 - uv[chi, 1]], 1).astype("f4").ravel())
    me.uv_layers.active_index = 0
    with tempfile.TemporaryDirectory() as via:
        nuovo = f"{via}/nuovo.glb"
        bpy.ops.export_scene.gltf(filepath=nuovo, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                                  export_tangents=False, export_materials="EXPORT")
        print(inn.innesta(file, nuovo, [oggetto], aggiungi=True))


if __name__ == "__main__":
    main(*sys.argv[1:4])
