## Static lock-on target for testing the camera and, later, combat.
class_name TargetDummy
extends StaticBody3D

@export var lock_on_height: float = 1.2


func _ready() -> void:
	add_to_group(LockOn.GROUP)


## Point the camera and player face while locked on.
func get_lock_on_point() -> Vector3:
	return global_position + Vector3.UP * lock_on_height
