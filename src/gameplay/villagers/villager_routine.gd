## What a villager does all day: a list of steps, each with a place, a gesture and a length,
## walked through in a loop. Between two places the villager turns, walks at the pace at which
## the feet do not slide, and turns again; near Wren the head follows them.
##
## A step of the JSON:
##   "clip"     gesture of the shared library; empty for the figure at rest
##   "at"       [x, z]; missing, the villager stays where they are
##   "via"      [[x, z], ...] points to walk through before `at`
##   "face"     [x, z] point to look at while there
##   "seconds"  a number, or [least, most]
##   "rest"     seconds at rest between two plays of a gesture that does not repeat by itself
##   "sit"      height of the seat over the ground (m): `at` is the middle of the seat
##   "glance"   false when the gesture keeps the eyes on the work
## A person can have "y" (height of a floor that is not the terrain), "home" (door, [x, z]),
## "home_via" (points on the way there; a step can have its own), "start" (index of the first
## step), "walk" and "idle" (clips in place of the ones of the figure, for those who leave their
## tool at home).
class_name VillagerRoutine
extends Node3D

enum Phase { WALK, TURN, SIT_DOWN, STAY, STAND_UP }

## Radius and height of the body that Wren bumps into (m).
const BODY := Vector2(0.28, 1.4)
## Closer than this to a point of the walk, the next one is taken (m).
const REACHED := 0.12
## A villager walking stops when Wren stands this close in front (m).
const POLITE := 1.0
const SIT_DOWN := &"Sitting_Enter"
const STAND_UP := &"Sitting_Exit"

var villager: Villager
var person: Dictionary = {}
## Callable(x, z) -> float: height of the ground.
var height_at: Callable
var turn_speed := 3.0
var glance_distance := 4.5
var step := 0
var phase := Phase.STAY
var at_home := false

var _rng := RandomNumberGenerator.new()
var _way: Array[Vector2] = []
var _left := 0.0
var _pause := 0.0
var _pace := 0.0
var _looking := false
var _called := false
var _going_home := false
var _seated := false
var _change := 0.0
var _low := 0.0
var _high := 0.0


## `data` is one entry of "people"; the villager starts at the first step, or at "start".
static func create(data: Dictionary, ground: Callable) -> VillagerRoutine:
	var routine := VillagerRoutine.new()
	routine.person = data
	routine.height_at = ground
	routine.name = String(data["id"]).to_pascal_case()
	return routine


func _ready() -> void:
	_rng.seed = hash(person["id"])
	villager = Villager.create(StringName(person["figure"]))
	add_child(villager)
	villager.add_child(_body())
	villager.animator.animation_finished.connect(_on_clip_finished)
	step = int(person.get("start", 0)) % steps().size()
	_place()
	# Two people with the same gesture do not move as one.
	villager.animator.advance(_rng.randf_range(0.0, 2.0))


func steps() -> Array:
	return person["steps"]


func current() -> Dictionary:
	return steps()[step]


## Moves on by `delta` seconds. `wren` may be null.
func advance(delta: float, wren: Node3D) -> void:
	if at_home:
		return
	_look(wren)
	if _called and phase in [Phase.TURN, Phase.STAY]:
		_called = false
		_going_home = true
		_leave(_way_home(step), _point(person["home"]))
	match phase:
		Phase.WALK:
			_walk(delta, wren)
		Phase.TURN:
			if _turn(_facing(), delta):
				_start_gesture()
		Phase.SIT_DOWN, Phase.STAND_UP:
			_change_height(delta)
		Phase.STAY:
			_stay(delta)


## Puts the villager at step `index` at once, as if they had been there all along.
func stand_at_step(index: int) -> void:
	step = index % steps().size()
	_place()


## Sends the villager home for the night, through `home` ([x, z] of the door); without a home
## they stay out. `seen` false: nobody watches, so they are gone at once.
func go_home(seen: bool) -> void:
	if at_home or _going_home or not person.has("home"):
		return
	# Whoever is walking gets to their place first: the way home is known only from there.
	_called = seen
	if not seen:
		_enter()


## Morning: the villager comes out of the door and takes up the first step, by the same way
## they go home from there.
func come_out() -> void:
	_called = false
	if not at_home and not _going_home:
		return
	at_home = false
	_going_home = false
	show()
	_body_on(true)
	step = 0
	var way := _way_home(0).duplicate()
	way.reverse()
	_go_to_step(way)


func _way_home(from: int) -> Array:
	return steps()[from].get("home_via", person.get("home_via", []))


