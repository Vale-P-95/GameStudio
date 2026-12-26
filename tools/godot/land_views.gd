## Takes the same views of any land, before and after a change (needs a display or xvfb).
##
## Usage: godot --path . --rendering-method forward_plus res://tools/godot/land_views.tscn -- \
##   <land> <out_dir> <views.json> [view,view...|all] [bench]
## `land` is a key of LANDS. The views are {"name": {"eye": [x, height above ground, z],
## "at": [x, y, z], "fov": 65, "light": "15.5"}}; `at` is in level coordinates and `light` is an
## hour of the day cycle or the name of a preset.
## With "at_ground": true the height of `at` is above the ground too, as in the shots of each land.
## With "eye_level": true the height of `eye` is in level coordinates: the cameras worked out from
## the concept plates are written that way.
## `bench` keeps Wren in the scene and writes for each view the mean milliseconds of the GPU, the
## 99th percentile of the frames and the video memory: only on a real card, never on software
## rendering. `--resolution 2560x1440` for QHD.
extends Node

## The scene of each land and the preset from which its day cycle starts.
const LANDS := {
	"cedar_deep": ["res://src/levels/cedar_deep/cedar_deep_world.tscn", "cedar_morning"],
	"narrows": ["res://src/levels/narrows/narrows_world.tscn", "narrows_day"],
	"eight_vales": ["res://src/levels/eight_vales/eight_vales_world.tscn", "vale_noon"],
	"floe": ["res://src/levels/floe/floe_world.tscn", "floe_day"],
	"hollow_plains": ["res://src/levels/hollow_plains/hollow_plains_world.tscn", "plains_noon"],
	"scrivenhold": ["res://src/levels/scrivenhold/scrivenhold_world.tscn", "hold_noon"],
	"stillmere": ["res://src/levels/stillmere/stillmere_world.tscn", ""],
}
const SETTLE_FRAMES := 5
const BENCH_WARMUP := 120
const BENCH_FRAMES := 300

var _world: StillmereWorld
var _day_preset := ""
var _bench := false


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3 or not LANDS.has(args[0]):
		push_error("land_views: <%s> <out_dir> <views.json> [names]" % "|".join(LANDS.keys()))
		get_tree().quit(1)
		return
	var views: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[2]))
	var chosen := args.size() > 3 and args[3] != "all"
	var wanted := args[3].split(",") if chosen else PackedStringArray(views.keys())
	_bench = args.has("bench")
	if _bench:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		Engine.max_fps = 0
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	DirAccess.make_dir_recursive_absolute(args[1])
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	await _build_land(args[0])
	for view_name in wanted:
		await _shoot(camera, views[view_name], "%s/%s.png" % [args[1], view_name])
	# The teardown of the level takes minutes on a software renderer: leave at once.
	OS.kill(OS.get_process_id())


## Builds the land, without Wren unless the times are measured, and leaves it ready.
func _build_land(land: String) -> void:
	_day_preset = LANDS[land][1]
	_world = (load(LANDS[land][0]) as PackedScene).instantiate()
	_world.with_player = _bench
	_world.show_poi_labels = false
	add_child(_world)
	# Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
	var ground: Shader = _world.terrain.material.shader_override
	if ground != null and not _bench:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	# The specks of PaintWarmup count as draw calls and some of them show in the picture.
	while not get_tree().root.find_children("*", "PaintWarmup", true, false).is_empty():
		await get_tree().process_frame


func _shoot(camera: Camera3D, view: Dictionary, path: String) -> void:
	await _set_light(view.get("light", "15.5"))
	_aim(camera, view)
	for i in SETTLE_FRAMES:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	await get_tree().process_frame
	var draws := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
	)
	var triangles := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
	)
	var textures := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED
	)
	if _bench:
		await _measure(path.get_file().get_basename())
	get_viewport().get_texture().get_image().save_png(path)
	print(
		(
			"saved %s: %d draw calls, %d triangles, %.0f MB of textures"
			% [path, draws, triangles, textures / 1048576.0]
		)
	)


func _aim(camera: Camera3D, view: Dictionary) -> void:
	var eye := Vector3(view["eye"][0], view["eye"][1], view["eye"][2])
	var at := Vector3(view["at"][0], view["at"][1], view["at"][2])
	if view.get("at_ground", false):
		at.y += _world.height_at(at.x, at.z)
	camera.fov = view.get("fov", 65.0)
	var ground: float = 0.0 if view.get("eye_level", false) else _floor(eye.x, eye.z)
	camera.global_position = Vector3(eye.x, ground + eye.y, eye.z)
	camera.look_at(at)
	camera.make_current()


## Prints the cost of the view that is on the screen.
func _measure(view_name: String) -> void:
	for i in BENCH_WARMUP:
		await get_tree().process_frame
	var times := PackedFloat32Array()
	var gpu := 0.0
	for i in BENCH_FRAMES:
		var from := Time.get_ticks_usec()
		await get_tree().process_frame
		times.append((Time.get_ticks_usec() - from) / 1000.0)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(
			get_viewport().get_viewport_rid()
		)
	times.sort()
	var memory := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0
	print(
		(
			"BENCH %s: gpu %.2f ms, p99 %.2f ms, video %.0f MB, %s, %s"
			% [
				view_name,
				gpu / BENCH_FRAMES,
				times[int(BENCH_FRAMES * 0.99)],
				memory,
				get_viewport().get_texture().get_size(),
				RenderingServer.get_video_adapter_name(),
			]
		)
	)


## Over the water the height is counted from its surface, not from its bed.
func _floor(x: float, z: float) -> float:
	var level: Variant = _world.layout.data.get("terrain", {}).get("water_level_y")
	var ground: float = _world.height_at(x, z)
	return ground if level == null else maxf(ground, float(level))


func _set_light(light: String) -> void:
	if not light.is_valid_float():
		_world.apply_preset(light)
		return
	var cycle := _world.get_node_or_null("DayNightCycle") as DayNightCycle
	if cycle == null:
		return
	if _day_preset != "":
		_world.apply_preset(_day_preset)
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
