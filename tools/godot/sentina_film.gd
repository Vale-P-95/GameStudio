## Films the water of the Sentina: it rises and falls in the sluice gallery, then the wheel hall.
extends Node3D
const LEVEL := preload("res://src/levels/sentina/sentina_graybox.tscn")


func _ready() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var level: Node3D = LEVEL.instantiate()
	add_child(level)
	var eye := Camera3D.new()
	add_child(eye)
	eye.fov = 68.0
	level.player.read_device_input = false
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	level.player.global_position = Vector3(27.5, 0.2, 12.0)
	await _film(
		level,
		eye,
		out.path_join("chiuse"),
		Vector3(27.5, 4.2, 17.6),
		Vector3(37.0, 0.0, 8.5),
		216,
		{12: "high", 120: "low"}
	)
	level.player.global_position = Vector3(4.0, 0.2, 20.0)
	level.set_water("mid")
	await _film(
		level,
		eye,
		out.path_join("ruota"),
		Vector3(22.0, 5.0, 21.5),
		Vector3(13.0, 3.0, 11.0),
		72,
		{}
	)
	print("FILM DONE")
	OS.kill(OS.get_process_id())


func _film(
	level: Node3D,
	eye: Camera3D,
	out: String,
	from: Vector3,
	at: Vector3,
	count: int,
	moves: Dictionary
) -> void:
	DirAccess.make_dir_recursive_absolute(out)
	eye.look_at_from_position(from, at)
	eye.make_current()
	for i in 12:
		await get_tree().process_frame
		# The page of the first launch would stop the game and cover it.
		get_tree().paused = false
		for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
			layer.visible = false
	for frame in count:
		if moves.has(frame):
			level.set_water(moves[frame])
		if DisplayServer.get_name() == "headless":
			await get_tree().process_frame
			continue
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%04d.jpg" % [out, frame], 0.92)
	print("%s water %.2f" % [out, level.water_level])
