"""Periodic fields that bark is made of: noise, cracked plates, overlapping strips.

Every field repeats on both sides of the tile. Lengths are in metres, so a recipe reads like a
description of a trunk ("plates 6 cm wide, furrows 3 cm deep") and never depends on the pixels.
"""

import math

import numba as nb
import numpy as np


class Tile:
    """The rectangle of bark being made: `wide` x `tall` metres on `w` x `h` pixels."""

    def __init__(self, wide, tall, w, h, seed):
        self.wide, self.tall, self.w, self.h = wide, tall, w, h
        self.rng = np.random.default_rng(seed)
        self.x = (np.arange(w, dtype=np.float32) + 0.5) * wide / w
        self.y = (np.arange(h, dtype=np.float32) + 0.5) * tall / h

    def noise(self, long_x, long_y, octaves=1, gain=0.5):
        """Smooth noise, -1..1, with blobs of about `long_x` x `long_y` metres."""
        out = np.zeros((self.h, self.w), np.float32)
        total, amount = 0.0, 1.0
        for _ in range(octaves):
            nx = max(1, round(self.wide / long_x))
            ny = max(1, round(self.tall / long_y))
            grid = self.rng.uniform(-1, 1, (ny, nx)).astype(np.float32)
            _add_noise(out, grid, np.float32(amount))
            total += amount
            amount *= gain
            long_x, long_y = long_x / 2, long_y / 2
        return out * (1.5 / total)

    def cells(self, wide, tall, jitter, warp_x, warp_y, tight=1.0):
        """Cracked plates of about `wide` x `tall` metres, in columns that break at random heights.

        `tight` above 1 closes the cracks that run across the trunk and leaves the long ones open.

        Returns: distance from the nearest crack (m), a random
        number of the plate, and the place inside the plate (-1..1 across and along).
        """
        nx = max(2, round(self.wide / wide))
        ny = max(2, round(self.tall / tall))
        seeds = np.zeros((ny, nx, 3), np.float32)
        start = (np.arange(nx) * 0.618 + self.rng.uniform(-0.15, 0.15, nx)) % 1.0
        for j in range(ny):
            for i in range(nx):
                seeds[j, i, 0] = (i + 0.5 + self.rng.uniform(-0.5, 0.5) * jitter) / nx * self.wide
                seeds[j, i, 1] = (j + start[i] + self.rng.uniform(-0.5, 0.5) * jitter) / ny * self.tall
                seeds[j, i, 2] = self.rng.random()
        stretch = np.float32((self.wide / nx) / (self.tall / ny))
        return _cells(seeds, self.x, self.y, warp_x, warp_y, np.float32(self.wide), np.float32(self.tall), stretch, np.float32(tight))


@nb.njit(parallel=True, fastmath=True, cache=True)
def _add_noise(out, grid, amount):
    ny, nx = grid.shape
    h, w = out.shape
    for j in nb.prange(h):
        fy = j / h * ny
        y0 = int(fy)
        ty = fy - y0
        ty = ty * ty * ty * (ty * (ty * 6 - 15) + 10)
        a, b = grid[y0 % ny], grid[(y0 + 1) % ny]
        for i in range(w):
            fx = i / w * nx
            x0 = int(fx)
            tx = fx - x0
            tx = tx * tx * tx * (tx * (tx * 6 - 15) + 10)
            x1 = (x0 + 1) % nx
            top = a[x0] + (a[x1] - a[x0]) * tx
            low = b[x0] + (b[x1] - b[x0]) * tx
            out[j, i] += amount * (top + (low - top) * ty)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _cells(seeds, xs, ys, warp_x, warp_y, wide, tall, stretch, tight):
    ny, nx, _ = seeds.shape
    h, w = len(ys), len(xs)
    edge = np.empty((h, w), np.float32)
    ident = np.empty((h, w), np.float32)
    across = np.empty((h, w), np.float32)
    along = np.empty((h, w), np.float32)
    cw, ch = wide / nx, tall / ny
    for j in nb.prange(h):
        px = np.empty(35, np.float32)
        py = np.empty(35, np.float32)
        for i in range(w):
            x = xs[i] + warp_x[j, i]
            y = ys[j] + warp_y[j, i]
            ci, cj = int(math.floor(x / cw)), int(math.floor(y / ch))
            best, at, k = 1e9, 0, 0
            best_id = 0.0
            for dj in range(-2, 3):
                for di in range(-3, 4):
                    ii, jj = ci + di, cj + dj
                    s = seeds[jj % ny, ii % nx]
                    sx = s[0] + math.floor(ii / nx) * wide - x
                    sy = (s[1] + math.floor(jj / ny) * tall - y) * stretch
                    px[k], py[k] = sx, sy
                    d = sx * sx + sy * sy
                    if d < best:
                        best, at, best_id = d, k, s[2]
                    k += 1
            # Distance from the line half way to each neighbour: cracks of even width.
            near = 1e9
            for n in range(35):
                if n == at:
                    continue
                dx, dy = px[n] - px[at], py[n] - py[at]
                long = math.sqrt(dx * dx + dy * dy) + 1e-9
                d = (0.5 * (px[n] + px[at]) * dx + 0.5 * (py[n] + py[at]) * dy) / long
                # Back from the stretched space to metres.
                nx_, ny_ = dx / long, dy / long
                d *= (1 + (tight - 1) * ny_ * ny_) / math.sqrt(nx_ * nx_ + ny_ * ny_ * stretch * stretch)
                if d < near:
                    near = d
            edge[j, i] = near
            ident[j, i] = best_id
            across[j, i] = -px[at] / (0.5 * cw)
            along[j, i] = -py[at] / (0.5 * cw)
    return edge, ident, across, along


