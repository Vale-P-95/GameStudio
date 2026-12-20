"""Materiali del Bonnacon.
Uso: blender -b bonnacon.blend --python 02_materials.py -- [--bake-fallback]
Le mappe PBR vengono cercate in ../materials/maps (export di Material Maker dai grafi
bonnacon_pelo.ptex e bonnacon_corno.ptex). Con --bake-fallback, se mancano, vengono
generate in Blender con lo stesso schema dei grafi (perlin stirato + fbm, colorize).
"""
import bpy, os, sys, math, glob
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BASE = os.path.dirname(bpy.data.filepath)
MAPS = os.path.join(BASE, "materials", "maps")
os.makedirs(MAPS, exist_ok=True)
scn = bpy.context.scene

def find_map(prefix, roles):
    for r in roles:
        hits = sorted(glob.glob(os.path.join(MAPS, f"{prefix}*{r}*.png")))
        if hits:
            return hits[0]
    return None

# ------------------------------------------------------------------ fallback: bake procedurale tileable
def torus_noise(nt, uv_sep, ru, rv, detail, rough, x=0):
    L = nt.links
    def m(op, a, b=None, val=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        L.new(a, n.inputs[0])
        if b is not None: L.new(b, n.inputs[1])
        if val is not None: n.inputs[1].default_value = val
        return n.outputs[0]
    u = m('MULTIPLY', uv_sep.outputs[0], val=2 * math.pi)
    v = m('MULTIPLY', uv_sep.outputs[1], val=2 * math.pi)
    cu = m('MULTIPLY', m('COSINE', u), val=ru); su = m('MULTIPLY', m('SINE', u), val=ru)
    cv = m('MULTIPLY', m('COSINE', v), val=rv); sv = m('MULTIPLY', m('SINE', v), val=rv)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    L.new(cu, comb.inputs[0]); L.new(su, comb.inputs[1]); L.new(cv, comb.inputs[2])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = rough
    L.new(comb.outputs[0], nz.inputs["Vector"])
    w = m('ADD', sv, val=x)
    L.new(w, nz.inputs["W"])
    return nz.outputs["Fac"]

def ramp(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    while len(el) > len(stops): el.remove(el[-1])
    while len(el) < len(stops): el.new(0.5)
    for e, (p, c) in zip(el, stops):
        e.position = p; e.color = (*c, 1.0)
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]

def bake_set(prefix, spec):
    """spec: ru/rv per due rumori, blend, stop colore e rugosita'."""
    me = bpy.data.meshes.new("BakePlane")
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(); 
    for li, uv in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[li].uv = uv
    ob = bpy.data.objects.new("BakePlane", me); scn.collection.objects.link(ob)
    mat = bpy.data.materials.new("BakeMat"); ob.data.materials.append(mat)
    nt = mat.node_tree; nt.nodes.clear(); L = nt.links
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["UV"], sep.inputs[0])
    a = torus_noise(nt, sep, *spec["n1"])
    b = torus_noise(nt, sep, *spec["n2"], x=11.0)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = spec["blend"]
    mix.inputs[0].default_value = spec["amount"]
    L.new(b, mix.inputs[6]); L.new(a, mix.inputs[7])
    h = mix.outputs[2]
    bc = ramp(nt, h, spec["albedo"]); rg = ramp(nt, h, spec["rough"])
    emi = nt.nodes.new("ShaderNodeEmission")
    img_node = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = img_node
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    scn.render.engine = 'CYCLES'; scn.cycles.samples = 4; scn.cycles.device = 'CPU'
    scn.render.bake.margin = 0
    res = {}
    for role, src, cs in (("BC", bc, 'sRGB'), ("R", rg, 'Non-Color'), ("H", h, 'Non-Color')):
        img = bpy.data.images.new(f"T_{prefix}_{role}", 1024, 1024)
        img.colorspace_settings.name = cs
        img_node.image = img
        L.new(src, emi.inputs[0]); L.new(emi.outputs[0], out.inputs[0])
        bpy.ops.object.bake(type='EMIT')
        p = os.path.join(MAPS, f"T_{prefix}_{role}.png")
        img.filepath_raw = p; img.file_format = 'PNG'; img.save(); res[role] = p
    # normale tangente dal rilievo
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = spec["bump"]; bump.inputs["Distance"].default_value = 0.02
    L.new(h, bump.inputs["Height"]); L.new(bump.outputs[0], bsdf.inputs["Normal"]); L.new(bsdf.outputs[0], out.inputs[0])
    img = bpy.data.images.new(f"T_{prefix}_N", 1024, 1024); img.colorspace_settings.name = 'Non-Color'
    img_node.image = img
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    p = os.path.join(MAPS, f"T_{prefix}_N.png"); img.filepath_raw = p; img.file_format = 'PNG'; img.save(); res["N"] = p
    bpy.data.objects.remove(ob); bpy.data.materials.remove(mat)
    return res

