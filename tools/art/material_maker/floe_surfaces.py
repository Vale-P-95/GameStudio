"""Porta in gioco le superfici condivise usate dalla roccia e dal ghiaccio di Floe.

La cartella `materials/surfaces/` non viene importata da Godot: qui le sue immagini diventano
`materials/floe/*.webp`, senza ridimensionare. Uso, dalla radice: python tools/art/material_maker/floe_surfaces.py
"""
from pathlib import Path

from PIL import Image

SURFACES = Path("assets/art/environments/materials/surfaces")
OUT = Path("assets/art/environments/materials/floe")

OUT.mkdir(parents=True, exist_ok=True)
for name, target in (("rock_mountain", "floe_rock"), ("ice_glacier", "floe_ice"), ("bone", "floe_bone"), ("bark_cedar", "floe_wood")):
    for kind, quality in (("albedo", 92), ("normal", 88)):
        image = Image.open(SURFACES / f"surface_{name}_{kind}.png").convert("RGB")
        image.save(OUT / f"{target}_{kind}.webp", quality=quality, method=6)
        print(target, kind, image.size)
