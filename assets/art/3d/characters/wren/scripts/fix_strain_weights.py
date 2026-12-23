"""Pesi senza strappi per i vestiti di Wren (22/12/2026).

Uso:
  python3 -I fix_strain_weights.py <outfit.glb> <out.glb> <corpo.glb> <clip.glb>

Da eseguire per ultimo, dopo add_cloth_bones.py (che riconosce le falde dai pesi di prima). Cambia solo i pesi della maglia dei vestiti (fino a otto ossa per vertice):
forma, UV e texture restano identiche byte per byte.

I pesi automatici avevano macchie sbagliate (interno del ginocchio legato al bacino, tracolla e falde a salti): da
fermi non si vede, in affondo i triangoli si tirano come stracci. Lo script mette il vestito in pose difficili, trova
i vertici con gli spigoli piu' tesi e ricalcola i loro pesi sfumandoli da quelli buoni intorno (equazione di Laplace
sulla superficie). Fodera e stoffa, che si toccano di schiena, sono legate: si piegano insieme e una non buca l'altra.
Dove la gamba buca comunque la falda, la falda prende i pesi della gamba che copre e ci si appoggia sopra (cover_legs).
Limite: accovacciandosi la coscia sale fino all'orizzontale e il ginocchio esce ancora dalle falde davanti.
"""
import json
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

POSES = [("Blade_Cut1", 0.2), ("Blade_Cut1", 0.35), ("Blade_Cut2", 0.2), ("Blade_Cut2", 0.35), ("Blade_Cut3", 0.185),
         ("Blade_Cut3", 0.4), ("Dodge_Back", 0.2), ("Jog_Fwd_Loop", 0.2), ("Jog_Fwd_Loop", 0.5), ("Sprint_Loop", 0.15), ("Sprint_Loop", 0.4),
         ("Roll", 0.4), ("Roll", 0.7), ("Crouch_Fwd_Loop", 0.4), ("Jump_Start", 0.3)]
ROUNDS, THICK, STRETCH, SLACK, LINING, FOLD, COVER, PIN, SHIN = 3, 0.022, 1.7, 0.006, 0.03, 0.45, 0.0, 0.2, 0.55
FACE_NAMES = (("texture_pbr_20250901", "T_Wren_Face_BC"), ("texture_pbr_20250901_normal", "T_Wren_Face_N"),
              ("texture_pbr_20250901_metallic-texture_pbr_20250901_roughness", "T_Wren_Face_MR"))
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
SIZES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class Glb:
    def __init__(self, path):
        raw = open(path, "rb").read()
        size = struct.unpack("<I", raw[12:16])[0]
        self.doc = json.loads(raw[20:20 + size])
        self.data = bytearray(raw[28 + size:])
        self.parent = {c: i for i, n in enumerate(self.doc["nodes"]) for c in n.get("children", [])}

    def read(self, index):
        a = self.doc["accessors"][index]
        view = self.doc["bufferViews"][a["bufferView"]]
        wide = SIZES[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(bytes(self.data[start:start + a["count"] * wide * TYPES[a["componentType"]]().nbytes]),
                             TYPES[a["componentType"]]).reshape(-1, wide)

    def write(self, index, table):
        a = self.doc["accessors"][index]
        view = self.doc["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = table.astype(TYPES[a["componentType"]]).tobytes()
        self.data[start:start + len(raw)] = raw

    def append(self, like, table):
        """nuovo accessorio dello stesso tipo di like, in coda ai dati"""
        model = self.doc["accessors"][like]
        raw = table.astype(TYPES[model["componentType"]]).tobytes()
        self.data += b"\0" * (-len(self.data) % 4)
        self.doc["bufferViews"].append({"buffer": 0, "byteOffset": len(self.data), "byteLength": len(raw), "target": 34962})
        self.data += raw + b"\0" * (-len(raw) % 4)
        self.doc["buffers"][0]["byteLength"] = len(self.data)
        self.doc["accessors"].append({"bufferView": len(self.doc["bufferViews"]) - 1, "componentType": model["componentType"],
                                      "count": len(table), "type": "VEC4"})
        return len(self.doc["accessors"]) - 1

    def save(self, path):
        text = json.dumps(self.doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(self.data)))
            f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
            f.write(struct.pack("<II", len(self.data), 0x004E4942) + self.data)

    def pose(self, clip, time):
        local = [[n.get("translation", [0, 0, 0]), n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1])]
                 for n in self.doc["nodes"]]
        parts = ("translation", "rotation", "scale")
        for c in clip["channels"]:
            if c["target"]["path"] not in parts:
                continue
            sampler = clip["samplers"][c["sampler"]]
            keys, values = self.read(sampler["input"])[:, 0], self.read(sampler["output"])
            i = int(np.clip(np.searchsorted(keys, time), 1, max(len(keys) - 1, 1)))
            now = values[0]
            if len(keys) > 1:
                f = np.clip((time - keys[i - 1]) / (keys[i] - keys[i - 1]), 0, 1)
                a, b = values[i - 1], values[i]
                if c["target"]["path"] == "rotation" and a @ b < 0:
                    b = -b
                now = a * (1 - f) + b * f
            local[c["target"]["node"]][parts.index(c["target"]["path"])] = now
        world = {}

        def place(i):
            if i not in world:
                (t, r, s), m = local[i], np.eye(4)
                x, y, z, w = np.array(r) / np.linalg.norm(r)
                m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s)
                m[:3, 3] = t
                world[i] = place(self.parent[i]) @ m if i in self.parent else m
            return world[i]

        return {n.get("name"): place(i) for i, n in enumerate(self.doc["nodes"])}


