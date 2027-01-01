"""Gli ingombri di porte e scuri spalancati dentro le stanze: Wren ci sbatte contro invece di attraversarli.

    python3 ante.py

Le misure non sono scritte qui: si fa costruire ogni anta allo strumento della stanza e si prende la sua posa. Riscrive il nodo
`Ante` in locanda_interno.tscn e casa_pescatori.tscn. Da rilanciare se cambiano porte o finestre di quelle stanze.
Fermano solo i corpi (strato 3): la telecamera e le mani sugli appigli non le sentono.
"""
import re
from pathlib import Path

import bpy  # noqa: F401  prima di bmesh: e' lui che lo porta con se'
import numpy as np

import casa_pescatori
import locanda_interno
import pezzi_veri as pv

SCENE = Path(__file__).parents[3] / "src/levels/narrows_porto"
STRATO = 4  # NarrowsZone.BODY_LAYER
SPESSO = 0.05  # anta e traverse


def pose(stanza, pavimenti):
    """Centro, assi e misure di ogni anta che arriva all'altezza di chi cammina su uno dei pavimenti."""
    prese, vera = [], stanza.anta_a_doghe

    def presa(c, larga, alta, posa, *resto, **k):
        prese.append((larga, alta, posa))
        vera(c, larga, alta, posa, *resto, **k)
    stanza.anta_a_doghe = presa
    try:
        stanza.infissi(pv.Cantiere(1))
    finally:
        stanza.anta_a_doghe = vera
    for larga, alta, posa in prese:
        o = posa(np.zeros((1, 3)))[0]
        lungo = posa(np.array([(1.0, 0, 0)]))[0] - o
        dentro = posa(np.array([(0, 1.0, 0)]))[0] - o
        if any(o[2] < q + 1.8 and o[2] + alta > q + 0.1 for q in pavimenti):
            yield o + lungo * larga / 2 + dentro * SPESSO / 2 + (0, 0, alta / 2), lungo, larga, alta


def numeri(v):
    return ", ".join(f"{x:.4f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(x) < 5e-5 else f"{x:.4f}".rstrip("0").rstrip(".") for x in v)


def scrivi(scena, ante):
    f = SCENE / scena
    t = re.sub(r'\[sub_resource type="BoxShape3D" id="Anta_\d+"\]\n.*?\n\n', "", f.read_text(), flags=re.S)
    t = re.sub(r'\n\[node name="Ante".*?(?=\n\[node name="(?!Anta)|\Z)', "", t, flags=re.S).rstrip("\n") + "\n"
    forme, nodi = "", f'\n[node name="Ante" type="StaticBody3D" parent="."]\ncollision_layer = {STRATO}\ncollision_mask = 0\n'
    for i, (o, e, larga, alta) in enumerate(ante, 1):
        # Blender (x, y, z) -> Godot (x, z, -y); la scatola e' larga x alta x spessa
        x, z = e[0], -e[1]
        forme += f'[sub_resource type="BoxShape3D" id="Anta_{i}"]\nsize = Vector3({numeri((larga, alta, SPESSO))})\n\n'
        nodi += (f'\n[node name="Anta{i}" type="CollisionShape3D" parent="Ante"]\n'
                 f"transform = Transform3D({numeri((x, 0, -z, 0, 1, 0, z, 0, x, o[0], o[2], -o[1]))})\n"
                 f'shape = SubResource("Anta_{i}")\n')
    prima = t.index("[node ")
    f.write_text(t[:prima] + forme + t[prima:] + nodi)
    print(scena, len(ante), "ante")


if __name__ == "__main__":
    scrivi("locanda_interno.tscn", list(pose(locanda_interno, (locanda_interno.Z, locanda_interno.Q))))
    scrivi("casa_pescatori.tscn", list(pose(casa_pescatori, (casa_pescatori.Z,))))
