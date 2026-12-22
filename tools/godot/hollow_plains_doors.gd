## Goes with the real player through every door of Hollow Plains that leads to a furnished room,
## walks on to the other floors and back out. Prints each step and saves a screenshot of the
## doorstep and of each room; exits with 1 when a step fails.
## Usage: godot --path . res://tools/godot/hollow_plains_doors.tscn -- <output dir> [room,room]
extends Node

const SETTLE_FRAMES := 12
const DRAWN_FRAMES := 3
## The camera glides to the player in the first second of the level.
const OPENING_FRAMES := 90

var _world: HollowPlainsWorld
var _out := ""
var _problems := 0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0] if not args.is_empty() else ""
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray()
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	# Only the frames that end in a screenshot are drawn: the waits would take minutes.
	RenderingServer.render_loop_enabled = false
	for i in OPENING_FRAMES:
		await get_tree().physics_frame
	var visits := _world.visits
	visits.fade_time = 0.0
	for way: Area3D in get_tree().get_nodes_in_group(&"way_in"):
		var room: StringName = way.get_meta(&"room")
		if not wanted.is_empty() and not wanted.has(String(room)):
			continue
		await _stand(way.global_position - Vector3.UP * 0.9, -way.global_basis.z)
		_check(visits.offered() == room, "%s: nothing offered at its door" % room)
		await _shoot("door_%s" % room)
		await visits.use_door()
		await _tour(room, [room])
		await _go(InteriorRoom.OUTSIDE)
		_check(visits.current_room == InteriorRoom.OUTSIDE, "%s: no way out" % room)
		var away := _world.player.global_position.distance_to(way.global_position)
		_check(away < 2.0, "%s: back out %.1f m from its door" % [room, away])
	print("door check: %d problems" % _problems)
	get_tree().quit(mini(_problems, 1))


## Visits the rooms that open from `room` and comes back to it.
func _tour(room: StringName, seen: Array) -> void:
	var visits := _world.visits
	_check(visits.current_room == room, "%s: not entered" % room)
	for i in SETTLE_FRAMES:
		await get_tree().physics_frame
	var floor_y := InteriorVisits.ROOM_DEPTH
	var height := _world.player.global_position.y - floor_y
	_check(height > -0.2 and height < 4.0, "%s: player at %.1f m" % [room, height])
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		var size: Array = InteriorRoom.load_data()["rooms"][String(room)]["size"]
		var eye := camera.global_position - (visits.get_child(-1) as Node3D).global_position
		var inside := absf(eye.x) < float(size[0]) * 0.5 and absf(eye.z) < float(size[1]) * 0.5
		_check(inside and eye.y < float(size[2]), "%s: camera outside, at %s" % [room, eye])
	await _shoot("room_%s" % room)
	for exit in _exits():
		if exit == InteriorRoom.OUTSIDE or seen.has(exit):
			continue
		seen.append(exit)
		await _go(exit)
		await _tour(exit, seen)
		await _go(room)


func _exits() -> Array[StringName]:
	var found: Array[StringName] = []
	for area in _world.visits.find_children("Exit_*", "Area3D", true, false):
		found.append(StringName(String(area.name).trim_prefix("Exit_")))
	return found


func _go(target: StringName) -> void:
	var visits := _world.visits
	var area := visits.find_child("Exit_%s" % target, true, false) as Area3D
	if area == null:
		_check(false, "%s has no way to %s" % [visits.current_room, target])
		return
	await _stand(area.global_position - Vector3.UP * 0.9, Vector3.FORWARD)
	var spot := _world.player.global_position - area.global_position
	_check(
		visits.offered() == target,
		"%s: %s not offered, at %s" % [visits.current_room, target, spot]
	)
	await visits.use_door()


func _stand(at: Vector3, look: Vector3) -> void:
	_world.player.global_position = at
	_world.player.set("velocity", Vector3.ZERO)
	var rig := _world.player.get("camera_rig") as PlayerCamera
	rig.yaw = MovementMath.yaw_of(look)
	(_world.player.get("visual") as Node3D).rotation.y = rig.yaw
	rig.snap()
	for i in 4:
		await get_tree().physics_frame


func _shoot(title: String) -> void:
	if _out == "" or DisplayServer.get_name() == "headless":
		return
	RenderingServer.render_loop_enabled = true
	for i in DRAWN_FRAMES:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_out, title])


func _check(passed: bool, message: String) -> void:
	if not passed:
		_problems += 1
		print("problem: ", message)
