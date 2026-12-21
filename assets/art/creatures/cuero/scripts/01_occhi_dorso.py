"""Cuero: i quattro occhi rossi come oggetti a parte, sui bulbi che la base Hunyuan ha gia' modellato.

Canone: quattro occhi rossi #B0423A con pupilla scura e bordo oro sottile, a coppie sul dorso. La base Hunyuan li ha
gia' in geometria: due orbite, ognuna con tre bulbi (davanti, in mezzo, dietro), rossi nella sua base color. La
proiezione delle viste non li disegna bene (i bulbi sono piccoli e in parte nascosti dal bordo dell'orbita). Qui:
1. per ogni oggetto corpo (<id>, <id>_LOD1, <id>_LOD2) prende le facce la cui UV cade su texel rossi della base color
   Hunyuan (--base) e le divide in pezzi connessi: i quattro piu' grandi sono i bulbi;
2. sopra quei bulbi (che restano nel corpo, ridipinti di pelle: toglierli aprirebbe buchi) va un bulbo sferico pulito,
   comune a tutti i LOD (<id>_Occhio_1..4, come face_eyes.py): centro e raggio dal gruppo di facce, sguardo tra la
   normale del dorso e la camera delle viste (--elev), affondato di --depth raggi. UV proiettata lungo lo sguardo e
   scalata sulla calotta che sporge: iride rossa con anello piu' scuro, pupilla verticale scura, bordo oro sottile,
   palpebra scura, riflesso, materiale M_<Name>_Occhi;
3. nella base color proiettata (--bc) i texel rossi attorno alle orbite (sbavature della proiezione) prendono il
   colore della pelle vicina (media normalizzata).

Uso: blender -b cuero.blend --python 01_occhi_dorso.py -- --base cuero_BC_bake.png --bc textures/T_Cuero_BC.png
     [--obj cuero] [--name Cuero] --save cuero.blend
"""
import bpy, bmesh, sys, os, math, argparse, json
import numpy as np
from mathutils import Vector
ap = argparse.ArgumentParser(); ap.add_argument("--base", required=True); ap.add_argument("--bc", required=True)
ap.add_argument("--obj", default="cuero"); ap.add_argument("--name", default="Cuero"); ap.add_argument("--save", required=True)
ap.add_argument("--y-front", type=float, default=-0.40); ap.add_argument("--y-back", type=float, default=-0.30)
ap.add_argument("--elev", type=float, default=25.0); ap.add_argument("--depth", type=float, default=0.45)
ap.add_argument("--scale-r", type=float, default=1.0)
ap.add_argument("--r-front", type=float, default=0.068, help="raggio (m) degli occhi davanti (canone: un poco piu' grandi)")
ap.add_argument("--r-back", type=float, default=0.058, help="raggio (m) degli occhi dietro")
ap.add_argument("--r-mid", type=float, default=0.06); ap.add_argument("--alone", type=float, default=0.14, help="raggio (m) attorno ai bulbi in cui si pulisce il rosso proiettato")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
def load(p):
    im = bpy.data.images.load(bpy.path.abspath(p), check_existing=False); W, H = im.size
    return im, np.array(im.pixels[:], np.float32).reshape(H, W, 4)
