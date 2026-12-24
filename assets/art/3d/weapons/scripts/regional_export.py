"""Writes the GLBs of the regional weapons: one mesh per node, with an optional draw shape key
(bows and crossbows) and an optional chain of bones (slings and flails)."""

import json
import struct

import bpy  # first: it brings bmesh and mathutils
import bmesh
import numpy as np
from mathutils import Vector
from weapon_kit import SMOOTH_ANGLE, _bake_masks, _material, _object

# Bones that src/gameplay/player/equipment/sling_swing.gd looks for.
BONES = ["SLING-root", "SLING-1", "SLING-2", "SLING-3", "SLING-4"]


def _drawn_object(name, shape, drawn, material):
    """Like weapon_kit._object, with a shape key "Draw" whose vertices are those of `drawn`."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(shape.verts, [], shape.faces)
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array([c for face in shape.uvs for c in face], np.float32).ravel())
    masks = me.attributes.new("masks", "FLOAT_COLOR", "POINT")
    data = np.ones((len(shape.verts), 4), np.float32)
    data[:, 2], data[:, 3] = shape.grime, shape.ground
    masks.data.foreach_set("color", data.ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.shape_key_add(name="Basis")
    key = ob.shape_key_add(name="Draw")
    key.data.foreach_set("co", np.array([tuple(v) for v in drawn.verts], np.float32).ravel())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=np.radians(SMOOTH_ANGLE))
    return ob


def _join(objects, name):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    out = bpy.context.view_layer.objects.active
    out.name = out.data.name = name
    return out


def _weigh(ob, joints, whole):
    """Each vertex follows the joint it hangs from; `whole` pins the object to the last bone."""
    groups = [ob.vertex_groups.new(name=n) for n in BONES]
    reach = 0.018
    for v in ob.data.vertices:
        h = joints[-1] if whole else v.co.z
        level = [1.0]
        for j in joints[:4]:
            s = min(max((h - (j - reach)) / (2 * reach), 0.0), 1.0)
            level.append(s * s * (3 - 2 * s))
        for i, g in enumerate(groups):
            w = level[i] * (1.0 - (level[i + 1] if i < 4 else 0.0))
            if w > 1e-3:
                g.add([v.index], w, "REPLACE")


def _slim(path):
    """Store the masks in bytes instead of shorts: they hold no finer steps."""
    with open(path, "rb") as f:
        data = f.read()
    size = struct.unpack("<I", data[12:16])[0]
    doc, blob = json.loads(data[20 : 20 + size]), data[28 + size :]
    masks = {p["attributes"]["COLOR_0"] for m in doc["meshes"] for p in m["primitives"] if "COLOR_0" in p["attributes"]}
    views = {doc["accessors"][i]["bufferView"]: i for i in masks if doc["accessors"][i]["componentType"] == 5123}
    out = b""
    for k, view in enumerate(doc["bufferViews"]):
        start = view.get("byteOffset", 0)
        chunk = blob[start : start + view["byteLength"]]
        if k in views:
            chunk = (np.frombuffer(chunk, np.uint16) / 257.0).round().astype(np.uint8).tobytes()
            doc["accessors"][views[k]]["componentType"] = 5121
        view["byteOffset"], view["byteLength"] = len(out), len(chunk)
        out += chunk + bytes(-len(chunk) % 4)
    doc["buffers"][0]["byteLength"] = len(out)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(out)))
        f.write(struct.pack("<I4s", len(text), b"JSON") + text)
        f.write(struct.pack("<I4s", len(out), b"BIN\0") + out)


def write(path, nodes, drawn=None, joints=None, whole=()):
    """`nodes` is [(node name, Piece)]; `drawn` maps a node to its drawn Piece; `joints` are the
    five heights (Blender Z) where the chain bends; nodes in `whole` do not bend."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts, objects = {}, []
    for name, piece in nodes:
        for slot, shape in piece.shapes.items():
            label = "%s_%s" % (name, slot)
            if drawn and name in drawn:
                ob = _drawn_object(label, shape, drawn[name].shapes[slot], _material(slot))
            else:
                ob = _object(label, shape, _material(slot))
            parts.setdefault(name, []).append(ob)
            objects.append(ob)
    _bake_masks(objects)
    made = [_join(obs, name) for name, obs in parts.items()]
    for ob in made:
        ob.data.attributes.active_color = ob.data.attributes["masks"]
    if joints:
        rig = bpy.data.objects.new("SlingRig", bpy.data.armatures.new("SlingRig"))
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        above, start = None, 0.0
        for name, end in zip(BONES, joints):
            bone = rig.data.edit_bones.new(name)
            bone.head, bone.tail, bone.parent = Vector((0, 0, start)), Vector((0, 0, end)), above
            above, start = bone, end
        bpy.ops.object.mode_set(mode="OBJECT")
        for ob in made:
            _weigh(ob, joints, ob.name in whole)
            ob.parent = rig
            ob.modifiers.new("Rig", "ARMATURE").object = rig
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=not joints and not drawn,
        export_animations=False,
        export_skins=bool(joints),
        export_morph=bool(drawn),
        export_morph_normal=False,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=True,
    )
    _slim(path)
    return sum(len(p.vertices) - 2 for ob in made for p in ob.data.polygons)
