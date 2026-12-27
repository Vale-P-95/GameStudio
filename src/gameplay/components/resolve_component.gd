## A creature's Resolve and hidden posture (design sections 3-4).
##
## Creatures never die. Hits lower Resolve a little (after hit type, skin and
## defense), tale actions a lot, offences raise it. At zero the creature
## yields and the formula can be spoken. Posture has no bar: when it breaks
## the creature is stunned for `stun_time` and every hit counts
## `stun_damage_scale` times. Implements the Hurtbox damageable interface.
class_name ResolveComponent
extends Node

signal resolve_changed(current: float, maximum: float)
signal damaged(info: DamageInfo)
signal posture_broken
## The posture fell under half (true) or recovered (false): the body shows it.
signal cracked_changed(cracked: bool)
signal stun_ended
## Something caught the creature (a snare).
signal held
## Resolve reached zero.
signal yielded
## Resolve rose above zero again after yielding (an offence).
signal resisting_again

## Share of posture under which the creature looks cracked.
const CRACKED_RATIO := 0.5

@export var max_resolve: float = 100.0
@export var max_poise: float = 50.0
@export var poise_regen: float = 10.0
@export var stun_time: float = 3.5
@export var stun_damage_scale: float = 2.0
@export var skin := CombatTypes.SkinType.TOUGH
@export var defense: float = 10.0

var resolve: float = -1.0
var poise: float = -1.0
## While true no hit gets through (the Tarantasio diving between phases).
var immune := false
var _cracked := false
var _stun_left := 0.0
var _held_left := 0.0
var _posture_stall := 0.0


func _ready() -> void:
	if resolve < 0.0:
		reset()


func _physics_process(delta: float) -> void:
	tick(delta)


## Copies numbers from a creature definition and refills.
func configure(data: CreatureData) -> void:
	max_resolve = data.max_resolve
	max_poise = data.max_poise
	poise_regen = data.poise_regen
	stun_time = data.stun_time
	stun_damage_scale = data.stun_damage_scale
	skin = data.skin
	defense = data.defense
	reset()


func reset() -> void:
	resolve = max_resolve
	poise = max_poise
	_stun_left = 0.0
	_held_left = 0.0
	_posture_stall = 0.0
	_update_cracked()
	resolve_changed.emit(resolve, max_resolve)


## Final Resolve loss for a raw hit, without applying it.
func damage_for(info: DamageInfo) -> float:
	var armour := maxf(defense - info.defense_pierce, 0.0) if info.weak_point else defense
	var amount := CombatTypes.compute_damage(info.amount, info.hit_type, skin, armour)
	if is_stunned():
		amount *= stun_damage_scale
	return amount


## Applies a hit. Returns the Resolve removed.
func apply_damage(info: DamageInfo) -> float:
	if not can_be_hit():
		return 0.0
	var amount := minf(damage_for(info), resolve)
	info.amount = amount
	_lower(amount)
	damaged.emit(info)
	damage_posture(info.poise_damage)
	return amount


## Breaks posture at once for `seconds` (the Tarantasio stranded on the flats).
func stun_for(seconds: float) -> void:
	if has_yielded():
		return
	var was_stunned := is_stunned()
	poise = max_poise
	_stun_left = maxf(_stun_left, seconds)
	if not was_stunned:
		posture_broken.emit()
	_update_cracked()


## Removes posture; breaks it into a stun at zero.
func damage_posture(amount: float) -> void:
	if is_stunned() or has_yielded():
		return
	poise -= amount * GameSession.accessibility.posture_scale
	if poise <= 0.0:
		poise = max_poise
		_stun_left = stun_time
		posture_broken.emit()
	_update_cracked()


## A right action from the tale (the bow, the shallows): a large drop.
func apply_tale_action(amount: float) -> void:
	_lower(amount)


## An offence (striking a kappa that just bowed back): Resolve rises.
func apply_offense(amount: float) -> void:
	var was_yielded := has_yielded()
	resolve = minf(resolve + amount, max_resolve)
	resolve_changed.emit(resolve, max_resolve)
	if was_yielded and resolve > 0.0:
		resisting_again.emit()


func tick(delta: float) -> void:
	_held_left = maxf(_held_left - delta, 0.0)
	_posture_stall = maxf(_posture_stall - delta, 0.0)
	if _stun_left > 0.0:
		_stun_left = maxf(_stun_left - delta, 0.0)
		if _stun_left == 0.0:
			stun_ended.emit()
	elif poise < max_poise and _posture_stall == 0.0:
		poise = minf(poise + poise_regen * delta, max_poise)
		_update_cracked()


## Stops the posture from coming back for `seconds` (the Stitch).
func stall_posture(seconds: float) -> void:
	_posture_stall = maxf(_posture_stall, seconds)


## True while the posture is under half and not yet broken (piano A2).
func is_cracked() -> bool:
	return _cracked


func _update_cracked() -> void:
	var now := not is_stunned() and not has_yielded() and poise < max_poise * CRACKED_RATIO
	if now != _cracked:
		_cracked = now
		cracked_changed.emit(now)


func can_be_hit() -> bool:
	return not has_yielded() and not immune


func is_stunned() -> bool:
	return _stun_left > 0.0


## Holds the creature for `seconds`: it neither moves nor attacks, but its
## posture is not broken. Returns false if it has yielded.
func hold_for(seconds: float) -> bool:
	if has_yielded():
		return false
	_held_left = maxf(_held_left, seconds)
	held.emit()
	return true


func is_held() -> bool:
	return _held_left > 0.0


## True while the creature cannot act: posture broken or held.
func is_incapacitated() -> bool:
	return is_stunned() or is_held()


func has_yielded() -> bool:
	return resolve <= 0.0


## Fraction 0..1, for the ink line under the name.
func ratio() -> float:
	return resolve / max_resolve if max_resolve > 0.0 else 0.0


func _lower(amount: float) -> void:
	if has_yielded():
		return
	resolve = maxf(resolve - amount, 0.0)
	resolve_changed.emit(resolve, max_resolve)
	if resolve <= 0.0:
		_stun_left = 0.0
		_update_cracked()
		yielded.emit()
