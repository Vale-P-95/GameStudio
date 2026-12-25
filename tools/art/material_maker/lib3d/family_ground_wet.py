"""Wet and soft grounds: Stillmere (marsh), Cedar Deep (conifer forest), the Narrows (coast).

Every material is layered: a lumpy bed (two noise scales), then scattered elements (tufts, leaves,
needles, pebbles) with their own height, tint and angle, made with the Tiler Advanced node. The
scatter outputs go through buffers, so each layer is computed once.
"""
from common import Material

BUF = 11  # log2 of the scatter and element buffers


# Small helpers ----------------------------------------------------------------------------
def noise(g, seed, sx, sy=None, it=4, kind=1, pers=0.55):
    return g.node("fbm2", seed=seed, noise=kind, scale_x=sx, scale_y=sy or sx, folds=0,
                  iterations=it, persistence=pers, offset=0)


def cells(g, seed, scale, randomness=0.9):
    return g.node("voronoi", seed=seed, scale_x=scale, scale_y=scale, stretch_x=1, stretch_y=1,
                  intensity=1.0, randomness=randomness)


def buf(g, src, port=0):
    return g.link(src, g.node("buffer", size=BUF), port, 0)


def mul(g, a, k):
    return g.math(a, None, op=2, default_b=k)


def add(g, a, b):
    return g.math(a, b, op=0)


def mmax(g, *layers):
    out = layers[0]
    for layer in layers[1:]:
        out = g.math(out, layer, op=14)
    return out


def times(g, a, b):
    return g.math(a, b, op=2)


def step(g, src, lo, hi):
    """0 below lo, 1 above hi."""
    return g.remap(src, [(0.0, 0.0), (lo, 0.0), (hi, 1.0), (1.0, 1.0)])


def lift(g, layer, base, amp):
    """Height of a scattered layer resting at `base` with `amp` of its own relief (0 outside it)."""
    return times(g, step(g, layer, 0.01, 0.06), add(g, mul(g, layer, amp), mul(g, step(g, layer, 0.0, 0.01), base)))


def displace(g, src, seed, amount, scale=6):
    """Irregular outline: moves the lookup by two noises (+- amount of the tile)."""
    n = g.node("transform2", translate_x=amount, translate_y=amount, rotate=0, scale_x=1, scale_y=1, mode=1)
    g.link(src, n, 0, 0)
    g.link(noise(g, seed, scale), n, 0, 1)
    g.link(noise(g, seed + 1, scale), n, 0, 2)
    return n


def move(g, src, tx=0.0, ty=0.0, rot=0.0, sx=1.0, sy=1.0):
    n = g.node("transform2", translate_x=tx, translate_y=ty, rotate=rot, scale_x=sx, scale_y=sy, mode=0)
    return g.link(src, n, 0, 0)


# Elements (drawn once in the unit square) --------------------------------------------------
def disc(g):
    return g.node("shape", shape=0, sides=3, radius=0.96, edge=1.0)


def dome(g, seed=None, rough=0.0):
    d = g.remap(disc(g), [(0.0, 0.0), (0.12, 0.45), (0.35, 0.78), (0.7, 0.95), (1.0, 1.0)])
    if rough:
        d = displace(g, d, seed, rough, 3)
    return buf(g, d)


def lens(g, off=0.22):
    a = move(g, disc(g), tx=off)
    b = move(g, disc(g), tx=-off)
    return g.math(a, b, op=13)


def leaf(g, lobed=False):
    """A broad pointed leaf (or a three-pointed one) with a sunk midrib and side veins."""
    one = lens(g, 0.14)
    if lobed:
        side = move(g, one, sx=0.55, sy=0.8)
        one = move(g, one, sx=0.75)
        one = mmax(g, one, move(g, side, tx=0.2, ty=0.06, rot=58), move(g, side, tx=-0.2, ty=0.06, rot=-58))
    body = g.remap(one, [(0.0, 0.0), (0.03, 0.55), (0.15, 0.8), (0.5, 1.0), (1.0, 0.9)])
    rib = g.node("pattern", mix=0, x_wave=1, x_scale=1, y_wave=4, y_scale=1)
    rib = g.remap(rib, [(0.0, 1.0), (0.9, 1.0), (0.98, 0.68), (1.0, 0.68)])
    veins = g.node("pattern", mix=1, x_wave=1, x_scale=1, y_wave=3, y_scale=5)
    veins = g.remap(veins, [(0.0, 0.9), (0.5, 1.0), (1.0, 0.88)])
    out = times(g, times(g, body, rib), veins)
    return buf(g, displace(g, out, 620 + int(lobed), 0.05, 4))


def needle(g):
    return buf(g, g.remap(lens(g, 0.12), [(0.0, 0.0), (0.05, 0.6), (0.4, 1.0), (1.0, 1.0)]))


def blade_tuft(g, seed, blades):
    """A clump of thin curved blades seen from above, the heart standing higher than the tips."""
    blade = move(g, lens(g, 0.25), ty=-0.23, sx=0.15, sy=0.54)
    out = None
    for i in range(blades):
        length = (1.0, 0.66, 0.88, 0.52, 0.8)[(i + seed) % 5]
        one = blade if length == 1.0 else move(g, blade, sx=length, sy=length)
        one = move(g, one, rot=(i * 360.0 / blades + (i * 47 + seed * 11) % 31) % 360)
        one = mul(g, one, 0.55 + 0.45 * ((i * 3 + seed) % 5) / 4.0)
        out = one if out is None else g.math(out, one, op=14)
    heart = g.remap(disc(g), [(0.0, 0.0), (0.4, 0.0), (0.85, 1.0), (1.0, 1.0)])
    out = times(g, out, add(g, mul(g, heart, 0.35), g.remap(out, [(0.0, 0.68), (1.0, 0.68)])))
    return buf(g, displace(g, out, 600 + seed, 0.055, 3))


