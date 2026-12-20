"""Prova dei 4 stili scelti (04 acquerello da fiaba, 05 incisione da bestiario, 08 inchiostro vivo, 09 diorama)
sul Bonnacon rifinito (workflow B: low poly con texture cotte).

Uso: blender -b <bonnacon_B.blend> --python 20_style_tests.py -- <stile> <cartella_render> [risoluzione]
     stile = 04 | 05 | 08 | 09
Aggiunge prato, colline, monti e cielo, applica il look (shader EEVEE con Shader to RGB, Freestyle per i contorni,
compositor), salva bonnacon_style_<stile>.blend nella cartella dei render e fa il render 3/4.
La creatura legge la sua albedo cotta (T_Bonnacon_B_basecolor): criniera, carbonizzato e braci sono maschere
ricavate dall'albedo, quindi le stesse si possono rifare in uno shader di Godot.
Le tecniche sono scelte per Godot: tratteggio e grana in spazio schermo, luce quantizzata, contorni di silhouette.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:]
STYLE, OUT = argv[0], argv[1]
RES = int(argv[2]) if len(argv) > 2 else 1200
random.seed(3)
scn = bpy.context.scene
CREATURE = "Bonnacon"
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and o.name != CREATURE):
        bpy.data.objects.remove(o)
ALB = [n.image for n in bpy.data.objects[CREATURE].active_material.node_tree.nodes
       if n.type == "TEX_IMAGE" and n.image and ("_BC" in n.image.name or "basecolor" in n.image.name.lower())][0]

ENV = bpy.data.collections.new("Ambiente"); scn.collection.children.link(ENV)

def mesh_obj(name, bm, coll=ENV):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob

# ------------------------------------------------------------------ camera (3/4 dal davanti-destra) e direzioni di vista
AZ, EL, DIST = math.radians(50), math.radians(4), 6.4
TARGET = Vector((0.0, -0.2, 1.05))
VIEW = Vector((-math.sin(AZ), math.cos(AZ), 0.0))     # dalla camera verso la creatura, sul piano
SIDE = Vector((math.cos(AZ), math.sin(AZ), 0.0))      # destra dello schermo
cd = bpy.data.cameras.new("CamStile"); cd.lens = 40
CAM = bpy.data.objects.new("CamStile", cd); scn.collection.objects.link(CAM); scn.camera = CAM
CAM.location = TARGET + Vector((DIST * math.sin(AZ) * math.cos(EL), -DIST * math.cos(AZ) * math.cos(EL), DIST * math.sin(EL)))
CAM.rotation_euler = (TARGET - CAM.location).to_track_quat('-Z', 'Y').to_euler()
CAM.rotation_euler.x += math.radians(3)              # orizzonte un po' piu' basso: piu' cielo sopra i monti

DETAIL = bpy.data.collections.new("Dettagli"); ENV.children.link(DETAIL)   # erba e fiori: niente contorni Freestyle

def ground_h(x, y):
    p = Vector((x, y, 0.0)) - TARGET
    fwd = p.dot(VIEW)                                 # distanza davanti alla camera, oltre la creatura
    fade = min(1.0, max(0.0, (math.hypot(x, y) - 4.0) / 12.0))
    hills = 2.2 * noise.noise(Vector((x / 18, y / 18, 0.3))) + 1.2 + max(0.0, fwd - 10.0) * 0.06
    return fade * hills + 0.04 * noise.noise(Vector((x / 2, y / 2, 1.7)))

# prato con colline (piatto sotto la creatura, sale verso l'orizzonte)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=160, y_segments=160, size=70)
for v in bm.verts:
    v.co.z = ground_h(v.co.x, v.co.y)
GROUND = mesh_obj("Prato", bm)

# monti lontani, disposti lungo la direzione di vista
MOUNTAINS = []
for i, (fwd, off, sx, sz) in enumerate([(130, -75, 45, 34), (150, -20, 55, 48), (125, 35, 38, 30), (160, 85, 52, 42), (140, 140, 45, 36)]):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts:
        k = 1.0 - 0.55 * max(0.0, v.co.z)                         # piu' stretti in alto: profilo da monte
        v.co.x *= sx * k; v.co.y *= sx * 0.7 * k; v.co.z *= sz
        v.co.z += 0.10 * sz * noise.noise(v.co * 0.08)
    c = TARGET + VIEW * fwd + SIDE * off
    bmesh.ops.translate(bm, vec=(c.x, c.y, -4), verts=bm.verts)
    MOUNTAINS.append(mesh_obj("Monte", bm))

# fili d'erba sottili (piu' alti verso la camera) e fiori
bm = bmesh.new()
for k in range(14000):
    r = 0.9 + 14 * math.sqrt(random.random()); a = random.uniform(-math.pi, math.pi)
    x, y = r * math.cos(a), r * math.sin(a) - 0.5
    if abs(x) < 0.7 and -1.6 < y < 1.5:
        continue
    near = max(0.0, 1.0 - (Vector((x, y, 0)) - CAM.location).length / 8.0)
    z = ground_h(x, y); h = random.uniform(0.08, 0.22) * (1.0 + 0.8 * near)
    ang = random.uniform(0, math.pi * 2); lean = random.uniform(-0.06, 0.06)
    dx, dy = math.cos(ang) * 0.012, math.sin(ang) * 0.012
    v1 = bm.verts.new((x - dx, y - dy, z - 0.01)); v2 = bm.verts.new((x + dx, y + dy, z - 0.01))
    v3 = bm.verts.new((x + lean, y + lean * 0.5, z + h))
    bm.faces.new((v1, v2, v3))
GRASS = mesh_obj("Erba", bm, DETAIL)
bm = bmesh.new()
for k in range(220):
    r = 1.2 + 11 * math.sqrt(random.random()); a = random.uniform(-math.pi, math.pi)
    x, y = r * math.cos(a), r * math.sin(a) - 1.5
    if abs(x) < 0.8 and -2.0 < y < 1.6:
        continue
    tmp = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(0.025, 0.04))
    bmesh.ops.translate(bm, vec=(x, y, ground_h(x, y) + random.uniform(0.12, 0.2)), verts=tmp["verts"])
FLOWERS = mesh_obj("Fiori", bm, DETAIL)

sun_d = bpy.data.lights.new("Sole", 'SUN'); sun_d.angle = math.radians(6)
SUN = bpy.data.objects.new("Sole", sun_d); scn.collection.objects.link(SUN)
SUN.rotation_euler = (math.radians(52), 0, math.radians(150))   # luce calda alta, da davanti-sinistra

scn.render.engine = 'BLENDER_EEVEE'
scn.render.resolution_x = scn.render.resolution_y = RES
scn.eevee.taa_render_samples = 64
scn.render.film_transparent = False

# ------------------------------------------------------------------ helper per i nodi
class NB:
    def __init__(self, mat):
        mat.use_nodes = True
        self.nt = mat.node_tree; self.nt.nodes.clear(); self.L = self.nt.links
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
    def n(self, t, **kw):
        node = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(node, k, v)
        return node
    def link(self, a, b): self.L.new(a, b)
    def val(self, v):
        node = self.n("ShaderNodeValue"); node.outputs[0].default_value = v; return node.outputs[0]
    def rgb(self, c):
        node = self.n("ShaderNodeRGB"); node.outputs[0].default_value = (*c, 1); return node.outputs[0]
    def math(self, op, a, b=None, clamp=False):
        node = self.n("ShaderNodeMath", operation=op); node.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): node.inputs[i].default_value = x
            else: self.link(x, node.inputs[i])
        return node.outputs[0]
    def mix(self, fac, a, b, blend='MIX'):
        node = self.n("ShaderNodeMix", data_type='RGBA', blend_type=blend)
        for sock, x in ((node.inputs[0], fac), (node.inputs[6], a), (node.inputs[7], b)):
            if isinstance(x, (int, float)): sock.default_value = x
            elif isinstance(x, tuple): sock.default_value = (*x, 1)
            else: self.link(x, sock)
        return node.outputs[2]
    def ramp(self, src, stops, interp='LINEAR'):
        r = self.n("ShaderNodeValToRGB"); r.color_ramp.interpolation = interp
        el = r.color_ramp.elements
        while len(el) > len(stops): el.remove(el[-1])
        while len(el) < len(stops): el.new(0.5)
        for e, (p, c) in zip(el, stops):
            e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        self.link(src, r.inputs[0]); return r.outputs[0]
    def light(self):
        """Luce diffusa (sole + cielo) come valore 0..1: Shader to RGB, solo EEVEE."""
        dif = self.n("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (1, 1, 1, 1)
        s2r = self.n("ShaderNodeShaderToRGB"); self.link(dif.outputs[0], s2r.inputs[0])
        bw = self.n("ShaderNodeRGBToBW"); self.link(s2r.outputs[0], bw.inputs[0])
        return bw.outputs[0]
    def window(self):
        tc = self.n("ShaderNodeTexCoord"); return tc.outputs["Window"]
    def obj_coords(self):
        tc = self.n("ShaderNodeTexCoord"); return tc.outputs["Object"]
    def noise(self, vec, scale, detail=3, rough=0.5):
        nz = self.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = rough
        if vec is not None: self.link(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]
    def hatch(self, angle_deg, period_px, wobble=0.0):
        """Bande di tratteggio in spazio schermo: restituisce l'onda 0..1 (1 = centro della linea)."""
        mp = self.n("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (RES / period_px, RES / period_px, 1)
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(angle_deg))
        self.link(self.window(), mp.inputs["Vector"])
        wv = self.n("ShaderNodeTexWave", wave_type='BANDS', bands_direction='X', wave_profile='SIN')
        wv.inputs["Scale"].default_value = 1.0
        wv.inputs["Distortion"].default_value = wobble
        wv.inputs["Detail"].default_value = 1.0
        self.link(mp.outputs[0], wv.inputs["Vector"])
        return wv.outputs["Fac"]
    def emit_out(self, col, strength=1.0):
        em = self.n("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
        self.link(col, em.inputs["Color"]); self.link(em.outputs[0], self.out.inputs[0])
        return em

# colori di base dell'ambiente (tinte dei concept); la creatura usa la sua albedo cotta
TINTS = {"Prato": (0.42, 0.50, 0.22), "Erba": (0.50, 0.58, 0.25), "Fiori": (0.95, 0.93, 0.85), "Monte": (0.55, 0.58, 0.68)}

def albedo(nb):
    tx = nb.n("ShaderNodeTexImage"); tx.image = ALB
    return tx.outputs["Color"]

def masks(nb, alb):
    """Maschere dall'albedo: criniera (chiara e calda), carbonizzato (molto scuro), braci (rosso acceso)."""
    sep = nb.n("ShaderNodeSeparateColor"); nb.link(alb, sep.inputs[0])
    r, g, b = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    lum = nb.math('ADD', nb.math('MULTIPLY', r, 0.3), nb.math('ADD', nb.math('MULTIPLY', g, 0.59), nb.math('MULTIPLY', b, 0.11)))
    gr = nb.math('DIVIDE', g, nb.math('ADD', r, 0.0001))           # criniera: piu' gialla (G/R alto) e non scura
    mane = nb.mix(1.0, nb.ramp(gr, [(0.55, (0, 0, 0)), (0.62, (1, 1, 1))]), nb.ramp(lum, [(0.12, (0, 0, 0)), (0.2, (1, 1, 1))]), 'MULTIPLY')
    char = nb.ramp(lum, [(0.035, (1, 1, 1)), (0.07, (0, 0, 0))])
    # braci: rosso acceso quasi senza verde (G/R < 0.1) e luminoso; il corpo arancio ha G/R 0.2-0.5
    ember = nb.math('MULTIPLY', nb.math('MULTIPLY', nb.math('SUBTRACT', r, 0.25), 4.0, clamp=True),
                    nb.math('MULTIPLY', nb.math('SUBTRACT', 0.14, gr), 20.0, clamp=True), clamp=True)
    bw = lambda c: (lambda n_: (nb.link(c, n_.inputs[0]), n_.outputs[0])[1])(nb.n("ShaderNodeRGBToBW"))
    return bw(mane), bw(char), ember, lum

def tint(nb, name):
    if name == CREATURE:
        return albedo(nb)
    return nb.rgb(TINTS["Monte"] if name.startswith("Monte") else TINTS[name])

def scale(nb, c, k):                      # colore * k
    return nb.mix(1.0, c, (k, k, k), 'MULTIPLY')

def toward(nb, c, k, target):              # avvicina il colore a target di k
    return nb.mix(k, c, target)

def assign(obj_name, mat):
    ob = bpy.data.objects[obj_name]
    ob.data.materials.clear(); ob.data.materials.append(mat)

def objects_for_style():
    return [CREATURE, "Prato", "Erba", "Fiori"] + [m.name for m in MOUNTAINS]

def world_gradient(stops, strength=1.0):
    w = bpy.data.worlds.new("Cielo"); scn.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
    while len(el) < len(stops): el.new(0.5)
    for e, (p, c) in zip(el, stops): e.position = p; e.color = (*c, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs[2], r.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    cl = nt.nodes.new("ShaderNodeValToRGB"); cl.color_ramp.elements[0].position = 0.45; cl.color_ramp.elements[1].position = 0.62
    nt.links.new(nz.outputs["Fac"], cl.inputs[0])
    hm = nt.nodes.new("ShaderNodeMapRange"); hm.inputs[1].default_value = 0.03; hm.inputs[2].default_value = 0.2
    nt.links.new(sep.outputs[2], hm.inputs[0])
    hz = nt.nodes.new("ShaderNodeMath"); hz.operation = 'MULTIPLY'; hz.use_clamp = True   # nuvole solo sopra l'orizzonte
    nt.links.new(cl.outputs[0], hz.inputs[0]); nt.links.new(hm.outputs[0], hz.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.75
    nt.links.new(hz.outputs[0], m2.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (1.0, 0.99, 0.96, 1)
    nt.links.new(m2.outputs[0], mx.inputs[0]); nt.links.new(r.outputs[0], mx.inputs[6])
    nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])

def freestyle(color, thickness, crease=135, alpha=1.0):
    scn.render.use_freestyle = True
    scn.render.line_thickness_mode = 'ABSOLUTE'; scn.render.line_thickness = 1.0
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(crease)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("Linee")
    ls.select_by_visibility = True; ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
    ls.select_by_collection = True; ls.collection = DETAIL; ls.collection_negation = 'EXCLUSIVE'
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("Linea")
    st = ls.linestyle; st.color = color; st.thickness = thickness; st.alpha = alpha
    st.caps = 'ROUND'
    return ls

def compositor(build):
    ng = bpy.data.node_groups.new("Composito_" + STYLE, "CompositorNodeTree")
    scn.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers"); go = ng.nodes.new("NodeGroupOutput")
    last = build(ng, rl.outputs["Image"])
    ng.links.new(last, go.inputs[0])

def glare(ng, img, threshold=1.0, strength=0.6, size=0.5):
    gl = ng.nodes.new("CompositorNodeGlare")
    try: gl.glare_type = 'BLOOM'
    except Exception: pass
    for k, v in (("Type", 'Bloom'), ("Threshold", threshold), ("Strength", strength), ("Size", size)):
        if k in gl.inputs:
            try: gl.inputs[k].default_value = v
            except Exception: pass
    ng.links.new(img, gl.inputs[0]); return gl.outputs[0]

def add_emission(nb, base_em, col, strength_socket):
    add = nb.n("ShaderNodeEmission"); add.inputs["Color"].default_value = (*col, 1)
    nb.link(strength_socket, add.inputs["Strength"])
    sh = nb.n("ShaderNodeAddShader"); nb.link(base_em.outputs[0], sh.inputs[0]); nb.link(add.outputs[0], sh.inputs[1])
    nb.link(sh.outputs[0], nb.out.inputs[0])

# ------------------------------------------------------------------ 04 acquerello da fiaba
def style_04():
    scn.view_settings.view_transform = 'Standard'
    SUN.data.energy = 3.5; SUN.data.color = (1.0, 0.92, 0.82)
    world_gradient([(0.0, (0.98, 0.90, 0.82)), (0.55, (0.96, 0.86, 0.84)), (1.0, (0.70, 0.80, 0.92))], 0.9)
    for name in objects_for_style():
        mat = bpy.data.materials.new(f"S04_{name}"); nb = NB(mat)
        t = tint(nb, name)
        pastel = toward(nb, t, 0.14, (1.0, 0.97, 0.93))                       # pigmento diluito
        shade = nb.mix(1.0, scale(nb, t, 0.62), (0.92, 0.82, 1.0), 'MULTIPLY')  # ombra piu' fredda e violacea
        Lq = nb.ramp(nb.light(), [(0.22, (0, 0, 0)), (0.52, (1, 1, 1))])        # due toni morbidi
        col = nb.mix(Lq, shade, pastel)
        bloom = nb.noise(nb.obj_coords(), 2.5, 4, 0.6)                         # fioriture del colore
        col = nb.mix(nb.math('MULTIPLY', bloom, 0.35), col, scale(nb, t, 0.85), 'MULTIPLY')
        if name == CREATURE:
            mane, char, ember, _ = masks(nb, t)
            col = nb.mix(nb.math('MULTIPLY', char, 0.7), col, (0.26, 0.20, 0.19))
            col = nb.mix(ember, col, (1.0, 0.45, 0.2))
        if name.startswith("Monte"):
            col = toward(nb, col, 0.55, (0.86, 0.84, 0.92))                    # prospettiva aerea
        grain = nb.noise(nb.window(), 420.0, 2, 0.6)                           # grana della carta in spazio schermo
        col = nb.mix(0.18, col, nb.ramp(grain, [(0.3, (0.8, 0.8, 0.8)), (0.7, (1, 1, 1))]), 'MULTIPLY')
        nb.emit_out(col)
        assign(name, mat)
    freestyle((0.35, 0.25, 0.2), 1.4, crease=120, alpha=0.5)
    def build(ng, img):
        kw = ng.nodes.new("CompositorNodeKuwahara")
        for k, v in (("Size", 4), ("Uniformity", 4), ("Sharpness", 0.5), ("Eccentricity", 1.0)):
            if k in kw.inputs: kw.inputs[k].default_value = v
        ng.links.new(img, kw.inputs[0])
        return kw.outputs[0]
    compositor(build)

# ------------------------------------------------------------------ 05 incisione da bestiario antico
PARCH = (0.90, 0.83, 0.66)
INK = (0.16, 0.11, 0.07)

def hatch_ink(nb, L, layers, line_w=0.55, wobble=0.0):
    """layers: lista di (angolo, periodo_px, soglia di luce sotto cui compare la serie)."""
    ink = None
    for ang, per, thr in layers:
        wave = nb.hatch(ang, per, wobble)
        dark = nb.math('SUBTRACT', thr, L, clamp=True)
        width = nb.math('MULTIPLY', nb.math('DIVIDE', dark, thr), line_w)
        line = nb.math('GREATER_THAN', wave, nb.math('SUBTRACT', 1.0, width))
        ink = line if ink is None else nb.math('MAXIMUM', ink, line)
    return ink

def style_05():
    scn.view_settings.view_transform = 'Standard'
    SUN.data.energy = 4.0; SUN.data.color = (1, 0.97, 0.9)
    world_gradient([(0.0, (0.92, 0.86, 0.72)), (1.0, (0.80, 0.82, 0.80))], 0.8)
    for name in objects_for_style():
        mat = bpy.data.materials.new(f"S05_{name}"); nb = NB(mat)
        t = tint(nb, name)
        wash = toward(nb, t, 0.50, PARCH)                                      # velatura tenue sul tono pergamena
        L = nb.light()
        col = nb.mix(nb.ramp(L, [(0.1, (0, 0, 0)), (0.8, (1, 1, 1))]), scale(nb, wash, 0.8), wash)
        if name == CREATURE:
            mane, char, ember, lum = masks(nb, t)
            L = nb.math('MULTIPLY', L, nb.math('ADD', 0.35, nb.math('MULTIPLY', lum, 1.3)))   # i toni scuri dell'albedo si tratteggiano
        if name.startswith("Monte"):
            col = toward(nb, col, 0.5, PARCH)
            ink = hatch_ink(nb, L, [(-30, 9, 0.45)], 0.4)
        elif name == "Prato":
            ink = hatch_ink(nb, L, [(45, 7, 0.4)], 0.45)               # prato: una sola serie, solo nelle ombre
        else:
            ink = hatch_ink(nb, L, [(45, 6, 0.75), (-45, 6, 0.45), (0, 5, 0.2)], 0.6)
        col = nb.mix(ink, col, INK)
        if name == CREATURE:
            col = nb.mix(ember, col, (0.85, 0.3, 0.1))
        nb.emit_out(col)
        assign(name, mat)
    freestyle(INK + (), 2.0, crease=120)
    compositor(lambda ng, img: img)

# ------------------------------------------------------------------ 08 inchiostro vivo (seppia e nero su pergamena, oro sulle braci)
SEPIA = (0.24, 0.15, 0.08)
GOLD = (1.0, 0.72, 0.22)

def style_08():
    scn.view_settings.view_transform = 'Standard'
    SUN.data.energy = 4.0; SUN.data.color = (1, 0.95, 0.85)
    world_gradient([(0.0, (0.95, 0.90, 0.78)), (1.0, (0.97, 0.93, 0.82))], 0.8)
    for name in objects_for_style():
        mat = bpy.data.materials.new(f"S08_{name}"); nb = NB(mat)
        t = tint(nb, name)
        sep_wash = toward(nb, t, 0.45, PARCH)                                 # colore del soggetto velato di pergamena
        L = nb.light()
        if name == CREATURE:
            L = nb.math('MULTIPLY', L, 0.55)                                # sulla creatura la luce satura: la riporto nei toni medi
        brush = nb.noise(nb.obj_coords(), 4.0, 5, 0.65)                     # pennellate: luce disturbata
        Lb = nb.math('ADD', L, nb.math('MULTIPLY', nb.math('SUBTRACT', brush, 0.5), 0.35))
        ramp = nb.ramp(Lb, [(0.18, (0, 0, 0)), (0.32, (0.33, 0.33, 0.33)), (0.55, (0.66, 0.66, 0.66)), (0.9, (1, 1, 1))], 'CONSTANT')
        col = nb.mix(ramp, nb.mix(0.5, scale(nb, t, 0.35), SEPIA), sep_wash)
        col = nb.mix(nb.math('GREATER_THAN', Lb, 0.9), col, PARCH)
        if name == CREATURE:
            mane, char, ember, _ = masks(nb, t)
            col = nb.mix(nb.math('MULTIPLY', mane, 0.55), col, (0.95, 0.80, 0.45))   # criniera dorata
            col = nb.mix(nb.math('MULTIPLY', mane, nb.math('GREATER_THAN', L, 0.75)), col, GOLD)
            col = nb.mix(nb.math('GREATER_THAN', char, 0.5), col, (0.07, 0.05, 0.04))
        if name.startswith("Monte"):
            col = toward(nb, col, 0.6, PARCH)
        else:
            ink = hatch_ink(nb, Lb, [(60, 7, 0.5)], 0.55, wobble=2.5)
            col = nb.mix(ink, col, SEPIA)
        em = nb.emit_out(col)
        if name == CREATURE:
            add_emission(nb, em, GOLD, nb.math('MULTIPLY', ember, 6.0))        # braci in oro: fanno bloom
        assign(name, mat)
    freestyle((0.08, 0.05, 0.03), 2.6, crease=110)
    compositor(lambda ng, img: glare(ng, img, 1.0, 0.6, 0.5))

# ------------------------------------------------------------------ 09 diorama in miniatura (argilla, tilt-shift)
def style_09():
    scn.view_settings.view_transform = 'AgX'
    try: scn.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    scn.eevee.use_raytracing = True
    SUN.data.energy = 4.5; SUN.data.color = (1.0, 0.86, 0.68); SUN.data.angle = math.radians(12)
    world_gradient([(0.0, (0.85, 0.80, 0.72)), (0.6, (0.62, 0.74, 0.90)), (1.0, (0.45, 0.62, 0.88))], 1.0)
    clay = {"Prato": (0.30, 0.45, 0.14), "Erba": (0.36, 0.55, 0.16), "Fiori": (0.95, 0.90, 0.95)}
    for name in objects_for_style():
        mat = bpy.data.materials.new(f"S09_{name}"); nb = NB(mat)
        bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bs.outputs[0], nb.out.inputs[0])
        if name == CREATURE:
            t = albedo(nb)
            mane, char, ember, _ = masks(nb, t)
            # argilla dipinta: albedo semplificata (meno dettaglio, piu' saturazione)
            hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 1.25; hsv.inputs["Value"].default_value = 1.05
            nb.link(t, hsv.inputs["Color"]); col = hsv.outputs[0]
            bs.inputs["Emission Color"].default_value = (1.0, 0.35, 0.08, 1)
            nb.link(nb.math('MULTIPLY', ember, 8.0), bs.inputs["Emission Strength"])
        else:
            c = clay.get(name, (0.45, 0.52, 0.42))
            var = nb.noise(nb.obj_coords(), 3.0, 3, 0.5)
            col = nb.mix(nb.math('MULTIPLY', var, 0.3), c, tuple(x * 0.75 for x in c))
        nb.link(col, bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.85 if name in ("Prato", "Erba") else 0.55
        bs.inputs["Subsurface Weight"].default_value = 0.15 if name == CREATURE else 0.0
        bs.inputs["Subsurface Radius"].default_value = (0.05, 0.03, 0.02)
        if name.startswith("Monte"):
            bs.inputs["Roughness"].default_value = 0.9
        bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.01
        nb.link(nb.noise(nb.obj_coords(), 40.0 if name != "Prato" else 120.0, 4, 0.6), bump.inputs["Height"])   # impronte dell'argilla
        if name == CREATURE:
            nm = [n for n in bpy.data.objects[CREATURE].active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and ("_N." in n.image.name or n.image.name.endswith("_N") or "normal" in n.image.name.lower())]
            if nm:
                tx = nb.n("ShaderNodeTexImage"); tx.image = nm[0].image; tx.image.colorspace_settings.name = 'Non-Color'
                nmap = nb.n("ShaderNodeNormalMap"); nb.link(tx.outputs["Color"], nmap.inputs["Color"]); nb.link(nmap.outputs[0], bump.inputs["Normal"])
        nb.link(bump.outputs[0], bs.inputs["Normal"])
        assign(name, mat)
    CAM.data.dof.use_dof = True                                                # tilt-shift: fuoco cortissimo sulla creatura
    CAM.data.dof.focus_distance = (CAM.location - TARGET).length
    CAM.data.dof.aperture_fstop = 0.35
    scn.render.use_freestyle = False
    compositor(lambda ng, img: img)

{"04": style_04, "05": style_05, "08": style_08, "09": style_09}[STYLE]()
os.makedirs(OUT, exist_ok=True)
scn.render.filepath = os.path.join(OUT, f"bonnacon_stile_{STYLE}.png")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"bonnacon_style_{STYLE}.blend"), copy=True)
bpy.ops.render.render(write_still=True)
print("FATTO", STYLE)
