"""Grounds sculpted as a height field in metres and painted from their own shape: trodden earth with clods,
crumbs and half-buried stones, wind-carved snow and trampled snow.

A drawing with blotches of colour and no shape under them stays a flat stain near the camera. Here every clod and
every stone is a small solid laid on the ground (convex, with broken faces), so height, normal, colour and the shade
in the joints all tell the same shape. Everything wraps at the borders. No credits, no Material Maker.

Usage: python3 tools/art/ground_sculpt.py <out dir of a land> <recipe> [<recipe> ...]
Writes <layer>_albedo_height.webp and <layer>_normal_rough.webp (OpenGL normal, 2048 px or the side of the other layers) as ground_from_plate.py,
and the metres of the layer in ground.json. RECIPES lists them. Needs numpy, scipy and Pillow.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

SIZE = 2048


def rgb(code):
    return np.array([int(code[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * (t[..., None] if np.ndim(t) == 2 and np.ndim(a + b) != 2 else t)


class Ground:
    """A square of ground that repeats: height (m), colour and roughness, plus the masks of what lies on it."""

    def __init__(self, metres, seed):
        self.metres = metres
        self.rng = np.random.default_rng(seed)
        self.h = np.zeros((SIZE, SIZE), np.float32)
        self.c = np.zeros((SIZE, SIZE, 3), np.float32)
        self.r = np.full((SIZE, SIZE), 0.92, np.float32)

    def noise(self, wide, tall=None, octaves=4, gain=0.5):
        """Wrapped noise 0..1 whose largest shapes are `wide` x `tall` metres."""
        tall = tall or wide
        total = np.zeros((SIZE, SIZE), np.float32)
        share, weight = 0.0, 1.0
        for o in range(octaves):
            nx = max(int(round(self.metres / wide * 2**o)), 1)
            ny = max(int(round(self.metres / tall * 2**o)), 1)
            if max(nx, ny) > SIZE // 2:
                break
            grid = self.rng.random((ny, nx), np.float32)
            y, x = np.arange(SIZE) * ny / SIZE, np.arange(SIZE) * nx / SIZE
            rows = nd.map_coordinates(grid, np.meshgrid(y, x, indexing="ij"), order=3, mode="grid-wrap")
            total += weight * rows.astype(np.float32)
            share += weight
            weight *= gain
        low, high = np.percentile(total, (1, 99))
        return np.clip((total - low) / (high - low), 0, 1)

    def warp(self, picture, dx, dy):
        """`picture` read from points shifted by dx, dy (m)."""
        y, x = np.mgrid[:SIZE, :SIZE].astype(np.float32)
        k = SIZE / self.metres
        return nd.map_coordinates(picture, [y + dy * k, x + dx * k], order=1, mode="grid-wrap")

    def slope(self):
        k = SIZE / self.metres / 2
        dx = (np.roll(self.h, -1, 1) - np.roll(self.h, 1, 1)) * k
        dy = (np.roll(self.h, -1, 0) - np.roll(self.h, 1, 0)) * k
        return dx, dy

    def hollow(self, metres):
        """How much deeper (m) a point lies than what is around it."""
        return nd.gaussian_filter(self.h, metres * SIZE / self.metres, mode="wrap") - self.h

    def scatter(self, count, size, colours, bury=0.35, tall=0.6, faces=7, where=None, round_=0.0, rough=0.85, vary=0.12):
        """Lays `count` convex solids of radius `size` (m, from-to: small ones are the most). `bury` is the share of
        each under the ground, `faces` how many broken sides, `round_` how worn (0-1), `where` a mask 0-1."""
        k = SIZE / self.metres
        rng = self.rng
        colours = [rgb(c) for c in colours]
        base = self.h.copy()
        for _ in range(count):
            cx, cy = rng.random(2) * SIZE
            if where is not None and rng.random() > where[int(cy), int(cx)]:
                continue
            radius = size[0] * (size[1] / size[0]) ** (rng.random() ** 1.7)
            reach = int(radius * k * 1.45) + 2
            ys, xs = np.arange(int(cy) - reach, int(cy) + reach + 1), np.arange(int(cx) - reach, int(cx) + reach + 1)
            x, y = np.meshgrid((xs - cx) / k / radius, (ys - cy) / k / radius)
            turn, flat = rng.random() * np.pi, 0.62 + 0.38 * rng.random()
            u = x * np.cos(turn) + y * np.sin(turn)
            v = (-x * np.sin(turn) + y * np.cos(turn)) / flat
            # Broken sides: planes that lean outward from a top which is not level either.
            top = tall * (0.75 + 0.5 * rng.random())
            lean = rng.normal(0, 0.16, 2)
            solid = top + lean[0] * u + lean[1] * v
            around = np.sort(rng.random(faces) + np.arange(faces)) * 2 * np.pi / faces
            for a in around:
                edge = 0.80 + 0.22 * rng.random()
                steep = 1.1 + 1.6 * rng.random()
                solid = np.minimum(solid, (edge - (u * np.cos(a) + v * np.sin(a))) * steep)
            if round_ > 0:
                dome = top * np.sqrt(np.clip(1 - (u * u + v * v) / 0.92, 0, 1)) - 0.02
                solid = solid * (1 - round_) + np.minimum(dome, solid + 0.25) * round_
            grid = np.ix_(ys % SIZE, xs % SIZE)
            rise = (solid - bury * top) * radius
            foot = base[int(cy) % SIZE, int(cx) % SIZE]
            new = foot + rise
            old = self.h[grid]
            on = step(0.0, 1.4 / k, new - old)
            if not on.any():
                continue
            tone = colours[rng.integers(len(colours))] * (1 + rng.normal(0, vary))
            # The top is dusty and light, the sides keep the colour of the matter.
            lit = 0.80 + 0.34 * np.clip(solid / top, 0, 1)
            self.h[grid] = np.maximum(old, new)
            self.c[grid] = mix(self.c[grid], tone[None, None] * lit[..., None], on)
            self.r[grid] = self.r[grid] + (rough - self.r[grid]) * on

    def strands(self, count, length, thick, colours, curl=0.6, where=None):
        """Straws, needles and rootlets: thin rods `length` and `thick` (m, from-to) that follow the ground."""
        k = SIZE / self.metres
        rng = self.rng
        colours = [rgb(c) for c in colours]
        for _ in range(count):
            at = rng.random(2) * SIZE
            if where is not None and rng.random() > where[int(at[1]), int(at[0])]:
                continue
            long_, wide = rng.uniform(*length) * k, max(rng.uniform(*thick) * k / 2, 0.8)
            angle, bend = rng.random() * 2 * np.pi, rng.normal(0, curl) / long_
            t = np.arange(0, long_, 0.5)
            a = angle + bend * t
            px, py = at[0] + np.cumsum(np.cos(a)) * 0.5, at[1] + np.cumsum(np.sin(a)) * 0.5
            x0, y0 = int(px.min() - wide - 2), int(py.min() - wide - 2)
            w, hgt = int(px.max() + wide + 3) - x0, int(py.max() + wide + 3) - y0
            line = np.ones((hgt, w), bool)
            line[(py - y0).astype(int), (px - x0).astype(int)] = False
            away = nd.distance_transform_edt(line) / wide
            on = np.clip((1.15 - away) * wide, 0, 1)
            grid = np.ix_((y0 + np.arange(hgt)) % SIZE, (x0 + np.arange(w)) % SIZE)
            tone = colours[rng.integers(len(colours))] * (1 + rng.normal(0, 0.12))
            round_ = np.sqrt(np.clip(1 - away**2, 0, 1))
            self.c[grid] = mix(self.c[grid], tone[None, None] * (0.62 + 0.45 * round_)[..., None], on)
            self.h[grid] += on * round_ * wide / k * 0.9

    def press(self, soles, deep, where_free=0.6):
        """Boot prints: a sole and a heel pressed in, with the matter pushed up around them."""
        k = SIZE / self.metres
        prints = np.zeros_like(self.h)
        taken = []
        for _ in range(soles * 6):
            if len(taken) >= soles:
                break
            at = self.rng.random(2) * SIZE
            if any(np.hypot(*((at - b + SIZE / 2) % SIZE - SIZE / 2)) < where_free * 0.34 * k for b in taken):
                continue
            taken.append(at)
            angle = self.rng.normal(0.4, 0.45) + (np.pi if self.rng.random() < 0.4 else 0)
            reach = int(0.19 * k)
            ys, xs = np.arange(int(at[1]) - reach, int(at[1]) + reach), np.arange(int(at[0]) - reach, int(at[0]) + reach)
            x, y = np.meshgrid((xs - at[0]) / k, (ys - at[1]) / k)
            u, v = x * np.cos(angle) + y * np.sin(angle), -x * np.sin(angle) + y * np.cos(angle)
            sole = np.hypot((u - 0.045) / 0.085, v / (0.046 - 0.06 * np.clip(-(u - 0.03), 0, 0.2)))
            heel = np.hypot((u + 0.095) / 0.036, v / 0.034)
            # The arch of the foot joins sole and heel, less deep.
            arch = np.hypot((u + 0.035) / 0.075, v / 0.028)
            inside = np.maximum(1 - step(0.80, 1.10, np.minimum(sole, heel)), 0.55 * (1 - step(0.7, 1.1, arch)))
            inside = inside * (1 - 0.22 * (np.sin(u * 2 * np.pi / 0.021) > 0.35))
            weight = 0.55 + 0.45 * self.rng.random()
            grid = np.ix_(ys % SIZE, xs % SIZE)
            prints[grid] = np.maximum(prints[grid], inside * weight)
        # Snow and mud do not keep a clean outline: the rim crumbles, and the tread shows only here and there.
        prints = self.warp(prints, (self.noise(0.05) - 0.5) * 0.035, (self.noise(0.05) - 0.5) * 0.035)
        prints = nd.gaussian_filter(prints, 0.0035 * k, mode="wrap") * (0.72 + 0.28 * self.noise(0.03))
        ridge = nd.gaussian_filter(prints, 0.012 * k, mode="wrap") * (1 - prints)
        self.h += deep * (0.55 * ridge - prints)
        return prints

    def shade_joints(self, scales, strength, colour):
        """Darkens towards `colour` where the ground is deeper than around: `scales` in metres."""
        dark = np.zeros_like(self.h)
        for metres in scales:
            dark = np.maximum(dark, np.clip(self.hollow(metres) / (metres * 0.42), 0, 1))
        self.c = mix(self.c, self.c * colour, dark * strength)
        return dark

    def save(self, out, name, normal=1.0, depth=None):
        dx, dy = self.slope()
        n = np.stack([-dx * normal, dy * normal, np.ones_like(dx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        low, high = np.percentile(self.h, (0.5, 99.5)) if depth is None else depth
        height = np.clip((self.h - low) / (high - low), 0, 1)
        colour = np.clip(self.c, 0, 1)
        pack = lambda a, b: (np.dstack([a, b]) * 255).round().clip(0, 255).astype(np.uint8)  # noqa: E731
        side = side_of_land(out, name)
        fit(pack(colour, height), side).save(out / f"{name}_albedo_height.webp", quality=94, exact=True)
        fit(pack(n * 0.5 + 0.5, self.r), side).save(out / f"{name}_normal_rough.webp", quality=96, exact=True)


def side_of_land(out, name):
    """Side of the other layers of the land: Terrain3D shows none of them when one differs."""
    for other in sorted(out.glob("*_albedo_height.webp")):
        if other.name != f"{name}_albedo_height.webp":
            return Image.open(other).width
    return SIZE


def fit(pixels, side):
    """The picture at `side` px, each channel on its own (the alpha is a height, not a mask)."""
    picture = Image.fromarray(pixels)
    if side == SIZE:
        return picture
    return Image.merge("RGBA", [band.resize((side, side), Image.Resampling.LANCZOS) for band in picture.split()])


def trodden_earth(metres, seed, palette, clods, stones, straws, damp, stone_count=150, straw_count=130):
    """Earth of a path: hard where feet go, broken in clods and crumbs beside it, stones coming through."""
    g = Ground(metres, seed)
    dark, mid, light = [rgb(c) for c in palette]
    broad = g.noise(metres / 3, octaves=3)
    swell = g.noise(0.42, octaves=4)
    lump = g.noise(0.13, octaves=3)
    fine = g.noise(0.03, octaves=4, gain=0.7)
    hard = step(0.42, 0.68, g.noise(metres / 4, octaves=3))  # 1 where the ground is beaten flat
    loose = 1 - hard
    g.h = 0.030 * broad + 0.026 * swell + 0.016 * lump * (0.35 + 0.65 * loose) + 0.0022 * fine
    tone = np.clip(0.30 + 0.35 * swell + 0.22 * lump + 0.25 * hard + 0.35 * (fine - 0.5), 0, 1)
    g.c = mix(mix(dark, mid, step(0.0, 0.55, tone)), np.broadcast_to(light, g.c.shape), step(0.5, 1.0, tone) * 0.8)
    # Cracks of drying, only where it is beaten: the meeting lines of cells.
    pts = g.rng.random((90, 2)) * SIZE
    near = np.full((SIZE, SIZE), 1e9, np.float32)
    second = near.copy()
    y, x = np.mgrid[:SIZE, :SIZE].astype(np.float32)
    wx, wy = (g.noise(0.2) - 0.5) * 90, (g.noise(0.2) - 0.5) * 90
    for p in pts:
        d = np.hypot((x + wx - p[0] + SIZE / 2) % SIZE - SIZE / 2, (y + wy - p[1] + SIZE / 2) % SIZE - SIZE / 2)
        second = np.minimum(second, np.maximum(near, d))
        near = np.minimum(near, d)
    crack = (1 - step(1.0, 5.5, second - near)) * hard * step(0.35, 0.6, g.noise(0.5))
    g.h -= 0.007 * crack
    g.c = mix(g.c, g.c * 0.55, crack)
    spread = 0.10 + 0.90 * loose
    big = int(clods * (metres / 3) ** 2)
    # Clods are the matter of the path: close to its colour and half sunk, or they read as pebbles.
    g.scatter(big, (0.014, 0.060), palette[:2] + palette[1:2] * 2, 0.50, 0.60, 7, spread, 0.35, 0.95)
    g.scatter(big * 9, (0.004, 0.015), palette, 0.30, 0.75, 6, 0.18 + 0.82 * loose, 0.4, 0.95)
    g.scatter(int(stone_count * (metres / 3) ** 2), (0.010, 0.056), stones, 0.38, 0.55, 8, None, 0.25, 0.75)
    g.scatter(int(stone_count * 5 * (metres / 3) ** 2), (0.003, 0.010), stones, 0.3, 0.7, 6, None, 0.3, 0.75)
    if straws:
        g.strands(int(straw_count * (metres / 3) ** 2), (0.03, 0.16), (0.0022, 0.0045), straws)
    g.shade_joints((0.006, 0.02, 0.06), 0.80, rgb("#5A4A48"))
    wet = damp * step(0.10, 0.45, np.clip(g.hollow(0.16) / 0.02, 0, 1)) * loose
    g.c = mix(g.c, g.c * 0.72, wet)
    g.r -= 0.35 * wet
    return g


def carved_snow(metres, seed):
    """Snow cut by the wind: shelves with a crisp lip on the side the wind comes from, crust, loose crumbs."""
    g = Ground(metres, seed)
    bend_x, bend_y = (g.noise(1.2, 0.8) - 0.5) * 0.45, (g.noise(1.0, 0.7) - 0.5) * 0.30
    g.h = 0.050 * g.noise(1.7, 1.0, octaves=2)
    edge = np.zeros_like(g.h)
    for wide, tall, thick, count in ((1.6, 0.50, 0.026, 3), (0.75, 0.22, 0.010, 2), (0.34, 0.085, 0.003, 1)):
        field = g.warp(g.noise(wide, tall, octaves=3, gain=0.42), bend_x, bend_y)
        for level in range(count):
            cut = 0.42 + 0.17 * level
            # A shelf rises at once at its lip and dies away gently behind it.
            shelf = step(cut, cut + 0.045, field) * (1 - 0.72 * step(cut + 0.02, cut + 0.34, field))
            g.h += thick * shelf
            edge = np.maximum(edge, np.exp(-(((field - cut - 0.02) / 0.02) ** 2)) * min(thick / 0.012, 1))
    comb = g.warp(g.noise(0.42, 0.022, octaves=2), bend_x, bend_y)
    grain = g.noise(0.012, octaves=2, gain=0.8)
    g.h += 0.0024 * comb + 0.0011 * grain
    deep, mid, light = rgb("#A9C3E6"), rgb("#D9E6F3"), rgb("#F8F6F1")
    up = np.clip(0.5 - g.hollow(0.16) / 0.030, 0, 1)
    tone = np.clip(0.18 + 0.72 * up + 0.12 * (comb - 0.5) + 0.12 * (grain - 0.5), 0, 1)
    g.c = mix(mix(deep, mid, step(0.05, 0.45, tone)), np.broadcast_to(light, g.c.shape), step(0.40, 0.85, tone))
    g.c = mix(g.c, np.broadcast_to(light, g.c.shape), edge * 0.5)
    crumbs = np.clip(nd.gaussian_filter(edge, 9, mode="wrap") * 1.6, 0, 1)
    g.scatter(int(260 * metres**2), (0.004, 0.022), ["#F4F5F4", "#E4EDF6", "#FBF8F2"], 0.35, 0.7, 6, 0.04 + 0.7 * crumbs, 0.3, 0.8, 0.03)
    g.shade_joints((0.006, 0.02, 0.07), 0.62, rgb("#8FACE0"))
    g.r = np.clip(0.80 - 0.12 * edge + 0.10 * grain, 0, 1)
    return g


def trampled_snow(metres, seed):
    """Snow of a camp and of a trail: boot prints one over the other, the crust broken in lumps between them."""
    g = Ground(metres, seed)
    swell, lump = g.noise(0.6, octaves=3), g.noise(0.10, octaves=3)
    grain = g.noise(0.012, octaves=2, gain=0.8)
    g.h = 0.026 * swell + 0.010 * lump + 0.0012 * grain
    old = g.press(int(12 * metres**2), 0.012, 0.22)
    fresh = g.press(int(4.5 * metres**2), 0.022, 0.6)
    deep, mid, light = rgb("#9DB6DA"), rgb("#CFDDEE"), rgb("#EFF1F2")
    up = np.clip(0.55 - g.hollow(0.05) / 0.020, 0, 1)
    tone = np.clip(0.12 + 0.75 * up + 0.12 * (lump - 0.5) + 0.12 * (grain - 0.5), 0, 1)
    g.c = mix(mix(deep, mid, step(0.05, 0.5, tone)), np.broadcast_to(light, g.c.shape), step(0.45, 0.9, tone))
    pressed = np.maximum(old * 0.5, fresh)
    rim = np.clip(nd.gaussian_filter(pressed, 14, mode="wrap") * 2 - pressed * 2, 0, 1)
    g.scatter(int(420 * metres**2), (0.004, 0.026), ["#EDF1F4", "#DCE7F2", "#F5F3EE"], 0.35, 0.65, 7, 0.10 + 0.8 * rim, 0.35, 0.8, 0.03)
    g.shade_joints((0.006, 0.02, 0.06), 0.60, rgb("#8AA6DA"))
    g.r = np.clip(0.78 - 0.18 * fresh + 0.08 * grain, 0, 1)
    return g


## Layer name, metres of one repeat, and how it is made.
RECIPES = {
    "stillmere": {
        "layer": "wetmud",
        "tile_m": 3.0,
        "make": lambda: trodden_earth(
            3.0, 11, ["#4A3826", "#75593B", "#A08258"], 900, ["#7E7A70", "#9A9284", "#69675F", "#8A7C68"],
            ["#B79C62", "#8F7646", "#CDB67C"], 0.8,
        ),
    },
    "hollow_plains": {
        "layer": "dirt",
        "tile_m": 3.6,
        "make": lambda: trodden_earth(
            3.6, 23, ["#9C6438", "#D69C60", "#F6CC8E"], 620, ["#C9B596", "#A9764C", "#DCCBAE", "#94826E"],
            ["#E6C877", "#C79B4C", "#F2DEA0"], 0.0, 170, 190,
        ),
    },
    "floe_snow": {"layer": "snow", "tile_m": 5.0, "make": lambda: carved_snow(5.0, 5)},
    "floe_trod": {"layer": "trodsnow", "tile_m": 3.6, "make": lambda: trampled_snow(3.6, 8)},
}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    listed = out / "ground.json"
    metres = json.loads(listed.read_text()) if listed.exists() else {}
    for name in sys.argv[2:]:
        recipe = RECIPES[name]
        recipe["make"]().save(out, recipe["layer"])
        metres[recipe["layer"]] = recipe["tile_m"]
    listed.write_text(json.dumps(metres, indent=2) + "\n")


if __name__ == "__main__":
    main()
