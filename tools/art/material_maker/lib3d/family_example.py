"""Exemplar recipe: how a material of the library is written (the other families follow it)."""
from common import Material


def river_cobbles(g):
    stones = g.node("voronoi", seed=3, scale_x=9, scale_y=9, stretch_x=1, stretch_y=1,
                    intensity=1.0, randomness=0.85)
    brush = g.node("fbm2", seed=4, noise=1, scale_x=18, scale_y=18, folds=0, iterations=4,
                   persistence=0.55, offset=0)
    borders = g.warp(stones, brush, 0.012)  # port 0 of the warp follows the cell distance
    edge = g.warp(g.link(stones, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0), brush, 0.012)
    dome = g.remap(edge, [(0.0, 0.0), (0.04, 0.05), (0.14, 0.62), (0.34, 0.92), (1.0, 1.0)], interpolation=2)
    grain = g.node("fbm2", seed=8, noise=1, scale_x=48, scale_y=48, folds=0, iterations=4,
                   persistence=0.6, offset=0)
    height = g.blend(grain, dome, mode=2, amount=0.22)
    cell = g.node("fill_to_random_grey", edgecolor=1.0)
    fill = g.node("fill")
    g.link(dome if False else g.remap(edge, [(0.0, 1.0), (0.05, 1.0), (0.06, 0.0), (1.0, 0.0)]), fill)
    g.link(fill, cell)
    stone = g.colorize(cell, [(0.0, "#6E6A64"), (0.3, "#8C8275"), (0.55, "#9C9486"), (0.8, "#7D7F7A"), (1.0, "#A79A84")],
                       interpolation=0)
    speck = g.colorize(brush, [(0.0, "#5F5A54"), (0.5, "#808080"), (1.0, "#B4AC9C")])
    stone = g.blend(speck, stone, mode=6, amount=0.8)
    earth = g.colorize(grain, [(0.0, "#2F251C"), (0.6, "#4A3B2A"), (1.0, "#6A5A3E")])
    albedo = g.blend(stone, earth, g.remap(dome, [(0.0, 0.0), (0.12, 0.0), (0.4, 1.0), (1.0, 1.0)]))
    rough = g.remap(grain, [(0.0, 0.78), (1.0, 0.95)])
    g.material(albedo, height, roughness=rough, normal_strength=0.9, depth_scale=0.5)


MATERIALS = {}
EXAMPLE = Material(river_cobbles, 2.0, 0.06, "ground", ("stillmere",), "Ciottoli di fiume nella terra")
MATERIALS["river_cobbles"] = EXAMPLE
