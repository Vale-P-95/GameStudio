"""Replace one embedded image of a GLB with a new PNG, keeping everything else byte-identical."""
import sys, json, struct
glb, name, png, out = sys.argv[1:5]
b = open(glb, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + jl])
bs = 20 + jl; bl = struct.unpack('<I', b[bs:bs + 4])[0]; binc = bytearray(b[bs + 8:bs + 8 + bl])
img = next(i for i in j['images'] if i.get('name') == name)
bvi = img['bufferView']; bv = j['bufferViews'][bvi]; off = bv.get('byteOffset', 0); old = bv['byteLength']
new = open(png, 'rb').read()
pad = (-len(new)) % 4; newp = new + b'\0' * pad; oldp = old + ((-old) % 4)
# only safe if later views keep 4-byte alignment: shift by padded delta
delta = len(newp) - oldp
binc[off:off + oldp] = newp
bv['byteLength'] = len(new)
for k, v in enumerate(j['bufferViews']):
    if k != bvi and v.get('byteOffset', 0) > off: v['byteOffset'] = v.get('byteOffset', 0) + delta
j['buffers'][0]['byteLength'] = len(binc)
js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
binc += b'\0' * ((-len(binc)) % 4)
total = 12 + 8 + len(js) + 8 + len(binc)
o = struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(binc), b'BIN\0') + bytes(binc)
open(out, 'wb').write(o); print('patched', name, old, '->', len(new), 'delta', delta)
