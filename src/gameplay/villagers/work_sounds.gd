## The blow of a villager's work, heard when the clip shows the tool land.
class_name WorkSounds
extends AudioStreamPlayer3D

## Work clips with a sound of their own.
const WORK: Dictionary[StringName, String] = {
	&"Hammer": "res://audio/sfx/sfx_work_anvil_%02d.wav",
	&"TreeChopping": "res://audio/sfx/sfx_work_chop_%02d.wav",
	&"Hoe_Row": "res://audio/sfx/sfx_work_hoe_%02d.wav",
	&"Sweep": "res://audio/sfx/sfx_work_broom_%02d.wav",
	&"Sitting_Weave": "res://audio/sfx/sfx_work_loom_%02d.wav",
}

var _villager: Villager
var _clip: StringName = &""
var _strike := -1.0
var _last := 0.0


func _init(villager: Villager) -> void:
	_villager = villager
	name = "WorkSounds"
	bus = &"SFX"
	unit_size = 4.0
	max_distance = 40.0
	# A long stroke ends on its own while the next one begins.
	max_polyphony = 2
	position = Vector3.UP


func _process(_delta: float) -> void:
	var animator := _villager.animator
	var clip := StringName(animator.current_animation)
	if clip != _clip:
		_start(clip)
	if _strike < 0.0:
		return
	var now := animator.current_animation_position
	if crossed(_last, now, _strike):
		play()
	_last = now


## True when the clip passed `mark` between `from` and `to`, looping or not.
static func crossed(from: float, to: float, mark: float) -> bool:
	if to < from:
		return mark > from or mark <= to
	return mark > from and mark <= to


func _start(clip: StringName) -> void:
	_clip = clip
	_strike = -1.0
	if not WORK.has(clip):
		return
	var animation := _villager.animator.get_animation(clip)
	var at := StrikeTiming.strike_fraction(animation, _villager.skeleton, Villager.HAND_BONES)
	if at >= 0.0:
		_strike = at * animation.length
		_last = _villager.animator.current_animation_position
		stream = Sfx.takes(WORK[clip])
