## Plants of the shore, from the cracks of a wall to the pines above, in three levels of detail.
## Every surface of the library wears the material of its own name.
class_name ShorePlants
extends Node3D

const LEVELS := 3
## A nearest level with more triangles than this throws the shadow of the next one: the shadow
## falls the same, and the sun draws every shape several times.
const HEAVY := 4000

## All the plants, one mesh for each shape and level: armeria_a_l0, armeria_a_l1 and so on.
@export var library: PackedScene
@export var planting: ShorePlanting
## Where each level gives way to the next (m); the last number is where the plant is gone.
@export var until: PackedFloat32Array = [6.0, 18.0, 70.0]

var _meshes: Dictionary[String, Mesh] = {}
var _heavy: Dictionary[String, bool] = {}


func _ready() -> void:
	_read_library()
	for i in planting.kinds.size():
		for level in LEVELS:
			var drawn := MeshInstance3D.new()
			drawn.mesh = mesh_of(planting.kinds[i], level)
			drawn.transform = planting.places[i]
			var reach := TideCorner.level_range(level, until)
			drawn.visibility_range_begin = reach.x
			drawn.visibility_range_end = reach.y
			if level == LEVELS - 1:
				# Gone little by little, never at once.
				drawn.visibility_range_end_margin = 8.0
				drawn.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			add_child(drawn)
			if level == 0 and _is_heavy(planting.kinds[i]):
				drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				var shade := drawn.duplicate() as MeshInstance3D
				shade.mesh = mesh_of(planting.kinds[i], 1)
				shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				add_child(shade)


func _is_heavy(kind: String) -> bool:
	if not _heavy.has(kind):
		_heavy[kind] = mesh_of(kind, 0).get_faces().size() / 3 > HEAVY
	return _heavy[kind]


## The mesh of a shape at one level of detail.
func mesh_of(kind: String, level: int) -> Mesh:
	_read_library()
	return _meshes["%s_l%d" % [kind, level]]


func _read_library() -> void:
	if not _meshes.is_empty():
		return
	var built := library.instantiate()
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		_dress(found.mesh)
		_meshes[String(found.name)] = found.mesh
	built.free()


func _dress(mesh: Mesh) -> void:
	for i in mesh.get_surface_count():
		var worn := mesh.surface_get_material(i).resource_name
		# A mesh already dressed has a material without a name of its own.
		if not worn.is_empty():
			mesh.surface_set_material(i, load(TideCorner.MATERIALS % worn) as Material)
