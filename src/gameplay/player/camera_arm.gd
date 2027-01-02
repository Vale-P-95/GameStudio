## How far behind Wren the camera may stand, frame after frame. The free length is measured where
## the view is now and where it is about to be, so the camera starts to come in before a wall
## arrives and reaches it as it does, instead of jumping. It goes back out slowly, and only when
## nothing is about to push it in again. Thin things (a post, a young trunk) pass between the
## camera and Wren without moving it, unless they stay there.
##
## Needs only the physics space: no nodes, so a test can drive it.
class_name CameraArm
extends RefCounted

## Walls as they are drawn, with every beam and stone: only the way back to the lens asks them. The
## point it hangs from, near her body, would tremble along them.
const DRAWN_LAYER := 128
## They count from this far from the hold (m).
const DRAWN_FROM := 0.35
## Room kept around the lens (m).
const RADIUS := 0.2
## The point the camera hangs from keeps this much more: a ball that starts against a wall is
## held by the physics even when it moves away from it (m).
const SKIN := 0.03
## The view is asked this many seconds ahead.
const AHEAD: Array[float] = [0.08, 0.17, 0.28, 0.42, 0.6]
## Turns further ahead than this are a flick: nobody can foresee where they end (rad).
const FARTHEST_TURN := 1.0
## Side by side rays that measure how wide an obstacle is: step and count on each side (m).
const FAN_STEP := 0.3
const FAN_SIDE := 4
## The rays look for the rest of the obstacle this much nearer and farther (m).
const FAN_DEPTH := 1.6
## An obstacle that stops at most this many neighbouring rays is thin.
const THIN_RAYS := 3
## Looks for free room again this far behind a thin obstacle, and for so many obstacles (m).
const BEYOND: Array[float] = [0.5, 0.9, 1.4]
const MOST_THIN := 3
## Seconds a thin obstacle may stand before Wren until the camera comes in front of it, and how
## fast it then goes through (m/s).
const THIN_PATIENCE := 0.35
const THIN_SPEED := 14.0
## With less room than this in front of something thin the lens stays behind it: it would be on
## her back (m).
const LEAST_BEFORE_THIN := 1.2
## A box no thicker than this, on two of its sides, is a pole or a rail, however long (m).
const ROD := 0.26
## Speed of the way in when an obstacle came between unforeseen (m/s).
const SLIP_SPEED := 18.0
## How quickly the speed of the way in follows what is needed (s).
const IN_SMOOTH := 0.045
## Seconds with nothing pushing it in before it goes out again.
const OUT_WAIT := 0.12
## Smoothing of the way out (s) and its highest speed (m/s).
const OUT_SMOOTH := 0.3
const OUT_SPEED := 7.0
## A wanted length that grows faster than this is a cut, not a movement (m/s).
const WIDEN_SPEED := 40.0
## How quickly the measured speeds of the view follow the real ones (s).
const RATE_SMOOTH := 0.05

## A wall with an opening is looked for this far aside of the way back to the lens (m), on both.
const DOOR_ASIDE: Array[float] = [0.6, 1.0, 1.5, 2.1]
## The two sides of an opening are one wall: they face the same way, and lie on one plane (m).
const DOOR_FACING := 0.95
const DOOR_FLAT := 0.35
## The lens comes in after her once it has this much room on her side of the opening (m).
const DOOR_ROOM := 1.2
## How long it takes to come in (s) and its highest speed (m/s): going straight, and while the view
## turns, because then the wall beside the opening is about to hide her.
const DOOR_PACE := Vector2(0.3, 5.0)
const DOOR_PACE_TURNING := Vector2(0.15, 12.0)

## Follows her through doors and arches, instead of watching her from behind the wall.
var through_doors := false
## Layers that stop the camera.
var mask := 1:
	set(value):
		mask = value
		_now_mask = value
var exclude: Array[RID] = []
## Length now (m) and its speed (m/s, negative on the way in).
var length := 0.0
var speed := 0.0

