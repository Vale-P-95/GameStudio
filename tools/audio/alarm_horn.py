"""Synthesises the alarm horn of the lookout over The Narrows harbour: one long blast of an ox horn.

Run: python tools/audio/alarm_horn.py <out.wav>  (needs numpy). Mono, 48 kHz, peak -6 dBFS.
The lips buzz late and slide up to the note, the tone gets brassier as the breath grows, a little air
leaks at the mouthpiece, the pitch sags at the end. Then the cliffs of the harbour answer, duller and
duller. Its use in the game: heard over the whole harbour, so the body sits between 170 and 1500 Hz.
"""

import sys
import wave

import numpy as np

RATE, BLAST, SECONDS, NOTE = 48000, 2.9, 6.2, 174.6
# Seconds late, loudness, and cutoff (Hz) of each answer of the cliffs.
ECHOES = [(0.31, 0.30, 1500.0), (0.58, 0.20, 1000.0), (1.04, 0.13, 700.0), (1.63, 0.07, 480.0)]
# Where the horn rings: hertz, width, gain.
RINGS = [(390.0, 190.0, 1.0), (780.0, 260.0, 0.75), (1450.0, 420.0, 0.35)]

rng = np.random.default_rng(23)
t = np.arange(int(RATE * SECONDS)) / RATE


def smooth(x, a, b):
    k = np.clip((x - a) / (b - a), 0.0, 1.0)
    return k * k * (3.0 - 2.0 * k)


def slow_noise(hertz):
    knots = rng.standard_normal(int(SECONDS * hertz) + 3)
    return np.interp(t * hertz, np.arange(len(knots)), knots)


def shape(x, gain):
    """Filters through a gain for each frequency."""
    n = len(x) * 2
    return np.fft.irfft(np.fft.rfft(x, n) * gain(np.fft.rfftfreq(n, 1.0 / RATE)), n)[: len(x)]


breath = smooth(t, 0.0, 0.16) * (0.72 + 0.28 * smooth(t, 0.2, 1.3)) * (1.0 - smooth(t, BLAST - 0.42, BLAST))
breath *= 1.0 + 0.035 * slow_noise(7.0)
cents = -190.0 * np.exp(-t / 0.075) - 150.0 * smooth(t, BLAST - 0.40, BLAST) + 5.0 * slow_noise(9.0) + 4.0 * np.sin(2 * np.pi * 4.6 * t) * smooth(t, 1.0, 1.8)
phase = 2 * np.pi * np.cumsum(NOTE * 2.0 ** (cents / 1200.0)) / RATE

tone = np.zeros_like(t)
for k in range(1, 26):  # the harder she blows, the more of the high partials come out
    tone += breath ** (1.0 + 0.16 * k) * k**-0.72 * np.sin(k * phase + rng.uniform(0, 0.5))
buzz = 1.0 + 0.22 * np.exp(-t / 0.12) * rng.standard_normal(len(t))
tone *= buzz
air = rng.standard_normal(len(t)) * breath * (0.035 + 0.10 * np.exp(-t / 0.07))
body = shape(
    tone + shape(air, lambda f: np.exp(-(((f - 1900.0) / 1500.0) ** 2))),
    lambda f: (0.10 + sum(g * np.exp(-(((f - c) / w) ** 2)) for c, w, g in RINGS)) * smooth(f, 70.0, 150.0) / (1.0 + (f / 3200.0) ** 4),
)
out = body.copy()
for late, loud, cutoff in ECHOES:
    smear = np.zeros(int(0.16 * RATE))  # a cliff is no wall: its answer comes back in crumbs
    hits = rng.integers(0, len(smear), 60)
    smear[hits] = rng.standard_normal(60) * np.exp(-hits / len(smear) * 2.5)
    smear /= np.sqrt((smear**2).sum())
    n = len(body) * 2
    back = np.fft.irfft(np.fft.rfft(body, n) * np.fft.rfft(smear, n), n)[: len(body)]
    back = shape(back, lambda f: 1.0 / (1.0 + (f / cutoff) ** 2))
    d = int(late * RATE)
    out[d:] += loud * back[:-d]
out *= 1.0 - smooth(t, SECONDS - 0.8, SECONDS)
out *= 10 ** (-6 / 20) / np.abs(out).max()
with wave.open(sys.argv[1], "wb") as f:
    f.setnchannels(1), f.setsampwidth(2), f.setframerate(RATE)
    f.writeframes((out * 32767).astype("<i2").tobytes())
