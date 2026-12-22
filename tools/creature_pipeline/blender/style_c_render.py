"""Render di una creatura della pipeline nello stile approvato c (D-026): mondo 09 + resa 04 + inchiostro 08.

Uso: blender -b <id>.blend --python style_c_render.py -- <id> <cartella_out> [--calib calib.json] [--width 1600]
         [--emit-mask none|embers] [--hull 0.01]

Materiale della creatura (lo stesso schema di assets/art/environments/stillmere_test/scripts/02_style_variant.py, variante c):
- rampa morbida a tre toni dalla luce (Shader to RGB): ombra fredda con granulazione del pigmento, mezzotono = albedo cotta,
  luce calda;
- rim dorato leggero (pagina intera);
- contorno a inchiostro seppia #2B1D14 con inverted hull (con --viso-senza-contorno niente contorno sul viso) (Solidify a normali invertite, facce posteriori), spessore
  di default circa 0,3% dell'altezza (un filo; era 1% fino al 21/12), colore #4A3021; se la mesh ha il gruppo "Contorno_spessore" (face_pass.py) lo spessore lo segue
  (meta' sul viso); gli occhi separati <id>_Occhio_* tengono la loro texture, con i toni del corpo;
- oro emissivo #D9A441 solo con --emit-mask embers (braci rosse dell'albedo, come il Bonnacon); default nessuno.
Post-process: grana di carta come unico passaggio di schermo.
Scrive <id>_c_34, <id>_c_laterale (sfondo neutro) e <id>_c_<palette> nella palette della terra:
stillmere (salvia, ocra canna, nebbia, fango), cedardeep (verde nero, rosso cedro, raggi d'oro), hollowplains
(paglia, siena secca, cielo polveroso) o eightvales (giada, ardesia, vermiglio).
Con --emit-mask texture l'emissione oro viene dalla mappa T_<Name>_E del materiale (es. le crepe del Khodumodumo).
Con --human aggiunge una figura umana di 1,70 m accanto alla creatura e un render <id>_c_scala.
La vista 3/4 usa la camera calibrata sul riferimento (--calib, json di calib.py) se c'e', altrimenti 56,7 gradi.
"""
import argparse, bpy, json, math, os, sys
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("id"); ap.add_argument("out")
ap.add_argument("--calib"); ap.add_argument("--width", type=int, default=1600)
ap.add_argument("--fronte", action="store_true", help="aggiunge il render frontale <id>_c_fronte (props, edifici)")
ap.add_argument("--aspect", type=float, default=0.75, help="altezza/larghezza dei render senza calib (1,5 per torri e oggetti alti)")
ap.add_argument("--resa", default="viva", choices=["viva", "spenta"],
                help="viva (default dal 21/12): Standard con look Medium High Contrast, sole piu' caldo e forte, ombre meno grigie; spenta: la resa di prima "
                     "(Standard, ombra moltiplicata 0,58), che Valerio trovava opaca e scura")
ap.add_argument("--emit-mask", default="none"); ap.add_argument("--hull", type=float, default=None)
ap.add_argument("--palette", default="stillmere", choices=["stillmere", "cedardeep", "hollowplains", "eightvales"])
ap.add_argument("--human", action="store_true", help="aggiunge una figura umana di 1,70 m e un render <id>_c_scala")
ap.add_argument("--human-az", type=float, default=68.0, help="azimut della camera del render di scala (68 quadrupedi, ~20 bipedi)")
ap.add_argument("--el34", type=float, default=6.25, help="elevazione (gradi) della camera 3/4: alzala per creature basse e piatte (cuero: 30)")
ap.add_argument("--face", type=float, default=None,
                help="primi piani di volto e occhi (<id>_c_volto_fronte, <id>_c_volto_34): frazione alta dell'altezza che contiene la testa")
ap.add_argument("--face-z", type=float, default=None, help="quota degli occhi in frazione dell'altezza (centra il primo piano)")
ap.add_argument("--feet", type=float, default=None,
                help="primi piani dei piedi (<id>_c_piedi_fronte, _34, _laterale): frazione bassa dell'altezza da inquadrare")
