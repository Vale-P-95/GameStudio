## Walks and jumps Wren at the marked wall of Stillmere and climbs it to the top.
## Usage: godot --path . res://tools/godot/climb_wall.tscn -- [out dir]
## Screenshots need a display.
extends Node

const START := Vector3(-151.0, 1.6, 453.0)
const TOP := 6.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if not args.is_empty() else ""
	var world: StillmereWorld = (
		load("res://src/levels/stillmere/stillmere_world.tscn").instantiate()
	)
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	RenderingServer.render_loop_enabled = false
	var player := get_tree().get_first_node_in_group(&"player") as Player
	player.read_device_input = false
	var problems := 0
	for jump: bool in [false, true]:
		player.global_position = START
		player.velocity = Vector3.ZERO
		player.traversal.forget_fall()
		player.camera_rig.yaw = PI
		player.camera_rig.snap()
		await _wait(60)
		player.input.move = Vector2.ZERO
		var climbed := false
		var highest := 0.0
		var jumped := false
		for frame in 600:
			player.input.move = Vector2(0, -1)
			# Jumps a step before the wall and keeps pushing: the grab needs no second press.
			var now := jump and not jumped and player.global_position.z > 454.9
			jumped = jumped or now
			player.input.jump_pressed = now
			await get_tree().physics_frame
			climbed = climbed or player.state == Player.State.CLIMB
			highest = maxf(highest, player.global_position.y)
			if out != "" and not jump and frame == 110:
				await _shoot(out + "/climb.png")
			if climbed and player.state == Player.State.MOVE and player.is_on_floor():
				break
		player.input.move = Vector2.ZERO
		await _wait(30)
		var ok := climbed and player.global_position.y > TOP - 0.3
		problems += 0 if ok else 1
		print(
			(
				"%s: climbed %s, highest %.2f, ends at %s"
				% ["jump" if jump else "walk", climbed, highest, player.global_position]
			)
		)
	print("climb wall: %d problems" % problems)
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