func _enter() -> void:
	at_home = true
	_going_home = false
	_seated = false
	villager.reach_down(0.0)
	var door := _point(person["home"])
	villager.position = _on_ground(door)
	villager.play(_idle())
	_body_on(false)
	hide()


func _stay(delta: float) -> void:
	if _pause > 0.0:
		_pause -= delta
		if _pause <= 0.0:
			villager.play(_clip())
	_left -= delta
	if _left <= 0.0:
		step = (step + 1) % steps().size()
		_go_to_step()


## `via` in place of the points of the step, for those who come from home.
func _go_to_step(via: Array = current().get("via", [])) -> void:
	var next := current()
	if not next.has("at"):
		phase = Phase.STAY if _seated else Phase.TURN
		if _seated:
			_start_gesture()
		return
	var goal := _point(next["at"])
	if next.has("sit"):
		goal = _flat(_seat_spot(next))
	if goal.distance_to(_flat(villager.position)) < REACHED * 2.0:
		phase = Phase.TURN
		return
	_leave(via, goal)


## Sets out, after standing up if they were seated.
func _leave(via: Array, goal: Vector2) -> void:
	if not _seated:
		_set_out(via, goal)
		return
	_way.assign(via.map(_point))
	_way.append(goal)
	phase = Phase.STAND_UP
	_begin_change(STAND_UP)


func _set_out(via: Array, goal: Vector2) -> void:
	_way.clear()
	for point: Array in via:
		_way.append(_point(point))
	_way.append(goal)
	_walk_off()


func _walk_off() -> void:
	_pace = 0.0
	_pause = 0.0
	phase = Phase.WALK
	villager.play(_own("walk", villager.walk_clip()))


func _walk(delta: float, wren: Node3D) -> void:
	var here := _flat(villager.position)
	var toward := _way[0] - here
	if toward.length() < REACHED:
		_way.pop_front()
		if _way.is_empty():
			_arrive()
			return
		toward = _way[0] - here
	var heading := atan2(toward.x, toward.y)
	_turn(heading, delta)
	var off := absf(angle_difference(villager.rotation.y, heading))
	var target := villager.walk_speed() if off < 0.6 and not _in_the_way(wren) else 0.0
	_pace = move_toward(_pace, target, delta * villager.walk_speed() * 3.0)
	villager.animator.speed_scale = maxf(_pace / villager.walk_speed(), 0.05)
	var way := Vector2(sin(villager.rotation.y), cos(villager.rotation.y))
	# The last bit goes straight to the point, or they would circle around it.
	if toward.length() < 0.5:
		way = toward.normalized()
	villager.position = _on_ground(here + way * minf(_pace * delta, toward.length()))


func _arrive() -> void:
	villager.animator.speed_scale = 1.0
	if _going_home:
		_enter()
		return
	villager.play(_idle())
	phase = Phase.TURN


func _in_the_way(wren: Node3D) -> bool:
	if wren == null:
		return false
	var gap := villager.to_local(wren.global_position)
	return gap.z > 0.0 and Vector2(gap.x, gap.z).length() < POLITE


## Turns toward `heading`; true once there.
func _turn(heading: float, delta: float) -> bool:
	var gap := angle_difference(villager.rotation.y, heading)
	# Slows down at the end of the turn.
	var most := turn_speed * delta * clampf(absf(gap) / 0.5, 0.15, 1.0)
	villager.rotation.y += clampf(gap, -most, most)
	return absf(gap) < 0.03


func _start_gesture() -> void:
	if current().has("sit") and not _seated:
		phase = Phase.SIT_DOWN
		_begin_change(SIT_DOWN)
		return
	phase = Phase.STAY
	_left = _seconds(current().get("seconds", 8.0))
	_pause = 0.0
	villager.play(_clip())


## Starts to sit down or to stand up: the clip moves the body, this the height of the seat.
func _begin_change(clip: StringName) -> void:
	_change = 0.0
	_low = _on_ground(_flat(villager.position)).y
	_high = _seat_spot(current()).y if clip == SIT_DOWN else villager.position.y
	villager.play(clip)


func _change_height(delta: float) -> void:
	_change += delta / villager.animator.get_animation(villager.animator.assigned_animation).length
	var raised := smoothstep(0.0, 1.0, minf(_change, 1.0))
	if phase == Phase.STAND_UP:
		raised = 1.0 - raised
	villager.position.y = lerpf(_low, _high, raised)
	villager.reach_down(maxf(villager.position.y - _low, 0.0))
	if _change < 1.0:
		return
	_seated = phase == Phase.SIT_DOWN
	if _seated:
		_start_gesture()
	else:
		_walk_off()


