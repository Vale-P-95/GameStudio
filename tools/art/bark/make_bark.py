"""Makes the bark of a species: colour, relief and height, from a recipe in barks.json.

Usage: python make_bark.py <out_dir> [names ... | moss] [--size 4096] [--sheet sheet.jpg] [--scans DIR]

The large and medium shapes (strips, plates, scales, peels) are built in metres by
bark_fields.py; the finest grain comes from the height of CC0 photo scans of real trunks
(Poly Haven, see README.md), so a clean storybook shape keeps the fibre of true bark.

Writes for each bark: tree_bark_<name>_albedo.webp (colour, height in alpha: 0 bottom of the
furrow, 1 crest), tree_bark_<name>_normal.webp (+Y) and tree_bark_<name>.json (metres of the
tile, metres of relief). make_tree.py and make_conifer.py read the same height to push the
real relief into the mesh of the trunk, so the edge of the trunk is broken like its surface.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bark_fields import Tile, blur, smooth, strips  # noqa: E402

RECIPES = Path(__file__).resolve().parent / "barks.json"
INK = (94, 62, 42)


def rgb(text):
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def scan(folder, spec, tile):
    """Fine relief of a real bark, -1..1, without its large shapes; None when it is not there."""
    path = Path(folder or "") / ("%s_Displacement.png" % spec["name"])
    if not path.exists():
        raise SystemExit("missing scan %s: run fetch_scans.py" % path)
    raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    raw = (raw[..., 0] if raw.ndim == 3 else raw).astype(np.float32)
    # A whole number of copies on each side keeps the tile seamless.
    metres = spec["metres"]
    nx = max(1, round(tile.wide / metres))
    ny = max(1, round(tile.tall / (metres * raw.shape[0] / raw.shape[1])))
    one = cv2.resize(raw, (tile.w // nx, tile.h // ny), interpolation=cv2.INTER_AREA)
    one -= blur(one, one.shape[1] * spec.get("keep", 0.02))
    one /= 2.2 * one.std() + 1e-6
    out = np.tile(one, (ny, nx))
    return cv2.resize(np.clip(out, -1.6, 1.6), (tile.w, tile.h), interpolation=cv2.INTER_LINEAR)


def furrowed(tile, s):
    """Rugged ridges that split and join (oak, willow, poplar, alder, pine).

    plate: size of a block (m); bevel: width of the slope at its sides (m); steps: layers that
    show at the sides of the block, as in old pines; cross: cracks across each block.
    """
    wide, tall = s["plate"]
    wobble = s.get("wobble", 0.35) * wide
    wx = tile.noise(wide * 3.5, tall * 0.9, 2) * wobble + tile.noise(wide * 0.5, wide * 0.7, 2) * wobble * s.get("ragged", 0.28)
    wy = tile.noise(wide * 2.0, wide * 2.0, 2) * wobble * 0.8
    edge, ident, across, along = tile.cells(wide, tall, s.get("jitter", 0.75), wx, wy, s.get("tight", 1.6))
    gap = s.get("gap", 0.12) * wide * (1 + 0.55 * tile.noise(wide * 5, tall, 2))
    rim = np.maximum(edge - gap, 0)
    bevel = s["bevel"] * (0.75 + 0.5 * ident)
    body = 1 - np.exp(-(rim / bevel) ** 1.25)
    top = body * (1 - s.get("uneven", 0.35) * (1 - ident))
    # The block leans: one side stands off the trunk more than the other.
    lean = np.clip(across * np.where(ident * 7 % 1 > 0.5, 1, -1), -1, 1)
    top *= 1 + s.get("lean", 0.12) * lean
    if s.get("scales"):
        # Thin sheets glued one on the other: each stops at a different height.
        for sw, st, much in s["scales"]:
            sx = tile.noise(sw * 0.8, st * 0.8, 3) * sw * 0.42
            sy = tile.noise(sw * 0.8, st * 0.8, 3) * st * 0.42
            rimmed, sheet, _, _ = tile.cells(sw, st, 1.0, sx, sy)
            top += body * much * (sheet - 0.5 + 0.35 * np.exp(-np.maximum(rimmed, 0) / (sw * 0.10)) * sheet)
            ident = ident * 0.6 + sheet * 0.4
    if s.get("steps"):
        layers = s["steps"]
        wave = top * layers + tile.noise(wide * 0.45, wide * 0.6, 2) * 0.55
        whole = np.floor(wave)
        top = top * 0.45 + 0.55 * np.clip((whole + smooth(0.0, 0.32, wave - whole)) / layers, 0, 1)
    marks = np.zeros_like(top)
    if s.get("cross"):
        cw, ct, depth = s["cross"]
        cx = tile.noise(cw, cw, 2) * cw * 0.30
        cy = tile.noise(cw * 1.3, ct * 1.4, 2) * ct * 0.42
        crack, small, _, _ = tile.cells(cw, ct, 0.9, cx, cy)
        open_ = smooth(-0.35, 0.35, tile.noise(wide * 2.2, tall * 0.6, 2))
        line = np.exp(-(np.maximum(crack, 0) / (cw * 0.055)) ** 1.1) * open_
        top *= 1 - depth * line
        top += body * (small - 0.5) * depth * 0.42
        marks = line
    return top, ident, body, marks


def stringy(tile, s):
    """Long strips that overlap, fork and lift at the foot (cedar, redwood, cypress)."""
    wide, long = s["plate"]
    warp = tile.noise(wide * 5, long * 0.7, 2) * wide * s.get("wobble", 0.5)
    warp += tile.noise(wide * 0.9, long * 0.22, 2) * wide * 0.16
    frayed = tile.noise(wide * 0.16, long * 0.16, 2) * wide * s.get("ragged", 0.10)
    height, ident, edge = strips(tile, wide, long, 1.0, s.get("curl", 0.35), s.get("cover", 1.7),
                                 s.get("wave", 0.5), warp, frayed)
    # A second, thinner layer lies on the first.
    if s.get("shreds"):
        w2, l2, much = s["shreds"]
        fr2 = tile.noise(w2 * 0.2, l2 * 0.2, 2) * w2 * 0.16
        thin, id2, e2 = strips(tile, w2, l2, 1.0, s.get("curl", 0.35), 0.75, 0.7, warp, fr2)
        height = height + thin * much * (0.35 + 0.65 * height)
        ident = np.where(thin * much > 0.10, id2, ident)
    body = np.clip(height, 0, 1)
    return height, ident, body, np.zeros_like(height)


def smoothskin(tile, s):
    """Smooth skin with lenticels, paper peels or flaking patches (birch, plane, maple, cherry)."""
    height = 0.55 + 0.10 * tile.noise(0.35, 0.8, 3)
    ident = np.full_like(height, 0.5)
    marks = np.zeros_like(height)
    under = np.zeros_like(height)
    if s.get("flakes"):
        fw, ft, share, thick = s["flakes"]
        wx = tile.noise(fw * 0.7, ft * 0.6, 3) * fw * 0.45
        wy = tile.noise(fw * 0.7, ft * 0.6, 3) * ft * 0.45
        for layer in range(2):
            edge, idn, _, _ = tile.cells(fw * (1 - 0.35 * layer), ft * (1 - 0.35 * layer), 1.0, wx, wy)
            gone = np.where((idn * 13.7) % 1 < share, 1.0, 0.0)
            hole = gone * smooth(0, fw * 0.025, edge)
            height -= thick * hole
            # The rim of a flake lifts before it falls.
            height += thick * 0.8 * (1 - gone) * np.exp(-np.maximum(edge, 0) / (fw * 0.07))
            under = np.maximum(under, hole * (1 - 0.45 * layer))
            ident = np.where(gone > 0, ident, idn)
    if s.get("peels"):
        # Bands of paper that run around the trunk, their edges rolled up.
        pw, pt, thick = s["peels"]
        wy = tile.noise(pw * 0.5, pt * 1.5, 3) * pt * 0.55
        edge, idn, _, along = tile.cells(pw, pt, 0.9, tile.noise(pw, pt, 2) * pw * 0.2, wy)
        # Cells are measured across the trunk: bring the distance back to metres of height.
        rim = np.maximum(edge, 0) * pt / pw
        loose = np.where((idn * 9.1) % 1 < s.get("loose", 0.4), 1.0, 0.0)
        height += thick * (0.7 * idn + loose * 1.6 * np.exp(-rim / 0.0035))
        under = np.maximum(under, (1 - loose) * np.exp(-rim / 0.003) * 0.9)
        ident = idn
    if s.get("lenticels"):
        lw, lt, share, depth = s["lenticels"]
        wy = tile.noise(lw * 2, lt * 2, 2) * lt * 0.3
        edge, idn, across, along = tile.cells(lw, lt, 0.95, np.zeros_like(wy), wy)
        reach = 0.25 + 0.75 * ((idn * 5.3) % 1)
        on = ((idn * 17.3) % 1 < share)
        thin = np.abs(along) / (0.10 * lt / lw * lw / lt + 0.05)
        dash = on * smooth(1.0, 0.55, np.sqrt((across / (reach + 1e-3)) ** 4 + thin ** 2))
        height -= depth * dash
        height += depth * 0.6 * on * np.clip(np.exp(-(np.sqrt((across / (reach * 1.15)) ** 4 + (thin / 1.9) ** 2) - 1) ** 2 * 8), 0, 1)
        marks = np.maximum(marks, dash)
    if s.get("splits"):
        # Black diamonds where the old skin tears, opening into rough furrows.
        pw, pt, share, depth = s["splits"]
        wx = tile.noise(pw * 0.5, pt * 0.4, 2) * pw * 0.12
        edge, idn, across, along = tile.cells(pw, pt, 0.95, wx, wx * 0)
        on = (idn * 11.9) % 1 < share
        size = 0.35 + 0.65 * ((idn * 3.7) % 1)
        gem = np.abs(across) / (0.42 * size) + np.abs(along) / (0.75 * size) + 0.14 * tile.noise(0.02, 0.05, 2)
        tear = on * smooth(1.0, 0.45, gem)
        height -= depth * tear * (0.75 + 0.35 * tile.noise(0.018, 0.09, 2))
        height += depth * 0.14 * on * np.exp(-((gem - 1.2) / 0.3) ** 2)
        marks = np.maximum(marks, tear)
    body = np.clip(1 - np.maximum(marks, under * 0.6), 0, 1)
    return height, ident, body, marks if not s.get("flakes") and not s.get("peels") else np.maximum(marks, 0) + 1j * under


KINDS = {"furrowed": furrowed, "stringy": stringy, "smooth": smoothskin}


def knots(tile, spec, height):
    """Scars of lost limbs: an eye with rings, and lips of bark that close around it."""
    ys, xs = np.meshgrid(tile.y, tile.x, indexing="ij")
    count, size, much = spec
    hollow = np.zeros_like(height)
    for _ in range(count):
        cx, cy = tile.rng.uniform(0, tile.wide), tile.rng.uniform(0, tile.tall)
        r = size * tile.rng.uniform(0.65, 1.2)
        dx = (xs - cx + tile.wide / 2) % tile.wide - tile.wide / 2
        dy = (ys - cy + tile.tall / 2) % tile.tall - tile.tall / 2
        far = np.sqrt(dx ** 2 + (dy / 1.35) ** 2) / r
        far = far * (1 + 0.10 * np.sin(3 * np.arctan2(dy, dx) + cx * 40))
        lip = np.exp(-((far - 1.0) / 0.34) ** 2)
        eye = smooth(0.95, 0.55, far)
        rings = 0.5 + 0.5 * np.cos(far * 26)
        height = height * (1 - 0.75 * eye) + much * lip * 0.75 - much * 0.35 * eye * (0.7 + 0.3 * rings)
        hollow = np.maximum(hollow, eye * (0.55 + 0.45 * rings))
    return height, hollow


def make(name, spec, out, size, scans):
    wide = spec["tile"]
    tile = Tile(wide, wide * 2, size // 2, size, spec.get("seed", 1))
    relief = spec["relief"]
    twist = spec.get("twist", 0)
    height, ident, body, marks = KINDS[spec["kind"]](tile, spec)
    under = np.imag(marks) if np.iscomplexobj(marks) else None
    marks = np.real(marks)
    if spec.get("swell"):
        height = height + spec["swell"] * tile.noise(wide / 3, wide * 0.8, 2)
    hollow = np.zeros_like(height)
    if spec.get("knots"):
        height, hollow = knots(tile, spec["knots"], height)
    fibre_w, fibre_l, fibre_much = spec.get("fibre", (0.004, 0.12, 0.05))
    lines = tile.noise(fibre_w, fibre_l, 2)
    if spec["kind"] != "smooth":
        lines = lines + 0.6 * tile.noise(fibre_w * 3, fibre_l * 1.6, 2)
    height = height + fibre_much * lines * (0.35 + 0.65 * body)
    fine = np.zeros_like(height)
    if spec.get("scan"):
        fine = scan(scans, spec["scan"], tile)
        height = height + spec["scan"]["much"] * fine * (0.5 + 0.5 * body)
    if twist:
        # The grain climbs around the trunk: whole turns, so the tile still closes.
        turns = np.round(np.arange(size) * twist * (size // 2) / size).astype(int) % (size // 2)
        columns = (np.arange(size // 2)[None] + turns[:, None]) % (size // 2)
        height, ident, body, marks, lines, fine, hollow = (
            np.take_along_axis(f, columns, 1) for f in (height, ident, body, marks, lines, fine, hollow))
        under = np.take_along_axis(under, columns, 1) if under is not None else None
    height = blur(height.astype(np.float32), spec.get("soften", 0.7) * size / 4096)
    low, high = np.percentile(height[::4, ::4], [0.3, 99.8])
    height = np.clip((height - low) / (high - low), 0, 1)
    pixel = tile.wide / tile.w
    metres = height * relief
    # How closed a point is, from the bark around it at three distances: the painted shade.
    shade = np.zeros_like(height)
    for reach, weight in ((0.006, 0.8), (0.018, 1.0), (0.05, 0.9)):
        reach *= spec.get("shade_reach", 1.0)
        shade += weight * np.clip((blur(metres, reach / pixel) - metres) / reach, 0, 0.55)
    shade = np.clip(shade * spec.get("shade", 1.35), 0, 1)
    crest = np.clip((metres - blur(metres, 0.004 / pixel)) / 0.004 * 1.5, 0, 1)
    # The rounded borders of the plates, where frost and salt settle first.
    brink = np.clip((metres - blur(metres, 0.014 / pixel)) / (relief * 0.22), 0, 1) if spec.get("rim") else None
    colour = paint(tile, spec, height, ident, body, marks, under, lines, fine, hollow, shade, crest, brink)
    slope = spec.get("normal", 1.0) / pixel / 2
    dx = (np.roll(metres, -1, 1) - np.roll(metres, 1, 1)) * slope
    dy = (np.roll(metres, -1, 0) - np.roll(metres, 1, 0)) * slope
    # Walls of the furrows stay readable: beyond 60 degrees a normal map only makes sparks.
    steep = np.sqrt(dx * dx + dy * dy) + 1e-6
    soft = np.tanh(steep / 1.7) * 1.7 / steep
    normal = np.dstack([-dx * soft, dy * soft, np.ones_like(dx)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    out.mkdir(parents=True, exist_ok=True)
    rgba = np.dstack([colour, height * 255]).clip(0, 255).astype(np.uint8)
    # exact keeps the colour under low alpha: here alpha is a height, not a cut-out.
    Image.fromarray(rgba).save(out / f"tree_bark_{name}_albedo.webp", quality=93, method=3, exact=True)
    flat = ((normal * 0.5 + 0.5) * 255).round().astype(np.uint8)
    Image.fromarray(flat).save(out / f"tree_bark_{name}_normal.webp", quality=95, method=3)
    tell_godot(out / f"tree_bark_{name}_albedo.webp", False)
    tell_godot(out / f"tree_bark_{name}_normal.webp", True)
    facts = {"wide_m": wide, "tall_m": wide * 2, "relief_m": relief}
    (out / f"tree_bark_{name}.json").write_text(json.dumps(facts, indent=1) + "\n")
    return rgba, normal


def tell_godot(picture, normal):
    """VRAM compressed with mipmaps, and the colour under a low height left alone."""
    side = Path(str(picture) + ".import")
    if not side.exists():
        side.write_text('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n'
                        "[params]\n\ncompress/mode=2\ncompress/high_quality=true\n"
                        "compress/normal_map=%d\nmipmaps/generate=true\n"
                        "process/fix_alpha_border=false\ndetect_3d/compress_to=0\n" % (1 if normal else 2))


def paint(tile, spec, height, ident, body, marks, under, lines, fine, hollow, shade, crest, brink=None):
    """Four painted tones from the furrow to the crest, each block with a tone of its own."""
    tones = [rgb(c) for c in spec["tones"]]
    wash = tile.noise(tile.wide * 0.5, tile.tall * 0.3, 2)
    light = 0.12 + 0.62 * height + (ident - 0.5) * spec.get("patchwork", 0.34)
    light += lines * 0.07 + fine * spec.get("scan", {}).get("tone", 0.06) + wash * spec.get("wash", 0.10)
    light = np.clip(light, 0, 0.999) * (len(tones) - 1)
    whole = light.astype(int)
    part = smooth(0.08, 0.92, light - whole)[..., None]
    table = np.array(tones)
    colour = table[whole] * (1 - part) + table[np.minimum(whole + 1, len(tones) - 1)] * part
    # Some blocks lean to a second hue: weathered grey, red heartwood, green algae.
    if spec.get("second"):
        hue, share = spec["second"]
        where = smooth(1 - share - 0.16, 1 - share + 0.16, (ident * 5.17) % 1 * 0.55 + (wash * 0.5 + 0.5) * 0.45)[..., None]
        luma = (colour @ np.array([0.3, 0.6, 0.1], np.float32))[..., None]
        target = rgb(hue)
        colour = colour * (1 - 0.7 * where) + target * (luma / (target @ np.array([0.3, 0.6, 0.1]))) * 0.7 * where
    if under is not None and spec.get("under"):
        fresh = rgb(spec["under"])[None, None] * (0.86 + 0.16 * ident + 0.05 * lines)[..., None]
        u = np.clip(under, 0, 1)[..., None]
        colour = colour * (1 - u) + fresh * u
    if spec.get("marks"):
        m = np.clip(marks, 0, 1)[..., None] * spec.get("marks_much", 0.88)
        colour = colour * (1 - m) + rgb(spec["marks"]) * m
    if spec.get("floor"):
        deep = smooth(0.42, 0.08, height)[..., None] * 0.75
        colour = colour * (1 - deep) + rgb(spec["floor"]) * deep
    if spec.get("char"):
        # Fire climbs in tongues along the fibre and bites the crests first: no blot with an outline.
        tongues = tile.noise(tile.wide * 0.09, tile.tall * 0.45, 4) * 0.55 + tile.noise(tile.wide * 0.5, tile.tall * 0.8, 2) * 0.35
        burnt = smooth(-0.30, 0.55, tongues + (ident - 0.5) * 0.7 + (height - 0.5) * 0.4 + spec["char"] - 0.5)[..., None]
        colour = colour * (1 - burnt) + (np.array([34, 30, 34], np.float32) * (0.6 + 1.3 * height[..., None])) * burnt
    if spec.get("lichen"):
        hue, share, grain = spec["lichen"]
        spots = tile.noise(grain, grain, 3) * 0.8 + tile.noise(grain * 5, grain * 7, 2) * 0.45 + (height - 0.6) * 0.5
        crust = smooth(1 - share, 1 - share + 0.07, spots)[..., None] * 0.85
        colour = colour * (1 - crust) + rgb(hue) * (0.82 + 0.3 * height[..., None]) * crust
    if spec.get("wet"):
        run = smooth(0.0, 0.5, tile.noise(tile.wide * 0.16, tile.tall * 0.9, 2))[..., None] * spec["wet"]
        colour = colour * (1 - 0.42 * run)
    colour = colour * (1 - 0.45 * hollow[..., None]) + np.array(INK, np.float32) * 0.45 * hollow[..., None]
    # Shade of the furrows, warm ink at the very bottom, a worn light line on the crests.
    colour = colour * (1 - shade[..., None] * np.array([0.42, 0.46, 0.46], np.float32))
    ink = smooth(0.55, 1.0, shade)[..., None] * spec.get("ink", 0.50)
    colour = colour * (1 - ink) + np.array(INK, np.float32) * 0.72 * ink
    colour = colour * (1 + 0.20 * crest[..., None])
    if brink is not None:
        hue, much = spec["rim"]
        grains = tile.noise(0.006, 0.006, 2) * 0.35 + tile.noise(0.12, 0.2, 2) * 0.45
        dust = smooth(0.30, 0.75, brink + grains)[..., None] * much
        colour = colour * (1 - dust) + rgb(hue) * dust
    return colour


def make_moss(out):
    """Cushions of moss shared by every bark: slope in RG, height in B, light of the tips in A."""
    size, wide = 1024, 0.5
    tile = Tile(wide, wide, size, size, 41)
    bend = [tile.noise(0.10, 0.10, 3) * 0.018 for _ in range(2)]
    edge, ident, _, _ = tile.cells(0.075, 0.075, 1.0, *bend)
    dome = blur(np.sqrt(np.clip(edge / 0.034, 0, 1)) * (0.65 + 0.35 * ident), 9)
    bend = [tile.noise(0.02, 0.02, 2) * 0.004 for _ in range(2)]
    edge, small, _, _ = tile.cells(0.0075, 0.0075, 1.0, *bend)
    tufts = np.sqrt(np.clip(edge / 0.0036, 0, 1)) * (0.5 + 0.5 * small)
    tips = tile.noise(0.0035, 0.0035, 2)
    height = blur(dome * 0.62 + tufts * 0.16 * (0.4 + 0.6 * dome) + tips * 0.07, 0.8)
    height = (height - height.min()) / (height.max() - height.min())
    slope = 0.024 / (wide / size) / 2
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * slope
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * slope
    long = np.sqrt(dx * dx + dy * dy + 1)
    tone = np.clip(0.5 + 0.35 * (small - 0.5) + 0.30 * tips + 0.35 * (height - 0.5), 0, 1)
    packed = np.dstack([-dx / long * 0.5 + 0.5, dy / long * 0.5 + 0.5, height, tone])
    out.mkdir(parents=True, exist_ok=True)
    path = out / "bark_moss.webp"
    Image.fromarray((packed * 255).round().astype(np.uint8)).save(path, quality=95, method=3, exact=True)
    tell_godot(path, False)


def lit(rgba, normal, size):
    """The tile twice as wide as tall under a raking light, for the review sheet."""
    sun = np.array([-0.62, 0.42, 0.66])
    sun /= np.linalg.norm(sun)
    shine = np.clip(normal @ sun, 0, 1)[..., None]
    tone = np.array([0.50, 0.47, 0.62]) * (1 - shine) + np.array([1.42, 1.32, 1.12]) * shine
    picture = (rgba[..., :3] * tone).clip(0, 255).astype(np.uint8)
    return cv2.resize(picture, size, interpolation=cv2.INTER_AREA)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("names", nargs="*")
    parser.add_argument("--size", type=int, default=4096)
    parser.add_argument("--sheet")
    parser.add_argument("--scans", default="/tmp/bark_scans")
    args = parser.parse_args()
    recipes = json.loads(RECIPES.read_text())["barks"]
    cells = []
    if args.names == ["moss"]:
        make_moss(Path(args.out))
        return
    for name in args.names or recipes:
        start = time.time()
        spec = dict(recipes[name])
        while "like" in spec:
            # A variant is written as what changes from another bark: older, wetter, burnt.
            spec = {**recipes[spec["like"]], **{k: v for k, v in spec.items() if k != "like"},
                    **({"like": recipes[spec["like"]]["like"]} if "like" in recipes[spec["like"]] else {})}
        rgba, normal = make(name, spec, Path(args.out), args.size, args.scans)
        if args.sheet:
            cell = lit(rgba, normal, (400, 800))
            cv2.putText(cell, name, (8, 790), 0, 0.7, (255, 255, 255), 3)
            cv2.putText(cell, name, (8, 790), 0, 0.7, (30, 20, 15), 1)
            cells.append(cell)
        print("%-22s %.1f s" % (name, time.time() - start), flush=True)
    if args.sheet:
        columns = 6
        while len(cells) % columns:
            cells.append(np.zeros_like(cells[0]))
        rows = [np.hstack(cells[i:i + columns]) for i in range(0, len(cells), columns)]
        cv2.imwrite(args.sheet, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__":
    main()
