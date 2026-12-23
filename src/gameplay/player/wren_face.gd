## The small life of Wren's face: blinks, quick movements of the gaze, brows and mouth that are
## never quite still. Works on the materials painted by WrenLook; no bone and no shape key.
extends Node

## Seconds from open to shut, held shut, and back to open.
const CLOSE := 0.07
const HOLD := 0.04
const OPEN := 0.11
## Seconds between blinks, and the chance of a second blink right after the first.
const BETWEEN := Vector2(2.2, 5.5)
const TWICE := 0.18
## Seconds between glances, and how far the iris goes (texture units of the eye).
const GLANCE_EVERY := Vector2(0.9, 2.8)
const GLANCE := Vector2(0.022, 0.05)

var _face: Array[ShaderMaterial] = []
var _eyes: Array[ShaderMaterial] = []
var _rng := RandomNumberGenerator.new()
var _to_blink := 1.6
var _blinking := -1.0
var _to_glance := 1.2
var _gaze := Vector2.ZERO
var _gaze_goal := Vector2.ZERO
var _time := 0.0


func setup(face: Array[ShaderMaterial], eyes: Array[ShaderMaterial]) -> void:
	_face = face
	_eyes = eyes


## How shut the eyes are, `since` seconds after the blink began (0 open, 1 closed).
static func blink_at(since: float) -> float:
	if since < 0.0 or since >= CLOSE + HOLD + OPEN:
		return 0.0
	if since < CLOSE:
		return smoothstep(0.0, CLOSE, since)
	if since < CLOSE + HOLD:
		return 1.0
	return 1.0 - smoothstep(CLOSE + HOLD, CLOSE + HOLD + OPEN, since)


func _process(delta: float) -> void:
	_time += delta
	_to_blink -= delta
	if _to_blink <= 0.0:
		_blinking = 0.0
		var again := _rng.randf() < TWICE
		_to_blink = 0.3 if again else _rng.randf_range(BETWEEN.x, BETWEEN.y)
	_to_glance -= delta
	if _to_glance <= 0.0:
		_to_glance = _rng.randf_range(GLANCE_EVERY.x, GLANCE_EVERY.y)
		# Mostly straight ahead, where the player and the road are.
		_gaze_goal = Vector2.ZERO
		if _rng.randf() < 0.55:
			_gaze_goal = Vector2(
				_rng.randf_range(-GLANCE.x, GLANCE.x), _rng.randf_range(-GLANCE.y, GLANCE.y) * 0.6
			)
	# The eye jumps, it does not glide.
	_gaze = _gaze.lerp(_gaze_goal, 1.0 - exp(-28.0 * delta))
	var shut := 0.0
	if _blinking >= 0.0:
		shut = blink_at(_blinking)
		_blinking += delta
		if _blinking >= CLOSE + HOLD + OPEN:
			_blinking = -1.0
	for material in _eyes:
		material.set_shader_parameter(&"gaze", _gaze)
		material.set_shader_parameter(&"blink", shut)
	var breath := sin(_time * 0.55) * sin(_time * 0.23 + 1.7)
	for material in _face:
		material.set_shader_parameter(&"brow_lift", maxf(breath, 0.0) * 0.0014 + _gaze.y * -0.01)
		material.set_shader_parameter(&"smile", maxf(-breath, 0.0) * 0.0007)
		material.set_shader_parameter(&"blink", shut)
