"""Monta la testa unica di Wren su un outfit, al posto di quella che c'era (22/12/2026).

Uso:
  blender -b --python mount_head.py -- <outfit.glb> <testa.glb> <out.glb> <look> [testa di riferimento.glb]

Tutti gli outfit, anche futuri, usano la stessa testa (wren_testa_definitiva.glb, README.md): stessa forma, stessa scala, stessa
texture. Qui si toglie la testa vecchia lasciando colletti, sciarpe, cappucci e cappelli; il collo nuovo,
che nella base si allarga in due spalle, si raccoglie in un tubo che entra nel vestito e prende i pesi
del corpo; i capelli rientrano sotto i cappelli e la maschera si appoggia al viso nuovo.
"""
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index("--") + 1:]
src, head_path, dst, look = args[:4]
donor = args[4] if len(args) > 4 else ""

SCALE = 0.29
EYES_OLD, EYES_NEW = 1.534, 0.535   # quota degli occhi sull'outfit e sulla testa
AXIS_OLD, AXIS_NEW = -0.022, 0.058  # asse del collo, y
SHIFT = {"cedar": -0.003, "narrows": 0.017, "scriven": -0.030}.get(look, 0.0)
CUT = 0.14        # sotto questa quota (testa) il collo diventa tubo
BOTTOM = {"narrows": 1.345, "cedar": 1.295, "scriven": 1.295}.get(look, 1.315)
# collo del corpo in fondo al tubo: y del centro e mezze larghezze
BASE = {"cedar": (0.0075, 0.0425, 0.041), "narrows": (0.0295, 0.0445, 0.041), "scriven": (-0.023, 0.041, 0.041)}.get(
    look, (-0.020, 0.044, 0.045))

bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if o.name.startswith("Icosphere")]:
        new.remove(o)
        bpy.data.objects.remove(o)
    return new


def coords(me):
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def corners(me):
    me.calc_loop_triangles()
    tri = np.empty(len(me.polygons) * 3, np.int32)
    me.polygons.foreach_get("vertices", tri)
    return tri.reshape(-1, 3)


def colours(me, slots):
    """Colore della texture al centro di ogni faccia dei materiali dati."""
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    mid = uv.reshape(-1, 3, 2).mean(1)
    mat = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mat)
    out = np.zeros((len(me.polygons), 3))
    for i in slots:
        nodes = me.materials[i].node_tree.nodes
        image = next(n.image for n in nodes if n.type == "TEX_IMAGE" and n.image.name.split(".")[0].endswith("_BC"))
        w, h = image.size
        px = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        s = mat == i
        out[s] = px[(mid[s, 1] * h).astype(int) % h, (mid[s, 0] * w).astype(int) % w, :3]
    return out, mat


def around(tri, co):
    """Vertici saldati e, per ogni faccia, un gruppo di facce vicine."""
    _, weld = np.unique(np.round(co / 3e-4).astype(int), axis=0, return_inverse=True)
    return weld.ravel()[tri], weld.max() + 1


def majority(flag, wt, count, rounds):
    """Maggioranza tra facce vicine: toglie i coriandoli lungo il confine."""
    share = np.maximum(np.bincount(wt.ravel(), minlength=count), 1)
    value = flag.astype(float)
    for _ in range(rounds):
        node = np.bincount(wt.ravel(), np.repeat(value, 3), count) / share
        value = (node[wt].mean(1) > 0.5).astype(float)
    return value > 0.5


def pieces(flag, wt, count):
    """Etichetta dei pezzi connessi tra le facce segnate (-1 le altre)."""
    label = np.arange(count)
    use = wt[flag]
    while True:
        low = label[use].min(1)
        new = label.copy()
        np.minimum.at(new, use.ravel(), np.repeat(low, 3))
        new = new[new]
        if (new == label).all():
            break
        label = new
    out = np.full(len(flag), -1)
    out[flag] = label[use[:, 0]]
    return out


body_parts = load(src)
rig = next(o for o in body_parts if o.type == "ARMATURE")
body = next(o for o in body_parts if o.type == "MESH" and o.name.startswith("WrenOutfit"))
me = body.data
co, tri = coords(me) @ np.array(body.matrix_world)[:3, :3].T + np.array(body.matrix_world)[:3, 3], corners(me)
mid = co[tri].mean(1)
names = [m.name.split(".")[0] for m in me.materials]
slots = [i for i, n in enumerate(names) if n.endswith("_Head")]
whole = [i for i, n in enumerate(names) if n.endswith(("_Face_Head", "_Neck_Head", "Eyes_Head", "_Hair"))]
paint, mat = colours(me, [i for i in slots if i not in whole])
r, g, b = paint.T
rg, gb = r / np.maximum(g, .01), g / np.maximum(b, .01)
skin = (r > 0.36) & (rg > 1.2) & (rg < 2.3) & (gb > 1.05) & (gb < 1.75)
hair = (r < 0.36) & (rg > 1.10) & (rg < 2.2) & (r > b * 1.2) & (gb < 1.9)
wt, count = around(tri, co)
in_head = np.isin(mat, slots) & ~np.isin(mat, whole)
mask = np.zeros(len(tri), bool)
if whole:
    # gli outfit con la testa trapiantata: viso e collo hanno materiali loro
    drop = np.isin(mat, whole)
    drop |= in_head & (skin | hair) & (mid[:, 2] > 1.36) & (np.hypot(mid[:, 0], mid[:, 1] - BASE[0]) < 0.055)
elif donor:
    # look di base: la sua testa e' quella che era stata copiata sugli altri, si riconosce per posizione
    other = next(o for o in load(donor) if o.type == "MESH" and o.name.startswith("WrenOutfit"))
    keep = [i for i, m in enumerate(other.data.materials) if m.name.split(".")[0].endswith("_Face_Head")]
    ids = np.unique([v for p in other.data.polygons if p.material_index in keep for v in p.vertices])
    pts = coords(other.data)[ids] - (0, -0.003, 0)
    tree = KDTree(len(pts))
    for i, p in enumerate(pts):
        tree.insert(p, i)
    tree.balance()
    near = np.array([bool(q) and tree.find(p)[2] < 0.0035 for p, q in zip(mid, in_head)])
    neck = in_head & skin & (np.hypot(mid[:, 0], mid[:, 1] + 0.02) < 0.056)
    drop = in_head & (near | neck | (mid[:, 2] > 1.50))
    # i ciuffi vecchi dietro, sopra la sciarpa: piu' scuri della lana, o piu' alti del suo bordo
    drop |= in_head & (mid[:, 1] > 0.0) & (((mid[:, 2] > 1.436) & (r < 0.25)) | (mid[:, 2] > 1.466))
    for o in list(bpy.data.objects):
        if o not in (rig, body):
            bpy.data.objects.remove(o)
