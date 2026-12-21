"""Homo salvadego: sopracciglia come due masse morbide e niente ciocche chiare dipinte su naso e guance.

Dopo 05 (punte sotto le sopracciglia tolte dalla mesh) nella texture restavano le punte dipinte, scure con le cime
chiare, e qualche ciocca grigia stesa sulla pelle da proiezioni di lato. Due passi, solo sui texel rivolti in avanti:
1. Sopracciglia: un'ellisse per occhio (centro sopra l'occhio di --alzo m, semiassi --rx, --rz, inarcata di --arco m).
   Dentro, il colore della massa (mediana dei texel scuri dell'ellisse) con la variazione di luminosita' della texture
   sfocata, bordo sfumato; nella fascia attorno, i texel scuri o grigi diventano pelle (riempiti dai vicini).
   La fascia fra palpebra e sopracciglio si riempie tutta dai vicini (pelle sotto, sopracciglio sopra).
2. Volto (riquadro --volto): i texel grigi e chiari (saturazione < --sat, luminosita' > --lum) sono ciocche: pelle.
Uso: blender -b homo_salvadego.blend --python 06_sopracciglia_morbide.py -- --bc textures/T_Homo_Salvadego_BC.png
"""
import bpy, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _texel3d import texel_positions, hsv
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="homo_salvadego"); ap.add_argument("--bc", required=True)
ap.add_argument("--occhi", default="0.031,1.939;-0.060,1.937"); ap.add_argument("--alzo", type=float, default=0.019)
ap.add_argument("--rx", type=float, default=0.040); ap.add_argument("--rz", type=float, default=0.013); ap.add_argument("--arco", type=float, default=0.005)
ap.add_argument("--volto", default="-0.115,0.085,1.895,2.0"); ap.add_argument("--sat", type=float, default=0.28); ap.add_argument("--lum", type=float, default=0.40)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
im = bpy.data.images.load(bpy.path.abspath(a.bc), check_existing=False); W, H = im.size
px = np.array(im.pixels[:], np.float32).reshape(H, W, 4); rgb = px[..., :3]
ob = bpy.data.objects[a.obj]; pos = texel_positions(ob, W, H)
valid = ~np.isnan(pos[..., 0]); X, Y, Z = pos[..., 0], pos[..., 1], pos[..., 2]
front = valid & (Y < -0.11)
hue, sat, val = hsv(rgb); L = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
eyes = [tuple(float(v) for v in e.split(",")) for e in a.occhi.split(";")]
def blur(img, msk, r):
    acc = np.zeros_like(img); cnt = np.zeros(msk.shape, np.float32); m = msk.astype(np.float32)
    for dy in range(-r, r + 1, max(1, r // 3)):
        for dx in range(-r, r + 1, max(1, r // 3)):
            acc += np.roll(np.roll(img * m[..., None], dy, 0), dx, 1); cnt += np.roll(np.roll(m, dy, 0), dx, 1)
    return acc / np.maximum(cnt, 1e-6)[..., None]
def inpaint(hole, know, n=40):
    out = rgb.copy(); k = know & ~hole; filled = k.copy(); todo = hole.copy()
    for _ in range(n):
        acc = np.zeros_like(out); cnt = np.zeros(hole.shape, np.float32)
        for ax in (0, 1):
            for s in (-1, 1):
                f = np.roll(filled, s, ax); acc += np.roll(out, s, ax) * f[..., None]; cnt += f
        g = todo & (cnt > 0); out[g] = acc[g] / cnt[g, None]; filled |= g; todo &= ~g
        if not todo.any(): break
    return out, hole & filled
brow_w = np.zeros((H, W), np.float32); band = np.zeros((H, W), bool)
for ex, ez in eyes:
    zc = ez + a.alzo + a.arco * (1 - ((X - ex) / a.rx) ** 2)                 # arco: piu' alta al centro
    e = ((X - ex) / a.rx) ** 2 + ((Z - zc) / a.rz) ** 2
    brow_w = np.maximum(brow_w, 0.9 * np.clip((1.0 - e) / 0.6, 0, 1) ** 1.5 * front)
    band |= front & (e < 3.5)
brow_w = np.nan_to_num(brow_w) * front
dark = (L < np.median(L[front & (brow_w > 0.8)])) & (brow_w > 0.8)
bcol = np.median(rgb[dark], axis=0) if dark.any() else np.array([0.30, 0.25, 0.20], np.float32)
# 2. ciocche e punte da togliere -> pelle
x0, x1, z0, z1 = [float(v) for v in a.volto.split(",")]
face = front & (X > x0) & (X < x1) & (Z > z0) & (Z < z1)
skinlike = (sat > 0.30) & (hue < 0.12) & (L > 0.25)
strand = face & (brow_w < 0.05) & (((sat < a.sat) & (L > a.lum)) | (band & ~skinlike))
for ex, ez in eyes: strand &= ~(((X - ex) / 0.015) ** 2 + ((Z - ez) / 0.007) ** 2 < 1)   # palpebre e occhio restano
slab = np.zeros((H, W), bool)                                             # fascia sotto le sopracciglia: tutta dai vicini
for ex, ez in eyes: slab |= front & (np.abs(X - ex) < a.rx) & (Z > ez + 0.004) & (Z < ez + a.alzo - a.rz * 0.4)
strand |= slab
for ex, ez in eyes: slab &= ~(((X - ex) / 0.015) ** 2 + ((Z - ez) / 0.007) ** 2 < 1)
know = face & ~strand & (skinlike | (brow_w > 0.3))
new, done = inpaint(strand, know)
rgb[done] = new[done]
# 1. massa delle sopracciglia: colore unico con la luce della texture sfocata
Lb = blur(L[..., None], front & (brow_w > 0), 6)[..., 0]; mL = float(np.median(Lb[brow_w > 0.8])) if (brow_w > 0.8).any() else 0.3
shade = np.clip(1.0 + 0.8 * (Lb - mL) / max(mL, 1e-3), 0.55, 1.45)[..., None]
mass = np.nan_to_num(np.clip(bcol[None, None, :] * 1.1 * shade, 0, 1))
w = brow_w[..., None]; rgb[:] = rgb * (1 - w) + mass * w
px[..., :3] = rgb; im.pixels.foreach_set(px.ravel()); im.filepath_raw = bpy.path.abspath(a.bc); im.file_format = 'PNG'; im.save()
print("RESULT", {"texel_sopracciglia": int((brow_w > 0).sum()), "texel_ciocche_pelle": int(done.sum()), "colore_sopracciglia": [round(float(c), 3) for c in bcol]})
