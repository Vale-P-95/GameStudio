## Traversal moves of Wren (piano del moveset, mosse 5-10): vault, ledge
## climb, slide, wall climb, landing roll and hard landing.
##
## Split out of `Player` to keep the controller readable. It drives the
## player's body and state through `p`; `Player` owns the state machine and
## calls in here from its match on `State`.
class_name PlayerTraversal
extends RefCounted

var p: Player

var _path_from := Vector3.ZERO
var _path_to := Vector3.ZERO
var _path_arc := 0.0
var _path_time := 0.0
var _path_exit_velocity := Vector3.ZERO
var _slide_dir := Vector3.FORWARD
var _slide_start_speed := 0.0
var _climb_normal := Vector3.BACK
var _climb_time := 0.0
var _ladder: KitLadder
var _ladder_height := 0.0
var _ladder_floor := 0.0
## True from a step down onto a ladder until the stick is let go: the push that walked
## Wren to the edge must not send her straight back up.
var _ladder_stick_held := false


func _init(player: Player) -> void:
	p = player


## Starts a vault, ledge grab or climb if the way ahead allows one.
func try_start(dir: Vector3, on_floor: bool) -> bool:
	var moving := dir.length_squared() > 0.01
	if moving and on_floor and _try_ladder(dir):
		return true
	var wants_ledge := p._jump_buffer_left > 0.0
	if not moving and not wants_ledge:
		return false
	var ahead := dir.normalized() if moving else p.facing()
	var obstacle := scan(ahead)
	if not obstacle.found:
		return false
	var into := -obstacle.normal
	var facing_wall := ahead.dot(into) > 0.6
	var feet := p.global_position
	if wants_ledge and obstacle.has_top and facing_wall:
		if (
			obstacle.height > p.stats.vault_max_height
			and obstacle.height <= p.stats.ledge_max_height
		):
			p._jump_buffer_left = 0.0
			start_ledge(obstacle)
			return true
	if obstacle.climbable and facing_wall and moving:
		var near := Vector2(obstacle.face_point.x - feet.x, obstacle.face_point.z - feet.z).length()
		if near < 0.5 and (not obstacle.has_top or obstacle.height > p.stats.vault_max_height):
			start_climb(obstacle)
			return true
	var flat_speed := Vector3(p.velocity.x, 0.0, p.velocity.z).length()
	if (
		on_floor
		and facing_wall
		and obstacle.has_top
		and obstacle.thin
		and flat_speed >= p.stats.vault_min_speed
		and obstacle.height >= p.stats.vault_min_height
		and obstacle.height <= p.stats.vault_max_height
	):
		start_vault(obstacle, flat_speed)
		return true
	return false


func scan(ahead: Vector3) -> TraversalProbe.Obstacle:
	return TraversalProbe.scan(
		p.get_world_3d().direct_space_state,
		p.global_position,
		ahead,
		p.stats.traversal_reach,
		p.stats.vault_max_depth,
		p.collision_mask,
		[p.get_rid()]
	)


## Mossa 6: hand on the obstacle, legs over, speed kept.
func start_vault(obstacle: TraversalProbe.Obstacle, speed: float) -> void:
	var into := -obstacle.normal
	var face := Vector3(obstacle.face_point.x, p.global_position.y, obstacle.face_point.z)
	var landing := face + into * (p.stats.vault_max_depth + 0.45)
	landing.y = ground_height(landing, obstacle.top_point.y + 0.5, p.global_position.y)
	p.visual.rotation.y = MovementMath.yaw_of(into)
	var arc := obstacle.top_point.y + 0.25 - maxf(p.global_position.y, landing.y)
	_start_path(landing, arc, p.stats.vault_time, into * speed)
	p._set_state(Player.State.VAULT)


## Mossa 7: grabs the edge and pulls up onto it.
func start_ledge(obstacle: TraversalProbe.Obstacle) -> void:
	var into := -obstacle.normal
	var top := obstacle.top_point + into * 0.35
	p.visual.rotation.y = MovementMath.yaw_of(into)
	_start_path(top, 0.0, p.stats.ledge_time, Vector3.ZERO)
	Feedback.emit(Feedback.Tier.SMALL, obstacle.top_point, Feedback.DUST, 0.0)
	p._set_state(Player.State.LEDGE)


func _start_path(to: Vector3, arc: float, seconds: float, exit_velocity: Vector3) -> void:
	_path_from = p.global_position
	_path_to = to
	_path_arc = maxf(arc, 0.0)
	_path_time = seconds
	_path_exit_velocity = exit_velocity
	p.velocity = Vector3.ZERO


## Moves the body along the vault arc or the ledge climb. Collision is off the
## hook here: the sensors already checked the path.
func process_path(_delta: float) -> void:
	var t := clampf(p._state_time / _path_time, 0.0, 1.0)
	p.global_position = path_point(
		_path_from, _path_to, _path_arc, t, p.state == Player.State.LEDGE
	)
	if t >= 1.0:
		p.velocity = _path_exit_velocity
		p._set_state(Player.State.MOVE)


