## Evidence screenshots of sky, water, mist and light shafts (StorybookAtmosphere).
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/atmosphere_shots.tscn -- <out_dir> [stillmere|cedar_deep]
## Run with Forward+ (the game's renderer): the water and mist read the depth texture.
extends Node

const LEVELS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
}
## name: [camera position, look-at target, fov, preset]
const VIEWS := {
	"stillmere":
	{
		"lake_village": [Vector3(-110, 1.8, 20), Vector3(-200, 4, 80), 60.0, "dawn_fog"],
		"lake_morning": [Vector3(-110, 1.8, 20), Vector3(-200, 10, 80), 60.0, "morning_hodag"],
		"lake_sky": [Vector3(60, 2.3, -40), Vector3(200, 30, -140), 70.0, "morning_lift"],
		"ford_sunset": [Vector3(-20, 4.3, 392), Vector3(20, 0, 350), 70.0, "sunset_ford"],
		"tarantasio": [Vector3(60, 2.3, -40), Vector3(200, 12, -140), 70.0, "tarantasio"],
	},
	"cedar_deep":
	{
		"forest_rays": [Vector3(-45, 0, 405), Vector3(-30, 8, 360), 65.0, "cedar_morning"],
		"forest_noon": [Vector3(-95, 0, 335), Vector3(-130, 10, 290), 65.0, "cedar_noon"],
	},
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	var level := args[1] if args.size() > 1 else "stillmere"
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: StillmereWorld = load(LEVELS[level]).instantiate()
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	var views: Dictionary = VIEWS[level]
	for view_name: String in views:
		var view: Array = views[view_name]
		world.apply_preset(view[3])
		camera.fov = view[2]
		var pos: Vector3 = view[0]
		# Cameras stand 1.7 m over the ground or the water, like the player's eye.
		pos.y += maxf(world.height_at(pos.x, pos.z), world.layout.water_level()) + 1.7
		camera.global_position = pos
		camera.look_at(view[1], Vector3.UP)
		for i in 30:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s.png" % [out_dir, view_name])
		print("saved ", view_name)
	get_tree().quit()