def on_triangles(points, corners):
    """punto piu' vicino su un triangolo per ogni punto: coordinate baricentriche e distanza"""
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    ab, ac, ap = b - a, c - a, points - a
    d = [(x * y).sum(1) for x, y in ((ab, ab), (ab, ac), (ac, ac), (ap, ab), (ap, ac))]
    den = np.maximum(d[0] * d[2] - d[1] ** 2, 1e-18)
    v, u = (d[2] * d[3] - d[1] * d[4]) / den, (d[0] * d[4] - d[1] * d[3]) / den
    bary = np.stack([1 - v - u, v, u], 1)
    best, gap = bary.copy(), np.where((bary >= 0).all(1), np.linalg.norm((bary[:, :, None] * corners).sum(1) - points, axis=1), np.inf)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        side = corners[:, j] - corners[:, i]
        t = np.clip(((points - corners[:, i]) * side).sum(1) / np.maximum((side ** 2).sum(1), 1e-18), 0, 1)
        far = np.linalg.norm(corners[:, i] + side * t[:, None] - points, axis=1)
        less = far < gap
        best[less] = 0
        best[less, i], best[less, j] = 1 - t[less], t[less]
        gap = np.minimum(gap, far)
    return best, gap


def main(src, dst, *sources):
    outfit = Glb(src)
    skin = outfit.doc["skins"][0]
    names = [outfit.doc["nodes"][i]["name"] for i in skin["joints"]]
    bind = outfit.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    prim = outfit.doc["meshes"][0]["primitives"][0]  # il primo pezzo sono i vestiti, gli altri mani e testa
    at = prim["attributes"]
    points = outfit.read(at["POSITION"]).astype(float)
    joints, weights = outfit.read(at["JOINTS_0"]), outfit.read(at["WEIGHTS_0"]).astype(float)
    if "JOINTS_1" in at:
        joints = np.c_[joints, outfit.read(at["JOINTS_1"])]
        weights = np.c_[weights, outfit.read(at["WEIGHTS_1"])]
    if outfit.doc["accessors"][at["WEIGHTS_0"]]["componentType"] != 5126:
        raise SystemExit("pesi non in float: caso non previsto")
    _, first, weld = np.unique(np.round(points / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    weld = weld.ravel()
    p = points[first]
    n = len(p)
    w = np.zeros((n, len(names)))
    for c in range(joints.shape[1]):
        np.add.at(w, (np.arange(n), joints[first, c]), weights[first, c])
    w /= w.sum(1, keepdims=True)
    tri = weld[outfit.read(prim["indices"]).reshape(-1, 3)]
    raw = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1)
    edge, count = np.unique(raw[raw[:, 0] != raw[:, 1]], axis=0, return_counts=True)
    length = np.linalg.norm(p[edge[:, 0]] - p[edge[:, 1]], axis=1)
    normal = np.zeros((n, 3))
    flat = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    for c in range(3):
        np.add.at(normal, tri[:, c], flat)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    # coppie schiena contro schiena: due facce dello stesso strato di stoffa, non due gambe vicine
    pair = cKDTree(p).query_pairs(THICK, output_type="ndarray")
    way = p[pair[:, 1]] - p[pair[:, 0]]
    away = np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    way = way / away
    layer = ((normal[pair[:, 0]] * way).sum(1) < -0.75) & ((normal[pair[:, 1]] * way).sum(1) > 0.75)
    pair = pair[layer]
    fixed = np.zeros(n, bool)  # mani, testa e bordo del collo restano come sono
    fixed[edge[count == 1].ravel()] = True
    still = [i for i, name in enumerate(names) if any(k in name for k in ("hand", "f_", "thumb", "palm", "head"))]
    fixed |= w[:, still].sum(1) > 0.4
    links = np.concatenate([edge, pair])
    force = np.concatenate([np.clip(0.01 / np.maximum(length, 1e-4), 0.2, 5), np.full(len(pair), 0.6)])
    graph = coo_matrix((np.tile(force, 2), (np.concatenate([links[:, 0], links[:, 1]]), np.concatenate([links[:, 1], links[:, 0]]))), (n, n)).tocsr()
    laplace = diags(np.asarray(graph.sum(1)).ravel()) - graph
    # le ossa CLOTH non hanno clip: qui seguono rigide il primo osso del corpo che hanno sopra
    guide = []
    for i in skin["joints"]:
        while outfit.doc["nodes"][i]["name"].startswith("CLOTH"):
            i = outfit.parent[i]
        guide.append(names.index(outfit.doc["nodes"][i]["name"]))
    frames, used = [], []
    for path in sources:
        body = Glb(path)
        clips = {a["name"]: a for a in body.doc.get("animations", [])}
        for clip, time in POSES:
            if clip in clips:
                world = body.pose(clips[clip], time)
                moves = np.stack([world[k] @ b if k in world else np.eye(4) for k, b in zip(names, bind)])
                frames.append(moves[guide])
                used.append((clip, time))
    # e le falde che oscillano: tutte in fuori, tutte in dentro, una si' e una no
    heads = np.linalg.inv(bind)[:, :3, 3]
    still_frames = len(frames)
    swinging = [i for i, k in enumerate(names) if k.startswith("CLOTH-") and k != "CLOTH-root"]
    for swing in (lambda k: 28, lambda k: -14, lambda k: 24 * (-1) ** k) if swinging else ():
        moves = np.repeat(np.eye(4)[None], len(names), 0)
        for i in swinging:  # .1 viene prima di .2
            chain, link = names[i][6:].split(".")
            out = np.array([heads[i][0], 0, heads[i][2]])
            axis = np.cross([0, 1, 0], out / max(np.linalg.norm(out), 1e-6))
            angle = -np.radians(swing(int(chain))) * (0.6 if link == "2" else 1)
            k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
            turned = np.eye(4)
            turned[:3, :3] = np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k
            turned[:3, 3] = heads[i] - turned[:3, :3] @ heads[i]
            moves[i] = (moves[names.index(f"CLOTH-{chain}.1")] if link == "2" else np.eye(4)) @ turned
        frames.append(moves)
    wide = np.c_[p, np.ones(n)]

    def tension(table):
        """per ogni spigolo, il peggior allungamento nelle pose"""
        worst = np.zeros(len(edge))
        for turn, m in enumerate(frames):
            q = np.einsum("vb,bij,vj->vi", table, m, wide, optimize=True)[:, :3]
            now = np.linalg.norm(q[edge[:, 0]] - q[edge[:, 1]], axis=1)
            worst = np.maximum(worst, (now - SLACK) / np.maximum(length, 0.002))
            if turn >= still_frames:  # qui il corpo e' fermo: conta anche lo scalino tra due vertici, che fa una piega netta
                step = np.linalg.norm((q - p)[edge[:, 0]] - (q - p)[edge[:, 1]], axis=1)
                worst = np.maximum(worst, np.where(step > FOLD * length + 0.003, STRETCH + 0.01, 0))
        return worst

    def turned_normals(q):
        way = np.zeros((n, 3))
        flat = np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]])
        for c in range(3):
            np.add.at(way, tri[:, c], flat)
        return way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-12)

    tails = [i for i, k in enumerate(names) if k.startswith("CLOTH-") and k[6:7].isdigit() and k[6] != "7"]
    coat = w[:, tails].sum(1) > 0.01

    def cover_legs():
        """dove in una posa la gamba buca la falda, la falda prende i pesi della gamba che copre: ci si appoggia sopra"""
        nonlocal w, pinned
        if not tails:
            return
        bones = [i for i, k in enumerate(names) if "thigh" in k or "shin" in k]
        leg = ~coat & (w[:, bones].sum(1) > 0.6) & (p[:, 1] > 0.25) & (p[:, 1] < 0.86) & ((w[:, bones].max(1)) > 0.4)
        legs, cloth = np.nonzero(leg)[0], np.nonzero(coat)[0]
        under = np.zeros((len(cloth), len(names)))
        for side in (-1, 1):  # ogni falda guarda solo la gamba dalla sua parte
            mine, his = np.sign(p[cloth, 0] + 1e-6) == side, legs[np.sign(p[legs, 0] + 1e-6) == side]
            far, near = cKDTree(p[his]).query(p[cloth[mine]], 24)
            share = 1 / (far + 0.02) ** 2
            under[mine] = (w[his[near]] * (share / share.sum(1, keepdims=True))[:, :, None]).sum(1)
        for side in "LR":  # sotto il ginocchio la stoffa pende: si piega meno dello stinco
            shin, thigh = names.index(f"DEF-shin.{side}"), names.index(f"DEF-thigh.{side}")
            under[:, thigh] += (1 - SHIN) * under[:, shin]
            under[:, shin] *= SHIN
        need = np.zeros(n)
        for m in [f for f, (clip, _) in zip(frames, used) if clip not in ("Roll", "Crouch_Fwd_Loop", "Jump_Start")]:
            place = lambda table, at: np.einsum("vb,bij,vj->vi", table, m, wide[at], optimize=True)[:, :3]
            whole = place(w, np.arange(n))
            way, tree = turned_normals(whole)[legs], cKDTree(whole[legs])
            open_ = np.ones(len(cloth), bool)
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                q = place((1 - t) * w[cloth] + t * under, cloth)
                far, near = tree.query(q, 4)
                depth = ((q[:, None] - whole[legs[near]]) * way[near]).sum(2)
                hit = (depth < COVER).mean(1) > 0.5
                hit &= far[:, 0] < 0.13
                need[cloth[open_ & ~hit]] = np.maximum(need[cloth[open_ & ~hit]], t)
                open_ &= hit
            need[cloth[open_]] = 1.0
        base, t = need.copy(), need.copy()
        ends = np.concatenate([links, links[:, ::-1]])
        ends = ends[coat[ends[:, 0]] & coat[ends[:, 1]]]
        many = np.maximum(np.bincount(ends[:, 0], minlength=n), 1)
        for _ in range(80):
            t = np.maximum(base, 0.985 * np.bincount(ends[:, 0], t[ends[:, 1]], n) / many)
        for _ in range(12):
            t = np.where(coat, (t + np.bincount(ends[:, 0], t[ends[:, 1]], n) / many) / 2, 0)
        t *= np.clip((0.90 - p[:, 1]) / 0.12, 0, 1)  # alla cintura la falda resta sul bacino
        pinned |= t > 0.3
        w[cloth] = (1 - t[cloth, None]) * w[cloth] + t[cloth, None] * under
        w = np.maximum(w - np.sort(w, 1)[:, -9][:, None], 0)
        w /= w.sum(1, keepdims=True)
        print(f"falda: {len(cloth)} vertici, bucati {int((need > 0).sum())}, seguono la gamba per piu' di meta' {int((t > 0.5).sum())}")

    def relax(rounds):
        """rifa' i pesi dei vertici tesi sfumandoli da quelli buoni; dove la falda copre la gamba si muovono meno"""
        nonlocal w
        start, bad = w.copy(), np.zeros(n, bool)
        for turn in range(rounds):
            pull = tension(w)
            print(f"giro {turn}: tesi {(pull > STRETCH).sum()}, molto tesi {(pull > 4).sum()}, da rifare {bad.sum()}", flush=True)
            bad[edge[pull > STRETCH].ravel()] = True
            for _ in range(3 if turn == 0 else 1):
                grow = np.zeros(n, bool)
                grow[edge[bad[edge[:, 0]], 1]] = grow[edge[bad[edge[:, 1]], 0]] = True
                bad |= grow
            bad &= ~fixed
            hold = np.where(fixed, 1e4, np.where(bad, np.where(pinned, PIN, 1e-4), 1.0))
            w = splu((laplace + diags(hold)).tocsc()).solve(hold[:, None] * start)
            w = np.maximum(w, 0)
            w[w < 0.002] = 0
            w = np.maximum(w - np.sort(w, 1)[:, -9][:, None], 0)  # otto ossa al massimo, senza salti tra un vertice e l'altro
            w /= w.sum(1, keepdims=True)

    pinned = np.zeros(n, bool)
    relax(ROUNDS)
    for _ in range(3 if tails else 0):  # sfumando, qualche punto torna a bucarsi: si ripete
        cover_legs()
        relax(2)
    # la fodera guarda verso l'osso: prende i pesi della stoffa che ha alle spalle, cosi' piegandosi non la buca
    limb = {k: (names.index(k), names.index(j)) for side in "LR" for k, j in (
        (f"DEF-upper_arm.{side}", f"DEF-forearm.{side}"), (f"DEF-forearm.{side}", f"DEF-hand.{side}"))}
    middle = np.stack([np.zeros(n), p[:, 1], np.zeros(n)], 1)  # l'asse del corpo
    for k, (a, b) in limb.items():
        mine = w.argmax(1) == a
        t = np.clip((p[mine] - heads[a]) @ (heads[b] - heads[a]) / ((heads[b] - heads[a]) ** 2).sum(), 0, 1)
        middle[mine] = heads[a] + t[:, None] * (heads[b] - heads[a])
    out = p - middle
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
    inward = ((normal * out).sum(1) < -0.3) & ~fixed
    shell = tri[~inward[tri].any(1) & (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
    face = np.cross(p[shell[:, 1]] - p[shell[:, 0]], p[shell[:, 2]] - p[shell[:, 0]])
    face /= np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-12)
    todo = np.nonzero(inward)[0]
    _, near = cKDTree(p[shell].mean(1)).query(p[todo], 24)
    gap, new = np.full(len(todo), np.inf), w[todo].copy()
    for c in range(24):
        f = shell[near[:, c]]
        bary, far = on_triangles(p[todo], p[f])
        spot = (bary[:, :, None] * p[f]).sum(1)
        behind = (((spot - p[todo]) * normal[todo]).sum(1) < -0.75 * far) & ((face[near[:, c]] * normal[todo]).sum(1) < -0.3)
        take = behind & (far < gap) & (far < np.where(coat[todo], 1.7 * LINING, LINING))
        gap[take] = far[take]
        new[take] = (bary[take, :, None] * w[f[take]]).sum(1)
    done = np.zeros(n, bool)
    done[todo[np.isfinite(gap)]] = True
    aim = w.copy()
    aim[todo] = new
    ring = done.copy()  # intorno alla fodera i pesi si raccordano
    for _ in range(4):
        ring[edge[ring[edge[:, 0]], 1]] = ring[edge[ring[edge[:, 1]], 0]] = True
    hold = np.where(fixed, 1e4, np.where(done, 6.0, np.where(ring, 0.02, 50.0)))
    w = splu((laplace + diags(hold)).tocsc()).solve(hold[:, None] * aim)
    w[w < 0.002] = 0
    w = np.maximum(w - np.sort(w, 1)[:, -9][:, None], 0)
    w /= w.sum(1, keepdims=True)
    pull = tension(w)
    print(f"fodera: {int(done.sum())} vertici su {len(todo)}, distanza media {gap[np.isfinite(gap)].mean():.4f}")
    print(f"fine: tesi {(pull > STRETCH).sum()}, molto tesi {(pull > 4).sum()}")
    order = np.argsort(-w, 1)[:, :8]
    top = np.take_along_axis(w, order, 1)
    top /= top.sum(1, keepdims=True)
    order[top == 0] = 0
    outfit.write(at["JOINTS_0"], order[weld, :4])
    outfit.write(at["WEIGHTS_0"], top[weld, :4])
    for key, table in (("JOINTS", order), ("WEIGHTS", top)):
        if f"{key}_1" in at:
            outfit.write(at[f"{key}_1"], table[weld, 4:])
        else:
            at[f"{key}_1"] = outfit.append(at[f"{key}_0"], table[weld, 4:])
    # la cache della CI conserva solo le texture che si chiamano *_T_*: quelle del viso avevano il nome della base
    for item in outfit.doc["images"]:
        for old, new in FACE_NAMES:
            if item.get("name") == old:
                item["name"] = new
    outfit.save(dst)


if __name__ == "__main__":
    main(*sys.argv[1:])
