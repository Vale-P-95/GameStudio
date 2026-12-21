## Screenshots of the ground materials in the real levels, from the height of the
## third-person camera, with the light presets of the visual bible (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/art/material_maker/ground_shots.tscn -- <out_dir>
## Writes stillmere_<view>.png and cedar_<view>.png.
extends Node

## view name -> [camera x, z, height above ground, look-at x, z, fov, light preset]
const STILLMERE_VIEWS := {
	"landing": [-200.0, 120.0, 4.0, -225.0, 85.0, 62.0, "dawn_fog"],
	"marsh": [-120.0, 60.0, 3.0, -150.0, 30.0, 62.0, "morning_hodag"],
	"slopes": [-190.0, 60.0, 6.0, -150.0, 10.0, 62.0, "morning_hodag"],
}
const CEDAR_VIEWS := {
	"yard": [-70.0, 420.0, 4.0, -45.0, 385.0, 62.0, "cedar_morning"],
	"floor": [-160.0, 330.0, 3.0, -190.0, 290.0, 62.0, "cedar_morning"],
}


func _ready() -> void:
	var out_dir := "user://ground_shots"
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out_dir = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	await _shoot("res://src/levels/stillmere/stillmere_world.tscn", STILLMERE_VIEWS, "%s/stillmere_" % out_dir)
	await _shoot("res://src/levels/cedar_deep/cedar_deep_world.tscn", CEDAR_VIEWS, "%s/cedar_" % out_dir)
	get_tree().quit()


func _shoot(scene_path: String, views: Dictionary, prefix: String) -> void:
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: Node3D = load(scene_path).instantiate()
	world.set("with_player", false)
	world.set("show_poi_labels", false)
	add_child(world)
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch and would cover every shot.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	await get_tree().process_frame
	var env: Environment = (world.get_node("WorldEnvironment") as WorldEnvironment).environment
	for view_name: String in views:
		var v: Array = views[view_name]
		world.get("lighting").apply(v[6], world.get("sun"), env)
		var ground: float = world.call("height_at", v[0], v[1])
		var target: float = world.call("height_at", v[3], v[4])
		camera.fov = v[5]
		camera.global_position = Vector3(v[0], ground + v[2], v[1])
		camera.look_at(Vector3(v[3], target, v[4]), Vector3.UP)
		for i in 12:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s%s.png" % [prefix, view_name])
		print("saved ", prefix, view_name)
	world.queue_free()
	camera.queue_free()
	await get_tree().process_frame
