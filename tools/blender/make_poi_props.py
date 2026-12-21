"""Builds the prop models of the main points of interest as low-poly glb files:
stilt house (The Landing, design 5.2: 6 x 8 m, ridge 5.5 m above the floor), log pile and
drying rack (Timber Yard and the village). Colours are vertex colours from
design/art/stillmere-bibbia-visiva.md (sez. 2 and 6). Unit: 1 = 1 m, Z up in Blender (glb is Y up).

Usage: python tools/blender/make_poi_props.py <out_dir>      (needs the `bpy` pip wheel)
"""
import math
import sys

import bpy  # noqa: F401  (must come first: it registers bmesh)
import bmesh
import mathutils


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)


class Builder:
    def __init__(self, name):
        self.mesh = bpy.data.meshes.new(name)
        self.obj = bpy.data.objects.new(name, self.mesh)
        bpy.context.scene.collection.objects.link(self.obj)
        self.bm = bmesh.new()
        self.layer = self.bm.loops.layers.color.new("Col")

    def _paint(self, faces, color):
        for face in faces:
            for loop in face.loops:
                loop[self.layer] = hexc(color)

    def box(self, centre, size, color, rot_z=0.0):
        ret = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = ret["verts"]
        bmesh.ops.scale(self.bm, verts=verts, vec=size)
        bmesh.ops.rotate(self.bm, verts=verts, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(rot_z, 3, "Z"))
        bmesh.ops.translate(self.bm, verts=verts, vec=centre)
        self._paint({f for v in verts for f in v.link_faces}, color)

    def cylinder(self, centre, radius, length, color, axis="Y", segments=7):
        ret = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=length)
        verts = ret["verts"]
        if axis == "Y":
            bmesh.ops.rotate(self.bm, verts=verts, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.pi / 2, 3, "X"))
        elif axis == "X":
            bmesh.ops.rotate(self.bm, verts=verts, cent=(0, 0, 0), matrix=mathutils.Matrix.Rotation(math.pi / 2, 3, "Y"))
        bmesh.ops.translate(self.bm, verts=verts, vec=centre)
        self._paint({f for v in verts for f in v.link_faces}, color)

    def prism_roof(self, x0, x1, y_eave_a, y_eave_b, y_ridge, z_eave, z_ridge, color):
        """Gable roof along X: eaves at y_eave_a / y_eave_b (different = asymmetric), ridge in the middle."""
        v = self.bm.verts.new
        a0, a1 = v((x0, y_eave_a, z_eave)), v((x1, y_eave_a, z_eave))
        b0, b1 = v((x0, y_eave_b, z_eave)), v((x1, y_eave_b, z_eave))
        r0, r1 = v((x0, y_ridge, z_ridge)), v((x1, y_ridge, z_ridge))
        faces = [
            self.bm.faces.new((a0, a1, r1, r0)),
            self.bm.faces.new((b1, b0, r0, r1)),
            self.bm.faces.new((a0, r0, b0)),
            self.bm.faces.new((a1, b1, r1)),
        ]
        self._paint(faces, color)

    def finish(self):
        self.bm.normal_update()
        self.bm.to_mesh(self.mesh)
        self.bm.free()
        return self.obj


def make_house():
    b = Builder("prop_stilt_house")
    wood, dark, roof, glass = "#9A7448", "#5A4028", "#B8975A", "#F0B050"
    # 6 m (X) by 8 m (Y) footprint, floor at 1.2 m, walls to 3.8 m, ridge at 6.7 m.
    for sx in (-2.6, 2.6):
        for sy in (-3.6, 3.6):
            # One post leans, so the house is not symmetric (bibbia visiva, sez. 6).
            lean = 0.25 if (sx > 0 and sy > 0) else 0.0
            b.box((sx, sy, 0.6), (0.35 + lean, 0.35, 1.2), dark)
    b.box((0, 0, 1.3), (6.0, 8.0, 0.2), dark)
    b.box((0, 0, 2.5), (5.6, 7.6, 2.4), wood)
    b.box((0, 3.85, 2.2), (1.0, 0.12, 1.8), dark)   # door
    b.box((2.85, 0.0, 2.9), (0.12, 1.2, 0.9), glass)  # lit window
    b.prism_roof(-3.0, 3.0, -4.6, 5.2, 0.0, 3.7, 6.7, roof)  # longer eave on one side
    return b.finish()


def make_log_pile():
    b = Builder("prop_log_pile")
    wood, cut = "#B58A55", "#D8C08A"
    # 8 m long along Y, 3 m wide, 2 m high: three layers of logs.
    for layer, count in enumerate((4, 3, 2)):
        z = 0.4 + layer * 0.7
        for i in range(count):
            x = (i - (count - 1) / 2) * 0.8
            b.cylinder((x, 0.0, z), 0.4, 8.0, wood, axis="Y")
    b.box((0, 0, 0.1), (3.0, 7.6, 0.2), "#5A4A38")
    return b.finish()


def make_drying_rack():
    b = Builder("prop_drying_rack")
    wood, net = "#7A5A3A", "#C9A961"
    for x in (-2.8, 0.0, 2.8):
        b.box((x, 0.0, 1.0), (0.2, 0.2, 2.0), wood)
    b.box((0, 0.0, 1.9), (6.0, 0.15, 0.15), wood)
    b.box((0, 0.0, 1.2), (5.8, 0.05, 1.2), net)  # hanging nets
    return b.finish()


def export(obj, path):
    for o in bpy.data.objects:
        o.select_set(o is obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_attributes=True, export_yup=True)
    print(path, sum(len(p.vertices) - 2 for p in obj.data.polygons), "tris")


if __name__ == "__main__":
    out = sys.argv[-1]
    for fn, name in ((make_house, "prop_stilt_house"), (make_log_pile, "prop_log_pile"),
                     (make_drying_rack, "prop_drying_rack")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export(fn(), f"{out}/{name}.glb")
