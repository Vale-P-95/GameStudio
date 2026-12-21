"""Ricompone una vista di profilo per project_reference.py: scala dall'altezza e il naso del disegno sul naso della
mesh (stessa mappatura: bbox centrata, lato = max/(1-2*margin)). Serve quando capelli o code allungano la sagoma e
la proiezione dipinge il viso fuori posto.

Uso: python riallinea_vista.py <cartella viste> <left|right> <altezza m> <lato max m> <y naso> <y centro> <z min naso>
     <z max naso> <1 se il viso guarda a sinistra>   (legge <nome>_rgba_orig.png, scrive <nome>.png e <nome>_rgba.png)"""
import sys, json, numpy as np
from PIL import Image
d, name, H_m, side_dim, y_nose, yc, zlo, zhi, face_left = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:9]), sys.argv[9] == "1"
im = Image.open(f"{d}/{name}_rgba_orig.png").convert("RGBA"); A = np.array(im)[..., 3] > 128
ys, xs = np.nonzero(A); y0, y1 = ys.min(), ys.max(); Hs = y1 - y0 + 1
S = 2048; side = side_dim / (1 - 0.08); ppm = S / side; k = H_m * ppm / Hs
r0 = int(y0 + (H_m - zhi) / H_m * Hs); r1 = int(y0 + (H_m - zlo) / H_m * Hs)
cols = np.nonzero(A[r0:r1].any(0))[0]; nose_src = cols.min() if face_left else cols.max()
nose_dst = S / 2 + ((y_nose - yc) * ppm if face_left else -(y_nose - yc) * ppm)
crop = im.crop((0, y0, im.width, y1 + 1)).resize((int(im.width * k), int(Hs * k)), Image.LANCZOS)
left = int(round(nose_dst - nose_src * k)); top = int(S / 2 - H_m * ppm / 2)
out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
if left < 0: crop = crop.crop((-left, 0, crop.width, crop.height)); left = 0
out.alpha_composite(crop.crop((0, 0, min(crop.width, S - left), min(crop.height, S - top))), (left, top))
out.save(f"{d}/{name}_rgba.png")
bg = json.load(open(f"{d}/views.json"))["background_rgb"]; fl = Image.new("RGB", (S, S), tuple(bg)); fl.paste(out, (0, 0), out); fl.save(f"{d}/{name}.png")
print(name, "spostamento px", left, "scala", round(k, 3))
