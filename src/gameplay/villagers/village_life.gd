## The people of a village: builds the routines of a JSON file and moves only those that Wren
## can see. Far away they move a few times a second, farther still they are hidden; at night
## whoever has a home goes in.
##
## The file: {"settings": {...}, "props": [...], "people": [{"id", "figure", "steps", ...}]},
## see VillagerRoutine for the steps, VillageItem for "items" and VillageWays for "ways".
## Add the node with `build`, under the node that a land hides
## when Wren is indoors.
class_name VillageLife
extends Node3D

## Seconds between two looks at distances and hours.
const CHECK := 0.4
## Seconds between two moves of a person beyond "active_distance". Stopped, they stood on one leg
## until Wren came near, then walked off all together.
const FAR_BEAT := 0.1
## Metres past "visible_to" where a person is no longer drawn at all.
const GONE_BY := 10.0

var routines: Array[VillagerRoutine] = []
var items: Dictionary[String, VillageItem] = {}
var barks := VillageBarks.new()

var _settings: Dictionary = {}
var _near: Array[VillagerRoutine] = []
## People in sight but far, and for how long each has waited for its next move (s).
var _far: Dictionary[VillagerRoutine, float] = {}
var _wait := 0.0
var _night := false
var _clock: DayNightCycle


## Adds the people of `path` under `parent`; null when the file is missing or not valid.
static func build(parent: Node3D, path: String, height_at: Callable) -> VillageLife:
	var data := read(path)
	if data.is_empty():
		push_error("VillageLife: no people in %s" % path)
		return null
	var life := VillageLife.new()
	life.name = "VillageLife"
	life._settings = data["settings"]
	for entry: Dictionary in data.get("items", []):
		var item := VillageItem.create(
			entry, _item_place(entry, height_at), data["settings"]["visible_to"]
		)
		life.items[entry["id"]] = item
		life.add_child(item)
	var ways: VillageWays
	if data.has("ways"):
		ways = VillageWays.create(data["ways"], data["links"])
	for person: Dictionary in data["people"]:
		var routine := VillagerRoutine.create(person, height_at)
		routine.turn_speed = data["settings"]["turn_speed"]
		routine.glance_distance = data["settings"]["glance_distance"]
		routine.ways = ways
		routine.items = life.items
		routine.neighbours = life._near
		life.routines.append(routine)
		life.add_child(routine)
	for prop: Dictionary in data.get("props", []):
		life.add_child(_prop(prop, height_at, data["settings"]))
	life.add_child(life.barks)
	parent.add_child(life)
	return life


## "at" is [x, height over the ground, z]; with "floor" the height is over that Y and not over
## the terrain.
static func _item_place(entry: Dictionary, height_at: Callable) -> Transform3D:
	var x := float(entry["at"][0])
	var z := float(entry["at"][2])
	var ground := VillagerRoutine.ground_height(height_at, Vector2(x, z))
	var under := float(entry.get("floor", ground))
	var turned := Basis(Vector3.UP, deg_to_rad(float(entry.get("yaw", 0.0))))
	turned *= Basis(Vector3.RIGHT, deg_to_rad(float(entry.get("lean", 0.0))))
	return Transform3D(turned, Vector3(x, under + float(entry["at"][1]), z))


## A thing somebody works at that the level does not have: "model", "at", "yaw", "scale" (1 when
## missing), "solid", the size in metres of the box one bumps into, and "floor", the height it
## stands at when it is not on the terrain.
static func _prop(data: Dictionary, height_at: Callable, settings: Dictionary) -> Node3D:
	var prop := VillageItem.model_of(data["model"], float(settings["visible_to"]))
	var x := float(data["at"][0])
	var z := float(data["at"][1])
	# On a deck the thing is written with its own height.
	var ground := VillagerRoutine.ground_height(height_at, Vector2(x, z))
	prop.position = Vector3(x, float(data.get("floor", ground)), z)
	prop.rotation_degrees.y = float(data["yaw"])
	for node in prop.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).scale *= float(data.get("scale", 1.0))
	var box := BoxShape3D.new()
	box.size = Vector3(data["solid"][0], data["solid"][1], data["solid"][2])
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position.y = box.size.y * 0.5
	var body := StaticBody3D.new()
	body.name = "Body"
	body.add_child(shape)
	prop.add_child(body)
	return prop


