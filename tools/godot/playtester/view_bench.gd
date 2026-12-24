## Measures the named views of a land (those of tools/godot/<land>_shots.gd), standing still, with
## Wren in the scene: card times, draws, video memory and a photo. `compare_views.gd` starts it
## for two copies of the game and gives the verdict.
##
## Usage: godot --path . --resolution 1920x1080 --disable-vsync \
##   res://tools/godot/playtester/view_bench.tscn -- <land> <out folder> [size=<w>x<h>] [view,...]
extends Node

const Stage := preload("res://tools/godot/playtester/stage.gd")
const Photographer := preload("res://tools/godot/playtester/photographer.gd")

const WARM_UP := 60
## Real minutes after which something has gone wrong and the window closes by itself.
const LIMIT_MINUTES := 15.0
const MEASURED := 180
## Frames on a software card, where the numbers mean nothing: only to try the tool.
const DRAFT_FRAMES := 2

var _world: StillmereWorld


func _ready() -> void:
	var words := OS.get_cmdline_user_args()
	if words.size() < 2:
		printerr("usage: -- <land> <out folder> [view,view...]")
		get_tree().quit(1)
		return
	var land := words[0]
	var views: Dictionary = load("res://tools/godot/%s_shots.gd" % land).get(&"VIEWS")
	var wanted: Array = views.keys()
	var window_size := ""
	for word in words.slice(2):
		if word.begins_with("size="):
			window_size = word.trim_prefix("size=")
		else:
			wanted = Array(word.split(",", false))
	# A view that only the branch has is left out here: the comparison calls it new.
	for view_name: String in wanted.duplicate():
		if not views.has(view_name):
			printerr("view_bench: no view %s in %s" % [view_name, land])
			wanted.erase(view_name)
	if wanted.is_empty():
		get_tree().quit(1)
		return
	DirAccess.make_dir_recursive_absolute(words[1])
	GameSession.save_service = SaveService.new("user://playtester")
	Stage.prepare(get_window(), window_size)
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	if Photographer.is_software():
		RenderingServer.render_loop_enabled = false
		PipelineWarmup.set_process(false)
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	for host in get_tree().root.find_children("*", "PhantomCameraHost", true, false):
		host.process_mode = Node.PROCESS_MODE_DISABLED
	if Photographer.is_software():
		Photographer.new(_world).make_draft(camera)
	var out := {}
	var size := Vector2i.ZERO
	for view_name: String in wanted:
		out[view_name] = await _measure(camera, views[view_name], rid)
		var picture := get_viewport().get_texture().get_image()
		# The true size: the texture of the window answers with that of the canvas.
		size = picture.get_size()
		picture.save_png("%s/%s.png" % [words[1], view_name])
	var file := FileAccess.open("%s/views.json" % words[1], FileAccess.WRITE)
	(
		file
		. store_string(
			(
				JSON
				. stringify(
					{
						"land": land,
						"card": RenderingServer.get_video_adapter_name(),
						"size": [size.x, size.y],
						"views": out,
					}
				)
			)
		)
	)
	file.close()
	get_tree().quit()


func _process(_delta: float) -> void:
	if Time.get_ticks_msec() > LIMIT_MINUTES * 60000.0:
		printerr("view_bench: out of time")
		get_tree().quit(1)


## Every view sets its own light and hour: nothing of the view before stays on.
func _measure(camera: Camera3D, view: Array, rid: RID) -> Dictionary:
	await _set_light(String(view[3]))
	camera.fov = view[2]
	camera.global_position = view[0]
	var up := Vector3.UP
	if absf((view[1] - view[0]).normalized().dot(up)) > 0.99:
		up = Vector3.FORWARD
	camera.look_at(view[1], up)
	camera.make_current()
	var draft := Photographer.is_software()
	var measured := DRAFT_FRAMES if draft else MEASURED
	for i in DRAFT_FRAMES if draft else WARM_UP:
		await RenderingServer.frame_post_draw
	var gpu := PackedFloat32Array()
	var began := Time.get_ticks_usec()
	for i in measured:
		await RenderingServer.frame_post_draw
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
	var wall := (Time.get_ticks_usec() - began) / 1000.0 / measured
	gpu.sort()
	var sum := 0.0
	for ms in gpu:
		sum += ms
	return {
		"gpu": snappedf(sum / measured, 0.01),
		"gpu_p95": snappedf(gpu[int(measured * 0.95)], 0.01),
		"frame": snappedf(wall, 0.01),
		"draws": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"video_gb":
		snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1073741824.0, 0.01),
	}


## `light` is the name of a preset, or an hour of the day cycle ("9.5"), as in the shots.
func _set_light(light: String) -> void:
	var cycle := _world.find_child("DayNightCycle", true, false) as DayNightCycle
	if cycle != null:
		cycle.holding = false
		cycle.day_minutes = 0.0
		# Two views with the same preset: without this the second keeps the hour of the first.
		cycle._seen_preset = ""
	var by_hour := light.is_valid_float()
	_world.apply_preset(_world.start_preset if by_hour else light)
	if not by_hour or cycle == null:
		return
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
