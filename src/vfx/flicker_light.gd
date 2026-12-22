class_name FlickerLight
extends OmniLight3D
## Fire light that flickers with deterministic 1D value noise.
##
## The energy at a given time depends only on [member noise_seed], the exported
## speeds and the time itself, so the same seed always gives the same flicker
## (tests and replays). Two noise octaves are mixed: a slow "breathing" one and
## a fast crackle. The result always stays inside [member min_energy] ..
## [member max_energy].

## Lowest light energy the flicker can reach.
@export var min_energy: float = 0.9
## Highest light energy the flicker can reach.
@export var max_energy: float = 1.8
## Speed of the slow breathing octave (noise cells per second).
@export var slow_speed: float = 1.3
## Speed of the fast crackle octave (noise cells per second).
@export var fast_speed: float = 7.0
## Weight of the fast octave in the mix, 0..1.
@export_range(0.0, 1.0) var fast_weight: float = 0.35
## Seed of the noise; two lights with different seeds flicker out of step.
@export var noise_seed: int = 1
## When on, the light also scales its range slightly with the energy.
@export var scale_range: bool = true
## Fraction of [member omni_range] that the range swings with the flicker.
@export_range(0.0, 0.5) var range_swing: float = 0.08

var _time: float = 0.0
var _base_range: float = 0.0


func _ready() -> void:
	_base_range = omni_range
	light_energy = energy_at(0.0)


func _process(delta: float) -> void:
	_time += delta
	var energy := energy_at(_time)
	light_energy = energy
	if scale_range and _base_range > 0.0:
		var span := maxf(max_energy - min_energy, 0.0001)
		var t := (energy - min_energy) / span
		omni_range = _base_range * (1.0 - range_swing + range_swing * 2.0 * t)


## Returns the light energy at [param time] seconds; pure and deterministic.
func energy_at(time: float) -> float:
	var slow := value_noise(time * slow_speed, noise_seed)
	var fast := value_noise(time * fast_speed, noise_seed + 101)
	var n := lerpf(slow, fast, clampf(fast_weight, 0.0, 1.0))
	var low := minf(min_energy, max_energy)
	var high := maxf(min_energy, max_energy)
	return clampf(lerpf(low, high, n), low, high)


## Smooth 1D value noise in 0..1 for coordinate [param x] and [param salt].
static func value_noise(x: float, salt: int) -> float:
	var i := floori(x)
	var f := x - float(i)
	var u := f * f * (3.0 - 2.0 * f)
	return lerpf(hash01(i, salt), hash01(i + 1, salt), u)


## Integer hash of a lattice point to a float in 0..1 (32-bit avalanche).
static func hash01(i: int, salt: int) -> float:
	var h := (i * 374761393 + salt * 668265263) & 0xFFFFFFFF
	h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
	h = h ^ (h >> 16)
	return float(h & 0xFFFF) / 65535.0
