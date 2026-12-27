## Lists what the views of a land pay for and do not show (cost_lens.gd).
##
## Usage: tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/cost_lens/cost_lens_run.tscn -- <land> <view,view...> <out_dir> [width]
## `land` and the views are those of tools/godot/<land>_shots.gd. `width` is the screen the count
## is for (2560 by default); the window can be small, it only gives the depth of the scene.
## Writes <out_dir>/<land>_<view>.json and .png and prints a table.
extends Node

const CostLens := preload("res://tools/godot/cost_lens/cost_lens.gd")
const DepthMap := preload("res://tools/godot/cost_lens/depth_map.gd")
const DepthGrab := preload("res://tools/godot/cost_lens/depth_grab.gd")
const ROWS := 28

var _world: StillmereWorld
var _camera := Camera3D.new()
## Some lands give the point to look at in world height, the others above the ground.
var _aims_high := false


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3:
		push_error("cost lens: land, views and output folder are needed")
		get_tree().quit(2)
		return
	var land := args[0]
	var out := args[2]
	var width := int(args[3]) if args.size() > 3 else 2560
	DirAccess.make_dir_recursive_absolute(out)
	var shots: GDScript = load("res://tools/godot/%s_shots.gd" % land)
	var views: Dictionary = shots.VIEWS
	_aims_high = shots.source_code.contains("look_at(view[1])")
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	# The warm-up of the effects shows heavy samples for its first frames (pipeline_warmup.gd).
	for i in 10:
		await get_tree().process_frame
	var ground := _world.terrain.material.shader_override
	if ground != null and RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		# Software drawing is unstable with anisotropy on the ground arrays.
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	if RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		# It has no two samples per pixel: the depth would come back empty and hide nothing.
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	var grab := DepthGrab.new()
	var holder: WorldEnvironment = _world.find_children("*", "WorldEnvironment", true, false)[0]
	if holder.compositor == null:
		holder.compositor = Compositor.new()
	holder.compositor.compositor_effects += [grab]
	for view_name in args[1].split(","):
		var view: Array = views[view_name]
		await _set_light(String(view[3]))
		_camera.fov = view[2]
		_camera.global_position = _above(view[0])
		_camera.look_at(view[1] if _aims_high else _above(view[1]))
		for i in 3:
			await get_tree().process_frame
		for ring in _world.ground.grass:
			ring.finish()
		var depth: DepthMap = await grab.take(get_tree())
		var name_of := "%s_%s" % [land, view_name]
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name_of])
		var lens := CostLens.new()
		lens.aim(_camera, width, depth)
		lens.light(_world.sun, _camera)
		var rows := lens.survey(get_tree().root)
		_report(name_of, out, CostLens.by_label(rows))
	OS.kill(OS.get_process_id())


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)


## `light` is a preset, or an hour of the day cycle ("14.8").
func _set_light(light: String) -> void:
	if not light.is_valid_float():
		_world.apply_preset(light)
		return
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	for i in 2:
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true


func _report(name_of: String, out: String, sums: Array[Dictionary]) -> void:
	var total := {"label": "TOTAL"}
	for sum in sums:
		for key: String in sum:
			if sum[key] is int:
				total[key] = int(total.get(key, 0)) + int(sum[key])
	total["engine_draws"] = RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
	)
	total["engine_primitives"] = RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
	)
	var file := FileAccess.open("%s/%s.json" % [out, name_of], FileAccess.WRITE)
	file.store_string(JSON.stringify({"total": total, "things": sums}, "\t"))
	file.close()
	print("\n== %s  (thousands of triangles; engine: %s)" % [name_of, total])
	print(
		(
			"%-34s %6s %7s %8s %8s %8s %8s %6s %8s"
			% [
				"thing",
				"draws",
				"count",
				"tris k",
				"outside",
				"hidden",
				"finer",
				"sh.dr",
				"sh.tri k"
			]
		)
	)
	for row: Dictionary in [total] + sums.slice(0, ROWS):
		print(
			(
				"%-34s %6d %7d %8.0f %8.0f %8.0f %8.0f %6d %8.0f"
				% [
					String(row.label).left(34),
					row.draws,
					row.instances,
					row.triangles / 1000.0,
					row.outside / 1000.0,
					row.hidden / 1000.0,
					row.finer / 1000.0,
					row.shadow_draws,
					row.shadow_triangles / 1000.0
				]
			)
		)
