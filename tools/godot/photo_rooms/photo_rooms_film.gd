extends Node
## The whole harbour filmed by an eye that walks in front of a room: once with the real room, once
## with its pictures, or ("auto") with the one RoomSwap chooses.
##
## Usage: bash tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/photo_rooms/photo_rooms_film.tscn -- FOLDER room=CasaPescatori hour=12.5 \
##   from=x,y,z to=x,y,z frames=90 [show=vera|finta|auto] [fov=53] [aim=x,y,z] \
##   [without=Rain,Barche]: pieces behind the eye, left out to be quicker
## With "speed=6" (m/s) it walks in real time as RoomSwap chooses, says how far the eye was when
## the real room came, and takes the room from there both ways. Without --fixed-fps.
## With --fixed-fps 15 the fire breathes alike in every film. Writes SHOW_000.jpg and so on.

const LEVEL := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var asked := {
		"hour": "12.5",
		"room": "CasaPescatori",
		"frames": "1",
		"show": "finta",
		"fov": "53",
		"without": ""
	}
	for word in args.slice(1):
		asked[word.get_slice("=", 0)] = word.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(args[0])
	PipelineWarmup.set_process(false)
	var level: Node3D = (load(LEVEL) as PackedScene).instantiate()
	level.set(&"with_player", false)
	for unseen: String in String(asked["without"]).split(",", false):
		level.get_node(NodePath(unseen)).visible = false
	add_child(level)
	var camera := Camera3D.new()
	camera.fov = float(asked["fov"])
	camera.far = 2000.0
	add_child(camera)
	camera.make_current()
	var room: LitRoom = level.get_node(NodePath(String(asked["room"])))
	var from := _point(asked["from"])
	var to := _point(asked.get("to", asked["from"]))
	var aim := room.inside.get_center()
	aim.y = room.inside.position.y + 1.8
	if asked.has("aim"):
		aim = _point(asked["aim"])
	camera.look_at_from_position(from, aim)
	await _frames(3)
	# The first screen of the game stops everything until somebody chooses.
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.free()
	get_tree().paused = false
	# The clock first takes the hour of the light of the game.
	await _frames(2)
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	var clock: DayNightCycle = level.get_node(^"DayNightCycle")
	clock.time_of_day = float(asked["hour"])
	clock.apply()
	camera.make_current()
	if asked.has("speed"):
		await _walk(room, camera, [from, to, aim], float(asked["speed"]), args[0])
		OS.kill(OS.get_process_id())
		return
	var show: String = asked["show"]
	if show != "auto":
		_hold(room, show == "vera")
	await _frames(4)
	var count := int(asked["frames"])
	for i in count:
		camera.look_at_from_position(from.lerp(to, i / maxf(count - 1, 1)), aim)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		image.save_jpg(args[0].path_join("%s_%03d.jpg" % [show, i]), 0.95)
		if show == "auto":
			print("%d: %s" % [i, "vera" if room.is_real() else "finta"])
	OS.kill(OS.get_process_id())


## `way`: from, to and aim.
func _walk(
	room: LitRoom, camera: Camera3D, way: PackedVector3Array, speed: float, folder: String
) -> void:
	await _frames(120)
	if room.is_real():
		print("già vera alla partenza: partire da oltre 26 m")
	var length := way[0].distance_to(way[1])
	var gone := 0.0
	var worst := 0.0
	var before := Time.get_ticks_usec()
	var came := -1.0
	while gone < length:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		worst = maxf(worst, (now - before) / 1000.0)
		gone = minf(gone + speed * (now - before) / 1000000.0, length)
		before = now
		camera.look_at_from_position(way[0].move_toward(way[1], gone), way[2])
		if came < 0.0 and room.is_real():
			came = gone
	if came < 0.0:
		print("%s: MAI vera" % room.name)
		return
	var at := way[0].move_toward(way[1], came)
	var far := NearTextures.distance_to(room.global_transform * room.inside, at)
	print("%s: vera a %.1f m, fotogramma più lungo %.0f ms" % [room.name, far, worst])
	camera.look_at_from_position(at, way[2])
	for real: bool in [true, false]:
		_hold(room, real)
		await _frames(30)
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		image.save_jpg(folder.path_join("cambio_%s.jpg" % ("vera" if real else "finta")), 0.95)


func _hold(room: LitRoom, real: bool) -> void:
	var swap: RoomSwap = room.find_children("*", "RoomSwap", false, false)[0]
	swap.set_process(false)
	if real:
		swap.fetch_now()
	elif swap.is_here():
		swap.let_go()


func _point(words: String) -> Vector3:
	var at := words.split(",")
	return Vector3(float(at[0]), float(at[1]), float(at[2]))


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame
