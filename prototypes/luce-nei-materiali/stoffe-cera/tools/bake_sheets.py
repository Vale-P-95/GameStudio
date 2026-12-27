# PROTOTYPE - NOT FOR PRODUCTION
"""Gives the cloth and the paper of a kit GLB a surface of their own (M_SHEET), ready for the light.

    python3 -I tools/bake_sheets.py <recipe> in.glb out.glb        recipes: see RECIPES

- finds the sheets among the pieces of the shared atlas surface (cloth cells, large and thin);
- lets the cloth hang: finer mesh, a little slack, pinned where wood touches it, then gravity and
  wind until it rests. Folds and sag are geometry that a real cloth takes, not a drawing;
- what is sewn on the sheet or hangs from it follows it;
- writes TEXCOORD_1 = metres along the sheet, COLOR_0.a = hem distance and layers behind
  (same code as bake_layers.py). TEXCOORD_0 and COLOR_0.rgb stay: the paint is that of today.
"""
import json, struct, sys
import numpy as np

T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
W = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
KIT = "M_HP_HouseKit"
# area: smallest sheet (m2) that may move; slack: extra cloth between the pins; push: wind along the
# normal, in shares of gravity; out: which of two twin faces is the outer one ("up" or "away").
RECIPES = {
    "tent": dict(area=1.5, edge=0.075, slack=1.022, push=-0.5, out="away", pin=0.05, foot=0.16),
    "canopy": dict(area=0.45, edge=0.085, slack=1.007, push=0.0, out="up", pin=0.05, foot=-1.0),
    "banner": dict(area=0.47, edge=0.06, slack=1.0, push=0.0, out="away", pin=0.05, foot=-1.0),
    "sail": dict(area=5.0, edge=0.085, slack=1.035, push=2.2, out="away", pin=0.05, foot=-9.0),
    "lantern": dict(area=0.0),
    "candle": dict(area=0.0),
}


def load(path):
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    doc, blob = json.loads(data[20 : 20 + size]), data[20 + size + 8 :]

    def view(i):
        acc = doc["accessors"][i]
        buf, kind, wide = doc["bufferViews"][acc["bufferView"]], np.dtype(T[acc["componentType"]]), W[acc["type"]]
        start = buf.get("byteOffset", 0) + acc.get("byteOffset", 0)
        got = np.ndarray((acc["count"], wide), kind, blob, start, (buf.get("byteStride", kind.itemsize * wide), kind.itemsize)).copy()
        return got / np.iinfo(kind).max if acc.get("normalized") else got.astype(np.float64)

    parts = []
    for mesh in doc["meshes"]:
        for q in mesh["primitives"]:
            at = q["attributes"]
            part = dict(name=doc["materials"][q["material"]]["name"], P=view(at["POSITION"]), N=view(at["NORMAL"]),
                        U=view(at["TEXCOORD_0"]), F=view(q["indices"]).astype(int).reshape(-1, 3))
            part["C"] = view(at["COLOR_0"]) if "COLOR_0" in at else np.ones((len(part["P"]), 4))
            parts.append(part)
    return doc, parts


def weld(points, eps=2e-4):
    _, index = np.unique(np.round(points / eps).astype(np.int64), axis=0, return_inverse=True)
    return index.ravel()


def pieces(points, faces):
    """Label of the connected piece each triangle belongs to."""
    if len(faces) == 0:
        return np.zeros(0, int)
    f = weld(points)[faces]
    label = np.arange(f.max() + 1)
    pairs = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    while True:
        before = label.copy()
        low = np.minimum(label[pairs[:, 0]], label[pairs[:, 1]])
        np.minimum.at(label, pairs[:, 0], low)
        np.minimum.at(label, pairs[:, 1], low)
        label = label[label]
        if (label == before).all():
            return label[f[:, 0]]


def area_of(p, f):
    q = p[f]
    return 0.5 * np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1)


