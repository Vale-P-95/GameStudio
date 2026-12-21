## Thrown bait (mossa 28): lies on the ground and lures hungry creatures
## whose smell reaches it, for `lure_time` seconds each.
class_name Bait
extends Node3D

const GROUP := &"bait"

var tool: QuickToolData
var _age := 0.0


## Creates a ready-to-add bait for `quick_tool`.
static func create(quick_tool: QuickToolData) -> Bait:
	var bait := Bait.new()
	bait.tool = quick_tool
	var mesh := MeshInstance3D.new()
	var shape := SphereMesh.new()
	shape.radius = 0.15
	shape.height = 0.2
	mesh.mesh = shape
	bait.add_child(mesh)
	return bait


func _ready() -> void:
	add_to_group(GROUP)


func _physics_process(delta: float) -> void:
	# The smell spreads on the first tick, once the bait sits where it landed.
	if _age == 0.0:
		for node in get_tree().get_nodes_in_group(LockOn.GROUP):
			if node is Creature:
				(node as Creature).smell_bait(self, tool.lure_time)
	_age += delta
	if _age >= tool.duration:
		queue_free()


## Creatures may follow the bait while it lies there.
func is_targetable_by_creatures() -> bool:
	return is_inside_tree() and _age < tool.duration
