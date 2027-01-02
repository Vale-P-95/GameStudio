## A raft that lies on the bottom with the low water and floats with the high: whoever stands on it
## is carried up by the tide. It follows the still level of the sea, not its waves.
class_name TideRaft
extends AnimatableBody3D

## How thick it is (m), and how much of that is under the water when it floats.
const THICK := 0.5
const DRAUGHT := 0.15
## How fast it comes to a new level when the sea jumps there (m/s): the tide itself is far slower.
const PACE := 1.0
## Width of a log (m).
const LOG := 0.45

var _bottom := 0.0
var _level: Callable


## `spec` is one of "zattere" of the plan; `level` gives the height of the still sea.
func build(spec: Dictionary, wood: Material, level: Callable) -> void:
	_level = level
	var size := Vector2(spec["misure"][0], spec["misure"][1])
	position = NarrowsPorto.point_of(spec["punto"])
	_bottom = position.y
	rotation.y = deg_to_rad(spec["gradi"])
	collision_layer = NarrowsPorto.WORLD_LAYER
	collision_mask = 0
	set_meta(&"floor", "wood")
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(size.x, THICK, size.y)
	shape.shape = box
	shape.position.y = -THICK * 0.5
	add_child(shape)
	var logs := int(size.y / LOG)
	for i in logs:
		var beam := BoxMesh.new()
		beam.size = Vector3(size.x, THICK, size.y / logs - 0.04)
		beam.material = wood
		var drawn := MeshInstance3D.new()
		drawn.mesh = beam
		drawn.position = Vector3(0.0, -THICK * 0.5, (i + 0.5) * size.y / logs - size.y * 0.5)
		add_child(drawn)
	position.y = deck_at(_level.call())


## Height of its deck with the still sea at `level`.
func deck_at(level: float) -> float:
	return maxf(_bottom, level - DRAUGHT) + THICK


func _physics_process(delta: float) -> void:
	position.y = move_toward(position.y, deck_at(_level.call()), PACE * delta)
