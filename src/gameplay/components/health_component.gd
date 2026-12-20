## Wren's health, called Ink in the UI (design section 3).
##
## Zero emits `died` once. After a hit the owner is invulnerable for
## `hurt_iframes` seconds so overlapping shapes cannot hit twice.
## Implements the damageable interface used by Hurtbox:
## `apply_damage(info) -> float` and `can_be_hit() -> bool`.
class_name HealthComponent
extends Node

signal health_changed(current: float, maximum: float)
signal damaged(info: DamageInfo)
signal died

@export var max_health: float = 100.0
@export var hurt_iframes: float = 0.0

var current: float = -1.0
var _iframes_left := 0.0


func _ready() -> void:
	if current < 0.0:
		reset()


func _physics_process(delta: float) -> void:
	tick(delta)


## Refills health.
func reset() -> void:
	current = max_health
	_iframes_left = 0.0
	health_changed.emit(current, max_health)


## Applies a hit whose `amount` is already final. Returns health removed.
func apply_damage(info: DamageInfo) -> float:
	if not can_be_hit():
		return 0.0
	var amount := minf(info.amount, current)
	current -= amount
	_iframes_left = hurt_iframes
	health_changed.emit(current, max_health)
	damaged.emit(info)
	if current <= 0.0:
		died.emit()
	return amount


## Removes health directly (paying a Passage with Ink). Can kill.
func spend(amount: float) -> void:
	if is_dead():
		return
	current = maxf(current - amount, 0.0)
	health_changed.emit(current, max_health)
	if current <= 0.0:
		died.emit()


## Restores health, capped at max. Does nothing once dead.
func heal(amount: float) -> void:
	if is_dead():
		return
	current = minf(current + amount, max_health)
	health_changed.emit(current, max_health)


func tick(delta: float) -> void:
	_iframes_left = maxf(_iframes_left - delta, 0.0)


func can_be_hit() -> bool:
	return not is_dead() and _iframes_left <= 0.0


func is_dead() -> bool:
	return current <= 0.0


## Fraction 0..1, for UI.
func ratio() -> float:
	return current / max_health if max_health > 0.0 else 0.0
