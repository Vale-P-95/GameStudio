"""Recipes of the ground materials of the lands, written as Material Maker graphs.

Each function builds one tileable material (one tile = 1 / uv_scale = 20 m of ground in
Terrain3D). Colours come from design/art/stillmere-bibbia-visiva.md (section 4) and from
the approved Higgsfield concepts in assets/art/concept/environments/, sampled where the
ground is visible (numbers in README.md, "Palette dai concept").

Usage: python tools/art/material_maker/terrain_materials.py <out_dir> [name ...]
Writes <out_dir>/terrain_<name>.ptex for each material (all of them if no name is given).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptex import Graph, hex_rgba as _c  # noqa: E402


def painted_zones(g, seed, scale, stops, soft_stops, brush_amount=0.06):
    """Flat colour zones with brushy edges over a soft gradient: the bible's "colore piatto
    con una pennellata di variazione". Returns (colour node, macro value node, brush node)."""
    macro = g.node("fbm2", seed=seed, noise=1, scale_x=scale, scale_y=scale, folds=0, iterations=4, persistence=0.5, offset=0)
    brush = g.node("fbm2", seed=seed + 1, noise=1, scale_x=scale * 4, scale_y=scale * 4, folds=0, iterations=3, persistence=0.5, offset=0)
    zones = g.colorize(g.warp(macro, brush, brush_amount), stops, interpolation=0)
    soft = g.colorize(macro, soft_stops)
    return g.blend(zones, soft, amount=0.7), macro, brush


def patches(g, seed, scale, brush, threshold, edge=0.05):
    """A brushy 0/1 mask covering roughly (1 - threshold) of the tile."""
    n = g.node("fbm2", seed=seed, noise=1, scale_x=scale, scale_y=scale, folds=0, iterations=4, persistence=0.55, offset=0)
    return g.remap(g.warp(n, brush, 0.05), [(0.0, 0.0), (threshold, 0.0), (threshold + edge, 1.0), (1.0, 1.0)])


def strokes(g, seed, times, length, width, layers, angle, randomness, waviness=0.3, sparse=None):
    """Short painted strokes (blades, needles, chips), repeated `times` across the tile.
    `sparse` is a brush node: when given, a noise mask thins the strokes so the repetition
    of the small tile does not show."""
    s = g.repeat(g.node("scratches", seed=seed, length=length, width=width, layers=layers,
                        waviness=waviness, angle=angle, randomness=randomness), times * 2)
    if sparse is not None:
        s = g.math(s, patches(g, seed + 100, 5, sparse, 0.45, 0.15))
    return s


def painted_light(g, ground, height, amount=0.5, size=11):
    """Paints the form of the relief into the albedo, as an illustrator would: warm light from
    the upper left, cool bluish shade on the other side (bible: "ombre bluastre, luci calde")."""
    light = g.node("emboss", param0=size, param1=135, param2=5, param3=1)
    g.link(height, light)
    tone = g.colorize(light, [(0.0, "#3C4766"), (0.42, "#808080"), (0.58, "#808080"), (1.0, "#F2D9A6")])
    return g.blend(tone, ground, mode=6, amount=amount)


def paint(g, color, ground, mask, amount):
    return g.blend(g.node("uniform", color=_c(color)), ground, mask, amount=amount)


def marsh():
    """Stillmere flat marsh: sage grass in flat painted zones, straw patches, blade tufts."""
    g = Graph("terrain_marsh")
    ground, macro, brush = painted_zones(
        g, 11, 3, [(0.0, "#56693D"), (0.34, "#6B7E47"), (0.52, "#7E8F5A"), (0.7, "#8E9D62")],
        [(0.0, "#5A6C40"), (0.5, "#76884F"), (1.0, "#8FA063")])
    # Dry, straw-coloured patches as on the concept's island and reed banks.
    dry = g.colorize(macro, [(0.0, "#8A815E"), (0.5, "#9E9468"), (1.0, "#B0A473")], interpolation=0)
    ground = g.blend(dry, ground, patches(g, 12, 4, brush, 0.62), amount=0.8)
    # Clumps of grass, about 2 m: cool bluish shadow pockets between them.
    clumps = g.warp(g.node("voronoi", seed=15, scale_x=9, scale_y=9, stretch_x=1, stretch_y=1, intensity=1, randomness=1), brush, 0.04)
    ground = paint(g, "#46573F", ground, g.remap(clumps, [(0.0, 1.0), (0.2, 0.0), (1.0, 0.0)]), 0.5)
    # Blade strokes about 0.4-0.6 m long, denser on the clumps.
    density = g.remap(clumps, [(0.0, 0.1), (0.55, 1.0), (1.0, 1.0)])
    light = g.math(g.math(strokes(g, 17, 6, 0.35, 0.6, 4, 90, 0.2), strokes(g, 19, 5, 0.35, 0.6, 3, 70, 0.25), op=14), density)
    dark = g.math(strokes(g, 18, 5, 0.3, 0.55, 4, 105, 0.25), density)
    ground = paint(g, "#ABB373", ground, light, 0.7)
    ground = paint(g, "#45552F", ground, dark, 0.65)
    clump_h = g.remap(clumps, [(0.0, 0.0), (0.5, 0.75), (1.0, 1.0)], interpolation=2)
    height = g.blend(g.math(light, dark, op=14), clump_h, mode=12, amount=0.3)
    ground = painted_light(g, ground, height, 0.27)
    g.material(ground, height, normal_strength=0.21, depth_scale=0.3)
    return g