## Point at [param t] (0-1) of a traversal path. A vault is an arc of height
## [param arc] over the straight line; a ledge climb rises first, then steps in.
static func path_point(
	from: Vector3, to: Vector3, arc: float, t: float, rise_first: bool
) -> Vector3:
	if rise_first:
		var up := clampf(t / 0.6, 0.0, 1.0)
		var across := clampf((t - 0.6) / 0.4, 0.0, 1.0)
		var p := from.lerp(Vector3(to.x, from.y, to.z), across)
		p.y = lerpf(from.y, to.y, up)
		return p
	var point := from.lerp(to, t)
	point.y += arc * 4.0 * t * (1.0 - t)
	return point


func ground_height(point: Vector3, from_y: float, fallback: float) -> float:
	var query := PhysicsRayQueryParameters3D.create(
		Vector3(point.x, from_y, point.z),
		Vector3(point.x, fallback - 3.0, point.z),
		p.collision_mask,
		[p.get_rid()]
	)
	var hit := p.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.position.y if not hit.is_empty() else fallback


## Mossa 8: from a sprint, drop low and slide.
func start_slide() -> void:
	_slide_dir = p.facing()
	_slide_dir.y = 0.0
	_slide_dir = _slide_dir.normalized()
	_slide_start_speed = maxf(Vector3(p.velocity.x, 0.0, p.velocity.z).length(), p.stats.walk_speed)
	set_body_height(p.stats.slide_height)
	Feedback.emit(Feedback.Tier.SMALL, p.global_position, Feedback.DUST, 0.0)
	p._set_state(Player.State.SLIDE)


func process_slide(_delta: float) -> void:
	var t := clampf(p._state_time / p.stats.slide_time, 0.0, 1.0)
	var speed := lerpf(_slide_start_speed, p.stats.slide_end_speed, t)
	p.velocity.x = _slide_dir.x * speed
	p.velocity.z = _slide_dir.z * speed
	var room := has_headroom()
	if p.input.jump_pressed and room and p.is_on_floor():
		p._set_state(Player.State.MOVE)
		p.velocity.y = p.stats.jump_velocity
	elif t >= 1.0 and room:
		p._set_state(Player.State.MOVE)


func has_headroom() -> bool:
	return TraversalProbe.has_headroom(
		p.get_world_3d().direct_space_state,
		p.global_position,
		p._stand_height,
		p.collision_mask,
		[p.get_rid()]
	)


func set_body_height(height: float) -> void:
	var capsule := p.body_shape.shape as CapsuleShape3D
	capsule.height = height
	p.body_shape.position.y = height * 0.5


## False while a move drives the body itself: vault, ledge and ladders.
func moves_by_physics() -> bool:
	if p.state != Player.State.CLIMB:
		_ladder = null
	return p.state != Player.State.VAULT and p.state != Player.State.LEDGE and _ladder == null


func on_ladder() -> bool:
	return _ladder != null


## Lifts Wren onto a low step in her way (stairs, door sills, decks), up to
## `stats.step_height`. The body slides up smoothly after the capsule.
func step_up(delta: float) -> void:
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
	var rise := _tread_height(near)
	# A top too narrow to stand on (a post, a rail) is no step.
	if rise <= 0.02 or _tread_height(near + dir * p.stats.step_depth) < rise - 0.08:
		return
	var lift := Vector3.UP * (rise + 0.02)
	var raised := p.global_transform.translated(lift)
	if p.test_move(p.global_transform, lift) or p.test_move(raised, dir * 0.1):
		return
	p.global_position += lift
	p.visual.position.y -= lift.y


## Height over Wren's feet of a walkable surface under `point`, 0 when there is none
## within reach of a step.
func _tread_height(point: Vector3) -> float:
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


func _try_ladder(dir: Vector3) -> bool:
	for node in p.get_tree().get_nodes_in_group(KitLadder.GROUP):
		var ladder := node as KitLadder
		var below := ladder.grabbed_from_below(p.global_position, dir)
		if below or ladder.grabbed_from_above(p.global_position, dir):
			_start_ladder(ladder, not below)
			return true
	return false


func _start_ladder(ladder: KitLadder, from_above: bool) -> void:
	_ladder = ladder
	_ladder_stick_held = from_above
	_ladder_floor = ground_height(ladder.hold_at(ladder.foot.y), ladder.foot.y + 1.2, ladder.foot.y)
	_ladder_height = ladder.top.y - 0.35 if from_above else p.global_position.y + 0.1
	p.visual.rotation.y = MovementMath.yaw_of(-ladder.normal)
	p.velocity = Vector3.ZERO
	p._set_state(Player.State.CLIMB)


