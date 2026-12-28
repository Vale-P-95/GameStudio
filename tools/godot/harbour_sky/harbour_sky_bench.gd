## What sky and weather of the new harbour cost on the real GPU, with Wren and her weapons in the
## scene: today's, before anything changes, so that every later step has its number to beat.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus \
##     res://tools/godot/harbour_sky/harbour_sky_bench.tscn -- <output folder> --size=2560x1440
## The size is that of the screen, drawn whole: scale, automatic graphics and v-sync saved by the
## player are set aside for the run. It stops with exit code 1, writing nothing, if the picture is
## not that large; it ends with 0 once harbour_sky_bench.json is written.
## Every view is measured in every weather, then without one of its parts: the difference is what
## the part costs. Writes harbour_sky_bench.json and a picture of every view in every weather.
## With --prova it only checks that every step runs, in a few frames: its numbers mean nothing.
## The measuring is that of the sea of the harbour.
extends "res://tools/godot/harbour_water_bench.gd"

## Godot does not know the class names of tools/: scripts are called by their path.
const HARBOUR := preload("res://tools/godot/harbour_sky/harbour_sky.gd")
## Eye and point looked at: much sky, the quay with its arches, the whole harbour from the sand.
const PLACES: Dictionary[String, Array] = {
	"cielo": [Vector3(25.5, 5.15, -6.6), Vector3(4.0, 13.0, 2.0)],
	"banchina": [Vector3(25.5, 5.15, -6.6), Vector3(-6.0, 6.6, -14.0)],
	"dalla_spiaggia": [Vector3(27.0, 1.7, 9.0), Vector3(12.0, 5.2, -14.0)],
}
## Hour, weather as as_the_game() of harbour_sky.gd takes it, parts hidden one at a time.
const WEATHERS: Dictionary[String, Array] = {
	"sereno": [13.0, {}, ["ombre_delle_nuvole"]],
	"tramonto": [18.4, {}, []],
	"coperto": [13.0, {"coperto": 0.7}, []],
	"pioggia":
	[
		13.0,
		{"coperto": 1.0, "pioggia": 1.0},
		["pioggia_che_cade", "veli", "schizzi", "bagnato", "gronde"]
	],
	"foschia": [13.0, {"coperto": 0.7, "foschia": 0.043}, []],
}

## A few frames instead of a measure, and nobody quits: for the tests, set before entering the tree.
var trial := false


func _ready() -> void:
	if trial:
		return
	var args := OS.get_cmdline_user_args()
	trial = "--prova" in args
	var size := _asked_size(args)
	_whole_picture(size)
	var folder := args[0] if args.size() > 0 else "user://harbour_sky_bench"
	var results := await run(folder, size)
	get_tree().quit(1 if results.is_empty() else 0)


## Measures everything, writes it in `folder` and returns it: nothing if the picture is not of
## `size`, when one is asked for.
func run(folder: String, size := Vector2i.ZERO) -> Dictionary:
	DirAccess.make_dir_recursive_absolute(folder)
	_port = (load(LEVEL) as PackedScene).instantiate()
	add_child(_port)
	for i in warmup:
		await get_tree().physics_frame
	# The first launch of the game asks for the presets, pausing it and covering the view.
	for asked: Node in get_tree().root.find_children("*", "PresetScreen", true, false):
		asked.queue_free()
	get_tree().paused = false
	_port.set_physics_process(false)
	(_port.get_node("Overlay") as CanvasLayer).visible = false
	_camera = Camera3D.new()
	_camera.fov = 62.0
	add_child(_camera)
	_camera.make_current()
	_screen = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_screen, true)
	_player().process_mode = Node.PROCESS_MODE_DISABLED
	if size != Vector2i.ZERO:
		_whole_picture(size)
		for i in 3:
			await get_tree().process_frame
		var drawn := get_viewport().get_texture().get_image().get_size()
		var scale := get_viewport().scaling_3d_scale
		if drawn != size or scale != 1.0:
			push_error("Asked for %s, drawn %s at %.2f" % [size, drawn, scale])
			return {}
	var results := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"driver": " ".join(OS.get_video_adapter_driver_info()),
		"picture": _picture() if size != Vector2i.ZERO else "",
		"views": {},
	}
	for title: String in PLACES:
		_camera.look_at_from_position(PLACES[title][0], PLACES[title][1])
		_stand_ahead()
		results["views"][title] = await _measure_view(folder.path_join(title))
		print(title, " ", results["views"][title])
	var file := FileAccess.open(folder.path_join("harbour_sky_bench.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(results, "  "))
	file.close()
	return results


## Wren in the picture, four steps ahead and with her feet on the ground, with what she carries.
func _stand_ahead() -> void:
	var ahead := -_camera.global_basis.z
	ahead.y = 0.0
	var at := _camera.global_position + ahead.normalized() * 4.0
	var down := PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 6.0)
	down.exclude = [_player().get_rid()]
	var hit := _camera.get_world_3d().direct_space_state.intersect_ray(down)
	_player().global_position = hit.get("position", at + Vector3.DOWN * 1.6)


func _measure_view(picture: String) -> Dictionary:
	var found := {}
	for weather: String in WEATHERS:
		var spec := WEATHERS[weather]
		HARBOUR.as_the_game(_port as NarrowsPorto, spec[0], spec[1])
		found[weather] = await _measure()
		# Without a screen, as in the tests, there is nothing to photograph.
		if DisplayServer.get_name() != "headless":
			var shot := get_viewport().get_texture().get_image()
			shot.save_jpg("%s_%s.jpg" % [picture, weather], 0.92)
		for named: String in spec[2]:
			var part := _part(named)
			part.visible = false
			found["%s_senza_%s" % [weather, named]] = await _measure()
			part.visible = true
	found["senza_cielo"] = await _measure_without_sky()
	return found


func _part(named: String) -> Node3D:
	if named == "ombre_delle_nuvole":
		return _port.get_node("CloudShadows") as Node3D
	if named == "pioggia_che_cade":
		return _port.get_node("RainWeather").get("_drops") as Node3D
	var rain := _port.get_node("Rain") as HarbourRain
	return {
		"bagnato": rain.coat,
		"gronde": rain.eaves,
		"veli": rain.curtains,
		"schizzi": rain.splashes,
	}[named]


func _measure() -> Dictionary:
	if not trial:
		return await super._measure()
	for i in 3:
		await get_tree().process_frame
	var one: Array[float] = [0.0, 0.0]
	return _said(one, one.duplicate())


## A clear noon with a flat colour in place of the sky and of its clouds.
func _measure_without_sky() -> Dictionary:
	var environment := (_port as NarrowsPorto).environment
	HARBOUR.as_the_game(_port as NarrowsPorto, 13.0, {})
	environment.background_mode = Environment.BG_COLOR
	var found := await _measure()
	environment.background_mode = Environment.BG_SKY
	return found
