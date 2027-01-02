## What is heard in the harbour, each from its own place and only near it: the waves along the
## shores, gusts on the heights, the pines, the drops of the cellar, the creaks of the wreck, the
## fires, and now and then gulls, hulls, piers, ropes and nets. No bed under everything: waves and
## wind breathe, going down until they are nearly gone. Inside a house the open air falls back.
## Against rocks and quays each wave is also heard breaking, and on the beach running up the sand,
## both timed on the sea that is drawn.
## Places and levels are in data/porto_suoni.json. The theme is played by LandAudio.
class_name HarbourAudio
extends Node3D

const FILE := "res://src/levels/narrows_porto/data/porto_suoni.json"
const THEME := "res://audio/music/mus_narrows_theme_01.ogg"
const BED := "res://audio/ambience/%s.ogg"
const CALL := "res://audio/sfx/%s.wav"
const GATE := "res://audio/sfx/sfx_door_open_%02d.wav"
const PULL := "res://audio/sfx/sfx_work_rope_%02d.wav"
## The theme stays under the waves (dB).
const THEME_LEVEL := -13.0
## The loops of the open air, by their name in the file; the first is the sea.
const AIR: Array[String] = ["mare", "vento", "pini", "relitto"]
## And those that sound under a roof.
const COVERED: Array[String] = ["cantina"]
## The gulls sleep and the sea lies calm from the first hour to the second.
const NIGHT := Vector2i(20, 6)
## Seconds the ear takes to pass a door.
const DOOR_TIME := 0.8
## Seconds between two strains of the rope of a hoist or a raft on its way.
const PULL_EVERY := 1.7
## The crashes of a wave, one file each, and the seconds from its start to the blow.
const BREAK := "res://audio/sfx/sfx_narrows_wave_break_%02d.wav"
const BREAK_LEAD: Array[float] = [0.54, 0.73, 0.5, 0.57]
## The same for the wave that runs up the sand, and the depths (m) that make a waterline.
const SWASH := "res://audio/sfx/sfx_narrows_wave_sand_%02d.wav"
const SWASH_LEAD: Array[float] = [0.32, 0.77, 0.43, 0.38]
const WATERLINE := Vector2(0.02, 0.3)
## How far the tide may carry a shore from where it is written (m).
const SHORE_REACH := 20.0
## A loop this low (dB) is as good as silent.
const SILENT := -60.0

var said: Dictionary = {}
## How much of the open air is heard: 1 outside, 0 well inside a house.
var outdoors := 1.0

var _loops: Array[Dictionary] = []
var _calls: Array[Dictionary] = []
var _carriers: Array = []
var _pull: AudioStreamPlayer3D
var _to_pull := 0.0
var _night := false
var _sea: HarbourSea
var _breaks: Array[Dictionary] = []
var _time := 0.0
var _clock: DayNightCycle


## `clock` tells day from night; the fires of `level` crackle where they burn.
func set_up(level: Node, clock: DayNightCycle) -> void:
	said = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	_clock = clock
	for kind in AIR + COVERED:
		_add_loops(kind)
	var fires: Dictionary = said["fuochi"]
	for fire: Node3D in level.find_children("*", "RoomFire", true, false):
		var spot := _spot(fires, load(BED % fires["suono"]), to_local(fire.global_position))
		_loops.append({"spot": spot, "spec": fires, "phase": 0.0, "open": false, "kind": "fuochi"})
	for title: String in said["voci"]:
		_add_call(title, said["voci"][title])
	_sea = level.get_node_or_null("Sea") as HarbourSea
	if _sea != null and _sea.map != null:
		_follow_shore()
		_sea.level_changed.connect(func(_height: float) -> void: _follow_shore())
	add_child(_theme())
	_clock.hour_changed.connect(func(hour: int) -> void: set_night(is_night(hour)))
	set_night(is_night(int(_clock.time_of_day)))