var _now_mask := 1
var _ball := SphereShape3D.new()
var _sweep := PhysicsShapeQueryParameters3D.new()
var _ray := PhysicsRayQueryParameters3D.new()
var _last_hold := Vector3.INF
var _last_look := Vector2.ZERO
var _drift := Vector3.ZERO
var _turning := Vector2.ZERO
var _covered := 0.0
## Seconds since something last pushed it in, and how far.
var _calm := 1.0
var _in_goal := 0.0
var _last_wanted := 0.0
## The lens is on its way in from behind something thin.
var _is_crossing := false
## The way her hold is about to go, swept once a frame.
var _path_from := Vector3.INF
var _path_drift := Vector3.ZERO
var _path_free := 0.0
## The last free length was measured past something thin.
var _is_thin := false


func _init() -> void:
	_ball.radius = RADIUS
	_sweep.shape = _ball


## The camera is somewhere else: no way in or out from where it was.
func reset(space: PhysicsDirectSpaceState3D, hold: Vector3, look: Vector2, wanted: float) -> void:
	_drift = Vector3.ZERO
	_turning = Vector2.ZERO
	_last_hold = hold
	_last_look = look
	_covered = 0.0
	_is_crossing = false
	_calm = 1.0
	speed = 0.0
	_last_wanted = wanted
	length = free_length(space, hold, look, wanted, false)
	if length < LEAST_BEFORE_THIN:
		length = free_length(space, hold, look, wanted, true)


## The length for this frame. `hold` is the point the camera hangs from, `look` its pitch and yaw,
## `wanted` the length with nothing in the way. In the slow time of a blow the hand that turns
## the view is not slow.
func step(
	space: PhysicsDirectSpaceState3D, hold: Vector3, look: Vector2, wanted: float, delta: float
) -> float:
	if delta <= 0.0 or not _last_hold.is_finite():
		reset(space, hold, look, wanted)
		return length
	_measure_rates(hold, look, delta)
	var before := length
	# What is wide stops the camera at once; what is thin only if it does not go away.
	var solid := free_length(space, hold, look, wanted, true)
	var goal := solid
	_is_crossing = _is_crossing or _covered > 0.0
	_covered = _covered + delta if _is_thin else 0.0
	if _covered > THIN_PATIENCE:
		var before_it := free_length(space, hold, look, wanted, false)
		if before_it >= LEAST_BEFORE_THIN:
			goal = minf(goal, before_it)
	var hurry := maxf((length - goal) / 0.1, 0.0)
	if goal < solid:
		hurry = minf(hurry, THIN_SPEED)
	if _drift.length() > 0.2 or _turning.length() > 0.05:
		for time in AHEAD:
			var free := free_length_after(time, space, hold, look, wanted)
			goal = minf(goal, free)
			hurry = maxf(hurry, (length - free) / time)
	if through_doors:
		var door := _door_behind(space, hold, look)
		if door >= DOOR_ROOM and door < goal:
			var pace := DOOR_PACE_TURNING if absf(_turning.y) > 0.3 else DOOR_PACE
			goal = door
			hurry = maxf(hurry, minf((length - door) / pace.x, pace.y))
	_calm += delta
	if goal < length:
		_calm = 0.0
		_in_goal = goal
		speed = lerpf(speed, -hurry, 1.0 - exp(-delta / IN_SMOOTH))
		length = maxf(length + speed * delta, goal)
	elif (
		goal >= wanted
		and length >= _last_wanted - 0.02
		and wanted - _last_wanted < WIDEN_SPEED * delta
	):
		# Nothing holds it: a wider view asked by the game comes at the pace of the game.
		length = wanted
		speed = 0.0
	elif _calm < OUT_WAIT:
		# Between a leaf and the next it would go in and out by a hand: it slows down and waits.
		speed = lerpf(speed, 0.0, 1.0 - exp(-delta / IN_SMOOTH))
		length = minf(length, maxf(length + speed * delta, _in_goal))
	else:
		_go_out(goal, delta)
	_last_wanted = wanted
	if length > solid:
		_slip_in(space, hold, backward(look), solid, minf(length, before - SLIP_SPEED * delta))
	else:
		_is_crossing = false
	return length


