"""Le montagne innevate attorno alle Eight Vales (concept `04-eight-vales-bambu.jpg`, `06-eight-vales-borgo.jpg`): cime
aguzze con creste e colate di neve, fianchi blu ardesia e boschi ai piedi, che escono dal mare di nuvole.

Uso:  python3 gen_mountains.py        (dopo gen_layout.py; richiede numpy, scipy e Pillow)
Scrive in assets/art/3d/environments/eight_vales/vale_mountains/ otto spicchi .glb, il colore dipinto e le normali, visti
dall'alto su un quadrato di SPAN metri. Il primo anello segue il bordo del terreno giocabile.
"""
import json
import math
import pathlib
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
from gen_vale import H_MAX, H_MIN, HALF, N  # noqa: E402

OUT = HERE.parents[2] / "assets/art/3d/environments/eight_vales/vale_mountains"
SEED = 9091
SPAN = 5200.0           # lato della tavola di colore (m)
SIDE = 4096             # e suoi pixel
REACH = 2550.0
RINGS, SIDES, SECTORS = 150, 960, 8
SEA = -70.0             # fondo delle valli, sotto le nuvole
# Cime scelte per le inquadrature: x, z, quota, raggio alla base.
PEAKS = [
    (-150, -1060, 1010, 720), (400, -1180, 840, 600), (-20, -1750, 900, 900), (720, -1500, 700, 620), (-720, -900, 640, 600),
    (1150, -760, 720, 640), (1480, -300, 640, 560), (1220, 220, 480, 470), (1700, -900, 800, 700), (1650, 700, 560, 560),
    (-900, -250, 560, 620), (-1250, -900, 820, 760), (-1050, 450, 520, 640), (-1650, 100, 760, 780), (-600, 1150, 420, 620),
    (420, 1300, 430, 600), (1100, 1250, 480, 600), (-1500, 1300, 560, 800), (0, 2000, 520, 800), (2150, 100, 760, 720),
]
SPURS = 4               # cime minori addossate a ognuna: il profilo e' una seghettatura, non un cono


def crowd():
    """Le cime scelte piu' i loro speroni."""
    rng = np.random.default_rng(SEED + 9)
    out = []
    for x, z, top, wide in PEAKS:
        out.append((x, z, top, wide * 1.18, 1.62))
        turn = rng.uniform(0, 2 * math.pi)
        for k in range(SPURS):
            a = turn + 2 * math.pi * k / SPURS + rng.uniform(-0.5, 0.5)
            far = wide * rng.uniform(0.20, 0.46)
            out.append((x + far * math.cos(a), z + far * math.sin(a), top * (0.92 - 0.75 * far / wide + rng.uniform(-0.05, 0.08)), wide * rng.uniform(0.42, 0.62), 1.45))
    return out


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Noise:
    """Rumore di gradiente periodico su 256 celle, con le derivate."""

    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        self.v = rng.uniform(-1, 1, (256, 256)).astype(np.float32)

    def __call__(self, x, z):
        i, j = np.floor(x).astype(np.int32), np.floor(z).astype(np.int32)
        f, g = (x - i).astype(np.float32), (z - j).astype(np.float32)
        u, w = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10)
        du, dw = 30 * f * f * (f * (f - 2) + 1), 30 * g * g * (g * (g - 2) + 1)
        v = self.v
        a, b, c, d = v[j & 255, i & 255], v[j & 255, (i + 1) & 255], v[(j + 1) & 255, i & 255], v[(j + 1) & 255, (i + 1) & 255]
        k1, k2, k3 = b - a, c - a, a - b - c + d
        return a + k1 * u + k2 * w + k3 * u * w, du * (k1 + k3 * w), dw * (k2 + k3 * u)