def soup(part, faces):
    """Every triangle with three corners of its own, all attributes in columns: P3 N3 U2 C4."""
    return np.concatenate([part["P"], part["N"], part["U"], part["C"]], 1)[faces]


def finer(tri):
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
    return np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])


def surface_points(p, f, step=0.03):
    """Points scattered over triangles: distance to them is distance to the piece."""
    rng = np.random.default_rng(1)
    many = np.ceil(area_of(p, f) / step**2).astype(int)
    who = np.repeat(np.arange(len(f)), many)
    r = np.sqrt(rng.random(len(who)))[:, None]
    s = rng.random(len(who))[:, None]
    q = p[f[who]]
    return (1 - r) * q[:, 0] + r * (1 - s) * q[:, 1] + r * s * q[:, 2]


def nearest(a, b, chunk=400):
    dist, who = np.empty(len(a)), np.empty(len(a), int)
    for i in range(0, len(a), chunk):
        d = ((a[i : i + chunk, None] - b) ** 2).sum(2)
        who[i : i + chunk] = d.argmin(1)
        dist[i : i + chunk] = np.sqrt(d.min(1))
    return dist, who


def follow(points, start, went, count=8):
    """Displacement of the cloth near each point: mean of the nearest vertices, near ones first."""
    out = np.zeros_like(points)
    for i, p in enumerate(points):
        d = np.sqrt(((start - p) ** 2).sum(1))
        k = np.argpartition(d, count)[:count]
        w = 1 / (d[k] + 0.005) ** 2
        out[i] = (went[k] * w[:, None]).sum(0) / w.sum() * np.clip(1.4 - d[k].min() / 0.10, 0, 1)
    return out


def vertex_normals(p, f, count):
    n = np.zeros((count, 3))
    q = p[f]
    face = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    for k in range(3):
        np.add.at(n, f[:, k], face)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def hang(rest, faces, pinned, slack, push, steps=1400):
    """Position based cloth: edges keep their length (times the slack), across every edge a weak
    tie keeps the cloth from creasing like tin foil."""
    n = len(rest)
    edges = np.unique(np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), 1), axis=0)
    seen, ties = {}, []
    for a, b, c in faces:
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            key = (min(i, j), max(i, j))
            if key in seen:
                ties.append((seen[key], k))
            seen[key] = k
    ties = np.array(ties)
    pair = np.concatenate([edges, ties])
    size = np.linalg.norm(rest[pair[:, 0]] - rest[pair[:, 1]], axis=1) * slack
    stiff = np.concatenate([np.ones(len(edges)), np.full(len(ties), 0.10)])
    free = (~pinned).astype(float)
    share = np.bincount(pair.ravel(), np.repeat(stiff, 2), n)
    rng = np.random.default_rng(7)
    # Seeds of the folds: long waves, or the smallest triangles would choose them.
    seed = sum(np.sin(rest @ rng.normal(0, 7, 3) + rng.random() * 6.3) for _ in range(6))[:, None]
    p = rest + vertex_normals(rest, faces, n) * seed * 0.004 * free[:, None]
    old = p.copy()
    ends = free[pair[:, 0]] + free[pair[:, 1]]
    wa, wb = free[pair[:, 0]] / np.maximum(ends, 1), free[pair[:, 1]] / np.maximum(ends, 1)
    for step in range(steps):
        # A light pull: with a full one the ties would stretch before they have settled.
        pull = np.array([0, -1.0, 0]) + vertex_normals(p, faces, n) * push
        p, old = p + ((p - old) * 0.985 + pull * 1.2 * (1 / 90) ** 2) * free[:, None], p
        for _ in range(12):
            d = p[pair[:, 1]] - p[pair[:, 0]]
            far = np.linalg.norm(d, axis=1)
            move = (d * ((far - size) / np.maximum(far, 1e-9) * stiff)[:, None])
            fix = np.zeros((n, 3))
            for k in range(3):
                fix[:, k] = np.bincount(pair[:, 0], move[:, k] * wa * 2, n) - np.bincount(pair[:, 1], move[:, k] * wb * 2, n)
            p = p + fix * (0.9 / np.maximum(share, 1))[:, None] * free[:, None]
    return p


