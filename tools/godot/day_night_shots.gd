## Evidence screenshots of the day and night cycle and the living water.
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/day_night_shots.tscn -- <out_dir> [stillmere|cedar_deep|hollow_plains] [film]
## The window is borderless 1920x1080. Hollow Plains also gets two shots against the low sun
## and one from above in the morning.
## With `film`, saves 120 frames at 20 fps of the morning instead, to show wind and waves.
extends Node

const LEVELS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"hollow_plains": "res://src/levels/hollow_plains/hollow_plains_world.tscn",
}
## name: [camera position, look-at target]; camera height above the ground, target absolute.
const VIEWS := {
	"stillmere": [Vector3(-160, 11, 148), Vector3(-218, 6, 72)],
	"cedar_deep": [Vector3(-66, 6, 410), Vector3(-44, 5, 372)],
	"hollow_plains": [Vector3(-48, 2, 348), Vector3(-64, 3, 292)],
}
## Centre of the Hollow Plains village, for the shots against the sun and from above.
const HP_VILLAGE := Vector3(-64, 3, 292)
## Hours of the two shots against the sun.
const AGAINST_SUN := {"controsole_mattina": 7.0, "controsole_tramonto": 17.2}
## The film of Stillmere looks across the lake from the water, to show the waves.
const FILM_VIEWS := {"stillmere": [Vector3(-110, 1.8, 20), Vector3(-200, 8, 80)]}
const HOURS := {
	"alba": 6.3, "mattina": 8.5, "mezzogiorno": 12.5, "tramonto": 18.0, "sera": 20.8, "notte": 23.0
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	var level := args[1] if args.size() > 1 else "stillmere"
	DirAccess.make_dir_recursive_absolute(out_dir)
	# A title bar would take 19 rows off a 1080p screen.
	get_window().borderless = true
	get_window().size = Vector2i(1920, 1080)
	get_window().position = DisplayServer.screen_get_position()
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: StillmereWorld = load(LEVELS[level]).instantiate()
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	# The preset screen pauses the tree; the clock, wind and waves must run for the shots.
	get_tree().paused = false
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	var view: Array = VIEWS[level]
	if args.size() > 2 and args[2] == "film":
		view = FILM_VIEWS.get(level, view)
	var pos: Vector3 = view[0]
	pos.y += maxf(world.height_at(pos.x, pos.z), world.layout.water_level()) + 1.7
	camera.global_position = pos
	camera.look_at(view[1], Vector3.UP)
	for i in 10:
		await get_tree().process_frame
	if args.size() > 2 and args[2] == "film":
		await _film(cycle, out_dir, level)
		return
	for hour_name: String in HOURS:
		cycle.holding = false
		cycle.time_of_day = HOURS[hour_name]
		cycle.apply()
		await _shot(out_dir, level, hour_name)
	if level == "hollow_plains":
		cycle.holding = false
		cycle.time_of_day = 14.8
		cycle.apply()
		await _shot(out_dir, level, "pomeriggio")
		await _village_extras(world, camera, cycle, out_dir)
	get_tree().quit()


func _village_extras(
	world: StillmereWorld, camera: Camera3D, cycle: DayNightCycle, out_dir: String
) -> void:
	for shot_name: String in AGAINST_SUN:
		cycle.holding = false
		cycle.time_of_day = AGAINST_SUN[shot_name]
		cycle.apply()
		var to_sun: Vector3 = DayNightCycle.light_at(cycle.time_of_day, cycle.noon_elevation)["to_light"]
		var flat := Vector3(to_sun.x, 0.0, to_sun.z).normalized()
		# Stepped aside and above the eaves, or a near roof covers the sun.
		var pos := HP_VILLAGE - flat * 48.0 + flat.cross(Vector3.UP) * 14.0
		pos.y = world.height_at(pos.x, pos.z) + 7.0
		camera.global_position = pos
		camera.look_at(pos + flat * 10.0 + Vector3.UP * 0.9, Vector3.UP)
		await _shot(out_dir, "hollow_plains", shot_name)
	cycle.holding = false
	cycle.time_of_day = HOURS["mattina"]
	cycle.apply()
	var high: Vector3 = VIEWS["hollow_plains"][0]
	high.y = world.height_at(high.x, high.z) + 38.0
	camera.global_position = high
	camera.look_at(Vector3(-90, high.y - 24.0, 210), Vector3.UP)
	await _shot(out_dir, "hollow_plains", "alto_mattina")


func _shot(out_dir: String, level: String, shot_name: String) -> void:
	for i in 40:
		await get_tree().process_frame
	var image := get_viewport().get_texture().get_image()
	image.save_jpg("%s/%s_%s.jpg" % [out_dir, level, shot_name], 0.9)
	print("saved ", shot_name, " ", image.get_size())


## Real-time frames: the wind and the water move with the clock of the engine.
func _film(cycle: DayNightCycle, out_dir: String, level: String) -> void:
	cycle.holding = false
	cycle.time_of_day = HOURS["mattina"]
	cycle.apply()
	for i in 25:
		await get_tree().process_frame
	var frames: Array[Image] = []
	for i in 120:
		await get_tree().create_timer(0.05).timeout
		var image := get_viewport().get_texture().get_image()
		image.resize(960, 540)
		frames.append(image)
	for i in frames.size():
		frames[i].save_jpg("%s/%s_film_%03d.jpg" % [out_dir, level, i], 0.85)
	get_tree().quit()
