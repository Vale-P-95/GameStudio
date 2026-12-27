## What the ground in relief (GroundRelief) costs in the Hollow Plains with Wren in the scene:
## the same views and the same run with today's ground, the new textures flat, the relief of the
## mesh alone and the whole technique. "whole" minus "flat" is the price of the relief.
##
## Usage: godot --path . --resolution 2560x1440 res://tools/godot/ground_relief_bench.tscn \
##   -- <layers folder> <out.json> [pictures folder]
## The folder holds layers.json, the textures and the maps of tools/relief/bake_ground_relief.py;
## they are read as they are, so nothing enters the project. Needs an editor build of Godot, as
## the textures are compressed here. On software rendering the numbers mean nothing.
extends Node

const STATES: Array[String] = ["today", "flat", "mesh", "whole"]
## Name: where Wren stands, eye from Wren, look from Wren, field of view, hour of the day.
const VIEWS := {
	"game_view": [Vector2(-307, 78), Vector3(-2.7, 1.6, 1.4), Vector3(1.5, 0.9, 0.0), 65.0, 14.8],
	"ground_fills":
	[Vector2(-307, 78), Vector3(-1.4, 1.2, 0.8), Vector3(0.6, 0.0, 0.0), 60.0, 14.8],
	"from_above": [Vector2(-307, 78), Vector3(-0.6, 4.2, 1.6), Vector3(0.0, 0.2, 0.0), 55.0, 14.8],
	"road_low_sun":
	[Vector2(-6, 478), Vector3(0.0, 0.7, 3.5), Vector3(-2.6, 0.0, -4.5), 60.0, 17.0],
}
const WARMUP_FRAMES := 90
const MEASURED_FRAMES := 240
const ROUNDS := 2
## The run: 14 m of free paving, there and back.
const RUN_FROM := Vector2(-312, 78)
const RUN_SECONDS := 2.3
const RUNS := 4

var _world: HollowPlainsWorld
var _camera := Camera3D.new()
var _player: Player
var _cycle: Node
var _today: Terrain3DAssets
var _new: Terrain3DAssets
var _layers := GroundReliefLayers.new()
var _relief: GroundRelief


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("ground relief bench: the layers folder and the output file are needed")
		get_tree().quit(2)
		return
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	await _open()
	_read_layers(args[0])
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"size": str(get_viewport().get_texture().get_size()),
		"views": {},
		"run": {},
		"video_mb": {},
		"texture_mb": {},
	}
	for lap in ROUNDS:
		for state in STATES:
			_set_state(state)
			for title: String in VIEWS:
				await _stand(VIEWS[title])
				var found := await _measure()
				_keep(report["views"], title, state, found)
				if lap == 0 and args.size() > 2:
					var picture := get_viewport().get_texture().get_image()
					picture.save_jpg(args[2].path_join("%s_%s.jpg" % [title, state]), 0.92)
				print(lap, " ", state, " ", title, " ", found)
			_keep(report["run"], "paving", state, await _run())
			report["video_mb"][state] = _megabytes(Performance.RENDER_VIDEO_MEM_USED)
			report["texture_mb"][state] = _megabytes(Performance.RENDER_TEXTURE_MEM_USED)
	var file := FileAccess.open(args[1], FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	print("written ", args[1])
	get_tree().quit()


func _process(_delta: float) -> void:
	if _relief != null:
		_relief.follow(_player.global_position)


func _open() -> void:
	_camera.far = 4000.0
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
	_camera.current = true
	_today = _world.terrain.assets
	_world.apply_preset("plains_noon")
	_cycle = _world.get_node("DayNightCycle")
	_cycle.set("day_minutes", 0.0)


## Builds the assets of the new textures and the relief data from the files of the folder.
func _read_layers(folder: String) -> void:
	var spec: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(folder.path_join("layers.json"))
	)
	_new = Terrain3DAssets.new()
	for i: int in spec["layers"].size():
		var layer: Dictionary = spec["layers"][i]
		var old := _today.get_texture_asset(i)
		var asset := Terrain3DTextureAsset.new()
		asset.name = old.name
		asset.id = i
		asset.albedo_color = old.albedo_color
		asset.albedo_texture = _texture(folder.path_join(layer["albedo_height"]))
		asset.normal_texture = _texture(folder.path_join(layer["normal_rough"]))
		asset.uv_scale = 1.0 / float(layer["tile_m"])
		asset.normal_depth = old.normal_depth
		asset.ao_strength = old.ao_strength
		asset.detiling_rotation = 0.0 if layer["joints"] else old.detiling_rotation
		asset.detiling_shift = 0.0 if layer["joints"] else old.detiling_shift
		_new.set_texture_asset(i, asset)
		_layers.depth.append(layer["depth_m"])
		_layers.level.append(layer["level"])
		_layers.swell.append(layer["swell"])
		_layers.joints.append(layer["joints"])
	_layers.low = _slices(folder.path_join("%s_relief_low.png" % spec["land"]))
	_layers.high = _slices(folder.path_join("%s_relief_high.png" % spec["land"]))
	_layers.probes = Image.load_from_file(folder.path_join("%s_relief_probe.png" % spec["land"]))


