## What the wind and the swarms of a land sound like: banners and awnings that flap, shop signs
## that creak, chimes that ring, bees around their hives, cranes and kites that call from the sky,
## the wax that boils in a foundry and the sea that breathes in a crack of the ice. The pieces
## are those that move (`KitSway`), the hives and the birds are those of `LandLife`, so nothing
## sounds where nothing moves. One player per kind serves the whole land: a loop goes to the
## nearest place and fades out before it moves to another, the rest sounds now and then.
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
## For each place of the bees, how much of its swarm is out (0-1); no entry means all of it.
var swarm_out: Array[Callable] = []

var _look := 0.0
var _wind: WindField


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
	_start(cloth, CLOTH, CLOTH_REACH, CLOTH_DB, 4.0)
	_start(bees, BEES, BEES_REACH, BEES_DB, 2.5)
	_start(crack, CRACK, CRACK_REACH, CRACK_DB, 5.0)
	for kind in boils:
		_start(boils[kind], BOILS[kind], BOIL_REACH, BOIL_DB, 2.5)
	for kind in tellers:
		_start_teller(kind)
	var loops := [cloth, bees, crack].any(func(loop: Roamer) -> bool: return loop.player != null)
	set_process(loops or not boils.is_empty() or not tellers.is_empty())


func _start_teller(kind: StringName) -> void:
	var how := NOW_AND_THEN[kind]
	var player := AudioStreamPlayer3D.new()
	player.name = String(kind).to_pascal_case()
	player.stream = Sfx.takes(TAKES % kind, 1.08)
	player.bus = &"Ambience"
	player.volume_db = how["level"]
	player.unit_size = how["unit"]
	player.max_distance = float(how["reach"]) * 1.5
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
		for loop: Roamer in [cloth, bees, crack] + boils.values():
			for i in loop.lines.size():
				loop.places[i] = nearest_on(loop.lines[i], ear)
			loop.wanted = nearest(loop.places, ear, loop.reach, loop.at)
	_play(cloth, delta, STORM_DB * storm)
	_play(bees, delta, _swarm_db())
	_play(crack, delta, 0.0)
	for kind in boils:
		_play(boils[kind], delta, 0.0)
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
	var how := NOW_AND_THEN[kind]
	var pause: Vector2 = (how["calm"] as Vector2).lerp(how["storm"], clampf(storm, 0.0, 1.0))
	teller.wait = randf_range(pause.x, pause.y)
	var near: Array[Vector3] = []
	for i in teller.places.size():
		var is_out := not teller.out[i].is_valid() or float(teller.out[i].call()) > 0.5
		if is_out and teller.places[i].distance_to(ear) < float(how["reach"]):
			near.append(teller.places[i])
	if near.is_empty():
		return
	teller.player.global_position = near.pick_random()
	teller.player.play()
