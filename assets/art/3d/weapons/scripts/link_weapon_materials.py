"""Write the materials of the modular weapon parts and link the imported GLBs to them.

Usage: python link_weapon_materials.py   (from the repository root, after Godot has imported the
GLBs once; import again afterwards)

Every `M_<name>` slot of assets/art/3d/weapons/parts/*.glb becomes
src/resources/weapons/surfaces/<name>.tres, a ShaderMaterial over weapon_part.gdshader and the
shared surfaces. Colours here are sRGB, as a painter picks them. Edit this table, not the .tres."""

import glob
import json
import os
import re
import struct

SURFACES = "assets/art/3d/weapons/surfaces/srf_%s_%s.webp"
MATERIALS = "src/resources/weapons/surfaces"
SHADER = "assets/art/shaders/weapon_part.gdshader"
PARTS = "assets/art/3d/weapons/parts/*.glb"

# name: (surface, tiles per metre (across, along), colour, light, dark, roughness, metallic, extras)
STEEL = {"wear": 0.55, "worn_colour": "f0f1ef", "worn_roughness": 0.22, "grime": 0.5, "contrast": 1.3}
IRON = {"wear": 0.9, "worn_colour": "dcdad6", "worn_roughness": 0.3, "grime": 0.7, "grime_colour": "2a211c", "contrast": 1.3}
WOOD = {"wear": 0.45, "worn_roughness": 0.42, "grime": 0.75, "contrast": 1.25, "relief": 1.2}
HIDE = {"wear": 0.65, "worn_roughness": 0.45, "grime": 0.7, "contrast": 1.2, "relief": 0.9}
CORD = {"wear": 0.35, "worn_roughness": 0.8, "grime": 0.9, "grime_colour": "3a2a1a", "contrast": 1.0, "relief": 0.9}
BRASS = {"wear": 0.8, "worn_colour": "f0cf83", "worn_roughness": 0.2, "grime": 0.9, "grime_colour": "3c3a20", "contrast": 0.9}
TABLE = {
    "steel": ("steel", (5.0, 5.0), "a3a5a6", "cbccca", "787a7c", 0.36, 0.55, STEEL),
    "serpent": ("steel", (4.0, 4.0), "86aaa8", "bcd8d1", "557673", 0.32, 0.5, {**STEEL, "ground_colour": "cfe3e0"}),
    "iron": ("iron", (5.0, 5.0), "7c7a79", "a19e9b", "504d4c", 0.48, 0.45, IRON),
    "lead": ("iron", (9.0, 9.0), "8b8d92", "aeb0b4", "63656b", 0.55, 0.45, {**IRON, "wear": 0.5}),
    "brass": ("iron", (8.0, 8.0), "b88a3e", "d9ae5f", "7d5a26", 0.34, 0.6, BRASS),
    "gold": ("bone", (8.0, 8.0), "d9a93c", "f0cd6a", "a87a22", 0.30, 0.85, {**BRASS, "grime": 0.3}),
    "copper": ("steel", (8.0, 8.0), "b8683f", "dd9468", "7c4129", 0.30, 0.6, {**BRASS, "worn_colour": "f2b48c", "grime_colour": "3f5a4c"}),
    "ash": ("wood", (6.0, 2.2), "a67a4d", "c79c6a", "74502f", 0.60, 0.0, {**WOOD, "worn_colour": "c9a273"}),
    "oak": ("wood", (6.0, 2.2), "835632", "a4744a", "54341d", 0.60, 0.0, {**WOOD, "worn_colour": "b08457"}),
    "linden": ("wood", (6.0, 2.2), "b98e5c", "d6b07d", "8a643c", 0.60, 0.0, {**WOOD, "worn_colour": "dcb98a"}),
    "redwood": ("wood", (6.0, 2.2), "86382c", "a65645", "551f19", 0.55, 0.0, {**WOOD, "worn_colour": "b98a63"}),
    "reed": ("bone", (7.0, 2.5), "b99c5c", "d8c184", "85703c", 0.55, 0.0, {**WOOD, "worn_colour": "dcc890", "contrast": 2.4}),
    "bark": ("wood", (9.0, 4.0), "5d4430", "7d6046", "38281c", 0.90, 0.0, {**WOOD, "worn_colour": "86694c", "contrast": 1.6}),
    "leather": ("leather", (6.0, 6.0), "6b4028", "8d5b3b", "3f2517", 0.60, 0.0, {**HIDE, "worn_colour": "a87a52"}),
    "oxblood": ("leather", (6.0, 6.0), "74261f", "97403a", "451410", 0.55, 0.0, {**HIDE, "worn_colour": "ad6350"}),
    "hide": ("leather", (10.0, 10.0), "4f4632", "706547", "2e291d", 0.75, 0.0, {**HIDE, "worn_colour": "7c7050"}),
    "cord": ("fibre", (30.0, 12.0), "cdb88b", "e8d8b3", "8f7a52", 0.85, 0.0, CORD),
    "waxed": ("fibre", (30.0, 12.0), "a9702f", "cf9a55", "6b431a", 0.48, 0.0, CORD),
    "hemp": ("fibre", (24.0, 10.0), "a98d5d", "cbb184", "715b38", 0.90, 0.0, CORD),
    "tarred": ("fibre", (24.0, 10.0), "2f2722", "4d4139", "17120f", 0.40, 0.0, {**CORD, "worn_colour": "6a594b", "grime_colour": "0d0a08"}),
    "sinew": ("fibre", (30.0, 12.0), "c79f6d", "e6c89c", "8a6640", 0.42, 0.0, CORD),
    "silk": ("fibre", (40.0, 12.0), "b56a22", "dd9a48", "733c10", 0.45, 0.0, {**CORD, "grime": 0.6}),
    "bone": ("bone", (7.0, 4.0), "ddcfaf", "f0e6cd", "b39d74", 0.50, 0.0, {**WOOD, "worn_colour": "f4ecd8", "grime": 0.85, "grime_colour": "5a4426"}),
    "tooth": ("bone", (12.0, 8.0), "e6dcc2", "f6f0de", "bba982", 0.28, 0.0, {**WOOD, "worn_colour": "fbf7ea", "grime": 0.9, "grime_colour": "5c4024"}),
    "horn": ("bone", (8.0, 5.0), "5b4632", "8d7350", "2f231a", 0.32, 0.0, {**WOOD, "worn_colour": "b89a6c", "contrast": 2.0}),
    "spine": ("bone", (10.0, 6.0), "8c8a56", "c2bd84", "4d4f2e", 0.38, 0.0, {**WOOD, "worn_colour": "ded7a6", "contrast": 2.0}),
    "scale": ("bone", (9.0, 6.0), "3f6f68", "77aa99", "1f403f", 0.22, 0.25, {**WOOD, "worn_colour": "a9cfb8", "contrast": 2.0}),
    "stone": ("stone", (9.0, 9.0), "7f7c76", "a5a29b", "545250", 0.75, 0.0, {"wear": 0.35, "worn_colour": "aaa79f", "grime": 0.6, "contrast": 1.4}),
    "slate": ("stone", (12.0, 12.0), "4b5058", "6d737c", "2d3036", 0.62, 0.0, {"wear": 0.7, "worn_colour": "8c929b", "grime": 0.6, "contrast": 1.2}),
    "clay": ("stone", (11.0, 11.0), "a75f41", "c98260", "713a27", 0.82, 0.0, {"wear": 0.4, "worn_colour": "d69876", "grime": 0.75, "contrast": 1.1}),
    "celadon": ("stone", (8.0, 8.0), "7fa58f", "a7c6b0", "55796a", 0.16, 0.0, {"wear": 0.6, "worn_colour": "c3a27c", "worn_roughness": 0.6, "grime": 0.5, "contrast": 0.5, "relief": 0.1}),
    "water": ("bone", (6.0, 6.0), "2f5d63", "5e979a", "173a40", 0.06, 0.0, {"wear": 0.0, "grime": 0.1, "contrast": 0.4, "relief": 0.15}),
    "feather": ("bone", (30.0, 30.0), "e4e0d6", "f6f3ec", "b9b2a4", 0.80, 0.0, {"wear": 0.0, "grime": 0.45, "contrast": 1.4, "relief": 0.6}),
    "greyfeather": ("bone", (30.0, 30.0), "7d8794", "a3adb8", "4c5562", 0.75, 0.0, {"wear": 0.0, "grime": 0.45, "contrast": 1.6, "relief": 0.6}),
    "glue": ("bone", (6.0, 3.0), "6b431c", "94632c", "42270c", 0.16, 0.0, {"wear": 0.3, "worn_colour": "d8a862", "grime": 0.6, "relief": 0.3, "inner_colour": "7a3d0c", "inner_energy": 0.10}),
    "wax": ("bone", (9.0, 9.0), "d9a441", "f1cd7c", "a87423", 0.36, 0.0, {"wear": 0.4, "worn_colour": "f6dc9c", "grime": 0.6, "relief": 0.4, "inner_colour": "a8640f", "inner_energy": 0.14}),
    "resin": ("bone", (7.0, 7.0), "b8611a", "e39a3c", "6e3208", 0.10, 0.0, {"wear": 0.3, "worn_colour": "f3b75c", "grime": 0.4, "relief": 0.2, "inner_colour": "c4560a", "inner_energy": 0.35}),
    "pitch": ("stone", (6.0, 6.0), "1b1815", "2f2a26", "0c0a09", 0.16, 0.0, {"wear": 0.3, "worn_colour": "4b433b", "grime": 0.3, "contrast": 0.6, "relief": 0.2, "grime_colour": "060505"}),
    "trace_cedar": ("bone", (20.0, 20.0), "6fae5c", "a5dc8b", "3f7434", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "5fae48", "inner_energy": 0.9}),
    "trace_plains": ("bone", (20.0, 20.0), "e0b64a", "f7dc8e", "a87c22", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "d99a22", "inner_energy": 0.9}),
    "trace_vales": ("bone", (20.0, 20.0), "c86a4a", "eb9b7c", "8a3b24", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "c84a22", "inner_energy": 0.9}),
    "trace_narrows": ("bone", (20.0, 20.0), "8f6fc4", "bba0e8", "583f86", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "7345c0", "inner_energy": 0.9}),
    "trace_floe": ("bone", (20.0, 20.0), "7cc4dc", "b8e6f4", "3f8aa6", 0.35, 0.0, {"wear": 0.0, "grime": 0.0, "inner_colour": "3aa6cc", "inner_energy": 0.9}),
}


