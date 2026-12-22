## Stairs, door sills and decks: lifts Wren onto a low step in her way.
class_name PlayerStepUp
extends RefCounted


## Lifts Wren onto a low step in her way (stairs, door sills, decks), up to
## `stats.step_height`. The body slides up smoothly after the capsule.
static func apply(p: Player, delta: float) -> void:
	p.visual.position.y = move_toward(p.visual.position.y, 0.0, p.stats.step_smoothing * delta)
	var motion := Vector3(p.velocity.x, 0.0, p.velocity.z) * delta
	if not p.is_on_floor() or p.velocity.y > 0.0 or motion.length() < 0.001:
		return
	var hit := KinematicCollision3D.new()
	if not p.test_move(p.global_transform, motion, hit):
		return
	if hit.get_normal().angle_to(Vector3.UP) <= p.floor_max_angle:
		return
	var dir := motion.normalized()
	var radius := (p.body_shape.shape as CapsuleShape3D).radius
	var near := p.global_position + dir * (radius + 0.08)
	var rise := _tread_height(p, near)
	# A top too narrow to stand on (a post, a rail) is no step.
	if rise <= 0.02 or _tread_height(p, near + dir * p.stats.step_depth) < rise - 0.08:
		return
	var lift := Vector3.UP * (rise + 0.02)
	var raised := p.global_transform.translated(lift)
	if p.test_move(p.global_transform, lift) or p.test_move(raised, dir * 0.1):
		return
	p.global_position += lift
	p.visual.position.y -= lift.y


## Height over Wren's feet of a walkable surface under `point`, 0 when there is none
## within reach of a step.
static func _tread_height(p: Player, point: Vector3) -> float:
	var reach := p.stats.step_height
	var query := PhysicsRayQueryParameters3D.create(
		Vector3(point.x, p.global_position.y + reach + 0.02, point.z),
		Vector3(point.x, p.global_position.y - reach, point.z),
		p.collision_mask,
		[p.get_rid()]
	)
	query.hit_from_inside = true
	var hit := p.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or (hit.normal as Vector3).angle_to(Vector3.UP) > p.floor_max_angle:
		return 0.0
	return (hit.position as Vector3).y - p.global_position.y
