## Movement check of MeadowShade on the Hollow Plains: does the meadow jump when a window of its
## map is written again, and does it shimmer more than today while one walks?
## Usage: godot --path . --resolution 960x540 res://tools/godot/meadow_walk_check.tscn -- <out_dir>
## Writes jump_<i>_<a|b>.png (same eye, map centred before and after a step) and
## walk_<base|meadow>_<frame>.png, and prints the mean difference between the two of each pair.
extends Node

const Shots := preload("res://tools/godot/hollow_plains_shots.gd")
const HOUR := 7.0
const STEP := 0.06
const FRAMES := 5

var _camera := Camera3D.new()


func _ready() -> void:
	var out := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	var world: HollowPlainsWorld = (
		load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	var ground := world.terrain.material.shader_override
	ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	world.apply_preset("plains_noon")
	cycle.day_minutes = 0.0
	cycle.time_of_day = HOUR
	cycle.apply()
	cycle.holding = true
	Engine.time_scale = 0.0
	var view: Array = Shots.VIEWS["arrivo"]
	_camera.fov = view[2]
	var from: Vector3 = view[0]
	from.y += world.height_at(from.x, from.z)
	var to: Vector3 = view[1]
	to.y += world.height_at(to.x, to.z)
	_camera.look_at_from_position(from, to)
	await get_tree().process_frame
	for ring in world.ground.grass:
		ring.finish()
	var meadow := world.get_node("MeadowShade") as MeadowShade
	var ahead := (to - from).normalized() * STEP
	for mode: String in ["base", "meadow"]:
		meadow.set_enabled(mode == "meadow")
		var before: Image = null
		for i in FRAMES:
			_camera.global_position = from + ahead * i
			var now := await _picture("%s/walk_%s_%d.png" % [out, mode, i])
			if before != null:
				print("walk %s %d: %.3f" % [mode, i, _difference(before, now)])
			before = now
	# The eye stays: only the centre of the maps moves, as when a walker crosses a step.
	_camera.global_position = from
	meadow.set_process(false)
	var to_sun := world.sun.global_basis.z.normalized()
	var here := (Vector2(from.x, from.z) / 8.0).round() * 8.0
	for i in 2:
		var side := Vector2(8.0, 0.0) if i == 0 else Vector2(0.0, 8.0)
		var pair: Array[Image] = []
		for part: String in ["a", "b"]:
			var at := here + side * (0.2 if part == "a" else 0.6)
			meadow.map.follow(Vector3(at.x, from.y, at.y), to_sun)
			pair.append(await _picture("%s/jump_%d_%s.png" % [out, i, part]))
		print("jump %d: %.3f" % [i, _difference(pair[0], pair[1])])
	get_tree().quit()


func _picture(path: String) -> Image:
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.save_png(path)
	return image


## Mean difference of the channels, 0 to 255, over the lower half of the picture.
static func _difference(a: Image, b: Image) -> float:
	a.convert(Image.FORMAT_RGB8)
	b.convert(Image.FORMAT_RGB8)
	var one := a.get_data()
	var two := b.get_data()
	var sum := 0
	for i in range(one.size() / 2, one.size()):
		sum += absi(one[i] - two[i])
	return sum / (one.size() / 2.0)
