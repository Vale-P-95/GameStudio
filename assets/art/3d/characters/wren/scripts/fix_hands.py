"""Mani di Wren sulle ossa: ogni dito segue le sue tre falangi, in tutti i vestiti (22/12/2026).

Uso:
  blender -b --python fix_hands.py -- <outfit.glb> <out.glb> [index,middle,ring,pinky]

Le basi dei vestiti hanno braccia 8 cm piu' corte dello scheletro: le punte delle dita finivano dove cominciano le
ossa delle dita, i pesi andavano a pollice e indice, il pugno non si chiudeva e le armi sembravano fluttuare.
Qui la mano modellata va sulle ossa a riposo: nocche su DEF-f_*.01, dita distese lungo le falangi, pollice sul suo osso.
La mano non cambia taglia; l'allungamento si distribuisce su tutto il braccio.
`--cuff` (cold) ridipinge il risvolto chiaro della manica dal lato del corpo, come il lato esterno.
Il terzo argomento serve quando due dita sono fuse nella base: "index,middle+ring,pinky". Un dito che manca
dall'elenco delle punte (il mignolo corto di cedar) si cerca accanto all'ultimo trovato. Poi si rifanno i pesi di mano e dita. Scheletro e pose non cambiano,
quindi la presa di un'arma regolata su DEF-hand vale uguale per ogni vestito.
La reticella (M_AccWaterNet) era legata al braccio: ora pende dalla cintura, sul fianco destro.
"""
import heapq
import sys

import bpy
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
LONG = ("f_index", "f_middle", "f_ring", "f_pinky")
SHOULDER = -0.42  # lungo il braccio, nello spazio di DEF-hand: dove comincia l'allungamento
HAND = 0.185  # dal polso alla punta del medio, nello scheletro: la mano modellata ha la stessa taglia
NET_BELT = np.array([0.155, 0.155, 1.05])  # gancio della reticella: distanza dall'asse del corpo e altezza della cintura
NET_LEAN, NET_SIDE = 19, 24  # gradi: inclinazione verso il cappotto, giro verso il davanti
SOFT = 0.22  # meta' della sfumatura fra due falangi, in frazioni di falange
order_arg = sys.argv[sys.argv.index("--") + 3:]
FINGERS = [f.split("+") for f in (order_arg[0] if order_arg and "," in order_arg[0] else "index,middle,ring,pinky").split(",")]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("WrenOutfit"))
me = body.data
world = np.array(body.matrix_world)
co = np.array([v.co for v in me.vertices]) @ world[:3, :3].T + world[:3, 3]
_, joint = np.unique(np.round(co, 5), axis=0, return_inverse=True)
joint = joint.ravel()
count = joint.max() + 1
spot = np.zeros((count, 3))
spot[joint] = co
edges = np.unique(np.sort(joint[np.array([e.vertices[:] for e in me.edges])], 1), axis=0)
edges = edges[edges[:, 0] != edges[:, 1]]
names = [g.name for g in body.vertex_groups]
old = [dict() for _ in range(count)]
for v in me.vertices:
    old[joint[v.index]] = {names[g.group]: g.weight for g in v.groups}
hung = np.zeros(count, bool)  # la reticella pende dal fianco, non dal braccio
for poly in me.polygons:
    if "Net" in me.materials[poly.material_index].name:
        hung[joint[list(poly.vertices)]] = True


