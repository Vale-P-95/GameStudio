#!/usr/bin/env python3
"""Bakes the far scenery of a land (mountains, cliffs, woods, mesas, coasts) as a turn of 360
degrees painted into the sky shader, so it costs two texture reads and no geometry.

    python3 tools/art/sky/bake_range.py ranges/eight_vales.py out_folder [--draft] [--preview p.jpg]

The land file defines RANGE (see ranges/eight_vales.py, the commented example). The scenery is a real
height field: every column of the picture walks away from the eye, keeps what is not hidden and
measures the light it takes from its right, its left and the side of who looks.

Two pictures per land:
  range_<land>_light.png  R, G, B light from right, left, viewer; A cover   (8192 x rows)
  range_<land>_paint.png  RGB own colour (sRGB); A how far it stands        (4096 x rows / 2)
The empty rows over the highest peak are cut away.
Both run from north clockwise and upwards from LOW degrees; `rows` (512 unless the land asks for more)
says how high they reach, with as many pixels to a degree as around: 512 is 21 degrees.

Needs numpy, numba and Pillow.
"""
import argparse
import importlib.util
import math
import os

import numpy as np
from numba import njit, prange
from PIL import Image

LOW = -1.5  # degrees, the same number as in storybook_sky.gdshader
FAR = 30000.0  # metres: distance 1.0 of the paint's alpha (square root scale)
ALP, MESA, HILL = 0, 1, 2
STYLES = {"alp": ALP, "mesa": MESA, "hill": HILL}
WIDTH, ROWS = 8192, 512
OPTS = dict(fastmath=True, cache=False)


