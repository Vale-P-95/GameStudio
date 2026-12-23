"""The thud of the sasabonsam's bough on the forest floor, made without any recording. The creak
and the snap were placeholders too, until the generated ones were chosen on 23 December 2026
(design/mechanics/incontro-sasabonsam.md).

Run: python tools/audio/bough_crack.py <out dir>  (needs numpy). Mono, 44.1 kHz.
"""
import sys
import wave
from pathlib import Path

import numpy as np

RATE = 44100


def noise(rng, seconds):
    return rng.standard_normal(int(RATE * seconds))


def band(x, low, high):
    """Keeps the band between two frequencies, with soft edges."""
    spectrum = np.fft.rfft(x)
    f = np.fft.rfftfreq(x.size, 1 / RATE)
    gate = 1 / (1 + (low / np.maximum(f, 1)) ** 4) / (1 + (f / high) ** 4)
    return np.fft.irfft(spectrum * gate, x.size)


def wood(rng, seconds, modes, fall):
    """A struck limb: a few damped modes, the higher the shorter."""
    t = np.arange(int(RATE * seconds)) / RATE
    out = np.zeros_like(t)
    for f, loud in modes:
        f *= rng.uniform(0.96, 1.04)
        out += loud * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t * (f / 90) ** 0.6 / fall)
    return out * np.clip((seconds - t) / (0.4 * seconds), 0, 1)


def put(track, sound, at, loud=1.0):
    start = int(at * RATE)
    end = min(start + sound.size, track.size)
    track[start:end] += loud * sound[: end - start]


def thud(rng):
    out = np.zeros(int(RATE * 1.8))
    for at, loud in [(0.0, 1.0), (0.24, 0.45), (0.41, 0.2)]:
        t = np.arange(int(RATE * 0.7)) / RATE
        body = np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-t / 0.035)) / RATE) * np.exp(-t / 0.13)
        put(out, 1.7 * body, at, loud)
        put(out, wood(rng, 0.6, [(96, 0.7), (171, 0.5), (289, 0.35)], 0.16), at, loud)
        put(out, 1.1 * band(noise(rng, 0.7), 120, 2600) * np.exp(-t / 0.09), at, loud)
    litter = band(noise(rng, 1.8), 1500, 7000) * np.exp(-np.arange(out.size) / RATE / 0.35)
    return out + 0.16 * litter * np.clip(np.arange(out.size) / RATE / 0.03, 0, 1)


def save(path, x, peak_db):
    x = x * np.clip((x.size - np.arange(x.size)) / (0.15 * RATE), 0, 1)
    x = np.tanh(1.4 * x / np.abs(x).max())
    x *= 10 ** (peak_db / 20) / np.abs(x).max()
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def main():
    out = Path(sys.argv[1])
    save(out / "sfx_sasabonsam_bough_thud_01.wav", thud(np.random.default_rng(11)), -5)


main()