## Seated at once, with no change of pose.
func _sit() -> void:
	var seat := _seat(current())
	var way := _toward_face(current())
	var place := global_transform * seat
	var facing := global_basis * Vector3(way.x, 0.0, way.y)
	villager.sit(place, facing, _clip(), (global_transform * _on_ground(_flat(seat))).y)
	_seated = true


func _seat(data: Dictionary) -> Vector3:
	return _on_ground(_point(data["at"])) + Vector3.UP * float(data["sit"])


func _seat_spot(data: Dictionary) -> Vector3:
	var way := _toward_face(data)
	return villager.seat_spot(_seat(data), Vector3(way.x, 0.0, way.y))


## Straight to the current step, with no walk: at the start and out of sight.
func _place() -> void:
	if current().has("at"):
		villager.position = _on_ground(_point(current()["at"]))
	villager.rotation.y = _facing()
	if current().has("sit"):
		_sit()
	_start_gesture()


func _clip() -> StringName:
	var clip := StringName(current().get("clip", ""))
	return clip if clip != &"" else _idle()


func _idle() -> StringName:
	return _own("idle", villager.idle_clip())


func _own(key: String, usual: StringName) -> StringName:
	return StringName(person.get(key, usual))


## A gesture that does not repeat by itself is done again after a breath.
func _on_clip_finished(_clip_name: StringName) -> void:
	if phase != Phase.STAY:
		return
	_pause = _seconds(current().get("rest", [1.0, 2.5]))
	villager.play(_idle())


func _look(wren: Node3D) -> void:
	var close := (
		wren != null
		and bool(current().get("glance", true))
		and villager.global_position.distance_to(wren.global_position) < glance_distance
		and villager.to_local(wren.global_position).z > 0.0
	)
	if close != _looking:
		_looking = close
		villager.glance(_eyes_of(wren) if close else null)


## The point to look at: Wren's face, not their feet.
static func _eyes_of(wren: Node3D) -> Node3D:
	var eyes := wren.get_node_or_null("GlancePoint") as Node3D
	if eyes == null:
		eyes = Node3D.new()
		eyes.name = "GlancePoint"
		eyes.position.y = 1.5
		wren.add_child(eyes)
	return eyes


func _facing() -> float:
	if not current().has("face"):
		return villager.rotation.y
	if current().has("sit"):
		var way := _toward_face(current())
		return atan2(way.x, way.y)
	var toward := _point(current()["face"]) - _flat(villager.position)
	return atan2(toward.x, toward.y)


func _toward_face(data: Dictionary) -> Vector2:
	return (_point(data["face"]) - _point(data["at"])).normalized()


func _seconds(value: Variant) -> float:
	if value is Array:
		return _rng.randf_range(float(value[0]), float(value[1]))
	return float(value)


func _on_ground(at: Vector2) -> Vector3:
	var floor_y: float = person["y"] if person.has("y") else ground_height(height_at, at)
	return Vector3(at.x, floor_y, at.y)


## Height of the ground between the points of the terrain, on the same triangles one sees and
## walks on: read directly, the terrain gives one height per metre and slopes become steps.
static func ground_height(heights: Callable, at: Vector2) -> float:
	var cell := at.floor()
	var in_cell := at - cell
	var near: float = heights.call(cell.x, cell.y)
	var far: float = heights.call(cell.x + 1.0, cell.y + 1.0)
	if in_cell.x > in_cell.y:
		var east: float = heights.call(cell.x + 1.0, cell.y)
		return near + (east - near) * in_cell.x + (far - east) * in_cell.y
	var south: float = heights.call(cell.x, cell.y + 1.0)
	return near + (south - near) * in_cell.y + (far - south) * in_cell.x


func _body_on(on: bool) -> void:
	var shape := villager.get_node("Body/Shape") as CollisionShape3D
	shape.set_deferred(&"disabled", not on)


static func _point(value: Array) -> Vector2:
	return Vector2(float(value[0]), float(value[1]))


static func _flat(at: Vector3) -> Vector2:
	return Vector2(at.x, at.z)


static func _body() -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.name = "Body"
	body.sync_to_physics = false
	var capsule := CapsuleShape3D.new()
	capsule.radius = BODY.x
	capsule.height = BODY.y
	var shape := CollisionShape3D.new()
	shape.name = "Shape"
	shape.shape = capsule
	shape.position.y = BODY.y * 0.5
	body.add_child(shape)
	return body