else:
    # colore e distanza dall'asse del collo: colletti e cappucci in ombra hanno il bruno dei capelli
    wide = np.hypot(mid[:, 0], mid[:, 1] + 0.015)
    reach = np.interp(mid[:, 2], [1.40, 1.43, 1.47], [0.058, 0.075, 0.30])
    drop = in_head & (skin | hair) & (mid[:, 2] > 1.36) & (wide < reach)
    if look == "water":
        brim = 1.558 - 0.5 * np.maximum(wide - 0.11, 0) - 0.18 * np.clip(mid[:, 1], 0, 0.2)
        drop = (drop | in_head & (mid[:, 2] > 1.47)) & ~(mid[:, 2] > brim) & ~((wide > 0.13) & (mid[:, 2] > 1.47))
    if look == "cold":
        drop |= in_head & (mid[:, 2] > 1.47)
if look == "fever":
    drop &= ~(hair & (mid[:, 2] < 1.42))
    # la maschera e' scolpita sul viso: dalla fascia scura in alto a quella sotto il mento
    zone = in_head & (mid[:, 1] < -0.030) & (np.abs(mid[:, 0]) < 0.085)
    band = zone & (r < 0.52) & (rg > 1.45) & (mid[:, 2] > 1.485) & (mid[:, 2] < 1.530)
    cols = np.linspace(-0.07, 0.07, 29)
    top = np.array([np.percentile(mid[band & (np.abs(mid[:, 0] - c) < 0.004), 2], 92)
                    if (band & (np.abs(mid[:, 0] - c) < 0.004)).sum() > 4 else np.nan for c in cols])
    fine = np.isfinite(top)
    print("MOUNT fever fascia", np.c_[cols, top][fine].round(3).tolist())
    edge = np.polyval(np.polyfit(cols[fine], top[fine], 4), np.clip(mid[:, 0], cols[fine].min(), cols[fine].max()))
    mask = zone & (mid[:, 2] < edge) & (mid[:, 2] > 1.403)
    mask &= (rg > 1.25) | (mid[:, 2] > 1.44)  # non il fazzoletto verde oliva
    mask &= (mid[:, 1] < np.interp(mid[:, 2], [1.40, 1.43, 1.46], [-0.075, -0.055, -0.030]))
    drop |= in_head & (mid[:, 2] > 1.47)
drop = majority(drop | mask, wt, count, 4) if not whole else drop
label = pieces(~drop & in_head, wt, count)
for k in np.unique(label[label >= 0]):  # briciole rimaste staccate sopra il colletto
    s = label == k
    if s.sum() < 700 and mid[s, 2].min() > 1.385:
        drop |= s
if look in ("cedar", "scriven", "water"):  # il collo nuovo scende di piu' e copre quello vecchio
    drop |= in_head & skin & (np.hypot(mid[:, 0], mid[:, 1] - BASE[0]) < 0.060) & (mid[:, 2] > (1.30 if look == "water" else 1.340)) & (mid[:, 2] < 1.50)
if look == "water":  # la frangia vecchia, rimasta attaccata sotto la tesa davanti agli occhi
    under = in_head & (mid[:, 2] > 1.47) & (mid[:, 2] < 1.60) & (wide < 0.155)
    old_fringe = under & (((r < 0.40) & (r > 1.12 * b)) | ((rg > 1.24) & (gb < 1.60) & (mid[:, 1] < -0.07) & (mid[:, 2] < 1.565)))  # capelli, e la fronte: la tesa e' beige o gialla
    label = pieces(in_head & ~drop & ~old_fringe, wt, count)
    for k in np.unique(label[under & (label >= 0)]):  # e le schegge che restano appese
        s_ = label == k
        if s_.sum() < 900 and under[s_].mean() > 0.6 and mid[s_, 2].mean() < 1.565:
            old_fringe |= s_
    print("MOUNT water frangia vecchia", int(old_fringe.sum()), np.percentile(paint[old_fringe], [10, 50, 90], 0).round(2).tolist())
    drop |= old_fringe
if look == "fever":  # il bordo alto del fazzoletto era fuso con la maschera: lo rifanno i due giri di stoffa
    drop |= in_head & (np.hypot(mid[:, 0], mid[:, 1] + 0.02) < 0.080) & (mid[:, 2] > 1.394) & (rg < 1.9)


def tidy(drop, co, wt, count):
    """Bordo del taglio pulito: via le punte e i frammenti, contorno lisciato, percorsi per l'orlo."""
    spot = np.zeros((count, 3))
    spot[wt.ravel()] = co[tri.ravel()]
    near = (mid[:, 2] > 1.29) & (mid[:, 2] < 1.47) & (np.hypot(mid[:, 0], mid[:, 1] - BASE[0]) < (0.13 if loose else 0.18))
    side = np.stack([wt, np.roll(wt, -1, 1)], -1)
    key = np.sort(side, -1)
    key = key[..., 0].astype(np.int64) * count + key[..., 1]
    flat = (wt[:, 0] == wt[:, 1]) | (wt[:, 1] == wt[:, 2]) | (wt[:, 2] == wt[:, 0])
    _, key = np.unique(key, return_inverse=True)
    key = key.reshape(-1, 3)

    sewn = np.bincount(key[~flat].ravel(), minlength=key.max() + 1)[key] >= (1 if loose else 2)  # solo i bordi nati dal taglio

    def open_sides(live):
        return sewn & (np.bincount(key[live].ravel(), minlength=key.max() + 1)[key] == 1) & live[:, None]

    for _ in range(12):  # triangoli appesi per un lato solo
        spikes = (open_sides(~drop & ~flat).sum(1) >= 2) & near
        if not spikes.any():
            break
        drop = drop | spikes
    label = pieces(~drop, wt, count)
    ids, size = np.unique(label[label >= 0], return_counts=True)
    for k in ids[size < 900]:
        s = label == k
        if near[s].mean() > 0.9:
            drop = drop | s
    rim = open_sides(~drop & ~flat) & near[:, None]
    face, corner = np.nonzero(rim)
    a, b = side[face, corner].T
    links = {}
    for f, u, v in zip(face, a, b):
        links.setdefault(u, []).append((v, f))
        links.setdefault(v, []).append((u, f))
    new = spot.copy()
    rows = np.unique(np.r_[a, b])
    for _ in range(60):
        total, n = np.zeros((count, 3)), np.bincount(np.r_[a, b], minlength=count)
        np.add.at(total, a, new[b])
        np.add.at(total, b, new[a])
        two = rows[n[rows] == 2]
        new[two] = 0.5 * new[two] + 0.25 * total[two]
    shift = new - spot
    tree = KDTree(len(rows))
    for i, v in enumerate(rows):
        tree.insert(spot[v], i)
    tree.balance()
    used = np.unique(wt[near & ~drop])
    for v in used:  # le facce accanto seguono il bordo, sempre meno
        hits = tree.find_n(spot[v], 4)
        w = np.array([np.exp(-(h[2] / 0.007) ** 2) for h in hits])
        if v not in links and w.max() > 0.02:
            new[v] = spot[v] + (w[:, None] * shift[rows[[h[1] for h in hits]]]).sum(0) / w.sum() * w.max()
    paths, seen = [], set()
    ends = [v for v in links if len(links[v]) != 2] + list(links)
    for start in ends:
        for nxt, f in links[start]:
            if (min(start, nxt), max(start, nxt)) in seen:
                continue
            path, segs, prev, cur = [start], [], start, nxt
            while True:
                seen.add((min(prev, cur), max(prev, cur)))
                path.append(cur)
                segs.append(f)
                if len(links[cur]) != 2:
                    break
                step_ = [(v, g_) for v, g_ in links[cur] if (min(cur, v), max(cur, v)) not in seen]
                if not step_:
                    break
                prev, (cur, f) = cur, step_[0]
            pts = new[path]
            if np.linalg.norm(np.diff(pts, axis=0), axis=1).sum() > 0.03:
                paths.append((pts, np.array(segs)))
    vertex = np.zeros(len(co), np.int64)
    vertex[tri.ravel()] = wt.ravel()
    return drop, new[vertex], paths


