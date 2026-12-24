## A creature's body sounds: being hit, footsteps and a few gestures of its own,
## and the shared cue of an attack (white can be parried, red must be dodged).
##
## Child of a Creature. Takes are found by name, `sfx_<creature>_<what>_NN.wav`,
## so a new take only has to be dropped in the folder. It listens to the
## creature and never drives it.
class_name CreatureFoley
extends Node3D

const DIR := "res://audio/sfx/sfx_%s_%s_%02d.wav"
const SOUNDS: Array[StringName] = [&"hurt", &"step", &"spine_break", &"dish_spill", &"emerge"]
## Metres between two footsteps of a body without a skeleton (those with one
## step when their feet come down).
const STRIDES: Dictionary[StringName, float] = {
	&"hodag": 2.2, &"kappa": 0.9, &"humbaba": 3.6, &"tarantasio": 0.0, &"mapinguari": 1.1
}

## What the blade lands on, heard with its blow. Fur sounds like hide.
const IMPACT_DIR := "res://audio/sfx/sfx_combat_impact_%s_%%02d.wav"
const IMPACTS: Dictionary[int, String] = {
	CreatureData.Surface.FLESH: "flesh",
	CreatureData.Surface.FUR: "flesh",
	CreatureData.Surface.SCALES: "scales",
	CreatureData.Surface.SHELL: "shell",
	CreatureData.Surface.BARK: "bark",
}
## Creatures whose breaking parts have a sound of their own elsewhere.
const OWN_BREAK: Array[StringName] = [&"sasabonsam"]
const TELL_DIR := "res://audio/sfx/sfx_tell_%s_%s_01.wav"
var tell: AudioStreamPlayer3D
var players: Dictionary[StringName, AudioStreamPlayer3D] = {}

var _contacts: FootContacts
var _speed := 0.0
var _walked := 0.0
var _last_position := Vector3.ZERO

@onready var _creature := get_parent() as Creature


func _ready() -> void:
	if _creature == null:
		push_error("CreatureFoley needs a Creature parent")
		set_physics_process(false)
		return
	_creature.ready.connect(_listen, CONNECT_ONE_SHOT)


func _physics_process(delta: float) -> void:
	var moved := _creature.global_position - _last_position
	_last_position = _creature.global_position
	var stride: float = STRIDES.get(_creature.data.id, 0.0)
	var speed := Vector2(moved.x, moved.z).length() / maxf(delta, 0.001)
	_speed = speed
	if _contacts != null:
		return
	# A teleport or a fall is not a walk.
	if stride <= 0.0 or speed < 0.3 or speed > 20.0 or not _creature.is_on_floor():
		return
	_walked += speed * delta
	if _walked >= stride:
		_walked -= stride
		play(&"step")


func play(sound: StringName) -> void:
	if players.has(sound):
		players[sound].play()


func _listen() -> void:
	for sound in SOUNDS:
		var takes := _takes(_creature.data.id, sound)
		if takes != null:
			players[sound] = _make_player(takes)
	_last_position = _creature.global_position
	if players.has(&"step") and STRIDES.get(_creature.data.id, 0.0) > 0.0:
		_contacts = FootContacts.find_under(_creature, _creature)
		if _contacts != null:
			_contacts.min_gap = 0.18
			add_child(_contacts)
			_contacts.planted.connect(_on_foot_planted)
	var impact := Sfx.takes(IMPACT_DIR % IMPACTS[_creature.data.surface])
	if impact != null:
		players[&"impact"] = _make_player(impact)
	Events.hit_landed.connect(_on_hit_landed)
	for moment: StringName in [&"posture_break", &"yield"]:
		var takes := Sfx.takes("res://audio/sfx/sfx_combat_" + moment + "_%02d.wav")
		if takes != null:
			players[moment] = _make_player(takes)
	var breaking := players.get(&"spine_break") as AudioStreamPlayer3D
	if breaking == null and not OWN_BREAK.has(_creature.data.id):
		breaking = _make_player(Sfx.takes("res://audio/sfx/sfx_combat_part_break_%02d.wav"))
		players[&"spine_break"] = breaking
	# A big body that gives up goes down with all its weight.
	if _creature.data.size >= CreatureData.Size.LARGE:
		players[&"fall"] = _make_player(Sfx.takes("res://audio/sfx/sfx_combat_fall_%02d.wav"))
	Events.creature_stunned.connect(_on_moment.bind(&"posture_break"))
	Events.creature_yielded.connect(_on_yielded)
	tell = _make_player(null)
	_creature.attack_started.connect(_on_attack_started)
	for part in _creature.find_children("*", "BreakablePart", true, false):
		(part as BreakablePart).broken.connect(play.bind(&"spine_break"))
	if _creature.has_signal(&"dish_tipped"):
		_creature.connect(&"dish_tipped", play.bind(&"dish_spill"))
	if _creature.has_signal(&"bowed_back"):
		_creature.connect(&"bowed_back", play.bind(&"dish_spill"))
	if _creature.has_signal(&"dive_changed"):
		_creature.connect(&"dive_changed", _on_dive_changed)


## Which cue an attack gets: `cord` when it travels or starts unseen, else `breath`.
static func tell_path(parryable: bool, far: bool) -> String:
	return TELL_DIR % ["cord" if far else "breath", "parry" if parryable else "dodge"]


func _on_foot_planted() -> void:
	if _speed >= 0.3 and _speed <= 20.0 and _creature.is_on_floor():
		play(&"step")


func _on_attack_started(attack: AttackData) -> void:
	# A warning made for this very attack wins over the shared cue.
	var voice := _creature.get_node_or_null("Voice") as CreatureVoice
	if voice != null and voice.attack_warnings.has(attack.id):
		return
	var far := attack.travel_speed > 0.0
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		far = far or not camera.is_position_in_frustum(_creature.global_position + Vector3.UP)
	# A low sweep is the red cue, deeper, like the creature's own warning.
	tell.stream = load(tell_path(attack.parryable and not attack.jumpable, far))
	var deep := voice.low_sweep_pitch if voice != null else 0.7
	tell.pitch_scale = deep if attack.jumpable else 1.0
	tell.play()


func _on_hit_landed(info: DamageInfo) -> void:
	if info.target != _creature:
		return
	play(&"hurt")
	# Arrows and stones have their own arrival; a stopped blow never reaches the skin.
	if not (info.ranged or info.blocked or info.parried):
		play(&"impact")


func _on_moment(creature_id: StringName, moment: StringName) -> void:
	if creature_id == _creature.data.id:
		play(moment)


## One connection for both sounds: Godot refuses a second one with another bound argument.
func _on_yielded(creature_id: StringName) -> void:
	_on_moment(creature_id, &"yield")
	_on_moment(creature_id, &"fall")


func _on_dive_changed(diving: bool) -> void:
	if not diving:
		play(&"emerge")


static func _takes(id: StringName, sound: StringName) -> AudioStreamRandomizer:
	var takes: AudioStreamRandomizer = null
	var n := 1
	while ResourceLoader.exists(DIR % [id, sound, n]):
		if takes == null:
			takes = AudioStreamRandomizer.new()
			takes.random_pitch = 1.04
		takes.add_stream(-1, load(DIR % [id, sound, n]))
		n += 1
	return takes


func _make_player(takes: AudioStream) -> AudioStreamPlayer3D:
	var out := AudioStreamPlayer3D.new()
	out.stream = takes
	out.bus = &"SFX"
	out.unit_size = 8.0
	out.max_distance = 60.0
	out.position = Vector3.UP
	add_child(out)
	return out
