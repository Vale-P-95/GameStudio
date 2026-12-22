## Evidence screenshots of the day and night cycle and the living water.
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/day_night_shots.tscn -- <out_dir> [stillmere|cedar_deep|hollow_plains] [film]
## With `film`, saves 120 frames at 20 fps of the morning instead, to show wind and waves.
extends Node

const LEVELS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"hollow_plains": "res://src/levels/hollow_plains/hollow_plains_world.tscn",
}
## name: [camera position, look-at target]
const VIEWS := {
	"stillmere": [Vector3(-110, 1.8, 20), Vector3(-200, 8, 80)],
	"cedar_deep": [Vector3(-45, 0, 405), Vector3(-30, 8, 360)],
	"hollow_plains": [Vector3(-48, 2, 348), Vector3(-64, 3, 292)],
}
const HOURS := {
	"alba": 6.3, "mattina": 8.5, "mezzogiorno": 12.5, "tramonto": 18.0, "sera": 20.8, "notte": 23.0
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	var level := args[1] if args.size() > 1 else "stillmere"
	DirAccess.make_dir_recursive_absolute(out_dir)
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
		for i in 25:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s_%s.png" % [out_dir, level, hour_name])
		print("saved ", hour_name)
	get_tree().quit()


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
