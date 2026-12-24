"""Cedar Deep surfaces (woodcutters, charcoal burners, herbalist, rope village). No image credits.

Each surface is painted here in numpy/PIL, periodic by construction (brush detail and wood grain
come from the existing Muse paintings), together with its own height map. Material Maker then
builds the normal map from that height, as for the rest of the library (+Y).

Usage:
  python tools/art/material_maker/cedar_materials.py [names] [--work DIR] [--mm DIR] [--sheet PNG]
--mm is the folder holding the material-maker project and the Godot binary (default /tmp/mmtool).
"""
import argparse
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import noise, patches, saturation, seam, toward  # noqa: E402
from ptex import Graph  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MATERIALS = os.path.join(ROOT, "assets", "art", "environments", "materials")
PAINTED = os.path.join(MATERIALS, "painted")
OUT = os.path.join(MATERIALS, "surfaces")
GODOT = "Godot_v4.7.2-stable_linux.x86_64"
LUMA = np.array([0.299, 0.587, 0.114], dtype=np.float32)
SEPIA = (38, 18, 16)

# name: (pixels, metres per tile, normal strength, roughness)
SPECS = {
    "cedar_shakes": (2048, 2.0, 0.55, 1.0),
    "kiln_clay": (2048, 2.0, 0.55, 1.0),
    "charcoal": (2048, 1.0, 0.60, 0.95),
    "resin": (1024, 0.5, 0.25, 0.3),
    "moss_stone": (2048, 2.0, 0.55, 1.0),
    "herb_bundle": (1024, 0.6, 0.35, 1.0),
    "bark_shred": (2048, 2.0, 0.45, 1.0),
}


# ---------------------------------------------------------------- helpers
def col(c):
    return np.array(c, dtype=np.float32)


def clip01(a):
    return np.clip(a, 0, 1)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 and t.shape[1] != 1 else t
    return a * (1 - t) + b * t


def ramp(v, stops):
    """Colour ramp: stops = [(pos, (r, g, b)), ...]."""
    pos = [p for p, _ in stops]
    return np.stack([np.interp(v, pos, [c[i] for _, c in stops]) for i in range(3)], -1).astype(np.float32)


def smooth(a, lo, hi):
    t = clip01((a - lo) / (hi - lo))
    return t * t * (3 - 2 * t)


def streaks(size, cells_x, cells_y, seed):
    """Tileable 0..1 noise with different frequency across and along (vertical flow lines)."""
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(size) * size
    keep = np.exp(-(f[None, :] ** 2 / (2.0 * cells_x ** 2) + f[:, None] ** 2 / (2.0 * cells_y ** 2)))
    out = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((size, size))) * keep))
    lo, hi = np.percentile(out, (1, 99))
    return clip01((out - lo) / (hi - lo)).astype(np.float32)


def painting(name, size):
    """A Muse painting made tileable, as float RGB."""
    img = np.asarray(Image.open(os.path.join(PAINTED, name + "_muse.png")).convert("RGB")
                     .resize((size, size), Image.LANCZOS)).astype(np.float32)
    return seam(img)


def brush(name, size):
    """Painted light and dark of a painting, around 1.0, without its large shapes."""
    lum = painting(name, size) @ LUMA
    f = np.fft.fftfreq(size) * size
    low = np.exp(-(f[:, None] ** 2 + f[None, :] ** 2) / (2.0 * 10 ** 2))
    base = np.real(np.fft.ifft2(np.fft.fft2(lum) * low))
    return clip01((lum - base) / (3.0 * (lum - base).std()) + 0.5).astype(np.float32) * 2 - 1


def shift(a, dx, dy):
    return np.roll(a, (int(dy), int(dx)), (0, 1))


