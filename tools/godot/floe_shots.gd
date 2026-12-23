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
