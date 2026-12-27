#!/usr/bin/env python3
"""Builds materials of the 3D library with Material Maker and packs them for the game.

    python tools/art/material_maker/lib3d/build.py <work_dir> [names or family ...]
        [--godot <godot binary>] [--mm <material-maker project>] [--size 2048]
        [--master <dir>] [--sheet <preview.jpg>] [--repack]

For each material: <name>_albedo_height.webp (colour with the crevices painted in, height in
alpha) and <name>_normal_rough.webp (+Y normal, roughness in alpha), plus <name>.json.
--master also keeps the full export size there (the heavy copy stays out of the repository).
--sheet writes one row per material: tiled 2x2 near, the same seen from far, and lit.
"""
import argparse
import contextlib
import fcntl
import glob
import importlib
import json
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import horizon  # noqa: E402
from common import OUT, Graph  # noqa: E402

LAVAPIPE = "/opt/lavapipe/lvp_icd.json"


def registry():
    out = {}
    here = os.path.dirname(os.path.abspath(__file__))
    for path in sorted(glob.glob(os.path.join(here, "family_*.py"))):
        try:
            module = importlib.import_module(os.path.basename(path)[:-3])
        except Exception as error:  # a broken family must not stop the others
            print("skipped %s: %r" % (os.path.basename(path), error), file=sys.stderr)
            continue
        for name, mat in module.MATERIALS.items():
            if name in out:
                raise SystemExit("material %r defined twice" % name)
            out[name] = mat
    return out


@contextlib.contextmanager
def slot(count=3):
    """One of `count` places to run Material Maker, shared by every build on this machine."""
    while True:
        for i in range(count):
            f = open("/tmp/lib3d_slot_%d" % i, "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                f.close()
                continue
            try:
                yield
            finally:
                f.close()
            return
        time.sleep(0.5)


def export(name, mat, work, size, godot, mm):
    g = Graph(name)
    mat.recipe(g)
    exp = size.bit_length() - 1
    for node in g.nodes:  # buffers and material output follow the export size
        if node["type"] in ("material", "normal_map2"):
            node["parameters"]["size"] = exp
    ptex = os.path.join(work, name + ".ptex")
    g.save(ptex)
    env = dict(os.environ)
    if os.path.isfile(LAVAPIPE):
        env.setdefault("VK_ICD_FILENAMES", LAVAPIPE)
    cmd = [godot, "--path", mm, "--export-material", "-t", "Godot/Godot 4 Standard",
           "-o", work, "--size", str(size), ptex]
    if not env.get("DISPLAY"):
        cmd = ["xvfb-run", "-a"] + cmd
    for stale in glob.glob(os.path.join(work, name + "_*.png")):
        os.remove(stale)
    for _ in range(4):
        with slot():
            log = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=1800)
        # on a busy machine the export now and then writes a flat normal map without any error
        normal = os.path.join(work, name + "_normal.png")
        if os.path.isfile(normal):
            small = Image.open(normal).convert("RGB").resize((512, 512), Image.NEAREST)
            if np.asarray(small)[..., :2].std() > 1.0:
                break
    else:
        raise RuntimeError("flat normal map four times for %s" % name)
    if not os.path.isfile(os.path.join(work, name + "_albedo.png")):
        raise RuntimeError("Material Maker wrote nothing for %s:\n%s" % (name, (log.stdout + log.stderr)[-3000:]))


def blurred(height, radius_px):
    """Wrap-around gaussian blur of a float map, done on a reduced copy (it is a wide blur)."""
    size = height.shape[0]
    small = max(64, min(size, int(size / max(1.0, radius_px / 4.0))))
    img = Image.fromarray(height.astype(np.float32), "F").resize((small, small), Image.BOX)
    a = np.asarray(img)
    pad = int(3 * radius_px * small / size) + 2
    a = np.pad(a, pad, mode="wrap")
    lo, hi = float(a.min()), float(a.max())
    span = max(hi - lo, 1e-6)
    b = Image.fromarray(((a - lo) / span * 255).astype(np.uint8), "L")
    b = b.filter(ImageFilter.GaussianBlur(radius_px * small / size))
    b = np.asarray(b, np.float32)[pad:-pad, pad:-pad] / 255 * span + lo
    return np.asarray(Image.fromarray(b.astype(np.float32), "F").resize((size, size), Image.BILINEAR))


