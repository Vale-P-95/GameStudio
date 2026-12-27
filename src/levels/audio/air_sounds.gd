## What the wind and the swarms of a land sound like: banners and awnings that flap, shop signs
## that creak, chimes that ring, bees around their hives, cranes and kites that call from the sky,
## the wax that boils in a foundry and the sea that breathes in a crack of the ice. The pieces
## are those that move (`KitSway`), the hives and the birds are those of `LandLife`, so nothing
## sounds where nothing moves. One player per kind serves the whole land: a loop goes to the
## nearest place and fades out before it moves to another, the rest sounds now and then.
## The wind in the plants, the far animals and the old wood of each land come from the places
## named in the `sounds` of its life data (`add_nature`).
## Made by `LandLife` when it fills the air of its land.
class_name AirSounds
extends Node3D

const CLOTH := "res://audio/ambience/amb_cloth_wind_01.ogg"
const BEES := "res://audio/ambience/amb_bees_01.ogg"
const CRACK := "res://audio/ambience/amb_tide_crevasse_01.ogg"
## Each cauldron has its own boil: two stand side by side and are heard together.
const BOILS: Dictionary[String, String] = {
	"hold_arch_wax_cauldron_a": "res://audio/ambience/amb_wax_cauldron_01.ogg",
	"hold_arch_wax_cauldron_b": "res://audio/ambience/amb_wax_cauldron_02.ogg",
}
## What sounds now and then: how far it is heard (m), its volume (dB), its size (m) and the
## seconds between two times, on a calm day and in a storm.
const NOW_AND_THEN: Dictionary[StringName, Dictionary] = {
	&"sign_creak":
	{"reach": 16.0, "level": 0.0, "unit": 3.0, "calm": Vector2(9, 22), "storm": Vector2(3, 7)},
	&"chime_shell":
	{"reach": 18.0, "level": -3.0, "unit": 3.0, "calm": Vector2(7, 18), "storm": Vector2(2.5, 5)},
	&"chime_bronze":
	{"reach": 22.0, "level": -4.0, "unit": 3.5, "calm": Vector2(8, 20), "storm": Vector2(3, 6)},
	&"crane_call":
	{
		"reach": 190.0,
		"level": -5.0,
		"unit": 45.0,
		"calm": Vector2(25, 60),
		"storm": Vector2(25, 60)
	},
	&"kite_cry":
	{
		"reach": 150.0,
		"level": -4.0,
		"unit": 40.0,
		"calm": Vector2(30, 75),
		"storm": Vector2(30, 75)
	},
}
## The same for the sounds of nature: they stay under the work of the people.
const NATURE_NOW_AND_THEN: Dictionary[StringName, Dictionary] = {
	&"cedar_raven":
	{
		"reach": 90.0,
		"level": 0.0,
		"unit": 16.0,
		"calm": Vector2(20, 55),
		"storm": Vector2(40, 90),
		"day": true
	},
	&"vales_bamboo":
	{"reach": 24.0, "level": 0.0, "unit": 8.0, "calm": Vector2(8, 22), "storm": Vector2(2.5, 6)},
	&"vales_choughs":
	{
		"reach": 150.0,
		"level": -5.0,
		"unit": 30.0,
		"calm": Vector2(25, 70),
		"storm": Vector2(50, 100),
		"day": true
	},
	&"floe_icegroan":
	{"reach": 110.0, "level": 0.0, "unit": 24.0, "calm": Vector2(18, 45), "storm": Vector2(8, 20)},
	&"narrows_oyster":
	{
		"reach": 70.0,
		"level": -8.0,
		"unit": 10.0,
		"calm": Vector2(15, 40),
		"storm": Vector2(30, 70),
		"day": true
	},
	&"hold_swifts":
	{
		"reach": 70.0,
		"level": 0.0,
		"unit": 14.0,
		"calm": Vector2(12, 35),
		"storm": Vector2(45, 90),
		"day": true
	},
	&"stillmere_heron":
	{
		"reach": 90.0,
		"level": -15.0,
		"unit": 16.0,
		"calm": Vector2(30, 80),
		"storm": Vector2(60, 120),
		"day": true
	},
	&"plains_door":
	{"reach": 40.0, "level": -2.0, "unit": 7.0, "calm": Vector2(18, 50), "storm": Vector2(3, 8)},
	&"hold_beam":
	{"reach": 16.0, "level": 3.0, "unit": 6.0, "calm": Vector2(14, 40), "storm": Vector2(5, 12)},
}
## Loops of nature: how far (m), volume (dB), size (m), takes (one per file) and whether the
## wind of a storm raises them.
const NATURE_LOOPS: Dictionary[StringName, Dictionary] = {
	&"cedar_crowns": {"reach": 45.0, "level": -7.0, "unit": 10.0, "takes": 1},
	&"plains_grass": {"reach": 18.0, "level": 0.0, "unit": 10.0, "takes": 2},
	&"narrows_pines": {"reach": 28.0, "level": 0.0, "unit": 12.0, "takes": 2},
	&"stillmere_reeds": {"reach": 16.0, "level": -5.0, "unit": 10.0, "takes": 1},
}
const NATURE_BED := "res://audio/ambience/amb_%s_%02d.ogg"
## Godot muffles the highs of a 3D sound as it gets farther (5 kHz): the dry plants and the
## birds are all up there and vanish a few steps away, so the sounds of nature keep them.
const OPEN_AIR_HZ := 20500.0
## Hours of the birds that fly by day.
const DAY := Vector2(6.0, 20.0)
const TAKES := "res://audio/sfx/sfx_%s_%%02d.wav"
## Ways of moving (`KitSway.WAYS`) that belong to a stretched or hanging cloth.
const CLOTH_WAYS: Array[String] = ["hang", "flag", "wall"]
## Pieces with a sign on iron rings.
const SIGNS: Array[String] = ["hold_sign_", "coast_lee_shop", "coast_shop_sails"]
## Pieces with shells, wood or bones on strings, and pieces with small bells.
const SHELL_CHIMES: Array[String] = ["marsh_shell_chime", "forest_loft_charms", "floe_wind_hoop"]
const BRONZE_CHIMES: Array[String] = [
	"mountain_chime_post", "mountain_bell_pavilion", "floe_bell_tree", "floe_tusk_chime"
]
## Flocks of `LandLife` that call, by the model of their bird.
const BIRDS: Dictionary[String, StringName] = {"crane_fly": &"crane_call", "kite_fly": &"kite_cry"}
## Swarms that hum: flies, midges and soot stay silent.
const HUMMING := "bees"
## How far above the foot of a piece its cloth or sign hangs (m).
const HANGS := 2.2
## Farther than this from the listener nothing plays (m).
const CLOTH_REACH := 22.0
const BEES_REACH := 14.0
const CRACK_REACH := 20.0
const BOIL_REACH := 14.0
## A loop leaves its place only for one this much nearer (m), or it would hop between two.
const LOYALTY := 3.0
## Seconds to fade a loop fully in or out.
const FADE := 1.2
const CLOTH_DB := -4.0
const BEES_DB := -5.0
const CRACK_DB := -3.0
const BOIL_DB := -6.0
## Louder by this much in a full storm (dB).
const STORM_DB := 6.0
## How fast the sound of a line follows the listener along it (m/s).
const FOLLOW := 14.0
## Seconds between two looks for the nearest place.
const LOOK := 0.4