def hsv(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); s = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; d = np.maximum(mx - mn, 1e-5)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return h, s, mx
_, base = load(a.base); BH, BW = base.shape[:2]
bh, bs_, bv = hsv(base[..., :3]); redmap = ((bh < 0.04) | (bh > 0.95)) & (bs_ > 0.45) & (bv > 0.25)
# --- texture dell'occhio (disco: centro = 0.5,0.5)
T = 512; yy, xx = np.mgrid[0:T, 0:T] / (T - 1) * 2 - 1; rr = np.hypot(xx, yy)
def c(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
tex = np.zeros((T, T, 3)) + c("#B0423A")
tex *= (1 - 0.4 * np.clip((rr - 0.5) / 0.3, 0, 1))[..., None]                      # anello dell'iride piu' scuro
tex *= (1 + 0.12 * np.clip(1 - rr / 0.45, 0, 1))[..., None]                         # centro un poco piu' chiaro
pup = (np.abs(xx) < 0.12 * np.sqrt(np.clip(1 - (yy / 0.6) ** 2, 0, 1))) & (np.abs(yy) < 0.6)
tex[pup] = c("#1E1210")
tex[(rr > 0.84) & (rr < 0.89)] = c("#C9A24A")                                        # bordo oro sottile
tex[rr >= 0.89] = c("#3A2418")                                                       # palpebra scura
tex[np.hypot(xx + 0.26, yy - 0.28) < 0.08] = c("#F2E9DA")                            # riflesso
eim = bpy.data.images.get(f"T_{a.name}_Occhi") or bpy.data.images.new(f"T_{a.name}_Occhi", T, T)
eim.scale(T, T); eim.pixels.foreach_set(np.dstack([tex ** (1 / 2.2), np.ones((T, T))])[::-1].astype(np.float32).ravel())
tdir = os.path.dirname(bpy.path.abspath(a.bc)); eim.filepath_raw = os.path.join(tdir, f"T_{a.name}_Occhi.png"); eim.file_format = 'PNG'; eim.save()
mat = bpy.data.materials.get(f"M_{a.name}_Occhi")
if not mat:
    mat = bpy.data.materials.new(f"M_{a.name}_Occhi"); mat.use_nodes = True
    nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = eim; nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.3
res = {}; centers = []; mids = []
for body in (a.obj,):
    ob = bpy.data.objects.get(body)
    if not ob: continue
    for o in [o for o in bpy.data.objects if o.name.startswith(body + "_Occhio_")]: bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if "_LOD" in o.name and "_Occhio_" in o.name]: bpy.data.objects.remove(o)
    mw = ob.matrix_world; bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.active
    def is_red(f):
        u = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
        return redmap[min(int(u.y * BH), BH - 1), min(int(u.x * BW), BW - 1)]
    red = {f for f in bm.faces if is_red(f)}; parts = []
    while red:
        st = [red.pop()]; comp = [st[0]]
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in red: red.remove(g); st.append(g); comp.append(g)
        parts.append(comp)
    # la base ha tre bulbi per orbita (davanti, in mezzo, dietro); il canone ne vuole due per lato: occhio davanti
    # (y < --y-front) e occhio dietro (y > --y-back). Il bulbo di mezzo resta pelle (rilievo), come le sbavature.
    groups = {}
    for p_ in parts:
        cw = mw @ (sum((f.calc_center_median() for f in p_), Vector()) / len(p_))
        band = "davanti" if cw.y < a.y_front else ("dietro" if cw.y > a.y_back else None)
        if band is None and body == a.obj and len(p_) > 50: mids.append(np.array(cw))
        if band: groups.setdefault(("sx" if cw.x < 0 else "dx", band), []).extend(p_)
    eyes = [groups[k] for k in sorted(groups)]
    out = []
    for k, part in enumerate(eyes if body == a.obj else []):
        # bulbo sferico pulito al posto della geometria Hunyuan (fusa con l'orlo dell'orbita e con UV spezzate):
        # centro e raggio dal gruppo di facce, sguardo tra la normale del dorso e la camera di vista (alta di --elev)
        area = sum(f.calc_area() for f in part)
        ctr = sum((f.calc_center_median() * f.calc_area() for f in part), Vector()) / area
        n = sum((f.normal * f.calc_area() for f in part), Vector()).normalized()
        el = math.radians(a.elev); n = (n + Vector((0, -math.cos(el), math.sin(el)))).normalized()
        vs = {v for f in part for v in f.verts}
        rad = (a.r_front if k % 2 == 0 else a.r_back) * a.scale_r          # chiavi ordinate: (lato, davanti|dietro)
        cap = rad * math.sqrt(max(1 - a.depth ** 2, 0.05))
        eb = bmesh.new(); bmesh.ops.create_uvsphere(eb, u_segments=20, v_segments=12, radius=rad); euv = eb.loops.layers.uv.new("UVMap")
        for f in eb.faces:
            f.smooth = True
            for l in f.loops: l[euv].uv = (0.5 + 0.5 * l.vert.co.x / cap, 0.5 + 0.5 * l.vert.co.y / cap)
        name = f"{a.obj}_Occhio_{k + 1}"; em = bpy.data.meshes.new(name); eb.to_mesh(em); eb.free()
        em.materials.append(mat); eo = bpy.data.objects.new(name, em)
        eo.location = mw @ (ctr - n * rad * a.depth); eo.rotation_euler = (mw.to_3x3() @ n).to_track_quat('Z', 'Y').to_euler()
        for col in ob.users_collection: col.objects.link(eo)
        out.append({"centro": [round(x, 3) for x in eo.location], "raggio_m": round(rad, 3)}); centers.append(np.array(mw @ ctr))
    bm.free(); res[body] = out          # le facce dei bulbi Hunyuan restano (sotto la sfera): toglierle apre buchi
