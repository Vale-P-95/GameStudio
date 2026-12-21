"""Basajaun fedele: barba, capelli e ciocche del mantello in geometria (hair card), rametti di cedro come card.

Procedura ripetibile (skill blender-hair-grooming, groom.py), sulla mesh low del corpo dopo la proiezione delle viste:
1. gruppi di vertici dalle quote del corpo (punta del naso trovata da sola): Barba (dagli zigomi al petto, davanti),
   Capelli (calotta e nuca fino alle spalle, volto escluso), Mantello (spalle, schiena e fianchi fino al ginocchio,
   tunica davanti, mani e piedi esclusi);
2. per ogni regione: guide hair (groom) con lunghezza e caduta della regione, poi hair card (nastri assottigliati che
   seguono le guide, distesi sulla superficie) e atlas delle ciocche renderizzato e colorato con i colori delle viste
   grigio chiaro, moltiplicato per il colore della base proiettata sotto la radice di ogni card (colore per vertice):
   cosi' castano, muschio e strisce restano quelli delle viste; via le card che si staccano dal corpo;
3. rametti di cedro: card a croce con una texture di rametto disegnata qui (stelo e aghi), sparse su spalle e schiena.
Le card restano oggetti separati (<id>_Barba, <id>_Capelli, <id>_Ciocche, <id>_Cedro), con il corpo come genitore.

Uso: blender -b basajaun.blend --python 05_hair_card.py -- [--obj basajaun] [--scale 1.0] [--save basajaun.blend]
Stampa "RESULT {json}" con carte e triangoli per regione.
"""
import bpy, bmesh, sys, os, json, math, argparse, random
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(bpy.path.abspath("//"), "..", "..", "..", "..", ".claude", "skills", "blender-hair-grooming", "scripts"))
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--save")
ap.add_argument("--scale", type=float, default=1.0, help="moltiplica il numero di card (budget)")
ap.add_argument("--skills", default=None, help="cartella scripts di blender-hair-grooming, se non e' nel repo accanto")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
if a.skills: sys.path.insert(0, a.skills)
import groom  # noqa: E402

ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world
for o in list(bpy.data.objects):                                   # rifacibile: via le card di un giro precedente
    if o.name.startswith(a.obj + "_") and o.name.split("_")[-1] in ("Barba", "Capelli", "Ciocche", "Cedro") or o.type == 'CURVES':
        bpy.data.objects.remove(o)
co = np.array([mw @ v.co for v in me.vertices]); nr = np.array([(mw.to_3x3() @ v.normal).normalized() for v in me.vertices])
X, Y, Z = co[:, 0], co[:, 1], co[:, 2]; Hm = Z.max() - Z.min()
top = (Z > Z.max() - 0.2 * Hm) & (np.abs(X - np.median(X)) < 0.2)                   # testa, al centro
nose_i = np.where(top)[0][np.argmin(Y[top])]; nx, ny, nz = co[nose_i]
info = {"naso": [round(float(nx), 3), round(float(ny), 3), round(float(nz), 3)]}
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def vgroup(name, w):
    g = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
    g.remove(list(range(len(me.vertices))))
    for i in np.nonzero(w > 0.01)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
    return int((w > 0.5).sum())
# Barba: davanti, dal sotto naso al petto, larga fino agli zigomi
front = sm((-nr[:, 1] - 0.15) / 0.3)
wb = front * sm((nz - 0.06 - Z) / 0.05) * sm((Z - (nz - 0.85)) / 0.15) * sm((0.36 - np.abs(X - nx)) / 0.08) * sm((ny + 0.45 - Y) / 0.1)
# Capelli: sopra le sopracciglia e dietro, fino alla nuca; volto escluso
face = (np.abs(X - nx) < 0.24) & (Y < ny + 0.22) & (Z < nz + 0.22) & (Z > nz - 0.15)
wc = sm((Z - (nz - 0.1)) / 0.08) * (~face) * (1 - wb)
wc = np.maximum(wc, sm((Z - (nz - 0.55)) / 0.1) * sm((Y - (ny + 0.3)) / 0.1) * (Z < nz + 0.1))      # nuca
# Mantello: spalle, schiena, fianchi fino al ginocchio; tunica, mani e piedi esclusi
tunic = (np.abs(X - nx) < 0.3) & (nr[:, 1] < -0.4) & (Z > 0.9) & (Z < nz - 0.7)
hands = (np.abs(X) > 0.62) & (Z < 1.85)
wm = sm((Z - 0.95) / 0.15) * sm((nz - 0.55 - Z) / 0.1) * (~tunic) * (~hands) * (1 - wb) * (1 - np.clip(wc, 0, 1))
info["vertici"] = {"Barba": vgroup("Barba", wb), "Capelli": vgroup("Capelli", wc), "Mantello": vgroup("Mantello", wm)}

