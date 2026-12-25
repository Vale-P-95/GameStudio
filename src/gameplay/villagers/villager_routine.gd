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
##   "touch"    [x, height over the floor, z] the point the hands work at: they reach it whatever
##              the size of the figure
##   "take"     id of the VillageItem to pick up here; the step lasts as long as the gesture
##   "leave"    where to put down what is carried: [x, height, z, yaw], "back" for where it was in
##              the morning, or "away" for out of sight
##   "by"       point of the village's "ways" next to this place: the walk goes along the ways
##              and "via" is not needed
##   "lines"    what the person may say while there, in place of their own "lines"
## Points are [x, z] on the ground of the land, or [x, z, y] on a deck, a stair or a floor.
## In place of "steps" a person can have "day": [{"from": hour, "steps": [...]}, ...], the parts
## of their day in order.
## A person can have "y" (height of a floor that is not the terrain), "home" (door, [x, z]),
## "home_via" (points on the way there; a step can have its own), "start" (index of the first
## step), "home_by" (point of the ways next to the door), "lines" (short things they say),
## "walk" and "idle" (clips in place of the ones of the figure, for those who leave their
## tool at home), "tint" (colour over their clothes), "floor" ("solid" for who walks on decks
## and stairs and not only on the terrain). "why" is for who reads the file.
class_name VillagerRoutine
extends Node3D

enum Phase { WALK, TURN, SIT_DOWN, STAY, STAND_UP }

## Radius and height of the body that Wren bumps into (m).
const BODY := Vector2(0.28, 1.4)
## Closer than this to a point of the walk, the next one is taken (m).
const REACHED := 0.12
## A villager walking stops when Wren stands this close in front (m).
const POLITE := 1.0
## How they gain and lose speed, in walking speeds per second.
const GAIN := 2.4
const BRAKE := 1.7
## Off by more than this from the way (rad) they turn on the spot before setting out.
const TURN_FIRST := 0.6
## Two people who meet each keep to their right: from how far (m) and by how much (rad).
const MEET := 2.4
const KEEP_RIGHT := 0.55
## Seconds between two small movements of somebody at rest.
const RESTLESS: Array[float] = [5.0, 12.0]
## Small movements for each clip of rest.
const BREAKS := {
	&"Idle": [&"Wipe_Brow", &"Look_Around", &"Stretch_Back", &"Rub_Hands", &"Shift_Weight"],
	&"Idle_Staff": [&"Staff_Shift", &"Staff_Look"],
	&"Idle_FoldArms": [&"Look_Around", &"Shift_Weight"],
}
## Clips that pick up and put down, for each way to hold: from the ground and from a table.
const LIFTS := {
	"belly": {"take": [&"Lift_Low", &"Lift_Table"], "leave": [&"Set_Low", &"Set_Table"]},
	"shoulder":
	{"take": [&"Shoulder_Lift", &"Shoulder_Lift"], "leave": [&"Shoulder_Set", &"Shoulder_Set"]},
	"side": {"take": [&"Bucket_Lift", &"Bucket_Lift"], "leave": [&"Bucket_Set", &"Bucket_Set"]},
	"hand": {"take": [&"PickUp_Table", &"PickUp_Table"], "leave": [&"Interact", &"Interact"]},
}
## Hands higher than this over the floor pick from a table (m).
const TABLE := 0.55
## On decks and stairs: how far over and under the feet the floor is looked for (m), and how
## fast the body rises and sinks to it.
const FLOOR_UP := 0.6
const FLOOR_DOWN := 1.2
const FLOOR_EASE := 10.0
const LAYER_WORLD := 1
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
## The roads of the village; null when every walk is written by hand.
var ways: VillageWays
## The things of the village, by id.
var items: Dictionary[String, VillageItem] = {}
## The others who are awake, to give way to.
var neighbours: Array[VillagerRoutine] = []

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
var _part := 0
var _next_part := 0
var _by := ""
var _spin := 0.0
var _restless := 6.0
var _handled := false
var _floor := NAN


## `data` is one entry of "people"; the villager starts at the first step, or at "start".
static func create(data: Dictionary, ground: Callable) -> VillagerRoutine:
	var routine := VillagerRoutine.new()
	routine.person = data
	routine.height_at = ground
	routine.name = String(data["id"]).to_pascal_case()
	return routine


## All the steps of a person, whatever the hour.
static func all_steps(data: Dictionary) -> Array:
	if data.has("steps"):
		return data["steps"]
	var every := []
	for part: Dictionary in data["day"]:
		every.append_array(part["steps"])
	return every


