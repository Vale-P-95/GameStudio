## Takes the evidence screenshots of the Cedar Deep blockout (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/cedar_deep_shots.tscn -- <out_dir>
## Writes top.png, yard.png, leshy.png, watch_ridge.png and great_cedars.png.
extends Node

const VIEWS := {
	"top": [Vector3(0, 1300, 0), Vector3(0, 0, 0), 40.0, "cedar_noon"],
	"yard": [Vector3(-90, 40, 440), Vector3(-40, 5, 380), 70.0, "cedar_morning"],
	"leshy": [Vector3(-190, 140, 400), Vector3(-190, 20, 250), 60.0, "cedar_noon"],
	"watch_ridge": [Vector3(30, 40, -10), Vector3(85, 25, -95), 70.0, "cedar_dusk"],
	"great_cedars": [Vector3(-20, 130, -150), Vector3(-20, 95, -300), 70.0, "cedar_fires"],
}


func _ready() -> void:
	var out_dir := "user://shots"
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out_dir = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: CedarDeepWorld = (
		load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = true
	add_child(world)
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch and would cover every shot.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	await get_tree().process_frame
	for view_name: String in VIEWS:
		var view: Array = VIEWS[view_name]
		camera.fov = view[2]
		var env: Environment = (world.get_node("WorldEnvironment") as WorldEnvironment).environment
		world.apply_preset(view[3])
		env.fog_enabled = view_name != "top"
		env.fog_density *= 0.35
		var eye: Vector3 = view[0]
		eye.y = maxf(eye.y, world.height_at(eye.x, eye.z) + 18.0)
		camera.global_position = eye
		camera.look_at(view[1], Vector3.FORWARD if view_name == "top" else Vector3.UP)
		for i in 10:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s.png" % [out_dir, view_name])
		print("saved ", view_name)
	get_tree().quit()
