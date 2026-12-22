"""Synthesises the strike of the small bronze bell on the Archive road (I-156).

Run: python tools/audio/road_bell.py <out.wav>  (needs numpy). Mono, 44.1 kHz, peak -8 dBFS.
A stone on bronze: a short dry knock, then the partials of a hand-cast bell, each slightly
split in two so the tail beats, the high ones dying first.
"""

import sys
import wave

import numpy as np

RATE, SECONDS, STRIKE = 44100, 3.6, 622.0
# Ratio to the strike note, loudness, seconds to fall by 60 dB.
PARTIALS = [
    (0.5, 0.42, 3.4),
    (1.0, 0.62, 2.8),
    (1.19, 0.5, 2.3),
    (1.51, 0.26, 1.7),
    (2.0, 0.8, 1.6),
    (2.53, 0.3, 1.0),
    (3.01, 0.34, 0.8),
    (4.17, 0.22, 0.5),
    (5.43, 0.16, 0.32),
    (6.79, 0.1, 0.2),
]

rng = np.random.default_rng(11)
t = np.arange(int(RATE * SECONDS)) / RATE
out = np.zeros_like(t)
for ratio, loud, fall in PARTIALS:
    split = 1 + rng.uniform(0.0008, 0.0022)
    phase = rng.uniform(0, np.pi)
    tone = np.sin(2 * np.pi * STRIKE * ratio * t + phase)
    tone += 0.7 * np.sin(2 * np.pi * STRIKE * ratio * split * t)
    out += loud * tone * 10 ** (-3 * t / fall)
out *= 1 - np.exp(-t / 0.0012)
# The stone itself: a grain of noise around 3 kHz.
noise = rng.standard_normal(t.size)
knock = np.convolve(noise, np.sin(2 * np.pi * 3000 * t[:64]) * np.hanning(64), "same")
out += knock / np.abs(knock).max() * 1.6 * np.exp(-t / 0.006)
tail = np.clip((SECONDS - t) / 0.4, 0, 1)
out *= tail
out *= 10 ** (-8 / 20) / np.abs(out).max()
with wave.open(sys.argv[1], "wb") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes((out * 32767).astype(np.int16).tobytes())