func _ready() -> void:
	_rng.seed = hash(person["id"])
	villager = Villager.create(StringName(person["figure"]))
	villager.tint = Color(String(person.get("tint", "#FFFFFF")))
	add_child(villager)
	villager.add_child(_body())
	villager.animator.animation_finished.connect(_on_clip_finished)
	step = int(person.get("start", 0)) % steps().size()
	_place()
	# Two people with the same gesture do not move as one.
	villager.animator.advance(_rng.randf_range(0.0, 2.0))


func steps() -> Array:
	return person["day"][_part]["steps"] if person.has("day") else person["steps"]


func current() -> Dictionary:
	return steps()[step]


## What this person says in passing here and now.
func lines() -> Array:
	return current().get("lines", person.get("lines", []))


## Tells the hour: a new part of the day begins when the current step is over.
func follow_hour(hour: float, at_once := false) -> void:
	if not person.has("day"):
		return
	var parts: Array = person["day"]
	_next_part = parts.size() - 1
	for i in parts.size():
		if hour >= float(parts[i]["from"]):
			_next_part = i
	if _next_part == _part or not (at_once or at_home):
		return
	_part = _next_part
	step = 0
	if not at_home:
		_place()


## Moves on by `delta` seconds. `wren` may be null.
func advance(delta: float, wren: Node3D) -> void:
	if at_home:
		return
	_look(wren)
	# Whoever has something in hand puts it down first.
	if _called and phase in [Phase.TURN, Phase.STAY] and carried() == null:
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


## What is in the villager's hands.
func carried() -> VillageItem:
	return villager.hands.item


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
	_part = _next_part
	step = 0
	_by = person.get("home_by", "")
	if _uses_ways(current()):
		_go_to_step()
		return
	var way := _way_home(0).duplicate()
	way.reverse()
	_go_to_step(way)


func _way_home(from: int) -> Array:
	var here: Dictionary = steps()[from]
	if not here.has("home_via") and ways != null and _by != "" and person.has("home_by"):
		return _road(_by, person["home_by"])
	return here.get("home_via", person.get("home_via", []))


## Points between two places along the ways, as written in the JSON.
func _road(from: String, to: String) -> Array:
	return ways.between(from, to).map(func(at: Vector2) -> Array: return [at.x, at.y])


func _uses_ways(data: Dictionary) -> bool:
	return ways != null and _by != "" and data.has("by") and not data.has("via")


func _enter() -> void:
	at_home = true
	_going_home = false
	_seated = false
	villager.reach_down(0.0)
	_floor = _written_height(person["home"])
	if carried() != null:
		carried().back_to_start()
		villager.hands.item = null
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
	_handle()
	_stir(delta)
	_left -= delta
	if _left > 0.0:
		return
	villager.hands.free_hands()
	if _next_part != _part and carried() == null:
		_part = _next_part
		step = 0
	else:
		step = _next_step()
	_go_to_step()


## The step after this one, past those whose thing is not there to take or to leave.
func _next_step() -> int:
	var next := step
	var in_hand := carried() != null
	for i in steps().size():
		next = (next + 1) % steps().size()
		var data: Dictionary = steps()[next]
		var free := data.has("take") and items[data["take"]].is_free()
		if data.has("take") and (in_hand or not free):
			continue
		if data.has("leave") and not in_hand:
			continue
		break
	return next


## At the right moment of the gesture the thing passes to the hands, or from them.
func _handle() -> void:
	if _handled or not (current().has("take") or current().has("leave")):
		return
	var animator := villager.animator
	var length := animator.current_animation_length
	var at := float(Villager.work_of(StringName(animator.current_animation)).get("at", 0.5))
	if animator.current_animation_position < at * length:
		return
	_handled = true
	villager.hands.free_hands()
	if current().has("take"):
		var item := items[current()["take"]]
		if item.is_free():
			item.taken_by(villager)
			villager.hands.item = item
		return
	var item := carried()
	villager.hands.item = null
	if item == null:
		return
	if current()["leave"] is String and current()["leave"] == "away":
		item.put_away()
	else:
		item.put_down(global_transform * _leave_place(item))


## Where the thing in hand goes down, in the space of the village.
func _leave_place(item: VillageItem) -> Transform3D:
	if current()["leave"] is String:
		return item.start()
	var spot: Array = current()["leave"]
	var turned := deg_to_rad(float(spot[3])) if spot.size() > 3 else 0.0
	var at := Vector3(float(spot[0]), villager.position.y + float(spot[1]), float(spot[2]))
	return Transform3D(Basis(Vector3.UP, turned).scaled(item.scale), at)


