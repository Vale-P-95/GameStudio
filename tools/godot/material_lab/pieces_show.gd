## Photographs the modular pieces (library3d/pieces/*.glb, loaded at run time) wearing library
## materials by role, near and far, with a 1.70 m stand-in for the hero.
## Usage (throwaway project): res://tools/godot/material_lab/pieces_show.tscn -- <out_dir> [groups ...]
extends Node3D

const Lib := preload("res://assets/art/environments/library3d/library3d.gd")
const FOLDER := "res://assets/art/environments/library3d/pieces/"
## Material slot name in the GLB -> library materials in order of preference (river_cobbles if none
## exists), tint, shader options. This is the suggested mapping of the pieces.
const ROLES := {
	"stone": [["rock_mountain", "cliff_sandstone"], Color(1, 1, 1), {}],
	"joint": [["rock_mountain", "cliff_sandstone"], Color(0.45, 0.4, 0.36), {}],
	"rock": [["boulder_mossy", "rock_mountain"], Color(1, 1, 1), {}],
	"wood": [["timber_beams", "pier_decking"], Color(1, 1, 1), {}],
	"post": [["weathered_planks"], Color(0.85, 0.72, 0.58), {"normal_strength": 0.5, "depth_m": 0.0}],
	"bark": [["timber_beams"], Color(0.8, 0.68, 0.56), {}],
	"endgrain": [["log_ends"], Color(1.1, 1.0, 0.85), {}],
	"shingle": [["weathered_planks"], Color(0.82, 0.58, 0.44), {"normal_strength": 0.3, "depth_m": 0.0}],
	"shingle_dark": [["weathered_planks"], Color(0.52, 0.38, 0.33), {"normal_strength": 0.3, "depth_m": 0.0}],
}
## group -> [[piece, position, yaw degrees], ...]
const GROUPS := {
	"walls": [["wall_drystone_a", Vector3(-2.4, 0, 0), 0.0], ["wall_drystone_b", Vector3(-0.4, 0, 0), 0.0],
		["wall_drystone_c", Vector3(1.6, 0, 0), 0.0], ["wall_end_a", Vector3(3.0, 0, 0), 0.0],
		["wall_pillar_a", Vector3(-3.75, 0, 0), 0.0], ["wall_pillar_b", Vector3(4.2, 0, 0.2), 15.0]],
	"ground": [["flagstones_a", Vector3(-2.3, 0, 0), 0.0], ["flagstones_b", Vector3(-0.2, 0, 0), 0.0],
		["kerb_cobble_a", Vector3(-2.3, 0, 1.45), 0.0], ["kerb_cobble_b", Vector3(-0.2, 0, 1.45), 0.0],
		["platform_plank_a", Vector3(2.2, 0, 0), 0.0], ["platform_plank_b", Vector3(2.4, 0, -2.3), 0.0]],
	"detail": [["log_stack_a", Vector3(-2.2, 0, 0.6), 35.0], ["roof_shingle_a", Vector3(0.2, 0, 0), 0.0],
		["roof_shingle_b", Vector3(2.4, 0, 0), 0.0]],
	"rocks": [["rock_cluster_a", Vector3(-3.0, 0, 1.0), 0.0], ["rock_cluster_b", Vector3(-1.0, 0, 1.2), 0.0],
		["boulder_a", Vector3(-2.4, 0, -1.6), 20.0], ["boulder_b", Vector3(0.6, 0, -1.4), 0.0],
		["boulder_c", Vector3(3.3, 0, -0.4), -15.0]],
	"wood": [["log_stack_a", Vector3(-2.6, 0, 0), 25.0], ["log_stack_b", Vector3(-0.7, 0, 0.5), 65.0],
		["fence_rail_a", Vector3(-2.0, 0, -1.8), 0.0], ["fence_rail_b", Vector3(0.0, 0, -1.8), 0.0],
		["fence_rail_c", Vector3(2.0, 0, -1.8), 0.0], ["fence_post", Vector3(3.05, 0, -1.8), 0.0],
		["roof_shingle_a", Vector3(1.2, 0, 0), 0.0], ["roof_shingle_b", Vector3(3.3, 0, 0), 0.0]],
}

var _materials := {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0]
	var wanted := args.slice(1)
	DirAccess.make_dir_recursive_absolute(out)
	_stage()
	var camera := Camera3D.new()
	camera.fov = 45.0
	add_child(camera)
	for group: String in GROUPS:
		if not wanted.is_empty() and not wanted.has(group):
			continue
		var root := Node3D.new()
		add_child(root)
		for entry: Array in GROUPS[group]:
			var piece := _load(entry[0])
			if piece == null:
				continue
			piece.position = entry[1]
			piece.rotation_degrees.y = entry[2]
			root.add_child(piece)
		_hero(root, Vector3(4.6, 0, 1.4))
		for view: Array in [["near", Vector3(0.3, 2.9, 6.2), Vector3(0.1, 0.35, -0.3)],
				["far", Vector3(6.0, 4.5, 14.0), Vector3(0.0, 0.5, 0.0)]]:
			camera.look_at_from_position(view[1], view[2])
			for i in 6:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%s.jpg" % [out, group, view[0]], 0.9)
		root.free()
		print("shot ", group)
	get_tree().quit()


func _load(piece: String) -> Node3D:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	var error := document.append_from_file(FOLDER + piece + ".glb", state)
	if error != OK:
		push_error("cannot load %s: %d" % [piece, error])
		return null
	var scene: Node3D = document.generate_scene(state)
	for node: Node in scene.find_children("*", "", true, false):
		# at run time glTF meshes arrive as ImporterMeshInstance3D
		var mesh: ArrayMesh = null
		if node is ImporterMeshInstance3D:
			mesh = node.mesh.get_mesh()
		elif node is MeshInstance3D:
			mesh = node.mesh
		if mesh == null:
			continue
		var made := MeshInstance3D.new()
		made.mesh = mesh
		for i in mesh.get_surface_count():
			made.set_surface_override_material(i, _material(mesh.surface_get_material(i).resource_name))
		made.transform = node.transform
		node.get_parent().add_child(made)
		node.free()
	return scene


func _material(role: String) -> Material:
	if not _materials.has(role):
		var choice: Array = ROLES.get(role, ROLES["stone"])
		var have := Lib.names()
		var picked := "river_cobbles"
		for name: String in choice[0]:
			if have.has(name):
				picked = name
				break
		var options := {"object_space": true, "tint": choice[1]}
		options.merge(choice[2])
		_materials[role] = Lib.material(picked, options)
		print("role ", role, " -> ", picked)
	return _materials[role]


func _hero(root: Node3D, at: Vector3) -> void:
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.24
	capsule.height = 1.7
	var made := MeshInstance3D.new()
	made.mesh = capsule
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.25, 0.4, 0.55)
	made.material_override = paint
	made.position = at + Vector3(0, 0.85, 0)
	root.add_child(made)


func _stage() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38.0, -38.0, 0.0)
	sun.light_color = Color(1.0, 0.93, 0.80)
	sun.light_energy = 1.05
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 45.0
	add_child(sun)
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.55, 0.66, 0.80)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.50, 0.54, 0.72)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	world.environment = env
	add_child(world)
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(80, 80)
	var ground := MeshInstance3D.new()
	ground.mesh = floor_mesh
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.36, 0.40, 0.24)
	paint.roughness = 1.0
	ground.material_override = paint
	add_child(ground)