## The file as a dictionary; empty when it is missing or not valid JSON.
static func read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


func _exit_tree() -> void:
	Villager.forget()


func _process(delta: float) -> void:
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	_wait -= delta
	if _wait <= 0.0:
		_wait = CHECK
		update_near(_eye(wren))
		_follow_clock(_hour())
		for item: VillageItem in items.values():
			item.wait(CHECK, _is_seen)
			item.tidy(_is_seen)
	for routine in _near:
		routine.advance(delta, wren)
	_move_the_far(delta, wren)
	barks.advance(delta, _near, wren)


## True when the camera could see `at` from near enough to notice a thing appear.
func _is_seen(at: Vector3) -> bool:
	return _is_in_view(at, float(_settings["active_distance"]))


func _is_in_view(at: Vector3, reach: float) -> bool:
	var camera := get_viewport().get_camera_3d()
	return (
		camera != null
		and camera.global_position.distance_to(at) < reach
		and camera.is_position_in_frustum(at)
	)


## True when a person can change place at once and nobody would notice.
func _is_hidden(routine: VillagerRoutine) -> bool:
	if _near.has(routine):
		return false
	return not _is_in_view(routine.villager.global_position, float(_settings["visible_to"]))


## Wakes the people within "active_distance" of `eye`, slows down those farther away and hides
## those beyond "visible_to".
func update_near(eye: Vector3) -> void:
	_near.clear()
	var before := _far
	_far = {}
	for routine in routines:
		var gap := routine.villager.global_position.distance_to(eye)
		var awake := gap < float(_settings["active_distance"]) and not routine.at_home
		if awake:
			_near.append(routine)
		routine.villager.animator.active = awake
		# LevelBlend takes them away at "visible_to"; past its change they are switched off.
		routine.visible = gap < float(_settings["visible_to"]) + GONE_BY and not routine.at_home
		if routine.visible and not awake:
			_far[routine] = before.get(routine, FAR_BEAT * randf())


## Each on its own frame, so the work never piles up. Whoever is out of the picture waits.
func _move_the_far(delta: float, wren: Node3D) -> void:
	for routine in _far:
		if not _is_in_view(routine.villager.global_position, INF):
			continue
		_far[routine] += delta
		if _far[routine] < FAR_BEAT:
			continue
		var passed := _far[routine]
		_far[routine] = 0.0
		routine.advance(passed, wren)
		routine.villager.animator.advance(passed)


func _follow_clock(hour: float) -> void:
	var night := is_night(hour, _settings["hours"])
	for routine in routines:
		var hidden := _is_hidden(routine)
		routine.follow_hour(hour, hidden)
		# Whoever was on the way home when Wren left is in by now.
		if night and _night and hidden:
			routine.go_home(false)
	if night == _night:
		return
	_night = night
	if not night:
		for item: VillageItem in items.values():
			item.is_new_day = true
	for routine in routines:
		if night:
			routine.go_home(not _is_hidden(routine))
		else:
			routine.come_out(_is_seen_coming_out(routine))


## True when Wren is close to the door, or can see it or the first place of the day from afar.
func _is_seen_coming_out(routine: VillagerRoutine) -> bool:
	var reach := float(_settings["visible_to"])
	var door := routine.villager.global_position
	return (
		_is_near(door)
		or _is_in_view(door, reach)
		or _is_in_view(routine.to_global(routine.first_place()), reach)
	)


func _is_near(at: Vector3) -> bool:
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	return at.distance_to(_eye(wren)) < float(_settings["active_distance"])


## `hours` are the first and the last hour outdoors.
static func is_night(hour: float, hours: Array) -> bool:
	return hour < float(hours[0]) or hour >= float(hours[1])


func _hour() -> float:
	# Searching the whole land costs 11 ms: the clock is found once and kept.
	if not is_instance_valid(_clock):
		var clocks := get_tree().root.find_children("*", "DayNightCycle", true, false)
		if clocks.is_empty():
			return 12.0
		_clock = clocks[0]
	return _clock.time_of_day


func _eye(wren: Node3D) -> Vector3:
	if wren != null:
		return wren.global_position
	var camera := get_viewport().get_camera_3d()
	return camera.global_position if camera != null else Vector3.INF