## One loop shared by many places.
class Roamer:
	var player: AudioStreamPlayer3D
	var places: Array[Vector3] = []
	var reach := 0.0
	var level := 0.0
	var share := 0.0
	var at := -1
	var wanted := -1
	## When given, the takes: each place keeps one of them.
	var streams: Array[AudioStream] = []
	## When given, each place is the point of its line nearest to the listener.
	var lines: Array[PackedVector3Array] = []


## One kind of sound that many places make now and then.
class Teller:
	var player: AudioStreamPlayer3D
	var places: Array[Vector3] = []
	## For each place, how much of who sounds there is out (0-1).
	var out: Array[Callable] = []
	var wait := 0.0


var cloth := Roamer.new()
var bees := Roamer.new()
var crack := Roamer.new()
var boils: Dictionary[String, Roamer] = {}
var tellers: Dictionary[StringName, Teller] = {}
var nature: Dictionary[StringName, Roamer] = {}
## For each place of the bees, how much of its swarm is out (0-1); no entry means all of it.
var swarm_out: Array[Callable] = []

var _look := 0.0
var _wind: WindField
var _clock: DayNightCycle


func _init() -> void:
	name = "AirSounds"


## Notes what sounds among the pieces of a land, from the `objects` of its layout or the `pieces`
## of its levels. `height_at` (x, z) gives the ground under a piece that does not say its height.
func add_pieces(objects: Array, height_at: Callable) -> void:
	for piece: Dictionary in objects:
		var kind := String(piece.get("k", piece.get("piece", "")))
		var tells := told_by(kind)
		var is_cloth := KitSway.parts_of(kind).any(
			func(part: Dictionary) -> bool: return part["way"] in CLOTH_WAYS
		)
		if tells == &"" and not is_cloth and not BOILS.has(kind):
			continue
		var x := float(piece["x"])
		var z := float(piece["z"])
		var ground: float = float(piece["y"]) if piece.has("y") else height_at.call(x, z)
		if is_nan(ground):
			continue
		var at := Vector3(x, ground + HANGS, z)
		if tells != &"":
			_add_teller(tells, at)
		if is_cloth:
			cloth.places.append(at)
		if BOILS.has(kind):
			if not boils.has(kind):
				boils[kind] = Roamer.new()
			boils[kind].places.append(at)


