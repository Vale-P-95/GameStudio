"""Workflow A (solo Blender): monta l'high poly scolpito da 06_sdf_highpoly.py e gli dà i materiali.

Uso: blender -b --factory-startup --python 07_build_A.py -- <cartella_ply> <out.blend>
Collezione HIGH: Corpo_high (corpo + criniera + coda, colori per vertice R carbonizzato, G criniera, B muso),
Corna_high, Zoccoli_high, Occhi_high. Materiali procedurali che leggono i colori per vertice.
"""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
HIGH = bpy.data.collections.new("HIGH"); bpy.context.scene.collection.children.link(HIGH)

def imp(fn, name):
    bpy.ops.wm.ply_import(filepath=os.path.join(SRC, fn))
    ob = bpy.context.selected_objects[0]; ob.name = name; ob.data.name = name
    for c in ob.users_collection: c.objects.unlink(ob)
    HIGH.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    return m, nt, bs

def L(nt, a, b): nt.links.new(a, b)

def ramp(nt, src, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
    while len(el) < len(stops): el.new(0.5)
    for e, (p, c) in zip(el, stops): e.position = p; e.color = (*c, 1)
    L(nt, src, r.inputs[0]); return r.outputs[0]

def mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'
    for s, x in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, tuple): s.default_value = (*x, 1)
        elif isinstance(x, float): s.default_value = x
        else: L(nt, x, s)
    return n.outputs[2]

def noise(nt, scale, detail=4):
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    L(nt, tc.outputs["Object"], nz.inputs["Vector"]); return nz.outputs["Fac"]

def streak(nt):
    """Rumore stirato in verticale: ciocche e fili della criniera."""
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (45, 45, 3)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 3
    L(nt, tc.outputs["Object"], mp.inputs[0]); L(nt, mp.outputs[0], nz.inputs["Vector"]); return nz.outputs["Fac"]

# --- pelo, criniera, muso e carbonizzato su un solo materiale
corpo = imp("corpo_high.ply", "Corpo_high")
m, nt, bs = mat("M_A_Corpo")
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"
sep = nt.nodes.new("ShaderNodeSeparateColor"); L(nt, at.outputs["Color"], sep.inputs[0])
fur = ramp(nt, noise(nt, 6.0), [(0.3, (0.42, 0.22, 0.07)), (0.7, (0.62, 0.37, 0.13))])
belly = nt.nodes.new("ShaderNodeSeparateXYZ"); tc = nt.nodes.new("ShaderNodeTexCoord"); L(nt, tc.outputs["Object"], belly.inputs[0])
legs = nt.nodes.new("ShaderNodeMapRange"); L(nt, belly.outputs[2], legs.inputs[0])
legs.inputs[1].default_value = 0.9; legs.inputs[2].default_value = 0.35
col = mix(nt, legs.outputs[0], fur, (0.17, 0.09, 0.04))                         # zampe piu' scure, come nel concept
mane = ramp(nt, streak(nt), [(0.35, (0.55, 0.36, 0.10)), (0.65, (0.86, 0.66, 0.30))])
col = mix(nt, sep.outputs[1], col, mane)
col = mix(nt, sep.outputs[2], col, (0.09, 0.07, 0.07))                          # musello
charc = ramp(nt, noise(nt, 9.0, 6), [(0.4, (0.025, 0.02, 0.02)), (0.7, (0.09, 0.07, 0.06))])
col = mix(nt, sep.outputs[0], col, charc)
L(nt, col, bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.75
# braci nelle crepe: emissione dove il carbonizzato e' pieno e il rumore e' in banda stretta
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(nt, at.outputs["Alpha"], inv.inputs[1])
bw = nt.nodes.new("ShaderNodeMath"); bw.operation = 'POWER'; L(nt, inv.outputs[0], bw.inputs[0]); bw.inputs[1].default_value = 2.0   # fondo delle crepe (alfa del colore per vertice)
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; L(nt, sep.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 3
mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; L(nt, bw.outputs[0], mu.inputs[0]); L(nt, pw.outputs[0], mu.inputs[1])
mu2 = nt.nodes.new("ShaderNodeMath"); mu2.operation = 'MULTIPLY'; L(nt, mu.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = 6
bs.inputs["Emission Color"].default_value = (1.0, 0.38, 0.08, 1); L(nt, mu2.outputs[0], bs.inputs["Emission Strength"])
corpo.data.materials.append(m)

corna = imp("corna_high.ply", "Corna_high")
m, nt, bs = mat("M_A_Corna")
sx = nt.nodes.new("ShaderNodeSeparateXYZ"); tc = nt.nodes.new("ShaderNodeTexCoord"); L(nt, tc.outputs["Object"], sx.inputs[0])
ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; L(nt, sx.outputs[0], ab.inputs[0])
L(nt, ramp(nt, ab.outputs[0], [(0.22, (0.42, 0.36, 0.28)), (0.38, (0.16, 0.11, 0.08))]), bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.45
corna.data.materials.append(m)

zocc = imp("zoccoli_high.ply", "Zoccoli_high")
m, nt, bs = mat("M_A_Zoccoli"); bs.inputs["Base Color"].default_value = (0.07, 0.05, 0.04, 1); bs.inputs["Roughness"].default_value = 0.5
zocc.data.materials.append(m)

occhi = imp("occhi_high.ply", "Occhi_high")
m, nt, bs = mat("M_A_Occhi"); bs.inputs["Base Color"].default_value = (0.35, 0.12, 0.03, 1); bs.inputs["Roughness"].default_value = 0.1
occhi.data.materials.append(m)

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in HIGH.objects)
print("TRIANGOLI_HIGH", tris)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
