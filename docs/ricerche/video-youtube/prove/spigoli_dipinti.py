"""Prova: spigoli chiari "dipinti" sui materiali di library3d, ricavati dalle normali.

Non tocca la libreria: legge le texture del gioco e scrive solo la tavola di confronto.
Uso (dalla radice del repo):  python3 docs/ricerche/video-youtube/prove/spigoli_dipinti.py uscita.jpg nome [nome ...]
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

LIBRARY = "assets/art/environments/library3d"
SIDE = 2048


def soften(mask, radius):
    """Sfocatura che rispetta la ripetizione della texture."""
    pad = radius * 3 + 1
    img = Image.fromarray((np.pad(mask, pad, mode="wrap") * 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(radius)), np.float32)[pad:-pad, pad:-pad] / 255


def edges(normal):
    """Quanto la superficie è convessa: le normali si allontanano fra loro sugli spigoli."""
    nx, ny = normal[..., 0], normal[..., 1]
    curve = (np.roll(nx, -3, 1) - np.roll(nx, 3, 1)) - (np.roll(ny, -3, 0) - np.roll(ny, 3, 0))
    limit = max(float(np.percentile(curve, 90)), 0.05)
    return np.clip((curve - limit) / (2 * limit), 0, 1)


def paint(albedo, height, normal):
    """Due strati come nel video: un filo netto e il suo alone, solo dove la forma sporge."""
    edge = edges(normal)
    mask = np.clip(soften(edge, 2) * 0.8 + soften(edge, 9) * 0.6, 0, 1)
    mask *= np.clip((height - 0.25) * 2.0, 0, 1)
    light = np.clip(albedo * np.array([1.38, 1.32, 1.18]) + np.array([0.035, 0.028, 0.012]), 0, 1)
    return albedo + (light - albedo) * mask[..., None]


def lit(albedo, normal):
    """La stessa luce delle tavole di build.py."""
    d = np.clip(normal @ np.array([-0.55, 0.6, 0.58], np.float32), 0, 1)[..., None]
    out = albedo * (np.array([0.42, 0.40, 0.55], np.float32) + d * np.array([1.05, 0.98, 0.82], np.float32))
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def row(name, cell=600):
    load = lambda kind: Image.open("%s/%s_%s.webp" % (LIBRARY, name, kind)).convert("RGBA").resize((SIDE, SIDE))
    ah = np.asarray(load("albedo_height"), np.float32) / 255
    normal = np.asarray(load("normal_rough"), np.float32)[..., :3] / 127.5 - 1
    before = lit(ah[..., :3], normal)
    after = lit(paint(ah[..., :3], ah[..., 3], normal).astype(np.float32), normal)
    out = Image.new("RGB", (cell * 4 + 24, cell + 24), (30, 28, 26))
    crop = (0, 0, SIDE // 2, SIDE // 2)
    views = (before.crop(crop), after.crop(crop), before, after)
    for i, img in enumerate(views):
        out.paste(img.resize((cell, cell), Image.LANCZOS), (i * (cell + 8), 24))
    ImageDraw.Draw(out).text((6, 6), "%s | vicino: oggi, con spigoli | tassello: oggi, con spigoli" % name, fill=(240, 230, 210))
    return out


if __name__ == "__main__":
    rows = [row(n) for n in sys.argv[2:]]
    sheet = Image.new("RGB", (rows[0].width, sum(r.height + 8 for r in rows)), (30, 28, 26))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * (r.height + 8)))
    sheet.save(sys.argv[1], quality=88)
