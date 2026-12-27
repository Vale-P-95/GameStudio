## Compares, on a real card, the full picture with the lighter steps of the automatic graphics:
## time of the card, a still of each, a few frames on the move (grass, leaves, ink line) and the
## worst frame right after switching. See AutoGraphics.
##
## Usage (windowed, Forward+, a GPU):
##   godot --path . --resolution 2560x1440 res://tools/godot/graphics_compare.tscn -- <out_dir>
## Writes <view>_<setup>.png, <view>_<setup>_moveNN.png and report.json.
extends Node

## name: [scale, upscaler]
const SETUPS := {
	"piena": [1.0, GraphicsSettings.Upscaler.SHARP],
	"nitida_083": [0.83, GraphicsSettings.Upscaler.SHARP],
	"nitida_077": [0.77, GraphicsSettings.Upscaler.SHARP],
	"nitida_067": [0.67, GraphicsSettings.Upscaler.SHARP],
	"semplice_077": [0.77, GraphicsSettings.Upscaler.SIMPLE],
	"temporale_077": [0.77, GraphicsSettings.Upscaler.TEMPORAL],
}
## name: [land scene, camera, target (both: height over the ground), light preset]
const VIEWS := {
	"villaggio": ["stillmere", Vector3(-160, 6, 150), Vector3(-215, 2, 85), "morning_hodag"],
	"prato": ["stillmere", Vector3(-188, 1.9, 128), Vector3(-220, 1, 100), "morning_hodag"],
	"borgo": ["hollow_plains", null, null, "plains_noon"],
}
const WARMUP := 90
const MEASURED := 240
const MOVES := 8
const Plains := preload("res://tools/godot/hollow_plains_shots.gd")

var _camera: Camera3D
var _out := "user://graphics_compare"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_out = args[0]
	DirAccess.make_dir_recursive_absolute(_out)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var viewport := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport, true)
	_camera = Camera3D.new()
	_camera.far = 4000.0
	add_child(_camera)
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"size": str(get_viewport().get_texture().get_size()),
		"views": {},
	}
	var world: Node
	var loaded := ""
	for view_name: String in VIEWS:
		var view: Array = VIEWS[view_name]
		var from: Variant = view[1]
		var to: Variant = view[2]
		var fov := 70.0
		if from == null:
			var borgo: Array = Plains.VIEWS["borgo_alto"]
			from = borgo[0]
			to = borgo[1]
			fov = borgo[2]
		if view[0] != loaded:
			if world != null:
				world.queue_free()
				await get_tree().process_frame
			loaded = view[0]
			world = load("res://src/levels/%s/%s_world.tscn" % [loaded, loaded]).instantiate()
			world.set("with_player", false)
			world.set("show_poi_labels", false)
			add_child(world)
			await get_tree().process_frame
			for node in get_tree().root.find_children("*", "PresetScreen", true, false):
				node.queue_free()
			get_tree().paused = false
		world.call("apply_preset", view[3])
		_camera.current = true
		_camera.fov = fov
		_camera.global_position = _above(world, from)
		_camera.look_at(_above(world, to))
		report["views"][view_name] = await _compare(view_name, world, viewport)
		print(view_name, " ", JSON.stringify(report["views"][view_name]))
	var file := FileAccess.open(_out.path_join("report.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	get_tree().quit()


func _compare(view_name: String, world: Node, viewport: RID) -> Dictionary:
	var found := {}
	var start := _camera.global_transform
	for setup: String in SETUPS:
		var settings := GraphicsSettings.new("user://graphics_compare.cfg")
		settings.render_scale = 0
		settings.upscaler = SETUPS[setup][1]
		settings.apply_picture(get_viewport(), world)
		# A scale off the menu's list, set the way the automatic graphics does.
		settings.auto = true
		settings.automatic = AutoGraphics.new()
		settings.automatic.ladder = [
			{"scale": SETUPS[setup][0], "quality": GraphicsSettings.Quality.HIGH}
		]
		settings.follow(get_viewport(), world, settings.automatic.ladder[0])
		var worst := 0.0
		var last := Time.get_ticks_usec()
		for i in WARMUP:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			if i < 10:
				worst = maxf(worst, (now - last) / 1000.0)
			last = now
		var total := 0.0
		for i in MEASURED:
			_camera.rotation.y = start.basis.get_euler().y + 0.05 * sin(i * TAU / MEASURED)
			await get_tree().process_frame
			total += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		_camera.global_transform = start
		for i in 30:
			await get_tree().process_frame
		await _shoot("%s_%s" % [view_name, setup])
		# A walking pace, frame after frame: shimmering and trails show here.
		for i in MOVES:
			_camera.global_position = start.origin - start.basis.z * 0.05 * (i + 1)
			await _shoot("%s_%s_move%02d" % [view_name, setup, i])
		_camera.global_transform = start
		found[setup] = {
			"gpu_ms": snappedf(total / MEASURED, 0.01),
			"worst_frame_after_switch_ms": snappedf(worst, 0.1),
		}
	return found


func _shoot(shot_name: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_out.path_join(shot_name + ".png"))


func _above(world: Node, at: Vector3) -> Vector3:
	return Vector3(at.x, float(world.call("height_at", at.x, at.z)) + at.y, at.z)
