## Pure scoring for lock-on: which target to pick and which is next.
##
## Kept free of nodes so it can be unit-tested with plain vectors.
class_name LockOnTargeting
extends RefCounted

## How much the angle from the view direction matters against distance.
## 1.0 means 90 degrees off-centre costs as much as the full range.
const ANGLE_WEIGHT := 1.0


## Returns the index of the best candidate, or -1.
## `view_dir` is the camera's flat forward direction.
static func pick_best(
	origin: Vector3, view_dir: Vector3, positions: Array[Vector3], max_range: float
) -> int:
	var best := -1
	var best_score := INF
	var forward := _flat(view_dir)
	for i in positions.size():
		var to_target := _flat(positions[i] - origin)
		var distance := to_target.length()
		if distance > max_range or distance < 0.001:
			continue
		var angle := forward.angle_to(to_target / distance)
		if angle > PI * 0.5:
			continue
		var score := distance / max_range + ANGLE_WEIGHT * angle / (PI * 0.5)
		if score < best_score:
			best_score = score
			best = i
	return best


## Returns the index of the next target to the right (`direction` = 1) or
## left (-1) of `current`, as seen from `origin`. Returns `current` if none.
static func pick_next(
	origin: Vector3,
	positions: Array[Vector3],
	current: int,
	direction: int,
	max_range: float,
) -> int:
	if current < 0 or current >= positions.size():
		return current
	var current_dir := _flat(positions[current] - origin).normalized()
	var best := current
	var best_angle := INF
	for i in positions.size():
		if i == current:
			continue
		var to_target := _flat(positions[i] - origin)
		if to_target.length() > max_range:
			continue
		# Signed angle around +Y; negative is clockwise, i.e. to the right.
		var signed := current_dir.signed_angle_to(to_target.normalized(), Vector3.UP)
		var side := -signed * direction
		if side > 0.0 and side < best_angle:
			best_angle = side
			best = i
	return best


static func _flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)