def lin(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
REG = [  # nome, gruppo, lunghezza, caduta, card, larghezza
    ("Barba", "Barba", 0.36, 1.0, 170, 0.085),
    ("Capelli", "Capelli", 0.5, 1.0, 220, 0.095),
    ("Ciocche", "Mantello", 0.34, 1.0, 420, 0.11),
]
# colore di ogni card dalla base color proiettata sotto la radice (i colori restano quelli delle viste)
bc_img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
BW, BH = bc_img.size; bcpx = np.array(bc_img.pixels[:], np.float32).reshape(BH, BW, 4)[..., :3]
dg = bpy.context.evaluated_depsgraph_get(); minv = mw.inverted()
from mathutils.bvhtree import BVHTree
bvh = BVHTree.FromObject(ob, dg)
uvl0 = me.uv_layers.active.data; polys = me.polygons
def color_at(p):
    loc, n, fi, d = bvh.find_nearest(minv @ p)
    if fi is None: return np.array([0.3, 0.2, 0.14]), 9.0
    poly = polys[fi]; uvs_ = [uvl0[li].uv for li in poly.loop_indices]
    u = sum(x[0] for x in uvs_) / len(uvs_); v = sum(x[1] for x in uvs_) / len(uvs_)
    return bcpx[min(int(v * BH), BH - 1), min(int(u * BW), BW - 1)], d
texdir = bpy.path.abspath("//textures"); os.makedirs(texdir, exist_ok=True); info["regioni"] = {}
for name, grp, length, droop, ncard, width in REG:
    ncard = int(ncard * a.scale)
    r = groom.groom(a.obj, mask=grp, density=ncard / 0.25, children=0, length=length, points=8, clump=0.0, droop=droop,
                    noise=0.01, seed=7, name=f"{a.obj}_{name}_guide")
    hair = bpy.data.objects[r["hair"]]
    cards, n, quads = groom.build_cards(hair, ncard, width, 8, seed=7)
    cards.name = cards.data.name = f"{a.obj}_{name}"
    paths = groom.render_atlas(f"{a.obj.title()}{name}", 8, 1024, texdir, seed=7, color=(0.85, 0.85, 0.85))
    # ciocche piene: alfa allargato di 4 px (le ciocche dell'atlas sono fili radi, sembravano posticce)
    aim = bpy.data.images.load(paths["BC"], check_existing=True); AW, AH = aim.size
    apx = np.array(aim.pixels[:], np.float32).reshape(AH, AW, 4); al = apx[..., 3]
    for _ in range(4):
        al = np.maximum.reduce([al, np.roll(al, 1, 1), np.roll(al, -1, 1), 0.9 * np.roll(al, 1, 0), 0.9 * np.roll(al, -1, 0)])
    lumA = apx[..., :3].mean(-1); fillc = np.where(apx[..., 3] > 0.3, lumA, 0.6)
    apx[..., :3] = np.clip(fillc, 0.35, 1)[..., None]; apx[..., 3] = np.clip(al * 1.3, 0, 1)
    aim.pixels.foreach_set(apx.ravel()); aim.filepath_raw = paths["BC"]; aim.save()
    # via le card che si staccano dal corpo (punte lontane piu' di 0,15 m dalla superficie)
    cm = cards.data; bmc = bmesh.new(); bmc.from_mesh(cm); bmc.verts.ensure_lookup_table()
    isl = []; seen = set()
    for v in bmc.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(comp)
    kill = []; vcol = {}
    for comp in isl:
        far = max(bvh.find_nearest(minv @ (cards.matrix_world @ x.co))[3] for x in comp[::3])
        if far > 0.15: kill += comp; continue
        root = min(comp, key=lambda x: x.index)
        c, _ = color_at(cards.matrix_world @ root.co)
        for k, x in enumerate(sorted(comp, key=lambda x: x.index)):
            t = (k // 2) / max(len(comp) // 2 - 1, 1)
            vcol[x.index] = np.clip(c * (0.85 + 0.3 * t), 0, 1) ** 2.2             # radice piu' scura, punta piu' chiara; sRGB -> lineare
    bmesh.ops.delete(bmc, geom=kill, context='VERTS')
    old_idx = [v.index for v in bmc.verts]
    bmc.to_mesh(cm); bmc.free()
    ca = cm.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set("color", np.array([[*vcol.get(i, (0.3, 0.2, 0.14)), 1] for i in old_idx], np.float32).ravel())
    n = len(isl) - len([1 for comp in isl if comp and comp[0] in kill]); quads = len(cm.polygons)
    mat = groom.card_material(f"{a.obj.title()}_{name}", paths["BC"])
    nt = mat.node_tree; bsdf = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    tex = next(x for x in nt.nodes if x.type == 'TEX_IMAGE'); vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mul.inputs[6]); nt.links.new(vc.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    cards.data.materials.clear(); cards.data.materials.append(mat)
    cards.parent = ob; cards.matrix_parent_inverse = ob.matrix_world.inverted()
    bpy.data.objects.remove(hair)
    info["regioni"][name] = {"card": n, "tris": quads * 2}

# Rametti di cedro: texture disegnata (stelo e aghi) e card a croce
R = 512; tw = np.zeros((R, R, 4), np.float32); yy, xx = np.mgrid[0:R, 0:R] / R
stem = np.abs(xx - 0.5 - 0.03 * np.sin(yy * 6)) < 0.012
needles = np.zeros_like(stem)
for k in range(26):
    y0 = 0.1 + k * 0.032; side = 1 if k % 2 else -1
    ang = math.radians(50); L = 0.32 * (1 - abs(k - 13) / 18)
    t = (xx - 0.5) * side; d = np.abs((yy - y0) - t / math.tan(ang))
    needles |= (t > 0) & (t < L * math.sin(ang)) & (d < 0.009)
mask = stem | needles
green = np.array([0.37, 0.42, 0.23]) ** 2.2; dark = np.array([0.24, 0.29, 0.14]) ** 2.2; bark = np.array([0.35, 0.24, 0.16]) ** 2.2
tw[..., :3] = np.where(stem[..., None], bark, np.where((yy * 7 % 1 > 0.5)[..., None], green, dark)); tw[..., 3] = mask
ti = bpy.data.images.new("T_Basajaun_Cedro", R, R, alpha=True); ti.pixels.foreach_set(tw[::-1].ravel())
ti.filepath_raw = os.path.join(texdir, "T_Basajaun_Cedro.png"); ti.file_format = 'PNG'; ti.save()
mt = groom.card_material("Basajaun_Cedro", ti.filepath_raw)
bm = bmesh.new(); rng = random.Random(11); cand = np.nonzero((wm > 0.6) & (Z > nz - 1.4))[0]
uvs = []
for i in rng.sample(list(cand), min(60, len(cand))):
    p = Vector(co[i]); n = Vector(nr[i]); t = (Vector((0, 0, -1)) - n * n.z).normalized() if abs(n.z) < 0.95 else Vector((1, 0, 0))
    t = (Matrix.Rotation(rng.uniform(-0.6, 0.6), 3, n) @ t).normalized(); L = rng.uniform(0.22, 0.34); Wd = L * 0.55
    for side in (t.cross(n).normalized(), n):                      # due piani a croce
        vs = [bm.verts.new(p + n * 0.01 + side * s * Wd / 2 + t * l * L) for l, s in ((0, -1), (0, 1), (1, 1), (1, -1))]
        bm.faces.new(vs); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
tm = bpy.data.meshes.new(f"{a.obj}_Cedro"); bm.to_mesh(tm); bm.free()
uvl = tm.uv_layers.new(name="UVMap"); flat = [c for f in uvs for v in f for c in v]; uvl.data.foreach_set("uv", flat)
to = bpy.data.objects.new(f"{a.obj}_Cedro", tm); bpy.context.scene.collection.objects.link(to); tm.materials.append(mt)
to.parent = ob; to.matrix_parent_inverse = ob.matrix_world.inverted()
info["regioni"]["Cedro"] = {"card": len(uvs), "tris": len(uvs) * 2}
info["tris_card_totali"] = sum(r["tris"] for r in info["regioni"].values())
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
