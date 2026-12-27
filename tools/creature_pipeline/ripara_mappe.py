"""Toglie dai GLB i texel sbagliati della cottura sulle ciocche sottili: normali quasi di taglio e colore nero.

Uso: python ripara_mappe.py modello.glb uscita.glb   (prima di pieghe.py e degli occhi)
"""
import io, json, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt
Image.MAX_IMAGE_PIXELS = None
src, dst = sys.argv[1:3]
d = open(src, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]
j = json.loads(d[20:20+n]); b = d[28+n:]
normal = {j['textures'][m['normalTexture']['index']]['source'] for m in j['materials'] if 'normalTexture' in m}
base = {j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source'] for m in j['materials'] if 'occhi' not in m['name'].lower() and 'baseColorTexture' in m.get('pbrMetallicRoughness', {})}
views = [bytes(b[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]) for v in j['bufferViews']]
for i, img in enumerate(j['images']):
    if i not in normal | base: continue
    a = np.array(Image.open(io.BytesIO(views[img['bufferView']])).convert('RGB'))
    if i in normal:
        bad = binary_dilation(a[..., 2] < 190, iterations=2)
        a[bad] = (128, 128, 255)
    else:
        # le pupille dipinte della donna del muschio sono quasi nere: restano
        bad = (a.max(-1) < 12) & ('Muschio' not in img.get('name', ''))
        bad = binary_dilation(bad, iterations=1)
        _, (y, x) = distance_transform_edt(bad, return_indices=True)
        a = a[y, x]
    print(img.get('name'), 'corretti %.2f%%' % (100 * bad.mean()))
    out = io.BytesIO(); Image.fromarray(a).save(out, 'PNG'); views[img['bufferView']] = out.getvalue(); img['mimeType'] = 'image/png'
blob = bytearray()
for v, data in zip(j['bufferViews'], views):
    blob += b'\0' * (-len(blob) % 4); v['byteOffset'] = len(blob); v['byteLength'] = len(data); blob += data
blob += b'\0' * (-len(blob) % 4); j['buffers'][0]['byteLength'] = len(blob)
js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(dst, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
