## Takes the evidence screenshots of the Hollow Plains blockout (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/hollow_plains_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (same), fov, light preset].
extends Node

const VIEWS := {
	"arrivo": [Vector3(2, 2.2, 440), Vector3(-45, 2, 320), 65.0, "plains_morning"],
	"villaggio_vuoto": [Vector3(-34, 5, 346), Vector3(-72, 1, 282), 70.0, "plains_morning"],
	"villaggio_vuoto_alto": [Vector3(-20, 34, 400), Vector3(-65, 0, 290), 60.0, "plains_morning"],
	"villaggio_abitato": [Vector3(-262, 24, 150), Vector3(-312, 2, 70), 62.0, "plains_noon"],
	"sala_capifamiglia": [Vector3(-290, 2.2, 78), Vector3(-318, 4, 98), 65.0, "plains_noon"],
	"cantina": [Vector3(-166, 3, -42), Vector3(-187, 1, -73), 65.0, "plains_dust"],
	"strada_est": [Vector3(226, 5, -20), Vector3(320, 2, -76), 65.0, "plains_dust"],
	"margine_del_cielo": [Vector3(462, 5, -205), Vector3(488, 2, -262), 65.0, "plains_edge"],
	"casa_torre": [Vector3(-392, 5, -330), Vector3(-436, 8, -388), 62.0, "plains_noon"],
	"torrente_secco": [Vector3(212, 4, 10), Vector3(204, 0, -40), 68.0, "plains_noon"],
	"albero_vicino": [Vector3(-44, 1.7, 254), Vector3(-35.5, 3, 247), 65.0, "plains_morning"],
	"boschetto": [Vector3(-38, 2, 392), Vector3(-62, 4, 371), 65.0, "plains_noon"],
	"terreno_vicino": [Vector3(-6, 1.5, 470), Vector3(-10, 0, 464), 65.0, "plains_morning"],
	"edificio_vicino": [Vector3(-50, 1.7, 286), Vector3(-59, 1.8, 273.4), 65.0, "plains_morning"],
	"pozzo_e_carro": [Vector3(-46, 1.7, 304), Vector3(-51, 0.8, 296), 60.0, "plains_morning"],
	"brughiera": [Vector3(-372, 1.8, -300), Vector3(-430, 9, -380), 65.0, "plains_noon"],
	# The four ensemble places, from the eye of the player and from above, as in their concepts.
	"piazza": [Vector3(-303, 1.8, 89.5), Vector3(-298.5, 3.4, 70), 75.0, "plains_morning"],
	"piazza_alto": [Vector3(-284, 34, 118), Vector3(-300, 0, 78), 55.0, "plains_morning"],
	"cortile": [Vector3(-324.5, 1.7, 80.5), Vector3(-344, 3.2, 72), 78.0, "plains_noon"],
	"cortile_alto": [Vector3(-316, 30, 104), Vector3(-341, 0, 73), 55.0, "plains_noon"],
	"vicolo_est": [Vector3(-257, 1.7, 103), Vector3(-276, 3.0, 86), 65.0, "plains_morning"],
	"aia": [Vector3(-49, 1.7, 334), Vector3(-60, 2.8, 298), 70.0, "plains_morning"],
	"aia_alto": [Vector3(-44, 36, 350), Vector3(-60, 0, 298), 58.0, "plains_morning"],
	"porta": [Vector3(-206, 1.8, 188), Vector3(-221, 5, 162), 65.0, "plains_morning"],
	"ovest": [Vector3(-374, 1.8, 69), Vector3(-352, 3.4, 69.5), 78.0, "plains_noon"],
	"borgo": [Vector3(-355, 1.8, -290), Vector3(-414, 6, -362), 42.0, "plains_morning"],
	"borgo_scala": [Vector3(-384.5, 1.8, -345), Vector3(-415, 5, -364), 78.0, "plains_morning"],
	"borgo_alto": [Vector3(-362, 34, -300), Vector3(-420, 0, -368), 55.0, "plains_morning"],
	"panorama": [Vector3(140, 70, 420), Vector3(-160, 0, 120), 60.0, "plains_morning"],
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray(VIEWS.keys())
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var started := Time.get_ticks_msec()
	var world: HollowPlainsWorld = (
		load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	print("built in %d ms" % (Time.get_ticks_msec() - started))
	for marker in get_tree().get_nodes_in_group("poi"):
		(marker.get_node("Pillar") as Node3D).hide()
	for box in get_tree().get_nodes_in_group("creature_placeholder"):
		(box as Node3D).hide()
	for ring in world.find_children("ArenaRing*", "MeshInstance3D", true, false):
		(ring as Node3D).hide()
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for view_name in wanted:
		var view: Array = VIEWS[view_name]
		camera.fov = view[2]
		world.apply_preset(view[3])
		camera.global_position = _above(world, view[0])
		camera.look_at(_above(world, view[1]))
		for i in 4:
			await get_tree().process_frame
		var draws := RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
		)
		var tris := RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
		)
		if world.grass != null:
			var near := 0
			for holder: MultiMeshInstance3D in world.grass.get_children():
				near += holder.multimesh.visible_instance_count
			print("grass cells %d, tufts %d" % [world.grass.cell_count(), near])
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, view_name])
		print("saved %s: %d draw calls, %d primitives" % [view_name, draws, tris])
	get_tree().quit()


func _above(world: HollowPlainsWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)
