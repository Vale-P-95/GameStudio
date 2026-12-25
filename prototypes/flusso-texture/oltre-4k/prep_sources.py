# PROTOTYPE - NOT FOR PRODUCTION
"""Cut three 256x256 base samples from the game's textures (git-lfs objects) into /tmp/oltre4k/.
Run: python3 -I prep_sources.py <repo root>. Read only on the repo."""
import io, json, os, struct, sys
import numpy as np
from PIL import Image, ImageFilter

repo, out = sys.argv[1], "/tmp/oltre4k"
os.makedirs(out, exist_ok=True)
ENV = "assets/art/3d/environments/"


def resolve(path):
    path = os.path.join(repo, path)
    head = open(path, "rb").read(200)
    if head.startswith(b"version https://git-lfs"):
        oid = head.split(b"oid sha256:")[1][:64].decode()
        return os.path.join(repo, ".git/lfs/objects", oid[:2], oid[2:4], oid)
    return path


def glb_image(path, name):
    data = open(resolve(path), "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + size])
    for img in doc["images"]:
        if img.get("name") == name:
            view = doc["bufferViews"][img["bufferView"]]
            start = 28 + size + view.get("byteOffset", 0)
            return Image.open(io.BytesIO(data[start:start + view["byteLength"]])).convert("RGB")
    raise KeyError(name)


def save(mat, albedo, normal, rough, mask):
    albedo.save(f"{out}/{mat}_albedo.png")
    normal.save(f"{out}/{mat}_normal.png")
    Image.merge("RGB", (rough, mask, mask)).save(f"{out}/{mat}_surface.png")


flat = Image.new("RGB", (256, 256), (128, 128, 255))
full = Image.new("L", (256, 256), 255)

# Masonry: village kit, a stone block with its joint. Relief and ORM are half resolution.
kit = ENV + "hollow_plains/"
box = (128, 1150, 384, 1406)   # one tile of the atlas, no border crossing
half = tuple(v / 2 for v in box)
stone = Image.open(resolve(kit + "hp_village_kit/hp_village_kit_albedo.png")).convert("RGB").crop(box)
relief = Image.open(resolve(kit + "hp_village_kit/hp_village_kit_relief.png")).convert("RGB")
orm = Image.open(resolve(kit + "hp_house_kit/hp_house_kit_orm.png")).convert("RGB")
save("stone", stone, relief.resize((256, 256), Image.BICUBIC, box=half),
     orm.resize((256, 256), Image.BICUBIC, box=half).getchannel("G"), full)

# Bark: fallen cedar log.
log = ENV + "cedar_deep/cedar_deep_fallen_log/cedar_deep_fallen_log.glb"
box = (1960, 2300, 2216, 2556)
save("bark", glb_image(log, "T_Cedar_Deep_Fallen_Log_BC").crop(box),
     glb_image(log, "T_Cedar_Deep_Fallen_Log_N").crop(box),
     glb_image(log, "T_Cedar_Deep_Fallen_Log_AO-T_Cedar_Deep_Fallen_Log_R").crop(box).getchannel("G"), full)

# Cloth: Wren's jacket (cold outfit). No normal map in the game; mask = blue-grey cloth.
wren = Image.open(resolve("assets/art/3d/characters/wren/outfits/T_Wren_BC_cold.png")).convert("RGB")
jacket = wren.crop((36, 236, 292, 492))
rgb = np.asarray(jacket, np.float32)
mask = Image.fromarray((np.clip((rgb[..., 2] - rgb[..., 0] + 6) / 24, 0, 1) * 255).astype(np.uint8))
mask = mask.filter(ImageFilter.GaussianBlur(2.0))  # paint specks are not holes in the weave
save("cloth", jacket, flat, Image.new("L", (256, 256), 225), mask)

# ---- Exemplars: height and tone taken from the same painted materials, played back 8 to 16 times smaller.
N = 256
fy, fx = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N), indexing="ij")


def periodic(a, edge=32):
    """Cross-fades the last rows and columns of an (N + edge) square into the first ones."""
    w = np.linspace(0, 1, edge)
    w = w * w * (3 - 2 * w)
    a = a.copy()
    a[:edge] = a[:edge] * w[:, None] + a[N:N + edge] * (1 - w[:, None])
    a = a[:N]
    a[:, :edge] = a[:, :edge] * w + a[:, N:N + edge] * (1 - w)
    return a[:, :N]


def highpass(a, wavelength):
    f2 = fx ** 2 + fy ** 2
    return np.fft.ifft2(np.fft.fft2(a) * (1 - np.exp(-f2 * wavelength ** 2 * 2))).real