def hem(paths):
    """Orlo tondo lungo i bordi tagliati, con il colore della stoffa accanto."""
    painted = [i for i in range(len(names)) if i not in whole and names[i].startswith("M_Wren")]
    tone, slot = colours(me, painted)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    centre_uv = uv.reshape(-1, 3, 2).mean(1)
    verts, faces, look_up = [], [], []
    C, R = 8, 0.0016
    for pts, segs in paths:
        leng = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        n = max(6, int(leng[-1] / 0.0022))
        at = np.linspace(0, leng[-1], n)
        line = np.stack([np.interp(at, leng, pts[:, i]) for i in range(3)], 1)
        closed = np.linalg.norm(pts[0] - pts[-1]) < 1e-6
        tan = np.gradient(line, axis=0)
        if closed:
            tan[0] = tan[-1] = line[1] - line[-2]
        tan /= np.maximum(np.linalg.norm(tan, axis=1), 1e-9)[:, None]
        out_ = np.stack([line[:, 0], line[:, 1] - BASE[0], np.full(n, 0.03)], 1)
        out_ -= (out_ * tan).sum(1)[:, None] * tan
        out_ /= np.maximum(np.linalg.norm(out_, axis=1), 1e-9)[:, None]
        up = np.cross(tan, out_)
        first = len(verts)
        for i in range(n):
            radius = R * (1 if closed else min(1.0, 0.15 + 0.4 * min(i, n - 1 - i)))
            for c in range(C):
                g_ = 2 * np.pi * c / C
                verts.append(line[i] + radius * (np.cos(g_) * out_[i] + np.sin(g_) * up[i]))
        seg_at = np.clip(np.searchsorted(leng, (at[:-1] + at[1:]) / 2) - 1, 0, len(segs) - 1)
        for i in range(n - 1):
            window = segs[max(0, seg_at[i] - 9):seg_at[i] + 10]
            window = window[np.isin(slot[window], painted)]
            best = window[np.argmin(np.abs(tone[window] - np.median(tone[window], 0)).sum(1))] if len(window) else segs[seg_at[i]]
            for c in range(C):
                d = (c + 1) % C
                faces.append((first + i * C + c, first + i * C + d, first + (i + 1) * C + d, first + (i + 1) * C + c))
                look_up.append(best)
    print("MOUNT", look, "tinte dell'orlo", np.percentile(tone[look_up], [10, 50, 90], 0).round(2).tolist() if verts else "")
    if not verts:
        return None
    mesh = bpy.data.meshes.new("orlo")
    mesh.from_pydata([v.tolist() for v in verts], [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for m in me.materials:
        mesh.materials.append(m)
    for poly, f in zip(mesh.polygons, look_up):
        poly.material_index = int(slot[f])
        for li, (du, dv) in zip(poly.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
            layer.data[li].uv = centre_uv[f] + (du * 3e-4, dv * 3e-4)  # mai nulla: la normal map vuole una tangente
    mesh.shade_smooth()
    test = bmesh.new()
    test.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(test, faces=test.faces)
    test.to_mesh(mesh)
    test.free()
    obj = bpy.data.objects.new("orlo", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


loose = look in ("cedar", "narrows", "scriven")  # colletti gia' separati dal corpo: qui ogni bordo aperto si orla
_, exact = np.unique(np.round(co / 1e-5).astype(np.int64), axis=0, return_inverse=True)  # salda solo i doppioni veri
exact = exact.ravel()
patch_obj = None
if look == "cold":  # sotto l'incrocio della sciarpa c'era un varco con schegge: dietro, un lembo di stoffa liscio
    whole_tree = BVHTree.FromPolygons(co.tolist(), tri.tolist())
    NX, NZ = 41, 25
    gx, gz = np.meshgrid(np.linspace(-0.055, 0.055, NX), np.linspace(1.335, 1.392, NZ))
    depth_ = np.array([[(whole_tree.ray_cast(Vector((x_, -0.5, z_)), Vector((0, 1, 0)))[0] or Vector((0, -0.08, 0))).y
                        for x_, z_ in zip(*row_)] for row_ in zip(gx, gz)])
    first_ = depth_.copy()
    wide_ = np.pad(depth_, 4, mode="edge")
    depth_ = np.array([[np.median(wide_[j:j + 9, i:i + 9]) for i in range(NX)] for j in range(NZ)])
    for _ in range(12):
        depth_[1:-1, 1:-1] = (depth_[:-2, 1:-1] + depth_[2:, 1:-1] + depth_[1:-1, :-2] + depth_[1:-1, 2:]) / 4
    deepest = np.pad(np.where(first_ < np.median(first_, 1, keepdims=True) + 0.03, first_, -9), 3, mode="edge")
    deepest = np.array([[deepest[j:j + 7, i:i + 7].max() for i in range(NX)] for j in range(NZ)])
    depth_ = np.maximum(depth_, deepest) + 0.003  # sempre dietro la sciarpa, mai davanti
    grey_ = in_head & (np.abs(mid[:, 0]) < 0.05) & (mid[:, 1] < -0.05) & (mid[:, 2] > 1.38) & (mid[:, 2] < 1.41) & (np.ptp(paint, 1) < 0.06)
    pick_ = np.nonzero(grey_)[0][np.argmin(np.abs(paint[grey_] - np.percentile(paint[grey_], 80, axis=0)).sum(1))]
    uv_ = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv_)
    spot_ = uv_.reshape(-1, 3, 2)[pick_].mean(0)
    print("MOUNT cold lembo", int(grey_.sum()), paint[pick_].round(2), depth_.min().round(3), depth_.max().round(3))
    points = np.stack([gx, depth_, gz], -1).reshape(-1, 3).tolist()
    quads = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NZ - 1) for i in range(NX - 1)]
    # davanti, una piega arrotolata copre il bordo strappato della sciarpa sopra l'incrocio
    NP, NC = 48, 12
    k_ = np.linspace(0, 1, NP)
    px_, pz_ = -0.040 + 0.112 * k_, 1.3765 + 0.004 * (2 * k_ - 1) ** 2 + 0.004 * k_
    py_ = []
    for x_, z_ in zip(px_, pz_):
        hits = [whole_tree.ray_cast(Vector((x_, -0.5, z_ + dz)), Vector((0, 1, 0)))[0] for dz in (-0.006, 0, 0.006)]
        py_.append(np.median([h.y for h in hits if h is not None]))
    for _ in range(40):
        py_ = np.convolve(np.pad(py_, 1, mode="edge"), (0.25, 0.5, 0.25), "valid")
    py_ = py_ + 0.014 * np.abs(2 * k_ - 1) ** 4  # i capi entrano sotto il pelo del bavero
    size_ = 0.0120 * np.clip(np.sin(np.pi * np.clip(k_, 0.004, 0.996)), 0, 1) ** 0.5
    first = len(points)
    for n in range(NP):
        for c in range(NC):
            g_ = 2 * np.pi * c / NC
            fold = 1 + 0.09 * np.cos(3 * g_ + 9 * k_[n])
            points.append([px_[n], py_[n] + 0.003 - size_[n] * 0.8 * fold * np.cos(g_), pz_[n] + size_[n] * fold * np.sin(g_)])
    quads += [(first + n * NC + c, first + (n + 1) * NC + c, first + (n + 1) * NC + (c + 1) % NC, first + n * NC + (c + 1) % NC)
              for n in range(NP - 1) for c in range(NC)]
    flap = bpy.data.meshes.new("lembo")
    flap.from_pydata(points, [], quads)
    flap.uv_layers.new(name="UVMap")
    for loop, d in zip(flap.loops, flap.uv_layers[0].data):
        d.uv = spot_ + ((loop.vertex_index % NX) / NX * 2e-3, (loop.vertex_index // NX) / NZ * 2e-3)
    flap.shade_smooth()
    flap.materials.append(me.materials[int(mat[pick_])])
    patch_obj = bpy.data.objects.new("lembo", flap)
    bpy.context.scene.collection.objects.link(patch_obj)
if look == "fever":  # il bordo del cappuccio, dietro, era crepato: lo copre un orlo arrotolato della stessa stoffa
    red = (paint[:, 0] > 1.5 * paint[:, 1]) & (paint[:, 0] > 0.10) & (mid[:, 2] > 1.36) & (mid[:, 2] < 1.52) & ~drop
    about = np.arctan2(mid[:, 0], mid[:, 1] - BASE[0])  # 0 dietro, positivo a sinistra
    far = np.hypot(mid[:, 0], mid[:, 1] - BASE[0])
    red &= (far > 0.085) & (far < 0.20)
    turns = np.linspace(-1.75, 1.75, 90)
    ridge = []
    for t_ in turns:
        near_ = np.nonzero(red & (np.abs(about - t_) < 0.035))[0]
        if len(near_) < 4:
            ridge.append((np.nan, np.nan))
            continue
        top_ = near_[mid[near_, 2] > mid[near_, 2].max() - 0.005]
        ridge.append((far[top_].mean(), mid[near_, 2].max()))
    ridge = np.array(ridge)
    good = np.isfinite(ridge[:, 0])
    ridge = np.stack([np.interp(turns, turns[good], ridge[good, i]) for i in (0, 1)], 1)
    print("MOUNT fever orlo", ridge[::9].round(3).tolist())
    for i in (0, 1):
        ridge[:, i] = [np.median(ridge[max(0, n - 4):n + 5, i]) for n in range(90)]
        for _ in range(12):
            ridge[:, i] = np.convolve(np.pad(ridge[:, i], 1, mode="edge"), (0.25, 0.5, 0.25), "valid")
    tone_ = np.median(paint[red & (mid[:, 2] > 1.40)], 0)
    pick_ = np.nonzero(red)[0][np.argmin(np.abs(paint[red] - tone_).sum(1))]
    uv_ = np.empty(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv_)
    spot_ = uv_.reshape(-1, 3, 2)[pick_].mean(0)
    verts_, NC = [], 12
    for n, t_ in enumerate(turns):
        thick = 0.0065 * min(1.0, 0.1 + min(n, 89 - n) / 12)
        for c in range(NC):
            g_ = 2 * np.pi * c / NC
            r_ = ridge[n, 0] + thick * np.cos(g_)
            verts_.append((r_ * np.sin(t_), BASE[0] + r_ * np.cos(t_), ridge[n, 1] - 0.002 + thick * np.sin(g_)))
    quads_ = [(n * NC + c, n * NC + (c + 1) % NC, (n + 1) * NC + (c + 1) % NC, (n + 1) * NC + c) for n in range(89) for c in range(NC)]
    roll = bpy.data.meshes.new("lembo")
    roll.from_pydata(verts_, [], quads_)
    roll.uv_layers.new(name="UVMap")
    for loop, d in zip(roll.loops, roll.uv_layers[0].data):
        d.uv = spot_ + (loop.vertex_index % NC * 1e-4, loop.vertex_index // NC * 2e-5)
    roll.shade_smooth()
    roll.materials.append(me.materials[int(mat[pick_])])
    patch_obj = bpy.data.objects.new("lembo", roll)
    bpy.context.scene.collection.objects.link(patch_obj)
drop, tidy_co, paths = tidy(drop, co, *((wt, count) if loose else (exact[tri], exact.max() + 1)))
hem_obj = hem(paths)
print("MOUNT", look, "orli", [round(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()), 3) for p, _ in paths])
print("MOUNT", look, "facce tolte", int(drop.sum()), "tenute", int((~drop).sum()))

old = BVHTree.FromPolygons(co.tolist(), tri.tolist())
groups = [g_.name for g_ in body.vertex_groups]
old_weights = [[(groups[e.group], e.weight) for e in v.groups] for v in me.vertices]
back = np.linalg.inv(np.array(body.matrix_world))
moved_v = np.nonzero(np.abs(tidy_co - co).max(1) > 1e-6)[0]
moved_v = moved_v[np.linalg.norm(tidy_co - co, axis=1)[moved_v] < 0.03]
for i in moved_v:
    me.vertices[i].co = back[:3, :3] @ tidy_co[i] + back[:3, 3]
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(drop)[0]], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(me)
bm.free()

parts = [o for o in load(head_path) if o.type == "MESH"]
move = np.array([0.0, AXIS_OLD + SHIFT - AXIS_NEW * SCALE, EYES_OLD - EYES_NEW * SCALE])
hats = None
hat_slots = [i for i, m in enumerate(me.materials) if m.name.startswith("M_AccColdHat")]
b_co, b_tri = coords(me), corners(me)
b_mat = np.empty(len(b_tri), np.int32)
me.polygons.foreach_get("material_index", b_mat)
b_mid = b_co[b_tri].mean(1)
cover = np.isin(b_mat, hat_slots) | ((look == "water") & (b_mid[:, 2] > 1.50))
if cover.any():
    hats = BVHTree.FromPolygons(b_co.tolist(), b_tri[cover].tolist())

for o in parts:
    m = o.data
    p = coords(m) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]
    o.matrix_world.identity()
    is_head = o.name.startswith("node") or m.materials[0].name.startswith("Wren_Head")
    depth = np.zeros(len(p))
    if is_head:
        # collo: da spalle a tubo. Il cammino lungo la superficie (discesa piu' allargamento) diventa quota
        ang = np.arctan2(p[:, 1] - AXIS_NEW, p[:, 0])
        rad = np.hypot(p[:, 0], p[:, 1] - AXIS_NEW)
        ring = np.abs(p[:, 2] - CUT) < 0.012
        order = np.argsort(ang[ring])
        fit = np.linspace(-np.pi, np.pi, 73)
        r_cut = np.array([np.median(rad[ring][np.abs((ang[ring] - a + np.pi) % (2 * np.pi) - np.pi) < 0.09]) for a in fit])
        rim = np.interp(ang, fit, r_cut)
        low = p[:, 2] < CUT
        path = np.where(low, (CUT - p[:, 2]) + np.maximum(rad - rim, 0), 0)
        full = np.percentile(path[low], 97)
        depth = np.clip(path / full, 0, 1)
        q = p * SCALE + move
        top = CUT * SCALE + move[2]
        cy, rx, ry = BASE
        end = 1 / np.sqrt((np.cos(ang) / rx) ** 2 + (np.sin(ang) / ry) ** 2)
        u = depth * depth * (3 - 2 * depth)
        centre = (AXIS_OLD + SHIFT) * (1 - u) + cy * u
        # vicino al taglio il raggio resta quello vero, cosi' la giunzione non si vede
        width = np.where(rad < rim, rad, rim) * SCALE * (1 - u) + end * u
        s = low
        q[s, 0] = (width * np.cos(ang))[s]
        q[s, 1] = (centre + width * np.sin(ang))[s]
        q[s, 2] = (top - (top - BOTTOM) * depth)[s]
    else:
        q = p * SCALE + move
    if hats is not None:
        # capelli dentro il cappello: mai oltre il 96% della sua parete interna
        heart = Vector((0, -0.01 + SHIFT, 1.56))
        moved, hidden = 0, set()
        for i in np.nonzero(q[:, 2] > 1.522)[0]:
            if look == "water":  # niente schiacciamenti: cio' che tocca il cappello si taglia, sta tutto nascosto li' sotto
                lid = hats.ray_cast(Vector((q[i, 0], q[i, 1], 1.500)), Vector((0, 0, 1)))[0]
                if lid is not None and q[i, 2] > lid.z - 0.010:
                    hidden.add(int(i))
                continue
            ray = Vector(q[i]) - heart
            size = ray.length
            hit = hats.ray_cast(heart, ray.normalized())[3]
            if hit is not None and size > hit * 0.93 - 0.002:
                q[i] = np.array(heart + ray.normalized() * (hit * 0.93 - 0.002 - 0.02 * min(size - hit * 0.93, 0.05)))
                moved += 1
        print("MOUNT", look, "vertici sotto il cappello", moved, "di", o.name)
    m.vertices.foreach_set("co", q.ravel())
    if look == "water" and o.name != "Wren_Eyes":
        # la frangia sta raccolta sotto il cappello: tagliata a meta' mostrerebbe l'interno delle ciocche davanti agli occhi
        t = corners(m)
        c = q[t].mean(1)
        slot = np.empty(len(t), np.int32)
        m.polygons.foreach_get("material_index", slot)
        lash = np.array([mm.name.startswith("Wren_Skin") for mm in m.materials])[slot]
        front_hair = (c[:, 1] < -0.070 + SHIFT) & (c[:, 2] > 1.530) & ~lash
        if is_head:
            pic = next(n.image for n in m.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "rough" not in n.image.name and "normal" not in n.image.name)
            w, h = pic.size
            px = np.empty(w * h * 4, np.float32)
            pic.pixels.foreach_get(px)
            uv = np.empty(len(m.loops) * 2)
            m.uv_layers.active.data.foreach_get("uv", uv)
            at = uv.reshape(-1, 3, 2).mean(1)
            tint = px.reshape(h, w, 4)[(at[:, 1] * h).astype(int) % h, (at[:, 0] * w).astype(int) % w, :3]
            front_hair &= tint @ (0.3, 0.59, 0.11) < 0.36
        fringe = set(np.nonzero(front_hair)[0].tolist())
    else:
        fringe = set()
    if hats is not None and (hidden or fringe):
        cut = bmesh.new()
        cut.from_mesh(m)
        cut.verts.ensure_lookup_table()
        cut.faces.ensure_lookup_table()
        gone = [f for f in cut.faces if f.index in fringe or any(v.index in hidden for v in f.verts)]
        print("MOUNT", look, "facce dentro la tesa", len(gone), "di", o.name)
        bmesh.ops.delete(cut, geom=gone, context="FACES_ONLY")  # i vertici restano al loro posto: pesi e quote li contano
        cut.to_mesh(m)
        cut.free()
    m.update()
    if is_head:
        # sul tubo le normali della base puntano ancora verso le spalle
        _, weld = np.unique(np.round(p / 1e-5).astype(int), axis=0, return_inverse=True)
        weld = weld.ravel()
        t = corners(m)
        face_n = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])
        total = np.stack([np.bincount(weld[t].ravel(), np.repeat(face_n[:, i], 3), weld.max() + 1) for i in range(3)], 1)[weld]
        total /= np.maximum(np.linalg.norm(total, axis=1), 1e-12)[:, None]
        normal = np.empty(len(m.loops) * 3)
        m.corner_normals.foreach_get("vector", normal)
        normal = normal.reshape(-1, 3)
        k = np.clip(depth[t.ravel()] / 0.06, 0, 1)[:, None]
        normal = normal * (1 - k) + total[t.ravel()] * k
        normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None]
        m.normals_split_custom_set(normal.tolist())
        skull = BVHTree.FromPolygons(q.tolist(), t.tolist())
        pic = next(n.image for n in m.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "rough" not in n.image.name and "normal" not in n.image.name)
        w, h = pic.size
        px = np.empty(w * h * 4, np.float32)
        pic.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        uv = np.empty(len(m.loops) * 2)
        m.uv_layers.active.data.foreach_get("uv", uv)
        at = uv.reshape(-1, 3, 2).mean(1)
        low_f = (depth[t].mean(1) > 0.35) & (depth[t].mean(1) < 0.85) & (q[t].mean(1)[:, 1] < centre.min() + 0.01)
        NECK_TONE = np.median(px[(at[low_f, 1] * h).astype(int) % h, (at[low_f, 0] * w).astype(int) % w, :3], 0)
        print("MOUNT", look, "tinta del collo", NECK_TONE.round(2), int(low_f.sum()))
    # pesi: tutto alla testa; il collo sfuma verso i pesi del corpo sotto di lui
    for name in groups:
        o.vertex_groups.new(name=name)
    index = {name: n for n, name in enumerate(groups)}
    solid = np.nonzero(depth <= 0)[0].tolist()
    o.vertex_groups["DEF-head"].add(solid, 1.0, "REPLACE")
    for i in np.nonzero(depth > 0)[0]:
        u = min(1.0, depth[i] * 1.6)
        u = u * u * (3 - 2 * u)
        spot = Vector((q[i][0], q[i][1], min(q[i][2], 1.375)))
        _, _, face, _ = old.find_nearest(spot)
        share = {"DEF-head": 1 - u}
        for v in tri[face]:
            for name, w in old_weights[v]:
                share[name] = share.get(name, 0) + u * w / 3
        best = sorted(share.items(), key=lambda e: -e[1])[:4]
        size = sum(w for _, w in best)
        for name, w in best:
            if w > 1e-4:
                o.vertex_groups[name].add([int(i)], w / size, "REPLACE")