def scatter(g, element, grid, sx, sy, seed, rot=360, jitter=1.0, size_var=0.45, overlap=1, density=1.0):
    """Returns (height, id): height varies per instance, id is a random grey per instance.
    sx, sy are the element's size as a fraction of the tile."""
    t = g.node("tiler_advanced", seed=seed, tx=grid, ty=grid, overlap=overlap, inputs=0,
               translate_x=jitter, translate_y=jitter, rotate=rot, scale_x=sx, scale_y=sy, variations=False)
    g.link(element, t, 0, 0)
    g.link(g.node("noise_white", seed=seed + 100, size=BUF), t, 0, 2)
    g.link(g.node("noise_white", seed=seed + 101, size=BUF), t, 0, 4)
    g.link(g.node("noise_white", seed=seed + 102, size=BUF), t, 0, 5)
    g.link(g.node("noise_white", seed=seed + 103, size=BUF), t, 0, 6)
    size = g.remap(g.node("noise_white", seed=seed + 104, size=BUF),
                   [(0.0, 1.0 - size_var), (1.0, 1.0)])
    g.link(size, t, 0, 7)
    g.link(size, t, 0, 8)
    if density < 1.0:
        keep = g.remap(g.node("noise_white", seed=seed + 105, size=BUF),
                       [(0.0, 1.0), (density, 1.0), (min(1.0, density + 0.01), 0.0), (1.0, 0.0)])
        g.link(keep, t, 0, 1)
    ident = buf(g, t, 1)
    height = times(g, buf(g, t, 0), g.remap(ident, [(0.0, 0.72), (1.0, 1.0)]))
    return height, ident


def paint(g, albedo, layer, ident, stops, shade=0.62, cut=0.03):
    """Lays a scattered layer over the albedo: tint per instance, darker at its rim."""
    tint = g.colorize(ident, stops, interpolation=1)
    light = g.remap(layer, [(0.0, shade), (0.55, 0.97), (1.0, 1.0)])
    tint = g.blend(light, tint, mode=2, amount=1.0)
    return g.blend(tint, albedo, step(g, layer, cut * 0.4, cut))


def flat(g, color):
    return g.colorize(noise(g, 1, 4), [(0.0, color), (1.0, color)])


def mottled(g, src, colors):
    """Colour ramp over a noise, stretched where fbm values really lie."""
    n = len(colors) - 1
    return g.colorize(src, [(0.28 + 0.44 * i / n, c) for i, c in enumerate(colors)])


