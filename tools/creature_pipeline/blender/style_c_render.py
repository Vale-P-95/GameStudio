"""Render di una creatura della pipeline nello stile approvato c (D-026): mondo 09 + resa 04 + inchiostro 08.

Uso: blender -b <id>.blend --python style_c_render.py -- <id> <cartella_out> [--calib calib.json] [--width 1600]
         [--emit-mask none|embers] [--hull 0.01]

Materiale della creatura (lo stesso schema di assets/art/environments/stillmere_test/scripts/02_style_variant.py, variante c):
- rampa morbida a tre toni dalla luce (Shader to RGB): ombra fredda con granulazione del pigmento, mezzotono = albedo cotta,
  luce calda;
- rim dorato leggero (pagina intera);
- contorno a inchiostro seppia #2B1D14 con inverted hull (Solidify a normali invertite, facce posteriori), spessore
  di default circa 1% dell'altezza;
- oro emissivo #D9A441 solo con --emit-mask embers (braci rosse dell'albedo, come il Bonnacon); default nessuno.
Post-process: grana di carta come unico passaggio di schermo.
Scrive <id>_c_34, <id>_c_laterale (sfondo neutro) e <id>_c_stillmere (palette di Stillmere: salvia, ocra canna, nebbia, fango).
La vista 3/4 usa la camera calibrata sul riferimento (--calib, json di calib.py) se c'e', altrimenti 56,7 gradi.
"""
import argparse, bpy, json, math, os, sys
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("id"); ap.add_argument("out")
ap.add_argument("--calib"); ap.add_argument("--width", type=int, default=1600)
ap.add_argument("--emit-mask", default="none"); ap.add_argument("--hull", type=float, default=None)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
scn = bpy.context.scene
ob = bpy.data.objects[a.id]

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
SAGE, REED, FOG, MUD = lin("#7E8F5A"), lin("#C9A961"), lin("#A7B8B4"), lin("#5A4A38")
PAPER, SEPIA, GOLD = lin("#F2E6CB"), lin("#2B1D14"), lin("#D9A441")

