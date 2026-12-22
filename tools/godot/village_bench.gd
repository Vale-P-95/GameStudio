## Measures the frame time of the Hollow Plains village on real hardware, view by view, with the
## village kit shown and hidden: the difference is what the kit costs.
##
## Usage: godot --path . --resolution 1920x1080 res://tools/godot/village_bench.tscn -- <out.json>
## Do not run it on software rendering: the numbers mean nothing there.
extends Node

const Shots := preload("res://tools/godot/hollow_plains_shots.gd")
const WANTED: Array[String] = [
	"borgo",
	"borgo_scala",
	"borgo_alto",
	"borgo_corte",
	"piazza",
	"piazza_alto",
	"cortile",
	"cortile_alto",
	"vicolo_est",
	"aia",
	"aia_alto",
	"porta",
	"panorama",
]
const WARMUP_FRAMES := 90
const MEASURED_FRAMES := 240
## Walk through the hamlet, to catch the hitches a still view does not show.
const WALK_FROM := Vector3(-381.0, 1.8, -338.0)
const WALK_TO := Vector3(-428.0, 1.8, -372.0)
const WALK_SECONDS := 12.0

var _world: HollowPlainsWorld
var _camera: Camera3D


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_path := args[0] if args.size() > 0 else "user://village_bench.json"
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_camera = Camera3D.new()
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_world.apply_preset("plains_noon")
	var kit := get_tree().root.find_children("*", "KitBuilding", true, false)
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"renderer": RenderingServer.get_current_rendering_method(),
		"size": str(get_viewport().get_visible_rect().size),
		"kit_buildings": kit.size(),
		"views": {},
	}
	for view_name in WANTED:
		var view: Array = Shots.VIEWS[view_name]
		_camera.fov = view[2]
		_camera.global_position = _above(view[0])
		_camera.look_at(_above(view[1]))
		_show(kit, true)
		var shown := await _measure()
		_show(kit, false)
		var hidden := await _measure()
		report["views"][view_name] = {"kit": shown, "without_kit": hidden}
		print(view_name, " ", shown, " | without kit ", hidden)
	_show(kit, true)
	report["walk"] = await _walk()
	print("walk ", report["walk"])
	report["video_mb"] = roundi(
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0
	)
	var file := FileAccess.open(out_path, FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	print("written ", out_path)
	get_tree().quit()


func _show(nodes: Array[Node], on: bool) -> void:
	for node in nodes:
		(node as Node3D).visible = on


func _measure() -> Dictionary:
	for i in WARMUP_FRAMES:
		await get_tree().process_frame
	var times: Array[float] = []
	var gpu := 0.0
	var cpu := 0.0
	var viewport := get_viewport().get_viewport_rid()
	for i in MEASURED_FRAMES:
		var from := Time.get_ticks_usec()
		await get_tree().process_frame
		times.append((Time.get_ticks_usec() - from) / 1000.0)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(viewport)
	var result := _summary(times)
	result["gpu_ms"] = snappedf(gpu / MEASURED_FRAMES, 0.01)
	result["render_cpu_ms"] = snappedf(cpu / MEASURED_FRAMES, 0.01)
	result["draws"] = RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
	)
	result["triangles"] = RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
	)
	return result


func _walk() -> Dictionary:
	var times: Array[float] = []
	var start := Time.get_ticks_usec()
	var last := start
	_camera.fov = 70.0
	while last - start < WALK_SECONDS * 1000000.0:
		var at := WALK_FROM.lerp(WALK_TO, (last - start) / (WALK_SECONDS * 1000000.0))
		_camera.global_position = _above(at)
		_camera.look_at(_camera.global_position + (WALK_TO - WALK_FROM))
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		times.append((now - last) / 1000.0)
		last = now
	return _summary(times)


## Mean, 99th percentile and worst frame, in milliseconds.
func _summary(times: Array[float]) -> Dictionary:
	var sorted := times.duplicate()
	sorted.sort()
	var total := 0.0
	for value in sorted:
		total += value
	return {
		"mean_ms": snappedf(total / sorted.size(), 0.01),
		"p99_ms": snappedf(sorted[int((sorted.size() - 1) * 0.99)], 0.01),
		"worst_ms": snappedf(sorted[-1], 0.01),
	}


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)
