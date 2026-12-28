## Plants rooted in the cracks of a wall or a cliff, each in three levels of detail.
class_name ShorePlants
extends Node3D

const LEVELS := 3

## All the plants, one mesh for each shape and level: armeria_a_l0, armeria_a_l1 and so on.
@export var library: PackedScene
@export var planting: ShorePlanting
@export var material: Material
## Where each level gives way to the next (m); the last number is where the plant is gone.
@export var until: PackedFloat32Array = [6.0, 18.0, 70.0]


func _ready() -> void:
	var meshes := {}
	var built := library.instantiate()
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		meshes[String(found.name)] = found.mesh
	built.free()
	for i in planting.kinds.size():
		for level in LEVELS:
			var drawn := MeshInstance3D.new()
			drawn.mesh = meshes["%s_l%d" % [planting.kinds[i], level]]
			drawn.material_override = material
			drawn.transform = planting.places[i]
			var reach := TideCorner.level_range(level, until)
			drawn.visibility_range_begin = reach.x
			drawn.visibility_range_end = reach.y
			if level == LEVELS - 1:
				# Gone little by little, never at once.
				drawn.visibility_range_end_margin = 8.0
				drawn.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			add_child(drawn)
