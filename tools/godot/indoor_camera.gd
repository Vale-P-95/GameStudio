## Stands Wren in the middle of every house she can walk into and turns the camera around:
## counts the views cut by a wall or a ceiling between Wren and the camera, or from outside.
## Usage: godot --path . res://tools/godot/indoor_camera.tscn -- [out dir] [off]
## `off` turns the closed-place camera off, to compare. Screenshots need a display.
extends Node

const HOUSES: Array[String] = ["house_a", "house_b", "house_long", "house_thatch", "barn"]
const TURNS := 8
const PITCHES: Array[float] = [-60.0, -20.0, 35.0]
## Height of the ceiling the eye sees in the walk-in houses (m).
const CEILING := 2.42


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if not args.is_empty() else ""
	var world: HollowPlainsWorld = (
		load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	)
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	RenderingServer.render_loop_enabled = false
	var player := world.player as Player
	player.read_device_input = false
	var rig := player.camera_rig
	if args.has("off"):
		rig.set_physics_process(false)
	await _wait(90)
	var total := 0
	for kind in HOUSES:
		var found := world.objects.buildings().filter(
			func(b: KitBuilding) -> bool: return String(b.name).begins_with(kind + "_")
		)
		if found.is_empty():
			continue
		var house := found[0] as KitBuilding
		player.global_position = house.global_position + Vector3.UP * 0.4
		player.velocity = Vector3.ZERO
		player.traversal.forget_fall()
		rig.snap()
		await _wait(90)
		var space := player.get_world_3d().direct_space_state
		var cut := 0
		for turn in TURNS:
			for pitch in PITCHES:
				rig.yaw = house.global_rotation.y + TAU * turn / TURNS
				rig.pitch = deg_to_rad(pitch)
				await _wait(12)
				await get_tree().process_frame
				var eye := get_viewport().get_camera_3d().global_position
				var head := player.global_position + Vector3.UP * 1.2
				var query := PhysicsRayQueryParameters3D.create(head, eye, 1, [player.get_rid()])
				query.hit_back_faces = true
				var above := eye.y > house.global_position.y + CEILING
				if above or not space.intersect_ray(query).is_empty():
					cut += 1
				if out != "" and pitch == PITCHES[0] and turn % 4 == 0:
					await _shoot("%s/%s_%d.png" % [out, kind, turn])
		total += cut
		print(
			(
				"%s: shelter %.2f, %d of %d views cut, wren at %.2f over the floor"
				% [
					kind,
					rig.shelter_blend,
					cut,
					TURNS * PITCHES.size(),
					player.global_position.y - house.global_position.y
				]
			)
		)
	print("indoor camera: %d cut views" % total)
	get_tree().quit()


func _shoot(path: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	get_viewport().get_texture().get_image().save_png(path)


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().physics_frame
