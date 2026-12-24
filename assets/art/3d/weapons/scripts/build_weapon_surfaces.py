"""Paint the tileable surfaces shared by every modular weapon part (no AI, no credits).

Usage: python build_weapon_surfaces.py <out_dir>   (needs numpy and Pillow)

For each surface it writes two 4096 px WebP files that weapon_part.gdshader reads:
- srf_<name>_detail.webp: R tone (0.5 = the material's own colour), G roughness (0.5 = the
  material's own roughness), B height;
- srf_<name>_normal.webp: OpenGL normal map of the same height.
V runs along the weapon and U around it. One tile covers 20 to 90 cm of weapon, so a part has 60
to 140 px per centimetre, more than a 4K texture unwrapped on a whole weapon."""

import math
import os
import sys

import numpy as np
from PIL import Image

SIZE = 4096
# Features are sized in pixels, so a larger image holds more of them at the same density.
AREA = (SIZE // 2048) ** 2
SPAN = SIZE // 2048
FREQ_V = np.fft.fftfreq(SIZE)[:, None].astype(np.float32)
FREQ_U = np.fft.rfftfreq(SIZE)[None, :].astype(np.float32)


def noise(rng, size_u, size_v=None):
    """Tileable noise with features of size_u by size_v pixels, mean 0 and deviation 1."""
    size_v = size_u if size_v is None else size_v
    white = np.fft.rfft2(rng.standard_normal((SIZE, SIZE), dtype=np.float32))
    band = np.exp(-((FREQ_U * size_u) ** 2 + (FREQ_V * size_v) ** 2) * 8.0)
    out = np.fft.irfft2(white * band, s=(SIZE, SIZE)).astype(np.float32)
    out -= out.mean()
    return out / (out.std() + 1e-9)


def cells(rng, count):
    """Tileable Worley noise: distance to the nearest and the second nearest of count points."""
    count *= AREA
    side = SIZE // 4
    points = rng.random((count, 2)) * side
    v, u = np.mgrid[0:side, 0:side].astype(np.float32)
    first = np.full((side, side), 1e9, np.float32)
    second = first.copy()
    reach = int(3.2 * side / math.sqrt(count)) + 2
    span = np.arange(-reach, reach + 1)
    for pu, pv in points:
        iu, iv = int(pu), int(pv)
        uu, vv = (iu + span) % side, (iv + span) % side
        d = np.hypot((span + iu - pu)[None, :], (span + iv - pv)[:, None]).astype(np.float32)
        block = np.ix_(vv, uu)
        a, b = first[block], second[block]
        second[block] = np.where(d < a, a, np.minimum(b, d))
        first[block] = np.minimum(a, d)
    scale = math.sqrt(side * side / count)
    return _enlarge(first / scale), _enlarge(second / scale)


def _enlarge(small):
    """Four times larger, keeping the tile seamless."""
    pad = np.pad(small, 8, mode="wrap")
    big = Image.fromarray(pad).resize((pad.shape[1] * 4, pad.shape[0] * 4), Image.BICUBIC)
    return np.asarray(big, np.float32)[32:-32, 32:-32]


def strokes(rng, count, length, angle, spread, width=1.0):
    """Tileable straight scratches: count strokes about `angle` degrees from U."""
    out = np.zeros((SIZE, SIZE), np.float32)
    for _ in range(count * AREA):
        a = math.radians(angle + rng.normal(0.0, spread))
        n = int(length * rng.lognormal(0.0, 0.5))
        t = np.arange(n)
        bend = rng.normal(0.0, 0.0004) * (t - n / 2) ** 2 / max(n / 200, 1)
        u = rng.random() * SIZE + t * math.cos(a) - bend * math.sin(a)
        v = rng.random() * SIZE + t * math.sin(a) + bend * math.cos(a)
        depth = np.sin(np.pi * (t + 0.5) / n) ** 0.5 * rng.uniform(0.3, 1.0)
        for k in range(int(math.ceil(width))):
            iu = (u + k * math.sin(a)).astype(int) % SIZE
            iv = (v + k * math.cos(a)).astype(int) % SIZE
            np.maximum.at(out, (iv, iu), depth)
    return out


def ramp(x, low, high):
    x = np.clip((x - low) / (high - low), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


# Each surface returns tone and roughness (both around 0), height (0 to 1) and normal strength.
def steel(rng):
    grind = noise(rng, 90, 1.2) * 0.6 + noise(rng, 400, 3) * 0.4
    fine = strokes(rng, 900, 260, 8, 14)
    deep = strokes(rng, 70, 420, 25, 40, 2)
    stain = ramp(noise(rng, 90), 0.6, 2.2)
    pits = ramp(noise(rng, 5), 2.6, 3.4) * ramp(noise(rng, 160), 0.2, 1.5)
    tone = 0.06 * grind + 0.10 * noise(rng, 220) - 0.20 * stain + 0.22 * fine + 0.30 * deep
    rough = 0.05 * grind + 0.16 * stain + 0.18 * fine + 0.20 * deep + 0.3 * pits
    height = 0.6 + 0.03 * grind - 0.18 * fine - 0.40 * deep - 0.5 * pits
    return tone - 0.5 * pits, rough, height, 1.6


def iron(rng):
    near, _ = cells(rng, 130)
    small, _ = cells(rng, 700)
    blows = ramp(near, 0.05, 0.75)
    scale = ramp(noise(rng, 70) + 0.5 * noise(rng, 14), 0.7, 1.8)
    pits = ramp(noise(rng, 7), 2.0, 3.0)
    scratch = strokes(rng, 160, 180, 20, 60)
    height = 0.35 + 0.40 * blows + 0.10 * small + 0.03 * noise(rng, 6) - 0.10 * scale - 0.35 * pits
    tone = 0.22 * (blows - 0.5) + 0.07 * noise(rng, 30) - 0.22 * scale - 0.3 * pits + 0.25 * scratch
    rough = -0.10 * (blows - 0.5) + 0.20 * scale + 0.25 * pits + 0.05 * noise(rng, 20)
    return tone, rough, height - 0.15 * scratch, 5.0


def wood(rng):
    u = np.arange(SIZE, dtype=np.float32)[None, :] / SIZE
    warp = 0.9 * noise(rng, 260, 1500) + 0.25 * noise(rng, 70, 700)
    phase = 11.0 * SPAN * u + warp * 0.9
    ring = phase - np.floor(phase)
    late = ramp(ring, 0.35, 0.92) * (1.0 - ramp(ring, 0.92, 1.0))
    fibre = noise(rng, 2.0, 130) * 0.6 + noise(rng, 6, 260) * 0.4
    pores = ramp(noise(rng, 3.0, 70), 1.5, 2.6) * (0.4 + 0.6 * (1.0 - late))
    crack = ramp(noise(rng, 5, 520), 2.7, 3.3)
    dents = ramp(noise(rng, 40, 70), 1.8, 2.8)
    tone = 0.13 * fibre - 0.30 * late - 0.32 * pores - 0.55 * crack + 0.10 * noise(rng, 200, 500)
    rough = 0.10 * fibre + 0.10 * pores + 0.2 * crack - 0.12 * late
    height = 0.6 + 0.05 * fibre + 0.10 * late - 0.28 * pores - 0.55 * crack - 0.18 * dents
    return tone - 0.08 * dents, rough, height, 3.2


def leather(rng):
    near, far = cells(rng, 5200)
    grain = ramp(far - near, 0.02, 0.34)
    crease = 1.0 - ramp(np.abs(noise(rng, 110, 60)), 0.0, 0.10)
    crease *= ramp(noise(rng, 180), 0.2, 1.4)
    wear = ramp(noise(rng, 150) + 0.3 * noise(rng, 20), 0.5, 2.0)
    scuff = strokes(rng, 260, 90, 40, 70)
    tone = 0.10 * (grain - 0.6) + 0.10 * noise(rng, 90) + 0.20 * wear - 0.28 * crease
    rough = 0.12 * (0.6 - grain) - 0.16 * wear + 0.12 * crease + 0.15 * scuff
    height = 0.35 + 0.42 * grain * (1.0 - 0.45 * wear) - 0.40 * crease - 0.10 * scuff
    return tone + 0.22 * scuff, rough, height, 3.0


def fibre(rng):
    v, u = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) / SIZE
    slide = (14.0 * SPAN * u + 6.0 * SPAN * v) + 0.10 * noise(rng, 120)
    yarn = np.abs(np.sin(np.pi * slide))
    hair = strokes(rng, 2600, 110, 66, 12)
    threads = noise(rng, 2.5, 60)
    tone = 0.32 * (yarn - 0.6) + 0.10 * threads + 0.22 * hair + 0.08 * noise(rng, 200)
    height = 0.15 + 0.6 * yarn ** 0.6 + 0.05 * threads + 0.12 * hair
    return tone, 0.05 * threads, height, 5.0


def bone(rng):
    streak = noise(rng, 3, 180) * 0.6 + noise(rng, 9, 420) * 0.4
    pores = ramp(noise(rng, 3, 9), 2.1, 3.0)
    crack = ramp(noise(rng, 2.5, 420), 2.7, 3.3)
    stain = ramp(noise(rng, 130, 260), 0.3, 2.0)
    tone = 0.05 * streak - 0.35 * pores - 0.5 * crack - 0.16 * stain
    height = 0.6 + 0.04 * streak - 0.35 * pores - 0.5 * crack
    return tone, 0.10 * stain + 0.2 * pores, height, 2.4


def stone(rng):
    body = noise(rng, 60) * 0.5 + noise(rng, 18) * 0.3 + noise(rng, 5) * 0.2
    fleck = ramp(noise(rng, 6), 1.7, 2.4)
    dark = ramp(noise(rng, 7), 1.9, 2.6)
    vein = 1.0 - ramp(np.abs(noise(rng, 220) + 0.15 * noise(rng, 30)), 0.0, 0.05)
    tone = 0.14 * body + 0.30 * fleck - 0.32 * dark + 0.18 * vein
    return tone, 0.06 * body - 0.15 * fleck, 0.5 + 0.12 * body - 0.2 * dark, 4.0


SURFACES = [steel, iron, wood, leather, fibre, bone, stone]


def to_byte(x):
    return (np.clip(x, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)


def main(out):
    os.makedirs(out, exist_ok=True)
    for index, paint in enumerate(SURFACES):
        tone, rough, height, strength = paint(np.random.default_rng(700 + index))
        detail = np.stack([to_byte(0.5 + tone), to_byte(0.5 + rough), to_byte(height)], axis=2)
        slope_u = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
        slope_v = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
        length = np.sqrt(slope_u**2 + slope_v**2 + 1.0)
        normal = np.stack([-slope_u / length, slope_v / length, 1.0 / length], axis=2)
        base = os.path.join(out, "srf_%s_" % paint.__name__)
        # The image's first row is the top of the texture, so V grows downwards here.
        Image.fromarray(detail).save(base + "detail.webp", quality=93, method=4)
        Image.fromarray(to_byte(normal * 0.5 + 0.5)).save(base + "normal.webp", quality=95, method=4)
        print("SURFACE", paint.__name__, round(float(tone.mean()), 3), round(float(tone.std()), 3))


if __name__ == "__main__":
    main(sys.argv[-1])
