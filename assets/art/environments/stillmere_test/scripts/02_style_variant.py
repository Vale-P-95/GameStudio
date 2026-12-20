"""Tre varianti di stile sulla stessa scena di Stillmere, stessa camera e stessa luce.

Uso: blender -b stillmere_base.blend --python 02_style_variant.py -- <a|b|c> <cartella_out> [larghezza] [cut]
  a = 09 diorama: materiali morbidi tipo argilla dipinta, senza tilt-shift
  b = 05 incisione: tratteggio in spazio oggetto (stabile in movimento), contorni bruni, pergamena colorata a mano
  c = miscela dell'art direction: mondo 09 con la resa leggera del 04 (rampa a tre toni, pigmento nelle ombre,
      grana di carta come unico passaggio di post-process), contorno a inchiostro 08 con inverted hull su creatura,
      figura e pietra da studiare, braci del Bonnacon come unico emissivo in oro d'inchiostro
  cut (solo con c) = prova della pagina tagliata: zampe posteriori bianco carta con bordo strappato e cucitura
Comune a tutte: nebbia fatta col valore (passaggio Mist nel compositor, come la nebbia di profondita' di Godot),
niente volumetrica; sole basso e caldo nella nebbia, cielo coperto chiaro. La nebbia volumetrica creata da
scene_mood (skill blender-weather-fx) viene spenta. Salva stillmere_<variante>.blend e il render .png.
"""
import bpy, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
VAR, OUT = argv[0], argv[1]
W = int(argv[2]) if len(argv) > 2 else 1920
CUT = len(argv) > 3 and argv[3] == "cut"
scn = bpy.context.scene
TAG = VAR + ("_taglio" if CUT else "")

def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

# palette: Stillmere e spina dorsale comune (art-direction.md, sezione 3)
SAGE, REED, FOG, MUD = lin("#7E8F5A"), lin("#C9A961"), lin("#A7B8B4"), lin("#5A4A38")
PAPER, CUTW, SEPIA, GOLD = lin("#F2E6CB"), lin("#F7F3EA"), lin("#2B1D14"), lin("#D9A441")
STONE, COAT, WATER = lin("#8E8A7E"), lin("#CDBF9E"), lin("#6F8580")
TINT = {"terreno": SAGE, "colline": lin("#7F9180"), "torre": lin("#6E6A62"), "rudere": STONE, "interagibile": lin("#9A9486"),
        "rocce": lin("#857F72"), "canne": REED, "erba": lin("#8E9D5E"), "figura": COAT, "acqua": WATER}

# ------------------------------------------------------------------ luce e cielo comuni
for o in list(bpy.data.objects):
    if o.name.startswith("ENV_Mood") or (o.type == 'LIGHT'):
        bpy.data.objects.remove(o)
SUN_DIR = Vector((-0.55, 0.83, 0.16)).normalized()          # da davanti-sinistra, 9 gradi: sole basso nella nebbia
sd = bpy.data.lights.new("Sole_nebbia", 'SUN'); sd.energy = 2.6; sd.color = (1.0, 0.86, 0.68); sd.angle = math.radians(8)
SUN = bpy.data.objects.new("Sole_nebbia", sd); scn.collection.objects.link(SUN)
SUN.rotation_euler = (-SUN_DIR).to_track_quat('-Z', 'Y').to_euler()

