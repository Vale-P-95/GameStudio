## A foe of the size of a wolf that nobody sees: goes round Wren, near and far, for the round of the
## camera.
extends Node3D

const CHEST := 0.95
const NEAREST := 2.0
const FARTHEST := 7.5


func _ready() -> void:
	add_to_group(LockOn.GROUP)


func get_lock_on_point() -> Vector3:
	return global_position + Vector3.UP * CHEST


## Where it is after `seconds`: a whole round in seven, in and out twice.
static func spot_at(home: Vector3, seconds: float) -> Vector3:
	var far := lerpf(NEAREST, FARTHEST, 0.5 - 0.5 * cos(seconds * TAU / 3.5))
	return home + Vector3(0.0, 0.0, -far).rotated(Vector3.UP, seconds * TAU / 7.0)
