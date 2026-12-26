## What the wind and the swarms of a land sound like: banners and awnings that flap, shop signs
## that creak, bees around their hives. The pieces are those that move (`KitSway`), the hives are
## the swarms of `LandLife`, so nothing sounds where nothing moves. One player per kind serves
## the whole land: it goes to the nearest place and fades out before it moves to another.
## Made by `LandLife` when it fills the air of its land.
class_name AirSounds
extends Node3D

const CLOTH := "res://audio/ambience/amb_cloth_wind_01.ogg"
const BEES := "res://audio/ambience/amb_bees_01.ogg"
const CREAK := "res://audio/sfx/sfx_sign_creak_%02d.wav"
## Ways of moving (`KitSway.WAYS`) that belong to a stretched or hanging cloth.
const CLOTH_WAYS: Array[String] = ["hang", "flag", "wall"]
## Pieces with a sign on iron rings.
const SIGNS: Array[String] = ["hold_sign_", "coast_lee_shop", "coast_shop_sails"]
## Swarms that hum: flies, midges and soot stay silent.
const HUMMING := "bees"
## How far above the foot of a piece its cloth or sign hangs (m).
const HANGS := 2.2
## Farther than this from the listener nothing plays (m).
const CLOTH_REACH := 22.0
const BEES_REACH := 14.0
const SIGN_REACH := 16.0
## A loop leaves its place only for one this much nearer (m), or it would hop between two.
const LOYALTY := 3.0
## Seconds to fade a loop fully in or out.
const FADE := 1.2
const CLOTH_DB := -4.0
const BEES_DB := -5.0
## Louder by this much in a full storm (dB).
const STORM_DB := 6.0
## Seconds between two creaks, on a calm day and in a storm.
const CREAK_CALM := Vector2(9.0, 22.0)
const CREAK_STORM := Vector2(3.0, 7.0)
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


var cloth := Roamer.new()
var bees := Roamer.new()
var signs: Array[Vector3] = []
## For each place of the bees, how much of its swarm is out (0-1); no entry means all of it.
var swarm_out: Array[Callable] = []

var _creak: AudioStreamPlayer3D
var _creak_wait := CREAK_CALM.x
var _look := 0.0
var _wind: WindField


func _init() -> void:
	name = "AirSounds"


## Notes where the cloths and the signs of a land hang, from the `objects` of its layout.
## `height_at` (x, z) gives the ground under a piece that does not say its own height.
func add_pieces(objects: Array, height_at: Callable) -> void:
	for piece: Dictionary in objects:
		var kind := String(piece.get("k", ""))
		var is_sign := SIGNS.any(kind.begins_with)
		var is_cloth := KitSway.parts_of(kind).any(
			func(part: Dictionary) -> bool: return part["way"] in CLOTH_WAYS
		)
		if not is_sign and not is_cloth:
			continue
		var x := float(piece["x"])
		var z := float(piece["z"])
		var ground: float = float(piece["y"]) if piece.has("y") else height_at.call(x, z)
		if is_nan(ground):
			continue
		var at := Vector3(x, ground + HANGS, z)
		if is_sign:
			signs.append(at)
		if is_cloth:
			cloth.places.append(at)


## Notes a hive at `at`; `out` says how much of its swarm is flying.
func add_hive(at: Vector3, out: Callable) -> void:
	bees.places.append(at)
	swarm_out.append(out)


func _ready() -> void:
	_wind = get_node_or_null("../../WindField") as WindField
	_start(cloth, CLOTH, CLOTH_REACH, CLOTH_DB, 4.0)
	_start(bees, BEES, BEES_REACH, BEES_DB, 2.5)
	if not signs.is_empty():
		_creak = AudioStreamPlayer3D.new()
		_creak.name = "Creak"
		_creak.stream = Sfx.takes(CREAK, 1.08)
		_creak.bus = &"Ambience"
		_creak.unit_size = 3.0
		_creak.max_distance = SIGN_REACH * 1.5
		add_child(_creak)
	set_process(cloth.player != null or bees.player != null or _creak != null)


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var ear := camera.global_position
	var storm := _wind.storm if _wind != null else 0.0
	_look -= delta
	if _look <= 0.0:
		_look = LOOK
		cloth.wanted = nearest(cloth.places, ear, cloth.reach, cloth.at)
		bees.wanted = nearest(bees.places, ear, bees.reach, bees.at)
	_play(cloth, delta, STORM_DB * storm)
	_play(bees, delta, _swarm_db())
	_creak_now_and_then(delta, ear, storm)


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
	loop.player.volume_db = loop.level + extra_db + linear_to_db(maxf(loop.share, 0.001))


## The hum follows the swarm: it thins out at dusk and in the rain with it.
func _swarm_db() -> float:
	if bees.at < 0 or not swarm_out[bees.at].is_valid():
		return 0.0
	return linear_to_db(clampf(float(swarm_out[bees.at].call()), 0.001, 1.0))


func _creak_now_and_then(delta: float, ear: Vector3, storm: float) -> void:
	if _creak == null:
		return
	_creak_wait -= delta
	if _creak_wait > 0.0 or _creak.playing:
		return
	var pause := CREAK_CALM.lerp(CREAK_STORM, clampf(storm, 0.0, 1.0))
	_creak_wait = randf_range(pause.x, pause.y)
	var near: Array[Vector3] = signs.filter(
		func(at: Vector3) -> bool: return at.distance_to(ear) < SIGN_REACH
	)
	if near.is_empty():
		return
	_creak.global_position = near.pick_random()
	_creak.play()