## Something nobody could foresee stands between her and the camera. While the lens is in the open
## it comes in fast, instead of cutting. It never goes through what stopped it, unless that was
## thin a moment ago: a post is crossed in two or three frames.
func _slip_in(
	space: PhysicsDirectSpaceState3D, hold: Vector3, way: Vector3, solid: float, most: float
) -> void:
	if most > solid:
		_sweep.collision_mask = mask & ~DRAWN_LAYER
		_sweep.exclude = exclude
		_sweep.transform.origin = hold + way * most
		_sweep.motion = Vector3.ZERO
		if _is_crossing or space.intersect_shape(_sweep, 1).is_empty():
			length = most
			speed = -SLIP_SPEED
			return
	length = solid
	speed = minf(speed, 0.0)


## The free length behind `hold`, up to `wanted`. With `past_thin` thin obstacles do not count,
## as long as the camera itself has room behind them.
func free_length(
	space: PhysicsDirectSpaceState3D, hold: Vector3, look: Vector2, wanted: float, past_thin: bool
) -> float:
	_is_thin = false
	var back := backward(look)
	var free := _sweep_free(space, hold, back, wanted)
	if free >= wanted or not past_thin:
		return free
	var reached := free
	for i in MOST_THIN:
		var is_thin := _is_rod_at(space, hold + back * (reached + RADIUS * 0.5))
		if not is_thin and not _is_thin_at(space, hold, back, reached + RADIUS * 2.0):
			break
		var start := _room_behind(space, hold, back, reached, wanted)
		if is_nan(start):
			break
		# A post is behind: the camera has room up to the next obstacle, thin or not.
		_is_thin = true
		reached = start + _sweep_free(space, hold + back * start, back, wanted - start)
		if reached >= wanted - 0.001:
			return wanted
	return reached


## The free length `time` seconds from now, if she and the view go on as they do.
func free_length_after(
	time: float, space: PhysicsDirectSpaceState3D, hold: Vector3, look: Vector2, wanted: float
) -> float:
	return free_length(space, _hold_after(space, hold, time), _look_after(look, time), wanted, true)


## How far behind `hold` the lens is still on her side of the wall whose door or arch it looks
## through, INF when it looks through none.
func _door_behind(space: PhysicsDirectSpaceState3D, hold: Vector3, look: Vector2) -> float:
	var back := backward(look)
	var aside := Vector3.UP.cross(back).normalized()
	var left := _walls_facing(space, hold, back, -aside)
	if left.is_empty():
		return INF
	var right := _walls_facing(space, hold, back, aside)
	for one in left:
		for other in right:
			if one.normal.dot(other.normal) < DOOR_FACING:
				continue
			if absf(one.distance_to(other.normal * other.d)) > DOOR_FLAT:
				continue
			var slant := -one.normal.dot(back)
			return (one.distance_to(hold) - RADIUS) / slant
	return INF


## The walls that face her beside the way back to the lens, on the side of `aside`.
func _walls_facing(
	space: PhysicsDirectSpaceState3D, hold: Vector3, back: Vector3, aside: Vector3
) -> Array[Plane]:
	var walls: Array[Plane] = []
	_ray.collision_mask = _now_mask
	_ray.exclude = exclude
	for far in DOOR_ASIDE:
		var from := hold + aside * far
		_ray.from = hold
		_ray.to = from
		if not space.intersect_ray(_ray).is_empty():
			break
		_ray.from = from
		_ray.to = from + back * (length + far)
		var hit := space.intersect_ray(_ray)
		if hit.is_empty():
			continue
		var facing: Vector3 = hit["normal"]
		if absf(facing.y) < 0.3 and facing.dot(back) < -0.35:
			walls.append(Plane(facing, hit["position"]))
	return walls


