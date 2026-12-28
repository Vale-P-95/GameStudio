"""Beach sands of the Narrows: five tileable surfaces and the boot prints for dry and wet sand.

  python tools/art/material_maker/sand_surfaces.py <work_dir> --godot <bin> --mm <material-maker>

Grain and colour come from CC0 scans (Poly Haven); the two shapes no flat scan carries (wave
ripples, trampled sand) are Material Maker shaders. Every surface is TILE_M wide, like the sand of
the harbour's shore shader. Wetness is NOT painted here: the shore shader darkens and polishes.
Writes <work_dir>/sabbia_<name>_{colore,normali,altezza}.png and orma_{asciutta,bagnata}.png.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interior_surfaces as mm  # noqa: E402
import photo_surfaces as ps  # noqa: E402

TILE_M = 1.9
SIZE = 2048

SHAPES = mm.COMMON + """
// Wave ripples about 9 cm apart, crests along U, forking where the phase is bent hard enough.
float rip_h(vec2 uv, float wear, float s) {
    float bend = (nz_f(uv, vec2(3.0, 4.0), 3, s) - 0.5) * 2.6 + (nz_f(uv, vec2(11.0, 9.0), 3, s + 4.0) - 0.5) * 0.9;
    float p = fract(uv.y * 21.0 + bend);
    float side = p < 0.6 ? p / 0.6 : (1.0 - p) / 0.4;             // gentle up, steep down
    float crest = smoothstep(0.0, 1.0, side);
    float amp = 0.55 + 0.75 * nz_f(uv, vec2(5.0), 3, s + 8.0);    // flattened patches
    return 0.3 + 0.55 * crest * amp * (1.0 - 0.6 * wear) + (nz_f(uv, vec2(40.0), 3, s + 12.0) - 0.5) * 0.08;
}
vec3 rip_c(vec2 uv, float wear, float s) { return vec3(rip_h(uv, wear, s)); }
float rip_r(vec2 uv, float wear, float s) { return 0.9; }
// Trampled sand: overlapping boot-sized hollows with a pushed-up rim, and loose clods.
float trm_h(vec2 uv, float wear, float s) {
    float h = 0.55 + (nz_f(uv, vec2(4.0), 4, s) - 0.5) * 0.35;
    const float N = 9.0;                                          // cells of 21 cm
    vec2 p = uv * N;
    for (int k = 0; k < 2; k++) {
        vec2 q = p + float(k) * vec2(0.5, 0.37);
        vec2 i = floor(q);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
            vec2 c = i + vec2(x, y); vec2 w = mod(c, N); float se = s + float(k) * 17.0;
            if (nz_h(w, se + 1.0) > 0.85 * wear + 0.1) continue;
            vec2 o = c + vec2(nz_h(w, se + 2.0), nz_h(w, se + 3.0));
            float a = nz_h(w, se + 5.0) * 6.2832;
            vec2 d = mat2(vec2(cos(a), -sin(a)), vec2(sin(a), cos(a))) * (q - o);
            d += (vec2(nz_f(uv, vec2(30.0), 3, se), nz_f(uv, vec2(30.0), 3, se + 9.0)) - 0.5) * 0.22;
            float r = length(d / vec2(0.62, 0.30));
            float deep = 0.14 + 0.2 * nz_h(w, se + 7.0);
            float press = smoothstep(0.55, 0.0, d.x / 0.62);      // the toe digs, the heel drags
            h -= deep * (1.0 - smoothstep(0.45, 1.05, r)) * (0.6 + 0.4 * press);
            h += deep * 0.38 * exp(-pow((r - 1.15) / 0.22, 2.0));
        }
    }
    h += (nz_f(uv, vec2(55.0), 3, s + 31.0) - 0.5) * 0.09;
    vec3 clod = nz_cell(uv + nz_w(uv, 40.0, s), vec2(70.0), s + 41.0);
    h += step(0.82, clod.z) * (1.0 - smoothstep(0.15, 0.45, clod.x)) * 0.06;
    return clamp(h, 0.0, 1.0);
}
vec3 trm_c(vec2 uv, float wear, float s) { return vec3(trm_h(uv, wear, s)); }
float trm_r(vec2 uv, float wear, float s) { return 0.92; }
"""
# glsl, prefix, relief (m), wear, seed, tile (m), export size, mask
MADE = {"sand_ripples": (SHAPES, "rip", 0.016, 0.15, 7, TILE_M, SIZE, None),
        "sand_trampled": (SHAPES, "trm", 0.09, 0.7, 13, TILE_M, SIZE, None)}


def grown(maps, scan_m, seed=0):
    """A scan scan_m wide brought to TILE_M at SIZE: cut if wider, tiled and cut if narrower."""
    px = maps["albedo"].shape[0]
    side = int(round(px * TILE_M / scan_m))
    if side > px:
        reps = int(np.ceil(side / px))
        maps = ps.each(maps, lambda a: np.tile(a, (reps, reps, 1) if a.ndim == 3 else (reps, reps)))
    return ps.square(maps, seed, seed, side, SIZE)


def shape(work, name):
    load = lambda k, mode: np.asarray(Image.open(os.path.join(work, "%s_%s.png" % (name, k))).convert(mode), np.float32) / 255.0
    return {"normal": ps.resize(load("normal", "RGB"), SIZE, SIZE), "height": ps.resize(load("heightmap", "L"), SIZE, SIZE)}


def softened(normal, amount):
    flat = np.zeros_like(normal) + np.array((0.5, 0.5, 1.0), np.float32)
    return ps.mix_normals(flat, normal, amount)


def dimples(seed):
    """Soft rounded hollows and heaps a few centimetres wide, tileable, height 0..1."""
    white = np.random.default_rng(seed).random((SIZE, SIZE)).astype(np.float32) - 0.5
    broad = ps.blurred(white, 0.045 / TILE_M) - ps.blurred(white, 0.14 / TILE_M)
    small = ps.blurred(white, 0.014 / TILE_M) - ps.blurred(white, 0.04 / TILE_M)
    h = broad / broad.std() * 0.11 + small / small.std() * 0.045
    return np.clip(0.5 + h, 0, 1)


def normals_of(height, relief_m):
    """OpenGL normals of a periodic height map whose 0..1 spans relief_m metres."""
    step = TILE_M / SIZE
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * relief_m / (2 * step)
    dy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * relief_m / (2 * step)
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1)
    return (n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5).astype(np.float32)


def strew(albedo, count, seed):
    """Whole shells and small pebbles lying on sand, tileable: (albedo, height 0..1 over 8 mm)."""
    rng = np.random.default_rng(seed)
    albedo = albedo.copy()
    height = np.zeros((SIZE, SIZE), np.float32)
    drift = ps.blurred(rng.random((SIZE, SIZE)).astype(np.float32), 0.07 / TILE_M)
    drift = (drift - drift.mean()) / drift.std()
    colours = [(62, 60, 66), (188, 174, 150), (170, 160, 148), (104, 102, 98)]  # mussel, cockle, shard, pebble
    cm = SIZE / (TILE_M * 100)
    placed = 0
    while placed < count:
        cx, cy = rng.integers(SIZE, size=2)
        if rng.random() > 0.25 + 0.75 * smooth(drift[cy, cx], -0.5, 1.2):
            continue
        placed += 1
        kind = rng.choice(4, p=(0.22, 0.26, 0.3, 0.22))
        big = rng.uniform(0.55, 1.0) ** 1.5
        a, b = {0: (2.6, 1.15), 1: (1.7, 1.5), 2: (1.2, 0.8), 3: (1.3, 0.9)}[kind]
        a, b = a * big * cm + 2, b * big * cm + 2
        r = int(a * 1.5) + 3
        y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        t = rng.uniform(0, 2 * np.pi)
        u, v = x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t)
        if kind == 0:                                  # pointed at the hinge, round at the other end
            q = np.hypot(u / a, v / (b * np.clip(0.62 + 0.5 * u / a, 0.12, 1)))
            tone = 1 + 0.22 * np.sin(np.hypot(u + a, v) / (1.6 * cm) * 9) + 0.35 * smooth(q, 0.7, 1.0)
        elif kind == 1:                                # fan with ribs from the hinge
            q = np.hypot(u / a, v / b)
            ray = np.arctan2(v, u + a * 1.05)
            tone = 1 + 0.2 * np.sin(ray * 26) + 0.08 * np.sin(np.hypot(u + a, v) / cm * 8)
        else:
            wob = 1 + (0.28 if kind == 2 else 0.08) * np.sin(np.arctan2(v, u) * 3 + rng.uniform(0, 6))
            q = np.hypot(u / a, v / b) / wob
            tone = 1 + rng.uniform(-0.12, 0.12) + (rng.random(u.shape).astype(np.float32) - 0.5) * 0.18
        inside = smooth(q, 1.04, 0.9)
        halo = smooth(q, 1.5, 1.0) * (1 - inside)
        rows, cols = (np.arange(-r, r + 1) + cy) % SIZE, (np.arange(-r, r + 1) + cx) % SIZE
        ix = np.ix_(rows, cols)
        col = np.array(colours[kind], np.float32) / 255 * rng.uniform(0.85, 1.15)
        ground = albedo[ix] * (1 - 0.22 * halo[..., None])
        albedo[ix] = np.clip(ground * (1 - inside[..., None]) + col * tone[..., None] * inside[..., None], 0, 1)
        dome = np.sqrt(np.clip(1 - q * q, 0, 1)) * (0.45 + 0.5 * big) * (1 + (tone - 1) * 0.5 * (kind == 1))
        height[ix] = np.maximum(height[ix], dome * inside)
    return albedo.astype(np.float32), np.clip(height, 0, 1)


def toned(albedo, mean, contrast=1.0):
    return ps.colour(ps.flatten(albedo, 0.7, 0.06), mean, contrast, 0.85)


def surfaces(work, cache):
    damp = grown(ps.scan(cache, "damp_beach_sand"), 2.0)
    shells = grown(ps.scan(cache, "shell_floor_01"), 3.0)
    grain = grown(ps.scan(cache, "sand_03"), 2.0, 700)

    soft = dimples(11)                                                # wind-blown, trodden-over dry sand
    dry = {"albedo": toned(damp["albedo"] * 0.5 + grain["albedo"] * 0.5, (150, 139, 122), 0.9),
           "normal": ps.mix_normals(normals_of(soft, 0.028), softened(grain["normal"], 0.95), 1.3), "height": soft}
    yield "asciutta", dry

    packed = dict(damp)
    packed["albedo"] = toned(damp["albedo"], (116, 107, 93))
    packed["normal"] = ps.mix_normals(damp["normal"], grain["normal"], 0.5)
    yield "compatta", packed

    rip = shape(work, "sand_ripples")
    dust = np.clip((0.55 - rip["height"]) * 2.2, 0, 1)[..., None]      # crushed shell and weed in the troughs
    speck = np.clip((grain["albedo"].mean(-1, keepdims=True) - grain["albedo"].mean()) * 8, -1, 1)
    yield "increspata", {"albedo": np.clip(packed["albedo"] * (1 - dust * (0.16 + 0.12 * speck)), 0, 1),
                         "normal": ps.mix_normals(rip["normal"], packed["normal"], 0.8), "height": rip["height"]}

    grit = toned(shells["albedo"], (132, 122, 108), 1.0)
    band = np.clip(ps.blurred(np.random.default_rng(3).random((SIZE, SIZE)).astype(np.float32), 0.06 / TILE_M), 0, 1)
    band = smooth((band - band.mean()) / band.std(), -0.4, 1.4)[..., None]   # shell grit gathers in drifts
    base = packed["albedo"] * (1 - 0.6 * band) + grit * 0.6 * band
    albedo, height = strew(base, 520, 17)
    mixed = {"albedo": albedo, "height": height,
             "normal": ps.mix_normals(normals_of(height, 0.008), softened(shells["normal"], 0.3), 1.0)}
    yield "conchiglie", mixed

    tr = shape(work, "sand_trampled")
    deep = np.clip((0.45 - tr["height"]) * 2.5, 0, 1)[..., None]       # damper sand turned up in the hollows
    yield "smossa", {"albedo": np.clip(dry["albedo"] * (1 - 0.18 * deep), 0, 1),
                     "normal": ps.mix_normals(softened(tr["normal"], 0.65), dry["normal"], 0.8), "height": tr["height"]}


def boot(px, py):
    """Signed distance (m) to the leather sole of a right 29 cm boot (mirror it for the left one), toes towards +y, and its hobnails."""
    def pill(x, y, a, b, r):
        return np.hypot(x, y - np.clip(y, a, b)) - r
    bend = -0.012 * np.clip((py + 0.02) / 0.15, 0, 1)
    t = np.clip((py + 0.05) / 0.1, 0, 1)
    half = 0.036 + 0.015 * t * t * (3 - 2 * t)
    sole = pill(px - bend, py, -0.018, 0.096, half)
    heel = pill(px, py, -0.108, -0.094, 0.037)
    nails = np.zeros(px.shape, bool)                                  # a few hobnails round sole and heel
    for t in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        nx, ny = bend + 0.034 * np.cos(t), 0.042 + 0.078 * np.sin(t)
        nails |= np.hypot(px - nx, py - ny) < 0.0045
    for t in np.linspace(0, 2 * np.pi, 7, endpoint=False):
        nails |= np.hypot(px - 0.022 * np.cos(t), py + 0.101 - 0.026 * np.sin(t)) < 0.0045
    arch = np.hypot(px + 0.078, py + 0.038) - 0.052                   # the waist, on the inner side only
    return np.maximum(np.minimum(sole, heel), -arch), nails


def smooth(v, lo, hi):
    t = np.clip((v - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def prints(work):
    """R = height around 0.5 (below: pressed, above: pushed up), G = how much sand was broken."""
    w, h = 256, 512
    x, y = np.meshgrid((np.arange(w) + 0.5) / w * 0.22 - 0.11, 0.22 - (np.arange(h) + 0.5) / h * 0.44)
    rng = np.random.default_rng(5)

    def noise(cells):
        small = rng.random((cells * 2, cells)).astype(np.float32)
        return ps.resize(small, w, h) - 0.5

    d, nails = boot(x, y)
    # dry sand slumps to its angle of rest: soft wide walls, no nails, a low rim of spilled grains
    ragged = d + noise(7) * 0.01
    dry = -(1 - smooth(ragged, -0.028, 0.022)) * (0.78 + 0.35 * noise(5))
    dry += 0.24 * np.exp(-((ragged - 0.03) / 0.016) ** 2) * (1 + noise(9))
    broken_dry = 1 - smooth(ragged, 0.0, 0.045)
    # damp sand holds: steep walls, the flat sole with its nails, a thin cracked lip
    edge = d + noise(30) * 0.0025
    wet = -(1 - smooth(edge, -0.016, 0.008)) * (0.72 + 0.2 * smooth(y, -0.1, 0.12) + 0.2 * (nails & (d < -0.006)))
    wet += 0.07 * np.exp(-((edge - 0.014) / 0.008) ** 2) * (0.8 + noise(12))
    broken_wet = (1 - smooth(edge, -0.002, 0.012)) * 0.6
    for name, height, broken in (("asciutta", dry, broken_dry), ("bagnata", wet, broken_wet)):
        out = np.stack([np.clip(0.5 + height * 0.5, 0, 1), broken, np.zeros_like(height)], -1)
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(os.path.join(work, "orma_%s.png" % name))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    ap.add_argument("--mm", help="Material Maker folder: re-make ripples and trampled shapes with it")
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    cache = os.path.join(work, "scans")
    os.makedirs(cache, exist_ok=True)
    if a.mm:
        mm.SPECS.update(MADE)
        sys.argv = ["interior_surfaces", work, "--godot", a.godot, "--mm", a.mm] + list(MADE)
        mm.main()
    u8 = lambda v: Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8))
    for name, m in surfaces(work, cache):
        base = os.path.join(work, "sabbia_" + name)
        u8(m["albedo"]).save(base + "_colore.png")
        u8(ps.renormal(m["normal"])).save(base + "_normali.png")
        u8(m["height"]).save(base + "_altezza.png")
        print(name, "mean", (m["albedo"].mean((0, 1)) * 255).round(0), flush=True)
    prints(work)


if __name__ == "__main__":
    main()
