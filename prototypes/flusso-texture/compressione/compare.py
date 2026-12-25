#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""The picture to judge by eye: the worst 64x64 texels of each case, magnified 4 times without filter.

compare.py <work> <out.jpg>   columns: original, all BC7, our choice, a lighter option refused.
Blocks come from Godot's encoders. Normals are shown as light on a flat wall.
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import bench

SIDE, ZOOM, GAP, HEAD = 64, 4, 6, 24
# map, channel shown (None = all), option refused
CASES = [
    ("T_Cedar_Mature_BC", None, "bc7/2"),
    ("T_Eight_Vales_Pine_BC", None, "bc1/2"),
    ("T_Hollow_Plains_Cart_BC", None, "bc1/1"),
    ("T_Wren_Face_BC", None, "bc7/2"),
    ("T_Cedar_Mature_N", None, "bc1/1"),
    ("T_Cedar_Deep_Boulders_N", None, "bc5/4"),
    ("T_Wren_Face_N", None, "bc5/2"),
    ("T_LandingStiltHouse_AO-T_LandingStiltHouse_R", 0, "bc1/2"),
    ("T_WpnCrossbow_AO-T_WpnCrossbow_R", 0, "bc7/2"),
    ("T_WpnCrossbow_AO-T_WpnCrossbow_R", 1, "bc1/1"),
]
CHANNEL = {None: "", 0: " (AO)", 1: " (ruvidità)"}


def load(work: str, m: dict, option: str) -> np.ndarray:
    label, step = option.split("/")
    factor = int(step)
    if label == "none":
        return np.asarray(Image.open(f"{work}/png/{m['key']}_{factor}.png"))
    n = bench.GRID * (bench.TILE if factor == 1 else bench.TILE // factor + 2 * bench.PAD)
    with open(f"{work}/enc/{m['key']}_{factor}_{label}.godot", "rb") as handle:
        out = bench.decode(handle.read(), label, n)
    if factor == 1:
        return out
    big = bench.grown(out, bench.TILE // factor, factor, m["role"])
    return bench.to_srgb8(big) if m["role"] == "colour" else np.clip(np.rint(big), 0, 255).astype(np.uint8)


def shown(img: np.ndarray, role: str, channel: int | None) -> np.ndarray:
    if role == "normal":
        light = np.clip(bench.vectors(img) @ np.array([0.5, 0.5, 0.7071]), 0, 1)
        return bench.to_srgb8(light * 0.7 + 0.02)[..., None].repeat(3, -1)
    return img if channel is None else img[..., channel, None].repeat(3, -1)


def worst(a: np.ndarray, b: np.ndarray, seen: np.ndarray) -> tuple:
    gap = np.abs(a.astype(np.float32) - b).sum(-1) * seen
    n = gap.shape[0] // SIDE
    mean = gap.reshape(n, SIDE, n, SIDE).mean((1, 3))
    # Whole windows only: the filling between islands would steal the eye.
    mean *= seen.reshape(n, SIDE, n, SIDE).mean((1, 3)) > 0.9
    y, x = divmod(int(mean.argmax()), n)
    return y * SIDE, x * SIDE


def main(work: str, out: str) -> None:
    with open(f"{work}/inventory.json") as handle:
        maps = {m["name"]: m for m in json.load(handle)["maps"]}
    with open(f"{work}/choices.json") as handle:
        choices = json.load(handle)
    font = ImageFont.truetype("DejaVuSans.ttf", 13)
    cell, row = SIDE * ZOOM + GAP, SIDE * ZOOM + HEAD
    sheet = Image.new("RGB", (cell * 4 - GAP, row * len(CASES)), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    for r, (name, channel, refused) in enumerate(CASES):
        m = maps[name]
        choice = choices[m["key"]]
        pics = [shown(load(work, m, o), m["role"], channel) for o in ("none/1", "bc7/1", choice, refused)]
        seen = np.asarray(Image.open(f"{work}/png/{m['key']}_seen.png")) > 0
        # A choice equal to BC7 has nothing to look for: there the refused option leads.
        y, x = worst(pics[0], pics[3 if choice in ("bc7/1", "bc5/1") else 2], seen)

        def words(option: str) -> str:
            kind, step = option.split("/")
            return f"{kind.upper()} {m['w'] // int(step)}"

        title = name.split("-")[0].removeprefix("T_").removesuffix("_AO") + CHANNEL[channel]
        heads = [title, "tutto BC7", f"scelta: {words(choice)}", f"scartata: {words(refused)}"]
        for c, (pic, head) in enumerate(zip(pics, heads)):
            crop = Image.fromarray(pic[y:y + SIDE, x:x + SIDE]).resize((SIDE * ZOOM,) * 2, Image.NEAREST)
            sheet.paste(crop, (c * cell, r * row + HEAD))
            draw.text((c * cell + 2, r * row + 4), head, font=font, fill="white")
    sheet.save(out, quality=88, subsampling=0)


if __name__ == "__main__":
    main(*sys.argv[1:])
