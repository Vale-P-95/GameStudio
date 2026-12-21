"""Passata volto, parte 2: occhi separati e maschera del contorno sul viso.

- Toglie la mesh high usata per il bake e ricarica le texture appena rifatte.
- Trova gli occhi: render ortografico frontale della testa con la texture base, maschera per tinta (--eye-hue h0,h1,
  --eye-sat, --eye-val), le due macchie piu' grandi; un raggio dal davanti da' la profondita'. Con --eyes x,z;x,z si
  danno a mano (metri, vista frontale).
- Per ogni occhio un bulbo separato (<id>_Occhio_L / _R) con materiale proprio M_<Name>_Occhi e una
  texture dipinta pulita: bianco, iride del colore della scheda (--iris), pupilla netta, un piccolo riflesso e la
  palpebra superiore scura. Niente emissivo.
- Gruppo di vertici "Contorno_spessore" sul corpo: 1 sul corpo, --outline-face (0,3) sul viso, con sfumatura; lo usa
  style_c_render.py per il contorno a inchiostro (meta' spessore sul viso).

Uso: blender -b <id>_baked.blend --python face_eyes.py -- <id> --name Nome --iris "#5FA83A" [--eye-hue 0.2,0.42]
     [--eyes "x,z;x,z"] [--eye-r 0.02] [--head-frac 0.2] [--head-axis z|y] [--outline-face 0.3] --tex-dir DIR --save out.blend
"""
import bpy, bmesh, sys, os, json, math, argparse, colorsys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser(); ap.add_argument("id"); ap.add_argument("--name", required=True); ap.add_argument("--iris", required=True)
ap.add_argument("--eye-hue", default=None); ap.add_argument("--eye-sat", type=float, default=0.35); ap.add_argument("--eye-val", type=float, default=0.3)
ap.add_argument("--eyes", default=None); ap.add_argument("--eye-r", type=float, default=None); ap.add_argument("--eye-depth", type=float, default=0.45)
ap.add_argument("--head-frac", type=float, default=0.2); ap.add_argument("--head-axis", default="z", choices=["z", "y"])
ap.add_argument("--outline-face", type=float, default=0.3); ap.add_argument("--tex-dir", required=True); ap.add_argument("--save", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
scn = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith(a.id + "_high") or o.name.startswith(a.id + "_Occhio"): bpy.data.objects.remove(o)
for im in bpy.data.images:
    if im.source == 'FILE': im.reload()
ob = bpy.data.objects[a.id]; me = ob.data; mw = ob.matrix_world; mi = mw.inverted()
co = np.array([mw @ v.co for v in me.vertices]); lo, hi = co.min(0), co.max(0); Hh = hi[2] - lo[2]
if a.head_axis == "z": head = co[:, 2] > hi[2] - a.head_frac * Hh
else: head = co[:, 1] < lo[1] + a.head_frac * (hi[1] - lo[1])
hlo, hhi = co[head].min(0), co[head].max(0)

def hexrgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# --- posizione degli occhi ------------------------------------------------------------------------
if a.eyes:
    E2 = [tuple(map(float, e.split(","))) for e in a.eyes.split(";")]
else:
    h0, h1 = map(float, a.eye_hue.split(","))
    keep = (scn.render.engine, scn.view_settings.view_transform, scn.render.film_transparent, scn.render.resolution_x,
            scn.render.resolution_y, scn.camera, scn.render.filepath)
    R = 512; span = max(hhi[0] - hlo[0], hhi[2] - hlo[2]) * 1.05; cx, cz = (hlo[0] + hhi[0]) / 2, (hlo[2] + hhi[2]) / 2
    cd = bpy.data.cameras.new("CamOcchi"); cd.type = 'ORTHO'; cd.ortho_scale = span
    cam = bpy.data.objects.new("CamOcchi", cd); scn.collection.objects.link(cam); scn.camera = cam
    cam.location = (cx, hlo[1] - 2 * span, cz); cam.rotation_euler = (math.pi / 2, 0, 0)
    mat = ob.active_material; nt = mat.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and "_BC" in n.image.name)
    prev = out.inputs[0].links[0].from_socket if out.inputs[0].links else None
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(tex.outputs["Color"], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    for o in scn.objects: o.hide_render = o is not ob
    scn.render.engine = 'BLENDER_EEVEE'; scn.render.resolution_x = scn.render.resolution_y = R
    scn.view_settings.view_transform = 'Standard'; scn.render.film_transparent = True
    dbg = os.path.join(os.path.dirname(a.save), "_volto"); path = os.path.join(dbg if os.path.isdir(dbg) else bpy.app.tempdir, "occhi_fronte.png"); scn.render.filepath = path; bpy.ops.render.render(write_still=True)
    nt.nodes.remove(em)
    if prev: nt.links.new(prev, out.inputs[0])
    im = bpy.data.images.load(path); P = np.array(im.pixels[:]).reshape(R, R, 4)[::-1]; bpy.data.images.remove(im)
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in P[..., :3].reshape(-1, 3)]).reshape(R, R, 3)
    m = (P[..., 3] > 0.5) & (hsv[..., 0] > h0) & (hsv[..., 0] < h1) & (hsv[..., 1] > a.eye_sat) & (hsv[..., 2] > a.eye_val)
    ys, xx = np.nonzero(m)                                   # gli occhi stanno sulla stessa riga: riga piu' densa,
    if len(ys) < 6: raise SystemExit("occhi non trovati: usa --eyes")
    hist = np.convolve(np.bincount(ys, minlength=R), np.ones(9), "same"); row = int(np.argmax(hist))
    k = np.abs(ys - row) < R * 0.04; ys, xx = ys[k], xx[k]
    xs_sorted = np.sort(np.unique(xx)); cut = xs_sorted[np.argmax(np.diff(xs_sorted))]   # poi il buco piu' largo tra le due macchie
    E2 = []
    for sel in (xx <= cut, xx > cut):
        if sel.sum() < 3: raise SystemExit("un occhio non trovato: usa --eyes")
        E2.append((xx[sel].mean() / R * span - span / 2 + cx, (R - ys[sel].mean()) / R * span - span / 2 + cz))
    bpy.data.objects.remove(cam)
    (scn.render.engine, scn.view_settings.view_transform, scn.render.film_transparent, scn.render.resolution_x,
     scn.render.resolution_y, scn.camera, scn.render.filepath) = keep
    for o in scn.objects: o.hide_render = False
