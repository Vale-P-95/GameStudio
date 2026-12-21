"""Basajaun: ritocchi di texture verso il riferimento (157f8acc), dopo il bake e face_pass.py.

Ogni texel della base color viene riportato in 3D (rasterizzazione delle UV, coordinate baricentriche), cosi' i ritocchi
si decidono sul corpo e non sulle isole UV:
1. naso: l'arancione piatto diventa color pelle, con un rosato leggero solo sulla punta e un'ombra sotto le narici;
2. bocca: linea del sorriso calmo, staccata dal naso;
3. barba: castana e folta dagli zigomi al petto, a ciocche verticali (sotto la bocca il mento era quasi glabro);
4. pelo e mantello: il 60% del muschio torna castano (stessa luminosita', cambia la tinta), a strisce lunghe (rumore 3D
   allungato in verticale), il resto resta muschio un po' piu' scuro; contrasto locale sulle ciocche per leggerle meglio;
5. piedi: le sbavature verdi sul dorso tornano color pelle (le unghie, verdi scure nel riferimento, restano);
6. contorno: nel gruppo "Contorno_spessore" naso e bocca vanno a 0, sul volto restano solo le linee di silhouette.
Scrive T_Basajaun_BC.png; salva la .blend con --save.

Uso: blender -b basajaun.blend --python 04_volto_barba_pelo.py -- [--convert 0.6] [--save basajaun.blend]
"""
import bpy, sys, json, argparse, colorsys
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="basajaun"); ap.add_argument("--save")
ap.add_argument("--convert", type=float, default=0.6, help="quota del muschio che torna castano (il verde domina sul 3D)")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
ob = bpy.data.objects[a.obj]; me = ob.data; mw = ob.matrix_world
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4); rgb = px[..., :3].copy()

# --- mappa texel -> posizione 3D --------------------------------------------------------------------
co = np.array([mw @ v.co for v in me.vertices], np.float32)
me.calc_loop_triangles()
tri_v = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("vertices", tri_v.ravel())
tri_l = np.zeros((len(me.loop_triangles), 3), np.int64); me.loop_triangles.foreach_get("loops", tri_l.ravel())
luv = np.zeros((len(me.loops), 2), np.float32); me.uv_layers.active.data.foreach_get("uv", luv.ravel())
pos = np.full((H, W, 3), np.nan, np.float32)
for tv, tl in zip(tri_v, tri_l):
    P = luv[tl] * (W, H); x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0: continue
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; q = np.stack([xx + 0.5, yy + 0.5], -1)
    v0, v1 = P[1] - P[0], P[2] - P[0]; d = v0[0] * v1[1] - v0[1] * v1[0]
    if abs(d) < 1e-9: continue
    r = q - P[0]; b1 = (r[..., 0] * v1[1] - r[..., 1] * v1[0]) / d; b2 = (v0[0] * r[..., 1] - v0[1] * r[..., 0]) / d; b0 = 1 - b1 - b2
    m = (b0 >= -0.02) & (b1 >= -0.02) & (b2 >= -0.02)
    if not m.any(): continue
    C = co[tv]; p3 = b0[..., None] * C[0] + b1[..., None] * C[1] + b2[..., None] * C[2]
    sub = pos[y0:y1 + 1, x0:x1 + 1]; sub[m] = p3[m]
ok = ~np.isnan(pos[..., 0]); X, Y, Z = pos[..., 0], pos[..., 1], pos[..., 2]
mx, Mx = np.nanmin(X), np.nanmax(X); zmin = np.nanmin(Z); Ht = np.nanmax(Z) - zmin

mx_ = rgb.max(-1); mn_ = rgb.min(-1); val = mx_; sat = np.where(mx_ > 1e-4, (mx_ - mn_) / np.maximum(mx_, 1e-4), 0)
hue = np.zeros_like(val); rr, gg, bb = rgb[..., 0], rgb[..., 1], rgb[..., 2]; dd = np.maximum(mx_ - mn_, 1e-5)
hue = np.where(mx_ == rr, ((gg - bb) / dd) % 6, np.where(mx_ == gg, (bb - rr) / dd + 2, (rr - gg) / dd + 4)) / 6
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def mix(w, col):
    global rgb
    w = np.where(ok, w, 0)[..., None]; rgb = rgb * (1 - w) + np.asarray(col, np.float32) * w
