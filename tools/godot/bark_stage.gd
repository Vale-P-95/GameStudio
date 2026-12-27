## Before and after of a trunk, from the same three places: near, middle distance, against the sun.
## Usage: godot --path . res://tools/godot/bark_stage.tscn -- <out_dir> <model:atlas,...>
##   (atlas "kit" for a tree of the villages)
##   [preset] [presets file]
extends Node3D

const PRESETS := "res://src/levels/hollow_plains/data/hollow_plains_light_presets.json"
## Name, distance from the bark in trunk radii and metres, height of the eye, of the look, fov.
const VIEWS := [
	["vicino", 0.0, 1.5, 1.6, 1.35, 50.0],
	["medio", 1.0, 7.0, 1.7, 2.6, 50.0],
	["controluce", 0.0, 3.2, 1.5, 2.3, 50.0],
]

var _camera := Camera3D.new()
var _sun := DirectionalLight3D.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = StorybookAtmosphere.make_sky()
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = env
	add_child(holder)
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 60.0
	add_child(_sun)
	var preset := args[2] if args.size() > 2 else "plains_noon"
	var lighting := StillmereLighting.load_file(args[3] if args.size() > 3 else PRESETS)
	lighting.apply(preset, _sun, env)
	StorybookAtmosphere.apply_sky(env.sky, lighting.presets[preset])
	# The reflections of the sky are not used by these shaders: the smallest ones are enough.
	env.sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	get_viewport().msaa_3d = Viewport.MSAA_2X
	RenderingServer.directional_shadow_atlas_set_size(2048, true)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(300, 300)
	ground.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#6E6248")
	paint.roughness = 1.0
	ground.material_override = paint
	add_child(ground)
	add_child(_camera)
	_camera.current = true
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for entry in args[1].split(","):
		await _shoot(args[0], entry.get_slice(":", 0), entry.get_slice(":", 1))
	get_tree().quit()


func _shoot(folder: String, model: String, atlas: String) -> void:
	var tree := MeshInstance3D.new()
	var kit := atlas == "kit"
	tree.mesh = KitLibrary.mesh(model, 0) if kit else TreeLibrary.mesh(model, atlas)
	add_child(tree)
	var radius := 0.35
	if not kit:
		var facts: Dictionary = JSON.parse_string(
			FileAccess.get_file_as_string("%s%s.json" % [TreeLibrary.DIR, model])
		)
		radius = float(facts.get("trunk_radius_m", 0.8))
	for view: Array in VIEWS:
		# The sun comes from the side of the eye, except in the view against the light.
		var back: bool = view[0] == "controluce"
		_sun.rotation_degrees = Vector3(-24, 205, 0) if back else Vector3(-38, -48, 0)
		var away := radius * (1.12 + float(view[1])) + float(view[2]) * (1.0 + radius * 0.35)
		_camera.fov = view[5]
		_camera.look_at_from_position(
			Vector3(0, view[3], away), Vector3(0, float(view[4]) * (1.0 + radius * 0.2), 0)
		)
		for i in 2:
			await get_tree().process_frame
		var picture := get_viewport().get_texture().get_image()
		picture.save_png("%s/%s_%s.png" % [folder, model, view[0]])
		print("%s %s %d ms" % [model, view[0], Time.get_ticks_msec()])
	tree.queue_free()