def height(x, z, octaves):
    """Quota della montagna: coni aguzzi, creste che scendono a raggiera e solchi che si approfondiscono in basso."""
    big, fine = Noise(SEED), Noise(SEED + 1)
    wx, wz = big(x / 260, z / 260)[0], big(x / 260 + 37.2, z / 260 + 11.7)[0]
    px, pz = x + wx * 70, z + wz * 70
    body = np.full(x.shape, 0.0, np.float32)
    for k, (cx, cz, top, wide, sharp) in enumerate(crowd()):
        dx, dz = px - cx, pz - cz
        d = np.hypot(dx, dz) / wide
        turn = np.arctan2(dz, dx)
        rib = 0.5 + 0.5 * np.cos(turn * (5 + k % 3) + k * 1.7 + d * 2.2 + wx * 1.4)
        d = d * (1.0 + 0.34 * (1 - rib) * smoothstep(0.02, 0.35, d))
        body = np.maximum(body, top * np.clip(1 - d, 0, 1) ** sharp)
    # Rumore a creste, smorzato dove la pendenza e' gia' forte: i solchi sembrano scavati dall'acqua.
    total, amp, freq = np.zeros(x.shape, np.float32), 1.0, 1 / 210
    gx, gz = np.zeros(x.shape, np.float32), np.zeros(x.shape, np.float32)
    ax, az = px, pz
    for _ in range(octaves):
        n, nx, nz = fine(ax * freq + 5.1, az * freq + 9.3)
        gx, gz = gx + nx * amp * 0.55, gz + nz * amp * 0.55
        total += amp * (1 - 2 * np.abs(n)) / (1 + gx * gx + gz * gz)
        ax, az = 0.8 * ax - 0.6 * az, 0.6 * ax + 0.8 * az
        amp, freq = amp * 0.5, freq * 1.93
    foot = smoothstep(20, 260, body)
    return SEA + body + total * (34 + 92 * foot)


def edge(land, x, z):
    """Quota del terreno giocabile sul punto piu' vicino del suo bordo."""
    k = np.minimum(1.0, (HALF - 3) / np.maximum(np.maximum(np.abs(x), np.abs(z)), 1e-3))
    return ndimage.map_coordinates(land, [z * k + HALF, x * k + HALF], order=1, mode="nearest")


def joined(land, x, z, octaves):
    out = np.maximum(np.abs(x), np.abs(z))
    mix = smoothstep(HALF - 24, HALF + 330, out)
    return (edge(land, x, z) - 1.5) * (1 - mix) + height(x, z, octaves) * mix + 26 * np.sin(np.pi * mix) * Noise(SEED + 3)(x / 60, z / 60)[0]


