## Walks a camera in a straight line through a land, to catch what jumps into view and the
## flashes of light, and to measure the cost on the real GPU.
##
## Usage (windowed, Forward+):
##   godot --path . --resolution 1920x1080 --fixed-fps 60 --disable-vsync \
##     res://tools/godot/popin_walk.tscn -- <land> <x0> <z0> <x1> <z1> <out_dir> [film|bench] [noblend]
## `film` saves one frame every STEP and writes the change between frames: a pop or a flash is
## a frame that changes much more than its neighbours. `bench` only measures times and draws,
## and lists every slow frame with where its time went. `noblend` turns off the blend between
## shadow cascades, to compare.
extends Node

const LANDS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"hollow_plains": "res://src/levels/hollow_plains/hollow_plains_world.tscn",
}
## Running speed of Wren (m/s) and height of the eye over the ground (m).
const SPEED := 4.5
const EYE := 3.0
const STEP := 6
const WARMUP := 90
## A frame longer than this is written down (ms).
const SPIKE_MS := 20.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 6 or not LANDS.has(args[0]):
		printerr("usage: -- <land> <x0> <z0> <x1> <z1> <out_dir> [film|bench]")
		get_tree().quit(1)
		return
	var from := Vector2(float(args[1]), float(args[2]))
	var to := Vector2(float(args[3]), float(args[4]))
	var out: String = args[5]
	var film := args.size() < 7 or args[6] == "film"
	DirAccess.make_dir_recursive_absolute(out)
	var camera := Camera3D.new()
	camera.far = 4000.0
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(camera)
	camera.current = true
	var world: StillmereWorld = load(LANDS[args[0]]).instantiate()
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var way := (to - from).normalized()
	_stand(camera, world, from, way)
	for i in WARMUP:
		await get_tree().process_frame
	if args.has("noblend"):
		world.sun.directional_shadow_blend_splits = false
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var frames := int(from.distance_to(to) / SPEED * 60.0)
	var times: Array[float] = []
	var changes: Array = []
	var before: Image
	var draws := 0
	var spikes: Array = []
	var last := Time.get_ticks_usec()
	var compiled := _pipelines()
	for frame in frames:
		_stand(camera, world, from + way * SPEED * frame / 60.0, way)
		await RenderingServer.frame_post_draw
		times.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		draws = maxi(
			draws,
			RenderingServer.get_rendering_info(
				RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
			)
		)
		var now := Time.get_ticks_usec()
		var wall := (now - last) / 1000.0
		last = now
		var built := _pipelines()
		if not film and wall > SPIKE_MS:
			(
				spikes
				. append(
					{
						"frame": frame,
						"at": [snappedf(camera.position.x, 0.1), snappedf(camera.position.z, 0.1)],
						"wall_ms": snappedf(wall, 0.01),
						"gpu_ms": snappedf(times[-1], 0.01),
						"cpu_render_ms":
						snappedf(RenderingServer.viewport_get_measured_render_time_cpu(rid), 0.01),
						"process_ms":
						snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.01),
						"pipelines_built": built - compiled,
					}
				)
			)
		compiled = built
		if film and frame % STEP == 0:
			var shot := get_viewport().get_texture().get_image()
			shot.save_jpg("%s/f%05d.jpg" % [out, frame], 0.85)
			shot.resize(160, 90, Image.INTERPOLATE_BILINEAR)
			if before != null:
				changes.append([frame, _change(before, shot)])
			before = shot
	times.sort()
	var total := 0.0
	for t in times:
		total += t
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"gpu_ms_mean": snappedf(total / times.size(), 0.01),
		"gpu_ms_p99": snappedf(times[int(times.size() * 0.99)], 0.01),
		"draw_calls_max": draws,
		"changes": changes,
		"spikes": spikes,
	}
	var file := FileAccess.open("%s/report.json" % out, FileAccess.WRITE)
	file.store_string(JSON.stringify(report))
	file.close()
	print(
		(
			"popin_walk %s: GPU %.2f ms, p99 %.2f ms, draws %d"
			% [args[0], report["gpu_ms_mean"], report["gpu_ms_p99"], draws]
		)
	)
	get_tree().quit()


func _stand(camera: Camera3D, world: StillmereWorld, at: Vector2, way: Vector2) -> void:
	var height := world.height_at(at.x, at.y)
	if world.layout.has_water():
		height = maxf(height, world.layout.water_level())
	camera.global_position = Vector3(at.x, height + EYE, at.y)
	camera.look_at(camera.global_position + Vector3(way.x, -0.08, way.y), Vector3.UP)


## Render pipelines built so far: a jump means a shader met for the first time.
func _pipelines() -> int:
	var total := 0
	for monitor in [
		Performance.PIPELINE_COMPILATIONS_CANVAS,
		Performance.PIPELINE_COMPILATIONS_MESH,
		Performance.PIPELINE_COMPILATIONS_SURFACE,
		Performance.PIPELINE_COMPILATIONS_DRAW,
		Performance.PIPELINE_COMPILATIONS_SPECIALIZATION,
	]:
		total += int(Performance.get_monitor(monitor))
	return total


## Mean absolute difference of two small pictures, 0 to 1.
func _change(a: Image, b: Image) -> float:
	var sum := 0.0
	for y in a.get_height():
		for x in a.get_width():
			var p := a.get_pixel(x, y)
			var q := b.get_pixel(x, y)
			sum += absf(p.r - q.r) + absf(p.g - q.g) + absf(p.b - q.b)
	return snappedf(sum / (a.get_width() * a.get_height() * 3.0), 0.0001)
