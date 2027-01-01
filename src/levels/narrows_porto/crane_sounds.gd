## What the crane of the harbour is heard doing: the pawl on its teeth, the axle groaning under the
## load, the rope tightening over the sheave, the whole house creaking round on its pivot, and the
## basket put down. The sounds are laid along the way done, not along time: slower work groans more
## seldom, and nothing is heard with the crane still.
class_name CraneSounds
extends Node3D

const CLACKS := "res://audio/sfx/sfx_narrows_pawl_%02d.wav"
const GROANS := "res://audio/sfx/sfx_narrows_pier_creak_%02d.wav"
const STRAINS := "res://audio/sfx/sfx_work_rope_%02d.wav"
const TURNS := "res://audio/sfx/sfx_amb_cedar_creak_%02d.wav"
const BASKETS := "res://audio/sfx/sfx_prop_wicker_%02d.wav"
const PLANKS := "res://audio/sfx/sfx_prop_wood_set_%02d.wav"
const BUS := &"SFX"
## Degrees of the crank from one groan of the axle to the next, metres of rope from one strain to
## the next, and degrees of the house from one creak of the pivot to the next.
const GROAN_EVERY := 290.0
const STRAIN_EVERY := 0.42
const TURN_EVERY := 24.0

## How loud each is (dB).
@export var clack_level := -3.0
@export var groan_level := -2.0
@export var strain_level := -5.0
@export var turn_level := -3.0
@export var landing_level := 2.0

var _clack: AudioStreamPlayer3D
var _groan: AudioStreamPlayer3D
var _strain: AudioStreamPlayer3D
var _turn: AudioStreamPlayer3D
var _basket: AudioStreamPlayer3D
var _planks: AudioStreamPlayer3D
var _to_groan := 60.0
var _to_strain := 0.1
var _to_turn := 1.0
var _heard := 0


## Where each comes from, in the house.
func set_up(pawl: Vector3, axle: Vector3, sheave: Vector3) -> void:
	_clack = _speaker(pawl, clack_level)
	_groan = _speaker(axle, groan_level)
	_strain = _speaker(sheave, strain_level)
	# The boom is far overhead: the rope is heard from the ground all the same.
	_strain.unit_size = 8.0
	_turn = _speaker(Vector3(0.0, 0.2, 0.0), turn_level)


## The two of the load go with it.
func follow_load(load_node: Node3D, down: float) -> void:
	_basket = _speaker(Vector3.DOWN * down, landing_level, load_node)
	_planks = _speaker(Vector3.DOWN * down, landing_level - 2.0, load_node)


## A tooth has gone past the pawl.
func clack(tooth: int) -> void:
	_play(_clack, CLACKS, posmod(tooth, 4) + 1, 1.0 + 0.06 * sin(tooth * 2.4))


## The crank has turned by `angle` (rad, positive lifting). Going up everything carries the load and
## complains lower and longer; let down, it runs lighter.
func worked(angle: float, drum: float, gear: float) -> void:
	var lifts := angle > 0.0
	_to_groan -= rad_to_deg(absf(angle))
	if _to_groan <= 0.0:
		_heard += 1
		_to_groan = GROAN_EVERY * (1.0 + 0.3 * sin(_heard * 1.9))
		var pitch := (0.72 if lifts else 0.9) + 0.07 * sin(_heard * 2.7)
		_play(_groan, GROANS, posmod(_heard * 2, 3) + 1, pitch)
	_to_strain -= absf(angle) * drum / gear
	if _to_strain <= 0.0:
		_heard += 1
		_to_strain = STRAIN_EVERY * (1.0 + 0.35 * sin(_heard * 2.3))
		var pitch := (0.78 if lifts else 0.94) + 0.06 * sin(_heard * 3.1)
		_play(_strain, STRAINS, posmod(_heard, 3) + 1, pitch)


## The house has come round by `angle` (rad).
func turned(angle: float) -> void:
	_to_turn -= rad_to_deg(absf(angle))
	if _to_turn <= 0.0:
		_heard += 1
		_to_turn = TURN_EVERY
		_play(_turn, TURNS, 1, 0.74 + 0.06 * sin(_heard * 1.7))


## The basket is down, on planks or on sand.
func landed(on_planks: bool) -> void:
	_heard += 1
	_play(_basket, BASKETS, posmod(_heard, 3) + 1, 0.8)
	if on_planks:
		_play(_planks, PLANKS, posmod(_heard, 3) + 1, 0.82)


func _play(speaker: AudioStreamPlayer3D, sounds: String, which: int, pitch: float) -> void:
	speaker.stream = load(sounds % which)
	speaker.pitch_scale = pitch
	speaker.play()


func _speaker(at: Vector3, level: float, holder: Node3D = self) -> AudioStreamPlayer3D:
	var speaker := AudioStreamPlayer3D.new()
	speaker.position = at
	speaker.unit_size = 5.0
	speaker.max_distance = 40.0
	speaker.volume_db = level
	speaker.bus = BUS
	holder.add_child(speaker)
	return speaker
