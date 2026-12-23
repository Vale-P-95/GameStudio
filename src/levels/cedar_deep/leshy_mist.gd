## The mist that closes the leshy's ring: it thickens the fog of the land until nothing is left to
## see, and gives it back as it was. The day and night cycle goes on writing its own fog: this
## only lays more of it on top.
class_name LeshyMist
extends RefCounted

## Fog distances in the thick of it (m): the whole view is mist, Wren too.
const BEGIN := 0.0
const END := 2.2
## The same for an exponential fog.
const DENSITY := 1.6

## From 0, the weather of the day, to 1, nothing to see.
var amount := 0.0

var _own := {}
var _written := {}


## Lays the mist over `env`. Call it every frame while there is any, and once after.
func apply(env: Environment) -> void:
	if env == null or (amount <= 0.0 and _own.is_empty()):
		return
	var now := _read(env)
	if _own.is_empty() or now != _written:
		_own = now
	if amount <= 0.0:
		_write(env, _own)
		_own = {}
		_written = {}
		return
	# The distances shrink fast at first, so the trees go one row at a time.
	var close := 1.0 - pow(1.0 - amount, 2.0)
	var thick := {
		"begin": lerpf(_own["begin"], BEGIN, close),
		"end": _shrink(_own["end"], END, close),
		"density": lerpf(_own["density"], _full(env), amount),
	}
	_write(env, thick)
	_written = _read(env)


## From `far` to `near`, by the same share of what is left at each step.
static func _shrink(far: float, near: float, share: float) -> float:
	return near * pow(maxf(far, near) / near, 1.0 - share)


static func _full(env: Environment) -> float:
	return 1.0 if env.fog_mode == Environment.FOG_MODE_DEPTH else DENSITY


static func _read(env: Environment) -> Dictionary:
	return {"begin": env.fog_depth_begin, "end": env.fog_depth_end, "density": env.fog_density}


static func _write(env: Environment, values: Dictionary) -> void:
	env.fog_depth_begin = values["begin"]
	env.fog_depth_end = values["end"]
	env.fog_density = values["density"]
