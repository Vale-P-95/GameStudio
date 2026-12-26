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
##   "take"     id of the VillageItem to pick up here; the step lasts as long as the gesture, and
##              is passed over when the thing is not here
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

enum Phase { WALK, TURN, SIT_DOWN, STAY, STAND_UP, GO_IN }

## Radius and height of the body that Wren bumps into (m).
const BODY := Vector2(0.28, 1.4)
## Closer than this to a point of the walk, the next one is taken (m).
const REACHED := 0.12
## Seconds to fade away at the door of the house, and to come back in the morning.
const DOOR_TIME := 0.7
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
	"hand": {"take": [&"Staff_Take", &"Staff_Take"], "leave": [&"Staff_Set", &"Staff_Set"]},
}
## The thing in hand comes to its place in the last of this time before it is let go (s).
const SET_EASE := 0.45
## So near a corner of the way one already turns to the next (m).
const CORNER := 0.25
## Hands higher than this over the floor pick from a table (m).
const TABLE := 0.55
## Farther than this from the place of a step, its thing cannot be picked up (m).
const AT_HAND := 1.3
## On decks and stairs: how far over and under the feet the floor is looked for (m), and how
## fast the body rises and sinks to it. The highest stair, and lower than any seat.
const FLOOR_UP := 0.32
const FLOOR_DOWN := 1.2
## Widest crack between two floors that one walks over without falling in (m).
const CRACK := 0.35
## The floor in front of a seat, from its middle (m).
const BEFORE_SEAT := 0.45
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
var _firm := Vector2.INF
## How much of them shows: less than 1 only at the door.
var _shown := 1.0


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
		_empty_hands()
		_place()


## Moves on by `delta` seconds. `wren` may be null.
func advance(delta: float, wren: Node3D) -> void:
	if at_home:
		return
	if phase == Phase.GO_IN:
		_show_share(_shown - delta / DOOR_TIME)
		if _shown <= 0.0:
			_enter()
		return
	if _shown < 1.0:
		_show_share(_shown + delta / DOOR_TIME)
	_look(wren)
	# Whoever has something in hand puts it down first.
	var setting := phase == Phase.STAY and current().has("leave") and _left > 0.0
	if _called and not setting and phase in [Phase.TURN, Phase.STAY] and carried() == null:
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
	if at_home or (_going_home and seen) or not person.has("home"):
		return
	# Whoever is walking gets to their place first: the way home is known only from there.
	_called = seen
	if not seen:
		_enter()


## Morning: the villager comes out of the door and takes up the first step, by the same way
## they go home from there. `seen` false: nobody watches, so they are already at work.
func come_out(seen := true) -> void:
	_called = false
	if not at_home and not _going_home:
		return
	if at_home and seen:
		_show_share(0.0)
	at_home = false
	_going_home = false
	show()
	_body_on(true)
	_part = _next_part
	step = 0
	_by = person.get("home_by", "")
	if not seen:
		_place()
		return
	if _uses_ways(current()):
		_go_to_step()
		return
	var way := _way_home(0).duplicate()
	way.reverse()
	_go_to_step(way)


## Where the first step of the part of the day that is about to begin is done.
func first_place() -> Vector3:
	var start: Dictionary = (person["day"][_next_part]["steps"] if person.has("day") else steps())[0]
	if not start.has("at"):
		return villager.position
	return Vector3(float(start["at"][0]), villager.position.y, float(start["at"][1]))


func _show_share(share: float) -> void:
	share = clampf(share, 0.0, 1.0)
	if share == _shown:
		return
	_shown = share
	var gone := 1.0 - smoothstep(0.0, 1.0, _shown)
	for part: GeometryInstance3D in villager.find_children("*", "GeometryInstance3D", true, false):
		part.transparency = gone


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
	_at_ease()
	_floor = _height_of(person["home"], person.get("home_by", ""))
	_empty_hands()
	var door := _point(person["home"])
	villager.position = _on_ground(door)
	villager.play(_idle())
	_body_on(false)
	hide()


## Puts what is carried back where it was in the morning.
func _empty_hands() -> void:
	if carried() == null:
		return
	carried().back_to_start()
	villager.hands.item = null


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
		if data.has("take") and (in_hand or not _is_at_hand(data)):
			continue
		if data.has("leave") and not in_hand:
			continue
		break
	return next


## True when the thing of a step is free, and near enough to its place to be picked up.
func _is_at_hand(data: Dictionary) -> bool:
	var item := items[data["take"]]
	var from := _point(data["at"]) if data.has("at") else _flat(villager.position)
	var there := global_transform.affine_inverse() * item.global_position
	return item.is_free() and from.distance_to(_flat(there)) < AT_HAND


## At the right moment of the gesture the thing passes to the hands, or from them.
func _handle() -> void:
	if not (current().has("take") or current().has("leave")):
		return
	var animator := villager.animator
	var clip := StringName(animator.current_animation)
	var length := animator.current_animation_length
	villager.hands.follow_heave(clip, animator.current_animation_position / maxf(length, 0.01))
	if _handled:
		return
	var at := float(Villager.work_of(clip).get("at", 0.5)) * length
	var before := at - animator.current_animation_position
	if before > 0.0:
		if current().has("leave") and carried() != null and not _goes_away():
			villager.hands.goal = global_transform * _leave_place(carried())
			villager.hands.nearness = 1.0 - smoothstep(0.0, SET_EASE, before)
		return
	_handled = true
	villager.hands.free_hands()
	if current().has("take"):
		var item := items[current()["take"]]
		if _is_at_hand(current()):
			item.taken_by(villager)
			villager.hands.item = item
		return
	var item := carried()
	villager.hands.item = null
	if item == null:
		return
	if _goes_away():
		item.put_away()
	else:
		item.put_down(global_transform * _leave_place(item))


