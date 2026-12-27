#!/usr/bin/env python3
"""Rimpicciolisce le passeggiate registrate da `rebuild.tscn` e giudica le immagini ricomposte.

Uso:
  python tools/velatura/shrink.py <cartella>           ogni .raw diventa un .npz per weave.py
  python tools/velatura/shrink.py <cartella> --judge   errore e nitidezza di ogni modo contro `whole`
"""

import argparse
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

VECTOR2I = 6


def stored(file):
    """A value written by Godot's store_var: here only pairs of integers and lists of floats."""
    size = struct.unpack("<I", file.read(4))[0]
    data = file.read(size)
    kind = struct.unpack("<I", data[:4])[0] & 0xFFFF
    return np.frombuffer(data[4:], "<i4" if kind == VECTOR2I else "<f4")


def shrink(path):
    with path.open("rb") as file:
        (w, h), (wide, high), lens, place = (stored(file) for _ in range(4))
        laid = np.frombuffer(file.read(w * 5 * h * 16), "<f4").reshape(h, 5, w, 4)
        whole = np.frombuffer(file.read(wide * high * 4), "<f4")
    laid = laid.transpose(1, 0, 2, 3)
    color = np.clip(laid[:4, ..., :3], 0, 64)
    np.savez(
        path.with_suffix(".npz"),
        c=(color / (1 + color.max(-1, keepdims=True))).astype("f2"),
        d=laid[:4, ..., 3],
        m=laid[4, ..., :2].astype("f2"),
        ref=whole.reshape(high // 2, wide // 2, 4)[..., :3].astype("f2"),
        lens=lens,
        place=place,
    )
    path.unlink()


def slopes(picture):
    return sum(np.abs(np.diff(picture, axis=axis)).mean() for axis in (0, 1))


def judge(folder):
    found = defaultdict(list)
    for path in sorted(folder.glob("*_whole.png")):
        whole = Image.open(path).convert("RGB")
        half = (whole.width // 2, whole.height // 2)
        right = np.asarray(whole.resize(half, Image.Resampling.BOX), np.float32)
        stem = path.name.removesuffix("whole.png")
        for other in sorted(folder.glob(stem + "*.png")):
            if other != path:
                got = np.asarray(Image.open(other).convert("RGB"), np.float32)
                key = (stem.rsplit("_", 2)[0], other.name[len(stem) : -4])
                found[key].append((np.abs(got - right).mean(), slopes(got) / slopes(right)))
    for (walk, way), rows in found.items():
        error, sharp = np.mean(rows, 0)
        print(f"{walk} {way}: errore {error:.2f} su 255, nitidezza {sharp:.0%}")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("folder", type=Path)
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args()
    if args.judge:
        judge(args.folder)
        return
    for path in sorted(args.folder.glob("*.raw")):
        shrink(path)
        print(path.with_suffix(".npz"))


if __name__ == "__main__":
    main()
