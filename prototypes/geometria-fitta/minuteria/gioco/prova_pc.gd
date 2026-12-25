# PROTOTYPE - NOT FOR PRODUCTION
## What Minuteria costs on a real graphics card, in the Hollow Plains with Wren in the scene: the
## road, a trunk and the ground from near, still, and a run of 20 m along the road, each off and on
## three times in turn. "on" minus "off" is the price; the run also shows the frames in which
## another window of land is filled and swapped.
##
##     gioco/porta.sh <copy of the game>;  godot --path <copy> --import
##     godot --path <copy> --resolution 2560x1440 res://minuteria/gioco/prova_pc.tscn -- <out.json> [foto=<folder>] [fretta]
## `fretta`: few frames, to check that it runs. On software rendering the numbers mean nothing.
extends Node

const SIZE := Vector2i(2560, 1440)
const LAPS := 3
const HOUR := 14.8
const FOV := 65.0
## Of the camera of the game: metres behind, metres of its pivot over the feet.
const BEHIND := 5.0
const PIVOT := 1.5
## Name: feet of Wren and the way she and the camera look (degrees), or eye and point looked at
## (x, metres over the ground, z).
const VIEWS := {
	"strada": {at = Vector2(-8, 468), yaw = 24.44},
	"tronco": {eye = Vector3(-34.3, 1.6, 243.2), look = Vector3(-35.8, 1.1, 240.8)},
	"suolo": {eye = Vector3(-8, 1.5, 468), look = Vector3(-9.5, 0, 464.7)},
}
const RUN_FROM := Vector2(-6, 473)
const RUN_YAW := 24.44
const RUN_METRES := 20.0
const RUN_MOST_S := 12.0

var _warmup := 90
var _frames := 300
var _world: HollowPlainsWorld
var _camera := Camera3D.new()
var _player: Player


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		push_error("prova_pc: the output file is needed")
		get_tree().quit(2)
		return
	var pictures := ""
	for word in args:
		if word == "fretta":
			_warmup = 4
			_frames = 6
		elif word.begins_with("foto="):
			pictures = word.trim_prefix("foto=")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	get_window().size = SIZE
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	await _open()
	# The settings of the player must not change what is measured.
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = SIZE
	get_viewport().scaling_3d_scale = 1.0
	await get_tree().process_frame
	var report := {
		gpu = RenderingServer.get_video_adapter_name(),
		wanted = str(SIZE),
		drawn = str(get_viewport().get_texture().get_image().get_size()),
		scale_3d = get_viewport().scaling_3d_scale,
		views = {},
		run = {},
		video_mb = {before = _megabytes(Performance.RENDER_VIDEO_MEM_USED)},
		texture_mb = {before = _megabytes(Performance.RENDER_TEXTURE_MEM_USED)},
	}
	print("drawn ", report.drawn, " scale ", report.scale_3d)
	for title: String in VIEWS:
		await _stand(VIEWS[title])
		MinuteriaPiane.stendi(_world, _camera.global_position)
		for lap in LAPS:
			for on: bool in [false, true]:
				_switch(on)
				var found := await _measure()
				var state := "on" if on else "off"
				_keep(report.views, title, state, found)
				if lap == 0 and pictures != "":
					get_viewport().get_texture().get_image().save_png(pictures.path_join("%s_%s.png" % [title, state]))
				print(title, " ", lap, " ", state, " ", found)
	report.video_mb["with"] = _megabytes(Performance.RENDER_VIDEO_MEM_USED)
	report.texture_mb["with"] = _megabytes(Performance.RENDER_TEXTURE_MEM_USED)
	for lap in LAPS:
		for on: bool in [false, true]:
			var found := await _run(on)
			_keep(report.run, "strada", "on" if on else "off", found)
			print("run ", lap, " ", on, " ", found)
	report.video_mb["after_run"] = _megabytes(Performance.RENDER_VIDEO_MEM_USED)
	var file := FileAccess.open(args[0], FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	print("written ", args[0])
	get_tree().quit()


func _open() -> void:
	_camera.far = 4000.0
	_camera.fov = FOV
	add_child(_camera)
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_player = _world.player as Player
	_player.read_device_input = false
	for node in _player.find_children("*", "Camera3D", true, false):
		(node as Camera3D).current = false
	_camera.make_current()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	await get_tree().process_frame
	cycle.time_of_day = HOUR
	cycle.apply()


func _switch(on: bool) -> void:
	if _world.get_node_or_null(MinuteriaPiane.NOME) != null:
		MinuteriaPiane.accendi(_world, on)


func _stand(view: Dictionary) -> void:
	if view.has("eye"):
		var eye: Vector3 = view.eye
		var look: Vector3 = view.look
		# Wren stands a little aside, out of the picture but with her light and her shadow in the scene.
		_place(Vector2(eye.x, eye.z) + (Vector2(eye.x, eye.z) - Vector2(look.x, look.z)).normalized() * 2.0)
		await get_tree().physics_frame
		_camera.global_position = _above(eye)
		_camera.look_at(_above(look))
	else:
		_place(view.at)
		for i in 10:
			await get_tree().physics_frame
		_chase(view.yaw)


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)