SKIN = np.array([0.76, 0.58, 0.47], np.float32); info = {}
front = ok & (Y < -0.6) & (Z > 2.6) & (np.abs(X) < 0.42)

# 1. naso
tip = np.array([-0.006, -0.998, 3.025]); nose = front & (np.abs(X) < 0.13) & (Z > 2.94) & (Z < 3.16) & (Y < -0.88)
orange = nose & (hue < 0.075) & (sat > 0.45)
info["texel_naso"] = int(orange.sum())
shade = (0.92 + 0.08 * val / np.maximum(np.nanmax(val[nose]) if nose.any() else 1, 1e-3))[..., None]
rgb = np.where(orange[..., None], SKIN * shade, rgb)
dtip = np.sqrt((X - tip[0]) ** 2 + (Y - tip[1]) ** 2 + (Z - tip[2]) ** 2)
mix(nose * 0.7 * (1 - smooth(dtip / 0.065)), (0.86, 0.54, 0.5))                    # rosato solo sulla punta
for sx in (-1, 1):                                                                 # narici
    dn = np.hypot((X - sx * 0.036) / 0.016, (Z - 2.978) / 0.008)
    mix(front * (Y < -0.9) * 0.7 * (1 - smooth(dn)), (0.36, 0.2, 0.16))

# 2. bocca: labbro inferiore e sorriso calmo
mouthz = 2.918 + 1.6 * X ** 2
line = front & (np.abs(X) < 0.1) & (Y < -0.85)
mix(line * 0.85 * (1 - smooth(np.abs(Z - mouthz) / 0.0045)) * (1 - smooth((np.abs(X) - 0.085) / 0.015)), (0.32, 0.16, 0.11))

# 3. barba: dagli zigomi al petto, a ciocche
top = np.where(np.abs(X) < 0.11, mouthz - 0.03, 2.93 + 0.9 * (np.abs(X) - 0.11))      # sotto la bocca, sale verso gli zigomi
top = np.minimum(top, 3.06)
inbeard = ok & (Y < -0.45) & ~nose
wb = inbeard * smooth((top - Z) / 0.05) * smooth((0.42 - np.abs(X)) / 0.12) * smooth((Z - 2.3) / 0.15)
strand = 0.5 + 0.5 * np.sin(150 * X + 5 * np.sin(11 * Z) + 3 * np.sin(37 * X))
strand2 = 0.5 + 0.5 * np.sin(410 * X + 9 * np.sin(23 * Z))
lum0 = (rgb @ np.array([0.3, 0.59, 0.11], np.float32))
dark, light = np.array([0.22, 0.16, 0.12]), np.array([0.42, 0.32, 0.24])
bcol = (dark + (light - dark) * (0.5 + 0.2 * strand + 0.06 * strand2)[..., None]) * (0.75 + 0.25 * np.clip(lum0 / 0.6, 0, 1.3))[..., None]
pale = smooth((val - 0.5) / 0.1) * smooth((0.55 - sat) / 0.1)                       # solo dove la base e' color pelle o chiara
w3 = np.where(ok, wb * (0.25 + 0.75 * pale), 0)                                    # fuori dai triangoli: niente (NaN)
info["texel_barba"] = int((w3 > 0.5).sum())
rgb = rgb * (1 - w3[..., None]) + bcol * w3[..., None]

# 4. pelo: muschio al 30%, a strisce lunghe
body = ok & (Z > zmin + 0.25 * Ht) & ~(front & (Z > 2.85) & (np.abs(X) < 0.25))
moss = body & (hue > 0.11) & (hue < 0.32) & (sat > 0.28) & (val > 0.18)
fur = body & (((hue >= 0.02) & (hue <= 0.11) & (sat > 0.3) & (val < 0.62)) | moss)
f = moss.sum() / max(fur.sum(), 1); info["muschio_prima"] = round(float(f), 3)
rng = np.random.default_rng(7); n3 = np.zeros_like(X)
for _ in range(6):
    d = rng.normal(size=3); d[2] *= 0.25; d /= np.linalg.norm(d); fr = rng.uniform(5, 14); ph = rng.uniform(0, 6.3)
    n3 += np.sin(fr * (d[0] * np.nan_to_num(X) + d[1] * np.nan_to_num(Y) + d[2] * np.nan_to_num(Z)) + ph)
