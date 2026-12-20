## Pure helpers for the character controller.
class_name MovementMath
extends RefCounted


## Converts 2D input (x right, y down/back) into a flat world direction
## relative to a camera yaw in radians.
static func camera_relative(input: Vector2, camera_yaw: float) -> Vector3:
	var dir := Vector3(input.x, 0.0, input.y)
	return dir.rotated(Vector3.UP, camera_yaw)


## Moves horizontal velocity toward `target` by at most `accel * delta`,
## leaving the vertical component alone.
static func approach(velocity: Vector3, target: Vector3, accel: float, delta: float) -> Vector3:
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	flat = flat.move_toward(Vector3(target.x, 0.0, target.z), accel * delta)
	return Vector3(flat.x, velocity.y, flat.z)


## Rotates a yaw angle toward `target_yaw` with exponential smoothing.
static func turn_toward(yaw: float, target_yaw: float, speed: float, delta: float) -> float:
	return lerp_angle(yaw, target_yaw, 1.0 - exp(-speed * delta))


## Yaw (around +Y) that makes -Z point along `dir`.
static func yaw_of(dir: Vector3) -> float:
	return atan2(-dir.x, -dir.z)