for hem_obj in [o for o in (hem_obj, patch_obj) if o]:
    for name in groups:
        hem_obj.vertex_groups.new(name=name)
    for v in hem_obj.data.vertices:
        _, _, face, _ = old.find_nearest(v.co)
        share = {}
        for k_ in tri[face]:
            for name, w in old_weights[k_]:
                share[name] = share.get(name, 0) + w / 3
        for name, w in sorted(share.items(), key=lambda e: -e[1])[:4]:
            hem_obj.vertex_groups[name].add([v.index], w, "REPLACE")
    parts.append(hem_obj)

if mask.any():
    # maschera nuova, tesa sul viso nuovo: forma dalla testa, disegno e pieghe da quella vecchia
    NU, NV = 97, 49
    old_mask = BVHTree.FromPolygons(co.tolist(), tri[mask].tolist())
    mask_ids = np.nonzero(mask)[0]
    pivot = np.array([0.0, -0.030])
    turn = np.radians(np.linspace(-86, 86, NU))
    way = np.stack([np.sin(turn), -np.cos(turn)], 1)
    share = np.abs(np.linspace(-1, 1, NU))
    upper = np.interp(share, [0, 0.22, 0.5, 0.8, 1], [1.5205, 1.5130, 1.5010, 1.4960, 1.4930])
    lower = np.interp(share, [0, 0.35, 0.7, 1], [1.4180, 1.4240, 1.4420, 1.4620])
    for _ in range(6):
        for line in (upper, lower):
            line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    t = np.linspace(0, 1, NV)[:, None]
    high = upper * (1 - t) + lower * t
    rad = np.zeros((NV, NU))
    for j in range(NV):
        for i in range(NU):
            ray = Vector((way[i, 0], way[i, 1], 0))
            start = Vector((pivot[0], pivot[1], high[j, i]))
            hit = skull.ray_cast(start + ray * 0.25, -ray)[0]
            rad[j, i] = (hit - start).length if hit is not None else 0.05
    for j in range(1, NV):  # sotto il mento il telo rientra piano, non segue il collo
        rad[j] = np.maximum(rad[j], rad[j - 1] - 0.9 * (high[j - 1] - high[j]))
    skin_r = rad.copy()
    for _ in range(50):  # un telo non entra nelle conche: liscio, e mai sotto la pelle
        soft = rad.copy()
        soft[1:-1] = (soft[:-2] + 2 * soft[1:-1] + soft[2:]) / 4
        soft[:, 1:-1] = (soft[:, :-2] + 2 * soft[:, 1:-1] + soft[:, 2:]) / 4
        rad = np.maximum(soft, skin_r)
    for _ in range(4):
        rad[1:-1] = (rad[:-2] + 2 * rad[1:-1] + rad[2:]) / 4
        rad[:, 1:-1] = (rad[:, :-2] + 2 * rad[:, 1:-1] + rad[:, 2:]) / 4
    rad = np.maximum(rad, skin_r) + 0.0032
    # fasce rilevate sopra e sotto, due pieghe del telo a meta'
    step = lambda a_, b_, v_: np.clip((v_ - a_) / (b_ - a_), 0, 1) ** 2 * (3 - 2 * np.clip((v_ - a_) / (b_ - a_), 0, 1))
    rad += 0.0016 * (1 - step(0.20, 0.24, t)) + 0.0014 * step(0.84, 0.88, t)
    for fold in (0.42, 0.62):
        bend = fold + 0.05 * share ** 2
        rad += 0.0016 * np.exp(-((t - bend) / 0.028) ** 2) - 0.0012 * np.exp(-((t - bend - 0.05) / 0.022) ** 2)
    ground = np.stack([pivot[0] + rad * way[:, 0], pivot[1] + rad * way[:, 1], high], -1)
    inner = np.stack([pivot[0] + (skin_r + 0.0004) * way[:, 0], pivot[1] + (skin_r + 0.0004) * way[:, 1], high], -1)
    verts = ground.reshape(-1, 3).tolist()
    uvs = [(0.02 + 0.96 * i / (NU - 1), 0.98 - 0.96 * j / (NV - 1)) for j in range(NV) for i in range(NU)]
    faces = [(j * NU + i, (j + 1) * NU + i, (j + 1) * NU + i + 1, j * NU + i + 1) for j in range(NV - 1) for i in range(NU - 1)]
    border = [(0, i) for i in range(NU)] + [(j, NU - 1) for j in range(1, NV)] + [(NV - 1, i) for i in range(NU - 2, -1, -1)] + [(j, 0) for j in range(NV - 2, 0, -1)]
    first = len(verts)
    for j, i in border:
        verts.append(inner[j, i].tolist())
        uvs.append(uvs[j * NU + i])
    for n in range(len(border)):
        (j, i), (j1, i1) = border[n], border[(n + 1) % len(border)]
        faces.append((j * NU + i, j1 * NU + i1, first + (n + 1) % len(border), first + n))
    # colore: tela e fasce con la tinta della maschera vecchia, trama e cuciture proprie
    ref = paint[mask]
    dark = (ref[:, 0] < 0.52) & (ref[:, 0] / np.maximum(ref[:, 1], .01) > 1.45)
    linen, band_c = np.median(ref[~dark & (ref[:, 0] > 0.5)], 0), np.median(ref[dark], 0)
    print("MOUNT fever tinte", linen.round(2), band_c.round(2))
    TW, TH = 1024, 512
    X, Y = np.meshgrid(np.arange(TW), np.arange(TH))
    v_ = 1 - (Y / TH - 0.02) / 0.96
    s_ = np.abs((X / TW - 0.02) / 0.96 * 2 - 1)
    in_band = np.maximum(1 - step(0.215, 0.228, v_), step(0.852, 0.865, v_))[..., None]
    weave = 1 + 0.035 * np.sin(X * 2 * np.pi / 8) * np.sin(Y * 2 * np.pi / 8)
    noise = np.random.default_rng(5).normal(0, 1, (TH // 16, TW // 16)).repeat(16, 0).repeat(16, 1)
    for _ in range(3):
        noise = sum(np.roll(noise, (dy, dx), (0, 1)) for dy in (-6, 0, 6) for dx in (-6, 0, 6)) / 9
    col = linen * (1 - in_band) + band_c * in_band
    shade = weave + 0.05 * noise
    for fold in (0.42, 0.62):
        shade -= 0.20 * np.exp(-((v_ - fold - 0.05 * s_ ** 2 - 0.045) / 0.018) ** 2)
    shade -= 0.25 * np.exp(-((v_ - 0.235) / 0.012) ** 2) + 0.25 * np.exp(-((v_ - 0.845) / 0.012) ** 2)
    stitch = (np.exp(-((v_ - 0.185) / 0.006) ** 2) + np.exp(-((v_ - 0.895) / 0.006) ** 2)) * (np.sin(X * 2 * np.pi / 22) > -0.2)
    col = col * shade[..., None] * (1 - 0.5 * stitch[..., None]) + np.array([0.78, 0.66, 0.50]) * 0.5 * stitch[..., None]
    image = bpy.data.images.new("T_WrenFeverMask_BC", TW, TH)
    image.pixels.foreach_set(np.dstack([np.clip(col, 0, 1), np.ones((TH, TW))]).astype(np.float32).ravel())
    image.pack()
    cloth = bpy.data.materials.new("M_WrenFever_Mask_Head")
    cloth.use_nodes = True
    shader = next(n for n in cloth.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node = cloth.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    cloth.node_tree.links.new(node.outputs[0], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.85
    shader.inputs["Metallic"].default_value = 0.0
    # lacci: due nastri per lato, dal bordo della maschera a dietro la testa, adagiati sulla testa nuova
    for side in (-1, 1):
        for path in (((-0.036, 1.488), (-0.010, 1.500), (0.012, 1.520), (0.030, 1.530), (0.048, 1.532)),
                     ((-0.036, 1.468), (-0.005, 1.462), (0.015, 1.463), (0.032, 1.467), (0.050, 1.472))):
            path = np.array(path)
            k_ = np.linspace(0, 1, 60)
            y_, z_ = (np.interp(k_, np.linspace(0, 1, 5), path[:, i]) for i in (0, 1))
            row = []
            for y1, z1 in zip(y_, z_):
                hit = skull.ray_cast(Vector((side * 0.25, y1, z1)), Vector((-side, 0, 0)))[0]
                row.append(abs(hit.x) if hit is not None else np.nan)
            row = np.array(row)
            ok = np.isfinite(row)
            row = np.interp(np.arange(60), np.nonzero(ok)[0], row[ok])
            row = np.array([row[max(0, i - 4):i + 5].max() for i in range(60)])
            row = np.convolve(np.pad(row, 4, mode="edge"), np.ones(9) / 9, "valid") + 0.0010
            row -= 0.016 * np.clip((k_ - 0.75) / 0.25, 0, 1) ** 1.5  # la fine entra nei capelli
            first = len(verts)
            for x1, y1, z1, k1 in zip(row, y_, z_, k_):
                for dx, dz in ((-0.001, -0.0030), (0.0016, -0.0024), (0.0016, 0.0024), (-0.001, 0.0030)):
                    verts.append([side * (x1 + dx), y1, z1 + dz])
                    uvs.append((0.05 + 0.9 * k1, 0.90 + dz * 5))
            for i in range(59):
                for j in range(3):
                    q_ = first + i * 4 + j
                    faces.append((q_, q_ + 1, q_ + 5, q_ + 4) if side < 0 else (q_, q_ + 4, q_ + 5, q_ + 1))
    lace = bpy.data.meshes.new("maschera")
    lace.from_pydata(verts, [], faces)
    lace.uv_layers.new(name="UVMap")
    for loop, d in zip(lace.loops, lace.uv_layers[0].data):
        d.uv = uvs[loop.vertex_index]
    lace.shade_smooth()
    lace.materials.append(cloth)
    strap = bpy.data.objects.new("maschera", lace)
    bpy.context.scene.collection.objects.link(strap)
    for name in groups:
        strap.vertex_groups.new(name=name)
    strap.vertex_groups["DEF-head"].add(list(range(len(verts))), 1.0, "REPLACE")
    parts.append(strap)

    # fazzoletto: il bordo alto era fuso con la maschera vecchia; due giri di stoffa arrotolata lo coprono
    olive = paint[in_head & (mid[:, 2] > 1.36) & (mid[:, 2] < 1.42) & (np.abs(mid[:, 0]) < 0.06) & (mid[:, 1] < 0) & (r < 0.36) & (rg < 1.25)]
    olive = np.median(olive, 0) if len(olive) > 20 else np.array([0.24, 0.21, 0.15])
    print("MOUNT fever fazzoletto", olive.round(2))
    verts, faces, uvs = [], [], []
    A, C = 72, 14
    for turn_no, (rx, ry, z0, thick) in enumerate(((0.0555, 0.0590, 1.4035, 0.0105), (0.0600, 0.0640, 1.3880, 0.0120))):
        first = len(verts)
        for a_ in range(A):
            f_ = 2 * np.pi * a_ / A
            swell = 1 + 0.10 * np.sin(3 * f_ + turn_no) + 0.06 * np.sin(7 * f_ + 2 * turn_no)
            tilt = 0.007 * np.sin(f_)  # piu' alto dietro
            for c_ in range(C):
                g_ = 2 * np.pi * c_ / C
                fold = 1 + 0.10 * np.cos(4 * g_ + 5 * f_)
                w_ = thick * swell * fold
                verts.append([(rx + w_ * np.cos(g_)) * np.cos(f_), -0.020 + (ry + w_ * np.cos(g_)) * np.sin(f_), z0 + tilt + w_ * 0.95 * np.sin(g_)])
                uvs.append((a_ / A * 4, c_ / C))
        for a_ in range(A):
            for c_ in range(C):
                n_, m_ = (a_ + 1) % A, (c_ + 1) % C
                faces.append((first + a_ * C + c_, first + n_ * C + c_, first + n_ * C + m_, first + a_ * C + m_))
    roll = bpy.data.meshes.new("fazzoletto")
    roll.from_pydata(verts, [], faces)
    roll.uv_layers.new(name="UVMap")
    for loop, d in zip(roll.loops, roll.uv_layers[0].data):
        d.uv = uvs[loop.vertex_index]
    roll.shade_smooth()
    Y, X = np.mgrid[0:256, 0:256]
    grain = np.random.default_rng(9).normal(0, 1, (64, 64)).repeat(4, 0).repeat(4, 1)
    tone = 1 + 0.06 * np.sin(X * np.pi / 4) * np.sin(Y * np.pi / 4) + 0.03 * grain
    image = bpy.data.images.new("T_WrenFeverScarf_BC", 256, 256)
    image.pixels.foreach_set(np.dstack([np.clip(olive * tone[..., None], 0, 1), np.ones((256, 256))]).astype(np.float32).ravel())
    image.pack()
    wool = cloth.copy()
    wool.name = "M_WrenFever_Scarf_Head"
    next(n for n in wool.node_tree.nodes if n.type == "TEX_IMAGE").image = image
    roll.materials.append(wool)
    roll_obj = bpy.data.objects.new("fazzoletto", roll)
    bpy.context.scene.collection.objects.link(roll_obj)
    for name in groups:
        roll_obj.vertex_groups.new(name=name)
    for i, v in enumerate(verts):
        _, _, face, _ = old.find_nearest(Vector((v[0], v[1], 1.375)))
        share = {}
        for k_ in tri[face]:
            for name, w in old_weights[k_]:
                share[name] = share.get(name, 0) + w / 3
        for name, w in sorted(share.items(), key=lambda e: -e[1])[:4]:
            roll_obj.vertex_groups[name].add([i], w, "REPLACE")
    parts.append(roll_obj)

# pelle del petto e dello scollo: la tinta di quella del collo nuovo
b_mid = coords(me)[corners(me)].mean(1)
open_ = np.hypot(b_mid[:, 0], b_mid[:, 1] - BASE[0]) < 0.085
if look in ("narrows", "cedar", "scriven"):
    for i, m in enumerate(me.materials):
        if not m.name.startswith("M_Wren"):
            continue
        tone, slot = colours(me, [i])
        tr, tg, tb = tone.T
        bare = (slot == i) & open_ & (b_mid[:, 2] > 1.20) & (b_mid[:, 1] < 0.0) & (tr > 0.45)
        bare &= (tr / np.maximum(tg, .01) > 1.3) & (tr / np.maximum(tg, .01) < 1.75) & (tg / np.maximum(tb, .01) > 1.1) & (tg / np.maximum(tb, .01) < 1.6)
        if bare.sum() < 40:
            continue
        weight = np.array([0.3, 0.59, 0.11])
        level = np.median(tone[bare] @ weight)
        print("MOUNT", look, m.name, "pelle dello scollo, facce", int(bare.sum()), "tinta", np.median(tone[bare], 0).round(2))
        image = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image.name.split(".")[0].endswith("_BC"))
        w, h = image.size
        px = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", uv)
        done = np.zeros((h, w), bool)
        for face in uv.reshape(-1, 3, 2)[bare] * (w, h):
            x0, y0 = np.floor(face.min(0) - 1).astype(int)
            x1, y1 = np.ceil(face.max(0) + 1).astype(int)
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            a_, b_, c_ = face
            area = (b_[0] - a_[0]) * (c_[1] - a_[1]) - (b_[1] - a_[1]) * (c_[0] - a_[0])
            if abs(area) < 1e-9:
                continue
            inside = np.ones(X.shape, bool)
            for (px_, py_), (qx, qy) in ((a_, b_), (b_, c_), (c_, a_)):
                inside &= np.sign(area) * ((qx - px_) * (Y - py_) - (qy - py_) * (X - px_)) > -1.0 * np.hypot(qx - px_, qy - py_)
            done[(Y[inside] - .5).astype(int) % h, (X[inside] - .5).astype(int) % w] = True
        # tinta del collo, con un terzo appena delle ombre dipinte
        px[done, :3] = np.clip(NECK_TONE * ((px[done, :3] @ weight) / level)[:, None] ** 0.35, 0, 1)
        image.pixels.foreach_set(px.ravel())
        image.update()
        image.pack()

tag = look.capitalize()
for o in parts:
    for m in [m for m in o.data.materials if m and m.name.startswith("Wren_")]:
        end = "Head" if m.name.startswith("Wren_Head") else m.name[5:]
        name = f"M_Wren{tag}_Face_Head" if end == "Head" else f"M_Wren{tag}_{end}"
        if name in bpy.data.materials:  # quella della testa tolta
            bpy.data.materials[name].name = "vecchio"
        m.name = name
for m in bpy.data.materials:  # riflesso raddoppiato delle basi: Godot lo ignora, Blender deve fare lo stesso
    shader = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
    if shader:
        shader.inputs["Specular Tint"].default_value = (1, 1, 1, 1)
bpy.ops.object.select_all(action="DESELECT")
layer = me.uv_layers.active.name
for o in parts:
    o.data.uv_layers[0].name = layer
    o.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
# colori per vertice: bianchi o inutilizzati, e sulle parti nuove varrebbero zero, cioe' nero in Godot e in Blender
for attribute in [a.name for a in body.data.color_attributes]:
    body.data.color_attributes.remove(body.data.color_attributes[attribute])
used = {p.material_index for p in body.data.polygons}
for i in reversed(range(len(body.data.materials))):
    if i not in used:
        body.active_material_index = i
        bpy.ops.object.material_slot_remove()
print("MOUNT", look, [m.name for m in body.data.materials], "triangoli", len(body.data.polygons))
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_skins=True,
                          export_animations=False, export_apply=False, export_image_format="AUTO")