FUR = dict(n1=(7.6, 0.5, 4, 0.6), n2=(0.8, 0.8, 5, 0.55), blend='OVERLAY', amount=0.65, bump=0.6,
           albedo=[(0, (0.20, 0.08, 0.03)), (0.45, (0.42, 0.18, 0.06)), (0.8, (0.58, 0.30, 0.11)), (1, (0.72, 0.45, 0.20))],
           rough=[(0, (0.95,) * 3), (1, (0.70,) * 3)])
HORN = dict(n1=(0.3, 6.4, 3, 0.5), n2=(1.9, 1.9, 4, 0.5), blend='MULTIPLY', amount=0.7, bump=0.8,
            albedo=[(0, (0.08, 0.05, 0.03)), (0.5, (0.24, 0.15, 0.09)), (1, (0.50, 0.38, 0.25))],
            rough=[(0, (0.65,) * 3), (1, (0.40,) * 3)])

def maps_for(mm_prefix, fb_prefix, spec):
    m = {"BC": find_map(mm_prefix, ["albedo", "color", "_BC"]),
         "R": find_map(mm_prefix, ["rough", "_R."]),
         "N": find_map(mm_prefix, ["normal", "_N."]),
         "H": find_map(mm_prefix, ["height", "depth", "_H."])}
    if all(m.values()):
        print("MAPS da Material Maker:", m); return m, "material_maker"
    if "--bake-fallback" in argv:
        fb = {r: find_map(f"T_{fb_prefix}", [f"_{r}."]) for r in ("BC", "R", "N", "H")}
        if not all(fb.values()):
            fb = bake_set(fb_prefix, spec)
        print("MAPS fallback Blender:", fb); return fb, "fallback_blender"
    raise SystemExit(f"Mappe mancanti per {mm_prefix} in {MAPS}")

fur_maps, fur_src = maps_for("bonnacon_pelo", "Pelo", FUR)
horn_maps, horn_src = maps_for("bonnacon_corno", "Corno", HORN)

# ------------------------------------------------------------------ materiali
def new_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, nt, bsdf

def tex(nt, path, cs, scale=1.0):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True)
    n.image.colorspace_settings.name = cs
    if scale != 1.0:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0])
    return n

def normal(nt, bsdf, path, strength, scale):
    t = tex(nt, path, 'Non-Color', scale); nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = strength
    nt.links.new(t.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])

