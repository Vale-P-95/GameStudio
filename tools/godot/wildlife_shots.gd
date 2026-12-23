## Films the small animals of a land from close: the camera walks up to a group, which answers
## to it as it would to Wren. One frame per step, saved as JPEG.
##   xvfb-run godot --path . --fixed-fps 12 --resolution 960x540 \
##     -s res://tools/godot/wildlife_shots.gd -- <land> <out_dir> <kind:seconds[:hour]>...
## With seconds 0 a single still of the group is taken, to check framing and look.
extends SceneTree

const SETTLE := 30
const FPS := 12.0
const HEIGHTS := {"songbird": 1.6, "trout": 2.2, "butterfly": 1.3, "frog": 0.9, "dragonfly": 1.2}

var _args: PackedStringArray
var _world: Node3D
var _camera := Camera3D.new()
var _shot := 2
var _frame := 0
var _taken := 0
var _count := 0


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(_args[1])
	_world = (
		(load("res://src/levels/%s/%s_world.tscn" % [_args[0], _args[0]]) as PackedScene)
		. instantiate()
	)
	_world.set("with_player", false)
	_world.set("high_quality", false)
	root.add_child.call_deferred(_world)
	_camera.far = 260.0
	_camera.fov = 55.0
	root.add_child.call_deferred(_camera)


func _process(_delta: float) -> bool:
	var life := _world.get_node_or_null("Wildlife")
	if life == null or _world.get("terrain") == null or not _camera.is_inside_tree():
		return false
	var parts := _args[_shot].split(":")
	var seconds := float(parts[1])
	var group: Object = null
	for candidate: Object in life.get("groups"):
		if candidate.kind == parts[0]:
			group = candidate
			break
	for layer in root.find_children("*", "CanvasLayer", true, false):
		layer.set("visible", false)
	var middle := Vector3(group.centre.x, 0.0, group.centre.y)
	middle.y = _world.call("height_at", middle.x, middle.z)
	if not group.animals.is_empty():
		middle = group.animals[0].home
	var total := maxi(int(seconds * FPS), 1)
	var done := clampf(float(_frame - SETTLE) / total, 0.0, 1.0)
	var reach := lerpf(11.0, 2.6, smoothstep(0.1, 0.9, done)) if seconds > 0.0 else 4.0
	var height := float(HEIGHTS.get(parts[0], 1.3))
	var place := middle + Vector3(reach * 0.55, height, reach * 0.83)
	place.y = maxf(place.y, float(_world.call("height_at", place.x, place.z)) + 0.8)
	# While the land settles the camera waits high and away, so nothing flees unseen.
	if _frame < SETTLE:
		place += Vector3(3.0, 4.0, 3.0)
	_camera.look_at_from_position(place, middle + Vector3.UP * 0.2)
	_camera.make_current()
	if parts.size() > 2:
		for clock in root.find_children("*", "DayNightCycle", true, false):
			clock.set("time_of_day", float(parts[2]))
			clock.call("apply")
	_frame += 1
	if _frame > SETTLE + 1:
		root.get_texture().get_image().save_jpg("%s/f%05d.jpg" % [_args[1], _count], 0.92)
		_count += 1
		_taken += 1
	if _taken >= total:
		print("shot %s: %d animals" % [parts[0], group.animals.size()])
		_shot += 1
		_frame = 0
		_taken = 0
	return _shot >= _args.size()
