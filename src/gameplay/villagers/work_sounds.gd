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
	&"Hammer_Wall": "res://audio/sfx/sfx_work_hammer_%02d.wav",
	&"Saw": "res://audio/sfx/sfx_work_saw_%02d.wav",
	&"Plane_Wood": "res://audio/sfx/sfx_work_plane_%02d.wav",
	&"Shovel_Heap": "res://audio/sfx/sfx_work_shovel_%02d.wav",
	&"Sitting_Sharpen": "res://audio/sfx/sfx_work_sharpen_%02d.wav",
	&"Chop_Board": "res://audio/sfx/sfx_work_board_%02d.wav",
	&"Stir": "res://audio/sfx/sfx_work_stir_%02d.wav",
	&"Rub_Polish": "res://audio/sfx/sfx_work_rub_%02d.wav",
	&"Scrub_Knee": "res://audio/sfx/sfx_work_rub_%02d.wav",
	&"Haul_Rope": "res://audio/sfx/sfx_work_rope_%02d.wav",
	&"Haul_Down": "res://audio/sfx/sfx_work_rope_%02d.wav",
	&"Turn_Crank": "res://audio/sfx/sfx_work_crank_%02d.wav",
	&"Wash_Cloth": "res://audio/sfx/sfx_work_wash_%02d.wav",
	&"Rake_Yard": "res://audio/sfx/sfx_work_rake_%02d.wav",
	&"Scatter_Feed": "res://audio/sfx/sfx_work_feed_%02d.wav",
	&"Rod_Fishing": "res://audio/sfx/sfx_work_rod_%02d.wav",
	&"Twist_Rope": "res://audio/sfx/sfx_work_twist_%02d.wav",
	&"Knead": "res://audio/sfx/sfx_work_knead_%02d.wav",
	&"Sitting_Whittle": "res://audio/sfx/sfx_work_whittle_%02d.wav",
	&"Spin_Thread": "res://audio/sfx/sfx_work_spindle_%02d.wav",
	&"Gut_Fish": "res://audio/sfx/sfx_work_fish_%02d.wav",
}

## The six pulls of the two hands on a rope.
const HAUL: Array[float] = [0.003, 0.169, 0.351, 0.532, 0.696, 0.849]

## When the sound starts in the clips with more than one stroke, as shares of the clip. A blow
## starts as the tool lands, a long stroke as the hand sets off. The phases are those of the
## gestures in assets/art/3d/characters/villagers/scripts/work. The other clips have one stroke,
## found by StrikeTiming.
const STROKES: Dictionary[StringName, Array] = {
	&"Hoe_Row": [0.155, 0.425, 0.685],
	&"Sweep": [0.01, 0.214, 0.535],
	&"Hammer_Wall": [0.12, 0.19, 0.265, 0.42, 0.515, 0.62],
	&"Saw": [0.12],
	&"Plane_Wood": [0.085, 0.52],
	&"Shovel_Heap": [0.09, 0.59],
	&"Sitting_Sharpen": [0.03, 0.18, 0.35],
	&"Chop_Board": [0.09, 0.205, 0.315, 0.44],
	&"Stir": [0.05, 0.55],
	&"Rub_Polish": [0.08, 0.195, 0.31, 0.65, 0.76],
	&"Scrub_Knee": [0.01, 0.105, 0.2, 0.295, 0.42, 0.54, 0.66],
	&"Haul_Rope": HAUL,
	&"Haul_Down": HAUL,
	&"Turn_Crank": [0.01, 0.239, 0.492, 0.785],
	&"Wash_Cloth": [0.01, 0.12, 0.29, 0.42],
	&"Rake_Yard": [0.09, 0.385, 0.665],
	&"Sitting_Weave": [0.674],
	&"Scatter_Feed": [0.19, 0.59],
	&"Rod_Fishing": [0.545],
	&"Twist_Rope": [0.005, 0.18, 0.365, 0.54],
	&"Knead": [0.05, 0.376, 0.69],
	&"Sitting_Whittle": [0.071, 0.393, 0.738],
	&"Spin_Thread": [0.056, 0.185, 0.3225],
	&"Gut_Fish": [0.39, 0.48],
}

var _villager: Villager
var _clip: StringName = &""
var _strikes: Array[float] = []
var _last := 0.0


func _init(villager: Villager) -> void:
	_villager = villager
	name = "WorkSounds"
	bus = &"SFX"
	unit_size = 4.0
	# The work of the people is heard under Wren's own steps, however close.
	volume_db = LandSpot.BEHIND_DB
	max_db = LandSpot.CEILING_DB
	max_distance = 40.0
	# A long stroke ends on its own while the next one begins.
	max_polyphony = 2
	position = Vector3.UP


func _process(_delta: float) -> void:
	var animator := _villager.animator
	var clip := StringName(animator.current_animation)
	if clip != _clip:
		_start(clip)
	if _strikes.is_empty():
		return
	var now := animator.current_animation_position
	for strike in _strikes:
		if crossed(_last, now, strike):
			play()
			break
	_last = now


## True when the clip passed `mark` between `from` and `to`, looping or not.
static func crossed(from: float, to: float, mark: float) -> bool:
	if to < from:
		return mark > from or mark <= to
	return mark > from and mark <= to


func _start(clip: StringName) -> void:
	_clip = clip
	_strikes.clear()
	if not WORK.has(clip):
		return
	var animation := _villager.animator.get_animation(clip)
	for share in _shares(clip, animation):
		_strikes.append(share * animation.length)
	_last = _villager.animator.current_animation_position
	stream = Sfx.takes(WORK[clip])


func _shares(clip: StringName, animation: Animation) -> Array:
	if STROKES.has(clip):
		return STROKES[clip]
	var at := StrikeTiming.strike_fraction(animation, _villager.skeleton, Villager.HAND_BONES)
	return [at] if at >= 0.0 else []