def mix(nt, fac, a, b, blend='MIX'):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.blend_type = blend
    L = nt.links
    (L.new(fac, n.inputs[0]) if not isinstance(fac, float) else n.inputs[0].__setattr__("default_value", fac))
    for sock, v in ((n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, tuple): sock.default_value = (*v, 1.0)
        else: L.new(v, sock)
    return n.outputs[2]

# Pelo + posteriore annerito/fumante (maschera vertex color R) + muso (G)
m, nt, bsdf = new_mat("M_Pelo"); L = nt.links
S = 2.5
bc = tex(nt, fur_maps["BC"], 'sRGB', S); rg = tex(nt, fur_maps["R"], 'Non-Color', S)
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "Maschera"
sep = nt.nodes.new("ShaderNodeSeparateColor"); L.new(attr.outputs["Color"], sep.inputs[0])
tc = nt.nodes.new("ShaderNodeTexCoord")
cn = nt.nodes.new("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 7.0; cn.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], cn.inputs["Vector"])
char_col = ramp(nt, cn.outputs["Fac"], [(0.35, (0.012, 0.010, 0.009)), (0.65, (0.07, 0.05, 0.04))])
muzzle = mix(nt, sep.outputs[1], bc.outputs[0], (0.30, 0.17, 0.13))
base = mix(nt, sep.outputs[0], muzzle, char_col)
L.new(base, bsdf.inputs["Base Color"])
rmix = nt.nodes.new("ShaderNodeMix"); rmix.data_type = 'FLOAT'
L.new(sep.outputs[0], rmix.inputs[0]); L.new(rg.outputs[0], rmix.inputs[2]); rmix.inputs[3].default_value = 0.92
L.new(rmix.outputs[0], bsdf.inputs["Roughness"])
# braci: bande sottili del rumore, solo dove il pelo e' carbonizzato
crack = ramp(nt, cn.outputs["Fac"], [(0.60, (0, 0, 0)), (0.625, (1, 1, 1)), (0.65, (0, 0, 0))])
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0
L.new(sep.outputs[0], pw.inputs[0])
em = nt.nodes.new("ShaderNodeMath"); em.operation = 'MULTIPLY'
bw = nt.nodes.new("ShaderNodeRGBToBW"); L.new(crack, bw.inputs[0])
L.new(bw.outputs[0], em.inputs[0]); L.new(pw.outputs[0], em.inputs[1])
bsdf.inputs["Emission Color"].default_value = (1.0, 0.32, 0.05, 1.0)
emk = nt.nodes.new("ShaderNodeMath"); emk.operation = 'MULTIPLY'; emk.inputs[1].default_value = 6.0
L.new(em.outputs[0], emk.inputs[0]); L.new(emk.outputs[0], bsdf.inputs["Emission Strength"])
normal(nt, bsdf, fur_maps["N"], 0.5, S)
M_PELO = m

# Criniera bionda: stesse mappe del pelo, rimappate su toni biondi
m, nt, bsdf = new_mat("M_Criniera"); L = nt.links
bc = tex(nt, fur_maps["BC"], 'sRGB', 1.0)
bw = nt.nodes.new("ShaderNodeRGBToBW"); L.new(bc.outputs[0], bw.inputs[0])
L.new(ramp(nt, bw.outputs[0], [(0.15, (0.38, 0.22, 0.06)), (0.4, (0.70, 0.48, 0.16)), (0.7, (0.88, 0.70, 0.36))]), bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.65
bsdf.inputs["Sheen Weight"].default_value = 0.4
normal(nt, bsdf, fur_maps["N"], 0.6, 1.0)
M_CRIN = m

m, nt, bsdf = new_mat("M_Corno"); L = nt.links
L.new(tex(nt, horn_maps["BC"], 'sRGB').outputs[0], bsdf.inputs["Base Color"])
L.new(tex(nt, horn_maps["R"], 'Non-Color').outputs[0], bsdf.inputs["Roughness"])
normal(nt, bsdf, horn_maps["N"], 0.7, 1.0)
M_CORNO = m

m, nt, bsdf = new_mat("M_Zoccolo"); L = nt.links
L.new(mix(nt, 0.8, tex(nt, horn_maps["BC"], 'sRGB').outputs[0], (0.035, 0.028, 0.024)), bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.6
normal(nt, bsdf, horn_maps["N"], 0.7, 1.0)
M_ZOCC = m

m, nt, bsdf = new_mat("M_Occhi")
bsdf.inputs["Base Color"].default_value = (0.02, 0.012, 0.008, 1); bsdf.inputs["Roughness"].default_value = 0.12
M_OCCHI = m

# contorno NPR a scafo invertito (skill blender-stylized-npr), solo corpo e corna
m = bpy.data.materials.get("M_Contorno") or bpy.data.materials.new("M_Contorno")
nt = m.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
e.inputs["Color"].default_value = (0.03, 0.02, 0.015, 1); nt.links.new(e.outputs[0], o.inputs[0])
m.use_backface_culling = True
M_OUT = m

assign = {"Corpo": M_PELO, "Criniera": M_CRIN, "Corna": M_CORNO, "Zoccoli": M_ZOCC, "Occhi": M_OCCHI}
for name, mat in assign.items():
    ob = bpy.data.objects[name]; ob.data.materials.clear(); ob.data.materials.append(mat)
for name in ("Corpo", "Corna"):
    ob = bpy.data.objects[name]; ob.data.materials.append(M_OUT)
    for md in [md for md in ob.modifiers if md.name == "NPR_Contorno"]: ob.modifiers.remove(md)
    so = ob.modifiers.new("NPR_Contorno", 'SOLIDIFY')
    so.thickness = 0.012; so.offset = 1.0; so.use_flip_normals = True; so.use_rim = False
    so.material_offset = 1
scn["mappe_origine"] = f"pelo={fur_src}, corno={horn_src}"
print("ORIGINE MAPPE", scn["mappe_origine"])
bpy.ops.wm.save_mainfile()