class NB:
    def __init__(self, mat):
        mat.use_nodes = True; self.nt = mat.node_tree; self.nt.nodes.clear(); self.L = self.nt.links
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
    def n(self, t): return self.nt.nodes.new(t)
    def link(self, x, y): self.L.new(x, y)
    def rgb(self, c):
        r = self.n("ShaderNodeRGB"); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def math(self, op, x, y=None, clamp=False):
        m = self.n("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
        for i, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: self.link(v, m.inputs[i])
        return m.outputs[0]
    def mix(self, fac, x, y, blend='MIX'):
        m = self.n("ShaderNodeMix"); m.data_type = 'RGBA'; m.blend_type = blend
        for s, v in ((m.inputs[0], fac), (m.inputs[6], x), (m.inputs[7], y)):
            if isinstance(v, (int, float)): s.default_value = v
            elif isinstance(v, tuple): s.default_value = (*v, 1)
            else: self.link(v, s)
        return m.outputs[2]
    def ramp(self, src, stops):
        r = self.n("ShaderNodeValToRGB"); el = r.color_ramp.elements
        while len(el) < len(stops): el.new(0.5)
        for e, (p, c) in zip(el, stops): e.position = p; e.color = (*c, 1)
        self.link(src, r.inputs[0]); return r.outputs[0]
    def bw(self, c):
        b = self.n("ShaderNodeRGBToBW"); self.link(c, b.inputs[0]); return b.outputs[0]
    def light(self):
        d = self.n("ShaderNodeBsdfDiffuse"); s = self.n("ShaderNodeShaderToRGB"); self.link(d.outputs[0], s.inputs[0]); return self.bw(s.outputs[0])
    def noise(self, scale, coords="Object", detail=4, rough=0.7):
        tc = self.n("ShaderNodeTexCoord"); nz = self.n("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = rough
        self.link(tc.outputs[coords], nz.inputs["Vector"]); return nz.outputs["Fac"]

def three_tone(nb, t, gran_scale):
    L = nb.light()
    shade = nb.mix(1.0, nb.mix(1.0, t, (0.58, 0.58, 0.6), 'MULTIPLY'), (0.86, 0.9, 1.0), 'MULTIPLY')
    shade = nb.mix(nb.math('MULTIPLY', nb.math('GREATER_THAN', nb.noise(gran_scale), 0.55), 0.45), shade,
                   nb.mix(1.0, shade, (0.8, 0.78, 0.8), 'MULTIPLY'))          # pigmento che si accumula nelle ombre
    lightc = nb.mix(1.0, t, (1.06, 1.02, 0.96), 'MULTIPLY')
    tw = nb.bw(nb.ramp(L, [(0.18, (0, 0, 0)), (0.30, (0.5, 0.5, 0.5)), (0.55, (0.5, 0.5, 0.5)), (0.7, (1, 1, 1))]))
    col = nb.mix(nb.math('MULTIPLY', tw, 2.0, clamp=True), shade, t)
    return nb.mix(nb.math('MULTIPLY', nb.math('SUBTRACT', tw, 0.5, clamp=True), 2.0), col, lightc)

# ------------------------------------------------------------------ materiale della creatura
src_mat = ob.active_material
alb = next(n.image for n in src_mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and
           ("_BC" in n.image.name or "basecolor" in n.image.name.lower()))
mat = bpy.data.materials.new("C_" + a.id); nb = NB(mat)
tx = nb.n("ShaderNodeTexImage"); tx.image = alb; t = tx.outputs["Color"]
height = ob.dimensions.z
col = three_tone(nb, t, 6.0 / max(height, 0.5))
lw = nb.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
col = nb.mix(nb.math('MULTIPLY', lw.outputs["Facing"], 0.3), col, GOLD)          # rim dorato: pagina intera
em = nb.n("ShaderNodeEmission"); nb.link(col, em.inputs["Color"]); last = em.outputs[0]
if a.emit_mask == "embers":
    sep = nb.n("ShaderNodeSeparateColor"); nb.link(t, sep.inputs[0])
    gr = nb.math('DIVIDE', sep.outputs[1], nb.math('ADD', sep.outputs[0], 0.0001))
    ember = nb.math('MULTIPLY', nb.math('MULTIPLY', nb.math('SUBTRACT', sep.outputs[0], 0.25), 4.0, clamp=True),
                    nb.math('MULTIPLY', nb.math('SUBTRACT', 0.14, gr), 20.0, clamp=True), clamp=True)
    ge = nb.n("ShaderNodeEmission"); ge.inputs["Color"].default_value = (*GOLD, 1); nb.link(nb.math('MULTIPLY', ember, 5.0), ge.inputs["Strength"])
    add = nb.n("ShaderNodeAddShader"); nb.link(last, add.inputs[0]); nb.link(ge.outputs[0], add.inputs[1]); last = add.outputs[0]
nb.link(last, nb.out.inputs[0])
ob.data.materials.clear(); ob.data.materials.append(mat)
hull = bpy.data.materials.new("Inchiostro_contorno"); hb = NB(hull)
he = hb.n("ShaderNodeEmission"); hb.link(hb.rgb(SEPIA), he.inputs["Color"]); hb.link(he.outputs[0], hb.out.inputs[0])
hull.use_backface_culling = True
ob.data.materials.append(hull)
sol = ob.modifiers.new("Contorno_inchiostro", 'SOLIDIFY'); sol.thickness = -(a.hull or 0.0095 * height); sol.offset = 1.0
sol.use_flip_normals = True; sol.use_rim = False; sol.material_offset = 1

# ------------------------------------------------------------------ luce, camera, compositor
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sd = bpy.data.lights.new("Sole", 'SUN'); sd.energy = 2.8; sd.color = (1.0, 0.9, 0.76); sd.angle = math.radians(6)
sun = bpy.data.objects.new("Sole", sd); scn.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(130))
scn.render.engine = 'BLENDER_EEVEE'; scn.eevee.taa_render_samples = 64
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'
scn.render.resolution_x, scn.render.resolution_y = a.width, int(a.width * 0.75)
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
center = (lo + hi) / 2; size = (hi - lo).length
cd = bpy.data.cameras.new("CamStile"); cam = bpy.data.objects.new("CamStile", cd); scn.collection.objects.link(cam); scn.camera = cam

def place(view):
    if view == "34" and a.calib:
        c = json.load(open(a.calib)); cd.lens = c["lens"]; tgt = Vector(c["target"])
        az, el, d = math.radians(c["az"]), math.radians(c["el"]), c["dist"]
        scn.render.resolution_y = int(a.width * c["res"][1] / c["res"][0])
        cam.location = tgt + Vector((d * math.sin(az) * math.cos(el), -d * math.cos(az) * math.cos(el), d * math.sin(el)))
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', math.radians(c["roll"]))
        return
    cd.lens = 62.5; scn.render.resolution_y = int(a.width * 0.75)
    az, el = (math.radians(56.7), math.radians(6.25)) if view == "34" else (math.radians(90), math.radians(3))
    dist = size * 0.62 / math.tan(math.atan(cd.sensor_width / 2 / cd.lens))
    cam.location = center + dist * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()

def world(top, horizon, strength=1.0):
    w = bpy.data.worlds.new("Fondo"); scn.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*horizon, 1); el[1].position, el[1].color = 0.5, (*top, 1)
    nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], o_.inputs[0])