ap.add_argument("--face-mode", default="alto", choices=["alto", "davanti"],
                help="dove sta la testa: alto (bipedi, --face = frazione alta dell'altezza) o davanti (quadrupedi e serpenti, "
                     "--face = frazione anteriore della lunghezza lungo -Y)")
ap.add_argument("--viso-senza-contorno", action="store_true",
                help="niente contorno a inchiostro sul viso (zona di --face, meta' anteriore della testa): l'inverted hull "
                     "sporgeva dalle pieghe di sopracciglia, palpebre e baffi e disegnava righe doppie attorno agli occhi")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
scn = bpy.context.scene
ob = bpy.data.objects[a.id]
for o_ in bpy.data.objects:                           # i LOD stanno sopra il LOD0: fuori dal render
    if o_.name.startswith(a.id + "_LOD"): o_.hide_render = True

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
SAGE, REED, FOG, MUD = lin("#7E8F5A"), lin("#C9A961"), lin("#A7B8B4"), lin("#5A4A38")
PAPER, SEPIA, GOLD = lin("#F2E6CB"), lin("#2B1D14"), lin("#D9A441")
INK = lin("#4A3021")                     # contorno: filo seppia scuro, non nero (standard del 21/12)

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
    sh, cool = ((0.58, 0.58, 0.6), (0.86, 0.9, 1.0)) if a.resa == "spenta" else ((0.66, 0.62, 0.64), (0.92, 0.94, 1.0))
    shade = nb.mix(1.0, nb.mix(1.0, t, sh, 'MULTIPLY'), cool, 'MULTIPLY')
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
if a.resa == "viva":                                    # AO cotta nelle pieghe, colore pieno: piu' vicino alle tavole Higgsfield
    aoim = next((n.image for n in src_mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "_AO" in n.image.name), None)
    if aoim is None:
        import os
        pth = bpy.path.abspath(alb.filepath).replace("_BC.", "_AO.")
        if os.path.exists(pth): aoim = bpy.data.images.load(pth)
    if aoim:
        aoim.colorspace_settings.name = 'Non-Color'; ta = nb.n("ShaderNodeTexImage"); ta.image = aoim
        t = nb.mix(0.6, t, nb.mix(1.0, ta.outputs["Color"], t, 'MULTIPLY'))
    hs = nb.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.0; nb.link(t, hs.inputs["Color"])
    bc = nb.n("ShaderNodeBrightContrast"); bc.inputs["Contrast"].default_value = 0.06; nb.link(hs.outputs[0], bc.inputs["Color"])
    t = bc.outputs[0]
height = ob.dimensions.z
col = three_tone(nb, t, 6.0 / max(height, 0.5))
lw = nb.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
col = nb.mix(nb.math('MULTIPLY', lw.outputs["Facing"], 0.3 if a.resa == "spenta" else 0.12), col, GOLD)   # rim dorato: pagina intera (piu' leggero nella resa viva)
em = nb.n("ShaderNodeEmission"); nb.link(col, em.inputs["Color"]); last = em.outputs[0]
if a.emit_mask == "texture":                      # mappa emissiva gia' preparata (T_<Name>_E), oro solo dove e' accesa
    etex = next((nd.image for nd in src_mat.node_tree.nodes if nd.type == 'TEX_IMAGE' and nd.image and "_E" in nd.image.name), None)
    if etex:
        et = nb.n("ShaderNodeTexImage"); et.image = etex; ge = nb.n("ShaderNodeEmission")
        nb.link(et.outputs["Color"], ge.inputs["Color"]); ge.inputs["Strength"].default_value = 3.0
        add = nb.n("ShaderNodeAddShader"); nb.link(last, add.inputs[0]); nb.link(ge.outputs[0], add.inputs[1]); last = add.outputs[0]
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
he = hb.n("ShaderNodeEmission"); hb.link(hb.rgb(INK), he.inputs["Color"]); hb.link(he.outputs[0], hb.out.inputs[0])
hull.use_backface_culling = True
ob.data.materials.append(hull)
sol = ob.modifiers.new("Contorno_inchiostro", 'SOLIDIFY'); sol.thickness = -(a.hull or 0.0032 * height); sol.offset = 1.0
for o_ in bpy.data.objects:                           # parti staccabili (clava...) col materiale del corpo: stessa resa e contorno
    if o_ is ob or o_.type != 'MESH' or "_Occhio" in o_.name or o_.name.startswith(a.id + "_LOD"): continue
    if src_mat.name in [m_.name for m_ in o_.data.materials if m_]:
        o_.data.materials.clear(); o_.data.materials.append(mat); o_.data.materials.append(hull)
        s_ = o_.modifiers.new("Contorno_inchiostro", 'SOLIDIFY'); s_.thickness = sol.thickness; s_.offset = 1.0
        s_.use_flip_normals = sol.use_flip_normals; s_.material_offset = sol.material_offset
