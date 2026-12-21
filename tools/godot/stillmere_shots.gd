## Takes the evidence screenshots of the Stillmere blockout (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/stillmere_shots.tscn -- <out_dir>
## Writes top.png (whole level from above), village.png, hodag.png, ford.png and hollow.png.
extends Node

const VIEWS := {
	"top": [Vector3(0, 1500, 0), Vector3(0, 0, 0), 40.0, "overcast"],
	"village": [Vector3(-160, 28, 150), Vector3(-215, 3, 85), 70.0, "dawn_fog"],
	"landing": [Vector3(-200, 16, 135), Vector3(-235, 6, 70), 62.0, "dawn_fog"],
	"hodag": [Vector3(-380, 30, -120), Vector3(-425, 1, -178), 70.0, "morning_hodag"],
	"ford": [Vector3(-20, 22, 392), Vector3(20, 0, 350), 70.0, "sunset_ford"],
	"hollow": [Vector3(-190, 60, 60), Vector3(60, 0, -20), 70.0, "tarantasio"],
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
	var world: StillmereWorld = (
		load("res://src/levels/stillmere/stillmere_world.tscn").instantiate()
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
		world.lighting.apply(view[3], world.sun, env)
		env.fog_enabled = view_name != "top"
		camera.global_position = view[0]
		camera.look_at(view[1], Vector3.FORWARD if view_name == "top" else Vector3.UP)
		for i in 10:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s.png" % [out_dir, view_name])
		print("saved ", view_name)
	get_tree().quit()
