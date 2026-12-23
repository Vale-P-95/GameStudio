"""Building and prop surface materials from Higgsfield (Muse) paintings, finished in Material Maker.

Same method as painted_terrain.py: a 2048 px painting of a 1-2 m patch, generated from the
concept of its land (prompts in assets/ai-generated/prompts/surfaces-muse-2026-12-21.md),
made seamless (make_tileable), repeated 2x2 so the 4096 px export keeps the painting's native
resolution, with height from luminance, normal, and flat high roughness (visual bible section 4:
no specular, except water). Iron gets a slightly lower roughness.

Real size of one 4096 tile (two paintings across): see SIZES; use it for the UV scale on models.

Usage: python tools/art/material_maker/surface_materials.py <out_dir> [names]
Export: --export-material -t "Godot/Godot 4 Standard" --size 4096 (albedo, normal, orm, heightmap).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ptex import Graph  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PAINTED = os.path.join(ROOT, "assets", "art", "environments", "materials", "painted")

# name: (make_tileable width, height ramp, normal strength, roughness)
RECIPES = {
    "wood_wet": (0.10, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    "wood_cut": (0.08, [(0.0, 0.0), (0.2, 0.6), (0.5, 1.0)], 0.40, 1.0),
    "bark_alder": (0.12, [(0.0, 0.0), (0.3, 0.5), (0.7, 1.0)], 0.45, 1.0),
    "bark_cedar": (0.12, [(0.0, 0.0), (0.25, 0.4), (0.6, 1.0)], 0.55, 1.0),
    "thatch": (0.10, [(0.0, 0.0), (0.3, 0.5), (0.75, 1.0)], 0.45, 1.0),
    "stone_wall": (0.08, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.55, 1.0),
    "stone_cedar": (0.08, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.50, 1.0),
    "canvas": (0.14, [(0.0, 0.2), (0.5, 0.6), (0.9, 0.9)], 0.25, 1.0),
    "iron": (0.12, [(0.0, 0.0), (0.3, 0.5), (0.7, 1.0)], 0.35, 0.8),
    "wood_cedar": (0.10, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    # Hollow Plains village (prompts: surfaces-hollow-plains-muse-2026-12-22.md)
    "hp_plaster": (0.14, [(0.0, 0.2), (0.5, 0.7), (0.9, 0.9)], 0.20, 1.0),
    "hp_fieldstone": (0.08, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.55, 1.0),
    "hp_planks": (0.10, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    "hp_timber": (0.10, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    "hp_turfroof": (0.14, [(0.0, 0.0), (0.3, 0.5), (0.7, 1.0)], 0.40, 1.0),
    "hp_thatch": (0.10, [(0.0, 0.0), (0.3, 0.5), (0.75, 1.0)], 0.45, 1.0),
    "hp_door": (0.0, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    "hp_trim": (0.0, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    "hp_ruts": (0.10, [(0.0, 0.0), (0.3, 0.5), (0.7, 1.0)], 0.40, 1.0),
    "hp_flagstones": (0.08, [(0.0, 0.0), (0.3, 0.4), (0.55, 0.9), (0.8, 1.0)], 0.45, 1.0),
    "hp_terracotta": (0.12, [(0.0, 0.2), (0.5, 0.6), (0.9, 0.9)], 0.20, 0.9),
    "hp_wicker": (0.08, [(0.0, 0.0), (0.2, 0.4), (0.6, 1.0)], 0.55, 1.0),
    "hp_linen": (0.14, [(0.0, 0.2), (0.5, 0.6), (0.9, 0.9)], 0.20, 1.0),
    # council hall and ruined tower-house
    "hp_ashlar": (0.08, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.50, 1.0),
    "hp_paving": (0.08, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.45, 1.0),
    "hp_shingles": (0.10, [(0.0, 0.0), (0.2, 0.4), (0.6, 1.0)], 0.50, 1.0),
    # interiors, furniture, richer roofs and castle
    "hp_castle": (0.0, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.55, 1.0),
    "hp_slate": (0.0, [(0.0, 0.0), (0.2, 0.4), (0.6, 1.0)], 0.50, 0.9),
    "hp_wood_light": (0.0, [(0.0, 0.3), (0.3, 0.6), (0.8, 0.9)], 0.20, 0.85),
    "hp_wood_dark": (0.0, [(0.0, 0.3), (0.3, 0.6), (0.8, 0.9)], 0.20, 0.8),
    "hp_iron": (0.0, [(0.0, 0.0), (0.3, 0.5), (0.8, 1.0)], 0.35, 0.7),
    "hp_rug": (0.0, [(0.0, 0.3), (0.5, 0.6), (0.9, 0.8)], 0.20, 1.0),
    "hp_painted": (0.0, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.30, 0.95),
    "hp_floor": (0.0, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.30, 0.95),
    # shared by all lands, from the approved boards 49-207 (prompts: surfaces-shared-muse-2026-12-23.md)
    "wood_salt": (0.0, [(0.0, 0.0), (0.2, 0.5), (0.6, 1.0)], 0.40, 1.0),
    "rope": (0.0, [(0.0, 0.0), (0.3, 0.4), (0.7, 1.0)], 0.55, 1.0),
    "leather": (0.0, [(0.0, 0.3), (0.4, 0.6), (0.9, 0.9)], 0.20, 0.85),
    "iron_worn": (0.0, [(0.0, 0.0), (0.3, 0.5), (0.8, 1.0)], 0.35, 0.7),
    "bronze": (0.0, [(0.0, 0.0), (0.3, 0.5), (0.8, 1.0)], 0.30, 0.65),
    "paint_peeled": (0.0, [(0.0, 0.0), (0.2, 0.5), (0.7, 1.0)], 0.35, 0.95),
    "canvas_patched": (0.0, [(0.0, 0.2), (0.5, 0.6), (0.9, 0.9)], 0.25, 1.0),
    "rock_sea": (0.0, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.8), (0.8, 1.0)], 0.55, 0.85),
    "rock_mountain": (0.0, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.60, 1.0),
    "rock_sandstone": (0.0, [(0.0, 0.0), (0.3, 0.4), (0.6, 0.8), (0.9, 1.0)], 0.50, 1.0),
    "stone_city": (0.0, [(0.0, 0.0), (0.2, 0.3), (0.45, 0.9), (0.7, 1.0)], 0.55, 1.0),
    "ice_glacier": (0.0, [(0.0, 0.2), (0.5, 0.6), (0.9, 0.9)], 0.15, 0.35),
    "bone": (0.0, [(0.0, 0.0), (0.3, 0.5), (0.8, 1.0)], 0.30, 0.8),
    "rush_weave": (0.0, [(0.0, 0.0), (0.2, 0.4), (0.6, 1.0)], 0.55, 1.0),
}
# painted once, not repeated: a single door and the trim sheet (export these at 2048)
SINGLE = {"hp_door", "hp_trim"}
# one painting of the whole tile, already made seamless with grade.py seam: no repeat, so no
# pattern every 2 m (export at 2048, 512 px per metre)
WHOLE = {"hp_fieldstone", "hp_castle"}
# the painting already repeats inside itself: one painting per tile (export at 2048)
WHOLE |= {"iron_worn", "rock_sea", "ice_glacier", "bone"}
# wall laid again from the painted blocks, periodic by construction (export at 4096)
WHOLE |= {"stone_city"}
# painting already made seamless with grade.py seam: repeated 2x2 without cross-fade
SEAMED = {"hp_slate", "hp_wood_light", "hp_wood_dark", "hp_iron", "hp_rug", "hp_painted", "hp_floor"}
SEAMED |= {"wood_salt", "rope", "leather", "bronze", "paint_peeled", "canvas_patched",
           "rock_mountain", "rock_sandstone", "rush_weave"}
# metres covered by one 4096 tile (2x2 paintings)
SIZES = {"wood_wet": 4, "wood_cut": 2, "bark_alder": 2, "bark_cedar": 2, "thatch": 2,
         "stone_wall": 4, "stone_cedar": 4, "canvas": 2, "iron": 2, "wood_cedar": 4,
         "hp_plaster": 4, "hp_fieldstone": 4, "hp_planks": 4, "hp_timber": 2, "hp_turfroof": 4,
         "hp_thatch": 2, "hp_door": 1, "hp_trim": 2,
         "hp_ruts": 8, "hp_flagstones": 6, "hp_terracotta": 2, "hp_wicker": 1,
         "hp_linen": 2, "hp_ashlar": 6, "hp_paving": 6, "hp_shingles": 4, "hp_castle": 4, "hp_slate": 4, "hp_wood_light": 2,
         "hp_wood_dark": 2, "hp_iron": 1, "hp_rug": 2, "hp_painted": 2, "hp_floor": 6,
         "wood_salt": 4, "rope": 1, "leather": 1, "iron_worn": 0.5, "bronze": 1, "paint_peeled": 2,
         "canvas_patched": 2, "rock_sea": 2, "rock_mountain": 6, "rock_sandstone": 6,
         "stone_city": 6, "ice_glacier": 3, "bone": 1, "rush_weave": 1.2}


def build(name):
    width, ramp, strength, roughness = RECIPES[name]
    g = Graph("surface_%s" % name)
    src = g.node("image", image=os.path.join(PAINTED, "surface_%s_muse.png" % name))
    if name in SINGLE or name in WHOLE:
        albedo = src
    elif name in SEAMED:
        albedo = g.repeat(src, 2)
    else:
        albedo = g.repeat(g.link(src, g.node("make_tileable", w=width)), 2)
    height = g.remap(albedo, ramp)
    g.material(albedo, height, normal_strength=strength, roughness_value=roughness,
               depth_scale=0.3, size=12)
    return g


def main():
    out = sys.argv[1]
    names = sys.argv[2:] or list(RECIPES)
    os.makedirs(out, exist_ok=True)
    for name in names:
        build(name).save(os.path.join(out, "surface_%s.ptex" % name))
        print("wrote", name)


if __name__ == "__main__":
    main()
