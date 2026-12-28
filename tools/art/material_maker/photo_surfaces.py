"""Interior surfaces of the Narrows rebuilt from CC0 photo scans (Poly Haven), same names and layout
as interior_surfaces.py. Scans (Poly Haven and ambientCG) are cached in <work>/scans and never committed.

  python tools/art/material_maker/photo_surfaces.py <work_dir> [names] --made <dir of interior_surfaces.py output>

Writes <work_dir>/<name>_{albedo,normal,orm,heightmap}.png. Where the geometry has its own joints the
wood is cut from inside single planks, so no joint is painted on the surface. Needs numpy, Pillow.
"""
import argparse
import json
import os
import urllib.request
import zipfile

import numpy as np
from PIL import Image

AGENT = {"User-Agent": "GameAssetResearch/1.0"}
MAPS = {"albedo": "Diffuse", "normal": "nor_gl", "rough": "Rough", "ao": "AO", "height": "Displacement"}


def fetch(url, path):
    if not os.path.exists(path):
        data = urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=300).read()
        with open(path, "wb") as out:
            out.write(data)
    return path


def scan(cache, asset, res="4k", model=False):
    """Maps of one scan as float arrays 0..1 (albedo, normal: h w 3; the others: h w)."""
    with open(fetch("https://api.polyhaven.com/files/" + asset, os.path.join(cache, asset + ".json"))) as f:
        files = {k.lower(): v for k, v in json.load(f).items()}
    out = {}
    for key, name in MAPS.items():
        if name.lower() not in files:
            continue
        url = files[name.lower()][res]["jpg"]["url"]
        im = Image.open(fetch(url, os.path.join(cache, "%s_%s_%s.jpg" % (asset, key, res))))
        im = im.convert("RGB" if key in ("albedo", "normal") else "L")
        out[key] = np.asarray(im, np.float32) / 255.0
    shape = out["albedo"].shape[:2]
    out.setdefault("ao", np.ones(shape, np.float32))
    out.setdefault("height", np.full(shape, 0.5, np.float32))
    return out


def ambient(cache, asset, res="2K"):
    """Maps of an ambientCG scan (CC0), same layout as scan()."""
    path = fetch("https://ambientcg.com/get?file=%s_%s-JPG.zip" % (asset, res), os.path.join(cache, asset + ".zip"))
    names = {"albedo": "Color", "normal": "NormalGL", "rough": "Roughness", "ao": "AmbientOcclusion",
             "height": "Displacement", "opacity": "Opacity"}
    out = {}
    with zipfile.ZipFile(path) as z:
        for key, name in names.items():
            member = "%s_%s-JPG_%s.jpg" % (asset, res, name)
            if member in z.namelist():
                with z.open(member) as f:
                    im = Image.open(f).convert("RGB" if key in ("albedo", "normal") else "L")
                    out[key] = np.asarray(im, np.float32) / 255.0
    out.setdefault("ao", np.ones(out["albedo"].shape[:2], np.float32))
    return out


def each(maps, fn):
    return {k: fn(v) for k, v in maps.items()}


def turn(maps):
    """Rotate 90 degrees (anticlockwise), normals included."""
    out = each(maps, lambda a: np.rot90(a).copy())
    n = out["normal"] * 2 - 1
    out["normal"] = np.stack([-n[..., 1], n[..., 0], n[..., 2]], -1) * 0.5 + 0.5
    return out


def resize(a, w, h):
    mode = "F"
    one = lambda c: np.asarray(Image.fromarray(c.astype(np.float32), mode).resize((w, h), Image.LANCZOS))
    return np.stack([one(a[..., i]) for i in range(3)], -1) if a.ndim == 3 else one(a)


def seamless(a, margin, axis):
    """Shorten by `margin` along axis, cross-fading the cut-off end over the start."""
    a = np.moveaxis(a, axis, 0)
    n = a.shape[0] - margin
    w = np.linspace(0, 1, margin, dtype=np.float32).reshape((-1,) + (1,) * (a.ndim - 1))
    w = w * w * (3 - 2 * w)
    out = a[:n].copy()
    out[:margin] = a[:margin] * w + a[n:] * (1 - w)
    return np.moveaxis(out, 0, axis)


