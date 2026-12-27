## What the player can see of a fight.
class_name CombatView
extends RefCounted


## True when `point` is on screen. Without a camera (tests, servers) everything is.
static func sees(point: Vector3, from: Node) -> bool:
	var camera := from.get_viewport().get_camera_3d()
	return camera == null or camera.is_position_in_frustum(point)