def behind_and_hem(points, normals, faces, tris, reach):
    """Mean number of other sheets behind each vertex, and metres to the free edge of its own."""
    a, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    layers = np.zeros(len(points))
    for i, (p, n) in enumerate(zip(points, normals)):
        d = -n
        q = np.cross(d, e2)
        det = (e1 * q).sum(1)
        det = np.where(np.abs(det) < 1e-12, 1e-12, det)
        s = p - a
        u = (s * q).sum(1) / det
        r = np.cross(s, e1)
        v = r @ d / det
        t = (e2 * r).sum(1) / det
        hit = np.sort(t[(u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.002) & (t < reach)])
        layers[i] = 0 if len(hit) == 0 else 1 + (np.diff(hit) > 0.003).sum()
    w = weld(points)
    f = w[faces]
    edges, count = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0, return_counts=True)
    where = np.zeros((w.max() + 1, 3))
    where[w] = points
    rim = edges[count == 1]
    if len(rim) == 0:
        return layers, np.full(len(points), 1.0)
    x, y = where[rim[:, 0]], where[rim[:, 1]] - where[rim[:, 0]]
    k = np.clip(((points[:, None] - x) * y).sum(2) / np.maximum((y * y).sum(1), 1e-12), 0, 1)
    return layers, np.linalg.norm(points[:, None] - (x + k[..., None] * y), axis=2).min(1)


def metres(p, normal):
    """Coordinates along the sheet: level and slope of the plane it lies in."""
    level = np.cross([0, 1.0, 0], normal)
    level = np.array([1.0, 0, 0]) if np.linalg.norm(level) < 0.2 else level / np.linalg.norm(level)
    down = np.cross(level, normal)
    return np.stack([p @ level, p @ down], 1)


def code(hem, layers):
    return (np.clip(np.round(hem / 0.004), 0, 15) * 16 + np.clip(np.round(layers * 4), 0, 15)) / 255


