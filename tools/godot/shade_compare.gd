## Cost and look of the shadow techniques (HorizonShadows, MeadowShade, CanopyVolume) on the Hollow
## Plains, one by one and all together: milliseconds on a real card, draw calls and primitives of
## the shadows and of the picture. "ritorno" is "prima" measured again at the end, all switched off:
## the distance between the two is the noise of the measure.
## Writes <view>_<hour>_<mode>.png, confronto.jpg (prima, insieme) and report.json.
##
## Usage (windowed, Forward+):
##   godot --path . --rendering-method forward_plus --resolution 2560x1440 \
##     res://tools/godot/shade_compare.tscn -- <out_dir> [<view,view> <hour,hour>]
## On software rendering (lavapipe) the milliseconds are left null.
extends Node

const Shots := preload("res://tools/godot/hollow_plains_shots.gd")
const ALL_VIEWS: Array[String] = ["arrivo", "boschetto", "salita_alto", "panorama"]
const ALL_HOURS: Array[String] = ["7.0", "17.8"]
const MODES: Dictionary[String, Array] = {
	"prima": [],
	"ombre_lunghe": ["HorizonShadows"],
	"erba": ["MeadowShade"],
	"chiome": ["CanopyVolume"],
	"insieme": ["HorizonShadows", "MeadowShade", "CanopyVolume"],
	"ritorno": [],
}
const SHOWN: Array[String] = ["prima", "insieme"]
const WARMUP := 30
const MEASURED := 120
const SHEET_WIDTH := 800

var _views: PackedStringArray = ALL_VIEWS
var _hours: PackedStringArray = ALL_HOURS
var _world: HollowPlainsWorld
var _camera: Camera3D
var _shadows: HorizonShadows
var _software := false


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://shade_compare"
	if args.size() > 2:
		_views = args[1].split(",")
		_hours = args[2].split(",")
	DirAccess.make_dir_recursive_absolute(out)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var viewport := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport, true)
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
	var adapter := RenderingServer.get_video_adapter_name()
	_software = adapter.contains("llvmpipe")
	if _software:  # lavapipe is unstable with anisotropy on the ground arrays
		var ground := _world.terrain.material.shader_override
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	_shadows = _world.find_child("HorizonShadows", true, false) as HorizonShadows
	var report := {
		"gpu": adapter,
		"size": str(get_viewport().get_texture().get_size()),
		"views": {},
	}
	var pictures := {}
	for mode in MODES:
		if not await _switch(MODES[mode]):
			push_error("shade_compare: %s did not switch on" % mode)
			get_tree().quit(1)
			return
		if mode == "ombre_lunghe":
			report["occluders"] = _shadows.occluders
			report["build_ms"] = _shadows.build_ms
			report["longest_slice_ms"] = _shadows.longest_slice_ms
		for hour in _hours:
			for view_name in _views:
				var key := "%s_%s" % [view_name, hour]
				var found: Dictionary = await _take(view_name, hour, viewport)
				var picture := get_viewport().get_texture().get_image()
				picture.save_png(out.path_join("%s_%s.png" % [key, mode]))
				pictures[key + mode] = picture
				report["views"].get_or_add(key, {})[mode] = found
				print(key, " ", mode, " ", JSON.stringify(found))
	_sheet(pictures).save_jpg(out.path_join("confronto.jpg"), 0.88)
	var file := FileAccess.open(out.path_join("report.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	get_tree().quit()


## Exactly the techniques in `wanted` in use, and ready.
func _switch(wanted: Array) -> bool:
	for title: String in MODES["insieme"]:
		if not _world.get_node(title).call("set_enabled", title in wanted):
			return false
	if _shadows.is_enabled():
		_shadows.map.update_seconds = 0.0
		_shadows.map.blend_seconds = 0.0
		_shadows.finish()
		while not _shadows.is_live():
			await get_tree().process_frame
	return true


func _take(view_name: String, hour: String, viewport: RID) -> Dictionary:
	var view: Array = Shots.VIEWS[view_name]
	await _set_hour(hour)
	_camera.fov = view[2]
	_camera.global_position = _above(view[0])
	_camera.look_at(_above(view[1]))
	for i in 4:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	var waited := 0
	while _shadows.is_enabled() and not _shadows.map.is_settled() and waited < 120:
		await get_tree().process_frame
		waited += 1
	for i in 3 if _software else WARMUP:
		await get_tree().process_frame
	var ms: Variant = null
	var cpu_ms: Variant = null
	if not _software:
		var total := 0.0
		var cpu_total := 0.0
		for i in MEASURED:
			await get_tree().process_frame
			total += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
			cpu_total += RenderingServer.viewport_get_measured_render_time_cpu(viewport)
			cpu_total += RenderingServer.get_frame_setup_time_cpu()
		ms = snappedf(total / MEASURED, 0.01)
		cpu_ms = snappedf(cpu_total / MEASURED, 0.01)
	await RenderingServer.frame_post_draw
	var info := func(type: int, what: int) -> int:
		return RenderingServer.viewport_get_render_info(viewport, type, what)
	var visible := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE
	var shadow := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
	var draws := RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME
	var primitives := RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
	return {
		"gpu_ms": ms,
		"cpu_ms": cpu_ms,
		"draw_calls": info.call(visible, draws),
		"primitives": info.call(visible, primitives),
		"shadow_draw_calls": info.call(shadow, draws),
		"shadow_primitives": info.call(shadow, primitives),
	}


func _set_hour(hour: String) -> void:
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	_world.apply_preset("plains_noon")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = hour.to_float()
	cycle.apply()
	cycle.holding = true
	var clouds := _world.find_child("CloudShadows", true, false) as Node3D
	if clouds != null:
		clouds.hide()  # no passing cloud in the frame


## One row per view and hour: before on the left, after on the right.
func _sheet(pictures: Dictionary) -> Image:
	var first: Image = pictures.values()[0]
	var high := SHEET_WIDTH * first.get_height() / first.get_width()
	var rows := _views.size() * _hours.size()
	var sheet := Image.create(SHEET_WIDTH * 2 + 8, (high + 8) * rows - 8, false, Image.FORMAT_RGB8)
	sheet.fill(Color.WHITE)
	var row := 0
	for hour in _hours:
		for view_name in _views:
			for i in SHOWN.size():
				var small: Image = pictures["%s_%s%s" % [view_name, hour, SHOWN[i]]].duplicate()
				small.resize(SHEET_WIDTH, high, Image.INTERPOLATE_LANCZOS)
				small.convert(Image.FORMAT_RGB8)
				var at := Vector2i(i * (SHEET_WIDTH + 8), row * (high + 8))
				sheet.blit_rect(small, Rect2i(0, 0, SHEET_WIDTH, high), at)
			row += 1
	return sheet


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)
