## A lantern hung from a mooring post, to mark a place people gather at.
class_name LanternPost
extends Node3D

## Where the flame hangs, metres from the foot of the post.
const FLAME := Vector3(0.0, 2.12, 0.55)
const COLOUR := Color(1.0, 0.68, 0.36)
const ENERGY := 2.4
## Beyond this the flame and its halo are not drawn (m); the glass of the model is enough. With
## what DrawDistance adds it is past the end of the halo's own fade (lamp_glow.gdshader).
const GLOW_SEEN := 90.0
## Seconds between two looks for the clock while none is found.
const SEEK_EVERY := 2.0

var _light: OmniLight3D
var _glow: LampGlow
var _clock: DayNightCycle
var _time := 0.0
var _seek := 0.0
var _seed := 0


func _ready() -> void:
	add_child(StillmereLevels.single("marsh_lamp_post"))
	_light = OmniLight3D.new()
	_light.name = "Light"
	_light.position = FLAME
	_light.light_color = COLOUR
	_light.light_energy = ENERGY
	_light.omni_range = 8.0
	add_child(_light)
	# Each post wavers on its own, the same way at every visit.
	_seed = absi(roundi(global_position.x * 7.0) + roundi(global_position.z * 13.0)) % 997
	var half: Vector2 = LampGlow.GLASS["marsh_lamp_post"]["half"]
	var lamps: Array[Dictionary] = [LampGlow.lamp(FLAME, COLOUR, half, _seed, true, true)]
	_glow = LampGlow.create(lamps)
	_glow.visibility_range_end = GLOW_SEEN
	add_child(_glow)


func _process(delta: float) -> void:
	_time += delta
	_light.light_energy = ENERGY * LampGlow.flicker(_time, _seed)
	_glow.tick(_time, _night(delta))


## Full night where there is no clock.
func _night(delta: float) -> float:
	if _clock == null:
		_seek -= delta
		if _seek > 0.0:
			return 1.0
		_seek = SEEK_EVERY
		var clocks := get_tree().root.find_children("*", "DayNightCycle", true, false)
		if clocks.is_empty():
			return 1.0
		_clock = clocks[0]
	return DayNightCycle.night_amount(_clock.time_of_day)