func _place(at: Vector2) -> void:
	_player.input.move = Vector2.ZERO
	_player.velocity = Vector3.ZERO
	_player.global_position = Vector3(at.x, _world.height_at(at.x, at.y) + 0.05, at.y)


## The camera of the game: behind her, ten degrees down.
func _chase(yaw: float) -> void:
	var turn := Basis.from_euler(Vector3(deg_to_rad(-10.0), deg_to_rad(yaw), 0.0))
	_camera.global_transform = Transform3D(
		turn, _player.get_global_transform_interpolated().origin + Vector3.UP * PIVOT + turn.z * BEHIND
	)


func _measure() -> Dictionary:
	for i in _warmup:
		await get_tree().process_frame
	var frames: Array[float] = []
	var gpu: Array[float] = []
	for i in _frames:
		await _frame(frames, gpu)
	return _summary(frames, gpu)


func _frame(frames: Array[float], gpu: Array[float]) -> void:
	var from := Time.get_ticks_usec()
	await get_tree().process_frame
	frames.append((Time.get_ticks_usec() - from) / 1000.0)
	gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))


## Twenty metres at a run, the camera behind.
func _run(on: bool) -> Dictionary:
	_switch(on)
	_place(RUN_FROM)
	_chase(RUN_YAW)
	if on:
		MinuteriaPiane.stendi(_world, _camera.global_position)
	for i in _warmup:
		_chase(RUN_YAW)
		await get_tree().process_frame
	var here := _world.get_node_or_null(MinuteriaPiane.NOME) as MinuteriaPiane
	var swaps := here.scambi if here != null else 0
	var frames: Array[float] = []
	var gpu: Array[float] = []
	var bake := {}
	_player.camera_rig.yaw = deg_to_rad(RUN_YAW)
	var began := Time.get_ticks_msec()
	var gone := 0.0
	var seconds := 0.0
	while gone < RUN_METRES and seconds < (60.0 if _warmup < 10 else RUN_MOST_S):
		_player.input.move = Vector2(0, -1)
		_player.input.sprint = true
		_chase(RUN_YAW)
		await _frame(frames, gpu)
		if on and here.terreno.lavora() and not here.terreno.diario.is_empty():
			# Which piece of the new window went with the slowest frames.
			var piece: Dictionary = here.terreno.diario[-1]
			bake[piece.name] = [
				maxf(bake.get(piece.name, [0.0, 0])[0], frames[-1]), maxi(bake.get(piece.name, [0.0, 0])[1], piece.us)
			]
		gone = Vector2(_player.global_position.x, _player.global_position.z).distance_to(RUN_FROM)
		seconds = (Time.get_ticks_msec() - began) / 1000.0
	_player.input.move = Vector2.ZERO
	_player.input.sprint = false
	var result := _summary(frames, gpu)
	result["metres"] = snappedf(gone, 0.1)
	result["swaps"] = (here.scambi if here != null else 0) - swaps
	result["slowest_frame_ms_and_cpu_us_by_piece"] = bake
	return result


static func _keep(report: Dictionary, title: String, state: String, found: Dictionary) -> void:
	((report.get_or_add(title, {}) as Dictionary).get_or_add(state, []) as Array).append(found)


static func _megabytes(what: Performance.Monitor) -> int:
	return roundi(Performance.get_monitor(what) / 1048576.0)


static func _at(sorted: Array[float], share: float) -> float:
	return snappedf(sorted[int((sorted.size() - 1) * share)], 0.01)


## Median, 99th percentile and worst, in milliseconds: of the card and of the whole frame.
static func _summary(frames: Array[float], gpu: Array[float]) -> Dictionary:
	var a := frames.duplicate()
	var b := gpu.duplicate()
	a.sort()
	b.sort()
	return {
		"frames": a.size(),
		"gpu_median_ms": _at(b, 0.5), "gpu_p99_ms": _at(b, 0.99), "gpu_worst_ms": _at(b, 1.0),
		"frame_median_ms": _at(a, 0.5), "frame_p99_ms": _at(a, 0.99), "frame_worst_ms": _at(a, 1.0),
	}