def make_sheets(parts, r):
    kit = next(p for p in parts if p["name"] in (KIT, "m_canvas"))
    label = pieces(kit["P"], kit["F"])
    size = area_of(kit["P"], kit["F"])
    uv = kit["U"][kit["F"]].mean(1) * 4096
    canvas = kit["name"] == "m_canvas"
    found = []
    for i in np.unique(label):
        mine = label == i
        cell = uv[mine].mean(0)
        woven = canvas or (2054 <= cell[1] <= 3066 and cell[0] <= 2050 and np.ptp(uv[mine], 0).min() > 20)
        if woven and size[mine].sum() >= r["area"]:
            found.append((i, kit["P"][kit["F"][mine]].mean((0, 1)), kit["N"][kit["F"][mine]].mean((0, 1)), size[mine].sum(), mine))
    middle = kit["P"].mean(0) * [1, 0, 1] + [0, 0.5, 0]
    outer, dropped = [], np.zeros(len(kit["F"]), bool)
    if canvas:  # a closed shell: one of its two sides is enough
        facing = kit["N"][kit["F"]].mean(1)[:, 0] > 0.3
        found = [(i, c, np.array([1.0, 0, 0]), s / 2, facing) for i, c, _, s, _ in found]
        dropped[:] = True
    for i, c, n, s, mine in found:
        dropped |= mine
        n = n / max(np.linalg.norm(n), 1e-9)
        twin = [o for o in found if o[0] != i and abs(o[3] - s) < 0.03 * s and np.linalg.norm(o[1] - c) < 0.05]
        if not twin and not canvas:
            dropped[mine] = False  # a jar is made of the same clay-coloured cell, but has no back face
            continue
        side = n[1] if r["out"] == "up" and abs(n[1]) > 0.3 else n @ (c - middle)
        if canvas or side > 0 or (abs(side) < 1e-6 and i < twin[0][0]):
            if twin and any(o is twin[0] for o in [x[5] for x in outer]):
                continue
            outer.append((i, c, n, s, mine, (i, c, n, s, mine)))
    print("sheets", [(round(o[3], 2), o[2].round(2).tolist()) for o in outer])
    wood = []
    for part in parts:
        lab = uv[:, 1] if part is kit else None
        if part is kit:
            pick = (uv[:, 1] < 1024) | ((uv[:, 1] > 3072) & (uv[:, 1] < 3584)) | ((np.abs(uv[:, 0] - 1024) < 1) & (np.abs(uv[:, 1] - 2560) < 1))
            pick &= ~dropped & (not canvas)
        else:
            pick = np.full(len(part["F"]), "Wood" in part["name"] or part["name"] == "m_wood")
        if pick.any():
            wood.append(surface_points(part["P"], part["F"][pick]))
    wood = np.concatenate(wood)
    made, shift_from, shift = [], [], []
    for _, c, n, s, mine, _ in outer:
        tri = soup(kit, kit["F"][mine])
        while np.linalg.norm(tri[:, 0, :3] - tri[:, 1, :3], axis=1).mean() > r["edge"] * 1.15:
            tri = finer(tri)
        corners = tri.reshape(-1, 12)
        index = weld(corners[:, :3])
        rest = np.zeros((index.max() + 1, 3))
        rest[index] = corners[:, :3]
        f = index.reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
        away, _ = nearest(rest, wood)
        pinned = away < r["pin"]
        # The foot of a tent is pegged down every half metre or so.
        flat = metres(rest, n)
        pinned |= (rest[:, 1] < r["foot"]) & (np.abs((flat[:, 0] / 0.5) % 1 - 0.5) < 0.12)
        p = hang(rest, f, pinned, r["slack"], r["push"]) if r["slack"] > 1 else rest
        moved = np.linalg.norm(p - rest, axis=1)
        print(f"  {s:.2f} m2: {len(rest)} points, {pinned.sum()} pinned, moved {moved.mean():.3f} m, most {moved.max():.3f}")
        shift_from.append(rest)
        shift.append(p - rest)
        made.append([p, index, corners, metres(rest, n)])
    out = []
    tris = np.concatenate([m[0][m[1].reshape(-1, 3)] for m in made])
    for p, index, corners, at in made:
        faces = index.reshape(-1, 3)
        normal = vertex_normals(p, faces, len(p))
        layers, hem = behind_and_hem(p, normal, faces, tris, 0.2)
        for side in (1, -1):
            colour = corners[:, 8:12].copy()
            colour[:, 3] = code(hem, layers)[index]
            order = np.arange(len(corners)).reshape(-1, 3)[:, ::side]
            out.append(dict(P=(p + normal * 0.004 * side)[index], N=(normal * side)[index], U=corners[:, 6:8], V=at[index], C=colour, F=order))
    kit["F"] = kit["F"][~dropped]
    # Patches, ropes and tassels go where the cloth under them went.
    start, went = np.concatenate(shift_from), np.concatenate(shift)
    for part in parts:
        if "Wood" in part["name"] or part["name"] == "m_wood" or "Rock" in part["name"]:
            continue
        used = np.unique(part["F"])
        lab = part["U"][used] * 4096
        soft = ~((lab[:, 1] < 1024) | ((lab[:, 1] > 3072) & (lab[:, 1] < 3584))) if part is kit else np.ones(len(used), bool)
        used = used[soft]
        if len(used) == 0:
            continue
        part["P"][used] += follow(part["P"][used], start, went)
    # Small pieces of cloth lying on a sheet: light crosses both.
    label = pieces(kit["P"], kit["F"])
    size, uv = area_of(kit["P"], kit["F"]), kit["U"][kit["F"]].mean(1) * 4096
    gone = np.zeros(len(label), bool)
    allp = np.concatenate([m[0] for m in made])
    for i in np.unique(label):
        mine = label == i
        cell = uv[mine].mean(0)
        f = kit["F"][mine]
        if not (2054 <= cell[1] <= 3066 and cell[0] <= 2050) or not 0.012 < size[mine].sum() < r["area"]:
            continue
        v = np.unique(f)
        away, _ = nearest(kit["P"][v], allp)
        if np.quantile(away, 0.9) > 0.06:
            continue
        gone |= mine
        tri = soup(kit, f).reshape(-1, 12)
        n = tri[:, 3:6].mean(0)
        out.append(dict(P=tri[:, :3] + n / np.linalg.norm(n) * 0.010, N=tri[:, 3:6], U=tri[:, 6:8], V=metres(tri[:, :3], n / np.linalg.norm(n)),
                        C=np.concatenate([tri[:, 8:11], np.full((len(tri), 1), code(0.06, 1.0))], 1), F=np.arange(len(tri)).reshape(-1, 3)))
    kit["F"] = kit["F"][~gone]
    print("patches", int(gone.sum()), "triangles")
    return out