sol.use_flip_normals = True; sol.use_rim = False; sol.material_offset = 1
for o_ in bpy.data.objects:                           # occhi e rametti separati: stessi toni del corpo (col Principled il cielo li schiariva e ingrigiva)
    if o_.type != 'MESH' or not ("_Occhio" in o_.name or "_Rametti" in o_.name) or o_.name.startswith(a.id + "_LOD"): continue
    for sl in o_.material_slots:
        im_ = next((n.image for n in sl.material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None) if sl.material and sl.material.node_tree else None
        if im_ is None or sl.material.name.startswith("C_"): continue
        n_ = "C_" + sl.material.name; mo = bpy.data.materials.get(n_)
        if mo is None:
            mo = bpy.data.materials.new(n_); eb = NB(mo); et_ = eb.n("ShaderNodeTexImage"); et_.image = im_; ee = eb.n("ShaderNodeEmission")
            eb.link(three_tone(eb, et_.outputs["Color"], 6.0 / max(height, 0.5)), ee.inputs["Color"]); eb.link(ee.outputs[0], eb.out.inputs[0])
        sl.material = mo
def zona_viso(co, frac):
    """Maschera dei vertici del viso: la parte anteriore (-Y) della testa. co: coordinate mondo (N, 3)."""
    import numpy as np
    z0, z1 = co[:, 2].min(), co[:, 2].max(); y0, y1 = co[:, 1].min(), co[:, 1].max()
    if a.face_mode == "alto":
        testa = co[:, 2] > z1 - frac * (z1 - z0) - 0.015 * (z1 - z0)
        yc = co[testa, 1].mean(); return testa & (co[:, 1] < yc + 0.01 * (z1 - z0))
    L = y1 - y0; testa = co[:, 1] < y0 + frac * L
    zc = np.median(co[testa, 2]); return testa & (co[:, 2] > zc - 0.6 * (co[testa, 2].max() - zc))
if a.viso_senza_contorno and a.face:
    import numpy as np
    co_ = np.array([ob.matrix_world @ v.co for v in ob.data.vertices]); m_ = zona_viso(co_, a.face)
    g_ = ob.vertex_groups.get("Contorno_spessore") or ob.vertex_groups.new(name="Contorno_spessore")
    g_.add([int(i) for i in np.nonzero(~m_)[0]], 1.0, 'REPLACE'); g_.add([int(i) for i in np.nonzero(m_)[0]], 0.0, 'REPLACE')
    print("viso senza contorno:", int(m_.sum()), "vertici su", len(m_))
if ob.vertex_groups.get("Contorno_spessore"):            # passata volto: contorno a meta' spessore sul viso
    sol.vertex_group = "Contorno_spessore"; sol.thickness_vertex_group = 0.0

# ------------------------------------------------------------------ luce, camera, compositor
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sd = bpy.data.lights.new("Sole", 'SUN'); sd.energy = 2.8; sd.color = (1.0, 0.9, 0.76); sd.angle = math.radians(6)
if a.resa == "viva": sd.energy, sd.color = 2.9, (1.0, 0.96, 0.9)                 # luce chiave piena e quasi neutra (le tavole Higgsfield non hanno il velo caldo)
sun = bpy.data.objects.new("Sole", sd); scn.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(130))
scn.render.engine = 'BLENDER_EEVEE'; scn.eevee.taa_render_samples = 64
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'
if a.resa == "viva":                                                               # Standard a contrasto medio-alto: colori pieni,
    looks = [i.identifier for i in scn.view_settings.bl_rna.properties['look'].enum_items]   # carta che resta chiara
    scn.view_settings.look = next((l for l in looks if "Medium High Contrast" in l), 'None'); print("LOOK", scn.view_settings.look)
