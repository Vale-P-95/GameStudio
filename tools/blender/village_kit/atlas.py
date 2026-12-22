"""Atlante "tinteggiabile" del villaggio: stesse zone dell'atlante delle case, ma intonaco, meta' dei legni e meta' delle pietre
diventano quasi bianchi, cosi' il colore di ogni edificio si da' con i colori dei vertici. La mappa normale resta la stessa.
Uso: python tools/blender/village_kit/atlas.py <hp_house_kit_albedo.png> <uscita.png>"""
import sys, numpy as np
from PIL import Image
A = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)/255
def neutral(y0, y1, x0, x1, mean, contrast, step=None):
    step = step or (y1-y0, x1-x0)
    for y in range(y0, y1, step[0]):
        for x in range(x0, x1, step[1]):
            t = A[y:y+step[0], x:x+step[1]]; g = t @ np.array([.3, .59, .11], np.float32); g = np.clip(mean+(g-g.mean())*contrast, .25, 1)
            A[y:y+step[0], x:x+step[1]] = g[..., None]*np.array([1., .985, .955], np.float32)
neutral(2048, 3072, 0, 2048, .88, .9); neutral(512, 1024, 0, 4096, .84, 1.1, (256, 2048)); neutral(1536, 2048, 0, 4096, .84, .9, (512, 512))
Image.fromarray((A*255).astype(np.uint8)).save(sys.argv[2])
