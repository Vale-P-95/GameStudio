## Traversal moves of Wren (piano del moveset, mosse 5-10): vault, ledge
## climb, slide, wall climb, landing roll and hard landing.
##
## Split out of `Player` to keep the controller readable. It drives the
## player's body and state through `p`; `Player` owns the state machine and
## calls in here from its match on `State`.
class_name PlayerTraversal
extends RefCounted

## Under the top of a ladder the deck it serves ends: the floor below is looked for from there
## down, in steps (m).
const LADDER_DECK := 0.9
const LADDER_STEP := 0.25

## A wall is grabbed at the edge, coming up from the climb, from this height (m).
const CLIMB_TO_LEDGE := 1.85
## Depth taken for an obstacle whose far side is not found (m).
const UNKNOWN_DEPTH := 1.0

var p: Player
## Second of the climbing clip to show: it follows the metres climbed.
var climb_clip_time := 0.0

## The vault or pull-up under way; null on the way off a ladder.
var _move: WrenMoves.Move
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
	var ladder := moving and on_floor and _try_ladder(dir)
	return ladder or _try_obstacle(dir, on_floor)


func _try_obstacle(dir: Vector3, on_floor: bool) -> bool:
	var moving := dir.length_squared() > 0.01
	var wants_ledge := p._jump_buffer_left > 0.0
	if not moving and not wants_ledge:
		return false
	var ahead := dir.normalized() if moving else p.facing()
	var flat_speed := Vector3(p.velocity.x, 0.0, p.velocity.z).length()
	var obstacle := scan(ahead)
	if not obstacle.found and on_floor and flat_speed >= p.stats.vault_min_speed:
		return _try_vault(scan(ahead, p.stats.vault_reach), ahead, flat_speed)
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
			if start_ledge(obstacle):
				p._jump_buffer_left = 0.0
				return true
	if obstacle.climbable and facing_wall and moving:
		var near := Vector2(obstacle.face_point.x - feet.x, obstacle.face_point.z - feet.z).length()
		if near < 0.5 and (not obstacle.has_top or obstacle.height > p.stats.vault_max_height):
			start_climb(obstacle)
			return true
	return on_floor and _try_vault(obstacle, ahead, flat_speed)


func _try_vault(obstacle: TraversalProbe.Obstacle, ahead: Vector3, speed: float) -> bool:
	if (
		obstacle.found
		and obstacle.has_top
		and obstacle.thin
		and ahead.dot(-obstacle.normal) > 0.6
		and speed >= p.stats.vault_min_speed
		and obstacle.height >= p.stats.vault_min_height
		and obstacle.height <= p.stats.vault_max_height
	):
		return start_vault(obstacle, speed)
	return false


func scan(ahead: Vector3, reach := p.stats.traversal_reach) -> TraversalProbe.Obstacle:
	return TraversalProbe.scan(
		p.get_world_3d().direct_space_state,
		p.global_position,
		ahead,
		reach,
		p.stats.vault_max_depth,
		p.collision_mask,
		[p.get_rid()]
	)


## Mossa 6: hand on the obstacle, legs over, speed kept. False, and nothing
## happens, when there is no free place to land.
func start_vault(obstacle: TraversalProbe.Obstacle, speed: float) -> bool:
	var into := -obstacle.normal
	var face := Vector3(obstacle.face_point.x, p.global_position.y, obstacle.face_point.z)
	var distance := (face - p.global_position).dot(into)
	var move := WrenMoves.vault(obstacle.height, _depth_of(obstacle, into), distance, speed)
	move.into = into
	# She runs on where she was going, not towards the middle of the hit.
	move.face = p.global_position + into * distance
	move.start = p.global_position
	var landing := move.end()
	var over := obstacle.top_point.y + TraversalProbe.OVER_CLEARANCE
	if not _is_clear_over(obstacle.top_point, Vector3(landing.x, over, landing.z)):
		return false
	# No ground found is a drop: she leaves the path in the air and falls.
	landing.y = ground_height(landing, over, p.global_position.y)
	if landing.y > obstacle.top_point.y - 0.3 or not _fits(landing):
		return false
	move.rise = maxf(landing.y - p.global_position.y, -0.5)
	p.visual.rotation.y = MovementMath.yaw_of(into)
	_start_move(move, into * speed)
	p._set_state(Player.State.VAULT)
	return true


## How deep the obstacle is, from a ray cast back at it from the far side.
func _depth_of(obstacle: TraversalProbe.Obstacle, into: Vector3) -> float:
	var near := obstacle.face_point
	near.y = obstacle.top_point.y - 0.1
	var query := PhysicsRayQueryParameters3D.create(
		near + into * (p.stats.vault_max_depth + 0.6), near, p.collision_mask, [p.get_rid()]
	)
	var hit := p.get_world_3d().direct_space_state.intersect_ray(query)
	return (hit.position - near).dot(into) if not hit.is_empty() else UNKNOWN_DEPTH


