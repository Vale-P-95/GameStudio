## The people of a village: builds the routines of a JSON file and moves only those that Wren
## can see. Far away they stand still, farther still they are hidden; at night whoever has a
## home goes in.
##
## The file: {"settings": {...}, "props": [...], "people": [{"id", "figure", "steps", ...}]},
## see VillagerRoutine for the steps. Add the node with `build`, under the node that a land hides
## when Wren is indoors.
class_name VillageLife
extends Node3D

## Seconds between two looks at distances and hours.
const CHECK := 0.4

var routines: Array[VillagerRoutine] = []

var _settings: Dictionary = {}
var _near: Array[VillagerRoutine] = []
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
	for person: Dictionary in data["people"]:
		var routine := VillagerRoutine.create(person, height_at)
		routine.turn_speed = data["settings"]["turn_speed"]
		routine.glance_distance = data["settings"]["glance_distance"]
		life.routines.append(routine)
		life.add_child(routine)
	for prop: Dictionary in data.get("props", []):
		life.add_child(_prop(prop, height_at, data["settings"]))
	parent.add_child(life)
	return life


## A thing somebody works at that the level does not have: "model", "at", "yaw", "scale" (1 when
## missing) and "solid", the size in metres of the box one bumps into.
static func _prop(data: Dictionary, height_at: Callable, settings: Dictionary) -> Node3D:
	var prop := (load(data["model"]) as PackedScene).instantiate() as Node3D
	var x := float(data["at"][0])
	var z := float(data["at"][1])
	prop.position = Vector3(x, VillagerRoutine.ground_height(height_at, Vector2(x, z)), z)
	prop.rotation_degrees.y = float(data["yaw"])
	for node in prop.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).visibility_range_end = float(settings["visible_to"])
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


func _process(delta: float) -> void:
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	_wait -= delta
	if _wait <= 0.0:
		_wait = CHECK
		update_near(_eye(wren))
		_follow_clock(_hour())
	for routine in _near:
		routine.advance(delta, wren)


## Wakes the people within "active_distance" of `eye` and hides those beyond "visible_to".
func update_near(eye: Vector3) -> void:
	_near.clear()
	for routine in routines:
		var gap := routine.villager.global_position.distance_to(eye)
		var awake := gap < float(_settings["active_distance"]) and not routine.at_home
		if awake:
			_near.append(routine)
		routine.villager.animator.active = awake
		routine.visible = gap < float(_settings["visible_to"]) and not routine.at_home


func _follow_clock(hour: float) -> void:
	var night := is_night(hour, _settings["hours"])
	if night == _night:
		return
	_night = night
	for routine in routines:
		if night:
			routine.go_home(_near.has(routine))
		else:
			routine.come_out()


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
