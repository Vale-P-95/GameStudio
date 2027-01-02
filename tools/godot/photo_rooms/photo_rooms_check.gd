extends Node3D
## The rooms with a RoomPhoto seen from outside, real and in pictures, behind the fronts of their
## houses and in the light of the harbour.
##
## Usage: bash tools/godot/model_lab/godot_forward.sh --path . \
##   res://tools/godot/photo_rooms/photo_rooms_check.tscn -- FOLDER room=casa [hour=12.5] [what...]
## With "walk=from_x,from_y,from_z,to_x,to_y,to_z,frames" it walks between two points looking
## at the room and writes each frame twice, real and in pictures; else one pair for each of VIEWS.
## With "swap=..." it walks once and lets RoomSwap choose, and prints what each frame cost.

const ROOMS := {
	"casa": "res://src/levels/narrows_porto/casa_pescatori.tscn",
	"locanda": "res://src/levels/narrows_porto/locanda_interno.tscn",
}
const HOUSES_FRONT := "res://assets/art/environments/narrows_porto/case_terrazza.glb"
const INN_FRONT := "res://src/levels/narrows_porto/zone/locanda_fuori.tscn"
## From where each room is seen: eye and aim (m).
const VIEWS := {
	"casa_fronte_12": ["casa", Vector3(17.3, 12.2, -13.8), Vector3(17.3, 12.0, -28.0)],
	"casa_lato_12": ["casa", Vector3(25.0, 12.2, -16.5), Vector3(17.3, 12.0, -27.0)],
	"casa_basso_16": ["casa", Vector3(15.0, 5.7, -11.0), Vector3(17.3, 12.0, -26.0)],
	"locanda_fronte_12": ["locanda", Vector3(18.0, 24.7, -43.3), Vector3(18.0, 25.5, -56.0)],
	"locanda_lato_12": ["locanda", Vector3(8.0, 24.7, -46.0), Vector3(18.0, 25.5, -56.0)],
	"locanda_ovest_12": ["locanda", Vector3(-1.0, 24.7, -56.0), Vector3(11.0, 25.5, -58.0)],
}

var sun: DirectionalLight3D
var environment: Environment
var lighting: StillmereLighting
var current_preset := ""
var shadow_distance := 130.0
var lighting_path := "res://src/levels/narrows_porto/data/porto_luci.json"

var _camera := Camera3D.new()
var _rooms: Dictionary[String, LitRoom] = {}


func _ready() -> void:
	sun = $Sun
	environment = ($WorldEnvironment as WorldEnvironment).environment
	environment.sky = StorybookAtmosphere.make_sky()
	lighting = StillmereLighting.load_file(lighting_path)
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var asked := {"hour": "12.5", "room": "casa"}
	for word in args.slice(1):
		asked[word.get_slice("=", 0)] = word.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(args[0])
	PipelineWarmup.set_process(false)
	# Half the view of the game: 720 lines are as fine as 1440.
	_camera.fov = float(asked.get("fov", "28"))
	_camera.position = Vector3(18.0, 12.0, 60.0)
	add_child(_camera)
	_camera.make_current()
	# One house at a time, or the memory of a small computer is not enough.
	var title: String = asked["room"]
	if title == "casa":
		var front := FinishedCorner.new()
		front.model = load(HOUSES_FRONT)
		front.casters = PackedStringArray(["CaseAperture"])
		add_child(front)
	else:
		add_child((load(INN_FRONT) as PackedScene).instantiate())
	var room: LitRoom = load(ROOMS[title]).instantiate()
	room.sun = sun
	room.clock = $DayNightCycle
	room.picture = $WorldEnvironment
	add_child(room)
	_rooms[title] = room
	await _frames(3)
	for screen in get_tree().root.find_children("*", "PresetScreen", false, false):
		screen.free()
	get_tree().paused = false
	var clock: DayNightCycle = $DayNightCycle
	clock.time_of_day = float(asked["hour"])
	clock.apply()
	await _frames(2)
	if asked.has("walk") or asked.has("swap"):
		await _walk(args[0], asked)
	else:
		Engine.time_scale = 0.0
		await _compare(args[0])
	get_tree().quit()


func _compare(folder: String) -> void:
	var room: LitRoom = _rooms.values()[0]
	var seen: Dictionary[String, Image] = {}
	# All the real ones first: the room is read from the disk once.
	for real: bool in [true, false]:
		_hold(room, real)
		for title: String in VIEWS:
			var view: Array = VIEWS[title]
			if not _rooms.has(view[0]):
				continue
			_camera.look_at_from_position(view[1], view[2])
			var photo := await _photo()
			photo.save_png(folder.path_join(title + ("_vera.png" if real else "_finta.png")))
			photo.convert(Image.FORMAT_RGB8)
			if title.ends_with("_fronte_12"):
				print("%s, %s: %.0f ms" % [title, "vera" if real else "finta", await _cost()])
			if real:
				seen[title] = photo
				continue
			var gap := photo.compute_image_metrics(seen[title], false)
			print("%s: max %.0f, media %.3f" % [title, gap["max"], gap["mean"]])


func _walk(folder: String, asked: Dictionary) -> void:
	var swaps := asked.has("swap")
	var words: PackedStringArray = String(asked["swap" if swaps else "walk"]).split(",")
	var room: LitRoom = _rooms.values()[0]
	var from := Vector3(float(words[0]), float(words[1]), float(words[2]))
	var to := Vector3(float(words[3]), float(words[4]), float(words[5]))
	var count := int(words[6])
	var aim := room.inside.get_center()
	aim.y = room.inside.position.y + 1.8
	Engine.time_scale = 0.0
	for i in count:
		var at := from.lerp(to, i / maxf(count - 1, 1))
		_camera.look_at_from_position(at, aim)
		if swaps:
			var before := Time.get_ticks_usec()
			await _frames(1)
			print(
				(
					"%d: %.1f m, vera %s, %.1f ms"
					% [
						i,
						NearTextures.distance_to(room.inside, at),
						room.is_real(),
						(Time.get_ticks_usec() - before) / 1000.0
					]
				)
			)
			continue
		for real: bool in [true, false]:
			_hold(room, real)
			var image := await _photo()
			var kind := "vera" if real else "finta"
			image.save_jpg(folder.path_join("%s_%03d.jpg" % [kind, i]), 0.95)


func _hold(room: LitRoom, real: bool) -> void:
	var swap: RoomSwap = room.find_children("*", "RoomSwap", false, false)[0]
	swap.set_process(false)
	if real:
		swap.fetch_now()
		while not room.is_real():
			room._process(0.0)
		room.find_children("*", "NearTextures", false, false)[0].fetch_now()
	elif swap.is_here():
		swap.let_go()
	room._process(0.0)


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


## What the graphics card takes to draw the view (ms): the least of a few frames. Without a card
## only the ratio between two of them means something.
func _cost() -> float:
	var viewport := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport, true)
	var least := INF
	for i in 4:
		await _frames(1)
		var took := RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		if i > 1:
			least = minf(least, took)
	return least


func _photo() -> Image:
	await _frames(1)
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()
