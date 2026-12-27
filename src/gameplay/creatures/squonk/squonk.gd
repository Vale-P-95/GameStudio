## The squonk of the Squonk Glen: a trial of quiet, never a fight (D-038). At dusk it weeps
## under the firs, each time at another spot. Whoever keeps still or bows low can watch it
## from afar; who comes near makes it cower, then scuttle off; who comes too near or runs
## finds a pool of tears, and has to wait for the next dusk. It never writes in the book:
## the line is written only by choice, in the dialogue `c5_squonk`.
class_name Squonk
extends Node3D

## Somebody is watching it, unseen or not, for the first time this dusk.
signal watched
## It dissolved into tears.
signal melted

enum State { AWAY, WEEPING, WANDERING, COWERING, FLEEING, MELTING }

const TEMPER := "res://src/resources/creatures/squonk_temper.tres"
## Seconds it stays at each thing when nobody is there: one round of Weep, a while standing.
const WEEP_TIME := 13.8
const STAND_TIME := 5.8
## How long it takes to gather from the damp ground, out of sight.
const GATHER_TIME := 1.6
const LEAN := 6.0

@export var temper: SquonkTemper

## Ground height, (x, z) -> y. Set by the land.
var height_at := func(_x: float, _z: float) -> float: return 0.0
## The hour of the day, () -> float. Set by the land.
var hour_of_day := func() -> float: return 19.0
## Who may frighten it: the player, found in its group when not set.
var watcher: Node3D
var state := State.AWAY
var fright := 0.0
var flights := 0
var dusks := 0
var body := SquonkBody.new()
var trail := TearTrail.new()
var ray := DuskRay.new()
var _spent := false
var _seen := false
var _left := 0.0
var _goal := Vector3.ZERO
var _spot := Vector3.ZERO
var _last_place := Vector3.INF
var _speed := 0.0
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	_rng.seed = 13


func _ready() -> void:
	if temper == null:
		temper = load(TEMPER)
	body.name = "Body"
	body.top_level = true
	body.visible = false
	add_child(body)
	trail.name = "Trail"
	add_child(trail)
	add_child(ray)
	body.clips().animation_finished.connect(_on_clip_finished)
	body.dissolved.connect(_on_dissolved)


func _physics_process(delta: float) -> void:
	var dusk := temper.is_dusk(hour_of_day.call())
	if state == State.AWAY:
		if not dusk:
			_spent = false
		elif not _spent and _nobody_near():
			appear()
		return
	if state == State.MELTING:
		return
	_feel(delta)
	if state == State.MELTING:
		return
	if not dusk and state != State.FLEEING and _nobody_near():
		_go_away()
		return
	_act(delta)
	_settle(delta)


## Comes out to weep at the spot of this dusk.
func appear() -> void:
	_spot = _on_ground(_place(temper.spots[dusks % temper.spots.size()]))
	dusks += 1
	fright = 0.0
	flights = 0
	_seen = false
	body.global_position = _spot
	# It weeps with its face to the light.
	var sunset := -DuskRay.TOWARDS
	body.rotation.y = atan2(sunset.x, sunset.z) + _rng.randf_range(-0.6, 0.6)
	body.visible = true
	trail.lift()
	ray.fall_on(_spot)
	body.gather(GATHER_TIME)
	_weep()


## Dissolves into tears where it is.
func melt() -> void:
	if state == State.MELTING or state == State.AWAY:
		return
	state = State.MELTING
	_spent = true
	body.dissolve(height_at)
	melted.emit()


func _feel(delta: float) -> void:
	var who := _who()
	if who == null:
		fright = maxf(0.0, fright - temper.calm_still * delta)
		return
	if _last_place.is_finite() and delta > 0.0:
		var pace := Vector3(who.global_position - _last_place) * Vector3(1.0, 0.0, 1.0)
		_speed = lerpf(_speed, pace.length() / delta, minf(1.0, delta * 8.0))
	_last_place = who.global_position
	var distance := body.global_position.distance_to(who.global_position)
	if temper.dissolves(distance, _speed):
		melt()
		return
	var stared := distance < temper.notice_distance and _is_stared_at()
	if stared and not _seen:
		_seen = true
		watched.emit()
	fright += temper.fright_rate(distance, _speed, stared, _is_bowed(who)) * delta
	fright = clampf(fright, 0.0, 1.0)
	if state == State.FLEEING:
		return
	if fright >= 1.0:
		if flights >= temper.flights:
			melt()
		else:
			_flee(who.global_position)
	elif state == State.COWERING:
		if fright <= temper.calm_at:
			_weep()
	elif fright >= temper.cower_at:
		_cower()


