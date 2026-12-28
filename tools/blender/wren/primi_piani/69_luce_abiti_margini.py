"""Pulisce la luce del cielo cotta per gli abiti: i pixel fuori dalle isole UV e quelli neri isolati prendono il valore dei vicini.

Senza, lungo le cuciture (spalla, colletto) compariva una riga nera.
Uso: python3 69_luce_abiti_margini.py modello.blend luce.png uscita.png
"""

import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
luce = np.asarray(Image.open(sys.argv[2]).convert("L"))
lato = luce.shape[0]
grande = 4
maschera = Image.new("L", (lato * grande // 2,) * 2, 0)
disegno = ImageDraw.Draw(maschera)
k = maschera.size[0]
for o in bpy.data.objects:
    if o.type != "MESH" or not o.data.color_attributes.get("strato"):
        continue
    uv = o.data.uv_layers["UV"].data
    for p in o.data.polygons:
        q = [(uv[i].uv[0] * k, (1 - uv[i].uv[1]) * k) for i in p.loop_indices]
        disegno.polygon(q, fill=255)
piena = np.asarray(maschera).reshape(lato, k // lato, lato, k // lato).min((1, 3)) > 0
dentro = ndimage.binary_erosion(piena, iterations=1)
# un pixel molto piu' buio della mediana attorno e' un raggio nato dentro un'altra stoffa, non un'ombra
mediana = ndimage.median_filter(luce, 9)
rotto = dentro & (luce < 0.35 * mediana)
valido = dentro & ~rotto
_, (y, x) = ndimage.distance_transform_edt(~valido, return_indices=True)
nuova = luce[y, x]
Image.fromarray(nuova).save(sys.argv[3])
print(f"luce abiti: isole {piena.mean():.2f}, pixel rotti {rotto.sum()}, bordi rifatti {(piena & ~dentro).sum()}, buio dentro le isole prima {(luce[piena] < 25).mean():.3f} dopo {(nuova[piena] < 25).mean():.3f}")