## Notes the places of the sounds of nature of a land. Each entry of `specs` names a `sound`,
## how high above the ground it is (`height`, m) and where it comes from: the pieces whose kind
## begins with one of `pieces`, or one point out of `step` of the `lines` of the layout.
func add_nature(specs: Array, objects: Array, lines: Dictionary, height_at: Callable) -> void:
	for spec: Dictionary in specs:
		var sound := StringName(spec["sound"])
		var height := float(spec.get("height", HANGS))
		var places: Array[Vector3] = []
		var kinds: Array = spec.get("pieces", [])
		for piece: Dictionary in objects:
			var kind := String(piece.get("k", piece.get("piece", "")))
			if not kinds.any(kind.begins_with):
				continue
			var x := float(piece["x"])
			var z := float(piece["z"])
			var ground: float = float(piece["y"]) if piece.has("y") else height_at.call(x, z)
			if not is_nan(ground):
				places.append(Vector3(x, ground + height, z))
		for line: String in spec.get("lines", []):
			for strip: Array in lines.get(line, []):
				for i in range(0, strip.size(), int(spec.get("step", 1))):
					var x := float(strip[i][0])
					var z := float(strip[i][1])
					var ground: float = height_at.call(x, z)
					if not is_nan(ground):
						places.append(Vector3(x, ground + height, z))
		if places.is_empty():
			continue
		if NATURE_LOOPS.has(sound):
			if not nature.has(sound):
				nature[sound] = Roamer.new()
			nature[sound].places.append_array(places)
		else:
			for at in places:
				_add_teller(sound, at)


static func is_day(hour: float) -> bool:
	return hour >= DAY.x and hour < DAY.y


## What a piece sounds like now and then, empty when it is silent.
static func told_by(kind: String) -> StringName:
	if SIGNS.any(kind.begins_with):
		return &"sign_creak"
	if kind in SHELL_CHIMES:
		return &"chime_shell"
	return &"chime_bronze" if kind in BRONZE_CHIMES else &""


