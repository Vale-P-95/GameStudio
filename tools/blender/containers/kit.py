"""Kit of the treasure containers (design/mechanics/scrigni-e-ricompense.md), built in Blender
without credits on top of the weapon and binder kits: same shared 4K surfaces and `M_<slot>`
materials (link_weapon_materials.py), same vertex masks for weapon_part.gdshader.

Authoring space: metres, +Y up, front towards +Z, origin on the ground at the centre.
A container is a set of named parts. Each part is a `Piece` modelled where it sits when closed;
a part that moves gets a pivot and one or more `move` steps of the single "open" animation.
`Tier_iron` and `Tier_copper` parts are the value trims the game shows or hides."""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, os.path.join(ROOT, "assets/art/3d/weapons/scripts"))

import bpy  # noqa: E402  first: it brings bmesh and mathutils
import numpy as np  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

import build_binder_kit as binder  # noqa: E402
import link_weapon_materials as surfaces  # noqa: E402
import regional_export  # noqa: E402
import weapon_kit  # noqa: E402
from regional_kit import TAU, Piece  # noqa: E402

FPS = 30
SECONDS = 1.4
STAND = binder.STAND  # authoring (+Y up) to Blender (+Z up)
# Thin strands (weaves, cords, tassels, stitched cloth) are all "edge" to the mask bake: without
# this the shader would rub them bare and turn reed pink and red thread pale.
SOFT_SURFACES = ("fibre", "cloth", "linen", "silk", "straw")
SOFT_SLOTS = ("reed", "linden", "redcord", "oxblood")
SOFT_WEAR = 0.2


def _soften(ob, slot):
    """Lowers the exposed-edge mask (R) of soft materials."""
    row = surfaces.TABLE.get(slot)
    if row is None or (row[0] not in SOFT_SURFACES and slot not in SOFT_SLOTS):
        return
    layer = ob.data.attributes["masks"].data
    masks = np.empty(len(layer) * 4, np.float32)
    layer.foreach_get("color", masks)
    masks[0::4] *= SOFT_WEAR
    layer.foreach_set("color", masks)


# The part that carries on the ground of the land: the game draws it without outline nor shadow.
SOD = "Sod"


def _as_ground(ob):
    """Lights the sod like the grass of the land: faces that look mostly up, no shade nor grime.
    Dense turf shades itself in the bake and would come out darker than what grows round it."""
    mesh = ob.data
    up = [(Vector((0, 0, 1)) + 0.35 * Vector(corner.vector)).normalized() for corner in mesh.corner_normals]
    mesh.normals_split_custom_set(up)
    layer = ob.data.attributes["masks"].data
    masks = np.empty(len(layer) * 4, np.float32)
    layer.foreach_get("color", masks)
    masks[1::4] = 1.0
    masks[2::4] = 0.0
    layer.foreach_set("color", masks)


def surface(point, nu, nv, thick=0.008, ring=False):
    """Closed shell over `point(u, v) -> (x, y, z)`, u and v in 0..1 (`ring`: u wraps around).
    The cross product du x dv must point to the outer side; the inner face lies `thick` behind."""
    cols = nu if ring else nu + 1
    front = [[Vector(point(i / nu, j / nv)) for i in range(cols)] for j in range(nv + 1)]
    back = []
    for j, row in enumerate(front):
        out = []
        for i, p in enumerate(row):
            du = row[(i + 1) % cols if ring else min(i + 1, cols - 1)] - row[(i - 1) % cols if ring else max(i - 1, 0)]
            dv = front[min(j + 1, nv)][i] - front[max(j - 1, 0)][i]
            out.append(p - du.cross(dv).normalized() * thick)
        back.append(out)
    uvs, run = [], [0.0] * cols
    for j, row in enumerate(front):
        if j:
            run = [run[i] + (row[i] - front[j - 1][i]).length for i in range(cols)]
        line, along = [], 0.0
        for i in range(nu + 1):
            if i:
                along += (row[i % cols] - row[i - 1]).length
            line.append((along, run[i % cols]))
        uvs.append(line)
    shape = weapon_kit.grid(front, uvs, ring=ring)
    shape.add(weapon_kit.grid(back[::-1], uvs[::-1], ring=ring))
    edges = [(0, range(cols)), (nv, range(cols))]
    for j, _ in edges:
        ids = list(range(cols)) + ([0] if ring else [])
        a, b = [front[j][i] for i in ids], [back[j][i] for i in ids]
        rows = [a, b] if j else [b, a]
        shape.add(weapon_kit.grid(rows, [[(uvs[j][n][0], h) for n in range(len(a))] for h in (0, thick)]))
    if not ring:
        for i in (0, nu):
            a, b = [front[j][i] for j in range(nv + 1)], [back[j][i] for j in range(nv + 1)]
            rows = [a, b] if not i else [b, a]
            shape.add(weapon_kit.grid(rows, [[(uvs[j][i][1], h) for j in range(nv + 1)] for h in (0, thick)]))
    return shape


