## Tries light and colour on a land without starting it again: the land is built once, then every
## job file dropped in a folder takes a set of views with other values (needs a display or xvfb).
##
## Usage: godot --path . --rendering-method forward_plus res://tools/godot/light_lab.tscn -- \
##   <land> <jobs_dir>
## A job is `<name>.job` holding {"out": folder, "views": views.json, "names": [view, ...],
## "lighting": light presets to use, "water": {parameter: value}, "look": {parameter: value} for
## every material that has it, "debanding": true or false}. Colours are "#rrggbb". When it is done
## "film": {"frames": 48, "warm": 72, "step": 1} takes each view as a row of pictures
## `<view>_000.jpg`, after `warm` undrawn frames in which animals and wind get going; start Godot
## with `--fixed-fps 24`. When it is done
## the job becomes `<name>.done`. A file called `stop` ends the lab. `land` and the views are those
## of land_views.
extends "res://tools/godot/land_views.gd"

const POLL := 0.5
## Frames in which the sky repaints every face and every roughness of its cube.
const SKY_FRAMES := 24
const ALL_LAYERS := 0xFFFFF

var _camera: Camera3D
## The hour and the file that the sky has already painted.
var _settled := ""
var _relit := 0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or not LANDS.has(args[0]):
		push_error("light_lab: <%s> <jobs_dir>" % "|".join(LANDS.keys()))
		get_tree().quit(1)
		return
	_camera = Camera3D.new()
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	await _build_land(args[0])
	# The clock reads its own file first: only then can a job hand it another one.
	for i in 3:
		await get_tree().process_frame
	print("light_lab: ready")
	while not FileAccess.file_exists(args[1].path_join("stop")):
		for file in DirAccess.get_files_at(args[1]):
			if file.get_extension() == "job":
				await _run(args[1].path_join(file))
		await get_tree().create_timer(POLL).timeout
	OS.kill(OS.get_process_id())


func _run(path: String) -> void:
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	DirAccess.make_dir_recursive_absolute(job["out"])
	if job.has("debanding"):
		get_viewport().use_debanding = job["debanding"]
	if job.has("lighting"):
		_relight(job["lighting"])
	var water := _world.get_node_or_null("Water") as MeshInstance3D
	if water != null:
		_dress(water.material_override as ShaderMaterial, job.get("water", {}))
	if job.has("look"):
		for node: GeometryInstance3D in _world.find_children(
			"*", "GeometryInstance3D", true, false
		):
			_dress(node.material_override as ShaderMaterial, job["look"])
			if node is MeshInstance3D:
				for i in (node as MeshInstance3D).get_surface_override_material_count():
					var active := (node as MeshInstance3D).get_active_material(i)
					_dress(active as ShaderMaterial, job["look"])
	var views: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(job["views"]))
	for view_name: String in job.get("names", views.keys()):
		await _settle_sky(views[view_name])
		if job.has("film"):
			await _film(views[view_name], "%s/%s" % [job["out"], view_name], job["film"])
		else:
			await _shoot(_camera, views[view_name], "%s/%s.png" % [job["out"], view_name])
	DirAccess.rename_absolute(path, path.get_basename() + ".done")


## A row of pictures of one view, a clock tick apart: what moves is judged on a film.
func _film(view: Dictionary, path: String, film: Dictionary) -> void:
	_aim(_camera, view)
	# Needs --fixed-fps: undrawn frames are very short.
	RenderingServer.render_loop_enabled = false
	for i in int(film.get("warm", 72)):
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for i in SETTLE_FRAMES:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	for i in int(film["frames"]):
		for k in int(film.get("step", 1)):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_jpg("%s_%03d.jpg" % [path, i], 0.9)
	print("filmed ", path)


## The sky lights the land through a small cube painted a face at a time: with the hour of the
## last view still in it, a night came out pink. Waits for a whole turn with the land hidden.
func _settle_sky(view: Dictionary) -> void:
	await _set_light(view.get("light", "15.5"))
	var light := (view.get("light", "15.5") as String) + str(_relit)
	if light == _settled:
		return
	_settled = light
	var sun: DirectionalLight3D = _world.get("sun")
	_camera.cull_mask = 0
	sun.shadow_enabled = false
	for i in SKY_FRAMES:
		await get_tree().process_frame
	_camera.cull_mask = ALL_LAYERS
	sun.shadow_enabled = true


## Hands the clock of the land another preset file.
func _relight(path: String) -> void:
	_relit += 1
	var parsed: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	_world.get("lighting").presets = parsed["presets"]
	# A shower of another day would change the light of the same view.
	(parsed["day_cycle"] as Dictionary).erase("showers")
	var env: Environment = _world.get("environment")
	env.adjustment_enabled = false
	env.adjustment_color_correction = null
	(_world.get_node("DayNightCycle") as DayNightCycle).read_cycle(parsed)


func _dress(material: ShaderMaterial, look: Dictionary) -> void:
	if material == null or material.shader == null:
		return
	for key: String in look:
		if material.get_shader_parameter(key) == null:
			continue
		var value: Variant = look[key]
		if value is String:
			value = Color(value as String)
		material.set_shader_parameter(key, value)
