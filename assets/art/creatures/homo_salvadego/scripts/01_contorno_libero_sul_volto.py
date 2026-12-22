"""Gruppo "Contorno_spessore" a peso 0 sul volto: il contorno a inverted hull dei render in stile C non passa sul viso.

Senza, nel primo piano lo strato del contorno sporgeva dalle pieghe di sopracciglia, palpebre e baffi e disegnava
righe doppie attorno agli occhi. style_c_render.py legge il gruppo (thickness_vertex_group = 0). Il volto e' la parte
anteriore della testa: quota sopra (1 - --testa) dell'altezza meno 3 cm, y davanti al centro della testa + 2 cm.
Non cambia la mesh ne' il GLB (i gruppi senza armatura non vanno nell'export).
Uso: blender -b homo_salvadego.blend --python 01_contorno_libero_sul_volto.py -- [--obj homo_salvadego] [--testa 0.17] --save
"""
import bpy, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--obj", default="homo_salvadego"); ap.add_argument("--testa", type=float, default=0.17)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
o = bpy.data.objects[a.obj]; vs = o.data.vertices
zs = [v.co.z for v in vs]; z1 = max(zs); H = z1 - min(zs); zt = z1 - a.testa * H
hy = [v.co.y for v in vs if v.co.z > zt]; yc = sum(hy) / len(hy)
g = o.vertex_groups.get("Contorno_spessore") or o.vertex_groups.new(name="Contorno_spessore"); n = 0
for v in vs:
    viso = v.co.z > zt - 0.03 and v.co.y < yc + 0.02; n += viso
    g.add([v.index], 0.0 if viso else 1.0, 'REPLACE')
if a.save: bpy.ops.wm.save_mainfile()
print("RESULT", {"vertici_viso_senza_contorno": n, "su": len(vs)})