scn.render.resolution_x, scn.render.resolution_y = a.width, int(a.width * a.aspect)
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
    cd.lens = 62.5; scn.render.resolution_y = int(a.width * a.aspect)
    az, el = {"34": (math.radians(56.7), math.radians(a.el34)), "fronte": (0.0, math.radians(4))}.get(view, (math.radians(90), math.radians(3)))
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
for view in ("34", "laterale") + (("fronte",) if a.fronte else ()):
    place(view); scn.render.filepath = os.path.join(a.out, f"{a.id}_c_{view}.png"); bpy.ops.render.render(write_still=True); files.append(scn.render.filepath)

def face_shots(prefix, part="volto"):              # primi piani di verifica (volto e occhi, o piedi)
    import numpy as np
    co = np.array([ob.matrix_world @ v.co for v in ob.data.vertices]); H = hi.z - lo.z
    if part == "volto" and a.face_mode == "davanti":
        L = hi.y - lo.y; frac = a.face; band = co[co[:, 1] < lo.y + frac * L]
        fz = lo.z + a.face_z * H if a.face_z is not None else float(np.median(band[:, 2]) + 0.25 * (band[:, 2].max() - np.median(band[:, 2])))
        tgt = Vector((float(np.median(band[:, 0])), float(band[:, 1].min()) + 0.4 * frac * L, fz))
        frac = float(max(frac * L, band[:, 2].max() - band[:, 2].min()) / H)
        views = (("fronte", 0.0, 4), ("34", 35.0, 4))
    elif part == "volto":
        frac = a.face; band = co[co[:, 2] > hi.z - frac * H]
        fz = lo.z + a.face_z * H if a.face_z is not None else float(np.median(band[:, 2]))
        front = band[band[:, 1] < band[:, 1].min() + 0.3 * frac * H]          # il davanti della testa: naso, occhi, bocca
        tgt = Vector((float(np.median(front[:, 0])), float(band[:, 1].min()) + 0.15 * frac * H, fz))
        views = (("fronte", 0.0, 4), ("34", 35.0, 4))
    else:
        frac = a.feet; band = co[co[:, 2] < lo.z + frac * H]
        tgt = Vector((float(np.median(band[:, 0])), float(np.median(band[:, 1])), lo.z + 0.4 * frac * H))
        frac *= 3.2; views = (("fronte", 0.0, 12), ("34", 40.0, 12), ("laterale", 90.0, 6))
    cd.lens = 85; scn.render.resolution_y = a.width
    d = 1.15 * frac * H / (2 * math.tan(math.atan(cd.sensor_width / 2 / cd.lens)))
    out = []
    for nm, az, el in views:
        az_, el_ = math.radians(az), math.radians(el)
        cam.location = tgt + d * Vector((math.sin(az_) * math.cos(el_), -math.cos(az_) * math.cos(el_), math.sin(el_)))
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scn.render.filepath = os.path.join(a.out, f"{a.id}_{prefix}_{part}_{nm}.png"); bpy.ops.render.render(write_still=True); out.append(scn.render.filepath)
    scn.render.resolution_y = int(a.width * a.aspect)
    return out

if a.feet:
    files += face_shots("c", "piedi")
if a.face:
    files += face_shots("c")
    saved = {s_.material.name: s_.material for s_ in ob.material_slots if s_.material}
    clay = bpy.data.materials.new("Clay"); clay.use_nodes = True                     # stesso primo piano in clay (forma senza texture)
    bs = clay.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value = (0.55, 0.53, 0.5, 1); bs.inputs["Roughness"].default_value = 0.6
    mods = [m for m in ob.modifiers if m.show_render]
    for m in mods: m.show_render = False
    old = [s_.material for s_ in ob.material_slots]
    for s_ in ob.material_slots: s_.material = clay
    wsave = scn.world; world((0.7, 0.7, 0.7), (0.5, 0.5, 0.5), 0.75)
    ng_save = scn.compositing_node_group; scn.compositing_node_group = None
    files += face_shots("clay")
    for s_, m_ in zip(ob.material_slots, old): s_.material = m_
    for m in mods: m.show_render = True
    scn.world = wsave; scn.compositing_node_group = ng_save

