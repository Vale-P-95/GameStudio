"""The sounds of the sasabonsam's bough, made without any recording: the creak of wood that
opens, the snap, and the thud of the piece on the forest floor. Placeholders until recorded or
generated ones are chosen (design/mechanics/incontro-sasabonsam.md).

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


def fibre(rng, high):
    """One fibre that lets go: a click with a short woody ring."""
    click = band(noise(rng, 0.02), 900, high) * np.exp(-np.arange(int(RATE * 0.02)) / RATE / 0.0025)
    ring = wood(rng, 0.09, [(rng.uniform(380, 900), 0.5), (rng.uniform(1200, 2600), 0.3)], 0.05)
    ring[: click.size] += click * 2.2
    return ring


def creak(rng, seconds):
    """Stick and slip: fibres that let go faster and faster, through the body of the bough."""
    out = np.zeros(int(RATE * (seconds + 0.5)))
    at, gap = 0.0, 0.05
    while at < seconds:
        put(out, fibre(rng, 5200), at, rng.uniform(0.25, 1.0) * (0.4 + at / seconds))
        gap = max(gap * rng.uniform(0.86, 1.05), 0.006)
        at += gap * rng.uniform(0.7, 1.4)
    t = np.arange(out.size) / RATE
    groan = np.sin(2 * np.pi * np.cumsum(88 + 26 * np.sin(2 * np.pi * 1.7 * t) + 5 * band(noise(rng, t.size / RATE + 0.001)[: t.size], 2, 14)) / RATE)
    swell = np.clip(t / 0.12, 0, 1) * np.clip((seconds + 0.15 - t) / 0.3, 0, 1)
    return out + 0.5 * band(np.sign(groan) * np.abs(groan) ** 0.6, 90, 900) * swell


def snap(rng):
    out = np.zeros(int(RATE * 1.9))
    for at, loud in [(0.0, 0.5), (0.05, 0.8), (0.16, 1.6)]:
        crack = band(noise(rng, 0.25), 250, 7500) * np.exp(-np.arange(int(RATE * 0.25)) / RATE / 0.028)
        put(out, crack * 2.4, at, loud)
        put(out, wood(rng, 0.8, [(74, 1.0), (131, 0.8), (212, 0.6), (365, 0.45), (640, 0.3)], 0.22), at, loud * 1.1)
    for _ in range(46):
        at = 0.16 + rng.exponential(0.22)
        if at < 1.5:
            put(out, fibre(rng, 6500), at, 0.75 * np.exp(-at / 0.5) * rng.uniform(0.3, 1.0))
    return out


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
    for n, seconds in enumerate([0.55, 0.8, 0.68], 1):
        save(out / f"sfx_sasabonsam_bough_creak_{n:02d}.wav", creak(np.random.default_rng(40 + n), seconds), -9)
    save(out / "sfx_sasabonsam_bough_snap_01.wav", snap(np.random.default_rng(7)), -3)
    save(out / "sfx_sasabonsam_bough_thud_01.wav", thud(np.random.default_rng(11)), -5)


main()
