## Keeps a land open and tries lighter versions of its shaders, to see how much the picture changes.
##
## Usage: godot --path . --rendering-method forward_plus --fixed-fps 60 --resolution 960x540 \
##   res://tools/godot/velatura/simplify.tscn -- <land> <out_dir> <view,view...> [closer] [down]
## The views are those of `tools/godot/<land>_shots.gd`. It writes the code of every shader of the
## land in <out_dir>/shaders, takes the views as they are and then waits: each
## <out_dir>/ask_<name>.json, {"shader": file name, "swaps": [[old text, new text], ...]}, is tried
## on all the views and answered with <view>__<name>.png. {"stop": true} ends it.
## `closer` 2.67 shows, in a small window, the points of the middle of a 2560x1440 picture; `down`
## turns the eye that many degrees to the ground.
extends "res://tools/godot/velatura/capture.gd"

const LIGHT_FRAMES := 24
## Frames for a new shader to be made and for what moves to be at the same point again.
const SETTLE := 4

var _closer := 1.0
var _down := 0.0
var _shaders: Dictionary[String, Shader] = {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[1]
	_closer = float(args[3]) if args.size() > 3 else 1.0
	_down = float(args[4]) if args.size() > 4 else 0.0
	var views: Dictionary = load("res://tools/godot/%s_shots.gd" % args[0]).get(&"VIEWS")
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	get_tree().node_added.connect(
		func(one: Node) -> void:
			if one is PaintWarmup:
				one.queue_free.call_deferred()
	)
	await _build_land(args[0])
	DirAccess.make_dir_recursive_absolute(out + "/shaders")
	_find_shaders(out)
	# Wind and clouds stand still: what changes in the picture is the shader alone.
	Engine.time_scale = 0.0
	await _take(camera, views, args[2], out, "today")
	await _take(camera, views, args[2], out, "again")
	print("simplify: ready")
	while true:
		await get_tree().process_frame
		for file in DirAccess.get_files_at(out):
			if file.begins_with("ask_"):
				var ask: Variant = JSON.parse_string(
					FileAccess.get_file_as_string(out.path_join(file))
				)
				if ask is not Dictionary:
					continue
				DirAccess.remove_absolute(out.path_join(file))
				if ask.has("stop"):
					OS.kill(OS.get_process_id())
				await _try(
					ask, camera, views, args[2], out, file.get_basename().trim_prefix("ask_")
				)


func _try(
	ask: Dictionary, camera: Camera3D, views: Dictionary, names: String, out: String, title: String
) -> void:
	var shader := _shaders[ask["shader"]]
	var before := shader.code
	var code := before
	for swap: Array in ask["swaps"]:
		if not code.contains(swap[0]):
			print("simplify: %s, not found: %s" % [title, swap[0]])
		code = code.replace(swap[0], swap[1])
	shader.code = code
	await _take(camera, views, names, out, title)
	shader.code = before
	print("simplify: tried ", title)


func _take(camera: Camera3D, views: Dictionary, names: String, out: String, title: String) -> void:
	for view_name in names.split(","):
		var view: Array = views[view_name]
		await _set_light(view[3])
		camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(view[2]) * 0.5) / _closer))
		camera.global_position = _over(view[0])
		camera.look_at(_over(view[1]))
		camera.rotate_object_local(Vector3.RIGHT, -deg_to_rad(_down))
		for i in LIGHT_FRAMES if title == "today" else SETTLE:
			await get_tree().process_frame
		for ring in _world.ground.grass:
			ring.finish()
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s__%s.png" % [out, view_name, title])


func _over(at: Vector3) -> Vector3:
	return Vector3(at.x, _floor(at.x, at.z) + at.y, at.z)


func _find_shaders(out: String) -> void:
	var known: Array[Shader] = [_world.get("terrain").material.shader_override]
	for node: GeometryInstance3D in _world.find_children("*", "GeometryInstance3D", true, false):
		for material in _materials(node):
			while material is ShaderMaterial:
				if material.shader != null and material.shader not in known:
					known.append(material.shader)
				material = material.next_pass
	for i in known.size():
		var from := "terrain" if i == 0 else known[i].resource_path.get_file().get_basename()
		var its_name := "%02d_%s" % [i, from]
		_shaders[its_name] = known[i]
		var file := FileAccess.open("%s/shaders/%s.txt" % [out, its_name], FileAccess.WRITE)
		file.store_string(known[i].code)


func _materials(node: GeometryInstance3D) -> Array[Material]:
	var found: Array[Material] = [node.material_override]
	var mesh: Mesh = null
	if node is MeshInstance3D:
		mesh = node.mesh
		for i in node.get_surface_override_material_count():
			found.append(node.get_surface_override_material(i))
	elif node is MultiMeshInstance3D and node.multimesh != null:
		mesh = node.multimesh.mesh
	if mesh != null:
		for i in mesh.get_surface_count():
			found.append(mesh.surface_get_material(i))
	return found