# 1. Marsh mud ------------------------------------------------------------------------------
def marsh_mud(g):
    low = noise(g, 11, 4, it=3)
    clods = displace(g, cells(g, 12, 14), 13, 0.02, 10)
    clods = g.remap(clods, [(0.0, 1.0), (0.45, 0.65), (0.8, 0.0), (1.0, 0.0)])
    mid = noise(g, 15, 16)
    ground = add(g, g.remap(low, [(0.0, 0.0), (0.33, 0.04), (0.67, 0.56), (1.0, 0.6)]),
                 add(g, mul(g, clods, 0.12), mul(g, mid, 0.1)))
    ground = buf(g, ground)
    level = 0.34
    water = g.remap(ground, [(0.0, 1.0), (level - 0.008, 1.0), (level + 0.008, 0.0), (1.0, 0.0)])

    grain = noise(g, 16, 64)
    mud = mottled(g, noise(g, 17, 6, it=3), ["#4C3A28", "#5A4A38", "#6A5436", "#735E3E"])
    mud = g.blend(g.colorize(grain, [(0.25, "#605448"), (0.5, "#808080"), (0.75, "#A09478")]), mud, mode=6, amount=0.6)
    mud = g.blend(g.colorize(clods, [(0.0, "#686058"), (1.0, "#A89C84")]), mud, mode=6, amount=0.8)
    algae = times(g, step(g, noise(g, 18, 7), 0.5, 0.6), step(g, grain, 0.38, 0.55))
    mud = g.blend(flat(g, "#6B7440"), mud, mul(g, algae, 0.85))
    # wet shore: darker and glossier just above the water
    damp = g.remap(ground, [(0.0, 1.0), (level, 1.0), (level + 0.13, 0.0), (1.0, 0.0)])
    mud = g.blend(flat(g, "#2E261C"), mud, mul(g, damp, 0.55))
    pool = mottled(g, noise(g, 19, 5), ["#27302A", "#34402F", "#4A503A"])
    pool = g.blend(flat(g, "#1D211C"), pool, g.remap(ground, [(0.0, 1.0), (0.14, 1.0), (level, 0.0), (1.0, 0.0)]))
    albedo = g.blend(pool, mud, water)

    # flattened straw, then stubble of cut reeds in clumps
    straw = needle(g)
    s_h, s_id = scatter(g, straw, 17, 0.009, 0.11, 20, size_var=0.5, density=0.55)
    s_h = times(g, s_h, step(g, noise(g, 25, 5), 0.42, 0.52))
    albedo = paint(g, albedo, s_h, s_id, [(0.2, "#7E6A3E"), (0.5, "#B59A5A"), (0.8, "#C9B377")], shade=0.75, cut=0.2)

    # clumps of cut reeds: dead leaves splayed on the mud, short round stems standing in the heart
    stub = g.remap(disc(g), [(0.0, 0.0), (0.05, 0.8), (0.3, 1.0), (0.55, 0.96), (0.75, 0.8), (1.0, 0.8)])
    stubs = [move(g, stub, tx=tx, ty=ty, sx=k, sy=k) for tx, ty, k in (
        (0.02, -0.03, 0.05), (-0.14, 0.09, 0.035), (0.19, 0.04, 0.042), (-0.04, -0.21, 0.03))]
    stem = g.remap(lens(g, 0.1), [(0.0, 0.0), (0.05, 0.45), (0.4, 0.75), (1.0, 0.8)])
    stems = [mul(g, move(g, stem, tx=tx, ty=ty, rot=a, sx=0.09, sy=k * 1.3), h) for tx, ty, a, k, h in (
        (-0.1, -0.08, 24, 0.46, 0.95), (0.11, -0.14, 312, 0.36, 0.8), (0.07, 0.16, 71, 0.42, 0.9),
        (-0.17, 0.2, 158, 0.3, 0.75), (-0.2, -0.03, 101, 0.34, 0.85))]
    splay = blade_tuft(g, 3, 7)
    reed = buf(g, mmax(g, mul(g, splay, 0.45), *stubs, *stems))
    r_h, r_id = scatter(g, reed, 12, 0.13, 0.15, 30, size_var=0.55, density=0.5)
    clump = step(g, noise(g, 26, 5, it=2), 0.46, 0.5)
    r_h = buf(g, times(g, r_h, clump))
    foot = g.remap(r_h, [(0.0, 0.0), (0.03, 1.0), (1.0, 1.0)])
    leaves = g.colorize(r_id, [(0.2, "#6E6434"), (0.5, "#A08A46"), (0.8, "#77783C")])
    leaves = g.blend(g.remap(r_h, [(0.0, 0.6), (0.4, 1.0), (1.0, 1.0)]), leaves, mode=2, amount=1.0)
    albedo = g.blend(leaves, albedo, foot)
    cane = g.colorize(r_id, [(0.2, "#B8A060"), (0.5, "#D8BC78"), (0.8, "#B4AC68")])
    pith = g.remap(r_h, [(0.0, 0.0), (0.66, 0.0), (0.7, 1.0), (1.0, 1.0)])
    albedo = g.blend(flat(g, "#7A6434"), albedo, step(g, r_h, 0.47, 0.52))
    albedo = g.blend(cane, albedo, pith)

    body = mmax(g, ground, g.remap(water, [(0.0, 0.0), (1.0, level)]))
    height = mmax(g, add(g, mul(g, body, 0.82), mul(g, times(g, grain, g.remap(water, [(0.0, 1.0), (1.0, 0.0)])), 0.05)),
                  lift(g, s_h, 0.36, 0.12), lift(g, r_h, 0.44, 0.54))
    rough = g.remap(ground, [(0.0, 0.07), (level, 0.08), (level + 0.02, 0.42), (level + 0.16, 0.8), (1.0, 0.92)])
    rough = g.blend(flat(g, "#D8D8D8"), rough, step(g, mmax(g, r_h, s_h), 0.05, 0.2))
    g.material(albedo, buf(g, height), roughness=rough, normal_strength=1.0)


