## Takes the evidence screenshots of the Eight Vales (needs a display or xvfb).
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/eight_vales_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (level coordinates), fov, preset or hour].
extends Node

const VIEWS := {
	# The bamboo gorge from the ford, as in its concept, and its other sides.
	"gola": [Vector3(4.0, 3.6, 151.0), Vector3(0.5, 53.0, 112.0), 58.0, "10.5"],
	"gola_alta": [Vector3(-1.0, 44.0, 176.0), Vector3(1.0, 52.0, 118.0), 52.0, "10.5"],
	"gola_scale": [Vector3(13.5, 1.8, 139.0), Vector3(-1.0, 53.0, 116.0), 78.0, "10.5"],
	"gola_ponte": [Vector3(-2.0, 9.8, 112.4), Vector3(-2.0, 42.0, 150.0), 75.0, "10.5"],
	"gola_salita": [Vector3(6.0, 1.8, 110.0), Vector3(-2.0, 62.0, 96.0), 80.0, "10.5"],
	# The village from the rice terraces, as in its concept, from the air and from its street.
	"borgo": [Vector3(3.0, 8.0, 15.0), Vector3(12.0, 85.0, -24.0), 58.0, "9.5"],
	"borgo_alto": [Vector3(-6.0, 46.0, 46.0), Vector3(12.0, 80.0, -34.0), 58.0, "9.5"],
	"piazza": [Vector3(8.0, 1.8, 0.0), Vector3(4.0, 82.0, -22.0), 78.0, "9.5"],
	"casa_te": [Vector3(15.0, 1.8, -21.0), Vector3(6.0, 91.0, -36.0), 75.0, "9.5"],
	"risaie": [Vector3(-34.0, 3.0, 56.0), Vector3(4.0, 84.0, -14.0), 70.0, "9.5"],
	"risaie_alte": [Vector3(-24.0, 14.0, 66.0), Vector3(-34.0, 66.0, 26.0), 65.0, "9.5"],
	"nuvole": [Vector3(33.0, 2.6, 46.0), Vector3(140.0, 74.0, -20.0), 72.0, "16.5"],
	# At the height of Wren's camera along the way between gorge, rice and village.
	"taglio": [Vector3(-12.0, 2.2, 66.0), Vector3(-12.0, 68.0, 44.0), 70.0, "9.5"],
	"sentiero": [Vector3(-12.5, 2.2, 47.0), Vector3(4.0, 72.0, 20.0), 70.0, "9.5"],
	"prato": [Vector3(10.0, 2.2, 34.0), Vector3(20.0, 72.0, -4.0), 70.0, "9.5"],
	"riva": [Vector3(2.5, 2.0, 60.0), Vector3(-3.0, 67.0, 30.0), 70.0, "9.5"],
	"guado": [Vector3(3.0, 2.2, 156.0), Vector3(-2.0, 43.0, 130.0), 70.0, "10.5"],
	"cresta": [Vector3(20.0, 1.8, -112.0), Vector3(6.0, 86.0, -20.0), 70.0, "17.6"],
	# The rock faces and rubble of the outer banks, and the cobbles of the stream.
	"parete_ovest": [Vector3(-36.0, 3.0, -8.0), Vector3(-62.0, 92.0, -26.0), 72.0, "9.5"],
	"sassi": [Vector3(0.0, 2.4, 46.0), Vector3(-6.0, 66.0, 38.0), 62.0, "9.5"],
	# A dry wall of the rice terraces from the field below, as close as Wren stands.
	"muretto": [Vector3(-22.6, 1.5, 40.8), Vector3(-26.4, 66.9, 36.5), 62.0, "9.5"],
	"oggetti": [Vector3(30.0, 2.6, 6.0), Vector3(23.0, 73.5, -3.0), 70.0, "9.5"],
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
	var world: EightValesWorld = (
		load("res://src/levels/eight_vales/eight_vales_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	# Another dressing file, to picture the land before a change of its rules.
	if OS.get_environment("SHOTS_DRESSING") != "":
		world.dressing_path = OS.get_environment("SHOTS_DRESSING")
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


func _above(world: EightValesWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


## `light` is the name of a preset, or an hour of the day cycle ("9.5"), as in the game.
func _set_light(world: EightValesWorld, light: String) -> void:
	if not light.is_valid_float():
		world.apply_preset(light)
		return
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	world.apply_preset("vale_noon")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true