def isotropic(a):
    """Divides out the angular bias of the spectrum: the drip lines of the painted block would
    otherwise show the random rotation of each patch."""
    F, r = np.fft.fft2(a), np.hypot(fx, fy)
    ring = (r * N).astype(int)
    angle = np.arctan2(fy, fx) % np.pi
    sector = np.minimum((angle / np.pi * 18).astype(int), 17)
    P = np.abs(F) ** 2
    mean = (np.bincount(ring.ravel(), P.ravel()) / np.maximum(np.bincount(ring.ravel()), 1))[ring]
    key = (ring // 6) * 18 + sector
    local = (np.bincount(key.ravel(), P.ravel()) / np.maximum(np.bincount(key.ravel()), 1))[key]
    ref = (np.bincount(key.ravel(), mean.ravel()) / np.maximum(np.bincount(key.ravel()), 1))[key]
    gain = np.sqrt(ref / (local + 1e-20))
    axis = np.minimum(np.abs(fx), np.abs(fy)) * N < 2.5  # exact vertical and horizontal lines
    gain = np.where(axis & (r * N > 5), np.minimum(gain, 1) * 0.25, np.minimum(gain, 1.5))
    return np.fft.ifft2(F * gain).real


def height_from_normal(img):
    """Frankot-Chellappa: the least squares height whose gradient is the normal map's."""
    n = np.asarray(img, np.float64) / 127.5 - 1
    p = periodic(-n[..., 0] / np.maximum(n[..., 2], 0.3))
    q = periodic(n[..., 1] / np.maximum(n[..., 2], 0.3))
    u, v = 2j * np.pi * fx, 2j * np.pi * fy
    d = np.abs(u) ** 2 + np.abs(v) ** 2
    d[0, 0] = 1
    return np.fft.ifft2((np.conj(u) * np.fft.fft2(p) + np.conj(v) * np.fft.fft2(q)) / d).real


def log_luma(img):
    c = (np.asarray(img, np.float64) / 255) ** 2.2
    return np.log(c @ [0.2126, 0.7152, 0.0722] + 0.01)


def gaussianise(a):
    """Returns (values mapped to a unit Gaussian by rank, inverse histogram with 256 entries)."""
    order = np.argsort(a, axis=None, kind="stable")
    u = (np.arange(a.size) + 0.5) / a.size
    g = np.empty(a.size)
    g[order] = np.log(u / (1 - u)) / 1.702  # logistic fit of the normal, inverted in the shader
    k = np.linspace(0, a.size - 1, 256).round().astype(int)
    return g.reshape(a.shape), a.flat[order][k]


def scaled(a, rms):
    a = a - a.mean()
    return a * rms / a.std()


W = N + 32
bark = glb_image(log, "T_Cedar_Deep_Fallen_Log_BC")
strip = bark.crop((1940, 2000, 1940 + 300, 2000 + 600)).resize((W, W), Image.LANCZOS).transpose(Image.ROTATE_90)
paint = periodic(log_luma(strip))
wood_h = scaled(highpass(paint, 50), 0.20)           # dark paint = deep furrow, millimetres rms
wood_t = scaled(highpass(paint, 40), 0.055)

face = (20, 575, 20 + 190, 575 + 190)                 # inside of one block, away from the mortar
rel = Image.open(resolve(kit + "hp_village_kit/hp_village_kit_relief.png")).convert("RGB")
rel = rel.crop(face).resize((W, W), Image.BICUBIC)
alb = Image.open(resolve(kit + "hp_village_kit/hp_village_kit_albedo.png")).convert("RGB")
alb = alb.crop(tuple(2 * v for v in face)).resize((W, W), Image.LANCZOS)
stone_h = scaled(isotropic(highpass(height_from_normal(rel), 70)), 0.20)
stone_t = scaled(isotropic(highpass(periodic(log_luma(alb)), 40)), 0.05)

ex, lut = np.zeros((2, N, N, 4), np.float32), np.zeros((2 * N, 4), np.float32)
for cls, pair in enumerate([(wood_h, wood_t), (stone_h, stone_t)]):
    for ch, field in enumerate(pair):
        ex[cls, ..., ch], lut[cls * N:cls * N + N, ch] = gaussianise(field)
ex.tofile(f"{out}/exemplars.bin")
lut.tofile(f"{out}/histograms.bin")
Image.fromarray(np.concatenate([np.clip(128 + 45 * ex[c, ..., h], 0, 255) for c in (0, 1) for h in (0, 1)], 1).astype(np.uint8)).save(f"{out}/exemplars.png")
print("ok", out)