E2 = sorted(E2)
gap = abs(E2[1][0] - E2[0][0]); r = a.eye_r or 0.2 * gap

# --- texture dell'occhio --------------------------------------------------------------------------
T = 512; yy, xx = np.mgrid[0:T, 0:T]; u = (xx + 0.5) / T - 0.5; v = (yy + 0.5) / T - 0.5; rr = np.hypot(u, v)
iris = hexrgb(a.iris); img = np.zeros((T, T, 4)); img[..., 3] = 1
img[..., :3] = np.array([0.84, 0.8, 0.68])                                       # bianco caldo, smorzato (non stacca dal viso)
ri, rp = 0.24, 0.1
ring = (rr < ri)
shade = (0.65 + 0.5 * rr / ri)[..., None] * iris                                 # iride piu' chiara al bordo
streak = 0.08 * np.sin(np.arctan2(v, u) * 22)[..., None]
img[..., :3] = np.where(ring[..., None], np.clip(shade * (1 + streak), 0, 1), img[..., :3])
img[..., :3] = np.where((np.abs(rr - ri) < 0.012)[..., None], iris * 0.35, img[..., :3])   # bordo scuro dell'iride
img[..., :3] = np.where((rr < rp)[..., None], np.array([0.03, 0.025, 0.02]), img[..., :3])
img[..., :3] = np.where((np.hypot(u - 0.08, v - 0.09) < 0.045)[..., None], 1.0, img[..., :3])  # riflesso
lid = v > 0.17 + 0.05 * (u / 0.5) ** 2                                           # palpebra superiore scura (v cresce verso l'alto)
img[..., :3] = np.where(lid[..., None], np.array([0.16, 0.09, 0.06]), img[..., :3])
os.makedirs(a.tex_dir, exist_ok=True)
tex_path = os.path.join(a.tex_dir, f"T_{a.name}_Occhi.png")
eim = bpy.data.images.new(f"T_{a.name}_Occhi", T, T); eim.pixels.foreach_set(img.astype(np.float32).ravel())
eim.filepath_raw = tex_path; eim.file_format = 'PNG'; eim.save()
eim.filepath = bpy.path.relpath(tex_path) if bpy.data.filepath else tex_path

