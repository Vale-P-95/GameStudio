#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Disk side: size of the blocks raw, with zstd and with rate-distortion optimisation (RDO).

disk.py <img> <work> <bc7enc>   ->  <work>/disk.json, <work>/disk/*.zst for godot_decode.gd
Uses the central 2048x2048 texels of a few full maps, so that zstd sees real neighbours.
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import zstandard
from PIL import Image

import bench

SIDE = 2048
MAPS = ["T_Cedar_Mature_BC", "T_LandingStiltHouse_BC", "scrivenhold_limestone_albedo",
        "T_Cedar_Mature_N", "T_LandingStiltHouse_N", "T_WpnCrossbow_N",
        "T_Cedar_Mature_AO-T_Cedar_Mature_R", "T_WpnCrossbow_AO-T_WpnCrossbow_R"]
FORMATS = {"colour": {"bc7": "-u6", "bc1": "-1"}, "normal": {"bc5": "-5"}, "packed": {"bc7": "-u6", "bc1": "-1"}}
LAMBDAS = [0, 0.5, 1, 2, 4]


def error(ref: np.ndarray, got: np.ndarray, role: str) -> dict:
    if role == "colour":
        a, b = bench.to_linear(ref), bench.to_linear(got)
        return {"psnr": float(-10 * np.log10(((a - b) ** 2).mean()))}
    if role == "normal":
        dot = np.clip((bench.vectors(ref) * bench.vectors(got)).sum(-1), -1, 1)
        deg = np.degrees(np.arccos(dot))
        return {"deg": float(deg.mean()), "deg_p99": float(np.percentile(deg, 99))}
    return {"rough": float(np.sqrt(((ref[..., 1].astype(float) - got[..., 1]) ** 2).mean()) / 255)}


def one(job: tuple) -> dict:
    tool, png, work, key, role, label, options, lam = job
    out = f"{work}/disk/{key}_{label}_{lam}.bin"
    extra = f" -z{lam} -zc1024 -zt" if lam else ""
    bench.encode_one((tool, png, out, options + extra))
    with open(out, "rb") as handle:
        data = handle.read()
    ref = np.asarray(Image.open(png))
    row = {"key": key, "role": role, "format": label, "lambda": lam, "raw": len(data)}
    row |= error(ref, bench.decode(data, label, SIDE), role)
    for level in (3, 19):
        pack = zstandard.ZstdCompressor(level=level, write_content_size=True).compress(data)
        row[f"zstd{level}"] = len(pack)
    with open(out[:-4] + ".zst", "wb") as handle:
        handle.write(pack)
    best = 1e9
    for _ in range(7):
        start = time.perf_counter()
        zstandard.ZstdDecompressor().decompress(pack)
        best = min(best, time.perf_counter() - start)
    row["decode_mb_s"] = len(data) / 1e6 / best
    return row


def main(img: str, work: str, tool: str) -> None:
    os.makedirs(f"{work}/disk", exist_ok=True)
    with open(f"{img}/manifest.json") as handle:
        entries = {}
        for m in json.load(handle):
            entries.setdefault(m["name"], m)
    jobs = []
    for name in MAPS:
        m = entries[name]
        key, role = m["file"].split(".")[0], bench.role_of(m["role"])
        pic = Image.open(f"{img}/{m['file']}").convert("RGB")
        x, y = (pic.width - SIDE) // 2, (pic.height - SIDE) // 2
        png = f"{work}/disk/{key}.png"
        crop = pic.crop((x, y, x + SIDE, y + SIDE))
        crop.save(png)
        crop.save(f"{work}/disk/{key}.webp", lossless=True)
        for label, options in FORMATS[role].items():
            jobs += [(tool, png, work, key, role, label, options, lam) for lam in LAMBDAS]
    with ProcessPoolExecutor(bench.CORES) as pool:
        rows = list(pool.map(one, jobs))
    with open(f"{work}/disk.json", "w") as handle:
        json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