## The hoist and the raft pull on their ropes while they move, the gates turn on their hinges.
func hear_ways(carriers: Array, gates: Array) -> void:
	_carriers = carriers
	_pull = AudioStreamPlayer3D.new()
	_pull.stream = Sfx.takes(PULL, 1.05)
	_pull.bus = &"SFX"
	_pull.unit_size = 4.0
	_pull.max_distance = 30.0
	add_child(_pull)
	for gate: ZoneGate in gates:
		gate.opened.connect(func() -> void: Sfx.play_at(self, gate.global_position, GATE))


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or said.is_empty():
		return
	_time += delta
	var ear := camera.global_position
	outdoors = move_toward(outdoors, open_air_at(ear, said["chiusi"]), delta / DOOR_TIME)
	var walls := lerpf(float(said["dentro"]), 0.0, outdoors)
	for loop in _loops:
		var spec: Dictionary = loop["spec"]
		var level := float(spec["livello"])
		if loop["open"]:
			level += walls
		if float(spec.get("respiro", 0.0)) > 0.0:
			level += breath(_time, spec["respiro"], loop["phase"], spec["calma"])
		(loop["spot"] as AudioStreamPlayer3D).volume_db = maxf(level, SILENT)
	for call in _calls:
		_wait_for(call, ear, walls, delta)
	_follow_carriers(delta)
	_follow_waves(ear, walls)


static func is_night(hour: int) -> bool:
	return hour >= NIGHT.x or hour < NIGHT.y


## How far a voice that breathes is under its level (dB): 0 at the top of a gust, `calm` between
## two. Two slow waves of different length, so that it does not come round the same.
static func breath(time: float, period: float, phase: float, calm: float) -> float:
	var turn := TAU * time / period + phase
	var swing := 0.5 + 0.3 * sin(turn) + 0.2 * sin(turn * 0.37 + phase * 2.0)
	return calm * (1.0 - smoothstep(0.2, 0.8, swing))


## 1 in the open, 0 from a metre inside one of `rooms` (x, y, z, width, height, depth).
static func open_air_at(at: Vector3, rooms: Array) -> float:
	var open := 1.0
	for room: Array in rooms:
		var box := AABB(Vector3(room[0], room[1], room[2]), Vector3(room[3], room[4], room[5]))
		open = minf(open, LitRoom.outdoors_at(box, at, 0.0))
	return open


## Places of a call that can be heard from `ear`.
static func places_near(places: Array, ear: Vector3, reach: float) -> Array[Vector3]:
	var near: Array[Vector3] = []
	for place: Array in places:
		var at := NarrowsPorto.point_of(place)
		if at.distance_to(ear) <= reach:
			near.append(at)
	return near


## The wave against a standing thing bursts when its turn is whole (harbour_sea.gdshader,
## lapping_at). The number of the wave whose blow is due `lead` seconds from `time`.
static func wave_due(at: Vector2, here: Color, time: float, lead: float) -> int:
	return floori(HarbourSwell.turns(at, here, time + lead))


## How much weaker a low wave of its group sounds (dB), as group_at in the shader.
static func wave_strength(at: Vector2, turns: float) -> float:
	var along := at.dot(Vector2(-HarbourSwell.WAY.y, HarbourSwell.WAY.x))
	var group := (
		0.78 + 0.22 * sin(turns * 0.9 + along * 0.06) * cos(turns * 0.37 - along * 0.035 + 1.0)
	)
	return linear_to_db(group * group)


