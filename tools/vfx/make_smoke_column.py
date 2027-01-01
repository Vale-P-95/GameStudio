"""Grows the two columns of SmokeColumn (src/vfx/smoke_column.gd) with a small fluid simulation.

Hot, sooty air is let go over a fire, or around the hood of a roof, and rises on its own: the
eddies that roll, stretch and tear it are those of the air, not painted ones. The smoke is then
looked at from the front and each moment is stored in three atlases:

  <name>_a.png  R = lit from the right, G = from above, B = from the front, A = opacity
  <name>_b.png  R = lit from the left, G = from below, B = from behind
  <name>_m.png  R, G = how far the smoke moves before the next moment, 0.5 = still

The last moments melt into the first ones, so the film has no end. Light values are linear.

  python3 tools/vfx/make_smoke_column.py fire         # the column between the flames and the roof
  python3 tools/vfx/make_smoke_column.py vent         # the plume over the hood
  python3 tools/vfx/make_smoke_column.py fire --half  # a quick look, eight times lighter

Needs numpy, scipy, numba and Pillow. Same seed, same smoke. About ten minutes each on four cores.
"""

import argparse
import math
import time
from pathlib import Path

import numpy as np
from numba import njit, prange
from PIL import Image
from scipy import fft

OUT = Path(__file__).resolve().parents[2] / "assets/art/textures/vfx"
CORES = 4
# wide and tall: the picture (m); box: the air around it that is worked out too (m); cells: across
# the box; draught: how fast that air climbs by itself (m/s), or the column would feed on its own smoke; cell: picture of a moment (px); grid: atlas;
# rate: moments a second; melt: moments in which the end melts into the beginning;
# heat: push of the hot air at the source (m/s2); thick: how much a metre of full smoke hides.
SHAPES = {
    "fire": dict(wide=2.0, box=2.8, tall=6.4, cells=112, draught=1.3, cell=(128, 408), grid=(12, 8), rate=16.0, melt=20,
                 heat=4.5, thick=3.2, source=0.26, ring=0.0, warm=3.5, steps=3),
    "vent": dict(wide=6.4, box=8.2, tall=12.0, cells=136, draught=0.6, cell=(160, 300), grid=(12, 8), rate=12.0, melt=24,
                 heat=2.0, thick=1.1, source=0.17, ring=0.98, warm=8.0, steps=2),
}


@njit(parallel=True, fastmath=True, cache=True)
def carry(out, field, w, d, u, dt):
    """Brings `field` along the wind (w up, d deep, u across; cells a second), by dt seconds."""
    nh, nd, nu = field.shape
    for i in prange(nh):
        for j in range(nd):
            for k in range(nu):
                a = min(max(i - dt * w[i, j, k], 0.0), nh - 1.001)
                b = min(max(j - dt * d[i, j, k], 0.0), nd - 1.001)
                c = min(max(k - dt * u[i, j, k], 0.0), nu - 1.001)
                ia, ib, ic = int(a), int(b), int(c)
                a -= ia
                b -= ib
                c -= ic
                low = (field[ia, ib, ic] * (1 - c) + field[ia, ib, ic + 1] * c) * (1 - b) + (
                    field[ia, ib + 1, ic] * (1 - c) + field[ia, ib + 1, ic + 1] * c) * b
                high = (field[ia + 1, ib, ic] * (1 - c) + field[ia + 1, ib, ic + 1] * c) * (1 - b) + (
                    field[ia + 1, ib + 1, ic] * (1 - c) + field[ia + 1, ib + 1, ic + 1] * c) * b
                out[i, j, k] = low * (1 - a) + high * a


@njit(parallel=True, fastmath=True, cache=True)
def mend(out, field, there, back, w, d, u, dt):
    """Second half of a MacCormack step: gives back the detail that `carry` has blurred."""
    nh, nd, nu = field.shape
    for i in prange(nh):
        for j in range(nd):
            for k in range(nu):
                ia = int(min(max(i - dt * w[i, j, k], 0.0), nh - 1.001))
                ib = int(min(max(j - dt * d[i, j, k], 0.0), nd - 1.001))
                ic = int(min(max(k - dt * u[i, j, k], 0.0), nu - 1.001))
                low = 1e9
                high = -1e9
                for x in range(2):
                    for y in range(2):
                        for z in range(2):
                            one = field[ia + x, ib + y, ic + z]
                            low = min(low, one)
                            high = max(high, one)
                value = there[i, j, k] + 0.5 * (field[i, j, k] - back[i, j, k])
                out[i, j, k] = min(max(value, low), high)


