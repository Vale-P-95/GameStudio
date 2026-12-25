#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Bakes on the vertices of an ice piece what the light needs, and measures how few vertices do.

    python3 cuoci_2.py demo                     # bakes tmp_assets/facce_*.bin written by the demo
    python3 cuoci_2.py catalogo <game folder>   # smallest subdivision for every ice piece of the Floe

Per corner: CUSTOM0 = chord field of light_path_v2 (d.xyz, q; root steps over SPAN metres),
CUSTOM1.xyz = thickness of the ice wedge toward the three creases of the triangle (root steps over
WEDGE metres), CUSTOM1.w = open sky above. Needs numpy and embreex.
"""
import glob, json, os, struct, sys
import numpy as np
sys.path.append("/tmp/neve-ghiaccio/pip")
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh

HERE = os.path.dirname(os.path.abspath(__file__))
SPAN, WEDGE = 1.6, 8.0
INSET, STEP, FAR = 0.006, 4e-4, 50.0
# Metres where the light has fallen to a third: the fit cares for what still gets through.
FADE = 0.4
ABSORBS, BUBBLES, METRE = np.array([0.135, 0.045, 0.0204]), 0.15, 18.0


def sphere(n):
    y = 1 - 2 * (np.arange(n) + 0.5) / n
    a = np.arange(n) * np.pi * (3 - 5 ** 0.5)
    r = np.sqrt(1 - y * y)
    return np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)


HALF = sphere(96)[:48]
WAYS = np.concatenate([HALF, -HALF]).astype(np.float32)


def suns(n, seed=5):
    """Suns the game really has: 11 to 62 degrees up, every heading."""
    r = np.random.default_rng(seed)
    up, turn = np.radians(r.uniform(11, 62, n)), r.uniform(0, 2 * np.pi, n)
    return np.stack([np.sin(turn) * np.cos(up), np.sin(up), np.cos(turn) * np.cos(up)], 1).astype(np.float32)


def through(depth, bubbles=BUBBLES, channel=slice(None)):
    """ice_through of the shader: slab_transmittance of light_path_v2 less the straight beam."""
    g = ABSORBS[channel]
    q = np.sqrt(g / (g + bubbles))
    a = (1 - q) / (1 + q)
    x = np.asarray(depth)[..., None] * METRE * (g + bubbles)
    k = np.minimum((1 - a) * (1.25 - 0.5 * a), 1.0)
    e = np.exp(-k * x)
    dive = (1 - np.exp(-x)) * (0.25 + 0.18 * k) * np.minimum(6.5 * a, 1.0)
    return np.maximum((1 - a * a) * e / (1 - a * a * e * e) * (1 + dive) - 0.85 * np.exp(-x), 0)


def green(depth):
    return through(depth, channel=slice(1, 2))[..., 0]


class Matter:
    """All the closed skins of one piece. kind 0 = ice; other kinds weigh more metres of ice each."""

    def __init__(self, skins):  # [(corners (n*3, 3), weight, turned)]
        tri = np.concatenate([s[0].reshape(-1, 3, 3) for s in skins]).astype(np.float32)
        kind = np.concatenate([np.full(len(s[0]) // 3, i) for i, s in enumerate(skins)])
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        good = np.linalg.norm(n, axis=1) > 1e-9
        self.tri, self.kind, self.n = tri[good], kind[good], n[good]
        self.weights = [s[1] for s in skins]
        self.scene = rtcs.EmbreeScene()
        self.mesh = TriangleMesh(self.scene, self.tri)

    def cross(self, at, way, most=40):
        """Metres of ice between each point and the open air."""
        at, way = at.astype(np.float32), way.astype(np.float32)
        m = len(at)
        t0 = np.zeros(m)
        rows = [np.full((m, len(self.weights)), 0, np.int16)]
        spots = [np.zeros(m)]
        live = np.arange(m)
        for _ in range(most):
            if len(live) == 0:
                break
            p = at[live] + way[live] * t0[live, None].astype(np.float32)
            hit = self.scene.run(p, way[live], query="INTERSECT", output=1)
            ok = hit["primID"] >= 0
            step = np.zeros((m, len(self.weights)), np.int16)
            spot = np.full(m, np.nan)
            who, face = live[ok], hit["primID"][ok]
            spot[who] = t0[who] + hit["tfar"][ok]
            step[who, self.kind[face]] = np.where((self.n[face] * way[who]).sum(1) > 0, 1, -1)
            t0[who] = spot[who] + STEP
            rows.append(step)
            spots.append(spot)
            live = who
        step, spot = np.stack(rows), np.stack(spots)
        depth = step.sum(0)
        total = np.zeros(m)
        for i in range(1, len(spot)):
            dense = np.max(np.where(depth > 0, np.array(self.weights), 0.0), axis=1)
            total += np.nan_to_num((spot[i] - spot[i - 1]) * dense)
            depth = depth - step[i]
        return np.minimum(total, FAR)


def chord(f, w):
    s = (f[..., :3] * w).sum(-1)
    return s + np.sqrt(s * s + f[..., 3] ** 2)


def fit(tau):
    """tau (n, 96) in metres -> chord fields, refined on the light and not on the metres."""
    tau = np.minimum(tau, 4 * FADE)
    k = 1 / FADE
    a, b = tau[:, :48], tau[:, 48:]
    d = np.linalg.lstsq(2 * HALF, (a - b).T, rcond=None)[0].T
    f = np.concatenate([d, np.maximum(np.sqrt((a * b).mean(1)), 0.02)[:, None]], 1)
    w = np.where(WAYS[:, 1] > -0.1, 1.0, 0.2)
    truth = np.exp(-k * tau)
    err = ((np.exp(-k * chord(f[:, None], WAYS)) - truth) ** 2 * w).sum(1)
    lam = np.full(len(f), 1e-2)
    for _ in range(12):
        s = f[:, :3] @ WAYS.T
        h = np.sqrt(s * s + f[:, 3:4] ** 2)
        e = np.exp(-k * (s + h))
        J = -k * e[..., None] * np.concatenate([WAYS * (1 + s / h)[..., None], (f[:, 3:4] / h)[..., None]], 2)
        A = np.einsum("nri,nrj,r->nij", J, J, w) + lam[:, None, None] * np.eye(4)
        g = f - np.linalg.solve(A, np.einsum("nri,nr,r->ni", J, e - truth, w)[..., None])[..., 0]
        g[:, 3] = np.maximum(abs(g[:, 3]), 1e-3)
        new = ((np.exp(-k * chord(g[:, None], WAYS)) - truth) ** 2 * w).sum(1)
        better = new < err
        f = np.where(better[:, None], g, f)
        err = np.where(better, new, err)
        lam = np.where(better, lam * 0.3, lam * 5)
    return f


def pack(f):
    v = np.sign(f[:, :3]) * np.sqrt(np.clip(abs(f[:, :3]) / SPAN, 0, 1))
    return np.concatenate([np.round((v * 0.5 + 0.5) * 254), np.round(np.sqrt(np.clip(f[:, 3:], 0, SPAN) / SPAN) * 255)], 1).astype(np.uint8)


def unpack(b):
    v = b[:, :3] / 127.0 - 1.0
    w = b[:, 3:] / 255.0
    return np.concatenate([v * abs(v), w * w], 1) * SPAN


def welded(at):
    key = np.round(at / 0.002).astype(np.int64)
    _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return first, back.ravel()


def fields(matter, at, normal):
    """One field for each place: creases share it, the ice under them is the same."""
    first, back = welded(at)
    n = np.zeros((len(first), 3))
    np.add.at(n, back, normal)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    p = at[first] - n * INSET
    tau = np.zeros((len(p), 96))
    for i in range(0, len(p), 4000):
        q = p[i:i + 4000]
        tau[i:i + 4000] = matter.cross(np.repeat(q, 96, 0), np.tile(WAYS, (len(q), 1))).reshape(-1, 96)
    # Sky: rays from just outside, upward half.
    up = WAYS[WAYS[:, 1] > 0.15]
    sky = np.zeros(len(p))
    for i in range(0, len(p), 4000):
        q = at[first][i:i + 4000] + n[i:i + 4000] * 0.02
        hit = matter.scene.run(np.repeat(q, len(up), 0).astype(np.float32), np.tile(up, (len(q), 1)).astype(np.float32), query="OCCLUDED")
        sky[i:i + 4000] = ((np.asarray(hit).reshape(-1, len(up)) < 0) * up[:, 1]).sum(1) / up[:, 1].sum()
    return pack(fit(tau))[back], sky[back]


def wedges(at, normal, turned):
    """Per corner, for the three edges of its triangle: metres of ice between this corner and the
    face across the crease (distance x 2 tan(half the angle of the ice)). Flat joints: WEDGE."""
    tri, soft = at.reshape(-1, 3, 3), normal.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * (-1 if turned else 1)
    area = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.maximum(area, 1e-12)
    _, id_ = welded(at)
    id_ = id_.reshape(-1, 3)
    seen = {}
    for t in range(len(tri)):
        for e in range(3):
            seen.setdefault(tuple(sorted((id_[t, e], id_[t, (e + 1) % 3]))), []).append((t, e))
    out = np.full((len(tri), 3, 3), WEDGE)
    for (t, e), other in ((x, y) for v in seen.values() if len(v) == 2 for x, y in (v, v[::-1])):
        o = other[0]
        c = float(np.clip(n[t] @ n[o], -1, 1))
        a, b = tri[t, e], tri[t, (e + 1) % 3]
        far = tri[o, (other[1] + 2) % 3]
        if c > 0.93 or (far - a) @ n[t] > -1e-4:  # flatter than 21 degrees, or a groove
            continue
        if soft[t, e] @ soft[o, (other[1] + 1) % 3] > 0.95:  # shaded round: no crease to the eye
            continue
        inside = np.pi - np.arccos(c)
        length = np.linalg.norm(b - a)
        tall = area[t, 0] / max(length, 1e-9)
        thick = min(2 * np.tan(inside / 2), 12.0)
        out[t, e, e] = out[t, (e + 1) % 3, e] = 0.0
        out[t, (e + 2) % 3, e] = min(tall * thick, WEDGE)
    return out.reshape(-1, 3)


def split(at, extras, tests, turned=False):
    """One round: cuts the edges for which `tests` (corner a, corner b) says so. Same edge, same
    answer on both sides, so no crack opens. Extras are carried along linearly."""
    a, b = at.reshape(-1, 3, 3), np.roll(at.reshape(-1, 3, 3), -1, 1)
    cut = tests.reshape(-1, 3)
    n = cut.sum(1)
    new_at, new_ex = [], [[] for _ in extras]
    table = {1: [0, 3, 2, 3, 1, 2], 2: [0, 1, 4, 0, 4, 5, 5, 4, 2], 3: [0, 3, 5, 3, 1, 4, 5, 4, 2, 3, 4, 5], 0: [0, 1, 2]}

    def six(x):
        x = x.reshape(len(a), 3, -1)
        return np.concatenate([x, (x + np.roll(x, -1, 1)) * 0.5], 1)
    sixes = [six(at)] + [six(x) for x in extras]
    order, who = [], []
    for c in (0, 1, 2, 3):
        t = np.where(n == c)[0]
        if len(t) == 0:
            continue
        e = np.zeros(len(t), int)
        if c == 1:
            e = cut[t].argmax(1)
        elif c == 2:
            e = (~cut[t]).argmax(1)
        k = np.array(table[c])
        turn = np.where(k[None] < 3, (k[None] + e[:, None]) % 3, 3 + (k[None] - 3 + e[:, None]) % 3)
        who.append(np.repeat(t, len(k)))
        order.append(turn.ravel())
    who, order = np.concatenate(who), np.concatenate(order)
    return [s[who, order] for s in sixes]


SUNS = suns(24)


def refine(matter, at, normal, colour, want, most_corners, turned, levels=3, least=0.10):
    """Cuts only the edges whose middle is wrong: the light by the two ends against the light by
    rays. Stops at `want` (error allowed at a middle), at `levels` halvings or `most_corners`."""
    wedge = wedges(at, normal, turned)
    for level in range(levels + 1):
        packed, sky = fields(matter, at, normal)
        if level == levels:
            break
        f = unpack(packed).reshape(-1, 3, 4)
        g = np.roll(f, -1, 1)
        p = at.reshape(-1, 3, 3)
        long = np.linalg.norm(np.roll(p, -1, 1) - p, axis=2).ravel()
        middle = ((p + np.roll(p, -1, 1)) * 0.5).reshape(-1, 3)
        nn = normal.reshape(-1, 3, 3)
        nm = (nn + np.roll(nn, -1, 1)).reshape(-1, 3)
        first, back = welded(middle)
        nsum = np.zeros((len(first), 3))
        np.add.at(nsum, back, nm)
        nsum /= np.maximum(np.linalg.norm(nsum, axis=1, keepdims=True), 1e-6)
        q = middle[first] - nsum * INSET
        m = len(SUNS)
        ends = 0.5 * (green(chord(f.reshape(-1, 1, 4)[first], SUNS)) + green(chord(g.reshape(-1, 1, 4)[first], SUNS)))
        back_side = (nsum @ SUNS.T) < 0
        truth = green(matter.cross(np.repeat(q, m, 0), np.tile(SUNS, (len(q), 1)))).reshape(-1, m)
        wrong = np.sqrt((((ends - truth) * back_side) ** 2).sum(1) / np.maximum(back_side.sum(1), 1))
        test = (wrong[back] > want) & (long > least)
        room = (most_corners - len(at)) / 6.0  # one cut edge gives about two more triangles
        if test.sum() == 0 or room < 1:
            break
        if test.sum() > 2 * room:
            test &= wrong[back] >= np.sort(wrong[back][test])[::-1][min(int(2 * room), test.sum() - 1)]
        at, normal, colour, wedge = split(at, [normal, colour, wedge], test)
        normal = normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
    return at, normal, colour, packed, wedge, sky


def error(matter, at, packed, turned, count=3000, seed=3):
    """RMS on the green light through, at random points of the skin and suns behind it: the shader
    works out the light on the vertices, so that is what is interpolated here."""
    r = np.random.default_rng(seed)
    tri = at.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * (-1 if turned else 1)
    area = np.linalg.norm(n, axis=1)
    f = unpack(packed).reshape(-1, 3, 4)
    t = r.choice(len(tri), count * 3, p=area / area.sum())
    u, v = np.sqrt(r.random(len(t))), r.random(len(t))
    share = np.stack([1 - u, u * (1 - v), u * v], 1)
    w = suns(len(t), seed)
    nn = n[t] / area[t, None]
    keep = np.where((nn * w).sum(1) < -0.1)[0][:count]
    t, share, w, nn = t[keep], share[keep], w[keep], nn[keep]
    p = (tri[t] * share[..., None]).sum(1)
    mine = (green(chord(f[t], w[:, None])) * share).sum(1)
    truth = green(matter.cross(p - nn * 0.004, w))
    return float(np.sqrt(((mine - truth) ** 2).mean())), float(truth.std()), float((mine - truth).mean())


# --- Demo ------------------------------------------------------------------------------------------

def demo():
    for path in sorted(glob.glob(HERE + "/tmp_assets/facce_*_ice.bin")):
        key = os.path.basename(path)[6:-4]
        raw = np.fromfile(path, np.float32).reshape(-1, 10)
        skins = [(raw[:, :3], 1.0)]
        for kind, weight in (("rock", FAR), ("snow", 40.0)):
            other = path.replace("_ice.bin", f"_{kind}.bin")
            if os.path.exists(other):
                skins.append((np.fromfile(other, np.float32).reshape(-1, 10)[:, :3], weight))
        # Godot fronts are clockwise: turn them for the rays.
        skins = [(s[0].reshape(-1, 3, 3)[:, [0, 2, 1]].reshape(-1, 3), s[1]) for s in skins]
        matter = Matter(skins)
        limit = max(4 * len(raw), 6000)
        plain, _ = fields(matter, raw[:, :3], raw[:, 3:6])
        before = error(matter, raw[:, :3], plain, True)
        at, normal, colour, packed, wedge, sky = refine(matter, raw[:, :3], raw[:, 3:6], raw[:, 6:], 0.12, limit, True)
        after = error(matter, at, packed, True)
        w = np.round(np.sqrt(np.clip(wedge / WEDGE, 0, 1)) * 255)
        out = np.zeros(len(at), np.dtype([("f", np.float32, 10), ("b", np.uint8, 8)]))
        out["f"] = np.concatenate([at, normal, colour], 1)
        out["b"] = np.concatenate([packed, w, np.round(sky[:, None] * 255)], 1)
        out.tofile(HERE + f"/tmp_assets/luce_{key}.bin")
        print(f"{key:28s} corners {len(raw):6d} -> {len(at):6d}   error {before[0]:.3f} -> {after[0]:.3f}  bias {after[2]:+.3f} (spread of the truth {after[1]:.3f})", flush=True)


# --- Catalogue -------------------------------------------------------------------------------------

def read_glb(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(n))
        n, _ = struct.unpack("<II", f.read(8))
        data = f.read(n)

    def get(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        kind = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        assert "byteStride" not in v or v["byteStride"] == wide * np.dtype(kind).itemsize
        return np.frombuffer(data, kind, a["count"] * wide, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)
    parts = {}
    for m in j["meshes"]:
        for p in m["primitives"]:
            order = get(p["indices"]).ravel()
            at = get(p["attributes"]["POSITION"])
            entry = parts.setdefault(j["materials"][p["material"]]["name"], [[], [], 0])
            entry[0].append(at[order])
            entry[1].append(get(p["attributes"]["NORMAL"])[order])
            entry[2] += len(at)
    return {k: (np.concatenate(v[0]), np.concatenate(v[1]), v[2]) for k, v in parts.items()}


def catalogue(game):
    root = game + "/assets/art/3d/environments/floe/"
    rows = []
    for folder in sorted(os.listdir(root)):
        path = f"{root}{folder}/{folder}.glb"
        if not os.path.exists(path):
            continue
        parts = read_glb(path)
        if "M_HP_FloeIce" not in parts:
            continue
        ice, normal, today = parts.pop("M_HP_FloeIce")
        matter = Matter([(ice, 1.0)] + [(p[0], 40.0 if k == "M_HP_HouseKit" else FAR) for k, p in parts.items() if k != "M_HP_HouseGrass"])
        colour = np.zeros((len(ice), 1))
        best = None
        for levels, want in ((0, 1.0), (1, 0.15), (2, 0.10), (3, 0.07)):
            at, _, _, packed, _, _ = refine(matter, ice, normal, colour, want, 60000, False, levels)
            e = error(matter, at, packed, False, 2000)
            if best is None or e[0] < best[0] - 0.005:
                best = (e[0], levels, len(at), e[1])
            if e[0] < 0.2:
                break
        rows.append(dict(piece=folder, today=today, corners=best[2], levels=best[1], error=round(best[0], 3), spread=round(best[3], 3)))
        print(rows[-1], flush=True)
    json.dump(rows, open(HERE + "/catalogo_2.json", "w"), indent=0)
    # Today: 12 position + 8 normal and tangent + 4 colour + 8 uv + 4 index. New: the same + 8, no index sharing.
    more = sum(r["corners"] * 44 - r["today"] * 32 - r["today"] * 4 for r in rows)
    print("pieces", len(rows), "corners", sum(r["corners"] for r in rows), "extra MB", more / 1e6,
          "over 0.2:", [(r["piece"], r["error"]) for r in rows if r["error"] >= 0.2])


if __name__ == "__main__":
    demo() if sys.argv[1] == "demo" else catalogue(sys.argv[2])