# ambiente nella palette della terra
import bmesh, random
random.seed(1)
GREENBLACK, CEDAR, RAYS = lin("#1F3A2E"), lin("#7A3E2A"), lin("#E8C468")
if a.palette == "stillmere":
    G1, G2, VERT, FOGC = SAGE, MUD, REED, tuple(0.55 * x + 0.45 * y for x, y in zip(FOG, PAPER))
    SKY_TOP, SKY_HOR = tuple(0.5 * x + 0.5 * y for x, y in zip(FOG, PAPER)), tuple(x * 1.05 for x in FOG)
elif a.palette == "hollowplains":
    STRAW, SIENNA, DUST = lin("#D8B35A"), lin("#B5683A"), lin("#E7D9B8")
    G1, G2, VERT = STRAW, SIENNA, tuple(0.8 * x for x in STRAW)
    FOGC = tuple(0.7 * x + 0.3 * y for x, y in zip(DUST, PAPER)); SKY_TOP, SKY_HOR = DUST, tuple(0.85 * x + 0.15 * y for x, y in zip(DUST, SIENNA))
elif a.palette == "eightvales":
    JADE, SLATE, VERM = lin("#4E9A7A"), lin("#6C7FA3"), lin("#C8452F")
    G1, G2, VERT = JADE, tuple(0.6 * x + 0.4 * y for x, y in zip(JADE, SLATE)), SLATE
    FOGC = tuple(0.5 * x + 0.5 * y for x, y in zip(SLATE, PAPER)); SKY_TOP, SKY_HOR = tuple(0.6 * x + 0.4 * y for x, y in zip(PAPER, SLATE)), FOGC
else:
    G1, G2, VERT = GREENBLACK, tuple(0.6 * x + 0.4 * y for x, y in zip(CEDAR, GREENBLACK)), CEDAR
    FOGC = tuple(0.55 * x + 0.25 * y + 0.2 * z for x, y, z in zip(FOG, GREENBLACK, RAYS))
    SKY_TOP, SKY_HOR = tuple(0.4 * x + 0.6 * y for x, y in zip(GREENBLACK, FOG)), FOGC
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=max(size * 12, 40), segments=64)
me = bpy.data.meshes.new("Suolo"); bm.to_mesh(me); bm.free(); gr = bpy.data.objects.new("Suolo", me); scn.collection.objects.link(gr)
gm = bpy.data.materials.new("C_suolo"); g = NB(gm)
z = g.noise(0.25 / max(height, 0.5), "Object", 3, 0.5)
gt = g.mix(g.ramp(z, [(0.46, (0, 0, 0)), (0.56, (1, 1, 1))]), G1, G2)
ge = g.n("ShaderNodeEmission"); g.link(three_tone(g, gt, 3.0), ge.inputs["Color"]); g.link(ge.outputs[0], g.out.inputs[0])
me.materials.append(gm)
bm = bmesh.new()
cam_dir = math.pi / 2 + math.radians(56.7)
if a.palette == "stillmere":                        # canne a carte (1,4-2,6 m, misura vera), dietro la creatura
    for k in range(int(260 * max(1.0, size / 6))):
        ang = random.uniform(-0.9, 0.9) + cam_dir; r = random.uniform(size * 0.7, size * 2.5)
        x, y = center.x + r * math.cos(ang) * 0.9, center.y + r * math.sin(ang); h = random.uniform(1.4, 2.6)
        w = 0.02 * h; bm.faces.new([bm.verts.new(p) for p in ((x - w, y, 0), (x + w, y, 0), (x + w * 0.3, y, h), (x - w * 0.3, y, h))])