@njit(inline="always", **OPTS)
def _hash(ix, iz, seed):
    n = (ix * 374761393 + iz * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777215.0


@njit(**OPTS)
def _noise(x, z, seed):
    """Value noise -1..1 with its two slopes."""
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    ix, iz = int(ix), int(iz)
    ux = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    uz = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
    dux = 30 * fx * fx * (fx * (fx - 2) + 1)
    duz = 30 * fz * fz * (fz * (fz - 2) + 1)
    a, b = _hash(ix, iz, seed), _hash(ix + 1, iz, seed)
    c, d = _hash(ix, iz + 1, seed), _hash(ix + 1, iz + 1, seed)
    k = a - b - c + d
    v = a + (b - a) * ux + (c - a) * uz + k * ux * uz
    return v * 2 - 1, 2 * dux * (b - a + k * uz), 2 * duz * (c - a + k * ux)


@njit(**OPTS)
def _fbm(x, z, seed, octaves):
    total, gain = 0.0, 0.5
    for i in range(octaves):
        total += _noise(x, z, seed + i)[0] * gain
        x, z = 1.6 * x + 1.2 * z + 7.3, 1.6 * z - 1.2 * x + 3.1
        gain *= 0.5
    return total


@njit(**OPTS)
def _alp(x, z, seed, octaves):
    """Peaks and gullies, 0..1 about: ridges stay sharp, the flanks are smoothed by their slope."""
    wx = _noise(x * 0.7 + 3.3, z * 0.7, seed + 40)[0] * 0.35
    wz = _noise(x * 0.7, z * 0.7 + 9.1, seed + 41)[0] * 0.35
    x, z = x + wx, z + wz
    total, gain, keep, sx, sz = 0.0, 0.52, 1.0, 0.0, 0.0
    for i in range(octaves):
        v, dx, dz = _noise(x, z, seed + i)
        ridge = 1.0 - math.sqrt(v * v + 0.0009)
        ridge *= ridge
        way = -2.0 * v / math.sqrt(v * v + 0.03)  # smooth, or the crests break in steps
        sx += dx * way * gain * 0.35
        sz += dz * way * gain * 0.35
        total += ridge * gain * keep / (1.0 + 0.12 * (sx * sx + sz * sz))
        keep = min(1.0, max(0.25, ridge * 1.5))
        x, z = 1.6 * x + 1.2 * z + 7.3, 1.6 * z - 1.2 * x + 3.1
        gain *= 0.49
    return total


@njit(inline="always", **OPTS)
def _step(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


@njit(**OPTS)
def _tree(x, z, layer, seed):
    """Height of the crown over this point and a number for its tint (0 = no tree)."""
    space, tall, kind, wood = layer[8], layer[7], layer[9], layer[10]
    if tall <= 0.0:
        return 0.0, 0.0
    cx, cz = math.floor(x / space), math.floor(z / space)
    best, tint = 0.0, 0.0
    for i in range(-1, 2):
        for j in range(-1, 2):
            gx, gz = int(cx) + i, int(cz) + j
            pick = _hash(gx, gz, seed + 70)
            grove = _noise(gx * space * 0.0042, gz * space * 0.0042, seed + 73)[0] * 0.5 + 0.5
            if pick * 0.35 + grove * 0.65 > wood:
                continue
            px = (gx + 0.15 + 0.7 * _hash(gx, gz, seed + 71)) * space
            pz = (gz + 0.15 + 0.7 * _hash(gx, gz, seed + 72)) * space
            size = tall * (0.42 + 0.85 * _hash(gx, gz, seed + 74) ** 1.4)
            d = math.hypot(x - px, z - pz)
            if kind < 0.5:  # conifer: a ragged cone in whorls
                wide = size * 0.24
                up = 1.0 - d / wide
                if up <= 0:
                    continue
                turn = math.atan2(z - pz, x - px)
                up *= 0.90 + 0.10 * math.sin(turn * 5 + pick * 40)
                h = size * (up + 0.045 * math.sin(up * 34.0))
            else:  # broad crown: a lumpy dome on a short trunk
                wide = size * (0.55 + 0.2 * pick)
                q = d / wide
                if q >= 1:
                    continue
                lump = _noise(x * 7.0 / size, z * 7.0 / size, seed + 75)[0]
                h = size * (0.30 + 0.70 * math.sqrt(1 - q * q) * (0.88 + 0.16 * lump))
            if h > best:
                best, tint = h, 0.25 + 0.75 * _hash(gx, gz, seed + 76)
    return best, tint


@njit(**OPTS)
def _ground(x, z, r, turn, layer, crest, peaks, fine):
    """Bare height of a layer (m), without its trees."""
    r0, r1, freq, seed = layer[1], layer[2], layer[3], int(layer[4])
    edge = 0.22 * (r1 - r0)
    window = _step(r0, r0 + edge, r) * (1.0 - _step(r1 - edge, r1, r))
    if window <= 0:
        return -1e9
    f = (turn % 360.0) / 360.0 * crest.shape[0]
    i = int(f)
    k = f - i
    n = crest.shape[0]
    tall = crest[i % n] * (1 - k) + crest[(i + 1) % n] * k
    style = layer[0]
    octaves = min(13, max(3, int(math.log2(1.0 / (freq * fine))) + 1))
    if style == ALP:
        h = _alp(x * freq, z * freq, seed, octaves)
        h = tall * window * max(0.0, h * 1.55 - 0.30)
    elif style == MESA:
        edge_noise = _fbm(x * freq, z * freq, seed, min(octaves, 9))
        # Where the window closes the table breaks off in a cliff: it never sinks as a slope.
        over = edge_noise - layer[11] - (1.0 - window) * 0.9
        level = _step(-0.02, 0.045, over)
        ledge = _step(-0.16, 0.02, over)
        cracks = abs(_noise(x * freq * 34, z * freq * 34, seed + 30)[0])
        cliff = level * (0.80 + 0.20 * min(1.0, cracks * 3.0) if level < 0.999 else 1.0)
        # Beds of harder stone stand out as steps.
        beds = layer[12]
        # Tables of two or three heights side by side, each flat.
        plate = _noise(x * freq * 0.8 + 4.4, z * freq * 0.8, seed + 60)[0]
        tall *= 0.70 + 0.16 * _step(-0.22, -0.16, plate) + 0.20 * _step(0.18, 0.24, plate)
        if beds > 0 and level > 0.001 and level < 0.999:
            c = cliff * beds
            cliff = (math.floor(c) + _step(0.25, 0.85, c - math.floor(c))) / beds
        h = tall * (0.26 * ledge + 0.74 * cliff)
        h += layer[13] * level * _fbm(x * freq * 5, z * freq * 5, seed + 50, min(octaves, 7))
    else:
        h = tall * window * (0.62 + 0.62 * _fbm(x * freq, z * freq, seed, min(octaves, 8)))
    for p in range(peaks.shape[0]):
        d = math.hypot(x - peaks[p, 0], z - peaks[p, 1]) / peaks[p, 3]
        if d < 1.0 and window > 0:
            body = (1 - d) ** peaks[p, 4]
            rough = _alp(x * freq * 1.7 + 5.0, z * freq * 1.7, seed + 90, octaves)
            h = max(h, h * 0.35 + peaks[p, 2] * body * (0.72 + 0.42 * rough))
    return h + layer[5]


@njit(**OPTS)
def _height(x, z, layers, crests, peaks, owner, fine):
    r = math.hypot(x, z)
    turn = math.degrees(math.atan2(x, -z)) % 360.0
    best, who, tree, tint = -1e8, -1, 0.0, 0.0
    for l in range(layers.shape[0]):
        layer = layers[l]
        if r <= layer[1] or r >= layer[2]:
            continue
        mine = peaks[owner == l]
        h = _ground(x, z, r, turn, layer, crests[l], mine, fine)
        if h > best:
            best, who = h, l
    if who >= 0 and layers[who, 7] > 0 and best < layers[who, 6]:
        layer = layers[who]
        if fine < layer[7] * 0.8:
            step = max(6.0, fine)
            hx = _ground(x + step, z, r, turn, layer, crests[who], peaks[owner == who], step)
            hz = _ground(x, z + step, r, turn, layer, crests[who], peaks[owner == who], step)
            slope = math.hypot(hx - best, hz - best) / step
            if slope < layer[14] and best > layer[15]:
                tree, tint = _tree(x, z, layer, int(layer[4]))
    return best + tree, who, tree, tint


@njit(**OPTS)
def _shade(x, y, z, dx, dz, dy, layers, crests, peaks, owner, fine, long):
    """1 lit, 0 in the shadow of something towards (dx, dy, dz)."""
    t, free = fine * 1.5, 1.0
    for _ in range(26):
        h = _height(x + dx * t, z + dz * t, layers, crests, peaks, owner, max(fine, t * 0.05))[0]
        gap = y + dy * t - h
        free = min(free, 0.5 + 10.0 * gap / t)
        if free <= 0:
            return 0.0
        t *= 1.34
        if t > long:
            break
    return min(1.0, free)


@njit(parallel=True, **OPTS)
def _walk(wide, high, layers, crests, peaks, owner, paints, eye, near, far, out, paint):
    pixel = 2 * math.pi / wide
    low = math.radians(LOW)
    alt = math.radians(30.0)
    for c in prange(wide):
        turn = 2 * math.pi * (c + 0.5) / wide
        wx, wz = math.sin(turn), -math.cos(turn)
        rx, rz = -wz, wx  # to the right of who looks
        top = 0  # rows already filled, from the bottom
        r = near
        last_r, last_e = near, low
        while r < far and top < high:
            fine = r * pixel
            x, z = wx * r, wz * r
            h, who, tree, tint = _height(x, z, layers, crests, peaks, owner, fine)
            rise = math.atan2(h - eye, r) if who >= 0 else -1.0
            row = int((rise - low) / pixel)
            if who >= 0 and row >= top:
                y = h
                e = max(1.2, fine * 0.9)
                ha = _height(x + e, z, layers, crests, peaks, owner, fine)[0]
                hb = _height(x - e, z, layers, crests, peaks, owner, fine)[0]
                hc = _height(x, z + e, layers, crests, peaks, owner, fine)[0]
                hd = _height(x, z - e, layers, crests, peaks, owner, fine)[0]
                nx, ny, nz = hb - ha, 2 * e, hd - hc
                l = math.sqrt(nx * nx + ny * ny + nz * nz)
                nx, ny, nz = nx / l, ny / l, nz / l
                # Hollow or crest against its surroundings: the sky each point sees.
                wide_e = max(9.0, fine * 9.0)
                around = 0.0
                for q in range(4):
                    a = q * math.pi / 2 + 0.6
                    around += _height(x + math.cos(a) * wide_e, z + math.sin(a) * wide_e, layers,
                                      crests, peaks, owner, fine * 2)[0]
                open_ = min(1.0, max(0.0, 0.62 - 0.55 * (around / 4 - y) / wide_e))
                ca, sa = math.cos(alt), math.sin(alt)
                long = 0.35 * r
                light = np.zeros(3)
                for s in range(3):
                    if s == 0:
                        dx, dz = rx * ca, rz * ca
                    elif s == 1:
                        dx, dz = -rx * ca, -rz * ca
                    else:
                        dx, dz = -wx * ca, -wz * ca
                    face = nx * dx + ny * sa + nz * dz
                    if face > 0:
                        face = min(1.0, face * 1.25)
                        face *= _shade(x, y + e * 0.4, z, dx, dz, sa, layers, crests, peaks,
                                       owner, max(e, 2.0), long)
                    light[s] = max(0.0, face) * 0.82 + 0.18 * open_
                    light[s] *= 0.55 + 0.45 * open_
                layer, tone = layers[who], paints[who]
                grain = _fbm(x * 0.013, z * 0.013, 11, 5)
                if tree > 0:
                    mix_ = tint
                    a, b = 6, 9
                else:
                    slope = 1 - ny
                    # A height field has no drawing on a wall: gullies and ribs run down the steep
                    # faces, cut finer the nearer they stand.
                    wall = _step(0.14, 0.45, slope) * layer[19]
                    if wall > 0:
                        u = z if abs(nx) > abs(nz) else x
                        u += 60.0 * grain
                        s0 = 1.0 / max(110.0, fine * 34.0)
                        rib = 1.0 - 2.0 * abs(_fbm(u * s0, y * s0 * 0.30, 23, 6))
                        nick = _fbm(u * s0 * 3.1, y * s0 * 1.7, 29, 5)
                        cut = wall * (0.95 * (rib - 0.62) + 0.55 * nick)
                        for k in range(3):
                            light[k] = max(0.05, light[k] * (1.0 + 1.9 * cut))
                        grain += 0.5 * wall * nick
                        slope -= 0.30 * max(0.0, cut)
                    bed = math.sin(y * layer[16] + 3.0 * grain + 0.004 * x) * 0.5 + 0.5
                    mix_ = min(1.0, max(0.0, layer[20] * (bed - 0.5) + 0.5 + 0.7 * grain))
                    a, b = 0, 3
                    green = 0.0
                    if layer[17] > 0:
                        green = _step(layer[17] + 0.12, layer[17], slope + 0.10 * grain)
                    snow = _step(layer[6] - 60, layer[6] + 90, y + 260 * grain) * _step(
                        layer[18] + 0.16, layer[18] - 0.05, slope + 0.12 * grain)
                for k in range(3):
                    v = tone[a + k] * (1 - mix_) + tone[b + k] * mix_
                    if tree <= 0:
                        g = tone[12 + k] * (0.85 + 0.35 * grain)
                        v = v * (1 - green) + g * green
                        v = v * (1 - snow) + tone[15 + k] * snow
                    paint[c, top:min(row + 1, high), k] = min(1.0, max(0.0, v))
                stop = min(row + 1, high)
                paint[c, top:stop, 3] = math.sqrt(min(1.0, r / FAR))
                for k in range(3):
                    out[c, top:stop, k] = min(1.0, light[k])
                out[c, top:stop, 3] = 1.0
                # Rows skipped by a steep face take the nearest sample: the step is small.
                top = stop
                last_r, last_e = r, rise
            # Walk so that a step is never more than about a pixel of a 45 degree face.
            r += max(0.5, fine * 0.8)


def load(path):
    spec = importlib.util.spec_from_file_location("land_range", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.RANGE


def colour(text):
    v = np.array([int(text[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def encode(v):
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)


def crest(knots, count=720):
    """Height by bearing from [[degrees, metres], ...], closed on itself and smooth."""
    if not isinstance(knots, (list, tuple)):
        return np.full(count, float(knots))
    knots = sorted((k[0] % 360, k[1]) for k in knots)
    x = np.array([k[0] for k in knots], float)
    y = np.array([k[1] for k in knots], float)
    x = np.concatenate([x[-1:] - 360, x, x[:1] + 360])
    y = np.concatenate([y[-1:], y, y[:1]])
    at = np.arange(count) * 360.0 / count
    i = np.clip(np.searchsorted(x, at, side="right") - 1, 0, len(x) - 2)
    t = (at - x[i]) / np.maximum(x[i + 1] - x[i], 1e-6)
    t = t * t * (3 - 2 * t)
    return y[i] * (1 - t) + y[i + 1] * t


def numbers(layer):
    trees = layer.get("trees", {})
    return [
        STYLES[layer["style"]], layer["from"], layer["to"], 1.0 / layer["size"], layer["seed"],
        layer.get("base", 0.0), layer.get("snow", 1e9), trees.get("tall", 0.0),
        trees.get("space", 12.0), {"conifer": 0, "broad": 1}[trees.get("kind", "conifer")],
        trees.get("cover", 0.6), layer.get("mesa_share", 0.0), layer.get("beds", 0),
        layer.get("top_rough", 0.0), trees.get("slope", 0.9), trees.get("above", -1e9),
        layer.get("strata", 0.05), layer.get("green", 0.12), layer.get("snow_slope", 0.45),
        layer.get("ribs", 1.0 if layer["style"] == "alp" else 0.35),
        0.12 if layer["style"] == "alp" else 0.5]


def bake(spec, wide, high):
    layers = np.array([numbers(l) for l in spec["layers"]], float)
    crests = np.stack([crest(l["height"]) for l in spec["layers"]])
    paints = np.stack([np.concatenate([colour(l["paint"].get(k, d)) for k, d in (
        ("rock_dark", "#4A4658"), ("rock_light", "#A89C94"), ("tree_dark", "#1E3A34"),
        ("tree_light", "#4E7A48"), ("green", "#7C9A4C"), ("snow", "#F4F8FF"))])
        for l in spec["layers"]])
    peaks, owner = [], []
    for i, l in enumerate(spec["layers"]):
        for p in l.get("peaks", []):
            a = math.radians(p["at"])
            peaks.append([math.sin(a) * p["far"], -math.cos(a) * p["far"], p["height"],
                          p["radius"], p.get("sharp", 1.3)])
            owner.append(i)
    peaks = np.array(peaks, float).reshape(-1, 5)
    owner = np.array(owner, np.int64)
    out = np.zeros((wide, high, 4), np.float32)
    paint = np.zeros((wide, high, 4), np.float32)
    near = min(l["from"] for l in spec["layers"])
    far = max(l["to"] for l in spec["layers"])
    _walk(wide, high, layers, crests, peaks, owner, paints, spec.get("eye", 8.0), near, far, out,
          paint)
    out, paint = (np.flip(v.transpose(1, 0, 2), 0).copy() for v in (out, paint))
    return out, paint


def shrink(v, by):
    h, w = v.shape[:2]
    return v.reshape(h // by, by, w // by, by, -1).mean((1, 3))


def spread(v, cover):
    """Colours under the cover weighed, and carried up over the bare sky: no dark rim."""
    v = v / np.maximum(cover, 1e-4)
    bare = cover[..., 0] < 0.02
    for row in range(v.shape[0] - 2, -1, -1):
        v[row][bare[row]] = v[row + 1][bare[row]]
    return v


def settle(v, low=-0.25, wide=48):
    """Under the horizon the picture goes on as it is at `low` degrees, smoother and smoother: what
    was seen there was only where each column happened to begin."""
    h, w = v.shape[:2]
    first = h - 1 - int((low - LOW) * w / 360.0)
    line = v[first]
    ring = np.concatenate([line[-wide:], line, line[:wide]])
    total = np.cumsum(np.concatenate([ring[:1] * 0, ring]), 0)
    mean = (total[2 * wide + 1:] - total[:-2 * wide - 1]) / (2 * wide + 1)
    for row in range(first + 1, h):
        k = min(1.0, (row - first) / 10.0)
        v[row] = line * (1 - k) + mean * k
    return v


def used_rows(cover, step=32, spare=8):
    """Rows to keep, from the bottom: the empty sky over the highest peak would only fill the memory
    of the card. The shader reads the height of the picture and finds its degrees by itself."""
    filled = np.nonzero(np.asarray(cover).max(1) > 0)[0]
    tall = cover.shape[0] - filled[0] + spare if len(filled) else step
    return min(cover.shape[0], -(-tall // step) * step)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("land")
    ask.add_argument("out")
    ask.add_argument("--draft", action="store_true", help="quarter size, no supersampling")
    ask.add_argument("--preview", help="a jpg lit from the right, in four strips of 90 degrees")
    ask.add_argument("--air", type=float, default=2.6, help="air of the preview")
    say = ask.parse_args()
    path = say.land if os.path.exists(say.land) else os.path.join(os.path.dirname(__file__), say.land)
    land = os.path.splitext(os.path.basename(path))[0]
    by = 1 if say.draft else 2
    spec = load(path)
    rows = spec.get("rows", ROWS)
    wide, high = (WIDTH // 2, rows // 2) if say.draft else (WIDTH * 2, rows * 2)
    light, paint = bake(spec, wide, high)
    cover = light[..., 3:]
    light_s, paint_s = shrink(light * cover, by), shrink(paint * cover, by * 2)
    cover_s, cover_p = light_s[..., 3:].copy(), shrink(cover, by * 2)
    rgb = spread(light_s[..., :3], cover_s)
    own = spread(paint_s, cover_p)
    rgb, own, cover_s = settle(rgb), settle(own), settle(cover_s)
    if say.preview:
        big = np.repeat(np.repeat(own, 2, 0), 2, 1)
        sun = rgb[..., :1] * 0.75 + rgb[..., 2:] * 0.35
        lit = big[..., :3] * (np.array([0.20, 0.26, 0.42]) + sun * np.array([1.15, 1.0, 0.8]))
        air = 1 - np.exp(-(big[..., 3:] ** 2) * say.air * FAR / 10000)
        climb = np.linspace(1, 0, lit.shape[0])[:, None, None]
        sky = colour("#BFDDEE") * (1 - climb) + colour("#5C9BD8") * climb
        lit = lit * (1 - air) + colour("#B4D2EA") * air
        view = lit * cover_s + sky * (1 - cover_s)
        view = (np.clip(encode(view), 0, 1) * 255).astype(np.uint8)
        Image.fromarray(np.concatenate(np.split(view, 4, 1))).save(say.preview, quality=90)
    os.makedirs(say.out, exist_ok=True)
    a = (np.clip(np.concatenate([rgb, cover_s], 2), 0, 1) * 255 + 0.5).astype(np.uint8)
    b = (np.clip(np.concatenate([encode(own[..., :3]), own[..., 3:]], 2), 0, 1) * 255 + 0.5)
    keep = used_rows(a[..., 3])
    a, b = a[-keep:], b[-keep // 2:]
    Image.fromarray(a).save(os.path.join(say.out, f"range_{land}_light.png"))
    Image.fromarray(b.astype(np.uint8)).save(os.path.join(say.out, f"range_{land}_paint.png"))


if __name__ == "__main__":
    main()
