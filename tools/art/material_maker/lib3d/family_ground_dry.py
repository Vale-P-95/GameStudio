"""Dry ground of the library: Hollow Plains, Eight Vales, Floe and Scrivenhold.

Everything is a Material Maker graph. Scattered things (tufts, stones, clods, flowers) are
small sprites, baked in a buffer and laid out with tiler_advanced: each instance gets its own
position, turn, size, height and colour from seeded noise, so no two neighbours look alike.
"""
import os

from common import Material

HARD = [(0.0, 0.0), (0.004, 0.0), (0.02, 1.0), (1.0, 1.0)]


def _export_is_depth():
    """Material Maker's Godot export writes the heightmap as depth (1 - height). True while
    build.py takes that file as it is, so the recipes must hand the material the depth."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build.py"), encoding="utf-8") as f:
        line = next((l for l in f if 'load("heightmap"' in l), "")
    return "1.0 -" not in line and "1 -" not in line


# Shared helpers -------------------------------------------------------------------------
def material(g, albedo, height, **settings):
    """g.material with the normal map from the height and a heightmap the build reads upright."""
    g.material(albedo, height, **settings)
    if not _export_is_depth():
        return
    flip = g.remap(height, [(0.0, 1.0), (1.0, 0.0)])
    for link in g.connections:
        if link["to"] == "Material" and link["to_port"] == 6:
            link["from"] = flip


def fbm(g, seed, scale, iterations=4, persistence=0.55, scale_y=None, noise=1):
    return g.node("fbm2", seed=seed, noise=noise, scale_x=scale, scale_y=scale_y or scale, folds=0,
                  iterations=iterations, persistence=persistence, offset=0)


def buffered(g, src, size=9):
    return g.link(src, g.node("buffer", size=size))


def maxi(g, a, b):
    return g.math(a, b, op=14)


def add(g, a, b, amount):
    """a + (b - 0.5) * amount."""
    return g.math(g.math(a, times(g, b, amount), op=0), g.node("uniform_greyscale", color=amount / 2), op=1)


def times(g, a, k):
    return g.math(a, op=2, default_b=k)


def plus(g, a, b):
    return g.math(a, b, op=0)


def above(g, top, base):
    """White where the height of `top` is over the height of `base`."""
    return g.remap(g.math(top, base, op=1), HARD)


def sprite_rock(g, seed, sides, roughness=0.09, facet=0.45):
    """An irregular bevelled stone with a tilted, faceted top (height, white = high)."""
    shape = g.node("shape", shape=1, sides=sides, radius=0.82, edge=0.42)
    bent = g.warp(shape, fbm(g, seed, 4, 3), roughness)
    cells = g.node("voronoi", seed=seed + 1, scale_x=3, scale_y=3, stretch_x=1, stretch_y=1,
                   intensity=1.0, randomness=1.0)
    tops = g.remap(g.link(cells, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 0, 0),
                   [(0.0, 1.0), (1.0, 1.0 - facet)])
    tilt = g.remap(g.node("pattern", mix=0, x_wave=3, x_scale=1, y_wave=4, y_scale=1),
                   [(0.0, 1.0), (1.0, 0.68)])
    return buffered(g, g.math(g.math(g.remap(bent, [(0.0, 0.0), (0.25, 0.45), (0.7, 0.85), (1.0, 1.0)]),
                                     tops, op=2), tilt, op=2))


def scatter(g, sprite, seed, count, size, jitter=0.7, turn=360.0, low=0.55, high=1.0, keep=0.0,
            aspect=1.0, patches=None, overlap=1):
    """count x count instances of `sprite`, `size` in tile units. Returns the tiler node:
    port 0 is the height, port 1 a random grey-ish colour per instance."""
    n = g.node("tiler_advanced", tx=count, ty=count, overlap=overlap, inputs=0, translate_x=jitter,
               translate_y=jitter, rotate=turn, scale_x=size * 0.65 * aspect, scale_y=size * 0.65, variations=False)
    rnd = lambda k: g.node("color_noise", seed=seed * 17 + k, size=8)
    lift = g.remap(rnd(1), [(0.0, 0.0), (max(keep - 0.001, 0.0), 0.0), (keep, low), (0.8, high), (1.0, high)])
    if patches is not None:
        lift = g.math(lift, patches, op=2)
    g.link(sprite, n, 0, 0)
    g.link(lift, n, 0, 1)
    g.link(rnd(2), n, 0, 2)
    g.link(rnd(3), n, 0, 4)
    g.link(rnd(4), n, 0, 5)
    g.link(rnd(5), n, 0, 6)
    size_rnd = g.remap(rnd(6), [(0.0, 0.62), (0.25, 0.65), (0.75, 1.0), (1.0, 1.0)])  # a ramp cannot go over 1
    g.link(size_rnd, n, 0, 7)
    g.link(size_rnd, n, 0, 8)
    return n


def tint(g, tiler, stops):
    """Colour per instance, taken from a list of colours."""
    value = g.link(tiler, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0)
    step = [(0.3 + 0.4 * i / len(stops), c) for i, c in enumerate(stops)]
    return g.colorize(value, step, interpolation=0)


def shade(g, color, height, stops):
    """Multiplies a colour by a grey ramp of the height (dark foot, light top)."""
    top = [(p, min(v, 1.0)) for p, v in stops]  # a ramp over 1 has no grey: it breaks the hex colour
    return g.blend(g.remap(height, top), color, mode=2, amount=1.0)


def speckle(g, color, seed, scale, dark, light, amount=0.8):
    noise = fbm(g, seed, scale, 3, 0.6)
    s = g.colorize(noise, [(0.0, dark), (0.3, dark), (0.5, "#808080"), (0.7, light), (1.0, light)])
    return g.blend(s, color, mode=6, amount=amount * 0.55)


def sprite_tuft(g, seed, blades, rings, radius, width, length, bend=22.0):
    """A clump seen from above: blades leaning out from the middle."""
    blade = g.node("shape", shape=0, sides=6, radius=1.0, edge=1.0)
    n = g.node("circle_splatter", seed=seed, count=blades, rings=rings, inputs=0, scale_x=width,
               scale_y=length, radius=radius, spiral=1.0, i_rotate=1.0, i_scale=0.0, rotate=bend,
               scale=0.35, value=0.55, variations=False)
    g.link(blade, n)
    lifted = g.remap(n, [(0.0, 0.0), (0.08, 0.35), (0.5, 0.85), (1.0, 1.0)])
    return buffered(g, g.warp(lifted, fbm(g, seed + 1, 3, 2), 0.075))


def earth(g, seed, colors):
    """Trodden earth with lumps and grit: (height 0..1, colour)."""
    lumps = fbm(g, seed, 5, 5, 0.6)
    grit = scatter(g, sprite_rock(g, seed + 2, 6), seed + 3, 34, 0.028, keep=0.5, low=0.4)
    height = buffered(g, maxi(g, times(g, lumps, 0.7), grit), 11)
    color = g.colorize(fbm(g, seed + 5, 4, 3), [(0.3, colors[0]), (0.5, colors[1]), (0.7, colors[2])])
    color = g.blend(tint(g, grit, ["#8D7B5E", "#A8936C", "#77654F", "#BBA57C"]), color, above(g, grit, times(g, lumps, 0.7)))
    return height, speckle(g, color, seed + 4, 90, "#3A3024", "#D0BE98", 0.55)


# Materials ------------------------------------------------------------------------------
def straw_grass(g):
    soil_h, soil = earth(g, 11, ["#80593A", "#93683F", "#A57A4C"])
    patches = g.remap(g.warp(fbm(g, 21, 2, 3), fbm(g, 22, 6, 3), 0.05),
                      [(0.0, 0.0), (0.4, 0.0), (0.47, 1.0), (1.0, 1.0)])
    stalk = buffered(g, g.node("shape", shape=0, sides=6, radius=1.0, edge=0.8))
    loose = scatter(g, stalk, 51, 26, 0.1, aspect=0.085, turn=120.0, keep=0.45, low=0.5)
    mat = scatter(g, stalk, 52, 40, 0.11, aspect=0.1, turn=75.0, keep=0.04, low=0.5, jitter=1.0,
                  patches=patches, overlap=2)
    under = scatter(g, sprite_tuft(g, 31, 40, 3, 0.2, 0.06, 0.52, 34.0), 32, 14, 0.15, keep=0.12, low=0.6,
                    patches=patches, turn=80.0, jitter=0.95)
    tufts = scatter(g, sprite_tuft(g, 41, 80, 5, 0.25, 0.055, 0.52, 34.0), 42, 6, 0.33, keep=0.15, low=0.7,
                    patches=patches, turn=70.0, jitter=0.9)
    h_soil = times(g, soil_h, 0.24)
    h_loose = maxi(g, times(g, loose, 0.32), times(g, mat, 0.45))
    h_under = times(g, under, 0.68)
    h_tuft = times(g, tufts, 1.0)
    col = g.blend(g.colorize(fbm(g, 23, 2, 4), [(0.35, "#8C8C8C"), (0.65, "#767676")]), soil, mode=6,
                  amount=0.7)
    col = g.blend(tint(g, loose, ["#C9A45C", "#E2C47E", "#A9854A"]), col, above(g, times(g, loose, 0.32), h_soil))
    col = g.blend(tint(g, mat, ["#CFA650", "#E8CA7C", "#A88038", "#B99C58"]), col,
                  above(g, times(g, mat, 0.45), h_soil))
    base = maxi(g, h_soil, h_loose)
    halo = g.remap(g.link(buffered(g, maxi(g, under, tufts), 10), g.node("fast_blur", sigma=18.0)),
                   [(0.0, 1.0), (0.35, 0.68), (1.0, 0.6)])
    col = g.blend(halo, col, mode=2, amount=0.85)
    c_under = shade(g, tint(g, under, ["#C29440", "#D6AA52", "#A8863E", "#B68E42"]), under,
                    [(0.0, 0.55), (0.45, 0.85), (1.0, 1.05)])
    col = g.blend(c_under, col, above(g, h_under, base))
    base = maxi(g, base, h_under)
    c_tuft = shade(g, tint(g, tufts, ["#E0B455", "#F2D07A", "#CB9842", "#EAC466", "#B8AC55"]), tufts,
                   [(0.0, 0.52), (0.4, 0.84), (0.75, 1.08), (1.0, 1.08)])
    c_tuft = g.blend(g.remap(tufts, [(0.0, 0.0), (0.55, 0.0), (1.0, 0.75)]), c_tuft, mode=3, amount=0.3)
    col = g.blend(c_tuft, col, above(g, h_tuft, base))
    height = maxi(g, base, h_tuft)
    material(g, speckle(g, col, 61, 70, "#5A452A", "#FFF0BC", 0.45), height,
             roughness=g.remap(fbm(g, 62, 24), [(0.0, 0.8), (1.0, 0.96)]), normal_strength=0.75)


def ploughed_furrows(g):
    wave = g.node("pattern", mix=0, x_wave=0, x_scale=6, y_wave=4, y_scale=1)
    wobble = fbm(g, 101, 3, 4, 0.55)
    wave = g.warp(g.warp(wave, wobble, 0.05), fbm(g, 102, 14, 3), 0.012)
    ridge = buffered(g, g.remap(wave, [(0.0, 0.0), (0.14, 0.04), (0.42, 0.5), (0.72, 0.86), (1.0, 0.92)],
                                interpolation=2), 11)
    crown = g.remap(ridge, [(0.0, 0.25), (0.35, 0.7), (1.0, 1.0)])
    rock_a, rock_b = sprite_rock(g, 111, 6, 0.14, 0.5), sprite_rock(g, 121, 7, 0.16, 0.5)
    big = scatter(g, rock_a, 112, 10, 0.16, keep=0.4, low=0.65, patches=crown, jitter=0.9)
    mid = scatter(g, rock_b, 122, 20, 0.08, keep=0.3, low=0.5, jitter=0.9)
    lumps = fbm(g, 131, 9, 4, 0.55)
    soil_h = plus(g, times(g, ridge, 0.6), times(g, lumps, 0.16))
    h_big = times(g, plus(g, times(g, ridge, 0.6), times(g, big, 0.45)), 1.0)
    h_big = g.math(h_big, g.remap(big, HARD), op=2)
    h_mid = g.math(plus(g, times(g, ridge, 0.6), times(g, mid, 0.3)), g.remap(mid, HARD), op=2)
    col = g.colorize(ridge, [(0.0, "#2E1D16"), (0.25, "#45291B"), (0.6, "#77482A"), (1.0, "#94603A")])
    col = g.blend(g.colorize(lumps, [(0.3, "#606060"), (0.7, "#9E9E9E")]), col, mode=6, amount=0.45)
    c_mid = shade(g, tint(g, mid, ["#8A5A36", "#9E6E45", "#744A2E", "#AD8156"]), mid,
                  [(0.0, 0.55), (0.6, 0.95), (1.0, 1.0)])
    c_mid = g.blend(c_mid, col, g.remap(ridge, [(0.0, 0.45), (0.5, 1.0), (1.0, 1.0)]))
    col = g.blend(c_mid, col, above(g, h_mid, soil_h))
    base = maxi(g, soil_h, h_mid)
    c_big = shade(g, tint(g, big, ["#9A643C", "#B07C4E", "#83542F", "#A8754A"]), big,
                  [(0.0, 0.45), (0.45, 0.85), (1.0, 1.08)])
    col = g.blend(c_big, col, above(g, h_big, base))
    base = maxi(g, base, h_big)
    stubble = scatter(g, buffered(g, g.node("shape", shape=0, sides=6, radius=1.0, edge=0.7)), 141, 20,
                      0.07, aspect=0.09, turn=180.0, keep=0.62, low=0.8, patches=g.remap(ridge, [(0.45, 0.0), (0.7, 1.0)]))
    h_st = g.math(plus(g, times(g, ridge, 0.6), times(g, stubble, 0.34)), g.remap(stubble, HARD), op=2)
    col = g.blend(tint(g, stubble, ["#D2AC62", "#E6C884", "#B28C4C"]), col, above(g, h_st, base))
    col = speckle(g, col, 151, 80, "#2A1A12", "#E0B98A", 0.6)
    rough = g.remap(ridge, [(0.0, 0.68), (0.3, 0.86), (1.0, 0.96)])
    material(g, col, maxi(g, base, h_st), roughness=rough, normal_strength=0.85)


def cracked_earth(g):
    bend, bend2 = fbm(g, 201, 4, 4, 0.55), fbm(g, 202, 18, 3)

    def warped(src):
        return g.warp(g.warp(src, bend, 0.05), bend2, 0.012)

    cells = g.node("voronoi", seed=203, scale_x=5, scale_y=5, stretch_x=1, stretch_y=1,
                   intensity=1.0, randomness=0.95)
    edge = buffered(g, warped(g.link(cells, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0)), 11)
    small = g.node("voronoi", seed=204, scale_x=15, scale_y=15, stretch_x=1, stretch_y=1,
                   intensity=1.0, randomness=1.0)
    edge2 = warped(g.link(small, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0))
    # curled plates: the lip next to a crack stands above the middle
    plate = g.remap(edge, [(0.0, 0.0), (0.025, 0.08), (0.05, 0.7), (0.1, 0.96), (0.18, 0.84), (0.4, 0.7),
                           (1.0, 0.66)])
    where = g.remap(fbm(g, 205, 3, 3), [(0.0, 0.0), (0.45, 0.0), (0.58, 1.0), (1.0, 1.0)])
    thin = g.math(g.remap(edge2, [(0.0, 1.0), (0.025, 0.7), (0.06, 0.0), (1.0, 0.0)]), where, op=2)
    mask = g.remap(edge, [(0.0, 1.0), (0.04, 1.0), (0.05, 0.0), (1.0, 0.0)])
    fill = g.link(mask, g.node("fill"))
    tilt = g.link(fill, g.node("fill_to_gradient", seed=206,
                               grad={"type": "Gradient", "interpolation": 1, "points": [
                                   {"pos": 0, "r": 0, "g": 0, "b": 0, "a": 1},
                                   {"pos": 1, "r": 1, "g": 1, "b": 1, "a": 1}]},
                               mode=0, layers=1, rotate=0, r_rotate=1.0, r_offset=0.0))
    grey = g.link(fill, g.node("fill_to_random_grey", seed=207, edgecolor=0.5))
    grain = fbm(g, 208, 28, 5, 0.65)
    pebble = scatter(g, sprite_rock(g, 211, 6), 212, 15, 0.05, keep=0.66, low=0.6, jitter=0.9)
    height = g.math(plate, g.remap(tilt, [(0.0, 0.68), (1.0, 1.0)]), op=2)
    height = g.math(height, g.remap(thin, [(0.0, 1.0), (1.0, 0.55)]), op=2)
    height = add(g, height, grain, 0.14)
    h_peb = g.math(plus(g, times(g, height, 0.75), times(g, pebble, 0.35)), g.remap(pebble, HARD), op=2)
    base_h = times(g, height, 0.8)
    col = g.colorize(grey, [(0.0, "#B0804F"), (0.25, "#C49562"), (0.5, "#D2A872"), (0.75, "#BC8A5A"),
                            (1.0, "#DDB880")])
    col = g.blend(g.colorize(bend, [(0.3, "#606060"), (0.7, "#A0A0A0")]), col, mode=6, amount=0.8)
    col = shade(g, col, plate, [(0.0, 0.3), (0.5, 0.7), (0.9, 1.05), (1.0, 1.05)])
    col = g.blend(g.node("uniform", color={"r": 0.33, "g": 0.2, "b": 0.14, "a": 1, "type": "Color"}), col,
                  g.math(thin, op=2, default_b=0.85))
    col = g.blend(tint(g, pebble, ["#8C7A66", "#A59177", "#D4BF99", "#76695C"]), col, above(g, h_peb, base_h))
    col = speckle(g, col, 213, 80, "#6B4C32", "#F5DDAF", 0.6)
    material(g, col, maxi(g, base_h, h_peb), roughness=g.remap(grain, [(0.0, 0.8), (1.0, 0.96)]),
               normal_strength=0.9)


def gravel_scree(g):
    ground = fbm(g, 301, 8, 5, 0.6)
    a, b, c = sprite_rock(g, 311, 5), sprite_rock(g, 321, 6, 0.11), sprite_rock(g, 331, 7)
    fine = scatter(g, c, 302, 40, 0.046, keep=0.05, low=0.45, jitter=0.95)
    mid = scatter(g, b, 303, 15, 0.125, keep=0.12, low=0.55, jitter=0.95)
    big = scatter(g, a, 304, 6, 0.27, keep=0.38, low=0.65, jitter=0.95)
    big2 = scatter(g, b, 305, 3, 0.4, keep=0.5, low=0.8, jitter=0.9)
    height = times(g, ground, 0.2)
    col = g.colorize(g.warp(fbm(g, 306, 2, 4), ground, 0.05), [(0.35, "#54473C"), (0.65, "#8C7760")])
    layers = [(fine, 0.36, ["#8E8A86", "#A39A8C", "#716E72", "#B4AA98"]),
              (mid, 0.66, ["#96928F", "#ABA294", "#7C7B84", "#B9AC93", "#877B70"]),
              (big, 0.9, ["#A19C96", "#B7AD9C", "#858591", "#AA9A84"]),
              (big2, 1.0, ["#ABA59C", "#8D8C98", "#BBAE96"])]
    for i, (layer, k, colors) in enumerate(layers):
        h = times(g, layer, k)
        c_l = shade(g, tint(g, layer, colors), layer, [(0.0, 0.55), (0.4, 0.88), (1.0, 1.08)])
        c_l = speckle(g, c_l, 340 + i, 40 - i * 6, "#565058", "#E8DEC8", 0.65)
        col = g.blend(c_l, col, above(g, h, height))
        height = buffered(g, maxi(g, height, h), 11)
    lichen = g.remap(fbm(g, 351, 9, 5, 0.7), [(0.0, 0.0), (0.6, 0.0), (0.66, 0.75), (1.0, 0.8)])
    lichen = g.math(lichen, g.remap(height, [(0.0, 0.0), (0.45, 0.0), (0.65, 1.0), (1.0, 1.0)]), op=2)
    col = g.blend(g.node("uniform", color={"r": 0.62, "g": 0.6, "b": 0.3, "a": 1, "type": "Color"}), col, lichen)
    material(g, col, height, roughness=g.remap(ground, [(0.0, 0.72), (1.0, 0.94)]), normal_strength=0.9)


def meadow_turf(g):
    soil_h, soil = earth(g, 401, ["#3B2C1C", "#514023", "#66522E"])
    short = scatter(g, sprite_tuft(g, 411, 30, 3, 0.2, 0.085, 0.42), 412, 17, 0.16, keep=0.0, low=0.6,
                    jitter=0.95)
    tall = scatter(g, sprite_tuft(g, 421, 44, 4, 0.24, 0.07, 0.5), 422, 8, 0.27, keep=0.45, low=0.7,
                   jitter=0.95)
    leaf = g.node("circle_splatter", seed=431, count=3, rings=1, inputs=0, scale_x=0.42, scale_y=0.46,
                  radius=0.2, spiral=0.0, i_rotate=1.0, i_scale=0.0, rotate=6.0, scale=0.05, value=0.1,
                  variations=False)
    g.link(g.node("shape", shape=0, sides=6, radius=1.0, edge=0.5), leaf)
    patch = g.remap(fbm(g, 432, 3, 3), [(0.0, 0.0), (0.52, 0.0), (0.58, 1.0), (1.0, 1.0)])
    clover = scatter(g, buffered(g, leaf), 433, 22, 0.07, keep=0.1, low=0.75, patches=patch, jitter=0.9)
    petals = g.node("circle_splatter", seed=441, count=6, rings=1, inputs=0, scale_x=0.24, scale_y=0.42,
                    radius=0.22, spiral=0.0, i_rotate=1.0, i_scale=0.0, rotate=4.0, scale=0.05, value=0.05,
                    variations=False)
    g.link(g.node("shape", shape=0, sides=6, radius=1.0, edge=0.3), petals)
    flower = buffered(g, petals)
    heart = buffered(g, g.node("shape", shape=0, sides=6, radius=0.24, edge=0.3))
    drift = g.remap(fbm(g, 442, 4, 3), [(0.0, 0.15), (0.45, 0.15), (0.55, 1.0), (1.0, 1.0)])
    blade = buffered(g, g.node("shape", shape=0, sides=6, radius=1.0, edge=0.8))
    mat = scatter(g, blade, 402, 46, 0.1, aspect=0.17, keep=0.02, low=0.5, jitter=1.0, overlap=2)
    base = times(g, soil_h, 0.25)
    col = soil
    for layer, k, colors in [(mat, 0.42, ["#55752A", "#6D8A32", "#46662A", "#85933C"]),
                             (short, 0.56, ["#4F7A2A", "#628C30", "#7A9C36", "#436C30"]),
                             (clover, 0.66, ["#3F7A3C", "#4E8A42", "#2F6638"]),
                             (tall, 0.86, ["#76962F", "#8FAA3A", "#5C852C", "#A9AE48"])]:
        h = times(g, layer, k)
        c_l = shade(g, tint(g, layer, colors), layer, [(0.0, 0.45), (0.4, 0.8), (0.8, 1.08), (1.0, 1.15)])
        col = g.blend(c_l, col, above(g, h, base))
        base = buffered(g, maxi(g, base, h), 11)
    height = base
    col = speckle(g, col, 451, 60, "#2F4A22", "#E6EE9A", 0.55)
    for i, (color, core, count, size, keep) in enumerate([("#F4EEDC", "#E8A92E", 15, 0.056, 0.62),
                                                          ("#F2C73C", "#C77A1E", 19, 0.044, 0.64),
                                                          ("#9C7BC8", "#F0D27A", 17, 0.048, 0.66)]):
        # the same seed lays petals and heart on the same spots
        f = scatter(g, flower, 460 + i, count, size, keep=keep, low=0.8, patches=drift, jitter=0.9)
        e = scatter(g, heart, 460 + i, count, size, keep=keep, low=0.8, patches=drift, jitter=0.9)
        on = g.remap(f, [(0.0, 0.0), (0.04, 0.0), (0.1, 1.0), (1.0, 1.0)])
        paint = shade(g, g.node("uniform", color=_rgb(color)), f, [(0.0, 0.62), (0.5, 1.0), (1.0, 1.0)])
        paint = g.blend(g.node("uniform", color=_rgb(core)), paint,
                        g.remap(e, [(0.0, 0.0), (0.1, 0.0), (0.3, 1.0), (1.0, 1.0)]))
        col = g.blend(paint, col, on)
        height = maxi(g, height, g.math(plus(g, times(g, f, 0.14), g.node("uniform_greyscale", color=0.78)), on, op=2))
    material(g, col, height, roughness=g.remap(fbm(g, 452, 16), [(0.0, 0.72), (1.0, 0.94)]),
               normal_strength=0.7)


def _rgb(color):
    from ptex import hex_rgba
    return hex_rgba(color)


def wind_snow(g):
    bend = fbm(g, 501, 3, 4, 0.5)
    drifts = g.warp(fbm(g, 502, 2, 3, 0.45), bend, 0.12)
    drifts = g.remap(drifts, [(0.2, 0.0), (0.5, 0.45), (0.8, 1.0)])
    # sastrugi: long crests across the wind, gentle on one side and sharp on the other
    waves = g.node("pattern", mix=0, x_wave=4, x_scale=1, y_wave=3, y_scale=7)
    waves = g.warp(g.warp(waves, bend, 0.17), fbm(g, 503, 7, 4), 0.035)
    crest = g.remap(waves, [(0.0, 0.35), (0.1, 0.0), (0.55, 0.35), (0.9, 0.95), (0.97, 1.0), (1.0, 0.35)])
    where = g.remap(g.warp(fbm(g, 504, 4, 3), bend, 0.1), [(0.0, 0.12), (0.4, 0.15), (0.58, 1.0), (1.0, 1.0)])
    sastrugi = buffered(g, g.math(crest, where, op=2), 11)
    cells = g.node("voronoi", seed=505, scale_x=6, scale_y=8, stretch_x=1, stretch_y=1,
                   intensity=1.0, randomness=1.0)
    edge = g.warp(g.link(cells, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0),
                  fbm(g, 506, 12, 4), 0.04)
    plates = g.math(g.remap(edge, [(0.0, 0.0), (0.03, 0.3), (0.09, 1.0), (1.0, 1.0)]),
                    g.node("uniform_greyscale", color=1.0), op=2)
    broken = g.remap(g.warp(fbm(g, 507, 3, 3), bend, 0.1), [(0.0, 0.0), (0.5, 0.0), (0.6, 1.0), (1.0, 1.0)])
    step = g.math(g.remap(plates, [(0.0, 1.0), (1.0, 0.0)]), broken, op=2)
    lump = scatter(g, sprite_rock(g, 511, 8, 0.12, 0.2), 512, 14, 0.07, keep=0.68, low=0.5, jitter=0.95)
    lump = g.link(lump, g.node("fast_blur", sigma=3.0))
    grain = fbm(g, 513, 56, 4, 0.6)
    height = plus(g, plus(g, times(g, drifts, 0.45), times(g, sastrugi, 0.38)), times(g, lump, 0.16))
    height = g.math(plus(g, height, g.node("uniform_greyscale", color=0.1)), times(g, step, 0.07), op=1)
    height = buffered(g, add(g, height, grain, 0.035), 11)
    col = g.colorize(height, [(0.08, "#8FA8CC"), (0.24, "#AFC2DC"), (0.42, "#CBD7E8"), (0.62, "#DEE4EC"),
                              (0.85, "#EFEDE9")])
    lee = g.remap(waves, [(0.0, 1.0), (0.14, 0.7), (0.3, 0.0), (0.95, 0.0), (1.0, 1.0)])
    col = g.blend(g.node("uniform", color=_rgb("#849DC8")), col, g.math(g.math(lee, where, op=2), op=2, default_b=0.8))
    col = g.blend(g.node("uniform", color=_rgb("#8AA3C6")), col, g.math(step, op=2, default_b=0.35))
    # bare blue ice where the wind has scoured the hollows
    ice = g.math(g.remap(drifts, [(0.0, 1.0), (0.1, 1.0), (0.2, 0.0), (1.0, 0.0)]),
                 g.remap(sastrugi, [(0.0, 1.0), (0.2, 1.0), (0.4, 0.0), (1.0, 0.0)]), op=2)
    cracks = g.warp(g.link(g.node("voronoi", seed=521, scale_x=9, scale_y=9, stretch_x=1, stretch_y=1,
                                  intensity=1.0, randomness=1.0),
                           g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0), bend, 0.06)
    icecol = g.colorize(g.warp(fbm(g, 522, 6, 5, 0.65), bend, 0.1),
                        [(0.3, "#4F82AC"), (0.55, "#77AACB"), (0.75, "#A8CFE0")])
    icecol = g.blend(g.node("uniform", color=_rgb("#D8EEF4")), icecol,
                     g.remap(cracks, [(0.0, 0.8), (0.025, 0.0), (1.0, 0.0)]))
    col = g.blend(icecol, col, ice)
    col = speckle(g, col, 531, 110, "#97AACB", "#FFFFFF", 0.4)
    rough = g.blend(g.node("uniform_greyscale", color=0.22), g.remap(grain, [(0.0, 0.55), (1.0, 0.86)]), ice)
    material(g, col, height, roughness=rough, normal_strength=0.8)


def granite_setts(g):
    arcs = g.node("arc_pavement", repeat=2, rows=10, bricks=5, mortar=0.055, bevel=0.24)
    bend, bend2 = fbm(g, 601, 6, 4, 0.55), fbm(g, 602, 24, 3)

    def warped(src, port=0):
        first = g.node("warp", mode=0, amount=0.018, eps=0.02)
        g.link(src, first, port, 0)
        g.link(bend, first, 0, 1)
        return g.warp(first, bend2, 0.006)

    stone = buffered(g, warped(arcs), 11)
    ident = buffered(g, warped(arcs, 1), 11)
    value = g.link(ident, g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True))
    rnd2 = g.link(g.link(ident, g.node("decompose"), 0, 0), g.node("math", op=2, default_in1=0,
                                                                   default_in2=1.0, clamp=True), 1, 0)
    col = g.colorize(value, [(0.2, "#8E8A90"), (0.3, "#A89A92"), (0.38, "#77767F"), (0.45, "#B3A594"),
                             (0.52, "#8A7F86"), (0.58, "#9D9C9A"), (0.66, "#B59690"), (0.74, "#6F7078"),
                             (0.82, "#C0B29C")], interpolation=0)
    mottle = fbm(g, 603, 14, 5, 0.65)
    col = g.blend(g.colorize(mottle, [(0.3, "#5C5C5C"), (0.7, "#A4A4A4")]), col, mode=6, amount=0.8)
    dots = fbm(g, 604, 96, 2, 0.7)
    col = g.blend(g.node("uniform", color=_rgb("#4A424A")), col,
                  g.remap(dots, [(0.0, 0.75), (0.34, 0.0), (1.0, 0.0)]))
    col = g.blend(g.node("uniform", color=_rgb("#E6DCCB")), col,
                  g.remap(dots, [(0.0, 0.0), (0.66, 0.0), (0.74, 0.7), (1.0, 0.7)]))
    dome = g.remap(stone, [(0.0, 0.0), (0.2, 0.6), (0.5, 0.92), (1.0, 1.0)])
    height = g.math(dome, g.remap(rnd2, [(0.0, 0.74), (1.0, 1.0)]), op=2)
    height = add(g, add(g, height, mottle, 0.16), dots, 0.04)
    worn = g.remap(stone, [(0.0, 0.0), (0.7, 0.0), (1.0, 1.0)])
    col = g.blend(worn, col, mode=3, amount=0.14)
    grit = fbm(g, 605, 64, 4, 0.65)
    joint = g.colorize(grit, [(0.3, "#2E2624"), (0.55, "#4E4238"), (0.75, "#776650")])
    moss = g.colorize(grit, [(0.3, "#34421F"), (0.55, "#566A2A"), (0.75, "#83913C")])
    where = g.remap(fbm(g, 606, 3, 4), [(0.0, 0.0), (0.52, 0.0), (0.62, 1.0), (1.0, 1.0)])
    joint = g.blend(moss, joint, where)
    col = g.blend(col, joint, g.remap(stone, [(0.0, 0.0), (0.02, 0.0), (0.14, 1.0), (1.0, 1.0)]))
    jh = g.math(times(g, grit, 0.16), times(g, where, 0.1), op=0)
    height = maxi(g, height, jh)
    rough = g.blend(g.remap(rnd2, [(0.0, 0.5), (1.0, 0.72)]), g.node("uniform_greyscale", color=0.95),
                    g.remap(stone, [(0.0, 0.0), (0.02, 0.0), (0.2, 1.0), (1.0, 1.0)]))
    material(g, col, height, roughness=rough, normal_strength=0.85)


MATERIALS = {
    "straw_grass": Material(straw_grass, 3.0, 0.12, "ground_dry", ("hollow_plains",),
                            "Erba secca color paglia a ciuffi, con chiazze di terra nuda", cavity=0.45),
    "ploughed_furrows": Material(ploughed_furrows, 3.2, 0.18, "ground_dry", ("hollow_plains", "eight_vales"),
                                 "Solchi arati con zolle e stoppie, per i campi", cavity=0.5),
    "cracked_earth": Material(cracked_earth, 3.0, 0.07, "ground_dry", ("hollow_plains",),
                              "Terra arsa e crepata a placche, con sassolini", cavity=0.45),
    "gravel_scree": Material(gravel_scree, 3.2, 0.16, "ground_dry", ("eight_vales", "floe", "hollow_plains"),
                             "Ghiaione di pietre spigolose con licheni, per pendii e frane"),
    "meadow_turf": Material(meadow_turf, 3.0, 0.09, "ground_dry", ("eight_vales",),
                            "Prato di montagna con trifoglio e fiorellini, per i terrazzamenti", cavity=0.45),
    "wind_snow": Material(wind_snow, 4.0, 0.16, "ground_dry", ("floe",),
                          "Neve compatta dal vento, con dune, creste e ghiaccio vivo", cavity=0.12),
    "granite_setts": Material(granite_setts, 3.0, 0.05, "ground_dry", ("scrivenhold",),
                              "Selciato di granito a ventaglio, con muschio nelle fughe", cavity=0.55),
}
