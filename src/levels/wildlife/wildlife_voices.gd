## The voices of the small animals: one when they take fright, and now and then one from a
## group near the listener, always after a long and uneven pause. Kinds without a recording
## (squirrel, butterfly) stay silent. Which sound and how long it waits are in
## `data/wildlife_kinds.json` (`voice`, `pause`, `calls`).
class_name WildlifeVoices
extends Node3D

const SOUND := "res://audio/sfx/sfx_wildlife_%s_%%02d.wav"
## Voices that may sound at once.
const PLAYERS := 3
## Seconds between one unprompted call and the next, whatever the kind.
const QUIET := Vector2(12.0, 30.0)
## Only animals this near the listener call unprompted (m).
const HEARING := 28.0

var _kinds: Dictionary = {}
var _streams: Dictionary[String, AudioStreamRandomizer] = {}
var _ready_at: Dictionary[String, float] = {}
var _players: Array[AudioStreamPlayer3D] = []
var _next_call := QUIET.x
var _time := 0.0
var _rng := RandomNumberGenerator.new()
var _land: Wildlife


func setup(land: Wildlife, kinds: Dictionary) -> void:
	_land = land
	_kinds = kinds
	_rng.randomize()
	for kind: String in kinds:
		if not kinds[kind].has("voice"):
			continue
		var takes := Sfx.takes(SOUND % kinds[kind]["voice"], 1.08)
		if takes != null:
			_streams[kind] = takes
	for i in PLAYERS:
		var player := AudioStreamPlayer3D.new()
		player.bus = &"SFX"
		player.volume_db = LandSpot.BEHIND_DB
		player.max_db = LandSpot.CEILING_DB
		player.unit_size = 5.0
		player.max_distance = 40.0
		add_child(player)
		_players.append(player)
	land.startled.connect(say)


func _process(delta: float) -> void:
	_time += delta
	_next_call -= delta
	if _next_call > 0.0:
		return
	_next_call = _rng.randf_range(QUIET.x, QUIET.y)
	var listener := get_viewport().get_camera_3d()
	if listener == null:
		return
	var near: Array[Array] = []
	for group in _land.groups:
		if not group.awake or group.animals.is_empty() or not _streams.has(group.kind):
			continue
		if not bool(group.spec.get("calls", true)):
			continue
		var animal := group.animals[_rng.randi() % group.animals.size()]
		if animal.state != &"away" and animal.at.distance_to(listener.global_position) < HEARING:
			near.append([group.kind, animal.at])
	if not near.is_empty():
		var chosen: Array = near[_rng.randi() % near.size()]
		say(chosen[0], chosen[1])


## Gives a voice to `kind` at `at`, unless that kind spoke too recently or all are busy.
func say(kind: String, at: Vector3) -> void:
	if not _streams.has(kind) or _time < _ready_at.get(kind, 0.0):
		return
	for player in _players:
		if player.playing:
			continue
		player.stream = _streams[kind]
		player.global_position = at
		player.play()
		var pause: Array = _kinds[kind]["pause"]
		_ready_at[kind] = _time + _rng.randf_range(float(pause[0]), float(pause[1]))
		return