def step(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def turn(a, b):
    """La rotazione piu' corta che porta la direzione a sulla direzione b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def smooth_line(points, rounds=6):
    points = points.copy()
    for _ in range(rounds):
        points[1:-1] = (points[:-2] + 2 * points[1:-1] + points[2:]) / 4
    return points


def held_arm(old, S):
    keys = {f"DEF-{b}.{S}" for b in ("forearm", "hand", "thumb.01", "thumb.02")}
    return np.array([sum(w for k, w in o.items() if k in keys) for o in old])


def inside_hand(arm, q, wrist, count):
    out = np.zeros(count, bool)
    out[arm[q[arm, 1] > wrist + 0.015]] = True
    return out


new_spot = spot.copy()
new_weights = {}
cuffs = []  # per braccio: verso del dorso, vertici della manica, quota
paint = []  # per mano: verso del dorso, vertici, quota sul dito, quanto e' dito
for S in "RL":
    frame = np.array(rig.matrix_world @ rig.data.bones[f"DEF-hand.{S}"].matrix_local)
    local = lambda p: (np.asarray(p) - frame[:3, 3]) @ frame[:3, :3]
    bone = lambda n: (local(rig.matrix_world @ rig.data.bones[n].head_local), local(rig.matrix_world @ rig.data.bones[n].tail_local))
    q = local(spot)
    elbow = bone(f"DEF-forearm.{S}")[0]
    # il braccio dal mezzo dell'avambraccio in giu': la componente piu' grande che non sia un oggetto appeso
    region = (np.abs(q[:, 0]) < 0.12) & (q[:, 1] > elbow[1] * 0.92) & (q[:, 1] < 0.25) & (np.abs(q[:, 2]) < 0.135)
    region &= ~hung
    region &= np.array([any(k.endswith(S) and w > 0.2 for k, w in o.items()) for o in old])
    live = edges[region[edges].all(1)]
    near = [[] for _ in range(count)]
    for (a, b), w in zip(live, np.linalg.norm(q[live[:, 0]] - q[live[:, 1]], axis=1)):
        near[a].append((b, w))
        near[b].append((a, w))
    label, pools = np.full(count, -1), []
    for s in np.nonzero(region)[0]:
        if label[s] < 0:
            pool, stack = [s], [s]
            label[s] = len(pools)
            while stack:
                for b, _ in near[stack.pop()]:
                    if label[b] < 0:
                        label[b] = len(pools)
                        stack.append(b)
                        pool.append(b)
            pools.append(np.array(pool))
    axis_gap = [np.linalg.norm(np.median(q[p], 0)[[0, 2]]) if len(p) > 300 else 9 for p in pools]
    arm = pools[int(np.argmin(axis_gap))]
    # distanza lungo la superficie dal bordo alto dell'avambraccio
    walk = np.full(count, np.inf)
    heap = [(0.0, int(i)) for i in arm[q[arm, 1] < q[arm, 1].min() + 0.012]]
    for _, i in heap:
        walk[i] = 0
    while heap:
        d, i = heapq.heappop(heap)
        if d > walk[i]:
            continue
        for b, w in near[i]:
            if d + w < walk[b]:
                walk[b] = d + w
                heapq.heappush(heap, (d + w, b))
    # dita: le punte si staccano alzando la soglia; ogni dito comincia dove si unisce agli altri
    leaves, level = {}, walk[arm].max()
    group = np.full(count, -1)
    order = arm[np.argsort(-walk[arm])]
    parent = {}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    peak, member, branches = {}, {}, []
    for i in order:
        parent[i] = i
        peak[i], member[i] = walk[i], [i]
        for b, _ in near[i]:
            if b in parent:
                a, c = root(i), root(b)
                if a == c:
                    continue
                if peak[a] < peak[c]:
                    a, c = c, a
                if peak[c] - walk[i] > 0.016 and len(member[c]) > 12:  # due punte vere si incontrano: due dita
                    for r in (a, c):
                        if peak[r] - walk[i] > 0.016:
                            branches.append((walk[i], peak[r], list(member[r])))
                parent[c] = a
                member[a] = member[a] + member[c]
    # si tengono i rami che non ne contengono altri
    sets = [set(b[2]) for b in branches]
    tips = [b for n, b in enumerate(branches) if not any(m != n and sets[m] < sets[n] for m in range(len(sets)))]
    unique = []
    for b in tips:
        if not any(set(b[2]) == set(u[2]) for u in unique):
            unique.append(b)
    tips = sorted(unique, key=lambda b: -(b[1] - b[0]))
    print("HANDS", S, "braccio", len(arm), "punte", [(round(b[1] - b[0], 3), len(b[2]), q[b[2][0]].round(3).tolist()) for b in tips])

    WRIST = max(q[b[2], 1].max() for b in tips) - HAND
    # una linea per dito, dalla punta alla nocca
    def finger_line(pool, chain, thumb=False):
        pool = np.asarray(pool)
        w = walk[pool]
        top = pool[w > w.max() - 0.004]
        cuts = np.arange(w.max() - 0.010, w.min() + 0.004, -0.008)
        points = [q[top].mean(0)] + [q[pool[np.abs(w - c) < 0.006]].mean(0) for c in cuts if (np.abs(w - c) < 0.006).sum() > 4]
        points = smooth_line(np.array(points), 2)
        way = points[-1] - points[max(0, len(points) - 4)]
        way = way / np.linalg.norm(way) + np.array([0, -0.8, 0])
        if thumb:  # la radice del pollice sta quasi al polso
            way = np.array([points[-1][0] * 0.3, WRIST + 0.02, points[-1][2] * 0.3]) - points[-1]
        have = np.linalg.norm(np.diff(points, axis=0), axis=1).sum()
        back = np.clip(chain - have, 0.012, 0.08 if thumb else 0.055)
        return np.vstack([points, points[-1] + way / np.linalg.norm(way) * back])[::-1]  # dalla nocca alla punta

    chains = {}
    for f in LONG + ("thumb",):
        joints = [bone(f"DEF-{f}.0{n}.{S}")[0] for n in (1, 2, 3)] + [bone(f"DEF-{f}.03.{S}")[1]]
        chains[f] = np.array(joints)
    size = {f: np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for f, c in chains.items()}
    pools = [np.array(b[2]) for b in tips[:5]]
    pools.sort(key=lambda p: -np.median(q[p[:12], 2]))
    owner = {"thumb": pools[0]}
    for names_, pool in zip(FINGERS, pools[1:]):
        if len(names_) == 1:
            owner["f_" + names_[0]] = pool
        else:  # due dita fuse: la meta' verso il pollice e l'altra
            side = q[pool, 2] - np.polyval(np.polyfit(q[pool, 1], q[pool, 2], 1), q[pool, 1])
            owner["f_" + names_[0]], owner["f_" + names_[1]] = pool[side > 0], pool[side <= 0]
    taken = np.concatenate(list(owner.values()))
    for f in LONG:
        if f not in owner:
            last = owner[LONG[LONG.index(f) - 1]]
            edge = q[last, 2].min()
            free = np.setdiff1d(arm, taken)
            free = free[(q[free, 2] < edge + 0.004) & (q[free, 1] > 0)]
            tip = free[np.argmax(q[free, 1])]
            owner[f] = free[np.linalg.norm(q[free] - q[tip], axis=1) < 0.026]
    lines = {f: finger_line(p, size[f], f == "thumb") for f, p in owner.items()}

    # il palmo: la rotazione rigida che porta polso e nocche sulle ossa
    ring = arm[np.abs(q[arm, 1] - WRIST) < 0.008]
    wrist = (q[ring].min(0) + q[ring].max(0)) / 2
    A = np.array([wrist, wrist] + [lines[f][0] for f in LONG])
    B = np.array([[0, 0, 0], [0, 0, 0]] + [chains[f][0] for f in LONG], float)
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    palm = lambda p: (p - ca) @ R.T + cb
    print("HANDS", S, "polso", wrist.round(3), "->", palm(wrist).round(3), "nocche fuori di",
          {f: float(np.linalg.norm(palm(lines[f][0]) - chains[f][0]).round(3)) for f in LONG + ("thumb",)},
          "lunghezza", {f: (float(np.linalg.norm(np.diff(lines[f], axis=0), axis=1).sum().round(3)), float(size[f].round(3))) for f in lines})

    # quanto un punto appartiene a ogni dito, e a che altezza della sua catena
    hand = arm[q[arm, 1] > WRIST - 0.03]
    where = {}
    share = np.zeros((count, 5))
    ORDER = LONG + ("thumb",)
    for n, f in enumerate(ORDER):
        line = lines[f]
        long_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        best, along = np.full(count, np.inf), np.zeros(count)
        for i in range(len(line) - 1):
            d = line[i + 1] - line[i]
            t = (q - line[i]) @ d / (d @ d)
            t = np.clip(t, -9 if i == 0 else 0, 9 if i == len(line) - 2 else 1)
            r = np.linalg.norm(q - line[i] - t[:, None] * d, axis=1)
            near_ = r < best
            best[near_], along[near_] = r[near_], (long_[i] + t * (long_[i + 1] - long_[i]))[near_]
        where[f] = (along / long_[-1], long_[-1])
        share[:, n] = np.exp(-np.minimum(best, 0.1) ** 2 / (2 * 0.007 ** 2)) + 1e-9
    share[:, 4] *= 0.6
    share /= share.sum(1, keepdims=True)
    own = np.full(count, -1)
    for n, f in enumerate(ORDER):
        own[owner[f]] = n
    fused = {n for names_ in FINGERS if len(names_) > 1 for n in (ORDER.index("f_" + names_[0]), ORDER.index("f_" + names_[1]))}
    if len(pools) < 5:
        fused |= {ORDER.index(f) for f in LONG if f not in ["f_" + x for names_ in FINGERS[:len(pools) - 1] for x in names_]}
        fused |= {min(fused) - 1} if len(FINGERS) > len(pools) - 1 else set()
    sure = np.zeros(count, bool)
    for n in range(5):
        k = own == n
        if n not in fused:
            share[k] = np.eye(5)[n]
            sure |= k
        else:
            keep = np.array([m in fused for m in range(5)], float)
            share[k] = share[k] * keep / np.maximum((share[k] * keep).sum(1, keepdims=True), 1e-9)
    ea, eb = np.concatenate([live[:, 0], live[:, 1]]), np.concatenate([live[:, 1], live[:, 0]])
    deg = np.maximum(np.bincount(ea, minlength=count), 1)[:, None]

    def relax(table, fixed, rounds):
        for _ in range(rounds):
            mean = np.stack([np.bincount(ea, table[eb, c], count) for c in range(table.shape[1])], 1) / deg
            table = np.where(fixed[:, None], table, (table + mean) / 2)
        return table

    share = relax(share, sure, 6)
    # pesi: palmo e tre falangi per dito
    table = np.zeros((count, 16))  # 0 = DEF-hand, poi 3 per dito
    for n, f in enumerate(ORDER):
        along = where[f][0]
        cut = np.linalg.norm(np.diff(chains[f], axis=0), axis=1).cumsum() / size[f]
        seg = np.diff(np.concatenate([[0], cut]))
        in1 = step(-0.55 * seg[0], 0.45 * seg[0], along)
        in2 = step(cut[0] - SOFT * seg[0], cut[0] + SOFT * seg[1], along)
        in3 = step(cut[1] - SOFT * seg[1], cut[1] + SOFT * seg[2], along)
        table[:, 0] += share[:, n] * (1 - in1)
        table[:, 1 + 3 * n] = share[:, n] * in1 * (1 - in2)
        table[:, 2 + 3 * n] = share[:, n] * in1 * in2 * (1 - in3)
        table[:, 3 + 3 * n] = share[:, n] * in1 * in2 * in3
    table = relax(table, np.zeros(count, bool), 2)
    table /= table.sum(1, keepdims=True)

    # per il colore conta la distanza dalla punta: la catena del pollice comincia gia' nel palmo
    reach_ = (share * np.stack([1 - (1 - where[f][0]) * where[f][1] / size["f_middle"] for f in ORDER], 1)).sum(1)
    back_way = R.T @ np.array([1.0 if S == "R" else -1.0, 0, 0])
    cuff_ = (held_arm(old, S) > 0.5) & (q[:, 1] > -0.3) & (q[:, 1] < WRIST + 0.05) & ~hung
    cuffs.append((frame[:3, :3] @ back_way, cuff_, q[:, 1].copy()))
    paint.append((frame[:3, :3] @ back_way, inside_hand(arm, q, WRIST, count), reach_))

    # ogni falange porta il suo tratto di dito sull'osso, senza cambiare spessore
    moved = table[:, :1] * palm(q)
    for n, f in enumerate(ORDER):
        line = lines[f]
        long_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]) / where[f][1]
        cut = np.concatenate([[0], np.linalg.norm(np.diff(chains[f], axis=0), axis=1).cumsum() / size[f]])
        joints = np.stack([np.interp(cut, long_, line[:, c]) for c in range(3)], 1)
        for i in range(3):
            a, b, c, d = joints[i], joints[i + 1], chains[f][i], chains[f][i + 1]
            spin = turn(R @ (b - a), d - c) @ R
            way = (b - a) / np.linalg.norm(b - a)
            rel = q - a
            rel = rel + ((rel @ way) * (np.linalg.norm(d - c) / np.linalg.norm(b - a) - 1))[:, None] * way
            moved += table[:, 1 + 3 * n + i, None] * (rel @ spin.T + c)

    # il braccio: spostamento del polso, sfumato fino alla spalla
    arm_names = [f"DEF-{b}.{S}" for b in ("upper_arm", "forearm", "hand")] + [
        f"DEF-{f}.0{n}.{S}" for f in ORDER for n in (1, 2, 3)]
    held = np.array([sum(o.get(k, 0) for k in arm_names) for o in old])
    pull = np.clip((q[:, 1] - SHOULDER) / (WRIST - SHOULDER), 0, 1)
    pull = np.where(pull < 0.2, pull * pull * 2.5, pull - 0.1) / 0.9
    sleeve = q + (palm(wrist) - wrist) * (pull * held)[:, None]
    inside = np.zeros(count, bool)
    inside[hand] = True
    blend = step(WRIST - 0.03, WRIST + 0.03, q[:, 1]) * inside
    new_local = sleeve * (1 - blend[:, None]) + moved * blend[:, None]

    # pesi nuovi della mano; anelli, bracciali e inchiostro staccati seguono il punto di pelle piu' vicino
    wrist_mix = step(WRIST - 0.022, WRIST + 0.022, q[:, 1])
    skin = arm[q[arm, 1] > WRIST - 0.03]
    for i in skin:
        new_weights[i] = {f"DEF-forearm.{S}": 1 - wrist_mix[i], f"DEF-hand.{S}": wrist_mix[i] * table[i, 0]}
        for n, f in enumerate(ORDER):
            for k in (1, 2, 3):
                new_weights[i][f"DEF-{f}.0{k}.{S}"] = wrist_mix[i] * table[i, 3 * n + k]
    in_arm = np.zeros(count, bool)
    in_arm[arm] = True
    loose = np.nonzero(~in_arm & (held > 0.5) & (q[:, 1] > WRIST - 0.03) & ~hung)[0]
    for i in loose:
        d = np.linalg.norm(q[skin] - q[i], axis=1)
        j = skin[np.argmin(d)]
        if d.min() < 0.03:
            new_weights[i] = dict(new_weights[j])
            new_local[i] = q[i] + new_local[j] - q[j]
    touched = (held > 0.01) & ~hung
    new_spot[touched] = (new_local @ frame[:3, :3].T + frame[:3, 3])[touched]
    print("HANDS", S, "staccati", len(loose), "spostamento massimo", float(np.linalg.norm(new_spot - spot, axis=1).max().round(3)))

if "--look" in sys.argv:
    raise SystemExit

if hung.any():  # agganciata alla cintura sul fianco destro, appoggiata al cappotto che si allarga
    net = spot[hung]
    hook = net[net[:, 2] > net[:, 2].max() - 0.02].mean(0)
    lean, side = np.radians(NET_LEAN), np.radians(NET_SIDE)
    tilt = np.array([[np.cos(lean), 0, np.sin(lean)], [0, 1, 0], [-np.sin(lean), 0, np.cos(lean)]])
    spin = np.array([[np.cos(side), -np.sin(side), 0], [np.sin(side), np.cos(side), 0], [0, 0, 1]])
    new_spot[hung] = (net - hook) @ (spin @ tilt).T + NET_BELT * [-np.cos(side), -np.sin(side), 1]
    for i in np.nonzero(hung)[0]:
        new_weights[i] = {"DEF-hips": 0.7, "DEF-thigh.R": 0.3}


# normali: girano quanto gira la superficie
def soft_normals(points):
    out = np.zeros((count, 3))
    for poly in me.polygons:
        v = joint[list(poly.vertices)]
        c = np.cross(points[v[1]] - points[v[0]], points[v[2]] - points[v[0]])
        out[v] += c
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


before, after = soft_normals(spot), soft_normals(new_spot)


# il colore: la base ha macchie nere fra pollice e indice e dita quasi senza inchiostro dal lato del palmo.
# Il dorso, che viene dal concept, fa da campione: ogni quota del dito prende la stessa tinta anche sotto.
def texture(socket):
    todo, seen = [socket.links[0].from_node], set()
    while todo:
        node = todo.pop()
        if node.type == "TEX_IMAGE":
            return node.image
        if node in seen:
            continue
        seen.add(node)
        todo += [l.from_node for i in node.inputs for l in i.links]


def pixels(image):
    flat = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(flat)
    return flat.reshape(image.size[1], image.size[0], 4)


def store(image, table):
    image.pixels.foreach_set(table.ravel())
    image.update()
    image.pack()


shader = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
base_image, rough_image, bump_image = (texture(shader.inputs[k]) for k in ("Base Color", "Roughness", "Normal"))
base, rough = pixels(base_image), pixels(rough_image)
uv = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
BINS = np.linspace(-0.3, 1.0, 27)


def spread(faces, size, values):
    """I texel dei triangoli e i valori dei vertici interpolati su ognuno."""
    H, W = size
    where_, out = [], []
    for loops, verts in faces:
        t = uv[loops] * [W, H] - 0.5
        lo, hi = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 2
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        e1, e2 = t[1] - t[0], t[2] - t[0]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-6:
            continue
        dx, dy = x - t[0, 0], y - t[0, 1]
        b, c = (dx * e2[1] - dy * e2[0]) / det, (dy * e1[0] - dx * e1[1]) / det
        k = (b > -0.02) & (c > -0.02) & (b + c < 1.02)
        b, c = b[k][:, None], c[k][:, None]
        where_.append((y[k] % H) * W + x[k] % W)
        out.append((1 - b - c) * values[verts[0]] + b * values[verts[1]] + c * values[verts[2]])
    at, first = np.unique(np.concatenate(where_), return_index=True)
    return at, np.concatenate(out)[first]


for back_dir, mine, along in paint:
    faces = [(list(p.loop_indices), joint[list(p.vertices)]) for p in me.polygons if p.material_index == 0]
    faces = [f for f in faces if mine[f[1]].all()]
    values = np.stack([along, before @ back_dir], 1)
    at, v = spread(faces, base.shape[:2], values)
    flat = base.reshape(-1, 4)
    color = flat[at, :3].copy()
    light = color @ [0.3, 0.59, 0.11]
    cloth = (color.max(1) - color.min(1) < 0.3 * color.max(1)) & (light > 0.35)  # polsino bianco: non e' pelle
    up = v[:, 1] > 0.45
    slot = np.clip(np.digitize(v[:, 0], BINS) - 1, 0, len(BINS) - 2)
    mid = (BINS[:-1] + BINS[1:]) / 2
    have = [n for n in range(len(mid)) if (up & (slot == n)).sum() > 30]
    tint = np.array([np.median(color[up & (slot == n)], 0) for n in have])
    want = np.stack([np.interp(v[:, 0], mid[have], smooth_line(tint, 1)[:, c]) for c in range(3)], 1)
    level = np.array([np.median(light[(slot == n) & ~up]) if ((slot == n) & ~up).any() else 1 for n in range(len(mid))])
    grain = np.clip(light / np.maximum(level[slot], 0.02), 0.88, 1.12)[:, None]
    under = 1 - step(0.0, 0.5, v[:, 1])
    on_finger = step(-0.02, 0.12, v[:, 0])
    new = color * (1 - (under * on_finger)[:, None]) + want * grain * (under * on_finger)[:, None]
    palm_px = (v[:, 0] < 0.0) & (v[:, 1] < 0.3)
    skin_tint = np.median(color[palm_px], 0)
    dark = (1 - step(0.45, 0.75, light / (skin_tint @ [0.3, 0.59, 0.11]))) * (1 - on_finger) * (v[:, 1] < 0.6) * ~cloth
    new = new * (1 - dark[:, None]) + skin_tint * dark[:, None]
    skin_up = np.median(color[(v[:, 0] < 0.0) & up], 0)  # il palmo era piu' scuro del dorso
    gain = 1 + (np.clip(skin_up / np.maximum(skin_tint, 0.02), 0.8, 1.6) - 1) * 0.7
    lit = new * (1 + (gain - 1) * (under * (1 - on_finger) * ~cloth)[:, None])
    new = np.minimum(lit, np.maximum(new, skin_up))  # mai piu' chiaro del dorso
    flat[at, :3] = np.clip(new, 0, 1)
    at, v = spread(faces, rough.shape[:2], values)
    flat = rough.reshape(-1, 4)  # il palmo era lucido come cera
    flat[at, 1] = np.maximum(flat[at, 1], 0.5)
    print("HANDS colore", len(have), "tinta palmo", skin_tint.round(2), "macchie", int((dark > 0.5).sum()))
if "--cuff" in sys.argv:  # il risvolto chiaro della manica: dal lato del corpo la base lo ha marrone con macchie di cappotto
    for back_dir, mine, high in cuffs:
        faces = [(list(p.loop_indices), joint[list(p.vertices)]) for p in me.polygons if p.material_index == 0]
        faces = [f for f in faces if mine[f[1]].all()]
        at, v = spread(faces, base.shape[:2], np.stack([high, before @ back_dir], 1))
        flat = base.reshape(-1, 4)
        color = flat[at, :3].copy()
        light = color @ [0.3, 0.59, 0.11]
        up = v[:, 1] > 0.3
        edges_ = np.arange(-0.3, 0.05, 0.005)
        slot = np.digitize(v[:, 0], edges_)
        tint = {n: np.median(color[up & (slot == n)], 0) for n in np.unique(slot) if (up & (slot == n)).sum() > 200}
        pale = [n for n, t in tint.items() if t @ [0.3, 0.59, 0.11] > 0.55 and t.max() - t.min() < 0.35 * t.max()]
        if not pale:
            continue
        low, top = edges_[min(pale) - 1] + 0.006, edges_[max(pale) - 1] - 0.001
        cream = np.median([tint[n] for n in pale], 0)
        k = (1 - step(0.1, 0.5, v[:, 1])) * step(low - 0.003, low + 0.003, v[:, 0]) * (1 - step(top - 0.003, top + 0.003, v[:, 0]))
        tan = (color[:, 0] > 1.35 * color[:, 2]) & (light > 0.4)  # gli orli del risvolto, senza toccare guanto e cappotto
        rim = (1 - step(0.1, 0.5, v[:, 1])) * (v[:, 0] > low - 0.025) * (v[:, 0] < top + 0.012) * tan
        k = np.maximum(k, rim)
        blue = (color[:, 2] > color[:, 0]) | (light < 0.3)
        grain = np.where(blue, 1.0, np.clip(light / max(np.median(light[(k > 0.5) & ~blue]), 0.05), 0.93, 1.07))
        flat[at, :3] = np.clip(color * (1 - k[:, None]) + cream * (grain * k)[:, None], 0, 1)
        print("HANDS risvolto", low.round(3), top.round(3), cream.round(2))
store(base_image, base)
store(rough_image, rough)
# normali che puntano dentro la superficie (difetto della base) danno macchie nere con ogni luce, soprattutto fra le dita
bump = pixels(bump_image)
slope = bump[..., :3] * 2 - 1
print("HANDS normali oltre 53, 72, 84, 90 gradi", [round(float((slope[..., 2] < z).mean()) * 100, 2) for z in (0.6, 0.3, 0.1, 0.0)], "%")
wrong = slope[..., 2] < 0.3
flat = slope[wrong]
flat[:, :2] *= (0.95 * step(-0.1, 0.3, flat[:, 2]))[:, None]
flat[:, 2] = np.sqrt(np.clip(1 - (flat[:, :2] ** 2).sum(1), 0.36, 1))
bump[..., :3][wrong] = (flat / np.linalg.norm(flat, axis=1, keepdims=True) + 1) / 2
print("HANDS normali corrette", round(float(wrong.mean()) * 100, 2), "%")
store(bump_image, bump)

turned = np.linalg.norm(new_spot - spot, axis=1) > 1e-5
normals = np.array([n.vector for n in me.corner_normals])
corner = np.array([l.vertex_index for l in me.loops])
basis = world[:3, :3]
for c in np.nonzero(turned[joint[corner]])[0]:
    i = joint[corner[c]]
    if before[i] @ after[i] > -0.9 and before[i].any() and after[i].any():
        normals[c] = np.linalg.solve(basis, turn(before[i], after[i]) @ (basis @ normals[c]))
inv = np.linalg.inv(world)
back = new_spot[joint] @ inv[:3, :3].T + inv[:3, 3]
for v in me.vertices:
    if turned[joint[v.index]]:
        v.co = back[v.index]
me.normals_split_custom_set(normals.tolist())

groups = body.vertex_groups
for v in me.vertices:
    w = new_weights.get(joint[v.index])
    if w is None:
        continue
    w = dict(sorted(w.items(), key=lambda a: -a[1])[:4])
    total = sum(w.values())
    for g in [g.group for g in v.groups]:
        groups[g].remove([v.index])
    for k, x in w.items():
        if x / total > 0.004:
            (groups.get(k) or groups.new(name=k)).add([v.index], x / total, "REPLACE")

bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_yup=True, export_animations=False, export_skins=True,
                          export_image_format="AUTO", export_tangents=False)
print("HANDS", "scritto", dst)