w = bpy.data.worlds.new("Cielo_coperto"); scn.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
el[0].position, el[0].color = 0.0, (*[x * 1.05 for x in FOG], 1)
el[1].position, el[1].color = 0.45, (*[0.5 * a + 0.5 * b for a, b in zip(PAPER, FOG)], 1)
nt.links.new(sep.outputs[2], ramp.inputs[0])
dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = SUN_DIR
nt.links.new(tc.outputs["Generated"], dot.inputs[0])
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 40; pw.use_clamp = True
mx0 = nt.nodes.new("ShaderNodeMath"); mx0.operation = 'MAXIMUM'; mx0.inputs[1].default_value = 0.0
nt.links.new(dot.outputs["Value"], mx0.inputs[0]); nt.links.new(mx0.outputs[0], pw.inputs[0])
glow = nt.nodes.new("ShaderNodeMix"); glow.data_type = 'RGBA'; glow.blend_type = 'ADD'
glow.inputs[7].default_value = (1.0, 0.82, 0.55, 1)
nt.links.new(pw.outputs[0], glow.inputs[0]); nt.links.new(ramp.outputs[0], glow.inputs[6])
nt.links.new(glow.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0
nt.links.new(bg.outputs[0], o_.inputs[0])

scn.render.engine = 'BLENDER_EEVEE'
scn.eevee.taa_render_samples = 64
scn.render.resolution_x, scn.render.resolution_y = W, int(W * 9 / 16)
scn.render.film_transparent = False
scn.view_settings.exposure = 0.0
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'
scn.render.use_freestyle = False
scn.camera.data.dof.use_dof = False                        # niente tilt-shift: camera da action RPG
vl = bpy.context.view_layer; vl.use_pass_mist = True
w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = 7.0, 150.0, 'QUADRATIC'

# ------------------------------------------------------------------ helper nodi (come 20_style_tests.py del Bonnacon)
class NB:
    def __init__(self, mat):
        mat.use_nodes = True
        self.nt = mat.node_tree; self.nt.nodes.clear(); self.L = self.nt.links
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
    def n(self, t, **kw):
        node = self.nt.nodes.new(t)
        for k, v in kw.items(): setattr(node, k, v)
        return node
    def link(self, a, b): self.L.new(a, b)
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
        r = self.n("ShaderNodeValToRGB"); r.color_ramp.interpolation = interp; el = r.color_ramp.elements
        while len(el) > len(stops): el.remove(el[-1])
        while len(el) < len(stops): el.new(0.5)
        for e, (p, c) in zip(el, stops): e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        self.link(src, r.inputs[0]); return r.outputs[0]
    def bw(self, c):
        n_ = self.n("ShaderNodeRGBToBW"); self.link(c, n_.inputs[0]); return n_.outputs[0]
    def light(self):
        dif = self.n("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (1, 1, 1, 1)
        s2r = self.n("ShaderNodeShaderToRGB"); self.link(dif.outputs[0], s2r.inputs[0]); return self.bw(s2r.outputs[0])
    def coords(self, kind):
        return self.n("ShaderNodeTexCoord").outputs[kind]
    def world_z(self):
        g = self.n("ShaderNodeNewGeometry"); s = self.n("ShaderNodeSeparateXYZ"); self.link(g.outputs["Position"], s.inputs[0])
        return s.outputs[2]
    def noise(self, vec, scale, detail=3, rough=0.5):
        nz = self.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = rough
        if vec is not None: self.link(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]
    def cam_dist(self):
        cd = self.n("ShaderNodeCameraData"); return cd.outputs["View Distance"]
    def emit(self, col, strength=1.0):
        em = self.n("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
        self.link(col, em.inputs["Color"]); self.link(em.outputs[0], self.out.inputs[0]); return em

def objs(cat):
    return [o for o in bpy.data.objects if o.get("cat") == cat and o.type == 'MESH']

def assign(o, mat):
    o.data.materials.clear(); o.data.materials.append(mat)

ALB = next(im for im in bpy.data.images if im.name.startswith("T_Bonnacon") and "_BC" in im.name)
NRM = next((im for im in bpy.data.images if im.name.startswith("T_Bonnacon") and "_N" in im.name), None)

def albedo(nb):
    tx = nb.n("ShaderNodeTexImage"); tx.image = ALB; return tx.outputs["Color"]

def masks(nb, alb):
    """Maschere dall'albedo cotta: criniera (G/R alto, non scura), carbonizzato (molto scuro), braci (rosso, G/R < 0,1)."""
    s = nb.n("ShaderNodeSeparateColor"); nb.link(alb, s.inputs[0]); r, g = s.outputs[0], s.outputs[1]
    lum = nb.bw(alb)
    gr = nb.math('DIVIDE', g, nb.math('ADD', r, 0.0001))
    mane = nb.mix(1.0, nb.ramp(gr, [(0.55, (0, 0, 0)), (0.62, (1, 1, 1))]), nb.ramp(lum, [(0.12, (0, 0, 0)), (0.2, (1, 1, 1))]), 'MULTIPLY')
    char = nb.ramp(lum, [(0.035, (1, 1, 1)), (0.07, (0, 0, 0))])
    ember = nb.math('MULTIPLY', nb.math('MULTIPLY', nb.math('SUBTRACT', r, 0.25), 4.0, clamp=True),
                    nb.math('MULTIPLY', nb.math('SUBTRACT', 0.14, gr), 20.0, clamp=True), clamp=True)
    return nb.bw(mane), nb.bw(char), ember, lum

def ground_tint(nb):
    """Terreno: salvia sul prato, fango vicino all'acqua, macchie di pennellata."""
    z = nb.world_z()
    wet = nb.math('SUBTRACT', 1.0, nb.math('MULTIPLY', nb.math('SUBTRACT', z, 0.05), 3.0, clamp=True), clamp=True)
    brk = nb.noise(nb.coords("Object"), 0.35, 3, 0.55)
    wet = nb.math('ADD', wet, nb.math('MULTIPLY', nb.math('SUBTRACT', brk, 0.5), 0.8), clamp=True)
    grass = nb.mix(nb.noise(nb.coords("Object"), 0.9, 2), SAGE, tuple(x * 0.8 for x in SAGE))
    return nb.mix(nb.math('GREATER_THAN', wet, 0.5) if VAR == "b" else nb.ramp(wet, [(0.42, (0, 0, 0)), (0.58, (1, 1, 1))]), grass, MUD)

def base_tint(nb, cat):
    if cat == "terreno":
        return ground_tint(nb)
    if cat == "creatura":
        return albedo(nb)
    t = TINT[cat]
    if cat in ("canne",):                                  # canne: ocra con fusti verdi alla base
        z = nb.coords("Object"); s = nb.n("ShaderNodeSeparateXYZ"); nb.link(z, s.inputs[0])
        return nb.mix(nb.ramp(s.outputs[2], [(0.1, (0, 0, 0)), (0.9, (1, 1, 1))]), tuple(x * 0.9 for x in SAGE), REED)
    return nb.rgb(t)

def cut_mask(nb):
    """Pagina tagliata: zampe posteriori (oggetto: testa a -Y) bianco carta con bordo strappato. Restituisce (bianco, bordo)."""
    s = nb.n("ShaderNodeSeparateXYZ"); nb.link(nb.coords("Object"), s.inputs[0])
    tear = nb.math('MULTIPLY', nb.math('SUBTRACT', nb.noise(nb.coords("Object"), 9.0, 2, 0.6), 0.5), 0.16)
    fy = nb.math('ADD', nb.math('SUBTRACT', 0.28, s.outputs[1]), tear)                  # < 0 dietro
    fz = nb.math('ADD', nb.math('SUBTRACT', s.outputs[2], 0.95), tear)                  # < 0 in basso
    f = nb.math('MAXIMUM', fy, fz)
    white = nb.math('LESS_THAN', f, 0.0)
    edge = nb.math('MULTIPLY', nb.math('LESS_THAN', f, 0.0), nb.math('GREATER_THAN', f, -0.022))
    # cucitura: trattini corti appena dentro il bordo
    wv = nb.n("ShaderNodeTexWave", wave_type='BANDS', bands_direction='X'); wv.inputs["Scale"].default_value = 18
    nb.link(nb.coords("Object"), wv.inputs["Vector"])
    stitch = nb.math('MULTIPLY', nb.math('GREATER_THAN', wv.outputs["Fac"], 0.8),
                     nb.math('MULTIPLY', nb.math('LESS_THAN', f, -0.035), nb.math('GREATER_THAN', f, -0.055)))
    return white, nb.math('MAXIMUM', edge, stitch)

# ------------------------------------------------------------------ a) 09 diorama
def variant_a():
    scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Base Contrast'
    scn.eevee.use_raytracing = True
    for cat in ("terreno", "colline", "torre", "rudere", "interagibile", "rocce", "canne", "erba", "figura", "creatura", "acqua"):
        mat = bpy.data.materials.new(f"A09_{cat}"); nb = NB(mat)
        bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bs.outputs[0], nb.out.inputs[0])
        t = base_tint(nb, cat)
        if cat == "creatura":
            hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 1.15
            nb.link(t, hsv.inputs["Color"]); col = hsv.outputs[0]
            _, _, ember, _ = masks(nb, t)
            bs.inputs["Emission Color"].default_value = (1.0, 0.4, 0.1, 1); nb.link(nb.math('MULTIPLY', ember, 6.0), bs.inputs["Emission Strength"])
            bs.inputs["Subsurface Weight"].default_value = 0.15; bs.inputs["Subsurface Radius"].default_value = (0.05, 0.03, 0.02)
        else:
            col = nb.mix(nb.math('MULTIPLY', nb.noise(nb.coords("Object"), 2.0, 3), 0.35), t,
                         nb.mix(1.0, t, (0.82, 0.82, 0.82), 'MULTIPLY'))      # pennellata dipinta: variazione di tono
        nb.link(col, bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.08 if cat == "acqua" else 0.75
        if cat != "acqua":
            bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.22; bump.inputs["Distance"].default_value = 0.01
            nb.link(nb.noise(nb.coords("Object"), 30.0, 4, 0.6), bump.inputs["Height"])           # impronte d'argilla
            if cat == "creatura" and NRM:
                tx = nb.n("ShaderNodeTexImage"); tx.image = NRM; tx.image.colorspace_settings.name = 'Non-Color'
                nm = nb.n("ShaderNodeNormalMap"); nb.link(tx.outputs["Color"], nm.inputs["Color"]); nb.link(nm.outputs[0], bump.inputs["Normal"])
            nb.link(bump.outputs[0], bs.inputs["Normal"])
        for o in objs(cat): assign(o, mat)
    SUN.data.energy = 3.2

# ------------------------------------------------------------------ b) 05 incisione (tratteggio in spazio oggetto)
PARCH = lin("#EDE0C0")
def hatch(nb, period_m, axis_vec, L, thr, width=0.55):
    """Linee parallele in spazio oggetto (piani perpendicolari a axis_vec): stabili quando la camera si muove.
    Compaiono dove la luce e' sotto thr; si sfumano con la distanza per evitare il moire'."""
    dv = nb.n("ShaderNodeVectorMath", operation='DOT_PRODUCT'); dv.inputs[1].default_value = axis_vec
    nb.link(nb.coords("Object"), dv.inputs[0])
    ph = nb.math('MULTIPLY', dv.outputs["Value"], 2 * math.pi / period_m)
    wave = nb.math('MULTIPLY', nb.math('ADD', nb.math('SINE', ph), 1.0), 0.5)
    dark = nb.math('DIVIDE', nb.math('SUBTRACT', thr, L, clamp=True), thr)
    fade = nb.math('SUBTRACT', 1.0, nb.math('DIVIDE', nb.math('SUBTRACT', nb.cam_dist(), 14.0), 30.0, clamp=True), clamp=True)
    line = nb.math('GREATER_THAN', wave, nb.math('SUBTRACT', 1.0, nb.math('MULTIPLY', nb.math('MULTIPLY', dark, width), fade)))
    return line

def variant_b():
    for cat in ("terreno", "colline", "torre", "rudere", "interagibile", "rocce", "canne", "erba", "figura", "creatura", "acqua"):
        mat = bpy.data.materials.new(f"B05_{cat}"); nb = NB(mat)
        t = base_tint(nb, cat)
        wash = nb.mix(0.45 if cat in ("terreno", "erba", "canne") else 0.62, t, PARCH)   # acquerello leggero sopra l'incisione
        L = nb.light()
        if cat == "creatura":
            _, _, ember, lum = masks(nb, t)
            L = nb.math('MULTIPLY', L, nb.math('ADD', 0.35, nb.math('MULTIPLY', lum, 1.6)))
        col = nb.mix(nb.ramp(L, [(0.15, (0, 0, 0)), (0.8, (1, 1, 1))]), nb.mix(1.0, wash, (0.82, 0.8, 0.76), 'MULTIPLY'), wash)
        per = {"creatura": 0.035, "figura": 0.03, "terreno": 0.09, "colline": 1.2, "torre": 0.6, "acqua": 0.5}.get(cat, 0.05)
        if cat in ("colline", "torre"):
            ink = hatch(nb, per, (0.0, 0.0, 1.0), L, 0.5, 0.35)
        elif cat == "acqua":
            ink = hatch(nb, per, (0.0, 1.0, 0.0), L, 0.9, 0.12)       # acqua: righe orizzontali rade, come nelle incisioni
        elif cat in ("erba", "canne"):
            ink = nb.math('MULTIPLY', nb.math('LESS_THAN', L, 0.22), 0.0)     # vegetazione: solo velatura, il tratteggio la sporcherebbe
        elif cat == "terreno":
            ink = hatch(nb, 0.12, (0.6, 0.8, 0.0), L, 0.8, 0.4)                # una serie sola, piu' fitta nelle ombre
        else:
            ink = nb.math('MAXIMUM', hatch(nb, per, (0.7, 0.0, 0.7), L, 0.7),
                          hatch(nb, per, (-0.7, 0.0, 0.7), L, 0.38))
        col = nb.mix(ink, col, SEPIA)
        if cat == "creatura":
            col = nb.mix(ember, col, (0.75, 0.28, 0.08))
        nb.emit(col)
        for o in objs(cat): assign(o, mat)
    for cat, th in (("creatura", 0.02), ("figura", 0.014), ("interagibile", 0.014), ("rudere", 0.02), ("rocce", 0.02), ("torre", 0.25)):
        for o in objs(cat): hull(o, th)

# ------------------------------------------------------------------ c) miscela: 09 + resa 04 + inchiostro 08
def hull(o, thickness, mat_name="Inchiostro_contorno"):
    """Contorno inverted hull (come in Godot): Solidify con normali invertite e materiale a facce posteriori."""
    m = bpy.data.materials.get(mat_name)
    if m is None:
        m = bpy.data.materials.new(mat_name); nb = NB(m); nb.emit(nb.rgb(SEPIA))
        m.use_backface_culling = True
    o.data.materials.append(m)
    sol = o.modifiers.new("Contorno_inchiostro", 'SOLIDIFY'); sol.thickness = -thickness; sol.offset = 1.0
    sol.use_flip_normals = True; sol.use_rim = False; sol.material_offset = len(o.data.materials) - 1

def variant_c():
    for cat in ("terreno", "colline", "torre", "rudere", "interagibile", "rocce", "canne", "erba", "figura", "creatura", "acqua"):
        mat = bpy.data.materials.new(f"C_{cat}"); nb = NB(mat)
        t = base_tint(nb, cat)
        L = nb.light()
        if cat == "creatura":
            mane, char, ember, lum = masks(nb, t)
        # tre toni morbidi: ombra fredda con pigmento che si accumula, mezzotono, luce calda
        shade = nb.mix(1.0, nb.mix(1.0, t, (0.58, 0.58, 0.6), 'MULTIPLY'), (0.86, 0.9, 1.0), 'MULTIPLY')
        gran = nb.noise(nb.coords("Object"), 6.0, 4, 0.7)                       # granulazione del pigmento
        shade = nb.mix(nb.math('MULTIPLY', nb.math('GREATER_THAN', gran, 0.55), 0.45), shade, nb.mix(1.0, shade, (0.8, 0.78, 0.8), 'MULTIPLY'))
        lightc = nb.mix(1.0, t, (1.06, 1.02, 0.96), 'MULTIPLY')
        tone = nb.ramp(L, [(0.18, (0, 0, 0)), (0.30, (0.5, 0.5, 0.5)), (0.55, (0.5, 0.5, 0.5)), (0.7, (1, 1, 1))])
        tw = nb.bw(tone)
        col = nb.mix(nb.math('MULTIPLY', tw, 2.0, clamp=True), shade, t)
        col = nb.mix(nb.math('MULTIPLY', nb.math('SUBTRACT', tw, 0.5, clamp=True), 2.0), col, lightc)
        if cat == "acqua":                                                      # specchio: cielo chiaro riflesso per fresnel
            lw = nb.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
            col = nb.mix(lw.outputs["Facing"], nb.rgb(tuple(x * 0.75 for x in WATER)), tuple(0.6 * a + 0.4 * b for a, b in zip(FOG, PAPER)))
        if cat == "creatura":
            lw = nb.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
            col = nb.mix(nb.math('MULTIPLY', lw.outputs["Facing"], 0.35), col, GOLD)       # rim dorato (pagina intera)
            if CUT:
                white, edge = cut_mask(nb)
                col = nb.mix(white, col, CUTW)
                col = nb.mix(edge, col, SEPIA)
                ember = nb.math('MULTIPLY', ember, nb.math('SUBTRACT', 1.0, white))
        em = nb.emit(col)
        if cat == "creatura":                                                   # braci: unico emissivo, oro d'inchiostro
            add = nb.n("ShaderNodeEmission"); add.inputs["Color"].default_value = (*GOLD, 1)
            nb.link(nb.math('MULTIPLY', ember, 5.0), add.inputs["Strength"])
            sh = nb.n("ShaderNodeAddShader"); nb.link(em.outputs[0], sh.inputs[0]); nb.link(add.outputs[0], sh.inputs[1])
            nb.link(sh.outputs[0], nb.out.inputs[0])
        for o in objs(cat): assign(o, mat)
    for o, th in [(o, 0.018) for o in objs("creatura")] + [(o, 0.012) for o in objs("figura")] + [(o, 0.012) for o in objs("interagibile")]:
        hull(o, th)

# ------------------------------------------------------------------ compositor: nebbia col valore (+ grana carta in c)
def compositor():
    ng = bpy.data.node_groups.new("Composito_" + TAG, "CompositorNodeTree"); scn.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers"); go = ng.nodes.new("NodeGroupOutput")
    fogc = tuple(0.55 * a + 0.45 * b for a, b in zip(FOG, PAPER))
    mr = ng.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 1.0
    mr.inputs[3].default_value = 0.0; mr.inputs[4].default_value = 0.65 if VAR == "b" else 0.88
    ng.links.new(rl.outputs["Mist"], mr.inputs[0])
    mx = ng.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*fogc, 1)
    ng.links.new(mr.outputs[0], mx.inputs[0]); ng.links.new(rl.outputs["Image"], mx.inputs[6])
    last = mx.outputs[2]
    if VAR == "c":                                                              # unico passaggio di schermo: grana carta + vignetta
        ic = ng.nodes.new("CompositorNodeImageCoordinates"); ng.links.new(rl.outputs["Image"], ic.inputs[0])
        nz = ng.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 8
        nz.inputs["Roughness"].default_value = 0.75
        ng.links.new(ic.outputs[0], nz.inputs["Vector"])
        g = ng.nodes.new("ShaderNodeMapRange"); g.inputs[1].default_value = 0.35; g.inputs[2].default_value = 0.65
        g.inputs[3].default_value = 0.9; g.inputs[4].default_value = 1.03
        ng.links.new(nz.outputs["Fac"], g.inputs[0])
        mul = ng.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
        ng.links.new(last, mul.inputs[6]); ng.links.new(g.outputs[0], mul.inputs[7]); last = mul.outputs[2]
        gl = ng.nodes.new("CompositorNodeGlare")
        for k, v in (("Type", 'Bloom'), ("Threshold", 1.0), ("Strength", 0.5), ("Size", 0.4)):
            if k in gl.inputs:
                try: gl.inputs[k].default_value = v
                except Exception: pass
        ng.links.new(last, gl.inputs[0]); last = gl.outputs[0]
    ng.links.new(last, go.inputs[0])

{"a": variant_a, "b": variant_b, "c": variant_c}[VAR]()
compositor()
os.makedirs(OUT, exist_ok=True)
scn.render.filepath = os.path.join(OUT, f"stillmere_{TAG}.png")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"stillmere_{TAG}.blend"), copy=True)
bpy.ops.render.render(write_still=True)
print("RESULT " + '{"ok": true, "render": "%s"}' % scn.render.filepath.replace("\\", "/"))