## The spot near `near` where the water meets something standing and the swell is highest, as
## [found, place]. `edges` is the map of the distances from what stands in the water.
static func break_spot(sea: HarbourSea, edges: Image, near: Vector2, reach: float) -> Array:
	var best := Vector2.ZERO
	var worth := 0.0
	var cell := HarbourSea.EDGE_SIDE / HarbourSea.EDGE_CELLS
	var steps := ceili(reach / 0.5)
	for i in range(-steps, steps + 1):
		for j in range(-steps, steps + 1):
			var at := near + Vector2(i, j) * 0.5
			var on := Vector2i(((at - HarbourSea.EDGE_CORNER) / cell).floor())
			if not Rect2i(Vector2i.ZERO, edges.get_size()).has_point(on):
				continue
			var far := edges.get_pixelv(on).r
			if far < 0.1 or far > 0.8:
				continue
			var here := sea.sea_at(at)
			if sea.level - here.a < 0.5:
				continue
			var value := here.g * (1.0 - at.distance_to(near) / (reach * 3.0))
			if value > worth:
				worth = value
				best = at
	return [worth > 0.05, best]


## Puts the waves that are heard where the sea meets the land now.
func _follow_shore() -> void:
	for crash in _breaks:
		(crash["spot"] as AudioStreamPlayer3D).queue_free()
	_breaks.clear()
	_add_breaks(said["frangenti"])
	_add_swashes(said["battigia"])
	var shores := _loops.filter(func(loop: Dictionary) -> bool: return loop["kind"] == "mare")
	for i in shores.size():
		var at := NarrowsPorto.point_of(said["mare"]["punti"][i])
		if _sea.has_moved():
			var shore := _sea.shore_near(Vector2(at.x, at.z), SHORE_REACH, WATERLINE)
			if shore.is_finite():
				at = Vector3(shore.x, at.y, shore.y)
			at.y = _sea.level
		(shores[i]["spot"] as AudioStreamPlayer3D).position = at


func _add_breaks(spec: Dictionary) -> void:
	var edges := HarbourSea.read_edges(_sea.edges_path)
	if edges == null:
		return
	var taken: Array[Vector2] = []
	for place: Array in said["mare"]["punti"]:
		var near := NarrowsPorto.point_of(place)
		var found := break_spot(_sea, edges, Vector2(near.x, near.z), spec["cerca"])
		if not found[0]:
			continue
		var at: Vector2 = found[1]
		if taken.any(func(other: Vector2) -> bool: return other.distance_to(at) < spec["spazio"]):
			continue
		taken.append(at)
		_add_crest(spec, at, BREAK, BREAK_LEAD)


## The places where the beach meets the water are written down; one that the sea map leaves dry
## or deep (another land) stays silent.
func _add_swashes(spec: Dictionary) -> void:
	for place: Array in spec["punti"]:
		var near := NarrowsPorto.point_of(place)
		var at := Vector2(near.x, near.z)
		if _sea.has_moved():
			at = _sea.shore_near(at, SHORE_REACH, WATERLINE)
			if not at.is_finite():
				continue
		var depth := _sea.level - _sea.sea_at(at).a
		if depth >= WATERLINE.x and depth <= WATERLINE.y:
			_add_crest(spec, at, SWASH, SWASH_LEAD)


func _add_crest(spec: Dictionary, at: Vector2, file: String, leads: Array[float]) -> void:
	var spot := _player(spec, StringName(spec["gruppo"]))
	spot.position = Vector3(at.x, _sea.level, at.y)
	var take := randi() % leads.size()
	var here := _sea.sea_at(at)
	var wave := wave_due(at, here, _sea.time, leads[take])
	_breaks.append(
		{
			"spot": spot,
			"at": at,
			"here": here,
			"take": take,
			"wave": wave,
			"spec": spec,
			"file": file,
			"leads": leads
		}
	)


## Starts each wave so early that its blow falls as the crest reaches the rock or the sand.
func _follow_waves(ear: Vector3, walls: float) -> void:
	for crash in _breaks:
		var at: Vector2 = crash["at"]
		var take: int = crash["take"]
		var leads: Array[float] = crash["leads"]
		var wave := wave_due(at, crash["here"], _sea.time, leads[take])
		if wave <= int(crash["wave"]):
			continue
		crash["wave"] = wave
		var spot: AudioStreamPlayer3D = crash["spot"]
		if spot.position.distance_to(ear) > spot.max_distance:
			continue
		var spec: Dictionary = crash["spec"]
		spot.stream = load(String(crash["file"]) % (take + 1))
		spot.volume_db = float(spec["livello"]) + wave_strength(at, wave) + walls
		spot.pitch_scale = 1.0
		spot.play()
		var next := randi() % leads.size()
		crash["take"] = next


