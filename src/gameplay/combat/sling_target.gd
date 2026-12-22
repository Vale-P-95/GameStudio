## Something harmless the sling can hit: it tells its owner and nothing is hurt
## (I-156). The crosshair turns gold on it, and the gamepad's aim help finds it.
class_name SlingTarget
extends StaticBody3D

## A stone landed at `at` flying at `velocity`.
signal struck(at: Vector3, velocity: Vector3)

## What the aim help points at, from this body's origin.
@export var aim_offset := Vector3.ZERO


func _ready() -> void:
	add_to_group(SlingAim.TARGET_GROUP)


## The point the aim help leans toward.
func get_lock_on_point() -> Vector3:
	return to_global(aim_offset)


## Called by the stone that hit it.
func strike(at: Vector3, velocity: Vector3) -> void:
	struck.emit(at, velocity)
