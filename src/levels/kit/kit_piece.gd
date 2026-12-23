## A small piece of the Blender building kit placed by hand in a scene or thrown in the world:
## three levels of detail, no collision. Big pieces with doors and walls use KitBuilding.
class_name KitPiece
extends Node3D

const OUTLINE_GAIN := 0.0005
const OUTLINE_MAX := 0.006

## Name of the piece, as in KitLibrary.
@export var piece: String = ""
## Distances (m) at which it passes to the next level of detail, then disappears.
@export var steps := Vector3(8.0, 24.0, 90.0)
## Width (m) of the sepia outline; hand-sized things need a thinner one. 0 keeps the kit's.
@export var line: float = 0.0


func _ready() -> void:
	var parts: Array = []
	for level in KitLibrary.LOD_SUFFIXES.size():
		var part := MeshInstance3D.new()
		part.name = "LOD%d" % level
		part.mesh = KitLibrary.mesh(piece, level)
		if part.mesh == null:
			push_warning("KitPiece: no piece named %s" % piece)
			part.free()
			return
		part.visibility_range_begin = 0.0 if level == 0 else steps[level - 1]
		part.visibility_range_end = steps[level]
		if level == 0 and line > 0.0:
			_thin_outline(part)
		add_child(part)
		parts.append(part)
	LodBounds.share(self, parts)


## A piece ready to be added to the tree.
static func create(piece_name: String, outline := 0.0, size := 1.0) -> KitPiece:
	var node := KitPiece.new()
	node.name = "Look"
	node.piece = piece_name
	node.line = outline
	node.scale = Vector3.ONE * size
	return node


func _thin_outline(part: MeshInstance3D) -> void:
	for i in part.mesh.get_surface_count():
		var paint := part.mesh.surface_get_material(i)
		if paint == null or not paint.next_pass is ShaderMaterial:
			continue
		var copy := paint.duplicate() as Material
		var ink := paint.next_pass.duplicate() as ShaderMaterial
		ink.set_shader_parameter("width", line)
		ink.set_shader_parameter("distance_gain", OUTLINE_GAIN)
		ink.set_shader_parameter("max_width", OUTLINE_MAX)
		copy.next_pass = ink
		part.set_surface_override_material(i, copy)