def voronoi(size, nx, ny, seed, jitter=0.8, warp=0.0, warp_cells=8, stagger=0.0):
    """Tileable Voronoi. Returns edge distance (px), cell id, dx and dy from the cell centre (px)."""
    rng = np.random.default_rng(seed)
    cw, ch = size / nx, size / ny
    px = (np.arange(nx) + 0.5 + (rng.random((ny, nx)) - 0.5) * jitter
          + stagger * (np.arange(ny)[:, None] % 2)) * cw
    py = (np.arange(ny)[:, None] + 0.5 + (rng.random((ny, nx)) - 0.5) * jitter) * ch
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    if warp:
        x = x + (noise(size, warp_cells, seed + 1) - 0.5) * warp
        y = y + (noise(size, warp_cells, seed + 2) - 0.5) * warp
    gx, gy = np.floor(x / cw).astype(int), np.floor(y / ch).astype(int)
    def candidates():
        for j in (-2, -1, 0, 1, 2):
            for i in (-2, -1, 0, 1, 2):
                ix, iy = gx + i, gy + j
                cx = (px[iy % ny, ix % nx] + (ix // nx) * size).astype(np.float32)
                cy = (py[iy % ny, ix % nx] + (iy // ny) * size).astype(np.float32)
                yield x - cx, y - cy, ((iy % ny) * nx + ix % nx).astype(np.int32)

    best = np.full((size, size), np.inf, np.float32)
    bx, by, bid = np.zeros_like(best), np.zeros_like(best), np.zeros((size, size), np.int32)
    for dx, dy, cid in candidates():
        d = dx * dx + dy * dy
        m = d < best
        best[m], bx[m], by[m], bid[m] = d[m], dx[m], dy[m], cid[m]
    edge = np.full((size, size), np.inf, np.float32)
    for dx, dy, cid in candidates():
        # distance to the bisector between the nearest centre and each other one
        sx, sy = bx - dx, by - dy
        length = np.sqrt(sx * sx + sy * sy)
        d = (dx * dx + dy * dy - best) / (2 * np.maximum(length, 1e-3))
        edge = np.where((cid != bid) & (length > 1e-3), np.minimum(edge, d), edge)
    return edge, bid, bx, by


class Stamps:
    """Wrapped polygon painting on colour, height and coverage layers, supersampled 2x."""

    def __init__(self, size, color=(0, 0, 0), height=0):
        self.s = size * 2
        self.size = size
        self.rgb = Image.new("RGB", (self.s, self.s), tuple(color))
        self.h = Image.new("L", (self.s, self.s), height)
        self.a = Image.new("L", (self.s, self.s), 0)
        self.draw = [ImageDraw.Draw(i) for i in (self.rgb, self.h, self.a)]

    def _wraps(self, pts):
        lo, hi = pts.min(0), pts.max(0)
        xs = [0] + ([self.s] if lo[0] < 0 else []) + ([-self.s] if hi[0] > self.s else [])
        ys = [0] + ([self.s] if lo[1] < 0 else []) + ([-self.s] if hi[1] > self.s else [])
        for ox in xs:
            for oy in ys:
                yield [(float(x + ox), float(y + oy)) for x, y in pts]

    def poly(self, pts, color, height=None):
        pts = np.asarray(pts, dtype=float) * 2
        for p in self._wraps(pts):
            self.draw[0].polygon(p, fill=tuple(int(np.clip(c, 0, 255)) for c in color))
            if height is not None:
                self.draw[1].polygon(p, fill=int(height))
            self.draw[2].polygon(p, fill=255)

    def line(self, pts, color, width, height=None):
        pts = np.asarray(pts, dtype=float) * 2
        for p in self._wraps(pts):
            self.draw[0].line(p, fill=tuple(int(np.clip(c, 0, 255)) for c in color),
                              width=max(1, int(width * 2)), joint="curve")
            if height is not None:
                self.draw[1].line(p, fill=int(height), width=max(1, int(width * 2)))
            self.draw[2].line(p, fill=255, width=max(1, int(width * 2)))

    def get(self):
        small = [np.asarray(i.resize((self.size, self.size), Image.LANCZOS)).astype(np.float32)
                 for i in (self.rgb, self.h, self.a)]
        return small[0], small[1] / 255.0, small[2] / 255.0


def blob(cx, cy, length, width, angle, rng, points=9, rough=0.25, pointed=0.0):
    """Irregular elongated outline (chip, leaf, clod)."""
    t = np.linspace(0, 2 * np.pi, points, endpoint=False)
    r = 1 + (rng.random(points) - 0.5) * 2 * rough
    u = np.cos(t) * length / 2 * r
    v = np.sin(t) * width / 2 * r * (1 - pointed * np.abs(np.cos(t)) ** 2)
    ca, sa = np.cos(angle), np.sin(angle)
    return np.stack([cx + u * ca - v * sa, cy + u * sa + v * ca], 1)


def tufts(size, mask, seed, count, radius, colors, rgb, h, lift=0.12):
    """Clumps of small painted dabs (moss) wherever mask is high. Returns new rgb and height."""
    rng = np.random.default_rng(seed)
    st = Stamps(size)
    ys, xs = np.nonzero(mask > 0.5)
    if not len(xs):
        return rgb, h
    for i in rng.choice(len(xs), count):
        x, y = xs[i] + rng.uniform(-4, 4), ys[i] + rng.uniform(-4, 4)
        r = radius * rng.uniform(0.6, 1.5)
        k = rng.integers(len(colors))
        c = col(colors[k]) * rng.uniform(0.85, 1.15)
        ang = rng.uniform(0, np.pi)
        st.poly(blob(x, y + r * 0.35, r * 2.2, r * 1.7, ang, rng), c * 0.55, 90)
        st.poly(blob(x, y, r * 2, r * 1.5, ang, rng, rough=0.4), c, 160)
        st.poly(blob(x - r * 0.2, y - r * 0.35, r * 0.9, r * 0.6, ang, rng), c * 1.25 + 8, 210)
    c_rgb, c_h, a = st.get()
    a = a[..., None]
    rgb = rgb * (1 - a) + (c_rgb / np.maximum(a, 0.05)).clip(0, 255) * a
    h = h + lift * c_h
    return rgb, h


def soften(a, sigma):
    size = a.shape[0]
    f = np.fft.fftfreq(size)
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k)).astype(np.float32)


# ---------------------------------------------------------------- surfaces
def cedar_shakes(n):
    rng = np.random.default_rng(101)
    rows = 8
    rh = n / rows
    wood = painting("surface_wood_cedar", n)
    wood_l = (wood @ LUMA) / (wood @ LUMA).mean()
    ragged = noise(n, 90, 5) - 0.5
    x = np.arange(n)
    edge = np.zeros((rows, n))  # lower edge of each row, per column
    info = []  # per row: shingle id, distance to its sides
    for r in range(rows):
        widths = []
        while sum(widths) < n:
            widths.append(rng.uniform(0.07, 0.15) * n)
        widths = np.array(widths) * n / sum(widths)
        starts = np.r_[0, np.cumsum(widths)[:-1]]
        off = rng.integers(n)
        lx = (x - off) % n
        k = np.searchsorted(starts, lx, side="right") - 1
        u = lx - starts[k]
        side = np.minimum(u, widths[k] - u)
        drop = rng.uniform(-0.14, 0.14, len(widths)) * rh
        slant = rng.uniform(-0.07, 0.07, len(widths)) * rh
        corner = np.maximum(0, 1 - side / (0.012 * n)) ** 2 * 0.016 * n
        edge[r] = (r + 1) * rh + drop[k] + slant[k] * (u / widths[k] * 2 - 1) - corner
        info.append((k, side, u, len(widths)))
    y = np.arange(n)[:, None].astype(np.float32)
    rgb = np.zeros((n, n, 3), np.float32)
    h = np.zeros((n, n), np.float32)
    for r in range(rows):
        top = edge[r - 1][None, :] - (n if r == 0 else 0)
        bottom = edge[r][None, :]
        k, side, u, count = info[r]
        # one draw per row, shared by the wrapped copies (otherwise the tile edge shows)
        tones, hues = rng.uniform(0.82, 1.18, count), rng.random(count)
        offs_x, offs_y = rng.integers(n, size=count), rng.integers(n, size=count)
        for wrap in (-n, 0, n):
            yy = y + wrap
            inside = (yy >= top + ragged * 6) & (yy < bottom + ragged * 6)
            if not inside.any():
                continue
            iy, ix = np.nonzero(inside)
            d_top = (yy - top)[iy, ix]
            d_bot = (bottom - yy)[iy, ix]
            frac = clip01(d_top / np.maximum((bottom - top)[0, ix], 1))
            kk = k[ix]
            tone, hue = tones[kk], hues[kk]
            ox, oy = offs_x[kk], offs_y[kk]
            grain = wood_l[(iy + oy) % n, (ix + ox) % n]
            base = ramp(hue, [(0, (132, 52, 30)), (0.45, (168, 70, 36)), (0.8, (188, 92, 44)), (1, (150, 76, 46))])
            c = base * (tone * (0.35 + 0.65 * grain))[:, None]
            c *= (0.86 + 0.28 * smooth(frac, 0.2, 1.0))[:, None]
            # warm lit lip along the cut end, shadow cast by the row above, painted joints
            lip = (smooth(-d_bot, -0.010 * n, -0.004 * n) * smooth(d_bot, 0.001 * n, 0.004 * n))
            c = mix(c, col((232, 142, 72)) * tone[:, None], (lip * 0.65)[:, None])
            c = mix(c, col(SEPIA), (1 - smooth(d_bot, 0.001 * n, 0.0035 * n))[:, None] * 0.75)
            shadow = 1 - smooth(d_top + ragged[iy, ix] * 14, 0.004 * n, 0.030 * n)
            c = mix(c, col((52, 20, 22)), (shadow * 0.85)[:, None])
            s = side[ix] + ragged[iy, ix] * 9
            gap = 1 - smooth(s, 0.0015 * n, 0.0045 * n)
            c = mix(c, col(SEPIA), (gap * 0.95)[:, None])
            bevel = (1 - smooth(s, 0.004 * n, 0.011 * n)) * (u[ix] < 30)
            c = mix(c, col((214, 116, 60)), (bevel * (1 - gap) * (1 - shadow) * 0.35)[:, None])
            rgb[iy, ix] = c
            hh = 0.30 + 0.55 * frac + 0.10 * (grain - 1) + 0.08 * (tone - 1)
            hh *= 1 - gap * 0.55
            h[iy, ix] = hh * (0.8 + 0.2 * smooth(d_bot, 0, 0.006 * n))
    rgb = rgb * (1 + 0.10 * (noise(n, 6, 7) - 0.5))[..., None]
    moss_field = noise(n, 5, 11) * 0.7 + noise(n, 30, 12) * 0.3
    extra = {}
    moss = (moss_field > np.quantile(moss_field, 0.72)) & (noise(n, 45, 13) > 0.38)
    m_rgb, _ = tufts(n, moss, 14, 6500, 8.5, [(92, 108, 34), (116, 128, 40), (70, 88, 34)], rgb.copy(), h.copy())
    extra["muschio"] = m_rgb
    old = saturation(toward(rgb, (122, 108, 96)), 0.45)
    extra["vecchio"] = patches(old, (158, 156, 138), seed=15, cover=0.3, strength=0.45, cells=14, soft=0.2)
    return rgb, h, extra, {}


def kiln_clay(n):
    lum = brush("terrain_dirt", n)
    big = noise(n, 4, 21)
    mid = noise(n, 14, 22)
    rgb = ramp(clip01(big * 0.6 + mid * 0.4), [(0, (84, 48, 32)), (0.4, (118, 68, 38)),
                                               (0.7, (144, 88, 46)), (1, (172, 114, 58))])
    rgb *= (1 + 0.22 * lum)[..., None]
    h = 0.35 + 0.25 * big + 0.08 * lum
    edge, cid, dx, dy = voronoi(n, 5, 5, 23, jitter=0.95, warp=90, warp_cells=10)
    width = 12 + 18 * noise(n, 9, 24) ** 2
    crack = (1 - smooth(edge, width * 0.4, width)) * smooth(noise(n, 7, 25), 0.08, 0.28)
    plate = np.random.default_rng(32).uniform(0.86, 1.14, cid.max() + 1)[cid].astype(np.float32)
    rgb *= soften(plate, 2)[..., None]
    lip = smooth(shift(crack, 0, 7), 0.2, 0.8) * (1 - crack)
    rgb = mix(rgb, col((184, 126, 66)), lip * 0.5)
    rgb = mix(rgb, col(SEPIA), crack * 0.95)
    h = h - 0.30 * crack + 0.08 * smooth(edge, 0, 60)
    rng = np.random.default_rng(26)
    st = Stamps(n)
    cluster = noise(n, 8, 27)
    for _ in range(1900):
        x, y = rng.uniform(0, n, 2)
        if rng.random() > cluster[int(y), int(x)] ** 1.5 + 0.08:
            continue
        r = 5 + 24 * rng.random() ** 3
        c = col([(96, 56, 34), (126, 76, 40), (76, 48, 34), (148, 96, 50)][rng.integers(4)])
        a = rng.uniform(0, np.pi)
        st.poly(blob(x + r * 0.2, y + r * 0.45, r * 2.2, r * 1.7, a, rng), (42, 22, 18), 70)
        outline = blob(x, y, r * 2, r * 1.5, a, rng, rough=0.35)
        st.poly(outline, c, 170)
        st.poly(blob(x - r * 0.25, y - r * 0.3, r * 1.1, r * 0.7, a, rng), c * 1.22 + 10, 230)
    s_rgb, s_h, s_a = st.get()
    rgb = mix(rgb, s_rgb / np.maximum(s_a, 0.05)[..., None], s_a)
    h = h + 0.22 * s_h
    moss = (noise(n, 6, 28) * 0.75 + noise(n, 40, 29) * 0.25)
    rgb, h = tufts(n, moss > np.quantile(moss, 0.83), 30, 2600, 6.5,
                   [(104, 102, 38), (134, 118, 44), (78, 80, 32), (160, 128, 54)], rgb, h, 0.10)
    st = Stamps(n)
    for _ in range(520):
        x, y = rng.uniform(0, n, 2)
        a = rng.uniform(0, 2 * np.pi)
        length = rng.uniform(25, 85)
        bend = rng.uniform(-8, 8)
        d = np.array([np.cos(a), np.sin(a)])
        p0 = np.array([x, y])
        pts = [p0, p0 + d * length / 2 + np.array([-d[1], d[0]]) * bend, p0 + d * length]
        c = col([(196, 150, 72), (168, 118, 56), (214, 176, 96), (130, 90, 48)][rng.integers(4)])
        st.line([p + (2, 5) for p in pts], (44, 24, 18), 4, 60)
        st.line(pts, c, rng.uniform(2.5, 4.5), 200)
    s_rgb, s_h, s_a = st.get()
    rgb = mix(rgb, s_rgb / np.maximum(s_a, 0.05)[..., None], s_a)
    h = h + 0.10 * s_h
    soot = patches(saturation(rgb, 0.65) * 0.76, (52, 42, 44), seed=31, cover=0.4, strength=0.7, cells=5, soft=0.35)
    return rgb, h, {"affumicato": soot}, {}


def charcoal(n):
    rng = np.random.default_rng(41)
    widths = np.array([0.17, 0.30, 0.22, 0.31]) * n  # trunks of different girth
    starts = np.r_[0, np.cumsum(widths)[:-1]].astype(np.float32)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    wx = (x + (noise(n, 3, 42) - 0.5) * 190 + (noise(n, 11, 40) - 0.5) * 50) % n
    log = np.searchsorted(starts, wx, side="right") - 1
    lw = widths[log].astype(np.float32)
    u = clip01((wx - starts[log]) / lw).astype(np.float32)
    roundness = np.sqrt(clip01(1 - (2 * u - 1) ** 2))
    gap = 1 - smooth(np.minimum(u, 1 - u) * lw, 5, 20)
    # alligator blocks: rows across each log, cut by a few splits along the grain
    edge, cid, dx, dy = voronoi(n, 12, 13, 43, jitter=0.6, warp=34, warp_cells=30)
    width = 5 + 11 * noise(n, 12, 44)
    crack = 1 - smooth(edge, width * 0.35, width)
    crack = np.maximum(crack, gap)
    bevel = smooth(edge, width * 0.6, width * 3.5)
    tone = rng.uniform(0.8, 1.2, cid.max() + 1)[cid]
    grain = brush("surface_wood_salt", n).T.copy()  # planks lie flat in the painting
    rgb = col((44, 34, 36)) * (tone * (0.55 + 0.65 * roundness) * (1 + 0.45 * grain))[..., None]
    # painted light from upper left on every block
    lit = clip01((shift(crack, 7, 9) - crack)) * roundness
    dark = clip01((shift(crack, -6, -8) - crack))
    rgb = mix(rgb, col((112, 98, 108)), soften(lit, 1.5) * 0.75)
    rgb = mix(rgb, col((16, 10, 12)), soften(dark, 2) * 0.6)
    rgb = mix(rgb, col((14, 8, 8)), crack * 0.95)
    ash_n = noise(n, 7, 45) * 0.6 + noise(n, 60, 46) * 0.4
    ash = smooth(ash_n + 0.5 * (noise(n, 3, 39) - 0.5), 0.55, 0.82) * (1 - crack) * bevel * (0.4 + 0.6 * roundness)
    speck = smooth(noise(n, 160, 47), 0.45, 0.7)
    rgb = mix(rgb, col((154, 144, 142)) * (0.8 + 0.4 * noise(n, 90, 48))[..., None], ash * (0.35 + 0.55 * speck))
    h = (0.12 + 0.55 * roundness) * (1 - 0.6 * gap) + 0.25 * bevel - 0.18 * crack + 0.07 * grain + 0.02 * tone
    hot = smooth(noise(n, 5, 49), 0.36, 0.66)
    flicker = noise(n, 40, 50)
    core = (1 - smooth(edge, 1, width * 0.9)) * (1 - gap * 0.4)
    core = np.maximum(core, gap * smooth(flicker, 0.45, 0.8))
    glow = clip01(core * hot * (0.55 + 0.9 * flicker))
    halo = clip01(soften(glow, 9) * 1.6) * (1 - glow)
    emission = ramp(glow, [(0, (0, 0, 0)), (0.25, (120, 20, 4)), (0.6, (236, 84, 10)),
                           (0.85, (255, 150, 30)), (1, (255, 226, 120))])
    emission = clip01((emission + col((120, 28, 4)) * (halo * 0.5)[..., None]) / 255) * 255
    ember = mix(rgb, emission, smooth(glow, 0.04, 0.45))
    ember = ember + col((110, 30, 4)) * (halo * 0.55)[..., None]
    return rgb, h, {"brace": ember}, {"brace_emission": emission}


def resin(n):
    """Thick resin running down in merging rivulets: every stream is periodic over the tile."""
    k = n / 1024
    rng = np.random.default_rng(51)
    flow = noise(n, 4, 52)
    y, x = np.mgrid[0:n, 0:n]
    wob = ((noise(n, 6, 53) - 0.5) * 90 * k).astype(int)
    streak = streaks(n, 9, 2, 54)[y, (x + wob) % n]
    v = clip01(flow * 0.55 + streak * 0.45)
    rgb = ramp(v, [(0, (112, 40, 10)), (0.35, (168, 72, 12)), (0.65, (212, 116, 20)), (1, (240, 166, 44))])
    warp = (soften(noise(n, 4, 55), 14 * k) - 0.5) * 60 * k
    swell = soften(noise(n, 5, 56), 12 * k)
    ph = 2 * np.pi * y / n
    thick = np.zeros((n, n), np.float32)
    for i, start in enumerate((0.04, 0.19, 0.37, 0.52, 0.66, 0.85)):
        px = (start * n + np.sin(ph * rng.integers(1, 3) + rng.uniform(0, 6)) * rng.uniform(15, 55) * k
              + np.sin(ph * rng.integers(3, 6) + rng.uniform(0, 6)) * 11 * k + warp)
        dx = (x - px + n / 2) % n - n / 2
        # width breathes along the stream; some stretches nearly dry out
        along = 0.4 + 0.6 * smooth(np.sin(ph + rng.uniform(0, 6)) + 1.2 * (np.roll(swell, i * 173, 1) - 0.5), -0.6, 0.9)
        radius = rng.uniform(26, 50) * k * along
        body = np.sqrt(clip01(1 - (dx / np.maximum(radius, 1)) ** 2)) * smooth(radius, 2 * k, 14 * k)
        thick = np.maximum(thick, (body * (0.45 + 0.4 * along)).astype(np.float32))
    for _ in range(11):  # slow sagging pools on the streams
        cx, cy = rng.uniform(0, n, 2)
        rx, ry = rng.uniform(24, 55) * k, rng.uniform(55, 130) * k
        dx = (x - cx - warp + n / 2) % n - n / 2
        dy = (y - cy + n / 2) % n - n / 2
        pear = rx * (1 + 0.35 * clip01(dy / ry + 0.3))
        thick = np.maximum(thick, np.sqrt(clip01(1 - (dx / pear) ** 2 - (dy / ry) ** 2)).astype(np.float32) * 0.9)
    thick = soften(thick, 7.0 * k)
    shadow = clip01(soften(shift(thick, 10 * k, 16 * k), 4 * k) - thick)
    rgb = mix(rgb, col((88, 28, 6)), clip01(shadow * 1.6) * 0.75)
    body = smooth(thick, 0.04, 0.3)
    honey = ramp(clip01(thick * 0.6 + flow * 0.25 + streak * 0.2),
                 [(0, (140, 52, 8)), (0.45, (206, 104, 14)), (0.8, (242, 158, 30)), (1, (255, 194, 68))])
    rgb = mix(rgb, honey, body * 0.92)
    rim = clip01(thick - shift(thick, -10 * k, -12 * k))
    glint = smooth(clip01(thick - shift(thick, 8 * k, 10 * k)), 0.16, 0.34) * smooth(noise(n, 16, 57), 0.35, 0.7)
    rgb = mix(rgb, col((255, 208, 88)), smooth(rim, 0.04, 0.4) * 0.65)  # light through the far side
    rgb = mix(rgb, col((255, 244, 196)), glint * 0.85)
    h = 0.2 + 0.15 * v + 0.6 * thick
    st = Stamps(n)
    for _ in range(150):
        cx, cy = rng.uniform(0, n, 2)
        r = (2 + 8 * rng.random() ** 3) * k
        st.poly(blob(cx, cy, r * 2, r * 2, 0, rng, 14, 0.05), (138, 56, 8))
        st.poly(blob(cx + r * 0.15, cy + r * 0.25, r * 1.4, r * 1.3, 0, rng, 12, 0.05), (232, 144, 34))
        st.poly(blob(cx - r * 0.3, cy - r * 0.35, r * 0.6, r * 0.5, 0, rng, 8, 0.05), (255, 232, 168))
    s_rgb, _, s_a = st.get()
    rgb = mix(rgb, s_rgb / np.maximum(s_a, 0.05)[..., None], s_a * 0.7)
    return rgb, h, {}, {}


def moss_stone(n):
    """The painted boulders of surface_stone_wall with thick moss cushions draped on them."""
    rng = np.random.default_rng(61)
    rgb = painting("surface_stone_wall", n)
    lum = soften(rgb @ LUMA, 3)
    stone = soften(smooth(lum, np.percentile(lum, 17), np.percentile(lum, 34)), 3)
    dome = soften(stone, 9) * 0.45 + soften(stone, 30) * 0.55
    detail = (lum - soften(lum, 14)) / 255.0
    h = 0.12 + 0.68 * dome * (0.55 + 0.45 * stone) + 0.22 * detail
    # stronger painted volume: warm light on top, cool shade under every stone
    lit = clip01(dome - shift(dome, 8, 16))
    under = clip01(dome - shift(dome, -6, -16))
    rgb = rgb * (1.04 + 0.12 * (noise(n, 5, 63) - 0.5))[..., None]
    rgb = mix(rgb, col((214, 200, 168)), clip01(lit * 1.5) * 0.5 * stone)
    rgb = mix(rgb, col((48, 40, 66)), clip01(under * 1.6) * 0.55)
    # moss drapes over the upper side of the stones in broad patches, and fills their joints
    patch = noise(n, 6, 64)
    ragged = (noise(n, 34, 65) - 0.5) * 34
    top = stone * (1 - shift(stone, 0, 46))
    top = np.maximum(top, stone * (1 - shift(stone, 0, 78)) * smooth(patch, 0.55, 0.75))
    cap = (soften(top, 4) + ragged / 70 > 0.42) & (patch + (noise(n, 26, 66) - 0.5) * 0.3 > 0.40)
    cap |= (stone < 0.35) & (noise(n, 9, 67) > 0.60)
    cover = soften(cap.astype(np.float32), 2.5)
    shadow = clip01(soften(shift(cover, 5, 18), 4) - cover)
    rgb = mix(rgb, col((30, 26, 28)), clip01(shadow * 1.5) * 0.7)
    puff = soften(cap.astype(np.float32), 13)
    light = clip01((puff - shift(puff, 7, 15)) * 2.2)
    dark = clip01((puff - shift(puff, -5, -14)) * 2.2)
    green = ramp(noise(n, 13, 68), [(0, (50, 68, 30)), (0.5, (82, 98, 34)), (1, (116, 122, 40))])
    green = mix(green, col((172, 166, 58)), light * 0.85)
    green = mix(green, col((30, 44, 30)), dark * 0.8)
    rgb = mix(rgb, green, cover)
    h = h + 0.16 * puff
    rgb, h = tufts(n, cap & (light < 0.25) & (dark < 0.3), 69, 3200, 5.5,
                   [(78, 96, 32), (98, 112, 34), (62, 80, 32)], rgb, h, 0.06)
    rgb, h = tufts(n, cap & (light > 0.3), 70, 1500, 5.0,
                   [(148, 148, 46), (172, 162, 56), (122, 134, 40)], rgb, h, 0.06)
    return rgb, h, {}, {}


def herb_bundle(n):
    rng = np.random.default_rng(71)
    st = Stamps(n)
    tag = Stamps(n)  # where the flower heads are, for the variants
    k = n / 1024

    def leaf(x, y, angle, length, shade, height):
        c = col((104, 118, 62)) * shade + col((rng.uniform(-8, 18), rng.uniform(-6, 10), 0))
        d = np.array([np.cos(angle), np.sin(angle)])
        cx, cy = np.array([x, y]) + d * length / 2
        wide = length * rng.uniform(0.24, 0.34)
        outline = blob(cx, cy, length, wide, angle, rng, 14, 0.08, 0.45)
        st.poly(blob(cx, cy, length * 1.08, wide * 1.22, angle, rng, 14, 0.05, 0.45), (40, 30, 20), height - 30)
        st.poly(outline, c, height)
        half = np.r_[outline[:8], [[cx - d[0] * length / 2, cy - d[1] * length / 2]]]
        st.poly(half, c * 1.2 + 6, height + 12)
        st.line([(x, y), (cx + d[0] * length * 0.32, cy + d[1] * length * 0.32)], c * 0.62, 1.6 * k)
        tag.poly(outline, (0, 0, 0))

    def sprig(x, y, angle, length, shade, height):
        bend = rng.uniform(-22, 22) * k
        d = np.array([np.cos(angle), np.sin(angle)])
        side = np.array([-d[1], d[0]])
        pts = [np.array([x, y]) + d * length * t + side * bend * np.sin(t * np.pi) for t in np.linspace(0, 1, 8)]
        st.line(pts, (44, 28, 18), 5 * k, height)
        st.line(pts, col((132, 100, 56)) * shade, 3 * k, height + 8)
        for p in pts[2:]:
            for s in (-1, 1):
                leaf(p[0], p[1], angle + s * rng.uniform(0.25, 0.8), rng.uniform(40, 74) * k,
                     shade * rng.uniform(0.85, 1.15), height + int(rng.integers(20)))
        tip = pts[-1]
        if rng.random() < 0.45:
            for j in range(12):
                p = tip + d * j * 4.2 * k + side * rng.uniform(-8, 8) * k
                bud = blob(p[0], p[1], 16 * k, 11 * k, angle + rng.uniform(-0.5, 0.5), rng, 8, 0.2)
                st.poly(bud + (1.5 * k, 2.5 * k), (48, 36, 30), height + 20)
                st.poly(bud, col((150, 156, 108)) * shade * rng.uniform(0.85, 1.2), height + 40)
                tag.poly(bud, (255, 255, 255))

    def bunch(x, y, shade, height, scale):
        """Sprigs fanning down from one twine knot, short cut stems sticking out above it."""
        hue = rng.uniform(0.9, 1.1)
        for _ in range(int(rng.integers(5, 8))):
            a = -np.pi / 2 + rng.uniform(-0.45, 0.45)
            end = (x + np.cos(a) * 52 * k * scale, y + np.sin(a) * 52 * k * scale)
            st.line([(x, y), end], (46, 28, 18), 7 * k, height)
            st.line([(x, y), end], col((146, 112, 62)) * shade, 4 * k, height + 8)
        for a in rng.permutation(np.linspace(-0.55, 0.55, 9)):
            sprig(x + a * 16 * k, y, np.pi / 2 + a + rng.uniform(-0.1, 0.1),
                  rng.uniform(150, 250) * k * scale * (1 - 0.25 * abs(a)), shade * hue, height)
        for j in range(4):
            yy = y + (j - 1) * 6 * k
            turn = [(x - 17 * k, yy - 2 * k), (x + 17 * k, yy + 3 * k)]
            st.line(turn, (60, 38, 22), 7 * k, height + 45)
            st.line(turn, col((184, 142, 82)) * shade, 4 * k, height + 52)
        tag.poly(blob(x, y + 6 * k, 44 * k, 34 * k, 0, rng), (0, 0, 0))

    def spread(count):
        """Irregular but even positions on the torus (best candidate), so no rows or columns."""
        pts = [rng.uniform(0, n, 2)]
        while len(pts) < count:
            cand = rng.uniform(0, n, (40, 2))
            d = (cand[:, None, :] - np.array(pts)[None] + n / 2) % n - n / 2
            pts.append(cand[np.hypot(d[..., 0], d[..., 1] * 0.8).min(1).argmax()])
        return sorted(pts, key=lambda p: -p[1])  # lower bunches first, upper ones hang over them

    for shade, count, height in ((0.55, 14, 60), (0.80, 10, 115), (1.10, 7, 170)):
        for x, y in spread(count):
            bunch(x, y, shade * rng.uniform(0.92, 1.08), height, rng.uniform(0.85, 1.2))
    rgb, h, a = st.get()
    flower = tag.get()[0][..., 0] / 255.0
    rgb = clip01(rgb / np.maximum(a, 0.05)[..., None] / 255) * 255
    rgb = rgb * (1 + 0.22 * brush("surface_hp_plaster", n))[..., None]
    rgb = bleed(rgb, a)
    h = np.where(a > 0.5, h, 0.15).astype(np.float32)
    lum = ((rgb @ LUMA) / 130.0)[..., None]
    lav = mix(saturation(rgb, 0.6) * 0.98, col((142, 112, 186)) * lum, flower)
    dry = toward(rgb, (146, 112, 58), 0.9)
    dry = mix(dry, col((196, 140, 62)) * lum, flower)
    return rgb, h, {"lavanda": lav, "secco": dry}, {"alpha": a * 255}


def bleed(rgb, a):
    """Fills transparent pixels with nearby colour so that mipmaps have no dark halo."""
    rgb, w = rgb.copy(), (a > 0.9).astype(np.float32)
    for sigma in (3, 10, 40):
        sw = soften(w, sigma)
        fill = np.stack([soften(rgb[..., i] * w, sigma) for i in range(3)], -1) / np.maximum(sw, 1e-4)[..., None]
        take = (w < 0.5) & (sw > 0.01)
        rgb[take], w[take] = fill[take], 1.0
    rgb[w < 0.5] = rgb[a > 0.9].mean(0)
    return rgb


def bark_shred(n):
    rng = np.random.default_rng(81)
    ground = ramp(noise(n, 8, 82), [(0, (42, 20, 18)), (0.6, (76, 36, 24)), (1, (104, 52, 28))])
    ground *= (1 + 0.3 * brush("terrain_needles", n))[..., None]
    st = Stamps(n)
    patch = noise(n, 5, 83)
    reds = [(140, 56, 30), (164, 70, 34), (112, 44, 28), (184, 90, 42), (96, 42, 34), (130, 66, 40)]
    count = 6200
    for i in range(count):
        x, y = rng.uniform(0, n, 2)
        level = 70 + int(150 * i / count)
        a = rng.uniform(0, np.pi)
        sawdust = rng.random() < 0.10 + 0.5 * max(0, patch[int(y), int(x)] - 0.65)
        if sawdust:
            length, wide = rng.uniform(14, 34), rng.uniform(8, 18)
            c = col([(212, 150, 82), (232, 176, 104), (188, 122, 66)][rng.integers(3)])
        else:
            length = 30 + 130 * rng.random() ** 2
            wide = length * rng.uniform(0.16, 0.36)
            c = col(reds[rng.integers(len(reds))]) * rng.uniform(0.85, 1.15) * (0.75 + 0.35 * i / count)
        outline = blob(x, y, length, wide, a, rng, 9, 0.32)
        st.poly(outline + (5, 8), (44, 18, 18), level - 45)
        st.poly(blob(x, y, length + 5, wide + 5, a, rng, 9, 0.2), (50, 22, 18), level - 30)
        st.poly(outline, c, level)
        d = np.array([np.cos(a), np.sin(a)])
        s = np.array([-d[1], d[0]])
        if s[1] > 0:
            s = -s
        p = np.array([x, y])
        st.line([p - d * length * 0.32 + s * wide * 0.22, p + d * length * 0.3 + s * wide * 0.2],
                c * 1.28 + 10, max(2, wide * 0.14), level + 18)
        for _ in range(0 if sawdust else 2):
            off = s * rng.uniform(-0.25, 0.1) * wide
            st.line([p - d * length * rng.uniform(0.1, 0.4) + off, p + d * length * rng.uniform(0.1, 0.4) + off],
                    c * 0.65, 2.2, level - 12)
    s_rgb, s_h, a = st.get()
    rgb = ground * (1 - a[..., None]) + clip01(s_rgb / np.maximum(a, 0.05)[..., None] / 255) * 255 * a[..., None]
    rgb *= (1 + 0.20 * (patch - 0.5) + 0.12 * brush("surface_bark_cedar", n))[..., None]
    h = np.where(a > 0.5, s_h, 0.2).astype(np.float32)
    return rgb, h, {}, {}


BUILDERS = {f.__name__: f for f in (cedar_shakes, kiln_clay, charcoal, resin, moss_stone, herb_bundle, bark_shred)}


# ---------------------------------------------------------------- export
def to_image(arr):
    return Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8))