# --- pulizia del rosso proiettato attorno alle orbite (mappa texel -> 3D del LOD0)
bim, bc = load(a.bc); H, W = bc.shape[:2]; ob = bpy.data.objects[a.obj]; me = ob.data
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions
N = 1024; pos = texel_positions(ob, N, N); pos = np.repeat(np.repeat(pos, W // N, 0), W // N, 1)
near = np.zeros((H, W), bool)
for cc in centers: near |= np.linalg.norm(np.nan_to_num(pos, nan=1e3) - cc, axis=-1) < a.alone
hh, ss, vv = hsv(bc[..., :3]); m = near & ((hh < 0.05) | (hh > 0.94)) & (ss > 0.35)
for cc in mids: m |= np.linalg.norm(np.nan_to_num(pos, nan=1e3) - cc, axis=-1) < a.r_mid   # bulbo di mezzo: pelle
m |= (np.roll(m, 2, 0) | np.roll(m, -2, 0) | np.roll(m, 2, 1) | np.roll(m, -2, 1)) & near
keep = (~m).astype(np.float32); rgb = bc[..., :3].copy()
def box(x, r, ax):
    cs = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(x.ndim)], mode="edge"), axis=ax)
    return (np.take(cs, range(2 * r + 1, cs.shape[ax]), axis=ax) - np.take(cs, range(0, cs.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
def blur(x, r=24):
    for _ in range(2): x = box(box(x, r, 0), r, 1)
    return x
# colore della pelle: media dei texel non rossi in un anello attorno alle orbite (la media locale e' tinta di rosso);
# la luminanza originale resta come dettaglio (pelo, pieghe), compressa
dist = np.min([np.linalg.norm(np.nan_to_num(pos, nan=1e3) - cc, axis=-1) for cc in centers + mids], axis=0)
ring = (dist > 0.15) & (dist < 0.25) & ~(((hh < 0.05) | (hh > 0.94)) & (ss > 0.35))
skin = rgb[ring].mean(0); lum = rgb.mean(-1); lm = lum[m].mean() + 1e-6
det = np.clip((lum / lm) ** 0.5, 0.75, 1.25)
den = blur(keep) + 1e-6; fill = np.stack([blur(rgb[..., i] * keep) / den for i in range(3)], -1)
fill = fill * (skin.mean() / np.maximum(fill.mean(-1, keepdims=True), 1e-4)) * 0.5 + (skin * det[..., None]) * 0.5
rgb[m] = fill[m]; bc[..., :3] = rgb
bim.pixels.foreach_set(bc.ravel()); bim.filepath_raw = bpy.path.abspath(a.bc); bim.file_format = 'PNG'; bim.save()
bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps({"facce_occhi": res, "texel_rossi_riempiti": int(m.sum())}))