def colour(text):
    r, g, b = (int(text[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return "Color(%.4f, %.4f, %.4f, 1)" % (r, g, b)


def value(key, v):
    if key.endswith("colour"):
        return colour(v)
    if isinstance(v, tuple):
        return "Vector2(%s, %s)" % v
    return repr(v)


def write_material(name):
    surface, tiles, base, light, dark, rough, metal, extra = TABLE[name]
    params = {
        "tiles": tiles, "colour": base, "light_colour": light, "dark_colour": dark,
        "roughness": rough, "metallic": metal, **extra,
    }
    lines = ['[gd_resource type="ShaderMaterial" format=3]', ""]
    lines.append('[ext_resource type="Shader" path="res://%s" id="1"]' % SHADER)
    for i, kind in ((2, "detail"), (3, "normal")):
        lines.append('[ext_resource type="Texture2D" path="res://%s" id="%d"]' % (SURFACES % (surface, kind), i))
    lines += ["", "[resource]", 'resource_name = "%s"' % name, "render_priority = 0", 'shader = ExtResource("1")']
    lines.append('shader_parameter/detail_map = ExtResource("2")')
    lines.append('shader_parameter/relief_map = ExtResource("3")')
    lines += ["shader_parameter/%s = %s" % (k, value(k, v)) for k, v in sorted(params.items())]
    with open(os.path.join(MATERIALS, name + ".tres"), "w") as f:
        f.write("\n".join(lines) + "\n")


def slots(path):
    with open(path, "rb") as f:
        data = f.read()
    size = struct.unpack("<I", data[12:16])[0]
    return [m["name"] for m in json.loads(data[20 : 20 + size]).get("materials", [])]


def link(path):
    """Point each material slot of the import to its .tres."""
    use = {
        slot: {
            "use_external/enabled": True,
            "use_external/fallback_path": "res://%s/%s.tres" % (MATERIALS, slot[2:]),
            "use_external/path": "res://%s/%s.tres" % (MATERIALS, slot[2:]),
        }
        for slot in slots(path)
        if slot[2:] in TABLE
    }
    with open(path + ".import") as f:
        text = f.read()
    block = "_subresources=" + json.dumps({"materials": use}, indent=0)
    text = re.sub(r"_subresources=\{.*?\n?\}(?=\n[a-z]|\s*$)", lambda _: block, text, count=1, flags=re.S)
    text = text.replace("meshes/ensure_tangents=false", "meshes/ensure_tangents=true")
    with open(path + ".import", "w") as f:
        f.write(text)
    missing = [s for s in slots(path) if s[2:] not in TABLE]
    if missing:
        print("NO MATERIAL", path, missing)


if __name__ == "__main__":
    os.makedirs(MATERIALS, exist_ok=True)
    for material in TABLE:
        write_material(material)
    for glb in sorted(glob.glob(PARTS)):
        link(glb)
    print("MATERIALS", len(TABLE))