def finish(name, mat, work):
    """Returns (albedo_height RGBA, normal_rough RGBA) as uint8 images at export size."""
    def load(kind, mode):
        return Image.open(os.path.join(work, "%s_%s.png" % (name, kind))).convert(mode)

    albedo = np.asarray(load("albedo", "RGB"), np.float32) / 255
    grey = albedo @ np.array([0.30, 0.59, 0.11], np.float32)
    albedo = np.clip((grey[..., None] + (albedo - grey[..., None]) * mat.saturation) * mat.value, 0, 1)
    size = albedo.shape[0]
    # the Godot export of Material Maker writes the depth: the library keeps the height (1 = highest)
    height = 1.0 - np.asarray(load("heightmap", "L").resize((size, size)), np.float32) / 255
    normal = np.asarray(load("normal", "RGB").resize((size, size)))
    rough = np.asarray(load("orm", "RGB").resize((size, size)))[..., 1]
    # Cavities at two scales: the joints (2 % of the tile) and the big forms (10 %), so the
    # relief still reads when the mipmaps have eaten the fine detail.
    near = np.clip((blurred(height, size * 0.012) - height) * 4.0, 0, 1)
    broad = np.clip((blurred(height, size * 0.06) - height) * 2.0, 0, 1)
    shade = np.clip(near * 0.7 + broad * 0.6, 0, 1)[..., None] * mat.cavity
    ink = np.array([0.36, 0.27, 0.27], np.float32)  # sepia-violet, as the outlines
    albedo = albedo * (1 - shade + shade * ink)
    crest = np.clip((height - blurred(height, size * 0.03)) * 3.0, 0, 1)[..., None] * mat.cavity
    albedo = albedo + crest * np.array([0.10, 0.08, 0.04], np.float32) * (1 - albedo)
    if mat.ink:  # #2B1D14 of the art direction: a soft floor, so no crevice falls to black
        albedo = (np.clip(albedo, 0, 1) ** 4 + np.array([0.169, 0.114, 0.078], np.float32) ** 4) ** 0.25
    rgb = (np.clip(albedo, 0, 1) * 255 + 0.5).astype(np.uint8)
    ah = np.dstack([rgb, (height * 255 + 0.5).astype(np.uint8)])
    nr = np.dstack([normal, rough])
    return Image.fromarray(ah, "RGBA"), Image.fromarray(nr, "RGBA")


def resize(img, px, how=Image.LANCZOS):
    """Resizes the alpha apart: it holds height or roughness, and PIL would weigh the colour by it."""
    if img.width == px:
        return img
    if img.mode != "RGBA":
        return img.resize((px, px), how)
    r, g, b, a = (band.resize((px, px), how) for band in img.split())
    return Image.merge("RGBA", (r, g, b, a))


def game_px(mat):
    """Side of the game texture: 1024 px already give 512 px/m or more on tiles up to 2 m."""
    if mat.family.startswith("ground"):
        return 2048  # Terrain3D wants every layer of a land at one size
    return min(mat.runtime, 1024 if mat.tile_m <= 2.0 else 2048)


def repack(name, mat, master, out):
    """Writes the game textures again from the full size copy, without running Material Maker."""
    ah, nr = (Image.open(os.path.join(master, "%s_%s.webp" % (name, s))).convert("RGBA")
              for s in ("albedo_height", "normal_rough"))
    pack(name, mat, ah, nr, out, game_px(mat), 86)


