## The same frames of a land with LightInMatter off or on, to lay side by side.
##
## Usage (one run per state; add `light-in-matter` at the end for the second):
##   godot --path . --rendering-method forward_plus --resolution 1280x720 --fixed-fps 10 \
##     res://tools/godot/light_in_matter_shots.tscn -- <land> <out_dir> <view> [<view> ...]
## <land> is the folder of its world: hollow_plains, stillmere, cedar_deep...
## <view> is name:x,y,z:x,y,z:fov:hour, eye and target in metres, both y above the ground.
## Saves <out_dir>/<land>_<name>_off.png (or _on.png). --fixed-fps makes the clock of the wind
## follow the frames, so both runs find the leaves in the same place.
extends Node

const WORLD := "res://src/levels/%s/%s_world.tscn"
## Frames before the first shot (the land settles its scatter and probes), then before each one.
const SETTLE := 12
const BEFORE_SHOT := 8


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	args.erase(LightInMatter.ARGUMENT)
	if args.size() < 3:
		push_error("light_in_matter_shots: <land> <out_dir> <view> [<view> ...]")
		get_tree().quit(1)
		return
	DirAccess.make_dir_recursive_absolute(args[1])
	# Before the land: its ground takes the camera it finds when it is built.
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.make_current()
	var world := (load(WORLD % [args[0], args[0]]) as PackedScene).instantiate()
	world.set("with_player", false)
	world.set("show_poi_labels", false)
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	# The preset screen pauses the tree; the hour and the wind must run for the shots.
	get_tree().paused = false
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	for i in args.size() - 2:
		var part := args[i + 2].split(":")
		camera.fov = float(part[3])
		camera.look_at_from_position(_over(world, part[1]), _over(world, part[2]))
		for f in SETTLE if i == 0 else 1:
			await get_tree().process_frame
		cycle.holding = false
		cycle.time_of_day = float(part[4])
		cycle.apply()
		for f in BEFORE_SHOT:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var state := "on" if LightInMatter.is_on() else "off"
		var path := "%s/%s_%s_%s.png" % [args[1], args[0], part[0], state]
		get_viewport().get_texture().get_image().save_png(path)
		print("saved ", path)
	get_tree().quit()


## A point given as "x,y,z", its y measured from the ground.
func _over(world: Node, text: String) -> Vector3:
	var n := text.split_floats(",")
	return Vector3(n[0], n[1] + float(world.call("height_at", n[0], n[2])), n[2])
