## Test pieces for the 3D material library: wall, floor, boulder and post in each material,
## photographed close up and from far, under a sun and sky like the lands.
## SCREEN=1280x720 bash tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/material_lab/showroom.tscn -- <out_dir> [names ...]
extends Node3D

const Lib := preload("res://assets/art/environments/library3d/library3d.gd")


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0]
	var wanted := args.slice(1)
	DirAccess.make_dir_recursive_absolute(out)
	_stage()
	var camera := Camera3D.new()
	camera.fov = 50.0
	add_child(camera)
	for name: String in Lib.names():
		if not wanted.is_empty() and not wanted.has(name):
			continue
		var pieces := _pieces(Lib.material(name))
		for view: Array in [
			["near", Vector3(1.0, 1.55, 2.6), Vector3(-0.1, 0.9, -0.4)],
			["far", Vector3(7.0, 5.0, 17.0), Vector3(0.0, 0.8, 0.0)]
		]:
			camera.look_at_from_position(view[1], view[2])
			for i in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(
				"%s/%s_%s.jpg" % [out, name, view[0]], 0.9
			)
		pieces.free()
		print("shot ", name)
	get_tree().quit()


func _stage() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38.0, -48.0, 0.0)
	sun.light_color = Color("fff0d0")
	sun.light_energy = 0.7
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	add_child(sun)
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.55, 0.66, 0.80)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("93a0c4")
	env.ambient_light_energy = 0.5
	# light and exposure of noon in the Hollow Plains, as day_night_cycle.gd sets them
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	env.tonemap_exposure = 0.9
	env.ssao_enabled = true
	world.environment = env
	add_child(world)


func _pieces(material: Material) -> Node3D:
	var root := Node3D.new()
	add_child(root)
	var floor_mesh := BoxMesh.new()
	floor_mesh.size = Vector3(40.0, 0.2, 40.0)
	_piece(root, floor_mesh, material, Vector3(0.0, -0.1, 0.0))
	var wall := BoxMesh.new()
	wall.size = Vector3(5.0, 3.0, 0.5)
	_piece(root, wall, material, Vector3(-1.2, 1.5, -1.6))
	var boulder := SphereMesh.new()
	boulder.radius = 0.65
	boulder.height = 1.1
	_piece(root, boulder, material, Vector3(1.5, 0.45, -0.3))
	var post := CylinderMesh.new()
	post.top_radius = 0.3
	post.bottom_radius = 0.34
	post.height = 2.4
	_piece(root, post, material, Vector3(2.7, 1.2, -1.2))
	return root


func _piece(root: Node3D, mesh: Mesh, material: Material, at: Vector3) -> void:
	var made := MeshInstance3D.new()
	made.mesh = mesh
	made.material_override = material
	made.position = at
	root.add_child(made)
