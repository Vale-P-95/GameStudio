"""Prova di andata e ritorno della proiezione: verifica split_views.py e project_reference.py senza crediti.

Uso: blender -b -P prova_andata_ritorno.py -- cartella_di_prova
(oppure con il modulo bpy 5.3: python prova_andata_ritorno.py -- cartella_di_prova)

Crea una Suzanne con un colore noto (scacchiera e gradiente), la renderizza in quattro viste ortografiche, monta le
viste in una tavola come farebbe Higgsfield, la ritaglia, proietta le viste su una copia con base color grigia e
confronta la texture ottenuta con quella vera sui texel interni coperti. Stampa l'errore medio (0-255).
Prova del 21/12/2026 con Blender 5.3.1: errore medio 1,5 su 255, 99° percentile 26 (solo i bordi della scacchiera).
"""
import bpy, math, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "prova_fedelta"
import os; os.makedirs(out, exist_ok=True); out = os.path.abspath(out)
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.mesh.primitive_monkey_add(size=2)
ob = bpy.context.active_object; ob.name = "Test"
sub = ob.modifiers.new("s", 'SUBSURF'); sub.levels = 2
bpy.ops.object.modifier_apply(modifier="s")
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(island_margin=0.01); bpy.ops.object.mode_set(mode='OBJECT')
# materiale verità: colore dalle coordinate (gradiente + scacchiera)
m = bpy.data.materials.new("Verita"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord"); chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 3
chk.inputs["Color1"].default_value = (0.8,0.25,0.05,1); chk.inputs["Color2"].default_value = (0.1,0.45,0.7,1)
grad = nt.nodes.new("ShaderNodeSeparateXYZ"); mix = nt.nodes.new("ShaderNodeMix"); mix.data_type='RGBA'
nt.links.new(tc.outputs["Object"], chk.inputs["Vector"]); nt.links.new(tc.outputs["Object"], grad.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1
nt.links.new(grad.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], mix.inputs["Factor"])
nt.links.new(chk.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value=(0.95,0.85,0.3,1)
em = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(mix.outputs[2], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0])
ob.data.materials.append(m)
w = bpy.data.worlds.new("W"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.5,0.5,0.5,1)
scn.render.engine='CYCLES'; scn.cycles.device='CPU'; scn.cycles.samples=8
scn.view_settings.view_transform='Standard'
scn.render.resolution_x = scn.render.resolution_y = 512
cd = bpy.data.cameras.new("C"); cd.type='ORTHO'; cd.ortho_scale = 3.2
cam = bpy.data.objects.new("C", cd); scn.collection.objects.link(cam); scn.camera = cam
dirs = {"front":(0,1,0),"left":(-1,0,0),"back":(0,-1,0),"right":(1,0,0)}
for n,d in dirs.items():
    d = Vector(d); cam.location = -d*10
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    scn.render.filepath = f"{out}/render_{n}.png"; bpy.ops.render.render(write_still=True)
# bake della verità sulla UV, per il confronto
img = bpy.data.images.new("verita", 1024, 1024); t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.nodes.active = t
ob.select_set(True); bpy.context.view_layer.objects.active = ob
scn.render.bake.margin = 8; bpy.ops.object.bake(type='EMIT')
img.filepath_raw = f"{out}/verita_uv.png"; img.file_format='PNG'; img.save()
nt.nodes.remove(t)
# materiale "di gioco" con una base color grigia da sostituire
g = bpy.data.materials.new("Gioco"); g.use_nodes = True
base = bpy.data.images.new("T_Test_BC", 1024, 1024); base.generated_color=(0.5,0.5,0.5,1)
base.filepath_raw = f"{out}/T_Test_BC.png"; base.file_format='PNG'; base.save()
bt = g.node_tree.nodes.new("ShaderNodeTexImage"); bt.image = base
g.node_tree.links.new(bt.outputs["Color"], g.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
ob.data.materials[0] = g
bpy.ops.wm.save_as_mainfile(filepath=f"{out}/test.blend")

# ---- tavola, ritaglio, proiezione, confronto
import runpy
import numpy as np
from PIL import Image, ImageFilter
here = os.path.dirname(os.path.abspath(__file__))
ims = [Image.open(f"{out}/render_{n}.png").convert("RGB") for n in ["front", "left", "back", "right"]]
tav = Image.new("RGB", (sum(i.width for i in ims) + 60 * 5, 640), ims[0].getpixel((2, 2)))
x = 60
for i in ims:
    tav.paste(i, (x, 64)); x += i.width + 60
tav.save(f"{out}/tavola.png")
sys.argv = ["split_views.py", f"{out}/tavola.png", "--out", f"{out}/viste", "--size", "1024"]
runpy.run_path(os.path.join(here, "split_views.py"), run_name="__main__")
bpy.ops.wm.open_mainfile(filepath=f"{out}/test.blend")
sys.argv = ["x", "--", "--object", "Test", "--views", f"{out}/viste", "--out", f"{out}/T_Test_BC_proj.png", "--res", "1024"]
runpy.run_path(os.path.join(here, "project_reference.py"), run_name="__main__")
t = np.asarray(Image.open(f"{out}/verita_uv.png").convert("RGB")).astype(float)
p = np.asarray(Image.open(f"{out}/T_Test_BC_proj.png").convert("RGB")).astype(float)
isl = np.asarray(Image.fromarray(((t.sum(-1) > 0) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(21))) > 0
cov = np.asarray(Image.open(f"{out}/T_Test_BC_proj_coverage.png").convert("L")) > 250
e = np.abs(t - p).mean(-1)[isl & cov]
print(f"PROVA: texel interni coperti {e.size}, errore medio {e.mean():.2f}/255, 99° percentile {np.percentile(e, 99):.1f}")
