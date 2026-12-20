## Stamina pool shared by sprint, dodge, jump, attacks and guard.
##
## Spending pauses regeneration for `regen_delay` seconds. Logic lives in
## `tick()` so tests can drive it without a running scene tree.
class_name StaminaComponent
extends Node

## Emitted whenever the value changes. HUD bars listen to this.
signal changed(current: float, maximum: float)
## Emitted once when stamina hits zero.
signal depleted

@export var max_stamina: float = 100.0
@export var regen_rate: float = 30.0
@export var regen_delay: float = 0.8

var current: float
var _delay_left := 0.0


func _ready() -> void:
	if current == 0.0:
		current = max_stamina


func _physics_process(delta: float) -> void:
	tick(delta)


## Copies the stamina numbers from player stats and refills.
func configure(stats: PlayerStats) -> void:
	max_stamina = stats.max_stamina
	regen_rate = stats.stamina_regen
	regen_delay = stats.stamina_regen_delay
	current = max_stamina
	changed.emit(current, max_stamina)


## True if there is any stamina left. Actions start on any positive amount
## and may overdraw to zero, which feels fairer than a hard threshold.
func can_act() -> bool:
	return current > 0.0


## Removes `amount`. Returns false (and spends nothing) if empty.
func spend(amount: float) -> bool:
	if not can_act():
		return false
	_set_current(current - amount)
	_delay_left = regen_delay
	return true


## Continuous drain (sprinting). Returns false once empty.
func drain(amount_per_second: float, delta: float) -> bool:
	if not can_act():
		return false
	_set_current(current - amount_per_second * delta)
	_delay_left = regen_delay
	return current > 0.0


## Advances regeneration by `delta` seconds.
func tick(delta: float) -> void:
	if _delay_left > 0.0:
		_delay_left = maxf(_delay_left - delta, 0.0)
		return
	if current < max_stamina:
		_set_current(current + regen_rate * delta)


## Fraction 0..1, for UI.
func ratio() -> float:
	return current / max_stamina if max_stamina > 0.0 else 0.0


func _set_current(value: float) -> void:
	var was_positive := current > 0.0
	current = clampf(value, 0.0, max_stamina)
	changed.emit(current, max_stamina)
	if was_positive and current <= 0.0:
		depleted.emit()
