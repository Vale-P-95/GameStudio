## Look-dev stage of the flora of the lands: the plants of an atlas side by side in two rows,
## the tall ones behind, to compare with the concept plate.
## Usage: godot --path . res://tools/godot/flora_stage.tscn -- <out_dir> [atlas,atlas...]
## Writes <out_dir>/<atlas>.png for every land of LANDS (or only the ones named).
extends Node3D

const PRESETS := "res://src/levels/hollow_plains/data/hollow_plains_light_presets.json"
const LANDS := {
	"stillmere_flora":
	[
		"willow_lantern_a",
		"willow_pollard_a",
		"iris_a",
		"arrowhead_a",
		"butterbur_a",
		"marigold_a",
		"crowfoot_a",
		"myrtle_a"
	],
	"cedar_deep_flora":
	[
		"maple_shadow_a",
		"treefern_a",
		"foxglove_purple_a",
		"lily_cream_a",
		"vine_heartleaf_a",
		"woodsorrel_a",
		"bilberry_dusky_a",
		"rotlog_coral_a",
		"seedlings_cone_a"
	],
	"hollow_plains_flora":
	[
		"poplar_banner_a",
		"almond_blossom_a",
		"mullein_a",
		"carrot_umbel_a",
		"sunflower_plains_a",
		"sunflower_plains_b",
		"sunflower_plains_c",
		"cornflower_a",
		"thistle_globe_a",
		"wheat_cracked_a",
		"tumbleweed_a",
		"lichen_stone_a"
	],
	"hollow_plains_meadow":
	[
		"hollyhock_a",
		"poppy_field_a",
		"yarrow_gold_a",
		"sage_meadow_a",
		"chicory_a",
		"loosestrife_a",
		"daisy_rust_a",
		"buttercup_a",
		"bellflower_shade_a",
		"thyme_creeping_a"
	],
	"eight_vales_flora":
	[
		"fantree_a",
		"wisteria_a",
		"persimmon_a",
		"hydrangea_a",
		"spiderlily_a",
		"gentian_a",
		"starwort_a",
		"redgrass_a",
		"lotus_a",
		"juniper_cliff_a",
		"bellflower_a"
	],
	"narrows_flora":
	[
		"sailleaf_a",
		"silverbloom_a",
		"trumpetvine_a",
		"seaholly_a",
		"thrift_a",
		"stonecrop_a",
		"glasswort_a",
		"plumegrass_a",
		"bladderwrack_a",
		"ribbonweed_a"
	],
	"floe_flora":
	[
		"pine_frost_a",
		"birch_catkin_a",
		"saxifrage_a",
		"avens_a",
		"poppy_snow_a",
		"icebell_a",
		"cowberry_a",
		"lichen_coral_a",
		"frostweed_a"
	],
	"scrivenhold_flora":
	[
		"linden_lantern_a",
		"iris_night_a",
		"ivy_wall_a",
		"jasmine_a",
		"geranium_a",
		"cypress_a",
		"snapdragon_a",
		"daisy_a",
		"mushroom_a",
		"waterlily_a"
	],
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#E9DFC6")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#AAB0C8")
	env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = env
	add_child(holder)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	sun.rotation_degrees = Vector3(-42.0, 35.0, 0.0)
	sun.light_color = Color("#FFEBC8")
	sun.light_energy = 1.1
	add_child(sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(300, 300)
	ground.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color("#C9BC96")
	paint.roughness = 1.0
	ground.material_override = paint
	add_child(ground)
	var camera := Camera3D.new()
	camera.fov = 35.0
	add_child(camera)
	camera.current = true
	var wanted: PackedStringArray = (
		args[1].split(",") if args.size() > 1 else PackedStringArray(LANDS.keys())
	)
	for atlas in wanted:
		var stage := Node3D.new()
		add_child(stage)
		_fill(stage, atlas, camera)
		for i in 20:
			await get_tree().process_frame
		for node in get_tree().root.find_children("*", "PresetScreen", true, false):
			node.queue_free()
		get_tree().paused = false
		for i in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [args[0], atlas])
		print("saved %s" % atlas)
		stage.queue_free()
	get_tree().quit()


## The big tree on the left, the other plants in two rows at its right.
func _fill(stage: Node3D, atlas: String, camera: Camera3D) -> void:
	var names: Array = LANDS[atlas]
	var big := _plant(stage, names[0], atlas)
	var tree_box := big.mesh.get_aabb()
	big.position = Vector3(-tree_box.size.x * 0.5 - 0.6, 0.0, -1.0)
	var x := [0.0, 0.0]
	var right := 0.0
	var half := ceili((names.size() - 1) / 2.0)
	for i in range(1, names.size()):
		var row := 0 if i <= half else 1
		var plant := _plant(stage, names[i], atlas)
		var box := plant.mesh.get_aabb()
		var wide := maxf(box.size.x, 0.6)
		plant.position = Vector3(
			x[row] - box.position.x, maxf(0.0, -box.position.y), -2.6 + row * 3.6
		)
		x[row] += wide + 0.4
		right = maxf(right, x[row])
	var left := big.position.x + tree_box.position.x
	var middle := (left + right) * 0.5
	var tall := minf(tree_box.end.y, 14.0)
	var span := maxf(right - left, tall * 1.8)
	var distance := span * 0.5 / tan(deg_to_rad(camera.fov * 0.5)) / 1.55
	camera.look_at_from_position(
		Vector3(middle, tall * 0.34 + distance * 0.16, distance), Vector3(middle, tall * 0.36, 0.0)
	)


func _plant(stage: Node3D, model: String, atlas: String) -> MeshInstance3D:
	var plant := MeshInstance3D.new()
	plant.mesh = TreeLibrary.mesh("tree_" + model, atlas)
	if plant.mesh == null:
		push_error("missing %s" % model)
		plant.mesh = BoxMesh.new()
	stage.add_child(plant)
	return plant
