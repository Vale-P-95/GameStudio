## The leshy of Cedar Deep (design/mechanics/incontro-leshy.md): he never fights. He stands
## among the trunks no bigger than a blade of grass or as tall as a man, watches whoever is lost,
## points the wrong way, and takes bread and salt. Struck, he is simply no longer there.
##
## The node is the ground under his feet; he looks along its +Z. He casts no shadow. Where he is
## and what he does there is decided by LeshyScenes.
class_name Leshy
extends Node3D

## Wren struck him.
signal struck
## He is as small as a blade of grass again, and cannot be seen.
signal vanished
## He got to the end of `walk`.
signal arrived

const LOOPS: Array[StringName] = [&"Idle", &"Watch", &"Walk"]
## Ground speed of the clip "Walk" (m/s) and how fast he turns while walking (rad/s).
const WALK_SPEED := 1.02
const TURN_SPEED := 1.7
const BLEND := 0.35
## Seconds to get up to walking speed.
const START_TIME := 0.5
## Closer than this to a point of the walk, the next one is taken (m).
const REACHED := 0.25
## How far to his right the clip "StepAside" leaves him (m).
const STEP_ASIDE := 0.86
## Seconds he takes to grow out of the grass, and to sink back into it.
const GROW_TIME := 1.9
## Part of the clip "Vanish" in which he shrinks, from 0 to 1.
const SHRINK_FROM := 0.35
## His size among the blades of grass.
const GRASS_SIZE := 0.03
const SOUND := "res://audio/sfx/sfx_leshy_%s_%02d.wav"
## Sounds of the clips: clip, second, sound. Missing files are simply not heard.
const CUES: Array[Array] = [
	[&"Laugh", 0.55, &"laugh"],
	[&"Part", 0.05, &"struck"],
	[&"Regard", 4.1, &"sniff"],
	[&"StepAside", 0.6, &"step"],
	[&"StepAside", 1.9, &"step"],
]

## Callable(x, z) -> float: height of the ground.
var ground := Callable()
## Whom he watches; found in the group "player" when left empty.
var wren: Node3D
## False while he is hidden in the grass.
var here := false

var _way: Array[Vector2] = []
var _pace := 0.0
var _wanted: Array[StringName] = []
var _last_at := 0.0
var _growing := false
var _sounds: Dictionary[StringName, AudioStreamPlayer3D] = {}
var _gaze := SasabonsamGaze.new()

@onready var _model: Node3D = $Model
@onready var _clips: AnimationPlayer = $Model.find_children("*", "AnimationPlayer", true, false)[0]
@onready var _skeleton: Skeleton3D = $Model.find_children("*", "Skeleton3D", true, false)[0]