emat = bpy.data.materials.get(f"M_{a.name}_Occhi") or bpy.data.materials.new(f"M_{a.name}_Occhi")
emat.use_nodes = True; ent = emat.node_tree; bsdf = ent.nodes.get("Principled BSDF")
tn = ent.nodes.new("ShaderNodeTexImage"); tn.image = eim; ent.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.22

# --- bulbi ----------------------------------------------------------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bvh = BVHTree.FromBMesh(bm0); bm0.free()
placed = []
for side, (ex, ez) in zip(("R", "L"), E2):                 # R = occhio destro della creatura (a sinistra nella vista frontale)
    o = mi @ Vector((ex, hlo[1] - 1.0, ez)); d = (mi.to_3x3() @ Vector((0, 1, 0))).normalized()
    hit, *_ = bvh.ray_cast(o, d)
    surf = mw @ hit if hit else Vector((ex, hlo[1], ez))
    ctr = surf + Vector((0, a.eye_depth * r, 0))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uvl].uv = (0.5 + 0.5 * l.vert.co.x, 0.5 + 0.5 * l.vert.co.z)   # proiezione frontale
    bmesh.ops.scale(bm, vec=(r, r * 0.8, r * 0.9), verts=bm.verts)
    em_ = bpy.data.meshes.new(f"{a.id}_Occhio_{side}"); bm.to_mesh(em_); bm.free(); em_.materials.append(emat)
    for p in em_.polygons: p.use_smooth = True
    eo = bpy.data.objects.new(f"{a.id}_Occhio_{side}", em_); scn.collection.objects.link(eo)
    eo.location = ctr                                     # non figlio del corpo: va negli export di LOD0, LOD1 e LOD2
    placed.append({"occhio": side, "centro": [round(float(x), 3) for x in ctr]})

# --- contorno piu' sottile sul viso ---------------------------------------------------------------
fc = np.array([(E2[0][0] + E2[1][0]) / 2, hlo[1], (E2[0][1] + E2[1][1]) / 2])
dist = np.linalg.norm((co - fc)[:, [0, 2]], axis=1); R0, R1 = 2.2 * gap, 3.4 * gap
t = np.clip((dist - R0) / (R1 - R0), 0, 1); t = t * t * (3 - 2 * t)
front = co[:, 1] < fc[1] + 2.5 * gap
w = np.where(front, a.outline_face + (1 - a.outline_face) * t, 1.0)
vg = ob.vertex_groups.get("Contorno_spessore") or ob.vertex_groups.new(name="Contorno_spessore")
for val in np.unique(np.round(w, 2)):
    vg.add([int(i) for i in np.nonzero(np.round(w, 2) == val)[0]], float(val), 'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=a.save)
print("RESULT " + json.dumps({"occhi": placed, "distanza_occhi_m": round(gap, 3), "raggio_occhio_m": round(r, 3),
                              "texture": tex_path.replace("\\", "/"), "vertici_viso_assottigliati": int((w < 0.99).sum())}))