def export(name, work, mm):
    n, _, strength, roughness = SPECS[name]
    rgb, h, variants, maps = BUILDERS[name](n)
    albedo_src = os.path.join(work, "%s_src.png" % name)
    height_src = os.path.join(work, "%s_height.png" % name)
    to_image(rgb).save(albedo_src)
    to_image(clip01(soften(h, 1.2)) * 255).convert("RGB").save(height_src)

    size = int(np.log2(n))
    g = Graph("surface_%s" % name)
    albedo = g.node("image", image=albedo_src)
    height = g.node("image", image=height_src)
    g.material(albedo, height, normal_strength=strength, roughness_value=roughness, depth_scale=0.3, size=size)
    ptex = os.path.join(work, "surface_%s.ptex" % name)
    g.save(ptex)
    normal = os.path.join(work, "surface_%s_normal.png" % name)
    if os.path.exists(normal):
        os.remove(normal)
    subprocess.run(["timeout", "500", "xvfb-run", "-a", os.path.join(mm, GODOT), "--path", "material-maker",
                    "--export-material", "-t", "Godot/Godot 4 Standard", "-o", work, "--size", str(n), ptex],
                   cwd=mm, check=False, capture_output=True)
    if not os.path.exists(normal):
        raise RuntimeError("Material Maker did not export %s" % normal)

    stem = os.path.join(OUT, "surface_%s" % name)
    Image.open(normal).convert("RGB").save(stem + "_normal.png", optimize=True)
    alpha = maps.pop("alpha", None)
    albedo_img = to_image(rgb)
    if alpha is not None:
        albedo_img.putalpha(to_image(alpha))
    albedo_img.save(stem + "_albedo.png", optimize=True)
    for variant, pixels in variants.items():
        img = to_image(pixels)
        if alpha is not None:  # cut-outs need the alpha channel: PNG, not JPG
            img.putalpha(to_image(alpha))
            img.save("%s_%s_albedo.png" % (stem, variant), optimize=True)
        else:
            img.save("%s_%s_albedo.jpg" % (stem, variant), quality=92, subsampling=0)
    for suffix, pixels in maps.items():  # emission
        to_image(pixels).save("%s_%s.png" % (stem, suffix), optimize=True)
    print("done", name, flush=True)


