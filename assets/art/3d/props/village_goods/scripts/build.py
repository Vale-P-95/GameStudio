"""Builds the goods: python3 build.py OUTPUT_FOLDER [name ...]

Writes OUTPUT/<name>/<name>.glb and OUTPUT/goods.json with
triangles, sizes and grips. The GLB files point to the shared atlas beside their folders.
"""

import json
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

from carried import CARRIED
from shapes import Solid

try:
    from stations import STATIONS
except ModuleNotFoundError:
    STATIONS = {}

COLOUR, RELIEF = "village_goods_color.png", "village_goods_normal.png"


def _material() -> bpy.types.Material:
    made = bpy.data.materials.new("M_HP_HouseKit")  # the name that receives the sepia outline
    return made


def _schema(path: Path) -> None:
    """Material of the kits: shared outside textures, no metal, rough, vertex colour on top."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    data = json.loads(raw[20:20 + size])
    data["extensionsUsed"] = sorted({*data.get("extensionsUsed", []), "KHR_materials_specular"})
    data["samplers"] = [{"magFilter": 9729, "minFilter": 9987}]
    data["images"] = [{"mimeType": "image/png", "name": f[:-4], "uri": f"../{f}"} for f in (RELIEF, COLOUR)]
    data["textures"] = [{"sampler": 0, "source": 0}, {"sampler": 0, "source": 1}]
    data["materials"] = [{
        "name": "M_HP_HouseKit", "extensions": {"KHR_materials_specular": {"specularFactor": 0.3}},
        "normalTexture": {"index": 0, "scale": 1.0},
        "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}, "metallicFactor": 0, "roughnessFactor": 0.92}}]
    text = json.dumps(data, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    rest = raw[20 + size:]
    head = struct.pack("<4sII", b"glTF", 2, 20 + len(text) + len(rest))
    path.write_bytes(head + struct.pack("<I4s", len(text), b"JSON") + text + rest)


def make(name: str, recipe, level: int, ground: bool, folder: Path) -> dict:
    solid = Solid(name, level)
    recipe(solid)
    label = name + ("" if level == 0 else f"_LOD{level}")
    thing = solid.finish(label, ground, _material())
    bpy.ops.object.select_all(action="DESELECT")
    thing.select_set(True)
    bpy.context.view_layer.objects.active = thing
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{label}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB", export_apply=True,
                              export_vertex_color="ACTIVE", export_yup=True, export_animations=False,
                              export_tangents=False)
    _schema(path)
    points = np.array(solid.verts)
    low, high = points.min(0), points.max(0)
    triangles = sum(len(f) - 2 for f in solid.faces)
    outside = [w for f in solid.uvs for w in f if not (0 <= w[0] <= 1 and 0 <= w[1] <= 1)]
    assert not outside and np.isfinite(points).all(), label
    bpy.data.objects.remove(thing)
    return {"triangles": triangles, "size": [round(float(q), 3) for q in high - low],
            "bottom": round(float(low[1]), 3)}


def main() -> None:
    out, wanted = Path(sys.argv[1]), sys.argv[2:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    notes = out / "goods.json"
    table = json.loads(notes.read_text()) if notes.exists() else {}
    for name, (recipe, hold, grip) in CARRIED.items():
        if wanted and name not in wanted:
            continue
        made = make(name, recipe, 0, False, out / name)
        table[name] = {**made, "hold": hold, "grip": list(grip)}
        print("GOOD", name, table[name])
    for name, (recipe, touch) in STATIONS.items():
        if wanted and name not in wanted:
            continue
        # One version only: from afar Godot thins it by itself when it imports the model.
        table[name] = {**make(name, recipe, 0, True, out / name), "work_height": touch}
        print("GOOD", name, table[name])
    order = [*CARRIED, *STATIONS]
    notes.write_text(json.dumps({k: table[k] for k in order if k in table}, indent=1) + "\n")


main()
