## The views of a land with the instance sieve off and on: pictures, draw calls, milliseconds.
##
## Usage: tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/instance_sieve_probe.tscn -- <land> <view,view...> <out_dir> [frames=240]
## `land` and the views are those of tools/godot/<land>_shots.gd. Off and on take turns three times
## on every view, then the camera looks all around once each way for the slowest frame. Writes
## <view>_off.png, <view>_on.png and sieve_<land>.json. In software drawing use 2 frames: only
## the pictures and the counts mean something there.
extends Node

const ROUNDS := 3
const TURN_FRAMES := 360

var _world: StillmereWorld
var _holder: WorldEnvironment
var _camera := Camera3D.new()
## Some lands give the point to look at in world height, the others above the ground.
var _aims_high := false
var _sieve := InstanceSieve.new()
var _frames := 240


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3:
		push_error("instance sieve probe: land, views and output folder are needed")
		get_tree().quit(2)
		return
	var land := args[0]
	var out := args[2]
	_frames = int(args[3]) if args.size() > 3 else 240
	DirAccess.make_dir_recursive_absolute(out)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await _open(land)
	var shots: GDScript = load("res://tools/godot/%s_shots.gd" % land)
	var views: Dictionary = shots.VIEWS
	_aims_high = shots.source_code.contains("look_at(view[1])")
	var rows := {}
	for view_name in args[1].split(","):
		await _stand(views[view_name])
		rows[view_name] = await _compare("%s/%s" % [out, view_name])
		print(view_name, " ", JSON.stringify(rows[view_name]))
		var file := FileAccess.open("%s/sieve_%s.json" % [out, land], FileAccess.WRITE)
		file.store_string(JSON.stringify(rows, "\t"))
		file.close()
	OS.kill(OS.get_process_id())


func _open(land: String) -> void:
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	add_child(_world)
	add_child(_sieve)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	# The warm-up of the effects shows heavy samples for its first frames (pipeline_warmup.gd).
	for i in 10:
		await get_tree().process_frame
	if RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		# It has no two samples per pixel (the depth comes back empty) and shakes on the ground.
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		var ground := _world.terrain.material.shader_override
		if ground != null:
			ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	_holder = _world.find_children("*", "WorldEnvironment", true, false)[0]
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _stand(view: Array) -> void:
	await _set_light(String(view[3]))
	_camera.fov = view[2]
	_camera.global_position = _above(view[0])
	_camera.look_at(view[1] if _aims_high else _above(view[1]))
	for i in 4:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()


func _compare(path: String) -> Dictionary:
	var row := {"off": [], "on": []}
	# Clouds and wind stand still for the pictures: what differs is the sieve's doing.
	Engine.time_scale = 0.0
	for name_of: String in ["off", "on"]:
		_switch(name_of == "on", row)
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		picture.save_png("%s_%s.png" % [path, name_of])
		if _frames < 10:
			row[name_of].append({"draws": _draws()})
	row["sieve"] = _sieve.summary()
	row["chosen"] = _sieve.chosen()
	Engine.time_scale = 1.0
	if _frames >= 10:
		for turn in ROUNDS:
			for name_of: String in ["off", "on"]:
				_switch(name_of == "on", row)
				row[name_of].append(await _measure())
		for name_of: String in ["on", "off"]:
			_switch(name_of == "on", row)
			row["turning_" + name_of] = await _turn_around()
	_sieve.give_back()
	return row


func _switch(on: bool, row: Dictionary) -> void:
	if not on:
		_sieve.give_back()
		return
	var from := Time.get_ticks_usec()
	_sieve.take(_world, _holder)
	row["take_ms"] = (Time.get_ticks_usec() - from) / 1000.0


func _draws() -> int:
	return RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
	)


## Median milliseconds of the graphics card and of the whole frame, counts of the last one.
func _measure() -> Dictionary:
	var port := get_viewport().get_viewport_rid()
	for i in mini(_frames, 40) + 2:
		await get_tree().process_frame
	var card: Array[float] = []
	var whole: Array[float] = []
	var before := Time.get_ticks_usec()
	for i in _frames:
		await RenderingServer.frame_post_draw
		card.append(RenderingServer.viewport_get_measured_render_time_gpu(port))
		var now := Time.get_ticks_usec()
		whole.append((now - before) / 1000.0)
		before = now
	card.sort()
	whole.sort()
	return {
		"gpu_ms": card[card.size() / 2],
		"frame_ms": whole[whole.size() / 2],
		"frame_p99_ms": whole[int((whole.size() - 1) * 0.99)],
		"draws": _draws(),
		"video_mb":
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576,
	}


func _turn_around() -> Dictionary:
	var start := _camera.rotation.y
	var times: Array[float] = []
	var before := Time.get_ticks_usec()
	for i in TURN_FRAMES:
		_camera.rotation.y = start + TAU * i / TURN_FRAMES
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		times.append((now - before) / 1000.0)
		before = now
	_camera.rotation.y = start
	times.sort()
	return {
		"median_ms": times[times.size() / 2],
		"p99_ms": times[int((times.size() - 1) * 0.99)],
		"worst_ms": times[-1],
	}


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)


## `light` is a preset, or an hour of the day cycle ("14.8").
func _set_light(light: String) -> void:
	if not light.is_valid_float():
		_world.apply_preset(light)
		return
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	for i in 2:
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
