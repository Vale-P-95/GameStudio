"""Ultimo passo dello squonk: riunisce occhi, palpebre e lacrime, assegna le texture ed esporta il GLB di gioco.

blender -b con_clip.blend -P gioco.py -- cartella_texture uscita.glb
"""

import os
import shutil
import sys
import tempfile

import bpy

TEX, OUT = sys.argv[sys.argv.index("--") + 1 :]
NAMED = tempfile.mkdtemp()


def join(name, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name


def picture(nt, file, space):
    node = nt.nodes.new("ShaderNodeTexImage")
    # l'esportatore prende il nome del file, ed e' il nome con cui Godot estrae la texture
    copy = os.path.join(NAMED, "T_Squonk" + file[1:])
    if not os.path.exists(copy):
        shutil.copy(os.path.join(TEX, file), copy)
    node.image = bpy.data.images.load(copy, check_existing=True)
    node.image.colorspace_settings.name = space
    return node


def dress(name, colour=None, orm=None, normal=None, rough=0.5, alpha=1.0):
    mat = bpy.data.materials[name]
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Alpha"].default_value = alpha
    if colour:
        nt.links.new(picture(nt, colour, "sRGB").outputs[0], bsdf.inputs["Base Color"])
    if orm:
        split = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(picture(nt, orm, "Non-Color").outputs[0], split.inputs[0])
        nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
        nt.links.new(split.outputs[2], bsdf.inputs["Metallic"])
        group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        group.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        node = nt.nodes.new("ShaderNodeGroup")
        node.node_tree = group
        nt.links.new(split.outputs[0], node.inputs["Occlusion"])
    if normal:
        bump = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(picture(nt, normal, "Non-Color").outputs[0], bump.inputs[1])
        nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])


def pieces(*prefixes):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(prefixes)]


join("Eyes", pieces("Eye_"))
join("Lids", pieces("Lid_", "Hairs"))
join("Tears", pieces("Tears_"))
dress("M_Squonk", "F_BC.png", "F_ORM.png", "F_N.png")
dress("M_Squonk_Eyes", "F_Eyes.png", rough=0.08)
dress("M_Squonk_Lids", "F_Eyes.png", rough=0.5)
dress("M_Squonk_Tears", rough=0.03, alpha=0.4)
bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(OUT),
    export_format="GLB",
    export_skins=True,
    export_tangents=False,
    export_animations=True,
    export_animation_mode="ACTIONS",
    export_force_sampling=True,
    export_frame_step=1,
    export_optimize_animation_size=True,
    export_image_format="JPEG",
    export_image_quality=96,
)
print("PEZZI", [(o.name, len(o.data.polygons)) for o in bpy.data.objects if o.type == "MESH"])