func _process_ladder(delta: float) -> void:
	var climb := -p.input.move.y
	if _ladder_stick_held:
		if p.input.move.length() < 0.2:
			_ladder_stick_held = false
		else:
			climb = -absf(climb)
	if p.input.jump_pressed or p.input.dodge_pressed:
		p.velocity = _ladder.normal * p.stats.climb_jump_back
		p._set_state(Player.State.MOVE)
		return
	_ladder_height = clampf(
		_ladder_height + climb * p.stats.ladder_speed * delta, _ladder_floor, _ladder.top.y
	)
	var before := p.global_position
	p.global_position = before.move_toward(
		_ladder.hold_at(_ladder_height), p.stats.ladder_speed * 3.0 * delta
	)
	# Read by the climbing animation.
	p.velocity = Vector3.UP * climb * p.stats.ladder_speed
	p._air_peak_y = p.global_position.y
	if climb > 0.0 and _ladder_height >= _ladder.top.y - 0.01:
		var off := _ladder.exit
		_ladder = null
		_start_path(off + Vector3.UP * 0.02, 0.0, p.stats.ledge_time, Vector3.ZERO)
		p._set_state(Player.State.LEDGE)
	elif climb < 0.0 and _ladder_height <= _ladder_floor + 0.01:
		p.velocity = Vector3.ZERO
		p._set_state(Player.State.MOVE)


## Mossa 10: climbs on surfaces marked for it (I-52).
func start_climb(obstacle: TraversalProbe.Obstacle) -> void:
	_climb_normal = obstacle.normal
	_climb_time = 0.0
	p.visual.rotation.y = MovementMath.yaw_of(-_climb_normal)
	p.velocity = Vector3.ZERO
	p._set_state(Player.State.CLIMB)


func process_climb(delta: float) -> void:
	if _ladder != null:
		_process_ladder(delta)
		return
	_climb_time += delta
	if is_resting_on_hold():
		p.grip = minf(p.grip + p.stats.climb_grip_regen * delta, p.stats.climb_grip)
	elif _climb_time > p.stats.climb_free_time:
		p.grip = maxf(p.grip - delta, 0.0)
	var right := (-_climb_normal).cross(Vector3.UP).normalized()
	var climb_up := -p.input.move.y
	p.velocity = (Vector3.UP * climb_up + right * p.input.move.x) * p.stats.climb_speed
	p.velocity -= _climb_normal * 0.5
	if p.input.jump_pressed:
		p.velocity = _climb_normal * p.stats.climb_jump_back + Vector3.UP * p.stats.climb_jump_up
		p._set_state(Player.State.MOVE)
		return
	if p.grip <= 0.0 or p.input.dodge_pressed:
		p.velocity = _climb_normal
		p._set_state(Player.State.MOVE)
		return
	var wall := scan(-_climb_normal)
	if wall.found and wall.has_top and wall.height <= p.stats.ledge_max_height and climb_up > 0.0:
		start_ledge(wall)
	elif not wall.found or not wall.climbable:
		p._set_state(Player.State.MOVE)
	elif climb_up < 0.0 and p.is_on_floor():
		p._set_state(Player.State.MOVE)


## True while Wren overlaps a rest hold (an Area3D in group "climb_rest").
func is_resting_on_hold() -> bool:
	for node in p.get_tree().get_nodes_in_group(&"climb_rest"):
		var area := node as Area3D
		if area != null and area.overlaps_body(p):
			return true
	return false


## The player was moved elsewhere (a door): the way there does not count as a fall.
func forget_fall() -> void:
	p._air_peak_y = p.global_position.y
	p._was_on_floor = true


## Mossa 5: what a touchdown does after a fall of [param height] metres.
func on_touchdown(height: float) -> void:
	if p.state == Player.State.CLIMB:
		return
	p.grip = p.stats.climb_grip
	if height > p.stats.fall_damage_height:
		p.health.spend((height - p.stats.fall_damage_height) * p.stats.fall_damage_per_metre)
	if p.state != Player.State.MOVE or height < p.stats.roll_fall_height or p.health.current <= 0.0:
		return
	var dir := MovementMath.camera_relative(p.input.move, p.camera_yaw)
	if dir.length_squared() > 0.01 or p._dodge_buffer_left > 0.0:
		p._dodge_dir = dir.normalized() if dir.length_squared() > 0.01 else p.facing()
		p._dodge_buffer_left = 0.0
		p._set_state(Player.State.ROLL)
	else:
		p._set_state(Player.State.LAND_HARD)


func process_roll(_delta: float) -> void:
	var t := p._state_time / p.stats.roll_time
	var speed := lerpf(p.stats.sprint_speed, p.stats.walk_speed, clampf(t, 0.0, 1.0))
	p.velocity.x = p._dodge_dir.x * speed
	p.velocity.z = p._dodge_dir.z * speed
	if p._state_time >= p.stats.roll_time:
		p._set_state(Player.State.MOVE)


func process_hard_landing(delta: float) -> void:
	p.velocity.x = move_toward(p.velocity.x, 0.0, p.stats.acceleration * delta)
	p.velocity.z = move_toward(p.velocity.z, 0.0, p.stats.acceleration * delta)
	if p._state_time >= p.stats.hard_landing_time:
		p._set_state(Player.State.MOVE)