## Somebody at rest does not stand like a post: now and then they stretch, look round, shift.
func _stir(delta: float) -> void:
	if _pause > 0.0 or carried() != null:
		return
	var rest := StringName(villager.animator.current_animation)
	if rest != _clip() or not BREAKS.has(rest):
		return
	_restless -= delta
	if _restless > 0.0:
		return
	_restless = _rng.randf_range(RESTLESS[0], RESTLESS[1])
	var some: Array = BREAKS[rest]
	villager.play(some[_rng.randi() % some.size()])


## `via` in place of the points of the step, for those who come from home.
func _go_to_step(via: Array = current().get("via", [])) -> void:
	var next := current()
	if _uses_ways(next):
		via = _road(_by, next["by"]) if next["by"] != _by else [_road(_by, _by)[0]]
	_by = next.get("by", _by)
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
	_skip_passed()
	_walk_off()


## No step back to a point of the road that is already behind.
func _skip_passed() -> void:
	var here := _flat(villager.position)
	while _way.size() > 1:
		var along := _way[1] - _way[0]
		if along.dot(here - _way[0]) <= 0.0 or here.distance_to(_way[0]) > 0.6:
			return
		_way.pop_front()


func _walk_off() -> void:
	_pace = 0.0
	_pause = 0.0
	_spin = 0.0
	phase = Phase.WALK


## The clip to walk with: what is carried decides it.
func _walk_clip() -> StringName:
	if carried() != null:
		return VillageItem.CLIPS[carried().hold()]["walk"]
	return _own("walk", villager.walk_clip())


func _walk(delta: float, wren: Node3D) -> void:
	var here := _flat(villager.position)
	var toward := _way[0] - here
	if toward.length() < REACHED:
		_way.pop_front()
		if _way.is_empty():
			_arrive()
			return
		toward = _way[0] - here
	var heading := atan2(toward.x, toward.y) - _give_way()
	_turn(heading, delta)
	var off := absf(angle_difference(villager.rotation.y, heading))
	var speed := villager.walk_speed()
	var target := 0.0
	if off < TURN_FIRST and not _in_the_way(wren):
		# In time to stop at the end of the way, and slower round a sharp corner.
		target = minf(speed, sqrt(2.0 * BRAKE * speed * maxf(_way_left(here) - REACHED, 0.004)))
		target *= lerpf(1.0, 0.55, off / TURN_FIRST)
	_pace = move_toward(_pace, target, delta * speed * (GAIN if target > _pace else BRAKE * 1.2))
	_show_walk(_pace / speed)
	var way := Vector2(sin(villager.rotation.y), cos(villager.rotation.y))
	# The last bit goes straight to the point, or they would circle around it.
	if toward.length() < 0.5:
		way = toward.normalized()
	var next := here + way * minf(_pace * delta, toward.length())
	villager.position = _follow_floor(next, delta)


## Metres still to walk.
func _way_left(here: Vector2) -> float:
	var total := here.distance_to(_way[0])
	for i in range(1, _way.size()):
		total += _way[i - 1].distance_to(_way[i])
	return total


## The walk at the pace of the body; who waits or turns on the spot stands, and does not freeze
## with a foot in the air.
func _show_walk(share: float) -> void:
	var clip := _walk_clip() if share > 0.08 else _idle()
	if villager.animator.current_animation != String(clip):
		villager.play(clip)
	villager.animator.speed_scale = maxf(share, 0.45) if share > 0.08 else 1.0
	villager.feet.in_gait = share > 0.3


## How much to bear to the right for somebody who comes the other way or stands there (rad).
func _give_way() -> float:
	var most := 0.0
	for other in neighbours:
		if other == self or other.at_home:
			continue
		var gap := villager.to_local(other.villager.global_position)
		var far := Vector2(gap.x, gap.z).length()
		if gap.z > 0.0 and far < MEET and absf(gap.x) < 0.75:
			most = maxf(most, 1.0 - far / MEET)
	return KEEP_RIGHT * minf(most * 2.0, 1.0)


func _arrive() -> void:
	villager.animator.speed_scale = 1.0
	villager.feet.in_gait = false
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
	# Gathers speed, and slows down at the end of the turn.
	var most := turn_speed * clampf(absf(gap) / 0.5, 0.15, 1.0)
	_spin = minf(move_toward(_spin, most, turn_speed * 5.0 * delta), most)
	villager.rotation.y += clampf(gap, -_spin * delta, _spin * delta)
	return absf(gap) < 0.03


