"""Pulisce le zone che in posa A sono nascoste e si vedono solo in movimento (22/12/2026).

Uso:
  blender -b --python clean_hidden_paint.py -- <outfit.glb> <out.glb> [--ao-floor 0.65] [--sleeves narrows|cold] [--bag x0,x1,y0,y1,z0,z1]

Ultimo passo dopo seal_collar.py. Sul volto non lavora (REGOLE §3.10): tocca solo il materiale del corpo.
  - occlusione: cotta a braccia abbassate, vale 0 sotto le maniche e sui fianchi, e quando il braccio si
    alza restano macchie nere. Si comprime tra --ao-floor e 1;
  - --sleeves: la base dipinge sull'interno della manica quello che le sta vicino (gilet e fascia su
    Narrows, macchie scure e cuoio sul cappotto di lana) e la manica sul busto.
    I texel del colore sbagliato prendono quello giusto piu' vicino lungo la stessa parte;
  - --bag: la borsa dentro il riquadro (metri, posa di riposo) e del colore del cuoio segue solo il
    bacino, cosi' non si accartoccia con cappotto e coscia.
"""
import argparse
import sys

import bpy
import numpy as np
from mathutils.kdtree import KDTree

ap = argparse.ArgumentParser()
ap.add_argument("inp")
ap.add_argument("out")
ap.add_argument("--ao-floor", type=float, default=0.65)
ap.add_argument("--sleeves", choices=("narrows", "cold"))
ap.add_argument("--bag", default="")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.inp)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
obj = bpy.data.objects["WrenOutfit"]
me = obj.data
body = me.materials[0]


def pixels(img):
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def store(img, px):
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()


orm_names = {n.image.name for n in body.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
print("PAINT immagini del corpo", sorted(orm_names))
orm = next(bpy.data.images[n] for n in orm_names if "_AO" in n or "ORM" in n)
px = pixels(orm)
px[..., 0] = args.ao_floor + (1 - args.ao_floor) * px[..., 0]
store(orm, px)

co = np.array([obj.matrix_world @ v.co for v in me.vertices])
names = [g.name for g in obj.vertex_groups]
W = np.zeros((len(co), len(names)), np.float32)
for v in me.vertices:
    for g in v.groups:
        W[v.index, g.group] = g.weight
col = next(bpy.data.images[n] for n in orm_names if n.split(".")[0].endswith("_BC"))
uv = np.array([d.uv[:] for d in me.uv_layers.active.data])


def is_arm(n):
    return any(k in n for k in ("upper_arm", "forearm", "hand", "f_", "thumb", "palm"))


if args.sleeves:
    bc = pixels(col)
    H, Wd = bc.shape[:2]
    arm = W[:, [is_arm(n) for n in names]].sum(1)
    hand = W[:, [is_arm(n) and not ("upper_arm" in n or "forearm" in n) for n in names]].sum(1)
    hands = np.array([rig.matrix_world @ rig.data.bones["DEF-hand." + s].head_local for s in "LR"])
    to_hand = np.min(np.linalg.norm(co[:, None] - hands[None], axis=2), axis=1)

    def teal(c):
        return (c[..., 2] > c[..., 0] * 1.05) & (c[..., 1] > c[..., 0] * 1.05)

    def cream(c):
        return (c[..., 0] > 0.55) & (c[..., 2] > c[..., 0] * 0.68) & ~teal(c)

    def wool(c):
        return (c[..., 2] > c[..., 0] * 0.98) & (c.max(-1) > 0.32) & (c.max(-1) < 0.75)

    def wool_dark(c):
        return (c.max(-1) < 0.30) & (c[..., 0] < c[..., 2] * 1.5)

    def wool_bad(c):
        return ~wool(c) & (c.max(-1) < 0.6)

    # per parte: (colore giusto, colore da correggere)
    rules = {
        "narrows": {"manica": (cream, lambda c: ~cream(c)), "busto": (teal, lambda c: ~teal(c))},
        "cold": {"manica": (wool, wool_bad), "busto": (wool, wool_dark)},
    }[args.sleeves]
    jobs = {"manica": [], "busto": []}
    for p in me.polygons:
        if p.material_index:
            continue
        v = list(p.vertices)
        c = co[v].mean(0)
        if arm[v].mean() > 0.5 and hand[v].mean() < 0.1 and to_hand[v].min() > 0.17:
            jobs["manica"].append(p)
        elif arm[v].mean() < 0.15 and (0.085 < abs(c[0]) < 0.17 or (c[1] > 0.02 and abs(c[0]) < 0.17)) and 0.975 < c[2] < 1.27:
            jobs["busto"].append(p)
    owner = np.zeros((H, Wd), np.uint8)  # 1 manica, 2 busto, 3 il resto; UV sovrapposte: 5 manica e busto, 4 col resto

    def texels(t, pad):
        x0, y0 = np.floor(t.min(0) - 2).astype(int)
        x1, y1 = np.ceil(t.max(0) + 2).astype(int)
        X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, Wd)), np.arange(max(y0, 0), min(y1, H)))
        d = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
        if abs(d) < 1e-9:
            return None
        cx, cy = X + .5, Y + .5
        a = ((t[1, 1] - t[2, 1]) * (cx - t[2, 0]) + (t[2, 0] - t[1, 0]) * (cy - t[2, 1])) / d
        b = ((t[2, 1] - t[0, 1]) * (cx - t[2, 0]) + (t[0, 0] - t[2, 0]) * (cy - t[2, 1])) / d
        g = 1 - a - b
        pad = pad / np.sqrt(abs(d))
        m = (a > -pad) & (b > -pad) & (g > -pad)
        return X[m], Y[m], a[m], b[m], g[m]

    part_of = {p.index: k for k, fs in enumerate(jobs.values(), 1) for p in fs}
    for want in (1, 2, 3):
        for p in me.polygons:
            if p.material_index or part_of.get(p.index, 3) != want:
                continue
            r = texels(uv[list(p.loop_indices)[:3]] * (Wd, H), 0.0)
            if r is not None:
                was = owner[r[1], r[0]]
                owner[r[1], r[0]] = np.where((was == 0) | (was == want), want, 4 if want == 3 else 5)
    for number, (part, faces) in enumerate(jobs.items(), 1):
        good_of, bad_of = rules[part]
        tri = np.array([uv[list(p.loop_indices)[:3]] for p in faces]) * (Wd, H)
        pos = np.array([co[list(p.vertices)[:3]] for p in faces])
        cells = []
        for t, q in zip(tri, pos):
            r = texels(t, 2.0)  # due texel di margine contro le cuciture
            if r is None:
                continue
            X, Y, a, b, g = r
            # sul cappotto di lana manica e busto hanno la stessa tinta: li' i texel condivisi si correggono
            m = (owner[Y, X] == 0) | (owner[Y, X] == number) | ((owner[Y, X] >= 4) & (args.sleeves == "cold"))
            if m.any():
                P = a[m][:, None] * q[0] + b[m][:, None] * q[1] + g[m][:, None] * q[2]
                cells.append((X[m], Y[m], P))
        X, Y = np.concatenate([c[0] for c in cells]), np.concatenate([c[1] for c in cells])
        P = np.concatenate([c[2] for c in cells])
        C = bc[Y, X, :3]
        ok = good_of(C)
        # solo tinta piena: via i texel sfumati al confine tra i due colori
        ref = np.median(C[ok], 0)
        ok &= np.abs(C - ref).max(1) < 0.22
        bad = bad_of(C) | (~ok & (np.abs(C - ref).max(1) < 0.4) if args.sleeves == "narrows" else False)
        pick = np.nonzero(ok)[0][:: max(1, int(ok.sum() / 40000))]
        kd = KDTree(len(pick))
        for i in pick:
            kd.insert(P[i], int(i))
        kd.balance()
        # il colore nuovo varia piano: si calcola su una griglia di 4 mm e si riusa
        key = np.round(P[bad] / 0.004).astype(int)
        uniq, inv_ = np.unique(key, axis=0, return_inverse=True)
        fill = np.zeros((len(uniq), 3), np.float32)
        for k, u in enumerate(uniq):
            near = kd.find_n(u * 0.004, 40)
            w = np.array([1 / (q[2] + 0.004) for q in near])
            fill[k] = (C[[q[1] for q in near]] * w[:, None]).sum(0) / w.sum()
        bc[Y[bad], X[bad], :3] = fill[inv_.ravel()]
        print("PAINT", part, "facce", len(faces), "texel corretti", round(float(bad.mean()), 3), "tinta", (ref * 255).round())
    store(col, bc)

