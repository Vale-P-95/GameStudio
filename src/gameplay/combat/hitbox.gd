## Area that deals one AttackData while active.
##
## Off by default. `activate()` turns it on for one swing; each receiver is
## hit at most once per activation. When one swing overlaps several
## hurtboxes of the same receiver (body and a breakable part), the one with
## the highest `Hurtbox.hit_priority` takes the hit. An attack with
## `parts_per_target` above 1 also hurts other breakable parts it overlaps.
## Layer 0, mask = the opposing hurtbox layer (creature_hurtbox for the player,
## player_hurtbox for creatures).
class_name Hitbox
extends Area3D

## Emitted for every hurtbox that accepted the hit.
signal hit_confirmed(info: DamageInfo)

## Node credited as the attacker. Defaults to the scene owner.
@export var attacker: Node

var attack: AttackData
var _active := false
var _already_hit: Array[Node] = []
## Receivers that took the hit, each with the hurtboxes struck so far.
var _struck: Dictionary[Node, Array] = {}


func _ready() -> void:
	monitorable = false
	monitoring = false
	if attacker == null:
		attacker = owner


func _physics_process(_delta: float) -> void:
	if not _active or not monitoring:
		return
	var hurtboxes: Array[Hurtbox] = []
	for area in get_overlapping_areas():
		if area is Hurtbox:
			hurtboxes.append(area)
	hurtboxes.sort_custom(
		func(a: Hurtbox, b: Hurtbox) -> bool: return a.hit_priority > b.hit_priority
	)
	for hurtbox in hurtboxes:
		_try_hit(hurtbox)


## Starts a swing with `attack_data`.
func activate(attack_data: AttackData) -> void:
	attack = attack_data
	_already_hit.clear()
	_struck.clear()
	_active = true
	set_deferred("monitoring", true)


## Ends the swing.
func deactivate() -> void:
	_active = false
	set_deferred("monitoring", false)


func is_active() -> bool:
	return _active


func _try_hit(hurtbox: Hurtbox) -> void:
	var key: Node = hurtbox.receiver if hurtbox.receiver != null else hurtbox
	if not _active or hurtbox.receiver == attacker:
		return
	if key in _already_hit:
		_try_extra_part(hurtbox, key)
		return
	_already_hit.append(key)
	var info := DamageInfo.from_attack(attack, attacker, hurtbox.receiver)
	var from := (attacker as Node3D).global_position if attacker is Node3D else global_position
	var dir := hurtbox.global_position - from
	dir.y = 0.0
	info.direction = dir.normalized()
	if hurtbox.receive_hit(info):
		_struck[key] = [hurtbox]
		hit_confirmed.emit(info)


## Hurts one more part of a creature this swing already hit, up to the
## attack's `parts_per_target`.
func _try_extra_part(hurtbox: Hurtbox, key: Node) -> void:
	if attack.parts_per_target <= 1 or not _struck.has(key):
		return
	var struck: Array = _struck[key]
	if hurtbox in struck:
		return
	var parts := struck.filter(func(h: Hurtbox) -> bool: return h.damageable is BreakablePart)
	if parts.size() >= attack.parts_per_target:
		return
	if hurtbox.receive_part_hit(DamageInfo.from_attack(attack, attacker, key)):
		struck.append(hurtbox)
