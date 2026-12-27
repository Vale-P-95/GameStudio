"""Mesh a pezzi per i modelli della Sentina: UV in metri sulla misura del tile, un materiale per superficie."""
import math
import os
import random
import sys

import bpy  # prima di bmesh e mathutils: col modulo bpy compaiono solo dopo
import bmesh
from mathutils import Matrix, Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/art/3d/environments/sentina"
# Misura in metri di un tile di ogni superficie (surfaces/README.md).
TILE = {"wood_salt_scuro": 4.0, "wood_salt": 4.0, "wood_salt_muschio": 4.0, "iron_worn_nero": 0.5,
        "iron_worn_ruggine": 0.5, "rope": 1.0,
        "ashlar": 4.0, "ashlar_moss": 6.0, "rock": 6.0, "thatch": 3.0, "plaster": 3.0,
        "cloth_sage": 2.0, "glow": 1.0, "dark": 1.0, "water": 2.0, "leaf": 1.0, "turf": 3.0, "cloth_rust": 2.0, "pool": 2.0}


class Model:
    """Raccoglie pezzi in una mesh sola, con un materiale per superficie."""

    def __init__(self, seed):
        self.mesh = bmesh.new()
        self.uv = self.mesh.loops.layers.uv.new("UVMap")
        self.names = []
        self.random = random.Random(seed)

    def slot(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def add(self, piece, at, basis, surface, long_axis=0, bevel=0.03, up_surface=None):
        """Smussa il pezzo, gli dà le UV nel suo spazio e lo aggiunge spostato in `at`."""
        if bevel > 0:
            bmesh.ops.bevel(piece, geom=list(piece.edges), offset=bevel, segments=1,
                            affect="EDGES", profile=0.5, clamp_overlap=True)
        piece.normal_update()
        uv = piece.loops.layers.uv.verify()
        tile = TILE[surface]
        shift = Vector((self.random.random(), self.random.random()))
        for face in piece.faces:
            n = face.normal
            drop = max(range(3), key=lambda i: abs(n[i]))
            axes = [i for i in range(3) if i != drop]
            if long_axis in axes:
                axes.sort(key=lambda i: i != long_axis)
            for loop in face.loops:
                co = loop.vert.co
                loop[uv].uv = (co[axes[0]] / tile + shift.x, co[axes[1]] / tile + shift.y)
        index = self.slot(surface)
        above = self.slot(up_surface) if up_surface else index
        placed = Matrix.Translation(at) @ basis.to_4x4()
        verts = {v: self.mesh.verts.new(placed @ v.co) for v in piece.verts}
        for face in piece.faces:
            new = self.mesh.faces.new([verts[v] for v in face.verts])
            flat = up_surface and (basis @ face.normal).y > 0.55
            new.material_index = above if flat else index
            new.smooth = True
            for a, b in zip(new.loops, face.loops):
                a[self.uv].uv = b[uv].uv
        piece.free()

    def box(self, size, at, surface, basis=None, bevel=0.03, jitter=0.0):
        piece = bmesh.new()
        bmesh.ops.create_cube(piece, size=1.0)
        r = self.random
        size = [s * (1.0 + r.uniform(-jitter, jitter)) for s in size]
        bmesh.ops.scale(piece, vec=size, verts=piece.verts)
        long_axis = max(range(3), key=lambda i: size[i])
        self.add(piece, Vector(at), basis or Matrix.Identity(3), surface, long_axis, bevel)

    def cylinder(self, radius, length, at, surface, axis="x", sides=16, taper=1.0, bevel=0.02):
        piece = bmesh.new()
        bmesh.ops.create_cone(piece, cap_ends=True, segments=sides, radius1=radius,
                              radius2=radius * taper, depth=length)
        turn = {"x": Matrix.Rotation(math.pi / 2, 3, "Y"), "y": Matrix.Rotation(-math.pi / 2, 3, "X"),
                "z": Matrix.Identity(3)}[axis]
        bmesh.ops.rotate(piece, verts=piece.verts, matrix=turn)
        self.add(piece, Vector(at), Matrix.Identity(3), surface, "xyz".index(axis), bevel)

    def beam(self, a, b, width, depth, surface, bevel=0.03):
        """Una trave dritta da `a` a `b`."""
        a, b = Vector(a), Vector(b)
        run = b - a
        z = run.normalized()
        side = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
        x = side.cross(z).normalized()
        basis = Matrix((x, z.cross(x), z)).transposed()
        self.box((width, depth, run.length), (a + b) / 2, surface, basis, bevel)

    def ring(self, radius, thick, at, surface, axis="x", segments=12, sides=6):
        """Anello di ferro o di corda (toro)."""
        piece = bmesh.new()
        rows = []
        for i in range(segments):
            a = math.tau * i / segments
            out = Vector((math.cos(a), math.sin(a), 0))
            rows.append([piece.verts.new(out * (radius + thick * math.cos(math.tau * j / sides))
                                         + Vector((0, 0, thick * math.sin(math.tau * j / sides))))
                         for j in range(sides)])
        for i in range(segments):
            for j in range(sides):
                piece.faces.new((rows[i][j], rows[(i + 1) % segments][j],
                                 rows[(i + 1) % segments][(j + 1) % sides], rows[i][(j + 1) % sides]))
        turn = {"x": Matrix.Rotation(math.pi / 2, 3, "Y"), "y": Matrix.Rotation(-math.pi / 2, 3, "X"),
                "z": Matrix.Identity(3)}[axis]
        self.add(piece, Vector(at), turn, surface, 0, 0.0)

    def export(self, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        # Da coordinate di Godot (y in su) a quelle di Blender (z in su).
        for v in self.mesh.verts:
            v.co = Vector((v.co.x, -v.co.z, v.co.y))
        mesh = bpy.data.meshes.new(name)
        self.mesh.to_mesh(mesh)
        for surface in self.names:
            mesh.materials.append(bpy.data.materials.new(surface))
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB",
                                  use_selection=True, export_apply=True, export_animations=False)
        print(name, sum(len(p.vertices) - 2 for p in mesh.polygons), "tri")