## True when what is left is carried out of sight.
func _goes_away() -> bool:
	return current()["leave"] is String and current()["leave"] == "away"


## Where the thing in hand goes down, in the space of the village.
func _leave_place(item: VillageItem) -> Transform3D:
	return item.across(_place_of(item), villager.basis.x)


func _place_of(item: VillageItem) -> Transform3D:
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
	villager.hands.free_hands()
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
	if toward.length() < (REACHED if _way.size() == 1 else CORNER):
		_find_floor(_way.pop_front())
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
	if _way.size() == 1:
		var near := 1.0 - smoothstep(0.15, 0.7, toward.length())
		way = way.lerp(toward.normalized(), near).normalized()
	var next := here + way * minf(_pace * delta, toward.length())
	villager.position = _follow_floor(next, delta)


## Under a deck, or over it, for having missed its edge: the points of the ways know their floor.
func _find_floor(point: Vector2) -> void:
	var known := ways.height_of(point) if ways != null else NAN
	if not is_nan(known) and not is_nan(_floor) and absf(known - _floor) > FLOOR_UP * 0.6:
		_floor = known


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
	villager.play(_idle())
	phase = Phase.GO_IN if _going_home else Phase.TURN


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
	villager.hands.free_hands()
	if current().has("take") and not _is_at_hand(current()):
		# Somebody else was quicker.
		var next := _next_step()
		if next != step:
			step = next
			_go_to_step()
			return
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
		if carried() == null or _goes_away():
			return null
		return _leave_place(carried()).origin + Vector3.UP * carried().grip().y
	if not data.has("touch"):
		return null
	var at: Array = data["touch"]
	return Vector3(float(at[0]), villager.position.y + float(at[1]), float(at[2]))


## Starts to sit down or to stand up: the clip moves the body, this the height of the seat.
func _begin_change(clip: StringName) -> void:
	_change = 0.0
	# Who stands up goes back to the floor they sat down from: the step is already the next one.
	if clip == SIT_DOWN:
		_low = _before_seat(current()).y
	_high = _seat_spot(current()).y if clip == SIT_DOWN else villager.position.y
	villager.play(clip)


func _change_height(delta: float) -> void:
	_change += delta / villager.animator.get_animation(villager.animator.assigned_animation).length
	var raised := smoothstep(0.0, 1.0, minf(_change, 1.0))
	if phase == Phase.STAND_UP:
		raised = 1.0 - raised
	villager.position.y = lerpf(_low, _high, raised)
	_lower_legs(villager.position.y - _low)
	if _change < 1.0:
		return
	_seated = phase == Phase.SIT_DOWN
	if _seated:
		_start_gesture()
	else:
		_lower_legs(0.0)
		_walk_off()


## The feet of who sits stay on the floor, `drop` metres under the body.
func _lower_legs(drop: float) -> void:
	villager.reach_down(maxf(drop, 0.0))
	villager.feet.drop = drop


## On their feet with free hands, whatever they were doing.
func _at_ease() -> void:
	_seated = false
	_lower_legs(0.0)
	villager.hands.free_hands()
	villager.hands.heave = 1.0
	villager.blend.forget()
	villager.feet.in_gait = false
	villager.animator.speed_scale = 1.0


## Seated at once, with no change of pose.
func _sit() -> void:
	var seat := _seat(current())
	var way := _toward_face(current())
	var place := global_transform * seat
	var facing := global_basis * Vector3(way.x, 0.0, way.y)
	_low = _before_seat(current()).y
	villager.sit(place, facing, _clip(), global_position.y + _low)
	villager.feet.drop = villager.position.y - _low
	_seated = true


func _seat(data: Dictionary) -> Vector3:
	var at := _point(data["at"])
	return Vector3(at.x, _before_seat(data).y + float(data["sit"]), at.y)


## Where the feet of who sits rest: on the floor in front, never on the seat itself.
func _before_seat(data: Dictionary) -> Vector3:
	return _on_ground(_point(data["at"]) + _toward_face(data) * BEFORE_SEAT)


func _seat_spot(data: Dictionary) -> Vector3:
	var way := _toward_face(data)
	return villager.seat_spot(_seat(data), Vector3(way.x, 0.0, way.y))


## Straight to the current step, with no walk: at the start and out of sight.
func _place() -> void:
	_at_ease()
	_show_share(1.0)
	if current().has("at"):
		_floor = _height_of(current()["at"], current().get("by", ""))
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
	if not current().has("face") and not current().has("sit"):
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
	var to: Vector2 = (
		_point(data["face"])
		if data.has("face")
		else Vector2(float(data["touch"][0]), float(data["touch"][2]))
	)
	return (to - _point(data["at"])).normalized()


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


## The height a point is written with, or the one its point of the ways has, or NAN.
func _height_of(point: Array, by: String) -> float:
	if point.size() > 2:
		return float(point[2])
	return ways.height_of(_point(point)) if ways != null and by != "" else NAN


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
	# Away from Wren the terrain has no body to hit, while decks and stairs always do.
	var under := ground_height(height_at, at)
	if not hit.is_empty():
		under = (global_transform.affine_inverse() * (hit["position"] as Vector3)).y
	# The ray went through a crack between two planks: nobody falls there.
	var is_crack := not is_nan(_floor) and under < _floor - FLOOR_UP
	if is_crack and at.distance_to(_firm) < CRACK:
		return _floor
	_firm = at
	_floor = under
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
