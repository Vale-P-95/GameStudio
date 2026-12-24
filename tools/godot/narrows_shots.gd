## Takes the evidence screenshots of the Narrows (needs a display or xvfb).
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/narrows_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (level coordinates), fov, preset or hour].
extends Node

const VIEWS := {
	# The harbour from the sand to its south-west, as in its concept.
	"porto": [Vector3(15.0, 9.5, 27.0), Vector3(48.0, 17.0, -4.0), 54.0, "15.5"],
	"porto_alto": [Vector3(14.0, 34.0, 60.0), Vector3(38.0, 10.0, -8.0), 58.0, "15.5"],
	"spiaggia": [Vector3(20.0, 1.8, 38.0), Vector3(46.0, 20.0, -6.0), 75.0, "15.5"],
	"banchina": [Vector3(36.0, 1.8, -12.0), Vector3(40.0, 17.0, 20.0), 76.0, "15.5"],
	"mercato": [Vector3(35.8, 2.6, -8.0), Vector3(42.0, 13.6, -17.0), 68.0, "15.5"],
	"mercato_nord": [Vector3(36.0, 2.6, 9.0), Vector3(40.0, 13.4, -1.0), 68.0, "15.5"],
	"capanne": [Vector3(55.0, 1.8, -26.0), Vector3(50.0, 18.0, 4.0), 78.0, "15.5"],
	"sperone": [Vector3(44.0, 1.8, -56.0), Vector3(-20.0, 14.0, 30.0), 72.0, "15.5"],
	"sopravvento": [Vector3(-44.0, 1.8, 40.0), Vector3(-76.0, 17.0, 12.0), 75.0, "10.0"],
	"banco": [Vector3(4.0, 1.8, 66.0), Vector3(-50.0, 16.0, 20.0), 72.0, "10.0"],
	# Scylla's cave from the water under it, and from the west cliff by the Whirl Lookout (N10).
	"stretto": [Vector3(-9.0, 2.6, -133.0), Vector3(24.0, 23.0, -150.0), 58.0, "15.5"],
	"grotta_n10": [Vector3(-33.0, 9.0, -141.0), Vector3(24.0, 23.0, -150.0), 36.0, "15.5"],
	"notte": [Vector3(18.0, 1.8, 46.0), Vector3(46.0, 20.0, -4.0), 75.0, "22.0"],
	# The three terraces over the harbour: from the water, from above, and at the hero's height.
	"terrazze": [Vector3(8.0, 30.0, 44.0), Vector3(96.0, 34.0, -14.0), 52.0, "15.5"],
	"terrazze_alto": [Vector3(56.0, 40.0, 52.0), Vector3(104.0, 34.0, -12.0), 62.0, "15.5"],
	"veleria": [Vector3(83.6, 2.4, 12.0), Vector3(86.0, 33.0, -24.0), 72.0, "15.5"],
	"montacarichi": [Vector3(68.0, 5.0, -20.0), Vector3(76.0, 29.5, -26.0), 72.0, "15.5"],
	"affumicatoio": [Vector3(107.0, 2.6, -5.0), Vector3(116.0, 40.0, -19.0), 74.0, "15.5"],
	"osservatorio": [Vector3(137.6, 3.0, 2.0), Vector3(145.0, 47.6, -12.0), 76.0, "15.5"],
	"osservatorio_mare": [Vector3(152.0, 7.0, 0.0), Vector3(40.0, 14.0, 4.0), 66.0, "15.5"],
	"arrivo": [Vector3(84.0, 1.8, 208.0), Vector3(20.0, 14.0, 60.0), 66.0, "15.5"],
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
	var world: NarrowsWorld = load("res://src/levels/narrows/narrows_world.tscn").instantiate()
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


func _above(world: NarrowsWorld, at: Vector3) -> Vector3:
	# Over the water the height is counted from the sea, not from its bed.
	var floor_y := maxf(world.height_at(at.x, at.z), world.layout.water_level())
	return Vector3(at.x, floor_y + at.y, at.z)


## `light` is the name of a preset, or an hour of the day cycle ("9.5"), as in the game.
func _set_light(world: NarrowsWorld, light: String) -> void:
	if not light.is_valid_float():
		world.apply_preset(light)
		return
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	world.apply_preset("narrows_day")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
