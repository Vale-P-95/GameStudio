## What the sea of the new harbour costs on the real GPU, with Wren and her weapons in the scene.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/harbour_water_bench.tscn -- <output folder> [--brief]
## Every view is measured with the sea hidden, whole, and whole but for one of its parts: the
## difference is what the sea, or the part, costs. Then Wren walks through the water. Takes about
## three minutes. Writes harbour_water_bench.json and a picture of every view. --brief leaves the
## parts out: it also runs with an older sea that does not have them, to compare before and after.
##
## To film her walk instead, by day and at dusk:
##   godot --path . --resolution 1920x1080 --fixed-fps 60 --write-movie walk.avi \
##     res://tools/godot/harbour_water_bench.tscn -- <output folder> --film
## tools/godot/harbour_water_bench.py does it all, before and after. --quick only proves
## that it gets to the end: its numbers say nothing.
extends Node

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
	_port = (load(LEVEL) as PackedScene).instantiate()
	add_child(_port)
	for i in warmup:
		await get_tree().process_frame
	# Falling into the deep brings her back to the shore: not in the middle of a measure.
	_port.set_physics_process(false)
	(_port.get_node("Overlay") as CanvasLayer).visible = false
	_sea = _port.get_node("Sea") as HarbourSea
	_camera = Camera3D.new()
	_camera.fov = 55.0
	add_child(_camera)
	_camera.make_current()
	_screen = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_screen, true)
	if "--film" in args:
		for light in LIGHTS:
			_port.call("show_light", light)
			await _walk(light == LIGHTS[-1])
	else:
		await _measure_all(folder, "--brief" in args)
	get_tree().quit()


func _measure_all(folder: String, brief: bool) -> void:
	var results := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"resolution": str(get_viewport().get_texture().get_size()),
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
	while not wade.is_over() and Engine.get_physics_frames() - start < longest:
		wade.step()
		var at := wren.get_global_transform_interpolated().origin
		_camera.look_at_from_position(at + beside, at + aim)
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(_screen))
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
