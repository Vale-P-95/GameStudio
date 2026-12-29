## What the sea of the new harbour costs on the real GPU, with Wren and her weapons in the scene.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus \
##     res://tools/godot/harbour_water_bench.tscn -- <output folder> --size=2560x1440 [--brief]
## The size is that of the screen, drawn whole: a saved lower scale, the automatic graphics and
## v-sync are set aside for the run, and it stops with an error if the picture is not that large.
## Every view is measured with the sea hidden, whole, and whole but for one of its parts: the
## difference is what the sea, or the part, costs. Then Wren walks through the water. Takes about
## three minutes. Writes harbour_water_bench.json and a picture of every view. --brief leaves the
## parts out: it also runs with an older sea that does not have them, to compare before and after.
##
## To film her walk instead, by day and at dusk:
##   godot --path . --fixed-fps 60 --write-movie walk.avi \
##     res://tools/godot/harbour_water_bench.tscn -- <output folder> --size=2560x1440 --film
## A film is as large as the window of the project: the size goes in an override.cfg as well.
## tools/godot/harbour_water_bench.py does it all, before and after. --quick only proves
## that it gets to the end: its numbers say nothing.
extends Node

const CardRest := preload("res://tools/godot/card_rest.gd")
const WADE := preload("res://tools/godot/harbour_wade.gd")
const WET_COAT := "res://assets/art/shaders/harbour_wet_coat.gdshader"
## Room for things afloat in the shader, as HarbourSea.MAX_FLOATS.
const MAX_FLOATS := 4
## She should be through well before this (s).
const LONGEST_WALK := 40.0
const LEVEL := "res://src/levels/narrows_porto/narrows_porto.tscn"
const GREY := preload("res://src/levels/narrows_porto/greybox.gdshader")
const MB := 1048576.0
const LIGHTS: Array[String] = ["narrows_noon", "narrows_dusk"]
## Eye and point looked at.
const VIEWS: Dictionary[String, Array] = {
	"mare_aperto": [Vector3(-11.0, 1.6, -24.0), Vector3(-20.0, 0.6, -46.0)],
	"riva_e_torre": [Vector3(-14.0, 1.8, 6.0), Vector3(-2.0, 0.0, -8.0)],
	"spiaggia_bagnata": [Vector3(-5.0, 1.2, 13.0), Vector3(-8.5, -0.3, 11.0)],
	"acqua_da_vicino": [Vector3(-10.5, 1.4, -17.0), Vector3(-6.0, -0.2, -13.0)],
}
## What changes on the water in each case.
const CASES: Dictionary[String, Dictionary] = {
	"mare_nascosto": {},
	"mare_intero": {},
	"senza_riflessi": {"reflections": 0.0},
	"senza_onde_ai_muri": {"lapping": 0.0, "edge_side": 0.0},
	"senza_luce_sul_fondo": {"caustics": 0.0},
	"senza_bagnato": {},
	"con_pioggia": {"rain": 1.0},
	"con_un_barile": {},
}

## Frames let go before a measure, and frames measured.
var warmup := 40
var measured := 120

var _port: Node3D
var _sea: HarbourSea
var _camera: Camera3D
var _screen: RID


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0] if args.size() > 0 else "user://harbour_water_bench"
	DirAccess.make_dir_recursive_absolute(folder)
	if "--quick" in args:
		warmup = 2
		measured = 4
	var size := _asked_size(args)
	_whole_picture(size)
	_port = (load(LEVEL) as PackedScene).instantiate()
	add_child(_port)
	(_port.get_node("Overlay") as CanvasLayer).visible = false
	for i in warmup:
		await get_tree().process_frame
	# The first launch of the game asks for the presets, pausing it and covering the view.
	for asked: Node in get_tree().root.find_children("*", "PresetScreen", true, false):
		asked.queue_free()
	get_tree().paused = false
	# Falling into the deep brings her back to the shore: not in the middle of a measure.
	_port.set_physics_process(false)
	_sea = _port.get_node("Sea") as HarbourSea
	_camera = Camera3D.new()
	_camera.fov = 55.0
	add_child(_camera)
	_camera.make_current()
	_screen = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_screen, true)
	_whole_picture(size)
	for i in 3:
		await get_tree().process_frame
	var drawn := get_viewport().get_texture().get_image().get_size()
	if drawn != size or get_viewport().scaling_3d_scale != 1.0:
		push_error(
			"Asked for %s, drawn %s at %.2f" % [size, drawn, get_viewport().scaling_3d_scale]
		)
		get_tree().quit(1)
		return
	if "--film" in args:
		for light in LIGHTS:
			_port.call("show_light", light)
			await _walk(light == LIGHTS[-1])
	else:
		await _measure_all(folder, "--brief" in args)
	get_tree().quit()


func _asked_size(args: PackedStringArray) -> Vector2i:
	for arg in args:
		if arg.begins_with("--size="):
			var sides := arg.trim_prefix("--size=").split_floats("x")
			return Vector2i(int(sides[0]), int(sides[1]))
	return DisplayServer.screen_get_size()


## The best picture, drawn at the size of the window, whatever the player has saved. Nothing of
## this is saved.
func _whole_picture(size: Vector2i) -> void:
	var graphics := GameSession.graphics
	graphics.auto = false
	graphics.quality = GraphicsSettings.Quality.HIGH
	graphics.render_scale = 0
	graphics.upscaler = GraphicsSettings.Upscaler.SHARP
	graphics.antialiasing = 1
	graphics.apply_picture(get_viewport(), _port)
	if Engine.get_write_movie_path() != "":
		return
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var window := get_window()
	window.mode = Window.MODE_WINDOWED
	window.borderless = true
	for i in DisplayServer.get_screen_count():
		if DisplayServer.screen_get_size(i) == size:
			window.current_screen = i
	window.size = size
	window.position = DisplayServer.screen_get_position(window.current_screen)


