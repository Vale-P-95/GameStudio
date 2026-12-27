## Takes the evidence screenshots of Cedar Deep (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/cedar_deep_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (same), fov, light preset or hour].
extends Node

const VIEWS := {
	# The gorge of the Cedar Run, from the eye of the player and from above, as in its concept.
	"gola": [Vector3(11.0, 7.0, 81.0), Vector3(10.5, 5.5, 50), 74.0, "11.0"],
	"gola_alto": [Vector3(20, 46, 104), Vector3(9, 0, 46), 58.0, "11.0"],
	"gola_fondo": [Vector3(22, 1.7, 68), Vector3(5, 7, 36), 78.0, "cedar_noon"],
	"gola_ponte": [Vector3(-3, 1.8, 57), Vector3(15, 1.5, 39.0), 75.0, "cedar_noon"],
	"gola_guado": [Vector3(-13, 1.7, -4), Vector3(-1, 5, 26), 75.0, "cedar_noon"],
	"sentiero": [Vector3(-34, 1.8, 91), Vector3(-8, 3, 60), 70.0, "cedar_morning"],
	"cantiere": [Vector3(-90, 20, 440), Vector3(-40, 5, 380), 70.0, "cedar_morning"],
	"cantiere_terra": [Vector3(-66, 1.8, 398), Vector3(-36, 4, 372), 72.0, "cedar_morning"],
	# The loggers' village at the Timber Yard, as in its concept and from the four levels.
	"villaggio": [Vector3(-27.0, 3.2, 416.5), Vector3(-25, 5.0, 390), 70.0, "9.5"],
	"villaggio_alto": [Vector3(-34, 44, 436), Vector3(-22, 0, 388), 60.0, "9.5"],
	# From the hump of the road and from the four corners: the frames compared with the plate.
	"villaggio_tavola": [Vector3(-27.0, 5.2, 421.0), Vector3(-25.0, 4.4, 390.0), 62.0, "9.5"],
	"villaggio_arrivo": [Vector3(-33.0, 2.6, 427.0), Vector3(-25.0, 4.0, 390.0), 70.0, "9.5"],
	"villaggio_cedri": [Vector3(-31.0, 1.7, 393.0), Vector3(-21.0, 9.0, 378.0), 80.0, "9.5"],
	"villaggio_ritorno": [Vector3(-36.0, 1.7, 366.0), Vector3(-24.0, 5.0, 392.0), 75.0, "9.5"],
	"villaggio_balconata": [Vector3(-9.6, 1.7, 400.6), Vector3(-34.0, -4.0, 392.0), 80.0, "9.5"],
	"cresta_sentiero": [Vector3(87.5, 1.8, -99), Vector3(89, 1.4, -124), 72.0, "cedar_noon"],
	"villaggio_strada": [Vector3(-31, 1.7, 401), Vector3(-34, 6, 372), 75.0, "cedar_morning"],
	"villaggio_terrazza": [Vector3(-12, 1.8, 397), Vector3(-36, 3, 386), 75.0, "cedar_morning"],
	# The water sawmill on the Cedar Run (plate 36).
	"segheria": [Vector3(53.0, 4.5, 219.0), Vector3(50.0, 3.0, 196.0), 70.0, "cedar_morning"],
	"segheria_fiume": [Vector3(70.0, 5.0, 216.0), Vector3(52.0, 1.0, 195.0), 66.0, "cedar_noon"],
	"segheria_alto": [Vector3(28.0, 34.0, 246.0), Vector3(40.0, 0.0, 198.0), 60.0, "11.0"],
	"capanna_radici": [Vector3(27.0, 2.2, 204.0), Vector3(12.0, 2.5, 195.0), 72.0, "cedar_morning"],
	"capanne": [Vector3(34.0, 2.0, 232.0), Vector3(18.0, 3.0, 198.0), 72.0, "cedar_morning"],
	# The small nuclei among the cedars (plates of 24/12): rope village, apiary, hunters.
	"funi": [Vector3(2.0, 2.4, 278.0), Vector3(-12.0, 8.0, 248.0), 75.0, "cedar_morning"],
	"funi_alto": [Vector3(-4.0, 13.0, 276.0), Vector3(-13.0, 6.0, 248.0), 72.0, "11.0"],
	"funi_ponte": [Vector3(14.0, 8.2, 259.0), Vector3(-30.0, 6.0, 243.0), 75.0, "cedar_noon"],
	"apicoltori": [Vector3(-108.0, 3.6, 398.0), Vector3(-117.0, 0.8, 387.0), 70.0, "cedar_morning"],
	"apicoltori_alto": [Vector3(-108.0, 10.0, 401.0), Vector3(-116.0, 0.0, 388.0), 65.0, "11.0"],
	"cacciatori": [Vector3(70.0, 3.2, 452.0), Vector3(66.0, 2.0, 437.0), 72.0, "cedar_morning"],
	"cacciatori_alto": [Vector3(72.0, 10.0, 451.0), Vector3(66.0, 0.0, 438.0), 68.0, "11.0"],
	# The watch of the cedar bridge, the House of the Lantern, the Weeping Hollow (plates 115-117).
	"portineria": [Vector3(7.0, 18.0, 47.4), Vector3(26.0, 4.5, 38.2), 72.0, "cedar_dusk"],
	"portineria_dentro": [Vector3(23.2, 2.2, 37.1), Vector3(28.6, 2.3, 38.5), 88.0, "cedar_dusk"],
	"stendardi": [Vector3(12.4, 1.8, 39.0), Vector3(20.0, 3.4, 31.5), 70.0, "cedar_noon"],
	"casa_lume": [Vector3(39.6, 2.2, 291.0), Vector3(48.0, 12.5, 272.0), 76.0, "cedar_dusk"],
	"casa_lume_ponte": [Vector3(26.4, 9.6, 263.6), Vector3(47.0, 12.0, 271.2), 78.0, "cedar_dusk"],
	"casa_lume_dentro": [Vector3(45.9, 9.4, 270.7), Vector3(50.0, 9.2, 272.2), 92.0, "cedar_dusk"],
	"conca": [Vector3(-42.0, 4.0, 180.0), Vector3(-37.0, 3.0, 158.0), 70.0, "cedar_noon"],
	"conca_alto": [Vector3(-38.0, 13.0, 187.0), Vector3(-38.0, 1.0, 162.0), 66.0, "cedar_noon"],
	"conca_tettoia": [Vector3(-37.5, 1.8, 166.0), Vector3(-49.0, 1.6, 168.5), 76.0, "cedar_noon"],
	"conca_grotta": [Vector3(-29.0, 1.8, 157.0), Vector3(-27.3, 1.1, 150.5), 84.0, "cedar_noon"],
	# Objects of plates 100-113.
	"oggetti_cantiere": [Vector3(-20, 6.0, 414), Vector3(-28, 1.0, 388), 72.0, "cedar_morning"],
	"oggetti_campo": [Vector3(-46, 5.0, 134), Vector3(-61, 1.0, 119), 72.0, "cedar_noon"],
	"oggetti_santuario": [Vector3(-183, 3.0, 253), Vector3(-192, 2.0, 265), 72.0, "cedar_noon"],
	"oggetti_rovine": [Vector3(-40, 5.0, -142), Vector3(-54, 4.0, -162), 72.0, "cedar_noon"],
	"oggetti_rupe": [Vector3(-36, 3.0, 128), Vector3(-50, 4.0, 138), 72.0, "cedar_noon"],
	"oggetti_strada": [Vector3(-124, 2.0, 437), Vector3(-92, 1.0, 437), 72.0, "cedar_morning"],
	"flora_ceppo": [Vector3(-322, 5.0, 70), Vector3(-336, 3.0, 55), 72.0, "cedar_noon"],
	"flora_pozzo": [Vector3(58, 6.0, -268), Vector3(58, 1.5, -256), 72.0, "cedar_noon"],
	"corno": [Vector3(28, 4.0, 24), Vector3(40, 3.0, 15), 72.0, "cedar_noon"],
	"storia_registro": [Vector3(-55, 2.5, 126), Vector3(-51.5, 1.2, 123), 72.0, "cedar_noon"],
	"storia_panca": [Vector3(-78, 2.5, 112), Vector3(-74.7, 0.8, 114.3), 72.0, "cedar_noon"],
	"storia_resina": [Vector3(-129, 2.5, 431), Vector3(-132.4, 1.0, 428.5), 72.0, "cedar_noon"],
	"storia_pigne": [Vector3(-58.5, 2.5, -93), Vector3(-61.7, 0.6, -95.1), 72.0, "cedar_noon"],
	"roccia_dirupo": [Vector3(-398, 6, -96), Vector3(-411, 4, -104), 72.0, "cedar_noon"],
	"roccia_gradini": [Vector3(-348, 4, 40), Vector3(-357, 1.5, 41.4), 72.0, "cedar_noon"],
	"roccia_arco": [Vector3(-49, 3.5, -162), Vector3(-38.6, 2, -169), 72.0, "cedar_noon"],
	"roccia_masso": [Vector3(-297, 4, 208), Vector3(-305, 2, 200), 72.0, "cedar_noon"],
	"acqua_gradoni": [Vector3(-44, 5, -92), Vector3(-47, 2, -105), 72.0, "cedar_noon"],
	"acqua_guado": [Vector3(-24, 4, -51), Vector3(-33, 2, -56), 72.0, "cedar_noon"],
	"acqua_chiusa": [Vector3(50.0, 4.5, 174.0), Vector3(56.0, 1.0, 163.0), 72.0, "cedar_noon"],
	"acqua_canale": [Vector3(61.0, 2.2, 190.0), Vector3(69.0, 2.6, 185.5), 80.0, "cedar_noon"],
	"acqua_ponte": [Vector3(133, 3.5, 385), Vector3(122, 1.5, 392), 72.0, "cedar_noon"],
	"acqua_polla": [Vector3(106.8, 2.4, 369.2), Vector3(102.8, 1.0, 360.8), 72.0, "cedar_noon"],
	"polla_vicino": [Vector3(105.4, 2.0, 366.2), Vector3(102.8, 0.3, 361.2), 70.0, "cedar_noon"],
	"torrente_cascata": [Vector3(37.6, 3.2, 115.5), Vector3(34.6, 2.0, 105.0), 70.0, "cedar_noon"],
	"torrente_salti": [Vector3(43.6, 3.0, 135.5), Vector3(40.5, 0.6, 123.0), 72.0, "cedar_noon"],
	"torrente_pozza": [Vector3(82.0, 2.6, 268.0), Vector3(88.0, 0.2, 277.0), 72.0, "cedar_noon"],
	"torrente_valle": [Vector3(79.0, 4.0, 262.0), Vector3(84.5, 0.0, 250.0), 72.0, "cedar_morning"],
	"scivolo": [Vector3(34.6, 2.5, 172), Vector3(36, 2.0, 188), 72.0, "cedar_noon"],
	"oggetti_rocce": [Vector3(-180, 4.0, 48), Vector3(-169, 3.0, 57), 72.0, "cedar_noon"],
	"oggetti_arco": [Vector3(347, 3.0, 73), Vector3(357, 3.0, 79), 72.0, "cedar_noon"],
	# Ground and rock, for the plate of rocks and terrains.
	"rupe": [Vector3(-41.8, 2.2, 175.0), Vector3(-43.3, 5.0, 160.0), 72.0, "cedar_noon"],
	"rupe_leshy": [Vector3(-249, 2.2, 190), Vector3(-259, 3, 172), 72.0, "cedar_noon"],
	"rupe_sud": [Vector3(-80.0, 2.2, 470.0), Vector3(-77.0, 5.0, 486.0), 72.0, "cedar_noon"],
	"terra": [Vector3(-60, 3.0, 120), Vector3(-63, 0.0, 128), 70.0, "cedar_noon"],
	"guado": [Vector3(48.5, 1.7, 150.0), Vector3(47.3, 0.0, 142.5), 65.0, "cedar_noon"],
	"riva": [Vector3(47.5, 1.7, 145.5), Vector3(52.0, 0.9, 140.0), 65.0, "cedar_noon"],
	"guado_nord": [Vector3(-45.0, 1.7, -150.0), Vector3(-50.5, 0.0, -156.0), 65.0, "cedar_noon"],
	"leshy": [Vector3(-150, 1.8, 280), Vector3(-190, 3, 250), 65.0, "cedar_noon"],
	"cresta": [Vector3(58, 1.8, -38), Vector3(85, 14, -95), 70.0, "cedar_dusk"],
	"grandi_cedri": [Vector3(5, 1.8, -245), Vector3(-28, 14, -318), 70.0, "cedar_fires"],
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
	var world: CedarDeepWorld = (
		load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	if OS.get_environment("SHOTS_LOW") == "1":
		world.apply_quality(false)
	# Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
	var ground := world.terrain.material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	print("built in %d ms" % (Time.get_ticks_msec() - started))
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	# The shader warm-up screen would cover the first views with black.
	var warmup := get_node_or_null("/root/PipelineWarmup")
	# The warm-up also draws effects and creatures in front of the camera: away with it.
	if warmup != null:
		warmup.queue_free()
	get_tree().paused = false
	for view_name in wanted:
		# "banco3" looks at the fourth bank of red earth from below.
		var view: Array = VIEWS.get(view_name, [])
		if view.is_empty():
			view = _bank_view(world, view_name.trim_prefix("banco").to_int())
		camera.fov = view[2]
		await _set_light(world, view[3])
		# The Compatibility renderer of these shots turns the glow into a dark frame.
		world.environment.glow_enabled = false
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
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, view_name])
		var memory := RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_VIDEO_MEM_USED
		)
		var report := "saved %s: %d draw calls, %d primitives, %d MB of video memory"
		print(report % [view_name, draws, tris, memory / 1048576])
	# The teardown of the level takes minutes on a software renderer: leave at once.
	OS.kill(OS.get_process_id())


func _above(world: CedarDeepWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


## `light` is the name of a preset, or an hour of the day cycle ("9.5"), as in the game.
func _set_light(world: CedarDeepWorld, light: String) -> void:
	if not light.is_valid_float():
		world.apply_preset(light)
		return
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	world.apply_preset("cedar_noon")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true


## The bank of red earth number `index`, seen by a player five metres below it.
func _bank_view(world: CedarDeepWorld, index: int) -> Array:
	var spots: Array[Transform3D] = world.get("_bank_spots")
	print("banks: %d" % spots.size())
	var spot := spots[index % spots.size()]
	var out := spot.basis.z.normalized()
	var eye := spot.origin + Vector3(out.x, 0.0, out.z).normalized() * 4.6
	var aim := spot.origin - out * 1.2
	return [Vector3(eye.x + 1.0, 1.7, eye.z), Vector3(aim.x, 0.3, aim.z), 65.0, "cedar_noon"]
