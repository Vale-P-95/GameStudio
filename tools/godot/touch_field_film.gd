## Film of the grass that feels Wren: she crosses a meadow of the Hollow Plains, stops, and a
## gust as strong as the beat of a large wing runs through the blades. Frames as JPEG.
##
## Usage (needs a display, or xvfb-run):
##   godot --path . --fixed-fps 24 res://tools/godot/touch_field_film.tscn -- \
##     <out dir> <on|off> <frames> [x,z] [degrees]
## Prints the mean time of a frame on the graphics card (ms): run it on and off to compare.
extends Node

const WARM_UP := 24
const WALK_UNTIL := 0.55
const GUST_AT := 0.72

var _world: HollowPlainsWorld


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0]
	var frames := int(args[2])
	var spot := args[3].split(",") if args.size() > 3 else PackedStringArray(["-6", "470"])
	var heading := deg_to_rad(float(args[4])) if args.size() > 4 else 0.0
	DirAccess.make_dir_recursive_absolute(out_dir)
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.show_poi_labels = false
	add_child(_world)
	# Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
	var ground := _world.terrain.material.shader_override
	ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		node.hide()
	get_tree().paused = false
	_world.apply_preset("plains_noon")
	var wren := _world.player as CharacterBody3D
	var at := Vector2(float(spot[0]), float(spot[1]))
	wren.global_position = Vector3(at.x, _world.height_at(at.x, at.y) + 0.1, at.y)
	var camera := Camera3D.new()
	camera.fov = 46.0
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var field: TouchField = null
	if args[1] == "on":
		field = TouchField.new()
		add_child(field)
		field.touch(wren, 0.7)
		for ring in _world.ground.grass:
			for material: ShaderMaterial in ring.materials():
				field.dress(material)
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	var gpu := 0.0
	var way := Vector3(sin(heading), 0.0, -cos(heading))
	for i in frames + WARM_UP:
		var t := float(i - WARM_UP) / frames
		_walk(wren, way, t >= 0.0 and t < WALK_UNTIL)
		_look(camera, wren, way)
		if i < WARM_UP:
			for ring in _world.ground.grass:
				ring.finish()
		elif i == WARM_UP + int(frames * GUST_AT) and field != null:
			field.gust(wren.global_position + way * 1.5, 11.0)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		if i >= WARM_UP:
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(view)
			var name := "%s/%04d.jpg" % [out_dir, i - WARM_UP]
			get_viewport().get_texture().get_image().save_jpg(name, 0.93)
	print("field %s: %.2f ms GPU, mean of %d frames" % [args[1], gpu / frames, frames])
	get_tree().quit()


## The way is given in the world: the stick is turned by the player's own camera.
func _walk(wren: CharacterBody3D, way: Vector3, going: bool) -> void:
	for action: String in ["move_forward", "move_back", "move_left", "move_right"]:
		Input.action_release(action)
	if not going:
		return
	var own := wren.find_children("*", "Camera3D", true, false)[0] as Camera3D
	var side := way.dot(own.global_basis.x)
	var ahead := way.dot(Vector3.UP.cross(own.global_basis.x))
	Input.action_press("move_right" if side > 0.0 else "move_left", absf(side))
	Input.action_press("move_forward" if ahead > 0.0 else "move_back", absf(ahead))


func _look(camera: Camera3D, wren: Node3D, way: Vector3) -> void:
	var right := way.cross(Vector3.UP)
	var feet := wren.global_position
	camera.global_position = feet - way * 3.4 + right * 2.2 + Vector3.UP * 2.9
	camera.look_at(feet - way * 0.3 + Vector3.UP * 0.4)
