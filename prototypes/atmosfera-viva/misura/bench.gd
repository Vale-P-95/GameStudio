# PROTOTYPE - NOT FOR PRODUCTION
extends Node
## Measures what LivingWater and the weather field cost: the same view with the feature on and
## off, alternated for three rounds. Run in a window, never headless:
## godot --path prototypes/atmosfera-viva --resolution 2560x1440 res://misura/bench.tscn -- out.json

const WATER_DEMO := preload("res://acqua/demo.tscn")
const WEATHER_DEMO := preload("res://meteo/demo.tscn")
const ROUNDS := 3
const WARMUP := 90
const SAMPLES := 300

var _report := {}


func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	await _water()
	await _weather()
	await RenderingServer.frame_post_draw
	var size := get_viewport().get_texture().get_image().get_size()
	_report["image_size"] = [size.x, size.y]
	_report["gpu"] = RenderingServer.get_video_adapter_name()
	var args := OS.get_cmdline_user_args()
	var path: String = args[0] if not args.is_empty() else "user://atmosfera_bench.json"
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(_report, "\t"))
	file.close()
	print(JSON.stringify(_report, "\t"))
	get_tree().quit()


func _water() -> void:
	var demo := WATER_DEMO.instantiate()
	add_child(demo)
	await _frames(30)
	var water: Node = demo.water
	for rain: bool in [false, true]:
		var label := "water_rain" if rain else "water_calm"
		demo._set_rain(rain)
		for turn in ROUNDS:
			for on: bool in [true, false]:
				demo._set_flat(not on)
				water.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
				var extra := await _measure(water if on else null)
				_add(label, on, extra)
	demo.queue_free()
	await _frames(3)


func _weather() -> void:
	var demo := WEATHER_DEMO.instantiate()
	add_child(demo)
	await _frames(30)
	var field: Node3D = demo.field
	var environment: Environment = demo._environment
	var living_sky := environment.sky
	# "Off" is a plain gradient sky: cheaper than the game's painted sky, so the difference
	# reported here is an upper bound.
	var plain := Sky.new()
	plain.sky_material = ProceduralSkyMaterial.new()
	plain.radiance_size = Sky.RADIANCE_SIZE_64
	for storm: bool in [false, true]:
		var label := "weather_storm" if storm else "weather_clear"
		field.restart()
		if storm:
			field.force_storm(Vector2(-1750.0, 0.0), 660.0, 3600.0)
		else:
			field.clear_sky(3600.0)
		for i in 6:
			field.advance(20.0)
			await _frames(1)
		for turn in ROUNDS:
			for on: bool in [true, false]:
				field.visible = on
				field.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
				environment.sky = living_sky if on else plain
				_add(label, on, await _measure(null))
		field.visible = true
		field.process_mode = Node.PROCESS_MODE_INHERIT
		environment.sky = living_sky
		_report[label]["rain_at_camera"] = field.rain_at(demo.camera.global_position)
	demo.queue_free()


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


## Mean, 95th percentile and worst frame time, plus the GPU time of the main viewport.
func _measure(water: Node) -> Dictionary:
	await _frames(WARMUP)
	var viewport := get_viewport().get_viewport_rid()
	var times: Array[float] = []
	var gpu := 0.0
	var compute := 0.0
	var last := Time.get_ticks_usec()
	for i in SAMPLES:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		times.append((now - last) / 1000.0)
		last = now
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		if water != null:
			compute += water.gpu_ms
	var total := 0.0
	for value in times:
		total += value
	times.sort()
	return {
		"frame_ms": total / SAMPLES,
		"frame_p95_ms": times[int(SAMPLES * 0.95)],
		"frame_max_ms": times[SAMPLES - 1],
		"viewport_gpu_ms": gpu / SAMPLES,
		"water_compute_ms": compute / SAMPLES,
	}


func _add(label: String, on: bool, sample: Dictionary) -> void:
	if not _report.has(label):
		_report[label] = {"on": [], "off": []}
	_report[label]["on" if on else "off"].append(sample)
	print(label, " ", "on" if on else "off", " ", sample)
