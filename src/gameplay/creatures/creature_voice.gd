## The voice of a creature: idle breath, attack warning and aggro bellow
## (design/audio/sfx-e-firme-sonore.md, section 3). Add it as a child of a
## Creature. It only listens to the creature's signals, never drives it.
## Every attack is heard before it lands (I-43).
class_name CreatureVoice
extends AudioStreamPlayer3D

## Land audio nodes go quiet when a creature bellows.
const HUSH_GROUP := &"land_audio"

@export var breath: AudioStream
@export var warning: AudioStream
## Attacks with a warning of their own, by attack id. The others use `warning`.
@export var attack_warnings: Dictionary[StringName, AudioStream] = {}
@export var bellow: AudioStream

@export_group("Breath")
## Seconds of rest between two breaths, picked at random in this range.
@export var breath_pause_min := 2.5
@export var breath_pause_max := 6.0
## Random pitch change of each breath, so the loop is not recognisable.
@export var breath_pitch_spread := 0.06
## Breath level compared with the other calls, in dB.
@export var breath_volume_db := -4.0
## Pitch of the warning before a low sweep (piano B1).
@export var low_sweep_pitch := 0.7
## Extra level of the breath while the posture is cracked, in dB.
@export var cracked_breath_db := 4.0

@export_group("Warning")
## Pitch and level of the warning on attacks the player can parry: lighter
## than the one that must be dodged.
@export var parryable_pitch := 1.15
@export var parryable_volume_db := -5.0
## Seconds the warning takes to fade once the attack starts to hit.
@export var warning_fade := 0.2

var _breath_wait := 0.0
var _call_volume := 0.0
var _fade: Tween
var _warning_playing := false

@onready var _creature := get_parent() as Creature


func _ready() -> void:
	_call_volume = volume_db
	_breath_wait = randf_range(breath_pause_min, breath_pause_max)
	if _creature == null:
		push_error("CreatureVoice needs a Creature parent")
		set_process(false)
		return
	_creature.attack_started.connect(_on_attack_started)
	_creature.roared.connect(_on_roared)
	_creature.catalogued.connect(_on_catalogued)
	Events.creature_stunned.connect(_on_creature_stopped)
	Events.creature_yielded.connect(_on_creature_stopped)


func _process(delta: float) -> void:
	if playing:
		# A parry or a sling stone can end the attack before it lands.
		if _warning_playing and _fade == null and not _creature.is_attacking():
			_fade_out()
		return
	if _creature.is_attacking():
		return
	_breath_wait -= delta
	if _breath_wait <= 0.0:
		_breath_wait = randf_range(breath_pause_min, breath_pause_max)
		var pitch := randf_range(1.0 - breath_pitch_spread, 1.0 + breath_pitch_spread)
		var loud := 0.0
		if _creature.resolve != null and _creature.resolve.is_cracked():
			# Cracked posture: panting, one breath after the other.
			_breath_wait = 0.0
			loud = cracked_breath_db
		_say(breath, pitch, breath_volume_db + loud)


func _on_attack_started(attack: AttackData) -> void:
	# The bellow is the bigger warning: let it finish.
	if playing and stream == bellow:
		return
	var call: AudioStream = attack_warnings.get(attack.id, warning)
	if call == null:
		return
	if attack.jumpable:
		# Low sweep: the same warning, deeper.
		_say(call, low_sweep_pitch, 0.0)
	elif attack.parryable:
		_say(call, parryable_pitch, parryable_volume_db)
	else:
		_say(call, 1.0, 0.0)
	_warning_playing = true


func _on_roared() -> void:
	_say(bellow, 1.0, 0.0)
	get_tree().call_group(HUSH_GROUP, &"hush")


func _on_catalogued() -> void:
	set_process(false)
	_fade_out()


func _on_creature_stopped(creature_id: StringName) -> void:
	if playing and _warning_playing and creature_id == _creature.data.id:
		_fade_out()


func _say(what: AudioStream, pitch: float, offset_db: float) -> void:
	if what == null:
		return
	if _fade != null:
		_fade.kill()
		_fade = null
	_warning_playing = false
	stream = what
	pitch_scale = pitch
	volume_db = _call_volume + offset_db
	play()


func _fade_out() -> void:
	if not playing:
		return
	if _fade != null:
		_fade.kill()
	_fade = create_tween()
	_fade.tween_property(self, "volume_db", -60.0, warning_fade)
	_fade.tween_callback(stop)