elif a.palette == "hollowplains":                   # ciuffi d'erba secca (0,5-1,2 m) e qualche palo di staccionata
    for k in range(int(500 * max(1.0, size / 8))):
        ang = random.uniform(-1.1, 1.1) + cam_dir; r = random.uniform(size * 0.6, size * 3.0)
        x, y = center.x + r * math.cos(ang), center.y + r * math.sin(ang); h = random.uniform(0.5, 1.2) * max(1.0, size / 40)
        w = 0.05 * h; bm.faces.new([bm.verts.new(p) for p in ((x - w, y, 0), (x + w, y, 0), (x + w * 0.2, y, h), (x - w * 0.2, y, h))])
elif a.palette == "eightvales":                     # speroni di ardesia sullo sfondo
    for k in range(18):
        ang = random.uniform(-1.0, 1.0) + cam_dir; r = random.uniform(size * 1.2, size * 3.5)
        x, y = center.x + r * math.cos(ang), center.y + r * math.sin(ang); d = random.uniform(0.08, 0.2) * size; h = random.uniform(0.4, 1.2) * size
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=d, radius2=d * 0.25, depth=h, matrix=Matrix.Translation((x, y, h / 2)))
else:                                               # tronchi di cedro (1-2,4 m di diametro) che escono dall'inquadratura
    for k in range(26):
        ang = random.uniform(-1.0, 1.0) + cam_dir; r = random.uniform(size * 1.6, size * 4.5)
        x, y = center.x + r * math.cos(ang), center.y + r * math.sin(ang); d = random.uniform(0.8, 1.8); h = max(30, size * 8)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=d * 0.62, radius2=d * 0.45, depth=h,
                              matrix=Matrix.Translation((x, y, h / 2)))
