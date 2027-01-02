## A piece of the shore in its finished look: wall, boulders, sand and pools with the seaweed laid
## on them one frond at a time.
## Built by tools/blender/narrows_porto_verde/angolo_marea.py.
class_name TideCorner
extends Node3D

const MATERIALS := "res://assets/art/environments/narrows_riva/%s.tres"
## How the name of a mesh of seaweed begins: the level of detail and the stretch of shore follow.
const SEAWEED := "alghe_l"
## Small things that are not drawn from far away, by how their name begins (m).
const SMALL_UNTIL := {
	"ciottoli": 45.0,
	"patelle": 22.0,
	"getto_": 70.0,
	"velo_": 40.0,
	"cerchi_": 30.0,
	"spruzzi_": 16.0,
}
## Water throws no shadow.
const WATER: Array[String] = ["pozza", "getto_", "velo_", "cerchi_", "spruzzi_"]
## The surface she walks on: the beach of the harbour has a hole there.
const GROUND := "terreno"
## Levels overlap by this much (m): there is never a moment with no seaweed.
const OVERLAP := 0.3

## The model: its surfaces are named after the materials they wear.
@export var model: PackedScene
## Meshes of the model left out, because something else takes their place.
@export var leaves: PackedStringArray = []
## Where each level of the seaweed gives way to the next (m); the last one stays.
@export var seaweed_until: PackedFloat32Array = [10.0, 25.0]


func _ready() -> void:
	var built := model.instantiate()
	add_child(built)
	for title in leaves:
		var left_out := built.find_child(title, true, false)
		if left_out != null:
			left_out.free()
	join_seaweed(built)
	var body := StaticBody3D.new()
	body.name = "Solids"
	body.collision_mask = 0
	add_child(body)
	for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i).resource_name
			drawn.set_surface_override_material(i, load(MATERIALS % worn) as Material)
		_set_distances(drawn)
		if String(drawn.name) == GROUND:
			var shape := CollisionShape3D.new()
			shape.shape = drawn.mesh.create_trimesh_shape()
			body.add_child(shape)
			shape.global_transform = drawn.global_transform


## The levels of each patch of seaweed measure their distance from the same point.
static func join_seaweed(built: Node3D) -> void:
	var patches: Dictionary[String, Array] = {}
	for drawn in built.find_children(SEAWEED + "*", "MeshInstance3D", true, false):
		var patch := String(drawn.name).trim_prefix(SEAWEED).substr(1)
		patches.get_or_add(patch, []).append(drawn)
	for patch in patches:
		LodBounds.share(built, patches[patch])


## From how far to how far a level of the seaweed is drawn: x begins, y ends (0 = never).
static func level_range(level: int, until: PackedFloat32Array) -> Vector2:
	var begin := 0.0 if level == 0 else until[level - 1]
	var end := 0.0 if level >= until.size() else until[level] + OVERLAP
	return Vector2(begin, end)


func _set_distances(drawn: MeshInstance3D) -> void:
	var called := String(drawn.name)
	if called.begins_with(SEAWEED):
		var reach := level_range(called.trim_prefix(SEAWEED).left(1).to_int(), seaweed_until)
		drawn.visibility_range_begin = reach.x
		drawn.visibility_range_end = reach.y
	for start: String in SMALL_UNTIL:
		if called.begins_with(start):
			drawn.visibility_range_end = SMALL_UNTIL[start]
			drawn.visibility_range_end_margin = 4.0
			drawn.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	for start in WATER:
		if called.begins_with(start):
			drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