def relief_report(ah, nr, mat):
    """(correlation of the normals with the slope of the height, how many times steeper they are)."""
    px = 1024
    h = np.asarray(resize(ah, px, Image.BOX).getchannel("A"), np.float32) / 255 * mat.depth_m
    n = np.asarray(resize(nr, px, Image.BOX), np.float32)[..., :3] / 127.5 - 1
    step = 2 * mat.tile_m / px
    gx = -(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / step
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / step
    z = np.maximum(n[..., 2], 0.05)
    a, b = np.concatenate([gx.ravel(), gy.ravel()]), np.concatenate([(n[..., 0] / z).ravel(), (n[..., 1] / z).ravel()])
    return float(np.corrcoef(a, b)[0, 1]), float(b.std() / max(a.std(), 1e-6))


def pack(name, mat, ah, nr, folder, px, quality):
    os.makedirs(folder, exist_ok=True)
    for img, suffix, q in ((ah, "albedo_height", quality), (nr, "normal_rough", quality + 2)):
        img = resize(img, px)
        img.save(os.path.join(folder, "%s_%s.webp" % (name, suffix)), quality=q,
                 alpha_quality=95, method=4, exact=True)
    match, steep = relief_report(ah, nr, mat)
    if match < 0.2:
        print("CHECK %s: normals and height disagree (%.2f)" % (name, match), flush=True)
    with open(os.path.join(folder, name + ".json"), "w", encoding="utf-8") as f:
        json.dump({"family": mat.family, "tile_m": mat.tile_m, "depth_m": mat.depth_m,
                   "lands": list(mat.lands), "note": mat.note, "px": px,
                   "normal_match": round(match, 2), "normal_steepness": round(steep, 2)}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    horizon.write(os.path.join(folder, name), mat.tile_m, mat.depth_m)
    for suffix in ("albedo_height", "normal_rough"):
        imp = os.path.join(folder, "%s_%s.webp.import" % (name, suffix))
        if not os.path.exists(imp):  # VRAM compressed with mipmaps, even though no editor sees it
            with open(imp, "w", encoding="utf-8") as f:
                f.write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n'
                        '[params]\n\ncompress/mode=2\ncompress/high_quality=true\n'
                        'compress/normal_map=2\nmipmaps/generate=true\ndetect_3d/compress_to=0\n')


def lit(ah, nr, px):
    """Flat relight from the upper left, only to judge the sheet."""
    a = np.asarray(resize(ah, px, Image.BOX), np.float32) / 255
    n = np.asarray(resize(nr, px, Image.BOX), np.float32)[..., :3] / 127.5 - 1
    light = np.array([-0.55, 0.6, 0.58], np.float32)
    d = np.clip((n * light).sum(-1), 0, 1)[..., None]
    out = a[..., :3] * (np.array([0.42, 0.40, 0.55]) + d * np.array([1.05, 0.98, 0.82]))
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def sheet_row(name, mat, ah, nr):
    cell = 512
    one = lit(ah, nr, cell)
    near = lit(ah, nr, cell * 2).crop((0, 0, cell, cell))          # half a tile, close up
    far = Image.new("RGB", (cell, cell))
    small = lit(ah, nr, 64)                                        # as seen from far
    for x in range(8):
        for y in range(8):
            far.paste(small, (x * 64, y * 64))
    row = Image.new("RGB", (cell * 3 + 16, cell + 24), (30, 28, 26))
    for i, img in enumerate((near, one, far)):
        row.paste(img, (i * (cell + 8), 24))
    ImageDraw.Draw(row).text((6, 6), "%s  (%.1f m, rilievo %.0f cm): vicino | tassello | 8x8 da lontano"
                             % (name, mat.tile_m, mat.depth_m * 100), fill=(240, 230, 210))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    ap.add_argument("--mm", default=os.environ.get("MM_PROJECT", "material-maker"))
    ap.add_argument("--size", type=int, default=0, help="export size; default: the runtime size")
    ap.add_argument("--master", help="folder for the full size copy")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--sheet")
    ap.add_argument("--repack", action="store_true", help="only rewrite the game textures from --master")
    args = ap.parse_args()
    mats = registry()
    wanted = [n for n, m in mats.items() if not args.names or n in args.names or m.family in args.names]
    unknown = set(args.names) - set(mats) - {m.family for m in mats.values()}
    if unknown or not wanted:
        raise SystemExit("unknown: %s; known: %s" % (sorted(unknown), sorted(mats)))
    if args.repack:
        for name in wanted:
            repack(name, mats[name], args.master, args.out)
        return
    os.makedirs(args.work, exist_ok=True)
    rows = []
    for name in wanted:
        mat = mats[name]
        size = args.size or mat.runtime
        export(name, mat, os.path.abspath(args.work), size, args.godot, os.path.abspath(args.mm))
        ah, nr = finish(name, mat, args.work)
        pack(name, mat, ah, nr, args.out, min(size, game_px(mat)), 86)
        if args.master:
            pack(name, mat, ah, nr, args.master, size, 95)
        if args.sheet:
            rows.append(sheet_row(name, mat, ah, nr))
        print("built", name, size, flush=True)
    if rows:
        sheet = Image.new("RGB", (rows[0].width, sum(r.height + 8 for r in rows)), (30, 28, 26))
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height + 8
        sheet.save(args.sheet, quality=88)


if __name__ == "__main__":
    main()