def hill():
    """Stillmere slopes: dry ochre earth in horizontal strata, pebbles, grass creeping in."""
    g = Graph("terrain_hill")
    ground, macro, brush = painted_zones(
        g, 21, 3, [(0.0, "#6E604B"), (0.35, "#7F705A"), (0.55, "#8A7B62"), (0.75, "#9C8C70")],
        [(0.0, "#73654F"), (0.5, "#877860"), (1.0, "#A09075")])
    # Strata: long horizontal painted bands, slightly wavy.
    strata = g.warp(g.node("noise_anisotropic", seed=22, scale_x=2, scale_y=40, smoothness=1, interpolation=1), brush, 0.05)
    ground = g.blend(g.colorize(strata, [(0.0, "#6A5B48"), (0.5, "#808080"), (1.0, "#A8987C")]), ground, mode=6, amount=0.35)
    # Grass creeping down from the flats, with the marsh palette.
    grass = g.colorize(macro, [(0.0, "#5F7142"), (0.6, "#76884F"), (1.0, "#8C9C60")], interpolation=0)
    ground = g.blend(grass, ground, patches(g, 23, 5, brush, 0.64), amount=0.85)
    # Pebbles and small stones: rounded cells, light top and dark rim.
    stones = g.warp(g.node("voronoi", seed=24, scale_x=9, scale_y=9, stretch_x=1, stretch_y=1, intensity=1, randomness=1), brush, 0.035)
    # Voronoi "Nodes" is 0 at the cell centre: a stone is the centre, its dark rim the ring around it.
    sparse = patches(g, 25, 6, brush, 0.6, 0.1)
    stone_mask = g.math(g.remap(stones, [(0.0, 1.0), (0.36, 1.0), (0.4, 0.0), (1.0, 0.0)]), sparse)
    rim = g.math(g.remap(stones, [(0.0, 0.0), (0.36, 0.0), (0.4, 1.0), (0.46, 0.0), (1.0, 0.0)]), sparse)
    ground = paint(g, "#4E4538", ground, rim, 0.6)
    ground = paint(g, "#8F8B7F", ground, stone_mask, 0.9)
    ground = g.blend(g.colorize(macro, [(0.0, "#8A8272"), (1.0, "#B8B09C")]), ground, g.math(stone_mask, strata), mode=0, amount=0.4)
    cracks = strokes(g, 26, 4, 0.4, 0.4, 3, 0, 0.3, waviness=0.6, sparse=brush)
    ground = paint(g, "#5A4C3C", ground, cracks, 0.3)
    stone_h = g.remap(stones, [(0.0, 1.0), (0.3, 0.8), (0.4, 0.0), (1.0, 0.0)], interpolation=2)
    height = g.blend(g.math(stone_h, sparse), g.blend(strata, macro, amount=0.5), mode=12, amount=0.6)
    height = g.blend(cracks, height, mode=1, amount=0.25)
    ground = painted_light(g, ground, g.blend(g.math(stone_h, sparse), macro, mode=12, amount=0.3), 0.48)
    g.material(ground, height, normal_strength=0.24, depth_scale=0.35)
    return g


