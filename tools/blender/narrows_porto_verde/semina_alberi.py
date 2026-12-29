"""Dove stanno i tre alberi di prova accanto ai pini del porto: scrive src/levels/narrows_porto/riva/harbour_trial_trees.tres.

    python3 semina_alberi.py

Le quote sono quelle del prato di riva_porto.glb in quel punto. Il lato sopravvento di ogni albero guarda il vento del porto
(WindField.direction_degrees = 20), con qualche grado di differenza fra uno e l'altro.
"""
import math
from pathlib import Path

VENTO = 20.0
POSTI = (  # specie, x, z, quota del prato, gradi in piu' del vento, misura
    ("gomena", -13.2, -57.0, 23.256, 0, 1.0),  # promontorio, vicino al ponte: si vede da tutto il porto
    ("gomena", 53.0, -21.5, 19.142, -14, 0.92),  # orlo della terrazza media, sopra la spiaggia
    ("leccio", 47.5, -35.5, 19.356, 25, 1.0),
    ("leccio", 42.0, -61.0, 33.976, -60, 0.9),  # terrazza alta
    ("corbezzolo", 55.5, -9.5, 12.896, 10, 1.0),  # terrazza bassa, accanto ai due pini
    ("corbezzolo", 46.5, -22.0, 19.098, 140, 0.9),
)
if __name__ == "__main__":
    posti = []
    for _, x, z, y, gradi, m in POSTI:
        a = -math.radians(VENTO + gradi)
        c, s = math.cos(a) * m, math.sin(a) * m
        posti.append(f"Transform3D({c:.4f}, 0, {s:.4f}, 0, {m}, 0, {-s:.4f}, 0, {c:.4f}, {x}, {y - 0.05:.3f}, {z})")
    dove = Path(__file__).resolve().parents[3] / "src/levels/narrows_porto/riva/harbour_trial_trees.tres"
    dove.write_text(
        '[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
        '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n'
        '[resource]\nscript = ExtResource("1_planting")\n'
        f'kinds = PackedStringArray({", ".join(chr(34) + p[0] + chr(34) for p in POSTI)})\n'
        f'places = Array[Transform3D]([{", ".join(posti)}])\n'
    )
