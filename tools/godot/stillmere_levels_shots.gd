## Same-framing views of the multi-level pilot (arrival embankment and The Landing).
##
## Usage: godot --path . res://tools/godot/stillmere_levels_shots.tscn -- <out_dir>
extends Node

const VIEWS := {
	"1_arrivo": [Vector3(-135, 20, 560), Vector3(-175, 2, 300), 65.0, "dawn_fog"],
	"2_ponte": [Vector3(-90, 9, 415), Vector3(-148, 5, 445), 65.0, "dawn_fog"],
	"3_gradinata": [Vector3(-205, 9, 140), Vector3(-197, 4, 200), 60.0, "dawn_fog"],
	"4_villaggio": [Vector3(-165, 30, 140), Vector3(-245, 2, 80), 65.0, "dawn_fog"],
	"5_due_piani": [Vector3(-205, 7, 62), Vector3(-262, 4, 95), 70.0, "dawn_fog"],
	"10_santuario": [Vector3(148, 3.6, 176), Vector3(166, 3.6, 126), 62.0, "dawn_fog"],
	"11_santuario_alto": [Vector3(130, 34, 178), Vector3(163, 1, 132), 50.0, "dawn_fog"],
	"8_ingresso": [Vector3(-212, 4.5, 142), Vector3(-238, 3, 80), 65.0, "dawn_fog"],
	"9_terra": [Vector3(-205, 20, 130), Vector3(-255, 2, 82), 60.0, "dawn_fog"],
	"6_approdo": [Vector3(-177, 4.2, 73.5), Vector3(-140, 4.5, 70), 70.0, "dawn_fog"],
	"7_dall_alto": [Vector3(-182, 24, 96), Vector3(-146, 0, 70), 50.0, "dawn_fog"],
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
	world.show_poi_labels = false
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
		env.fog_enabled = false
		camera.global_position = view[0]
		camera.look_at(view[1], Vector3.UP)
		for i in 10:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s.png" % [out_dir, view_name])
		print("saved ", view_name)
	get_tree().quit()
