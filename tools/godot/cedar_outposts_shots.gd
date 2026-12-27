## Screenshots of the west outposts of Cedar Deep, framed as their concept boards.
##
## Usage: godot --path . res://tools/godot/cedar_outposts_shots.tscn -- <out_dir> [view,view...]
## Every view is [eye (x, height above ground, z), target (same), fov, light preset or hour].
extends Node

const VIEWS := {
	"carbonai": [Vector3(-208, 9.0, 452), Vector3(-214, 1.0, 424), 62.0, "cedar_morning"],
	"carbonai_terra": [Vector3(-214, 5.0, 444), Vector3(-212.5, 1.2, 424), 60.0, "cedar_morning"],
	"resina": [Vector3(-202.5, 2.6, 461), Vector3(-200, 1.8, 448), 70.0, "cedar_noon"],
	"erbolaria": [Vector3(-186, 7.5, 490), Vector3(-193, 0.5, 467), 62.0, "cedar_morning"],
	"erbolaria_terra": [Vector3(-183, 4.0, 483), Vector3(-193, 1.0, 466), 60.0, "cedar_morning"],
	"sorgente": [Vector3(-182, 2.6, 472), Vector3(-191, 0.4, 464), 65.0, "cedar_noon"],
	"piattaforma": [Vector3(-190, 4.0, 436), Vector3(-196, 3.8, 420), 62.0, "cedar_morning"],
	"nuclei_alto": [Vector3(-168, 48, 494), Vector3(-204, 0, 446), 58.0, "11.0"],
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
	var world: CedarDeepWorld = (
		load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	# Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
	var ground := world.terrain.material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for view_name in wanted:
		var view: Array = VIEWS[view_name]
		camera.fov = view[2]
		var light: String = view[3]
		await _set_light(world, light)
		camera.global_position = _above(world, view[0])
		camera.look_at(_above(world, view[1]))
		for i in 4:
			await get_tree().process_frame
		for ring in world.ground.grass:
			ring.finish()
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		var counts := [
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME,
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
		].map(func(info: int) -> int: return RenderingServer.get_rendering_info(info))
		print("cost ", view_name, " draws ", counts[0], " primitives ", counts[1])
		image.save_jpg(out_dir.path_join(view_name + ".jpg"), 0.9)
		print("shot ", view_name)
	# The teardown of the level takes minutes on a software renderer: leave at once.
	OS.kill(OS.get_process_id())


func _above(world: CedarDeepWorld, point: Vector3) -> Vector3:
	return Vector3(point.x, world.height_at(point.x, point.z) + point.y, point.z)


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