if args.bag:
    x0, x1, y0, y1, z0, z1 = (float(x) for x in args.bag.split(","))
    bc = pixels(col)
    H, Wd = bc.shape[:2]
    votes, count = np.zeros(len(co)), np.zeros(len(co))
    for p in me.polygons:
        if p.material_index:
            continue
        m = uv[list(p.loop_indices)].mean(0)
        c = bc[int(m[1] * H) % H, int(m[0] * Wd) % Wd]
        leather = c[0] > c[2] * 1.7 and 0.12 < c[0] < 0.75
        for v in p.vertices:
            votes[v] += leather
            count[v] += 1
    inside = (co[:, 0] > x0) & (co[:, 0] < x1) & (co[:, 1] > y0) & (co[:, 1] < y1) & (co[:, 2] > z0) & (co[:, 2] < z1)
    arm = W[:, [is_arm(n) for n in names]].sum(1)
    _, w = np.unique(np.round(co / 2e-5).astype(np.int64), axis=0, return_inverse=True)
    w = w.ravel()
    near = [[] for _ in range(w.max() + 1)]
    for e in me.edges:
        a, b = w[e.vertices[0]], w[e.vertices[1]]
        near[a].append(b)
        near[b].append(a)
    share = np.zeros(len(near))
    cnt = np.zeros(len(near))
    np.add.at(share, w, votes)
    np.add.at(cnt, w, count)
    gate = np.zeros(len(near), bool)
    gate[w] = inside & (arm < 0.3)
    k = np.where(share / np.maximum(cnt, 1) > 0.5, 1.0, 0.0) * gate
    for _ in range(14):  # chiude le fibbie e sfuma verso il cappotto
        k = np.array([0.5 * k[i] + 0.5 * np.mean(k[n]) if n else k[i] for i, n in enumerate(near)]) * gate
    k = np.clip((k - 0.25) / 0.4, 0, 1)
    hips = names.index("DEF-hips")
    new = W * (1 - k[w])[:, None]
    new[:, hips] += k[w]
    print("PAINT borsa vertici", int((k > 0.5).sum()))
    order = np.argsort(-new, axis=1)[:, :4]
    for g in obj.vertex_groups:
        g.remove(range(len(co)))
    for v in range(len(co)):
        tot = new[v, order[v]].sum()
        for c in order[v]:
            if new[v, c] > 1e-4:
                obj.vertex_groups[int(c)].add([v], float(new[v, c] / tot), "REPLACE")

bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=args.out, use_selection=True, export_format="GLB", export_skins=True,
    export_animations=False, export_apply=False, export_image_format="AUTO",
)
