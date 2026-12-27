## The voices of the Narrows: the surf on both shores (a quiet lapping at night),
## the whirl, the cave, the wind on the pines, the fire on the sandbar and the
## small sounds of the harbour, heard now and then where their pieces stand.
class_name NarrowsAudio
extends Node3D

const BED := "res://audio/ambience/amb_narrows_%s_%02d.ogg"
const CALL := "res://audio/sfx/sfx_narrows_%s_%%02d.wav"
## The sea lies calm and the gulls sleep from the second hour to the first.
const NIGHT := Vector2i(20, 6)
## One point of the shore out of this many has the sound of the water.
const SHORE_STEP := 7
const SHORE_REACH := 46.0
## Height of the gulls over the boats they circle (m).
const GULL_HEIGHT := 8.0
## Small sounds: kinds of the layout they come from, seconds of rest, reach, day only.
const VOICES: Dictionary[String, Array] = {
	"gull": [["coast_smack"], Vector2(7.0, 18.0), 90.0, true],
	"boat_knock": [["coast_rowboat", "coast_smack"], Vector2(4.0, 11.0), 35.0, false],
	"pier_creak": [["coast_quay_300_deck", "marsh_pier_4"], Vector2(9.0, 22.0), 25.0, false],
	"mooring_rope": [["marsh_mooring_post"], Vector2(8.0, 19.0), 25.0, false],
	"laundry": [["marsh_laundry"], Vector2(6.0, 15.0), 25.0, false],
	"rope_bridge": [["forest_rope_bridge"], Vector2(5.0, 12.0), 35.0, false],
}

var _shore: Array[LandSpot] = []
var _players: Dictionary[String, AudioStreamPlayer3D] = {}
var _places: Dictionary[String, Array] = {}
var _waits: Dictionary[String, float] = {}
var _night := false
var _wreck: LandSpot
var _clock: DayNightCycle


## Places every voice from the layout of the land; `height_at` gives the ground.
func setup(data: Dictionary, height_at: Callable, water_level: float) -> void:
	for side: String in ["east", "west"]:
		var line: Array = data["lines"][side][0]
		for i in range(1, line.size(), SHORE_STEP):
			var at := Vector3(float(line[i][0]), water_level, float(line[i][1]))
			_shore.append(_add_loop("surf", 1, at, SHORE_REACH / 8.0, SHORE_REACH))
	var whirl: Array = data["whirlpool"]
	var whirl_at := Vector3(float(whirl[0]), water_level, float(whirl[1]))
	_add_loop("whirlpool", 1, whirl_at, 12.0, 80.0)
	var cave: Array = data["cave"]
	var cave_at := Vector3(float(cave[0]), ScyllaCave.LEDGE, float(cave[1]))
	_add_loop("cave_drips", 1, cave_at, 5.0, 30.0)
	for fire: Array in data["fires"]:
		var ground: float = height_at.call(float(fire[0]), float(fire[1]))
		var at := Vector3(float(fire[0]), ground, float(fire[1]))
		_add_loop("campfire", 1, at, 3.0, 20.0)
	var winds := 0
	for poi: Dictionary in data["pois"]:
		if poi["id"] in ["N04", "N10"]:
			winds += 1
			var at := Vector3(float(poi["x"]), float(poi["y"]) + 6.0, float(poi["z"]))
			_add_loop("cliff_wind", winds, at, 10.0, 70.0)
	for piece: Dictionary in data["objects"]:
		if piece["k"] == "coast_wreck":
			var at := Vector3(float(piece["x"]), float(piece["y"]) + 1.5, float(piece["z"]))
			_wreck = _add_loop("wreck", 1, at, 5.0, 40.0)
	for voice: String in VOICES:
		_add_voice(voice, data["objects"])


func _process(delta: float) -> void:
	if _clock == null:
		_find_clock()
	var camera := get_viewport().get_camera_3d()
	for voice: String in _players:
		_waits[voice] -= delta
		if _waits[voice] > 0.0:
			continue
		var rest: Vector2 = VOICES[voice][1]
		_waits[voice] = randf_range(rest.x, rest.y) * LandSpot.REST
		if camera == null or (_night and VOICES[voice][3]):
			continue
		var near := places_near(voice, camera.global_position)
		if not near.is_empty():
			_players[voice].global_position = near.pick_random()
			_players[voice].play()


static func is_night(hour: int) -> bool:
	return hour >= NIGHT.x or hour < NIGHT.y


## The places of `voice` close enough to `ear` to be heard.
func places_near(voice: String, ear: Vector3) -> Array[Vector3]:
	var near: Array[Vector3] = []
	var reach: float = VOICES[voice][2]
	for place: Vector3 in _places.get(voice, []):
		if place.distance_to(ear) <= reach:
			near.append(place)
	return near


## The shores change their water with the hour.
func set_night(night: bool) -> void:
	if night == _night:
		return
	_night = night
	var bed: AudioStreamOggVorbis = load(BED % ["sea_night" if night else "surf", 1])
	bed.loop = true
	for spot in _shore:
		spot.stream = bed
		spot.play(randf() * bed.get_length())
	if _wreck != null:
		# The hulk has its own creak by night.
		var hulk: AudioStreamOggVorbis = load(BED % ["wreck", 2 if night else 1])
		hulk.loop = true
		_wreck.stream = hulk
		_wreck.play(randf() * hulk.get_length())


func _find_clock() -> void:
	for child in get_parent().get_children():
		if child is DayNightCycle:
			_clock = child
			_clock.hour_changed.connect(func(hour: int) -> void: set_night(is_night(hour)))
			set_night(is_night(int(_clock.time_of_day)))


func _add_voice(voice: String, objects: Array) -> void:
	var places: Array[Vector3] = []
	var lift := GULL_HEIGHT if voice == "gull" else 1.0
	for piece: Dictionary in objects:
		var kind := String(piece["k"])
		for prefix: String in VOICES[voice][0]:
			if kind.begins_with(prefix):
				var at := Vector3(float(piece["x"]), float(piece.get("y", 0.0)), float(piece["z"]))
				places.append(at + Vector3.UP * lift)
	if places.is_empty():
		return
	var player := AudioStreamPlayer3D.new()
	player.name = voice.to_pascal_case()
	player.stream = Sfx.takes(CALL % voice, 1.05)
	player.bus = &"Ambience"
	player.volume_db = LandSpot.BEHIND_DB
	player.max_db = LandSpot.CEILING_DB
	player.max_distance = VOICES[voice][2]
	player.unit_size = player.max_distance / 6.0
	add_child(player)
	_places[voice] = places
	_players[voice] = player
	var rest: Vector2 = VOICES[voice][1]
	_waits[voice] = randf_range(rest.x, rest.y)


func _add_loop(bed: String, take: int, at: Vector3, unit_size: float, reach: float) -> LandSpot:
	var spot := LandSpot.new()
	spot.name = "%s%d" % [bed.to_pascal_case(), get_child_count()]
	spot.stream = load(BED % [bed, take])
	spot.unit_size = unit_size
	spot.max_distance = reach
	spot.position = at
	add_child(spot)
	return spot