static func _texture(path: String) -> ImageTexture:
	var image := Image.load_from_file(path)
	image.generate_mipmaps()
	image.compress(Image.COMPRESS_S3TC)
	return ImageTexture.create_from_image(image)


## A column of square slices as an array compressed as the importer does.
static func _slices(path: String) -> Texture2DArray:
	var column := Image.load_from_file(path)
	var side := column.get_width()
	var images: Array[Image] = []
	for i in column.get_height() / side:
		var image := column.get_region(Rect2i(0, i * side, side, side))
		image.generate_mipmaps()
		image.compress(Image.COMPRESS_BPTC)
		images.append(image)
	var stack := Texture2DArray.new()
	stack.create_from_images(images)
	return stack


func _set_state(state: String) -> void:
	if _relief != null:
		_relief.remove()
		_relief = null
	_world.terrain.assets = _today if state == "today" else _new
	if state in ["mesh", "whole"]:
		_relief = GroundRelief.new()
		if state == "mesh":
			_relief.settings = {"steps": 0}
		if not _relief.apply(_world.terrain, _world.sun, _layers):
			push_error("ground relief bench: the relief does not start")


func _stand(view: Array) -> void:
	_place(view[0])
	_cycle.set("time_of_day", view[4])
	_camera.fov = view[3]
	await get_tree().physics_frame
	_camera.global_position = _player.global_position + view[1]
	_camera.look_at(_player.global_position + view[2])


func _place(at: Vector2) -> void:
	_player.input.move = Vector2.ZERO
	_player.velocity = Vector3.ZERO
	_player.global_position = Vector3(at.x, _world.height_at(at.x, at.y) + 0.05, at.y)


func _measure() -> Dictionary:
	for i in WARMUP_FRAMES:
		await get_tree().process_frame
	var times: Array[float] = []
	var gpu := 0.0
	var viewport := get_viewport().get_viewport_rid()
	for i in MEASURED_FRAMES:
		var from := Time.get_ticks_usec()
		await get_tree().process_frame
		times.append((Time.get_ticks_usec() - from) / 1000.0)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
	var result := _summary(times)
	result["gpu_ms"] = snappedf(gpu / MEASURED_FRAMES, 0.01)
	return result


## Wren runs there and back with the camera behind: the frames that a still view does not show.
func _run() -> Dictionary:
	_place(RUN_FROM)
	_camera.fov = 65.0
	for i in WARMUP_FRAMES:
		_chase()
		await get_tree().process_frame
	var times: Array[float] = []
	var farthest := 0.0
	for leg in RUNS:
		_player.camera_rig.yaw = -PI * 0.5 if leg % 2 == 0 else PI * 0.5
		var start := Time.get_ticks_usec()
		var last := start
		while last - start < RUN_SECONDS * 1000000.0:
			_player.input.move = Vector2(0, -1)
			_player.input.sprint = true
			_chase()
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			times.append((now - last) / 1000.0)
			last = now
			var at := Vector2(_player.global_position.x, _player.global_position.z)
			farthest = maxf(farthest, at.distance_to(RUN_FROM))
	_player.input.move = Vector2.ZERO
	var result := _summary(times)
	# The farthest point: near zero means that Wren did not run.
	result["run_m"] = snappedf(farthest, 0.1)
	return result


func _chase() -> void:
	_camera.global_position = _player.global_position + Vector3(-2.7, 1.6, 1.4)
	_camera.look_at(_player.global_position + Vector3(1.5, 0.9, 0.0))


static func _keep(report: Dictionary, title: String, state: String, found: Dictionary) -> void:
	var states: Dictionary = report.get_or_add(title, {})
	(states.get_or_add(state, []) as Array).append(found)


static func _megabytes(what: Performance.Monitor) -> int:
	return roundi(Performance.get_monitor(what) / 1048576.0)


## Mean, 99th percentile and worst frame, in milliseconds.
static func _summary(times: Array[float]) -> Dictionary:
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