# 2. Meadow tufts and clover ----------------------------------------------------------------
def meadow_tufts(g):
    low = noise(g, 41, 4, it=3)
    grain = noise(g, 42, 56)
    bed = mottled(g, noise(g, 43, 14), ["#3E3A22", "#55502C", "#6E6434"])
    bed = g.blend(g.colorize(grain, [(0.3, "#404028"), (0.5, "#808080"), (0.7, "#B0AC70")]), bed, mode=6, amount=0.8)
    albedo = bed
    # short turf everywhere: thin blades
    blade = needle(g)
    heights = []
    for i, (seed, stops) in enumerate((
            (50, [(0.2, "#4F5E2C"), (0.5, "#6D7E3C"), (0.8, "#8A9048")]),
            (60, [(0.2, "#66773A"), (0.5, "#8C9A4C"), (0.8, "#B4A65C")]))):
        h, ident = scatter(g, blade, 46, 0.0085, 0.06, seed, size_var=0.55)
        albedo = paint(g, albedo, h, ident, stops, shade=0.66, cut=0.12)
        heights.append(lift(g, h, 0.16 + 0.08 * i, 0.2))

    # clover carpets
    one = g.remap(move(g, disc(g), ty=-0.25, sx=0.44, sy=0.48), [(0.0, 0.0), (0.08, 0.7), (0.5, 1.0), (1.0, 0.85)])
    clover = mmax(g, one, move(g, one, rot=120), move(g, one, rot=240))
    mark = g.remap(disc(g), [(0.0, 1.0), (0.45, 1.0), (0.56, 0.78), (0.7, 1.0), (1.0, 1.0)])
    clover = buf(g, times(g, clover, mark))
    c_h, c_id = scatter(g, clover, 25, 0.062, 0.062, 70, size_var=0.45)
    patch = step(g, noise(g, 44, 5, it=3), 0.52, 0.55)
    c_h = buf(g, times(g, c_h, patch))
    albedo = g.blend(flat(g, "#34401F"), albedo, mul(g, patch, 0.45))
    albedo = paint(g, albedo, c_h, c_id, [(0.2, "#4C6A34"), (0.5, "#66843C"), (0.8, "#87A04E")], shade=0.55, cut=0.1)
    heights.append(lift(g, c_h, 0.38, 0.22))

    # big tufts standing above the turf, each of its own green or straw
    tufts = ((80, 11, 0.22, 0.85, [(0.15, "#56702F"), (0.45, "#7E8F45"), (0.7, "#93A052"), (0.9, "#C9A961")], 17),
             (90, 8, 0.2, 0.6, [(0.15, "#A88C48"), (0.45, "#C9A961"), (0.7, "#8F9A4C"), (0.9, "#6C8038")], 15))
    for seed, grid, size, density, stops, blades in tufts:
        h, ident = scatter(g, blade_tuft(g, seed // 10, blades), grid, size, size, seed, size_var=0.45,
                           density=density, jitter=0.9)
        h = buf(g, h)
        albedo = paint(g, albedo, h, ident, stops, shade=0.55, cut=0.08)
        heights.append(lift(g, h, 0.42, 0.56))

    no_clover = g.remap(step(g, c_h, 0.02, 0.1), [(0.0, 1.0), (1.0, 0.25)])
    dry = g.remap(noise(g, 45, 3, it=4), [(0.0, 0.0), (0.47, 0.0), (0.62, 1.0), (1.0, 1.0)])
    albedo = g.blend(g.blend(flat(g, "#A89868"), albedo, mode=6, amount=0.7), albedo, mul(g, times(g, dry, no_clover), 0.6))
    lush = g.remap(noise(g, 46, 3, it=4), [(0.0, 1.0), (0.38, 1.0), (0.52, 0.0), (1.0, 0.0)])
    albedo = g.blend(g.blend(flat(g, "#587048"), albedo, mode=6, amount=0.7), albedo, mul(g, lush, 0.55))
    flower, f_id = scatter(g, dome(g), 26, 0.016, 0.016, 95, density=0.14)
    flower = times(g, flower, patch)
    albedo = paint(g, albedo, flower, f_id, [(0.3, "#E8E0C4"), (0.6, "#F0E6B8"), (0.8, "#D9B8C8")], shade=0.75, cut=0.2)

    base = add(g, mul(g, low, 0.3), mul(g, grain, 0.05))
    height = mmax(g, base, *heights, lift(g, flower, 0.66, 0.1))
    rough = g.remap(grain, [(0.0, 0.84), (1.0, 0.95)])
    g.material(albedo, buf(g, height), roughness=rough, normal_strength=0.85)


# 3. Needle litter with twigs and cones ------------------------------------------------------
def needle_litter(g):
    low = noise(g, 111, 4, it=3)
    grain = noise(g, 112, 56)
    albedo = mottled(g, noise(g, 113, 11), ["#3A2418", "#55321F", "#6E4226"])
    albedo = g.blend(g.colorize(grain, [(0.3, "#382818"), (0.5, "#808080"), (0.7, "#B89068")]), albedo, mode=6, amount=0.8)
    nd = needle(g)
    heights = []
    layers = (
        (120, 40, [(0.2, "#4E2A18"), (0.5, "#70391D"), (0.8, "#8A4A24")], 0.14),
        (130, 38, [(0.2, "#7A3F1E"), (0.5, "#A65E2C"), (0.8, "#B9793A")], 0.24),
        (140, 30, [(0.2, "#8C5A30"), (0.45, "#C07A38"), (0.65, "#D29C55"), (0.85, "#76713C")], 0.34),
    )
    for seed, grid, stops, base in layers:
        h, ident = scatter(g, nd, grid, 0.0085, 0.062, seed, size_var=0.45,
                           density=0.55 if seed == 140 else 1.0)
        if seed == 140:  # the fresh layer drifts in swirls
            h = times(g, h, step(g, noise(g, 114, 6), 0.4, 0.55))
        albedo = paint(g, albedo, h, ident, stops, shade=0.6, cut=0.12)
        heights.append(lift(g, h, base, 0.14))

    # moss cushions
    cushion = g.remap(noise(g, 115, 6, it=3), [(0.0, 0.0), (0.56, 0.0), (0.74, 1.0), (1.0, 1.0)])
    cushion = buf(g, displace(g, cushion, 116, 0.02, 24))
    moss_mask = times(g, step(g, cushion, 0.05, 0.4), step(g, noise(g, 119, 48), 0.3, 0.55))
    moss_mask = buf(g, moss_mask)
    tuft = noise(g, 117, 34, it=3, kind=3)
    moss = g.colorize(tuft, [(0.1, "#33421F"), (0.4, "#586B2A"), (0.75, "#8C9440")])
    albedo = g.blend(moss, albedo, moss_mask)
    heights.append(times(g, moss_mask, add(g, mul(g, cushion, 0.3), add(g, mul(g, tuft, 0.2), g.remap(low, [(0.0, 0.3), (1.0, 0.3)])))))

    # twigs
    trunk = move(g, lens(g, 0.05), sx=0.55)
    fork = move(g, lens(g, 0.1), tx=0.17, ty=-0.1, rot=38, sx=0.35, sy=0.45)
    fork2 = move(g, lens(g, 0.1), tx=-0.15, ty=0.14, rot=-45, sx=0.3, sy=0.36)
    stick = g.remap(mmax(g, trunk, fork, fork2), [(0.0, 0.0), (0.06, 0.6), (0.4, 1.0), (1.0, 1.0)])
    stick = buf(g, displace(g, stick, 118, 0.045, 5))
    t_h, t_id = scatter(g, stick, 7, 0.03, 0.2, 150, size_var=0.5, density=0.55)
    t_h = buf(g, t_h)
    albedo = paint(g, albedo, t_h, t_id, [(0.2, "#38261A"), (0.5, "#54392A"), (0.8, "#6E5038")], shade=0.55, cut=0.1)
    heights.append(lift(g, t_h, 0.5, 0.2))

    # cones: an egg of overlapping scales
    egg = g.remap(disc(g), [(0.0, 0.0), (0.06, 0.45), (0.4, 0.85), (1.0, 1.0)])
    scales = g.node("pattern", mix=2, x_wave=0, x_scale=4, y_wave=3, y_scale=6)
    scales = g.remap(scales, [(0.0, 0.35), (0.6, 0.85), (1.0, 1.0)])
    cone = buf(g, times(g, egg, scales))
    k_h, k_id = scatter(g, cone, 7, 0.058, 0.085, 160, size_var=0.3, density=0.5)
    k_h = buf(g, k_h)
    albedo = paint(g, albedo, k_h, k_id, [(0.2, "#6A3E22"), (0.5, "#8C5A30"), (0.8, "#A87A48")], shade=0.28, cut=0.04)
    heights.append(lift(g, k_h, 0.52, 0.48))

    base = add(g, mul(g, low, 0.34), mul(g, grain, 0.05))
    height = mmax(g, base, *heights)
    rough = g.remap(grain, [(0.0, 0.76), (1.0, 0.94)])
    g.material(albedo, buf(g, height), roughness=rough, normal_strength=0.9)


# 4. Forest humus: exposed roots and dead leaves ---------------------------------------------
def forest_humus(g):
    low = noise(g, 211, 4, it=3)
    grain = noise(g, 212, 48)
    clods = g.remap(displace(g, cells(g, 213, 22), 214, 0.015, 12), [(0.0, 1.0), (0.5, 0.6), (0.9, 0.0), (1.0, 0.0)])
    albedo = mottled(g, noise(g, 215, 9), ["#281806", "#3A240E", "#4C3214"])
    albedo = g.blend(g.colorize(grain, [(0.3, "#5C4830"), (0.5, "#808080"), (0.7, "#A0845C")]), albedo, mode=6, amount=0.6)
    albedo = g.blend(g.colorize(clods, [(0.0, "#606060"), (1.0, "#989088")]), albedo, mode=6, amount=0.7)

    leaf_el = leaf(g)
    lobed = leaf(g, True)
    heights = []
    for element, seed, grid, sx, sy, base, dens, stops in (
            (leaf_el, 220, 16, 0.062, 0.088, 0.2, 0.8, [(0.2, "#3A2614"), (0.5, "#59381C"), (0.8, "#625026")]),
            (lobed, 230, 11, 0.1, 0.105, 0.32, 0.4, [(0.15, "#5E3A1E"), (0.4, "#8E5424"), (0.6, "#9C7A34"), (0.75, "#703020"), (0.9, "#585C2C")])):
        h, ident = scatter(g, element, grid, sx, sy, seed, size_var=0.4, density=dens)
        h = buf(g, h)
        albedo = paint(g, albedo, h, ident, stops, shade=0.62, cut=0.06)
        heights.append(lift(g, h, base, 0.18))

    # roots: two nets of warped cell borders, only here and there
    roots = []
    for seed, scale, width, amp in ((240, 3, 0.2, 1.0), (250, 6, 0.11, 0.72)):
        net = g.link(cells(g, seed, scale, 1.0), g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0)
        net = displace(g, net, seed + 1, 0.06, 5)
        net = displace(g, net, seed + 3, 0.012, 20)
        ridge = g.remap(net, [(0.0, 1.0), (width * 0.35, 0.88), (width * 0.75, 0.55), (width, 0.0), (1.0, 0.0)])
        where = step(g, noise(g, seed + 5, 3, it=2), 0.46, 0.56)
        roots.append(buf(g, mul(g, times(g, ridge, where), amp)))
    root = buf(g, mmax(g, *roots))
    bark = displace(g, noise(g, 260, 22, 22, it=4), 263, 0.04, 9)
    wood = mottled(g, noise(g, 261, 12), ["#6A4830", "#8E6440", "#AC865C"])
    wood = g.blend(g.colorize(bark, [(0.1, "#403028"), (0.45, "#808080"), (0.8, "#B8A488")]), wood, mode=6, amount=1.0)
    wood = g.blend(g.remap(root, [(0.0, 0.45), (0.7, 1.0), (1.0, 1.0)]), wood, mode=2, amount=1.0)
    moss_on = times(g, step(g, noise(g, 262, 9), 0.52, 0.6), step(g, root, 0.45, 0.7))
    wood = g.blend(g.colorize(bark, [(0.2, "#3C4E22"), (0.7, "#728034")]), wood, moss_on)
    albedo = g.blend(wood, albedo, step(g, root, 0.04, 0.12))
    root_h = times(g, step(g, root, 0.02, 0.1), add(g, mul(g, root, 0.62), add(g, g.remap(low, [(0.0, 0.26), (1.0, 0.26)]), mul(g, bark, 0.05))))

    # a few leaves fallen over everything
    h, ident = scatter(g, lobed, 7, 0.11, 0.12, 270, size_var=0.35, density=0.28)
    h = buf(g, h)
    albedo = paint(g, albedo, h, ident, [(0.2, "#A4662C"), (0.5, "#B8903C"), (0.8, "#8A4228")], shade=0.62, cut=0.06)
    on_top = lift(g, h, 0.62, 0.14)

    base = add(g, mul(g, low, 0.4), add(g, mul(g, clods, 0.1), mul(g, grain, 0.06)))
    height = mmax(g, base, root_h, on_top, *heights)
    rough = g.remap(grain, [(0.0, 0.66), (1.0, 0.95)])
    g.material(albedo, buf(g, height), roughness=rough, normal_strength=0.95)


# 5. Wet pebble shore with shells ------------------------------------------------------------
def pebble_shore(g):
    low = noise(g, 311, 4, it=3)
    grain = noise(g, 312, 64)
    speck = noise(g, 313, 26)
    albedo = mottled(g, noise(g, 314, 12), ["#3E362C", "#5A4E3E", "#73654E"])
    albedo = g.blend(g.colorize(grain, [(0.3, "#383028"), (0.5, "#808080"), (0.7, "#C8BCA0")]), albedo, mode=6, amount=1.0)
    stone = dome(g, 315, 0.05)
    heights = []
    layers = (  # seed, grid, sx, sy, base, amp, density, tints
        (320, 40, 0.032, 0.026, 0.08, 0.18, 1.0, [(0.2, "#4A4A48"), (0.45, "#8A7C66"), (0.65, "#6A7072"), (0.85, "#B0A690")]),
        (330, 16, 0.092, 0.07, 0.14, 0.4, 1.0, [(0.15, "#4E5660"), (0.35, "#7C807E"), (0.55, "#8E7A64"), (0.7, "#5E6468"), (0.9, "#B8AE9A")]),
        (340, 8, 0.17, 0.125, 0.2, 0.68, 0.62, [(0.15, "#59636E"), (0.4, "#8A8A84"), (0.6, "#977C68"), (0.75, "#4C5258"), (0.9, "#C2B8A4")]),
    )
    for seed, grid, sx, sy, base, amp, dens, tints in layers:
        h, ident = scatter(g, stone, grid, sx, sy, seed, size_var=0.4, density=dens)
        h = buf(g, h)
        tint = g.colorize(ident, tints)
        tint = g.blend(g.colorize(speck, [(0.3, "#484440"), (0.5, "#808080"), (0.7, "#BCB4A4")]), tint, mode=6, amount=0.9)
        vein = g.remap(noise(g, seed + 7, 7, it=3), [(0.0, 0.0), (0.485, 0.0), (0.5, 1.0), (0.515, 0.0), (1.0, 0.0)])
        tint = g.blend(flat(g, "#C8C0AE"), tint, mul(g, vein, 0.6))
        light = g.remap(h, [(0.0, 0.5), (0.5, 0.92), (1.0, 1.08 - 0.08)])
        tint = g.blend(light, tint, mode=2, amount=1.0)
        albedo = g.blend(tint, albedo, step(g, h, 0.01, 0.05))
        heights.append(lift(g, h, base, amp))

    weed = buf(g, displace(g, g.remap(lens(g, 0.1), [(0.0, 0.0), (0.15, 0.8), (1.0, 1.0)]), 316, 0.24, 5))
    w_h, w_id = scatter(g, weed, 11, 0.04, 0.17, 350, size_var=0.4, density=0.55)
    w_h = buf(g, times(g, w_h, step(g, noise(g, 317, 4, it=2), 0.48, 0.56)))
    albedo = paint(g, albedo, w_h, w_id, [(0.3, "#4A5424"), (0.6, "#76742E"), (0.85, "#8A5A28")], shade=0.6, cut=0.1)
    heights.append(lift(g, w_h, 0.52, 0.12))

    # scallop shells: a fan with radiating ribs
    fan = g.remap(disc(g), [(0.0, 0.0), (0.05, 0.6), (0.6, 1.0), (1.0, 1.0)])
    ribs = move(g, g.node("shape", shape=4, sides=18, radius=1.0, edge=1.0), ty=0.42, sx=2.2, sy=2.2)
    ribs = g.remap(ribs, [(0.0, 0.55), (0.35, 1.0), (1.0, 1.0)])
    shell = buf(g, times(g, fan, ribs))
    s_h, s_id = scatter(g, shell, 12, 0.042, 0.038, 360, size_var=0.45, density=0.3)
    s_h = buf(g, s_h)
    albedo = paint(g, albedo, s_h, s_id, [(0.25, "#E4D6BC"), (0.5, "#D8AE98"), (0.75, "#CFC6B8")], shade=0.6, cut=0.08)
    heights.append(lift(g, s_h, 0.56, 0.22))

    base = add(g, mul(g, low, 0.22), mul(g, grain, 0.08))
    height = buf(g, mmax(g, base, *heights))
    wet = g.remap(low, [(0.0, 1.0), (0.42, 1.0), (0.6, 0.0), (1.0, 0.0)])
    albedo = g.blend(g.colorize(wet, [(0.0, "#FFFFFF"), (1.0, "#AAAAB0")]), albedo, mode=2, amount=1.0)
    dry_r = g.remap(height, [(0.0, 0.2), (0.3, 0.32), (0.6, 0.55), (1.0, 0.66)])
    rough = g.blend(g.remap(height, [(0.0, 0.08), (1.0, 0.3)]), dry_r, wet)
    g.material(albedo, height, roughness=rough, normal_strength=0.9)


# 6. Packed dirt path with stones and ruts ----------------------------------------------------
def dirt_path(g):
    """The two wheel ruts run along V, 1.6 m apart (tile of 3.2 m)."""
    low = noise(g, 411, 5, it=3)
    grain = noise(g, 412, 64)
    speck = noise(g, 413, 30)
    wave = g.node("pattern", mix=0, x_wave=0, x_scale=2, y_wave=4, y_scale=1)
    wave = displace(g, wave, 414, 0.028, 5)  # sine: troughs at u = 0.375 and 0.875
    rut = buf(g, g.remap(wave, [(0.0, 1.0), (0.05, 0.85), (0.2, 0.0), (1.0, 0.0)]))
    bank = g.remap(wave, [(0.0, 0.0), (0.14, 0.0), (0.27, 1.0), (0.45, 0.0), (1.0, 0.0)])
    cracks = g.link(cells(g, 415, 9, 1.0), g.node("math", op=2, default_in1=0, default_in2=1.0, clamp=True), 1, 0)
    cracks = displace(g, cracks, 416, 0.02, 14)
    crack = g.remap(cracks, [(0.0, 1.0), (0.012, 0.7), (0.03, 0.0), (1.0, 0.0)])
    crack = times(g, crack, step(g, noise(g, 417, 4), 0.44, 0.56))
    crack = buf(g, times(g, crack, g.remap(rut, [(0.0, 1.0), (0.5, 0.0), (1.0, 0.0)])))

    albedo = mottled(g, noise(g, 418, 7), ["#7A5A38", "#96714A", "#AA865A", "#B89A6C"])
    albedo = g.blend(g.colorize(grain, [(0.3, "#4C4034"), (0.5, "#808080"), (0.7, "#BCAC8C")]), albedo, mode=6, amount=0.9)
    albedo = g.blend(flat(g, "#54391F"), albedo, mul(g, rut, 0.75))
    albedo = g.blend(flat(g, "#C4A678"), albedo, mul(g, bank, 0.3))
    albedo = g.blend(flat(g, "#3E2C1C"), albedo, mul(g, crack, 0.8))

    stone = dome(g, 419, 0.08)
    heights = []
    for seed, grid, sx, sy, amp, dens, inrut, tints in (
            (420, 36, 0.018, 0.015, 0.09, 0.45, 1.0, [(0.2, "#5E4A36"), (0.5, "#8C7C66"), (0.8, "#B4A488")]),
            (430, 13, 0.065, 0.052, 0.19, 0.42, 0.35, [(0.2, "#6E6458"), (0.5, "#948672"), (0.8, "#AC9C80")]),
            (440, 6, 0.13, 0.1, 0.25, 0.4, 0.0, [(0.2, "#777066"), (0.5, "#8E8474"), (0.8, "#A4957C")])):
        h, ident = scatter(g, stone, grid, sx, sy, seed, size_var=0.45, density=dens)
        if inrut < 1.0:
            h = times(g, h, g.remap(rut, [(0.0, 1.0), (0.3, inrut), (1.0, inrut)]))
        h = buf(g, h)
        tint = g.colorize(ident, tints)
        tint = g.blend(g.colorize(speck, [(0.3, "#4C4840"), (0.5, "#808080"), (0.7, "#B8B0A0")]), tint, mode=6, amount=0.9)
        tint = g.blend(g.remap(h, [(0.0, 0.62), (0.5, 0.95), (1.0, 1.0)]), tint, mode=2, amount=1.0)
        albedo = g.blend(flat(g, "#4A3422"), albedo, mul(g, step(g, h, 0.0, 0.03), 0.6))
        albedo = g.blend(tint, albedo, step(g, h, 0.1, 0.18))
        heights.append(lift(g, h, 0.5, amp))

    # sparse dry grass on the crown between the ruts
    crown = times(g, g.remap(wave, [(0.0, 0.0), (0.75, 0.0), (0.95, 1.0), (1.0, 1.0)]),
                  step(g, noise(g, 450, 8), 0.46, 0.54))
    h, ident = scatter(g, blade_tuft(g, 4, 13), 17, 0.13, 0.13, 451, size_var=0.45, density=0.7)
    h = buf(g, times(g, h, crown))
    albedo = paint(g, albedo, h, ident, [(0.2, "#6E7434"), (0.5, "#94904A"), (0.8, "#BCA460")], shade=0.6, cut=0.08)
    heights.append(lift(g, h, 0.58, 0.28))

    base = add(g, g.remap(low, [(0.0, 0.34), (1.0, 0.62)]), mul(g, grain, 0.04))
    base = add(g, base, mul(g, bank, 0.1))
    base = g.math(base, mul(g, rut, 0.3), op=1)
    base = g.math(base, mul(g, crack, 0.07), op=1)
    height = buf(g, mmax(g, base, *heights))
    rough = g.remap(grain, [(0.0, 0.82), (1.0, 0.96)])
    damp = times(g, rut, step(g, noise(g, 452, 4), 0.46, 0.56))
    rough = g.blend(flat(g, "#4C4C4C"), rough, damp)
    albedo = g.blend(flat(g, "#3A2A1C"), albedo, mul(g, damp, 0.4))
    g.material(albedo, height, roughness=rough, normal_strength=0.95)


# 7. Damp sand with ripple marks --------------------------------------------------------------
def ripple_sand(g):
    low = noise(g, 511, 4, it=3)
    grain = noise(g, 512, 96, it=3)
    saw = g.node("pattern", mix=0, x_wave=4, x_scale=1, y_wave=3, y_scale=16)
    saw = displace(g, saw, 513, 0.045, 3)
    saw = displace(g, saw, 515, 0.009, 14)
    # asymmetric ripple: long gentle side, steep lee side, rounded crest
    ripple = g.remap(saw, [(0.0, 0.08), (0.18, 0.02), (0.45, 0.34), (0.7, 0.8), (0.8, 1.0), (0.89, 0.8), (1.0, 0.08)],
                     interpolation=1)
    strength = g.remap(noise(g, 517, 5, it=3), [(0.0, 0.2), (0.36, 0.25), (0.56, 1.0), (1.0, 1.0)])
    ripple = buf(g, times(g, ripple, strength))

    albedo = mottled(g, noise(g, 518, 8), ["#A88E68", "#B89E76", "#C6AE84"])
    albedo = g.blend(g.colorize(grain, [(0.3, "#645848"), (0.5, "#808080"), (0.7, "#ACA08C")]), albedo, mode=6, amount=1.0)
    trough = g.remap(ripple, [(0.0, 1.0), (0.12, 0.8), (0.42, 0.0), (1.0, 0.0)])
    albedo = g.blend(flat(g, "#76603F"), albedo, mul(g, trough, 0.65))
    crest = step(g, ripple, 0.6, 0.95)
    albedo = g.blend(flat(g, "#E0CA9C"), albedo, mul(g, crest, 0.55))
    dark_grit = times(g, step(g, noise(g, 519, 70, it=2), 0.64, 0.72), trough)
    albedo = g.blend(flat(g, "#3C3830"), albedo, dark_grit)

    heights = [add(g, g.remap(low, [(0.0, 0.0), (1.0, 0.36)]), add(g, mul(g, ripple, 0.36), mul(g, grain, 0.035)))]
    bit = dome(g, 520, 0.1)
    fan = g.remap(disc(g), [(0.0, 0.0), (0.05, 0.6), (0.6, 1.0), (1.0, 1.0)])
    ribs = move(g, g.node("shape", shape=4, sides=18, radius=1.0, edge=1.0), ty=0.42, sx=2.2, sy=2.2)
    shell = buf(g, times(g, fan, g.remap(ribs, [(0.0, 0.55), (0.35, 1.0), (1.0, 1.0)])))
    for seed, element, grid, sx, sy, dens, amp, tints, cut in (
            (530, bit, 34, 0.016, 0.012, 0.28, 0.14, [(0.2, "#7A6E60"), (0.45, "#9A8468"), (0.7, "#E8DCC4"), (0.9, "#A0664C")], 0.15),
            (540, bit, 9, 0.06, 0.046, 0.22, 0.3, [(0.2, "#66686A"), (0.5, "#8C8474"), (0.8, "#56504A")], 0.06),
            (550, shell, 10, 0.058, 0.052, 0.22, 0.22, [(0.25, "#E8DCC2"), (0.55, "#D6B09C"), (0.8, "#C8BEB0")], 0.06)):
        h, ident = scatter(g, element, grid, sx, sy, seed, size_var=0.5, density=dens)
        h = buf(g, h)
        albedo = paint(g, albedo, h, ident, tints, shade=0.6, cut=cut)
        heights.append(lift(g, h, 0.46, amp))

    height = buf(g, mmax(g, *heights))
    # water left in the troughs of the low ground
    pool = times(g, trough, g.remap(low, [(0.0, 1.0), (0.42, 1.0), (0.54, 0.0), (1.0, 0.0)]))
    albedo = g.blend(flat(g, "#5E6A66"), albedo, mul(g, pool, 0.55))
    rough = g.remap(ripple, [(0.0, 0.42), (0.5, 0.66), (1.0, 0.86)])
    rough = g.blend(flat(g, "#141414"), rough, pool)
    g.material(albedo, height, roughness=rough, normal_strength=0.9)


_LAKES = ("stillmere", "narrows")
MATERIALS = {
    "marsh_mud": Material(marsh_mud, 3.5, 0.10, "ground", ("stillmere",),
                          "Fango di palude con pozze d'acqua e ceppi di canne: rive e acquitrini", cavity=0.45),
    "meadow_tufts": Material(meadow_tufts, 3.2, 0.12, "ground", ("stillmere", "narrows", "eight_vales"),
                             "Prato a ciuffi d'erba con chiazze di trifoglio e fiorellini", cavity=0.55),
    "needle_litter": Material(needle_litter, 3.0, 0.09, "ground", ("cedar_deep",),
                              "Lettiera di aghi color ruggine con rametti, pigne e muschio: sotto i cedri", cavity=0.5),
    "forest_humus": Material(forest_humus, 3.5, 0.13, "ground", ("cedar_deep",),
                             "Terriccio scuro con radici affioranti e foglie morte: bosco fitto", cavity=0.5),
    "pebble_shore": Material(pebble_shore, 3.0, 0.12, "ground", ("narrows", "stillmere"),
                             "Riva di ciottoli bagnati con conchiglie e alghe: costa e moli", cavity=0.55),
    "dirt_path": Material(dirt_path, 3.2, 0.10, "ground", ("stillmere", "cedar_deep", "narrows"),
                          "Sentiero di terra battuta con pietre affondate e due solchi lungo l'asse V", cavity=0.5),
    "ripple_sand": Material(ripple_sand, 3.0, 0.06, "ground", ("narrows",),
                            "Sabbia umida increspata dalla marea, con ghiaino e conchiglie", cavity=0.45),
}