class Air:
    def __init__(self, shape: dict, half: bool):
        self.s = shape
        self.nu = shape["cells"] // (2 if half else 1)
        self.h = shape["box"] / self.nu
        # The cells across that end up in the picture.
        self.aside = round((shape["box"] - shape["wide"]) / 2 / self.h)
        self.rise = shape["draught"] / self.h
        # Under the box a little room for the source, over it some for what leaves.
        self.under = round(0.10 * self.nu)
        self.seen = round(shape["tall"] / self.h)
        self.nh = fft.next_fast_len(self.under + self.seen + round(0.35 * self.nu), real=True)
        size = (self.nh, self.nu, self.nu)
        self.w, self.d, self.u, self.hot, self.soot = (np.zeros(size, np.float32) for _ in range(5))
        self.t1, self.t2 = np.zeros(size, np.float32), np.zeros(size, np.float32)
        self.w += self.rise
        self.rng = np.random.default_rng(7)
        kh, kd = (np.fft.fftfreq(n).astype(np.float32) * 2 * np.pi for n in size[:2])
        ku = np.fft.rfftfreq(self.nu).astype(np.float32) * 2 * np.pi
        self.k = [kh[:, None, None], kd[None, :, None], ku[None, None, :]]
        square = sum(one**2 for one in self.k)
        square[square < 1e-9] = np.inf
        self.over = 1.0 / square
        axis = (np.arange(self.nu) + 0.5) * self.h - shape["box"] / 2
        self.y, self.x = np.meshgrid(axis, axis, indexing="ij")
        self.r = np.hypot(self.x, self.y)
        rise = np.arange(self.nh)
        edge = np.maximum(np.abs(self.x), np.abs(self.y)) / (shape["box"] / 2)
        calm = np.clip((edge - 0.86) / 0.14, 0, 1) ** 2
        ends = np.clip((rise - (self.nh - 0.22 * self.nu)) / (0.2 * self.nu), 0, 1) ** 2
        ends = np.maximum(ends, np.clip(1 - rise / (0.05 * self.nu), 0, 1))
        self.calm = np.maximum(calm[None], ends[:, None, None]).astype(np.float32)
        # Slow unrest of the air the column meets, a few waves of it.
        self.waves = [(self.rng.normal(0, 1, 3), self.rng.uniform(0, 6.28), self.rng.uniform(0.5, 1.6)) for _ in range(14)]
        self.time = 0.0
        self._source()

    def _source(self) -> None:
        """Where the smoke comes from: patches over the logs, or the gap under the hood."""
        s = self.s
        self.patches = []
        for i in range(9):
            angle = i * 2.399 + self.rng.uniform(-0.4, 0.4)
            far = s["ring"] if s["ring"] else s["source"] * 1.1 * math.sqrt((i + 0.3) / 9)
            angle = i * 2 * math.pi / 9 + self.rng.uniform(-0.2, 0.2) if s["ring"] else angle
            self.patches.append((math.cos(angle) * far, math.sin(angle) * far, self.rng.uniform(0.7, 1.9),
                                 self.rng.uniform(0, 6.28), self.rng.uniform(0.5, 1.0)))

    def _let_go(self) -> None:
        s = self.s
        rows = np.s_[self.under - 3 : self.under + 2]
        smoke = np.zeros_like(self.r)
        heat = np.zeros_like(self.r)
        for x, y, beat, start, strong in self.patches:
            wide = s["source"] * (0.62 if not s["ring"] else 1.35)
            # A log smokes in breaths: two rhythms out of step.
            breath = 0.55 + 0.45 * math.sin(self.time * beat * 2.1 + start) * math.sin(self.time * beat * 0.83 + start * 2)
            sway = 0.25 * s["source"]
            dx = self.x - x - sway * math.sin(self.time * beat * 1.7 + start)
            dy = self.y - y - sway * math.cos(self.time * beat * 1.3 + start)
            spot = np.exp(-((dx**2 + dy**2) / (wide * wide)) ** 1.5)
            # Only part of the hot air carries soot: threads, with clean air in between.
            thread = np.exp(-((dx**2 + dy**2) / (wide * wide * 0.3)) ** 1.5)
            smoke += thread * strong * max(breath - 0.15, 0.0) * 1.3
            heat += spot * (0.55 + 0.45 * breath)
            # Flames lick about: each one throws its smoke to its own side.
            lick = spot * 0.9 * s["heat"] ** 0.5 / self.h
            self.u[rows] += (lick * 0.07 * math.sin(self.time * beat * 7.1 + start))[None].astype(np.float32)
            self.d[rows] += (lick * 0.07 * math.cos(self.time * beat * 6.3 + start * 3))[None].astype(np.float32)
        grain = self.rng.normal(1.0, 0.25, self.soot[rows].shape).astype(np.float32)
        heat = np.minimum(heat, 1.15)[None] * grain
        self.hot[rows] = np.maximum(self.hot[rows], heat)
        self.soot[rows] = np.maximum(self.soot[rows], np.minimum(smoke, 1.0)[None] * grain)

    def step(self, dt: float) -> None:
        s = self.s
        self._let_go()
        per = 1.0 / self.h
        self.w += dt * s["heat"] * per * self.hot
        self.w += self.rise - self.w.mean()
        # The unrest: soft pushes that change with height and time.
        rise = np.arange(self.nh) * self.h
        for way, start, speed in self.waves:
            push = np.sin(rise * abs(way[2]) * 2.2 / s["wide"] * 2 + start + self.time * speed * 1.7).astype(np.float32)
            push *= dt * per * 0.10 * s["heat"] ** 0.5
            self.d += (push * way[0])[:, None, None]
            self.u += (push * way[1])[:, None, None]
        flow = self.w.copy(), self.d.copy(), self.u.copy()
        for name in ("w", "d", "u", "hot", "soot"):
            field = getattr(self, name)
            carry(self.t1, field, *flow, dt)
            carry(self.t2, self.t1, *flow, -dt)
            fresh = np.empty_like(field)
            mend(fresh, field, self.t1, self.t2, *flow, dt)
            setattr(self, name, fresh)
        if s["ring"]:
            self._hood()
        keep = 1.0 - self.calm * min(1.0, dt * 14.0)
        for field in (self.w, self.d, self.u, self.hot, self.soot):
            field *= keep
        self.w += self.rise * (1.0 - keep)
        # Air mixes in and cools it; the soot itself does not vanish.
        self.hot *= math.exp(-dt / s["warm"])
        self._squeeze()
        self.time += dt

    def _hood(self) -> None:
        """The bronze cone over the hole: nothing crosses it."""
        for i in range(round(0.40 / self.h)):
            inside = self.r < 0.86 * (1 - i * self.h / 0.46)
            for field in (self.w, self.d, self.u, self.soot):
                field[self.under + i][inside] = 0.0

    def _squeeze(self) -> None:
        """Takes away what would pile up: air does not compress."""
        spectra = [fft.rfftn(one, workers=CORES) for one in (self.w, self.d, self.u)]
        piled = sum(k * one for k, one in zip(self.k, spectra)) * self.over
        for name, k, one in zip(("w", "d", "u"), self.k, spectra):
            setattr(self, name, fft.irfftn(one - k * piled, s=self.w.shape, workers=CORES).astype(np.float32))


