## Takes the evidence screenshots of the Floe (needs a display or xvfb).
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/floe_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (level coordinates), fov, preset or hour].
extends Node

const VIEWS := {
	# The camp from the bluff on its south-east, as in its concept.
	"campo": [Vector3(-1.0, 12.5, 82.0), Vector3(4.0, 13.0, 14.0), 62.0, "17.6"],
	"riva": [Vector3(-6.0, 7.5, 57.0), Vector3(-9.0, 12.0, 14.0), 72.0, "17.6"],
	"alto": [Vector3(2.0, 42.0, 84.0), Vector3(1.0, 11.0, 14.0), 56.0, "17.6"],
	"fuoco": [Vector3(13.0, 2.4, 60.0), Vector3(-8.0, 13.0, 18.0), 75.0, "17.6"],
	"grotta": [Vector3(20.0, 1.8, 12.0), Vector3(24.0, 14.5, -8.0), 75.0, "17.6"],
	"scala": [Vector3(-2.0, 1.8, 8.0), Vector3(5.0, 16.0, -14.0), 75.0, "17.6"],
	"cresta": [Vector3(8.0, 1.8, 160.0), Vector3(2.0, 13.0, 100.0), 75.0, "17.6"],
	"piano": [Vector3(6.0, 1.8, -30.0), Vector3(40.0, 26.0, -84.0), 75.0, "12.0"],
	"baia": [Vector3(-8.0, 2.4, -148.0), Vector3(-60.0, 11.0, -170.0), 72.0, "20.5"],
	"ossa": [Vector3(-15.0, 1.8, -66.0), Vector3(-28.0, 13.4, -88.0), 72.0, "17.6"],
	"arco": [Vector3(-31.0, 1.8, -122.0), Vector3(-34.0, 14.6, -150.0), 72.0, "17.6"],
	"arrivo": [Vector3(14.6, 1.8, 243.0), Vector3(14.0, 15.0, 200.0), 70.0, "17.6"],
	"arco_vicino": [Vector3(-31.0, 1.8, -127.0), Vector3(-33.5, 14.2, -141.0), 68.0, "14.0"],
	"scoglio": [Vector3(-12.4, 2.2, -102.0), Vector3(-12.4, 12.4, -113.0), 62.0, "14.0"],
	"rupe": [Vector3(-14.0, 3.0, 30.0), Vector3(14.0, 15.0, 4.0), 68.0, "14.0"],
	"crepaccio": [Vector3(66.6, 2.6, 226.0), Vector3(58.0, 9.0, 203.0), 72.0, "14.0"],
	"crepaccio_alto": [Vector3(66.0, 34.0, 252.0), Vector3(50.0, 11.0, 172.0), 66.0, "17.6"],
	"crepaccio_borgo": [Vector3(35.0, 2.6, 82.0), Vector3(38.0, 10.0, 62.0), 72.0, "14.0"],
	"zanne": [Vector3(-8.9, 2.0, 94.2), Vector3(2.5, 14.8, 84.4), 60.0, "14.0"],
	"confine": [Vector3(-14.1, 2.0, -22.6), Vector3(-12.7, 13.4, -13.7), 60.0, "14.0"],
	"albero": [Vector3(-11.1, 2.0, 120.9), Vector3(-13.2, 13.5, 130.7), 60.0, "14.0"],
	"tronco": [Vector3(-7.1, 2.0, 33.1), Vector3(-4.4, 12.1, 40.7), 60.0, "14.0"],
	"ceppo": [Vector3(33.8, 2.0, 36.5), Vector3(30.9, 11.8, 41.8), 60.0, "14.0"],
	"arbusti": [Vector3(-3.3, 2.0, 36.8), Vector3(0.6, 11.7, 32.3), 60.0, "14.0"],
	"flora_a": [Vector3(22.9, 1.3, 83.3), Vector3(20.3, 11.4, 80.7), 60.0, "14.0"],
	"flora_b": [Vector3(20.4, 1.3, 17.5), Vector3(17.8, 11.5, 14.9), 60.0, "14.0"],
	"passerella": [Vector3(-26.3, 2.6, 132.5), Vector3(-27.6, 11.8, 125.6), 60.0, "14.0"],
	"fessura": [Vector3(-3.6, 3.0, -10.3), Vector3(-6.8, 11.4, -15.4), 60.0, "14.0"],
	"frittelle": [Vector3(-128.2, 4.0, -216.6), Vector3(-125.5, 10.0, -205.9), 60.0, "14.0"],
	"paletti": [Vector3(-26.1, 1.8, -0.7), Vector3(-27.8, 12.0, 4.0), 60.0, "14.0"],
	"mobili": [Vector3(12.5, 2.0, 44.0), Vector3(7.0, 11.8, 35.0), 65.0, "14.0"],
	"letto": [Vector3(21.0, 2.0, 44.5), Vector3(21.5, 11.6, 34.0), 65.0, "14.0"],
	"banco": [Vector3(-4.5, 2.0, 57.5), Vector3(-7.8, 11.8, 53.2), 60.0, "14.0"],
	"cucina": [Vector3(9.2, 2.2, 49.2), Vector3(5.0, 11.8, 43.0), 65.0, "14.0"],
	"arnesi": [Vector3(3.5, 2.0, 30.5), Vector3(0.8, 11.8, 26.4), 65.0, "14.0"],
	"relitto": [Vector3(27.0, 3.0, 120.0), Vector3(34.0, 12.0, 108.0), 65.0, "14.0"],
	"rudere": [Vector3(-8.0, 3.0, -80.0), Vector3(-5.0, 11.8, -90.0), 65.0, "14.0"],
	"reti": [Vector3(17.0, 2.0, 70.0), Vector3(13.4, 11.8, 64.8), 60.0, "14.0"],
	"tamburo": [Vector3(12.4, 2.0, 44.2), Vector3(11.07, 11.8, 42.1), 55.0, "14.0"],
	"nave": [Vector3(-1.1, 5.0, 227.8), Vector3(-28.0, 17.4, 226.0), 65.0, "14.0"],
	"sorgente": [Vector3(41.0, 4.0, -4.0), Vector3(52.0, 19.6, -4.0), 65.0, "14.0"],
	"scogliera": [Vector3(-58.4, 3.0, -226.4), Vector3(-64.0, 13.1, -214.0), 65.0, "14.0"],
	"costole": [Vector3(67.0, 4.0, 165.8), Vector3(72.0, 23.8, 182.0), 65.0, "14.0"],
	"rito": [Vector3(-16.7, 2.0, -50.2), Vector3(-11.4, 13.7, -52.9), 60.0, "14.0"],
	"forziere": [Vector3(-10.8, 2.0, 54.3), Vector3(-9.8, 11.8, 50.0), 55.0, "14.0"],
	"lanterne": [Vector3(1.8, 2.0, 37.7), Vector3(2.8, 12.5, 31.8), 60.0, "14.0"],
	"campane": [Vector3(6.8, 2.0, 44.2), Vector3(11.8, 13.2, 49.1), 60.0, "14.0"],
	"camp_sorgente": [Vector3(20.0, 22.0, -64.0), Vector3(20.0, 17.0, -92.0), 65.0, "14.0"],
	"camp_riparo": [Vector3(21.0, 18.6, -83.0), Vector3(17.0, 17.8, -95.0), 65.0, "14.0"],
	"camp_foche": [Vector3(-34.0, 19.0, -44.0), Vector3(-58.0, 10.5, -63.0), 65.0, "14.0"],
	"camp_foche_vicino": [Vector3(-46.0, 13.0, -57.0), Vector3(-60.0, 11.0, -63.0), 65.0, "14.0"],
	"camp_faro": [Vector3(118.0, 30.0, 104.0), Vector3(146.0, 25.0, 118.0), 65.0, "14.0"],
	"camp_faro_sera": [Vector3(70.0, 24.0, 60.0), Vector3(146.0, 26.0, 118.0), 55.0, "19.5"],
	"camp_foche_alto": [Vector3(-50.0, 48.0, -60.0), Vector3(-50.5, 10.0, -62.0), 65.0, "14.0"],
	"camp_foche_rampa": [Vector3(-38.0, 14.5, -55.0), Vector3(-47.0, 10.5, -62.0), 65.0, "14.0"],
	"camp_faro_vicino": [Vector3(128.0, 26.0, 104.0), Vector3(146.0, 25.0, 118.0), 65.0, "14.0"],
	"camp_foche_riva": [Vector3(-40.0, 13.4, -55.0), Vector3(-44.5, 10.6, -62.5), 60.0, "14.0"],
	"mercato": [Vector3(6.0, 9.0, 128.0), Vector3(4.0, 12.0, 102.0), 65.0, "14.0"],
	"mercato_nord": [Vector3(30.0, 4.0, 88.0), Vector3(2.0, 12.0, 107.0), 65.0, "14.0"],
	"muri": [Vector3(20.0, 6.0, 140.0), Vector3(6.0, 12.5, 123.0), 65.0, "14.0"],
	"muri_nord": [Vector3(-6.0, 6.0, 222.0), Vector3(-19.0, 12.0, 209.0), 65.0, "14.0"],
	"angoli_sorgente": [Vector3(19.0, 3.5, -77.0), Vector3(18.0, 17.0, -88.0), 65.0, "14.0"],
	"vetta": [Vector3(112.0, 3.0, 86.0), Vector3(120.0, 26.0, 93.0), 65.0, "14.0"],
	"bott_pellicce": [Vector3(1.7, 2.8, 103.1), Vector3(-7.25, 12.6, 104.21), 65.0, "14.0"],
	"bott_ossa": [Vector3(28.3, 2.8, 122.5), Vector3(35.66, 12.6, 127.67), 65.0, "14.0"],
	"bott_olio": [Vector3(-4.1, 2.8, 104.2), Vector3(-13.07, 12.6, 104.08), 65.0, "14.0"],
	"bott_slitte": [Vector3(21.0, 2.8, 135.2), Vector3(25.63, 12.6, 142.86), 65.0, "14.0"],
	"finestra": [Vector3(5.7, 1.8, 122.8), Vector3(8.44, 12.0, 126.37), 65.0, "14.0"],
	# Ground, ice and rock, for the plate of rocks and terrains.
	"riva_ghiaccio": [Vector3(-7.0, 5.0, 54.0), Vector3(-32.0, 10.5, 76.0), 72.0, "14.0"],
	"costa_ghiaccio": [Vector3(-27.0, 4.0, -66.0), Vector3(-52.0, 10.5, -86.0), 72.0, "14.0"],
	"basalto": [Vector3(-27.0, 4.0, -66.0), Vector3(-72.0, 11.0, -83.0), 20.0, "14.0"],
	"piede": [Vector3(35.0, 2.0, 30.0), Vector3(43.5, 11.0, 50.0), 70.0, "14.0"],
	"terra_neve": [Vector3(6.0, 2.2, 152.0), Vector3(0.0, 11.5, 128.0), 70.0, "14.0"],
	"sorgente_vicina": [Vector3(20.5, 3.6, -83.0), Vector3(29.0, 16.4, -91.0), 65.0, "14.0"],
	"notte": [Vector3(10.0, 1.8, 66.0), Vector3(-4.0, 20.0, 10.0), 78.0, "22.0"],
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
	var world: FloeWorld = load("res://src/levels/floe/floe_world.tscn").instantiate()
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
	get_tree().paused = false
	for view_name in wanted:
		var view: Array = VIEWS[view_name]
		camera.fov = view[2]
		await _set_light(world, view[3])
		# As in the game, but the Compatibility renderer turns the glow into a dark frame.
		world.environment.glow_enabled = (
			RenderingServer.get_current_rendering_method() == "forward_plus"
			and OS.get_environment("SHOTS_LOW") != "1"
		)
		# The game spreads the reflected sky over many frames: here it must be ready at once, or
		# the sea of the night mirrors the sky of the day.
		world.environment.sky.process_mode = Sky.PROCESS_MODE_QUALITY
		camera.global_position = _above(world, view[0])
		camera.look_at(view[1])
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
		print("saved %s: %d draw calls, %d primitives" % [view_name, draws, tris])
	# The teardown of the level takes minutes on a software renderer: leave at once.
	OS.kill(OS.get_process_id())


func _above(world: FloeWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


## `light` is the name of a preset, or an hour of the day cycle ("9.5"), as in the game.
func _set_light(world: FloeWorld, light: String) -> void:
	if not light.is_valid_float():
		world.apply_preset(light)
		return
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	world.apply_preset("floe_day")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