## Notes a flock that circles around `at`, if its birds call; `out` says how many are flying.
func add_flock(model: String, at: Vector3, out: Callable) -> void:
	if BIRDS.has(model):
		_add_teller(BIRDS[model], at, out)


## Notes a crack of the ice, a line of [x, z] points: the sea under it follows the listener.
func add_crack(points: Array, height_at: Callable) -> void:
	var line := PackedVector3Array()
	for point: Array in points:
		var ground: float = height_at.call(float(point[0]), float(point[1]))
		line.append(Vector3(float(point[0]), 0.0 if is_nan(ground) else ground, float(point[1])))
	if line.is_empty():
		return
	crack.lines.append(line)
	crack.places.append(line[0])


func _add_teller(kind: StringName, at: Vector3, out := Callable()) -> void:
	if not tellers.has(kind):
		tellers[kind] = Teller.new()
	tellers[kind].places.append(at)
	tellers[kind].out.append(out)


## Notes a hive at `at`; `out` says how much of its swarm is flying.
func add_hive(at: Vector3, out: Callable) -> void:
	bees.places.append(at)
	swarm_out.append(out)


func _ready() -> void:
	_wind = get_node_or_null("../../WindField") as WindField
	_clock = get_node_or_null("../../DayNightCycle") as DayNightCycle
	_start(cloth, CLOTH, CLOTH_REACH, CLOTH_DB, 4.0)
	_start(bees, BEES, BEES_REACH, BEES_DB, 2.5)
	_start(crack, CRACK, CRACK_REACH, CRACK_DB, 5.0)
	for kind in boils:
		_start(boils[kind], BOILS[kind], BOIL_REACH, BOIL_DB, 2.5)
	for sound in nature:
		var how := NATURE_LOOPS[sound]
		for take in int(how["takes"]):
			var stream := load(NATURE_BED % [sound, take + 1]) as AudioStreamOggVorbis
			stream.loop = true
			nature[sound].streams.append(stream)
		_start(nature[sound], NATURE_BED % [sound, 1], how["reach"], how["level"], how["unit"])
		if nature[sound].player != null:
			nature[sound].player.attenuation_filter_cutoff_hz = OPEN_AIR_HZ
	for kind in tellers:
		_start_teller(kind)
	var loops := [cloth, bees, crack].any(func(loop: Roamer) -> bool: return loop.player != null)
	set_process(loops or not boils.is_empty() or not nature.is_empty() or not tellers.is_empty())


func _start_teller(kind: StringName) -> void:
	var how := _how(kind)
	var player := AudioStreamPlayer3D.new()
	player.name = String(kind).to_pascal_case()
	player.stream = Sfx.takes(TAKES % kind, 1.08)
	player.bus = &"Ambience"
	player.volume_db = how["level"] + LandSpot.BEHIND_DB
	player.max_db = LandSpot.CEILING_DB
	player.unit_size = how["unit"]
	player.max_distance = float(how["reach"]) * 1.5
	if NATURE_NOW_AND_THEN.has(kind):
		player.attenuation_filter_cutoff_hz = OPEN_AIR_HZ
	add_child(player)
	tellers[kind].player = player
	tellers[kind].wait = randf_range(1.0, (how["calm"] as Vector2).x)


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var ear := camera.global_position
	var storm := _wind.storm if _wind != null else 0.0
	_look -= delta
	if _look <= 0.0:
		_look = LOOK
		for loop: Roamer in [cloth, bees, crack] + boils.values() + nature.values():
			for i in loop.lines.size():
				loop.places[i] = nearest_on(loop.lines[i], ear)
			loop.wanted = nearest(loop.places, ear, loop.reach, loop.at)
	_play(cloth, delta, STORM_DB * storm)
	_play(bees, delta, _swarm_db())
	_play(crack, delta, 0.0)
	for kind in boils:
		_play(boils[kind], delta, 0.0)
	for sound in nature:
		_play(nature[sound], delta, STORM_DB * storm)
	for kind in tellers:
		_tell(kind, delta, ear, storm)