def let_through(depth: np.ndarray) -> np.ndarray:
    """Light left after `depth` of smoke; the slow terms stand for light that bounced inside."""
    return 0.62 * np.exp(-depth) + 0.27 * np.exp(-0.32 * depth) + 0.11 * np.exp(-0.08 * depth)


def look(soot: np.ndarray, air: Air) -> tuple[np.ndarray, np.ndarray]:
    """What the eye sees of a moment: six lights and the opacity. Axes: up, deep, across."""
    matter = soot * air.s["thick"] * air.h
    lights = []
    for axis, sign in ((2, 1), (0, 1), (1, 1), (2, -1), (0, -1), (1, -1)):
        ahead = np.flip(matter, axis) if sign > 0 else matter
        crossed = np.cumsum(ahead, axis) - 0.5 * ahead
        lights.append(let_through(np.flip(crossed, axis) if sign > 0 else crossed))
    seen = np.flip(matter, 1)
    before = np.cumsum(seen, 1) - seen
    weight = np.exp(-before) * (1.0 - np.exp(-seen))
    cover = weight.sum(1)
    return np.stack([(weight * np.flip(one, 1)).sum(1) for one in lights], -1), cover


def resize(picture: np.ndarray, size: tuple[int, int], how=Image.Resampling.BICUBIC) -> np.ndarray:
    layers = picture if picture.ndim == 3 else picture[..., None]
    done = [np.asarray(Image.fromarray(layers[..., i].astype(np.float32)).resize(size, how)) for i in range(layers.shape[-1])]
    return np.stack(done, -1)