def mud():
    """Stillmere banks: dark wet peat and mud, drier crust ridges, thin blades of watery light."""
    g = Graph("terrain_mud")
    ground, macro, brush = painted_zones(
        g, 31, 3, [(0.0, "#3B3226"), (0.4, "#4A4034"), (0.62, "#56493A"), (0.82, "#665645")],
        [(0.0, "#3E3429"), (0.5, "#4D4235"), (1.0, "#615242")])
    # Drier crust raised in ridges, lighter and warmer.
    ridges = g.warp(g.node("voronoi", seed=32, scale_x=6, scale_y=6, stretch_x=1, stretch_y=1, intensity=1, randomness=1), brush, 0.08)
    crust = g.remap(ridges, [(0.0, 0.0), (0.5, 0.0), (0.62, 1.0), (1.0, 1.0)])
    ground = paint(g, "#6E5E4B", ground, crust, 0.55)
    # Footprints and hollows filled with water: small dark ovals with a light sky glint.
    holes = g.warp(g.node("voronoi", seed=33, scale_x=10, scale_y=10, stretch_x=0.7, stretch_y=1, intensity=1, randomness=1), brush, 0.05)
    puddle = g.remap(holes, [(0.0, 1.0), (0.16, 1.0), (0.2, 0.0), (1.0, 0.0)])
    puddle = g.math(puddle, patches(g, 34, 5, brush, 0.58, 0.1))
    ground = paint(g, "#2F2820", ground, puddle, 0.8)
    glint = g.math(puddle, strokes(g, 35, 6, 0.4, 0.5, 3, 0, 0.2, waviness=0.1))
    ground = paint(g, "#A9B8B4", ground, glint, 0.75)
    # A few reed scraps and grass blades lying on the mud.
    scraps = strokes(g, 36, 4, 0.35, 0.45, 2, 30, 0.6)
    ground = paint(g, "#8C8059", ground, scraps, 0.55)
    wet = g.remap(puddle, [(0.0, 1.0), (1.0, 0.35)])  # roughness: water only shines a little
    height = g.blend(g.remap(puddle, [(0.0, 1.0), (1.0, 0.0)]), g.blend(crust, macro, amount=0.5), mode=2, amount=1.0)
    height = g.blend(scraps, height, mode=12, amount=0.2)
    ground = painted_light(g, ground, height, 0.36)
    g.material(ground, height, roughness=wet, normal_strength=0.18, depth_scale=0.25)
    return g


def humus():
    """Cedar Deep flat floor: dark red-brown humus, scattered rust needles, moss cushions."""
    g = Graph("terrain_humus")
    ground, macro, brush = painted_zones(
        g, 41, 3, [(0.0, "#3B271A"), (0.35, "#4A3021"), (0.6, "#5A3C29"), (0.8, "#6B4A31")],
        [(0.0, "#3E2A1D"), (0.5, "#503526"), (1.0, "#674631")])
    # Moss cushions, bright where the sun reaches them (as in the Timber Yard).
    moss_mask = patches(g, 42, 4, brush, 0.6, 0.06)
    moss = g.colorize(macro, [(0.0, "#3C5530"), (0.45, "#4F6B38"), (0.75, "#65823F"), (1.0, "#7A9548")], interpolation=0)
    ground = g.blend(moss, ground, moss_mask, amount=0.9)
    # Needles: two layers of short rust strokes at different angles, thinner on the moss.
    on_soil = g.remap(moss_mask, [(0.0, 1.0), (1.0, 0.25)])
    n1 = g.math(strokes(g, 43, 8, 0.35, 0.4, 5, 30, 1.0, waviness=0.1, sparse=brush), on_soil)
    n2 = g.math(strokes(g, 44, 6, 0.35, 0.4, 4, 120, 1.0, waviness=0.1, sparse=brush), on_soil)
    ground = paint(g, "#9A5530", ground, n1, 0.75)
    ground = paint(g, "#7A3F24", ground, n2, 0.7)
    # Twigs and chips, few and dark.
    twigs = strokes(g, 45, 4, 0.3, 0.35, 2, 60, 1.0, waviness=0.5, sparse=brush)
    ground = paint(g, "#2E1E14", ground, twigs, 0.6)
    moss_h = g.blend(moss_mask, macro, mode=12, amount=0.5)
    height = g.blend(g.math(n1, n2, op=14), moss_h, mode=12, amount=0.12)
    height = g.blend(twigs, height, mode=12, amount=0.3)
    ground = painted_light(g, ground, height, 0.33)
    g.material(ground, height, normal_strength=0.24, depth_scale=0.3)
    return g