## Mossa 7: grabs the edge and pulls up onto it. False, and nothing happens,
## when there is no free place to stand up there.
func start_ledge(obstacle: TraversalProbe.Obstacle) -> bool:
	var into := -obstacle.normal
	var top := obstacle.top_point + into * 0.35
	var over := obstacle.top_point.y + 0.5
	if not _is_clear_over(obstacle.top_point, Vector3(top.x, over, top.z)):
		return false
	# The top may still rise a little: stand on it, not in it.
	top.y = maxf(top.y, ground_height(top, over, top.y))
	if not _fits(top):
		return false
	p.visual.rotation.y = MovementMath.yaw_of(into)
	var face := Vector3(obstacle.face_point.x, p.global_position.y, obstacle.face_point.z)
	var move := WrenMoves.pull(obstacle.top_point.y - face.y, p.stats.ledge_rate)
	move.into = into
	move.face = p.global_position + into * (face - p.global_position).dot(into)
	move.start = p.global_position
	move.rise = top.y - face.y
	_start_move(move, Vector3.ZERO)
	Feedback.emit(Feedback.Tier.SMALL, obstacle.top_point, Feedback.DUST, 0.0)
	p._set_state(Player.State.LEDGE)
	return true


func _is_clear_over(top: Vector3, to: Vector3) -> bool:
	return TraversalProbe.is_clear_over(
		p.get_world_3d().direct_space_state, top, to, p.collision_mask, [p.get_rid()]
	)


## True when Wren fits standing at [param feet].
func _fits(feet: Vector3) -> bool:
	var capsule := p.body_shape.shape as CapsuleShape3D
	return TraversalProbe.fits(
		p.get_world_3d().direct_space_state,
		feet,
		capsule.radius,
		p._stand_height,
		p.collision_mask,
		[p.get_rid()]
	)


func _start_move(move: WrenMoves.Move, exit_velocity: Vector3) -> void:
	_move = move
	_path_time = move.seconds()
	_path_exit_velocity = exit_velocity
	p.velocity = Vector3.ZERO


func _start_path(to: Vector3, arc: float, seconds: float, exit_velocity: Vector3) -> void:
	_move = null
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
	if _move != null:
		p.global_position = _move.place(minf(p._state_time, _path_time))
	else:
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
	var room := _has_headroom()
	if p.input.jump_pressed and room and p.is_on_floor():
		p._set_state(Player.State.MOVE)
		p.velocity.y = p.stats.jump_velocity
	elif t >= 1.0 and room:
		p._set_state(Player.State.MOVE)


func _has_headroom() -> bool:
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


## The animation state of the move under way: one of WrenMoves, or "climb" and
## "ledge" on a ladder. Empty when there is none.
func clip_state() -> StringName:
	match p.state:
		Player.State.CLIMB:
			return &"wall_climb" if _ladder == null else &"climb"
		Player.State.VAULT, Player.State.LEDGE:
			return _move.state if _move != null else &"ledge"
	return &""


## The second of that clip to show now.
func clip_time() -> float:
	if p.state == Player.State.CLIMB:
		return climb_clip_time
	return _move.clip_time(p._state_time) if _move != null else 0.0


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
	_ladder_floor = _floor_of(ladder)
	_ladder_height = ladder.top.y - 0.35 if from_above else p.global_position.y + 0.1
	p.visual.rotation.y = MovementMath.yaw_of(-ladder.normal)
	p.velocity = Vector3.ZERO
	p._set_state(Player.State.CLIMB)


## Where a climb down ends: the first floor met along the rungs. A ladder can go on under a jetty
## or a deck built over its foot.
func _floor_of(ladder: KitLadder) -> float:
	var height := ladder.top.y - LADDER_DECK
	while height > ladder.foot.y + LADDER_STEP:
		var floor_y := ground_height(ladder.hold_at(height), height + LADDER_STEP, ladder.foot.y)
		if floor_y >= height:
			return floor_y
		height -= LADDER_STEP
	return ground_height(ladder.hold_at(ladder.foot.y), ladder.foot.y + 1.2, ladder.foot.y)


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
	climb_clip_time = 0.0
	p.visual.rotation.y = MovementMath.yaw_of(-_climb_normal)
	p.velocity = Vector3.ZERO
	p._set_state(Player.State.CLIMB)


func process_climb(delta: float) -> void:
	if _ladder != null:
		_process_ladder(delta)
		return
	_climb_time += delta
	if is_resting_on_hold():
		p.grip = minf(p.grip + p.stats.climb_grip_regen * delta, _max_grip())
	elif _climb_time > p.stats.climb_free_time * p.tools.tonic.factor("climb_free"):
		p.grip = maxf(p.grip - delta, 0.0)
	var right := (-_climb_normal).cross(Vector3.UP).normalized()
	var climb_up := -p.input.move.y
	p.velocity = (Vector3.UP * climb_up + right * p.input.move.x) * p.stats.climb_speed
	_follow_climb(climb_up, p.input.move.x, delta)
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
	if wall.found and wall.has_top and wall.height <= CLIMB_TO_LEDGE and climb_up > 0.0:
		start_ledge(wall)
	elif not wall.found or not wall.climbable:
		p._set_state(Player.State.MOVE)
	elif climb_up < 0.0 and p.is_on_floor():
		p._set_state(Player.State.MOVE)


## Seconds of grip with what Wren has chewed.
func _max_grip() -> float:
	return p.stats.climb_grip * p.tools.tonic.factor("climb_grip")


## The hands move by as much as the body does: up plays the clip, down runs it backwards.
func _follow_climb(up: float, side: float, delta: float) -> void:
	var stride := WrenMoves.climb_stride()
	var metres := (up if absf(up) > 0.1 else absf(side)) * p.stats.climb_speed * delta
	climb_clip_time = fposmod(climb_clip_time + metres / stride.x * stride.y, stride.y)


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
	p.grip = _max_grip()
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
