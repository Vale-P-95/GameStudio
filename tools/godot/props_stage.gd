## Close pictures of the props of the lands, in groups, with the materials and the light of the
## game: run it before and after a change of models. It also prints the video memory of the meshes.
## Usage: godot --path . res://tools/godot/props_stage.tscn -- <out_dir> <groups.json> [preset] \
##   [presets file]
## The groups file holds {"name": {"fov": 50, "eye": [x, y, z], "at": [x, y, z],
##   "props": [[piece, x, z, yaw in degrees, level], ...]}}: a piece of the kit, or a loose piece
##   of furniture when there is a file with its name. `level` (0 to 2, only for the kit) may miss.
extends Node3D

const PRESETS := "res://src/levels/hollow_plains/data/hollow_plains_light_presets.json"
const FURNITURE := "res://assets/art/3d/environments/hollow_plains/interiors/furniture/%s.glb"
const SETTLE_FRAMES := 12

var _camera := Camera3D.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("props_stage: <out_dir> <groups.json> [preset] [presets file]")
		get_tree().quit(1)
		return
	DirAccess.make_dir_recursive_absolute(args[0])
	_light(args[2] if args.size() > 2 else "plains_noon", args[3] if args.size() > 3 else PRESETS)
	add_child(_camera)
	_camera.current = true
	# The screen of the first start comes with the second frame.
	for i in 3:
		await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var groups: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var before := Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED)
	for group_name: String in groups:
		await _shoot("%s/%s.png" % [args[0], group_name], groups[group_name])
	var used := Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) - before
	print("props_stage: meshes take %.2f MB" % (used / 1048576.0))
	get_tree().quit()


func _light(preset: String, file: String) -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = StorybookAtmosphere.make_sky()
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = env
	add_child(holder)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 30.0
	add_child(sun)
	var lighting := StillmereLighting.load_file(file)
	lighting.apply(preset, sun, env)
	StorybookAtmosphere.apply_sky(env.sky, lighting.presets[preset])
	env.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	sun.rotation_degrees = Vector3(-42, -38, 0)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(300, 300)
	ground.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#6E6248")
	paint.roughness = 1.0
	ground.material_override = paint
	add_child(ground)


func _shoot(path: String, group: Dictionary) -> void:
	var stand := Node3D.new()
	add_child(stand)
	var triangles := 0
	for prop: Array in group["props"]:
		var model := MeshInstance3D.new()
		model.mesh = _mesh_of(prop)
		if model.mesh == null:
			push_error("props_stage: no model for %s" % prop[0])
			continue
		model.position = Vector3(prop[1], 0.0, prop[2])
		model.rotation_degrees.y = prop[3]
		stand.add_child(model)
		triangles += model.mesh.get_faces().size() / 3
	var eye: Array = group["eye"]
	var at: Array = group["at"]
	_camera.fov = group.get("fov", 50.0)
	_camera.look_at_from_position(Vector3(eye[0], eye[1], eye[2]), Vector3(at[0], at[1], at[2]))
	for i in SETTLE_FRAMES:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("props_stage: %s, %d triangles with their outlines" % [path.get_file(), triangles])
	stand.visible = false


func _mesh_of(prop: Array) -> Mesh:
	var file := FURNITURE % prop[0]
	if ResourceLoader.exists(file):
		return KitLibrary.dressed(LandDressing.mesh_from_scene(file))
	return KitLibrary.mesh(prop[0], prop[4] if prop.size() > 4 else 0)
