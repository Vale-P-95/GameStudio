## harbour_cost on the wider harbour (narrows_zone.tscn). misura_zona.py lays this file in the copy
## being measured, beside the bench: so any version can be measured with its own bench.
extends "res://tools/godot/harbour_cost.gd"

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"


func _open_level() -> void:
	# As in harbour_cost, but for the scene it opens. The choices of the player are not saved.
	var graphics: GraphicsSettings = GameSession.graphics
	graphics.auto = false
	graphics.automatic = null
	graphics.quality = GraphicsSettings.Quality.HIGH
	graphics.render_scale = 0
	graphics.antialiasing = 1
	graphics.upscaler = GraphicsSettings.Upscaler.SHARP
	_level = (load(ZONE) as PackedScene).instantiate()
	_level.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(_level)
	_level.get_node("Overlay").visible = false
	_level.player.read_device_input = false
	_eye = get_viewport().get_camera_3d()
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_camera)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	for i in 5:
		await get_tree().process_frame
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	get_tree().paused = false