func _measure_all(folder: String, brief: bool) -> void:
	var results := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"picture": _picture(),
		"views": {},
		"walk": {},
	}
	for light in LIGHTS:
		_port.call("show_light", light)
		_player().process_mode = Node.PROCESS_MODE_DISABLED
		for title: String in VIEWS:
			_camera.look_at_from_position(VIEWS[title][0], VIEWS[title][1])
			var found := {}
			for case: String in CASES:
				if brief and not case in ["mare_nascosto", "mare_intero"]:
					continue
				found[case] = await _measure_case(case)
				if case == "mare_intero":
					get_viewport().get_texture().get_image().save_jpg(
						"%s/%s_%s.jpg" % [folder, light, title], 0.92
					)
			results["views"]["%s_%s" % [light, title]] = found
			print(light, " ", title, " ", found)
		results["walk"][light] = await _walk(false)
		print(light, " walk ", results["walk"][light])
	var file := FileAccess.open(folder.path_join("harbour_water_bench.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(results, "  "))
	file.close()


## What the numbers stand for: size on screen, share of it drawn, quality.
func _picture() -> String:
	var drawn := get_viewport().get_texture().get_image().get_size()
	var graphics := GameSession.graphics
	return (
		"%d x %d, scala 3D %d%%, qualita' %s, MSAA %dx, v-sync %s"
		% [
			drawn.x,
			drawn.y,
			roundi(get_viewport().scaling_3d_scale * 100.0),
			GraphicsSettings.Quality.keys()[graphics.effective_quality()],
			1 << get_viewport().msaa_3d,
			DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED
		]
	)


func _player() -> Player:
	return _port.get("player") as Player


## Sends Wren through the water with the camera beside her, `close` to her legs or all of her in the
## picture, and returns what it cost.
func _walk(close: bool) -> Dictionary:
	var wren := _player()
	wren.process_mode = Node.PROCESS_MODE_INHERIT
	var wade: RefCounted = WADE.new(wren)
	var beside := Vector3(1.6, 0.75, 2.2) if close else Vector3(2.4, 1.3, 4.0)
	var aim := Vector3.UP * (0.35 if close else 0.8)
	var gpu: Array[float] = []
	var frames: Array[float] = []
	var last := Time.get_ticks_usec()
	var start := Engine.get_physics_frames()
	var longest := int(LONGEST_WALK * Engine.physics_ticks_per_second)
	# By ticks and not by frames, or a slow machine would have her miss the corners.
	get_tree().physics_frame.connect(wade.step)
	while not wade.is_over() and Engine.get_physics_frames() - start < longest:
		var at := wren.get_global_transform_interpolated().origin
		_camera.look_at_from_position(at + beside, at + aim)
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(_screen))
	get_tree().physics_frame.disconnect(wade.step)
	wren.input.move = Vector2.ZERO
	var found := _said(gpu, frames)
	found["arrived"] = wade.is_over()
	return found


## Measures one of CASES and puts the water back as it was. The sea itself says `rain` and the
## things afloat at every frame: for those two it stands still.
func _measure_case(case: String) -> Dictionary:
	var sea := _sea
	var paint := sea.water.material_override as ShaderMaterial
	sea.water.visible = case != "mare_nascosto"
	sea.set_process(not (case in ["con_pioggia", "con_un_barile"]))
	var before := {}
	for title: String in CASES[case]:
		before[title] = paint.get_shader_parameter(title)
		paint.set_shader_parameter(title, CASES[case][title])
	if case == "con_un_barile":
		var one := PackedVector4Array([Vector4(-7.5, -14.5, 0.3, 0.2)])
		one.resize(MAX_FLOATS)
		paint.set_shader_parameter(&"floats", one)
		paint.set_shader_parameter(&"float_count", 1)
	if case == "senza_bagnato":
		_dry(sea.get_parent(), true)
	var found := await _measure()
	if case == "senza_bagnato":
		_dry(sea.get_parent(), false)
	sea.set_process(true)
	paint.set_shader_parameter(&"float_count", 0)
	for title: String in before:
		paint.set_shader_parameter(title, before[title])
	return found


## Takes the wet away from sand and stone, or gives it back.
func _dry(root: Node, dry: bool) -> void:
	var coat := load(WET_COAT) as Shader
	for piece: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for material: Material in [piece.material_override, piece.material_overlay]:
			var paint := material as ShaderMaterial
			if paint != null and paint.shader in [GREY, coat]:
				paint.set_shader_parameter(&"drying", Vector2.ZERO if dry else null)


func _measure() -> Dictionary:
	await CardRest.rest(get_tree())
	for i in warmup:
		await get_tree().process_frame
	var gpu: Array[float] = []
	var frames: Array[float] = []
	var last := Time.get_ticks_usec()
	for i in measured:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(_screen))
	return _said(gpu, frames)


func _said(gpu: Array[float], frames: Array[float]) -> Dictionary:
	gpu.sort()
	frames.sort()
	return {
		"gpu_ms": snappedf(gpu[gpu.size() / 2], 0.01),
		"gpu_high_ms": snappedf(gpu[int(gpu.size() * 0.95)], 0.01),
		"worst_ms": snappedf(frames[int(frames.size() * 0.99) - 1], 0.01),
		"video_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB, 0.1),
	}
