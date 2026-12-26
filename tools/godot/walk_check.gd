## Walks a straight line through a land and takes its pictures, to find what changes all at
## once: a level of detail that swaps without a change-over, a thing that appears.
## Usage: godot --path . --fixed-fps 30 --resolution 1280x720 res://tools/godot/walk_check.tscn -- \
##   <out_dir> <land> <x,y,z> <x,y,z> <hour> [frames] [gaits]
## The two points are the eye and what it looks at, y in metres above the ground. The eye goes
## toward the second one, over the ground, once for each of the `gaits` (walk, run, turn: running
## while the camera swings), `frames` each, one after the other. Writes walk_<frame>.jpg
## and prints which pictures belong to each gait; then tools/godot/walk_jumps.py finds the jumps in
## them:  python3 tools/godot/walk_jumps.py <out_dir> walk <first> <last> --sheet jumps.png
extends Node

## Metres and degrees for each picture of a gait, at 30 a second.
const GAITS := {"walk": [0.06, 0.0], "run": [0.2, 0.0], "turn": [0.2, 1.5]}
## Pictures of one swing of the camera, out and back.
const SWING := 40.0
## Pictures drawn before the first one, for the sky to be painted again at its hour.
const SETTLE := 24
## Width of the screen the game is judged on.
const QHD := 2560.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	DirAccess.make_dir_recursive_absolute(out)
	var camera := Camera3D.new()
	camera.far = 4000.0
	camera.fov = 65.0
	add_child(camera)
	camera.current = true
	var world: StillmereWorld = (
		load("res://src/levels/%s/%s_world.tscn" % [args[1], args[1]]).instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	var from := _above(world, args[2])
	var to := _above(world, args[3])
	var ahead := (Vector3(to.x, from.y, to.z) - from).normalized()
	camera.look_at_from_position(from, to)
	for i in 3:
		await get_tree().process_frame
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	cycle.time_of_day = args[4].to_float()
	cycle.apply()
	cycle.holding = true
	for ring in world.ground.grass:
		ring.finish()
	# The game smooths the edges twice; Vulkan in software only knows none or four times, and
	# without it every thin stem looks like a row of dots.
	get_viewport().msaa_3d = Viewport.MSAA_4X
	# The levels of the plants change where they do on a QHD screen, however small the picture is.
	get_viewport().mesh_lod_threshold = DrawDistance.width_of(get_viewport()) / QHD
	get_viewport().scaling_3d_scale = 0.25
	for i in SETTLE:
		await get_tree().process_frame
	get_viewport().scaling_3d_scale = 1.0
	await get_tree().process_frame
	var frames := args[5].to_int() if args.size() > 5 else 90
	var aim := camera.global_basis
	var at := from
	var tall := args[2].split_floats(",")[1]
	var shot := 0
	for gait in args[6].split(",") if args.size() > 6 else PackedStringArray(["walk"]):
		for i in frames:
			at += ahead * float(GAITS[gait][0])
			at.y = lerpf(at.y, world.height_at(at.x, at.z) + tall, 0.2)
			camera.global_position = at
			var swung := sin(i / SWING * TAU) * SWING / TAU * float(GAITS[gait][1])
			camera.global_basis = aim.rotated(Vector3.UP, deg_to_rad(swung))
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var picture := get_viewport().get_texture().get_image()
			picture.save_jpg("%s/walk_%03d.jpg" % [out, shot], 0.97)
			shot += 1
		print("GAIT ", gait, " pictures ", shot - frames, " to ", shot - 1)
	get_tree().quit()


func _above(world: StillmereWorld, words: String) -> Vector3:
	var at := words.split_floats(",")
	return Vector3(at[0], at[1] + world.height_at(at[0], at[2]), at[2])