keep = 1 - a.convert                                                                  # quota di muschio che resta
thr = np.quantile(n3[moss], 1 - keep) if moss.any() else 0
conv = np.where(moss, smooth((thr - n3) / 0.35), 0)                                               # 1 = torna castano
lumm = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
target = np.stack([lumm * 1.16, lumm * 0.9, lumm * 0.72], -1)                        # castano con la stessa luminosita'
rgb = rgb * (1 - conv[..., None]) + np.clip(target, 0, 1) * conv[..., None]
dark_moss = moss * (1 - conv) * 0.35                                                  # il muschio rimasto un po' piu' scuro e spento
rgb = rgb * (1 - dark_moss[..., None]) + (rgb * np.array([0.8, 0.85, 0.7], np.float32)) * dark_moss[..., None]
info["muschio_dopo"] = round(float(((moss & (conv < 0.5)).sum()) / max(fur.sum(), 1)), 3)
# contrasto locale sul pelo (ciocche e rametti piu' leggibili)
def box(img_, k):                                                                     # media mobile separabile, in float64
    out_ = img_.astype(np.float64)
    for ax in (0, 1):
        c_ = np.cumsum(np.pad(out_, [(k + 1, k) if i == ax else (0, 0) for i in range(3)], mode="edge"), axis=ax)
        hi_ = np.take(c_, range(2 * k + 1, c_.shape[ax]), axis=ax); lo_ = np.take(c_, range(0, c_.shape[ax] - 2 * k - 1), axis=ax)
        out_ = (hi_ - lo_) / (2 * k + 1)
    return out_.astype(np.float32)
rgb = np.nan_to_num(rgb); blur = box(rgb, 9)
rgb = np.where(fur[..., None], np.clip(rgb + 0.25 * (rgb - blur), 0, 1), rgb)

# 5. piedi: niente verde sul dorso (unghie escluse)
feet = ok & (Z < zmin + 0.06 * Ht)
toe_front = np.zeros_like(feet)
for sx in (-1, 1):
    side = feet & (X * sx > 0)
    if side.any(): yf = np.nanmin(Y[side]); toe_front |= side & (Y < yf + 0.07)
gfoot = feet & ~toe_front & (hue > 0.11) & (hue < 0.35) & (sat > 0.2)
info["texel_piedi"] = int(gfoot.sum())
fskin = np.median(rgb[feet & (hue < 0.1) & (sat < 0.5) & (val > 0.55)], 0) if (feet & (hue < 0.1) & (val > 0.55)).any() else SKIN
rgb = np.where(gfoot[..., None], fskin * (0.85 + 0.15 * val[..., None] / max(float(np.nanmax(val[feet])), 1e-3)), rgb)

filled = ok.copy(); out = np.where(ok[..., None], rgb, 0)
for _ in range(10):                                                                   # dilata come il margine del bake
    acc = np.zeros_like(out); cnt = np.zeros(filled.shape, np.float32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(filled, (dy, dx), (0, 1)); acc += np.roll(out, (dy, dx), (0, 1)) * sh[..., None]; cnt += sh
    new = ~filled & (cnt > 0); out[new] = acc[new] / cnt[new][..., None]; filled |= new
rgb = np.where(filled[..., None], out, rgb)
px[..., :3] = np.clip(rgb, 0, 1); img.pixels.foreach_set(px.ravel()); img.update(); img.save()

# 6. contorno: zero su naso e bocca
vg = ob.vertex_groups.get("Contorno_spessore")
if vg:
    m = (co[:, 1] < -0.8) & (np.abs(co[:, 0]) < 0.17) & (co[:, 2] > 2.84) & (co[:, 2] < 3.17)
    vg.add([int(i) for i in np.nonzero(m)[0]], 0.0, 'REPLACE'); info["vertici_contorno_zero"] = int(m.sum())
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps(info))