class Part:
    def __init__(self, name, pivot, parent, seed):
        self.name = name
        self.pivot = Vector(pivot)
        self.parent = parent
        self.piece = Piece("stillmere", seed)
        self.target = None
        self.steps = []
        self.morph_window = (0.0, 1.0)

    def put(self, slot, shape, matrix=None):
        if slot not in surfaces.TABLE and slot not in surfaces.CLEAR:
            raise KeyError("unknown material slot %r (see link_weapon_materials.TABLE)" % slot)
        self.piece.put(slot, shape, matrix)
        return self

    def take(self, other, matrix=None):
        for slot, shape in other.shapes.items():
            self.put(slot, shape, matrix)
        return self

    def move(self, t0, t1, shift=(0, 0, 0), turn=(0, 0, 0), grow=(1, 1, 1), ease="smooth"):
        """One step of the opening, between the times `t0` and `t1` (0..1 of the animation):
        `shift` in metres and `turn` in degrees (about X, Y, Z through the pivot) are added to
        the pose, `grow` multiplies the scale. `ease`: "smooth", "lid" (a small bounce at the
        end), "drop" (accelerates) or "linear"."""
        self.steps.append((t0, t1, Vector(shift), Vector(turn), Vector(grow), ease))
        return self

    def morph(self, target, t0=0.0, t1=1.0):
        """Shape key "Open": `target` is a Piece with exactly the same slots and topology."""
        self.target = target
        self.morph_window = (t0, t1)
        return self


class Container:
    def __init__(self, name, seed=1, seconds=SECONDS):
        self.seconds = seconds
        self.name = name
        self.seed = seed
        self.parts = {}

    def part(self, name, pivot=(0, 0, 0), parent=None):
        if name not in self.parts:
            self.parts[name] = Part(name, pivot, parent, self.seed + len(self.parts))
        return self.parts[name]


def _ease(kind, f):
    f = min(1.0, max(0.0, f))
    if kind == "linear":
        return f
    if kind == "drop":
        return f * f
    if kind == "lid":
        # Eases in, passes the stop by about 4% and settles.
        if f < 0.78:
            g = f / 0.78
            return 1.04 * g * g * (3 - 2 * g)
        return 1.04 - 0.04 * math.sin((f - 0.78) / 0.22 * math.pi / 2)
    return f * f * (3 - 2 * f)


def pose(part, t):
    """Shift, turn (degrees) and scale of a part at time `t` of the opening, authoring space."""
    shift, turn, grow = Vector(), Vector(), Vector((1, 1, 1))
    for t0, t1, s, r, g, kind in part.steps:
        k = _ease(kind, (t - t0) / max(t1 - t0, 1e-6))
        shift += s * k
        turn += r * k
        grow = Vector(a * (1 + (b - 1) * k) for a, b in zip(grow, g))
    return shift, turn, grow


def _blender(v):
    return STAND.to_3x3() @ Vector(v)


