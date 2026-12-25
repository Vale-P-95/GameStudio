# PROTOTYPE - NOT FOR PRODUCTION
"""Second round: chord fields of a crown, from voxels small enough to see its clumps.

tau(w) = s + sqrt(s^2 + q^2), s = d.w (light_path_v2, path_chord). Four bytes per vertex, plus one
for the way out in COLOR.a, as in the first round. The game builds its trees in Python (Blender):
so does this, with rays through the real cards to tell the truth.
Usage: python3 bake_2.py [--study] oak alder      Needs numpy, scipy, pillow, embreex.
"""
import json, struct, sys, time
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh

RANGE = 8.0
REACH_RANGE = 10.0
ALPHA_CUT = 0.45
EXIT_DEPTH = 0.12
# Optical depth of a real crown, straight up: G (0.5) x leaf area index of a single crown x
# clumping index of broad leaves (about 0.7). One pair per species, never per shot.
#          leaf area index, clumping index
SPECIES = {"oak": (4.0, 0.67), "alder": (2.8, 0.65)}


def sphere(half):
    i = np.arange(half) + 0.5
    y, a = 1 - 2 * i / half, i * 2.399963
    r = np.sqrt(1 - y * y)
    d = np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)
    return np.concatenate([d, -d])


DIRS = sphere(72)
# The sun goes from 11 to 62 degrees: those directions rule the fit. The rest is for the sky.
WEIGHT = np.where(DIRS[:, 1] > 0.88, 0.5, np.where(DIRS[:, 1] > 0.10, 1.0, np.where(DIRS[:, 1] > -0.2, 0.4, 0.12)))