me = bpy.data.meshes.new("Verticali"); bm.to_mesh(me); bm.free(); rd = bpy.data.objects.new("Verticali", me); scn.collection.objects.link(rd)
rm = bpy.data.materials.new("C_verticali"); r_ = NB(rm); re = r_.n("ShaderNodeEmission"); r_.link(three_tone(r_, r_.rgb(VERT), 2.0), re.inputs["Color"])
r_.link(re.outputs[0], r_.out.inputs[0]); me.materials.append(rm)
if a.palette == "eightvales":                       # torii vermiglio come accento (due pali e un architrave, 8 m)
    bm = bmesh.new(); tx, ty = center.x + 0.9 * size, center.y + 1.6 * size
    for dx in (-3.0, 3.0):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.35, radius2=0.3, depth=8, matrix=Matrix.Translation((tx + dx, ty, 4)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((tx, ty, 8.2)) @ Matrix.Diagonal((9.5, 0.7, 0.6, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((tx, ty, 6.8)) @ Matrix.Diagonal((7.5, 0.4, 0.35, 1)))
    me = bpy.data.meshes.new("Torii"); bm.to_mesh(me); bm.free(); to = bpy.data.objects.new("Torii", me); scn.collection.objects.link(to)
    tm = bpy.data.materials.new("C_torii"); t_ = NB(tm); te = t_.n("ShaderNodeEmission"); t_.link(three_tone(t_, t_.rgb(VERM), 2.0), te.inputs["Color"])
    t_.link(te.outputs[0], t_.out.inputs[0]); me.materials.append(tm)
if a.palette == "cedardeep":                        # raggi d'oro: lame inclinate, emissive e trasparenti
    bm = bmesh.new()
    for k in range(5):
        x = center.x + random.uniform(-1.5, 1.5) * size; y = center.y + random.uniform(0.6, 2.0) * size; w = random.uniform(0.4, 1.2) * max(1, size / 4)
        v = [bm.verts.new(p) for p in ((x - w, y, 0), (x + w, y, 0), (x + w + size * 1.2, y + size * 0.3, size * 4), (x - w + size * 1.2, y + size * 0.3, size * 4))]
        bm.faces.new(v)
    me = bpy.data.meshes.new("Raggi"); bm.to_mesh(me); bm.free(); ry = bpy.data.objects.new("Raggi", me); scn.collection.objects.link(ry)
    ym = bpy.data.materials.new("C_raggi"); y_ = NB(ym); ye = y_.n("ShaderNodeEmission"); ye.inputs["Color"].default_value = (*RAYS, 1)
    tr = y_.n("ShaderNodeBsdfTransparent"); mx = y_.n("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.22
    y_.link(tr.outputs[0], mx.inputs[1]); y_.link(ye.outputs[0], mx.inputs[2]); y_.link(mx.outputs[0], y_.out.inputs[0])
    ym.surface_render_method = 'BLENDED'; me.materials.append(ym)
    sun.data.color = (1.0, 0.86, 0.6)
world(SKY_TOP, SKY_HOR, 1.0)
scn.world.mist_settings.start, scn.world.mist_settings.depth = size * 0.8, size * 6
compositor(FOGC)
place("34"); scn.render.filepath = os.path.join(a.out, f"{a.id}_c_{a.palette}.png"); bpy.ops.render.render(write_still=True); files.append(scn.render.filepath)

if a.human:                                         # figura umana di 1,70 m, davanti alla creatura verso la camera
    if hi.z <= 6.0:                                 # creatura piccola: nebbia sulla scala della figura, non della creatura
        sz = max(size, 2.5); scn.world.mist_settings.start, scn.world.mist_settings.depth = sz * 0.8, sz * 6
    hm = bpy.data.materials.new("C_figura"); h_ = NB(hm); he_ = h_.n("ShaderNodeEmission")
    h_.link(three_tone(h_, h_.rgb(lin("#5E6B42")), 4.0), he_.inputs["Color"]); h_.link(he_.outputs[0], h_.out.inputs[0])
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.26, radius2=0.17, depth=1.42, matrix=Matrix.Translation((0, 0, 0.71)))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.12, matrix=Matrix.Translation((0, 0, 1.58)))
    me = bpy.data.meshes.new("Figura_170"); bm.to_mesh(me); bm.free(); me.materials.append(hm)
    fig = bpy.data.objects.new("Figura_170", me); scn.collection.objects.link(fig)
    if hi.z > 6.0:
        fig.location = (hi.x + 1.5, lo.y + 0.1 * (hi.y - lo.y), 0)              # accanto alle zampe anteriori, sul lato camera
    else:                                                                       # creatura piccola o a misura d'uomo: figura di fianco
        r_ = 0.5 * (hi.x - lo.x) + 0.55; az0 = math.radians(a.human_az)        # stessa profondita' della creatura per la camera
        fig.location = (center.x + r_ * math.cos(az0), center.y + r_ * math.sin(az0), 0)
    fsol = fig.modifiers.new("Contorno_inchiostro", 'SOLIDIFY'); fig.data.materials.append(hull)
    fsol.thickness = -0.004; fsol.offset = 1.0; fsol.use_flip_normals = True; fsol.use_rim = False; fsol.material_offset = 1
    cd.lens = 32; scn.render.resolution_y = int(a.width * 9 / 16)       # camera bassa vicino alla figura, verso la creatura
    az, el = math.radians(a.human_az), math.radians(4)
    if hi.z > 6.0:
        tgt = Vector((fig.location.x - 0.25 * (hi.x - lo.x), fig.location.y + 0.12 * (hi.y - lo.y), hi.z * 0.45))
        dist = 0.72 * hi.z / math.tan(math.atan(cd.sensor_width * 9 / 16 / 2 / cd.lens))
    else:                                                                       # inquadra creatura e figura per intero
        Hs = max(hi.z, 1.7); cd.lens = 50
        tgt = Vector(((center.x + fig.location.x) / 2, (center.y + fig.location.y) / 2, 0.5 * Hs))
        dist = 0.68 * Hs / math.tan(math.atan(cd.sensor_width * 9 / 16 / 2 / cd.lens))
    cam.location = tgt + dist * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scn.render.filepath = os.path.join(a.out, f"{a.id}_c_scala.png"); bpy.ops.render.render(write_still=True); files.append(scn.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, f"{a.id}_stile_c.blend"), copy=True)
print("RESULT " + json.dumps({"ok": True, "files": [f.replace("\\", "/") for f in files]}))
