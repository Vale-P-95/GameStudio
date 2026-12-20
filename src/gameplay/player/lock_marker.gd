## Small ink diamond floating over the lock-on target.
class_name LockMarker
extends MeshInstance3D

@export var lock_on: LockOn
@export var height_offset: float = 0.6
@export var spin_speed: float = 2.0


func _process(delta: float) -> void:
	visible = lock_on != null and lock_on.is_locked()
	if visible:
		global_position = lock_on.target_point() + Vector3.UP * height_offset
		rotate_y(spin_speed * delta)
