"""Blender materials from the shared surfaces, for the model scripts of the builders.

    sys.path.insert(0, "<repo>/tools/art/material_maker")
    import surface_library
    mat = surface_library.material("coral_plaster", "pesca")
    tile = surface_library.tile("coral_plaster")   # metres per tile: uv = metres / tile

Principled material with albedo and normal (+Y, the Blender convention). RGBA albedo becomes an
alpha cutout (glTF alphaMode MASK, double sided); surface_<name>_<variant>_emission.png, if
present, drives the emission (charcoal "brace"). UVs are the builder's job: no Mapping node.
The surfaces folder has a .gdignore: export GLB with the textures embedded (or copied next to
the model), never a reference to that folder.
"""
import os

from surface_materials import RECIPES, SIZES

SURFACES = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..",
                                        "assets", "art", "environments", "materials", "surfaces"))

# name: (metres per tile, roughness, metallic)
SPECS = {name: (SIZES[name], RECIPES[name][3], 0.0) for name in RECIPES}
for _name in ("iron", "hp_iron", "iron_worn", "bronze"):
    SPECS[_name] = SPECS[_name][:2] + (1.0,)
SPECS.update({
    # the Narrows (narrows_materials.py)
    "coral_plaster": (4, 1.0, 0.0),
    "sea_slate": (4, 0.95, 0.0),
    "flag_coast": (6, 1.0, 0.0),
    "salt_crust": (2, 0.85, 0.0),
    "copper_dome": (4, 0.75, 0.5),
    "fish_net": (1, 1.0, 0.0),
    "wave_frieze": (2, 1.0, 0.0),  # the painted band is at v 0.33-0.67
    # Cedar Deep (cedar_materials.py)
    "cedar_shakes": (2, 1.0, 0.0),
    "kiln_clay": (2, 1.0, 0.0),
    "charcoal": (1, 0.95, 0.0),
    "resin": (0.5, 0.3, 0.0),
    "moss_stone": (2, 1.0, 0.0),
    "herb_bundle": (0.6, 1.0, 0.0),
    "bark_shred": (2, 1.0, 0.0),
})


def tile(name):
    """Metres covered by one repetition of the surface."""
    return SPECS[name][0]


def paths(name, variant=None):
    """Texture files of a surface: {"albedo": ..., "normal": ..., "emission": ... (optional)}."""
    if name not in SPECS:
        raise KeyError("unknown surface %r" % name)
    stem = os.path.join(SURFACES, "surface_%s" % name)
    colour = "%s_%s" % (stem, variant) if variant else stem
    albedo = next((p for p in (colour + "_albedo.png", colour + "_albedo.jpg") if os.path.isfile(p)), None)
    if albedo is None:
        raise FileNotFoundError("no albedo for surface %r, variant %r" % (name, variant))
    out = {"albedo": albedo, "normal": stem + "_normal.png"}
    if not os.path.isfile(out["normal"]):
        raise FileNotFoundError(out["normal"])
    if os.path.isfile(colour + "_emission.png"):
        out["emission"] = colour + "_emission.png"
    return out


def material(name, variant=None):
    """The material "M_surface_<name>[_<variant>]", created once per .blend file."""
    import bpy  # here, so that SPECS and paths() also work outside Blender

    label = "M_surface_%s" % name + ("_%s" % variant if variant else "")
    if label in bpy.data.materials:
        return bpy.data.materials[label]
    files = paths(name, variant)
    _, roughness, metallic = SPECS[name]

    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    def texture(kind, data=False):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(files[kind], check_existing=True)
        if data:
            node.image.colorspace_settings.name = "Non-Color"
        return node

    albedo = texture("albedo")
    links.new(albedo.outputs["Color"], bsdf.inputs["Base Color"])
    normal = nodes.new("ShaderNodeNormalMap")
    links.new(texture("normal", data=True).outputs["Color"], normal.inputs["Color"])
    links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
    cutout = albedo.image.depth == 32  # RGBA
    if cutout:
        # Round = cutoff 0.5: the glTF exporter reads it as alphaMode MASK
        threshold = nodes.new("ShaderNodeMath")
        threshold.operation = "ROUND"
        links.new(albedo.outputs["Alpha"], threshold.inputs[0])
        links.new(threshold.outputs[0], bsdf.inputs["Alpha"])
    mat.use_backface_culling = not cutout
    if "emission" in files:
        links.new(texture("emission").outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    return mat
