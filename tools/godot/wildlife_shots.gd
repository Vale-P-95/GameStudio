## Films the small animals of a land from close: the camera walks up to a group, which answers
## to it as it would to Wren. One frame per step, saved as JPEG.
##   xvfb-run godot --path . --fixed-fps 12 --resolution 960x540 \
##     -s res://tools/godot/wildlife_shots.gd -- <land> <out_dir> <kind[#n]:seconds[:hour]>...
## With seconds 0 a single still of the group is taken, to check framing and look.
extends SceneTree

const SETTLE := 30
const FPS := 12.0
const HEIGHTS := {"songbird": 1.4, "trout": 2.6, "butterfly": 1.0, "frog": 1.0, "dragonfly": 1.1}

var _args: PackedStringArray
var _world: Node3D
var _camera := Camera3D.new()
var _shot := 2
var _frame := 0
var _taken := 0
var _count := 0
var _side := Vector3.ZERO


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
	var wanted := parts[0].get_slice("#", 0)
	var skip := int(parts[0].get_slice("#", 1)) if "#" in parts[0] else 0
	for candidate: Object in life.get("groups"):
		if candidate.kind != wanted:
			continue
		if skip == 0:
			group = candidate
			break
		skip -= 1
	# With a window the game may pause itself (focus, menus): the film goes on.
	paused = false
	for layer in root.find_children("*", "CanvasLayer", true, false):
		layer.set("visible", false)
	var middle := Vector3(group.centre.x, 0.0, group.centre.y)
	middle.y = _world.call("height_at", middle.x, middle.z)
	if not group.animals.is_empty():
		middle = group.animals[0].home
	# A still waits a few frames: the picture read back is one behind the camera.
	var total := maxi(int(seconds * FPS), 4)
	var done := clampf(float(_frame - SETTLE) / total, 0.0, 1.0)
	# From just outside its fear to well inside it, so the film shows both.
	var flee := float(group.spec["flee"])
	var near := flee + 1.2
	var reach := near
	if seconds > 0.0:
		reach = lerpf(near + 2.0, flee * 0.55 + 0.6, smoothstep(0.35, 0.85, done))
	# High enough to look over the tall grass.
	var height := maxf(float(HEIGHTS.get(wanted, 1.2)), near * 0.42)
	if _side == Vector3.ZERO and _frame >= 4:
		_side = _clear_side(middle, near, height)
	var side := _side if _side != Vector3.ZERO else Vector3(0.55, 0.0, 0.83)
	var place := middle + side * reach + Vector3.UP * height
	place.y = maxf(place.y, float(_world.call("height_at", place.x, place.z)) + 0.7)
	# While the land settles the camera waits high, so nothing flees unseen.
	if _frame < SETTLE:
		place.y += flee + 3.0
	# A long lens: the animals are small.
	_camera.fov = clampf(rad_to_deg(2.0 * atan(1.5 / reach)), 16.0, 50.0)
	# Birds get up: the camera follows them with its eyes.
	var rise := 2.2 * smoothstep(0.55, 0.85, done) if wanted == "songbird" else 0.15
	_camera.look_at_from_position(place, middle + Vector3.UP * rise)
	_camera.make_current()
	if parts.size() > 2:
		for clock in root.find_children("*", "DayNightCycle", true, false):
			clock.set("time_of_day", float(parts[2]))
			clock.call("apply")
	_frame += 1
	if _frame > SETTLE + 1:
		_taken += 1
		if seconds == 0.0 and _taken < total:
			return false
		root.get_texture().get_image().save_jpg("%s/f%05d.jpg" % [_args[1], _count], 0.92)
		_count += 1
	if _taken >= total:
		print("shot %s: %d animals" % [parts[0], group.animals.size()])
		_shot += 1
		_frame = 0
		_taken = 0
		_side = Vector3.ZERO
	return _shot >= _args.size()


## The first of eight directions from which nothing solid hides the spot.
func _clear_side(middle: Vector3, reach: float, height: float) -> Vector3:
	var space := _camera.get_world_3d().direct_space_state
	for k in 8:
		var side := Vector3(0.55, 0.0, 0.83).rotated(Vector3.UP, TAU * k / 8.0).normalized()
		var query := PhysicsRayQueryParameters3D.create(
			middle + Vector3.UP * 0.35, middle + side * reach + Vector3.UP * height, 1
		)
		if space.intersect_ray(query).is_empty():
			return side
	return Vector3(0.55, 0.0, 0.83)