def needles():
    """Cedar Deep slopes: thick litter of rust and orange cedar needles over dark gaps."""
    g = Graph("terrain_needles")
    ground, macro, brush = painted_zones(
        g, 51, 4, [(0.0, "#4A2A1A"), (0.35, "#5E3420"), (0.6, "#6E3E25"), (0.8, "#80492B")],
        [(0.0, "#4D2D1C"), (0.5, "#653A23"), (1.0, "#7E482B")])
    layers = [(52, 10, 15, "#A8602F", 0.8), (53, 8, 75, "#8A4A28", 0.75), (54, 9, 140, "#C0753A", 0.6),
              (55, 7, 100, "#5A3020", 0.6)]
    needle_h = None
    for seed, times, angle, color, amount in layers:
        n = strokes(g, seed, times, 0.3, 0.3, 5, angle, 1.0, waviness=0.15)
        ground = paint(g, color, ground, n, amount)
        needle_h = n if needle_h is None else g.math(needle_h, n, op=14)
    # Sparse moss and fern bits, and dark hollows.
    ground = g.blend(g.colorize(macro, [(0.0, "#425C2E"), (1.0, "#647F3E")], interpolation=0), ground,
                     patches(g, 56, 5, brush, 0.74, 0.05), amount=0.85)
    hollows = patches(g, 57, 7, brush, 0.7, 0.08)
    ground = paint(g, "#2E1A10", ground, hollows, 0.5)
    height = g.blend(needle_h, g.remap(hollows, [(0.0, 0.6), (1.0, 0.2)]), mode=12, amount=0.4)
    ground = painted_light(g, ground, height, 0.27)
    g.material(ground, height, normal_strength=0.27, depth_scale=0.3)
    return g


def cedar():
    """Cedar Deep paths and Timber Yard: orange-brown mud with cart ruts, sawdust and chips."""
    g = Graph("terrain_cedar")
    ground, macro, brush = painted_zones(
        g, 61, 3, [(0.0, "#63391F"), (0.3, "#7E4B27"), (0.55, "#93592B"), (0.78, "#AD7040")],
        [(0.0, "#683D22"), (0.5, "#8A5530"), (1.0, "#AA6D3C")])
    # Ruts: long painted bands along the tile, darker in the groove, lit on the edge.
    ruts = g.warp(g.node("noise_anisotropic", seed=62, scale_x=3, scale_y=24, smoothness=1, interpolation=1), brush, 0.04)
    ground = g.blend(g.colorize(ruts, [(0.0, "#5A3418"), (0.4, "#808080"), (0.6, "#808080"), (1.0, "#C8894E")]), ground, mode=6, amount=0.55)
    # Sawdust heaps, warm orange, and wood chips.
    saw = patches(g, 63, 5, brush, 0.66, 0.05)
    ground = g.blend(g.colorize(macro, [(0.0, "#A9592A"), (0.6, "#C46C35"), (1.0, "#D8884A")], interpolation=0), ground, saw, amount=0.85)
    chips = g.math(strokes(g, 64, 5, 0.22, 0.7, 3, 40, 1.0, waviness=0.0, sparse=brush), g.remap(saw, [(0.0, 0.35), (1.0, 1.0)]))
    ground = paint(g, "#D39A62", ground, chips, 0.6)
    # Puddles in the ruts that mirror the sky, and grass at the edges.
    puddle = g.math(g.remap(ruts, [(0.0, 1.0), (0.12, 1.0), (0.17, 0.0), (1.0, 0.0)]), patches(g, 65, 4, brush, 0.6, 0.08))
    ground = paint(g, "#4E5450", ground, puddle, 0.75)
    ground = paint(g, "#A8BCC4", ground, g.math(puddle, strokes(g, 66, 5, 0.4, 0.5, 2, 0, 0.2, waviness=0.1)), 0.6)
    ground = g.blend(g.colorize(macro, [(0.0, "#4E6A2E"), (1.0, "#7A9A3E")], interpolation=0), ground,
                     patches(g, 67, 5, brush, 0.76, 0.05), amount=0.85)
    wet = g.remap(puddle, [(0.0, 1.0), (1.0, 0.3)])
    height = g.blend(g.blend(saw, ruts, mode=12, amount=0.5), g.remap(puddle, [(0.0, 1.0), (1.0, 0.0)]), mode=2, amount=1.0)
    height = g.blend(chips, height, mode=12, amount=0.25)
    ground = painted_light(g, ground, height, 0.33)
    g.material(ground, height, roughness=wet, normal_strength=0.21, depth_scale=0.3)
    return g


MATERIALS = {
    "marsh": marsh,
    "hill": hill,
    "mud": mud,
    "humus": humus,
    "needles": needles,
    "cedar": cedar,
}


def main(argv):
    out = argv[1]
    names = argv[2:] or list(MATERIALS)
    os.makedirs(out, exist_ok=True)
    for name in names:
        MATERIALS[name]().save(os.path.join(out, "terrain_%s.ptex" % name))
        print(name)


if __name__ == "__main__":
    main(sys.argv)