def make_lantern(parts):
    """The paper and the figures painted on it. Metres: round the waist, and down the meridian, so
    that the rings of bamboo are at round numbers."""
    kit = next(p for p in parts if p["name"] == KIT)
    label = pieces(kit["P"], kit["F"])
    ids, count = np.unique(label, return_counts=True)
    paper = max(ids, key=lambda i: (label == i).sum() * (np.ptp(kit["P"][kit["F"][label == i]].reshape(-1, 3), 0).min() > 0.4))
    ball = kit["P"][np.unique(kit["F"][label == paper])]
    centre, wide, tall = (ball.max(0) + ball.min(0)) / 2, np.ptp(ball[:, 0]) / 2, np.ptp(ball[:, 1]) / 2
    rz = tall / np.sin(1.2)
    out, gone = [], np.zeros(len(label), bool)
    for i in ids:
        mine = label == i
        q = (kit["P"][kit["F"][mine]].reshape(-1, 3) - centre) / [wide, rz, wide]
        far = np.linalg.norm(q, axis=1)
        if i != paper and not (0.96 < far.min() and far.max() < 1.10 and np.abs(q[:, 1]).max() < 0.8):
            continue
        gone |= mine
        tri = soup(kit, kit["F"][mine])
        d = (tri[..., :3] - centre) / [wide, rz, wide]
        turn = np.arctan2(d[..., 2], d[..., 0])
        turn = np.where(turn - turn[:, :1] > np.pi, turn - 2 * np.pi, np.where(turn - turn[:, :1] < -np.pi, turn + 2 * np.pi, turn))
        lat = np.arcsin(np.clip(d[..., 1] / np.linalg.norm(d, axis=2), -1, 1))
        n = d / [wide, rz, wide]
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        v = np.stack([turn * wide, (1.2 - lat) * wide], 2).reshape(-1, 2)
        c = tri.reshape(-1, 12)[:, 8:12].copy()
        c[:, 3] = code(0.06, 0.0)
        # Smooth normals: the sinking of the paper between the rings is in the shader.
        soft = n if i != paper else tri[..., 3:6]
        out.append(dict(P=tri[..., :3].reshape(-1, 3), N=soft.reshape(-1, 3), U=tri.reshape(-1, 12)[:, 6:8], V=v, C=c, F=np.arange(len(c)).reshape(-1, 3)))
    kit["F"] = kit["F"][~gone]
    print("lantern centre", centre.round(4).tolist(), "half width", round(wide, 4), "half height", round(tall, 4), "triangles", int(gone.sum()))
    return out