@nb.njit(parallel=True, fastmath=True, cache=True)
def _lay(height, ident, edge, strips, wide, tall, warp, frayed):
    """Lays strips one over the other and keeps the highest: real overlaps, as on a roof."""
    h, w = height.shape
    dx, dy = wide / w, tall / h
    for j in nb.prange(h):
        y = (j + 0.5) * dy
        for n in range(strips.shape[0]):
            cx, cy, half, long, top, curl, phase, bend = strips[n, :8]
            v = y - cy
            v -= round(v / tall) * tall
            t = v / long  # -0.5 head, 0.5 foot: the picture is read from the top
            if abs(t) >= 0.5:
                continue
            # A strip is widest in the middle and ends in a tongue.
            ends = 1 - abs(2 * t)
            reach = half * min(1.0, 0.22 + 1.7 * ends ** 0.75)
            middle = cx + bend * math.sin(2.2 * t * math.pi + phase * 6.28)
            i0 = int(math.floor((middle - reach * 1.7 - 0.02) / dx))
            i1 = int(math.ceil((middle + reach * 1.7 + 0.02) / dx))
            for ii in range(i0, i1 + 1):
                i = ii % w
                x = (ii + 0.5) * dx - middle + warp[j, i]
                side = abs(x) / reach
                rim = (1 - side) * reach + frayed[j, i] * (0.35 + 0.65 * (1 - ends))
                rim = min(rim, ends * long * 0.5 * 0.35 + frayed[j, i])
                if rim <= 0:
                    continue
                shoulder = 1 - math.exp(-rim / (half * 0.20))
                # The foot of the strip lifts off the trunk and curls out.
                lift = curl * max(0.0, 2 * t - 0.45) ** 2
                z = top * shoulder * (0.80 + 0.20 * (1 - min(1.0, side * side))) + lift * shoulder
                if z > height[j, i]:
                    height[j, i] = z
                    ident[j, i] = strips[n, 8]
                    edge[j, i] = rim


def strips(tile, wide, long, deep, curl, cover, waviness, warp, frayed):
    """Long overlapping strips (cedar, cypress). Returns height (m), id and distance from the rim."""
    columns = max(3, round(tile.wide / wide))
    rows = max(2, round(tile.tall / long * cover))
    out = []
    for c in range(columns):
        for r in range(rows):
            rng = tile.rng
            out.append((
                (c + 0.5 + rng.normal(0, 0.16) + 0.5 * (r % 2)) / columns * tile.wide,
                (r + rng.uniform(0, 1) + (c % 3) / 3) / rows * tile.tall,
                wide * rng.uniform(0.38, 0.72), min(long * rng.uniform(0.6, 1.45), tile.tall * 0.98),
                deep * rng.uniform(0.45, 1.0), curl * rng.uniform(0.0, 1.0) ** 2, rng.random(),
                wide * waviness * rng.uniform(-1, 1), rng.random()))
    height = np.zeros((tile.h, tile.w), np.float32)
    ident = np.zeros_like(height)
    edge = np.zeros_like(height)
    _lay(height, ident, edge, np.array(out, np.float32), np.float32(tile.wide), np.float32(tile.tall), warp, frayed)
    return height, ident, edge


def smooth(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def blur(field, sigma):
    """Gaussian blur that wraps around; wide ones run on a reduced copy."""
    import cv2

    step = 1
    while sigma / step > 12:
        step *= 2
    if step > 1:
        small = cv2.resize(field, (field.shape[1] // step, field.shape[0] // step), interpolation=cv2.INTER_AREA)
        return cv2.resize(_wrap_up(blur(small, sigma / step)), None, fx=step, fy=step,
                          interpolation=cv2.INTER_LINEAR)[step:-step, step:-step]
    pad = int(sigma * 3) + 1
    big = np.pad(field, pad, mode="wrap")
    return cv2.GaussianBlur(big, (0, 0), sigma)[pad:-pad, pad:-pad]


def _wrap_up(field):
    return np.pad(field, 1, mode="wrap")