def contact_sheet(path):
    """2x2 tiled thumbnail of every albedo (cut-outs over a dark wall colour)."""
    files = []
    for name in SPECS:
        files += sorted(f for f in os.listdir(OUT) if f.startswith("surface_%s_" % name) and "albedo" in f)
    cell, cols = 512, 4
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cell + 8), rows * (cell + 30)), (24, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        img = Image.open(os.path.join(OUT, f)).convert("RGBA").resize((cell // 2, cell // 2), Image.LANCZOS)
        tile = Image.new("RGBA", (cell, cell), (70, 44, 34, 255))
        for dx in (0, cell // 2):
            for dy in (0, cell // 2):
                tile.alpha_composite(img, (dx, dy))
        x, y = (i % cols) * (cell + 8), (i // cols) * (cell + 30)
        sheet.paste(tile.convert("RGB"), (x, y))
        draw.text((x + 6, y + cell + 8), f, fill=(235, 220, 200))
    sheet.save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--work", default="/tmp/mm_cedar")
    parser.add_argument("--mm", default="/tmp/mmtool")
    parser.add_argument("--sheet")
    args = parser.parse_args()
    if not shutil.which("xvfb-run"):
        sys.exit("xvfb-run is needed")
    work = os.path.abspath(args.work)
    os.makedirs(work, exist_ok=True)
    for name in args.names or list(SPECS):
        export(name, work, os.path.abspath(args.mm))
    contact_sheet(args.sheet or os.path.join(work, "cedar_contact_sheet.png"))


if __name__ == "__main__":
    main()
