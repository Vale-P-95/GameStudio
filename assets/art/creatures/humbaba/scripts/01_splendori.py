"""Ḫumbaba: i sette splendori come sette anelli separati (Splendor_1..7), dopo la pipeline creature.

Uso: blender -b assets/art/creatures/humbaba/humbaba.blend --python 01_splendori.py -- [--save out.blend]
Ogni anello segue la sagoma del corpo a una quota tra spalle e ginocchia: sezione orizzontale della mesh in una
fascia sottile, ellisse che la contiene con un piccolo margine, con una leggera inclinazione
alternata (come nel riferimento con gli splendori). Tubo sottile, materiale emissivo dall'oro #E8B04A all'ambra:
l'unico emissivo ammesso dallo stile c (D-026). Oggetti distinti, figli della mesh, perche' nel gioco ogni splendore
e' una parte rompibile (schede-dettaglio/cedar-deep.md).
"""
import bpy, bmesh, math, sys, json, numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = argv[argv.index("--save") + 1] if "--save" in argv else bpy.data.filepath
body = bpy.data.objects["humbaba"]
n = len(body.data.vertices)
co = np.empty(n * 3); body.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
M = np.array(body.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
H = float(co[:, 2].max() - co[:, 2].min()); z0 = float(co[:, 2].min())

QUOTE = [0.765, 0.685, 0.6, 0.515, 0.425, 0.33, 0.235]      # dalle spalle alle ginocchia, in frazioni dell'altezza
TILT = [(7, 3), (3, -4), (6, 3), (-3, 4), (4, -3), (-4, 3), (3, -2)]   # gradi attorno a X e a Y, alternati
GOLD, AMBER = np.array([0xE8, 0xB0, 0x4A]) / 255, np.array([0xD9, 0x86, 0x2C]) / 255
SEG, SIDES, TUBE, MARGIN = 96, 6, 0.017 * H / 4.5, 0.07 * H / 4.5

def lin(c): return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

for o in [o for o in bpy.data.objects if o.name.startswith("Splendor_")]:
    bpy.data.objects.remove(o)
out = []
for i, (q, tilt) in enumerate(zip(QUOTE, TILT), 1):
    zc = z0 + q * H
    band = co[np.abs(co[:, 2] - zc) < 0.025 * H]
    c = band[:, :2].mean(0)
    d = band[:, :2] - c; ang = np.arctan2(d[:, 1], d[:, 0]); rad = np.linalg.norm(d, axis=1)
    bins = ((ang + math.pi) / (2 * math.pi) * SEG).astype(int) % SEG
    r = np.zeros(SEG)
    np.maximum.at(r, bins, rad)
    ok = r > 0; th = np.arange(SEG)
    r = np.interp(th, th[ok], r[ok], period=SEG)
    r = np.array([r[(th + k) % SEG] for k in (-2, -1, 0, 1, 2)]).max(0)           # inviluppo: niente rientranze
    a0 = (th + 0.5) / SEG * 2 * math.pi - math.pi                                # ellisse pulita attorno alla sagoma: niente spigoli
    ex, ey = np.abs(r * np.cos(a0)).max(), np.abs(r * np.sin(a0)).max(); k = max(1.0, float(np.quantile(np.hypot(r * np.cos(a0) / ex, r * np.sin(a0) / ey), 0.97)))
    ex, ey = ex * k + MARGIN, ey * k + MARGIN; r = ex * ey / np.hypot(ey * np.cos(a0), ex * np.sin(a0))
    a = (th + 0.5) / SEG * 2 * math.pi - math.pi
    pts = [Vector((float(c[0] + rr * math.cos(t)), float(c[1] + rr * math.sin(t)), 0.0)) for rr, t in zip(r, a)]
    bm = bmesh.new(); rings = []
    for k, p in enumerate(pts):                                 # tubo: un anello di SIDES vertici per ogni punto
        t = (pts[(k + 1) % SEG] - pts[k - 1]).normalized(); nrm = Vector((t.y, -t.x, 0)); up = Vector((0, 0, 1))
        rings.append([bm.verts.new(p + TUBE * (float(math.cos(s * 2 * math.pi / SIDES)) * nrm + float(math.sin(s * 2 * math.pi / SIDES)) * up))
                      for s in range(SIDES)])
    uv = bm.loops.layers.uv.new("UVMap")                       # UV semplici: u lungo l'anello, v attorno al tubo
    for k in range(SEG):
        A, B = rings[k], rings[(k + 1) % SEG]
        for s in range(SIDES):
            f = bm.faces.new((A[s], B[s], B[(s + 1) % SIDES], A[(s + 1) % SIDES]))
            for l, (du, dv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l[uv].uv = ((k + du) / SEG, (s + dv) / SIDES)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f"Splendor_{i}"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(f"Splendor_{i}", me); body.users_collection[0].objects.link(ob)
    ob.matrix_world = Matrix.Translation((0, 0, zc)) @ Matrix.Rotation(math.radians(tilt[0]), 4, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 4, 'Y')
    ob.parent = body; ob.matrix_parent_inverse = body.matrix_world.inverted()
    col = lin(GOLD + (AMBER - GOLD) * (i - 1) / 6)
    mat = bpy.data.materials.new(f"M_Splendor_{i}"); mat.use_nodes = True; nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1); bsdf.inputs["Emission Color"].default_value = (*col, 1)
    bsdf.inputs["Emission Strength"].default_value = 1.0; bsdf.inputs["Roughness"].default_value = 0.4
    me.materials.append(mat)
    ob["parte_rompibile"] = True; ob["splendore"] = i
    out.append({"name": ob.name, "z_m": round(float(zc), 2), "tris": len(me.polygons), "rx_ry_m": [round(float(r.max()), 2), round(float(r.min()), 2)]})
bpy.ops.wm.save_as_mainfile(filepath=SAVE)
print("RESULT " + json.dumps({"splendors": out, "tris_total": sum(o["tris"] for o in out)}))
