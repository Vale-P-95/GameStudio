## What the sasabonsam lets Wren hear, besides the warnings of his blows (the CreatureVoice) and
## his cries when struck (the CreatureFoley): calls from the bough, the rush and the crash of a
## dive, bark under his fingers, his back on the ground.
##
## Child of a Sasabonsam. The sounds of the body follow the second of the clip that plays, so
## they stay on the gesture when it is slowed or starts late. It listens and never drives him.
class_name SasabonsamSounds
extends Node3D

const DIR := "res://audio/sfx/sfx_sasabonsam_%s_%02d.wav"
## Sounds of each clip: second, sound, level in dB.
const CUES: Dictionary[StringName, Array] = {
	Sasabonsam.AMBUSH: [[0.0, &"ambush", -4.0]],
	Sasabonsam.LURKING: [[1.6, &"hook_click", -6.0]],
	Sasabonsam.PERCH_HIT: [[0.3, &"chain", -6.0]],
	Sasabonsam.GRAB: [[0.85, &"grab_snap", 0.0]],
	Sasabonsam.DIVE: [[0.7, &"dive_fall", 0.0], [1.86, &"dive_land", 2.0]],
	Sasabonsam.DESCEND: [[0.5, &"descend", 0.0], [3.3, &"dive_land", -8.0]],
	Sasabonsam.CLIMB: [[1.12, &"climb", 0.0], [2.45, &"climb", -3.0]],
	Sasabonsam.FALL:
	[
		[0.1, &"falling", 0.0],
		[1.54, &"back_fall", 3.0],
		[3.5, &"getup", 0.0],
		[5.7, &"rage", 0.0],
	],
	Sasabonsam.RAKE: [[0.74, &"claw", 0.0]],
	Sasabonsam.SLAM: [[1.15, &"slam", 0.0]],
	Sasabonsam.YIELD: [[0.2, &"yield", 0.0]],
}
## Sounds that answer to something that happens to him or to Wren.
const EVENTS: Array[StringName] = [&"call", &"caught", &"foot_hit", &"hooks_break", &"rage"]
const REACH := 70.0

## Seconds between two calls while he sits on the bough and waits for nobody.
@export var call_pause_min := 11.0
@export var call_pause_max := 22.0

## The players by sound, for those who have a file.
var players: Dictionary[StringName, AudioStreamPlayer3D] = {}

var _clip := &""
var _at := 0.0
var _call_wait := 0.0
var _clips: AnimationPlayer
var _hooks: BreakablePart
var _hooks_hp := 0.0
var _rng := RandomNumberGenerator.new()

@onready var _him := get_parent() as Sasabonsam


func _ready() -> void:
	_call_wait = _rng.randf_range(call_pause_min * 0.3, call_pause_min)
	_him.ready.connect(_listen, CONNECT_ONE_SHOT)


func _process(delta: float) -> void:
	if _clips == null:
		return
	_follow_clip(delta)
	if _him.place != Sasabonsam.Place.BOUGH or _him.current_move() != &"" or _him.is_lurking():
		return
	_call_wait -= delta
	if _call_wait <= 0.0:
		_call_wait = _rng.randf_range(call_pause_min, call_pause_max)
		play(&"call")


func play(sound: StringName, level := 0.0) -> void:
	if players.has(sound):
		players[sound].volume_db = level
		players[sound].global_position = _him.get_lock_on_point()
		players[sound].play()


func _listen() -> void:
	_clips = _him.find_children("*", "AnimationPlayer", true, false)[0]
	_hooks = _him.get_node("HookPart") as BreakablePart
	_hooks_hp = _hooks.hp
	for clip in CUES:
		for cue: Array in CUES[clip]:
			_add_player(cue[1])
	for sound in EVENTS:
		_add_player(sound)
	_hooks.broken.connect(_on_hooks_broken)
	Events.hit_landed.connect(_on_hit_landed)


## Plays what the clip has reached since the last frame.
func _follow_clip(delta: float) -> void:
	var clip := StringName(_clips.current_animation)
	var at := _clips.current_animation_position if clip != &"" else 0.0
	if clip != _clip or at < _at:
		_clip = clip
		_at = at - delta * 2.0
	for cue: Array in CUES.get(clip, []):
		if cue[0] > _at and cue[0] <= at or cue[0] == 0.0 and _at < 0.0:
			play(cue[1], cue[2])
	_at = at


func _on_hit_landed(info: DamageInfo) -> void:
	if info.attacker == _him:
		var attack := _him.current_attack
		if attack != null and attack.id == Sasabonsam.GRAB:
			play(&"caught")
	elif info.target == _him and _hooks.hp < _hooks_hp:
		_hooks_hp = _hooks.hp
		play(&"foot_hit")


## One handler for both sounds: a signal takes the same method only once, whatever is bound to it.
func _on_hooks_broken() -> void:
	play(&"hooks_break")
	play(&"rage")


func _add_player(sound: StringName) -> void:
	if players.has(sound):
		return
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.04
	var n := 1
	while ResourceLoader.exists(DIR % [sound, n]):
		takes.add_stream(-1, load(DIR % [sound, n]))
		n += 1
	if n == 1:
		return
	var out := AudioStreamPlayer3D.new()
	out.stream = takes
	out.bus = &"SFX"
	out.unit_size = 10.0
	out.max_distance = REACH
	add_child(out)
	players[sound] = out
