#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Measures every candidate format and size on the extracted pictures.

bench.py prepare <img> <work>   tiles, inventory and spectral test  -> <work>/inventory.json
bench.py encode  <work> <bc7enc>  quality encoders (bc7e, rgbcx)     -> <work>/enc/*.bin
                                  and <work>/godot_jobs.txt for godot_encode.gd
bench.py measure <work>         errors of every candidate            -> <work>/errors.json

A map is judged on 64 tiles of 128 texels taken at random (fixed seed) among those the models read,
and only on the texels they read (masks of uv_masks.py): the filling between UV islands is not seen.
encode and measure keep what is already there: delete a file to do it again.
"""
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
TILE, GRID, PAD = 128, 8, 4
CORES = 2
# The maps judged in detail; the inventory by constant channels and twins covers the whole extraction.
CHOSEN = """
T_Cedar_Mature_BC T_LandingStiltHouse_BC T_Eight_Vales_Pine_BC T_Eight_Vales_Stone_Lantern_BC
T_Hollow_Plains_Cart_BC T_WpnCrossbow_BC T_WrenWater_BC T_Wren_Face_BC T_Wren_Skin_BC T_WrenCedarHead_BC
hp_house_kit_albedo scrivenhold_limestone_albedo
T_Cedar_Mature_N T_LandingStiltHouse_N T_Cedar_Deep_Boulders_N T_WpnCrossbow_N T_WpnMaul_N
T_WrenWater_N T_Wren_Face_N scrivenhold_limestone_normal
T_Cedar_Mature_AO-T_Cedar_Mature_R T_LandingStiltHouse_AO-T_LandingStiltHouse_R
T_WpnCrossbow_AO-T_WpnCrossbow_R T_Wren_Face_MR T_WrenCedarHead_MR hp_house_kit_orm
T_LandingStiltHouse_E hp_village_kit_glow
""".split()


# What Godot's own encoders are asked for as well: they are the ones the import uses.
GODOT_MODE = {"bc7": "bc7 rgb", "bc1": "s3tc rgb", "bc5": "s3tc rg"}
GODOT = {(size, label) for size in "124" for label in ("bc7", "bc1")}


def role_of(raw: str) -> str:
    if raw.startswith("colour"):
        return "colour"
    if raw in ("normal", "emission"):
        return raw
    return "packed"


def to_linear(srgb: np.ndarray) -> np.ndarray:
    v = srgb.astype(np.float32) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def to_srgb8(lin: np.ndarray) -> np.ndarray:
    v = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 0) ** (1 / 2.4) - 0.055)
    return np.clip(np.rint(v * 255), 0, 255).astype(np.uint8)


def vectors(rgb: np.ndarray) -> np.ndarray:
    """The normal as Godot 4.7.2 reads it: Z always rebuilt from X and Y."""
    xy = rgb[..., :2].astype(np.float32) / 127.5 - 1
    z = np.sqrt(np.maximum(0, 1 - (xy**2).sum(-1, keepdims=True)))
    v = np.concatenate([xy, z], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def halved(img: np.ndarray, role: str) -> np.ndarray:
    """The next mip level: average in linear light, normals renormalised."""
    def box(a: np.ndarray) -> np.ndarray:
        return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4

    if role in ("colour", "emission"):
        return to_srgb8(box(to_linear(img)))
    if role == "normal":
        v = box(img.astype(np.float32) / 127.5 - 1)
        v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
        return np.clip(np.rint((v + 1) * 127.5), 0, 255).astype(np.uint8)
    return np.rint(box(img.astype(np.float32))).astype(np.uint8)


def cut(img: np.ndarray, spots: list, tile: int, pad: int) -> np.ndarray:
    """Puts the chosen tiles side by side; `pad` keeps the neighbours the filter needs."""
    size = tile + 2 * pad
    out = np.zeros((GRID * size, GRID * size, 3), np.uint8)
    h, w = img.shape[:2]
    for i, (ty, tx) in enumerate(spots):
        ys = np.arange(ty * tile - pad, (ty + 1) * tile + pad) % h
        xs = np.arange(tx * tile - pad, (tx + 1) * tile + pad) % w
        y, x = i // GRID * size, i % GRID * size
        out[y:y + size, x:x + size] = img[np.ix_(ys, xs)]
    return out


def grown(atlas: np.ndarray, tile: int, factor: int, role: str) -> np.ndarray:
    """Magnifies padded tiles with the bilinear filter of the GPU; result in filtered space."""
    size = tile + 2 * PAD
    n = GRID * size
    src = to_linear(atlas) if role in ("colour", "emission") else atlas.astype(np.float32)
    at = (np.arange(n * factor) + 0.5) / factor - 0.5
    lo = np.clip(np.floor(at).astype(int), 0, n - 1)
    hi = np.minimum(lo + 1, n - 1)
    f = (at - np.floor(at)).astype(np.float32)
    rows = src[lo] * (1 - f)[:, None, None] + src[hi] * f[:, None, None]
    full = rows[:, lo] * (1 - f)[None, :, None] + rows[:, hi] * f[None, :, None]
    blocks = np.arange(n * factor).reshape(GRID, -1)[:, PAD * factor:-PAD * factor].ravel()
    return full[np.ix_(blocks, blocks)]


def finest_share(atlas: np.ndarray) -> float:
    """Share of the detail (without the mean) in the frequencies only the finest level can hold."""
    t = atlas.astype(np.float32).reshape(GRID, TILE, GRID, TILE, 3).transpose(0, 2, 4, 1, 3).reshape(-1, TILE, TILE)
    win = np.hanning(TILE)[:, None] * np.hanning(TILE)[None]
    power = np.abs(np.fft.rfft2((t - t.mean((1, 2), keepdims=True)) * win)) ** 2
    fy = np.abs(np.fft.fftfreq(TILE))[:, None]
    fx = np.fft.rfftfreq(TILE)[None]
    fine = np.maximum(fy, fx) > 0.25
    low = np.hypot(fy, fx) < 2.5 / TILE
    return float(power[:, fine].sum() / max(power[:, ~low].sum(), 1e-9))


def noise_share(atlas: np.ndarray, seen: np.ndarray, channel: int) -> float:
    """How much of what halving loses is random noise, 0 to 1 (AO baked with few samples).

    What halving loses in two neighbouring cells of 2x2 texels is unrelated when it is noise, and
    related when it is a line, an edge or a gradient. For the inventory only, never to refuse or accept
    a size: real pits one texel wide are unrelated too and score like noise (test_choose.py)."""
    v = atlas[..., channel].astype(np.float32)
    n = v.shape[0] // 2
    cell = v.reshape(n, 2, n, 2).mean((1, 3)).repeat(2, 0).repeat(2, 1)
    lost = v - cell
    whole = seen.reshape(n, 2, n, 2).all((1, 3)).repeat(2, 0).repeat(2, 1)
    out = 0.0
    for a, b, ok in ((lost[:, 1:-1:2], lost[:, 2::2], whole[:, 1:-1:2] & whole[:, 2::2]),
                     (lost[1:-1:2], lost[2::2], whole[1:-1:2] & whole[2::2])):
        x, y = a[ok], b[ok]
        # Clipped, so that the few island borders do not decide for the whole map.
        x, y = np.clip(x, -40, 40), np.clip(y, -40, 40)
        out = max(out, abs(float((x * y).mean() / max(np.sqrt((x**2).mean() * (y**2).mean()), 1e-6))))
    return 1 - out


def prepare_one(job: tuple) -> dict:
    path, work, entry = job
    key = entry["file"].split(".")[0]
    pil = Image.open(path)
    alpha = np.asarray(pil.getchannel("A")) if "A" in pil.getbands() else None
    img = np.asarray(pil.convert("RGB"))
    role = role_of(entry["role"])
    h, w = img.shape[:2]
    ty, tx = h // TILE, w // TILE
    file = f"{os.path.dirname(path)}/masks/{key}.png"
    seen = np.asarray(Image.open(file)) > 0 if os.path.exists(file) else np.ones((h, w), bool)
    if role == "emission":
        # Mostly black: judged only around the texels that glow.
        lit = img.max(-1).reshape(h // 8, 8, w // 8, 8).max((1, 3)) > 8
        seen = seen & lit.repeat(8, 0).repeat(8, 1)
    busy = seen[:ty * TILE, :tx * TILE].reshape(ty, TILE, tx, TILE).mean((1, 3))
    spots = [tuple(int(v) for v in s) for s in np.argwhere(busy > (0.02 if role == "emission" else 0.5))]
    if not spots:
        spots = [divmod(int(np.argmax(busy)), tx)]
    rng = np.random.default_rng(int(key[:8], 16))
    order = rng.permutation(len(spots))
    spots = [spots[order[i % len(spots)]] for i in range(GRID * GRID)]

    levels = [img, halved(img, role)]
    levels.append(halved(levels[1], role))
    atlas = cut(img, spots, TILE, 0)
    Image.fromarray(atlas).save(f"{work}/png/{key}_1.png", compress_level=1)
    Image.fromarray(cut(levels[1], spots, TILE // 2, PAD)).save(f"{work}/png/{key}_2.png", compress_level=1)
    Image.fromarray(cut(levels[2], spots, TILE // 4, PAD)).save(f"{work}/png/{key}_4.png", compress_level=1)
    shown = cut(np.repeat(seen[..., None], 3, 2) * np.uint8(255), spots, TILE, 0)[..., 0]
    Image.fromarray(shown).save(f"{work}/png/{key}_seen.png")
    if role == "normal":
        flat_blue = atlas.copy()
        flat_blue[..., 2] = 255
        Image.fromarray(flat_blue).save(f"{work}/png/{key}_1rg.png", compress_level=1)
    channels = {}
    for c, name in enumerate("RGB"):
        v = img[::2, ::2, c]
        lo, hi = np.percentile(v, [0.1, 99.9])
        channels[name] = {"min": int(img[..., c].min()), "max": int(img[..., c].max()), "p0.1": int(lo), "p99.9": int(hi)}
    same = {p: float(np.abs(img[::2, ::2, "RGB".index(p[0])].astype(int) - img[::2, ::2, "RGB".index(p[1])]).mean()) for p in ("RG", "GB", "RB")}
    return {
        "key": key, "name": entry["name"], "role": role, "raw_role": entry["role"], "w": w, "h": h,
        "alpha": None if alpha is None else [int(alpha.min()), int(alpha.max())],
        "channels": channels, "channel_gap": same, "used": float(seen.mean()),
        "finest_share": finest_share(atlas), "noise": [noise_share(atlas, shown > 0, c) for c in range(3)],
        "pixels": hashlib.sha256(img.tobytes()).hexdigest()[:12],
    }


def prepare(img: str, work: str) -> None:
    os.makedirs(f"{work}/png", exist_ok=True)
    with open(f"{img}/manifest.json") as handle:
        manifest = json.load(handle)
    first = {}
    for m in manifest:
        if m["name"] in CHOSEN:
            first.setdefault(m["name"], m)
    unique = {m["file"]: m for m in first.values()}
    with ProcessPoolExecutor(CORES) as pool:
        out = list(pool.map(prepare_one, [(f"{img}/{f}", work, m) for f, m in unique.items()]))
    with open(f"{work}/inventory.json", "w") as handle:
        json.dump({"uses": manifest, "maps": out}, handle, indent=1)


def wanted(role: str) -> list:
    """(suffix of the picture, label, bc7enc options)."""
    full = [("1", "bc7", "-u6"), ("1", "bc1", "-1")]
    if role == "normal":
        full += [("1", "bc5", "-5"), ("1rg", "bc7rg", "-u6"), ("2", "bc5", "-5"), ("4", "bc5", "-5")]
    if role == "packed":
        full += [("1", "bc4g", "-4 -X1"), ("1", "bc5", "-5")]
    if role != "normal":
        full += [("2", "bc1", "-1"), ("4", "bc1", "-1")]
    return full + [("2", "bc7", "-u6"), ("4", "bc7", "-u6")]


def encode_one(job: tuple) -> None:
    tool, png, out, options = job
    if os.path.exists(out):
        return
    env = dict(os.environ, OMP_NUM_THREADS="1")
    subprocess.run([tool, "-g", "-q", *options.split(), png, out + ".dds"], env=env, check=True, capture_output=True)
    with open(out + ".dds", "rb") as handle:
        data = handle.read()
    os.remove(out + ".dds")
    with open(out, "wb") as handle:
        handle.write(data[148 if data[84:88] == b"DX10" else 128:])


def encode(work: str, tool: str) -> None:
    work = os.path.abspath(work)
    os.makedirs(f"{work}/enc", exist_ok=True)
    with open(f"{work}/inventory.json") as handle:
        maps = json.load(handle)["maps"]
    jobs, lines = [], []
    for m in maps:
        for size, label, options in wanted(m["role"]):
            jobs.append((tool, f"{work}/png/{m['key']}_{size}.png", f"{work}/enc/{m['key']}_{size[0]}_{label}.bin", options))
            if (size, label) in GODOT or (m["role"] == "normal" and label == "bc5"):
                out = f"{work}/enc/{m['key']}_{size}_{label}.godot"
                if not os.path.exists(out):
                    lines.append(f"{work}/png/{m['key']}_{size}.png {GODOT_MODE[label]} {out}")
    with open(f"{work}/godot_jobs.txt", "w") as handle:
        handle.write("\n".join(lines) + "\n")
    with ProcessPoolExecutor(CORES) as pool:
        list(pool.map(encode_one, jobs))


def decode(data: bytes, label: str, n: int) -> np.ndarray:
    import texture2ddecoder as t2d
    kind = label[:3]
    raw = {"bc7": t2d.decode_bc7, "bc1": t2d.decode_bc1, "bc5": t2d.decode_bc5, "bc4": t2d.decode_bc4}[kind](data, n, n)
    out = np.frombuffer(raw, np.uint8).reshape(n, n, 4)[..., 2::-1].copy()
    if kind == "bc4":
        out[..., 1] = out[..., 0]
    return out


def errors(ref: np.ndarray, test: np.ndarray, role: str, seen: np.ndarray) -> dict:
    """`test` is in filtered space: linear light for colours, 0-255 otherwise."""
    if role in ("colour", "emission"):
        import flip_evaluator as flip
        a = to_linear(ref)
        mse = float(((a - test) ** 2)[seen].mean())
        shown = to_srgb8(test).astype(np.float32) / 255
        fmap = flip.evaluate(ref.astype(np.float32) / 255, shown, "LDR", applyMagma=False)[0]
        fmap = fmap.reshape(seen.shape)[seen]
        return {"psnr": -10 * np.log10(max(mse, 1e-10)), "flip": float(fmap.mean()), "flip_p99": float(np.percentile(fmap, 99))}
    if role == "normal":
        dot = np.clip((vectors(ref).astype(np.float64) * vectors(test)).sum(-1), -1, 1)
        deg = np.degrees(np.arccos(dot))[seen]
        return {"deg": float(deg.mean()), "deg_p99": float(np.percentile(deg, 99))}
    d = np.abs(ref.astype(np.float32) - test)[seen] / 255
    out = {}
    for c, name in enumerate(("ao", "rough", "metal")):
        out[name] = float(np.sqrt((d[..., c] ** 2).mean()))
        out[name + "_p99"] = float(np.percentile(d[..., c], 99))
    return out


def measure_one(job: tuple) -> tuple:
    work, m = job
    ref = np.asarray(Image.open(f"{work}/png/{m['key']}_1.png"))
    seen = np.asarray(Image.open(f"{work}/png/{m['key']}_seen.png")) > 0
    out = {}
    plan = [("2", "none", ""), ("4", "none", "")] + wanted(m["role"])
    for size, label, by in plan + [(size, label, "g") for size in "124" for label in GODOT_MODE]:
        factor = int(size[0])
        n = GRID * (TILE if factor == 1 else TILE // factor + 2 * PAD)
        if label == "none":
            got = np.asarray(Image.open(f"{work}/png/{m['key']}_{size}.png"))
        else:
            file = f"{work}/enc/{m['key']}_{factor}_{label}." + ("godot" if by == "g" else "bin")
            if not os.path.exists(file):
                continue
            with open(file, "rb") as handle:
                got = decode(handle.read(), label, n)
        if factor > 1:
            test = grown(got, TILE // factor, factor, m["role"])
        else:
            test = to_linear(got) if m["role"] in ("colour", "emission") else got.astype(np.float32)
        out[f"{label}/{factor}" + ("/godot" if by == "g" else "")] = errors(ref, test, m["role"], seen)
    return m["key"], out


def measure(work: str) -> None:
    with open(f"{work}/inventory.json") as handle:
        maps = json.load(handle)["maps"]
    out = {}
    if os.path.exists(f"{work}/errors.json"):
        with open(f"{work}/errors.json") as handle:
            out = json.load(handle)
    with ProcessPoolExecutor(CORES) as pool:
        out |= dict(pool.map(measure_one, [(work, m) for m in maps if m["key"] not in out]))
    with open(f"{work}/errors.json", "w") as handle:
        json.dump(out, handle, indent=1)


if __name__ == "__main__":
    {"prepare": prepare, "encode": encode, "measure": measure}[sys.argv[1]](*sys.argv[2:])
