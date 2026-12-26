## Films the shadows of a land from a camera that stands still or walks, at the pace of the game's
## clock, to judge how soft their edges are and whether they swarm while the sun turns.
##
## Usage (Forward+, in a window):
##   godot --path . --fixed-fps 30 --resolution 1280x720 res://tools/godot/shadow_film.tscn -- \
##     <land> <out> <hour> <frames> <x> <z> <look x> <look z> [walk=<m/s>] [eye=<m>] [calm]
## `calm` stops the wind and the clouds: only the sun is left to move, and `changes.json` tells how
## many pixels jump from one frame to the next.
extends Node

const LANDS := "res://src/levels/%s/%s_world.tscn"
const WARMUP := 40
## Frames in a second of film: the --fixed-fps of the command.
const FRAME_RATE := 30.0
## A pixel jumps when its light changes by more than this (0 to 255).
const JUMP := 12


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 8:
		printerr("usage: -- <land> <out> <hour> <frames> <x> <z> <look x> <look z> [words]")
		get_tree().quit(1)
		return
	var out := args[1]
	var walk := 0.0
	var eye := 2.4
	for word in args:
		walk = float(word.trim_prefix("walk=")) if word.begins_with("walk=") else walk
		eye = float(word.trim_prefix("eye=")) if word.begins_with("eye=") else eye
	DirAccess.make_dir_recursive_absolute(out)
	var camera := Camera3D.new()
	camera.far = 4000.0
	camera.fov = 60.0
	add_child(camera)
	camera.current = true
	var world: Node3D = load(LANDS % [args[0], args[0]]).instantiate()
	world.set("with_player", false)
	world.set("show_poi_labels", false)
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var from := Vector2(float(args[4]), float(args[5]))
	var goal := Vector2(float(args[6]), float(args[7]))
	var clock: DayNightCycle = world.find_children("*", "DayNightCycle", true, false)[0]
	for i in WARMUP:
		if i == 5:
			clock.time_of_day = float(args[2])
			if args.has("calm"):
				_calm(world)
		_stand(camera, world, from, goal, eye)
		await get_tree().process_frame
	var jumps: Array[int] = []
	var before := PackedByteArray()
	for frame in int(args[3]):
		var way := (goal - from).normalized() * walk * frame / FRAME_RATE
		_stand(camera, world, from + way, goal + way, eye)
		await RenderingServer.frame_post_draw
		var shot := get_viewport().get_texture().get_image()
		shot.save_png("%s/%04d.png" % [out, frame])
		if args.has("calm"):
			shot.convert(Image.FORMAT_L8)
			var now := shot.get_data()
			if not before.is_empty():
				jumps.append(_jumping(before, now))
			before = now
	var report := FileAccess.open(out + "/changes.json", FileAccess.WRITE)
	report.store_string(JSON.stringify({"pixels_jumping": jumps}))
	get_tree().quit()


func _stand(camera: Camera3D, world: Node, at: Vector2, goal: Vector2, eye: float) -> void:
	var ground: float = world.call("height_at", at.x, at.y)
	var there: float = world.call("height_at", goal.x, goal.y)
	camera.position = Vector3(at.x, ground + eye, at.y)
	camera.look_at(Vector3(goal.x, there + 0.8, goal.y))


func _calm(world: Node) -> void:
	for kind: String in ["CloudShadows", "WindField", "RainWeather"]:
		for node in world.find_children("*", kind, true, false):
			node.process_mode = Node.PROCESS_MODE_DISABLED
			if node is Node3D:
				(node as Node3D).hide()


static func _jumping(before: PackedByteArray, now: PackedByteArray) -> int:
	var count := 0
	for i in now.size():
		if absi(now[i] - before[i]) > JUMP:
			count += 1
	return count