def make_candle(parts):
    """The wax: column and runs, without dish and flame."""
    kit = next(p for p in parts if p["name"] == KIT)
    label = pieces(kit["P"], kit["F"])
    gone = np.zeros(len(label), bool)
    for i in np.unique(label):
        mine = label == i
        gone |= mine & (kit["P"][kit["F"][mine]][..., 1].max() > 0.05)
    tri = soup(kit, kit["F"][gone]).reshape(-1, 12)
    print("wax", tri[:, :3].min(0).round(4), tri[:, :3].max(0).round(4))
    kit["F"] = kit["F"][~gone]
    return [dict(P=tri[:, :3], N=tri[:, 3:6], U=tri[:, 6:8], V=tri[:, :2] * 0, C=tri[:, 8:12], F=np.arange(len(tri)).reshape(-1, 3))]


def save(doc, parts, sheets, path):
    names = [m["name"] for m in doc["materials"]] + ["M_SHEET"]
    doc["materials"].append({"name": "M_SHEET", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1}})
    whole = {k: np.concatenate([s[k] for s in sheets]) for k in "PNUVC"}
    shift = np.cumsum([0] + [len(s["P"]) for s in sheets])
    whole["F"] = np.concatenate([s["F"] + o for s, o in zip(sheets, shift)])
    table, back = np.unique(np.round(np.concatenate([whole[k] for k in "PNUVC"], 1), 5), axis=0, return_inverse=True)
    whole = dict(P=table[:, :3], N=table[:, 3:6], U=table[:, 6:8], V=table[:, 8:10], C=table[:, 10:14], F=back.ravel()[whole["F"]], name="M_SHEET")
    blob, views, accs, prims = b"", [], [], []

    def put(a, kind, shape, extra=None):
        nonlocal blob
        raw = a.astype(kind).tobytes()
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw)))
        blob += raw + b"\0" * (-len(raw) % 4)
        accs.append(dict(bufferView=len(views) - 1, componentType={"f4": 5126, "u1": 5121, "u4": 5125}[kind], count=len(a), type=shape, **(extra or {})))
        return len(accs) - 1

    for part in parts + [whole]:
        if len(part["F"]) == 0:
            continue
        used, faces = np.unique(part["F"], return_inverse=True)
        p = part["P"][used]
        at = dict(POSITION=put(p, "f4", "VEC3", dict(min=p.min(0).tolist(), max=p.max(0).tolist())), NORMAL=put(part["N"][used], "f4", "VEC3"),
                  TEXCOORD_0=put(part["U"][used], "f4", "VEC2"))
        if "V" in part:
            at["TEXCOORD_1"] = put(part["V"][used], "f4", "VEC2")
        # Linear 8 bit would step in the dark dyes: colours stay float, only this file is larger.
        at["COLOR_0"] = put(part["C"][used], "f4", "VEC4")
        prims.append(dict(attributes=at, indices=put(faces.reshape(-1), "u4", "SCALAR"), material=names.index(part["name"])))
    doc.update(bufferViews=views, accessors=accs, buffers=[dict(byteLength=len(blob))])
    doc["meshes"] = [dict(name="kit", primitives=prims)]
    doc["nodes"], doc["scenes"], doc["scene"] = [dict(mesh=0, name="kit")], [dict(nodes=[0])], 0
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    size = 28 + len(text) + len(blob)
    open(path, "wb").write(struct.pack("<4sIIII", b"glTF", 2, size, len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob)
    print("sheet surface:", len(whole["F"]), "triangles,", len(whole["P"]), "vertices")


if __name__ == "__main__":
    recipe, source, target = sys.argv[1:4]
    document, surfaces = load(source)
    made = {"lantern": make_lantern, "candle": make_candle}.get(recipe, lambda p: make_sheets(p, RECIPES[recipe]))(surfaces)
    save(document, surfaces, made, target)