## The way from Wren to the camera for a pitch and a yaw.
static func backward(look: Vector2) -> Vector3:
	return Basis.from_euler(Vector3(look.x, look.y, 0.0)).z


## Moves a point from `from` toward `to` as far as a ball of the size of the lens can go. With
## `drawn` it stops at the walls as they are drawn too.
func slide(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, drawn := false) -> Vector3:
	var far := from.distance_to(to)
	if far < 0.001:
		return to
	var way := (to - from) / far
	_ball.radius = RADIUS + SKIN
	_now_mask = mask & ~DRAWN_LAYER
	var free := _sweep_free(space, from, way, far)
	if drawn and mask & DRAWN_LAYER:
		_now_mask = DRAWN_LAYER
		free = _sweep_plain(space, from, way, free)
	_now_mask = mask
	_ball.radius = RADIUS
	return from + way * free


## The point straight over `from` as high as `to`, or under what covers it. Her body fills that
## space, so a ray is enough, even with something at her shoulders.
func rise(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> Vector3:
	var ends := Vector3(from.x, to.y, from.z)
	if ends.y <= from.y:
		return from
	return from + Vector3.UP * maxf(_ray_free(space, from, Vector3.UP, ends.y - from.y) - SKIN, 0.0)


func _go_out(goal: float, delta: float) -> void:
	# Critically damped spring (Game Programming Gems 4, 1.10).
	var omega := 2.0 / OUT_SMOOTH
	var x := omega * delta
	var decay := 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
	var gap := maxf(length - goal, -OUT_SPEED * OUT_SMOOTH)
	var from := maxf(speed, 0.0)
	var push := (from + omega * gap) * delta
	speed = (from - omega * push) * decay
	length = minf(length - gap + (gap + push) * decay, goal)


func _measure_rates(hold: Vector3, look: Vector2, delta: float) -> void:
	var follow := 1.0 - exp(-delta / RATE_SMOOTH)
	_drift = _drift.lerp((hold - _last_hold) / delta, follow)
	var turned := Vector2(look.x - _last_look.x, angle_difference(_last_look.y, look.y))
	_turning = _turning.lerp(turned * maxf(Engine.time_scale, 0.01) / delta, follow)
	_last_hold = hold
	_last_look = look


## Wren does not walk through walls: neither does the point the camera will hang from.
func _hold_after(space: PhysicsDirectSpaceState3D, hold: Vector3, time: float) -> Vector3:
	if _drift.length() < 0.2:
		return hold
	# Every time asked lies on the same line: one sweep to the farthest answers for all.
	if hold != _path_from or _drift != _path_drift:
		_path_from = hold
		_path_drift = _drift
		_path_free = hold.distance_to(slide(space, hold, hold + _drift * AHEAD[-1]))
	return hold + (_drift * time).limit_length(_path_free)


func _look_after(look: Vector2, time: float) -> Vector2:
	return look + (_turning * time).limit_length(FARTHEST_TURN)


func _sweep_free(
	space: PhysicsDirectSpaceState3D, from: Vector3, way: Vector3, far: float
) -> float:
	if far <= 0.0:
		return 0.0
	if _now_mask & DRAWN_LAYER:
		return _sweep_drawn(space, from, way, far)
	return _sweep_plain(space, from, way, far)


func _sweep_plain(
	space: PhysicsDirectSpaceState3D, from: Vector3, way: Vector3, far: float
) -> float:
	_sweep.collision_mask = _now_mask
	_sweep.exclude = exclude
	_sweep.transform.origin = from
	_sweep.motion = way * far
	var share := space.cast_motion(_sweep)[0]
	if share > 0.0:
		return share * far
	# A ball that starts in something (a ledge at her shoulder) is not free to go anywhere: the
	# way is asked with a ray.
	return _ray_free(space, from, way, far)


## With the walls as they are drawn: a stone or a beam right beside her does not count, or the
## view would jump into her at each of them.
func _sweep_drawn(
	space: PhysicsDirectSpaceState3D, from: Vector3, way: Vector3, far: float
) -> float:
	var full := _now_mask
	_now_mask = full & ~DRAWN_LAYER
	var free := _sweep_free(space, from, way, far)
	_now_mask = full
	if free <= DRAWN_FROM:
		return free
	_sweep.collision_mask = DRAWN_LAYER
	_sweep.transform.origin = from + way * DRAWN_FROM
	_sweep.motion = way * (free - DRAWN_FROM)
	var share := space.cast_motion(_sweep)[0]
	if share > 0.0:
		return DRAWN_FROM + share * (free - DRAWN_FROM)
	# The lens would start against it: what counts is whether it covers her.
	_now_mask = DRAWN_LAYER
	var seen := _ray_free(space, from, way, free)
	_now_mask = full
	return seen if seen > DRAWN_FROM else free


func _ray_free(space: PhysicsDirectSpaceState3D, from: Vector3, way: Vector3, far: float) -> float:
	_ray.collision_mask = _now_mask
	_ray.exclude = exclude
	_ray.hit_back_faces = false
	_ray.hit_from_inside = false
	_ray.from = from
	_ray.to = from + way * (far + RADIUS)
	var hit := space.intersect_ray(_ray)
	return far if hit.is_empty() else maxf(from.distance_to(hit["position"]) - RADIUS, 0.0)


## Asks a row of rays beside the way to the camera, around the depth of the obstacle: a thin one
## stops only a few of them, side by side. The edge of a house seen aslant is not thin.
func _is_thin_at(
	space: PhysicsDirectSpaceState3D, hold: Vector3, back: Vector3, reach: float
) -> bool:
	var side := back.cross(Vector3.UP).normalized()
	if side == Vector3.ZERO:
		return false
	_ray.collision_mask = _now_mask
	_ray.exclude = exclude
	_ray.hit_back_faces = true
	_ray.hit_from_inside = true
	var stopped := 1
	for toward: float in [1.0, -1.0]:
		var ended := false
		for i in range(1, FAN_SIDE + 1):
			var beside := side * toward * FAN_STEP * i
			_ray.from = hold + beside + back * maxf(reach - FAN_DEPTH, 0.0)
			_ray.to = hold + beside + back * (reach + FAN_DEPTH)
			if space.intersect_ray(_ray).is_empty():
				ended = true
				break
			stopped += 1
			if stopped > THIN_RAYS:
				return false
		if not ended:
			return false
	return true


## True when all that stops a lens at `at` are poles and rails. A rack is as wide as a wall for the
## row of rays, and still she is seen through it.
func _is_rod_at(space: PhysicsDirectSpaceState3D, at: Vector3) -> bool:
	_sweep.collision_mask = _now_mask
	_sweep.exclude = exclude
	_sweep.transform.origin = at
	_sweep.motion = Vector3.ZERO
	var touched := space.intersect_shape(_sweep, 4)
	for hit in touched:
		var body := hit["collider"] as CollisionObject3D
		if body == null:
			return false
		var of := body.shape_find_owner(hit["shape"])
		var box := body.shape_owner_get_shape(of, 0) as BoxShape3D
		if box == null:
			return false
		var size := box.size
		if maxf(minf(size.x, size.y), minf(maxf(size.x, size.y), size.z)) > ROD:
			return false
	return not touched.is_empty()


## Where the lens has room again behind an obstacle, or NAN.
func _room_behind(
	space: PhysicsDirectSpaceState3D, hold: Vector3, back: Vector3, reached: float, wanted: float
) -> float:
	for more in BEYOND:
		var start := reached + more
		if start > wanted:
			return NAN
		_sweep.transform.origin = hold + back * start
		_sweep.motion = Vector3.ZERO
		if space.intersect_shape(_sweep, 1).is_empty():
			return start
	return NAN