## The shores change their water with the hour.
func set_night(night: bool) -> void:
	if night == _night:
		return
	_night = night
	var sea: Dictionary = said["mare"]
	for loop in _loops:
		if loop["kind"] == "mare":
			_start(loop["spot"], load(BED % sea["notte" if night else "giorno"]))


func _theme() -> LandAudio:
	var theme := LandAudio.new()
	theme.name = "Theme"
	theme.music = load(THEME)
	theme.music_volume_db = THEME_LEVEL
	return theme


func _add_loops(kind: String) -> void:
	var spec: Dictionary = said[kind]
	var streams: Array = spec.get("suoni", [spec.get("giorno", "")])
	var places: Array = spec["punti"]
	for i in places.size():
		var at := NarrowsPorto.point_of(places[i])
		var spot := _spot(spec, load(BED % streams[i % streams.size()]), at)
		_loops.append(
			{"spot": spot, "spec": spec, "phase": i * 2.4, "open": kind in AIR, "kind": kind}
		)


func _spot(spec: Dictionary, stream: AudioStream, at: Vector3) -> AudioStreamPlayer3D:
	var spot := _player(spec, StringName(spec.get("gruppo", "Ambience")))
	spot.position = at
	spot.volume_db = SILENT
	_start(spot, stream)
	return spot


## A random start keeps two shores from sounding as one.
func _start(spot: AudioStreamPlayer3D, stream: AudioStream) -> void:
	var loop := stream as AudioStreamOggVorbis
	loop.loop = true
	spot.stream = loop
	spot.play(randf() * loop.get_length())


func _add_call(title: String, spec: Dictionary) -> void:
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.05
	for format: String in spec["suoni"]:
		var n := 1
		while ResourceLoader.exists(CALL % (format % n)):
			takes.add_stream(-1, load(CALL % (format % n)))
			n += 1
	var player := _player(spec, StringName(spec.get("gruppo", "Ambience")))
	player.name = title.to_pascal_case()
	player.stream = takes
	var rest: Array = spec["riposo"]
	_calls.append({"player": player, "spec": spec, "wait": randf_range(rest[0] * 0.5, rest[1])})


func _player(spec: Dictionary, bus: StringName) -> AudioStreamPlayer3D:
	var player := AudioStreamPlayer3D.new()
	player.bus = bus
	player.unit_size = spec["misura"]
	player.max_distance = spec["portata"]
	player.max_db = LandSpot.CEILING_DB
	player.attenuation_filter_cutoff_hz = AirSounds.OPEN_AIR_HZ
	add_child(player)
	return player


func _wait_for(call: Dictionary, ear: Vector3, walls: float, delta: float) -> void:
	call["wait"] -= delta
	if call["wait"] > 0.0:
		return
	var spec: Dictionary = call["spec"]
	call["wait"] = randf_range(spec["riposo"][0], spec["riposo"][1])
	if _night and spec["di_giorno"]:
		return
	var near := places_near(spec["punti"], ear, spec["portata"])
	if near.is_empty():
		return
	var player: AudioStreamPlayer3D = call["player"]
	player.volume_db = float(spec["livello"]) + walls
	player.position = near.pick_random()
	player.play()


func _follow_carriers(delta: float) -> void:
	_to_pull -= delta
	for carrier: ZoneCarrier in _carriers:
		if carrier.is_moving() and _to_pull <= 0.0:
			_to_pull = PULL_EVERY
			_pull.global_position = carrier.global_position
			_pull.play()