def square(maps, x, y, side, out_px):
    """A square cut of a scan, made tileable and resized."""
    m = side // 8
    h, w = maps["albedo"].shape[:2]
    rows, cols = np.arange(y, y + side + m) % h, np.arange(x, x + side + m) % w
    cut = each(maps, lambda a: a[rows][:, cols])
    cut = each(cut, lambda a: seamless(seamless(a, m, 0), m, 1))
    return each(cut, lambda a: resize(a, out_px, out_px))


def planks(maps, out_px, seed=3):
    """Continuous wood (grain along U) stacked from strips cut inside single planks."""
    lum = maps["albedo"].mean(-1)
    row = lum.mean(1) * 0.5 + maps["height"].mean(1) * 0.5
    h = len(row)
    k = h // 40
    smooth = np.convolve(np.pad(row, k, "wrap"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    joint = row < smooth - 1.5 * np.median(np.abs(row - smooth))
    margin = h // 180
    near = np.convolve(np.pad(joint.astype(float), margin, "wrap"), np.ones(2 * margin + 1), "valid") > 0
    bands, start = [], None
    for i, bad in enumerate(np.append(near, True)):
        if not bad and start is None:
            start = i
        elif bad and start is not None:
            if i - start > h // 30:
                bands.append((start, i))
            start = None
    if not bands:
        raise SystemExit("no clean strip found")
    rng = np.random.default_rng(seed)
    feather = h // 80
    pieces, total = [], 0
    while total < h + feather:
        a, b = bands[rng.integers(len(bands))]
        shift = int(rng.integers(maps["albedo"].shape[1]))
        piece = each(maps, lambda v: np.roll(v[a:b], shift, 1))
        pieces.append(piece)
        total += b - a - feather
    out = pieces[0]
    for piece in pieces[1:]:
        w = np.linspace(0, 1, feather, dtype=np.float32)
        def join(x, y):
            ww = w.reshape((-1,) + (1,) * (x.ndim - 1))
            return np.concatenate([x[:-feather], x[-feather:] * (1 - ww) + y[:feather] * ww, y[feather:]])
        out = {k: join(out[k], piece[k]) for k in out}
    out = each(out, lambda a: seamless(a[:h + feather], feather, 0))
    return each(out, lambda a: resize(a, out_px, out_px))


def blurred(c, sigma_frac):
    """Periodic gaussian blur of one channel."""
    n, m = c.shape
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(m)[None, :]
    k = np.exp(-2 * (np.pi * sigma_frac * n) ** 2 * (fx * fx + fy * fy))
    return np.fft.irfft2(np.fft.rfft2(c) * k, s=c.shape).astype(np.float32)


def flatten(a, strength, sigma_frac=0.08):
    """Remove part of the broad light and dark patches of an albedo."""
    lum = a.mean(-1)
    gain = (lum.mean() / np.maximum(blurred(lum, sigma_frac), 0.02)) ** strength
    return np.clip(a * gain[..., None].astype(np.float32), 0, 1)


def colour(a, mean, contrast=1.0, saturation=1.0):
    """Move an albedo to a mean sRGB colour (0..255), keeping the real variation."""
    lum = a.mean(-1, keepdims=True)
    grey = lum + (a - lum) * saturation
    ratio = grey / np.maximum(grey.mean((0, 1)), 1e-3)
    return np.clip(np.array(mean, np.float32) / 255.0 * (1 + (ratio - 1) * contrast), 0, 1)


def renormal(n):
    v = n * 2 - 1
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-3)
    return v * 0.5 + 0.5


def mix_normals(base, detail, amount=1.0):
    a, b = base * 2 - 1, detail * 2 - 1
    v = np.stack([a[..., 0] + b[..., 0] * amount, a[..., 1] + b[..., 1] * amount, a[..., 2] * b[..., 2]], -1)
    return renormal(v * 0.5 + 0.5)


def made(folder, name, out_px):
    """The procedural version of a surface, as maps like those of a scan."""
    load = lambda k, mode: np.asarray(Image.open(os.path.join(folder, "%s_%s.png" % (name, k))).convert(mode), np.float32) / 255.0
    orm = load("orm", "RGB")
    m = {"albedo": load("albedo", "RGB"), "normal": load("normal", "RGB"), "height": load("heightmap", "L"),
         "ao": orm[..., 0], "rough": orm[..., 1], "blue": orm[..., 2]}
    return each(m, lambda a: resize(a, out_px, out_px))


# ------------------------------------------------------------------ one recipe per surface
def floor_wood(c, made_dir):
    m = planks(scan(c, "wood_floor_worn"), 4096)
    m["albedo"] = colour(flatten(m["albedo"], 0.4), (108, 81, 61), 0.95, 0.8)
    return m


def pale_wood(c, made_dir):
    s = each(scan(c, "planks_brown_10"), lambda a: resize(a, 2048, 2048))    # 1 m of sawn boards
    m = planks(each(s, lambda a: np.tile(a, (2, 2, 1) if a.ndim == 3 else (2, 2))), 4096, 5)
    m["albedo"] = colour(flatten(m["albedo"], 0.5), (170, 142, 108), 0.9, 0.8)
    return m


def dark_oak(c, made_dir):
    m = planks(scan(c, "dark_wooden_planks"), 4096, 9)
    m["albedo"] = colour(flatten(m["albedo"], 0.5), (88, 63, 44), 1.15, 1.0)
    return m


def stone_wall(c, made_dir):
    m = each(scan(c, "rock_wall_08"), lambda a: resize(a, 4096, 4096))     # 1.8 m of small squared blocks
    m["albedo"] = colour(m["albedo"], (122, 108, 92), 1.05, 0.9)
    return m


def dressed_stone(c, made_dir):
    m = each(scan(c, "rock_surface"), lambda a: resize(a, 4096, 4096))     # 2 m of bare rock, no joints
    m["albedo"] = colour(flatten(m["albedo"], 0.35), (142, 135, 124), 1.0, 0.6)
    return m


def lime_plaster(c, made_dir):
    s = each(scan(c, "white_plaster_02"), lambda a: resize(a, 2048, 2048))
    quads = [s, turn(s), turn(turn(s)), turn(turn(turn(s)))]
    f = 96
    ramp = np.ones(2048 + 2 * f, np.float32)
    ramp[:2 * f] = np.linspace(0, 1, 2 * f)
    ramp[-2 * f:] = np.linspace(1, 0, 2 * f)
    acc = {k: np.zeros((4096, 4096) + v.shape[2:], np.float32) for k, v in s.items()}
    total = np.zeros((4096, 4096), np.float32)
    idx = np.arange(-f, 2048 + f)
    for q, (oy, ox) in zip(quads, ((0, 0), (0, 2048), (2048, 0), (2048, 2048))):
        rows, cols = (idx + oy) % 4096, (idx + ox) % 4096
        w = ramp[:, None] * ramp[None, :]
        for k in acc:
            tile = q[k][idx % 2048][:, idx % 2048]
            acc[k][np.ix_(rows, cols)] += tile * (w[..., None] if tile.ndim == 3 else w)
        total[np.ix_(rows, cols)] += w
    m = {k: v / (total[..., None] if v.ndim == 3 else total) for k, v in acc.items()}
    hand = made(made_dir, "porto_lime_plaster", 4096)     # the trowel undulation is ours
    m["normal"] = mix_normals(hand["normal"], renormal(m["normal"]), 1.0)
    m["height"] = np.clip(hand["height"] + (m["height"] - m["height"].mean()) * 0.15, 0, 1)
    m["ao"] = m["ao"] * hand["ao"]
    m["albedo"] = colour(flatten(m["albedo"], 0.75, 0.04) * (0.55 + 0.45 * hand["albedo"] / hand["albedo"].mean()), (208, 204, 196), 1.0, 0.5)
    return m


def flaking_paint(c, made_dir):
    s = scan(c, "wood_peeling_paint_weathered", "2k")
    m = each(s, lambda a: resize(a, 2048, 2048))
    a = m["albedo"]
    paint = np.clip(((a[..., 2] + 0.035) - a[..., 0]) * 14, 0, 1)        # dark blue-grey paint against warm wood
    lum = a.mean(-1)
    coat = np.clip(0.74 * (lum / max(float(lum[paint > 0.5].mean()), 0.02)) ** 0.45, 0, 1)
    wood = colour(a, (116, 98, 80), 0.7, 0.55)
    m["albedo"] = wood * (1 - paint[..., None]) + coat[..., None] * paint[..., None]
    m["blue"] = paint
    return m


def coarse_cloth(c, made_dir):
    m = each(scan(c, "hessian_230", "2k"), lambda a: resize(a, 1024, 1024))
    m["albedo"] = colour(m["albedo"], (188, 184, 176), 0.8, 0.15)
    return m


def bark(c, made_dir):
    s = scan(c, "bark_brown_02")
    side = int(4096 * 0.32)
    a = s["albedo"]
    green = a[..., 1] - (a[..., 0] + a[..., 2]) * 0.5
    spots = [(float(green[y:y + side, x:x + side].mean()), x, y) for y in range(0, 4096 - side, 300) for x in range(0, 4096 - side, 300)]
    _, x, y = min(spots)
    m = turn(square(s, x, y, side, 1024))                     # grain along U
    m["albedo"] = colour(flatten(m["albedo"], 0.5, 0.15), (96, 80, 64), 1.05, 0.9)
    return m


def iron(c, made_dir):
    m = made(made_dir, "porto_wrought_iron", 2048)
    s = square(scan(c, "rust_coarse_01", "2k"), 100, 100, 930, 2048)     # 1 m of a real rusty sheet
    rust = np.clip((m["albedo"][..., 0] - m["albedo"][..., 2] - 0.02) * 9, 0, 1)[..., None]
    steel = colour(s["albedo"], (60, 58, 56), 0.55, 0.12)
    m["albedo"] = steel * (1 - rust) + colour(s["albedo"], (84, 56, 40), 1.0) * rust
    m["rough"] = np.clip(0.38 + (s["rough"] - s["rough"].mean()) * 0.8 + 0.45 * rust[..., 0], 0.25, 0.95)
    m["normal"] = mix_normals(m["normal"], renormal(s["normal"]), 0.5)
    m["blue"] = 1 - rust[..., 0]
    return m


def terracotta(c, made_dir):
    m = made(made_dir, "porto_terracotta", 1024)
    s = square(scan(c, "clay_floor_001", "2k"), 0, 0, 512, 1024)          # 0.5 m of real fired clay
    m["albedo"] = colour(s["albedo"] * (0.45 + 0.55 * m["albedo"] / m["albedo"].mean()), (168, 98, 66), 1.0)
    m["normal"] = mix_normals(m["normal"], renormal(s["normal"]), 0.7)
    return m


def fibres(source, out_px, length, mean, contrast):
    """Long fibres along U: a narrow cut of a scan stretched lengthwise."""
    h, w = source["albedo"].shape[:2]
    cut = each(source, lambda a: a[:, :w // length])
    cut = each(cut, lambda a: seamless(a, a.shape[1] // 4, 1))
    m = each(cut, lambda a: resize(a, out_px, out_px))
    m["albedo"] = colour(m["albedo"], mean, contrast, 0.8)
    n = renormal(m["normal"]) * 2 - 1
    n[..., 0] /= length
    m["normal"] = renormal(n * 0.5 + 0.5)
    return m


def rope(c, made_dir):
    s = ambient(c, "Rope001")                                  # real laid rope: strands run aslant
    h, w = s["albedo"].shape[:2]
    lum = s["albedo"].mean(-1)
    spectrum = np.abs(np.fft.rfft2(lum - lum.mean()))
    spectrum[:2, :2] = 0
    fy, fx = np.unravel_index(int(spectrum.argmax()), spectrum.shape)   # direction of the grooves
    fy = fy - h if fy > h // 2 else fy
    cols = np.arange(w)
    rows = (np.arange(h)[:, None] + np.round(-cols * fx * h / (fy * w)).astype(int)) % h
    s = each(s, lambda a: seamless(a[rows, cols[None, :]], w // 8, 1))    # grooves level
    m = planks(s, 1024, 4)                                     # keep only the fibre between the grooves
    m["albedo"] = colour(flatten(m["albedo"], 0.6), (156, 130, 92), 1.0, 0.9)
    return m


def log_end(c, made_dir):
    s = ambient(c, "TreeEnd003")
    solid = s["opacity"] > 0.5
    h, w = solid.shape
    ys, xs = np.nonzero(solid)
    cy, cx = ys.mean(), xs.mean()
    angles = np.linspace(-np.pi, np.pi, 721)
    radii = np.arange(0, h * 0.72)
    py = np.clip((cy + np.sin(angles)[:, None] * radii).astype(int), 0, h - 1)
    px = np.clip((cx + np.cos(angles)[:, None] * radii).astype(int), 0, w - 1)
    edge = np.array([radii[row].max() for row in solid[py, px]])      # outline of the bark at each angle
    low = np.pad(edge, 16, "wrap")
    low = np.array([low[i:i + 33].min() for i in range(len(edge))])   # stay inside the notches
    edge = np.convolve(np.pad(low, 12, "wrap"), np.ones(25) / 25, "valid") - 8
    n = 1024
    v, u = (np.mgrid[0:n, 0:n] + 0.5) / n - 0.5
    r = np.minimum(np.hypot(u, v) / 0.485, 1.0)
    a = np.arctan2(v, u)
    far = r * np.interp(a, angles, edge)                            # round the outline to the disc of the mesh
    sy = np.clip(np.round(cy + np.sin(a) * far).astype(int), 0, h - 1)
    sx = np.clip(np.round(cx + np.cos(a) * far).astype(int), 0, w - 1)
    m = {k: v_[sy, sx] for k, v_ in s.items() if k != "opacity"}
    outside = np.hypot(u, v) > 0.49                                  # never sampled by the disc: plain bark
    ring = (r > 0.96) & ~outside
    m["albedo"][outside] = m["albedo"][ring].mean(0)
    m["albedo"] = colour(flatten(m["albedo"], 0.5, 0.12), (128, 97, 68), 1.15, 0.95)
    m.setdefault("rough", np.full((n, n), 0.85, np.float32))
    return m


def wicker(c, made_dir):
    m = square(scan(c, "oak_veneer_01", "2k"), 0, 0, 1228, 1024)         # fine straight grain for thin rods
    m["albedo"] = colour(flatten(m["albedo"], 0.4), (172, 128, 74), 1.2, 0.95)
    m["rough"] = np.clip(m["rough"] * 0.5 + 0.28, 0, 1)
    return m


RECIPES = {
    "porto_bark": bark, "porto_floor_wood": floor_wood, "porto_pale_wood": pale_wood, "porto_dark_oak": dark_oak,
    "porto_stone_wall": stone_wall, "porto_dressed_stone": dressed_stone, "porto_lime_plaster": lime_plaster,
    "porto_flaking_paint": flaking_paint, "porto_coarse_cloth": coarse_cloth, "porto_wrought_iron": iron,
    "porto_terracotta": terracotta, "porto_rope": rope, "porto_log_end": log_end, "porto_wicker": wicker,
}


def save(m, base):
    u8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    u8(m["albedo"]).save(base + "_albedo.png")
    u8(renormal(m["normal"])).save(base + "_normal.png")
    u8(m["height"]).save(base + "_heightmap.png")
    blue = m.get("blue", np.zeros_like(m["ao"]))
    u8(np.stack([m["ao"], m["rough"], blue], -1)).save(base + "_orm.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("names", nargs="*", default=list(RECIPES))
    ap.add_argument("--made", required=True, help="output folder of interior_surfaces.py")
    a = ap.parse_args()
    cache = os.path.join(a.work, "scans")
    os.makedirs(cache, exist_ok=True)
    for name in a.names or RECIPES:
        save(RECIPES[name](cache, a.made), os.path.join(a.work, name))
        print(name, flush=True)


if __name__ == "__main__":
    main()
