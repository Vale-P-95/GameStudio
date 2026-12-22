"""Terrain materials from Higgsfield (Muse) paintings, finished in Material Maker.

Lands: marsh, hill, mud, gravel, woods, silt (Stillmere); humus, needles, cedar, roots, ridge
(Cedar Deep); straw, dirt, furrows (Hollow Plains); terrace, slate (Eight Vales).
Each source is a 2048 px top-down painting of a 4 m patch, generated from the approved
concept of its land (prompts in assets/ai-generated/prompts/terrain-muse-2026-12-21.md).
Material Maker makes it seamless (make_tileable), repeats it 2x2 so the 4096 px export
keeps the painting's native resolution (one Terrain3D tile = 20 m, so 10 m per painting),
and derives height (luminance: painted light tops are high, crevices low), normal and a
flat high roughness, as the visual bible asks (no specular, section 4).

Usage: python tools/art/material_maker/painted_terrain.py <out_dir> [names]
Then export with Material Maker (--export-material, size 12 = 4096) and pack_terrain.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ptex import Graph  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PAINTED = os.path.join(ROOT, "assets", "art", "environments", "materials", "painted")

# name: (make_tileable width, height ramp (luminance -> height), normal strength)
RECIPES = {
    "marsh": (0.12, [(0.0, 0.0), (0.35, 0.35), (0.75, 1.0)], 0.30),
    "hill": (0.10, [(0.0, 0.0), (0.30, 0.25), (0.55, 0.85), (0.8, 1.0)], 0.45),
    "mud": (0.16, [(0.0, 0.1), (0.4, 0.45), (0.8, 0.8)], 0.22),
    "humus": (0.12, [(0.0, 0.0), (0.25, 0.4), (0.6, 1.0)], 0.32),
    "needles": (0.12, [(0.0, 0.0), (0.3, 0.4), (0.7, 1.0)], 0.30),
    "cedar": (0.14, [(0.0, 0.05), (0.35, 0.45), (0.8, 0.9)], 0.26),
    # Stillmere: causeway gravel, Wild Man's Woods floor, The Sink silt
    "gravel": (0.0, [(0.0, 0.0), (0.3, 0.2), (0.55, 0.85), (0.8, 1.0)], 0.70),
    "woods": (0.12, [(0.0, 0.0), (0.25, 0.4), (0.6, 1.0)], 0.30),
    "silt": (0.14, [(0.0, 0.0), (0.35, 0.55), (0.7, 0.85)], 0.24),
    # Cedar Deep: moss between the great roots, Watch Ridge rock
    "roots": (0.12, [(0.0, 0.0), (0.2, 0.35), (0.5, 1.0)], 0.34),
    "ridge": (0.10, [(0.0, 0.0), (0.25, 0.2), (0.45, 0.85), (0.7, 1.0)], 0.45),
    # Hollow Plains: dry straw grass, cracked dirt of tracks and yards
    "straw": (0.0, [(0.0, 0.0), (0.4, 0.3), (0.85, 1.0)], 0.55),
    "dirt": (0.0, [(0.0, 0.0), (0.35, 0.35), (0.75, 1.0)], 0.50),
    # olive dry grass, village paving, cart-worn cobbles (width 0: seamed with grade.py)
    "drygrass": (0.0, [(0.0, 0.0), (0.35, 0.3), (0.8, 1.0)], 0.50),
    "paving": (0.0, [(0.0, 0.0), (0.3, 0.2), (0.55, 0.9), (0.8, 1.0)], 0.60),
    "cobble": (0.0, [(0.0, 0.0), (0.3, 0.2), (0.55, 0.9), (0.8, 1.0)], 0.65),
    # Hollow Plains plowed field (furrows run along V)
    "furrows": (0.10, [(0.0, 0.0), (0.3, 0.3), (0.7, 1.0)], 0.75),
    # Eight Vales: terrace grass, slate
    "terrace": (0.12, [(0.0, 0.0), (0.3, 0.4), (0.7, 1.0)], 0.28),
    "slate": (0.10, [(0.0, 0.0), (0.25, 0.2), (0.5, 0.85), (0.75, 1.0)], 0.45),
}

# paintings per 4096 tile side when not 2: furrows need their real spacing (5 m per painting)
REPEATS = {"furrows": 4, "paving": 4, "cobble": 4}


def build(name):
    width, ramp, strength = RECIPES[name]
    g = Graph("terrain_%s_painted" % name)
    src = g.node("image", image=os.path.join(PAINTED, "terrain_%s_muse.png" % name))
    tile = g.link(src, g.node("make_tileable", w=width)) if width else src
    albedo = g.repeat(tile, REPEATS.get(name, 2))
    height = g.remap(albedo, ramp)
    g.material(albedo, height, normal_strength=strength, roughness_value=1.0,
               depth_scale=0.3, size=12)
    return g


def main():
    out = sys.argv[1]
    names = sys.argv[2:] or list(RECIPES)
    os.makedirs(out, exist_ok=True)
    for name in names:
        build(name).save(os.path.join(out, "terrain_%s_painted.ptex" % name))
        print("wrote", name)


if __name__ == "__main__":
    main()