func _act(delta: float) -> void:
	match state:
		State.WEEPING:
			_left -= delta
			if _left <= 0.0:
				if body.current_clip() == &"Weep":
					_stand()
				else:
					_wander()
		State.WANDERING:
			if _walk_to_goal(temper.walk_speed, delta):
				_weep()
		State.FLEEING:
			if _walk_to_goal(temper.run_speed * temper.flight_rate, delta):
				fright = temper.cower_at
				_cower()
		State.COWERING:
			var who := _who()
			if who != null:
				# It turns its shoulder: it cannot bear to be looked in the eyes.
				var away := body.global_position - who.global_position
				_turn(atan2(away.x, away.z) + 1.2, delta * 0.5)


func _weep() -> void:
	state = State.WEEPING
	_left = WEEP_TIME
	body.play(&"Weep")


func _stand() -> void:
	state = State.WEEPING
	_left = STAND_TIME
	body.play(&"Idle")


func _wander() -> void:
	state = State.WANDERING
	var turn := _rng.randf() * TAU
	var stray := Vector2.from_angle(turn) * temper.wander_radius * _rng.randf_range(0.5, 1.0)
	_goal = _on_ground(_spot + Vector3(stray.x, 0.0, stray.y))
	body.play(&"Walk")


func _cower() -> void:
	state = State.COWERING
	body.play(&"Notice")


func _flee(from: Vector3) -> void:
	state = State.FLEEING
	flights += 1
	var away := (body.global_position - from) * Vector3(1.0, 0.0, 1.0)
	away = away.normalized().rotated(Vector3.UP, _rng.randf_range(-0.5, 0.5))
	_goal = _on_ground(body.global_position + away * temper.flight_length)
	_spot = _goal
	body.play(&"Run", temper.flight_rate)


func _go_away() -> void:
	state = State.AWAY
	_spent = true
	body.fade_away(GATHER_TIME)
	body.voice.sob.stop()
	ray.leave()


func _on_clip_finished(clip: StringName) -> void:
	if clip == &"Notice" and state == State.COWERING:
		body.play(&"Tremble")


func _on_dissolved() -> void:
	state = State.AWAY
	ray.leave()


## Steps towards the goal; true when it is there.
func _walk_to_goal(speed: float, delta: float) -> bool:
	var way := (_goal - body.global_position) * Vector3(1.0, 0.0, 1.0)
	if way.length() < 0.12:
		return true
	var yaw := atan2(way.x, way.z)
	_turn(yaw, delta)
	var facing := Vector3(sin(body.rotation.y), 0.0, cos(body.rotation.y))
	# It goes where its nose points, slower while it is still turning.
	var straight := clampf(facing.dot(way.normalized()), 0.15, 1.0)
	body.global_position += facing * speed * straight * delta
	trail.follow(body.global_position, height_at)
	return false


func _turn(yaw: float, delta: float) -> void:
	var gap := wrapf(yaw - body.rotation.y, -PI, PI)
	var rate := temper.turn_speed * (2.0 if state == State.FLEEING else 1.0)
	body.rotation.y += clampf(gap * 4.0, -rate, rate) * delta


## Keeps the feet on the ground and the body along the slope.
func _settle(delta: float) -> void:
	var at := _on_ground(body.global_position)
	body.global_position = at
	var up := TearTrail.ground_normal(at, height_at)
	var side := up.cross(Vector3(sin(body.rotation.y), 0.0, cos(body.rotation.y))).normalized()
	var slope := Basis(side, up, side.cross(up)).orthonormalized()
	body.basis = body.basis.orthonormalized().slerp(slope, minf(1.0, delta * LEAN))


func _who() -> Node3D:
	if watcher == null or not is_instance_valid(watcher):
		watcher = get_tree().get_first_node_in_group(&"player") as Node3D
	return watcher


## Nobody is close enough to see it come or go.
func _nobody_near() -> bool:
	var who := _who()
	if who == null:
		return true
	var from := body.global_position
	if state == State.AWAY:
		from = _place(temper.spots[dusks % temper.spots.size()])
	var gap := (from - who.global_position) * Vector3(1.0, 0.0, 1.0)
	return gap.length() > temper.notice_distance * 1.25


func _is_bowed(who: Node3D) -> bool:
	return who is Player and (who as Player).state == Player.State.BOW


func _is_stared_at() -> bool:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return false
	var to := (body.global_position + Vector3.UP * 0.2 - camera.global_position).normalized()
	return -camera.global_basis.z.dot(to) > cos(deg_to_rad(temper.stare_angle))


func _place(offset: Vector2) -> Vector3:
	return global_position + Vector3(offset.x, 0.0, offset.y)


func _on_ground(at: Vector3) -> Vector3:
	return Vector3(at.x, height_at.call(at.x, at.z), at.z)