## Index of the place nearest to `ear` within `reach`, -1 if none. The place `now` in use wins
## unless another is nearer by LOYALTY.
static func nearest(places: Array[Vector3], ear: Vector3, reach: float, now := -1) -> int:
	var best := -1
	var closest := reach
	for i in places.size():
		var far := places[i].distance_to(ear) - (LOYALTY if i == now else 0.0)
		if far < closest:
			closest = far
			best = i
	return best


## The point of `line` nearest to `ear`.
static func nearest_on(line: PackedVector3Array, ear: Vector3) -> Vector3:
	var best := line[0]
	for i in line.size() - 1:
		var at := Geometry3D.get_closest_point_to_segment(ear, line[i], line[i + 1])
		if at.distance_squared_to(ear) < best.distance_squared_to(ear):
			best = at
	return best


func _start(loop: Roamer, path: String, reach: float, level: float, unit: float) -> void:
	if loop.places.is_empty():
		return
	loop.reach = reach
	loop.level = level
	loop.player = AudioStreamPlayer3D.new()
	var stream := load(path) as AudioStreamOggVorbis
	stream.loop = true
	loop.player.stream = stream
	loop.player.bus = &"Ambience"
	loop.player.max_db = LandSpot.CEILING_DB
	loop.player.unit_size = unit
	loop.player.max_distance = reach
	add_child(loop.player)


## Fades out before moving, so a loop never jumps across the land while it is heard.
func _play(loop: Roamer, delta: float, extra_db: float) -> void:
	if loop.player == null:
		return
	var stays := loop.wanted == loop.at and loop.at >= 0
	loop.share = move_toward(loop.share, 1.0 if stays else 0.0, delta / FADE)
	if loop.share <= 0.0 and not stays:
		loop.at = loop.wanted
		if loop.at < 0:
			loop.player.stop()
			return
		loop.player.global_position = loop.places[loop.at]
		if not loop.streams.is_empty():
			var stream := loop.streams[loop.at % loop.streams.size()]
			if loop.player.stream != stream:
				loop.player.stop()
				loop.player.stream = stream
		if not loop.player.playing:
			loop.player.play(randf() * loop.player.stream.get_length())
	elif not loop.lines.is_empty():
		loop.player.global_position = loop.player.global_position.move_toward(
			loop.places[loop.at], FOLLOW * delta
		)
	loop.player.volume_db = loop.level + extra_db + linear_to_db(maxf(loop.share, 0.001))


## The hum follows the swarm: it thins out at dusk and in the rain with it.
func _swarm_db() -> float:
	if bees.at < 0 or not swarm_out[bees.at].is_valid():
		return 0.0
	return linear_to_db(clampf(float(swarm_out[bees.at].call()), 0.001, 1.0))


func _tell(kind: StringName, delta: float, ear: Vector3, storm: float) -> void:
	var teller := tellers[kind]
	teller.wait -= delta
	if teller.wait > 0.0 or teller.player.playing:
		return
	var how := _how(kind)
	var pause: Vector2 = (how["calm"] as Vector2).lerp(how["storm"], clampf(storm, 0.0, 1.0))
	teller.wait = randf_range(pause.x, pause.y) * LandSpot.REST
	if how.get("day", false) and _clock != null and not is_day(_clock.time_of_day):
		return
	var near: Array[Vector3] = []
	for i in teller.places.size():
		var is_out := not teller.out[i].is_valid() or float(teller.out[i].call()) > 0.5
		if is_out and teller.places[i].distance_to(ear) < float(how["reach"]):
			near.append(teller.places[i])
	if near.is_empty():
		return
	teller.player.global_position = near.pick_random()
	teller.player.play()


## How a sound heard now and then is heard, whichever table it is in.
static func _how(kind: StringName) -> Dictionary:
	return NOW_AND_THEN[kind] if NOW_AND_THEN.has(kind) else NATURE_NOW_AND_THEN[kind]
