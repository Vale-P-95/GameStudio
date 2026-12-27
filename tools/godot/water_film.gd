## Films the water of a land: still or gliding cameras, and Wren wading, running and swimming in it.
## The same shots with two versions of the game give a before and an after.
##
## Usage (Forward+, in a window or xvfb):
##   godot --path . --fixed-fps 24 --resolution 960x540 res://tools/godot/water_film.tscn -- \
##     <land> <out_dir> <shots.json> [shot,shot...|all]
## A shot is {"eye": [x, height above ground or water, z], "at": [x, y, z], "seconds": 5, "fov": 60,
## "light": "15.5"} as in land_views, with `at` in level coordinates;
## "eye_to" and "at_to" make the camera glide. With "wren": [[x, z],
## ...] she walks those points ("sprint": true to run); "follow": [x, y, z] then keeps the camera at
## that offset from her, and "rig": true uses the camera of the player. "top": height from which she
## is dropped on the first point, for decks and piers. Frames land in <out_dir>/<shot>/0000.jpg.
extends "res://tools/godot/land_views.gd"

const FPS := 24.0
const FEET := 0.15
const TICKS := 30

var _eye: Camera3D
var _wren: Player


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3 or not LANDS.has(args[0]):
		push_error("water_film: <%s> <out_dir> <shots.json> [names]" % "|".join(LANDS.keys()))
		get_tree().quit(1)
		return
	var shots: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[2]))
	var chosen := args.size() > 3 and args[3] != "all"
	var wanted := args[3].split(",") if chosen else PackedStringArray(shots.keys())
	_bench = true  # keeps Wren in the scene
	_eye = Camera3D.new()
	_eye.far = 4000.0
	add_child(_eye)
	RenderingServer.render_loop_enabled = false
	await _build_land(args[0])
	var ground: Shader = _world.terrain.material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	# The samples of every paint serve a player who walks: a film draws only what it sees.
	for warmup in _world.find_children("*", "PaintWarmup", true, false):
		warmup.free()
	for group: String in ["creature_placeholder", "creature_spawn", "scene_trigger"]:
		for node in get_tree().get_nodes_in_group(group):
			node.queue_free()
	# The software renderer of the cloud has no 2x: it hands the water an empty depth, and shores,
	# beds and mirrors vanish from the film. 4x is there, and looks the same or better.
	get_viewport().msaa_3d = Viewport.MSAA_4X
	_wren = _world.player
	_wren.read_device_input = false
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for shot_name in wanted:
		var from := Time.get_ticks_msec()
		var frames := await _film(shots[shot_name], args[1].path_join(shot_name))
		print(
			(
				"shot %s: %d frames in %d s"
				% [shot_name, frames, (Time.get_ticks_msec() - from) / 1000]
			)
		)
	print("FILM DONE")
	OS.kill(OS.get_process_id())


func _film(shot: Dictionary, out: String) -> int:
	DirAccess.make_dir_recursive_absolute(out)
	RenderingServer.render_loop_enabled = false
	await _set_light(shot.get("light", "15.5"))
	_eye.fov = shot.get("fov", 60.0)
	var way: Array = shot.get("wren", [])
	_stand(way, shot)
	_aim(shot, 0.0)
	if not shot.get("rig", false):
		_eye.make_current()
	for i in TICKS:
		await get_tree().physics_frame
	RenderingServer.render_loop_enabled = true
	# The sky repaints its light over some frames.
	for i in int(shot.get("settle", 12)):
		_aim(shot, 0.0)
		await get_tree().process_frame
		if i == 0:
			print("first frame drawn at %d s" % (Time.get_ticks_msec() / 1000))
	for ring in _world.ground.grass:
		ring.finish()
	var count := int(float(shot.get("seconds", 5.0)) * FPS)
	var next := 1
	# "cut" stops early on the same path, for a shorter film with the same framing.
	var last := mini(count, int(float(shot["cut"]) * FPS)) if shot.has("cut") else count
	for frame in last:
		next = _steer(way, next, shot)
		_aim(shot, frame / maxf(count - 1.0, 1.0))
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%04d.jpg" % [out, frame], 0.92)
	_wren.input.move = Vector2.ZERO
	return last


func _stand(way: Array, shot: Dictionary) -> void:
	_wren.visible = not way.is_empty()
	if way.is_empty():
		# Near the camera, so what hangs on her place (grass, far models) is right.
		var eye := _vec(shot["eye"])
		_wren.global_position = Vector3(eye.x, _world.height_at(eye.x, eye.z) + FEET, eye.z)
	else:
		var x := float(way[0][0])
		var z := float(way[0][1])
		var top := float(shot.get("top", _world.height_at(x, z)))
		_wren.global_position = Vector3(x, top + FEET, z)
	_wren.velocity = Vector3.ZERO
	_wren.reset_physics_interpolation()
	if way.size() > 1:
		var to := Vector3(
			float(way[1][0]) - float(way[0][0]), 0.0, float(way[1][1]) - float(way[0][1])
		)
		_wren.camera_rig.yaw = MovementMath.yaw_of(to.normalized())
		_wren.camera_rig.pitch = -0.25
	_wren.camera_rig.snap()


## Pushes the stick toward the next point of the way; returns which one that is.
func _steer(way: Array, next: int, shot: Dictionary) -> int:
	if next >= way.size():
		_wren.input.move = Vector2.ZERO
		_wren.input.sprint = false
		return next
	var flat := Vector2(_wren.global_position.x, _wren.global_position.z)
	var goal := Vector2(float(way[next][0]), float(way[next][1]))
	if flat.distance_to(goal) < 0.6:
		return next + 1
	var to := (goal - flat).normalized()
	var stick := Vector3(to.x, 0.0, to.y).rotated(Vector3.UP, -_wren.camera_rig.yaw)
	_wren.input.move = Vector2(stick.x, stick.z)
	_wren.input.sprint = shot.get("sprint", false)
	return next


func _aim(shot: Dictionary, share: float) -> void:
	if shot.get("rig", false):
		return
	if shot.has("follow"):
		var chest := _wren.global_position + Vector3.UP * 0.9
		_eye.global_position = chest + _vec(shot["follow"])
		_eye.look_at(chest)
		return
	var at := _vec(shot["at"])
	var eye := _raised(shot["eye"])
	_eye.global_position = eye.lerp(_raised(shot.get("eye_to", shot["eye"])), share)
	_eye.look_at(at.lerp(_vec(shot.get("at_to", shot["at"])), share))


func _raised(eye: Array) -> Vector3:
	return _vec(eye) + Vector3.UP * _floor(float(eye[0]), float(eye[2]))


static func _vec(at: Array) -> Vector3:
	return Vector3(float(at[0]), float(at[1]), float(at[2]))
