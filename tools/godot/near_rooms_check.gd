extends Node3D
## The rooms of the harbour with their small textures (NearTextures) against the full ones, from
## where the change may happen; or, with "corsa", a run up to each and away, with what it costs.
##
## Usage: bash tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/near_rooms_check.tscn -- FOLDER [hour] [corsa]
## Writes ROOM_piccole.png and ROOM_intere.png in FOLDER and prints, for each room, the widest and
## the mean difference (out of 255), and for the run the video memory of the textures, the longest
## time the main thread spent changing them and how long the reading took.
## The times of the disk and of the main thread hold for the machine it runs on.

const ROOMS := {
	"casa": "res://src/levels/narrows_porto/casa_pescatori.tscn",
	"locanda": "res://src/levels/narrows_porto/locanda_interno.tscn",
	"loggia": "res://src/levels/narrows_porto/loggia_interno.tscn",
	"rimessa": "res://src/levels/narrows_porto/rimessa_interno.tscn",
}
const MB := 1048576.0
const RUN_FROM := 45.0

var _camera := Camera3D.new()
var _rooms: Dictionary[String, LitRoom] = {}


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0] if not args.is_empty() else "user://stanze"
	var hour := args[1].to_float() if args.size() > 1 else 12.5
	DirAccess.make_dir_recursive_absolute(folder)
	PipelineWarmup.set_process(false)
	_build(hour)
	_camera.position = Vector3(0.0, 5.0, 200.0)
	await _frames(2)
	# The screen of the first start stops the game, and nobody is here to answer it.
	for screen in get_tree().root.find_children("*", "PresetScreen", false, false):
		screen.free()
	get_tree().paused = false
	await _frames(2)
	if args.has("corsa"):
		# Drawing without a graphics card would take all the time: here only the reading counts.
		await _frames(4)
		RenderingServer.render_loop_enabled = false
		Engine.max_fps = 60
		for title in _rooms:
			await _approach(title)
	else:
		Engine.time_scale = 0.0
		for title in _rooms:
			await _compare(title, folder)
	get_tree().quit()


func _build(hour: float) -> void:
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-50.0 if hour < 17.0 else -8.0, 20.0, 0.0)
	add_child(sun)
	var clock := DayNightCycle.new()
	clock.time_of_day = hour
	var picture := WorldEnvironment.new()
	picture.environment = Environment.new()
	picture.environment.background_mode = Environment.BG_COLOR
	picture.environment.background_color = Color(0.5, 0.6, 0.7)
	picture.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	picture.environment.ambient_light_color = Color(0.6, 0.7, 0.85)
	picture.environment.ambient_light_energy = 0.5
	picture.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	add_child(picture)
	_camera.fov = 53.0
	add_child(_camera)
	for title: String in ROOMS:
		var room: LitRoom = load(ROOMS[title]).instantiate()
		room.sun = sun
		room.clock = clock
		room.picture = picture
		add_child(room)
		# Here only the textures come and go: the real rooms stay.
		for swap: RoomSwap in room.find_children("*", "RoomSwap", false, false):
			swap.fetch_now()
			swap.set_process(false)
		_rooms[title] = room
	_camera.make_current()


## In front of the middle opening of a room, as near as the small textures are ever seen when the
## disk keeps up.
func _compare(title: String, folder: String) -> void:
	var room := _rooms[title]
	var near := _textures(room)
	_camera.position = _in_front(room, NearTextures.SEEN)
	_camera.look_at(room.inside.get_center())
	for other: LitRoom in _rooms.values():
		other.visible = other == room
	near.set_process(false)
	near.wanted = false
	while near.held().x > 0:
		near._step()
	var small := await _photo()
	var again := await _photo()
	near.fetch_now()
	var full := await _photo()
	near.set_process(true)
	small.save_png(folder.path_join(title + "_piccole.png"))
	full.save_png(folder.path_join(title + "_intere.png"))
	print(
		"%s: piccole/intere %s, due foto uguali %s" % [title, _gap(small, full), _gap(small, again)]
	)


## Runs up to the room and in it, then away, at the speed of Wren.
func _approach(title: String) -> void:
	var room := _rooms[title]
	var near := _textures(room)
	near.set_process(false)
	var longest := 0
	var read_in := -1.0
	var late := 0
	var gone := 0.0
	var before := await _memory()
	var start := Time.get_ticks_usec()
	while gone < RUN_FROM:
		gone = (Time.get_ticks_usec() - start) / 1000000.0 * near.fastest
		_camera.position = _in_front(room, maxf(RUN_FROM - gone, -2.0))
		var from := Time.get_ticks_usec()
		near._process(0.0)
		longest = maxi(longest, Time.get_ticks_usec() - from)
		var held := near.held()
		if held.x == held.y and read_in < 0.0:
			read_in = gone / near.fastest
		if (
			held.x < held.y
			and NearTextures.distance_to(near.box, _camera.position) < NearTextures.SEEN
		):
			late += 1
		await get_tree().process_frame
	var reached := await _memory()
	near.set_process(true)
	_camera.position = Vector3(0.0, 5.0, 200.0)
	await _until(false)
	var after := await _memory()
	print(
		(
			(
				"%s: memoria %.0f, da vicino %.0f, poi %.0f MB; filo principale al massimo %.2f ms; "
				% [title, before, reached, after, longest / 1000.0]
			)
			+ "tutte intere a %.1f s dalla partenza; fotogrammi in ritardo %d" % [read_in, late]
		)
	)


func _in_front(room: LitRoom, distance: float) -> Vector3:
	var at := room.inside.get_center()
	return Vector3(at.x, room.inside.position.y + 1.7, room.inside.end.z + distance)


func _textures(room: LitRoom) -> NearTextures:
	return room.find_children("*", "NearTextures", false, false)[0]


func _until(full: bool) -> void:
	for room: LitRoom in _rooms.values():
		var near := _textures(room)
		while near.held().x != (near.held().y if full else 0) or near._asked != null:
			await get_tree().process_frame
	await _frames(4)


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _photo() -> Image:
	await _frames(2)
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


## It is counted again only when a picture is drawn.
func _memory() -> float:
	RenderingServer.render_loop_enabled = true
	await _frames(3)
	RenderingServer.render_loop_enabled = false
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / MB


## Widest and mean difference of two pictures (out of 255).
func _gap(one: Image, other: Image) -> String:
	one.convert(Image.FORMAT_RGB8)
	other.convert(Image.FORMAT_RGB8)
	var gap := one.compute_image_metrics(other, false)
	return "max %.0f, media %.3f" % [gap["max"], gap["mean"]]
