## Walks a camera in a straight line through a land, to catch what jumps into view and the
## flashes of light, and to measure the cost on the real GPU.
##
## Usage (windowed, Forward+):
##   godot --path . --resolution 1920x1080 --fixed-fps 60 --disable-vsync \
##     res://tools/godot/popin_walk.tscn -- <land> <x0> <z0> <x1> <z1> <out> [film|bench|flicker]
##     [blend] [noclouds] [noshadow] [stillsun] [speed=<m/s>] [hour=<0-24>]
## `film` saves one frame every STEP and writes the change between frames: a pop or a flash is
## a frame that changes much more than its neighbours. `bench` only measures times and draws,
## and lists every slow frame with where its time went. `flicker` looks at every frame for
## spots that brighten or darken and come straight back, and saves the worst three in a row.
## The other words change one thing at a time, to find the cause.
extends Node

const LANDS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"hollow_plains": "res://src/levels/hollow_plains/hollow_plains_world.tscn",
	"eight_vales": "res://src/levels/eight_vales/eight_vales_world.tscn",
	"floe": "res://src/levels/floe/floe_world.tscn",
}
## Running speed of Wren (m/s) and height of the eye over the ground (m).
const SPEED := 4.5
const EYE := 3.0
const STEP := 6
const WARMUP := 90
## A frame longer than this is written down (ms).
const SPIKE_MS := 20.0
## A spot flickers when its light leaves both neighbour frames by more than this (0 to 1).
const FLICKER := 0.04
const SAVED_FLICKERS := 6


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 6 or not LANDS.has(args[0]):
		printerr("usage: -- <land> <x0> <z0> <x1> <z1> <out> [film|bench]")
		get_tree().quit(1)
		return
	var from := Vector2(float(args[1]), float(args[2]))
	var to := Vector2(float(args[3]), float(args[4]))
	var out: String = args[5]
	var film := args.size() < 7 or args[6] == "film"
	var flicker := args.has("flicker")
	var speed := SPEED
	var hour := -1.0
	for word in args:
		if word.begins_with("speed="):
			speed = float(word.trim_prefix("speed="))
		elif word.begins_with("hour="):
			hour = float(word.trim_prefix("hour="))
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
	if args.has("blend"):
		world.sun.directional_shadow_blend_splits = true
	if args.has("noshadow"):
		world.sun.shadow_enabled = false
	if args.has("noclouds"):
		for node in world.find_children("*", "CloudShadows", true, false):
			node.free()
	if args.has("stillsun"):
		for node in world.find_children("*", "DayNightCycle", true, false):
			node.set("day_minutes", 0.0)
	if hour >= 0.0:
		for node in world.find_children("*", "DayNightCycle", true, false):
			node.set("time_of_day", hour)
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var frames := int(from.distance_to(to) / speed * 60.0)
	var times: Array[float] = []
	var changes: Array = []
	var before: Image
	var recent: Array[Image] = []
	var flickers: Array = []
	var saved: Array = []
	var draws := 0
	var spikes: Array = []
	var last := Time.get_ticks_usec()
	var compiled := _pipelines()
	var before_counts := _counts()
	for frame in frames:
		_stand(camera, world, from + way * speed * frame / 60.0, way)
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
		var counts := _counts()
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
						"setup_cpu_ms": snappedf(RenderingServer.get_frame_setup_time_cpu(), 0.01),
						"physics_ms":
						snappedf(
							Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, 0.01
						),
						"new_nodes": counts[0] - before_counts[0],
						"new_resources": counts[1] - before_counts[1],
						"new_memory_kb": (counts[2] - before_counts[2]) / 1024,
						"new_video_kb": (counts[3] - before_counts[3]) / 1024,
					}
				)
			)
		compiled = built
		before_counts = counts
		if flicker:
			recent.append(get_viewport().get_texture().get_image())
			if recent.size() > 3:
				recent.pop_front()
			if recent.size() == 3:
				var spots := _flicker(recent)
				flickers.append([frame - 1, spots])
				if spots > 0:
					_keep(saved, spots, frame - 1, recent)
		if film and frame % STEP == 0:
			var shot := get_viewport().get_texture().get_image()
			shot.save_jpg("%s/f%05d.jpg" % [out, frame], 0.85)
			shot.resize(160, 90, Image.INTERPOLATE_BILINEAR)
			if before != null:
				changes.append([frame, _change(before, shot)])
			before = shot
	for entry in saved:
		for i in 3:
			(entry[2][i] as Image).save_jpg("%s/flick%05d_%d.jpg" % [out, entry[1], i], 0.9)
	times.sort()
	var total := 0.0
	for t in times:
		total += t
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		# The true size of the picture: get_visible_rect() gives the canvas, not the window.
		"size": str(get_viewport().get_texture().get_image().get_size()),
		"gpu_ms_mean": snappedf(total / times.size(), 0.01),
		"gpu_ms_p99": snappedf(times[int(times.size() * 0.99)], 0.01),
		"draw_calls_max": draws,
		"changes": changes,
		"flickers": flickers,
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
	# The ground is stepped: average around the spot, or the camera drops and looks like a flash.
	var height := 0.0
	for i in range(-4, 5):
		var near := at + way * i * 0.5
		height += world.height_at(near.x, near.y)
	height /= 9.0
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


## What grew since the frame before tells what a slow frame was doing: nodes, resources,
## memory and video memory.
func _counts() -> Array[int]:
	var counts: Array[int] = []
	for monitor in [
		Performance.OBJECT_NODE_COUNT,
		Performance.OBJECT_RESOURCE_COUNT,
		Performance.MEMORY_STATIC,
		Performance.RENDER_VIDEO_MEM_USED,
	]:
		counts.append(int(Performance.get_monitor(monitor)))
	return counts


## Mean absolute difference of two small pictures, 0 to 1.
func _change(a: Image, b: Image) -> float:
	var sum := 0.0
	for y in a.get_height():
		for x in a.get_width():
			var p := a.get_pixel(x, y)
			var q := b.get_pixel(x, y)
			sum += absf(p.r - q.r) + absf(p.g - q.g) + absf(p.b - q.b)
	return snappedf(sum / (a.get_width() * a.get_height() * 3.0), 0.0001)


## Spots of the middle picture that are brighter (or darker) than both the one before and the
## one after: motion changes a spot in one direction, a flash goes and comes back.
func _flicker(three: Array[Image]) -> int:
	var small: Array[Image] = []
	for shot in three:
		var copy: Image = shot.duplicate()
		copy.resize(96, 54, Image.INTERPOLATE_BILINEAR)
		small.append(copy)
	var spots := 0
	for y in 54:
		for x in 96:
			var a := small[0].get_pixel(x, y).get_luminance()
			var b := small[1].get_pixel(x, y).get_luminance()
			var c := small[2].get_pixel(x, y).get_luminance()
			if minf(absf(b - a), absf(b - c)) > FLICKER and (b - a) * (b - c) > 0.0:
				spots += 1
	return spots


## Keeps the few worst moments, as [spots, frame, the three pictures].
func _keep(saved: Array, spots: int, frame: int, three: Array[Image]) -> void:
	saved.append([spots, frame, three.duplicate()])
	saved.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	if saved.size() > SAVED_FLICKERS:
		saved.pop_back()
