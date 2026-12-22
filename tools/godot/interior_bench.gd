## Frame time of the furnished interiors on the real GPU, with a picture of every view.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/interior_bench.tscn -- <output folder> [room ...]
## Without room names it measures every room. Four views per room, one from each quarter, looking
## at the centre. Writes interior_bench.json: GPU ms, mean and worst (99%) frame, draw calls.
extends Node

const WARMUP := 60
const FRAMES := 180


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0] if args.size() > 0 else "user://interior_bench"
	DirAccess.make_dir_recursive_absolute(folder)
	var data := InteriorRoom.load_data()
	var viewport_rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport_rid, true)
	var results := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"resolution": str(get_viewport().get_visible_rect().size),
		"rooms": {},
	}
	for id in InteriorRoom.room_ids(data):
		if args.size() > 1 and not args.slice(1).has(String(id)):
			continue
		var room := InteriorRoom.new()
		add_child(room)
		room.build(id, data)
		var camera := Camera3D.new()
		camera.fov = 68.0
		camera.near = 0.05
		add_child(camera)
		camera.make_current()
		var size: Array = data["rooms"][String(id)]["size"]
		var views := {}
		for quarter in 4:
			var angle := PI * (0.25 + 0.5 * quarter)
			var spot := (
				Vector3(cos(angle) * float(size[0]), 0.0, sin(angle) * float(size[1])) * 0.42
			)
			camera.position = spot + Vector3.UP * 1.65
			camera.look_at(-spot * 0.6 + Vector3.UP * 1.05)
			var view := await _measure(viewport_rid)
			views["view%d" % quarter] = view
			print(id, " ", quarter, " ", view)
			var picture := get_viewport().get_texture().get_image()
			picture.save_jpg("%s/%s_%d.jpg" % [folder, id, quarter], 0.92)
		results["rooms"][String(id)] = views
		room.queue_free()
		camera.queue_free()
		await get_tree().process_frame
	var file := FileAccess.open(folder.path_join("interior_bench.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(results, "  "))
	file.close()
	get_tree().quit()


func _measure(viewport_rid: RID) -> Dictionary:
	for i in WARMUP:
		await get_tree().process_frame
	var gpu := 0.0
	var frames: Array[float] = []
	var last := Time.get_ticks_usec()
	for i in FRAMES:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(viewport_rid)
	frames.sort()
	var total := 0.0
	for ms in frames:
		total += ms
	return {
		"gpu_ms": snappedf(gpu / FRAMES, 0.01),
		"frame_ms": snappedf(total / FRAMES, 0.01),
		"worst_ms": snappedf(frames[int(FRAMES * 0.99) - 1], 0.01),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"triangles": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
	}
