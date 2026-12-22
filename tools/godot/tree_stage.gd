## Look-dev stage of the trees: one tree on a plain ground under the light of a land.
## Usage: godot --path . res://tools/godot/tree_stage.tscn -- <out.png> <model> <atlas> <level>
##   [preset] [distance] [tint] [yaw]
extends Node3D

const PRESETS := "res://src/levels/hollow_plains/data/hollow_plains_light_presets.json"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var level := int(args[3])
	var preset := args[4] if args.size() > 4 else "plains_noon"
	var distance := float(args[5]) if args.size() > 5 else 13.0
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = StorybookAtmosphere.make_sky()
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = env
	add_child(holder)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	add_child(sun)
	var lighting := StillmereLighting.load_file(PRESETS)
	lighting.apply(preset, sun, env)
	StorybookAtmosphere.apply_sky(env.sky, lighting.presets[preset])
	get_viewport().msaa_3d = Viewport.MSAA_4X
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(300, 300)
	ground.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#B79A55")
	paint.roughness = 1.0
	ground.material_override = paint
	add_child(ground)
	var tree := MeshInstance3D.new()
	tree.mesh = TreeLibrary.mesh(args[1], level, args[2])
	tree.rotation_degrees.y = float(args[7]) if args.size() > 7 else 0.0
	if args.size() > 6:
		tree.set_instance_shader_parameter("leaf_tint", Color(args[6]))
	add_child(tree)
	var tall := tree.mesh.get_aabb().end.y
	var camera := Camera3D.new()
	camera.fov = 50.0
	add_child(camera)
	camera.look_at_from_position(
		Vector3(distance * 0.5, 1.7, distance * 0.87), Vector3(0.0, tall * 0.5, 0.0)
	)
	camera.current = true
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for i in 6:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(args[0])
	print("saved %s" % args[0])
	get_tree().quit()