def fill(light: np.ndarray, cover: np.ndarray) -> np.ndarray:
    """Divides by the opacity, and puts the light of the neighbours under the empty pixels."""
    from scipy.ndimage import gaussian_filter

    total = np.zeros_like(light)
    known = np.zeros(cover.shape)
    for sigma in (0.0, 2.0, 6.0, 20.0):
        near = gaussian_filter(cover, sigma) if sigma else cover
        mild = gaussian_filter(light, (sigma, sigma, 0)) if sigma else light
        trust = np.clip(near * 30.0, 0, 1) * (1 - known)
        total += mild / (near[..., None] + 1e-6) * trust[..., None]
        known += trust
    return total + (light.sum((0, 1)) / (cover.sum() + 1e-6)) * (1 - known[..., None])


def main() -> None:
    words = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    words.add_argument("shape", choices=SHAPES)
    words.add_argument("--half", action="store_true")
    words.add_argument("--out", type=Path, default=OUT)
    asked = words.parse_args()
    shape = SHAPES[asked.shape]
    air = Air(shape, asked.half)
    columns, rows = shape["grid"]
    count, melt = columns * rows, shape["melt"]
    wide, tall = shape["cell"]
    steps = max(shape["steps"] - asked.half, 1)
    dt = 1.0 / shape["rate"] / steps
    rest = round(shape["tall"] / 1.1 * shape["rate"])
    began = time.time()
    top = air.under + air.seen
    kept: list[tuple[np.ndarray, ...]] = []
    for moment in range(-rest, count + melt):
        for _ in range(steps):
            air.step(dt)
        if moment < 0:
            continue
        spot = np.s_[air.under : top, :, air.aside : air.nu - air.aside]
        soot = np.clip(air.soot[spot], 0.0, None)
        light, cover = look(soot, air)
        mass = soot.sum(1)
        move = np.stack([(soot * one[spot]).sum(1) for one in (air.u, air.w)], -1)
        kept.append((light, cover, mass, move))
        if moment % 16 == 0:
            speed = (soot * air.w[spot]).sum((1, 2)) / (soot.sum((1, 2)) + 1e-6) * air.h
            print(f"{moment:4d} {time.time() - began:5.0f} s, rises at {speed[len(speed) // 4]:.2f}, {speed[len(speed) * 3 // 4]:.2f} m/s, opacity {cover.max():.2f}", flush=True)
    a = np.zeros((rows * tall, columns * wide, 4))
    b = np.zeros((rows * tall, columns * wide, 3))
    small = (wide // 4, tall // 4)
    m = np.full((rows * small[1], columns * small[0], 3), 0.5)
    m[..., 2] = 0.0
    reach = np.zeros(2)
    moves = []
    for i in range(count):
        light, cover, mass, move = kept[i]
        if i < melt:
            share = (i + 0.5) / melt
            share = share * share * (3 - 2 * share)
            light, cover, mass, move = (share * one + (1 - share) * end for one, end in zip(kept[i], kept[count + i]))
        light, cover = np.maximum(resize(light, (wide, tall)), 0), np.clip(resize(cover, (wide, tall))[..., 0], 0, 1)
        soft = Image.Resampling.BOX
        flow = np.maximum(resize(mass, small, soft), 1e-3)
        # Share of the picture crossed before the next moment.
        move = resize(move, small, soft) / flow / shape["rate"] / np.array([air.nu - 2 * air.aside, air.seen])
        row, column = divmod(i, columns)
        spot = np.s_[row * tall : (row + 1) * tall, column * wide : (column + 1) * wide]
        light = fill(light, cover)
        a[spot] = np.flip(np.dstack([light[..., :3], cover]), 0)
        b[spot] = np.flip(light[..., 3:], 0)
        moves.append(np.flip(move, 0))
    reach = np.percentile(np.abs(np.array(moves)), 99.8, axis=(0, 1, 2)) * 1.1
    for i, move in enumerate(moves):
        row, column = divmod(i, columns)
        m[row * small[1] : (row + 1) * small[1], column * small[0] : (column + 1) * small[0], :2] = 0.5 + 0.5 * np.clip(move / reach, -1, 1)
    asked.out.mkdir(parents=True, exist_ok=True)
    for end, sheet in (("a", a), ("b", b), ("m", m)):
        Image.fromarray(np.round(np.clip(sheet, 0, 1) * 255).astype(np.uint8)).save(asked.out / f"smoke_{asked.shape}_{end}.png", optimize=True)
    edge = a[..., 3].reshape(rows, tall, columns, wide)[:, :, :, [0, -1]].max()
    print(f"widest move between two moments (share of the picture): {reach[0]:.4f}, {reach[1]:.4f}")
    print(f"opacity: 99% {np.percentile(a[..., 3], 99):.2f}, on the sides {edge:.2f}; {time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
