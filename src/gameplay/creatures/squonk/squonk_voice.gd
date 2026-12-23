## The voice of the squonk: a sob in time with the clip that is playing, only the sniffles when
## it trembles, and the fine rain that covers everything when it dissolves
## (design/audio/sfx-e-firme-sonore.md). It carries far enough to lead you to the glen.
class_name SquonkVoice
extends Node3D

const SOB := "res://audio/sfx/sfx_squonk_sob_01.wav"
const RAIN := "res://audio/ambience/amb_forest_rain_01.ogg"
## Second of the clip at which the voice starts, and second of the take it starts from.
const CUES: Dictionary[StringName, Vector2] = {
	&"Weep": Vector2(0.08, 0.0), &"Tremble": Vector2(0.4, 1.25)
}
const SOB_DB := 5.0
const TREMBLE_DB := -1.0
const RAIN_DB := -4.0
const SILENT_DB := -50.0
const RAIN_IN := 0.7
const RAIN_OUT := 2.6

var sob := AudioStreamPlayer3D.new()
var rain := AudioStreamPlayer3D.new()
var _last := 0.0
var _clip := &""
var _fade: Tween
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	name = "Voice"
	_rng.seed = 29
	_set_up(sob, SOB, 3.5, 34.0)
	_set_up(rain, RAIN, 3.0, 24.0)
	position.y = 0.3


## Called each frame with the clip of the body and how far it has gone.
func follow(clip: StringName, at: float) -> void:
	if clip != _clip:
		_clip = clip
		_last = -1.0
	if CUES.has(clip):
		var cue := CUES[clip]
		# A loop that starts again comes back before its cue.
		if at < _last:
			_last = -1.0
		if _last < cue.x and at >= cue.x:
			sob.volume_db = SOB_DB if clip == &"Weep" else TREMBLE_DB
			sob.pitch_scale = _rng.randf_range(0.95, 1.06)
			sob.play(cue.y)
	_last = at


## The rain swells while the body goes to water, then thins out over the pool.
func dissolve(seconds: float) -> void:
	hush()
	rain.volume_db = SILENT_DB
	rain.play(_rng.randf_range(0.0, 8.0))
	_fade = create_tween()
	_fade.tween_property(sob, "volume_db", SILENT_DB, 0.5)
	(
		_fade
		. parallel()
		. tween_property(rain, "volume_db", RAIN_DB, RAIN_IN)
		. set_ease(Tween.EASE_OUT)
		. set_trans(Tween.TRANS_EXPO)
	)
	_fade.tween_interval(maxf(0.0, seconds - RAIN_IN))
	_fade.tween_property(rain, "volume_db", SILENT_DB, RAIN_OUT).set_ease(Tween.EASE_IN)
	_fade.tween_callback(rain.stop)
	_fade.tween_callback(sob.stop)


func hush() -> void:
	if _fade != null:
		_fade.kill()
	rain.stop()


func _set_up(player: AudioStreamPlayer3D, path: String, size: float, reach: float) -> void:
	player.stream = load(path)
	player.bus = &"SFX"
	player.unit_size = size
	player.max_distance = reach
	add_child(player)