func _ready() -> void:
	for clip in LOOPS:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(_on_clip_finished)
	_gaze.name = "Gaze"
	_skeleton.add_child(_gaze)
	CreatureInk.apply(_model)
	# "He casts no shadow": it is the one thing that gives him away.
	for node in _model.find_children("*", "GeometryInstance3D", true, false):
		(node as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for cue in CUES:
		_add_sound(cue[2])
	_add_sound(&"presence")
	_hide()


func _process(delta: float) -> void:
	if not here:
		return
	if not is_instance_valid(wren):
		wren = get_tree().get_first_node_in_group(&"player") as Node3D
	_gaze.target = wren if current_clip() in [&"Watch", &"Idle", &"Walk", &"Bow"] else null
	_resize()
	if is_walking():
		_walk(delta)
	_run_cues()


func current_clip() -> StringName:
	return _clips.current_animation


func is_walking() -> bool:
	return not _way.is_empty()


## True from the moment he starts to sink into the grass.
func is_leaving() -> bool:
	return current_clip() in [&"Vanish", &"Part"] and not _growing


## Grows out of the grass at `at` (x, z), looking at `toward`, and goes on with `clip`.
func appear(at: Vector2, toward: Vector2, clip: StringName = &"Watch") -> void:
	_way.clear()
	_wanted.assign([clip])
	position = Vector3(at.x, _height(at), at.y)
	rotation.y = atan2(toward.x - at.x, toward.y - at.y)
	here = true
	show()
	_body_on(true)
	_growing = true
	_last_at = INF
	_clips.play(&"Vanish", 0.0, -_clips.get_animation(&"Vanish").length / GROW_TIME, true)
	_resize()
	_sounds[&"presence"].play()


## Sinks back into the grass. Does nothing when he is already going.
func vanish() -> void:
	if not here or is_leaving():
		return
	_way.clear()
	_wanted.clear()
	_growing = false
	_play(&"Vanish", 0.2)


## Plays a gesture, after the one he is making. Loops give way at once.
func gesture(clip: StringName) -> void:
	if not here or is_leaving():
		return
	if _growing or is_walking() or not current_clip() in LOOPS:
		_wanted.append(clip)
	elif current_clip() != clip:
		_play(clip)


## Walks through `way` (x, z) and goes back to watching.
func walk(way: Array[Vector2]) -> void:
	if way.is_empty() or not here or is_leaving() or _growing:
		return
	_way = way.duplicate()
	_pace = 0.0
	_play(&"Walk", 0.4)


## Hurtbox hook: a blow finds only moss and wind.
func filter_hit(info: DamageInfo) -> bool:
	if info.attacker != null and info.attacker.is_in_group(&"player") and not is_leaving():
		_way.clear()
		_wanted.clear()
		_growing = false
		_play(&"Part", 0.06)
		struck.emit()
	return false


func _play(clip: StringName, blend := BLEND) -> void:
	_last_at = -0.001
	_clips.play(clip, blend)


func _on_clip_finished(clip: StringName) -> void:
	if clip == &"Vanish" and not _growing or clip == &"Part":
		_hide()
		vanished.emit()
		return
	_growing = false
	var blend := BLEND
	if clip == &"StepAside":
		# The clip leaves his body to the right of the node: the node catches up.
		position += basis * Vector3(-STEP_ASIDE, 0.0, 0.0)
		position.y = _height(Vector2(position.x, position.z))
		blend = 0.0
	var next: StringName = &"Idle"
	while not _wanted.is_empty():
		next = _wanted.pop_front()
		# A loop never ends: it would keep him from what comes after it.
		if not next in LOOPS:
			break
	_play(next, blend)
	if blend == 0.0:
		_clips.advance(0.0)


func _hide() -> void:
	here = false
	_growing = false
	_way.clear()
	_wanted.clear()
	_clips.stop()
	_body_on(false)
	hide()


## As tall as the clip "Vanish" says: whole at first, then down into the grass.
func _resize() -> void:
	var size := 1.0
	if current_clip() == &"Vanish":
		var t := _clips.current_animation_position / _clips.current_animation_length
		size = lerpf(1.0, GRASS_SIZE, smoothstep(SHRINK_FROM, 1.0, t))
	elif current_clip() == &"Part":
		var t := _clips.current_animation_position / _clips.current_animation_length
		size = lerpf(1.0, GRASS_SIZE, smoothstep(0.55, 1.0, t))
	_model.scale = Vector3.ONE * size


## He always goes the way he looks, and turns as he goes: no foot ever slides sideways.
func _walk(delta: float) -> void:
	var at := Vector2(position.x, position.z)
	var left := _way[0] - at
	var looks := Vector2(sin(rotation.y), cos(rotation.y))
	if left.length() < REACHED or (left.length() < 1.2 and left.dot(looks) < 0.0):
		_way.pop_front()
		if _way.is_empty():
			_clips.speed_scale = 1.0
			_play(_wanted.pop_front() if not _wanted.is_empty() else &"Watch", 0.5)
			arrived.emit()
			return
		left = _way[0] - at
	_pace = move_toward(_pace, 1.0, delta / START_TIME)
	_clips.speed_scale = maxf(_pace, 0.3)
	var turn := angle_difference(rotation.y, atan2(left.x, left.y))
	rotation.y += clampf(turn, -TURN_SPEED * delta, TURN_SPEED * delta) * _pace
	at += Vector2(sin(rotation.y), cos(rotation.y)) * WALK_SPEED * _pace * delta
	position = Vector3(at.x, _height(at), at.y)


func _run_cues() -> void:
	if not is_walking():
		_clips.speed_scale = 1.0
	var clip := current_clip()
	var now := _clips.current_animation_position if clip != &"" else 0.0
	for cue in CUES:
		if cue[0] == clip and cue[1] > _last_at and cue[1] <= now:
			_sounds[cue[2]].play()
	_last_at = now


func _height(at: Vector2) -> float:
	return float(ground.call(at.x, at.y)) if ground.is_valid() else position.y


## Nobody bumps into a man as small as a blade of grass, or strikes him.
func _body_on(on: bool) -> void:
	($Body/CollisionShape3D as CollisionShape3D).set_deferred(&"disabled", not on)
	($Hurtbox/CollisionShape3D as CollisionShape3D).set_deferred(&"disabled", not on)


func _add_sound(sound: StringName) -> void:
	if _sounds.has(sound):
		return
	var player := AudioStreamPlayer3D.new()
	player.bus = &"SFX"
	player.unit_size = 10.0
	player.max_distance = 70.0
	player.position.y = 0.1 if sound == &"step" else 1.6
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.05
	var n := 1
	while ResourceLoader.exists(SOUND % [sound, n]):
		takes.add_stream(-1, load(SOUND % [sound, n]))
		n += 1
	player.stream = takes if n > 1 else null
	add_child(player)
	_sounds[sound] = player