def load(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, blob = json.loads(b[20:20 + n]), b[28 + n:]
    kinds = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
    wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def read(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, kinds[a["componentType"]], a["count"] * wide[a["type"]], at).reshape(a["count"], -1)

    for mesh in j["meshes"]:
        for p in mesh["primitives"]:
            if j["materials"][p["material"]]["name"] == "leaves":
                return (read(p["attributes"]["POSITION"]).astype(float), read(p["attributes"]["TEXCOORD_0"]).astype(float),
                        read(p["indices"]).reshape(-1, 3).astype(int))


class Crown:
    def __init__(self, model, atlas, voxel):
        self.v, self.uv, self.f = load(f"tmp_assets/{model}_LOD0.glb")
        self.alpha = np.asarray(Image.open(f"tmp_assets/tree_{atlas}_leaves.png").convert("RGBA"))[..., 3] / 255.0
        self.voxel = voxel
        self.low = self.v.min(0) - 2 * voxel
        self.size = np.ceil((self.v.max(0) + 2 * voxel - self.low) / voxel).astype(int) + 1
        a, b, c = (self.v[self.f[:, k]] for k in range(3))
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
        k = 12
        g = (np.arange(k) + 0.5) / k
        u, w = (x.ravel() for x in np.meshgrid(g, g))
        flip = u + w > 1
        u, w = np.where(flip, 1 - u, u), np.where(flip, 1 - w, w)
        bar = np.stack([1 - u - w, u, w], 1)
        at = np.einsum("sk,fkx->fsx", bar, np.stack([a, b, c], 1)).reshape(-1, 3)
        tex = np.einsum("sk,fkx->fsx", bar, self.uv[self.f]).reshape(-1, 2)
        share = np.repeat(area / k / k, k * k)
        on = self.opaque(tex)
        self.leaf_points, self.leaf_area = at[on], share[on].sum()
        self.point_share = share[on]
        p = (at[on] - self.low) / voxel
        cell, t = np.floor(p).astype(int), p % 1.0
        grid = np.zeros(self.size)
        for o in np.ndindex(2, 2, 2):
            part = np.prod(np.where(np.array(o) == 1, t, 1 - t), axis=1)
            np.add.at(grid, tuple((cell + o).T), share[on] * part / voxel ** 3)
        self.density, self.scale = grid, 1.0
        self.scene = rtcs.EmbreeScene()
        TriangleMesh(self.scene, self.v[self.f].astype(np.float32))

    def opaque(self, uv):
        h, w = self.alpha.shape
        x, y = np.clip((uv * (w, h)).astype(int), 0, (w - 1, h - 1)).T
        return self.alpha[y, x] > ALPHA_CUT

    def march(self, points, dirs, reach=False):
        """Optical depth of every point in every direction (and metres to the last leaves)."""
        step = self.voxel * 0.8
        steps = int(np.linalg.norm((self.size - 1) * self.voxel) * 0.85 / step)
        t = (np.arange(steps) + 0.5) * step
        tau, out = np.empty((len(points), len(dirs)), np.float32), np.zeros((len(points), len(dirs)), np.float32)
        for k, w in enumerate(dirs):
            at = (points[:, None, :] + w * t[None, :, None] - self.low) / self.voxel
            d = map_coordinates(self.density.astype(np.float32), at.reshape(-1, 3).T, order=1).reshape(len(points), steps)
            tau[:, k] = d.sum(1) * 0.5 * step * self.scale
            if reach:
                rest = np.cumsum(d[:, ::-1], 1)[:, ::-1] * 0.5 * step * self.scale
                out[:, k] = (rest > EXIT_DEPTH).sum(1) * step
        return (tau, out) if reach else tau

    def rays(self, start, way):
        """True where no painted leaf stands between a point and the open air."""
        start, clear, live = start.astype(np.float32).copy(), np.ones(len(start), bool), np.arange(len(start))
        way = way.astype(np.float32)
        for _ in range(60):
            if not len(live):
                break
            hit = self.scene.run(start[live], way[live], output=1)
            got = hit["primID"] >= 0
            live, prim, u, v, far = live[got], hit["primID"][got], hit["u"][got], hit["v"][got], hit["tfar"][got]
            uv = self.uv[self.f[prim]]
            tex = uv[:, 0] * (1 - u - v)[:, None] + uv[:, 1] * u[:, None] + uv[:, 2] * v[:, None]
            stop = self.opaque(tex)
            clear[live[stop]] = False
            start[live] += way[live] * (far + 0.004)[:, None]
            live = live[~stop]
        return clear

    def light(self, points, dirs, rng, rays=24, blur=0.12):
        """Share of rays that get out: the truth for a leaf and its neighbours."""
        p = np.repeat(points, rays, 0) + rng.normal(0, blur, (len(points) * rays, 3))
        d = np.repeat(dirs, rays, 0) + rng.normal(0, 0.05, (len(points) * rays, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        return self.rays(p + d * 0.02, d).reshape(-1, rays).mean(1)

    def leaves(self, n, rng):
        return self.leaf_points[rng.choice(len(self.leaf_points), n, p=self.point_share / self.point_share.sum())]

    def calibrate(self, rng):
        """The voxels of the cards to the light of the rays: one factor, by bisection."""
        p, w = self.leaves(3000, rng), DIRS[rng.choice(np.flatnonzero(DIRS[:, 1] > 0.1), 3000)]
        truth = self.light(p, w, rng).mean()
        tau = np.empty(len(p))
        for d in np.unique(w, axis=0):
            m = (w == d).all(1)
            tau[m] = self.march(p[m], d[None])[:, 0]
        low, high = 0.05, 3.0
        for _ in range(30):
            mid = (low + high) / 2
            low, high = (mid, high) if np.exp(-tau * mid).mean() > truth else (low, mid)
        self.scale *= mid
        return truth

    def across(self):
        """Depth straight up, mean over the ground the crown covers: what a forester measures."""
        column = self.density.sum(1) * 0.5 * self.voxel * self.scale
        return float(column[column > 0.05].mean())


def chord(f, d):
    s = f[:, :3] @ d.T
    return s + np.sqrt(s * s + f[:, 3:4] ** 2)


def fit_chord(tau, weight=WEIGHT, steps=14):
    """Closed form of the two ends of a chord, then Gauss-Newton on the light, exp(-tau)."""
    half = len(DIRS) // 2
    a, b = tau[:, :half], tau[:, half:]
    f = np.concatenate([np.linalg.lstsq(2 * DIRS[:half], (a - b).T, rcond=None)[0].T,
                        np.sqrt(np.maximum((a * b).mean(1), 2.5e-3))[:, None]], 1)
    t, lam = np.exp(-tau), np.full(len(tau), 1e-2)
    err = (weight * (np.exp(-chord(f, DIRS)) - t) ** 2).sum(1)
    for _ in range(steps):
        s = f[:, :3] @ DIRS.T
        h = np.sqrt(s * s + f[:, 3:4] ** 2)
        e = np.exp(-s - h)
        J = -e[..., None] * np.concatenate([DIRS[None] * (1 + s / h)[..., None], (f[:, 3:4] / h)[..., None]], 2)
        A = np.einsum("nki,k,nkj->nij", J, weight, J) + lam[:, None, None] * np.eye(4)
        g = f - np.linalg.solve(A, np.einsum("nki,k,nk->ni", J, weight, e - t)[..., None])[..., 0]
        g[:, 3] = np.clip(np.abs(g[:, 3]), 0.02, RANGE)
        g[:, :3] = np.clip(g[:, :3], -RANGE, RANGE)
        new = (weight * (np.exp(-chord(g, DIRS)) - t) ** 2).sum(1)
        ok = new < err
        f[ok], err[ok] = g[ok], new[ok]
        lam = np.where(ok, lam * 0.3, lam * 6)
    return f


def pack(f):
    v = np.sign(f[:, :3]) * np.sqrt(np.clip(abs(f[:, :3]) / RANGE, 0, 1))
    return np.concatenate([np.round((v * 0.5 + 0.5) * 254), np.round(np.sqrt(np.clip(f[:, 3:4] / RANGE, 0, 1)) * 255)], 1).astype(np.uint8)


def unpack(b):
    v = b[:, :3] / 127.0 - 1
    return np.concatenate([v * abs(v), (b[:, 3:4] / 255.0) ** 2], 1) * RANGE


def anchors(v, f, pull):
    """A corner of a card reads the crown a little toward the middle of its card: the corners of
    the large far cards stick out where no leaf grows."""
    card = np.arange(len(v))
    while True:
        low = card[f].min(1)
        new = card.copy()
        np.minimum.at(new, f.ravel(), np.repeat(low, 3))
        if (new == card).all():
            break
        card = new
    n = np.bincount(card, minlength=len(v))
    mid = np.stack([np.bincount(card, v[:, k], len(v)) for k in range(3)], 1) / np.maximum(n, 1)[:, None]
    return v + (mid[card] - v) * pull


def mean_light(v, f, field):
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    up = DIRS[DIRS[:, 1] > 0.05]
    return float((np.exp(-chord(field[f].mean(1), up)).mean(1) * area).sum() / area.sum())


def bake(model, atlas):
    start, rng = time.time(), np.random.default_rng(5)
    crown = Crown(model, atlas, 0.22)
    truth = crown.calibrate(rng)
    cards = crown.across()
    lai, clump = SPECIES[atlas]
    # Never above 1: the gaps one can see through the cards are really there.
    omega = min(0.5 * lai * clump / cards, 1.0)
    print(f"{model}: grid {crown.size}, leaf area {crown.leaf_area:.0f} m2, light on a leaf by rays {truth:.3f}")
    print(f"  depth across: cards {cards:.2f}, real tree {0.5 * lai * clump:.2f}, factor {omega:.2f}")
    crown.scale *= omega
    target = None
    with open(f"fields/{model}.chord", "wb") as file:
        for level in range(3):
            v, _, f = load(f"tmp_assets/{model}_LOD{level}.glb")
            p = anchors(v, f, (0.25, 0.5, 0.5)[level])
            tau, out = crown.march(p, DIRS, True)
            field = fit_chord(tau)
            up = DIRS[:, 1] > 0.05
            raw, times = mean_light(v, f, field), 1.0
            if target is None:
                target = raw
            else:
                low, high = 0.4, 3.0
                for _ in range(20):
                    times = (low + high) / 2
                    low, high = (times, high) if mean_light(v, f, field * times) > target else (low, times)
                field = field * times
            ratio = np.quantile(out[:, up] / np.maximum(chord(field, DIRS[up]), 0.10), 0.85, axis=1)
            packed = pack(field)
            err = np.exp(-chord(unpack(packed), DIRS[up])) - np.exp(-tau[:, up] * times)
            file.write(struct.pack("<I", len(v)))
            file.write(packed.tobytes())
            file.write(np.clip(np.ceil(ratio / REACH_RANGE * 255), 0, 255).astype(np.uint8).tobytes())
            print(f"  level {level}: {len(v)} vertices, mean light {raw:.3f} -> {mean_light(v, f, unpack(packed)):.3f}"
                  f" (depth x {times:.2f}), rms against the march {np.sqrt((err ** 2).mean()):.3f}, largest {abs(field).max():.1f}")
    print(f"  {time.time() - start:.0f} s")


def study(model, atlas):
    """Voxel size and form of the field, judged on the light by rays through the cards."""
    for voxel in (0.4, 0.3, 0.22, 0.16):
        rng = np.random.default_rng(5)
        crown = Crown(model, atlas, voxel)
        crown.calibrate(rng)
        p = crown.leaves(500, rng)
        tau = crown.march(p, DIRS)
        up = np.flatnonzero((DIRS[:, 1] > 0.1) & (DIRS[:, 1] < 0.9))
        row = []
        B = np.concatenate([DIRS, np.ones((len(DIRS), 1))], 1)
        l1 = np.maximum(np.linalg.lstsq(B * WEIGHT[:, None] ** 0.5, (tau * WEIGHT ** 0.5).T, rcond=None)[0].T @ B.T, 0)
        c = chord(fit_chord(tau), DIRS)
        flat = np.repeat(-np.log(np.average(np.exp(-tau), axis=1, weights=WEIGHT))[:, None], len(DIRS), 1)
        pick = rng.choice(up, 500)
        n = np.arange(500)
        ray = crown.light(p, DIRS[pick], rng, 96)
        for name, m in (("march", tau), ("chord", c), ("L1", l1), ("one number", flat)):
            row.append(f"{name} {np.sqrt(((np.exp(-m[n, pick]) - ray) ** 2).mean()):.3f}")
        own = np.sqrt(((np.exp(-c) - np.exp(-tau))[:, up] ** 2).mean())
        print(f"{model} voxel {voxel}: against rays  {', '.join(row)};  chord against its march {own:.3f}; light std {ray.std():.3f}")


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "--study"] or ["oak", "alder"]
    for who in names:
        (study if "--study" in sys.argv else bake)(f"tree_{who}_a", who)
