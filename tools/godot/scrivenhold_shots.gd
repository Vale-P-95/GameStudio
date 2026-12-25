## Takes the evidence screenshots of Scrivenhold (needs a display or xvfb).
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/scrivenhold_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (level coordinates), fov, preset or hour].
extends Node

const LEVEL := "res://src/levels/scrivenhold/scrivenhold_world.tscn"
const VIEWS := {
	# As in the two concepts: the avenue on a wet night, the market on a golden morning.
	"cartai": [Vector3(33.5, 16.4, -10.0), Vector3(54.0, 14.4, -21.0), 72.0, "22.0"],
	"cartai_alto": [Vector3(50.0, 40.0, 16.0), Vector3(50.0, 12.0, -28.0), 55.0, "22.0"],
	"cartai_giorno": [Vector3(33.5, 16.4, -10.0), Vector3(54.0, 14.4, -21.0), 72.0, "11.0"],
	"lampionai": [Vector3(46.0, 16.0, -31.0), Vector3(46.0, 19.0, -54.0), 68.0, "22.0"],
	"botteghe": [Vector3(22.2, 2.4, 71.0), Vector3(18.6, 4.4, 56.0), 68.0, "22.0"],
	"ovest": [Vector3(4.0, 55.0, 60.0), Vector3(-42.0, 6.0, 10.0), 60.0, "11.0"],
	"chiostro": [Vector3(-33.0, 36.0, 30.0), Vector3(-42.0, 6.0, 8.0), 55.0, "11.0"],
	"cartiera": [Vector3(-95.0, 34.0, 80.0), Vector3(-64.0, 4.0, 32.0), 60.0, "11.0"],
	"ovest_notte": [Vector3(-22.0, 18.0, -14.0), Vector3(-44.0, 10.0, -36.0), 68.0, "22.0"],
	"west_terraces": [Vector3(-14.0, 30.0, 72.0), Vector3(-36.0, 3.0, 42.0), 62.0, "11.0"],
	"west_stairs": [Vector3(-31.4, 1.8, 74.0), Vector3(-31.8, 5.0, 50.0), 68.0, "11.0"],
	"west_hoist": [Vector3(-34.5, 2.0, 19.0), Vector3(-33.0, 11.5, 9.0), 66.0, "11.0"],
	"west_books": [Vector3(-34.5, 2.2, -5.0), Vector3(-42.0, 14.0, -14.0), 68.0, "11.0"],
	"west_foundry": [Vector3(-36.2, 2.0, -41.0), Vector3(-41.6, 13.2, -45.2), 68.0, "22.0"],
	"west_gate": [Vector3(-13.0, 1.9, 32.0), Vector3(-20.0, 8.0, 26.0), 72.0, "11.0"],
	"west_mill": [Vector3(-88.0, 9.0, 62.0), Vector3(-64.0, 3.0, 40.0), 64.0, "11.0"],
	"viale": [Vector3(1.5, 2.2, 81.0), Vector3(-0.8, 12.6, 40.0), 58.0, "22.0"],
	"canale": [Vector3(-13.0, 2.6, 68.0), Vector3(-9.5, 6.0, 40.0), 66.0, "22.0"],
	"canale_riva": [Vector3(-6.4, 4.3, 61.0), Vector3(-10.4, 1.0, 46.0), 66.0, "22.0"],
	"chiatta": [Vector3(-7.2, 6.4, 37.5), Vector3(-9.6, 0.6, 45.0), 55.0, "22.0"],
	"canale_ponte": [Vector3(-9.5, 3.4, 61.0), Vector3(-9.5, 2.2, 45.0), 58.0, "22.0"],
	"acquedotto": [Vector3(2.0, 3.6, 54.0), Vector3(1.5, 12.0, 28.0), 72.0, "22.0"],
	"mescita": [Vector3(6.0, 3.6, 51.0), Vector3(13.0, 3.0, 43.0), 66.0, "22.0"],
	"riti": [Vector3(-7.0, 3.0, 66.0), Vector3(-15.0, 1.4, 57.0), 66.0, "22.0"],
	"insegne": [Vector3(5.0, 3.4, 66.0), Vector3(13.5, 4.2, 52.0), 66.0, "22.0"],
	"bucato": [Vector3(22.0, 6.0, 60.0), Vector3(22.0, 8.0, 40.0), 68.0, "22.0"],
	"giardino_pensile": [Vector3(52.0, 13.0, 37.0), Vector3(42.0, 5.0, 12.0), 70.0, "22.0"],
	"pergola": [Vector3(38, 7.6, 29), Vector3(31, 6.8, 19), 62.0, "22.0"],
	"viale_alto": [Vector3(1.5, 46.0, 118.0), Vector3(1.5, 4.0, 10.0), 50.0, "22.0"],
	"mercato": [Vector3(47.8, 8.0, 83.6), Vector3(43.8, 3.6, 67.0), 75.0, "9.5"],
	"mercato_alto": [Vector3(66.0, 38.0, 104.0), Vector3(46.0, 2.0, 52.0), 52.0, "9.5"],
	"porta": [Vector3(6.0, 2.0, 138.0), Vector3(1.5, 12.0, 90.0), 70.0, "18.0"],
	"arrivo": [Vector3(20.0, 2.0, 206.0), Vector3(4.0, 14.0, 60.0), 62.0, "18.0"],
	"chiusa": [Vector3(-6.0, 1.8, 66.0), Vector3(-10.0, 2.6, 52.0), 74.0, "22.0"],
	# Concept 205, the courtyard of the Great Archive, and its two working sides.
	"cortile": [Vector3(1.5, 3.2, 7.4), Vector3(1.5, 18.6, -28.0), 74.0, "22.0"],
	"torre": [Vector3(1.5, 3.0, -11.0), Vector3(1.5, 14.0, -30.0), 62, "22.0"],
	"cortile_gru": [Vector3(5.0, 2.4, -13.0), Vector3(19.0, 15.6, -28.0), 70.0, "22.0"],
	"cortile_ovest": [Vector3(-9.0, 2.4, -1.0), Vector3(-21.0, 15.2, -14.0), 72.0, "22.0"],
	"piazza": [Vector3(3.0, 1.9, 4.0), Vector3(0.5, 25.0, -30.0), 78.0, "22.0"],
	"giardino": [Vector3(58.0, 2.2, 15.5), Vector3(43.0, 10.0, 36.0), 76.0, "9.5"],
	"corte": [Vector3(47.2, 1.9, 63.6), Vector3(39.0, 5.0, 50.0), 78.0, "9.5"],
	"fontana": [Vector3(37.2, 1.9, 77.4), Vector3(46.5, 3.9, 68.0), 78.0, "9.5"],
	"giorno": [Vector3(4.0, 1.8, 50.0), Vector3(-2.0, 10.0, 10.0), 76.0, "9.5"],
	# Ground and cut stone, for the plate of rocks and terrains.
	"lastricato": [Vector3(46.0, 3.2, 65.5), Vector3(39.0, 2.4, 57.0), 66.0, "11.0"],
	"piede_mura": [Vector3(23.0, 2.2, 101.5), Vector3(29.0, 0.3, 95.5), 64.0, "11.0"],
	"banchina": [Vector3(-10.6, 3.0, 66.5), Vector3(-7.8, -1.0, 60.0), 62.0, "11.0"],
	"soglia": [Vector3(2.6, 3.0, 114.5), Vector3(2.0, 0.0, 104.0), 66.0, "11.0"],
	"soglia_bordo": [Vector3(5.6, 2.0, 103.6), Vector3(12.0, -0.4, 104.2), 62.0, "11.0"],
	"viale_giorno": [Vector3(4.5, 2.6, 68.5), Vector3(-1.0, 0.6, 60.0), 66.0, "11.0"],
	"citta": [Vector3(-120.0, 70.0, 170.0), Vector3(20.0, 0.0, 10.0), 50.0, "16.0"],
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
	var world: ScrivenholdWorld = load(LEVEL).instantiate()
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
		for i in 3:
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


func _above(world: ScrivenholdWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


## `light` is the name of a preset, or an hour of the day cycle ("9.5"), as in the game.
func _set_light(world: ScrivenholdWorld, light: String) -> void:
	if not light.is_valid_float():
		world.apply_preset(light)
		return
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	var night := light.to_float() > 19.0 or light.to_float() < 5.5
	world.apply_preset("hold_night" if night else "hold_noon")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