func _start_gesture() -> void:
	if current().has("sit") and not _seated:
		phase = Phase.SIT_DOWN
		_begin_change(SIT_DOWN)
		return
	phase = Phase.STAY
	_left = _seconds(current().get("seconds", 8.0))
	_pause = 0.0
	_handled = false
	var clip := _clip()
	villager.play(clip)
	if current().has("take") or current().has("leave"):
		_left = villager.animator.get_animation(clip).length
	var work: Variant = _work_point()
	if work != null:
		var spot := villager.position + villager.basis * villager.work_spot(clip)
		var by := villager.basis.inverse() * ((work as Vector3) - spot)
		villager.hands.shift(by, Villager.work_sides(clip))


## Where the hands have to be, in the space of the village; null when the clip decides.
func _work_point() -> Variant:
	var data := current()
	if data.has("take"):
		var item := items[data["take"]]
		return global_transform.affine_inverse() * item.global_position + Vector3.UP * item.grip().y
	if data.has("leave"):
		if carried() == null or (data["leave"] is String and data["leave"] == "away"):
			return null
		return _leave_place(carried()).origin + Vector3.UP * carried().grip().y
	if not data.has("touch"):
		return null
	var at: Array = data["touch"]
	return Vector3(float(at[0]), villager.position.y + float(at[1]), float(at[2]))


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
		_floor = _written_height(current()["at"])
		villager.position = _on_ground(_point(current()["at"]))
	_by = current().get("by", _by)
	villager.rotation.y = _facing()
	if current().has("sit"):
		_sit()
	_start_gesture()


func _clip() -> StringName:
	var clip := StringName(current().get("clip", ""))
	if clip == &"" and (current().has("take") or current().has("leave")):
		return _lift_clip()
	return clip if clip != &"" else _idle()


func _lift_clip() -> StringName:
	var takes := current().has("take")
	var item := items[current()["take"]] if takes else carried()
	if item == null:
		return _idle()
	var point: Variant = _work_point()
	var high := point != null and (point as Vector3).y - villager.position.y > TABLE
	return LIFTS[item.hold()]["take" if takes else "leave"][int(high)]


func _idle() -> StringName:
	if carried() != null:
		return VillageItem.CLIPS[carried().hold()]["idle"]
	return _own("idle", villager.idle_clip())


func _own(key: String, usual: StringName) -> StringName:
	return StringName(person.get(key, usual))


## A gesture that does not repeat by itself is done again after a breath.
func _on_clip_finished(_clip_name: StringName) -> void:
	if phase != Phase.STAY:
		return
	if current().has("take") or current().has("leave"):
		_left = 0.0
		return
	if _clip() == _idle():
		villager.play(_idle())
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
		var work: Variant = _work_point()
		if work == null:
			return villager.rotation.y
		var there := _flat(work as Vector3) - _flat(villager.position)
		return atan2(there.x, there.y)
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
	if person.has("y"):
		return Vector3(at.x, float(person["y"]), at.y)
	if person.get("floor", "") == "solid":
		return Vector3(at.x, _solid_height(at), at.y)
	return Vector3(at.x, ground_height(height_at, at), at.y)


## The height a point is written with, or NAN.
static func _written_height(point: Array) -> float:
	return float(point[2]) if point.size() > 2 else NAN


## Decks and stairs: what is under the feet, looked for around the height they are at now.
func _solid_height(at: Vector2) -> float:
	var near := _floor if not is_nan(_floor) else ground_height(height_at, at)
	if not is_inside_tree():
		return near
	var top := global_transform * Vector3(at.x, near + FLOOR_UP, at.y)
	var query := PhysicsRayQueryParameters3D.create(
		top, top + Vector3.DOWN * (FLOOR_UP + FLOOR_DOWN), LAYER_WORLD
	)
	query.exclude = [(villager.get_node("Body") as AnimatableBody3D).get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		# Away from Wren the terrain has no body to hit, while decks and stairs always do.
		_floor = NAN
		return ground_height(height_at, at)
	_floor = (global_transform.affine_inverse() * (hit["position"] as Vector3)).y
	return _floor


## On a stair the body rises smoothly; the feet find each step by themselves.
func _follow_floor(at: Vector2, delta: float) -> Vector3:
	var goal := _on_ground(at)
	if person.get("floor", "") == "solid":
		goal.y = lerpf(villager.position.y, goal.y, 1.0 - exp(-FLOOR_EASE * delta))
	return goal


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