def compositor(mist_col=None):
    ng = bpy.data.node_groups.new("Carta", "CompositorNodeTree"); scn.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers"); go = ng.nodes.new("NodeGroupOutput"); last = rl.outputs["Image"]
    if mist_col:
        bpy.context.view_layer.use_pass_mist = True
        mx = ng.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*mist_col, 1)
        mr = ng.nodes.new("ShaderNodeMapRange"); mr.inputs[4].default_value = 0.85
        ng.links.new(rl.outputs["Mist"], mr.inputs[0]); ng.links.new(mr.outputs[0], mx.inputs[0]); ng.links.new(last, mx.inputs[6]); last = mx.outputs[2]
    ic = ng.nodes.new("CompositorNodeImageCoordinates"); ng.links.new(rl.outputs["Image"], ic.inputs[0])
    nz = ng.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.75
    ng.links.new(ic.outputs[0], nz.inputs["Vector"])
    g = ng.nodes.new("ShaderNodeMapRange"); g.inputs[1].default_value = 0.35; g.inputs[2].default_value = 0.65; g.inputs[3].default_value = 0.9; g.inputs[4].default_value = 1.03
    ng.links.new(nz.outputs["Fac"], g.inputs[0])
    mul = ng.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    ng.links.new(last, mul.inputs[6]); ng.links.new(g.outputs[0], mul.inputs[7]); ng.links.new(mul.outputs[2], go.inputs[0])

os.makedirs(a.out, exist_ok=True)
files = []
world((0.62, 0.61, 0.58), (0.7, 0.69, 0.66), 1.0); compositor()                    # sfondo neutro
for view in ("34", "laterale"):
    place(view); scn.render.filepath = os.path.join(a.out, f"{a.id}_c_{view}.png"); bpy.ops.render.render(write_still=True); files.append(scn.render.filepath)

# palette di Stillmere: prato salvia con fango, qualche canna ocra, nebbia
import bmesh, random
random.seed(1)
R = max(size * 3, 8)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=R * 4, segments=64)
me = bpy.data.meshes.new("Prato"); bm.to_mesh(me); bm.free(); gr = bpy.data.objects.new("Prato", me); scn.collection.objects.link(gr)
gm = bpy.data.materials.new("C_prato"); g = NB(gm)
z = g.noise(0.25 / max(height, 0.5), "Object", 3, 0.5)
gt = g.mix(g.ramp(z, [(0.46, (0, 0, 0)), (0.56, (1, 1, 1))]), SAGE, MUD)
ge = g.n("ShaderNodeEmission"); g.link(three_tone(g, gt, 3.0), ge.inputs["Color"]); g.link(ge.outputs[0], g.out.inputs[0])
me.materials.append(gm)
bm = bmesh.new()
for k in range(260):                                                                 # canne a carte, dietro la creatura
    ang = random.uniform(-0.9, 0.9) + math.pi / 2 + math.radians(56.7); r = random.uniform(size * 0.9, size * 3.0)
    x, y = center.x + r * math.cos(ang) * 0.9, center.y + r * math.sin(ang); h = random.uniform(1.4, 2.4) * max(1.0, height / 1.6)
    w = 0.02 * h; v = [bm.verts.new(p) for p in ((x - w, y, 0), (x + w, y, 0), (x + w * 0.3, y, h), (x - w * 0.3, y, h))]
    bm.faces.new(v)
me = bpy.data.meshes.new("Canne"); bm.to_mesh(me); bm.free(); rd = bpy.data.objects.new("Canne", me); scn.collection.objects.link(rd)
rm = bpy.data.materials.new("C_canne"); r_ = NB(rm); re = r_.n("ShaderNodeEmission"); r_.link(three_tone(r_, r_.rgb(REED), 2.0), re.inputs["Color"])
r_.link(re.outputs[0], r_.out.inputs[0]); me.materials.append(rm)
world(tuple(0.5 * x + 0.5 * y for x, y in zip(FOG, PAPER)), tuple(x * 1.05 for x in FOG), 1.0)
scn.world.mist_settings.start, scn.world.mist_settings.depth = size * 0.8, size * 6
compositor(tuple(0.55 * x + 0.45 * y for x, y in zip(FOG, PAPER)))
place("34"); scn.render.filepath = os.path.join(a.out, f"{a.id}_c_stillmere.png"); bpy.ops.render.render(write_still=True); files.append(scn.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, f"{a.id}_stile_c.blend"), copy=True)
print("RESULT " + json.dumps({"ok": True, "files": [f.replace("\\", "/") for f in files]}))
