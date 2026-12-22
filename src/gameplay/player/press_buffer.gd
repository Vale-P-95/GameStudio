## Input buffer (piano animazioni e controlli, PR 2): an attack or dodge
## pressed while Wren is busy waits a moment for the first frame she can act.
## It only waits, it never cuts an attack short (I-49).
class_name PressBuffer
extends RefCounted

var _attack_left := 0.0
var _heavy := false
var _dodge_left := 0.0


func tick(delta: float) -> void:
	_attack_left = maxf(_attack_left - delta, 0.0)
	_dodge_left = maxf(_dodge_left - delta, 0.0)


## Keeps this frame's presses for `window` seconds.
func store(input: PlayerInput, window: float) -> void:
	if input.attack_light_pressed or input.attack_heavy_pressed:
		_heavy = not input.attack_light_pressed
		_attack_left = window
	if input.dodge_pressed:
		_dodge_left = window


## Turns a press still waiting into this frame's press.
func replay(input: PlayerInput) -> void:
	if _dodge_left > 0.0:
		input.dodge_pressed = true
	if _attack_left > 0.0:
		if _heavy:
			input.attack_heavy_pressed = true
		else:
			input.attack_light_pressed = true
	_dodge_left = 0.0
	_attack_left = 0.0


## True while a waiting press can still fire.
func has_press() -> bool:
	return _attack_left > 0.0 or _dodge_left > 0.0


func dodge_waiting() -> bool:
	return _dodge_left > 0.0


func clear_attack() -> void:
	_attack_left = 0.0


func clear_dodge() -> void:
	_dodge_left = 0.0
