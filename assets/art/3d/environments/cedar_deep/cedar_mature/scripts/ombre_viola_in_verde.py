"""Cedro maturo: la tavola dipinge le ombre sotto i rami in blu-viola e Hunyuan le ha cotte come macchie viola sugli aghi.
In gioco l'ombra la fa la luce: i texel blu-viola (tinta HSV tra --tinta, saturazione > --sat) tornano al verde scuro
degli aghi (--verde), con la stessa luminosita'. Lavora sulla base color, senza UV.

Uso: python ombre_viola_in_verde.py textures/T_Cedar_Mature_BC.png
"""
import sys, colorsys, argparse
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("bc"); ap.add_argument("--tinta", default="0.55,0.97"); ap.add_argument("--sat", type=float, default=0.15)
ap.add_argument("--verde", type=float, default=0.30)
a = ap.parse_args()
im = Image.open(a.bc).convert("RGB"); hsv = np.array(im.convert("HSV"), np.float32) / 255.0
t0, t1 = [float(v) for v in a.tinta.split(",")]
m = (hsv[..., 0] > t0) & (hsv[..., 0] < t1) & (hsv[..., 1] > a.sat)
hsv[m, 0] = a.verde; hsv[m, 1] = np.clip(hsv[m, 1] * 0.9, 0, 1)
out = Image.fromarray((hsv * 255).astype(np.uint8), "HSV").convert("RGB"); out.save(a.bc)
print("RESULT", {"texel_viola_in_verde": int(m.sum()), "quota": round(float(m.mean()), 4)})
