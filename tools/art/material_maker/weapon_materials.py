"""Recipes of the regional weapon surfaces (plates 49-81), written as Material Maker graphs.

Each graph paints one tileable surface in grey: the albedo output is the tone (0.5 = the
material's own colour), next to roughness, height and normal. pack_weapon_surfaces.py turns the
exports into the srf_<name>_{detail,normal}.webp pairs that weapon_part.gdshader reads, so one
surface dresses many colours (link_weapon_materials.py). V runs along the weapon.

Usage: python tools/art/material_maker/weapon_materials.py <out_dir> [name ...]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptex import Graph  # noqa: E402


def fbm(g, seed, sx, sy=None, octaves=5, persistence=0.55, noise=1, folds=0):
    return g.node("fbm2", seed=seed, noise=noise, scale_x=sx, scale_y=sy or sx, folds=folds,
                  iterations=octaves, persistence=persistence, offset=0)


def grain(g, seed, along, across, warp_by=None, amount=0.03):
    """Streaks that run along V: `across` of them around the piece, each 1/`along` long."""
    n = g.repeat(g.node("noise_anisotropic", seed=seed, scale_x=along, scale_y=across,
                        smoothness=1, interpolation=1), 1, rotate=90)
    return g.warp(n, warp_by, amount) if warp_by else n


def cracks(g, seed, scale, wobble, width=0.05, stretch=1.0, amount=0.05):
    """Thin lines between cells: 1 on the crack, 0 elsewhere."""
    v = g.node("voronoi", seed=seed, scale_x=scale, scale_y=max(1, round(scale * stretch)),
               stretch_x=1, stretch_y=1, intensity=1, randomness=1)
    edge = g.remap(v, [(0.0, 1.0), (width, 0.0), (1.0, 0.0)], src_port=1)
    return g.warp(edge, wobble, amount)


def cut(g, src, low, high):
    """0 under `low`, 1 over `high`."""
    return g.remap(src, [(0.0, 0.0), (low, 0.0), (high, 1.0), (1.0, 1.0)], interpolation=2)


def scale(g, src, bottom, top):
    return g.remap(src, [(0.0, bottom), (1.0, top)])


def keep(g, a, b):
    return g.math(a, b, op=2)


def add(g, a, b):
    return g.math(a, b, op=0)


def less(g, a, b):
    return g.math(a, b, op=1)


def lacquer():
    """Vermilion lacquer of the Vales: brushed coats, fine crazing, chips down to the wood."""
    g = Graph("weapon_lacquer")
    soft, fine = fbm(g, 1, 4), fbm(g, 2, 24)
    brush = grain(g, 3, 6, 160, soft, 0.02)
    craze = keep(g, cracks(g, 4, 26, fine, 0.045, 0.6, 0.03), cut(g, fbm(g, 5, 5), 0.45, 0.62))
    chips = cut(g, g.warp(fbm(g, 6, 14, 8, 6, 0.6), fine, 0.06), 0.655, 0.67)
    rim = cut(g, g.warp(fbm(g, 6, 14, 8, 6, 0.6), fine, 0.06), 0.62, 0.66)
    wood = grain(g, 7, 5, 240, soft, 0.03)
    tone = add(g, scale(g, soft, 0.36, 0.60), scale(g, brush, 0.0, 0.07))
    tone = less(g, tone, scale(g, craze, 0.0, 0.22))
    tone = add(g, tone, scale(g, less(g, rim, chips), 0.0, 0.18))
    tone = g.blend(scale(g, wood, 0.02, 0.14), tone, chips)
    rough = g.blend(scale(g, wood, 0.75, 0.95), scale(g, soft, 0.42, 0.60), chips)
    high = less(g, less(g, scale(g, brush, 0.72, 0.78), scale(g, craze, 0.0, 0.20)), scale(g, chips, 0.0, 0.42))
    high = add(g, high, scale(g, keep(g, wood, chips), 0.0, 0.16))
    g.material(tone, high, rough, normal_strength=0.5)
    return g


def driftwood():
    """Sea-washed wood of the Floe: soft grain eaten away, hard ridges, long drying cracks."""
    g = Graph("weapon_driftwood")
    soft, wave = fbm(g, 11, 3), fbm(g, 12, 8, 2)
    ridge = grain(g, 13, 2, 72, wave, 0.07)
    fibre = grain(g, 14, 5, 420, wave, 0.05)
    split = cut(g, grain(g, 15, 3, 60, wave, 0.07), 0.80, 0.90)
    holes = cut(g, fbm(g, 16, 32, 20, 2, 0.4, 3), 0.90, 0.96)
    salt = cut(g, fbm(g, 17, 7, 4, 6), 0.52, 0.75)
    tone = add(g, scale(g, ridge, 0.24, 0.62), scale(g, fibre, 0.0, 0.16))
    tone = add(g, tone, scale(g, salt, 0.0, 0.14))
    tone = less(g, less(g, tone, scale(g, split, 0.0, 0.42)), scale(g, holes, 0.0, 0.35))
    high = add(g, scale(g, ridge, 0.30, 0.78), scale(g, fibre, 0.0, 0.14))
    high = less(g, less(g, high, scale(g, split, 0.0, 0.55)), scale(g, holes, 0.0, 0.5))
    g.material(tone, high, less(g, scale(g, fibre, 0.55, 0.72), scale(g, soft, 0.0, 0.1)), normal_strength=0.7)
    return g


def ice():
    """Old blue ice: planes inside, white fracture sheets, strings of bubbles."""
    g = Graph("weapon_ice")
    soft, fine = fbm(g, 21, 5), fbm(g, 22, 20)
    facets = g.node("voronoi", seed=23, scale_x=9, scale_y=5, stretch_x=1, stretch_y=1, intensity=1, randomness=1)
    plane = g.remap(facets, [(0.0, 0.62), (1.0, 0.30)])
    sheet = g.warp(fbm(g, 24, 4, 3, 6, 0.6, 1, 2), fine, 0.08)
    frost = g.remap(sheet, [(0.0, 1.0), (0.16, 0.25), (0.35, 0.0), (1.0, 0.0)])
    split = keep(g, cracks(g, 25, 6, fine, 0.02, 0.6, 0.12), cut(g, soft, 0.40, 0.60))
    bubble = keep(g, g.remap(g.node("voronoi", seed=26, scale_x=32, scale_y=32, stretch_x=1, stretch_y=1, intensity=1, randomness=1),
                             [(0.0, 1.0), (0.10, 0.9), (0.16, 0.0), (1.0, 0.0)]), cut(g, fbm(g, 27, 5), 0.52, 0.66))
    tone = add(g, plane, scale(g, frost, 0.0, 0.40))
    tone = add(g, add(g, tone, scale(g, split, 0.0, 0.38)), scale(g, bubble, 0.0, 0.25))
    tone = less(g, tone, scale(g, soft, 0.0, 0.16))
    rough = add(g, scale(g, frost, 0.42, 0.78), scale(g, split, 0.0, 0.2))
    high = less(g, add(g, scale(g, facets, 0.62, 0.50), scale(g, soft, 0.0, 0.16)), scale(g, split, 0.0, 0.32))
    g.material(tone, high, rough, normal_strength=0.4)
    return g


def cloth():
    """Coarse hand-woven tape for grips: uneven threads, frayed and stained."""
    g = Graph("weapon_cloth")
    soft, fine = fbm(g, 31, 5), fbm(g, 32, 28)
    weave = g.warp(g.repeat(g.node("weave2", columns=24, rows=24, width_x=0.86, width_y=0.9, stitch=1), 2), fine, 0.012)
    thread = grain(g, 33, 24, 700)
    lint = g.repeat(g.node("scratches", seed=34, length=0.25, width=0.35, layers=6, waviness=0.9, angle=70, randomness=0.9), 5)
    tone = add(g, scale(g, weave, 0.18, 0.50), scale(g, thread, 0.0, 0.10))
    tone = add(g, less(g, add(g, tone, scale(g, lint, 0.0, 0.16)), scale(g, cut(g, soft, 0.5, 0.8), 0.0, 0.16)), scale(g, soft, 0.0, 0.1))
    high = add(g, scale(g, weave, 0.10, 0.80), scale(g, lint, 0.0, 0.14))
    g.material(tone, high, scale(g, soft, 0.48, 0.62), normal_strength=0.55)
    return g


def fur():
    """Short dense fur lying along V: locks, dark roots, pale tips."""
    g = Graph("weapon_fur")
    soft, wave = fbm(g, 41, 6), fbm(g, 42, 7, 3, 2)
    lock = grain(g, 43, 12, 90, wave, 0.025)
    hair = grain(g, 44, 20, 900, wave, 0.025)
    strand = grain(g, 46, 14, 330, wave, 0.03)
    tips = g.warp(g.repeat(g.node("scratches", seed=45, length=0.3, width=0.22, layers=10, waviness=0.15, angle=90, randomness=0.06), 5), wave, 0.02)
    tone = add(g, scale(g, lock, 0.16, 0.38), add(g, scale(g, hair, 0.0, 0.18), scale(g, strand, 0.0, 0.20)))
    tone = add(g, less(g, tone, scale(g, soft, 0.0, 0.14)), scale(g, tips, 0.0, 0.26))
    high = add(g, scale(g, lock, 0.10, 0.40), add(g, scale(g, strand, 0.0, 0.25), scale(g, tips, 0.0, 0.18)))
    g.material(tone, high, scale(g, hair, 0.48, 0.60), normal_strength=0.55)
    return g


def rust():
    """Marsh iron of Stillmere: blackened skin, flaking scale, warm blooms of rust in the pits."""
    g = Graph("weapon_rust")
    soft, fine = fbm(g, 51, 5), fbm(g, 52, 30, 30, 6, 0.65)
    blows = g.warp(g.node("voronoi", seed=53, scale_x=12, scale_y=12, stretch_x=1, stretch_y=1, intensity=1, randomness=1), fine, 0.03)
    flake_map = g.warp(fbm(g, 54, 9, 9, 7, 0.6), fine, 0.05)
    flake, lip = cut(g, flake_map, 0.55, 0.575), cut(g, flake_map, 0.50, 0.56)
    pits = cut(g, fbm(g, 55, 32, 32, 3, 0.5), 0.66, 0.76)
    lines = g.repeat(g.node("scratches", seed=56, length=0.3, width=0.2, layers=5, waviness=0.1, angle=60, randomness=0.6), 3)
    tone = add(g, scale(g, blows, 0.52, 0.36), scale(g, fine, 0.0, 0.10))
    tone = add(g, tone, scale(g, less(g, lip, flake), 0.0, 0.26))
    tone = less(g, less(g, tone, scale(g, flake, 0.0, 0.18)), scale(g, pits, 0.0, 0.24))
    tone = add(g, tone, scale(g, lines, 0.0, 0.18))
    rough = add(g, scale(g, flake, 0.42, 0.72), scale(g, pits, 0.0, 0.2))
    high = less(g, less(g, add(g, scale(g, blows, 0.80, 0.52), scale(g, soft, 0.0, 0.05)), scale(g, flake, 0.0, 0.22)), scale(g, pits, 0.0, 0.3))
    g.material(tone, high, add(g, rough, scale(g, fine, 0.0, 0.1)), normal_strength=0.5)
    return g


def bronze():
    """Cast and chased bronze: small planished facets, polish lines, green-brown patina."""
    g = Graph("weapon_bronze")
    soft, fine = fbm(g, 61, 5), fbm(g, 62, 26, 26, 6, 0.6)
    planish = g.node("voronoi", seed=63, scale_x=24, scale_y=24, stretch_x=1, stretch_y=1, intensity=1, randomness=1)
    patina = cut(g, g.warp(fbm(g, 64, 8, 8, 6, 0.6), fine, 0.05), 0.50, 0.68)
    lines = g.repeat(g.node("scratches", seed=65, length=0.4, width=0.2, layers=6, waviness=0.05, angle=10, randomness=0.35), 4)
    pits = cut(g, fbm(g, 66, 32, 32, 2, 0.4), 0.70, 0.80)
    tone = add(g, scale(g, planish, 0.58, 0.46), scale(g, lines, 0.0, 0.16))
    tone = less(g, less(g, tone, scale(g, patina, 0.0, 0.26)), scale(g, pits, 0.0, 0.2))
    rough = add(g, scale(g, patina, 0.44, 0.70), scale(g, lines, 0.0, 0.08))
    high = less(g, less(g, scale(g, planish, 0.78, 0.60), scale(g, pits, 0.0, 0.3)), scale(g, lines, 0.0, 0.05))
    high = add(g, high, scale(g, keep(g, patina, fine), 0.0, 0.08))
    g.material(add(g, tone, scale(g, soft, 0.0, 0.06)), high, rough, normal_strength=0.4)
    return g


def slate():
    """Split mountain slate: stepped cleavage planes, chisel marks, mineral veins."""
    g = Graph("weapon_slate")
    soft, fine = fbm(g, 71, 4), fbm(g, 72, 24, 24, 6, 0.6)
    layers_map = g.warp(fbm(g, 73, 5, 7, 6, 0.55), fine, 0.05)
    steps = g.colorize(layers_map, [(0.0, "#303030"), (0.36, "#5A5A5A"), (0.46, "#848484"), (0.56, "#A8A8A8"), (0.66, "#D0D0D0")], interpolation=0)
    edge = cut(g, cracks(g, 74, 6, fine, 0.03, 1.3, 0.08), 0.3, 0.8)
    chisel = g.repeat(g.node("scratches", seed=75, length=0.35, width=0.5, layers=3, waviness=0.05, angle=55, randomness=0.25), 3)
    vein = g.remap(g.warp(fbm(g, 76, 3, 3, 5, 0.5, 1, 2), fine, 0.06), [(0.0, 1.0), (0.05, 0.0), (1.0, 0.0)])
    tone = add(g, scale(g, steps, 0.30, 0.52), scale(g, fine, 0.0, 0.14))
    tone = add(g, add(g, tone, scale(g, chisel, 0.0, 0.18)), scale(g, vein, 0.0, 0.26))
    tone = less(g, tone, scale(g, edge, 0.0, 0.20))
    high = less(g, less(g, add(g, scale(g, steps, 0.25, 0.80), scale(g, fine, 0.0, 0.12)), scale(g, chisel, 0.0, 0.14)), scale(g, edge, 0.0, 0.25))
    g.material(tone, high, scale(g, soft, 0.44, 0.60), normal_strength=0.6)
    return g


RECIPES = [lacquer, driftwood, ice, cloth, fur, rust, bronze, slate]


if __name__ == "__main__":
    out, wanted = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    for recipe in RECIPES:
        if not wanted or recipe.__name__ in wanted:
            recipe().save(os.path.join(out, "weapon_%s.ptex" % recipe.__name__))
            print("GRAPH", recipe.__name__)
