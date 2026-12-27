## Takes the evidence screenshots of the Hollow Plains blockout (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/hollow_plains_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (same), fov, light preset].
extends Node

const VIEWS := {
	"guglia": [Vector3(60, 30, -420), Vector3(150, 60, -735), 62.0, "plains_morning"],
	"vicino_corso": [Vector3(-399, 3.0, -329), Vector3(-409, 0.2, -318), 60.0, "13.0"],
	# Ground and rock, for the plate of rocks and terrains.
	"parete_a": [Vector3(-453.6, 2.0, -317.6), Vector3(-446.0, 6.0, -324.9), 66.0, "14.8"],
	"parete_b": [Vector3(-345.2, 2.0, -356.0), Vector3(-354.8, 6.0, -361.0), 66.0, "14.8"],
	"parete_c": [Vector3(-438.7, 2.0, -312.8), Vector3(-436.8, 6.0, -323.0), 66.0, "14.8"],
	"lastre": [Vector3(419.6, 1.7, 23.9), Vector3(414.9, 0.8, 20.3), 62.0, "14.8"],
	"lastre_b": [Vector3(-480.6, 1.9, 501.4), Vector3(-488.2, 0.6, 496.4), 62.0, "14.8"],
	"strada": [Vector3(-206, 2.0, 184), Vector3(-196, 0.0, 197.3), 66.0, "14.8"],
	"letto": [Vector3(196.5, 2.0, -212), Vector3(198.5, 0.0, -233.9), 66.0, "14.8"],
	"prato": [Vector3(-277.3, 1.7, -94.3), Vector3(-272, 0.0, -90), 66.0, "14.8"],
	"sperone": [Vector3(-392, 5, -338), Vector3(-410, 0, -362), 70.0, "14.8"],
	"sperone_alto": [Vector3(-402, 34, -332), Vector3(-409, 0, -360), 60.0, "14.8"],
	"casello": [Vector3(1.6, 2.4, 565), Vector3(-1.4, 2.4, 546), 62.0, "plains_morning"],
	"casello_vicino": [Vector3(-3.6, 1.8, 555), Vector3(-1.2, 2.4, 548), 68.0, "plains_morning"],
	"ingresso": [Vector3(0.5, 2.2, 600), Vector3(-2.0, 2.0, 540), 62.0, "plains_morning"],
	"arrivo": [Vector3(2, 2.2, 440), Vector3(-45, 2, 320), 65.0, "plains_morning"],
	"villaggio_vuoto": [Vector3(-34, 5, 346), Vector3(-72, 1, 282), 70.0, "plains_morning"],
	"frutteto": [Vector3(-50.5, 3.4, 327), Vector3(-60, 1.6, 298), 66.0, "plains_morning"],
	"fontana": [Vector3(-52, 2.0, 309), Vector3(-61, 1.2, 299), 66.0, "plains_morning"],
	"frutto_vicino": [Vector3(-61, 2.0, 330), Vector3(-67, 2.6, 319), 66.0, "plains_morning"],
	"gola": [Vector3(199, 5.0, -38), Vector3(232, 6.0, -88), 66.0, "14.8"],
	"gola_vicino": [Vector3(214, 2.6, -68), Vector3(236, 6.0, -82), 68.0, "14.8"],
	"gola_fronte": [Vector3(196, 9.0, -74), Vector3(230, 6.0, -80), 66.0, "14.8"],
	"cerchio": [Vector3(462, 7.0, -212), Vector3(480, 3.0, -250), 66.0, "14.8"],
	"cerchio_vicino": [Vector3(473, 3.0, -232), Vector3(481, 3.0, -251), 66.0, "14.8"],
	"prop_cloth_tent":
	[Vector3(-24.9, 2.0, 324.3), Vector3(-28.0, 1.0, 318.0), 60.0, "plains_morning"],
	"prop_offering_shrine":
	[Vector3(-38.3, 2.0, 375.8), Vector3(-40.2, 1.0, 372.0), 60.0, "plains_morning"],
	"prop_millstone_remains": [Vector3(11.5, 2.0, 404.9), Vector3(9.0, 1.0, 400.0), 60.0, "14.8"],
	"prop_layered_pillar": [Vector3(126.2, 5.0, 122.7), Vector3(118.5, 4.0, 107.4), 60.0, "14.8"],
	"prop_net_rack": [Vector3(221.9, 2.0, -56.2), Vector3(220.0, 1.0, -60.0), 60.0, "14.8"],
	"prop_dead_tree": [Vector3(259.9, 5.3, 242.3), Vector3(255.0, 2.0, 232.4), 60.0, "14.8"],
	"prop_fallen_trunk": [Vector3(455.4, 2.0, -205.4), Vector3(453.2, 0.5, -209.9), 60.0, "14.8"],
	"prop_root_tangle": [Vector3(-433.0, 1.4, 76.2), Vector3(-434.6, 0.3, 73.0), 60.0, "14.8"],
	"prop_sage_bush": [Vector3(-377.7, 1.2, -375.7), Vector3(-378.9, 0.4, -378.0), 60.0, "14.8"],
	"prop_red_bush": [Vector3(-374.5, 1.2, -302.2), Vector3(-375.7, 0.4, -304.5), 60.0, "14.8"],
	"prop_aia": [Vector3(-52, 6.0, 326), Vector3(-60, 0.8, 296), 74.0, "plains_morning"],
	"prop_gola": [Vector3(204, 6.0, -60), Vector3(222, 0.8, -84), 74.0, "14.8"],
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
	"borgo": [Vector3(-390.04, 9.0, -339.34), Vector3(-422.07, 3.2, -368.19), 52.0, "14.8"],
	"borgo_scala": [Vector3(-390.60, 1.9, -347.84), Vector3(-411.12, 3.4, -367.65), 70.0, "14.8"],
	"borgo_alto": [Vector3(-381.99, 24.0, -334.61), Vector3(-419.51, -4.0, -373.45), 58.0, "14.8"],
	"borgo_corte": [Vector3(-408.38, 1.8, -366.82), Vector3(-428.76, 4.0, -370.08), 80.0, "14.8"],
	"salita": [Vector3(-297.0, 2.6, -198.0), Vector3(-352.0, 5.0, -296.0), 62.0, "14.8"],
	"salita_alto": [Vector3(-255.0, 38.0, -170.0), Vector3(-372.0, 0.0, -310.0), 58.0, "14.8"],
	"grano": [Vector3(-277.0, 2.4, -296.0), Vector3(-303.0, 0.6, -311.0), 60.0, "14.8"],
	"poggio": [Vector3(-318.0, 3.0, -236.0), Vector3(-294.0, 2.0, -258.0), 60.0, "14.8"],
	"borgo_lontano": [Vector3(-322.0, 14.0, -262.0), Vector3(-424.0, 2.0, -374.0), 52.0, "14.8"],
	"borgo_monte": [Vector3(-520.0, 9.0, -440.0), Vector3(-428.0, 6.0, -384.0), 62.0, "14.8"],
	"borgo_arnie": [Vector3(-393.16, 2.2, -375.82), Vector3(-408.84, 1.6, -376.8), 75.0, "14.8"],
	"piazza": [Vector3(-301.0, 1.9, 82.6), Vector3(-298.4, 3.7, 70.0), 76.0, "14.8"],
	"piazza_alto": [Vector3(-286, 30, 108), Vector3(-302, 0, 75), 55.0, "14.8"],
	"cortile": [Vector3(-320.3, 1.8, 78.3), Vector3(-338, 4.2, 74.9), 72.0, "14.8"],
	"cortile_alto": [Vector3(-316, 30, 104), Vector3(-341, 0, 73), 55.0, "14.8"],
	"vicolo_est": [Vector3(-257, 1.7, 103), Vector3(-276, 3.0, 86), 65.0, "plains_morning"],
	"aia": [Vector3(-49, 1.7, 334), Vector3(-60, 2.8, 298), 70.0, "plains_morning"],
	"aia_alto": [Vector3(-44, 36, 350), Vector3(-60, 0, 298), 58.0, "plains_morning"],
	"porta": [Vector3(-206, 1.8, 188), Vector3(-221, 5, 162), 65.0, "plains_morning"],
	"ovest": [Vector3(-374, 1.8, 69), Vector3(-352, 3.4, 69.5), 78.0, "plains_noon"],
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
	if OS.get_environment("SHOTS_LOW") == "1":
		world.apply_quality(false)
	# Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
	var ground := world.terrain.material.shader_override
	ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	print("built in %d ms" % (Time.get_ticks_msec() - started))
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var views := VIEWS.duplicate()
	for spec: Dictionary in world.layout.data.get("views", []):  # views of the zone files
		var eye: Array = spec["eye"]
		var target: Array = spec["target"]
		views[spec["name"]] = [
			Vector3(eye[0], eye[1], eye[2]),
			Vector3(target[0], target[1], target[2]),
			float(spec.get("fov", 62.0)),
			String(spec.get("light", "plains_morning"))
		]
	if args.size() < 2:
		wanted = PackedStringArray(views.keys())
	for view_name in wanted:
		var view: Array = views[view_name]
		camera.fov = view[2]
		await _set_light(world, view[3])
		camera.global_position = _above(world, view[0])
		camera.look_at(_above(world, view[1]))
		for i in 4:
			await get_tree().process_frame
		for ring in world.ground.grass:
			ring.finish()
		await get_tree().process_frame
		var draws := RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
		)
		var tris := RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
		)
		for ring in world.ground.grass:
			print("%s: %d cells, %d patches" % [ring.name, ring.cell_count(), ring.patch_count()])
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, view_name])
		print("saved %s: %d draw calls, %d primitives" % [view_name, draws, tris])
	get_tree().quit()


func _above(world: HollowPlainsWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


## `light` is the name of a preset, or an hour of the day cycle ("15.5").
func _set_light(world: HollowPlainsWorld, light: String) -> void:
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	if not light.is_valid_float():
		world.apply_preset(light)
		return
	world.apply_preset("plains_noon")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
	(world.find_child("CloudShadows", true, false) as Node3D).hide()  # no passing cloud in the frame