def _keys(ob, part, pivot_parent, seconds):
    ob.rotation_mode = "QUATERNION"
    frames = round(seconds * FPS)
    rest = _blender(part.pivot - pivot_parent)
    basis = STAND.to_3x3()
    last = None
    for f in range(frames + 1):
        shift, turn, grow = pose(part, f / frames)
        spin = Euler([math.radians(a) for a in turn], "XYZ").to_matrix()
        q = (basis @ spin @ basis.transposed()).to_quaternion()
        if last is not None:
            q.make_compatible(last)
        last = q
        ob.location = rest + _blender(shift)
        ob.rotation_quaternion = q
        ob.scale = (grow.x, grow.z, grow.y)
        for path in ("location", "rotation_quaternion", "scale"):
            ob.keyframe_insert(path, frame=f)


def _track(owner):
    """Put the owner's fresh action on an NLA track named "open", so the GLB has one clip."""
    data = owner.animation_data
    action, data.action = data.action, None
    data.nla_tracks.new().name = "open"
    data.nla_tracks["open"].strips.new("open", 0, action)


def export(container, path):
    """Writes the GLB; returns a dict of measures."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.frame_end = round(container.seconds * FPS)
    built = {}
    for part in container.parts.values():
        stand = lambda piece: piece.turned(STAND)  # noqa: E731
        piece = stand(part.piece)
        target = stand(part.target) if part.target else None
        objects = []
        for slot, shape in piece.shapes.items():
            label = "%s_%s" % (part.name, slot)
            material = weapon_kit._material(slot)
            if target:
                ob = regional_export._drawn_object(label, shape, target.shapes[slot], material)
                ob.data.shape_keys.key_blocks["Draw"].name = "Open"
            else:
                ob = weapon_kit._object(label, shape, material)
            objects.append(ob)
        if objects:
            built[part.name] = objects
    weapon_kit._bake_masks([ob for name, obs in built.items() if not name.startswith("Tier_") for ob in obs])
    for name, obs in built.items():
        if name.startswith("Tier_"):
            weapon_kit._bake_masks(obs)
    for name, obs in built.items():
        for ob in obs:
            _soften(ob, ob.name[len(name) + 1 :])
    nodes = {}
    for name, part in container.parts.items():
        if name in built:
            ob = regional_export._join(built[name], name)
            if name == SOD:
                _as_ground(ob)
            ob.data.attributes.active_color = ob.data.attributes["masks"]
            move = Matrix.Translation(-_blender(part.pivot))
            if ob.data.shape_keys:
                ob.data.transform(move, shape_keys=True)
            else:
                ob.data.transform(move)
        else:
            ob = bpy.data.objects.new(name, None)
            bpy.context.scene.collection.objects.link(ob)
        ob.location = _blender(part.pivot)
        nodes[name] = ob
    for name, part in container.parts.items():
        ob = nodes[name]
        above = container.parts[part.parent].pivot if part.parent else Vector()
        if part.parent:
            ob.parent = nodes[part.parent]
        ob.location = _blender(part.pivot - above)
        if part.steps:
            _keys(ob, part, above, container.seconds)
            _track(ob)
        if part.target and name in built:
            key = ob.data.shape_keys.key_blocks["Open"]
            t0, t1 = part.morph_window
            frames = round(container.seconds * FPS)
            for f in range(frames + 1):
                key.value = _ease("smooth", (f / frames - t0) / max(t1 - t0, 1e-6))
                key.keyframe_insert("value", frame=f)
            _track(ob.data.shape_keys)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=False,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_optimize_animation_size=True,
        export_morph=True,
        export_tangents=False,  # Godot makes them on import: a quarter of the file
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=True,
    )
    regional_export._slim(path)
    return measure(container, path)


def measure(container, path):
    """Closed size over the always-visible parts, triangles and file weight."""
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    tris = 0
    for name, part in container.parts.items():
        for shape in part.piece.shapes.values():
            tris += sum(len(f) - 2 for f in shape.faces)
            if not name.startswith("Tier_") and shape.verts:
                # export() has already stood the pieces up: back to authoring space.
                v = np.array(shape.verts) @ np.array(STAND.to_3x3())
                lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    return {
        "size": [round(float(x), 2) for x in hi - lo],
        "floor": round(float(lo[1]), 3),
        "tris": tris,
        "mb": round(os.path.getsize(path) / 1e6, 2),
        "moving": [n for n, p in container.parts.items() if p.steps or p.target],
    }