def paint(land):
    """Colore e normali visti dall'alto."""
    ax = (np.arange(SIDE, dtype=np.float32) + 0.5) / SIDE * SPAN - SPAN / 2
    h = np.empty((SIDE, SIDE), np.float32)
    rows = 512
    for r in range(0, SIDE, rows):
        X, Z = np.meshgrid(ax, ax[r:r + rows])
        h[r:r + rows] = joined(land, X, Z, 7)
    step = SPAN / SIDE
    gz, gx = np.gradient(h, step)
    size = np.sqrt(1 + gx * gx + gz * gz)
    steep = 1 - 1 / size
    rng = np.random.default_rng(SEED + 5)
    grain = ndimage.gaussian_filter(rng.standard_normal((SIDE, SIDE)).astype(np.float32), 1.2)
    grain /= grain.std()
    wash = np.asarray(Image.fromarray(rng.standard_normal((130, 130)).astype(np.float32)).resize((SIDE, SIDE), Image.BICUBIC)) * 0.8
    hollow = ndimage.gaussian_filter(h, 9) - h      # sopra zero nei solchi
    # Roccia: letti inclinati, luce calda sulle creste e viola nei solchi.
    ax2 = ax[None, :]
    beds = 0.5 + 0.5 * np.sin((h + ax2 * 0.22 + wash * 9) * 0.42)
    tone = np.clip(0.52 + 0.10 * grain + 0.16 * (beds - 0.5) - hollow * 0.035 + wash * 0.07, 0, 1)[..., None]
    rock = np.array([74, 80, 112]) * (1 - tone) + np.array([172, 170, 186]) * tone
    # Bosco: ciuffi scuri di conifere fino a una quota che cambia.
    line = 235 + wash * 42 + grain * 8
    trees = smoothstep(22, -34, h - line) * smoothstep(0.62, 0.40, steep + grain * 0.03)
    tuft = np.clip(0.5 + 0.26 * grain + wash * 0.14, 0, 1)[..., None]
    wood = np.array([38, 72, 74]) * (1 - tuft) + np.array([104, 142, 92]) * tuft
    # Neve: larga sui pianori, a lingue nei canaloni, mai sulle pareti.
    cover = smoothstep(170, 380, h + wash * 40 + hollow * 14)
    snow = smoothstep(0.0, 0.16, cover * 0.86 - steep + 0.03 * grain + np.clip(hollow, -2, 6) * 0.04)
    blue = np.clip(0.74 + 0.06 * grain - hollow * 0.055 + wash * 0.08, 0, 1)[..., None]
    white = np.array([142, 176, 228]) * (1 - blue) + np.array([252, 250, 246]) * blue
    img = rock * (1 - trees[..., None]) + wood * trees[..., None]
    img = img * (1 - snow[..., None]) + white * snow[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT / "vale_mountains_albedo.webp", quality=88, method=4)
    n = np.stack([-gx / size, -gz / size, np.ones_like(gx) / size], -1)     # x, z, su
    n = Image.fromarray(np.clip(n * 127.5 + 127.5, 0, 255).astype(np.uint8)).resize((SIDE // 2, SIDE // 2), Image.BOX)
    n.save(OUT / "vale_mountains_normal.webp", quality=88, method=4)


def write_glb(path, points, tris):
    lo, hi = points.min(0), points.max(0)
    a, b = points.astype("<f4").tobytes(), tris.astype("<u4").tobytes()
    doc = dict(
        asset=dict(version="2.0", generator="gen_mountains.py"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=path.stem)],
        meshes=[dict(name=path.stem, primitives=[dict(attributes=dict(POSITION=0), indices=1)])],
        accessors=[dict(bufferView=0, componentType=5126, count=len(points), type="VEC3", min=lo.tolist(), max=hi.tolist()),
                   dict(bufferView=1, componentType=5125, count=tris.size, type="SCALAR")],
        bufferViews=[dict(buffer=0, byteOffset=0, byteLength=len(a), target=34962), dict(buffer=0, byteOffset=len(a), byteLength=len(b), target=34963)],
        buffers=[dict(byteLength=len(a) + len(b))],
    )
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    body = a + b
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(head) + len(body)) + struct.pack("<II", len(head), 0x4E4F534A) + head
                     + struct.pack("<II", len(body), 0x004E4942) + body)


def mesh(land):
    share = np.linspace(0, 1, RINGS)
    inner = HALF - 24.0
    dist = inner + (REACH - inner) * (0.55 * share + 0.45 * share ** 2.2)
    turn = np.linspace(0, 2 * math.pi, SIDES + 1)
    way = np.stack([np.sin(turn), -np.cos(turn)], -1)
    square = way / np.abs(way).max(1, keepdims=True)
    t = smoothstep(0.0, 0.25, share)[:, None, None]
    flat = (square[None] * (1 - t) + way[None] * t) * dist[:, None, None]
    h = joined(land, flat[..., 0].astype(np.float32), flat[..., 1].astype(np.float32), 5)
    points = np.stack([flat[..., 0], h, flat[..., 1]], -1)
    wide = SIDES // SECTORS
    count = 0
    for s in range(SECTORS):
        part = points[:, s * wide:(s + 1) * wide + 1]
        r, c = part.shape[:2]
        k = np.arange(r * c).reshape(r, c)
        a, b, d, e = k[:-1, :-1], k[1:, :-1], k[:-1, 1:], k[1:, 1:]
        tris = np.concatenate([np.stack([a, d, b], -1).reshape(-1, 3), np.stack([d, e, b], -1).reshape(-1, 3)])
        flatp = part.reshape(-1, 3)
        up = np.cross(flatp[tris[0, 1]] - flatp[tris[0, 0]], flatp[tris[0, 2]] - flatp[tris[0, 0]])[1]
        if up < 0:
            tris = tris[:, ::-1]
        write_glb(OUT / f"mountains_{s}.glb", flatp, tris)
        count += len(tris)
    return count


def main():
    raw = np.fromfile(HERE / "eight_vales_height.r16", "<u2").reshape(N, N)
    land = (H_MIN + raw / 65535.0 * (H_MAX - H_MIN)).astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    print("ok:", mesh(land), "triangoli")
    paint(land)


if __name__ == "__main__":
    main()
